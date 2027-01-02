"""Which turn decided the game: a deterministic reading of the logged HP and faints.

The score is material, not narrative: for each side the sum of the HP percent of every Pokemon it brought
(a fainted one counts 0), read at the end of each turn, after residual damage and healing (ADR-100). The explanation
narrates the result and never chooses the turn itself (it once picked a KO on a 2%-HP Pokemon).
"""

from __future__ import annotations

import re
from typing import Literal

from src.domain.models import BattleOutcome, BattleSnapshot, GameState, TurningPoint, TurnMaterial

_MARGIN = 0.5  # half a Pokemon's worth of HP: smaller leads flip with one roll or a chip tick
_ASKS_DECIDER = re.compile(
    r"turning|\badvantage\b.*\bshift|decided|decisive|deciding|swung|swing|won or lost|lost or won|\b(?:go|going|went|goes) (?:so )?(?:badly|wrong|downhill)\b|\bwhy\b.*\b(?:won|lost|win|lose)\b"
    r"|general|overall|full review|whole game|virada|virou|decidiu|decisiv|por\s*que\b.*\b(?:perd|ganh|venc)"
    r"|an[aá]lise geral", re.I)


def asks_turning_point(question: str) -> bool:
    """True when the question asks what decided the game, why it was won or lost, or for a general review (ADR-087)."""
    return not question.strip() or bool(_ASKS_DECIDER.search(question))


def material_by_turn(
    outcome: BattleOutcome, game_state: GameState,
) -> list[tuple[int, dict[tuple[str, str], float], list[str]]]:
    """HP of every Pokemon each side brought, and the faints, at the end of each turn. One not seen yet has full HP,
    and so has one that never entered (ADR-162)."""
    brought = [(side.player, name) for side in game_state.sides
               for name in (*side.brought(), *(f"never entered {number}" for number in range(side.unseen())))]
    return [
        (turn, {mon: max(0.0, min(100.0, hp.get(BattleSnapshot.key(*mon), 100.0))) for mon in brought},
         [f"{ko.player} {ko.fainted} fainted" for ko in outcome.kos if ko.turn == turn])
        for turn, hp in sorted(outcome.hp_by_turn.items()) if turn > 0
    ]


def pokemon_left(game_state: GameState, turn: int) -> dict[str, int]:
    """How many Pokemon each side still had when ``turn`` started; empty when the log does not say how many were brought."""
    if game_state.outcome is None or not all(side.team_size for side in game_state.sides):
        return {}
    before = [hp for at, hp, _ in material_by_turn(game_state.outcome, game_state) if at < turn]
    return {side.player: sum(left > 0 for (player, _), left in before[-1].items() if player == side.player) if before
            else max(side.team_size, len(side.brought())) for side in game_state.sides}


def find_turning_point(game_state: GameState) -> TurningPoint | None:
    """None without a winner (forfeits and unfinished logs have no meaningful turning point)."""
    outcome = game_state.outcome
    if outcome is None or not outcome.winner_player or outcome.forfeited_player or not outcome.events:
        return None
    winner = outcome.winner_player
    if len(game_state.sides) != 2 or winner not in {side.player for side in game_state.sides}:
        return None
    names = {side.player: side.player_name or side.player for side in game_state.sides}
    rows: list[TurnMaterial] = []
    previous_lead = 0.0
    for turn, hp, faints in material_by_turn(outcome, game_state):
        mine = [v for (player, _), v in hp.items() if player == winner]
        theirs = [v for (player, _), v in hp.items() if player != winner]
        lead = (sum(mine) - sum(theirs)) / 100
        rows.append(TurnMaterial(
            turn=turn, winner_alive=sum(v > 0 for v in mine), loser_alive=sum(v > 0 for v in theirs),
            winner_hp=round(sum(mine), 1), loser_hp=round(sum(theirs), 1), lead=round(lead, 2),
            swing=round(lead - previous_lead, 2), faints=faints))
        previous_lead = lead
    if not rows:
        return None
    rule: Literal["lead_held_to_the_end", "largest_swing"]
    held = len(rows)
    while held > 0 and rows[held - 1].lead >= _MARGIN:
        held -= 1
    if held < len(rows):
        chosen, rule = rows[held], "lead_held_to_the_end"
    else:
        chosen, rule = max(rows, key=lambda row: (row.swing, -row.turn)), "largest_swing"
    others = sorted((row for row in rows if row.turn != chosen.turn), key=lambda row: -abs(row.swing))[:2]
    kept = ("and kept at least half a Pokemon's worth of HP ahead until the end of the game." if
            rule == "lead_held_to_the_end" else "; no earlier turn held a clear lead, so this moved it the most.")
    summary = (f"After turn {chosen.turn} {names[winner]} led {chosen.winner_alive} Pokemon to {chosen.loser_alive} "
               f"({chosen.winner_hp:g}% against {chosen.loser_hp:g}% total HP) {kept}" if rule == "lead_held_to_the_end"
               else f"After turn {chosen.turn} {names[winner]} led {chosen.winner_alive} Pokemon to {chosen.loser_alive} "
                    f"({chosen.winner_hp:g}% against {chosen.loser_hp:g}% total HP){kept}")
    return TurningPoint(rule=rule, turn=chosen.turn, winner_player=winner, winner_name=names[winner],
                        summary=summary, candidates=[chosen, *others])
