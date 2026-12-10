"""Per-tenant policy engine: allowed tools per tenant, fail closed (O12)."""


class PolicyDenied(Exception):
    """Raised when a tenant is not allowed to use a tool."""


class TenantPolicyEngine:
    def __init__(self, allowed: dict[str, set[str]]) -> None:
        self._allowed = {tenant: set(tools) for tenant, tools in allowed.items()}

    def is_allowed(self, tenant: str, tool: str) -> bool:
        return tool in self._allowed.get(tenant, set())

    def require(self, tenant: str, tool: str) -> None:
        if not self.is_allowed(tenant, tool):
            raise PolicyDenied(f"tenant {tenant} may not use tool {tool}")
