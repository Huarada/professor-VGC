"""Helpers that turn a GameState into prompt-ready battle context.

Shared by every orchestration backend so the selection stage sees the same
rosters and the explanation stage sees the same ground-truth ordered timeline.
"""

from __future__ import annotations

from collections.abc import Sequence

from src.domain.models import BattleEvent, FieldWindow, GameState
from src.services.side_labels import event_line, label_text
from src.services.turning_point import pokemon_left


def rosters(game_state: GameState) -> dict[str, list[str]]:
    """Map player id -> species brought (fallback to the full team roster)."""
    result: dict[str, list[str]] = {}
    for side in game_state.sides:
        brought = side.brought()
        if not brought:
            brought = [mon.species for mon in side.team]
        result[side.player] = brought
    return result


def forme_bases(game_state: GameState) -> dict[tuple[str, str], str]:
    """(player, forme) -> the species the side brought, so a Mega shares its base Pokemon's faint."""
    return {(side.player, forme): mon.species
            for side in game_state.sides for mon in side.team for forme in mon.battle_formes}


def candidate_species(game_state: GameState) -> list[str]:
    """Flat, de-duplicated list of the species worth analyzing."""
    seen: dict[str, None] = {}
    for species in rosters(game_state).values():
        for name in species:
            seen.setdefault(name, None)
    return list(seen.keys()) or game_state.involved_species()


def context_species(game_state: GameState, focus: list[str] | None = None) -> list[str]:
    """Every species in play (both sides) and every forme seen in battle (usage
    data lists a Mega under its own name), plus any extra focus species."""
    seen: dict[str, None] = {}
    for name in candidate_species(game_state):
        seen.setdefault(name, None)
    for side in game_state.sides:
        for mon in side.team:
            for forme in mon.battle_formes:
                seen.setdefault(forme, None)
    for name in focus or []:
        seen.setdefault(name, None)
    return list(seen.keys())


def told_events(events: Sequence[BattleEvent]) -> list[BattleEvent]:
    """The timeline without a second line on an item already lost (a Berry's healing or damage-reduction line)."""
    lost: dict[tuple[str, str], str] = {}
    kept = []
    for event in events:
        if event.kind == "item":
            who, (item, change) = (event.actor_player, event.actor), event.effects
            if change in ("revealed", "lost") and lost.get(who) == item:
                continue
            lost[who] = item if change == "lost" else ""
        kept.append(event)
    return kept


def outcome_summary(game_state: GameState, *, named_sides: bool = False) -> str:
    """The strictly ordered ground-truth timeline for prompts; a Pokemon with no
    "used <move>" line before fainting did not act. ``named_sides`` writes the player's name, never p1/p2, next to every
    Pokemon (ADR-082).
    """
    outcome = game_state.outcome
    if outcome is None:
        return ""
    names = {side.player: (side.player_name or side.player) for side in game_state.sides}

    losses: dict[str, int] = {}
    for ko in outcome.kos:
        losses[ko.player] = losses.get(ko.player, 0) + 1
    score = "; ".join(
        f"{names.get(p, p)} lost {c}" for p, c in sorted(losses.items())
    )

    lines: list[str] = []
    forfeiter_id = "" if named_sides else f" ({outcome.forfeited_player or '?'})"
    if outcome.forfeited_name:
        lines.append(
            f"IMPORTANT — {outcome.forfeited_name}{forfeiter_id} "
            "FORFEITED this game. It did NOT end by their team being defeated in play: "
            "do not narrate the win as 'earned' through strategy beyond what the actual "
            "timeline below shows, do not invent a final score from a full team wipeout, "
            "and do not imply the forfeiting side's un-brought/still-alive Pokemon lost a "
            "fight they never had."
        )
    if outcome.winner_name:
        lines.append(f"Winner: {outcome.winner_name}" + ("." if named_sides else f" ({outcome.winner_player or '?'})."))
        losers = [name for player, name in names.items() if player != outcome.winner_player]
        if named_sides and len(losers) == 1:
            lines.append(f"Loser: {losers[0]}. Coaching 'the losing player' means coaching {losers[0]}.")
    if named_sides and game_state.asker:
        me = names.get(game_state.asker, game_state.asker)
        lines.append(f'The user played as {me}: "I" and "my" mean {me}, and the advice is for {me}.')
    if score:
        lines.append("Score — " + score + ".")
    lines.append(f"Total turns: {outcome.turns}.")

    # Rosters stated once up front, so the model never infers sides from the
    # per-event prefixes (it once credited a losing side's Pokemon to the winner).
    side_rosters = rosters(game_state)
    for side in game_state.sides:
        roster = side_rosters.get(side.player, [])
        if roster:
            heading = (f"Pokemon {names.get(side.player, side.player)} brought" if named_sides
                       else f"{side.player} roster ({names.get(side.player, side.player)})")
            lines.append(f"{heading}: " + ", ".join(roster) + ".")

    if outcome.events:
        lines.append("")
        lines.append(
            "Ordered timeline (exact order of actions; a Pokemon with no 'used' "
            "line before it faints did NOT act):"
        )
        current_turn = None
        for event in told_events(outcome.events):
            if event.turn != current_turn:
                current_turn = event.turn
                label = "Leads" if current_turn == 0 else f"Turn {current_turn}"
                conds = field_conditions(game_state, current_turn)
                if named_sides:
                    conds = [label_text(cond, names) for cond in conds]
                    left = pokemon_left(game_state, current_turn) if current_turn else {}
                    conds += ["Pokemon left: " + ", ".join(f"{names[player]} {count}" for player, count in left.items())] if left else []
                suffix = f" [{'; '.join(conds)}]" if conds else ""
                lines.append(f"{label}{suffix}:")
            line = event_line(event, names) if named_sides else event.text
            if event.replaced:
                line = line.removesuffix(".") + (f" to replace {event.replaced}, which had fainted." if event.replaced_fainted
                                                 else f", switching out {event.replaced}.")
            if event.kind == "faint":  # a knockout by a move is on that move's own line
                line = line.removesuffix(".") + (", but not from a move that hit it (recoil, its own move, a status, "
                                                 "the weather or another effect).")
            lines.append(f"  - {line}")
    return "\n".join(lines)


_ENDED = " (ended this turn)"
_STARTED = " (started this turn)"


def _expired_on(window: FieldWindow, turn: int) -> bool:
    return window.end_turn == turn and not window.open_at_end


def _sequence_label(kind: str, windows: list[FieldWindow], turn: int) -> list[str]:
    """One label for a weather or terrain during ``turn``: only one is ever up,
    so a replacement reads ``weather Sun → Rain`` (never two at once) and an
    expiry is marked."""
    covering = [w for w in windows if w.covers(turn)]
    if not covering:
        return []
    label = f"{kind} {' → '.join(w.name for w in covering)}"
    return [label + _ENDED if _expired_on(covering[-1], turn) else label]


def field_conditions(game_state: GameState, turn: int) -> list[str]:
    """Field conditions active at some point of ``turn``, for timeline annotations."""
    field = game_state.field
    if field is None:
        return []
    labels: list[str] = []
    for side in game_state.sides:
        if field.tailwind_active(side.player, turn):
            labels.append(f"Tailwind {side.player}")
    if field.trick_room_active(turn):
        # The timeline has no line for it, so a reader took it as up before the move that set it (ADR-161).
        last = game_state.outcome.events[-1].turn if game_state.outcome and game_state.outcome.events else turn
        ended = turn < last and any(window[1] == turn for window in field.trick_room)
        started = any(window[0] == turn for window in field.trick_room)
        labels.append("Trick Room" + (_ENDED if ended else _STARTED if started else ""))
    labels += _sequence_label("weather", field.weather, turn)
    labels += _sequence_label("terrain", field.terrain, turn)
    for side in game_state.sides:
        for window in field.screens.get(side.player, []):
            if window.covers(turn):
                label = f"{window.name} {side.player}"
                labels.append(label + _ENDED if _expired_on(window, turn) else label)
    return labels
