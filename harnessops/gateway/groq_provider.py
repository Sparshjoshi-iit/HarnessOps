"""Groq (OpenAI-compatible) provider adapter. Free tier; requires GROQ_API_KEY."""

import os

import httpx

from harnessops.gateway.models import ChatRequest, ChatResponse
from harnessops.gateway.providers import ProviderError

DEFAULT_BASE = "https://api.groq.com/openai/v1"


class GroqProvider:
    name = "groq"

    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        base_url: str | None = None,
    ) -> None:
        self.api_key = api_key or os.environ["GROQ_API_KEY"]
        self.model = model or os.environ.get("GROQ_MODEL", "llama-3.1-8b-instant")
        self.base_url = (base_url or os.environ.get("GROQ_BASE_URL", DEFAULT_BASE)).rstrip("/")

    def complete(self, request: ChatRequest) -> ChatResponse:
        payload = {
            "model": self.model,
            "messages": [message.model_dump() for message in request.messages],
            "temperature": request.temperature,
            "max_tokens": request.max_tokens,
        }
        try:
            response = httpx.post(
                f"{self.base_url}/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json=payload,
                timeout=60.0,
            )
        except httpx.HTTPError as exc:
            raise ProviderError(f"groq request failed: {exc}") from exc
        if response.status_code != 200:
            raise ProviderError(f"groq {response.status_code}: {response.text[:200]}")
        data = response.json()
        content = data["choices"][0]["message"]["content"] or ""
        usage = data.get("usage", {})
        return ChatResponse(
            content=content,
            model=self.model,
            input_tokens=int(usage.get("prompt_tokens", 0)),
            output_tokens=int(usage.get("completion_tokens", 0)),
        )
