"""A judgement question starts with a verdict, its reasons and how far to trust it (ADR-148)."""

from __future__ import annotations

import json
import re
from typing import Any

import pytest

from scripts.battle_log import read_battle
from scripts.testbench_corpus import load_cases
from scripts.verdict_audit import audit_verdict
from src.adapters.parsers.showdown_parser import ShowdownReplayParser
from src.domain.models import AnalysisRequest, ExplanationMode, GameState, PokemonMetaSummary, SelectionPlan, TurnCheck
from src.domain.review_facts import ReviewCatalog, ReviewFact
from src.services.direct_answers import Combatant, Material, direct_answer, luck_knockouts, with_threat_plan
from src.services.judgement_questions import Asks, asked_section, asks_directly
from src.services.review_answer import prompt_catalog
from src.services.review_facts import reviews_this_game
from src.services.wasted_actions import find_wasted_actions
from tests.conftest import FakeDex, build_evidence
from tests.test_lookups import _log, _state


@pytest.mark.parametrize(("question", "kind"), [
    ("Was my lead good?", Asks.LEAD), ("Should I have opened with something else?", Asks.LEAD), ("Was it wrong to start with Garchomp?", Asks.LEAD),
    ("Could I have anticipated their lead?", Asks.LEAD_GUESS), ("Should I have expected that lead?", Asks.LEAD_GUESS),
    ("Which four should I have brought?", Asks.FOUR), ("Were my back two right?", Asks.FOUR), ("Was my selection at team preview bad?", Asks.FOUR),
    ("Which of my Pokemon did very little?", Asks.LEAST), ("Did any Pokemon not pull its weight?", Asks.LEAST),
    ("Did I lose Garchomp too early?", Asks.EARLY), ("Should I have kept Garchomp alive longer?", Asks.EARLY),
    ("Was Protect necessary?", Asks.PROTECT), ("Did I waste my Protects?", Asks.PROTECT),
    ("When should I have protected?", Asks.PROTECT_WHEN), ("Did I miss a chance to Protect?", Asks.PROTECT_WHEN),
    ("How much did luck matter?", Asks.LUCK), ("Would I have won without the crits?", Asks.LUCK),
    ("Was the loss a team issue or did I misplay?", Asks.CAUSE), ("Was this a bad matchup?", Asks.CAUSE), ("Was the game winnable?", Asks.CAUSE),
    ("Is my team bad or am I bad?", Asks.CAUSE), ("There was nothing I could do, right?", Asks.CAUSE), ("Was my Protect pointless?", Asks.PROTECT),
    ("Was sacking Garchomp a bad idea?", Asks.EARLY), ("Did I make a mistake in team preview?", Asks.FOUR), ("From team preview only, which four would you take into this team?", Asks.FOUR),
    ("Should I have protected if they could double into it?", Asks.PROTECT), ("Were there any signs of what they would lead?", Asks.LEAD_GUESS)])
def test_each_theme_is_recognized(question: str, kind: Asks) -> None:
    assert asks_directly(question) is kind


@pytest.mark.parametrize("question", [
    "What were the leads?", "Who won?", "Which Pokemon did they bring?", "How many times did I use Protect?", "Was there any crit?", "Which moves missed?",
    "How does Protect work?", "Is Garchomp a good lead in general?", "Why did I lose?", "What counters Garchomp?", "When did Trick Room start?", "Did I start Trick Room?",
    "I know very little about VGC, where do I start?", "How do I choose my four against rain?", "When should I use Protect?", "Is Garchomp a good lead?",
    "Why is Protect so common in doubles?", "Should I attack, switch or Protect if they can double into my partner?",
    "Should we Protect when they set Trick Room?"])
def test_a_fact_or_a_general_question_gets_no_verdict(question: str) -> None:
    assert asks_directly(question) is None


def _material(state: GameState, *facts: ReviewFact, duels: dict[tuple[str, str], int] | None = None, usage: dict[str, dict[str, float]] | None = None, checks: Any = ()) -> Material:
    def duel(first: Combatant, second: Combatant) -> int:
        return (duels or {}).get((first[1], second[1]), 0)

    return Material(state=state, checks=checks, reads=(), wasted=find_wasted_actions(state), duel=duel,
                    catalog=ReviewCatalog(result="", advised=("Ana",), facts=facts),
                    usage=lambda names: {name: PokemonMetaSummary(top_moves=moves) for name, moves in (usage or {}).items() if name in names})


_PROTECT = (
    "|move|p2a: Pelipper|Hurricane|p1b: Sableye", "|-damage|p1b: Sableye|50/100", "|turn|2",
    "|move|p2a: Pelipper|Hurricane|p1a: Garchomp", "|-damage|p1a: Garchomp|0 fnt", "|faint|p1a: Garchomp", "|turn|3", "|win|Bob")


def test_a_missed_protect_needs_a_move_already_shown() -> None:
    """Only a knockout that could be expected counts, so the answer is not hindsight."""
    usage = {"Garchomp": {"protect": 0.8}}
    said = direct_answer("When should I have protected?", _material(_state(*_PROTECT), usage=usage))
    assert "**Ana could have protected on turn 2.**" in said and "already shown on turn 1" in said and "80% of its sets" in said
    first = direct_answer("When should I have protected?", _material(_state(*_PROTECT[3:]), usage=usage))
    assert "finds no turn where Ana should clearly have protected" in first
    assert "finds no turn" in direct_answer("When should I have protected?", _material(_state(*_PROTECT)))  # nothing says it had Protect


def test_no_second_protect_is_advised_on_the_turn_the_partner_protected() -> None:
    """Two blocks on one turn give up the whole turn, so the app does not call that a missed Protect."""
    both = (*_PROTECT[:3], "|move|p1b: Sableye|Protect|p1b: Sableye", "|-singleturn|p1b: Sableye|Protect", *_PROTECT[3:])
    assert "finds no turn" in direct_answer("When should I have protected?", _material(_state(*both), usage={"Garchomp": {"protect": 0.8}}))


def test_a_support_pokemon_is_not_called_a_bad_pick() -> None:
    """One-on-ones do not measure Tailwind: Whimsicott was called a worse pick than an attacker."""
    case = next(case for case in load_cases("sample") if any(len(side.team) == 6 and len(side.brought()) == 4 for side in ShowdownReplayParser().parse(json.dumps(case["games"][0])).sides))
    state = ShowdownReplayParser().parse(json.dumps(case["games"][0]))
    side = next(side for side in state.sides if len(side.team) == 6 and len(side.brought()) == 4)
    rival = next(other for other in state.sides if other is not side)
    brought, bench = side.brought(), next(mon.species for mon in side.team if mon.species not in side.brought())
    duels = {(name, other): 1 if name == bench else -1 if name == brought[0] else 0 for name in [*brought, bench] for other in rival.brought()}
    asked = f"Which four should {side.player_name} have brought?"
    attacker = direct_answer(asked, _material(state, duels=duels))
    assert f"{bench} was a better pick than" in attacker
    every = {name: {"tailwind": 0.9} for name in brought}
    helper = direct_answer(asked, _material(state, duels=duels, usage=every))
    assert "no clearly better four" in helper and "do not measure support" in helper
    # A question that names a Pokemon is answered about that Pokemon.
    weak = attacker.split("better pick than ")[1].split(".**")[0]
    assert f"**On paper, {bench} was a better pick than {weak}.**" in direct_answer(f"Was {weak} the wrong pick?", _material(state, duels=duels))
    assert f"does not see {weak} as the wrong pick" in direct_answer(f"Was {weak} the wrong pick?", _material(state))
    assert f"cannot call {brought[0]} a bad pick" in direct_answer(f"Was {brought[0]} the wrong pick?", _material(state, duels=duels, usage=every))
    assert f"does not see {bench} as clearly better" in direct_answer(f"Should I have brought {bench}?", _material(state))


def test_asking_for_a_better_lead_is_answered_with_one_or_with_none_found() -> None:
    state = _state(*_PROTECT)
    option = ReviewFact(id="C1", section="changes", player="p1", turn=1, text="Lead option for Ana: Sableye in place of Garchomp, against the same opposing leads.", reason="Why.")
    assert "**A safer lead on paper: Sableye in place of Garchomp. The opening" in direct_answer("What would have been a better lead?", _material(state, option))
    assert "**The app found no clearly better lead for Ana. The opening" in direct_answer("What should I have led?", _material(state))
    assert "**Ana's opening " in direct_answer("Was my lead good?", _material(state))


def test_the_threat_gets_a_plan_not_only_a_name() -> None:
    state = _state(*_PROTECT)
    fact = ReviewFact(id="C1", section="changes", player="p1", turn=0, text="Plan for Bob's Pelipper next time.", reason="It made 2 of the 2 knockouts.")
    catalog = ReviewCatalog(result="", advised=("Ana",), facts=(fact,))
    good = with_threat_plan(catalog, state, lambda first, second: 1 if first[1] == "Sableye" else -1).facts[0].reason
    assert "Sableye" in good and "beats it" in good and "Keep away from it:" in good
    none = with_threat_plan(catalog, state, lambda first, second: -1).facts[0].reason
    assert "two Pokemon attack it on the same turn" in none and "Keep away" not in none  # not "avoid it with everyone"


def _answers(chaos: Any, game: dict[str, Any], questions: list[str]) -> list[tuple[Any, str]]:
    assembler = build_evidence(chaos, dex=FakeDex())
    out = []
    for question in questions:
        request = AnalysisRequest(session_id="s", replay_raw_text=json.dumps(game), question=question)
        state = assembler.prepare(ShowdownReplayParser(), request)
        evidence = assembler.assemble(request=request, game_state=state, selection=SelectionPlan(), history=[])
        out.append((evidence, assembler.explain_within_regulation(lambda _: "{}", evidence, state)[0]))
    return out


_THEMES = ["Was my lead good?", "Could I have anticipated their lead?", "Which four should I have brought?", "Which of my Pokemon did very little?",
           "Did I lose a Pokemon too early?", "Was Protect necessary?", "When should I have protected?", "How much did luck matter?",
           "Was the loss a team issue or did I misplay?"]


@pytest.mark.parametrize("case", load_cases("sample")[::16], ids=lambda case: str(case["id"]) if "id" in case else "game")
def test_every_theme_is_answered_first_and_its_figures_match_the_log(case: dict[str, Any], sample_chaos_path: Any) -> None:
    game = case["games"][0]
    battle = read_battle(game["log"])
    if not battle.winner or battle.forfeited:
        pytest.skip("no finished game")
    for question, (evidence, answer) in zip(_THEMES, _answers(sample_chaos_path, game, _THEMES), strict=True):
        assert answer.startswith("### Short answer\n**") and "How far to trust this:" in evidence.short_answer, question
        assert "gives no verdict" not in answer and "No change passed" not in answer, question
        audit = audit_verdict(battle, evidence.short_answer)
        assert audit.problems == [] and audit.unread == [], question


def test_the_audit_catches_wrong_figures() -> None:
    state, battle = _state(*_PROTECT), read_battle(_log(*_PROTECT))
    names = {side.player: side.player_name for side in state.sides}
    assert set(battle.names.values()) == set(names.values())
    right = [direct_answer(question, _material(state, usage={"Garchomp": {"protect": 0.8}})) for question in ("Was my lead good?", "Did I lose Garchomp too early?", "When should I have protected?")]
    assert all(audit_verdict(battle, text).problems == [] and audit_verdict(battle, text).unread == [] for text in right)
    for text, old, new in ((right[0], r"[\d.]+ Pokemon's worth", "0.1 Pokemon's worth"), (right[0], "Ana led Garchomp", "Ana led Pelipper"), (right[1], "on turn 2", "on turn 1"),
                           (right[2], "shown on turn 1", "shown on turn 2"), (right[2], r"had 100% HP", "had 40% HP")):
        wrong = re.sub(old, new, text, count=1)
        assert wrong != text and audit_verdict(battle, wrong).problems, old


def test_a_question_about_a_whole_turn_gets_no_short_answer(sample_chaos_path: Any) -> None:
    game = load_cases("sample")[0]["games"][0]
    (evidence, answer), = _answers(sample_chaos_path, game, ["Was turn 2 a misplay?"])
    assert evidence.mode is ExplanationMode.BO1_REVIEW and evidence.short_answer == "" and answer.startswith("### Turn 2")


@pytest.mark.parametrize("question", ["Is my team bad or am I bad?", "Did they simply outplay me?", "Who didn't contribute?"])
def test_a_judgement_with_a_rule_is_never_called_not_recognized(question: str, sample_chaos_path: Any) -> None:
    (evidence, answer), = _answers(sample_chaos_path, load_cases("sample")[0]["games"][0], [question])
    assert evidence.mode is ExplanationMode.BO1_REVIEW and answer.startswith("### Short answer")


def test_one_lucky_knockout_is_listed_but_not_blamed_for_the_loss() -> None:
    """The winner was the luckier side in 23 stored games and the loser in 19, so luck is no cause here."""
    checks = [TurnCheck(turn=turn, actor="Pelipper") for turn in (1, 2)]
    said = direct_answer("Was the loss a team issue or did I misplay?", _material(_state(*_PROTECT), checks=checks))
    assert "Luck: " in said and "neither its plays nor the matchup stand out" in said.split("**")[1] and "in 23 games" in said


def test_no_luck_is_counted_without_a_knockout_that_needed_it() -> None:
    state = _state("|move|p2a: Pelipper|Hurricane|p1a: Garchomp", "|-crit|p1a: Garchomp", "|-damage|p1a: Garchomp|40/100", "|turn|2", "|win|Bob")
    assert luck_knockouts(_material(state, checks=[TurnCheck(turn=1, actor="Pelipper")])) == []


@pytest.mark.parametrize(("question", "section"), [
    ("What could I change next time?", "changes"), ("What was my biggest mistake?", "changes"), ("What should I have done differently?", "changes"),
    ("How can I improve?", "changes"), ("What was the turning point?", "turning_point"), ("When did the HP advantage shift?", "turning_point"), ("Which turn decided the game?", "turning_point"),
    ("When did I lose the game?", "turning_point"), ("Why did I lose?", ""), ("Review this game", "")])
def test_the_section_a_question_asks_for(question: str, section: str) -> None:
    assert asked_section(question) == section


def test_the_asked_section_is_printed_first_and_the_model_reads_the_same_catalog(sample_chaos_path: Any) -> None:
    game = load_cases("sample")[0]["games"][0]
    asked = ["What could I change next time?", "What was the turning point?", "Why did I lose?"]
    titles = [answer.split("\n")[0] for _, answer in _answers(sample_chaos_path, game, asked)]
    assert re.fullmatch(r"### What .+ could change", titles[0]) and titles[1:] == ["### HP advantage shift", "### Result"]
    catalog = ReviewCatalog(result="r", advised=("Ana",), facts=())
    assert prompt_catalog(catalog.model_copy(update={"first": "changes", "answered": True})) == prompt_catalog(catalog)


def test_an_early_loss_of_a_support_pokemon_is_not_called_worthless() -> None:
    lines = ("|move|p1b: Sableye|Will-O-Wisp|p2a: Pelipper", "|-status|p2a: Pelipper|brn", "|move|p2a: Pelipper|Hurricane|p1b: Sableye", "|-damage|p1b: Sableye|0 fnt",
             "|faint|p1b: Sableye", "|turn|2", "|turn|3", "|turn|4", "|win|Bob")
    said = direct_answer("Did I lose Sableye too early?", _material(_state(*lines)))
    assert "**It fell early, but its job was support.**" in said and "used Will-O-Wisp" in said


def test_a_pokemon_that_never_moved_is_told_so() -> None:
    lines = ("|move|p2a: Pelipper|Hurricane|p1b: Sableye", "|-damage|p1b: Sableye|0 fnt", "|faint|p1b: Sableye", "|move|p1a: Garchomp|Dragon Claw|p2a: Pelipper",
             "|-damage|p2a: Pelipper|60/100", "|turn|2", "|win|Bob")
    assert "It never got to use a move." in direct_answer("Which of my Pokemon did very little?", _material(_state(*lines), usage={"Sableye": {"trickroom": 0.9}}))


@pytest.mark.parametrize(("duel", "verdict"), [(1, "The app cannot settle this for Ana"), (-1, "The evidence points to the matchup.")])
def test_only_a_clearly_worse_matchup_is_blamed(duel: int, verdict: str) -> None:
    """35 losers and 20 winners of 159 stored games lost at least 4 more pairings than they won (ADR-153)."""
    state = _state(*_PROTECT)
    said = direct_answer("Was it the matchup or did I misplay?", _material(state, checks=[TurnCheck(turn=turn, actor="Pelipper") for turn in (1, 2)], duels={
        (one, other): duel for one in ("Garchomp", "Sableye") for other in ("Pelipper", "Sableye")}))
    assert f"**{verdict}" in said and "Matchup: one on one, Ana's Pokemon" in said and "35 losers and 20 winners" in said


def test_when_the_game_was_lost_asks_for_the_turning_point() -> None:
    assert asked_section("When was the game already lost?") == "turning_point"
    assert asked_section("When was Garchomp knocked out?") == ""


@pytest.mark.parametrize("question", ["best answer to Maushold-Four", "What should I replace Maushold-Four with?"])
def test_a_forme_called_four_does_not_ask_for_the_four_pokemon(question: str) -> None:
    assert asks_directly(question) is None


@pytest.mark.parametrize("question", ["What could {} change next time?", "What should {} do differently next time?"])
def test_naming_a_player_of_the_game_asks_about_that_game(question: str) -> None:
    """The model wrote these answers, while "What could I change next time?" got the plan that code works out (ADR-159)."""
    assert reviews_this_game(question.format("I")) and reviews_this_game(question.format("Ana"), ["Ana", "Bob"])
    assert not reviews_this_game(question.format("a beginner"), ["Ana", "Bob"])
