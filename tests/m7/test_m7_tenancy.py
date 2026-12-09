import os

import psycopg
import pytest
from fastapi.testclient import TestClient
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from harnessops.gateway.budget import Budget
from harnessops.gateway.cache import ContentCache
from harnessops.gateway.gateway import ModelGateway
from harnessops.gateway.models import ChatRequest, ChatResponse, Message
from harnessops.gateway.pricing import Price, PriceTable
from harnessops.gateway.providers import FakeProvider
from harnessops.gateway.ratelimit import TokenBucket
from harnessops.tenancy.api import create_tenant_app
from harnessops.tenancy.cache import TenantCache
from harnessops.tenancy.store import TenantStore

DSN = os.environ.get(
    "HARNESSOPS_DSN",
    "host=localhost port=5432 dbname=harnessops user=harness password=harness",
)


@pytest.fixture()
def store() -> object:
    try:
        with psycopg.connect(DSN) as conn:
            conn.execute("select 1")
    except psycopg.OperationalError:
        pytest.skip("Postgres not available")
    tenant_store = TenantStore(DSN)
    tenant_store.setup()
    yield tenant_store
    tenant_store.teardown()


class FakeClock:
    def __call__(self) -> float:
        return 0.0


def test_rls_isolates_rows(store: TenantStore) -> None:
    store.insert("tenant-a", "a1", "x")
    store.insert("tenant-b", "b1", "y")
    assert [row[0] for row in store.list_records("tenant-a")] == ["a1"]
    assert [row[0] for row in store.list_records("tenant-b")] == ["b1"]


def test_cross_tenant_write_is_rejected(store: TenantStore) -> None:
    with psycopg.connect(DSN, autocommit=True) as conn:
        conn.execute("SELECT set_config('app.tenant_id', 'tenant-a', false)")
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            conn.execute(
                "INSERT INTO tenant_records (tenant_id, id, payload) "
                "VALUES ('tenant-b', 'evil', 'z')"
            )


def test_api_isolates_tenants(store: TenantStore) -> None:
    client = TestClient(create_tenant_app(store))
    client.post("/records", json={"id": "a1", "payload": "x"}, headers={"X-Tenant": "tenant-a"})
    client.post("/records", json={"id": "b1", "payload": "y"}, headers={"X-Tenant": "tenant-b"})
    listing = client.get("/records", headers={"X-Tenant": "tenant-a"}).json()
    assert [row["id"] for row in listing] == ["a1"]


def test_cache_is_tenant_scoped() -> None:
    cache = TenantCache()
    request = ChatRequest(model="m", messages=[Message(role="user", content="hi")])
    response = ChatResponse(content="x", model="m", input_tokens=1, output_tokens=1)
    cache.put("tenant-a", request, response)
    assert cache.get("tenant-a", request) is not None
    assert cache.get("tenant-b", request) is None


def test_budgets_are_per_tenant() -> None:
    pricing = PriceTable({"fake-model": Price("2026-12-09", 1.0, 2.0)})
    gateway = ModelGateway(
        [FakeProvider()],
        cache=ContentCache(),
        budget=Budget(max_usd=0.0000005),
        ratelimit=TokenBucket(capacity=1000, refill_per_second=1000, clock=FakeClock()),
        pricing=pricing,
    )
    request = ChatRequest(model="fake-model", messages=[Message(role="user", content="hello")])
    gateway.chat(request, tenant="tenant-a")
    from harnessops.gateway.budget import BudgetExceeded

    with pytest.raises(BudgetExceeded):
        gateway.chat(
            ChatRequest(model="fake-model", messages=[Message(role="user", content="hello-2")]),
            tenant="tenant-a",
        )
    gateway.chat(
        ChatRequest(model="fake-model", messages=[Message(role="user", content="other")]),
        tenant="tenant-b",
    )


def test_traces_tag_the_tenant() -> None:
    exporter = InMemorySpanExporter()
    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    gateway = ModelGateway(
        [FakeProvider()],
        cache=ContentCache(),
        budget=Budget(),
        ratelimit=TokenBucket(capacity=1000, refill_per_second=1000, clock=FakeClock()),
        pricing=PriceTable({"fake-model": Price("2026-12-09", 1.0, 2.0)}),
        tracer=provider.get_tracer("test"),
    )
    gateway.chat(
        ChatRequest(model="fake-model", messages=[Message(role="user", content="a")]),
        tenant="tenant-a",
    )
    gateway.chat(
        ChatRequest(model="fake-model", messages=[Message(role="user", content="b")]),
        tenant="tenant-b",
    )
    tenants = [span.attributes.get("harnessops.tenant") for span in exporter.get_finished_spans()]
    assert tenants == ["tenant-a", "tenant-b"]
