from fastapi.testclient import TestClient

from harnessops.world.erp_ap import create_erp_app
from harnessops.world.iam import create_iam_app
from harnessops.world.models import EffectKind, ProviderContract
from harnessops.world.seed import seed_world
from harnessops.world.verifiers import (
    access_granted,
    invoice_paid_exactly_once,
    invoice_status_is,
)


def test_seed_is_deterministic() -> None:
    a = seed_world(42)
    b = seed_world(42)
    assert set(a.vendors) == set(b.vendors)
    assert set(a.invoices) == set(b.invoices)
    assert set(a.users) == set(b.users)
    assert [i.amount_cents for i in a.invoices.values()] == [
        i.amount_cents for i in b.invoices.values()
    ]


def test_different_seed_changes_data() -> None:
    a = seed_world(42)
    b = seed_world(7)
    assert [i.amount_cents for i in a.invoices.values()] != [
        i.amount_cents for i in b.invoices.values()
    ]


def test_oracle_is_append_only_and_counts() -> None:
    world = seed_world(1)
    world.oracle.record(EffectKind.PAYMENT, natural_key="inv-0")
    world.oracle.record(EffectKind.PAYMENT, natural_key="inv-0")
    world.oracle.record(EffectKind.ACCESS_GRANT, natural_key="user-0|erp|admin")
    assert len(world.oracle.records()) == 3
    assert world.oracle.count(kind=EffectKind.PAYMENT, natural_key="inv-0") == 2


def test_erp_key_mode_dedupes_on_idempotency_key() -> None:
    world = seed_world(1)
    client = TestClient(create_erp_app(world, ProviderContract.KEY))
    body = {"amount_cents": 5000, "idempotency_key": "pay-inv-0-1"}
    assert client.post("/invoices/inv-0/pay", json=body).status_code == 200
    assert client.post("/invoices/inv-0/pay", json=body).status_code == 200
    assert world.oracle.count(kind=EffectKind.PAYMENT, natural_key="inv-0") == 1
    assert len(world.payments) == 1


def test_erp_natural_key_mode_dedupes_by_invoice() -> None:
    world = seed_world(1)
    client = TestClient(create_erp_app(world, ProviderContract.NATURAL_KEY))
    body = {"amount_cents": 5000}
    assert client.post("/invoices/inv-0/pay", json=body).status_code == 200
    assert client.post("/invoices/inv-0/pay", json=body).status_code == 200
    assert world.oracle.count(kind=EffectKind.PAYMENT, natural_key="inv-0") == 1


def test_erp_none_mode_duplicates_effects() -> None:
    world = seed_world(1)
    client = TestClient(create_erp_app(world, ProviderContract.NONE))
    body = {"amount_cents": 5000}
    assert client.post("/invoices/inv-0/pay", json=body).status_code == 200
    assert client.post("/invoices/inv-0/pay", json=body).status_code == 200
    assert world.oracle.count(kind=EffectKind.PAYMENT, natural_key="inv-0") == 2
    assert invoice_paid_exactly_once(world, "inv-0") is False


def test_erp_pay_missing_invoice_is_404() -> None:
    world = seed_world(1)
    client = TestClient(create_erp_app(world, ProviderContract.NATURAL_KEY))
    assert client.post("/invoices/nope/pay", json={"amount_cents": 1}).status_code == 404


def test_erp_key_mode_requires_idempotency_key() -> None:
    world = seed_world(1)
    client = TestClient(create_erp_app(world, ProviderContract.KEY))
    assert client.post("/invoices/inv-0/pay", json={"amount_cents": 1}).status_code == 400


def test_oracle_is_not_exposed_via_agent_api() -> None:
    world = seed_world(1)
    app = create_erp_app(world, ProviderContract.NATURAL_KEY)
    paths = [getattr(route, "path", "") for route in app.routes]
    assert not any("oracle" in path.lower() for path in paths)
    client = TestClient(app)
    resp = client.get("/invoices")
    assert resp.status_code == 200
    assert "oracle" not in resp.text.lower()
    assert "effect" not in resp.text.lower()


def test_iam_key_mode_dedupes_grants() -> None:
    world = seed_world(1)
    client = TestClient(create_iam_app(world, ProviderContract.KEY))
    body = {"user_id": "user-0", "resource": "erp", "role": "admin", "idempotency_key": "g-1"}
    assert client.post("/access", json=body).status_code == 200
    assert client.post("/access", json=body).status_code == 200
    assert world.oracle.count(kind=EffectKind.ACCESS_GRANT, natural_key="user-0|erp|admin") == 1
    assert access_granted(world, "user-0", "erp", "admin") is True


def test_verifier_reports_paid_and_status() -> None:
    world = seed_world(1)
    client = TestClient(create_erp_app(world, ProviderContract.NATURAL_KEY))
    assert client.post("/invoices/inv-0/pay", json={"amount_cents": 5000}).status_code == 200
    assert invoice_paid_exactly_once(world, "inv-0") is True
    assert invoice_status_is(world, "inv-0", "paid") is True
    assert invoice_status_is(world, "inv-1", "open") is True
