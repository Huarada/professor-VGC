"""A new regulation brings Pokemon and items the installed calculator lacks: the analysis goes on and says so (ADR-175)."""

from __future__ import annotations

import pytest

from src.adapters.calc.smogon_calc_adapter import SmogonCalcAdapter
from src.adapters.parsers.showdown_parser import ShowdownReplayParser
from src.config import Settings
from src.domain.models import GameState, PokemonSet, SideState
from src.domain.regulation import item_exists
from src.services.ground_truth import calculator_gaps_notice


@pytest.fixture(scope="module")
def calc():
    engine = SmogonCalcAdapter(server_script=Settings(_env_file=None).calc_server_script, gen=0)
    yield engine
    engine.close()


def test_the_ability_of_an_unknown_mega_is_unknown_not_an_error(calc):
    assert calc.forme_ability(0, "Garchomp-Mega-Made-Up") == ""
    assert calc.forme_ability(0, "Charizard-Mega-Y") == "Drought"


def _state(*team):
    return GameState(format_id="gen9championsvgc2026regmd", sides=[SideState(player="Ana", team=list(team))])


def test_the_notice_names_what_the_calculator_lacks(calc):
    state = _state(PokemonSet(species="Amoonguss", battle_formes=["Amoonguss-Mega"]), PokemonSet(species="Incineroar", item="Booster Energy"),
                   PokemonSet(species="Garchomp", item="Life Orb", ability="Rough Skin"), PokemonSet(species="Aegislash"))
    notice = calculator_gaps_notice(state, calc, calc)
    assert notice is not None and "Amoonguss, Amoonguss-Mega, Booster Energy." in notice
    assert "Garchomp" not in notice and "Aegislash" not in notice


def test_reg_m_d_is_known(calc):
    """The pinned calculator build supports it (ADR-177)."""
    state = _state(PokemonSet(species="Regidrago", item="Choice Specs", ability="Dragon's Maw"), PokemonSet(species="Heatran", battle_formes=["Heatran-Mega"]),
                   PokemonSet(species="Regieleki", item="Assault Vest", ability="Transistor"), PokemonSet(species="Dondozo", item="Choice Band"))
    assert calculator_gaps_notice(state, calc, calc) is None


def test_slow_start_lasts_from_its_line_to_its_end_or_a_switch():
    log = ["|player|p1|Ana|", "|player|p2|Bob|", "|start", "|switch|p1a: Giga|Regigigas, L50|100/100", "|switch|p2a: Milo|Milotic, L50|100/100",
           "|-start|p1a: Giga|ability: Slow Start", "|turn|1", "|move|p1a: Giga|Body Slam|p2a: Milo", "|-end|p1a: Giga|Slow Start",
           "|move|p1a: Giga|Body Slam|p2a: Milo", "|-start|p1a: Giga|ability: Slow Start", "|switch|p1a: Clef|Clefable, L50|100/100",
           "|switch|p1a: Giga|Regigigas, L50|100/100", "|move|p1a: Giga|Body Slam|p2a: Milo", "|win|Bob"]
    outcome = ShowdownReplayParser().parse({"formatid": "gen9championsvgc2026regmd", "log": "\n".join(log)}).outcome
    states = [event.state.mon("p1", "Regigigas") for event in outcome.events if event.kind == "move"]
    assert [state.slow_start for state in states] == [True, False, False]
    payload = SmogonCalcAdapter._mon_payload(PokemonSet(species="Regigigas", slow_start=True))
    assert payload["slowStart"] is True and "slowStart" not in SmogonCalcAdapter._mon_payload(PokemonSet(species="Regigigas"))


def test_a_known_game_has_no_notice(calc):
    assert calculator_gaps_notice(_state(PokemonSet(species="Garchomp", item="Life Orb")), calc, calc) is None


def test_an_item_of_a_newer_regulation_does_not_exist_in_an_older_game():
    """The calculator has one item list for every regulation, so it cannot say this."""
    older, newer = "gen9championsvgc2026regmc", "gen9championsvgc2026regmdbo3"
    assert not item_exists(older, "Choice Band") and not item_exists("gen9championsvgc2026regmb", "assaultvest")
    assert item_exists(older, "Life Orb") and item_exists(newer, "Choice Band") and item_exists("gen9championsvgc2026regme", "Choice Band")
