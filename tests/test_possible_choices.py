"""The evidence offers only plays that could be chosen: no second Protect in a row, no attack from or aim at a Pokemon
that came in that turn, no charge move without its charge, no free choice under Encore (ADR-162)."""

from __future__ import annotations

from src.adapters.parsers.showdown_parser import ShowdownReplayParser
from src.domain.models import CalcRequest, DamageResult, MetaContext, SpeedComparison, TurnCheck
from src.services.explanation import _summary_only
from src.services.turn_simulator import TurnReplaySimulator
from tests.conftest import FakeCalcEngine

_LEADS = ("|switch|p1a: Gyarados|Gyarados, L50|100/100", "|switch|p1b: Venusaur|Venusaur, L50|100/100",
          "|switch|p2a: Archaludon|Archaludon, L50|100/100", "|switch|p2b: Politoed|Politoed, L50|100/100")


class _Lethal(FakeCalcEngine):
    """Every attack knocks out, so a threat or an option is missing only when it was not possible."""

    def calculate(self, request: CalcRequest) -> DamageResult:
        return super().calculate(request).model_copy(update={"min_percent": 150.0, "max_percent": 180.0, "is_ko_guaranteed": True})


def _checks(*lines: str) -> list[TurnCheck]:
    log = ["|player|p1|Ana|", "|player|p2|Bob|", "|tier|[Gen 9 Champions] VGC 2026 Reg M-C", *_LEADS, "|turn|1", *lines, "|win|Bob"]
    return TurnReplaySimulator(_Lethal()).simulate(ShowdownReplayParser().parse("\n".join(log)), MetaContext())


def _of(checks: list[TurnCheck], turn: int, actor: str) -> TurnCheck:
    return next(check for check in checks if (check.turn, check.actor) == (turn, actor))


_PROTECT = ("|move|p1a: Gyarados|Protect|p1a: Gyarados", "|-singleturn|p1a: Gyarados|Protect")
_CRUNCH = ("|move|p1a: Gyarados|Crunch|p2b: Politoed", "|-damage|p2b: Politoed|90/100")
_PULSE = ("|move|p2a: Archaludon|Dragon Pulse|p1b: Venusaur", "|-damage|p1b: Venusaur|90/100")


def test_protect_is_not_offered_right_after_a_protect_that_worked() -> None:
    checks = _checks(*_PROTECT, *_PULSE, "|turn|2", *_CRUNCH, *_PULSE, "|turn|3", *_CRUNCH, *_PULSE)
    assert "protect" not in [option.kind for option in _of(checks, 2, "Gyarados").decision_options]
    assert "protect" in [option.kind for option in _of(checks, 3, "Gyarados").decision_options]


def test_a_pokemon_that_came_in_this_turn_threatens_nobody_and_was_nobodys_choice_of_target() -> None:
    arrives = "|switch|p2a: Samurott|Samurott, L50|100/100"
    checks = _checks(*_PULSE, "|turn|2", arrives, "|move|p1a: Gyarados|Crunch|p2a: Samurott", "|-damage|p2a: Samurott|70/100",
                     "|turn|3", *_CRUNCH, "|move|p2a: Samurott|Liquidation|p1a: Gyarados", "|-damage|p1a: Gyarados|40/100")
    hit, later = _of(checks, 2, "Gyarados"), _of(checks, 3, "Gyarados")
    assert "Samurott" not in [threat.attacker for threat in hit.incoming_threats]
    assert "Samurott" not in [option.target for option in hit.best_alternatives]
    assert hit.choice_note == "Samurott came in this turn for Archaludon: this move was chosen before Samurott was on the field."
    assert "Samurott" in [threat.attacker for threat in later.incoming_threats] and later.choice_note == ""


def test_a_charge_move_is_a_threat_only_when_it_can_hit_that_turn() -> None:
    charge = ("|move|p2a: Archaludon|Electro Shot||[still]", "|-prepare|p2a: Archaludon|Electro Shot")
    release = ("|move|p2a: Archaludon|Electro Shot|p1b: Venusaur|[from] lockedmove", "|-damage|p1b: Venusaur|50/100")
    dry = _checks(*_CRUNCH, *charge, "|turn|2", *_CRUNCH, *release, "|turn|3", *_CRUNCH)
    assert [bool(_of(dry, turn, "Gyarados").incoming_threats) for turn in (1, 2, 3)] == [False, True, False]
    rain = _checks("|-weather|RainDance", *_CRUNCH, *release)
    assert [threat.move for threat in _of(rain, 1, "Gyarados").incoming_threats] == ["Electro Shot"]


def test_an_encored_pokemon_had_no_other_move_to_choose() -> None:
    encore = ("|move|p2b: Politoed|Encore|p1a: Gyarados", "|-start|p1a: Gyarados|Encore")
    checks = _checks(*_PROTECT, *_PULSE, "|turn|2", *encore, "|move|p1a: Gyarados|Protect|p1a: Gyarados", "|-fail|p1a: Gyarados", *_PULSE,
                     "|turn|3", "|move|p1a: Gyarados|Protect|p1a: Gyarados", "|-singleturn|p1a: Gyarados|Protect",
                     "|turn|4", "|-end|p1a: Gyarados|Encore", *_CRUNCH)
    forced = _of(checks, 2, "Gyarados")
    assert forced.choice_note == "Encore held Gyarados to Protect this turn: it could not choose another move."
    assert forced.best_alternatives == [] and {option.kind for option in forced.decision_options} <= {"switch"}
    assert _summary_only(forced)["choice_note"] == forced.choice_note
    free = _of(checks, 1, "Gyarados")
    assert free.choice_note == "" and "choice_note" not in _summary_only(free)
    assert _of(checks, 4, "Gyarados").choice_note == ""


def test_a_speed_check_never_suggests_that_a_pokemon_that_did_not_act_moved_first() -> None:
    class Slow(FakeCalcEngine):
        def compare_speed(self, request: CalcRequest) -> SpeedComparison:
            return SpeedComparison(faster=request.defender.species, slower=request.attacker.species, faster_speed=120,
                                   slower_speed=60, attacker_first=False)

    log = ["|player|p1|Ana|", "|player|p2|Bob|", "|tier|[Gen 9 Champions] VGC 2026 Reg M-C", *_LEADS, "|turn|1",
           "|move|p1b: Venusaur|Sludge Bomb|p2b: Politoed", "|-damage|p2b: Politoed|0 fnt", "|faint|p2b: Politoed", "|win|Ana"]
    (check,) = TurnReplaySimulator(Slow()).simulate(ShowdownReplayParser().parse("\n".join(log)), MetaContext())
    assert check.speed is not None and check.speed.conditions == ["Speed alone; in the log Politoed did not act this turn"]


def test_a_move_with_a_random_target_is_not_advice_to_aim_at_one_of_two_opponents() -> None:
    outrage = ("|move|p1a: Gyarados|Outrage|p2b: Politoed", "|-damage|p2b: Politoed|90/100")
    both = _checks(*outrage, "|turn|2", *_CRUNCH)
    assert "Outrage" not in [option.move for option in _of(both, 2, "Gyarados").best_alternatives]
    gone = ("|-damage|p2a: Archaludon|0 fnt", "|faint|p2a: Archaludon")
    alone = _checks(*outrage, *gone, "|turn|2", "|move|p1a: Gyarados|Dragon Dance|p1a: Gyarados")
    assert "Outrage" in [option.move for option in _of(alone, 2, "Gyarados").best_alternatives]
