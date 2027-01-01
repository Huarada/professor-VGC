"""Reads a whole battle log: split lines, dispatch each command, build the state."""

from __future__ import annotations

import html
import re

from src.adapters.parsers.showdown_log.handlers import dispatch_table
from src.adapters.parsers.showdown_log.illusion import unmask_illusions
from src.adapters.parsers.showdown_log.protocol import tag_value, to_id
from src.adapters.parsers.showdown_log.replay_frames import build_battle_replay
from src.adapters.parsers.showdown_log.state import ParseState
from src.domain.exceptions import LogParsingError
from src.domain.models import GameState
from src.domain.replay_view_models import BattleReplay


_COPYING_ABILITIES = {"trace", "receiver", "powerofalchemy"}
_CUSTOM_RULES = re.compile(r"custom rules?:\s*(?P<rules>.*)$", re.IGNORECASE)


def custom_rules(line: str) -> list[str]:
    """The rules in Showdown's ``|raw|`` custom rules box, e.g. ``["+ past", "Best of = 3"]``."""
    match = _CUSTOM_RULES.search(" ".join(html.unescape(re.sub(r"<[^>]+>", " ", line)).split()))
    return [rule.strip() for rule in match["rules"].split(",") if rule.strip()] if match else []


def _read(text: str) -> ParseState:
    """Dispatch every protocol line of ``text`` into a fresh state.

    Raises:
        LogParsingError: The text contains no player/Pokemon lines at all.
    """
    state = ParseState()
    handlers = dispatch_table(state)
    for line in unmask_illusions(text).splitlines():
        if not line.startswith("|"):
            continue
        parts = line.split("|")
        if len(parts) < 2:
            continue
        if parts[1] == "raw" and not state.custom_rules:
            state.custom_rules = custom_rules("|".join(parts[2:]))
        if parts[1] == "t:" and len(parts) > 2 and parts[2].isdigit() and state.started_at is None:
            state.started_at = int(parts[2])
        # Stage lines (White Herb, Haze, Belly Drum...) are applied by the parser since ADR-107, so they no longer stop
        # inference (ADR-120). Baton Pass hands stages over without any stage line, so it still does.
        if parts[1] in {"-endability", "-transform"}:
            state.inference_exclusions.add(f"Unmodeled runtime state: {parts[1]}")
        if parts[1] == "move" and len(parts) > 3 and to_id(parts[3]) == "batonpass":
            state.inference_exclusions.add("Unmodeled runtime state: Baton Pass")
        if parts[1] in {"-start", "-end"} and len(parts) > 3:
            effect = parts[3].removeprefix("move:").strip().casefold()
            # These constrain move selection or cause a separate faint; they do not modify the damage formula of an
            # observed direct hit. Type changes are tracked and passed to the engine (ADR-106, ADR-120).
            if effect not in {"encore", "disable", "throat chop", "perish song", "perish0", "perish1", "perish2", "perish3",
                              "typechange", "typeadd"}:
                state.inference_exclusions.add(f"Unmodeled volatile effect: {parts[3]}")
        # Trace, Receiver and Power of Alchemy show the copied ability, which becomes the holder's current ability until
        # it leaves; its own ability stays the copier (ADR-121). Other changes (Mummy, Role Play...) are not tracked.
        source = tag_value(parts[4:], "from") if parts[1] == "-ability" else ""
        if source and to_id(source.split(":", 1)[-1]) not in _COPYING_ABILITIES:
            state.inference_exclusions.add("Copied or changed ability needs initial-set attribution")
        if parts[1] == "-singleturn" and len(parts) > 3 and parts[3].removeprefix("move:").strip().casefold() not in {
            "helping hand", "protect", "detect", "wide guard", "quick guard", "spiky shield", "baneful bunker",
            "rage powder", "follow me", "roost",  # Roost changes its user's types for that turn only (ADR-121)
        }:
            state.inference_exclusions.add(f"Unmodeled turn effect: {parts[3]}")
        effect_index = 2 if parts[1] == "-fieldstart" else 3
        if parts[1] in {"-sidestart", "-fieldstart"} and len(parts) > effect_index:
            # Entry hazards damage or poison on switch-in only; they are not part of a hit's damage formula (ADR-120).
            known = {"tailwind", "reflect", "lightscreen", "auroraveil", "trickroom", "gravity",
                     "magicroom", "wonderroom", "electricterrain", "grassyterrain", "psychicterrain", "mistyterrain",
                     "spikes", "stealthrock", "toxicspikes", "stickyweb"}
            name = parts[effect_index].replace("move:", "").strip().lower().replace(" ", "")
            if name not in known:
                state.inference_exclusions.add(f"Unmodeled field effect: {parts[effect_index]}")
        if parts[1] == "-activate" and len(parts) > 3 and to_id(parts[3]).removeprefix("move") == "skillswap":
            state.mark_swapped(parts)
        state.reveal_ability_from(parts)
        state.note_ally_effect(parts)
        handler = handlers.get(parts[1])
        if handler is not None:
            handler(parts)
    if not state.roster.players:
        preview = text.strip().splitlines()[:1]
        hint = f" First line seen: {preview[0]!r}." if preview else ""
        raise LogParsingError(
            "No player or Pokemon lines were found in the battle log. A Showdown "
            "log is expected to contain '|player|p1|...', '|poke|p1|Species, L50|' "
            f"and/or '|switch|p1a: Nick|Species, L50|...' lines.{hint}"
        )
    return state


def read_log(text: str) -> GameState:
    """Parse raw Showdown battle-log text into a :class:`GameState`.

    Raises:
        LogParsingError: The text contains no player/Pokemon lines at all.
    """
    return _read(text).game_state()


def read_replay(text: str) -> BattleReplay:
    """The battle panel's turn-by-turn view of the same log; empty when the
    text is not a battle log."""
    try:
        state = _read(text)
    except LogParsingError:
        return BattleReplay()
    state.capture_frame()  # the last turn has no trailing |turn| line
    game = state.game_state()
    return build_battle_replay(state.frames, state.roster, state.field.room_windows, game)
