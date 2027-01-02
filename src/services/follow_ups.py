"""Complete a follow-up question with what the conversation was about, before anything reads it (ADR-147).

The rules that choose an answer read one question, so "why did it faint?" after "How did Pelipper do?" got a review of
the whole game. Only the user's own earlier questions are read, never the answers: those name many Pokemon and turns.
"""

from __future__ import annotations

import re
from collections.abc import Sequence

from src.domain.lookups import GameTopic
from src.domain.models import GameState
from src.services.asked_facts import named_pokemon, named_turns
from src.services.question_topics import doubts_the_answer, game_topics, is_off_topic
from src.services.review_facts import asks_team_change, reviews_this_game
from src.services.side_labels import owner_meant, side_names

_AND = re.compile(r"^(?:and|but|ok(?:ay)?|so|then|also)[, ]+", re.I)
_SWAP = re.compile(r"^(?:(?:and|but|ok(?:ay)?|so)[, ]+)?(?:(?:what|how) about |for |with |on |in )?(.+)$", re.I)
_NEXT = re.compile(r"\b(?:the )?(?:next turn|turn after(?: that)?|following turn)\b", re.I)
_BEFORE = re.compile(r"\b(?:the )?(?:previous turn|turn before(?: that)?|one turn (?:back|earlier|before)|back (?:one|a) turn|one before)\b", re.I)
_ONWARD = re.compile(r"(?:and |ok(?:ay)? |so )*(?:then(?: what)?|what(?: happened| did they do)? (?:next|then|after(?: that)?|afterwards)|(?:the )?next(?: one)?)", re.I)
_PART = re.compile(r"(?:and |ok(?:ay)? |so )*(?:(?:what|which|how)(?: about)? |with )?(?:(?:the |its )?(?:best |usual )?)(items?|moves?|abilit(?:y|ies)|sets?|natures?|evs?|spreads?|builds?)", re.I)
_REPEAT = re.compile(
    r"(?:sorry )?(?:i (?:do(?:n['’]t| not)|did(?:n['’]t| not)) (?:get|understand)(?: it| that| this)?|what do you mean|huh|(?:can|could) you (?:be more specific|explain)(?: that| it)?"
    r"|(?:and )?(?:any|what|which) ?(?:others?|other (?:options?|ideas?|ones?|pok[eé]mon)))", re.I)
_ONE_PLAY = re.compile(r"\b(?:better|best|right|correct|wrong|good|bad|safer?) (?:plays?|moves?|options?|choices?|decisions?|calls?|targets?)\b(?!.*\b(?:game|match|battle)\b)|(?<!was )(?<!were )(?<!is )(?<!are )(?<!hi )(?<!hey )(?<!hello )\bthere$", re.I)
_DECIDER = re.compile(r"\b(?:turning point|advantage (?:shift|shifted)|decisive|decided|key (?:moment|turn))\b", re.I)
_POSSESSIVE = re.compile(r"\b(?:its|his|her)\b", re.I)
_PRONOUN = re.compile(r"\b(?:it|he|she|him|that (?:pok[eé]mon|mon|one))\b", re.I)
# Words that look like they point back, but belong to a complete question about the game itself.
_OWN_SUBJECT = re.compile(
    r"\b(?:this|that|these|those) (?:game|match|battle|replay|loss|win|matchup|format|team|regulation|meta\w*|series|set|crit\w*|miss|luck|hax|weather|terrain|tailwind|trick room|leads?)\b|\bworth it\b|\b(?:did|does|do) it (?:all )?go(?:es)? (?:so )?(?:wrong|badly|downhill)\b"
    r"|\bit (?:rain|sunn|snow)\w*|\bit (?:be )?(?:possible|likely|normal|common)\b|\bwas it that\b|\bit (?:all|over|close|luck\w*|just luck|a close)\b", re.I)
_THAT_TURN = re.compile(r"\b(?:that|this|the same) turn\b", re.I)
_POINTS_BACK = re.compile(r"\b(?:it|its|that|this|they|them|those|these|instead|either|more|again|he|she|him)\b|\b(?:better|best|worse|worst) one\b", re.I)
_ELLIPSIS = re.compile(
    r"^(?:why(?: not| so| is that)?|how(?: so| come)?|really|with what|which ones?|when|where|who(?: is| was)? (?:faster|slower|first|better|wins?)|"
    r"what else|anything else|go on|explain|tell me more|more details?|for (?:me|the opponent|them)|(?:the )?opponent|what should i have done)$", re.I)
# The answer to these comes from the usage data; "tell me more" about it is not about the game.
_BEYOND = re.compile(r"^(?!.*\b(?:did|was|were)\b).*\b(?:counters?|checks?|beats?|good sets?|best sets?|usually|commonly)\b", re.I)
_NEW_SUBJECT = re.compile(r"^(?:(?:and|but|ok(?:ay)?|so)[, ]+)?(?:(?:what|how) about|and) (?!(?:that|this|it|they|them)\b)\S+(?: \S+){0,3}$", re.I)
_LONGEST = 300
_FAINT = re.compile(r"\b(?:faint\w*|die[ds]?|dead|ko\w*|knocked out|killed|lose|lost|(?:go|went) down)\b", re.I)
_AVOID = re.compile(r"\b(?:avoid\w*|prevent\w*|stop(?:ped)?|mistake|worth|matter\w*|my fault|bad|good|ok|different\w*)\b", re.I)
_SUBJECTS = {
    GameTopic.RESULT: "the game was won", GameTopic.KNOCKOUTS: "the order of the knockouts", GameTopic.LEADS: "the leads",
    GameTopic.BROUGHT: "the Pokemon on the bench", GameTopic.SPEED: "speed control", GameTopic.WEATHER: "the weather",
    GameTopic.TERRAIN: "the terrain", GameTopic.SCREENS: "the screens", GameTopic.MEGA: "the mega evolution",
    GameTopic.PROTECT: "Protect", GameTopic.SWITCHES: "the switches", GameTopic.STATUS: "the status conditions",
    GameTopic.SETS: "the items of both teams", GameTopic.LUCK: "the luck", GameTopic.TOTALS: "the most damage"}


def completed_question(question: str, earlier: Sequence[str], game_state: GameState) -> str:
    """The question with the subject it leaves out, or the question itself when it is complete. ``earlier`` holds the
    user's previous questions, oldest first; each one is completed first, so a subject lasts over several follow-ups."""
    last = ""
    for asked in earlier:
        completed = _complete(asked, last, game_state) if last else asked
        # Small talk and doubts have no subject of their own, so the one before stays.
        if named_pokemon(completed, game_state) or not (doubts_the_answer(completed) or is_off_topic(completed)):
            last = completed
    return _complete(question, last, game_state) if last else question


def _complete(question: str, last: str, game_state: GameState) -> str:
    text = " ".join(question.split()).rstrip(" ?.!")
    if not text or len(text.split()) > 12:
        return question
    turns, before = named_turns(text, game_state), named_turns(last, game_state)
    if _REPEAT.fullmatch(text):
        return last
    if before and _ONWARD.fullmatch(text):
        return f"What happened on turn {before[-1] + 1}?"
    if not turns and before:
        moved = _THAT_TURN.sub(f"turn {before[0]}", _BEFORE.sub(f"turn {before[0] - 1}", _NEXT.sub(f"turn {before[-1] + 1}", text)))
        if moved != text:
            text, turns = moved, named_turns(moved, game_state)
    mons, known = named_pokemon(text, game_state), named_pokemon(last, game_state)
    bare = _SWAP.fullmatch(text)
    rest = bare[1].casefold() if bare else ""
    if turns and re.fullmatch(r"(?:the )?turn \d+", rest):
        return re.sub(r"\bturn \d+", f"turn {turns[0]}", last, count=1, flags=re.I) if before else f"What happened on turn {turns[0]}?"
    if mons and len({name for _, name in known}) == 1 and _only_names(rest, mons, game_state):
        return _replace_name(last, known[0][1], bare[1] if bare else mons[0][1], game_state)
    if turns or mons:
        return question if text == " ".join(question.split()).rstrip(" ?.!") else f"{text}?"
    general = _BEYOND.search(last) or not (reviews_this_game(last, side_names(game_state).values()) or asks_team_change(last))
    if general and not (turns or mons) and _NEW_SUBJECT.match(text):
        return f"{last} {question}" if len(last) < _LONGEST else question
    part = _PART.fullmatch(text)
    if part is not None and len({name for _, name in known}) == 1:
        shown = _spoken(last, known[0][1], game_state)
        return f"What {part[1]} does {shown} usually run?" if _BEYOND.search(last) else f"What {part[1]} did {shown} have?"
    if rest in ("the back", "the bench"):
        return "Which Pokemon were in the back?"
    if game_topics(text) and not re.search(r"\b(?:that|its?)\b", text, re.I):
        return question
    names, points = list(dict.fromkeys(name for _, name in known)), _OWN_SUBJECT.sub(" ", text)
    if len(names) == 1 and not before and (_POSSESSIVE.search(points) or _PRONOUN.search(points)):
        shown = _spoken(last, names[0], game_state)
        if _FAINT.search(last) and _AVOID.search(text):  # "it" is the faint, not the Pokemon
            return f"{text} when {shown} fainted?"
        return f"{_PRONOUN.sub(shown, _POSSESSIVE.sub(f'{shown}’s', _AND.sub('', text))).replace('’', chr(39))}?"
    vague = _ELLIPSIS.match(_AND.sub("", text)) or _POINTS_BACK.search(points) or (before and _ONE_PLAY.search(text)) or (_DECIDER.search(last) and re.search(r"\bthere$|\bthat turn\b", text, re.I))
    if not vague or doubts_the_answer(text):
        return question
    if asks_team_change(last) or _BEYOND.search(last):
        return last
    if general:
        return f"{last} {question}" if len(last) < _LONGEST else question
    if len(names) == 2:
        return f"{text}, {names[0]} or {names[1]}?"
    subject = (f"on turn {before[0]}" if before else f"about {_spoken(last, names[0], game_state)}" if names else
               "the turning point" if _DECIDER.search(last) else ", ".join(_SUBJECTS[topic] for topic in game_topics(last)[:1]))
    if not subject:
        return last if _ELLIPSIS.match(_AND.sub("", text)) or (is_off_topic(text) and not is_off_topic(last)) else question
    return f"{text} {subject}?" if before or names else f"{text}, {subject}?"


def _spoken(last: str, species: str, game_state: GameState) -> str:
    """The name with its owner when the earlier question gave one, so a Pokemon both teams have stays the same one."""
    found = re.search(rf"[\w .-]{{1,40}}?['’]s (?={re.escape(species.split('-')[0])})", last, re.I)
    owner = re.search(r"((?:Player )?[\w-]+['’]s )$", found[0]) if found else None
    if owner is None:
        meant = owner_meant(last[:last.casefold().find(species.split("-")[0].casefold())], species, game_state)
        if meant:
            return f"{'my' if meant == game_state.asker else 'their'} {species}"
    return f"{owner[1] if owner else ''}{species}"


def _only_names(rest: str, mons: Sequence[tuple[str, str]], game_state: GameState) -> bool:
    """Nothing but the Pokemon's name, with or without its owner."""
    left = rest
    for name in side_names(game_state).values():
        left = left.replace(f"{name.casefold()}'s", "")
    for _, species in mons:
        left = left.replace(species.casefold(), "").replace(species.split("-")[0].casefold(), "")
    return not re.sub(r"\b(?:my|their|the|mega)\b|\W", "", left)


def _replace_name(last: str, old: str, new: str, game_state: GameState) -> str:
    owners = "|".join(re.escape(name) for name in side_names(game_state).values())
    pattern = rf"(?:(?:{owners})['’]s |my |their )?(?:{re.escape(old)}|{re.escape(old.split('-')[0])})(?![\w-])"
    return re.sub(pattern, lambda _: new, last, flags=re.I)
