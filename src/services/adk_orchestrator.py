"""Google ADK orchestration backend (the default ``AnalysisPipeline``).

A schema-constrained, tool-less agent for selection (1st AI) and a bounded
tool-calling agent for explanation (2nd AI), over the shared
``GroundTruthAssembler`` and ``EvidenceTools`` — so switching backend never
changes a damage roll.

- History is rendered into the prompt (:func:`_render_history`), like the
  other backends; each turn runs on a fresh, disposable ADK session.
- Selection uses ``output_schema``, then the same ``selection_logic``
  parse/sanitize as every backend.
"""

from __future__ import annotations

import asyncio
import time
import json
import uuid
from contextlib import nullcontext
from typing import TYPE_CHECKING, Any, Sequence

from pydantic import BaseModel, Field

from src.domain.exceptions import LLMProviderError
from src.domain.interfaces import ConversationMemory, LogParser, PromptRepository
from src.domain.models import (
    AgentToolInvocation,
    AnalysisEvidence,
    AnalysisRequest,
    AnalysisResult,
    ChatMessage,
    GameState,
    SelectionPlan,
)
from src.services.battle_context import candidate_species, outcome_summary, rosters
from src.services.bo3_review_telemetry import current_review
from src.domain.telemetry import llm_stage, record_llm_call, recording
from src.services.evidence_prefetch import prefetch_during_selection
from src.services.explanation import (
    MODEL_MODES,
    build_explanation_input,
    explanation_system_prompt,
    explanation_tools,
)
from src.services.ground_truth import (
    GroundTruthAssembler,
    build_result,
    in_context,
    load_champions_history,
    remember_turn,
)
from src.services.selection_logic import (
    build_selection_input,
    parse_selection,
    sanitize_plan,
)

if TYPE_CHECKING:
    # google-adk is imported lazily so this module loads without it.
    from google.adk.models import BaseLlm

_APP_NAME = "professorvgc"
_USER_ID = "professorvgc-user"


class _SelectionOutput(BaseModel):
    """JSON shape requested from the selection agent via ``output_schema``.

    Deliberately ``list[list[str]]`` rather than ``list[tuple[str, str]]``
    for ``matchups`` — a tuple has no native JSON-Schema representation, and
    ``selection_logic.plan_from_payload`` turns each pair into a ``Matchup``.
    """

    focus_species: list[str] = Field(default_factory=list)
    matchups: list[list[str]] = Field(default_factory=list)
    rationale: str = ""


def _render_history(history: Sequence[ChatMessage]) -> str:
    """Render prior turns as plain text (see module docstring for why)."""
    if not history:
        return ""
    lines = ["Conversation so far:"]
    for message in history:
        speaker = {"user": "User", "assistant": "Assistant"}.get(message.role, message.role)
        lines.append(f"{speaker}: {message.content}")
    return "\n".join(lines) + "\n\n"


def _final_text(event: Any) -> str:
    if not event.content or not event.content.parts:
        return ""
    return "".join(part.text for part in event.content.parts if getattr(part, "text", None))


def _extract_tool_invocations(events: Sequence[Any]) -> list[AgentToolInvocation]:
    """The tool calls in an ADK event trace, for the UI (ADR-028).

    Responses pair with calls by id, else (ids are optional in ADK) with the
    oldest unmatched call of the same tool."""
    calls_by_id: dict[str, dict[str, Any]] = {}
    unmatched: list[dict[str, Any]] = []
    for event in events:
        for call in event.get_function_calls():
            entry = {"tool": call.name, "arguments": dict(call.args or {})}
            call_id = getattr(call, "id", None)
            if call_id:
                calls_by_id[call_id] = entry
            else:
                unmatched.append(entry)

    invocations: list[AgentToolInvocation] = []
    for event in events:
        for response in event.get_function_responses():
            response_id = getattr(response, "id", None)
            request = calls_by_id.pop(response_id, None) if response_id else None
            if request is None:
                request = next((e for e in unmatched if e["tool"] == response.name), None)
                if request is not None:
                    unmatched.remove(request)
            if request is None:
                request = {"tool": response.name or "unknown", "arguments": {}}

            payload: dict[str, Any] = dict(response.response or {})
            # Some ADK/LiteLLM paths wrap the tool's dict as {"result": {...}}.
            if set(payload.keys()) == {"result"} and isinstance(payload["result"], dict):
                payload = payload["result"]
            ok = bool(payload.get("ok", True))
            summary = (
                str(payload.get("error", ""))
                if not ok
                else json.dumps({k: v for k, v in payload.items() if k != "ok"})
            )
            invocations.append(
                AgentToolInvocation(
                    tool=request["tool"],
                    arguments=request["arguments"],
                    ok=ok,
                    summary=summary[:200],
                )
            )
    return invocations


class AdkAnalysisOrchestrator:
    """AnalysisPipeline implemented with Google ADK: a schema-constrained,
    tool-less ``LlmAgent`` for selection (1st AI), a bounded tool-calling
    ``LlmAgent`` for explanation (2nd AI)."""

    def __init__(
        self,
        *,
        parser: LogParser,
        model: "str | BaseLlm",
        evidence: GroundTruthAssembler,
        memory: ConversationMemory,
        prompts: PromptRepository,
        tools: Sequence[Any] = (),
        provider_name: str = "adk",
        max_matchups: int = 6,
        agent_max_llm_calls: int = 20,
        agent_timeout_seconds: float = 180.0,
        thinking_level: str | None = None,
    ) -> None:
        from google.adk.agents import Agent
        from google.adk.runners import Runner
        from google.adk.sessions import InMemorySessionService

        self._parser = parser
        self._evidence = evidence
        self._memory = memory
        self._provider_name = provider_name
        self._max_matchups = max_matchups
        # Bound on the explanation agent's tool loop (RunConfig.max_llm_calls);
        # complex multi-turn questions needed more than 10.
        self._agent_max_llm_calls = agent_max_llm_calls
        # Wall-clock bound per turn: agent loops have stalled for 30+ min
        # without raising.
        self._agent_timeout_seconds = agent_timeout_seconds

        self._session_service = InMemorySessionService()

        self._selection_system = prompts.get("selection_system")
        if thinking_level is not None:
            from google.genai import types

            generation_config = types.GenerateContentConfig(
                thinking_config=types.ThinkingConfig(
                    thinking_level=types.ThinkingLevel.LOW if thinking_level == "low" else
                                   types.ThinkingLevel.MEDIUM))
        else:
            generation_config = None

        # Keyed by invocation: ADK passes a different context object before and after the same call.
        started_at: dict[str, float] = {}
        model_name = str(getattr(model, "model", model))

        def before_model(context: Any, _request: Any) -> None:
            started_at[str(getattr(context, "invocation_id", id(context)))] = time.perf_counter()
            if profile := current_review():
                profile.start_model("adk-model")

        def after_model(context: Any, response: Any) -> None:
            started = started_at.pop(str(getattr(context, "invocation_id", id(context))), None)
            usage = getattr(response, "usage_metadata", None)
            output = [value for value in (getattr(usage, "candidates_token_count", None),
                                          getattr(usage, "thoughts_token_count", None)) if isinstance(value, int)]
            prompt = getattr(usage, "prompt_token_count", None)
            record_llm_call(backend="adk", model=model_name, input_tokens=prompt if isinstance(prompt, int) else None,
                            output_tokens=sum(output) if output else None,
                            seconds=time.perf_counter() - started if started is not None else None,
                            ok=getattr(response, "error_code", None) is None)
            if profile := current_review():
                profile.end_model("adk-model")

        def before_tool(tool: Any, _arguments: Any, context: Any) -> None:
            if profile := current_review():
                profile.start_tool(f"adk-tool:{id(context)}", str(tool.name))

        def after_tool(_tool: Any, _arguments: Any, context: Any, _response: Any) -> None:
            if profile := current_review():
                profile.end_tool(f"adk-tool:{id(context)}")

        self._selection_agent = Agent(
            name="professorvgc_selection",
            model=model,
            instruction=self._selection_system,
            output_schema=_SelectionOutput,
            generate_content_config=generation_config,
            before_model_callback=before_model,
            after_model_callback=after_model,
        )
        self._selection_runner = Runner(
            agent=self._selection_agent,
            app_name=_APP_NAME,
            session_service=self._session_service,
        )

        self._explanation_agents = {mode: Agent(
            name="professorvgc_explanation",
            model=model,
            instruction=explanation_system_prompt(prompts, mode, tools=True),
            tools=explanation_tools(mode, tools),
            generate_content_config=generation_config,
            before_model_callback=before_model,
            after_model_callback=after_model,
            before_tool_callback=before_tool,
            after_tool_callback=after_tool,
        ) for mode in MODEL_MODES}
        self._explanation_runners = {mode: Runner(
            agent=agent,
            app_name=_APP_NAME,
            session_service=self._session_service,
        ) for mode, agent in self._explanation_agents.items()}

    async def _run_agent(self, runner: Any, message_text: str) -> tuple[str, list[Any]]:
        """Run one agent turn on a fresh session; return the final text and
        the event trace."""
        from google.adk.agents.run_config import RunConfig
        from google.genai import types

        session_id = uuid.uuid4().hex
        await self._session_service.create_session(
            app_name=_APP_NAME, user_id=_USER_ID, session_id=session_id
        )
        content = types.Content(role="user", parts=[types.Part(text=message_text)])
        run_config = RunConfig(max_llm_calls=self._agent_max_llm_calls)

        events: list[Any] = []
        final_text = ""
        async for event in runner.run_async(
            user_id=_USER_ID,
            session_id=session_id,
            new_message=content,
            run_config=run_config,
        ):
            events.append(event)
            if event.is_final_response():
                text = _final_text(event)
                if text:
                    final_text = text
        if not final_text:
            # An exhausted max_llm_calls just stops the event stream; fail
            # loud instead of returning a blank answer.
            raise LLMProviderError(
                f"The agent turn ended without producing a final answer after "
                f"{len(events)} events (run_config.max_llm_calls="
                f"{self._agent_max_llm_calls}) — likely a question complex "
                "enough that the agent's tool-calling budget ran out before "
                "it synthesized a response, not a single failed call. Try "
                "asking a narrower question, or increase agent_max_llm_calls."
            )
        return final_text, events

    def _run_agent_bounded(self, runner: Any, message_text: str) -> tuple[str, list[Any]]:
        """One agent turn with a wall-clock ceiling.

        ``asyncio.wait_for`` really cancels the coroutine (aborting the HTTP
        request); a timed-out thread would keep running against the shared
        Runner/session service.
        """
        try:
            return asyncio.run(
                asyncio.wait_for(
                    self._run_agent(runner, message_text),
                    timeout=self._agent_timeout_seconds,
                )
            )
        except (TimeoutError, asyncio.TimeoutError) as exc:
            raise LLMProviderError(
                f"The agent turn exceeded its {self._agent_timeout_seconds:.0f}s "
                "budget (no further response arrived — likely a stuck "
                "tool-calling loop or a slow provider, not a single failed "
                "call). Try again; if it keeps happening, the provider may "
                "be degraded."
            ) from exc

    def analyze(self, request: AnalysisRequest) -> AnalysisResult:
        with recording():  # model-call telemetry for this analysis (ADR-127); build_result reads it
            return self._analyze(request)

    def _analyze(self, request: AnalysisRequest) -> AnalysisResult:
        profile = current_review()
        history = load_champions_history(self._memory, request.session_id)
        with profile.stage("selection") if profile else nullcontext():
            game_state = self._evidence.prepare(self._parser, request)
            asked = in_context(request, history, game_state)
        with prefetch_during_selection(self._evidence, asked, game_state) as pending:
            with profile.stage("selection") if profile else nullcontext(), llm_stage("selection"):
                selection = (self._evidence.selection_without_model(asked, game_state)
                             or self._select(asked, game_state, history))
            with profile.stage("evidence") if profile else nullcontext():
                prefetched = pending.result() if pending is not None else None
                evidence = self._evidence.assemble(
                    request=asked, game_state=game_state, selection=selection,
                    history=history, prefetched=prefetched)
        tool_calls: list[AgentToolInvocation] = []

        def explain(correction: str) -> str:
            answer, calls = self._explain(asked, history, evidence, correction)
            tool_calls.extend(calls)
            return answer

        with profile.stage("explanation") if profile else nullcontext():
            answer, warnings = self._evidence.explain_within_regulation(explain, evidence, game_state)
        remember_turn(self._memory, request, answer)
        return build_result(
            request=request,
            evidence=evidence,
            answer=answer,
            provider=self._provider_name,
            agent_tool_calls=tool_calls,
            regulation_warnings=warnings,
            understood=asked.question,
        )

    def _explain(
        self,
        request: AnalysisRequest,
        history: Sequence[ChatMessage],
        evidence: AnalysisEvidence,
        correction: str,
    ) -> tuple[str, list[AgentToolInvocation]]:
        message_text = _render_history(history) + build_explanation_input(
            request.question, evidence, correction
        )
        # Wrap raw SDK failures in the typed error the UI renders (ADR-011);
        # tool failures never get here (they return {"ok": False}).
        try:
            answer, events = self._run_agent_bounded(self._explanation_runners[evidence.mode], message_text)
        except LLMProviderError:
            raise  # already the typed error _run_agent_bounded raises on timeout — don't re-wrap it
        except Exception as exc:  # noqa: BLE001 - many SDK exception types
            raise LLMProviderError(
                f"The explanation model call failed ({request.provider}): {exc}"
            ) from exc
        return answer, _extract_tool_invocations(events)

    def _select(
        self,
        request: AnalysisRequest,
        game_state: GameState,
        history: Sequence[ChatMessage],
    ) -> SelectionPlan:
        species = candidate_species(game_state)
        sides = rosters(game_state)
        message_text = _render_history(history) + build_selection_input(
            game_state.format_id,
            sides,
            request.question,
            outcome_summary(game_state),
        )
        try:
            raw, _events = self._run_agent_bounded(self._selection_runner, message_text)
        except Exception:  # noqa: BLE001 - model failure (including a timeout) -> deterministic fallback
            raw = "{}"
        plan = parse_selection(raw, species, sides)
        return sanitize_plan(plan, species, self._max_matchups, sides)
