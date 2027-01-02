"""Turn the model's choice of fact ids into a BO1 answer written entirely by code (ADR-097)."""

from __future__ import annotations

import json
from collections.abc import Callable
from typing import Any

from pydantic import BaseModel, ConfigDict, ValidationError

from src.domain.review_facts import BEFORE_GAME, WHOLE_GAME, FactSection, ReviewCatalog, ReviewFact
from src.services.review_facts import HINDSIGHT, NOT_EVALUATED

SHIFT_TITLE = "HP advantage shift"  # what the section measures; "turning point" read as the cause (ADR-168)
_SECTION_LIMITS: dict[FactSection, int] = {"key_plays": 3, "lost_actions": 2, "changes": 3}
_CORRECTION = ('CORRECTION: return exactly one JSON object {"fact_ids": ["ID", ...]} with ids from review_catalog.facts, '
               "and nothing else.")
NOTHING_FITS = ("None of the facts the app checked for this game answers this question, so no plays are shown. "
                "The app only lists facts it can check against the log and the damage engine.")
NOTHING_ELSE = "The app found no other play to show for this question. It only lists facts it can check against the log and the damage engine."
_LIMITS = ("*Projected damage is an estimate: it uses the sets the log reveals and the most common set for the rest, so the real "
           "damage can fall outside the range. Each option changes one action, "
           "and its effect is only for that turn: the app does not predict what the opponent would have done next, or "
           "whether the game would have been won.*")


def json_object(text: str) -> str:
    """The JSON object in a reply, tolerating a code fence or a sentence before and after it."""
    candidate = text.strip()
    if candidate.startswith("```"):
        candidate = candidate.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    if not candidate.startswith("{") and "{" in candidate and "}" in candidate:
        candidate = candidate[candidate.index("{"):candidate.rindex("}") + 1]
    return candidate


class _Choice(BaseModel):
    model_config = ConfigDict(extra="ignore")

    fact_ids: list[str]


def prompt_catalog(catalog: ReviewCatalog) -> dict[str, Any]:
    """What the model reads: the facts to choose from, and what the answer already prints."""
    return catalog.model_dump(mode="json", exclude={"facts": {"__all__": {"player"}}, "answered": True, "first": True})


def review_answer(explain: Callable[[str], str], catalog: ReviewCatalog, *, told: bool = False) -> str:
    """Ask for fact ids, correct once, then fall back to the most important facts. The model's text is never printed.

    An empty list is a valid answer: no fact fits the question. It used to be treated as an error, which paid for a
    second call and then showed plays unrelated to the question (ADR-109). ``told``: facts or a verdict are printed first."""
    if not catalog.facts:
        return render_review(catalog, ())  # nothing to choose from, such as a forfeit before the first move
    for correction in ("", _CORRECTION):
        chosen = _chosen(explain(correction), catalog)
        if chosen == ():
            return render_review(catalog, (), nothing_fits=True, told=told)
        if chosen:
            return render_review(catalog, chosen)
    return render_review(catalog, catalog.facts)


def _chosen(reply: str, catalog: ReviewCatalog) -> tuple[ReviewFact, ...] | None:
    """The facts chosen; () when the model chose none on purpose; None when the reply is unusable."""
    try:
        wanted = _Choice.model_validate(json.loads(json_object(reply))).fact_ids
    except (ValueError, ValidationError):
        return None
    by_id = {fact.id: fact for fact in catalog.facts}
    chosen = tuple(by_id[key] for key in dict.fromkeys(wanted) if key in by_id)  # in the model's order (ADR-113)
    return chosen if chosen or not wanted else None  # only unknown ids: unusable, not a choice of none


def _each_player_kept(picked: list[ReviewFact], limit: int) -> list[ReviewFact]:
    """The first ``limit`` facts, but a player with a chosen fact keeps one. It replaces the least important fact of a
    player who has more than one, so the turning turn's play, which comes first, stays (ADR-110)."""
    kept = picked[:limit]
    for fact in picked[limit:]:
        if all(other.player != fact.player for other in kept):
            spare = next((other for other in reversed(kept) if sum(o.player == other.player for o in kept) > 1), None)
            if spare is not None:
                kept[kept.index(spare)] = fact
    return kept


def _missing_players(picked: list[ReviewFact], available: list[ReviewFact]) -> list[ReviewFact]:
    """Asked about both players, a section the model chose for one also gets the other's most important fact, when the
    catalog has one: in the frozen measurement the model covered one player in 6 of 33 such needs (ADR-135)."""
    players = dict.fromkeys(fact.player for fact in available)
    return [next(fact for fact in available if fact.player == player)
            for player in players if all(fact.player != player for fact in picked)]


def _when(fact: ReviewFact, series: bool) -> str:
    """Where the fact happened: its turn, and its game in a series summary."""
    if fact.game and fact.turn == BEFORE_GAME:
        return f"Before game {fact.game}"
    if fact.game:
        return f"Game {fact.game}, {'whole game' if fact.turn == WHOLE_GAME else f'turn {fact.turn}'}"
    return "Whole series" if series else "Whole game" if fact.turn == WHOLE_GAME else f"Turn {fact.turn}"


def render_review(catalog: ReviewCatalog, chosen: tuple[ReviewFact, ...], *, nothing_fits: bool = False,
                  told: bool = False) -> str:
    """The answer, in turn order within each section. The turning turn's main play is always shown. If no
    available advice was chosen, the top advice is added. With ``nothing_fits``, only the result, the turning point
    and the leads are shown, with a note. What is printed first is never followed by a note that says there is none (ADR-170)."""
    who = " and ".join(catalog.advised)
    titles: dict[FactSection, str] = {
        "key_plays": "Key plays", "lost_actions": "Lost actions", "changes": f"What {who} could change"}
    asked = {"": "### Result\n", "turning_point": f"### {SHIFT_TITLE}\n", "changes": f"### {titles['changes']}\n"}[catalog.first]

    def joined(sections: list[str]) -> str:
        return "\n\n".join(sorted(sections, key=lambda section: not section.startswith(asked)))  # stable: the rest keep their order

    parts = [f"### Result\n{catalog.result}"]
    if catalog.turning_point:
        parts.append(f"### {SHIFT_TITLE}\n{catalog.turning_point}")
    if catalog.lead_note:
        parts.append(f"### Leads\n{catalog.lead_note}")
    if catalog.answered and not catalog.facts:
        return joined(parts)
    if catalog.about and not catalog.facts:
        return joined([*parts, f"### What the app can say about {catalog.about}\nThe app's rules found no play, lost action "
                            "or change to point out here, so it gives no verdict. That does not mean every choice was the best "
                            "one."])
    if nothing_fits:
        return joined([*parts, NOTHING_ELSE if told or catalog.answered else NOTHING_FITS])
    for section, title in titles.items():
        available = [fact for fact in catalog.facts if fact.section == section]
        # Over the limit, the model's order decides what stays: the catalog's order cut speed facts it put first.
        picked = [fact for fact in chosen if fact.section == section]
        if section == "key_plays" and catalog.turning_turn:
            decider = [fact for fact in available if fact.turn == catalog.turning_turn][:1]
            picked = decider + [fact for fact in picked if fact not in decider]
        if picked and len(catalog.advised) > 1:
            picked += _missing_players(picked, available)
        picked = _each_player_kept(picked, _SECTION_LIMITS[section])
        if section == "changes" and not picked:
            picked = available[:1]
        if picked:
            lines = [f"- **{_when(fact, catalog.series)}:** {fact.text} **Why:** {fact.reason}"
                     + (f" **Effect:** {fact.effect}" if fact.effect else "")
                     for fact in sorted(picked, key=lambda fact: (fact.game, fact.turn))]
            parts.append(f"### {title}\n" + "\n".join(lines))
        elif section == "changes" and not catalog.answered:
            parts.append(f"### {title}\nNo change passed the engine's rules for {catalog.about or 'this game'}. "
                         "That does not mean every play was the best one.")
    return joined([*parts, _LIMITS])


def top_change(catalog: ReviewCatalog | None, answer: str) -> ReviewFact | None:
    """The printed change to show before the answer: the most important one, and last the ones known only in hindsight or
    not evaluated. None when the answer already starts with its own verdict (ADR-168)."""
    if catalog is None or catalog.answered:
        return None
    printed = [fact for fact in catalog.facts if fact.section == "changes" and fact.text in answer]
    return min(printed, key=lambda fact: HINDSIGHT in fact.reason or fact.effect.startswith(NOT_EVALUATED), default=None)
