"""A question beyond the game that code answers by itself, with no model text (ADR-105)."""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, ConfigDict


class LookupKind(str, Enum):
    ITEM = "item"
    """What one Pokemon holding another item would have changed in this game."""
    MATCHUP = "matchup"
    """How two Pokemon compare one on one."""
    USAGE = "usage"
    """What one Pokemon usually runs."""
    TEAM_CHANGE = "team_change"
    """Which Pokemon a player could change before the next game (ADR-133); ``pokemon`` holds (player, "")."""
    TURN = "turn"
    """What happened on one turn (ADR-145); ``turn`` holds its number."""
    FAINT = "faint"
    """How one Pokemon fainted."""
    ACTIONS = "actions"
    """Every move one Pokemon used, or with no Pokemon, what each one did."""
    SHOWN = "shown"
    """The item, ability and moves one Pokemon showed in this game."""
    LUCK = "luck"
    """The critical hits and misses of this game."""
    COUNTERS = "counters"
    """Which Pokemon beat this one most reliably in the usage data."""


class Lookup(BaseModel):
    model_config = ConfigDict(frozen=True)

    kind: LookupKind
    pokemon: tuple[tuple[str, str], ...]
    """(player id, species); the player is empty when the question does not name one."""
    item: str = ""
    turn: int = 0
