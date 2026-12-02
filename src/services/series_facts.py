"""The facts a BO3 series summary may print: code writes every fact, the model only selects ids (ADR-114).

The summary reuses each game's review catalog (ADR-112) and adds what only the whole series shows: the score, each game's
leads and Pokemon brought, and the opposing Pokemon that knocked out the most across the games.
"""

from __future__ import annotations

from collections.abc import Sequence

from src.domain.models import GameState
from src.domain.review_facts import WHOLE_GAME, ReviewCatalog, ReviewFact
from src.domain.series import Bo3Evidence, SeriesGameEvidence
from src.services.battle_context import forme_bases

_PREFIXES = {"key_plays": "P", "lost_actions": "L", "changes": "C"}


def build_series_catalog(evidence: Bo3Evidence, states: Sequence[GameState],
                         games: Sequence[ReviewCatalog | None]) -> ReviewCatalog:
    """One catalog for the series: every game's facts, tagged with their game, and the series' own facts."""
    facts: list[ReviewFact] = []
    advised: list[str] = []
    for number, catalog in enumerate(games, 1):
        if catalog is None:
            continue
        advised += [name for name in catalog.advised if name not in advised]
        # A game's "plan for" fact is replaced by the series count below.
        sides = evidence.games[number - 1].players_by_side  # p1/p2 can swap between games; names cannot
        facts += [fact.model_copy(update={"game": number, "player": sides[fact.player]}) for fact in catalog.facts
                  if not (fact.turn == WHOLE_GAME and fact.text.startswith("Plan for "))]
    facts += [threat for name in advised if (threat := _main_threat(name, evidence, states)) is not None]
    counts = dict.fromkeys(_PREFIXES, 0)
    numbered = []
    for fact in facts:
        counts[fact.section] += 1
        numbered.append(fact.model_copy(update={"id": f"{_PREFIXES[fact.section]}{counts[fact.section]}"}))
    return ReviewCatalog(result=_result(evidence), advised=tuple(advised), facts=tuple(numbered), series=True)


def _result(evidence: Bo3Evidence) -> str:
    """The score, then each game's winner, leads and the Pokemon each player brought."""
    score = "-".join(str(evidence.score[name]) for name in evidence.players)
    head = (f"{evidence.winner} won the series ({' vs '.join(evidence.players)}: {score})." if evidence.winner else
            f"The series is incomplete ({' vs '.join(evidence.players)}: {score}).")
    return "\n".join([head, *(f"- {_game_line(game, evidence.players)}" for game in evidence.games)])


def _game_line(game: SeriesGameEvidence, players: Sequence[str]) -> str:
    winner = f"{game.winner} won" if game.winner else "no recorded winner"
    leads = "; ".join(f"{name} {' and '.join(game.leads[name])}" for name in players if game.leads.get(name))
    brought = "; ".join(f"{name} {', '.join(game.brought[name])}" for name in players if game.brought.get(name))
    return f"**Game {game.number}:** {winner}. Leads: {leads}. Brought: {brought}."


def _main_threat(name: str, evidence: Bo3Evidence, states: Sequence[GameState]) -> ReviewFact | None:
    """The opposing Pokemon whose moves knocked out the most of this player's Pokemon across the series (at least two)."""
    found: dict[tuple[str, str], list[str]] = {}
    lost = 0
    for game, state in zip(evidence.games, states):
        side = next((player for player, owner in game.players_by_side.items() if owner == name), None)
        if side is None or state.outcome is None:
            continue
        bases = forme_bases(state)
        lost += sum(ko.player == side for ko in state.outcome.kos)
        for event in state.outcome.events:
            if event.kind != "move" or event.actor_player == side or not event.actor:
                continue
            knocked = sum(hit.player == side and hit.hp_after == 0.0 for hit in event.hits)
            rival = (game.players_by_side[event.actor_player], bases.get((event.actor_player, event.actor), event.actor))
            found.setdefault(rival, []).extend([f"game {game.number}: {event.move} on turn {event.turn}"] * knocked)
    (owner, species), moves = max(found.items(), key=lambda entry: len(entry[1]), default=(("", ""), []))
    if len(moves) < 2:
        return None
    return ReviewFact(id="", section="changes", player=name, turn=WHOLE_GAME, game=0,
                      text=f"Plan for {owner}'s {species} next time.",
                      reason=f"Across the series it made {len(moves)} of the {lost} knockouts against {name} "
                             f"({', '.join(dict.fromkeys(moves))}).")
