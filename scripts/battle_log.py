"""One battle as its raw Showdown log shows it, with the HP and positions each action was used in (ADR-102).

The review auditor compares the product's facts with this reading, so it imports nothing from ``src``: a parser bug must
not be able to agree with itself. An Illusion is resolved when the log reveals it with ``|replace|``, or when a Pokemon
seems to be in both of its side's slots and the team preview has exactly one Illusion user.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

_REF = re.compile(r"^(p[12])([a-d]?): (.+)$")
_ILLUSION = re.compile(r"^\|poke\|(p[12])\|((?:Zoroark|Zorua)[^,|\n]*)", re.M)


@dataclass(eq=False)
class Mon:
    player: str
    names: list[str]  # every species or forme it was shown as; the first is the one it entered as
    hp: float = 100.0
    moves: set[str] = field(default_factory=set)  # shown in this game

    @property
    def name(self) -> str:
        return self.names[0]

    def called(self, text: str) -> bool:
        return any(text == name or text.startswith(name + "-") or name.startswith(text + "-") for name in self.names)


@dataclass(eq=False)
class Action:
    turn: int
    mon: Mon
    move: str
    hp: dict[Mon, float]  # every Pokemon seen so far, just before this move
    active: list[Mon]
    weather: str = ""  # Showdown's id, just before this move
    lines: list[str] = field(default_factory=list)  # what the log prints until the next action
    hits: dict[Mon, tuple[float, float]] = field(default_factory=dict)  # HP before and after its direct damage


@dataclass(eq=False)
class Battle:
    names: dict[str, str] = field(default_factory=dict)
    mons: list[Mon] = field(default_factory=list)
    actions: list[Action] = field(default_factory=list)
    faints: list[tuple[int, Mon]] = field(default_factory=list)
    leads: dict[str, set[Mon]] = field(default_factory=lambda: {"p1": set(), "p2": set()})
    end_hp: dict[int, dict[Mon, float]] = field(default_factory=dict)  # HP once each turn is over, residuals included
    first_items: dict[Mon, str] = field(default_factory=dict)  # the first item the log shows; "" if it came from a move
    items: dict[Mon, set[str]] = field(default_factory=dict)  # every item the log shows it with, also by an effect
    weathers: dict[Mon, set[str]] = field(default_factory=dict)  # Showdown's ids of the weather its ability brought
    sheets: dict[str, str] = field(default_factory=dict)  # open team sheets, as printed
    team_size: dict[str, int] = field(default_factory=dict)
    winner: str = ""
    forfeited: str = ""
    turns: int = 0

    @property
    def sash_holders(self) -> set[Mon]:
        """Pokemon the log shows started with a Focus Sash."""
        return {mon for mon, item in self.first_items.items() if item == "Focus Sash"}

    def unseen(self, player: str) -> int:
        """Pokemon the log says were brought but that never entered."""
        return max(0, min(4, self.team_size.get(player, 0)) - sum(mon.player == player for mon in self.mons))

    def lost(self, player: str, turn: int | None = None) -> int:
        return sum(mon.player == player and (turn is None or when <= turn) for when, mon in self.faints)


def _hp(text: str) -> float | None:
    token = text.strip().split(" ")[0]
    if token == "0":
        return 0.0
    current, slash, maximum = token.partition("/")
    try:
        return round(float(current) / float(maximum.rstrip("gyr")) * 100, 1) if slash else None
    except (ValueError, ZeroDivisionError):
        return None


def _reveal_illusions(lines: list[str]) -> list[str]:
    """``|replace|`` names the Pokemon that held the slot since it last switched in: rewrite the lines in between."""
    out = list(lines)
    for index, line in enumerate(lines):
        parts = line.split("|")
        if len(parts) < 4 or parts[1] != "replace":
            continue
        slot = parts[2].split(":")[0]
        start = next((i for i in range(index - 1, -1, -1) if re.match(rf"\|(?:switch|drag)\|{slot}: ", out[i])), None)
        if start is None:
            continue
        entry = out[start].split("|")
        disguise, entry[2], entry[3] = entry[2], parts[2], parts[3]
        out[start] = "|".join(entry)
        for i in range(start + 1, index):
            out[i] = out[i].replace(disguise, parts[2])
    return out


def read_battle(log: str) -> Battle:
    battle = Battle()
    known: dict[tuple[str, str], Mon] = {}
    slots: dict[str, Mon] = {}
    current: Action | None = None
    turn, weather = 0, ""

    def find(text: str) -> Mon | None:
        ref = _REF.match(text.strip())
        return known.get(disguised.get(ref[1] + ref[2], (ref[1], ref[3]))) if ref else None

    illusionists = {side: [name for owner, name in _ILLUSION.findall(log) if owner == side] for side in ("p1", "p2")}
    disguised: dict[str, tuple[str, str]] = {}  # slot -> the Illusion user's key, while it wears another Pokemon's name
    for line in _reveal_illusions(log.splitlines()):
        parts = line.split("|")
        if len(parts) < 2:
            continue
        tag = parts[1]
        if tag in ("turn", "win", "tie"):
            battle.end_hp[turn] = {mon: mon.hp for mon in battle.mons}
            current = None
        elif tag in ("switch", "drag", "cant", "upkeep"):
            current = None
        elif current is not None and tag != "move":
            current.lines.append(line)

        effect = re.search(r"\|(?:\[from\] )?item: ([^|]+)", line)
        named = parts[3].strip() if tag in ("-item", "-enditem") and len(parts) > 3 else effect[1].strip() if effect else ""
        if named and tag != "move" and len(parts) > 2:
            other = re.search(r"\|\[of\] ([^|]+)", line) if tag == "-damage" else None
            owner = find(other[1] if other else parts[2])
            if owner is not None:
                battle.items.setdefault(owner, set()).add(named)

        if tag == "player" and len(parts) > 3 and parts[3]:
            battle.names.setdefault(parts[2], parts[3])
        elif tag == "teamsize" and len(parts) > 3:
            battle.team_size[parts[2]] = int(parts[3])
        elif tag == "showteam" and len(parts) > 3:
            battle.sheets[parts[2]] = "|".join(parts[3:])
        elif tag in ("-item", "-enditem") and len(parts) > 3:
            holder = find(parts[2])
            if holder is not None:
                received = tag == "-item" and "[from] move:" in line  # such as Trick: not the item it started with
                battle.first_items.setdefault(holder, "" if received else parts[3].strip())
        elif tag == "-mega" and len(parts) > 4:
            mega = find(parts[2])
            if mega is not None:
                battle.items.setdefault(mega, set()).add(parts[4].strip())
        elif tag == "-weather" and len(parts) > 2:
            weather = "" if parts[2] == "none" else parts[2].strip()
            source = re.search(r"\[from\] ability: .*\|\[of\] ([^|]+)", line)
            bringer = find(source[1]) if source else None
            if bringer is not None:
                battle.weathers.setdefault(bringer, set()).add(weather)
        elif tag == "turn":
            turn = battle.turns = int(parts[2])
        elif tag in ("switch", "drag") and len(parts) > 3:
            ref = _REF.match(parts[2])
            if ref is None:
                continue
            species = parts[3].split(",")[0].strip()
            slot, partner = ref[1] + ref[2], ref[1] + ("b" if ref[2] == "a" else "a")
            key = (ref[1], ref[3])
            disguised.pop(slot, None)
            if key in known and slots.get(partner) is known[key] and len(illusionists[ref[1]]) == 1:
                species = illusionists[ref[1]][0]
                disguised[slot] = key = (ref[1], species)
            mon = known.get(key)
            if mon is None:
                mon = known[key] = Mon(ref[1], [species])
                battle.mons.append(mon)
            elif species not in mon.names:
                mon.names.append(species)
            hp = _hp(parts[4]) if len(parts) > 4 else None
            mon.hp = mon.hp if hp is None else hp
            slots[slot] = mon
            if turn == 0:
                battle.leads[ref[1]].add(mon)
        elif tag == "swap" and len(parts) > 3 and parts[3].strip().isdigit():
            origin = parts[2].split(":")[0].strip()
            other = origin[:2] + "ab"[int(parts[3]) % 2]
            moved, partner = slots.pop(origin, None), slots.pop(other, None)
            slots.update({slot: mon for slot, mon in ((other, moved), (origin, partner)) if mon is not None})
        elif tag in ("detailschange", "-formechange") and len(parts) > 3:
            mon, forme = find(parts[2]), parts[3].split(",")[0].strip()
            if mon is not None and forme not in mon.names:
                mon.names.append(forme)
        elif tag == "move" and len(parts) > 3:
            mon = find(parts[2])
            current = None
            if mon is not None:
                current = Action(turn, mon, parts[3].strip(), {m: m.hp for m in battle.mons}, list(slots.values()), weather, [line])
                battle.actions.append(current)
                mon.moves.add(current.move)
        elif tag in ("-damage", "-heal", "-sethp") and len(parts) > 3:
            mon, hp = find(parts[2]), _hp(parts[3])
            if mon is None or hp is None:
                continue
            if tag == "-damage" and current is not None and not any(p.startswith("[from]") for p in parts[4:]):
                current.hits[mon] = (current.hits.get(mon, (mon.hp, 0.0))[0], hp)
            mon.hp = hp
        elif tag == "faint":
            mon = find(parts[2])
            if mon is not None:
                mon.hp = 0.0
                battle.faints.append((turn, mon))
                slots = {slot: active for slot, active in slots.items() if active is not mon}
        elif tag == "win" and len(parts) > 2:
            battle.winner = next((side for side, name in battle.names.items() if name == parts[2]), "")
        elif tag == "-message" and "forfeited" in line:
            battle.forfeited = next((side for side, name in battle.names.items() if line.startswith(f"|-message|{name} ")), "")
    return battle
