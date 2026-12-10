from harnessops.gateway.groq_provider import GroqProvider
from harnessops.gateway.models import ChatRequest, Message


class _Response:
    status_code = 200

    def json(self) -> dict[str, object]:
        return {
            "choices": [{"message": {"content": "OK"}}],
            "usage": {"prompt_tokens": 3, "completion_tokens": 1},
        }


def test_groq_provider_parses_response(monkeypatch: object) -> None:
    monkeypatch.setattr(  # type: ignore[attr-defined]
        "harnessops.gateway.groq_provider.httpx.post",
        lambda *args, **kwargs: _Response(),
    )
    provider = GroqProvider(api_key="test", model="test-model")
    response = provider.complete(
        ChatRequest(model="test-model", messages=[Message(role="user", content="hi")])
    )
    assert response.content == "OK"
    assert response.input_tokens == 3
    assert response.output_tokens == 1
