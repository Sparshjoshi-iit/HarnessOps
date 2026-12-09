"""Per-tenant cache isolation: each tenant gets its own cache namespace."""

from harnessops.gateway.cache import ContentCache
from harnessops.gateway.models import ChatRequest, ChatResponse


class TenantCache:
    def __init__(self) -> None:
        self._caches: dict[str, ContentCache] = {}

    def _for(self, tenant: str) -> ContentCache:
        cache = self._caches.get(tenant)
        if cache is None:
            cache = ContentCache()
            self._caches[tenant] = cache
        return cache

    def get(self, tenant: str, request: ChatRequest) -> ChatResponse | None:
        return self._for(tenant).get(request)

    def put(self, tenant: str, request: ChatRequest, response: ChatResponse) -> None:
        self._for(tenant).put(request, response)
