"""The archetype signal tables shared by the Chaos and Smogon strategy
adapters. Abilities are scanned as well as moves: trapping often comes from
an ability (Shadow Tag), never a move.
"""

from __future__ import annotations

from src.domain.models import Archetype

# Protect is absent on purpose: nearly every VGC set has it (ADR-158).
_ROLE_MOVES: dict[Archetype, tuple[str, ...]] = {
    Archetype.TRICK_ROOM: ("trickroom",),
    Archetype.SPEED_CONTROL: ("tailwind", "icywind", "electroweb", "thunderwave", "scaryface"),
    Archetype.REDIRECTION: ("followme", "ragepowder"),
    Archetype.SCREENS: ("auroraveil", "reflect", "lightscreen"),
    Archetype.FAKE_OUT: ("fakeout",),
    Archetype.PIVOT: ("partingshot", "uturn", "voltswitch", "flipturn", "teleport", "chillyreception", "batonpass"),
    Archetype.SWEEPER: ("dragondance", "swordsdance", "nastyplot", "calmmind", "shellsmash", "quiverdance", "bulkup", "clangoroussoul", "tailglow"),
    Archetype.PERISH_TRAP: ("perishsong",),
}
_MOVE_SIGNALS = {move: role for role, moves in _ROLE_MOVES.items() for move in moves}

# Trapping abilities: the other half of a Perish Trap core (Mega Gengar,
# Dugtrio, Gothitelle may trap without carrying Perish Song).
_ABILITY_SIGNALS: dict[str, Archetype] = {
    "shadowtag": Archetype.PERISH_TRAP,
    "arenatrap": Archetype.PERISH_TRAP,
    "magnetpull": Archetype.PERISH_TRAP,
}


def _norm(name: str) -> str:
    return name.lower().replace(" ", "").replace("-", "").replace("'", "")


def infer_archetypes(
    moves: list[str], abilities: list[str] | None = None
) -> list[Archetype]:
    """Archetypes from most-used moves and abilities, ordered and de-duplicated;
    empty when nothing signals.
    """
    found: dict[Archetype, None] = {}
    for move in moves:
        archetype = _MOVE_SIGNALS.get(_norm(move))
        if archetype is not None:
            found.setdefault(archetype, None)
    for ability in abilities or []:
        archetype = _ABILITY_SIGNALS.get(_norm(ability))
        if archetype is not None:
            found.setdefault(archetype, None)
    return list(found)
