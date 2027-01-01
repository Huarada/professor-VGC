"""Whether a Pokemon should have protected or switched on one turn (ADR-153)."""

from __future__ import annotations

import pytest

from scripts.battle_log import read_battle
from scripts.verdict_audit import audit_verdict
from src.domain.models import GameState, PokemonMetaSummary, ThreatCheck
from src.domain.review_facts import ReviewCatalog
from src.services.decision_review import BenchOption, TurnDanger
from src.services.direct_answers import Material, direct_answer
from src.services.wasted_actions import find_wasted_actions
from tests.test_lookups import _log, _state

_SHOWN = ("|move|p2a: Pelipper|Hurricane|p1b: Sableye", "|-damage|p1b: Sableye|50/100", "|turn|2")
_FELL = (*_SHOWN, "|move|p2a: Pelipper|Hurricane|p1a: Garchomp", "|-damage|p1a: Garchomp|0 fnt", "|faint|p1a: Garchomp", "|turn|3")
_HURRICANE = ThreatCheck(attacker="Pelipper", attacker_player="p2", move="Hurricane", min_percent=104, max_percent=123, can_ko=True)
_SAFE = (BenchOption(species="Incineroar", taken=30.0, hp=100.0),)


def _ask(question: str, state: GameState, *threats: ThreatCheck, bench: tuple[BenchOption, ...] = (), hp: float = 100.0,
         trapped_by: str = "", protect: float = 0.9) -> str:
    return direct_answer(question, Material(
        state=state, checks=(), reads=(), wasted=find_wasted_actions(state), duel=lambda *_: 0, catalog=ReviewCatalog(result="", advised=("Ana",), facts=()),
        usage=lambda names: {name: PokemonMetaSummary(top_moves={"protect": protect}) for name in names},
        danger=lambda who, turn: TurnDanger(hp=hp, threats=threats, bench=bench, trapped_by=trapped_by)))


def test_protect_was_right_when_a_shown_attack_was_a_sure_knockout() -> None:
    said = _ask("Should Garchomp have protected on turn 2?", _state(*_FELL), _HURRICANE)
    assert said.startswith("### Short answer\n**Turn 2, Ana's Garchomp: Protect was the better play, by what was known then.**")
    assert "Bob's Pelipper knocked it out from 100% HP with Hurricane, which it had already shown on turn 1." in said
    assert "49% of 840" in said


def test_a_knockout_nobody_could_expect_is_hindsight() -> None:
    log = ("|move|p2a: Pelipper|Hurricane|p1a: Garchomp", "|-damage|p1a: Garchomp|0 fnt", "|faint|p1a: Garchomp", "|turn|2")
    said = _ask("Should I have protected Garchomp on turn 1?", _state(*log))
    assert "**Turn 1, Ana's Garchomp: Protect was better only in hindsight.**" in said and "had not shown Hurricane before that turn" in said


@pytest.mark.parametrize(("log", "question", "verdict"), [
    (_FELL, "Should Garchomp have protected on turn 3?", "it had already fainted, on turn 2"),
    ((*_SHOWN, "|turn|3"), "Should Garchomp have protected on turn 2?", "Protect was not needed, nothing attacked it"),
    ((*_SHOWN, "|move|p1a: Garchomp|Protect|p1a: Garchomp", "|-singleturn|p1a: Garchomp|Protect", "|move|p2a: Pelipper|Hurricane|p1a: Garchomp",
      "|-activate|p1a: Garchomp|move: Protect", "|turn|3"), "Should Garchomp have protected on turn 2?", "it did use Protect"),
    (("|move|p1a: Garchomp|Protect|p1a: Garchomp", "|-singleturn|p1a: Garchomp|Protect", *_SHOWN, *_FELL[3:]),
     "Should Garchomp have protected on turn 2?", "it had just used Protect"),
    ((*_SHOWN, "|move|p2a: Pelipper|Hurricane|p1a: Garchomp", "|-damage|p1a: Garchomp|40/100", "|turn|3"),
     "Should Garchomp have protected on turn 2?", "Protect was not needed, it survived")])
def test_what_the_log_already_settles_about_protect(log: tuple[str, ...], question: str, verdict: str) -> None:
    assert f"Ana's Garchomp: {verdict}" in _ask(question, _state(*log), _HURRICANE)


def test_a_pokemon_without_protect_could_not_have_used_it() -> None:
    assert "the app cannot tell that it had Protect" in _ask("Should Garchomp have protected on turn 2?", _state(*_FELL), _HURRICANE, protect=0.1)
    moves = [line for move in ("Dragon Claw", "Earthquake", "Rock Slide", "Swords Dance") for line in (f"|move|p1a: Garchomp|{move}|p2a: Pelipper",)]
    said = _ask("Should Garchomp have protected on turn 2?", _state(*moves, *_FELL), _HURRICANE)
    assert "Garchomp: it did not have Protect" in said


def test_a_hit_that_took_no_hp_is_not_damage() -> None:
    """An immune or missed attack printed "left it at 100% HP" in 13 of 1,920 answers."""
    log = (*_SHOWN, "|move|p2a: Pelipper|Hurricane|p1a: Garchomp", "|-damage|p1a: Garchomp|100/100", "|turn|3")
    said = _ask("Should Garchomp have protected on turn 2?", _state(*log))
    assert "Protect was not needed, nothing attacked it" in said
    assert "left it at" not in said


def test_without_a_known_protect_it_says_what_protect_would_have_been_worth() -> None:
    said = _ask("Should Garchomp have protected on turn 2?", _state(*_FELL), _HURRICANE, protect=0.1)
    assert "If it had Protect: Protect was the better play, by what was known then." in said


def test_a_knockout_it_traded_for_is_a_close_call() -> None:
    log = (*_SHOWN, "|move|p1a: Garchomp|Rock Slide|p2b: Sableye", "|-damage|p2b: Sableye|0 fnt", "|faint|p2b: Sableye", *_FELL[3:])
    said = _ask("Should Garchomp have protected on turn 2?", _state(*log), _HURRICANE)
    assert "Ana's Garchomp: Protect was a close call" in said and "it knocked out Bob's Sableye with Rock Slide first" in said


def test_switching_needs_a_known_danger_and_a_safe_pokemon() -> None:
    asked, state = "Should I have switched Garchomp out on turn 2?", _state(*_FELL)
    assert "a switch was the better play, by what was known then" in (said := _ask(asked, state, _HURRICANE, bench=_SAFE))
    assert "Incineroar could have come in: it would have taken at most 30%, with 100% HP left" in said
    risky = (BenchOption(species="Incineroar", taken=80.0, hp=100.0),)
    assert "there was no safe switch" in _ask(asked, state, _HURRICANE, bench=risky)
    assert "there was nobody left to switch in" in _ask(asked, state, _HURRICANE)
    assert "a switch was a fair option, not a must" in _ask(asked, state, bench=_SAFE)
    assert "there was no clear reason to switch" in _ask(asked, _state(*_SHOWN, "|turn|3"), bench=_SAFE)
    assert "a switch was an option, but it survived without one" in _ask(asked, _state(*_SHOWN, "|turn|3"), _HURRICANE, bench=_SAFE)
    assert "the app cannot tell: Shadow Tag" in _ask(asked, state, _HURRICANE, bench=_SAFE, trapped_by="Gengar")


def test_the_pokemon_after_into_is_the_one_that_comes_in() -> None:
    said = _ask("Should I have switched Garchomp into Sableye on turn 2?", _state(*_FELL), _HURRICANE,
                bench=(*_SAFE, BenchOption(species="Sableye", taken=80.0, hp=90.0)))
    assert "Ana's Garchomp" in said and "Ana's Sableye:" not in said and "Sableye was not a safe one: it could have taken up to 80%, with 90% HP left" in said


def test_with_no_name_it_judges_the_players_pokemon_on_the_field() -> None:
    said = _ask("Should I have protected on turn 2?", _state(*_FELL), _HURRICANE)
    assert "Turn 2, Ana's Garchomp:" in said and "Turn 2, Ana's Sableye:" in said and "Bob's Pelipper:" not in said


@pytest.mark.parametrize("question", ["Did Garchomp use Protect on turn 2?", "What happened on turn 2?", "Was turn 2 a misplay?", "Should Garchomp have used Rock Slide on turn 2?"])
def test_other_questions_about_a_turn_get_no_such_verdict(question: str) -> None:
    assert _ask(question, _state(*_FELL), _HURRICANE) == ""


def test_the_audit_reads_the_verdict_from_the_log() -> None:
    battle = read_battle(_log(*_FELL))
    said = _ask("Should Garchomp have protected on turn 2?", _state(*_FELL), _HURRICANE)
    audit = audit_verdict(battle, said)
    assert audit.problems == [] and audit.unread == []
    for wrong in (said.replace("on turn 1.", "on turn 2."), said.replace("from 100% HP", "from 60% HP"), said.replace("with Hurricane", "with Surf"),
                  said.replace("Turn 2, Ana's", "Turn 1, Ana's"), said.replace("Protect was the better play, by what was known then", "it had already fainted, on turn 1")):
        assert audit_verdict(battle, wrong).problems, wrong


@pytest.mark.parametrize("question", [
    "Should Garchomp have stayed in on turn 2?", "Was leaving Garchomp in on turn 2 a mistake?", "Was it right to keep Garchomp in on turn 2?", "Should I have retreated Garchomp on turn 2?"])
def test_a_question_about_staying_in_gets_a_verdict_that_stands_alone(question: str) -> None:
    """"Should it have stayed in?" got "yes, a switch was the better play"."""
    assert "**Turn 2, Ana's Garchomp: a switch was the better play, by what was known then.**" in _ask(question, _state(*_FELL), _HURRICANE, bench=_SAFE)


@pytest.mark.parametrize("question", ["Should I have kept attacking in turn 2?", "Was it right to keep Tailwind up in turn 2?"])
def test_keeping_something_else_is_not_staying_in(question: str) -> None:
    assert _ask(question, _state(*_FELL), _HURRICANE, bench=_SAFE) == ""
