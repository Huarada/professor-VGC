"""The facts a BO3 series summary may print: code writes every fact, the model only selects ids (ADR-114).

The summary reuses each game's review catalog (ADR-112) and adds what only the whole series shows: the score, each game's
leads and Pokemon brought and what changed since the game before, the opposing Pokemon that knocked out the most across
the games, and advice for each next game built only from the games before it (ADR-137).
"""

from __future__ import annotations

from collections.abc import Sequence

from src.domain.models import GameState
from src.domain.review_facts import BEFORE_GAME, WHOLE_GAME, ReviewCatalog, ReviewFact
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
    facts += [fact for number in range(2, len(evidence.games) + 1) for name in advised
              for fact in before_game(number, name, evidence, states)]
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
    return "\n".join([head, *(f"- {_game_line(game, evidence.games[:index], evidence.players)}"
                              for index, game in enumerate(evidence.games))])


def _game_line(game: SeriesGameEvidence, earlier: Sequence[SeriesGameEvidence], players: Sequence[str]) -> str:
    winner = f"{game.winner} won" if game.winner else "no recorded winner"
    leads = "; ".join(f"{name} {' and '.join(game.leads[name])}" for name in players if game.leads.get(name))
    brought = "; ".join(f"{name} {', '.join(game.brought[name])}" for name in players if game.brought.get(name))
    return f"**Game {game.number}:** {winner}. Leads: {leads}. Brought: {brought}.{_changes(game, earlier, players)}"


def _changes(game: SeriesGameEvidence, earlier: Sequence[SeriesGameEvidence], players: Sequence[str]) -> str:
    """What each player did differently from the game before: observed, never a reason for it (ADR-137)."""
    if not earlier:
        return ""
    previous, parts = earlier[-1], []
    for name in players:
        now, before = game.leads.get(name, []), previous.leads.get(name, [])
        if now and before and set(now) != set(before):
            parts.append(f"{name} led {' and '.join(now)} instead of {' and '.join(before)}")
        seen = {mon for past in earlier for mon in past.brought.get(name, [])}
        if new := [mon for mon in game.brought.get(name, []) if mon not in seen]:
            parts.append(f"{name} brought {', '.join(new)} for the first time")
    return f" Changes since game {previous.number}: {'; '.join(parts)}." if parts else ""


def before_game(number: int, name: str, evidence: Bo3Evidence, states: Sequence[GameState]) -> list[ReviewFact]:
    """Advice for ``name`` before game ``number``, from the games before it only: what the player knew then (ADR-137).

    The opposing Pokemon that made at least two knockouts against them, and a lead the opponent repeated in every
    earlier game. Each says it leaves later games out and that the opponent can choose differently."""
    earlier, known = evidence.games[:number - 1], states[:number - 1]
    span = "game 1" if number == 2 else f"games 1-{number - 1}"
    effect = f"It uses only {span}; later games are left out, and the opponent can bring or lead differently."
    facts = []
    threat = _knockouts(name, earlier, known)
    if threat is not None:
        (owner, species), moves, lost = threat
        facts.append(ReviewFact(id="", section="changes", player=name, turn=BEFORE_GAME, game=number,
                                text=f"Plan for {owner}'s {species}.",
                                reason=f"In {span} it made {len(moves)} of the {lost} knockouts against {name} "
                                       f"({', '.join(dict.fromkeys(moves))}).", effect=effect))
    rival = next((player for player in evidence.players if player != name), "")
    leads = [game.leads.get(rival, []) for game in earlier]
    if leads and leads[0] and all(set(lead) == set(leads[0]) for lead in leads):
        shown = " and ".join(leads[-1])
        facts.append(ReviewFact(id="", section="changes", player=name, turn=BEFORE_GAME, game=number,
                                text=f"Plan a lead against {rival}'s {shown}.",
                                reason=f"{rival} led {shown} in {span}.", effect=effect))
    return facts


def _main_threat(name: str, evidence: Bo3Evidence, states: Sequence[GameState]) -> ReviewFact | None:
    """The opposing Pokemon whose moves knocked out the most of this player's Pokemon across the series (at least two)."""
    found = _knockouts(name, evidence.games, states)
    if found is None:
        return None
    (owner, species), moves, lost = found
    return ReviewFact(id="", section="changes", player=name, turn=WHOLE_GAME, game=0,
                      text=f"Plan for {owner}'s {species} next time.",
                      reason=f"Across the series it made {len(moves)} of the {lost} knockouts against {name} "
                             f"({', '.join(dict.fromkeys(moves))}).")


def _knockouts(name: str, games: Sequence[SeriesGameEvidence],
               states: Sequence[GameState]) -> tuple[tuple[str, str], list[str], int] | None:
    """The opposing Pokemon with the most knockouts against ``name`` in these games (at least two), each knockout, and
    how many Pokemon ``name`` lost in them."""
    found: dict[tuple[str, str], list[str]] = {}
    lost = 0
    for game, state in zip(games, states):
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
    rival, moves = max(found.items(), key=lambda entry: len(entry[1]), default=(("", ""), []))
    return (rival, moves, lost) if len(moves) >= 2 else None
