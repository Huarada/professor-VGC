"""Stat stages that are cleared, set, swapped or inverted reach the damage engine (ADR-107)."""

from __future__ import annotations

import pytest

from src.adapters.parsers.showdown_parser import ShowdownReplayParser
from src.domain.models import CalcRequest, DamageResult, MetaContext
from src.services.turn_simulator import TurnReplaySimulator
from tests.conftest import FakeCalcEngine

_LOG = ["|player|p1|Ana|", "|player|p2|Bob|", "|start", "|switch|p1a: Garchomp|Garchomp, L50|100/100",
        "|switch|p1b: Sableye|Sableye, L50|100/100", "|switch|p2a: Pelipper|Pelipper, L50|100/100",
        "|switch|p2b: Torkoal|Torkoal, L50|100/100", "|turn|1", "|-unboost|p1a: Garchomp|atk|1", "|-boost|p1a: Garchomp|spe|2",
        "|-boost|p2a: Pelipper|spa|3", "|-unboost|p2a: Pelipper|atk|2"]
_HIT = ["|move|p1a: Garchomp|Earthquake|p2a: Pelipper", "|-damage|p2a: Pelipper|60/100"]


@pytest.mark.parametrize(("line", "garchomp", "pelipper"), [
    (None, {"atk": -1, "spe": 2}, {"spa": 3, "atk": -2}),
    ("|-clearnegativeboost|p1a: Garchomp|[silent]", {"spe": 2}, {"spa": 3, "atk": -2}),  # White Herb
    ("|-clearpositiveboost|p1a: Garchomp|p2a: Pelipper|move: Spectral Thief", {"atk": -1}, {"spa": 3, "atk": -2}),
    ("|-clearboost|p1a: Garchomp|[from] ability: Curious Medicine|[of] p1b: Sableye", {}, {"spa": 3, "atk": -2}),
    ("|-clearallboost", {}, {}),  # Haze
    ("|-invertboost|p1a: Garchomp|[from] move: Topsy-Turvy", {"atk": 1, "spe": -2}, {"spa": 3, "atk": -2}),
    ("|-setboost|p1a: Garchomp|atk|6|[from] move: Belly Drum", {"atk": 6, "spe": 2}, {"spa": 3, "atk": -2}),
    ("|-swapboost|p1a: Garchomp|p2a: Pelipper|atk, spa|[from] move: Power Swap", {"atk": -2, "spa": 3, "spe": 2}, {"atk": -1}),
    ("|-swapboost|p1a: Garchomp|p2a: Pelipper|[from] move: Heart Swap", {"spa": 3, "atk": -2}, {"atk": -1, "spe": 2}),
    ("|-copyboost|p1a: Garchomp|p2a: Pelipper|[from] move: Psych Up", {"spa": 3, "atk": -2}, {"spa": 3, "atk": -2}),
])
def test_each_change_is_in_the_log_state_and_in_the_calculation(
    line: str | None, garchomp: dict[str, int], pelipper: dict[str, int],
) -> None:
    class Engine(FakeCalcEngine):
        request: CalcRequest | None = None

        def calculate(self, request: CalcRequest) -> DamageResult:
            if (request.attacker.species, request.move) == ("Garchomp", "Earthquake") and request.defender.species == "Pelipper":
                self.request = request
            return super().calculate(request)

    game = ShowdownReplayParser().parse({
        "formatid": "gen9championsvgc2026regmb", "log": "\n".join([*_LOG, *([line] if line else []), *_HIT, "|win|Ana"])})
    assert game.outcome is not None
    state = next(event for event in game.outcome.events if event.kind == "move").state
    assert state is not None
    assert (state.mon("p1", "Garchomp").boosts, state.mon("p2", "Pelipper").boosts) == (garchomp, pelipper)
    engine = Engine()
    TurnReplaySimulator(engine, 0).simulate(game, MetaContext())
    assert engine.request is not None
    assert (engine.request.attacker.boosts, engine.request.defender.boosts) == (garchomp, pelipper)
