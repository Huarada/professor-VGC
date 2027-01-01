"""Model-call telemetry for one analysis: stage, tokens, time and attempts, never content (P2, ADR-127).

Adapters report each model call with :func:`record_llm_call`; services label the current stage with :func:`llm_stage` and
open one ledger per analysis with :func:`recording`. Without an open ledger nothing is kept. A record holds counts and
names only: no prompt, message, tool argument, answer or player data.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from threading import Lock

from pydantic import BaseModel, ConfigDict, Field


class LLMCall(BaseModel):
    """One model call. Token counts are None when the provider did not report them."""

    model_config = ConfigDict(frozen=True)

    stage: str
    backend: str
    model: str
    input_tokens: int | None = Field(default=None, ge=0)
    output_tokens: int | None = Field(default=None, ge=0)
    seconds: float | None = Field(default=None, ge=0)
    attempts: int = Field(default=1, ge=1)
    ok: bool = True


class UsageLedger:
    """The model calls of one analysis; safe to fill from callback threads."""

    def __init__(self) -> None:
        self._lock = Lock()
        self._calls: list[LLMCall] = []

    def add(self, call: LLMCall) -> None:
        with self._lock:
            self._calls.append(call)

    @property
    def calls(self) -> tuple[LLMCall, ...]:
        with self._lock:
            return tuple(self._calls)


_LEDGER: ContextVar[UsageLedger | None] = ContextVar("llm_usage_ledger", default=None)
_STAGE: ContextVar[str] = ContextVar("llm_stage", default="other")


@contextmanager
def recording() -> Iterator[UsageLedger]:
    """Open a ledger for the model calls made inside this block (and in tasks that copy its context)."""
    ledger = UsageLedger()
    token = _LEDGER.set(ledger)
    try:
        yield ledger
    finally:
        _LEDGER.reset(token)


@contextmanager
def llm_stage(name: str) -> Iterator[None]:
    """Label the model calls made inside this block, e.g. "selection" or "fact_choice"."""
    token = _STAGE.set(name)
    try:
        yield
    finally:
        _STAGE.reset(token)


def current_calls() -> tuple[LLMCall, ...]:
    """The calls recorded so far in the open ledger; empty when none is open."""
    ledger = _LEDGER.get()
    return ledger.calls if ledger is not None else ()


def record_llm_call(*, backend: str, model: str, input_tokens: int | None, output_tokens: int | None,
                    seconds: float | None, attempts: int = 1, ok: bool = True) -> None:
    """Keep one call in the open ledger, under the current stage. Does nothing when no ledger is open."""
    ledger = _LEDGER.get()
    if ledger is not None:
        ledger.add(LLMCall(stage=_STAGE.get(), backend=backend, model=model, input_tokens=input_tokens,
                           output_tokens=output_tokens, seconds=seconds, attempts=attempts, ok=ok))
