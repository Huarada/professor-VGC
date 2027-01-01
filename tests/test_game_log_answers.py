"""Questions about one turn, faint, set or lucky event are answered from the log by code (ADR-145)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from scripts.battle_log import read_battle
from scripts.lookup_audit import audit_counters, audit_game_log
from scripts.testbench_corpus import load_cases
from src.adapters.parsers.showdown_parser import ShowdownReplayParser
from src.domain.lookups import Lookup, LookupKind
from src.domain.models import AnalysisRequest, CounterStat, ExplanationMode, MetaContext, PokemonMetaSummary, SelectionPlan
from src.services.battle_context import told_events
from src.services.asked_facts import named_facts
from src.services.explanation import explanation_mode
from src.services.game_log_answers import actions_answer, faint_answer, luck_answer, totals_answer, turn_answer
from src.services.lookup_answers import LookupAnswers
from src.services.lookup_questions import parse_lookup
from src.services.review_facts import reviews_this_game
from src.services.team_change import TeamChangeAnswer
from tests.conftest import FakeDex, build_evidence
from tests.test_lookups import _ITEMS, _answer, _Engine, _log, _state

_KO = ("|move|p2a: Pelipper|Hurricane|p1a: Garchomp", "|-crit|p1a: Garchomp", "|-damage|p1a: Garchomp|28/100",
       "|move|p1b: Sableye|Foul Play|p2a: Pelipper|[miss]", "|-miss|p1b: Sableye|p2a: Pelipper",
       "|turn|2", "|move|p2b: Sableye|Foul Play|p1a: Garchomp", "|-damage|p1a: Garchomp|0 fnt", "|faint|p1a: Garchomp")
_GARCHOMP, _PELIPPER = (("", "Garchomp"),), (("", "Pelipper"),)


@pytest.mark.parametrize(("question", "kind", "pokemon", "turn"), [
    ("What happened on turn 1?", LookupKind.TURN, (), 1),
    ("can you explain turn 2 in more detail", LookupKind.TURN, (), 2),
    ("Turn 2?", LookupKind.TURN, (), 2),
    ("what happened in the last turn", LookupKind.TURN, (), 2),
    ("Tell me what happened on turn 9", LookupKind.TURN, (), 9),
    ("Why did Garchomp faint?", LookupKind.FAINT, _GARCHOMP, 0),
    ("How did my garchomp die?", LookupKind.FAINT, _GARCHOMP, 0),
    ("What killed Ana's Garchomp?", LookupKind.FAINT, (("p1", "Garchomp"),), 0),
    ("When did Garchomp get KOed?", LookupKind.FAINT, _GARCHOMP, 0),
    ("What did Garchomp do this game?", LookupKind.ACTIONS, _GARCHOMP, 0),
    ("How did my Garchomp do?", LookupKind.ACTIONS, _GARCHOMP, 0),
    ("what happened turn 2", LookupKind.TURN, (), 2),
    ("What did they do on turn 2?", LookupKind.TURN, (), 2),
    ("why did my Garchomp die so fast?", LookupKind.FAINT, _GARCHOMP, 0),
    ("Why was Garchomp KOed?", LookupKind.FAINT, _GARCHOMP, 0),
    ("why did Garchomp faint on turn 2", LookupKind.FAINT, _GARCHOMP, 0),
    ("How many KOs did Garchomp get?", LookupKind.ACTIONS, _GARCHOMP, 0),
    ("How much damage did Garchomp do?", LookupKind.ACTIONS, _GARCHOMP, 0),
    ("Which Pokemon did the most damage?", LookupKind.ACTIONS, (), 0),
    ("what was Pelipper holding", LookupKind.SHOWN, _PELIPPER, 0),
    ("What item is Pelipper?", LookupKind.SHOWN, _PELIPPER, 0),
    ("what was the item on Pelipper", LookupKind.SHOWN, _PELIPPER, 0),
    ("does Pelipper have a scarf", LookupKind.SHOWN, _PELIPPER, 0),
    ("Is Pelipper scarfed?", LookupKind.SHOWN, _PELIPPER, 0),
    ("How many crits were there?", LookupKind.LUCK, (), 0),
    ("What Pokemon beats Pelipper?", LookupKind.COUNTERS, _PELIPPER, 0),
    ("Garchomp or Pelipper, who is faster?", LookupKind.MATCHUP, (*_GARCHOMP, *_PELIPPER), 0),
    ("does Garchomp kill Pelipper?", LookupKind.MATCHUP, (*_GARCHOMP, *_PELIPPER), 0),
    ("whats the best item for Garchomp", LookupKind.USAGE, _GARCHOMP, 0),
    ("best moves Garchomp", LookupKind.USAGE, _GARCHOMP, 0),
    ("How should I EV Garchomp?", LookupKind.USAGE, _GARCHOMP, 0),
    ("What item did Pelipper have?", LookupKind.SHOWN, _PELIPPER, 0),
    ("What item was Pelipper holding?", LookupKind.SHOWN, _PELIPPER, 0),
    ("What moves did Pelipper reveal?", LookupKind.SHOWN, _PELIPPER, 0),
    ("What is Pelipper's spread?", LookupKind.SHOWN, _PELIPPER, 0),
    ("What was Bob's Pelipper's item", LookupKind.SHOWN, (("p2", "Pelipper"),), 0),
    ("Is Pelipper Choice Scarf?", LookupKind.SHOWN, _PELIPPER, 0),
    ("Did I get unlucky?", LookupKind.LUCK, (), 0),
    ("Was there a crit that mattered?", LookupKind.LUCK, (), 0),
    ("How much did hax affect this game?", LookupKind.LUCK, (), 0),
    ("What counters Pelipper?", LookupKind.COUNTERS, _PELIPPER, 0),
    ("best counter to Pelipper", LookupKind.COUNTERS, _PELIPPER, 0),
    ("How do I deal with Pelipper?", LookupKind.COUNTERS, _PELIPPER, 0),
    ("Garchomp vs Pelipper", LookupKind.MATCHUP, (*_GARCHOMP, *_PELIPPER), 0),
    ("Who is faster, Garchomp or Pelipper?", LookupKind.MATCHUP, (*_GARCHOMP, *_PELIPPER), 0),
    ("Can Garchomp OHKO Pelipper?", LookupKind.MATCHUP, (*_GARCHOMP, *_PELIPPER), 0),
    ("Can Garchomp survive a hit from Pelipper?", LookupKind.MATCHUP, (*_GARCHOMP, *_PELIPPER), 0),
    ("best item for Garchomp", LookupKind.USAGE, _GARCHOMP, 0),
    ("What EVs should Garchomp run?", LookupKind.USAGE, _GARCHOMP, 0),
    ("What nature should I use on Garchomp?", LookupKind.USAGE, _GARCHOMP, 0),
    ("What moves should Garchomp have?", LookupKind.USAGE, _GARCHOMP, 0),
])
def test_common_wordings_reach_the_answer_code_can_write(question: str, kind: LookupKind, pokemon: Any, turn: int) -> None:
    state = _state(*_KO)
    lookup = parse_lookup(question, state, [], _ITEMS)
    assert lookup is not None and (lookup.kind, lookup.pokemon, lookup.turn) == (kind, pokemon, turn)
    request = AnalysisRequest(session_id="s", replay_raw_text="x", question=question)
    assert explanation_mode(request, state, lookup) is ExplanationMode.BO1_LOOKUP


@pytest.mark.parametrize("question", [
    "What should I have done on turn 2?", "Was turn 2 a mistake?", "Could Garchomp have survived?",
    "Why did Garchomp faint and what should I have done?", "What item should Garchomp have held?",
    "Why did I lose?", "What happened on turn 2 and why did I lose?",
])
def test_a_question_that_asks_for_judgement_still_gets_the_review(question: str) -> None:
    state = _state(*_KO)
    assert parse_lookup(question, state, [], _ITEMS) is None and reviews_this_game(question)


@pytest.mark.parametrize("question", [
    "How does Tailwind work?", "What is Intimidate?", "Rate my team", "Fix my team", "What is my team weak to?",
    "What are the best Pokemon in this format?", "How common is Pelipper?"])
def test_general_questions_do_not_get_a_review_of_the_game(question: str) -> None:
    assert not reviews_this_game(question)


@pytest.mark.parametrize("question", ["What is wrong with my play?", "What is the best play here?", "What was my mistake?"])
def test_a_what_is_question_about_the_play_is_still_a_review(question: str) -> None:
    assert reviews_this_game(question)


def test_a_short_name_or_a_mega_means_the_pokemon_in_the_game() -> None:
    log = _log("|-mega|p1a: Garchomp|Garchomp|Garchompite", "|detailschange|p1a: Garchomp|Garchomp-Mega, L50").replace(
        "p2a: Pelipper|Pelipper", "p2a: Ninetales|Ninetales-Alola")
    state = ShowdownReplayParser().parse({"formatid": "gen9championsvgc2026regmb", "log": log})
    for question, species in (("Why did Ninetales faint?", "Ninetales-Alola"), ("Why did Mega Garchomp faint?", "Garchomp"),
                              ("Why did Garchomp-Mega faint?", "Garchomp")):
        lookup = parse_lookup(question, state, ["Ninetales", "Garchomp-Mega"], _ITEMS)
        assert lookup is not None and lookup.pokemon == (("", species),)


def test_replacing_a_named_pokemon_is_about_its_own_player() -> None:
    lookup = parse_lookup("What should I replace Pelipper with?", _state(), [], _ITEMS)  # Bob won, and Pelipper is Bob's
    assert lookup is not None and lookup.pokemon == (("p2", "Pelipper"),)


def test_a_turn_is_told_in_order_with_the_hp_after_it() -> None:
    answer = turn_answer(1, _state(*_KO))
    assert answer.index("Bob's Pelipper used Hurricane") < answer.index("Ana's Sableye used Foul Play")
    assert "Ana's Garchomp 28%" in answer and "Foul Play" in answer and "turn 2" not in answer
    assert "The game lasted 2 turns, so it has no turn 9." in turn_answer(9, _state(*_KO))


def test_a_faint_names_the_hit_that_caused_it_and_the_hits_before() -> None:
    answer = faint_answer(("p1", "Garchomp"), _state(*_KO))
    assert "fainted on turn 2: Bob's Sableye used Foul Play, which took it from 28% HP to 0%" in answer
    assert "Turn 1: Bob's Pelipper's Hurricane took it from 100% to 28% HP (critical hit)" in answer
    assert "did not faint in this game" in faint_answer(("p2", "Pelipper"), _state(*_KO))
    burned = _state("|-damage|p1a: Garchomp|0 fnt|[from] brn", "|faint|p1a: Garchomp")
    assert "not from the direct damage of a move" in faint_answer(("p1", "Garchomp"), burned)


def test_what_a_pokemon_showed_never_guesses_what_the_log_hides() -> None:
    meta = MetaContext(pokemon_stats={"Pelipper": PokemonMetaSummary(top_items={"focussash": 0.5}, source="fmt@0",
                                                                     top_spreads=["Bold (32 HP)"])})
    answer = _answer(Lookup(kind=LookupKind.SHOWN, pokemon=(("", "Pelipper"),)), _state(*_KO), meta=meta)
    assert "- Item: not shown" in answer and "- Moves: Hurricane" in answer and "- Nature and stat points: not shown" in answer
    assert "Focus Sash 50.0%" in answer and "not what this player had" in answer


def test_luck_lists_crits_and_misses_and_does_not_judge_the_result() -> None:
    answer = luck_answer(_state(*_KO))
    assert "Turn 1: Bob's Pelipper's Hurricane was a critical hit on Ana's Garchomp" in answer
    assert "Turn 1: Ana's Sableye's Foul Play missed Bob's Pelipper" in answer
    assert "does not say who would have won" in answer
    assert "no critical hit" in luck_answer(_state())


def test_counters_are_ranked_and_never_called_sure() -> None:
    answers = TeamChangeAnswer(LookupAnswers(_Engine(), FakeDex(), 0), lambda _format: 0)
    options = [CounterStat(species="Rotom-Wash", encounters=80, win_share=0.7, deviation=0.02)]
    answer = answers.counters(("p2", "Pelipper"), _state(), MetaContext(), options, "fmt@0")
    assert "**Rotom-Wash**: beat Pelipper in 70.0% of about 80 weighted encounters" in answer and "not a guarantee" in answer
    assert "no Checks and Counters entry" in answers.counters(("p2", "Pelipper"), _state(), MetaContext(), [], "")


@pytest.mark.parametrize(("question", "shown", "hidden"), [
    ("Was turn 2 a mistake?", ["### Turn 2"], ["### Turn 1"]),
    ("Compare turn 1 and turn 2", ["### Turn 1", "### Turn 2"], []),
    ("Was turns 1 and 2 bad for me?", ["### Turn 1", "### Turn 2"], []),
    ("Which move took out Garchomp?", ["### What Ana's Garchomp did", "### Why Ana's Garchomp fainted"], ["Pelipper did"]),
    ("Was Pelipper useful?", ["### What Bob's Pelipper did"], ["Garchomp did", "fainted\n"]),
    ("Should Garchomp have hit Pelipper?", ["### Ana's Garchomp and Bob's Pelipper in this game", "Hurricane"], ["### What"]),
    ("Was Sableye good?", ["### What Ana's Sableye did", "### What Bob's Sableye did"], ["Garchomp did"]),
])
def test_a_review_starts_with_the_log_of_the_turn_or_pokemon_it_was_asked_about(question: str, shown: list[str], hidden: list[str]) -> None:
    facts = named_facts(question, _state(*_KO))
    assert all(text in facts for text in shown) and not any(text in facts for text in hidden)


def test_a_question_about_a_turn_says_the_pokemon_had_already_fainted() -> None:
    """13 of 84 "should it have protected on turn N" questions named a Pokemon that was already out (ADR-152)."""
    log = (*_KO, "|turn|3", "|move|p2a: Pelipper|Hurricane|p1b: Sableye", "|-damage|p1b: Sableye|50/100")
    told = "Ana's Garchomp had already fainted, on turn 2."
    facts = named_facts("Should Garchomp have protected on turn 3?", _state(*log))
    assert facts.startswith(f"### Turn 3\n\n{told}\n\n")
    assert told not in named_facts("Should Garchomp have protected on turn 2?", _state(*log))
    assert "already fainted" not in named_facts("Should Garchomp have protected on turn 3?", _state(*log, "|switch|p1a: Garchomp|Garchomp, L50|50/100"))
    battle = read_battle("\n".join(_log(*log).splitlines()))
    assert audit_game_log(battle, facts).problems == []
    for wrong in (facts.replace("on turn 2.", "on turn 1."), facts.replace("Ana's Garchomp had", "Bob's Pelipper had")):
        assert audit_game_log(battle, wrong).problems


@pytest.mark.parametrize("question", ["Why did I lose?", "Was turn 40 a mistake?"])
def test_a_review_that_names_nothing_single_starts_as_before(question: str) -> None:
    assert named_facts(question, _state(*_KO)) == ""


def test_the_review_a_user_reads_starts_with_those_facts(sample_chaos_path: Path) -> None:
    state = _state(*_KO)
    assembler = build_evidence(sample_chaos_path, dex=FakeDex())
    evidence = assembler.assemble(request=AnalysisRequest(session_id="s", replay_raw_text="x", question="Was turn 2 a mistake?"),
                                  game_state=state, selection=SelectionPlan(), history=[])
    answer, _ = assembler.explain_within_regulation(lambda _correction: "{}", evidence, state)
    assert answer.startswith("### Turn 2") and answer.index("### Result") > answer.index("Foul Play")


# -- against the independent log reader -------------------------------------------------------------------


@pytest.mark.parametrize("case", [c for c in load_cases() if c["group"] != "series" and "refused" not in c["situations"]],
                         ids=lambda case: case["id"])
def test_every_turn_faint_and_lucky_event_matches_the_raw_log(case: dict[str, Any]) -> None:
    (game,) = case["games"]
    battle, state = read_battle(game["log"]), ShowdownReplayParser().parse(game)
    answers = [turn_answer(turn, state) for turn in range(1, battle.turns + 1)]
    answers += [answer((mon.player, mon.name), state) for mon in battle.mons for answer in (faint_answer, actions_answer)]
    answers += [_answer(Lookup(kind=LookupKind.SHOWN, pokemon=((mon.player, mon.name),)), state) for mon in battle.mons]
    for answer in [*answers, luck_answer(state), totals_answer(state)]:
        audit = audit_game_log(battle, answer)
        assert audit.problems == [] and audit.unread == [], answer


def test_the_game_log_audit_can_fail() -> None:
    battle, state = read_battle(_log(*_KO)), _state(*_KO)
    turn, faint, luck = turn_answer(1, state), faint_answer(("p1", "Garchomp"), state), luck_answer(state)
    did = actions_answer(("p2", "Pelipper"), state)
    shown = _answer(Lookup(kind=LookupKind.SHOWN, pokemon=(("p2", "Pelipper"),)), state)
    totals = totals_answer(state)
    for right in (turn, faint, luck, did, shown, totals):
        assert audit_game_log(battle, right).problems == []
    for right, old, new in ((turn, "Garchomp 28%", "Garchomp 82%"), (turn, "Hurricane", "Surf"), (turn, "Ana: 0", "Ana: 1"), (turn, "Turn 1", "Turn 2"),
                            (faint, "turn 2:", "turn 1:"), (faint, "Foul Play", "Surf"), (faint, "from 28% HP", "from 90% HP"),
                            (faint, "from 100%", "from 50%"), (luck, "Hurricane", "Surf"), (luck, "Turn 1: Bob", "Turn 2: Bob"),
                            (totals, "| 1 | 72% |", "| 2 | 72% |"), (totals, "Bob's Pelipper", "Ana's Pelipper"),
                            (did, "72%", "27%"), (did, "turn 1: 100%", "turn 1: 50%"), (did, "Hurricane", "Surf"), (did, "0 knockouts", "1 knockout"),
                            (shown, "Hurricane", "Surf"), (shown, "Item: not shown", "Item: Leftovers"),
                            (luck, "missed Bob's Pelipper", "missed Bob's Sableye")):
        assert old in right
        audit = audit_game_log(battle, right.replace(old, new))
        assert audit.problems or audit.unread, (old, new)
    assert audit_game_log(battle, "Garchomp was unlucky.").unread


def test_counter_figures_are_checked_against_the_usage_file(tmp_path: Path) -> None:
    (tmp_path / "fmt-0.json").write_text(json.dumps({"data": {"Pelipper": {
        "Checks and Counters": {"Rotom-Wash": [80, 0.7, 0.02]}}}}), encoding="utf-8")
    options = [CounterStat(species="Rotom-Wash", encounters=80, win_share=0.7, deviation=0.02)]
    answers = TeamChangeAnswer(LookupAnswers(_Engine(), FakeDex(), 0), lambda _format: 0)
    right = answers.counters(("p2", "Pelipper"), _state(), MetaContext(), options, "fmt@0")
    assert audit_counters(right, tmp_path).problems == [] and "What Ana brought, one on one with it" in right
    for old, new in (("70.0%", "75.0%"), ("about 80", "about 90"), ("**Rotom-Wash**", "**Rotom-Heat**"), ("not a guarantee", "a guarantee")):
        assert audit_counters(right.replace(old, new), tmp_path).problems, old
    assert audit_counters("Use Rotom-Wash.", tmp_path).unread


# -- strange input found by the sweep ---------------------------------------------------------------------


def test_an_eaten_berry_is_not_held_again_when_the_log_prints_its_healing() -> None:
    state = _state("|-enditem|p1a: Garchomp|Sitrus Berry|[eat]", "|-heal|p1a: Garchomp|100/100|[from] item: Sitrus Berry",
                   "|move|p2b: Sableye|Knock Off|p1a: Garchomp", "|-damage|p1a: Garchomp|50/100")
    assert state.outcome is not None
    items = [event.effects for event in told_events(state.outcome.events) if event.kind == "item"]
    assert items == [["Sitrus Berry", "lost"]]
    (hit,) = [event for event in state.outcome.events if event.move == "Knock Off"]
    assert hit.state is not None and hit.state.mon("p1", "Garchomp").item == ""
    assert next(mon for mon in state.sides[0].team if mon.species == "Garchomp").item == "Sitrus Berry"


def test_a_berry_that_the_log_removes_in_two_lines_is_lost_once() -> None:
    state = _state("|-enditem|p1a: Garchomp|Shuca Berry|[eat]", "|-enditem|p1a: Garchomp|Shuca Berry|[weaken]")
    assert turn_answer(1, state).count("lost its Shuca Berry") == 1


def test_an_orb_that_only_shows_itself_through_its_status_is_recorded() -> None:
    state = _state("|-status|p1a: Garchomp|brn|[from] item: Flame Orb")
    assert next(mon for mon in state.sides[0].team if mon.species == "Garchomp").item == "Flame Orb"


def test_a_replay_file_with_a_byte_order_mark_is_read() -> None:
    text = "\ufeff" + json.dumps({"formatid": "gen9championsvgc2026regmb", "log": _log(*_KO)})
    assert ShowdownReplayParser().parse(text).outcome is not None
