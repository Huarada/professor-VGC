"""Check the topic answers (leads, knockouts, field, Protect, switches...) against the raw Showdown log (ADR-146).

Like the other audits, it reads the log by itself and imports nothing from ``src``: a parser bug must not agree with itself.
"""

from __future__ import annotations

import re

from scripts.battle_log import Battle, Mon, read_battle
from scripts.lookup_audit import _expect
from scripts.review_audit import Audit

_USED = re.compile(r"^- Turn (\d+): (.+?)'s (.+?) used (.+?)(?= \(| — |$)", re.M)
_KO = re.compile(r"^(\d+)\. Turn (\d+): (.+?)'s (.+?) (?:was knocked out by (.+?)'s (.+?) with (.+)|(fainted), but .+? hit it)\. "
                 r"Pokemon lost so far: (.+)\.$", re.M)
_SPAN = re.compile(r"^- (.+?)(?: for (.+?))?: (?:from (?:the start of the game|turn (\d+)) to (?:turn (\d+)|(the end of the game))|only on turn (\d+)|only before turn 1)"
                   r"(?:, set up by (.+?)'s (.+))?\.$", re.M)
_WEATHER = {"RainDance": "Rain", "SunnyDay": "Sun", "Sandstorm": "Sand", "Snowscape": "Snow", "Snow": "Snow", "Hail": "Snow"}
_SCREENS = ("Reflect", "Light Screen", "Aurora Veil")
_BLOCKING = ("Protect", "Detect", "Spiky Shield", "King's Shield", "Baneful Bunker", "Silk Trap", "Burning Bulwark", "Obstruct",
             "Endure", "Wide Guard", "Quick Guard")
Window = tuple[str, str, int, int]  # name, side, first turn, last turn


def _name(text: str) -> str:
    return text.split(": ")[-1].strip()


def _windows(log: str, starts: tuple[str, ...], ends: tuple[str, ...], turns: int) -> list[Window]:
    """Every effect between its start and end lines; ``side`` is empty for a field effect."""
    turn, up, found = 0, {}, []
    for line in log.splitlines():
        parts = line.split("|")
        if len(parts) < 3:
            continue
        if parts[1] == "turn":
            turn = int(parts[2])
        elif parts[1] in (*starts, *ends):
            sided = parts[1].startswith("-side")
            key = (_name(parts[3 if sided else 2]), parts[2][:2] if sided else "")
            if parts[1] in starts and key[0].endswith(" Terrain"):  # a new terrain replaces the old one without an end line
                found += [(*old, up.pop(old), turn) for old in list(up) if old[0].endswith(" Terrain")]
            if parts[1] in starts:
                up.setdefault(key, turn)
            elif key in up:
                found.append((*key, up.pop(key), turn))
    return found + [(*key, start, turns) for key, start in up.items()]


def _weather(log: str, turns: int) -> list[Window]:
    turn, name, start, found = 0, "", 0, []
    for line in log.splitlines():
        parts = line.split("|")
        if len(parts) > 2 and parts[1] == "turn":
            turn = int(parts[2])
        if len(parts) < 3 or parts[1] != "-weather" or "[upkeep]" in line:
            continue
        new = "" if parts[2] == "none" else _WEATHER.get(parts[2], parts[2])
        if name and new != name:
            found.append((name, "", start, turn))
        if new and new != name:
            start = turn
        name = new
    return found + ([(name, "", start, turns)] if name else [])


def _spans(answer: str, sides: dict[str, str], turns: int) -> list[Window]:
    told = []
    for name, owner, start, end, last, only, _, _ in _SPAN.findall(answer):
        first = int(only or start or 0)
        told.append((name, sides.get(owner, "?") if owner else "", first, turns if last else int(only or end or 0)))
    return told


def audit_topic(log: str, answer: str) -> Audit:
    """Each fact the block prints, and that the block leaves none out."""
    audit, battle = Audit(), read_battle(log)
    sides = {name: side for side, name in battle.names.items()}
    title = answer.split("\n", 1)[0].removeprefix("### ")
    if title == "Leads":
        for owner, names in re.findall(r"^- (.+?) led (.+)\.$", answer, re.M):
            leads = battle.leads[sides[owner]]
            told = names.split(" and ")
            _expect(audit, "leads", len(told) == len(leads) and all(any(mon.called(name) for mon in leads) for name in told), answer)
        _expect(audit, "leads of both", answer.count(" led ") == sum(bool(leads) for leads in battle.leads.values()), answer)
    elif title == "Pokemon brought":
        blocks = re.findall(r"\*\*(.+?)\*\*\n- Entered the battle: (.+)\n- Never entered: (.+)", answer)
        _expect(audit, "brought sides", len(blocks) == 2, answer)
        for owner, entered, _ in blocks:
            mine = [mon for mon in battle.mons if mon.player == sides.get(owner)]
            told = [] if entered == "none" else entered.split(", ")
            _expect(audit, "brought", len(told) == len(mine) and all(any(
                mon.called(name.removesuffix(" (lead)")) and (mon in battle.leads[mon.player]) == name.endswith(" (lead)")
                for mon in mine) for name in told), f"{owner} {entered}")
    elif title == "Knockouts, in order":
        _knockouts(audit, battle, answer, sides)
    elif title == "Result":
        _result(audit, battle, answer, sides)
    elif title == "Speed control":
        wanted = [w for w in _windows(log, ("-sidestart", "-fieldstart"), ("-sideend", "-fieldend"), battle.turns)
                  if w[0] in ("Tailwind", "Trick Room")]
        _same(audit, "speed", _spans(answer, sides, battle.turns), wanted)
        for name in ("Tailwind", "Trick Room"):
            _expect(audit, "speed none", (f"- {name} was never up" in answer) != any(w[0] == name for w in wanted), answer)
        for name, _, start, _, _, only, owner, species in _SPAN.findall(answer):
            _expect(audit, "speed setter", not owner or any(
                action.move == name and action.turn == int(only or start) and action.mon.player == sides.get(owner)
                and action.mon.called(species) for action in battle.actions), f"{name} {owner} {species}")
    elif title == "Weather":
        _same(audit, "weather", _spans(answer, sides, battle.turns), _weather(log, battle.turns))
    elif title == "Field: terrain":
        wanted = [(name.removesuffix(" Terrain"), *rest) for name, *rest in
                  _windows(log, ("-fieldstart",), ("-fieldend",), battle.turns) if name.endswith(" Terrain")]
        _same(audit, "terrain", [(name.removesuffix(" Terrain"), *rest) for name, *rest in _spans(answer, sides, battle.turns)], wanted)
    elif title == "Field: screens":
        _same(audit, "screens", _spans(answer, sides, battle.turns),
              [w for w in _windows(log, ("-sidestart",), ("-sideend",), battle.turns) if w[0] in _SCREENS])
    elif title == "Mega Evolution":
        _mega(audit, log, battle, answer, sides)
    elif title == "Protect and similar moves":
        _protect(audit, battle, answer, sides)
    elif title == "Status conditions":
        _status(audit, log, answer, sides)
    elif title == "What each Pokemon showed":
        _sets(audit, battle, answer, sides)
    elif title == "Switches":
        _switches(audit, log, answer, sides)
    elif title.endswith(" in this game"):
        _moves(audit, battle, answer, title.removesuffix(" in this game"), sides)
    else:
        audit.unread.append(answer)
    return audit


def _same(audit: Audit, kind: str, told: list[Window], wanted: list[Window]) -> None:
    _expect(audit, kind, sorted(told) == sorted(wanted), f"{sorted(told)} | {sorted(wanted)}")


def _knockouts(audit: Audit, battle: Battle, answer: str, sides: dict[str, str]) -> None:
    told = _KO.findall(answer)
    _expect(audit, "knockouts", len(told) == len(battle.faints), f"{len(told)} | {len(battle.faints)}")
    seen: list[tuple[int, Mon]] = []
    for (_, turn, owner, species, by, actor, move, _, count), (when, mon) in zip(told, battle.faints):
        seen.append((when, mon))
        _expect(audit, "knockout", int(turn) == when and mon.player == sides.get(owner) and mon.called(species), f"{turn} {species} | {when} {mon.name}")
        last = [action for action in battle.actions if action.turn == when and mon in action.hits and action.hits[mon][1] == 0]
        _expect(audit, "knockout source", bool(by) == bool(last) and (not by or any(
            action.mon.player == sides.get(by) and action.mon.called(actor) and action.move == move for action in last)), f"{by} {actor} {move}")
        for entry in count.split(", "):
            player, _, total = entry.rpartition(" ")
            _expect(audit, "knockout count", int(total) == sum(fallen.player == sides.get(player) for _, fallen in seen), count)


def _result(audit: Audit, battle: Battle, answer: str, sides: dict[str, str]) -> None:
    winner = re.search(r"(?:^|\. )([^.\n]+?) won\.", answer, re.M)
    _expect(audit, "winner", (sides.get(winner[1], "") if winner else "") == battle.winner, answer)
    _expect(audit, "turns", f"lasted {battle.turns} turn" in answer, answer)
    end = battle.end_hp.get(max(battle.end_hp, default=0), {})
    for owner, text in re.findall(r"^- (.+?): (.+)$", answer, re.M):
        left = {mon: hp for mon, hp in end.items() if mon.player == sides.get(owner) and hp > 0}
        told = re.findall(r"([^,]+?) \(([\d.]+)% HP\)", text)
        _expect(audit, "standing", len(told) == len(left) and all(any(
            mon.called(name.strip()) and abs(hp - float(percent)) <= 1 for mon, hp in left.items()) for name, percent in told), f"{owner}: {text}")


def _mega(audit: Audit, log: str, battle: Battle, answer: str, sides: dict[str, str]) -> None:
    turn, wanted = 0, []
    for line in log.splitlines():
        parts = line.split("|")
        if len(parts) > 2 and parts[1] == "turn":
            turn = int(parts[2])
        elif len(parts) > 2 and parts[1] == "-mega":
            wanted.append((turn, parts[2][:2]))
    told = [(int(when), sides.get(owner, "")) for when, owner in re.findall(r"^- Turn (\d+): (.+?)'s .+ became .+-Mega.*\.$", answer, re.M)]
    _expect(audit, "mega", told == wanted, f"{told} | {wanted}")
    never = {sides.get(owner) for owner in re.findall(r"^- (.+?) did not Mega Evolve", answer, re.M)}
    _expect(audit, "no mega", never == set(battle.names) - {side for _, side in wanted}, f"{never}")


def _protect(audit: Audit, battle: Battle, answer: str, sides: dict[str, str]) -> None:
    blocks = re.split(r"^\*\*(.+?): (never|\d+ times?)\*\*", answer, flags=re.M)[1:]
    for owner, count, text in zip(blocks[::3], blocks[1::3], blocks[2::3]):
        side = sides.get(owner)
        used = [action for action in battle.actions if action.mon.player == side and action.move in _BLOCKING]
        told = re.findall(r"^- Turn (\d+): (.+?) used (.+?)\. It (failed|blocked no attack|blocked (.+))\.$", text, re.M)
        _expect(audit, "protect uses", len(told) == len(used) == (0 if count == "never" else int(count.split()[0])), f"{owner} {count}")
        for (turn, species, move, result, blocked), action in zip(told, used):
            _expect(audit, "protect use", (int(turn), move) == (action.turn, action.move) and action.mon.called(species), f"{turn} {species}")
            _expect(audit, "protect failed", (result == "failed") == any(line.startswith("|-fail|") for line in action.lines), f"{turn} {species}")
            stopped = [other for other in battle.actions if other.turn == action.turn and any(
                line.startswith(f"|-activate|{side}") and _name(line.split("|")[3]) == move and (
                    move.endswith("Guard") or action.mon.called(line.split("|")[2].split(": ")[-1])
                    or line.split("|")[2][:3] == action.lines[0].split("|")[2][:3]) for line in other.lines if line.count("|") >= 3)]
            named = re.findall(r"(?:^| and )(Player [AB]|.+?)'s (.+?)'s (.+?)(?= and .+?'s .+?'s |$)", blocked)
            _expect(audit, "protect blocked", len({(other.mon, other.move) for other in stopped}) == len(named) and all(any(
                other.mon.player == sides.get(by) and other.mon.called(name) and other.move == used_move for other in stopped)
                for by, name, used_move in named), f"turn {turn} {species}: {blocked or result} | {[(o.mon.name, o.move) for o in stopped]}")


def _status(audit: Audit, log: str, answer: str, sides: dict[str, str]) -> None:
    words = {"brn": "burned", "par": "paralyzed", "slp": "put to sleep", "frz": "frozen", "psn": "poisoned", "tox": "badly poisoned"}
    turn, wanted = 0, []
    for line in log.splitlines():
        parts = line.split("|")
        if len(parts) > 2 and parts[1] == "turn":
            turn = int(parts[2])
        elif len(parts) > 3 and parts[1] == "-status":
            wanted.append((turn, parts[2][:2], words[parts[3]]))
    told = [(int(when), sides.get(owner, ""), word) for when, owner, word in re.findall(
        r"^- Turn (\d+): (.+?)'s .+ was (burned|paralyzed|put to sleep|frozen|poisoned|badly poisoned)\.$", answer, re.M)]
    _expect(audit, "status", told == wanted, f"{told} | {wanted}")


def _sets(audit: Audit, battle: Battle, answer: str, sides: dict[str, str]) -> None:
    blocks = re.split(r"^\*\*(.+?)\*\*$", answer, flags=re.M)[1:]
    for owner, text in zip(blocks[::2], blocks[1::2]):
        side = sides.get(owner, "")
        mine = [mon for mon in battle.mons if mon.player == side]
        rows = [row for row in re.findall(r"^\| (.+?) \| (.+?) \| (.+?) \| (.+?) \|$", text, re.M) if row[0] != "Pokemon"]
        _expect(audit, "sets rows", len(rows) == len(mine), f"{owner}: {len(rows)} | {len(mine)}")
        for species, item, _, moves in rows:
            mon = next((m for m in mine if m.called(species)), None)
            _expect(audit, "sets Pokemon", mon is not None, species)
            if mon is not None and side not in battle.sheets:  # an open team sheet shows more than the battle does
                _expect(audit, "sets moves", moves == "none shown" or set(moves.split(", ")) <= mon.moves, f"{species} {moves} | {mon.moves}")
                _expect(audit, "sets item", item == "not shown" or item in battle.items.get(mon, set()), f"{species} {item}")


def _switches(audit: Audit, log: str, answer: str, sides: dict[str, str]) -> None:
    turn, moved, empty, wanted = 0, False, set(), []
    for line in log.splitlines():
        parts = line.split("|")
        if len(parts) < 3:
            continue
        slot = parts[2][:3]
        if parts[1] == "turn":
            turn, moved = int(parts[2]), False
        elif parts[1] == "move":
            moved = True
        elif parts[1] == "faint":
            empty.add(slot)
        elif parts[1] in ("switch", "drag"):
            if turn:
                wanted.append((turn, slot[:2], "replaced" if slot in empty else "effect" if moved else "chosen"))
            empty.discard(slot)
    told, side, kind = [], "", ""
    for line in answer.splitlines():
        if heading := re.match(r"\*\*(.+?): (\d+) switch(?:es)? chosen\*\*$", line):
            side, kind = sides.get(heading[1], ""), "chosen"
            _expect(audit, "switch count", int(heading[2]) == sum(entry[1:] == (side, "chosen") for entry in wanted), line)
        elif heading := re.match(r"(.+?), (from a move|to replace)", line):
            side, kind = sides.get(heading[1], ""), "effect" if heading[2] == "from a move" else "replaced"
        elif found := re.match(r"- Turn (\d+): .+ out, .+ in\.$", line):
            told.append((int(found[1]), side, kind))
    _expect(audit, "switches", sorted(told) == sorted(wanted), f"{sorted(told)} | {sorted(wanted)}")


def _moves(audit: Audit, battle: Battle, answer: str, name: str, sides: dict[str, str]) -> None:
    told = [(int(turn), sides.get(owner), species, move) for turn, owner, species, move in _USED.findall(answer)]
    pair = re.match(r"(.+?)'s (.+) and (.+?)'s (.+)$", name)
    if pair is None or pair[1] not in sides:
        wanted = [action for action in battle.actions if action.move == name]
    else:
        two = [next((m for m in battle.mons if m.player == sides.get(owner) and m.called(species)), None)
               for owner, species in ((pair[1], pair[2]), (pair[3], pair[4]))]
        damaged = [action for action in battle.actions if action.mon in two and any(mon in two and mon is not action.mon for mon in action.hits)]
        for owner, species, turns in re.findall(r"^- (.+?)'s (.+): (never|turn \d+(?:, turn \d+)*)$", answer, re.M):
            both = {turn: [a.mon for a in battle.actions if a.turn == turn and a.mon in two] for turn in {a.turn for a in battle.actions}}
            wanted_turns = sorted(turn for turn, mons in both.items() if len(set(mons)) == 2
                                  and mons[0].player == sides.get(owner) and mons[0].called(species))
            _expect(audit, "moved first", [int(n) for n in re.findall(r"\d+", turns)] == wanted_turns, f"{species} {turns} | {wanted_turns}")
        for action in damaged:
            _expect(audit, "between left out", any(turn == action.turn and move == action.move for turn, _, _, move in told), action.move)
        left = list(battle.actions)
        wanted = []
        for turn, side, species, move in told:  # a Pokemon can use the same move twice in a turn (Instruct)
            same = next((a for a in left if (a.turn, a.mon.player, a.move) == (turn, side, move) and a.mon.called(species)), None)
            if same is not None:
                left.remove(same)
                wanted.append(same)
    _expect(audit, "moves", len(told) == len(wanted) and all(
        (action.turn, action.mon.player, action.move) == (turn, side, move) and action.mon.called(species)
        for (turn, side, species, move), action in zip(told, wanted)), f"{told} | {[(a.turn, a.mon.name, a.move) for a in wanted]}")
