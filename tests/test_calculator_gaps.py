"""A new regulation brings Pokemon and items the installed calculator lacks: the analysis goes on and says so (ADR-175)."""

from __future__ import annotations

import pytest

from src.adapters.calc.smogon_calc_adapter import SmogonCalcAdapter
from src.config import Settings
from src.domain.models import GameState, PokemonSet, SideState
from src.services.ground_truth import calculator_gaps_notice


@pytest.fixture(scope="module")
def calc():
    engine = SmogonCalcAdapter(server_script=Settings(_env_file=None).calc_server_script, gen=0)
    yield engine
    engine.close()


def test_the_ability_of_an_unknown_mega_is_unknown_not_an_error(calc):
    assert calc.forme_ability(0, "Latias-Mega") == ""
    assert calc.forme_ability(0, "Charizard-Mega-Y") == "Drought"


def _state(*team):
    return GameState(format_id="gen9championsvgc2026regmd", sides=[SideState(player="Ana", team=list(team))])


def test_the_notice_names_what_the_calculator_lacks(calc):
    state = _state(PokemonSet(species="Latias", battle_formes=["Latias-Mega"]), PokemonSet(species="Incineroar", item="Assault Vest"),
                   PokemonSet(species="Garchomp", item="Life Orb", ability="Rough Skin"), PokemonSet(species="Aegislash"))
    notice = calculator_gaps_notice(state, calc, calc)
    assert notice is not None and "Latias, Latias-Mega, Assault Vest." in notice
    assert "Garchomp" not in notice and "Aegislash" not in notice


def test_a_known_game_has_no_notice(calc):
    assert calculator_gaps_notice(_state(PokemonSet(species="Garchomp", item="Life Orb")), calc, calc) is None
