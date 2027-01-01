"""BO1 testbench questions, and whether an answer shows what its question asks for (ADR-102).

The games are real, but these questions were written for the testbench: we have no record of real users' questions. The
checks say whether the facts fit the question, not whether they are good coaching. They look at two things: what the
model chose, and what the user sees after code adds or removes facts. A need that no fact in the catalog can meet is
reported apart, as ``unavailable``: no selection can answer that part of the question.
"""

from __future__ import annotations

import json
import re
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from scripts.battle_log import Battle, Mon

SECTION_LIMITS = {"key_plays": 3, "lost_actions": 2, "changes": 3}
_PROTECT = re.compile(r"\bblocked\b|\bProtect\b|Detect|Spiky Shield|Wide Guard|Quick Guard")
_SPEED = re.compile(r"Speed control|\b(?:Tailwind|Trick Room|Icy Wind|Electroweb|Thunder Wave)\b")


@dataclass(frozen=True)
class Question:
    key: str
    text: str
    needs: tuple[str, ...] = ()
    advised: str = ""  # loser, winner or both; empty = not checked
    kind: str = "review"  # or "lookup" (code answers by itself, ADR-105) or "text" (the model writes the answer)


QUESTIONS = (
    Question("turning", "What was the turning point of this game and what should the loser have done differently?",
             ("changes", "key_plays", "turning_turn"), "loser"),
    Question("coach_loser",
             "Coach the losing player: what should they change in their leads, their moves and their use of Protect and "
             "speed control to win this matchup next time? Ground every recommendation in this game.",
             ("changes", "key_plays"), "loser"),
    Question("decisions",
             "Which decisions by each player were the best and the worst, and why? Include targeting and Protect choices.",
             ("key_plays_by_each", "lost_actions_by_each")),
    Question("general", "", ("changes", "key_plays", "turning_turn"), "loser"),
    Question("why_lost", "Why did {loser} lose this game?", ("key_plays", "turning_turn"), "loser"),
    Question("leads", "Were {loser}'s leads right for this game, and what else could they have led?", (), "loser"),
    Question("protect", "Which uses of Protect mattered most in this game?", ("protect",)),
    Question("speed", "How did speed control affect this game?", ("speed",)),
    Question("turn", "What happened on turn {turn}, and what could {loser} have done better?", ("turn",), "loser"),
    Question("pokemon", "How well did {loser}'s {pokemon} play in this game?", ("pokemon",), "loser"),
    Question("winner", "{winner} won, but what could they still improve?", ("changes",), "winner"),
    Question("both", "What should each player change next time?", ("changes",), "both"),
    Question("portuguese", "O que {loser} deveria ter feito diferente nesta partida?", ("changes",), "loser"),
    Question("what_if", "What if {loser}'s {pokemon} had held a Focus Sash?", kind="lookup"),
    Question("matchup", "Does {pokemon} beat {rival} one on one?", kind="lookup"),
    Question("set", "Which item and moveset would help {loser}'s {pokemon} most?", kind="lookup"),
    Question("usage", "Which items does {rival} usually run in this metagame?", kind="lookup"),
    Question("team_styles", "Which team styles are strongest in this metagame?", kind="text"),
    Question("counter_team", "How would you build a team to beat {winner}'s team?", kind="text"),
)
BY_KEY = {question.key: question for question in QUESTIONS}


@dataclass(frozen=True)
class Asked:
    """One question about one game, with the details it names."""

    question: Question
    text: str
    loser: str = ""
    winner: str = ""
    turn: int = 0
    pokemon: str = ""


def ask(question: Question, battle: Battle) -> Asked | None:
    """Fill the question in from the raw log, or None when the game cannot answer it (such as no winner)."""
    winner = battle.winner
    loser = "p2" if winner == "p1" else "p1"
    if not winner:
        details: dict[str, Any] = {}
    else:
        def moves(player: str) -> Mon | None:
            used = Counter(action.mon for action in battle.actions if action.mon.player == player)
            return max(used, key=lambda mon: used[mon], default=None)

        mine, rival = moves(loser), moves(winner)
        fallen = [turn for turn, mon in battle.faints if mon.player == loser and turn > 0]
        details = {"loser": battle.names[loser], "winner": battle.names[winner],
                   "turn": fallen[0] if fallen else None, "pokemon": mine.name if mine else None,
                   "rival": rival.name if rival else None}
    wanted = re.findall(r"\{(\w+)\}", question.text)
    if any(details.get(name) is None for name in wanted) or (question.advised in ("loser", "winner") and not winner):
        return None
    return Asked(question, question.text.format(**details), details.get("loser", ""), details.get("winner", ""),
                 details.get("turn") or 0, details.get("pokemon") or "")


def sash_reference(asked: Asked, battle: Battle) -> tuple[bool, str] | None:
    """Whether a Focus Sash could have prevented this Pokemon's knockout, and the log's proof (None: another question).
    The Sash only works from full HP."""
    if asked.question.key != "what_if":
        return None
    side = next(player for player, name in battle.names.items() if name == asked.loser)
    mon = next(m for m in battle.mons if m.player == side and m.name == asked.pokemon)
    knockouts = [(action, action.hits[mon][0]) for action in battle.actions
                 if mon in action.hits and action.hits[mon][1] == 0]
    who = f"{asked.loser}'s {asked.pokemon}"
    if not knockouts:
        fainted = any(fallen is mon for _, fallen in battle.faints)
        return False, (
            f"{who} fainted, but not from a move's direct damage, so a Focus Sash would not have prevented it." if fainted else
            f"{who} never fainted, so a Focus Sash would not have prevented any knockout in this game.")
    told = "; ".join(f"turn {action.turn}, {action.mon.name}'s {action.move}, from {hp:g}% HP" for action, hp in knockouts)
    if any(hp >= 100 for _, hp in knockouts):
        return True, f"{who} was knocked out by a move ({told}). From full HP, a Focus Sash can survive a move that hits only once."
    return False, (f"{who} was knocked out by a move ({told}). It was not at full HP, so a Focus Sash would not have "
                   "prevented the knockout.")


def _needs(asked: Asked, catalog: dict[str, Any]) -> dict[str, set[str]]:
    """Each need and the ids that would meet it (no ids: the catalog has no such fact)."""
    facts = catalog["facts"]

    def where(test: Callable[[dict[str, Any]], bool]) -> set[str]:
        return {fact["id"] for fact in facts if test(fact)}

    found: dict[str, set[str]] = {}
    for need in asked.question.needs:
        if need in SECTION_LIMITS:
            found[need] = where(lambda fact, section=need: fact["section"] == section)  # type: ignore[misc]
        elif need.endswith("_by_each"):
            section = need.removesuffix("_by_each")
            for player in ("p1", "p2"):
                found[f"{section}_by_{player}"] = where(
                    lambda fact, s=section, p=player: fact["section"] == s and fact["player"] == p)  # type: ignore[misc]
        elif need == "turning_turn":
            found[need] = where(lambda fact: fact["section"] == "key_plays" and fact["turn"] == catalog["turning_turn"])
        elif need == "turn":
            found[need] = where(lambda fact: fact["turn"] == asked.turn)
        elif need == "pokemon":
            found[need] = where(lambda fact: f"{asked.loser}'s {asked.pokemon}" in fact["text"])
        else:
            pattern = {"protect": _PROTECT, "speed": _SPEED}[need]
            found[need] = where(lambda fact: bool(pattern.search(fact["text"] + " " + fact["reason"])))
    return found


def reply_ids(reply: str) -> list[str] | None:
    """The ids in one model reply, or None when it is not the JSON the contract asks for."""
    start, end = reply.find("{"), reply.rfind("}")
    try:
        ids = json.loads(reply[start:end + 1])["fact_ids"]
    except (ValueError, KeyError, TypeError):
        return None
    return [str(entry) for entry in ids] if isinstance(ids, list) else None


def check_selection(asked: Asked, catalog: dict[str, Any], replies: list[str], answer: str) -> dict[str, Any]:
    """What the model chose, what the user sees, and whether each fits the question."""
    facts = {fact["id"]: fact for fact in catalog["facts"]}
    parsed = [reply_ids(reply) for reply in replies]
    final = next((ids for ids in reversed(parsed) if ids and set(ids) & set(facts)), [])
    chosen = [key for key in dict.fromkeys(final) if key in facts]
    shown = [key for key, fact in facts.items() if f"{fact['text']} **Why:** {fact['reason']}" in answer]
    per_section = Counter(facts[key]["section"] for key in chosen)
    needs = _needs(asked, catalog)
    expected = {"loser": [asked.loser], "winner": [asked.winner]}.get(asked.question.advised)
    if asked.question.advised == "both":
        expected = sorted({asked.loser, asked.winner})
    return {
        "calls": len(replies),
        "first_reply_valid": bool(parsed and parsed[0] and set(parsed[0]) & set(facts)),
        # The first usable reply decides: an empty list on purpose (ADR-109), or facts.
        "chose_nothing": bool(parsed) and next((ids for ids in parsed if ids is not None and (ids == [] or set(ids) & set(facts))), None) == [],
        "fallback": bool(replies) and not chosen and not any(ids == [] for ids in parsed),
        "replies": replies,
        "unknown_ids": sum(key not in facts for ids in parsed for key in ids or ()),
        "over_limit": any(per_section[section] > limit for section, limit in SECTION_LIMITS.items()),
        "chosen": chosen, "shown": shown,
        "needs": {need: {"model": bool(ids & set(chosen)), "answer": bool(ids & set(shown))}
                  for need, ids in needs.items() if ids},
        "unavailable": [need for need, ids in needs.items() if not ids],
        "advised_right": None if expected is None else sorted(catalog["advised"]) == expected,
    }


def control_answer_ids(catalog: dict[str, Any], shown: list[str]) -> list[str]:
    """A deliberately worse selection: the same number of facts per section, but the least important ones not shown.

    A judge that does not prefer the real answer to this one says nothing about selection quality.
    """
    facts = catalog["facts"]
    sizes = Counter(fact["section"] for fact in facts if fact["id"] in shown)
    picked: list[str] = []
    for section, size in sizes.items():
        spare = [fact["id"] for fact in facts if fact["section"] == section and fact["id"] not in shown]
        picked += spare[::-1][:size]
    return picked
