"""OpenAI LLM provider adapter (bring-your-own-key)."""

from __future__ import annotations

import time
from typing import TYPE_CHECKING, Sequence

from src.adapters.llm.base import openai_reasoning, to_role_dicts
from src.domain.exceptions import ConfigurationError, LLMProviderError
from src.domain.models import ChatMessage
from src.domain.telemetry import record_llm_call

if TYPE_CHECKING:
    from openai.types.chat import ChatCompletion


class OpenAIProvider:
    """LLM provider backed by the OpenAI Chat Completions API."""

    name = "openai"

    def __init__(self, api_key: str | None, model: str = "gpt-6-luna") -> None:
        if not api_key:
            raise ConfigurationError("OpenAI API key is required (PROFESSORVGC_OPENAI_API_KEY)")
        self._model = model
        try:
            from openai import OpenAI  # noqa: PLC0415 - lazy optional dependency
        except ImportError as exc:  # pragma: no cover - env dependent
            raise ConfigurationError(
                "The 'openai' package is not installed. Run: pip install openai"
            ) from exc
        self._client = OpenAI(api_key=api_key)

    def complete(
        self,
        *,
        system: str,
        messages: Sequence[ChatMessage],
        temperature: float = 0.2,
        json_mode: bool = False,
    ) -> str:
        payload = [{"role": "system", "content": system}, *to_role_dicts(messages)]
        kwargs: dict[str, object] = {
            "model": self._model,
            "messages": payload,
            "temperature": temperature,
            **openai_reasoning(self._model),
        }
        if json_mode:
            kwargs["response_format"] = {"type": "json_object"}
        started = time.perf_counter()
        try:
            # The `create` overloads can't resolve **kwargs; the annotation restores typing.
            response: ChatCompletion = self._client.chat.completions.create(**kwargs)  # type: ignore[call-overload]
        except Exception as exc:  # noqa: BLE001 - SDK raises many concrete types
            record_llm_call(backend="native", model=self._model, input_tokens=None, output_tokens=None,
                            seconds=time.perf_counter() - started, ok=False)
            raise LLMProviderError(f"OpenAI request failed: {exc}") from exc
        usage = response.usage
        record_llm_call(backend="native", model=self._model,
                        input_tokens=usage.prompt_tokens if usage else None,
                        output_tokens=usage.completion_tokens if usage else None,
                        seconds=time.perf_counter() - started)
        content = response.choices[0].message.content
        if content is None:
            raise LLMProviderError("OpenAI returned an empty completion")
        return content
