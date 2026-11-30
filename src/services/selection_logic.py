"""Pure selection-plan logic shared by every orchestration backend.

Includes a deterministic guardrail: a "matchup" only makes sense between two
Pokemon on OPPOSITE sides. The model names each one as "p1 Garchomp"; a name
without its side is read as every cross-side pair it can mean, so a species on
both teams is never given to the wrong player (ADR-093). Same-side and unknown
pairs are dropped, and with none left the cross-side defaults are used.
"""

from __future__ import annotations

import json
import re
from typing import Any, Mapping, Sequence

from src.domain.models import Matchup, SelectionPlan

Rosters = Mapping[str, Sequence[str]]
_SIDE = re.compile(r"^\s*(p[12])(?:'s|’s)?[\s:]+", re.I)


def _read(text: object) -> tuple[str, str]:
    """"p1 Garchomp" -> ("p1", "Garchomp"); the side is "" when not written."""
    name = str(text).strip()
    side = _SIDE.match(name)
    return (side.group(1).lower(), name[side.end():].strip()) if side else ("", name)


def _owners(text: object, rosters: Rosters) -> list[tuple[str, str]]:
    side, species = _read(text)
    return [(player, species) for player, names in rosters.items() if species in names and side in ("", player)]


def _cross_side(attacker: object, defender: object, rosters: Rosters) -> list[Matchup]:
    """Every cross-side matchup the two names can mean (several only for a mirrored species without its side)."""
    return [Matchup(attacker_player=one, attacker=first, defender_player=two, defender=second)
            for one, first in _owners(attacker, rosters) for two, second in _owners(defender, rosters) if one != two]


def plan_from_payload(data: dict[str, Any], rosters: Rosters) -> SelectionPlan:
    """Build a SelectionPlan of real, cross-side matchups from an already-decoded JSON mapping."""
    matchups = [matchup for pair in data.get("matchups", []) if isinstance(pair, (list, tuple)) and len(pair) == 2
                for matchup in _cross_side(pair[0], pair[1], rosters)]
    return SelectionPlan(
        focus_species=list(dict.fromkeys(_read(name)[1] for name in data.get("focus_species", []))),
        matchups=list(dict.fromkeys(matchups)),
        rationale=str(data.get("rationale", "")),
    )


def cross_side_matchups(rosters: Rosters, limit: int = 6) -> list[Matchup]:
    """Enumerate ordered attacker->defender pairs across opposing sides."""
    everyone = [(player, name) for player, names in rosters.items() for name in names]
    pairs = [Matchup(attacker_player=one, attacker=first, defender_player=two, defender=second)
             for one, first in everyone for two, second in everyone if one != two]
    return pairs[:limit]


def fallback_plan(species: Sequence[str], rosters: Rosters) -> SelectionPlan:
    """Deterministic degradation when the model output is unusable."""
    return SelectionPlan(
        focus_species=list(species),
        matchups=cross_side_matchups(rosters),
        rationale="Fallback: model output unusable; derived from the battle state.",
    )


def parse_selection(raw: str | dict[str, Any], species: Sequence[str], rosters: Rosters) -> SelectionPlan:
    """Parse a raw model response (JSON string or dict) into a SelectionPlan."""
    try:
        data = raw if isinstance(raw, dict) else json.loads(raw)
        return plan_from_payload(data, rosters)
    except (json.JSONDecodeError, AttributeError, TypeError, ValueError):
        return fallback_plan(species, rosters)


def sanitize_plan(plan: SelectionPlan, species: Sequence[str], max_matchups: int, rosters: Rosters) -> SelectionPlan:
    """Keep only real, cross-side matchups and cap the matchup count."""
    valid = set(species)
    real = [m for m in plan.matchups if m.attacker_player != m.defender_player
            and m.attacker in rosters.get(m.attacker_player, ()) and m.defender in rosters.get(m.defender_player, ())]
    return SelectionPlan(
        focus_species=[name for name in plan.focus_species if name in valid] or list(species),
        matchups=(real or cross_side_matchups(rosters, limit=max_matchups))[:max_matchups],
        rationale=plan.rationale,
    )


def build_selection_input(
    format_id: str,
    rosters: Mapping[str, Sequence[str]],
    question: str,
    outcome_summary: str = "",
) -> str:
    """Render the human-turn text for the selection stage (shared wording).

    ``rosters`` maps each player id to the species it brought, so the model can
    only pair Pokemon across opposing sides.
    """
    roster_lines = "\n".join(
        f"  {player}: {list(mons)}" for player, mons in rosters.items()
    )
    outcome_block = f"\nBattle result (ground truth):\n{outcome_summary}\n" if outcome_summary else ""
    return (
        f"Battle format: {format_id}\n"
        f"Rosters by side (only pair Pokemon from DIFFERENT sides):\n{roster_lines}\n"
        f"{outcome_block}"
        f"User question: {question or '(general analysis)'}\n"
        "Return the selection JSON."
    )
