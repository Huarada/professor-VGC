"""Check every fact a BO3 series summary can print against our own reading of each game's log (ADR-114).

Like ``review_audit``, this imports nothing from ``src``. Game facts are checked by the review auditor on their own game.
This file checks what only the series shows: the score, each game's winner, leads and Pokemon brought, and the Pokemon
that made the most knockouts across the games. Logs must name the players "Player A" and "Player B".
"""

from __future__ import annotations

import re
from typing import Any

from scripts.battle_log import Battle, Mon, read_battle
from scripts.review_audit import Audit, _Auditor

_GAME = re.compile(r"- \*\*Game (\d+):\*\* (.+?)\. Leads: (.*?)\. Brought: (.*?)\.")
_HEAD = re.compile(r"(?:(.+) won the series|The series is incomplete) \((.+) vs (.+): (\d+)-(\d+)\)\.")
_THREAT = re.compile(r"Plan for (.+)'s (.+) next time\.")
_ACROSS = re.compile(r"Across the series it made (\d+) of the (\d+) knockouts against (.+?) \((.+)\)\.")


def audit_series(logs: list[str], catalog: dict[str, Any]) -> Audit:
    """``catalog`` is the series ``ReviewCatalog`` as JSON."""
    battles = [read_battle(log) for log in logs]
    out = Audit()
    lines = catalog["result"].split("\n")
    _head(lines[0], battles, out)
    for line in lines[1:]:
        _game(line, battles, out)
    for fact in catalog["facts"]:
        if fact["game"]:
            auditor = _Auditor(battles[fact["game"] - 1], logs[fact["game"] - 1])
            auditor.audit_fact(fact)
            out.checked.update(auditor.out.checked)
            out.problems += [f"game {fact['game']}: {problem}" for problem in auditor.out.problems]
            out.unread += [f"game {fact['game']}: {entry}" for entry in auditor.out.unread]
        else:
            _threat(fact, battles, out)
    return out


def _wins(battles: list[Battle]) -> dict[str, int]:
    wins: dict[str, int] = {}
    for battle in battles:
        if battle.winner:
            wins[battle.names[battle.winner]] = wins.get(battle.names[battle.winner], 0) + 1
    return wins


def _head(line: str, battles: list[Battle], out: Audit) -> None:
    match = _HEAD.fullmatch(line)
    if not match:
        out.unread.append(line)
        return
    winner, first, second = match.group(1), match.group(2), match.group(3)
    wins = _wins(battles)
    expected = (wins.get(first, 0), wins.get(second, 0))
    champion = next((name for name, count in wins.items() if count >= 2), None)
    out.checked["score"] += 1
    if (int(match.group(4)), int(match.group(5))) != expected or winner != champion:
        out.problems.append(f"{line} | log: {first} {expected[0]}, {second} {expected[1]}, winner {champion}")


def _named(battle: Battle, name: str) -> str:
    return next(side for side, owner in battle.names.items() if owner == name)


def _listed(text: str, battle: Battle) -> dict[str, list[str]]:
    """'Player A X and Y; Player B Z' -> {side: [names]}."""
    found: dict[str, list[str]] = {}
    for part in text.split("; "):
        owner = next((name for name in battle.names.values() if part.startswith(name + " ")), None)
        if owner is None:
            return {}
        found[_named(battle, owner)] = re.split(r", | and ", part[len(owner) + 1:])
    return found


def _same(names: list[str], mons: list[Mon]) -> bool:
    return len(names) == len(mons) and all(any(mon.called(name) for mon in mons) for name in names)


def _game(line: str, battles: list[Battle], out: Audit) -> None:
    match = _GAME.fullmatch(line)
    if not match or not 0 < int(match.group(1)) <= len(battles):
        out.unread.append(line)
        return
    battle = battles[int(match.group(1)) - 1]
    told = match.group(2)
    actual = f"{battle.names[battle.winner]} won" if battle.winner else "no recorded winner"
    out.checked["game winner"] += 1
    if told != actual:
        out.problems.append(f"{line} | log: {actual}")
    for label, text, truth in (("leads", match.group(3), {s: list(m) for s, m in battle.leads.items()}),
                               ("brought", match.group(4), {s: [m for m in battle.mons if m.player == s]
                                                           for s in battle.names})):
        listed = _listed(text, battle)
        out.checked[label] += 1
        if set(listed) != {side for side, mons in truth.items() if mons} or not all(
                _same(names, truth[side]) for side, names in listed.items()):
            shown = {battle.names[side]: [mon.name for mon in mons] for side, mons in truth.items()}
            out.problems.append(f"{line} | log {label}: {shown}")


def _threat(fact: dict[str, Any], battles: list[Battle], out: Audit) -> None:
    head, body = _THREAT.fullmatch(fact["text"]), _ACROSS.fullmatch(fact["reason"])
    if not head or not body:
        out.unread.append(f"{fact['text']} | {fact['reason']}")
        return
    owner, species, victim = head.group(1), head.group(2), body.group(3)
    knocks: list[str] = []
    lost = 0
    for number, battle in enumerate(battles, 1):
        if victim not in battle.names.values() or owner not in battle.names.values():
            continue
        side, rival = _named(battle, victim), _named(battle, owner)
        lost += battle.lost(side)
        for action in battle.actions:
            if action.mon.player == rival and action.mon.called(species):
                knocks += [f"game {number}: {action.move} on turn {action.turn}"
                           for mon, (_, after) in action.hits.items() if mon.player == side and after == 0]
    out.checked["series threat"] += 1
    told = (int(body.group(1)), int(body.group(2)), body.group(4))
    if told != (len(knocks), lost, ", ".join(dict.fromkeys(knocks))):
        out.problems.append(f"{fact['text']} {fact['reason']} | log: {len(knocks)} of {lost} ({', '.join(knocks)})")
