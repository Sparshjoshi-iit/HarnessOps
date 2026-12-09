"""Content-addressed response cache keyed by (model, params, messages)."""

import hashlib
import json

from harnessops.gateway.models import ChatRequest, ChatResponse


def cache_key(request: ChatRequest) -> str:
    payload = {
        "model": request.model,
        "temperature": request.temperature,
        "max_tokens": request.max_tokens,
        "messages": [message.model_dump() for message in request.messages],
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode()).hexdigest()


class ContentCache:
    def __init__(self) -> None:
        self._store: dict[str, ChatResponse] = {}

    def get(self, request: ChatRequest) -> ChatResponse | None:
        cached = self._store.get(cache_key(request))
        if cached is None:
            return None
        return cached.model_copy(update={"cached": True})

    def put(self, request: ChatRequest, response: ChatResponse) -> None:
        self._store[cache_key(request)] = response.model_copy(update={"cached": False})
