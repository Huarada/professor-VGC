"""What happened in one battle, read from the raw Showdown log: the reference set's answer key (ADR-094).

Like ``observed_damage`` (reused for the hits), this imports nothing from ``src``: a parser bug must not be able to
agree with itself. Pokemon are named by player and the species they first entered the field as, so a Mega keeps its
identity. Illusion is not resolved here; the selection leaves those games out.
"""

from __future__ import annotations

import re
from dataclasses import asdict
from typing import Any

from scripts.faithfulness_benchmark.observed_damage import extract_observed_hits

_REF = re.compile(r"^(p[12])([a-d]?): (.+)$")
_TERRAINS = ("Electric Terrain", "Grassy Terrain", "Misty Terrain", "Psychic Terrain")


def _effect(text: str) -> str:
    return text.removeprefix("move:").strip()


def game_facts(log: str) -> dict[str, Any]:
    """Players, result, ordered actions (each move with the board it was used on) and observed damage of one game."""
    players: dict[str, str] = {}
    species: dict[tuple[str, str], str] = {}  # (player, nickname) -> species at first entry
    active: dict[str, str] = {}  # "p1a" -> species
    brought: dict[str, list[str]] = {"p1": [], "p2": []}
    events: list[dict[str, Any]] = []
    weather, terrain, trick_room = "", "", False
    tailwind = {"p1": False, "p2": False}
    winner, turn = "", 0

    def mon(text: str) -> tuple[str, str] | None:
        ref = _REF.match(text.strip())
        if ref is None or (ref[1], ref[3]) not in species:
            return None
        return ref[1], species[(ref[1], ref[3])]

    for line in log.splitlines():
        parts = line.split("|")
        tag = parts[1] if len(parts) > 2 else ""
        if tag == "player" and len(parts) > 3 and parts[3]:
            players.setdefault(parts[2], parts[3])
        elif tag == "turn":
            turn = int(parts[2])
        elif tag in ("switch", "drag"):
            ref = _REF.match(parts[2])
            if ref is None:
                continue
            player, slot, nick = ref[1], ref[1] + ref[2], ref[3]
            name = species.setdefault((player, nick), parts[3].split(",")[0].strip())
            if name not in brought[player]:
                brought[player].append(name)
            events.append({"turn": turn, "kind": tag, "player": player, "pokemon": name, "replaces": active.get(slot, "")})
            active[slot] = name
        elif tag == "swap" and len(parts) > 3 and parts[3].strip().isdigit():
            origin = parts[2].split(":")[0].strip()
            target = origin[:2] + "ab"[int(parts[3]) % 2]
            moved, other = active.pop(origin, ""), active.pop(target, "")
            active.update({slot: name for slot, name in ((target, moved), (origin, other)) if name})
        elif tag == "move":
            actor = mon(parts[2])
            if actor is None:
                continue
            target_mon = mon(parts[4]) if len(parts) > 4 else None
            events.append({
                "turn": turn, "kind": "move", "player": actor[0], "pokemon": actor[1], "move": parts[3].strip(),
                "target": list(target_mon) if target_mon else None,
                "active": {side: sorted(name for slot, name in active.items() if slot.startswith(side)) for side in ("p1", "p2")},
                "weather": weather, "terrain": terrain, "trick_room": trick_room,
                "tailwind": [side for side in ("p1", "p2") if tailwind[side]]})
        elif tag == "faint":
            fainted = mon(parts[2])
            if fainted is not None:
                events.append({"turn": turn, "kind": "faint", "player": fainted[0], "pokemon": fainted[1]})
                active.pop(parts[2].split(":")[0].strip(), None)
        elif tag == "-weather":
            weather = "" if parts[2] == "none" else parts[2].strip()
        elif tag in ("-fieldstart", "-fieldend"):
            effect, starts = _effect(parts[2]), tag == "-fieldstart"
            if effect in _TERRAINS:
                terrain = effect if starts else ""
            elif effect == "Trick Room":
                trick_room = starts
        elif tag in ("-sidestart", "-sideend") and len(parts) > 3 and _effect(parts[3]) == "Tailwind":
            tailwind[parts[2][:2]] = tag == "-sidestart"
        elif tag == "win":
            winner = next((side for side, name in players.items() if name == parts[2]), "")
    return {"players": players, "winner": winner, "turns": turn, "brought": brought, "events": events,
            "hits": [asdict(hit) for hit in extract_observed_hits(log)]}
