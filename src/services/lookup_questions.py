"""Recognize the questions beyond the game that code can answer by itself (ADR-105).

A question must match one of these patterns from start to finish. Any extra condition ("... with Tailwind up") changes
the answer, so it is left to free text instead of being ignored.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Sequence

from src.domain.lookups import Lookup, LookupKind
from src.domain.models import GameState
from src.domain.names import to_id
from src.services.review_facts import asks_team_change
from src.services.side_labels import side_names

_TOPIC = r"(?:items?|moves?|movesets?|abilit(?:y|ies)|sets?|builds?)"
_TOPICS = rf"{_TOPIC}(?:(?:,| and|, and) {_TOPIC})*"
_OFTEN = r"(?:(?:usually|normally|commonly|most often|typically) )?"
_POPULAR = r"(?:the )?(?:best|(?:most )?(?:used|common|popular))"
_WHERE = r"(?: in (?:this|the) (?:metagame|meta|regulation|format))?"


def parse_lookup(
    question: str, game_state: GameState, mentioned: Sequence[str], items: Iterable[str],
) -> Lookup | None:
    """The lookup this question asks for, or None. ``mentioned`` are other species it names."""
    names = side_names(game_state)
    in_game = [mon.species for side in game_state.sides for mon in side.team]
    species = {name.casefold(): name for name in (*mentioned, *in_game)}
    if not species:
        return None
    owners = "|".join(re.escape(name) for name in names.values())
    known = "|".join(re.escape(name) for name in sorted(species.values(), key=len, reverse=True))

    def mon(tag: str) -> str:
        return rf"(?:(?P<owner{tag}>{owners})['’]s |my |their )?(?P<mon{tag}>{known})"

    text = " ".join(question.split()).rstrip(" ?.!")

    def match(*patterns: str) -> re.Match[str] | None:
        return next((found for pattern in patterns if (found := re.fullmatch(pattern, text, re.I))), None)

    def found_mon(result: re.Match[str], tag: str) -> tuple[str, str]:
        owner = (result[f"owner{tag}"] or "").casefold()
        player = next((player for player, name in names.items() if name.casefold() == owner), "")
        return player, species[result[f"mon{tag}"].casefold()]

    if asks_team_change(question):
        player = _team_change_player(question, game_state, names)
        return Lookup(kind=LookupKind.TEAM_CHANGE, pokemon=((player, ""),)) if player else None
    by_item = {to_id(name): name for name in items}
    if by_item:
        any_item = "|".join(re.escape(name) for name in sorted(by_item.values(), key=len, reverse=True))
        asked = match(
            rf"what (?:if|would (?:happen|have happened) if) {mon('')} "
            rf"(?:held|had|carried|had held|had carried|was holding|were holding|had been holding) "
            rf"(?:an? |the )?(?P<item>{any_item})(?: instead)?")
        if asked is not None:
            return Lookup(kind=LookupKind.ITEM, pokemon=(found_mon(asked, ""),), item=by_item[to_id(asked["item"])])
    # The one-on-one answer also gives each side's damage and who moves first, so it answers those questions too.
    asked = match(
        rf"(?:does|do|can|could|would|will) {mon('')} (?:beat|defeat|win against) {mon('2')}"
        r"(?: (?:in )?(?:a )?(?:one[- ]on[- ]one|1v1))?",
        rf"(?:does|do|can|could|would|will) {mon('')} (?:outspeed|move before) {mon('2')}",
        rf"(?:is|are) {mon('')} (?:faster|slower) than {mon('2')}",
        rf"how much (?:damage )?(?:does|do|can|could|would|will) {mon('')} (?:do|deal) (?:to|against|into) {mon('2')}")
    if asked is not None:
        return Lookup(kind=LookupKind.MATCHUP, pokemon=(found_mon(asked, ""), found_mon(asked, "2")))
    asked = match(
        rf"(?:which|what) {_TOPICS} (?:does|do|should|would|could|can) {mon('')} {_OFTEN}(?:run|use|hold|carry|have){_WHERE}",
        rf"(?:which|what) {_TOPICS} (?:would|could|can) (?:best )?(?:help|improve|suit|fit) {mon('')}(?: (?:the )?(?:most|best))?",
        rf"(?:which|what) {_TOPICS} (?:is|are) {_POPULAR} (?:for|on) {mon('')}{_WHERE}",
        rf"what(?:['’]s| is| are) {_POPULAR} {_TOPICS} (?:for|on) {mon('')}{_WHERE}")
    return Lookup(kind=LookupKind.USAGE, pokemon=(found_mon(asked, ""),)) if asked is not None else None


_WINNER = re.compile(r"\b(?:winner|winning (?:player|team|side)|won|vencedor)\b", re.I)


def _team_change_player(question: str, game_state: GameState, names: dict[str, str]) -> str:
    """The player the question names, else the winner if it asks about the winner, else the loser; "" with no winner."""
    named = [player for player, name in names.items() if re.search(rf"(?<!\w){re.escape(name)}(?!\w)", question, re.I)]
    if len(named) == 1:
        return named[0]
    winner = game_state.outcome.winner_player if game_state.outcome else None
    if not winner:
        return ""
    if _WINNER.search(question):
        return winner
    return next((player for player in names if player != winner), "")
