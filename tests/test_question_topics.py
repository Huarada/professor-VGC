"""A question gets the part of the game it asks about, not always the same review (ADR-146)."""

from __future__ import annotations

from itertools import combinations
from pathlib import Path
from typing import Any

import pytest

from scripts.battle_log import read_battle
from scripts.testbench_corpus import load_cases
from scripts.topic_audit import audit_topic
from src.adapters.parsers.showdown_parser import ShowdownReplayParser
from src.domain.lookups import GameTopic, LookupKind
from src.domain.models import AnalysisRequest, ExplanationMode, SelectionPlan
from src.domain.review_facts import ReviewCatalog, ReviewFact
from src.services.asked_facts import named_facts, narrowed_catalog, narrowed_series, series_facts, unplayed_note
from src.services.lookup_questions import parse_lookup
from src.services.question_topics import HELP, game_topics
from src.services.review_facts import reviews_this_game
from src.services.topic_answers import between_answer, move_answer, moves_in, topics_answer
from tests.conftest import FakeDex, build_evidence
from tests.test_game_log_answers import _KO
from tests.test_lookups import _ITEMS, _answer, _log, _state

_T = GameTopic


@pytest.mark.parametrize(("question", "topics"), [
    ("Who won?", (_T.RESULT,)), ("how many turns did the game last", (_T.RESULT,)),
    ("Who got the first KO?", (_T.KNOCKOUTS,)), ("What were the leads?", (_T.LEADS,)),
    ("Which Pokemon stayed on the bench?", (_T.BROUGHT,)), ("What Pokemon did my opponent bring?", (_T.BROUGHT,)),
    ("Who had Tailwind up and when?", (_T.SPEED,)), ("How long did the sun last?", (_T.WEATHER,)),
    ("Was there any terrain?", (_T.TERRAIN,)), ("When did Reflect end?", (_T.SCREENS,)), ("Who mega evolved?", (_T.MEGA,)),
    ("How many times did I use Protect?", (_T.PROTECT,)), ("How many switches did I make?", (_T.SWITCHES,)),
    ("Was anyone paralyzed?", (_T.STATUS,)), ("What items did the opponent have?", (_T.SETS,)), ("Tell me the moves of all pokemon", (_T.SETS,)),
    ("How much of this was RNG?", (_T.LUCK,)), ("Who was the MVP?", (_T.TOTALS,)),
    ("Which player won the match?", (_T.RESULT,)), ("How did the game end?", (_T.RESULT,)), ("Who lost a Pokemon first?", (_T.KNOCKOUTS,)),
    ("When did each Pokemon faint?", (_T.KNOCKOUTS,)), ("Which Pokemon started the battle?", (_T.LEADS,)),
    ("Who was left on the bench?", (_T.BROUGHT,)), ("Rank my Pokemon by damage", (_T.TOTALS,)),
    ("What were the leads and who mega evolved?", (_T.LEADS, _T.MEGA)),
])
def test_a_plain_question_gets_only_its_topic(question: str, topics: tuple[GameTopic, ...]) -> None:
    lookup = parse_lookup(question, _state(*_KO), [], _ITEMS)
    assert lookup is not None and (lookup.kind, lookup.topics) == (LookupKind.TOPICS, topics)


@pytest.mark.parametrize(("question", "kind", "names"), [
    ("How come Garchomp died?", LookupKind.FAINT, ["Garchomp"]), ("What KOed Garchomp?", LookupKind.FAINT, ["Garchomp"]),
    ("Tell me about Garchomp's performance", LookupKind.ACTIONS, ["Garchomp"]), ("Was Garchomp useful?", LookupKind.ACTIONS, ["Garchomp"]),
    ("Do we know Pelipper's item?", LookupKind.SHOWN, ["Pelipper"]), ("What's a good set for Pelipper?", LookupKind.USAGE, ["Pelipper"]),
    ("What is Pelipper weak against?", LookupKind.COUNTERS, ["Pelipper"]), ("My team struggles with Pelipper", LookupKind.COUNTERS, ["Pelipper"]),
    ("How much HP did Garchomp finish with?", LookupKind.ACTIONS, ["Garchomp"]), ("What moves did Garchomp use?", LookupKind.ACTIONS, ["Garchomp"]),
    ("How to deal with Pelipper", LookupKind.COUNTERS, ["Pelipper"]), ("I keep losing to Pelipper, what beats it?", LookupKind.COUNTERS, ["Pelipper"]),
    ("How much HP did Garchomp have left?", LookupKind.ACTIONS, ["Garchomp"]), ("Did Pelipper heal?", LookupKind.ACTIONS, ["Pelipper"]),
    ("How much damage did Garchomp do to Pelipper?", LookupKind.BETWEEN, ["Garchomp", "Pelipper"]),
    ("Was Garchomp faster than Pelipper?", LookupKind.BETWEEN, ["Garchomp", "Pelipper"]),
    ("Who would win, Garchomp or Pelipper?", LookupKind.MATCHUP, ["Garchomp", "Pelipper"]),
])
def test_other_words_for_a_question_about_named_pokemon(question: str, kind: LookupKind, names: list[str]) -> None:
    lookup = parse_lookup(question, _state(*_KO), [], _ITEMS)
    assert lookup is not None and lookup.kind is kind and [name for _, name in lookup.pokemon] == names


@pytest.mark.parametrize("question", ["hello", "thanks!", "What is 2+2?", "asdfgh", "good morning", "who are you", "Write me a poem"])
def test_a_question_about_nothing_here_gets_help_and_no_model(question: str) -> None:
    lookup = parse_lookup(question, _state(*_KO), [], _ITEMS)
    assert lookup is not None and lookup.kind is LookupKind.HELP and _answer(lookup, _state(*_KO)) == HELP


@pytest.mark.parametrize("question", ["", "Why did I lose?", "Any tips?", "Ana?", "Was Foul Play risky?", "Did Ana do ok?", "Did I use Protect well?"])
def test_a_question_that_needs_the_review_gets_no_help_text(question: str) -> None:
    lookup = parse_lookup(question, _state(*_KO), [], _ITEMS)
    assert lookup is None or lookup.kind is not LookupKind.HELP


def _catalog() -> ReviewCatalog:
    texts = ((1, "Bob's Pelipper used Hurricane: Ana's Garchomp lost 72% HP."), (2, "Bob's Sableye used Foul Play: Ana's Garchomp was knocked out."),
             (2, "Bob's Pelipper blocked Ana's Sableye's Foul Play."), (1, "Bob's Pelipper set up Tailwind for turns 1-4."))
    return ReviewCatalog(result="Bob won.", advised=("Ana",), facts=tuple(
        ReviewFact(id=f"P{n}", section="key_plays", player="p2", turn=turn, text=text, reason="R.") for n, (turn, text) in enumerate(texts)))


@pytest.mark.parametrize(("question", "ids", "about"), [
    ("Was my turn 1 play correct?", ["P0", "P3"], "turn 1"), ("What was my worst mistake on turn 2?", ["P1", "P2"], "turn 2"),
    ("Was Pelipper a good pick here?", ["P0", "P2", "P3"], "Pelipper"), ("Did I use Protect well?", ["P2"], "Protect"),
    ("was my tailwind worth it", ["P3"], "speed control"), ("Should I have mega evolved earlier?", [], "Mega Evolution"),
    ("Was Hurricane a bad choice?", ["P0"], "Hurricane"),
    ("Why did I lose?", ["P0", "P1", "P2", "P3"], ""), ("Coach me on my leads and my use of Protect", ["P0", "P1", "P2", "P3"], ""),
    ("What happened on turn 2 and why did I lose?", ["P0", "P1", "P2", "P3"], ""),
])
def test_the_model_may_only_choose_facts_on_what_was_asked(question: str, ids: list[str], about: str) -> None:
    catalog = narrowed_catalog(question, _state(*_KO), _catalog())
    assert ([fact.id for fact in catalog.facts], catalog.about) == (ids, about)


def test_a_judgement_without_a_checked_fact_says_so_and_calls_no_model(sample_chaos_path: Path) -> None:
    state, assembler = _state(*_KO), build_evidence(sample_chaos_path, dex=FakeDex())
    evidence = assembler.assemble(request=AnalysisRequest(session_id="s", replay_raw_text="x", question="Should I have mega evolved?"),
                                  game_state=state, selection=SelectionPlan(), history=[])
    assert evidence.mode is ExplanationMode.BO1_REVIEW

    def never(_correction: str) -> str:
        raise AssertionError("no fact to choose from")

    answer, _ = assembler.explain_within_regulation(never, evidence, state)
    assert answer.startswith("### Mega Evolution") and "it gives no verdict" in answer and "Key plays" not in answer


def test_an_unrecognized_question_about_the_game_says_it_got_a_general_review() -> None:
    assert "general review" in named_facts("Which target did they double up on", _state(*_KO))
    assert named_facts("Why did I lose?", _state(*_KO)) == "" == named_facts("", _state(*_KO))


@pytest.mark.parametrize("case", [c for c in load_cases() if c["group"] != "series" and "refused" not in c["situations"]],
                         ids=lambda case: case["id"])
def test_every_topic_matches_the_raw_log(case: dict[str, Any]) -> None:
    (game,) = case["games"]
    state, battle = ShowdownReplayParser().parse(game), read_battle(game["log"])
    answers = [topics_answer((topic,), state) for topic in GameTopic if topic not in (_T.LUCK, _T.TOTALS)]
    answers += [move_answer(move, state) for move in {action.move for action in battle.actions}]
    brought = [(side.player, species) for side in state.sides for species in side.brought()]
    answers += [between_answer(first, second, state) for first, second in combinations(brought, 2) if first[0] != second[0]]
    for answer in answers:
        audit = audit_topic(game["log"], answer)
        assert audit.problems == [] and audit.unread == [], answer


_BATTLE = ("|move|p2a: Pelipper|Tailwind|p2a: Pelipper", "|-sidestart|p2: Bob|move: Tailwind", "|-weather|RainDance|[from] ability: Drizzle|[of] p2a: Pelipper",
           "|move|p1b: Sableye|Protect|p1b: Sableye", "|-singleturn|p1b: Sableye|Protect", "|move|p2b: Sableye|Foul Play|p1b: Sableye",
           "|-activate|p1b: Sableye|move: Protect", "|move|p1a: Garchomp|Earthquake|p2a: Pelipper", "|-immune|p2a: Pelipper", "|turn|2",
           "|switch|p1b: Rotom|Rotom-Wash, L50|100/100", "|move|p2a: Pelipper|Hurricane|p1a: Garchomp",
           "|-damage|p1a: Garchomp|0 fnt", "|faint|p1a: Garchomp", "|-status|p2b: Sableye|brn")


@pytest.mark.parametrize(("topic", "old", "new"), [
    (_T.LEADS, "Garchomp", "Pelipper"), (_T.BROUGHT, "Pelipper (lead)", "Pelipper"), (_T.KNOCKOUTS, "Hurricane", "Surf"),
    (_T.KNOCKOUTS, "Turn 2", "Turn 1"), (_T.KNOCKOUTS, "Ana 1", "Ana 2"), (_T.RESULT, "Bob won", "Ana won"), (_T.RESULT, "Pelipper (100%", "Pelipper (50%"),
    (_T.SPEED, "Tailwind for Bob", "Tailwind for Ana"), (_T.SPEED, "Trick Room was never up", "Trick Room was up"), (_T.WEATHER, "Rain", "Sun"),
    (_T.MEGA, "Ana did not Mega Evolve a Pokemon", "Ana did"), (_T.PROTECT, "Foul Play", "Surf"), (_T.PROTECT, "1 time", "2 times"),
    (_T.STATUS, "burned", "frozen"), (_T.SETS, "Hurricane", "Surf"), (_T.SETS, "| Pelipper | not shown", "| Pelipper | Leftovers"),
    (_T.SWITCHES, "1 switch chosen", "2 switches chosen"), (_T.SWITCHES, "Turn 2", "Turn 1"),
])
def test_the_topic_audit_can_fail(topic: GameTopic, old: str, new: str) -> None:
    state = _state(*_BATTLE)
    right = topics_answer((topic,), state)
    assert old in right and audit_topic(_log(*_BATTLE), right).problems == []
    assert audit_topic(_log(*_BATTLE), right.replace(old, new)).problems


def test_the_move_and_pair_audit_can_fail() -> None:
    state, log = _state(*_BATTLE), _log(*_BATTLE)
    for right in (move_answer("Hurricane", state), between_answer(("p1", "Garchomp"), ("p2", "Pelipper"), state)):
        assert audit_topic(log, right).problems == [] and "Hurricane" in right
        assert audit_topic(log, right.replace("Turn 2", "Turn 1")).problems
    pair = between_answer(("p1", "Garchomp"), ("p2", "Pelipper"), state)
    assert audit_topic(log, pair.replace("Pelipper: turn 1", "Pelipper: never")).problems
    assert audit_topic(log, "Nothing to read").unread


# -- a series ---------------------------------------------------------------------------------------------


def test_a_series_question_gets_the_facts_of_the_game_it_names() -> None:
    first, second = _state(*_BATTLE), _state(*_KO)
    facts = series_facts("What happened in game 2 turn 1?", [first, second])
    assert facts.startswith("### Game 2: Turn 1") and "Game 1" not in facts and "Tailwind" not in facts
    both = series_facts("What were the leads?", [first, second])
    assert "### Game 1: Leads" in both and "### Game 2: Leads" in both
    assert "### Game 1: Result" in series_facts("Who won the first game?", [first, second])
    assert series_facts("Why did I lose the series?", [first, second]) == "" == series_facts("", [first, second])


def test_a_series_review_keeps_the_facts_of_the_named_game() -> None:
    facts = tuple(fact.model_copy(update={"game": 1 + number % 2}) for number, fact in enumerate(_catalog().facts))
    catalog = _catalog().model_copy(update={"facts": facts, "series": True})
    assert [fact.game for fact in narrowed_series("Why did I lose game 2?", catalog, 3).facts] == [2, 2]
    assert narrowed_series("Why did I lose?", catalog, 3) == catalog == narrowed_series("Compare game 1, game 2 and game 3", catalog, 3)


def test_an_ordinary_word_is_not_the_move_of_that_name() -> None:
    state = _state("|move|p1a: Garchomp|Struggle|p2a: Pelipper", "|-damage|p2a: Pelipper|90/100", "|move|p1b: Sableye|Rest|p1b: Sableye")
    assert moves_in("What does my team struggle against?", state) == moves_in("How was the rest of the game?", state) == ()
    assert moves_in("Did Struggle do much?", state) == ("Struggle",) and moves_in("When was Rest used?", state) == ("Rest",)


@pytest.mark.parametrize("question", ["Which Protects made a difference?", "Which Protect mattered most?"])
def test_a_question_on_what_mattered_is_about_this_game(question: str) -> None:
    assert reviews_this_game(question)


@pytest.mark.parametrize("question", ["Should I attack, switch or Protect if they can double into my partner?", "Should I stall if they set Trick Room?"])
def test_a_plan_for_what_the_opponent_may_do_is_not_about_this_game(question: str) -> None:
    assert not reviews_this_game(question)
    assert reviews_this_game("Should I have switched if they could double into my partner?") and reviews_this_game("Should I Protect on turn 2 if they attack?")


def test_who_controlled_the_speed_is_about_speed_control() -> None:
    assert game_topics("who controlled the speed in this game?") == (GameTopic.SPEED,)
    assert game_topics("Who had speed control?") == (GameTopic.SPEED,)


@pytest.mark.parametrize(("question", "says"), [
    ("What was my win condition?", "win condition"), ("Which Pokemon did I need to keep alive?", "win condition"),
    ("Who should I have preserved for the endgame, and what did I need to remove first?", "win condition"),
    ("Was there a point where I should have taken a risk?", "risk"), ("I'm behind. When should I risk a read to come back?", "risk"),
    ("What mistake do I keep repeating?", "one game"), ("Why did I lose?", ""), ("Was that a risky play on turn 2?", ""), ("Did my Garchomp stay alive?", "")])
def test_what_the_app_does_not_work_out_is_said_first(question: str, says: str) -> None:
    note = unplayed_note(question)
    assert (says in note and "does not" in note) if says else note == ""


def test_a_habit_question_gets_the_review_of_this_game() -> None:
    assert reviews_this_game("What mistake do I keep repeating, and how do I practice to fix it?")
