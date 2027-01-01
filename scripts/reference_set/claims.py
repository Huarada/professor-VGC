"""The labelled claims of the reference set and their error taxonomy, shared by BO1 and BO3 (ADR-094).

Each claim is an exact quote from a stored development answer. It is either an error, with the category that explains
it, or a correct statement, so that a check that flags everything cannot look good.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from scripts.reference_set.build import REFERENCE, ROOT

CLAIMS = REFERENCE / "claims.json"
REPORTS = ROOT / "docs" / "validation" / "coaching"

# A claim gets the FIRST category, in this order, that explains what is wrong with it.
TAXONOMY: dict[str, tuple[str, ...]] = {
    # who, what, when or where differs from the log, also inside advice
    "attribution": ("wrong_side", "wrong_pokemon", "wrong_move", "wrong_target", "wrong_turn", "wrong_state"),
    # a damage, HP, speed or KO figure differs from the log or the engine
    "calculation": ("damage", "hp", "speed", "ko"),
    # one event is said to cause or prevent another, against the order or the effect in the log
    "causality": ("wrong_order", "wrong_effect"),
    # a chance, assumption or unknown is stated as certain, or the reverse
    "certainty": ("overstated", "understated"),
    # the facts are right, but the advised play was not possible, was already made or was for the wrong player
    "advice": ("move_not_shown", "not_on_field", "fainted", "already_done", "unsafe_switch", "wrong_player"),
}
BASES = ("log", "engine", "our_rule")  # what settles the label; "our_rule" is not a fact about the battle
REVIEWERS = ("assistant", "user")


def load_claims() -> list[dict[str, Any]]:
    claims: list[dict[str, Any]] = json.loads(CLAIMS.read_text(encoding="utf-8"))["claims"]
    return claims


def answer_text(claim: dict[str, Any], reports: Path = REPORTS) -> str:
    """The stored answer a claim quotes: a whole answer, or game N of a BO3 review."""
    rows = json.loads((reports / claim["report"]).read_text(encoding="utf-8"))["rows"]
    row = next(row for row in rows if row["id"] == claim["case"])
    if "game" in claim:
        return str(row["game_answers"][claim["game"] - 1])
    return str(row["text"] if "text" in row else row["answer"])


def claim_game(claim: dict[str, Any]) -> dict[str, Any] | None:
    """The game a claim is about (None for a claim about a whole BO3 series)."""
    if claim["mode"] == "bo1":
        own = REFERENCE / "development" / f"{claim['case']}.json"
        if own.exists():
            game: dict[str, Any] = json.loads(own.read_text(encoding="utf-8"))
            return game
        stored: dict[str, Any] = json.loads((ROOT / "tests" / "fixtures" / "testbench" / "sample" / own.name).read_text(encoding="utf-8"))
        return dict(stored["games"][0])
    if "game" not in claim:
        return None
    series = claim["case"].split("-")[1]
    path = next((ROOT / "tests" / "fixtures" / "series").glob(f"bo3-public*-{series}.json"))
    found: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))["games"][claim["game"] - 1]
    return found
