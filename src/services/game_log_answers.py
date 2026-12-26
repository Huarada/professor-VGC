"""Answers that only restate the battle log: one turn, one faint, the luck in a game (ADR-145).

The review is about the whole game, so it never answered "What happened on turn 1?" or "Why did Pelipper faint?".
"""

from __future__ import annotations

import re
from collections.abc import Iterator

from src.domain.models import BattleEvent, GameState
from src.services.battle_context import field_conditions, told_events
from src.services.damage_wording import logged_percent
from src.services.side_labels import event_line, label_text, side_names

Combatant = tuple[str, str]
_FROM_LOG = ("*This comes from the battle log. It says what happened, not whether the plays were good. For that, ask what "
             "a player should have done.*")


def team_species(game_state: GameState, player: str, name: str) -> str:
    """The team entry a name in the log belongs to: a Mega forme maps to its base Pokemon."""
    for side in game_state.sides:
        if side.player == player:
            for mon in side.team:
                if name == mon.species or name in mon.battle_formes or name.startswith(f"{mon.species}-"):
                    return mon.species
    return name


def dealt_by(game_state: GameState, player: str, species: str) -> tuple[float, int, int]:
    """Damage dealt, knockouts and moves used, from the log, not the engine (which skips targets it cannot calculate);
    only hits on opponents count."""
    dealt, kos, used = 0.0, 0, 0
    for event in game_state.outcome.events if game_state.outcome else []:
        if event.kind != "move" or event.actor_player != player or team_species(game_state, player, event.actor) != species:
            continue
        used += 1
        for hit in event.hits:
            before = logged_percent(hit.hp_before_raw)
            if hit.player != player and before is not None and hit.hp_after is not None:
                dealt += max(before - hit.hp_after, 0.0)
                kos += hit.hp_after == 0.0
    return round(dealt, 1), kos, used


def turn_answer(turn: int, game_state: GameState) -> str:
    outcome, names = game_state.outcome, side_names(game_state)
    if outcome is None or not outcome.events:
        return "There is no recorded battle here, so the app cannot say what happened on a turn."
    if not 1 <= turn <= outcome.turns:
        return f"The game lasted {outcome.turns} {'turn' if outcome.turns == 1 else 'turns'}, so it has no turn {turn}."
    lines = [f"- {event_line(event, names)}" for event in told_events(outcome.events) if event.turn == turn]
    parts = [f"### Turn {turn}"]
    conditions = [label_text(label, names) for label in field_conditions(game_state, turn)]
    if conditions:
        parts.append(f"**In effect during this turn:** {'; '.join(conditions)}.")
    parts.append("**What happened, in order:**\n" + "\n".join(lines) if lines else "The log shows no action on this turn.")
    hp = outcome.hp_by_turn.get(turn, {})
    if hp:
        parts.append("**HP at the end of the turn:** " + "; ".join(
            f"{names.get(player, player)}'s {species} {f'{left:g}%' if left else 'fainted'}"
            for key, left in hp.items() for player, _, species in [key.partition(":")]) + ".")
    return "\n\n".join([*parts, _FROM_LOG])


def _hits_on(who: Combatant, game_state: GameState) -> Iterator[tuple[BattleEvent, float | None, float | None]]:
    """Each move that damaged ``who``, with its HP before and after."""
    for event in game_state.outcome.events if game_state.outcome else []:
        for hit in event.hits:
            if hit.player == who[0] and team_species(game_state, hit.player, hit.species) == who[1] and hit.hp_after is not None:
                yield event, logged_percent(hit.hp_before_raw), hit.hp_after


def faint_answer(who: Combatant, game_state: GameState) -> str:
    outcome, names = game_state.outcome, side_names(game_state)
    label = f"{names.get(who[0], who[0])}'s {who[1]}"
    side = next((side for side in game_state.sides if side.player == who[0]), None)
    if outcome is None or side is None or who[1] not in side.brought():
        return f"{label} was not brought into this game, so it did not faint."
    turns = [ko.turn for ko in outcome.kos if ko.player == who[0] and team_species(game_state, ko.player, ko.fainted) == who[1]]
    hits = [(event, before, after) for event, before, after in _hits_on(who, game_state)
            if before is None or after is None or after < before]
    if not turns:
        parts = [f"### {label}\n\n{label} did not faint in this game."]
    else:
        parts = [f"### Why {label} fainted"]
    decisive = []
    for turn in turns:  # Revival Blessing can bring a Pokemon back, so it can faint twice
        found = next((hit for hit in hits if hit[0].turn == turn and hit[2] == 0.0), None)
        if found is None:
            parts += [f"It fainted on turn {turn}, but not from the direct damage of a move that hit it. Recoil, its own move, "
                      "an item, a status, the weather or another effect took its last HP.", turn_events(turn, game_state)]
            continue
        decisive.append(found)
        event, before, _ = found
        partner = ", its own partner," if event.actor_player == who[0] else ""
        source = f"{names.get(event.actor_player, event.actor_player)}'s {event.actor}{partner}"
        left = f"took it from {before:g}% HP to 0%" if before is not None else "took its last HP"
        parts.append(f"It fainted on turn {turn}: {source} used {event.move}, which {left}{_critical(event, who, game_state)}.")
    earlier = [hit for hit in hits if not any(hit is found for found in decisive)]
    if earlier:
        parts.append("**Other hits it took:**\n" + "\n".join(
            f"- Turn {event.turn}: {names.get(event.actor_player, event.actor_player)}'s {event.actor}'s {event.move} took it "
            f"from {f'{before:g}%' if before is not None else 'unknown'} to {after:g}% HP{_critical(event, who, game_state)}."
            for event, before, after in earlier))
    return "\n\n".join([*parts, _FROM_LOG])


def actions_answer(who: Combatant, game_state: GameState) -> str:
    """Every move one Pokemon used, in order, with its totals."""
    names = side_names(game_state)
    label = f"{names.get(who[0], who[0])}'s {who[1]}"
    side = next((side for side in game_state.sides if side.player == who[0]), None)
    if game_state.outcome is None or side is None or who[1] not in side.brought():
        return f"{label} was not brought into this game."
    lines = [f"- Turn {event.turn}: {event_line(event, names)}" for event in game_state.outcome.events
             if event.kind == "move" and event.actor_player == who[0] and team_species(game_state, who[0], event.actor) == who[1]]
    dealt, knockouts, used = dealt_by(game_state, *who)
    total = (f"It used {used} {'move' if used == 1 else 'moves'}, dealt {dealt:g}% damage to opponents in total (100% is one "
             f"full HP bar) and made {knockouts} {'knockout' if knockouts == 1 else 'knockouts'}.")
    return "\n\n".join([f"### What {label} did", total if lines else "It used no move in this game.",
                        *(["**Its moves, in order:**\n" + "\n".join(lines)] if lines else []),
                        "*This comes from the battle log. Damage does not measure support, such as Tailwind, Protect or "
                        "drawing attacks, so it does not say how useful the Pokemon was.*"])


def totals_answer(game_state: GameState) -> str:
    """What every Pokemon brought into the game did, the most damage first."""
    names = side_names(game_state)
    rows = [(dealt_by(game_state, side.player, species), f"{names[side.player]}'s {species}")
            for side in game_state.sides for species in side.brought()]
    if not rows:
        return "The log shows no Pokemon brought into this game."
    rows.sort(key=lambda row: (-row[0][0], row[1]))
    table = [f"| {label} | {used} | {dealt:g}% | {knockouts} |" for (dealt, knockouts, used), label in rows]
    return "\n\n".join([
        "### What each Pokemon did", "\n".join(["| Pokemon | Moves | Damage | KOs |", "|---|---|---|---|", *table]),
        "*From the battle log: damage and knockouts made by moves on opponents (100% is one full HP bar). Damage does not "
        "measure support, such as Tailwind, Protect or drawing attacks, so the first row is not necessarily the best Pokemon.*"])


def turn_events(turn: int, game_state: GameState) -> str:
    names = side_names(game_state)
    events = game_state.outcome.events if game_state.outcome else []
    return f"**The log for turn {turn}:**\n" + "\n".join(f"- {event_line(e, names)}" for e in told_events(events) if e.turn == turn)


def _critical(event: BattleEvent, who: Combatant, game_state: GameState) -> str:
    crits = [entry.split(":", 1) for entry in event.critical_targets]
    return " (critical hit)" if any((player, team_species(game_state, player, name)) == who for player, name in crits) else ""


def luck_answer(game_state: GameState) -> str:
    """Critical hits and misses, the chance events the log names; never whether they decided the game."""
    outcome, names = game_state.outcome, side_names(game_state)
    if outcome is None or not outcome.events:
        return "There is no recorded battle here, so the app cannot look for luck."

    def label(entry: str) -> str:
        player, _, species = entry.partition(":")
        return f"{names.get(player, player)}'s {species}"

    crits, misses = [], []
    for event in outcome.events:
        if event.kind != "move":
            continue
        used = f"- Turn {event.turn}: {label(f'{event.actor_player}:{event.actor}')}'s {event.move}"
        crits += [f"{used} was a critical hit on {label(target)}." for target in event.critical_targets]
        if "missed" in (*event.effects, *event.partner_effects) and "immune" not in (*event.effects, *event.partner_effects):
            misses += [f"{used} missed {label(target)}." for target in event.unaffected_targets]
    parts = ["### Luck in this game",
             "**Critical hits:**\n" + "\n".join(crits) if crits else "The log shows no critical hit.",
             "**Misses:**\n" + "\n".join(misses) if misses else "The log shows no miss."]
    return "\n\n".join([*parts, "*These are the critical hits and misses in the battle log. The list leaves out other chance "
                        "effects, such as flinches, sleep turns, full paralysis and damage rolls. It does not say who would "
                        "have won without them. Some moves always land a critical hit, which is not luck.*"])


_TURNS = re.compile(r"\bturns?\s+(\d{1,3})(?:\s*(?:,|&|and|or|to|-)\s*(?:turn\s+)?(\d{1,3}))?", re.I)


def named_facts(question: str, game_state: GameState) -> str:
    """What the log shows about the one or two turns, else the one Pokemon, a review question names; "" otherwise.

    The review's facts cover the whole game, so without this a question about turn 2 could get no word about turn 2."""
    outcome = game_state.outcome
    if outcome is None or not outcome.events:
        return ""
    turns = dict.fromkeys(int(number) for found in _TURNS.findall(question) for number in found if number)
    known = [turn for turn in turns if 1 <= turn <= outcome.turns]
    if known:
        return "\n\n".join(turn_answer(turn, game_state).removesuffix(f"\n\n{_FROM_LOG}") for turn in known[:2])
    named = [(side.player, species) for side in game_state.sides for species in side.brought()
             if re.search(rf"(?<![\w-]){re.escape(species)}(?![\w-])", question, re.I)
             or re.search(rf"(?<![\w-]){re.escape(species.split('-')[0])}(?![\w-])", question, re.I)]
    if len(named) != 1:
        return ""
    fainted = any(ko.player == named[0][0] and team_species(game_state, ko.player, ko.fainted) == named[0][1] for ko in outcome.kos)
    parts = [actions_answer(named[0], game_state)] + ([faint_answer(named[0], game_state)] if fainted else [])
    return "\n\n".join(part.removesuffix(f"\n\n{_FROM_LOG}") for part in parts)
