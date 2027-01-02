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

_DRAINS = {"Matcha Gotcha": 50, "Giga Drain": 50, "Drain Punch": 50, "Horn Leech": 50, "Leech Life": 50, "Bitter Blade": 50, "Parabolic Charge": 50,
           "Draining Kiss": 75, "Oblivion Wing": 75}
_BLOCKS_HEALING = re.compile(r"Knock Off|Psychic Noise|Bug Bite|Pluck")
_ONCE = re.compile(r"Berry|Gem|Multiscale|Shadow Shield")
_BRINGS = {"Drizzle": "rain", "Drought": "sun", "Orichalcum Pulse": "sun", "Sand Stream": "sand", "Snow Warning": "snow"}
_SURGES = {"Grassy Surge": "Grassy", "Psychic Surge": "Psychic", "Electric Surge": "Electric", "Hadron Engine": "Electric", "Misty Surge": "Misty"}
_SHOWDOWN = {"RainDance": "rain", "SunnyDay": "sun", "Sandstorm": "sand", "Snow": "snow", "Snowscape": "snow"}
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
        _matchup(audit, answer, battle)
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
        for figure in re.findall(r"- On ([\d.]+)% of teams", lines):
            _expect(audit, "usage teams", abs(100 * raw.get("usage", 0.0) - float(figure)) <= 0.01, f"{species} on {figure}% of teams")
        for listed in re.findall(r"- Most common spreads: (.+)", lines):
            ranked = sorted(raw["Spreads"], key=lambda spread: -raw["Spreads"][spread])
            for place, spread in enumerate(listed.split("; ")):
                figures = [spread.split(" (")[0], *re.findall(r"(\d+) [A-Z]", spread)]
                _expect(audit, "usage spreads", place < len(ranked) and re.split("[:/]", ranked[place]) == figures,
                        f"{species} {spread}")
        for category, values in re.findall(r"- (Items|Abilities|Moves): (.+)", lines):
            shares: dict[str, Any] = {_id(name): 100 * value / sets for name, value in raw[category].items()}
            for name, figure in re.findall(r"(?:^|, )(.+?) ([\d.]+)%", values):
                actual = shares.get(_id(name))
                _expect(audit, f"usage {category.lower()}", actual is not None and abs(actual - float(figure)) <= 0.1,
                        f"{species} {name} {figure}% ({metagame}-{cutoff}: {actual})")


def _drained(calculations: dict[str, str], user: str, target: str, high: float) -> tuple[float, float]:
    """What the target heals each turn with its own move, in percent of its HP, from the two calculation lines."""
    share = next((part for move, part in _DRAINS.items() if move in calculations.get(target, "").split(" vs. ")[0]), 0)
    dealt, taken = (re.search(r": (\d+)-(\d+) \(", calculations.get(who, "")) for who in (target, user))
    if not share or dealt is None or taken is None or high <= 0 or "Psychic Noise" in calculations[user]:
        return 0.0, 0.0
    full = int(taken[2]) / (high / 100)
    return round(int(dealt[1]) * share / full, 1), round(int(dealt[2]) * share / full, 1)


def _healed(damage: float, item: str, drained: float = 0.0) -> float:
    """Hits to knock out, in hundredths of a percent: Sitrus Berry gives 25% once at half HP or less, Leftovers 6.25% after each turn."""
    left, hit, berry = 10_000, round(damage * 100), item == "Sitrus Berry"
    for number in range(1, 1001):
        left -= hit
        if left <= 0:
            return number
        if berry and left <= 5_000:
            left, berry = left + 2_500, False
        left = min(10_000, left + round(drained * 100) + (625 if item == "Leftovers" else 0))
    return math.inf


def _matchup(audit: Audit, answer: str, battle: Battle) -> None:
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
    sides = {name: side for side, name in battle.names.items()}
    lines = re.findall(r"- \*\*(.+) into (.+):\*\* .+? does ([\d.]+)-([\d.]+)%\. (.+?) Calculation: (.+)", answer)
    calculations = {line[0]: line[5] for line in lines}
    for user, target, low, high, told, calculation in lines:
        drained = _drained(calculations, user, target, float(high))
        fewest = math.ceil(100 / float(high))
        most = math.ceil(100 / float(low)) if float(low) > 0 else math.inf
        once = most != 1 and _ONCE.search(calculation.replace("Sitrus Berry", "")) is not None
        if once or most == math.inf:
            expected, counts[user] = "There is no hit count", (1 if once else fewest, math.inf)
        else:
            hits = f"{most} {'hit' if most == 1 else 'hits'}" if fewest == most else f"{fewest} to {most} hits"
            expected, counts[user] = f"It needs {hits}.", (fewest, most)
        saved = re.search(r"because (a likely Focus Sash|Focus Sash|Sturdy) stops a knockout from full HP", told)
        owner, _, species = target.partition("'s ")
        item = next((held for mon, held in battle.first_items.items() if mon.player == sides.get(owner) and mon.called(species)), "")
        one_hit = float(high) >= 100 and not re.search(r"\(\d+ hits\)", calculation)
        if saved:
            guess = saved[1].startswith("a likely")
            expected, counts[user] = f"It needs {'1 to 2' if guess else '2'} hits, {saved[0]}.", (1 if guess else 2, 2)
            shown = {"a likely Focus Sash": item == "", "Focus Sash": item == "Focus Sash", "Sturdy": True}[saved[1]]
            _expect(audit, "matchup saved", one_hit and shown, f"{target} showed {item}: {told}")
        elif item == "Focus Sash" and one_hit and "Parental Bond" not in calculation:
            _expect(audit, "matchup saved", False, f"{target} held a Focus Sash: {told}")
        # Leftovers only shows when it heals, so the first item the log names can be missing.
        held = item or next(("Leftovers" for mon, seen in battle.items.items()
                             if mon.player == sides.get(owner) and mon.called(species) and "Leftovers" in seen), "")
        healed = re.search(r"because (a likely )?(Sitrus Berry|Leftovers) heals", told)
        heals = re.search(r"(?:because|and) (?!a likely|Sitrus|Leftovers)([A-Z][\w ]+) heals ([\d.]+)-([\d.]+)% each turn", told)
        if healed or (drained[1] and not saved and not once):
            item_now, item_most = ("" if healed[1] else healed[2], healed[2]) if healed else ("", "")
            fewest, most = _healed(float(high), item_now, drained[0]), _healed(float(low), item_most, drained[1])
            changed = (fewest, most) != (_healed(float(high), item_now), _healed(float(low), item_most))
            _expect(audit, "matchup draining", (heals is not None) == (changed and most != math.inf)
                    and (heals is None or (heals[1] in _DRAINS and (float(heals[2]), float(heals[3])) == drained)), f"{told} (the figures give {drained})")
            why = f", {healed[0]}" if healed else ", because" if heals else "."
            expected = "There is no hit count" if most == math.inf else f"It needs {f'{most}' if fewest == most else f'{fewest} to {most}'} {'hit' if most == 1 else 'hits'}{why}"
            counts[user] = fewest, most
        if healed:
            _expect(audit, "matchup healing", held == ("" if healed[1] else healed[2]), f"{target} showed {held}: {told}")
        elif held in ("Sitrus Berry", "Leftovers") and not once and not drained[1] and not _BLOCKS_HEALING.search(calculation):
            _expect(audit, "matchup healing", all(_healed(float(roll), held) == _healed(float(roll), "") for roll in (low, high)), f"{target} held {held}: {told}")
        _expect(audit, "matchup hits", told.startswith(expected), f"{user}: {told}")
    told = re.search(r"at full HP, in (rain|sun|sand|snow) from ([A-Z][\w ]+?) (?:and \w+ Terrain from [\w ]+ )?that (?:is|are) assumed to stay", answer)
    ground = re.search(r"at full HP, in (?:\w+ from [\w ]+ and )?(\w+) Terrain from ([A-Z][\w ]+?) that (?:is|are) assumed to stay", answer)
    used = {weather.lower() for weather in re.findall(r"Calculation: .+? in (Rain|Sun|Sand|Snow)\b", answer)}
    _expect(audit, "matchup field weather", _BRINGS.get(told[2]) == told[1] and used <= {told[1]} if told else not used, f"{told and told[0]}, used {used}")
    stood = set(re.findall(r"vs\. .+? in (?:\w+ and )?(\w+) Terrain\b", answer))
    _expect(audit, "matchup field terrain", _SURGES.get(ground[2]) == ground[1] and stood <= {ground[1]} if ground else not stood, f"{ground and ground[0]}, used {stood}")
    if "brings a different weather" in answer or "no weather (each one brings a different one" in answer:  # the log has to show the weather named, or that there was none to name
        pair = [next((mon for mon in battle.mons if sides.get(owner) == mon.player and mon.called(species)), None)
                for owner, species in (label.split("'s ", 1) for label in title.groups())]
        seen = [_SHOWDOWN.get(action.weather, "") for action in battle.actions if all(mon in action.active for mon in pair)]
        own = {_SHOWDOWN.get(name, "") for mon, brought in battle.weathers.items() if mon in pair for name in brought}
        last = next((name for name in reversed(seen) if name in own | ({told[1]} if told else set())), "")
        _expect(audit, "matchup last weather", last == (told[1] if told else ""), f"{told and told[0]}, the log shows {seen}")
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


# -- one turn, one faint, luck (ADR-145) ----------------------------------------------- #

_USED = re.compile(r"^- (?:Turn (\d+): )?(.+?)'s (.+?) used (.+?)(?= \(| — |$)", re.M)
_HP_LEFT = re.compile(r"(?:^|; )(.+?)'s ([^;]+?) (?:([\d.]+)%|(fainted))(?=;|\.$)")
_FELL = re.compile(r"^It fainted on turn (\d+): (.+?)'s (.+?)(, its own partner,)? used (.+?), which (?:took it from ([\d.]+)% HP "
                   r"to 0%|took its last HP)( \(critical hit\))?\.$", re.M)
_TAKEN = re.compile(r"^- Turn (\d+): (.+?)'s (.+?)'s (.+) took it from (?:([\d.]+)%|unknown) to ([\d.]+)% HP( \(critical hit\))?\.$", re.M)
_CRIT = re.compile(r"^- Turn (\d+): (.+?)'s (.+?)'s (.+) was a critical hit on (.+?)'s (.+)\.$", re.M)
_MISS = re.compile(r"^- Turn (\d+): (.+?)'s (.+?)'s (.+) missed (.+?)'s (.+)\.$", re.M)


def audit_game_log(battle: Battle, answer: str) -> Audit:
    """Every move, HP, faint, critical hit and miss these answers print, and that none is left out."""
    audit = Audit()
    sides = {name: side for side, name in battle.names.items()}
    turn = re.match(r"### Turn (\d+)\n", answer)
    faint = re.match(r"### (?:Why )?(.+?)'s (.+?)(?: fainted)?\n", answer)
    if turn is not None:
        _turn(audit, battle, answer, int(turn[1]), sides)
    elif (shown := re.match(r"### What the log shows about (.+?)'s (.+)\n", answer)) is not None:
        _shown(audit, battle, answer, sides.get(shown[1]), shown[2])
    elif (did := re.match(r"### What (.+?)'s (.+) did\n", answer)) is not None:
        _did(audit, battle, answer, sides.get(did[1]), did[2])
    elif answer.startswith("### What each Pokemon did"):
        _totals(audit, battle, answer, sides)
    elif answer.startswith("### Luck in this game"):
        _luck(audit, battle, answer, sides)
    elif faint is not None and faint[1] in sides:
        _faint(audit, battle, answer, sides, sides[faint[1]], faint[2])
    else:
        audit.unread.append(answer)
    return audit


def _turn(audit: Audit, battle: Battle, answer: str, turn: int, sides: dict[str, str]) -> None:
    told = [(sides.get(owner), mon, move) for _, owner, mon, move in _USED.findall(answer)]
    actions = [action for action in battle.actions if action.turn == turn]
    _expect(audit, "turn moves in order", len(told) == len(actions) and all(
        action.mon.player == side and action.mon.called(mon) and action.move == move
        for (side, mon, move), action in zip(told, actions)), f"{told} | {[(a.mon.name, a.move) for a in actions]}")
    for owner, name, when in re.findall(r"^(.+?)'s (.+?) had already fainted, on turn (\d+)\.$", answer, re.M):
        _expect(audit, "already fainted", int(when) < turn and any(
            fell == int(when) and mon.player == sides.get(owner) and mon.called(name) for fell, mon in battle.faints), f"{owner} {name} {when}")
    lost = re.search(r"\*\*Pokemon lost by the end of the turn:\*\* (.+)\.", answer)
    told_lost = {sides.get(owner): int(count) for owner, _, count in (entry.rpartition(": ") for entry in lost[1].split("; "))} if lost else {}
    _expect(audit, "turn Pokemon lost", told_lost == {side: battle.lost(side, turn) for side in battle.names}, f"{told_lost}")
    line = re.search(r"\*\*HP at the end of the turn:\*\* (.+)", answer)
    left = battle.end_hp.get(turn, {mon: mon.hp for mon in battle.mons})  # the log can stop in the middle of a turn
    if line is None:
        _expect(audit, "turn HP shown", not left, answer)
        return
    found = _HP_LEFT.findall(line[1])
    _expect(audit, "turn HP complete", len(found) == len(left), f"{found} | {[(m.name, hp) for m, hp in left.items()]}")
    for owner, name, percent, _ in found:
        match = [hp for mon, hp in left.items() if mon.player == sides.get(owner) and mon.called(name)]
        _expect(audit, "turn HP", any(abs(hp - float(percent or 0)) <= 1 for hp in match), f"{owner} {name} {percent}: {match}")


def _shown(audit: Audit, battle: Battle, answer: str, side: str | None, species: str) -> None:
    mon = next((m for m in battle.mons if m.player == side and m.called(species)), None)
    listed = re.search(r"^- Moves: (.+?)(?: \(a set has four\))?$", answer, re.M)
    item = re.search(r"^- Item: (.+)$", answer, re.M)
    if listed is None or item is None:
        audit.unread.append(answer)
        return
    moves = set() if listed[1] == "none shown" else set(listed[1].split(", "))
    logged = mon.moves if mon is not None else set()
    if side not in battle.sheets:  # an open team sheet shows moves and items the battle does not
        _expect(audit, "shown moves", moves <= logged, f"{moves} | {logged}")
        items = battle.items.get(mon, set()) if mon is not None else set()
        received = mon is not None and battle.first_items.get(mon) == ""  # its own item can stay unknown after a Trick
        _expect(audit, "shown item", item[1] in items or (item[1] == "not shown" and (not items or received)), f"{item[1]} | {items}")


def _totals(audit: Audit, battle: Battle, answer: str, sides: dict[str, str]) -> None:
    rows = re.findall(r"^\| (.+?)'s (.+?) \| (\d+) \| ([\d.]+)% \| (\d+) \|$", answer, re.M)
    _expect(audit, "totals rows", len(rows) == len(battle.mons), f"{len(rows)} | {len(battle.mons)}")
    _expect(audit, "totals order", [float(row[3]) for row in rows] == sorted((float(row[3]) for row in rows), reverse=True), answer)
    for owner, species, used, dealt, kos in rows:
        mine = [action for action in battle.actions if action.mon.player == sides.get(owner) and action.mon.called(species)]
        hits = [(start, end) for action in mine for mon, (start, end) in action.hits.items() if mon.player != sides.get(owner)]
        _expect(audit, "totals", len(mine) == int(used) and sum(end == 0 for _, end in hits) == int(kos)
                and abs(sum(start - end for start, end in hits) - float(dealt)) <= max(1.0, len(hits)), f"{owner} {species}")


def _did(audit: Audit, battle: Battle, answer: str, side: str | None, species: str) -> None:
    told = [(int(turn), move) for turn, _, _, move in _USED.findall(answer) if turn]
    mine = [action for action in battle.actions if action.mon.player == side and action.mon.called(species)]
    listed = re.search(r"\*\*Its HP at the end of each turn:\*\* (.+)\.$", answer, re.M)
    shown = {int(turn): float(hp) for turn, hp in re.findall(r"turn (\d+): ([\d.]+)%", listed[1])} if listed else {}
    left = {turn: hp for turn, mons in battle.end_hp.items() for mon, hp in mons.items()
            if turn and mon.player == side and mon.called(species)}
    if battle.turns not in battle.end_hp and battle.turns in shown:  # the log can stop in the middle of a turn
        left[battle.turns] = shown[battle.turns]
    _expect(audit, "did HP", shown.keys() == left.keys() and all(abs(shown[turn] - hp) <= 1 for turn, hp in left.items()),
            f"{shown} | {left}")
    _expect(audit, "did moves", told == [(action.turn, action.move) for action in mine], f"{told}")
    total = re.search(r"It used (\d+) moves?, dealt ([\d.]+)% damage .* made (\d+) knockouts?\.", answer)
    if total is None:
        _expect(audit, "did nothing", not mine and "It used no move" in answer, answer)
        return
    hits = [(start, end) for action in mine for mon, (start, end) in action.hits.items() if mon.player != side]
    _expect(audit, "did totals", len(mine) == int(total[1]) and sum(end == 0 for _, end in hits) == int(total[3])
            and abs(sum(start - end for start, end in hits) - float(total[2])) <= max(1.0, len(hits)), total[0])


def _faint(audit: Audit, battle: Battle, answer: str, sides: dict[str, str], side: str, species: str) -> None:
    mon = next((m for m in battle.mons if m.player == side and m.called(species)), None)
    if mon is None:
        audit.unread.append(answer)
        return
    fell = [turn for turn, fallen in battle.faints if fallen is mon]
    hits = [(action, *action.hits[mon]) for action in battle.actions if mon in action.hits]
    last = [hit for hit in hits if hit[2] == 0]
    causes = list(_FELL.finditer(answer))
    indirect = [int(turn) for turn in re.findall(r"It fainted on turn (\d+), but not from the direct damage of a move", answer)]
    if not causes and not indirect and "did not faint in this game" not in answer:
        audit.unread.append(answer)
        return
    _expect(audit, "faint turns", sorted([*(int(cause[1]) for cause in causes), *indirect]) == fell, f"{answer} | {fell}")
    _expect(audit, "faint indirect", not {hit[0].turn for hit in last} & set(indirect), answer)
    _expect(audit, "faint causes", len(causes) == len(last), f"{len(causes)} | {len(last)}")
    for stated, (action, before, _) in zip(causes, last):
        _expect(audit, "faint cause", int(stated[1]) == action.turn and action.mon.player == sides.get(stated[2])
                and action.mon.called(stated[3]) and action.move == stated[5], stated[0])
        _expect(audit, "faint partner", bool(stated[4]) == (action.mon.player == side), stated[0])
        _expect(audit, "faint HP", stated[6] is None or abs(float(stated[6]) - before) <= 1, f"{stated[0]} | {before}")
    others = [hit for hit in hits if 0 < hit[2] < hit[1]]
    told = _TAKEN.findall(answer)
    _expect(audit, "faint hits", len(told) == len(others), f"{told} | {[(a.turn, a.move, b, c) for a, b, c in others]}")
    for (turn, owner, name, move, before_hp, after, _), (action, start, end) in zip(told, others):
        _expect(audit, "faint hit", (int(turn), sides.get(owner), move) == (action.turn, action.mon.player, action.move)
                and action.mon.called(name) and (not before_hp or abs(float(before_hp) - start) <= 1)
                and abs(float(after) - end) <= 1, f"{turn} {move} {before_hp}-{after} | {action.turn} {action.move} {start}-{end}")


def _luck(audit: Audit, battle: Battle, answer: str, sides: dict[str, str]) -> None:
    for kind, tag, target_part, told in (("luck crits", "-crit", 2, _CRIT.findall(answer)), ("luck misses", "-miss", 3, _MISS.findall(answer))):
        logged = [(action, line.split("|")[target_part].split(":")[0][:2], line.split("|")[target_part].split(": ")[-1])
                  for action in battle.actions for line in action.lines
                  if line.split("|")[1] == tag and len(line.split("|")) > target_part and line.split("|")[target_part].strip()]
        _expect(audit, kind, len(told) == len(dict.fromkeys(logged)), f"{told} | {[(a.turn, a.move, t) for a, _, t in logged]}")
        for turn, owner, name, move, victim_owner, _victim in told:
            _expect(audit, f"{kind} listed", any(
                (action.turn, action.mon.player, action.move, side) == (int(turn), sides.get(owner), move, sides.get(victim_owner))
                and action.mon.called(name) and any(
                    mon.player == side and mon.called(_victim) and (mon.called(shown) or shown in mon.names) for mon in battle.mons)
                for action, side, shown in logged), f"turn {turn} {name} {move}")


# -- team change (ADR-133) ------------------------------------------------------------- #

_DECIDED = re.compile(r"\*\*What decided the game:\*\* (Player [AB])'s (.+?) made (\d+) of the (\d+) knockouts against "
                      r"(Player [AB]) \(")
_ROW = re.compile(r"^\| (?!Pokemon |---)(.+?) \| (\d+) \| ([\d.]+)% \| (\d+) \| (\d+) \| (.+?) \|", re.M)
_OTHERS = re.compile(r"^  - Against the others \(engine, one on one\): (.+)\.$", re.M)
_VERDICTS = ("beats ", "loses to ", "neither surely against ")
_JUDGED = re.compile(r"\buseless\b|\bdid (?:the )?least\b(?! for the team\.)|\bwill (?:win|improve)\b", re.I)
_OPTION = re.compile(r"^- \*\*(.+?)\*\*: beat (.+?) in ([\d.]+)% of about (\d+) weighted encounters", re.M)
_BY_ENGINE = re.compile(r"^- \*\*(.+?)\*\*: beats (.+?) by the engine's hit counts", re.M)
_TEAMMATES = re.compile(r"Teammates: (\w+)@(\d+)")
_FIT = re.compile(r"^- \*\*(.+?)\*\*: .+\n  - Fit with the team: on ([\d.]+)% of all teams, (?:but on (.+)|and not more often on teams like this one)\.$", re.M)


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
    options, by_engine = _OPTION.findall(answer), _BY_ENGINE.findall(answer)
    source = re.search(r"\(Checks and Counters: (\w+)@(\d+)", answer)
    for problem in audit_fit(answer, usage_dir):
        _expect(audit, "team option fit", False, problem)
    for name, target in by_engine:
        _expect(audit, "team option new", target == threat and name not in {known for mon in battle.mons if mon.player == side for known in mon.names}, name)
    if options and source is None:
        audit.unread.append(answer)
        return audit
    if options or by_engine:
        _expect(audit, "team option not a guarantee", "is not a guarantee that the team does better" in answer, "")
    others = [mon for mon in battle.mons if mon.player == rival and not mon.called(threat)]
    for told in _OTHERS.findall(answer):  # each other Pokemon the opponent brought, once
        named = [name for part in told.split("; ") for verdict in _VERDICTS if part.startswith(verdict)
                 for name in part[len(verdict):].split(", ")]
        matched = {id(mon) for name in named for mon in others if mon.called(name)}
        _expect(audit, "team option others", len(named) == len(others) == len(matched),
                f"{told} | the log: {[mon.name for mon in others]}")
    _expect(audit, "team option others shown", not others or len(_OTHERS.findall(answer)) == len(options) + len(by_engine),
            f"{len(_OTHERS.findall(answer))} of {len(options) + len(by_engine)}")
    if source is not None:
        data = json.loads((usage_dir / f"{source[1]}-{source[2]}.json").read_text(encoding="utf-8"))["data"]
        brought = {name for mon in battle.mons if mon.player == side for name in mon.names}
        megas = [name for mon in battle.mons if mon.player == rival and mon.called(threat) for name in mon.names if "-Mega" in name]
        for name, target, share, encounters in options:
            _option(audit, data, name, target, share, encounters)
            _expect(audit, "team option new", name not in brought and target == (megas or [threat])[-1], f"{name} against {target}")
    return audit


def audit_fit(answer: str, usage_dir: Path) -> list[str]:
    """The fit figures that the Teammates tables of the named usage file do not confirm; a Mega counts with its base (ADR-159)."""
    source, said = _TEAMMATES.search(answer), _FIT.findall(answer)
    if not said:
        return []
    if source is None:
        return ["the answer names no Teammates file"]
    data = json.loads((usage_dir / f"{source[1]}-{source[2]}.json").read_text(encoding="utf-8"))["data"]

    def preview(name: str) -> str:
        return {"Floette-Mega": "Floette-Eternal", "Meowstic-M-Mega": "Meowstic"}.get(name, name.partition("-Mega")[0])

    def formes(name: str) -> list[str]:
        """The entries that count as this Pokemon. A forme without an entry (Maushold-Four) is read from its base's, as in _usage."""
        base = preview(name)
        own = [key for key in data if preview(key) == base]
        parts = base.split("-")
        shorter = ["-".join(parts[:cut]) for cut in range(len(parts) - 1, 0, -1)] if base not in data and "-Mega" not in name else []
        return own + [key for key in shorter if key in data][:1]

    problems = []
    for name, usage, near in said:
        total = 100 * sum(data[key].get("usage", 0.0) for key in formes(name))
        if abs(total - float(usage)) > 0.11:
            problems.append(f"{name}: on {total:.1f}% of teams, not {usage}%")
        for share, mate in re.findall(r"([\d.]+)% of those with ([^,]+?)(?=, [\d.]+%|$)", near):
            users = sum(sum(data[key]["Abilities"].values()) for key in formes(mate))
            real = 100 * sum(weight for key in formes(mate) for other, weight in data[key].get("Teammates", {}).items() if preview(other) == preview(name)) / users if users else 0.0
            if abs(real - float(share)) > 0.11:
                problems.append(f"{name} with {mate}: {real:.1f}%, not {share}%")
    return problems


def _option(audit: Audit, data: dict[str, Any], name: str, target: str, share: str, encounters: str) -> None:
    """One Checks and Counters figure against the usage file the answer names."""
    # Data for a base stands in for its other formes (Sinistcha-Masterpiece), never for a Mega, as in _usage.
    known = [target] if "-Mega" in target else ["-".join(target.split("-")[:cut]) for cut in range(target.count("-") + 1, 0, -1)]
    block = next((entry for wanted in known for key, entry in data.items() if _id(key) == _id(wanted)), {})
    entry = (block.get("Checks and Counters") or {}).get(name)
    n, p = (entry["n"], entry["p"]) if isinstance(entry, dict) else (entry[0], entry[1]) if entry else (None, None)
    _expect(audit, "team option figures", n is not None and p is not None and abs(n - int(encounters)) <= 0.5
            and abs(p * 100 - float(share)) <= 0.05, f"{name} against {target}: {entry}")
    _expect(audit, "team option share", n is not None and float(share) - 100 * (entry["d"] if isinstance(entry, dict) else entry[2]) > 49.9, f"{name} {share}%: {entry}")


def audit_counters(answer: str, usage_dir: Path) -> Audit:
    """The figures of a counters answer (ADR-145). The engine figures cannot be read from a file."""
    audit = Audit()
    source = re.search(r"\*\*Most reliable in the usage data\*\* \((\w+)@(\d+)", answer)
    options = _OPTION.findall(answer)
    if source is None or not options:
        if "has no Checks and Counters entry" not in answer:
            audit.unread.append(answer)
        return audit
    _expect(audit, "team option not a guarantee", "is not a guarantee that a team does better" in answer, "")
    data = json.loads((usage_dir / f"{source[1]}-{source[2]}.json").read_text(encoding="utf-8"))["data"]
    title = re.match(r"### Pokemon that beat (.+)\n", answer)
    told = re.search(r"counts (.+?) and its Mega Evolutions apart\. These figures are for (.+?)\.\n", answer)
    for name, target, share, encounters in options:
        _option(audit, data, name, target, share, encounters)
        _expect(audit, "counter forme", title is not None and target == title[1] and ("-Mega" in target) == (told is not None)
                and (told is None or (target == told[2] and told[1] != target)), f"{name} against {target}")
    return audit
