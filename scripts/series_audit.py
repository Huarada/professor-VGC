"""Check every fact a BO3 series summary can print against our own reading of each game's log (ADR-114).

Like ``review_audit``, this imports nothing from ``src``. Game facts are checked by the review auditor on their own game.
This file checks what only the series shows: the score, each game's winner, leads and Pokemon brought and what changed
since the game before, the Pokemon that made the most knockouts across the games, and the advice before each game, which
it rebuilds from the earlier logs only (ADR-137). Logs must name the players "Player A" and "Player B".
"""

from __future__ import annotations

import re
from typing import Any

from scripts.battle_log import Battle, Mon, read_battle
from scripts.review_audit import Audit, _Auditor

_GAME = re.compile(r"- \*\*Game (\d+):\*\* (.+?)\. Leads: (.*?)\. Brought: (.*?)\.(?: Changes since game (\d+): (.+)\.)?")
_LEAD_CHANGE = re.compile(r"(Player [AB]) led (.+) instead of (.+)")
_FIRST_TIME = re.compile(r"(Player [AB]) brought (.+) for the first time")
_BEFORE_THREAT = re.compile(r"Plan for (.+)'s (.+)\.")  # printed after "Before game N", the fact's game
_BEFORE_LEAD = re.compile(r"Plan a lead against (.+)'s (.+)\.")
_IN_SPAN = re.compile(r"In (game 1|games 1-\d+) it made (\d+) of the (\d+) knockouts against (.+?) \((.+)\)\.")
_LED = re.compile(r"(.+) led (.+) in (game 1|games 1-\d+)\.")
_BEFORE_GAME = -1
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
        if fact["turn"] == _BEFORE_GAME:
            _before(fact, battles, out)
        elif fact["game"]:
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
    _changes(int(match.group(1)), match.group(5), match.group(6), battles, line, out)


def _mons(battle: Battle, name: str) -> list[Mon]:
    return [mon for mon in battle.mons if mon.player == _named(battle, name)] if name in battle.names.values() else []


def _changes(number: int, since: str | None, told: str | None, battles: list[Battle], line: str, out: Audit) -> None:
    """Each lead change and each Pokemon brought for the first time, and no others (ADR-137)."""
    out.checked["series changes"] += 1
    if number == 1:
        if since is not None:
            out.problems.append(f"{line} | game 1 has no game before it")
        return
    battle, earlier = battles[number - 1], battles[:number - 1]
    previous = earlier[-1]
    owners = list(battle.names.values())
    leads = {name for name in owners if name in previous.names.values()
             and battle.leads[_named(battle, name)] and previous.leads[_named(previous, name)]
             and {m.name for m in battle.leads[_named(battle, name)]} != {m.name for m in previous.leads[_named(previous, name)]}}
    new = {name: [mon for mon in _mons(battle, name)
                  if not any(old.called(mon.name) or mon.called(old.name) for past in earlier for old in _mons(past, name))]
           for name in owners}
    expected = len(leads) + sum(bool(mons) for mons in new.values())
    parts = told.split("; ") if told else []
    if (since is not None and int(since) != number - 1) or len(parts) != expected:
        out.problems.append(f"{line} | log: lead changes {sorted(leads)}, first brought "
                            f"{ {name: [m.name for m in mons] for name, mons in new.items() if mons} }")
        return
    for part in parts:
        if lead := _LEAD_CHANGE.fullmatch(part):
            name = lead[1]
            right = name in leads and _same(lead[2].split(" and "), battle.leads[_named(battle, name)]) and _same(
                lead[3].split(" and "), previous.leads[_named(previous, name)])
        elif first := _FIRST_TIME.fullmatch(part):
            right = _same(first[2].split(", "), new.get(first[1], []))
        else:
            out.unread.append(f"{line} | {part}")
            continue
        if not right:
            out.problems.append(f"{line} | {part}")


def _span(number: int) -> str:
    return "game 1" if number == 2 else f"games 1-{number - 1}"


def _before(fact: dict[str, Any], battles: list[Battle], out: Audit) -> None:
    """Advice before game N, rebuilt from games 1 to N-1 only: a later game must not change it (ADR-137)."""
    text, reason, number = fact["text"], fact["reason"], int(fact["game"])
    if lead := _BEFORE_LEAD.fullmatch(text):
        owner, shown = lead[1], lead[2]
        body = _LED.fullmatch(reason)
        if body is None or not 1 < number <= len(battles):
            out.unread.append(f"{text} | {reason}")
            return
        out.checked["before game lead"] += 1
        every = all(owner in battle.names.values() and _same(shown.split(" and "), battle.leads[_named(battle, owner)])
                    for battle in battles[:number - 1])
        if not (every and body[1] == owner and body[2] == shown and body[3] == _span(number) and fact["player"] != owner):
            out.problems.append(f"{text} {reason} | log leads: "
                                f"{[[m.name for m in b.leads[_named(b, owner)]] for b in battles[:number - 1]]}")
    elif threat := _BEFORE_THREAT.fullmatch(text):
        owner, species = threat[1], threat[2]
        body = _IN_SPAN.fullmatch(reason)
        if body is None or not 1 < number <= len(battles):
            out.unread.append(f"{text} | {reason}")
            return
        knocks, lost = _knocks(owner, species, body[4], battles[:number - 1])
        out.checked["before game threat"] += 1
        told = (body[1], int(body[2]), int(body[3]), body[5])
        if told != (_span(number), len(knocks), lost, ", ".join(dict.fromkeys(knocks))) or fact["player"] != body[4]:
            out.problems.append(f"{text} {reason} | log: {len(knocks)} of {lost} ({', '.join(knocks)})")
    else:
        out.unread.append(f"{text} | {reason}")
        return
    effect = (f"It uses only {_span(number)}; later games are left out, and the opponent can bring or lead "
              "differently.")
    if fact.get("effect") != effect:
        out.problems.append(f"{text} | effect: {fact.get('effect')}")


def _threat(fact: dict[str, Any], battles: list[Battle], out: Audit) -> None:
    head, body = _THREAT.fullmatch(fact["text"]), _ACROSS.fullmatch(fact["reason"])
    if not head or not body:
        out.unread.append(f"{fact['text']} | {fact['reason']}")
        return
    owner, species, victim = head.group(1), head.group(2), body.group(3)
    knocks, lost = _knocks(owner, species, victim, battles)
    out.checked["series threat"] += 1
    told = (int(body.group(1)), int(body.group(2)), body.group(4))
    if told != (len(knocks), lost, ", ".join(dict.fromkeys(knocks))):
        out.problems.append(f"{fact['text']} {fact['reason']} | log: {len(knocks)} of {lost} ({', '.join(knocks)})")


def _knocks(owner: str, species: str, victim: str, battles: list[Battle]) -> tuple[list[str], int]:
    """Each knockout ``owner``'s ``species`` made against ``victim`` in these games, and how many ``victim`` lost."""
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
    return knocks, lost
