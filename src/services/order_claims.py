"""Deterministic checks of move order, hits through Protect and which move made a knockout (ADR-161).

All read only wording that names the Pokemon itself. A move order is checked when the sentence names exactly one turn
and both Pokemon used a move on it. A hit through Protect is checked against every turn that Pokemon protected, and a
knockout against every hit that move landed in the game.
"""

from __future__ import annotations

import re

from src.domain.models import GameState
from src.services.battle_context import forme_bases
from src.services.battle_moment import protected_by_turn
from src.services.faint_timing import clause_around, sentences, turn_numbers
from src.services.side_attribution import MARK, alternation, canonical, owners_by_species

_NOT_A_CLAIM = re.compile(
    r"\b(?:would|could|might|may|should|can|cannot|if|whether|not|never|no|nothing|none|without|fail\w*|unable)\b|n['’]t\b", re.I)
_THROUGH = (r"(?:(?:hit|hits|went|goes|got|broke|punched|struck|landed|connected|passed)\s+(?:\w+\s+)?through"
            r"|bypass(?:ed|es)|ignored)")


def _names(game_state: GameState) -> tuple[dict[str, frozenset[str]], dict[str, str], str, str]:
    """Owners by species, player by name, and the patterns of an optional owner and of a species."""
    owners = owners_by_species(game_state)
    who = {(side.player_name or side.player).casefold(): side.player for side in game_state.sides}
    who |= {side.player: side.player for side in game_state.sides}
    return owners, who, rf"{MARK}(?:{alternation(list(who))}){MARK}(?:'s|’s){MARK}\s+", alternation(list(owners))


def _player(owner_text: str | None, mon: str, owners: dict[str, frozenset[str]], who: dict[str, str]) -> str | None:
    if owner_text:
        return who.get(re.sub(r"[*_`]|['’]s", "", owner_text).strip().casefold())
    players = owners.get(mon, frozenset())
    return next(iter(players)) if len(players) == 1 else None


def move_order_issues(answer: str, game_state: GameState) -> list[str]:
    owners, who, owner, species = _names(game_state)
    if game_state.outcome is None or not owners or len(game_state.sides) != 2:
        return []
    claim = re.compile(
        rf"(?<![\w-])(?P<who1>{owner})?{MARK}(?P<mon1>{species}){MARK}\s+(?:(?:still|then|also|again|actually)\s+)?"
        rf"(?:moved|acted|attacked|went)\s+(?P<order>before|after)\s+(?P<who2>{owner})?{MARK}(?P<mon2>{species})(?![\w-])", re.I)
    base = forme_bases(game_state)
    issues = []
    for sentence in sentences(answer, list(owners)):
        turns = turn_numbers(sentence)
        if len(turns) != 1:
            continue
        (turn,) = turns
        acted = [(event.actor_player, base.get((event.actor_player, event.actor), event.actor))
                 for event in game_state.outcome.events if event.kind == "move" and event.turn == turn]
        for match in claim.finditer(sentence):
            if _NOT_A_CLAIM.search(clause_around(sentence, match.start(), match.end())):
                continue
            pair = []
            for index in "12":
                mon = canonical(match.group(f"mon{index}"), owners)
                player = _player(match.group(f"who{index}"), mon, owners, who)
                pair.append((player or "", base.get((player or "", mon), mon)))
            first, second = pair if match.group("order").casefold() == "before" else reversed(pair)
            if first in acted and second in acted and acted.index(first) > acted.index(second):
                issues.append(f'"{match.group(0)}" (turn {turn}): the log shows {second[1]} moved before {first[1]} on that turn.')
    return list(dict.fromkeys(issues))


def through_protect_issues(answer: str, game_state: GameState) -> list[str]:
    owners, who, owner, species = _names(game_state)
    if game_state.outcome is None or not owners or len(game_state.sides) != 2:
        return []
    claim = re.compile(rf"(?<![\w-]){_THROUGH}\s+(?P<who>{owner})?{MARK}(?P<mon>{species}){MARK}(?:'s|’s){MARK}\s+{MARK}(?:Protect|Detect)\b", re.I)
    events = game_state.outcome.events
    protected = protected_by_turn(events)
    base = forme_bases(game_state)
    issues = []
    for sentence in sentences(answer, list(owners)):
        for match in claim.finditer(sentence):
            if _NOT_A_CLAIM.search(clause_around(sentence, match.start(), match.end())):
                continue
            mon = canonical(match.group("mon"), owners)
            player = _player(match.group("who"), mon, owners, who)
            target = (player or "", base.get((player or "", mon), mon))
            turns = {turn for turn, mons in protected.items()
                     if target in {(side, base.get((side, name), name)) for side, name in mons}}
            hits = [hit for event in events if event.turn in turns for hit in event.hits
                    if (hit.player, base.get((hit.player, hit.species), hit.species)) == target]
            if any(hit.blocked_by for hit in hits) and all(hit.blocked_by for hit in hits):
                issues.append(f'"{match.group(0)}": the log shows {target[1]}\'s Protect blocked every move aimed at it '
                              f"(turn {', '.join(map(str, sorted(turns)))}); a spread move hit only its other targets.")
    return list(dict.fromkeys(issues))


def knockout_credit_issues(answer: str, game_state: GameState) -> list[str]:
    """"X's MOVE knocked out Y" when that move hit in this game but never took Y's last HP."""
    owners, who, owner, species = _names(game_state)
    if game_state.outcome is None or not owners or len(game_state.sides) != 2:
        return []
    hitting = [event for event in game_state.outcome.events
               if event.kind == "move" and any(hit.hp_after is not None for hit in event.hits)]
    if not hitting:
        return []
    target = rf"(?P<who2>{owner})?{MARK}(?P<mon2>{species}){MARK}(?![\w-]|['’]s)"
    claim = re.compile(
        rf"(?<![\w-])(?P<who1>{owner})?{MARK}(?P<mon1>{species}){MARK}(?:'s|’s){MARK}\s+(?:[\w-]+\s+){{0,2}}?"
        rf"{MARK}(?P<move>{alternation([event.move for event in hitting])}){MARK}\s+(?:(?:then|also|later|again|eventually|finally)\s+)?"
        rf"(?:(?:knocked\s+out|KO['’]?d|finished(?:\s+off)?|took\s+out|removed|eliminated)\s+{target}"
        rf"|knocked\s+{target.replace('who2', 'who3').replace('mon2', 'mon3')}\s+out)", re.I)
    base = forme_bases(game_state)
    issues = []
    for sentence in sentences(answer, list(owners)):
        for match in claim.finditer(sentence):
            if _NOT_A_CLAIM.search(clause_around(sentence, match.start(), match.end())):
                continue
            pair = []
            for mon_text, owner_text in ((match.group("mon1"), match.group("who1")),
                                         (match.group("mon2") or match.group("mon3"), match.group("who2") or match.group("who3"))):
                mon = canonical(mon_text, owners)
                player = _player(owner_text, mon, owners, who)
                pair.append((player or "", base.get((player or "", mon), mon)))
            (attacker, victim), move = pair, match.group("move").casefold()
            hits = [hit for event in hitting if event.move.casefold() == move
                    and (event.actor_player, base.get((event.actor_player, event.actor), event.actor)) == attacker
                    for hit in event.hits]
            if all(player for player, _ in pair) and hits and not any(
                    hit.hp_after == 0.0 and (hit.player, base.get((hit.player, hit.species), hit.species)) == victim for hit in hits):
                issues.append(f'"{match.group(0)}": in the log, {match.group("move")} by {attacker[1]} never took the last HP of {victim[1]}.')
    return list(dict.fromkeys(issues))
