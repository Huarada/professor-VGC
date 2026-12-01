"""Check code-written lookup answers against the raw log and usage files (ADR-105).

Nothing here imports ``src``. Focus Sash answers are compared with the log, and usage figures with the usage files. For
matchups, the engine's damage cannot be read from a log, so only the arithmetic, the speed order and the winner are
checked. An answer in an unknown format is reported as ``unread``.
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Any

from scripts.battle_log import Battle
from scripts.review_audit import Audit
from scripts.review_selection import Asked, sash_reference

_ONCE = re.compile(r"Berry|Gem|Multiscale|Shadow Shield")
_RESULT = re.compile(r"\*\*Result:\*\* (.+)")


def _id(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower())


def _expect(audit: Audit, kind: str, ok: bool, detail: str) -> None:
    audit.checked[kind] += 1
    if not ok:
        audit.problems.append(f"{kind}: {detail}")


def audit_lookup(asked: Asked, battle: Battle, answer: str, usage_dir: Path, format_id: str = "") -> Audit:
    """``format_id`` is only needed to confirm that a Pokemon has no usage data."""
    audit = Audit()
    if asked.question.key == "what_if":
        _sash(audit, asked, battle, answer)
    elif asked.question.key == "matchup":
        _matchup(audit, answer)
    else:
        _usage(audit, answer, usage_dir, format_id)
    return audit


def _sash(audit: Audit, asked: Asked, battle: Battle, answer: str) -> None:
    reference = sash_reference(asked, battle)
    side = next(player for player, name in battle.names.items() if name == asked.loser)
    mon = next(m for m in battle.mons if m.player == side and m.name == asked.pokemon)
    assert reference is not None
    own_mega = any(f"{mon.name}-".startswith(f"{base}-") or base.startswith(f"{mon.name}-")
                   for base in (name.split("-Mega")[0] for name in mon.names if "-Mega" in name))
    _expect(audit, "sash Mega", ("Mega Stone" in answer) == own_mega, answer)
    if own_mega:
        return
    if "already held Focus Sash" in answer:
        _expect(audit, "sash already held", mon in battle.sash_holders, answer)
        return
    _expect(audit, "sash missed", mon not in battle.sash_holders, answer)
    knockouts = [(a, a.hits[mon][0]) for a in battle.actions if mon in a.hits and a.hits[mon][1] == 0]
    stated = re.search(r"(?:out from full HP\. |Works\. )(.+?)'s (.+) knocked it out on turn (\d+)(?:, when it had ([\d.]+)% HP| from full HP)", answer)
    if not knockouts:
        fainted = any(fallen is mon for _, fallen in battle.faints)
        _expect(audit, "sash no knockout", ("not from a move's direct damage" if fainted else "never fainted") in answer, answer)
    elif stated is None:
        audit.unread.append(answer)
    else:
        action, hp = knockouts[0]
        _expect(audit, "sash knockout", action.mon.called(stated[1]) and (action.move, action.turn) == (stated[2], int(stated[3])), answer)
        _expect(audit, "sash HP", abs(float(stated[4] or 100) - hp) <= 1, answer)
    if not reference[0]:
        _expect(audit, "sash benefit", "would have left" not in answer, answer)


def _usage(audit: Audit, answer: str, usage_dir: Path, format_id: str) -> None:
    missing = re.fullmatch(r"The app has no usage data for (.+) in this regulation, so it cannot say what is common\.", answer)
    if missing is not None:
        files = sorted(usage_dir.glob(f"{format_id.removesuffix('bo3')}-*.json"))
        known = [path.name for path in files
                 if _id(missing[1]) in map(_id, json.loads(path.read_text(encoding="utf-8"))["data"])]
        _expect(audit, "usage missing", bool(files) and not known, f"{missing[1]} is in {known or 'no file was found'}")
        return
    blocks = re.findall(r"\*\*([^*\n]+?): [^*\n]+\*\* \((\w+)@(\d+)[^\n]*\)\n((?:- .+\n?)+)", answer)
    if not blocks or len(blocks) != len(re.findall(r"rating tier", answer)):  # every list must be read, not only some
        audit.unread.append(answer)
    for species, metagame, cutoff, lines in blocks:
        data = json.loads((usage_dir / f"{metagame}-{cutoff}.json").read_text(encoding="utf-8"))["data"]
        # Data for a base may stand in for one of its other formes (Maushold-Four), but never for a Mega.
        known = [species] if "-Mega" in species else ["-".join(species.split("-")[:cut]) for cut in range(species.count("-") + 1, 0, -1)]
        raw = next((entry for wanted in known for name, entry in data.items() if _id(name) == _id(wanted)), None)
        if raw is None:
            _expect(audit, "usage species", False, f"{species} is not in {metagame}-{cutoff}")
            continue
        sets = sum(raw["Abilities"].values())
        for category, values in re.findall(r"- (Items|Abilities|Moves): (.+)", lines):
            shares: dict[str, Any] = {_id(name): 100 * value / sets for name, value in raw[category].items()}
            for name, figure in re.findall(r"(?:^|, )(.+?) ([\d.]+)%", values):
                actual = shares.get(_id(name))
                _expect(audit, f"usage {category.lower()}", actual is not None and abs(actual - float(figure)) <= 0.1,
                        f"{species} {name} {figure}% ({metagame}-{cutoff}: {actual})")


def _matchup(audit: Audit, answer: str) -> None:
    if "Ask again with the player's name" in answer:
        audit.checked["matchup asks for the player"] += 1
        return
    title = re.search(r"### (.+) against (.+), one on one", answer)
    result = _RESULT.search(answer)
    speed = re.search(r"\*\*Speed:\*\* (.+) moves first with moves of the same priority \((\d+) against (\d+)\)", answer)
    if title is None or result is None:
        audit.unread.append(answer)
        return
    counts: dict[str, tuple[float, float]] = {}
    for user, low, high, told, calculation in re.findall(
            r"- \*\*(.+) into .+:\*\* .+? does ([\d.]+)-([\d.]+)%\. (.+?) Calculation: (.+)", answer):
        fewest = math.ceil(100 / float(high))
        most = math.ceil(100 / float(low)) if float(low) > 0 else math.inf
        once = most != 1 and _ONCE.search(calculation) is not None
        if once or most == math.inf:
            expected, counts[user] = "There is no hit count", (1 if once else fewest, math.inf)
        else:
            hits = f"{most} {'hit' if most == 1 else 'hits'}" if fewest == most else f"{fewest} to {most} hits"
            expected, counts[user] = f"It needs {hits}.", (fewest, most)
        _expect(audit, "matchup hits", told.startswith(expected), f"{user}: {told}")
    # When the slower Pokemon of a pair moves first, the engine applied something (Trick Room), and none is set here.
    if speed is not None:
        _expect(audit, "matchup speed", int(speed[2]) > int(speed[3]), speed[0])
    stated = re.match(r"(?:With these sets, )?(.+?) (wins if its first hit lands|moves first, and every damage roll is a knockout, but)"
                      r"|By the hit counts and speed alone, (.+) is (ahead), but|These numbers do not settle", result[1])
    if stated is None:
        audit.unread.append(answer)
        return
    expected = ("", "")
    for user, rival in ((title[2], title[1]), (title[1], title[2])):  # at most one of them can be ahead
        if user not in counts:
            continue
        needs, first = counts[user][1], speed is not None and speed[1] == user
        if needs == 1 and first:
            expected = (user, "knockout")
        elif rival in counts and (needs < counts[rival][0] or (needs == counts[rival][0] != math.inf and first)):
            expected = (user, "ahead")
    given = (stated[1], "knockout") if stated[1] else (stated[3], "ahead") if stated[3] else ("", "")
    _expect(audit, "matchup winner", given == expected, f"{result[0]} (the figures give {expected})")
    if stated[2] and stated[2].startswith("wins"):
        _expect(audit, "matchup claims a winner", expected == (stated[1], "knockout") and answer.count("damage roll") == 1, result[0])
