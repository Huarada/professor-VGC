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


# -- team change (ADR-133) ------------------------------------------------------------- #

_DECIDED = re.compile(r"\*\*What decided the game:\*\* (Player [AB])'s (.+?) made (\d+) of the (\d+) knockouts against "
                      r"(Player [AB]) \(")
_ROW = re.compile(r"^\| (?!Pokemon |---)(.+?) \| (\d+) \| ([\d.]+)% \| (\d+) \| (\d+) \| (.+?) \|", re.M)
_OTHERS = re.compile(r"^  - Against the others \(engine, one on one\): (.+)\.$", re.M)
_VERDICTS = ("beats ", "loses to ", "neither surely against ")
_JUDGED = re.compile(r"\buseless\b|\bdid (?:the )?least\b(?! for the team\.)|\bwill (?:win|improve)\b", re.I)
_OPTION = re.compile(r"^- \*\*(.+?)\*\*: beat (.+?) in ([\d.]+)% of about (\d+) weighted encounters", re.M)
_SOURCE = re.compile(r"in the usage data\*\* \((\w+)@(\d+)")


def audit_team_change(battle: Battle, answer: str, usage_dir: Path) -> Audit:
    """The knockout count, each Pokemon's moves, damage and knockouts from the raw log, and each option's figures from
    the usage file the answer names. The engine columns cannot be read from a log, so they are not checked."""
    audit = Audit()
    sides = {name: side for side, name in battle.names.items()}
    untouched = re.search(r"The log shows no opposing move that hit (Player [AB])'s Pokemon", answer)
    if untouched is not None:
        side = sides[untouched[1]]
        hit = any(mon.player == side and end < start for action in battle.actions if action.mon.player != side
                  for mon, (start, end) in action.hits.items())
        _expect(audit, "team untouched", not hit, "the log shows a hit")
        return audit
    decided = _DECIDED.search(answer)
    most = re.search(r"no opposing Pokemon knocked out (Player [AB])'s Pokemon; (Player [AB])'s (.+?) hit them the most\.",
                     answer)
    rows = _ROW.findall(answer)
    if (decided is None and most is None) or not rows:
        audit.unread.append(answer)
        return audit
    if decided is not None:
        owner, threat, made, lost, player = decided.groups()
    else:
        player, owner, threat = most.groups()  # type: ignore[union-attr]
    side, rival = sides[player], sides[owner]
    knocked = {(action.mon, mon) for action in battle.actions if action.mon.player == rival
               for mon, (_, end) in action.hits.items() if mon.player == side and end == 0}
    if decided is not None:
        _expect(audit, "team lost", battle.lost(side) == int(lost), f"the log shows {battle.lost(side)}")
        by_threat = sum(1 for attacker, _ in knocked if attacker.called(threat))
        _expect(audit, "team threat knockouts", by_threat == int(made), f"the log shows {by_threat}")
    else:
        dealt: dict[str, float] = {}
        for action in battle.actions:
            if action.mon.player == rival:
                dealt[action.mon.name] = dealt.get(action.mon.name, 0.0) + sum(
                    start - end for mon, (start, end) in action.hits.items() if mon.player == side)
        top = max(dealt, key=lambda name: dealt[name], default="")
        _expect(audit, "team threat damage", not knocked and top and any(
            mon.called(threat) for mon in battle.mons if mon.name == top), f"knocked {len(knocked)}, most {top}")
    # ADR-138: never a verdict on a Pokemon's worth from damage, never one on one as a sure team improvement
    _expect(audit, "team no worth verdict", not _JUDGED.search(answer), str(_JUDGED.search(answer)))
    for species, used, dealt, kos, _, support in rows:
        mine = [action for action in battle.actions if action.mon.player == side and action.mon.called(species)]
        listed = [] if support == "none" else support.split(", ")
        _expect(audit, "team support moves used", all(any(action.move == move for action in mine) for move in listed),
                f"{species}: {support}")
        hits = [(start, end) for action in mine for mon, (start, end) in action.hits.items() if mon.player != side]
        _expect(audit, "team moves used", len(mine) == int(used), f"{species}: the log shows {len(mine)}")
        _expect(audit, "team damage dealt", abs(sum(start - end for start, end in hits) - float(dealt)) <= max(1.0, len(hits)),
                f"{species}: the log shows {sum(start - end for start, end in hits):g}")
        _expect(audit, "team knockouts", sum(end == 0 for _, end in hits) == int(kos), f"{species}")
    options = _OPTION.findall(answer)
    source = _SOURCE.search(answer)
    if options and source is None:
        audit.unread.append(answer)
        return audit
    if options:
        _expect(audit, "team option not a guarantee", "is not a guarantee that the team does better" in answer, "")
    others = [mon for mon in battle.mons if mon.player == rival and not mon.called(threat)]
    for told in _OTHERS.findall(answer):  # each other Pokemon the opponent brought, once
        named = [name for part in told.split("; ") for verdict in _VERDICTS if part.startswith(verdict)
                 for name in part[len(verdict):].split(", ")]
        matched = {id(mon) for name in named for mon in others if mon.called(name)}
        _expect(audit, "team option others", len(named) == len(others) == len(matched),
                f"{told} | the log: {[mon.name for mon in others]}")
    _expect(audit, "team option others shown", not others or len(_OTHERS.findall(answer)) == len(options),
            f"{len(_OTHERS.findall(answer))} of {len(options)}")
    if source is not None:
        data = json.loads((usage_dir / f"{source[1]}-{source[2]}.json").read_text(encoding="utf-8"))["data"]
        brought = {name for mon in battle.mons if mon.player == side for name in mon.names}
        for name, target, share, encounters in options:
            # Data for a base stands in for its other formes (Sinistcha-Masterpiece), never for a Mega, as in _usage.
            known = [target] if "-Mega" in target else ["-".join(target.split("-")[:cut]) for cut in range(target.count("-") + 1, 0, -1)]
            block = next((entry for wanted in known for key, entry in data.items() if _id(key) == _id(wanted)), {})
            entry = (block.get("Checks and Counters") or {}).get(name)
            n, p = (entry["n"], entry["p"]) if isinstance(entry, dict) else (entry[0], entry[1]) if entry else (None, None)
            _expect(audit, "team option figures", n is not None and p is not None and abs(n - int(encounters)) <= 0.5
                    and abs(p * 100 - float(share)) <= 0.05, f"{name} against {target}: {entry}")
            _expect(audit, "team option share", float(share) > 50, f"{name} {share}%")
            _expect(audit, "team option new", name not in brought and target == threat, f"{name}")
    return audit
