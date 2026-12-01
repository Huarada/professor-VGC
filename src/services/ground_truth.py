"""The deterministic evidence stage shared by every backend.

Builds the ground truth once: metagame context for every in-play Pokemon,
field-aware verdicts, per-turn re-checks, Protect reads, Smogon strategy and
(on request) improvement suggestions. Backends own only how they select and
explain. Also the regulation boundary (ADR-035): one regulation per
analysis, data queried with its format only, evidence filtered to its legal
Pokemon, and the answer checked before it is returned.
"""

from __future__ import annotations

import json
import logging
from typing import Any, Callable, Sequence

from src.domain.bo3_inference.narration import (
    UNVALIDATED_INVESTMENT_NOTICE,
    coaching_context,
    contains_numerical_attributes,
    contains_numerical_investment,
    contains_speculative_original_spread,
)
from src.domain.champions import (
    clean_champions_knowledge,
    forbidden_references,
    require_champions_format,
    validate_champions_input,
)
from src.domain.exceptions import UnsupportedRulesError
from src.domain.interfaces import (
    CalcEngineAdapter,
    ConversationMemory,
    LogParser,
    MetaStatsProvider,
    PromptRepository,
    RegulationCatalog,
    SmogonSuggestionSource,
    StrategyKnowledgeProvider,
)
from src.domain.models import (
    AgentToolInvocation,
    AllySynergy,
    AnalysisEvidence,
    AnalysisRequest,
    AnalysisResult,
    ChatMessage,
    GameState,
    MetaContext,
    PokemonMetaSummary,
    RegulationInfo,
    SelectionPlan,
    SmogonStrategy,
)
from src.domain.narrative_claims import NarrativeClaimPlan
from src.domain.regulation import RegulationRoster, RegulationScope
from src.services.battle_context import (
    candidate_species,
    context_species,
    outcome_summary,
)
from src.services.bo3_claim_plan import prompt_claim_plan, render_claim_plan
from src.services.bo3_evidence_publication import evidence_ready
from src.services.bo3_narrative_validation import validate_draft
from src.services.bo3_prompt_context import (
    checked_bo3_message,
    compact_bo3_context,
    encode_context,
)
from src.services.concept_tracking import recurring_concepts
from src.services.evidence_prefetch import PrefetchedReviewContext
from src.services.matchup_evaluator import MatchupEvaluator, collect_strategies
from src.services.regulation_guard import RegulationGuard
from src.services.answer_checks import advice_issues, correction_note, narration_issues, without_flagged
from src.services.side_labels import label_sides, side_names
from src.services.review_answer import prompt_catalog, review_answer
from src.services.review_facts import build_review_catalog, reviews_this_game
from src.services.turning_point import asks_turning_point, find_turning_point
from src.services.wasted_actions import find_ally_synergies, find_wasted_actions
from src.services.suggestion_service import build_improvement_context, wants_suggestions
from src.services.turn_simulator import TurnReplaySimulator

_LOGGER = logging.getLogger(__name__)

class GroundTruthAssembler:
    """Builds the :class:`AnalysisEvidence` bundle for one analysis turn."""

    def __init__(
        self,
        *,
        meta_provider: MetaStatsProvider,
        calc_engine: CalcEngineAdapter,
        strategy_provider: StrategyKnowledgeProvider,
        default_gen: int = 9,
        suggestion_source: SmogonSuggestionSource | None = None,
        scope: RegulationScope | None = None,
        regulation_catalog: RegulationCatalog | None = None,
        guard: RegulationGuard | None = None,
        prefetch_enabled: bool = True,
    ) -> None:
        self._meta = meta_provider
        self._strategy = strategy_provider
        self._suggestion_source = suggestion_source
        self._evaluator = MatchupEvaluator(calc_engine, default_gen)
        self._simulator = TurnReplaySimulator(calc_engine, default_gen)
        self.scope = scope or RegulationScope()
        self._catalog = regulation_catalog
        self._guard = guard or RegulationGuard(None)
        self.prefetch_enabled = prefetch_enabled

    # -- regulation ---------------------------------------------------------- #

    def prepare(self, parser: LogParser, request: AnalysisRequest) -> GameState:
        """Parse the replay and bind its regulation before any LLM call, so a
        mismatching replay costs nothing.

        Raises:
            RegulationMismatchError: Pinned regulation and replay disagree.
        """
        game_state = parse_replay(parser, request)
        require_champions_format(game_state.format_id)
        if forbidden_references(request.question):
            raise UnsupportedRulesError("Only Pokemon Champions coaching with Mega Evolution is supported.")
        has_replay = request.replay_json is not None or request.replay_raw_text is not None
        self.scope.bind(game_state.format_id, has_replay=has_replay)
        return game_state

    def _data_format(self, game_state: GameState) -> str:
        """The one format every data source is queried with: the bound
        regulation's Bo1 format (Bo3 replays share it), else the replay's own."""
        return self.scope.format_id or game_state.format_id

    def _roster(self) -> RegulationRoster:
        if self._catalog is None or self.scope.format_id is None:
            return RegulationRoster()
        return self._catalog.roster(self.scope.format_id)

    def _regulation_info(self, roster: RegulationRoster) -> RegulationInfo | None:
        regulation = self.scope.current
        if regulation is None:
            return None
        return RegulationInfo(
            format_id=regulation.format_id,
            label=regulation.label,
            strict=self.scope.strict,
            legal_species=self._guard.legal_display_names(roster.legal) if not roster.empty else [],
        )

    # -- evidence ------------------------------------------------------------ #

    def prefetch(self, request: AnalysisRequest, game_state: GameState) -> PrefetchedReviewContext:
        """Load selection-independent metagame and strategy context for BO3."""
        data_format = self._data_format(game_state)
        roster = self._roster()
        species = tuple(context_species(game_state))
        return PrefetchedReviewContext(
            data_format=data_format, species=species, roster=roster,
            meta_context=self._load_meta(species, data_format, game_state.rating, roster),
            strategies=tuple(self._load_strategies(species, data_format, request.question, roster)),
        )

    def _load_meta(
        self, species: Sequence[str], data_format: str, rating: int | None, roster: RegulationRoster,
    ) -> MetaContext:
        context = _filter_meta(
            self._meta.build_match_context(list(species), metagame=data_format, rating=rating), roster,
        )
        return MetaContext.model_validate(clean_champions_knowledge(context.model_dump()))

    def _load_strategies(
        self, species: Sequence[str], data_format: str, question: str, roster: RegulationRoster,
    ) -> list[SmogonStrategy]:
        return [SmogonStrategy.model_validate(clean_champions_knowledge(_filter_strategy(entry, roster).model_dump()))
                for entry in collect_strategies(self._strategy, list(species), metagame=data_format, question=question)]

    def assemble(
        self,
        *,
        request: AnalysisRequest,
        game_state: GameState,
        selection: SelectionPlan,
        history: Sequence[ChatMessage],
        prefetched: PrefetchedReviewContext | None = None,
    ) -> AnalysisEvidence:
        # Metagame/Smogon context covers EVERY Pokemon in play (both sides),
        # not just the selection focus, so the AI can reason about the full game.
        context_mons = context_species(game_state, selection.focus_species)
        use_prefetched = (prefetched is not None and prefetched.species == tuple(context_mons)
                          and prefetched.data_format == self._data_format(game_state))
        data_format = prefetched.data_format if use_prefetched and prefetched else self._data_format(game_state)
        roster = prefetched.roster if use_prefetched and prefetched else self._roster()
        meta_context = (prefetched.meta_context if use_prefetched and prefetched else
                        self._load_meta(context_mons, data_format, game_state.rating, roster))
        turn_checks = self._simulator.simulate(game_state, meta_context)
        single_game = request.series_context is None  # BO1: sides are named, wasted actions and the turning point added
        protect_reads = self._simulator.build_protect_reads(turn_checks, game_state)
        turning_point = find_turning_point(game_state) if single_game else None
        wasted_actions = find_wasted_actions(game_state) if single_game else []
        ally_synergies = find_ally_synergies(game_state) if single_game else []
        evidence = AnalysisEvidence(
            selection=selection.model_copy(update={
                "rationale": clean_champions_knowledge(selection.rationale),
            }),
            meta_context=meta_context,
            verdicts=self._evaluator.evaluate(game_state, selection, meta_context),
            turn_checks=turn_checks,
            protect_reads=protect_reads,
            strategies=(list(prefetched.strategies) if use_prefetched and prefetched else
                        self._load_strategies(context_mons, data_format, request.question, roster)),
            improvement_suggestions=clean_champions_knowledge(_filter_improvements(
                self._improvements(request, selection, game_state, data_format), roster
            )),
            recurring_concepts=recurring_concepts(history, request.question),
            battle_result=outcome_summary(game_state, named_sides=single_game),
            regulation=self._regulation_info(roster),
            series_context=clean_champions_knowledge(request.series_context),
            bo3_claim_plan=request.bo3_claim_plan,
            turning_point=turning_point,
            wasted_actions=wasted_actions,
            ally_synergies=ally_synergies,
            side_names=side_names(game_state) if single_game else {},
            review_catalog=build_review_catalog(
                request.question, game_state, turn_checks, turning_point=turning_point, wasted=wasted_actions,
                synergies=ally_synergies, reads=protect_reads,
            ) if single_game and reviews_this_game(request.question) else None,
        )
        evidence_ready(evidence)
        return evidence

    def _improvements(
        self, request: AnalysisRequest, selection: SelectionPlan, game_state: GameState,
        data_format: str,
    ) -> dict[str, Any]:
        if self._suggestion_source is None or not wants_suggestions(request.question):
            return {}
        species = selection.focus_species or candidate_species(game_state)
        return build_improvement_context(self._suggestion_source, species[:6], data_format)

    # -- explanation guard ---------------------------------------------------- #

    def explain_within_regulation(
        self,
        explain: Callable[[str], str],
        evidence: AnalysisEvidence,
        game_state: GameState,
    ) -> tuple[str, list[str]]:
        """Run ``explain``; if the answer names an illegal Pokemon, retry once with a
        correction note. A BO1 answer that contradicts the log (wrong side, faint on the wrong turn) gets one more retry;
        each sentence that still contradicts it is then removed (ADR-095). Returns the answer and any remaining warnings.
        """
        if evidence.review_catalog is not None:
            return review_answer(explain, evidence.review_catalog), []  # the model's text is never printed (ADR-097)

        def checked_explain(correction: str) -> str:
            return explain_champions_only(explain, correction, bo3=evidence.series_context is not None, plan=evidence.bo3_claim_plan)

        answer, warnings = self._regulation_pass(checked_explain, checked_explain(""), evidence, game_state)
        if evidence.series_context is not None:
            return answer, warnings
        issues = narration_issues(answer, game_state) + advice_issues(answer, game_state, evidence.turn_checks)
        if not issues:
            return answer, warnings
        answer, warnings = self._regulation_pass(
            checked_explain, checked_explain(correction_note(issues)), evidence, game_state)
        remaining = narration_issues(answer, game_state) + advice_issues(answer, game_state, evidence.turn_checks)
        answer, removed, unplaced = without_flagged(answer, remaining)
        return answer, warnings + [f"Removed from the answer because it contradicts the log: {issue}" for issue in removed] + [
            f"The answer may contradict the log: {issue}" for issue in unplaced]

    def _regulation_pass(
        self, checked_explain: Callable[[str], str], answer: str, evidence: AnalysisEvidence, game_state: GameState,
    ) -> tuple[str, list[str]]:
        roster = self._roster()
        if evidence.regulation is None:
            return answer, []
        if roster.empty:
            return answer, [
                f"No usage data for {evidence.regulation.label} is loaded, so Pokemon "
                "legality could not be verified for this answer."
            ]
        in_game = game_state.involved_species()
        violations = self._guard.violations(answer, roster, in_game)
        if not violations:
            return answer, []
        answer = checked_explain(self._guard.correction_note(violations, evidence.regulation.label))
        remaining = self._guard.violations(answer, roster, in_game)
        if not remaining:
            return answer, []
        return answer, [
            f"{name} is not legal in {evidence.regulation.label} (no usage data in this "
            "regulation) but is mentioned in the answer — treat that part as unreliable."
            for name in remaining
        ]


def _filter_meta(meta: MetaContext, roster: RegulationRoster) -> MetaContext:
    """Drop threats/counters that are not legal in the regulation."""
    if roster.empty:
        return meta

    def clean(summary: PokemonMetaSummary) -> PokemonMetaSummary:
        threats = {k: v for k, v in summary.threats_winrate.items() if roster.allows(k)}
        return summary.model_copy(update={"threats_winrate": threats})

    return meta.model_copy(update={
        "pokemon_stats": {k: clean(v) for k, v in meta.pokemon_stats.items()},
        "current_tier_stats": {k: clean(v) for k, v in meta.current_tier_stats.items()},
    })


def _filter_strategy(strategy: SmogonStrategy, roster: RegulationRoster) -> SmogonStrategy:
    if roster.empty:
        return strategy
    return strategy.model_copy(update={
        "common_teammates": [t for t in strategy.common_teammates if roster.allows(t)],
    })


def _filter_improvements(improvements: dict[str, Any], roster: RegulationRoster) -> dict[str, Any]:
    if roster.empty:
        return improvements
    cleaned: dict[str, Any] = {}
    for species, entry in improvements.items():
        entry = dict(entry)
        teammates = entry.get("teammates_usage")
        if isinstance(teammates, dict):
            entry["teammates_usage"] = {k: v for k, v in teammates.items() if roster.allows(k)}
        cleaned[species] = entry
    return cleaned


def parse_replay(parser: LogParser, request: AnalysisRequest) -> GameState:
    """Parse the request's replay (JSON wins over raw text); empty state if none."""
    source = request.replay_json if request.replay_json is not None else request.replay_raw_text
    if source is None:
        return GameState()
    validate_champions_input(source)
    return parser.parse(source)


def explain_champions_only(
    explain: Callable[[str], str], correction: str = "", *, bo3: bool = False,
    plan: NarrativeClaimPlan | None = None,
) -> str:
    """Correct once; reject foreign mechanics and safely omit unvalidated BO3 prose."""
    for attempt in range(2):
        answer = explain(correction)
        draft = None
        issues: tuple[str, ...] = ()
        if bo3 and plan is not None:
            draft, issues = validate_draft(answer, plan)
            if draft is not None:
                answer = draft.analysis
        foreign = forbidden_references(answer)
        investment = bo3 and (contains_numerical_investment(answer) or contains_numerical_attributes(answer))
        speculative = bo3 and contains_speculative_original_spread(answer)
        if not foreign and not investment and not speculative and not issues:
            if plan is not None and draft is not None:
                return render_claim_plan(plan, draft.claim_ids, answer)
            return answer
        if bo3 and plan is not None:
            reasons = (*issues, *(('unsupported rules',) if foreign else ()),
                       *(('unvalidated numerical attributes',) if investment else ()),
                       *(('speculative original spread',) if speculative else ()))
            _LOGGER.warning("BO3 narrative validation attempt %s rejected: %s", attempt + 1, "; ".join(reasons))
        if attempt:
            if plan is not None:
                return render_claim_plan(plan, tuple(claim.id for claim in plan.claims), fallback=True)
            if foreign:
                raise UnsupportedRulesError("The explanation included unsupported rules. Please retry the analysis.")
            _LOGGER.warning("BO3 unvalidated stat-spread narrative omitted after the bounded correction")
            return UNVALIDATED_INVESTMENT_NOTICE
        if issues:
            correction += "\nCorrect the structured BO3 draft: " + " ".join(issues)
        if foreign:
            correction += ("\nRewrite using Pokemon Champions rules only. Mega Evolution is the "
                           "only permitted special battle mechanic. Remove all references to other games' mechanics.")
        if investment:
            correction += ("\nRemove numerical investment allocations, baseline builds and legacy EV conversions. "
                           "Champions uses native stat points: at most 32 per stat and 66 total; IVs are fixed at 31. "
                           "The deterministic tables report all numerical investment and card attributes. "
                           "Do not claim exact Speed or other attributes from assumed-set projections. "
                           "Explain uncertainty and battle adjustments in prose instead.")
        if speculative:
            correction += ("\nDo not substitute typical species spreads or likely maximized stats for unknown original values. "
                           "Declared natures/items/abilities are facts, not typical guesses. Use the trusted computed bounds; "
                           "explain unchanged intervals honestly. Keep hypothetical future team preparation clearly separate.")
    raise AssertionError("The explanation retry loop must return or raise")


def build_explanation_context(evidence: AnalysisEvidence) -> dict[str, Any]:
    """Assemble the trusted-context payload for the 2nd AI."""
    context: dict[str, Any] = {
        "battle_result": evidence.battle_result,
        "turn_by_turn_checks": [t.model_dump(mode="json") for t in evidence.turn_checks],
        "protect_reads": [p.model_dump(mode="json") for p in evidence.protect_reads],
        "meta_context": evidence.meta_context.model_dump(mode="json"),
        "deterministic_verdicts": [v.model_dump(mode="json") for v in evidence.verdicts],
        # retrieval_note is UI provenance only; the answer must not narrate plumbing.
        "strategies": [
            s.model_dump(mode="json", exclude={"retrieval_note"}) for s in evidence.strategies
        ],
        # Usually [] (see concept_tracking.py).
        "recurring_concepts": list(evidence.recurring_concepts),
        "improvement_suggestions": dict(evidence.improvement_suggestions),
        "selection_rationale": evidence.selection.rationale,
    }
    if evidence.turning_point is not None:
        context["turning_point"] = evidence.turning_point.model_dump(mode="json")
    if evidence.series_context is None:
        context["wasted_actions"] = [w.model_dump(mode="json") for w in evidence.wasted_actions]
        context["ally_synergies"] = [a.model_dump(mode="json") for a in evidence.ally_synergies]
        _mark_own_allies(context["turn_by_turn_checks"], evidence.ally_synergies)
        if evidence.side_names:
            context = label_sides(context, evidence.side_names)
    if evidence.regulation is not None:
        context["regulation"] = evidence.regulation.model_dump(mode="json")
    if evidence.bo3_claim_plan is not None:
        context["verified_claim_plan"] = prompt_claim_plan(evidence.bo3_claim_plan)
    if evidence.series_context is not None:
        context["series_context"] = evidence.series_context
    if evidence.series_context is not None:
        return compact_bo3_context(dict(coaching_context(context)))
    return context


def _mark_own_allies(checks: list[dict[str, Any]], synergies: list[AllySynergy]) -> None:
    """Say on each move entry which of its targets was the user's own partner, so it is never read as an opponent."""
    for check in checks:
        for damage in check["damage_checks"]:
            if damage["target_player"] == check["actor_player"]:
                damage["own_partner"] = True
        partner = [f"{s.ally}: {s.result}" for s in synergies
                   if (s.turn, s.actor_player, s.actor, s.move) ==
                   (check["turn"], check["actor_player"], check["actor"], check["move"])]
        if partner:
            check["own_partner_synergy"] = partner


def explanation_system_prompt(prompts: PromptRepository, *, series: bool, tools: bool = False) -> str:
    """Shared rules, the tool rules for agents, then the BO1 or BO3 rules; each mode's output contract comes last."""
    names = ["explanation_system", *(["explanation_agent_addendum"] if tools else []),
             "explanation_bo3_addendum" if series else "explanation_bo1_structure"]
    return "\n\n".join(prompts.get(name) for name in names)


def build_explanation_input(question: str, evidence: AnalysisEvidence, correction: str = "") -> str:
    """Render the human-turn text for the explanation stage (shared wording)."""
    if evidence.review_catalog is not None:
        catalog = json.dumps(prompt_catalog(evidence.review_catalog), ensure_ascii=False, indent=2)
        text = (f"User question: {question or '(general analysis)'}\n\nreview_catalog (JSON):\n{catalog}\n\n"
                'Return the JSON object of the BO1 REVIEW CONTRACT, {"fact_ids": ["ID", ...]}, nothing else.')
        return f"{text}\n\n{correction}" if correction else text
    context = build_explanation_context(evidence)
    serialized = encode_context(context) if evidence.series_context is not None else json.dumps(context, ensure_ascii=False, indent=2)
    # A BO3 review that carries a claim plan must answer with the JSON contract, not prose.
    closing = ("Return the JSON object of the BO3 VERIFIED CLAIM CONTRACT (claim_ids and analysis), nothing else."
               if evidence.bo3_claim_plan is not None else "Write the final ProfessorVGC explanation.")
    if evidence.turning_point is not None and not asks_turning_point(question):
        # The numbered structure in the prompt pulled the section into coaching answers (ADR-087).
        closing = ("This question does not ask what decided the game: write no Turning point section or heading "
                   "(at most one sentence about it inside another section). " + closing)
    text = (
        f"User question: {question or '(general analysis)'}\n\n"
        "Trusted context (JSON):\n"
        f"{serialized}\n\n"
        f"{closing}"
    )
    rendered = f"{text}\n\n{correction}" if correction else text
    if evidence.series_context is not None:
        return checked_bo3_message(rendered)
    return rendered


def remember_turn(memory: ConversationMemory, request: AnalysisRequest, answer: str) -> None:
    """Append this question/answer pair to the session's conversation memory."""
    memory.append(request.session_id, ChatMessage(role="user", content=request.question))
    memory.append(request.session_id, ChatMessage(role="assistant", content=answer))


def load_champions_history(memory: ConversationMemory, session_id: str) -> list[ChatMessage]:
    """Keep pre-deployment foreign-rule messages out of all three backends."""
    return [message for message in memory.load(session_id) if not forbidden_references(message.content)]


def build_result(
    *,
    request: AnalysisRequest,
    evidence: AnalysisEvidence,
    answer: str,
    provider: str,
    agent_tool_calls: Sequence[AgentToolInvocation] = (),
    regulation_warnings: Sequence[str] = (),
) -> AnalysisResult:
    """The UI DTO for one completed analysis turn."""
    return AnalysisResult(
        session_id=request.session_id,
        question=request.question,
        answer=answer,
        selection=evidence.selection,
        meta_context=evidence.meta_context,
        verdicts=evidence.verdicts,
        strategies=evidence.strategies,
        turn_checks=evidence.turn_checks,
        protect_reads=evidence.protect_reads,
        agent_tool_calls=list(agent_tool_calls),
        bo3_claim_plan=evidence.bo3_claim_plan,
        turning_point=evidence.turning_point,
        battle_result=evidence.battle_result,
        provider=provider,
        regulation=evidence.regulation,
        regulation_warnings=list(regulation_warnings),
    )
