"""What each backend sends to OpenAI: GPT-6 Luna reasons by default, and then refuses ``temperature`` and tools (ADR-157)."""

import asyncio
import json

import pytest

from src.adapters.llm.adk_provider import build_adk_model
from src.adapters.llm.langchain_provider import build_chat_model
from src.adapters.llm.openai_provider import OpenAIProvider
from src.config import Settings
from src.domain.models import ChatMessage

httpx, openai = pytest.importorskip("httpx"), pytest.importorskip("openai")
_TOOL = {"type": "function", "function": {"name": "damage_calc", "description": "Calculate damage",
                                          "parameters": {"type": "object", "properties": {}}}}


def _settings(model: str) -> Settings:
    return Settings(openai_api_key="offline-not-a-key", openai_model=model)


class _Wire:
    """Answers offline and keeps the path and the body of every request."""

    def __init__(self, model: str) -> None:
        self.model, self.sent = model, list[tuple[str, dict]]()

    def __call__(self, request):
        self.sent.append((request.url.path, json.loads(request.content)))
        return httpx.Response(200, json={
            "id": "offline", "object": "chat.completion", "created": 0, "model": self.model,
            "choices": [{"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": "{}"}}],
            "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2}})


def _native(model: str, wire: _Wire) -> None:
    provider = OpenAIProvider("offline-not-a-key", model)
    provider._client = openai.OpenAI(api_key="offline-not-a-key", http_client=httpx.Client(transport=httpx.MockTransport(wire)))
    provider.complete(system="s", messages=[ChatMessage(role="user", content="q")], temperature=0.0, json_mode=True)


def _langchain(model: str, wire: _Wire) -> None:
    pytest.importorskip("langchain_openai")
    chat = build_chat_model("openai", _settings(model))
    chat.client = openai.OpenAI(api_key="offline-not-a-key", http_client=httpx.Client(transport=httpx.MockTransport(wire))).chat.completions
    chat.bind_tools([_TOOL]).invoke("q")


def _adk(model: str, wire: _Wire) -> None:
    pytest.importorskip("google.adk.models.lite_llm")
    litellm = pytest.importorskip("litellm")
    built = build_adk_model("openai", _settings(model))

    async def run() -> None:
        async with httpx.AsyncClient(transport=httpx.MockTransport(wire)) as http:
            client = openai.AsyncOpenAI(api_key="offline-not-a-key", http_client=http)
            await litellm.acompletion(model=built.model, messages=[{"role": "user", "content": "q"}], tools=[_TOOL], temperature=0.2,
                                      client=client, **built._additional_args)

    asyncio.run(run())


@pytest.mark.parametrize("send", [_native, _langchain, _adk])
@pytest.mark.parametrize(("model", "effort"), [("gpt-6-luna", "none"), ("gpt-4o-mini", None)])
def test_reasoning_is_off_so_temperature_and_tools_are_accepted(monkeypatch, send, model, effort) -> None:
    monkeypatch.setenv("LITELLM_LOCAL_MODEL_COST_MAP", "True")
    monkeypatch.setenv("OPENAI_API_KEY", "offline-not-a-key")
    wire = _Wire(model)
    send(model, wire)
    [(path, body)] = wire.sent
    assert path.endswith("/chat/completions") and body["model"] == model and "temperature" in body
    assert body.get("reasoning_effort") == effort


def test_the_default_is_not_a_model_openai_shuts_down(monkeypatch) -> None:
    monkeypatch.delenv("PROFESSORVGC_OPENAI_MODEL", raising=False)
    assert Settings(_env_file=None).openai_model == "gpt-6-luna"
