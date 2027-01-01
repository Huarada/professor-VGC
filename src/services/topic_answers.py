"""What the battle log shows about one topic, such as the leads or the switches (ADR-146). Facts only, no judgement."""

from __future__ import annotations

import re
from collections.abc import Callable, Sequence

from src.domain.lookups import GameTopic
from src.domain.models import BattleEvent, FieldConditions, FieldWindow, GameState
from src.domain.names import to_id
from src.services.battle_moment import STALLING
from src.services.game_log_answers import FROM_LOG, luck_answer, team_species, totals_answer
from src.services.review_facts import game_result
from src.services.side_labels import event_line, side_names


_BROUGHT_PER_PLAYER = 4


def _label(game_state: GameState, player: str, species: str) -> str:
    return f"{side_names(game_state).get(player, player)}'s {species}"


def _events(game_state: GameState) -> list[BattleEvent]:
    return game_state.outcome.events if game_state.outcome else []


def _result(game_state: GameState) -> str:
    outcome = game_state.outcome
    if outcome is None:
        return ""
    names = side_names(game_state)
    last = outcome.hp_by_turn[max(outcome.hp_by_turn)] if outcome.hp_by_turn else {}
    lines = []
    for player, name in names.items():
        left = [f"{key.partition(':')[2]} ({hp:g}% HP)" for key, hp in last.items() if key.startswith(f"{player}:") and hp > 0]
        lines.append(f"- {name}: {', '.join(left) if left else 'none of the Pokemon that entered the battle'}")
    return "\n\n".join(["### Result", game_result(game_state), "**Still standing at the end:**\n" + "\n".join(lines)])


def _knockouts(game_state: GameState) -> str:
    outcome, names = game_state.outcome, side_names(game_state)
    lines, lost = [], dict.fromkeys(names, 0)
    for number, ko in enumerate(outcome.kos if outcome else [], start=1):
        lost[ko.player] = lost.get(ko.player, 0) + 1
        source = next((event for event in _events(game_state) if event.turn == ko.turn and event.kind == "move" and any(
            hit.player == ko.player and hit.hp_after == 0.0
            and team_species(game_state, ko.player, hit.species) == team_species(game_state, ko.player, ko.fainted)
            for hit in event.hits)), None)
        how = (f"was knocked out by {_label(game_state, source.actor_player, source.actor)} with {source.move}" if source is not None
               else "fainted, but not from the direct damage of a move that hit it")
        count = ", ".join(f"{names[player]} {total}" for player, total in lost.items() if player in names)
        lines.append(f"{number}. Turn {ko.turn}: {_label(game_state, ko.player, ko.fainted)} {how}. Pokemon lost so far: {count}.")
    return "### Knockouts, in order\n\n" + ("\n".join(lines) if lines else "No Pokemon fainted in this game.")


def _entries(game_state: GameState, player: str) -> list[BattleEvent]:
    return [event for event in _events(game_state) if event.kind == "switch" and event.actor_player == player]


def _leads(game_state: GameState) -> str:
    lines = []
    for player, name in side_names(game_state).items():
        leads = [event.actor for event in _entries(game_state, player) if event.turn == 0]
        lines.append(f"- {name} led {' and '.join(leads)}." if leads else f"- The log does not show {name}'s leads.")
    return "### Leads\n\n" + "\n".join(lines)


def _brought(game_state: GameState) -> str:
    parts = ["### Pokemon brought"]
    for side in game_state.sides:
        name = side.player_name or side.player
        leads = {team_species(game_state, side.player, event.actor) for event in _entries(game_state, side.player) if event.turn == 0}
        seen = [f"{species} (lead)" if species in leads else species for species in side.brought()]
        rest = [mon.species for mon in side.team if mon.species not in side.brought()]
        parts.append(f"**{name}**\n- Entered the battle: {', '.join(seen) or 'none'}\n"
                     f"- Never entered: {', '.join(rest) or 'none'}")
    if any(len(side.brought()) < _BROUGHT_PER_PLAYER for side in game_state.sides):
        parts.append("The log does not say whether a Pokemon that never entered was brought.")
    return "\n\n".join(parts)


def _span(start: int, end: int, open_at_end: bool = False) -> str:
    first = "the start of the game" if start == 0 else f"turn {start}"
    if end == 0 and not open_at_end:
        return "only before turn 1"
    if open_at_end:
        return f"from {first} to the end of the game"
    return f"only on {first}" if start == end and start else f"from {first} to turn {end}"


def _setter(game_state: GameState, move: str, turn: int, player: str = "") -> str:
    found = next((event for event in _events(game_state) if event.kind == "move" and to_id(event.move) == to_id(move)
                  and event.turn == turn and player in ("", event.actor_player)), None)
    return f", set up by {_label(game_state, found.actor_player, found.actor)}" if found is not None else ""


def _field_block(title: str, lines: Sequence[str], nothing: str, note: str = "") -> str:
    return "\n\n".join(filter(None, [f"### {title}", "\n".join(lines) if lines else nothing, note]))


def _speed(game_state: GameState) -> str:
    field = game_state.field or FieldConditions()
    lines = [f"- Tailwind for {name}: {_span(start, end)}{_setter(game_state, 'Tailwind', start, player)}."
             for player, name in side_names(game_state).items() for start, end in field.tailwind.get(player, [])]
    lines += [f"- Trick Room: {_span(start, end)}{_setter(game_state, 'Trick Room', start)}." for start, end in field.trick_room]
    lines += [f"- {name} was never up in this game." for name, up in (("Tailwind", any(field.tailwind.values())),
                                                                      ("Trick Room", bool(field.trick_room))) if not up]
    return _field_block("Speed control", lines, "",
                        "This covers Tailwind and Trick Room, not Speed changes from moves such as Icy Wind.")


def _windows(windows: Sequence[FieldWindow]) -> list[str]:
    return [f"- {window.name}: {_span(window.start_turn, window.end_turn, window.open_at_end)}." for window in windows]


def _weather(game_state: GameState) -> str:
    field = game_state.field or FieldConditions()
    return _field_block("Weather", _windows(field.weather), "There was no weather in this game.")


def _terrain(game_state: GameState) -> str:
    field = game_state.field or FieldConditions()
    return _field_block("Field: terrain", _windows(field.terrain), "There was no terrain in this game.")


def _screens(game_state: GameState) -> str:
    field = game_state.field or FieldConditions()
    lines = [f"- {window.name} for {name}: {_span(window.start_turn, window.end_turn, window.open_at_end)}."
             for player, name in side_names(game_state).items() for window in field.screens.get(player, [])]
    return _field_block("Field: screens", lines, "Neither side had Reflect, Light Screen or Aurora Veil up in this game.")


def _mega(game_state: GameState) -> str:
    changes = [event for event in _events(game_state) if event.kind == "forme_change"
               and any("-Mega" in effect and effect.startswith(event.actor.split("-")[0]) for effect in event.effects)]  # not a copy by Transform
    lines = [f"- Turn {event.turn}: {_label(game_state, event.actor_player, event.actor)} became {event.effects[0]}." for event in changes]
    lines += [f"- {name} did not Mega Evolve a Pokemon." for player, name in side_names(game_state).items()
              if all(event.actor_player != player for event in changes)]
    return "### Mega Evolution\n\n" + "\n".join(lines)


def _protect(game_state: GameState) -> str:
    events, parts = _events(game_state), ["### Protect and similar moves"]
    for player, name in side_names(game_state).items():
        lines = []
        for index, event in enumerate(events):
            if event.kind != "move" or event.actor_player != player or to_id(event.move) not in STALLING:
                continue
            blocked = [f"{_label(game_state, later.actor_player, later.actor)}'s {later.move}" for later in events[index + 1:]
                       if later.turn == event.turn and any(
                           hit.player == player and to_id(hit.blocked_by) == to_id(event.move)
                           and (hit.species == event.actor or to_id(event.move) in ("wideguard", "quickguard")) for hit in later.hits)]
            result = ("It failed" if "failed" in event.effects
                      else f"It blocked {' and '.join(dict.fromkeys(blocked))}" if blocked else "It blocked no attack")
            lines.append(f"- Turn {event.turn}: {event.actor} used {event.move}. {result}.")
        used = f"{len(lines)} {'time' if len(lines) == 1 else 'times'}" if lines else "never"
        parts.append(f"**{name}: {used}**" + "".join(f"\n{line}" for line in lines))
    return "\n\n".join(parts)


def _switches(game_state: GameState) -> str:
    """A switch before any move was chosen; one after a move came from an effect; one into a fainted Pokemon's slot was forced."""
    slots: dict[tuple[str, str], str] = {}
    fainted: set[tuple[str, str]] = set()
    kinds: dict[str, dict[str, list[str]]] = {player: {"chosen": [], "effect": [], "replaced": []} for player in side_names(game_state)}
    turn, moved = 0, False
    for event in _events(game_state):
        if event.turn != turn:
            turn, moved = event.turn, False
        if event.kind == "faint":
            fainted.add((event.actor_player, team_species(game_state, event.actor_player, event.actor)))
        fainted |= {(hit.player, team_species(game_state, hit.player, hit.species)) for hit in event.hits if hit.hp_after == 0.0}
        if event.kind == "move":
            moved = True
            here, there = (event.actor_player, event.slot), (event.actor_player, "a" if event.slot == "b" else "b")
            if slots.get(there) == team_species(game_state, event.actor_player, event.actor):  # Ally Switch
                slots[here], slots[there] = slots[there], slots.get(here, "")
        if event.kind != "switch":
            continue
        slot, species = (event.actor_player, event.slot), team_species(game_state, event.actor_player, event.actor)
        old, slots[slot] = slots.get(slot, ""), species
        if old and event.turn and event.actor_player in kinds:
            kind = "replaced" if (event.actor_player, old) in fainted else "effect" if moved else "chosen"
            kinds[event.actor_player][kind].append(f"- Turn {event.turn}: {old} out, {species} in.")
        fainted.discard((event.actor_player, species))  # Revival Blessing
    parts = ["### Switches"]
    for player, name in side_names(game_state).items():
        chosen, effect, replaced = (kinds[player][kind] for kind in ("chosen", "effect", "replaced"))
        parts.append(f"**{name}: {len(chosen)} {'switch' if len(chosen) == 1 else 'switches'} chosen**" + "".join(f"\n{line}" for line in chosen))
        if effect:
            parts.append(f"{name}, from a move or another effect during the turn:\n" + "\n".join(effect))
        if replaced:
            parts.append(f"{name}, to replace a Pokemon that had fainted:\n" + "\n".join(replaced))
    return "\n\n".join(parts)


_STATUS = {"brn": "burned", "par": "paralyzed", "slp": "put to sleep", "frz": "frozen", "psn": "poisoned", "tox": "badly poisoned"}


def _status(game_state: GameState) -> str:
    lines = [f"- Turn {event.turn}: {_label(game_state, event.actor_player, event.actor)} was "
             f"{_STATUS.get(event.effects[0], event.effects[0])}." for event in _events(game_state) if event.kind == "status" and event.effects]
    return "### Status conditions\n\n" + ("\n".join(lines) if lines else "No Pokemon got a status condition in this game.")


def _sets(game_state: GameState) -> str:
    parts = ["### What each Pokemon showed"]
    for side in game_state.sides:
        rows = [f"| {mon.species} | {mon.item or 'not shown'} | {mon.ability or 'not shown'} | {', '.join(mon.moves) or 'none shown'} |"
                for mon in side.team if mon.species in side.brought()]
        table = ["| Pokemon | Item | Ability | Moves |", "|---|---|---|---|", *rows]
        parts.append(f"**{side.player_name or side.player}**\n\n" + "\n".join(table))
    return "\n\n".join([*parts, "Only Pokemon that entered the battle are listed. A set has four moves, so the rest were not shown."])


_ANSWERS: dict[GameTopic, Callable[[GameState], str]] = {
    GameTopic.RESULT: _result, GameTopic.KNOCKOUTS: _knockouts, GameTopic.LEADS: _leads, GameTopic.BROUGHT: _brought,
    GameTopic.SPEED: _speed, GameTopic.WEATHER: _weather, GameTopic.TERRAIN: _terrain, GameTopic.SCREENS: _screens,
    GameTopic.MEGA: _mega, GameTopic.PROTECT: _protect, GameTopic.SWITCHES: _switches,
    GameTopic.STATUS: _status, GameTopic.SETS: _sets, GameTopic.LUCK: luck_answer, GameTopic.TOTALS: totals_answer,
}


def topic_facts(topics: Sequence[GameTopic], game_state: GameState) -> str:
    return "\n\n".join(_ANSWERS[topic](game_state) for topic in topics)


def topics_answer(topics: Sequence[GameTopic], game_state: GameState) -> str:
    text = topic_facts(topics, game_state)
    explained = all(topic in (GameTopic.LUCK, GameTopic.TOTALS) for topic in topics)  # these two end with their own note
    return text if explained else f"{text}\n\n{FROM_LOG}"


_ALSO_WORDS = frozenset({"Struggle", "Rest", "Counter", "Round", "Return", "Recover", "Endure", "Block"})


def moves_in(question: str, game_state: GameState) -> tuple[str, ...]:
    """Moves used in this game that the question names; one that is also an ordinary word needs its capital."""
    asked = f" {' '.join(question.casefold().replace('-', ' ').split())} "
    used = dict.fromkeys(event.move for event in _events(game_state) if event.kind == "move" and event.move)
    return tuple(move for move in used if (move not in _ALSO_WORDS or re.search(rf"\w.*\b{move}\b", question)) and any(
        f"{before}{move.casefold().replace('-', ' ')}{after}" in asked for before in " \"'(" for after in " ?!.,;:'\")s"))


def move_answer(move: str, game_state: GameState) -> str:
    names = side_names(game_state)
    lines = [f"- Turn {event.turn}: {event_line(event, names)}" for event in _events(game_state) if event.kind == "move" and event.move == move]
    return f"### {move} in this game\n\nIt was used {len(lines)} {'time' if len(lines) == 1 else 'times'}.\n" + "\n".join(lines)


def between_answer(first: tuple[str, str], second: tuple[str, str], game_state: GameState) -> str:
    """Every move one of two Pokemon used on the other."""
    names, lines = side_names(game_state), []
    order: dict[tuple[str, str], list[int]] = {first: [], second: []}
    acted: dict[int, tuple[str, str]] = {}
    for event in _events(game_state):
        actor = (event.actor_player, team_species(game_state, event.actor_player, event.actor))
        if event.kind != "move" or actor not in (first, second):
            continue
        other = second if actor == first else first
        if acted.setdefault(event.turn, actor) == other and event.turn not in order[other]:
            order[other].append(event.turn)
        reached = {(hit.player, team_species(game_state, hit.player, hit.species)) for hit in event.hits}
        reached |= {(player, team_species(game_state, player, species))
                    for player, _, species in (entry.partition(":") for entry in event.unaffected_targets)}
        if other in reached:
            lines.append(f"- Turn {event.turn}: {event_line(event, names)}")
    title = f"### {_label(game_state, *first)} and {_label(game_state, *second)} in this game"
    moved = [f"- {_label(game_state, *who)}: {', '.join(f'turn {turn}' for turn in turns) or 'never'}" for who, turns in order.items()]
    return "\n\n".join([
        title, "**Moves one used on the other:**\n" + "\n".join(lines) if lines else "Neither used a damaging move on the other.",
        "**Who moved first, on turns when both used a move:**\n" + "\n".join(moved),
        "Move priority, Tailwind and Trick Room also decide the order, so moving first does not prove a higher Speed."])
