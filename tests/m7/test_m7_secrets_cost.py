from harnessops.gateway.budget import Budget
from harnessops.gateway.cache import ContentCache
from harnessops.gateway.gateway import ModelGateway
from harnessops.gateway.models import ChatRequest, Message
from harnessops.gateway.pricing import Price, PriceTable
from harnessops.gateway.providers import FakeProvider
from harnessops.gateway.ratelimit import TokenBucket
from harnessops.tenancy.secrets import TenantSecrets


class _Clock:
    def __call__(self) -> float:
        return 0.0


def test_secrets_are_tenant_scoped() -> None:
    secrets = TenantSecrets()
    secrets.set("tenant-a", "api_key", "secret-a")
    assert secrets.get("tenant-a", "api_key") == "secret-a"
    assert secrets.get("tenant-b", "api_key") is None


def test_cost_report_is_per_tenant() -> None:
    gateway = ModelGateway(
        [FakeProvider()],
        cache=ContentCache(),
        budget=Budget(),
        ratelimit=TokenBucket(capacity=1000, refill_per_second=1000, clock=_Clock()),
        pricing=PriceTable({"fake-model": Price("2026-12-09", 1.0, 2.0)}),
    )
    request = ChatRequest(model="fake-model", messages=[Message(role="user", content="hello")])
    gateway.chat(request, tenant="tenant-a")
    assert gateway.cost_report("tenant-a")["spent_usd"] > 0
    assert gateway.cost_report("tenant-b")["spent_usd"] == 0.0
