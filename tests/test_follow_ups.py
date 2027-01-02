"""A follow-up question is about what the conversation was about (ADR-147)."""

from __future__ import annotations

import pytest

from src.domain.lookups import GameTopic, LookupKind
from src.services.asked_facts import named_facts, narrowed_catalog, unplayed_note
from src.domain.models import AnalysisRequest, ChatMessage
from src.services.follow_ups import completed_question
from src.services.ground_truth import in_context
from src.services.lookup_questions import parse_lookup
from src.services.review_facts import reviews_this_game
from src.services.turning_point import asks_turning_point
from tests.test_game_log_answers import _KO
from tests.test_lookups import _ITEMS, _state
from tests.test_question_topics import _catalog


@pytest.mark.parametrize(("earlier", "question", "kind", "names"), [
    (["How did Garchomp do?"], "why did it faint?", LookupKind.FAINT, ["Garchomp"]),
    (["How did Garchomp do?"], "what about Pelipper?", LookupKind.ACTIONS, ["Pelipper"]),
    (["What item did Pelipper have?"], "and its ability?", LookupKind.SHOWN, ["Pelipper"]),
    (["What's a good set for Garchomp?"], "and for Pelipper?", LookupKind.USAGE, ["Pelipper"]),
    (["Garchomp vs Pelipper"], "who is faster?", LookupKind.MATCHUP, ["Garchomp", "Pelipper"]),
    (["How did Garchomp do?", "why did it faint?"], "what item did it have?", LookupKind.SHOWN, ["Garchomp"]),
    (["Why did I lose?", "How did Garchomp do?"], "how did it die", LookupKind.FAINT, ["Garchomp"]),
])
def test_a_pronoun_or_a_new_name_keeps_the_subject(earlier: list[str], question: str, kind: LookupKind, names: list[str]) -> None:
    state = _state(*_KO)
    lookup = parse_lookup(completed_question(question, earlier, state), state, [], _ITEMS)
    assert lookup is not None and lookup.kind is kind and [name for _, name in lookup.pokemon] == names


@pytest.mark.parametrize(("earlier", "question", "turn"), [
    ("What happened on turn 1?", "and turn 2?", 2), ("What happened on turn 1?", "what about the next turn?", 2),
    ("What happened on turn 1?", "then what?", 2), ("Was turn 2 a mistake?", "I don't understand", 0),
    ("What happened on turn 2?", "and the turn before?", 1), ("What did Pelipper do on turn 1?", "and the turn after?", 2),
])
def test_another_turn_can_be_named_from_the_last_one(earlier: str, question: str, turn: int) -> None:
    state = _state(*_KO)
    asked = completed_question(question, [earlier], state)
    if not turn:  # asked again in other words: the same question
        assert asked == earlier
        return
    lookup = parse_lookup(asked, state, [], _ITEMS)
    assert lookup is not None and (lookup.kind, lookup.turn) == (LookupKind.TURN, turn)


@pytest.mark.parametrize(("earlier", "question", "facts", "about"), [
    ("What happened on turn 2?", "Was Protect necessary on that turn?", "### Turn 2", "turn 2"),
    ("What happened on turn 2?", "was that a mistake?", "### Turn 2", "turn 2"),
    ("What happened on turn 2?", "what should I have done instead?", "### Turn 2", "turn 2"),
    ("Who had Tailwind up?", "did it matter?", "### Speed control", "speed control"),
    ("Why did Garchomp faint?", "could I have avoided it?", "### Why Ana's Garchomp fainted", "Garchomp"),
    ("Was turn 2 a mistake?", "why not?", "### Turn 2", "turn 2"), ("Was turn 1 a mistake?", "and turn 2?", "### Turn 2", "turn 2"),
    ("Was turn 2 a mistake?", "what was the better play?", "### Turn 2", "turn 2"),
])
def test_a_judgement_on_the_last_answer_is_about_its_subject(earlier: str, question: str, facts: str, about: str) -> None:
    state = _state(*_KO)
    asked = completed_question(question, [earlier], state)
    assert parse_lookup(asked, state, [], _ITEMS) is None
    assert named_facts(asked, state).startswith(facts) and narrowed_catalog(asked, state, _catalog()).about == about


def test_the_leads_and_a_replacement_can_be_followed_up() -> None:
    state = _state(*_KO)
    assert narrowed_catalog(completed_question("were they good?", ["What were the leads?"], state), state, _catalog()).about == "the leads"
    replaced = parse_lookup(completed_question("with what?", ["Which Pokemon should I replace?"], state), state, [], _ITEMS)
    assert replaced is not None and replaced.kind is LookupKind.TEAM_CHANGE
    back = parse_lookup(completed_question("and the back?", ["What were the leads?"], state), state, [], _ITEMS)
    assert back is not None and back.topics == (GameTopic.BROUGHT,)


@pytest.mark.parametrize("question", [
    "Why did I lose?", "Who won?", "What were the leads?", "How did Pelipper do?", "What happened on turn 1?", "", "hello", "hi there",
    "Was it raining?", "Did I use Protect well?", "What was my biggest mistake?", "How does Trick Room work?",
    "Was my Tailwind worth it?", "Coach me on this game", "Where did it go wrong?", "What should I learn from this loss?", "Was it all down to luck?",
    "How should I play this matchup next time?", "What is the best team in this format?"])
def test_a_complete_question_is_left_as_it_is(question: str) -> None:
    state = _state(*_KO)
    for earlier in ("Why did Garchomp faint?", "What happened on turn 2?", "Garchomp vs Pelipper", "Which Pokemon should I replace?", "Who won?"):
        assert completed_question(question, [earlier], state) == question


def test_without_a_conversation_nothing_changes() -> None:
    assert completed_question("why did it faint?", [], _state(*_KO)) == "why did it faint?"


@pytest.mark.parametrize("question", ["are you sure?", "Is that true?", "how do you know that?"])
def test_doubt_gets_what_is_certain_and_what_is_estimated(question: str) -> None:
    lookup = parse_lookup(question, _state(*_KO), [], _ITEMS)
    assert lookup is not None and lookup.kind is LookupKind.CERTAINTY


def test_a_follow_up_to_a_general_question_stays_general() -> None:
    state = _state(*_KO)
    asked = completed_question("and Tailwind?", ["How does Trick Room work?"], state)
    assert asked == "How does Trick Room work? and Tailwind?" and parse_lookup(asked, state, [], _ITEMS) is None and not reviews_this_game(asked)
    more = parse_lookup(completed_question("tell me more", ["What counters Garchomp?"], state), state, [], _ITEMS)
    assert more is not None and more.kind is LookupKind.COUNTERS


@pytest.mark.parametrize("question", [
    "How do I get started in VGC?", "When do I go for consecutive Protects?", "How does Intimidate work with Defiant?",
    "Does Fake Out work on Ghost types?", "How do I pick the right Pokemon in team preview?",
    "What is the difference between open and closed team sheets?", "Why are stat boosting moves so rare in doubles?",
    "How many Pokemon do you bring to a VGC match?", "Can you use the same item twice on a team?"])
def test_a_question_about_the_rules_is_not_about_this_game(question: str) -> None:
    assert not reviews_this_game(question) and parse_lookup(question, _state(*_KO), [], _ITEMS) is None


@pytest.mark.parametrize("question", ["How do I improve?", "How do I avoid this next time?", "How could I have won?", "When did I lose the game?", "why?", "What are the key moments?", "Which Pokemon weren't brought?", "What can both players do better?", "Give me feedback"])
def test_a_question_about_improving_is_about_this_game(question: str) -> None:
    assert reviews_this_game(question)


def test_a_series_keeps_its_own_question() -> None:
    history = [ChatMessage(role="user", content="What happened on turn 1?"), ChatMessage(role="assistant", content="Turn 2, Pelipper")]
    request = AnalysisRequest(session_id="s", question="and turn 2?")
    asked = in_context(request, history, _state(*_KO))
    assert (asked.question, request.question) == ("What happened on turn 2?", "and turn 2?")
    series = request.model_copy(update={"series_context": {}})
    assert in_context(series, history, _state(*_KO)) is series


def test_when_it_went_wrong_asks_for_the_turning_point() -> None:
    assert asks_turning_point("When did the game start going badly for me?") and asks_turning_point("Where did it go wrong?")
    assert not asks_turning_point("What was wrong with my lead?")


@pytest.mark.parametrize(("question", "noted"), [
    ("Would I have won without that crit?", True), ("If I had protected on turn 1, would I have won?", True), ("How could I have won?", False), ("Why did I lose?", False)])
def test_a_different_play_is_not_replayed_and_the_answer_says_so(question: str, noted: bool) -> None:
    assert bool(unplayed_note(question)) is noted


def test_a_part_of_the_set_and_a_plain_why_keep_the_subject() -> None:
    state = _state(*_KO)
    assert completed_question("what moves?", ["What does Garchomp usually run?"], state) == "What moves does Garchomp usually run?"
    assert completed_question("what moves?", ["How did Garchomp do?"], state) == "What moves did Garchomp have?"
    assert completed_question("why?", ["Why did I lose?"], state) == "Why did I lose?"
    assert completed_question("why that turn?", ["What was the turning point?"], state) == "why that turn, the turning point?"
    assert completed_question("why that turn?", ["When did the HP advantage shift?"], state) == "why that turn, the turning point?"


@pytest.mark.parametrize("aside", ["are you sure?", "thanks", "hello", "ok thanks!"])
def test_small_talk_does_not_become_the_subject(aside: str) -> None:
    state = _state(*_KO)
    assert completed_question("was that a mistake?", ["What happened on turn 2?", aside], state) == "was that a mistake on turn 2?"
    for question in ("Would I have won without that crit?", "Why did I lose?", "How does Trick Room work?"):
        assert completed_question(question, ["How did Pelipper do?", aside], state) == question
        assert completed_question(question, [aside], state) == question
