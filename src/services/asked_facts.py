"""The log's facts on what a review question names, printed before the review (ADR-145, ADR-146)."""

from __future__ import annotations

import re
from collections.abc import Callable, Sequence

from src.domain.lookups import GameTopic
from src.domain.models import GameState
from src.domain.review_facts import ReviewCatalog, ReviewFact
from src.services.game_log_answers import FROM_LOG, actions_answer, faint_answer, team_species, turn_answer
from src.services.question_topics import asks_review, asks_whole_game, game_topics
from src.services.side_labels import owner_meant, side_names
from src.services.turning_point import asks_turning_point
from src.services.topic_answers import between_answer, move_answer, moves_in, topic_facts

_TURNS = re.compile(r"\bturns?\s+(\d{1,3})(?:\s*(?:,|&|and|or|to|-)\s*(?:turn\s+)?(\d{1,3}))?", re.I)
_EDGE = re.compile(r"\b(first|last|final) turn\b", re.I)
_LOSS = re.compile(r"\b(?:sav(?:e|ed|ing)|alive|surviv\w+|lived?|faint\w*|die[ds]?|lose|lost|ko\w*|knocked out|killed|give up|gave up|sacrific\w*)\b", re.I)
# What a review fact on this topic says; a topic without an entry has facts in the log, but no rule that judges it.
_FACT_WORDS = {GameTopic.PROTECT: r"\bprotect|\bblock|\bguard\b", GameTopic.SPEED: r"\btailwind|\btrick room|\bspeed control",
               GameTopic.LEADS: r"^lead option", GameTopic.SWITCHES: r"\bswitch", GameTopic.LUCK: r"\bmissed\b"}
_ABOUT = {
    GameTopic.RESULT: "the result", GameTopic.KNOCKOUTS: "the knockouts", GameTopic.LEADS: "the leads",
    GameTopic.BROUGHT: "the Pokemon that were brought", GameTopic.SPEED: "speed control", GameTopic.WEATHER: "the weather",
    GameTopic.TERRAIN: "the terrain", GameTopic.SCREENS: "screens", GameTopic.MEGA: "Mega Evolution",
    GameTopic.PROTECT: "Protect", GameTopic.SWITCHES: "switches", GameTopic.STATUS: "status conditions", GameTopic.SETS: "the sets", GameTopic.LUCK: "luck", GameTopic.TOTALS: "each Pokemon's part"}
_ORDINALS = {"one": 1, "two": 2, "three": 3, "first": 1, "second": 2, "third": 3}
_GAMES = re.compile(r"\b(?:in |on |of |during )?(?:game|g) ?([123]|one|two|three)\b,?", re.I)
_NTH_GAME = re.compile(r"\b(?:in |on |of |during )?the (first|second|third|last|final) game\b,?", re.I)
_UNPLAYED = re.compile(
    r"\bif (?:i|we|they|he|she|it|(?:my |the |their )?[\w-]+) (?:had|hadn['’]t|did ?n['’]t|did not)\b|\bwould\b.*\b(?:have|has) (?:won|lost|happened|survived|lived|gone|been different|changed)\b", re.I)
_NOT_WORKED_OUT = {
    r"\bwin conditions?\b|\bpreserv\w+|\b(?:need\w*|have|had|should(?: have)?) (?:to )?(?:keep|kept|save|saved)\b.*\b(?:alive|for (?:the )?(?:end|late))":
        "The app does not work out a win condition, or which Pokemon had to stay alive for the end. Here is what decided this game.",
    r"\b(?:take|took|taken|taking) (?:a |more |some )?risks?\b|\brisk (?:a|the|that|it|my)\b":
        "The app does not compare a safe play with a risky one, so it cannot say when a risk was worth it. Here is what the log and the engine show.",
    r"\b(?:keep|always|constantly) (?:repeating|making|doing)\b|\bhabits?\b":
        "The app sees one game at a time, so it does not know what happens in the others. Here is what stands out in this one game."}
_GENERAL_REVIEW = "*The app did not recognize a more specific question here, so this is a general review of the game.*"


def unplayed_note(question: str) -> str:
    """What the review that follows does not work out: a different game (ADR-147), a win condition, a risk or a habit (ADR-152)."""
    if note := next((note for pattern, note in _NOT_WORKED_OUT.items() if re.search(pattern, question, re.I)), ""):
        return f"*{note}*"
    return ("*The app cannot replay the game with a different play or different luck, so it does not say who would have won. Here is what the log shows.*"
            if _UNPLAYED.search(question) else "")


def named_turns(question: str, game_state: GameState) -> list[int]:
    """At most two turns of this game that the question names."""
    last = game_state.outcome.turns if game_state.outcome else 0
    turns = [int(number) for found in _TURNS.findall(question) for number in found if number]
    turns += [1 if edge.casefold() == "first" else last for edge in _EDGE.findall(question)]
    return [turn for turn in dict.fromkeys(turns) if 1 <= turn <= last][:2]


def named_pokemon(question: str, game_state: GameState) -> list[tuple[str, str]]:
    """Pokemon of this game that the question names, with both owners when it does not say which one."""
    names, found = side_names(game_state), []

    def meant(player: str, species: str) -> bool:
        base = re.escape(species.split("-")[0])
        return bool(re.search(rf"{re.escape(names[player])}['’]s (?:mega )?{base}", question, re.I)) or any(
            owner_meant(question[:match.start()], species, game_state) == player
            for match in re.finditer(rf"(?<![\w-]){base}", question, re.I))

    for side in game_state.sides:
        for species in side.brought():
            if any(re.search(rf"(?<![\w-]){re.escape(name)}(?![\w-])", question, re.I) for name in (species, species.split("-")[0])):
                found.append((side.player, species))
    owned = [entry for entry in found if meant(*entry)]
    taken = {species for _, species in owned}
    return [entry for entry in found if entry in owned or entry[1] not in taken]


def _bare(text: str) -> str:
    return text.removesuffix(f"\n\n{FROM_LOG}")


def _pokemon_facts(question: str, game_state: GameState) -> list[str]:
    named = named_pokemon(question, game_state)
    if len(named) == 2 and named[0][1] != named[1][1]:
        return [between_answer(named[0], named[1], game_state)]
    if not named or len({species for _, species in named}) > 1:
        return []
    fainted = {(ko.player, team_species(game_state, ko.player, ko.fainted)) for ko in game_state.outcome.kos} if game_state.outcome else set()
    parts: list[str] = []
    for who in named:
        facts = [actions_answer(who, game_state), *([faint_answer(who, game_state)] if who in fainted else [])]
        parts += reversed(facts) if _LOSS.search(question) else facts
    return [_bare(part) for part in parts]


def _already_out(question: str, turn: int, game_state: GameState) -> str:
    """Says that a Pokemon the question names had fainted before that turn, so it had no choice to make there (ADR-152)."""
    outcome, names, told = game_state.outcome, side_names(game_state), ""
    assert outcome is not None
    for player, species in named_pokemon(question, game_state):
        fell = [ko.turn for ko in outcome.kos if ko.player == player and ko.turn < turn and team_species(game_state, player, ko.fainted) == species]
        back = any(event.turn > fell[-1] and event.actor_player == player and team_species(game_state, player, event.actor) == species
                   for event in outcome.events) if fell else False  # Revival Blessing
        if fell and not back:
            told += f"{names[player]}'s {species} had already fainted, on turn {fell[-1]}.\n\n"
    return told


def named_facts(question: str, game_state: GameState, *, skip: Sequence[GameTopic] = (GameTopic.RESULT, GameTopic.LEADS)) -> str:
    """Facts on the turns, else the topics, moves and Pokemon, a question names; "" for the whole game.

    The review's facts cover the whole game, so without this a question about turn 2 could get no word about turn 2.
    ``skip`` holds topics the review prints anyway."""
    outcome = game_state.outcome
    if outcome is None or not outcome.events:
        return ""
    turns = named_turns(question, game_state)
    if turns:
        out = {turn: _already_out(question, turn, game_state) for turn in turns}
        return "\n\n".join(_bare(turn_answer(turn, game_state)).replace("\n\n", f"\n\n{out[turn]}", 1) for turn in turns)
    topics = game_topics(question)
    shown = [topic for topic in topics if topic not in skip]
    parts = [topic_facts(shown, game_state)] if shown else []
    if not topics:
        parts += [move_answer(move, game_state) for move in moves_in(question, game_state)[:2]]
    parts += _pokemon_facts(question, game_state)
    if parts or topics or asks_review(question) or asks_turning_point(question):
        return "\n\n".join(parts)
    return _GENERAL_REVIEW


def narrowed_catalog(question: str, game_state: GameState, catalog: ReviewCatalog) -> ReviewCatalog:
    """Only the facts on the turns, topics, moves or Pokemon the question names; the same catalog for the whole game.

    "Should I have switched on turn 2?" used to list plays of turns 11 and 14: what the model may choose now fits the question."""
    if asks_turning_point(question):
        return catalog
    turns = named_turns(question, game_state)
    if turns:
        return _only(catalog, " and ".join(f"turn {turn}" for turn in turns), lambda fact: fact.turn in turns)
    if asks_whole_game(question):
        return catalog
    topics = [topic for topic in game_topics(question) if topic is not GameTopic.RESULT]
    if topics:
        words = [re.compile(_FACT_WORDS[topic], re.I) for topic in topics if topic in _FACT_WORDS]
        return _only(catalog, " and ".join(_ABOUT[topic] for topic in topics),
                     lambda fact: any(word.search(fact.text) or word.search(fact.reason) for word in words))
    names = list(dict.fromkeys(species for _, species in named_pokemon(question, game_state)))
    names = names if 0 < len(names) <= 2 else []
    names += moves_in(question, game_state)[:2]
    patterns = [re.compile(rf"(?<![\w-]){re.escape(name.split('-')[0])}", re.I) for name in names]
    return _only(catalog, " and ".join(names), lambda fact: all(name.search(f"{fact.text} {fact.reason}") for name in patterns)) if names else catalog


def named_games(question: str, count: int) -> list[int]:
    """The games of a series the question names, such as "game 2" or "the last game"."""
    found = [int(number) if number.isdigit() else _ORDINALS[number.casefold()] for number in _GAMES.findall(question)]
    found += [count if edge.casefold() in ("last", "final") else _ORDINALS[edge.casefold()] for edge in _NTH_GAME.findall(question)]
    return [number for number in dict.fromkeys(found) if 1 <= number <= count]


def series_facts(question: str, states: Sequence[GameState]) -> str:
    """The same facts for a series: from the games the question names, else from every game."""
    games = named_games(question, len(states))
    if not games and (asks_turning_point(question) or asks_whole_game(question)):
        return ""
    asked = _NTH_GAME.sub(" ", _GAMES.sub(" ", question)).strip()
    parts = []
    for number, state in enumerate(states, start=1):
        facts = named_facts(asked, state, skip=() if games else (GameTopic.RESULT,)) if not games or number in games else ""
        if facts and facts != _GENERAL_REVIEW:
            parts.append(re.sub(r"^### ", f"### Game {number}: ", facts, flags=re.M))
    return "\n\n".join(parts)


def narrowed_series(question: str, catalog: ReviewCatalog, games: int) -> ReviewCatalog:
    """Only the facts of the games the question names, when it names some but not all."""
    named = named_games(question, games)
    if not named or len(named) == games:
        return catalog
    return _only(catalog, " and ".join(f"game {number}" for number in named), lambda fact: fact.game in named)


def _only(catalog: ReviewCatalog, about: str, fits: Callable[[ReviewFact], bool]) -> ReviewCatalog:
    return catalog.model_copy(update={"about": about, "facts": tuple(fact for fact in catalog.facts if fits(fact))})
