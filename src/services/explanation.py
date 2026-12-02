"""The explanation stage's modes, shared by every backend (ADR-098).

``explanation_mode`` is the only place that chooses the mode, and the evidence carries it. From there it selects
the prompt, the input and the validation. The parser, engine and evidence are the same for every mode.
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
from src.domain.champions import forbidden_references
from src.domain.exceptions import UnsupportedRulesError
from src.domain.interfaces import PromptRepository
from src.domain.lookups import Lookup
from src.domain.models import AllySynergy, AnalysisEvidence, AnalysisRequest, ExplanationMode, GameState
from src.domain.narrative_claims import NarrativeClaimPlan
from src.services.bo3_claim_plan import REJECTED_NOTICE, prompt_claim_plan, render_claim_plan
from src.services.bo3_narrative_validation import validate_draft
from src.services.bo3_prompt_context import checked_bo3_message, compact_bo3_context, encode_context
from src.services.review_answer import prompt_catalog
from src.services.review_facts import has_recorded_battle, reviews_this_game
from src.services.side_labels import label_sides
from src.services.turning_point import asks_turning_point

_LOGGER = logging.getLogger(__name__)

_MODE_RULES = {
    ExplanationMode.BO1_FREE_TEXT: "explanation_bo1_structure",
    ExplanationMode.BO3_REVIEW: "explanation_bo3_addendum",
}
_MECHANICS_CORRECTION = ("\nRewrite using Pokemon Champions rules only. Mega Evolution is the "
                         "only permitted special battle mechanic. Remove all references to other games' mechanics.")


MODEL_MODES: tuple[ExplanationMode, ...] = tuple(mode for mode in ExplanationMode if mode is not ExplanationMode.BO1_LOOKUP)
"""Modes whose explanation comes from a model: the only ones that need an agent, a prompt or an input."""
FREE_TEXT_NOTICE = ("*An AI model wrote this answer. The app checks only some of its claims, so check important details "
                    "before you rely on them.*")


def explanation_mode(
    request: AnalysisRequest, game_state: GameState, lookup: Lookup | None = None,
) -> ExplanationMode:
    """BO3 if the request belongs to a series; else a review if the question is about a recorded game; else the lookup
    that code can answer, if the caller found one."""
    if request.series_context is not None:
        return ExplanationMode.BO3_REVIEW
    if reviews_this_game(request.question) and has_recorded_battle(game_state):
        return ExplanationMode.BO1_REVIEW
    return ExplanationMode.BO1_FREE_TEXT if lookup is None else ExplanationMode.BO1_LOOKUP


# -- prompt -------------------------------------------------------------------- #


def explanation_system_prompt(prompts: PromptRepository, mode: ExplanationMode, *, tools: bool = False) -> str:
    """A BO1 review has its own short prompt. The other modes get the shared rules, the tool rules for agents, then
    their own rules; the output contract comes last."""
    if mode is ExplanationMode.BO1_REVIEW:
        return prompts.get("explanation_bo1_review")
    names = ["explanation_system", *(["explanation_agent_addendum"] if tools else []), _MODE_RULES[mode]]
    return "\n\n".join(prompts.get(name) for name in names)


def explanation_tools(mode: ExplanationMode, tools: Sequence[Any]) -> list[Any]:
    """A BO1 review only chooses fact ids, so its agent has no tools."""
    return [] if mode is ExplanationMode.BO1_REVIEW else list(tools)


def expects_json(evidence: AnalysisEvidence) -> bool:
    """Whether the mode's contract is a JSON object; a BO3 review without a claim plan answers in prose."""
    return evidence.mode is ExplanationMode.BO1_REVIEW or evidence.bo3_claim_plan is not None


# -- input --------------------------------------------------------------------- #


def build_explanation_input(question: str, evidence: AnalysisEvidence, correction: str = "") -> str:
    """The human-turn text for this evidence's mode, the same in every backend."""
    build = {
        ExplanationMode.BO1_REVIEW: _review_input,
        ExplanationMode.BO1_FREE_TEXT: _free_text_input,
        ExplanationMode.BO3_REVIEW: _bo3_input,
    }[evidence.mode]
    text = f"User question: {question or '(general analysis)'}\n\n{build(question, evidence)}"
    if correction:
        text += f"\n\n{correction}"
    return checked_bo3_message(text) if evidence.mode is ExplanationMode.BO3_REVIEW else text


def _review_input(_question: str, evidence: AnalysisEvidence) -> str:
    assert evidence.review_catalog is not None  # AnalysisEvidence checks it against the mode
    catalog = json.dumps(prompt_catalog(evidence.review_catalog), ensure_ascii=False, indent=2)
    return (f"review_catalog (JSON):\n{catalog}\n\n"
            'Return the JSON object of the BO1 REVIEW CONTRACT, {"fact_ids": ["ID", ...]}, nothing else.')


def _free_text_input(question: str, evidence: AnalysisEvidence) -> str:
    closing = "Write the final ProfessorVGC explanation."
    if evidence.turning_point is not None and not asks_turning_point(question):
        # The numbered structure in the prompt pulled the section into coaching answers (ADR-087).
        closing = ("This question does not ask what decided the game: write no Turning point section or heading "
                   "(at most one sentence about it inside another section). " + closing)
    context = json.dumps(build_explanation_context(evidence), ensure_ascii=False, indent=2)
    return f"Trusted context (JSON):\n{context}\n\n{closing}"


def _bo3_input(_question: str, evidence: AnalysisEvidence) -> str:
    # A review that carries a claim plan must answer with the JSON contract, not prose.
    closing = ("Return the JSON object of the BO3 VERIFIED CLAIM CONTRACT (claim_ids and analysis), nothing else."
               if evidence.bo3_claim_plan is not None else "Write the final ProfessorVGC explanation.")
    return f"Trusted context (JSON):\n{encode_context(build_explanation_context(evidence))}\n\n{closing}"


def build_explanation_context(evidence: AnalysisEvidence) -> dict[str, Any]:
    """The trusted context for the two modes that narrate evidence (BO1 free text and BO3 reviews)."""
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
    series = evidence.mode is ExplanationMode.BO3_REVIEW
    if not series:
        if evidence.turning_point is not None:
            context["turning_point"] = evidence.turning_point.model_dump(mode="json")
        context["wasted_actions"] = [w.model_dump(mode="json") for w in evidence.wasted_actions]
        context["ally_synergies"] = [a.model_dump(mode="json") for a in evidence.ally_synergies]
        _mark_own_allies(context["turn_by_turn_checks"], evidence.ally_synergies)
        if evidence.side_names:
            context = label_sides(context, evidence.side_names)
    if evidence.regulation is not None:
        context["regulation"] = evidence.regulation.model_dump(mode="json")
    if not series:
        return context
    if evidence.bo3_claim_plan is not None:
        context["verified_claim_plan"] = prompt_claim_plan(evidence.bo3_claim_plan)
    context["series_context"] = evidence.series_context
    return compact_bo3_context(dict(coaching_context(context)))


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


# -- validation ---------------------------------------------------------------- #


def explain_champions_only(explain: Callable[[str], str], correction: str = "") -> str:
    """BO1 free text: correct an answer that uses another game's mechanics once, then reject it."""
    answer = explain(correction)
    if forbidden_references(answer):
        answer = explain(correction + _MECHANICS_CORRECTION)
        if forbidden_references(answer):
            raise UnsupportedRulesError("The explanation included unsupported rules. Please retry the analysis.")
    return answer


def explain_bo3(
    explain: Callable[[str], str], correction: str = "", *, plan: NarrativeClaimPlan | None = None,
) -> str:
    """BO3 reviews and the series summary: correct once; reject foreign mechanics and safely omit unvalidated prose."""
    for attempt in range(2):
        answer = explain(correction)
        draft = None
        issues: tuple[str, ...] = ()
        if plan is not None:
            draft, issues = validate_draft(answer, plan)
            if draft is not None:
                answer = draft.analysis
        foreign = forbidden_references(answer)
        investment = contains_numerical_investment(answer) or contains_numerical_attributes(answer)
        speculative = contains_speculative_original_spread(answer)
        if not foreign and not investment and not speculative and not issues:
            if plan is not None and draft is not None:
                return render_claim_plan(plan, draft.claim_ids, answer)
            return answer
        if plan is not None:
            reasons = (*issues, *(('unsupported rules',) if foreign else ()),
                       *(('unvalidated numerical attributes',) if investment else ()),
                       *(('speculative original spread',) if speculative else ()))
            _LOGGER.warning("BO3 narrative validation attempt %s rejected: %s", attempt + 1, "; ".join(reasons))
        if attempt:
            if plan is not None:
                return render_claim_plan(plan, tuple(claim.id for claim in plan.claims), notice=REJECTED_NOTICE)
            if foreign:
                raise UnsupportedRulesError("The explanation included unsupported rules. Please retry the analysis.")
            _LOGGER.warning("BO3 unvalidated stat-spread narrative omitted after the bounded correction")
            return UNVALIDATED_INVESTMENT_NOTICE
        if issues:
            correction += "\nCorrect the structured BO3 draft: " + " ".join(issues)
        if foreign:
            correction += _MECHANICS_CORRECTION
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
