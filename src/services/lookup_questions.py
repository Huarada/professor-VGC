"""Recognize the questions that code can answer by itself (ADR-105, ADR-145).

A question must match one of these patterns from start to finish. Any extra condition ("... with Tailwind up") changes
the answer, so it is left to free text instead of being ignored.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Iterable, Sequence

from src.domain.lookups import GameTopic, Lookup, LookupKind
from src.domain.models import GameState
from src.domain.names import to_id
from src.services.asked_facts import named_turns
from src.services.question_topics import asks_judgement, asks_shown_sets, doubts_the_answer, game_topics, is_off_topic
from src.services.review_facts import asks_team_change, reviews_this_game
from src.services.side_labels import owner_meant, player_meant, side_names
from src.services.topic_answers import moves_in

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
    r"how many (?:kos|knockouts) did each pok[eé]mon (?:get|make|have)")
_POLITE = re.compile(r"^(?:(?:hey|hi|hello|ok|please|(?:can|could|would) you(?: please)?(?! (?:use|run|have|bring|play|switch|protect|lead|stack|get)\b)|do you know|i want to know)[, ]+)+|[, ]+(?:please|thanks)$", re.I)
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

    text = re.sub(r"^(what|who)['’]?s\b", r"\1 is", _POLITE.sub("", " ".join(question.split()).rstrip(" ?.!")), flags=re.I)

    def match(*patterns: str) -> re.Match[str] | None:
        return next((found for pattern in patterns if (found := re.fullmatch(pattern, text, re.I))), None)

    def found_mon(result: re.Match[str], tag: str) -> tuple[str, str]:
        owner = (result[f"owner{tag}"] or "").casefold()
        player, named = next((player for player, name in names.items() if name.casefold() == owner), ""), species[result[f"mon{tag}"].casefold()]
        return player or owner_meant(result.string[:result.start(f"mon{tag}")], named, game_state), named

    if doubts_the_answer(text):
        return Lookup(kind=LookupKind.CERTAINTY, pokemon=())
    if asks_team_change(question):
        replaced = re.search(rf"\b(?:replace|swap out|substitute|replacements? for|better than) {mon('')}(?![\w-])", text, re.I)
        player, leaves = _team_change_player(question, game_state, names), ""
        if replaced is not None:
            named, target = found_mon(replaced, "")
            holders = [side.player for side in game_state.sides if any(entry.species == target for entry in side.team)]
            player = named or (holders[0] if len(holders) == 1 else player)
            leaves = target if any(side.player == player and any(entry.species == target for entry in side.team) for side in game_state.sides) else ""
        return Lookup(kind=LookupKind.TEAM_CHANGE, pokemon=((player, leaves),)) if player else None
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
        rf"(?:which|what) moves? did {mon('')} use{_HERE}", rf"(?:show me |tell me |list )?(?:every|all|each|the) (?:moves?|attacks?) (?:that )?{mon('')} (?:used|made|did){_HERE}")
    if asked is not None:
        return Lookup(kind=LookupKind.ACTIONS, pokemon=(found_mon(asked, ""),))
    asked = match(
        rf"(?:which|what) {_FACT} did {mon('')} (?:have|hold|carry|use|run|reveal|show){_HERE}",
        rf"(?:which|what) {_FACT} was {mon('')} (?:holding|carrying|using|running){_HERE}",
        rf"what was {mon('')} (?:holding|carrying|running){_HERE}", rf"(?:which|what) item (?:is|does|did) {mon('')}(?: holding| hold| have)?{_HERE}",
        rf"what (?:is|was) the {_FACT} (?:on|of) {mon('')}{_HERE}", rf"(?:is|was) {mon('')} scarfed{_HERE}",
        rf"what(?:['’]s| is| are| was| were) {mon('')}['’]s? {_FACT}{_HERE}", rf"{mon('')}['’]s? {_FACT}")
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
    if (spread := _spread_lookup(text, mon, found_mon)) is not None:
        return spread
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
    if asked is not None:
        return Lookup(kind=LookupKind.USAGE, pokemon=(found_mon(asked, ""),))
    asked_about = list(dict.fromkeys(found_mon(result, "") for result in re.finditer(rf"(?<![\w-]){mon('')}(?![\w-])", text, re.I)))
    if text and not asked_about and is_off_topic(text) and not moves_in(text, game_state) and not re.search(rf"(?<!\w)(?:{owners})(?!\w)", text, re.I):
        return Lookup(kind=LookupKind.HELP, pokemon=())
    return _by_topic(text, asked_about, game_state) or _by_words(text, asked_about)


_BULK_WORD = r"bulk(?:y|ier)?|hp|def|spe|spd|speed|defen[cs]es?|investment|invest|evs?|ev['’]?e?d|spreads?|points?|stats|train(?:ed|ing)?|buil[dt]|fast(?:er)?|make|get|let|lets"
_NEEDS = re.compile(rf"\b(?:{_BULK_WORD})\b", re.I)
# Every other word a question about a spread may have. A word outside both lists can be a condition, so the question is refused.
_SPREAD_FILLER = re.compile(
    rf"(?:{_BULK_WORD}|how|much|many|what|which|is|are|was|does|do|can|could|should|would|will|must|there|i|you|we|it|my|the|an?|any|to|for|on|in|of|with|and|or|so|that|still|also|be|"
    r"needs?|needed|required?|requires?|have|has|run|runs|put|gives?|use|wants?|allows?|helps?|enough|special|sp|stats?|amount|minimum|least|lowest|fewest|best|possible|way|while|just|tell|me)", re.I)
_MOVE_WORDS = r"(?:(?!(?:in|on|at|after|before|under|if|when|with|without|from|and|while|for|to|a|an|the|one|two|three|both|every|any|critical|hits?|attacks?)\b)[a-z][\w'-]*(?: |\b)){1,3}"


def _spread_lookup(text: str, mon: Callable[[str], str], found_mon: Callable[[re.Match[str], str], tuple[str, str]]) -> Lookup | None:
    """How many stat points a Pokemon needs to survive an attack, to be faster than another, or both (ADR-154, ADR-155).

    It takes out what to survive and what to outspeed. What is left must name one Pokemon and hold no unknown word."""
    strongest = r"(?:strongest|best|most common|usual)"
    survive = re.search(
        rf"\b(?:(?:survive|live|tank|take)s?|(?:not|avoid) (?:get(?:ting)?|be(?:ing)?) (?:ohko['’]?e?d|ko['’]?e?d|one[- ]shot|knocked out) (?:by|from)) (?:"
        rf"(?:(?:an?|one|the) (?:{strongest} )?(?:hit|attack) (?:from|of|by) |an? )?{mon('1')}(?:['’]s {strongest} (?:attack|move|hit)|['’]s (?P<own>{_MOVE_WORDS})| (?:hit|attack)\b| (?P<after>{_MOVE_WORDS}))?"
        rf"|(?:an? |the )?(?P<first>{_MOVE_WORDS}) ?from {mon('2')}|(?P<any>an? (?:hit|attack)))(?![\w-])", text, re.I)
    rest = f"{text[:survive.start()]} {text[survive.end():]}" if survive is not None else text
    fast = re.search(rf"\b(?:outspeed(?:s|ing)?|(?:be |being )?faster than|mov(?:es?|ing) before) (?:(?P<same>it|them)|(?P<some>something|anything)|{mon('3')})(?![\w-])", rest, re.I)
    rest = f"{rest[:fast.start()]} {rest[fast.end():]}" if fast is not None else rest
    subjects = list(re.finditer(rf"(?<![\w-]){mon('')}(?![\w-])", rest, re.I))
    others = re.findall(r"[^\s,.:;?!]+", re.sub(rf"(?<![\w-]){mon('')}(?![\w-])", " ", rest, flags=re.I))
    if (survive is None and fast is None) or len(subjects) != 1 or not _NEEDS.search(rest) or not all(_SPREAD_FILLER.fullmatch(word) for word in others):
        return None
    who, rival = found_mon(subjects[0], ""), found_mon(fast, "3") if fast is not None and fast["mon3"] else None
    if survive is None:
        return Lookup(kind=LookupKind.SPREAD, pokemon=(who, rival), outspeed=True) if rival is not None else None
    attacker = rival if survive["any"] else found_mon(survive, "1" if survive["mon1"] else "2")
    if attacker is None:
        return None
    faster = rival or (attacker if fast is not None and fast["same"] else None)
    move = (survive["own"] or survive["after"] or survive["first"] or "").strip()
    return Lookup(kind=LookupKind.SPREAD, pokemon=(who, attacker, *([faster] if faster else [])), survive=True, outspeed=fast is not None, move=move)


_CONDITION = re.compile(r"\b(?:if|(?<!deal )(?<!trouble )(?<!problem )(?<!problems )(?<!struggle )(?<!struggles )(?<!struggling )with|without|after|before|when|under|unless|instead|and then)\b|\bin (?:trick room|tailwind|the)\b", re.I)
_IN_PAST = re.compile(r"\b(?:did|was|were|had|have|has|got|been)\b|\bthis (?:game|match|battle)\b", re.I)
_SET_PART = re.compile(rf"\b{_FACT}\b", re.I)
_SHOWN = re.compile(rf"\b(?:was|were|did|had|have|reveal\w*|know|knew|show\w*|see|seen|{_NICKNAMES})\b", re.I)
_DIED = re.compile(r"\b(?:faint(?:ed|s)?|die[ds]?|dead|death|ko['’]?e?d|knocked out|killed|finished off|took out|taken out|take down|took down|go(?:es)? down|went down|lost|lose)\b", re.I)
_DID = re.compile(r"\b(?:perform\w*|contribut\w*|moves? did|did\b.*\buse|used|do|done|any good|good game|useful|useless|work|knock out|ko|kos|kill|damage)\b", re.I)
_RECOMMEND = re.compile(
    r"\b(?:good|best|better|standard|recommend\w*|usual\w*|common\w*|popular|typical\w*|optimal|ideal|people|players|normal\w*|should|needs?|suggest\w*)\b", re.I)
_IN_BATTLE = re.compile(r"\b(?:damage|hit|hurt|faster|slower|outspeed|first|beat|ko|kill|knock|attack\w*|target\w*|how much|do to)\b", re.I)
_VERSUS = re.compile(
    r"\b(?:vs\.?|versus|matchup|beats?|wins?|loses?|faster|slower|outspeeds?|speed|knock\w* out|[1-4o]hko|ko|kill|one[- ]shot|hits?|hurts?|damage|"
    r"surviv\w+|live|take|tank|do(?:es)? .*against|fare|matche?s? up|threaten\w*|checks?|counters?|handle|better|stronger|good against)\b", re.I)


def _by_topic(text: str, named: Sequence[tuple[str, str]], game_state: GameState) -> Lookup | None:
    """A plain question about the recorded game: which part of the log it wants (ADR-146). A judgement stays a review."""
    if game_state.outcome is None or not game_state.outcome.events:
        return None
    if not named and asks_shown_sets(text):
        return Lookup(kind=LookupKind.TOPICS, pokemon=(), topics=(GameTopic.SETS,))
    if not reviews_this_game(text, side_names(game_state).values(), names_pokemon=bool(named)) or asks_team_change(text):
        return None
    topics = game_topics(text)
    if asks_judgement(text, topics):
        return None
    turns = named_turns(text, game_state)
    if turns:
        return Lookup(kind=LookupKind.TURN, pokemon=(), turn=turns[0], other_turn=turns[1] if len(turns) > 1 else 0)
    if topics:
        return Lookup(kind=LookupKind.TOPICS, pokemon=(), topics=topics)
    moves = moves_in(text, game_state)
    return Lookup(kind=LookupKind.MOVE, pokemon=(), move=moves[0]) if len(moves) == 1 and not named else None


def _by_words(text: str, named: Sequence[tuple[str, str]]) -> Lookup | None:
    """A question about one or two named Pokemon in words the exact patterns do not have, without a condition."""
    if len(named) == 1 and re.search(r"\bhow much (?:hp|health)\b.*\b(?:left|finish\w*|end\w*)\b", text, re.I):
        return Lookup(kind=LookupKind.ACTIONS, pokemon=tuple(named))
    if not named or len(named) > 2 or _CONDITION.search(text):
        return None
    past = bool(_IN_PAST.search(text))
    if len(named) == 2:
        versus = not past and _VERSUS.search(text) and not _SET_PART.search(text)
        if versus:
            return Lookup(kind=LookupKind.MATCHUP, pokemon=tuple(named))
        return Lookup(kind=LookupKind.BETWEEN, pokemon=tuple(named)) if past and _IN_BATTLE.search(text) and not asks_judgement(
            re.sub(r"\bbeat\b", "", text, flags=re.I)) else None
    who = tuple(named)
    ends = re.search(rf"\b(?:against|beats?|counters?|deal with|handle|stop|losing to|lose to|answers? (?:to|for)|counters? (?:to|for)|checks?|weak to|(?:struggl\w+|trouble|problems?) (?:with|against)) (?:\w+['’]s |my |their |a |the )?{re.escape(named[0][1])}\b"
                     rf"|\b{re.escape(named[0][1])} (?:is )?weak (?:to|against)$", text, re.I)
    if ends and not past and not _SET_PART.search(text) and re.match(r"(?:what|which|who|how|i|any|my|name|give|list|suggest|best)\b", text, re.I):
        return Lookup(kind=LookupKind.COUNTERS, pokemon=who)
    advice = re.search(r"\b(?:should|could|would)\b.*\bhave\b", text, re.I)
    if (_SET_PART.search(text) or re.search(rf"\b(?:run|hold(?:ing)?|{_NICKNAMES})\b", text, re.I)) and not advice:
        if _RECOMMEND.search(text) and not re.search(r"\bagainst\b|\bto (?:beat|survive|live|ko)\b", text, re.I):
            return Lookup(kind=LookupKind.USAGE, pokemon=who)
        if _SHOWN.search(text) and not re.search(r"\bteammates?\b|\bmoves? did\b|\bagainst\b", text, re.I) and not _RECOMMEND.search(text):
            return Lookup(kind=LookupKind.SHOWN, pokemon=who)
    if re.search(r"\b(?:should|could|would|why did (?:i|we)|mistake|worth|and why|too (?:early|late|soon)|sacrific\w*|g[ai]ve up|(?:right|good|bad) call)\b", text, re.I):
        return None
    if _DIED.search(text) and not re.search(r"\bhow many\b", text, re.I):
        return Lookup(kind=LookupKind.FAINT, pokemon=who)
    return Lookup(kind=LookupKind.ACTIONS, pokemon=who) if past and (_DID.search(text) or (reviews_this_game(text) and not asks_judgement(text))) or re.search(r"\bperformance\b", text, re.I) else None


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


_THE_WINNER = re.compile(r"\b(?:the winner|winning (?:player|team|side))\b", re.I)
_WINNER = re.compile(r"\b(?:winner|winning (?:player|team|side)|won|vencedor)\b", re.I)


def _team_change_player(question: str, game_state: GameState, names: dict[str, str]) -> str:
    """The player the question names, else the one the user is, else the winner if it asks about the winner, else the
    loser; "" with no winner."""
    named = [player for player, name in names.items() if re.search(rf"(?<!\w){re.escape(name)}(?!\w)", question, re.I)]
    if len(named) == 1:
        return named[0]
    winner = game_state.outcome.winner_player if game_state.outcome else None
    if (meant := player_meant(question, game_state)) and not (winner and _THE_WINNER.search(question)):
        return meant
    if not winner:
        return ""
    if _WINNER.search(question):
        return winner
    return next((player for player in names if player != winner), "")
