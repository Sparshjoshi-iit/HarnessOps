"""Per-tenant secrets store (in-memory reference; not for production)."""


class TenantSecrets:
    def __init__(self) -> None:
        self._secrets: dict[str, dict[str, str]] = {}

    def set(self, tenant: str, key: str, value: str) -> None:
        self._secrets.setdefault(tenant, {})[key] = value

    def get(self, tenant: str, key: str) -> str | None:
        return self._secrets.get(tenant, {}).get(key)
