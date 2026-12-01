"""BO1 advice that the advised player could not follow: acting with the other side's Pokemon, or using a move the
Pokemon never showed (ADR-096).

Advice uses only moves confirmed in the game (CLAUDE.md §8), so "Pelipper had the option to set up Trick Room" is flagged
when Pelipper never used Trick Room. Only moves used by some Pokemon in the game are recognized as moves.
"""

from __future__ import annotations

import re

from src.domain.models import GameState
from src.services.advice_claims import _players_by_label, _team_names
from src.services.battle_context import forme_bases
from src.services.faint_timing import clause_around, sentences
from src.services.side_attribution import MARK, alternation, canonical

_MODAL = r"(?:should|could|might|ought|needs?\s+to|had\s+the\s+option|consider\w*|failed\s+to|better)"
_LIST_ITEM = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+")


def _advised_lines(answer: str, labels: str) -> list[tuple[str, str | None]]:
    """Each line with the player a header such as "Player B should have:" advises, for the list items under it."""
    header = re.compile(rf"(?<![\w-])({labels}){MARK}\s+(?:\w+\s+){{0,2}}?{_MODAL}\b[^:]*:{MARK}\s*$", re.I)
    found: list[tuple[str, str | None]] = []
    current: str | None = None
    for line in answer.splitlines():
        if not _LIST_ITEM.match(line) and line.strip():
            current = None
        found.append((line, current))
        heading = header.search(line)
        if heading:
            current = heading.group(1)
    return found


def own_side_advice_issues(answer: str, game_state: GameState) -> list[str]:
    """A player told to switch out or Protect a Pokemon that only the other player brought."""
    owners = _team_names(game_state)
    who = _players_by_label(game_state)
    if not owners or len(who) != 2:
        return []
    labels = alternation(list(who))
    species = alternation(list(owners))
    names = {side.player: side.player_name or side.player for side in game_state.sides}
    mention = re.compile(rf"(?<![\w-]){MARK}({labels}){MARK}(?![\w-])(?!{MARK}['’]s)", re.I)
    modal = re.compile(rf"^{MARK}\s+(?:\w+\s+){{0,2}}?{_MODAL}\b", re.I)
    possessive = rf"(?:{MARK}(?:{labels}){MARK}['’]s{MARK}\s+)?"
    action = re.compile(rf"\b(?:switch\w*|swap\w*)\s+(?:out\s+)?{possessive}{MARK}(?P<out>{species}){MARK}(?![\w-])"
                        rf"|\b(?:protect|detect){MARK}\s+(?:on|with)\s+{possessive}{MARK}(?P<guard>{species}){MARK}(?![\w-])",
                        re.I)
    issues: list[str] = []
    for line, header in _advised_lines(answer, labels):
        for sentence in sentences(line, list(owners)):
            for match in action.finditer(sentence):
                spoken = list(mention.finditer(sentence, 0, match.start()))
                if spoken:  # the last player named before the action must be the one advised
                    advised = spoken[-1].group(1) if modal.match(sentence[spoken[-1].end():]) else None
                else:
                    advised = header
                if advised is None:
                    continue
                mon = canonical(match.group("out") or match.group("guard"), owners)
                player = who[advised.casefold()]
                if player in owners.get(mon, frozenset()):
                    continue
                verb = "switch it out" if match.group("out") else "Protect with it"
                other = " and ".join(names[p] for p in sorted(owners.get(mon, frozenset())))
                issues.append(f'"{match.group(0).strip()}": {mon} belongs to {other}, so {names[player]} cannot {verb}. '
                              "Advise each player only about their own Pokemon.")
    return list(dict.fromkeys(issues))


def unshown_move_issues(answer: str, game_state: GameState) -> list[str]:
    """Advice that a Pokemon use a move the log never shows it using."""
    owners = _team_names(game_state)
    outcome = game_state.outcome
    if not owners or outcome is None:
        return []
    bases = forme_bases(game_state)
    used: dict[tuple[str, str], set[str]] = {}
    moves: dict[str, str] = {}
    for event in outcome.events:
        if event.kind == "move" and event.move:
            base = bases.get((event.actor_player, event.actor), event.actor)
            used.setdefault((event.actor_player, base), set()).add(event.move.casefold())
            moves[event.move.casefold()] = event.move
    if not moves:
        return []
    who = _players_by_label(game_state)
    labels = alternation(list(who))
    species = alternation(list(owners))
    move = alternation(list(moves.values()))
    owner = rf"(?:{MARK}(?P<who>{labels}){MARK}['’]s{MARK}\s+)?"
    # "Pelipper had the option to set up Trick Room": the Pokemon is the modal's own subject. A comma, a pronoun or a
    # conjunction in between ("Diggersby, whereas it could have used") hands the move to someone else.
    subject = re.compile(
        rf"(?<![\w-]){owner}{MARK}(?P<mon>{species}){MARK}(?![\w-])"
        rf"(?P<span>\s+(?:had\s+the\s+option\s+to|(?:should|could|might|ought\s+to|needs?\s+to)(?:['’]ve|\s+have)?)"
        rf"(?:\s+(?!(?:use|using|used|set)\b)[a-z]+){{0,3}}?)"
        rf"\s+(?:use|using|used|set\s+up|setting\s+up)\s+{MARK}(?P<move>{move}){MARK}(?![\w-])", re.I)
    # "using Protect on Scrafty": only a self-targeting move names its user after "on"
    guard = re.compile(rf"\b(?:use|using|used)\s+{MARK}(?P<move>protect|detect){MARK}\s+(?:on|with)\s+{owner}"
                       rf"{MARK}(?P<mon>{species}){MARK}(?![\w-])", re.I)
    advice = re.compile(rf"\b{_MODAL}\b", re.I)
    issues: list[str] = []
    for sentence in sentences(answer, list(owners)):
        # the advice word sits between the subject and the move, or anywhere in the clause of "using Protect on X"
        found = [(m, m.group("span"), m.group("span")) for m in subject.finditer(sentence)] + [
            (m, "", clause_around(sentence, m.start(), m.end())) for m in guard.finditer(sentence)]
        for match, span, advised in found:
            if not advice.search(advised):
                continue
            if re.search(r"\b(?:instead\s+of|rather\s+than)\b", sentence[:match.start()][-40:] + span, re.I):
                continue
            mon = canonical(match.group("mon"), owners)
            named = {who[label.casefold()]} if (label := match.group("who")) else set()
            players = (named & owners.get(mon, frozenset())) or owners.get(mon, frozenset())
            name = match.group("move").casefold()
            if name not in moves or any(name in used.get((p, bases.get((p, mon), mon)), set()) for p in players):
                continue
            issues.append(f'"{match.group(0).strip()}": {mon} never used {moves[name]} in this game. Advise only moves '
                          "the log shows for that Pokemon.")
    return list(dict.fromkeys(issues))
