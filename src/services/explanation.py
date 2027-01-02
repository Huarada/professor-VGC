"""The explanation stage's modes, shared by every backend (ADR-098).

``explanation_mode`` is the only place that chooses the mode, and the evidence carries it. From there it selects
the prompt, the input and the validation. The parser, engine and evidence are the same for every mode.
"""

from __future__ import annotations

import json
import re
from typing import Any, Callable, Sequence

from src.domain.champions import forbidden_references
from src.domain.exceptions import UnsupportedRulesError
from src.domain.interfaces import PromptRepository
from src.domain.lookups import Lookup, LookupKind
from src.domain.models import (
    REVIEW_MODES,
    AllySynergy,
    AnalysisEvidence,
    AnalysisRequest,
    ExplanationMode,
    GameState,
    TurnCheck,
)
from src.domain.review_facts import ReviewCatalog
from src.services.judgement_questions import asks_directly
from src.services.review_answer import prompt_catalog
from src.services.review_facts import has_recorded_battle, reviews_this_game
from src.services.side_labels import label_sides, side_names
from src.services.turning_point import asks_turning_point

_MODE_RULES = {ExplanationMode.BO1_FREE_TEXT: "explanation_bo1_structure"}
_MECHANICS_CORRECTION = ("\nRewrite using Pokemon Champions rules only. Mega Evolution is the "
                         "only permitted special battle mechanic. Remove all references to other games' mechanics.")


MODEL_MODES: tuple[ExplanationMode, ...] = tuple(mode for mode in ExplanationMode if mode is not ExplanationMode.BO1_LOOKUP)
"""Modes whose explanation comes from a model: the only ones that need an agent, a prompt or an input."""
FREE_TEXT_NOTICE = ("*An AI model wrote this answer. The app checks only some of its claims, so check important details "
                    "before you rely on them.*")


def explanation_mode(
    request: AnalysisRequest, game_state: GameState, lookup: Lookup | None = None, *, names_pokemon: bool = False,
) -> ExplanationMode:
    """BO3 if the request belongs to a series; else the lookup, if the caller found one; else a review if the question is
    about a recorded game. ``parse_lookup`` understands the whole question, so its match wins over the review's keywords
    (ADR-145), except for a team change, which it finds by keyword too. A judgement that has a rule is always a review,
    never "not recognized" or free text (ADR-148)."""
    if request.series_context is not None:
        return ExplanationMode.BO3_REVIEW
    if (lookup is None or lookup.kind is LookupKind.HELP) and asks_directly(request.question) and has_recorded_battle(game_state):
        return ExplanationMode.BO1_REVIEW
    if lookup is not None and lookup.kind is not LookupKind.TEAM_CHANGE:
        return ExplanationMode.BO1_LOOKUP
    if reviews_this_game(request.question, side_names(game_state).values(), names_pokemon=names_pokemon) and has_recorded_battle(game_state):
        return ExplanationMode.BO1_REVIEW
    return ExplanationMode.BO1_FREE_TEXT if lookup is None else ExplanationMode.BO1_LOOKUP


# -- prompt -------------------------------------------------------------------- #


def explanation_system_prompt(prompts: PromptRepository, mode: ExplanationMode, *, tools: bool = False) -> str:
    """A BO1 review has its own short prompt. The other modes get the shared rules, the tool rules for agents, then
    their own rules; the output contract comes last."""
    if mode in REVIEW_MODES:
        return prompts.get("explanation_bo1_review")
    names = ["explanation_system", *(["explanation_agent_addendum"] if tools else []), _MODE_RULES[mode]]
    return "\n\n".join(prompts.get(name) for name in names)


def explanation_tools(mode: ExplanationMode, tools: Sequence[Any]) -> list[Any]:
    """A review only chooses fact ids, so its agent has no tools."""
    return [] if mode in REVIEW_MODES else list(tools)


def expects_json(evidence: AnalysisEvidence) -> bool:
    """Whether the mode's contract is a JSON object: only free text answers in prose."""
    return evidence.mode in REVIEW_MODES


# -- input --------------------------------------------------------------------- #


def build_explanation_input(question: str, evidence: AnalysisEvidence, correction: str = "") -> str:
    """The human-turn text for this evidence's mode, the same in every backend."""
    build = {
        ExplanationMode.BO1_REVIEW: _review_input,
        ExplanationMode.BO1_FREE_TEXT: _free_text_input,
        ExplanationMode.BO3_REVIEW: _review_input,
    }[evidence.mode]
    text = f"User question: {question or '(general analysis)'}\n\n{build(question, evidence)}"
    if correction:
        text += f"\n\n{correction}"
    return text


def _review_input(_question: str, evidence: AnalysisEvidence) -> str:
    assert evidence.review_catalog is not None  # AnalysisEvidence checks it against the mode
    return review_input(evidence.review_catalog)


def review_input(catalog: ReviewCatalog) -> str:
    """The catalog the model chooses from, for a game or a whole series (ADR-114)."""
    text = json.dumps(prompt_catalog(catalog), ensure_ascii=False, separators=(",", ":"))  # compact (ADR-128)
    return (f"review_catalog (JSON):\n{text}\n\n"
            'Return the JSON object of the BO1 REVIEW CONTRACT, {"fact_ids": ["ID", ...]}, nothing else.')


def _free_text_input(question: str, evidence: AnalysisEvidence) -> str:
    closing = "Write the final ProfessorVGC explanation."
    if evidence.turning_point is not None and not asks_turning_point(question):
        # The numbered structure in the prompt pulled the section into coaching answers (ADR-087).
        closing = ("This question does not ask what decided the game: write no Turning point section or heading "
                   "(at most one sentence about it inside another section). " + closing)
    context = json.dumps(build_explanation_context(evidence, question), ensure_ascii=False, separators=(",", ":"))
    return f"Trusted context (JSON):\n{context}\n\n{closing}"


_TURN = re.compile(r"\bturns?\s+(\d+)", re.IGNORECASE)


def turns_for_question(evidence: AnalysisEvidence, question: str) -> list[TurnCheck]:
    """The turn checks a free-text question needs (ADR-128): the turns with a knockout and the turning turn, plus every
    turn the question names and every turn a Pokemon it names acted or was hit in. The ordered timeline in
    battle_result still covers the whole game."""
    names = {name for check in evidence.turn_checks
             for name in (check.actor, *(damage.target for damage in check.damage_checks))}
    named = {name for name in names
             if re.search(rf"(?<![\w-]){re.escape(name.split('-Mega')[0])}(?![\w])", question, re.IGNORECASE)}
    wanted = {int(number) for number in _TURN.findall(question)}
    if evidence.turning_point is not None:
        wanted.add(evidence.turning_point.turn)
    wanted |= {check.turn for check in evidence.turn_checks
               if any(damage.actual_result.startswith("fainted") for damage in check.damage_checks)}
    return [check for check in evidence.turn_checks
            if check.turn in wanted or check.actor in named or any(d.target in named for d in check.damage_checks)]


def build_explanation_context(evidence: AnalysisEvidence, question: str | None = None) -> dict[str, Any]:
    """The trusted context for BO1 free text, the only mode where the model writes the answer. With a question, the turn
    checks it needs (``turns_for_question``) are complete and every other move is summary only: who used what on whom,
    and what the log recorded (ADR-130). Dropping those moves let the model invent them."""
    needed = evidence.turn_checks if question is None else turns_for_question(evidence, question)
    context: dict[str, Any] = {
        "battle_result": evidence.battle_result,
        "turn_by_turn_checks": [t.model_dump(mode="json") if t in needed else _summary_only(t) for t in evidence.turn_checks],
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
    context["wasted_actions"] = [w.model_dump(mode="json") for w in evidence.wasted_actions]
    context["ally_synergies"] = [a.model_dump(mode="json") for a in evidence.ally_synergies]
    _mark_own_allies(context["turn_by_turn_checks"], evidence.ally_synergies)
    if evidence.side_names:
        context = label_sides(context, evidence.side_names)
    if evidence.regulation is not None:
        context["regulation"] = evidence.regulation.model_dump(mode="json")
    return context


def _summary_only(check: TurnCheck) -> dict[str, Any]:
    kept: dict[str, Any] = {name: True for name in ("turn", "actor", "actor_player", "move", "effects")}
    kept["damage_checks"] = {"__all__": {"target", "target_player", "actual_result"}}
    entry = check.model_dump(mode="json", include=kept)
    return entry | {"summary_only": True} | ({"choice_note": check.choice_note} if check.choice_note else {})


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
