"""Recognize the questions that code can answer by itself (ADR-105, ADR-145).

A question must match one of these patterns from start to finish. Any extra condition ("... with Tailwind up") changes
the answer, so it is left to free text instead of being ignored.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Iterable, Sequence

from src.domain.lookups import Lookup, LookupKind
from src.domain.models import GameState
from src.domain.names import to_id
from src.services.review_facts import asks_team_change
from src.services.side_labels import side_names

_TOPIC = r"(?:items?|moves?|movesets?|abilit(?:y|ies)|sets?|builds?)"
_TOPICS = rf"{_TOPIC}(?:(?:,| and|, and) {_TOPIC})*"
_OFTEN = r"(?:(?:usually|normally|commonly|most often|typically) )?"
_POPULAR = r"(?:the )?(?:best|(?:most )?(?:used|common|popular))"
_SPREAD = r"(?:evs?|ev spreads?|spreads?|natures?|stat points?)"
_FACT = rf"(?:{_TOPIC}|{_SPREAD})"
_HERE = r"(?: (?:in |during )?(?:this|the) (?:game|match|battle))?"
_FAINTED = r"(?:faint|die|go down|get (?:knocked out|ko['’]?e?d|killed))(?: so (?:fast|quickly|early|soon))?"
_ON_TURN = r"(?: (?:on|in) turn \d{1,3})?"
_NICKNAMES = "scarf|specs|band|sash"
_FELL = r"(?:fainted|died|went down|(?:was|got) (?:knocked out|ko['’]?e?d|killed))"
_LUCK = (
    r"(?:did|was|were) .{1,40}? (?:un)?lucky", r"how (?:un)?lucky (?:was|were) .{1,40}", r"was there any luck(?: involved)?", r"(?:was|is) (?:it|this|that) (?:just )?(?:bad |good )?luck(?: or skill)?",
    r"(?:was|were) there (?:an? |any )?(?:crits?|critical hits?|miss(?:es)?|hax)(?: that mattered)?",
    r"(?:how much|how) did (?:hax|luck|rng|crits?) (?:affect|matter in|decide|change) (?:this|the) (?:game|match|battle)",
    r"(?:did|was) (?:hax|luck|rng|(?:the )?crits?) (?:matter|a factor|decide (?:the|this) game)",
    r"how many (?:crits?|critical hits?|misses)(?: (?:were there|did (?:i|we|they) (?:get|have)))?")
_TOTALS = (
    r"(?:who|(?:which|what) pok[eé]mon) (?:did|dealt) the (?:most|least) damage", r"(?:who|which pok[eé]mon) (?:had|got|made|has) (?:the )?(?:most|more) (?:kos|knockouts)",
    r"how many (?:kos|knockouts) did each (?:pok[eé]mon|player|side) (?:get|make|have)")
_POLITE = re.compile(r"^(?:(?:hey|hi|hello|ok|please|(?:can|could|would) you(?: please)?|do you know|i want to know)[, ]+)+|[, ]+(?:please|thanks)$", re.I)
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
    for alias, name in _short_names(game_state).items():
        species[alias] = name
    owners = "|".join(re.escape(name) for name in names.values())
    known = "|".join(re.escape(name) for name in sorted(species, key=len, reverse=True))

    def mon(tag: str) -> str:
        return rf"(?:(?P<owner{tag}>{owners})['’]s |my |their )?(?P<mon{tag}>{known})"

    text = re.sub(r"^(what|who)s\b", r"\1 is", _POLITE.sub("", " ".join(question.split()).rstrip(" ?.!")), flags=re.I)

    def match(*patterns: str) -> re.Match[str] | None:
        return next((found for pattern in patterns if (found := re.fullmatch(pattern, text, re.I))), None)

    def found_mon(result: re.Match[str], tag: str) -> tuple[str, str]:
        owner = (result[f"owner{tag}"] or "").casefold()
        player = next((player for player, name in names.items() if name.casefold() == owner), "")
        return player, species[result[f"mon{tag}"].casefold()]

    if asks_team_change(question):
        replaced = re.search(rf"\b(?:replace|swap out|substitute) {mon('')}(?![\w-])", text, re.I)
        player = _team_change_player(question, game_state, names)
        if replaced is not None:
            named, target = found_mon(replaced, "")
            holders = [side.player for side in game_state.sides if any(entry.species == target for entry in side.team)]
            player = named or (holders[0] if len(holders) == 1 else player)
        return Lookup(kind=LookupKind.TEAM_CHANGE, pokemon=((player, ""),)) if player else None
    game = _game_lookup(text, game_state, match)
    if game is not None:
        return game
    asked = match(
        rf"(?:why|how|when) did {mon('')} {_FAINTED}{_ON_TURN}{_HERE}", rf"why {mon('')} {_FELL}{_ON_TURN}{_HERE}",
        rf"(?:why|how|when) (?:was|got) {mon('')} (?:knocked out|ko['’]?e?d|killed){_ON_TURN}{_HERE}",
        rf"(?:what|who) (?:killed|ko['’]?e?d|knocked out|took out) {mon('')}{_HERE}", rf"(?:why|how) did (?:i|we|they) lose {mon('')}")
    if asked is not None:
        return Lookup(kind=LookupKind.FAINT, pokemon=(found_mon(asked, ""),))
    asked = match(
        rf"how many (?:kos|knockouts) did {mon('')} (?:get|make|have|score){_HERE}", rf"how much damage did {mon('')} (?:do|deal){_HERE}",
        rf"what did {mon('')} do{_HERE}", rf"how did {mon('')} (?:do|perform|play){_HERE}")
    if asked is not None:
        return Lookup(kind=LookupKind.ACTIONS, pokemon=(found_mon(asked, ""),))
    asked = match(
        rf"(?:which|what) {_FACT} did {mon('')} (?:have|hold|carry|use|run|reveal|show){_HERE}",
        rf"(?:which|what) {_FACT} was {mon('')} (?:holding|carrying|using|running){_HERE}",
        rf"what was {mon('')} (?:holding|carrying|running){_HERE}", rf"(?:which|what) item (?:is|does|did) {mon('')}(?: holding| hold| have)?{_HERE}",
        rf"what (?:is|was) the {_FACT} (?:on|of) {mon('')}{_HERE}", rf"(?:is|was) {mon('')} scarfed{_HERE}",
        rf"what(?:['’]s| is| are| was| were) {mon('')}['’]s? {_FACT}{_HERE}")
    if asked is not None:
        return Lookup(kind=LookupKind.SHOWN, pokemon=(found_mon(asked, ""),))
    asked = match(
        rf"(?:what|who|(?:what|which) pok[eé]mon) (?:counters?|beats?|checks?|stops?|is (?:good|strong) against) {mon('')}",
        rf"(?:what(?:['’]s| is| are) )?(?:the |a |some )?(?:best|good)? ?(?:counters?|checks?|answers?) (?:to|for|against) {mon('')}",
        rf"how (?:do|can|should|would) (?:i|we|you) (?:beat|counter|handle|stop|check|deal with) {mon('')}")
    if asked is not None:
        return Lookup(kind=LookupKind.COUNTERS, pokemon=(found_mon(asked, ""),))
    by_item = {to_id(name): name for name in items}
    if by_item:
        any_item = "|".join(re.escape(name) for name in sorted(by_item.values(), key=len, reverse=True))
        asked = match(
            rf"what (?:if|would (?:happen|have happened) if) {mon('')} "
            rf"(?:held|had|carried|had held|had carried|was holding|were holding|had been holding) "
            rf"(?:an? |the )?(?P<item>{any_item})(?: instead)?")
        if asked is not None:
            return Lookup(kind=LookupKind.ITEM, pokemon=(found_mon(asked, ""),), item=by_item[to_id(asked["item"])])
        held = rf"(?:an? |the )?(?:{any_item}|{_NICKNAMES}){_HERE}"
        asked = match(rf"(?:is|was) {mon('')} (?:holding |carrying |running |using )?{held}", rf"(?:did|does) {mon('')} have {held}")
        if asked is not None:
            return Lookup(kind=LookupKind.SHOWN, pokemon=(found_mon(asked, ""),))
    # The one-on-one answer also gives each side's damage and who moves first, so it answers those questions too.
    asked = match(
        rf"(?:does|do|can|could|would|will) {mon('')} (?:beat|defeat|win against) {mon('2')}"
        r"(?: (?:in )?(?:a )?(?:one[- ]on[- ]one|1v1))?",
        rf"(?:does|do|can|could|would|will) {mon('')} (?:outspeed|move before) {mon('2')}",
        rf"(?:is|are) {mon('')} (?:faster|slower) than {mon('2')}",
        rf"how much (?:damage )?(?:does|do|can|could|would|will) {mon('')} (?:do|deal) (?:to|against|into) {mon('2')}",
        rf"{mon('')} (?:vs\.?|versus|against) {mon('2')}", rf"does {mon('')} win (?:vs\.?|versus|against) {mon('2')}",
        rf"(?:who|which(?: one)?)(?: is|['’]s) (?:faster|slower)[,:]? {mon('')} or {mon('2')}",
        rf"{mon('')} or {mon('2')}[,:]? (?:who|which(?: one)?)(?: is|['’]s) (?:faster|slower)",
        rf"(?:who|which(?: one)?) wins[,:]? {mon('')} or {mon('2')}",
        rf"(?:does|can|could|would|will) {mon('')} (?:ohko|2hko|ko|kill|one[- ]shot|knock out) {mon('2')}(?: in one hit)?",
        rf"(?:does|can|could|would|will) {mon('')} (?:survive|live|take) (?:(?:a|an|one) (?:hit|attack) from )?{mon('2')}")
    if asked is not None:
        return Lookup(kind=LookupKind.MATCHUP, pokemon=(found_mon(asked, ""), found_mon(asked, "2")))
    asked = match(
        rf"(?:which|what) {_FACT} (?:does|do|should|would|could|can) {mon('')} {_OFTEN}(?:run|use|have){_WHERE}",
        rf"(?:which|what) {_FACT} (?:should|do|can) i (?:run|use|put|give) (?:on|to|for) {mon('')}{_WHERE}",
        rf"(?:the )?(?:most )?(?:best|used|common|popular) {_FACT} (?:(?:for|on) )?{mon('')}{_WHERE}", rf"how (?:should|do|can) i ev {mon('')}", rf"what (?:should|does|do) {mon('')} {_OFTEN}run{_WHERE}",
        rf"(?:give me |suggest )(?:a |the best )?{_FACT} for {mon('')}{_WHERE}", rf"(?:which|what) {_FACT} (?:is|are) best (?:for|on) {mon('')}{_WHERE}",
        rf"what(?:['’]s| is| are) {_POPULAR} {_FACT} (?:for|on) {mon('')}{_WHERE}",
        rf"(?:which|what) {_TOPICS} (?:does|do|should|would|could|can) {mon('')} {_OFTEN}(?:run|use|hold|carry|have){_WHERE}",
        rf"(?:which|what) {_TOPICS} (?:would|could|can) (?:best )?(?:help|improve|suit|fit) {mon('')}(?: (?:the )?(?:most|best))?",
        rf"(?:which|what) {_TOPICS} (?:is|are) {_POPULAR} (?:for|on) {mon('')}{_WHERE}",
        rf"what(?:['’]s| is| are) {_POPULAR} {_TOPICS} (?:for|on) {mon('')}{_WHERE}")
    return Lookup(kind=LookupKind.USAGE, pokemon=(found_mon(asked, ""),)) if asked is not None else None


def _short_names(game_state: GameState) -> dict[str, str]:
    """Other names for a Pokemon in this game, casefolded: its base ("Ninetales" for Ninetales-Alola, when only one Pokemon
    here has that base) and its Mega, whose log facts belong to the team entry."""
    names: dict[str, set[str]] = {}
    team = [mon for side in game_state.sides for mon in side.team]
    for mon in team:
        names.setdefault(mon.species.split("-")[0].casefold(), set()).add(mon.species)
        for forme in mon.battle_formes:
            if "-Mega" in forme and forme.startswith(mon.species.split("-")[0]):
                for alias in (forme, f"Mega {mon.species.split('-')[0]}"):
                    names.setdefault(alias.casefold(), set()).add(mon.species)
    exact = {mon.species.casefold() for mon in team}
    return {alias: found.pop() for alias, found in names.items() if len(found) == 1 and alias not in exact}


def _game_lookup(text: str, game_state: GameState, match: Callable[..., re.Match[str] | None]) -> Lookup | None:
    """A question about one turn or the luck of a recorded battle: these name no Pokemon."""
    outcome = game_state.outcome
    if outcome is None or not outcome.events:
        return None
    turn = r"(?:turn (?P<number>\d{1,3})|the (?P<edge>first|last|final) turn)"
    asked = match(
        rf"(?:tell me |explain |describe )?what (?:happened|went on|went down) (?:(?:on|in|during|at) )?{turn}{_HERE}", turn,
        rf"what did (?:they|we|i|both players|the players) do (?:(?:on|in|during|at) )?{turn}{_HERE}",
        rf"(?:explain|describe|show(?: me)?|summari[sz]e|walk me through|tell me about) {turn}(?: in (?:more )?detail)?{_HERE}")
    if asked is not None:
        number = int(asked["number"]) if asked["number"] else 1 if asked["edge"].casefold() == "first" else outcome.turns
        return Lookup(kind=LookupKind.TURN, pokemon=(), turn=number)
    if match(*_TOTALS) is not None:
        return Lookup(kind=LookupKind.ACTIONS, pokemon=())
    return Lookup(kind=LookupKind.LUCK, pokemon=()) if match(*_LUCK) is not None else None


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
