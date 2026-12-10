import pytest

from harnessops.tenancy.policy import PolicyDenied, TenantPolicyEngine


def test_policy_is_per_tenant() -> None:
    engine = TenantPolicyEngine({"tenant-a": {"pay", "grant"}})
    assert engine.is_allowed("tenant-a", "pay") is True
    assert engine.is_allowed("tenant-b", "pay") is False
    engine.require("tenant-a", "pay")
    with pytest.raises(PolicyDenied):
        engine.require("tenant-b", "pay")
