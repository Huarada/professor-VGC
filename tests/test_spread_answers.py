"""The fewest stat points a Pokemon needs to survive an attack, and to be faster than another (ADR-154)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from scripts.spread_audit import audit_spread
from src.domain.lookups import Lookup, LookupKind
from src.domain.models import CalcRequest, DamageResult, MetaContext, PokemonMetaSummary, SpeedComparison, StatSpread
from src.services.lookup_answers import LookupAnswers
from src.services.lookup_questions import parse_lookup
from tests.conftest import FakeCalcEngine, FakeDex, FakeLLM, fake_move_info
from tests.test_lookups import _run, _state

_ASKED = (("", "Garchomp"), ("", "Pelipper"))


@pytest.mark.parametrize(("question", "pokemon", "survive", "outspeed", "move"), [
    ("How much bulk does Garchomp need to survive Pelipper?", _ASKED, True, False, ""),
    ("How much HP does Garchomp need to live a hit from Bob's Pelipper?", (("", "Garchomp"), ("p2", "Pelipper")), True, False, ""),
    ("What EVs does Garchomp need to survive Pelipper's Hurricane?", _ASKED, True, False, "Hurricane"),
    ("What EVs let Garchomp survive a hit from Pelipper and still outspeed something?", _ASKED, True, True, ""),
    ("What EVs let Garchomp survive Pelipper's strongest attack and still outspeed it?", (*_ASKED, ("", "Pelipper")), True, True, ""),
    ("What spread do I need on Garchomp to survive Pelipper and outspeed Rotom-Wash?", (*_ASKED, ("", "Rotom-Wash")), True, True, ""),
    ("How should I EV Garchomp to survive Pelipper?", _ASKED, True, False, ""),
    ("How many stat points does Garchomp need to outspeed Pelipper?", _ASKED, False, True, ""),
    ("How much speed does Garchomp need to outspeed Pelipper?", _ASKED, False, True, ""),
    ("Can Garchomp be trained to survive Pelipper?", _ASKED, True, False, ""),
    ("What spread does Garchomp need to live a Pelipper hit?", _ASKED, True, False, ""),
    ("How bulky does Garchomp need to be to survive Pelipper?", _ASKED, True, False, ""),
    ("How do I make Garchomp survive Pelipper's strongest attack?", _ASKED, True, False, ""),
    ("What's the minimum bulk for Garchomp to survive Pelipper?", _ASKED, True, False, ""),
    ("How many EVs in HP and Def does Garchomp need to survive Pelipper?", _ASKED, True, False, ""),
    ("What EVs does Garchomp need to not get OHKOed by Pelipper?", _ASKED, True, False, ""),
    ("EV spread for Garchomp to survive Pelipper", _ASKED, True, False, ""),
    ("What EVs do I need to outspeed Pelipper with Garchomp?", _ASKED, False, True, ""),
    ("How fast does Garchomp need to be to outspeed Pelipper?", _ASKED, False, True, ""),
    ("How much investment does Garchomp need to tank a Pelipper Hurricane?", _ASKED, True, False, "Hurricane"),
    ("What do I need to EV Garchomp to live Hurricane from Pelipper?", _ASKED, True, False, "Hurricane"),
    ("What's the least bulk Garchomp needs to survive Pelipper?", _ASKED, True, False, ""),
    ("How do I EV Garchomp to outspeed Pelipper and still survive a hit?", (*_ASKED, ("", "Pelipper")), True, True, ""),
    ("Is there a spread for Garchomp to survive Pelipper?", _ASKED, True, False, ""),
    ("Can you give me an EV spread so Garchomp survives Pelipper?", _ASKED, True, False, ""),
    ("What amount of speed lets Garchomp move before Pelipper?", _ASKED, False, True, "")])
def test_which_questions_ask_for_a_spread(question: str, pokemon: tuple[tuple[str, str], ...], survive: bool, outspeed: bool, move: str) -> None:
    lookup = parse_lookup(question, _state(), ["Rotom-Wash"], [])
    assert lookup == Lookup(kind=LookupKind.SPREAD, pokemon=pokemon, survive=survive, outspeed=outspeed, move=move)


@pytest.mark.parametrize("question", [
    "Can Garchomp survive a hit from Pelipper?", "What EVs does Garchomp usually run?", "How much damage does Pelipper do to Garchomp?",
    "What EVs let Garchomp survive Pelipper in Trick Room?", "How much bulk does Garchomp need to survive two hits from Pelipper?",
    "Can Garchomp survive Pelipper with max HP?", "How fast does Garchomp need to be to outspeed Pelipper in Tailwind?", "What EVs do I need to outspeed Pelipper with Garchomp in Trick Room?",
    "How do I make Garchomp survive Pelipper after Intimidate?", "How much bulk does Garchomp need to survive Pelipper at 50% HP?",
    "What item does Garchomp need to survive Pelipper?", "What EVs does Garchomp need to survive Pelipper and Sableye?",
    "How much bulk does Garchomp need to survive a critical hit from Pelipper?", "What EVs does Garchomp need to survive Pelipper's Hurricane in Tailwind?"])
def test_other_questions_are_not_about_a_spread(question: str) -> None:
    lookup = parse_lookup(question, _state(), [], [])
    assert lookup is None or lookup.kind is not LookupKind.SPREAD


class _Points(FakeCalcEngine):
    """Each HP point takes 1% off the hit and each Sp. Def point 2%; Defense does nothing. Speed is 100 plus the points."""

    def __init__(self, top: float = 130.0, rival: int = 110) -> None:
        self.top, self.rival, self.calls = top, rival, 0

    def calculate(self, request: CalcRequest) -> DamageResult:
        self.calls += 1
        evs = request.defender.evs or StatSpread()
        most = self.top - evs.hp / 8 - evs.spd / 4
        return DamageResult(attacker=request.attacker.species, defender=request.defender.species, move=request.move, min_percent=most - 15, max_percent=most,
                            description=f"{request.move}: {most:g}%")

    def compare_speed(self, request: CalcRequest) -> SpeedComparison:
        mine = 100 + (request.attacker.evs or StatSpread()).spe // 8
        return SpeedComparison(faster="", slower="", faster_speed=max(mine, self.rival), slower_speed=min(mine, self.rival), is_tie=mine == self.rival,
                               attacker_first=None if mine == self.rival else mine > self.rival)


_USUAL = MetaContext(pokemon_stats={
    "Garchomp": PokemonMetaSummary(top_spread_nature="Jolly", top_spread_evs=StatSpread(hp=16, atk=256, spe=256)),
    "Pelipper": PokemonMetaSummary(top_moves={"hurricane": 0.9}, top_spread_nature="Modest", top_spread_evs=StatSpread(spa=256))})


def _ask(engine: FakeCalcEngine, *third: tuple[str, str], survive: bool = True, outspeed: bool = False, move: str = "") -> str:
    lookup = Lookup(kind=LookupKind.SPREAD, pokemon=(*_ASKED, *third), survive=survive, outspeed=outspeed, move=move)
    return LookupAnswers(engine, FakeDex(), 0).answer(lookup, _state(), _USUAL)


def test_it_finds_the_fewest_points_that_survive_every_roll() -> None:
    engine = _Points()
    said = _ask(engine)
    assert said.startswith("### What Ana's Garchomp needs to survive Bob's Pelipper\n\n**1 HP and 15 Sp. Def points survive every roll of hurricane")
    assert "50 of the 66 points are left" in said and "does 84-99%" in said and engine.calls < 120
    assert "Its usual spread (2 HP, 32 Atk, 32 Spe) takes 113-128%: it does not survive." in said


def test_it_says_when_no_points_or_not_even_all_of_them_do_it() -> None:
    assert "**It survives every roll of hurricane with no points in bulk.**" in _ask(_Points(top=90.0))
    assert "**No spread survives every roll of hurricane.**" in _ask(_Points(top=250.0))


def test_a_stat_that_needs_no_points_and_the_raw_name_of_an_item_are_not_shown() -> None:
    """A browser showed "0 HP and 10 Def points" and "holding focussash"."""
    class NoHp(_Points):
        def calculate(self, request: CalcRequest) -> DamageResult:
            most = 130 - (request.defender.evs or StatSpread()).spd / 4
            return super().calculate(request).model_copy(update={"min_percent": most - 15, "max_percent": most})
    held = _USUAL.pokemon_stats["Garchomp"].model_copy(update={"top_items": {"focussash": 0.9}})
    lookup = Lookup(kind=LookupKind.SPREAD, pokemon=_ASKED, survive=True)
    said = LookupAnswers(NoHp(), FakeDex(), 0).answer(lookup, _state(), _USUAL.model_copy(update={"pokemon_stats": {**_USUAL.pokemon_stats, "Garchomp": held}}))
    assert "**16 Sp. Def points survive every roll of hurricane.**" in said and "holding Focus Sash" in said
    assert audit_spread(said) == [] and audit_spread(said.replace("50 of the 66", "49 of the 66"))


def test_speed_is_added_to_the_bulk() -> None:
    said = _ask(_Points(), ("", "Pelipper"), outspeed=True)
    assert "11 Spe points move first against Bob's Pelipper (111 against 110)" in said and "39 of the 66 points are left" in said
    slow = _ask(_Points(rival=200), ("", "Pelipper"), outspeed=True)
    assert "Not even 32 Spe points move first against Bob's Pelipper" in slow
    both = _ask(_Points(top=180.0, rival=131), ("", "Pelipper"), outspeed=True)
    assert "more than the 66 a Pokemon has, so it cannot do both" in both


def test_something_to_outspeed_lists_who_the_points_left_are_enough_for() -> None:
    assert "With 32 of the points left in Spe it moves first against Pelipper and Sableye." in _ask(_Points(), outspeed=True)


def test_speed_alone() -> None:
    said = _ask(_Points(), survive=False, outspeed=True)
    assert said.startswith("### What Ana's Garchomp needs to outspeed Bob's Pelipper\n\n**11 Spe points move first") and "HP" not in said.split("*How")[0]


def test_no_speed_points_needed_is_said_in_words() -> None:
    assert "It moves first against Bob's Pelipper with no points in Spe (100 against 90)" in _ask(_Points(rival=90), survive=False, outspeed=True)


def test_an_unknown_move_is_named() -> None:
    class Unknown(_Points):
        def calculate(self, request: CalcRequest) -> DamageResult:
            result = super().calculate(request)
            return result.model_copy(update={"max_percent": 0.0, "min_percent": 0.0})
    assert "Splash does no damage to Ana's Garchomp" in _ask(Unknown(), move="Splash")


def test_words_that_are_not_a_move_are_not_answered_as_one(sample_chaos_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """"Hurricane twice" and "holding Life Orb" were read as the name of the attack."""
    monkeypatch.setattr(FakeCalcEngine, "move_info", lambda _self, _gen, move: fake_move_info(move).model_copy(update={"known": move == "Hurricane"}))
    known, unknown = (FakeLLM(json.dumps({"focus_species": [], "matchups": []}), "Some advice.") for _ in range(2))
    _run(sample_chaos_path, "What EVs does Garchomp need to survive Pelipper's Hurricane?", known, dex=FakeDex())
    _run(sample_chaos_path, "What EVs does Garchomp need to survive Pelipper's Hurricane twice?", unknown, dex=FakeDex())
    assert known.calls == [] and unknown.calls


def test_an_attacker_whose_known_attacks_do_nothing_needs_no_points() -> None:
    """It said that the app found no attack, though Psychic into a Dark type is a known 0%."""
    class Immune(_Points):
        def calculate(self, request: CalcRequest) -> DamageResult:
            return super().calculate(request).model_copy(update={"max_percent": 0.0, "min_percent": 0.0})
    assert "hurricane does no damage to Ana's Garchomp by the engine, so it needs no points to survive it." in _ask(Immune())


def test_the_audit_recalculates_the_points() -> None:
    said = _ask(_Points(), ("", "Pelipper"), outspeed=True)
    assert audit_spread(said) == []
    for wrong in (said.replace("39 of the 66", "40 of the 66"), said.replace("does 84-99%", "does 86-101%"), said.replace("(111 against 110)", "(109 against 110)")):
        assert audit_spread(wrong), wrong
