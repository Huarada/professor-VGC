"""Analysis orchestrator (native backend) — one implementation of the pipeline.

Depends ONLY on domain Protocols and the shared
:class:`~src.services.ground_truth.GroundTruthAssembler`. Satisfies the
:class:`~src.domain.interfaces.AnalysisPipeline` port, so it is interchangeable
with the LangChain and Google ADK orchestrators.
"""

from __future__ import annotations

from src.domain.telemetry import llm_stage, recording

from typing import Sequence

from src.domain.interfaces import (
    ConversationMemory,
    LLMProvider,
    LogParser,
    PromptRepository,
    SelectionStrategy,
)
from src.domain.models import (
    AnalysisEvidence,
    AnalysisRequest,
    AnalysisResult,
    ChatMessage,
)
from src.services.evidence_prefetch import prefetch_during_selection
from src.services.explanation import build_explanation_input, expects_json, explanation_system_prompt
from src.services.ground_truth import (
    GroundTruthAssembler,
    build_result,
    in_context,
    load_champions_history,
    remember_turn,
)


class AnalysisService:
    """Orchestrates parse -> select -> evidence -> explain (native)."""

    def __init__(
        self,
        *,
        parser: LogParser,
        selector: SelectionStrategy,
        evidence: GroundTruthAssembler,
        llm: LLMProvider,
        memory: ConversationMemory,
        prompts: PromptRepository,
    ) -> None:
        self._parser = parser
        self._selector = selector
        self._evidence = evidence
        self._llm = llm
        self._memory = memory
        self._prompts = prompts

    def analyze(self, request: AnalysisRequest) -> AnalysisResult:
        """Run one full analysis turn and return the UI DTO."""
        with recording():  # model-call telemetry for this analysis (ADR-127); build_result reads it
            return self._analyze(request)

    def _analyze(self, request: AnalysisRequest) -> AnalysisResult:
        history = load_champions_history(self._memory, request.session_id)
        game_state = self._evidence.prepare(self._parser, request)
        asked = in_context(request, history, game_state)
        with prefetch_during_selection(self._evidence, asked, game_state) as pending:
            with llm_stage("selection"):
                selection = self._evidence.selection_without_model(asked, game_state) or self._selector.select(
                    request=asked, game_state=game_state, history=history
                )
            prefetched = pending.result() if pending is not None else None
            evidence = self._evidence.assemble(
                request=asked, game_state=game_state, selection=selection,
                history=history, prefetched=prefetched,
            )
        answer, warnings = self._evidence.explain_within_regulation(
            lambda correction: self._explain(asked, history, evidence, correction),
            evidence, game_state,
        )
        remember_turn(self._memory, request, answer)
        return build_result(
            request=request,
            evidence=evidence,
            answer=answer,
            provider=getattr(self._llm, "name", request.provider),
            regulation_warnings=warnings,
            understood=asked.question,
        )

    def _explain(
        self,
        request: AnalysisRequest,
        history: Sequence[ChatMessage],
        evidence: AnalysisEvidence,
        correction: str = "",
    ) -> str:
        user_turn = ChatMessage(
            role="user",
            content=build_explanation_input(request.question, evidence, correction),
        )
        return self._llm.complete(
            system=explanation_system_prompt(self._prompts, evidence.mode),
            messages=[*history, user_turn],
            temperature=0.3,
            json_mode=expects_json(evidence),
        )
