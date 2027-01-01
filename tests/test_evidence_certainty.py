"""The evidence says what is assumed and who left the field, so a model cannot state either wrongly (ADR-161)."""

from __future__ import annotations

from pathlib import Path

import pytest

from src.adapters.calc.smogon_calc_adapter import SmogonCalcAdapter
from src.adapters.parsers.showdown_parser import ShowdownReplayParser
from src.domain.models import CalcRequest, DamageResult, GameState, MetaContext, PokemonSet
from src.services.battle_context import field_conditions, outcome_summary
from src.services.turn_simulator import TurnReplaySimulator
from tests.conftest import FakeCalcEngine

_REPLAY = Path(__file__).parents[1] / "src" / "api" / "warm_up_replay.json"


@pytest.fixture(scope="module")
def state() -> GameState:
    return ShowdownReplayParser().parse(_REPLAY.read_text(encoding="utf-8"))


@pytest.mark.parametrize("guess, label", [
    (True, "Choice Scarf (Garchomp; assumed from usage data, never shown in the log)"), (False, "Choice Scarf (Garchomp)")])
def test_an_assumed_choice_scarf_is_labelled_as_assumed(guess: bool, label: str) -> None:
    scarfed = PokemonSet(species="Garchomp", item="choicescarf", item_is_guess=guess)
    other = PokemonSet(species="Dragapult")
    for attacker, defender in ((scarfed, other), (other, scarfed)):
        request = CalcRequest(attacker=attacker, defender=defender, move="Tackle")
        assert SmogonCalcAdapter._speed_conditions(request, False) == [label]


def test_the_timeline_says_whom_a_pokemon_replaced_and_whether_it_had_fainted(state: GameState) -> None:
    text = outcome_summary(state, named_sides=True)
    assert "Player B sent out Garchomp, switching out Delphox." in text
    assert "Player B sent out Sneasler to replace Vanilluxe, which had fainted." in text
    assert "Player B sent out Delphox-Mega to replace Garchomp, which had fainted." in text
    assert "  - Player B sent out Delphox.\n" in text  # a lead replaces nobody


def test_a_pokemon_that_left_alive_and_fainted_later_that_turn_was_switched_out() -> None:
    log = "\n".join(["|player|p1|Ana|", "|player|p2|Bob|", "|tier|[Gen 9 Champions] VGC 2026 Reg M-C",
                     "|switch|p1a: Gengar|Gengar, L50|100/100", "|switch|p1b: Rillaboom|Rillaboom, L50|100/100",
                     "|switch|p2a: Tyranitar|Tyranitar, L50|100/100", "|turn|1",
                     "|switch|p1a: Incineroar|Incineroar, L50|100/100", "|move|p1b: Rillaboom|U-turn|p2a: Tyranitar",
                     "|switch|p1b: Gengar|Gengar, L50|100/100", "|move|p2a: Tyranitar|Rock Slide|p1b: Gengar",
                     "|-damage|p1b: Gengar|0 fnt", "|faint|p1b: Gengar", "|switch|p1b: Rillaboom|Rillaboom, L50|100/100", "|win|Bob"])
    text = outcome_summary(ShowdownReplayParser().parse(log), named_sides=True)
    assert "Ana sent out Incineroar, switching out Gengar." in text
    assert "Ana sent out Rillaboom to replace Gengar, which had fainted." in text


def _game(*lines: str) -> GameState:
    return ShowdownReplayParser().parse("\n".join([
        "|player|p1|Ana|", "|player|p2|Bob|", "|tier|[Gen 9 Champions] VGC 2026 Reg M-C",
        "|switch|p1a: Whimsicott|Whimsicott, L50|100/100", "|switch|p2a: Wyrdeer|Wyrdeer, L50|100/100", "|turn|1", *lines, "|win|Bob"]))


class _NoEffect(FakeCalcEngine):
    def calculate(self, request: CalcRequest) -> DamageResult:
        return super().calculate(request).model_copy(update={"min_percent": 0.0, "max_percent": 0.0})


def test_a_projected_immunity_is_dropped_when_the_log_shows_damage() -> None:
    hit = _game("|move|p1a: Whimsicott|Moonblast|p2a: Wyrdeer", "|-damage|p2a: Wyrdeer|80/100")
    immune = _game("|move|p1a: Whimsicott|Moonblast|p2a: Wyrdeer", "|-immune|p2a: Wyrdeer")
    (contradicted,), (agreed,) = (TurnReplaySimulator(_NoEffect()).simulate(game, MetaContext()) for game in (hit, immune))
    assert contradicted.damage_checks == [] and contradicted.best_alternatives == []
    assert [alternative.max_percent for alternative in agreed.best_alternatives] == [0.0]


def test_a_speed_check_says_when_the_log_shows_the_other_order() -> None:
    game = _game("|move|p2a: Wyrdeer|Protect|p2a: Wyrdeer", "|-singleturn|p2a: Wyrdeer|Protect",
                 "|move|p1a: Whimsicott|Moonblast|p2a: Wyrdeer", "|-activate|p2a: Wyrdeer|move: Protect", "|turn|2",
                 "|move|p1a: Whimsicott|Moonblast|p2a: Wyrdeer", "|-damage|p2a: Wyrdeer|80/100", "|move|p2a: Wyrdeer|Psychic|p1a: Whimsicott")
    first, second = (check.speed for check in TurnReplaySimulator(FakeCalcEngine()).simulate(game, MetaContext())
                     if check.actor == "Whimsicott")
    assert first is not None and first.conditions == [
        "Speed alone; in the log Wyrdeer moved before Whimsicott this turn (Protect, move priority or another unseen effect)"]
    assert second is not None and second.conditions == []


def test_the_turn_header_says_when_trick_room_started_or_ended() -> None:
    game = _game("|move|p1a: Whimsicott|Moonblast|p2a: Wyrdeer", "|-damage|p2a: Wyrdeer|80/100", "|move|p2a: Wyrdeer|Trick Room|p2a: Wyrdeer",
                 "|-fieldstart|move: Trick Room|[of] p2a: Wyrdeer", "|turn|2", "|move|p2a: Wyrdeer|Protect|p2a: Wyrdeer", "|turn|3",
                 "|-fieldend|move: Trick Room", "|turn|4", "|move|p2a: Wyrdeer|Trick Room|p2a: Wyrdeer",
                 "|-fieldstart|move: Trick Room|[of] p2a: Wyrdeer")
    assert [field_conditions(game, turn) for turn in (1, 2, 3, 4)] == [
        ["Trick Room (started this turn)"], ["Trick Room"], ["Trick Room (ended this turn)"], ["Trick Room (started this turn)"]]


def test_an_opponent_that_already_attacked_this_turn_is_no_longer_a_threat() -> None:
    game = _game("|move|p1a: Whimsicott|Protect|p1a: Whimsicott", "|-singleturn|p1a: Whimsicott|Protect", "|turn|2",
                 "|move|p2a: Wyrdeer|Psychic|p1a: Whimsicott", "|-damage|p1a: Whimsicott|1/100",
                 "|move|p1a: Whimsicott|Moonblast|p2a: Wyrdeer", "|-damage|p2a: Wyrdeer|80/100", "|turn|3",
                 "|move|p1a: Whimsicott|Moonblast|p2a: Wyrdeer", "|-damage|p2a: Wyrdeer|60/100",
                 "|move|p2a: Wyrdeer|Psychic|p1a: Whimsicott", "|-damage|p1a: Whimsicott|0 fnt", "|faint|p1a: Whimsicott")
    checks = TurnReplaySimulator(FakeCalcEngine()).simulate(game, MetaContext())
    after, before = (check for check in checks if check.move == "Moonblast")
    assert after.incoming_threats == [] and after.decision_options == []
    assert [threat.move for threat in before.incoming_threats] == ["Psychic"]
    assert [option.move for option in before.decision_options] == ["Protect"]


def test_the_timeline_says_when_no_attack_caused_a_faint() -> None:
    game = _game("|move|p2a: Wyrdeer|Psychic|p1a: Whimsicott", "|-damage|p1a: Whimsicott|7/100",
                 "|move|p1a: Whimsicott|Moonblast|p2a: Wyrdeer", "|-damage|p2a: Wyrdeer|0 fnt", "|faint|p2a: Wyrdeer",
                 "|-damage|p1a: Whimsicott|0 fnt|[from] item: Life Orb", "|faint|p1a: Whimsicott")
    text = outcome_summary(game, named_sides=True)
    assert "Whimsicott (Ana) fainted, but not from a move that hit it (recoil, its own move, a status, the weather or another effect)." in text
    assert "Wyrdeer (Bob) fainted" not in text  # Moonblast's own line says it
