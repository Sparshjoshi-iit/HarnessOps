"""Provider adapters: a deterministic fake and a failing provider for tests."""

from typing import Protocol

from harnessops.gateway.models import ChatRequest, ChatResponse


class ProviderError(Exception):
    """A provider failed to produce a response."""


class Provider(Protocol):
    name: str

    def complete(self, request: ChatRequest) -> ChatResponse: ...


class FakeProvider:
    """Deterministic scripted provider; makes no real model call and costs nothing."""

    name = "fake"

    def __init__(self) -> None:
        self.calls = 0

    def complete(self, request: ChatRequest) -> ChatResponse:
        self.calls += 1
        last = request.messages[-1].content if request.messages else ""
        content = f"echo:{last}"
        input_tokens = max(1, sum(len(message.content) for message in request.messages))
        return ChatResponse(
            content=content,
            model=request.model,
            input_tokens=input_tokens,
            output_tokens=len(content),
        )


class FailingProvider:
    """Always fails; used to exercise circuit breaking and fallback."""

    name = "failing"

    def complete(self, request: ChatRequest) -> ChatResponse:
        raise ProviderError("provider down")
