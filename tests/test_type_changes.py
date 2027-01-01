"""Types changed during the battle reach the damage engine, and only while they last (ADR-106)."""

from __future__ import annotations

import pytest

from src.adapters.calc.smogon_calc_adapter import SmogonCalcAdapter
from src.adapters.parsers.showdown_parser import ShowdownReplayParser
from src.domain.models import MetaContext, MonState
from src.services.turn_simulator import TurnReplaySimulator
from tests.conftest import FakeCalcEngine

_START = ["|player|p1|Ana|", "|player|p2|Bob|", "|start", "|switch|p1a: Meow|Meowscarada, L50|100/100",
          "|switch|p1b: Sableye|Sableye, L50|100/100", "|switch|p2a: Archaludon|Archaludon, L50|100/100",
          "|switch|p2b: Torkoal|Torkoal, L50|100/100", "|turn|1"]
_PROTEAN = "|-start|p1a: Meow|typechange|Electric|[from] ability: Protean"
_HIT = "|move|p2a: Archaludon|Aura Sphere|p1a: Meow"


def _log(*lines: str) -> dict[str, str]:
    return {"formatid": "gen9championsvgc2026regmc", "log": "\n".join([*_START, *lines, "|win|Bob"])}


def _last(*lines: str) -> MonState:
    """Meowscarada as it was when the last move was used."""
    outcome = ShowdownReplayParser().parse(_log(*lines)).outcome
    assert outcome is not None
    state = [event for event in outcome.events if event.kind == "move"][-1].state
    assert state is not None
    return state.mon("p1", "Meowscarada")


@pytest.mark.parametrize(("change", "types", "used"), [
    (_PROTEAN, ["Electric"], True),
    ("|-start|p1a: Meow|typechange|Water", ["Water"], False),
    ("|-start|p1a: Meow|typechange|???/Fighting|[from] move: Double Shock", ["???", "Fighting"], False),
    ("|-start|p1a: Meow|typechange|[from] move: Reflect Type|[of] p2a: Archaludon", ["unknown"], False),
    ("|-start|p1a: Meow|typechange|Steel/Dragon|[silent]", ["Steel", "Dragon"], False),
    ("|-start|p1a: Meow|typeadd|Ghost|[from] move: Trick-or-Treat", ["unknown"], False),
    ("|-start|p1a: Meow|confusion", [], False),
])
def test_each_kind_of_type_change_is_read(change: str, types: list[str], used: bool) -> None:
    state = _last(change, _HIT)
    assert (state.types, state.type_ability_used) == (types, used)


def test_protean_changes_the_type_after_the_move_starts() -> None:
    """Its own move still gets the Protean bonus, because it was used before the type changed."""
    move = "|move|p1a: Meow|Thunder Punch|p2a: Archaludon"
    assert _last(move).types == [] and _last(move, _PROTEAN, _HIT).types == ["Electric"]
    outcome = ShowdownReplayParser().parse(_log(move, _PROTEAN, _HIT)).outcome
    assert outcome is not None
    first = next(event for event in outcome.events if event.kind == "move").state
    assert first is not None and first.mon("p1", "Meowscarada").types == []
    assert not first.mon("p1", "Meowscarada").type_ability_used


def test_the_types_shown_at_the_end_of_the_turn_replace_unknown_ones() -> None:
    assert _last("|-start|p1a: Meow|typechange|[from] move: Reflect Type|[of] p2a: Archaludon",
                 "|-start|p1a: Meow|typechange|Steel/Dragon|[silent]", _HIT).types == ["Steel", "Dragon"]


def test_switching_restores_the_types_and_the_ability() -> None:
    state = _last(_PROTEAN, "|switch|p1a: Rotom|Rotom-Wash, L50|100/100", "|switch|p1a: Meow|Meowscarada, L50|100/100", _HIT)
    assert state.types == [] and not state.type_ability_used


@pytest.mark.parametrize(("forme", "used"), [
    # In real games, Greninja's Protean worked a second time only after it Mega Evolved.
    ("|detailschange|p1a: Meow|Meowscarada-Mega, L50", False),
    ("|-formechange|p1a: Meow|Meowscarada-Other", True),  # a temporary forme keeps its ability
])
def test_a_new_forme_restores_its_types_and_a_mega_also_restores_the_ability(forme: str, used: bool) -> None:
    state = _last(_PROTEAN, forme, _HIT)
    assert state.types == [] and state.type_ability_used is used


def test_the_changed_types_reach_every_calculation_at_that_moment() -> None:
    class Engine(FakeCalcEngine):
        def __init__(self) -> None:
            self.seen: list[tuple[str, list[str], list[str]]] = []

        def calculate(self, request):  # type: ignore[no-untyped-def]
            self.seen.append((request.move, request.attacker.types, request.defender.types))
            return super().calculate(request)

    engine = Engine()
    game = ShowdownReplayParser().parse(_log(
        "|move|p1a: Meow|Thunder Punch|p2a: Archaludon", "|-damage|p2a: Archaludon|83/100", _PROTEAN, _HIT, "|-damage|p1a: Meow|56/100"))
    TurnReplaySimulator(engine, 0).simulate(game, MetaContext())
    assert ("Thunder Punch", [], []) in engine.seen
    aura = [seen for seen in engine.seen if seen[0] == "Aura Sphere" and seen[2]]
    assert aura and all(defender == ["Electric"] for _, _, defender in aura)
    later = [attacker for move, attacker, _ in engine.seen if move == "Thunder Punch" and attacker]
    assert all(attacker == ["Electric"] for attacker in later)


def test_the_adapter_sends_types_only_when_they_changed() -> None:
    from src.domain.models import PokemonSet

    changed = SmogonCalcAdapter._mon_payload(PokemonSet(species="Meowscarada", types=["Electric"], type_ability_used=True))
    assert changed["types"] == ["Electric"] and changed["typeAbilityUsed"] is True
    plain = SmogonCalcAdapter._mon_payload(PokemonSet(species="Meowscarada"))
    assert "types" not in plain and "typeAbilityUsed" not in plain
