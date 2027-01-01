"""Google Gemini LLM provider adapter (bring-your-own-key)."""

from __future__ import annotations

import logging
import math
import time
from dataclasses import dataclass
from typing import Any, Sequence

from src.adapters.llm.base import require_modern_gemini_model
from src.domain.exceptions import ConfigurationError, LLMProviderError
from src.domain.models import ChatMessage
from src.domain.telemetry import record_llm_call

_LOGGER = logging.getLogger(__name__)


@dataclass
class _CallTrace:
    """What one ``complete`` call did, for telemetry: attempts made and the last response."""

    attempts: int = 0
    response: Any = None


def _tokens(response: Any) -> tuple[int | None, int | None]:
    """Prompt and output tokens (thinking included) from either Gemini SDK's usage metadata."""
    usage = getattr(response, "usage_metadata", None)
    if usage is None:
        return None, None
    output = [getattr(usage, name, None) for name in ("candidates_token_count", "thoughts_token_count")]
    counted = [value for value in output if isinstance(value, int)]
    prompt = getattr(usage, "prompt_token_count", None)
    return (prompt if isinstance(prompt, int) else None), (sum(counted) if counted else None)


class GeminiProvider:
    """LLM provider backed by the Google Gemini API."""

    name = "gemini"

    def __init__(self, api_key: str | None, model: str = "gemini-3.5-flash", *,
                 timeout_seconds: float = 90.0, total_timeout_seconds: float = 180.0,
                 thinking_level: str | None = None) -> None:
        if not api_key:
            raise ConfigurationError("Gemini API key is required (PROFESSORVGC_GEMINI_API_KEY)")
        require_modern_gemini_model(model)
        if any(not math.isfinite(value) or value <= 0 for value in (timeout_seconds, total_timeout_seconds)):
            raise ConfigurationError("Gemini request and total timeouts must be finite positive seconds")
        self._model_name = model
        self._timeout_seconds = timeout_seconds
        self._total_timeout_seconds = total_timeout_seconds
        if thinking_level not in (None, "low", "medium"):
            raise ConfigurationError("Gemini thinking level must be low or medium.")
        self._thinking_level = thinking_level
        if thinking_level is not None:
            # The older google-generativeai SDK has no thinking_level field.
            from google import genai as genai_client

            self._client = genai_client.Client(api_key=api_key)
            return
        try:
            import google.generativeai as genai  # noqa: PLC0415 - lazy optional dep
        except ImportError as exc:  # pragma: no cover - env dependent
            raise ConfigurationError(
                "The 'google-generativeai' package is not installed. "
                "Run: pip install google-generativeai"
            ) from exc
        # The SDK's stubs don't re-export these public names.
        genai.configure(api_key=api_key)  # type: ignore[attr-defined]
        self._genai = genai

    def complete(
        self,
        *,
        system: str,
        messages: Sequence[ChatMessage],
        temperature: float = 0.2,
        json_mode: bool = False,
    ) -> str:
        trace, started, ok = _CallTrace(), time.perf_counter(), False
        try:
            if getattr(self, "_thinking_level", None) is not None:
                text = self._complete_with_thinking(system=system, messages=messages,
                                                    temperature=temperature, json_mode=json_mode, trace=trace)
            else:
                text = self._complete_legacy(system=system, messages=messages, temperature=temperature,
                                             json_mode=json_mode, trace=trace)
            ok = True
            return text
        finally:
            input_tokens, output_tokens = _tokens(trace.response)
            record_llm_call(backend="native", model=self._model_name, input_tokens=input_tokens,
                            output_tokens=output_tokens, seconds=time.perf_counter() - started,
                            attempts=max(trace.attempts, 1), ok=ok)

    def _complete_legacy(
        self, *, system: str, messages: Sequence[ChatMessage], temperature: float, json_mode: bool,
        trace: _CallTrace,
    ) -> str:
        generation_config: dict[str, object] = {"temperature": temperature}
        if json_mode:
            generation_config["response_mime_type"] = "application/json"
        try:
            from google.api_core.exceptions import (  # noqa: PLC0415 - lazy optional dep
                DeadlineExceeded,
                InternalServerError,
                ServiceUnavailable,
            )
            from google.generativeai.types import (
                RequestOptions,  # noqa: PLC0415 - lazy optional dep
            )
        except ImportError as exc:  # pragma: no cover - optional dependency boundary
            raise ConfigurationError("The Gemini SDK dependencies are not installed") from exc
        attempts = 0
        deadline = time.monotonic() + self._total_timeout_seconds
        try:
            model = self._genai.GenerativeModel(  # type: ignore[attr-defined]
                model_name=self._model_name,
                system_instruction=system,
                generation_config=generation_config,  # type: ignore[arg-type]
            )
            history = [
                {
                    "role": "model" if m.role == "assistant" else "user",
                    "parts": [m.content],
                }
                for m in messages
            ]
            last_failure: Exception | None = None
            for attempt in range(3):
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise TimeoutError("Local Gemini completion budget exhausted") from last_failure
                attempts += 1
                trace.attempts = attempts
                try:
                    # Own the retry budget instead of nesting the SDK's defaults.
                    response = model.generate_content(
                        history, request_options=RequestOptions(
                            retry=None, timeout=min(self._timeout_seconds, remaining)),
                    )
                    trace.response = response
                    if time.monotonic() >= deadline:
                        raise TimeoutError("Local Gemini completion budget exhausted")
                    break
                except (InternalServerError, ServiceUnavailable, DeadlineExceeded) as exc:
                    last_failure = exc
                    _LOGGER.warning("Gemini transient failure: model=%s attempt=%s error=%s",
                                    self._model_name, attempts, type(exc).__name__)
                    if attempt == 2:
                        raise
                    remaining = deadline - time.monotonic()
                    delay = 2 ** attempt
                    if remaining <= delay:
                        raise TimeoutError("Local Gemini completion budget exhausted") from exc
                    time.sleep(delay)
        except (DeadlineExceeded, TimeoutError) as exc:
            raise LLMProviderError(
                f"Gemini request timed out (model={self._model_name}, attempts={attempts}, "
                f"total budget={self._total_timeout_seconds:g}s). "
                "The provider did not complete within the configured deadline. Try again later."
            ) from exc
        except Exception as exc:  # noqa: BLE001 - SDK raises many concrete types
            raise LLMProviderError(f"Gemini request failed: {exc}") from exc
        text = getattr(response, "text", None)
        if not text:
            raise LLMProviderError("Gemini returned an empty completion")
        return str(text)

    def _complete_with_thinking(
        self, *, system: str, messages: Sequence[ChatMessage], temperature: float,
        json_mode: bool, trace: _CallTrace,
    ) -> str:
        """Use the current SDK for request-local BO3 thinking control."""
        from google.genai import errors, types
        from httpx import TimeoutException

        level = self._thinking_level
        assert level is not None
        contents = [types.Content(role="model" if message.role == "assistant" else "user",
                                  parts=[types.Part.from_text(text=message.content)])
                    for message in messages]
        deadline = time.monotonic() + self._total_timeout_seconds
        attempts = 0
        try:
            for attempt in range(3):
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise TimeoutError("Local Gemini completion budget exhausted")
                attempts += 1
                trace.attempts = attempts
                config = types.GenerateContentConfig(
                    system_instruction=system, temperature=temperature,
                    response_mime_type="application/json" if json_mode else None,
                    thinking_config=types.ThinkingConfig(
                        thinking_level=types.ThinkingLevel.LOW if level == "low" else types.ThinkingLevel.MEDIUM),
                    http_options=types.HttpOptions(timeout=max(1, int(min(self._timeout_seconds, remaining) * 1000)),
                                                   retry_options=types.HttpRetryOptions(attempts=1)),
                )
                try:
                    response = self._client.models.generate_content(
                        model=self._model_name, contents=contents, config=config)
                    trace.response = response
                    if time.monotonic() >= deadline:
                        raise TimeoutError("Local Gemini completion budget exhausted")
                    if not response.text:
                        raise LLMProviderError("Gemini returned an empty completion")
                    return str(response.text)
                except (errors.ServerError, TimeoutException) as exc:
                    _LOGGER.warning("Gemini transient failure: model=%s attempt=%s error=%s",
                                    self._model_name, attempts, type(exc).__name__)
                    if attempt == 2:
                        raise
                    delay = 2 ** attempt
                    if deadline - time.monotonic() <= delay:
                        raise TimeoutError("Local Gemini completion budget exhausted") from exc
                    time.sleep(delay)
        except (TimeoutError, TimeoutException) as exc:
            raise LLMProviderError(
                f"Gemini request timed out (model={self._model_name}, attempts={attempts}, "
                f"total budget={self._total_timeout_seconds:g}s). "
                "The provider did not complete within the configured deadline. Try again later."
            ) from exc
        except LLMProviderError:
            raise
        except Exception as exc:
            raise LLMProviderError(f"Gemini request failed: {exc}") from exc
        raise LLMProviderError("Gemini request failed: no response")
