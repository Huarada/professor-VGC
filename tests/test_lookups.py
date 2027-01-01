"""Lookup questions are answered by code from the log, the engine and the usage data (ADR-105)."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import pytest

from scripts.battle_log import read_battle
from scripts.lookup_audit import audit_lookup
from scripts.review_selection import BY_KEY, Asked, sash_reference
from scripts.testbench_corpus import load_cases
from src.adapters.memory.conversation_memory import InMemoryConversationMemory
from src.adapters.parsers.showdown_parser import ShowdownReplayParser
from src.domain.lookups import Lookup, LookupKind
from src.domain.models import (
    AnalysisRequest,
    CalcRequest,
    DamageResult,
    GameState,
    MetaContext,
    PokemonMetaSummary,
    PokemonSet,
    SpeedComparison,
)
from src.domain.names import to_id
from src.services.analysis_service import AnalysisService
from src.services.explanation import FREE_TEXT_NOTICE
from src.services.matchup_evaluator import usage_of
from src.services.lookup_answers import saved_by,  LookupAnswers
from src.services.lookup_questions import parse_lookup
from src.services.selection_service import LLMSelectionService
from tests.conftest import PROMPTS, FakeCalcEngine, FakeDex, FakeLLM, build_evidence, noticed

_FORMAT = "gen9championsvgc2026regmb"
_ITEMS = FakeDex().dex_names(9, "items")


def _log(*turns: str) -> str:
    return "\n".join([
        "|player|p1|Ana|", "|player|p2|Bob|", "|start", "|switch|p1a: Garchomp|Garchomp, L50|100/100",
        "|switch|p1b: Sableye|Sableye, L50|100/100", "|switch|p2a: Pelipper|Pelipper, L50|100/100",
        "|switch|p2b: Sableye|Sableye, L50|100/100", "|turn|1", *turns, "|win|Bob"])


def _state(*turns: str) -> GameState:
    return ShowdownReplayParser().parse({"formatid": _FORMAT, "log": _log(*turns)})


class _Engine(FakeCalcEngine):
    """Damage by (attacker, move); Life Orb adds 10 points and a held Berry halves the damage taken."""

    def __init__(self, damage: dict[tuple[str, str], tuple[float, float]] | None = None, *, first: str = "Garchomp") -> None:
        self.damage, self.first, self.requests = damage or {}, first, list[CalcRequest]()

    def calculate(self, request: CalcRequest) -> DamageResult:
        self.requests.append(request)
        low, high = self.damage.get((request.attacker.species, request.move), (30.0, 40.0))
        extra = 10.0 if request.attacker.item == "Life Orb" else 0.0
        half = 0.5 if (request.defender.item or "").lower().endswith("berry") else 1.0
        ko = "guaranteed OHKO" if low >= 100 else ""
        return DamageResult(attacker=request.attacker.species, defender=request.defender.species, move=request.move,
                            min_percent=(low + extra) * half, max_percent=(high + extra) * half, ko_chance_text=ko,
                            description=f"{request.move} vs. {request.defender.item or ''}")

    def compare_speed(self, request: CalcRequest) -> SpeedComparison:
        self.requests.append(request)
        first = request.attacker.species == self.first or request.attacker.item == "Choice Scarf"
        return SpeedComparison(faster="", slower="", faster_speed=120, slower_speed=60, attacker_first=first)


def _answer(lookup: Lookup, state: GameState, engine: FakeCalcEngine | None = None, meta: MetaContext | None = None) -> str:
    return LookupAnswers(engine or _Engine(), FakeDex(), 0).answer(lookup, state, meta or MetaContext())


def _item(item: str, *turns: str, who: tuple[str, str] = ("p1", "Garchomp"), **kwargs: Any) -> str:
    return _answer(Lookup(kind=LookupKind.ITEM, pokemon=(who,), item=item), _state(*turns), **kwargs)


# -- which questions are lookups ----------------------------------------------------------


@pytest.mark.parametrize(("question", "expected"), [
    ("What if Garchomp had held a Focus Sash?", (LookupKind.ITEM, (("", "Garchomp"),), "Focus Sash")),
    ("what if Ana's garchomp held life orb instead", (LookupKind.ITEM, (("p1", "Garchomp"),), "Life Orb")),
    ("What would have happened if my Pelipper had a Choice Band?", (LookupKind.ITEM, (("", "Pelipper"),), "Choice Band")),
    ("Does Garchomp beat Bob's Pelipper one on one?", (LookupKind.MATCHUP, (("", "Garchomp"), ("p2", "Pelipper")), "")),
    ("Can Garchomp win against Rotom-Wash?", (LookupKind.MATCHUP, (("", "Garchomp"), ("", "Rotom-Wash")), "")),
    ("Does Garchomp outspeed Pelipper?", (LookupKind.MATCHUP, (("", "Garchomp"), ("", "Pelipper")), "")),
    ("Is Ana's Garchomp faster than Pelipper?", (LookupKind.MATCHUP, (("p1", "Garchomp"), ("", "Pelipper")), "")),
    ("How much damage does Garchomp do to Pelipper?", (LookupKind.MATCHUP, (("", "Garchomp"), ("", "Pelipper")), "")),
    ("Which items does Rotom-Wash usually run in this metagame?", (LookupKind.USAGE, (("", "Rotom-Wash"),), "")),
    ("Which item and moveset would help Ana's Garchomp most?", (LookupKind.USAGE, (("p1", "Garchomp"),), "")),
    ("What are the most common moves for Garchomp?", (LookupKind.USAGE, (("", "Garchomp"),), "")),
    ("Which item is most used on Garchomp?", (LookupKind.USAGE, (("", "Garchomp"),), "")),
])
def test_a_fully_understood_question_is_a_lookup(question: str, expected: tuple[Any, ...]) -> None:
    lookup = parse_lookup(question, _state(), ["Rotom-Wash"], _ITEMS)
    assert lookup is not None and (lookup.kind, lookup.pokemon, lookup.item) == expected


@pytest.mark.parametrize("question", [
    "Does Garchomp beat Pelipper with Tailwind up?", "Does Garchomp with Life Orb beat Pelipper?",
    "Does Garchomp beat Pelipper and Sableye?", "Does Garchomp outspeed Pelipper in Trick Room?",
    "How much damage would Rock Slide do to Pelipper?",
    "What if Garchomp had held a Focus Sash and used Protect?", "What if they held other items?",
    "What if Garchomp had used Protect?", "What if Garchomp had held a Leek Sword?",
    "Which items does Garchomp usually run against rain?", "Which teammates does Garchomp usually have?",
    "Which team styles are strongest in this metagame?", "Does Farfetchd beat Garchomp?", "",
])
def test_a_question_with_any_other_condition_is_not_a_lookup(question: str) -> None:
    assert parse_lookup(question, _state(), [], _ITEMS) is None


def test_a_mirror_asks_for_the_player_only_when_it_matters() -> None:
    for kind, pokemon in ((LookupKind.ITEM, (("", "Sableye"),)), (LookupKind.MATCHUP, (("", "Sableye"), ("", "Garchomp")))):
        assert "Both Ana and Bob have Sableye" in _answer(Lookup(kind=kind, pokemon=pokemon, item="Life Orb"), _state())
    meta = MetaContext(pokemon_stats={"Sableye": PokemonMetaSummary(top_items={"lifeorb": 0.5}, source="fmt@0")})
    usage = _answer(Lookup(kind=LookupKind.USAGE, pokemon=(("", "Sableye"),)), _state(), meta=meta)
    assert "Life Orb 50.0%" in usage and "**Ana's Sableye in this game:**" in usage and "**Bob's Sableye in this game:**" in usage
    assert _answer(Lookup(kind=LookupKind.USAGE, pokemon=(("p2", "Garchomp"),)), _state()) == "Bob does not have Garchomp in this game."


# -- another item -----------------------------------------------------------------------------


@pytest.mark.parametrize(("turns", "expected"), [
    (["|move|p2a: Pelipper|Hurricane|p1a: Garchomp", "|-damage|p1a: Garchomp|0 fnt", "|faint|p1a: Garchomp"],
     "knocked it out on turn 1 from full HP. Unless something had removed or blocked the Sash, it would have left Garchomp at 1 HP"),
    (["|move|p2a: Pelipper|Hurricane|p1a: Garchomp", "|-damage|p1a: Garchomp|28/100",
      "|move|p2b: Sableye|Foul Play|p1a: Garchomp", "|-damage|p1a: Garchomp|0 fnt", "|faint|p1a: Garchomp"],
     "Sableye's Foul Play knocked it out on turn 1, when it had 28% HP. The Sash would not have prevented that knockout."),
    (["|move|p2a: Pelipper|Triple Axel|p1a: Garchomp", "|-damage|p1a: Garchomp|40/100", "|-damage|p1a: Garchomp|0 fnt",
      "|-hitcount|p1a: Garchomp|2", "|faint|p1a: Garchomp"], "that move hit 2 times"),
    (["|-damage|p1a: Garchomp|0 fnt|[from] psn", "|faint|p1a: Garchomp"], "not from a move's direct damage"),
    ([], "never fainted"),
    (["|-enditem|p1a: Garchomp|Focus Sash"], "already held Focus Sash"),
    (["|detailschange|p1a: Garchomp|Garchomp-Mega, L50", "|-mega|p1a: Garchomp|Garchomp|Garchompite"], "needs its Mega Stone"),
])
def test_a_focus_sash_only_helps_from_full_hp(turns: list[str], expected: str) -> None:
    assert expected in _item("Focus Sash", *turns)


_EARTHQUAKE = ["|move|p1a: Garchomp|Earthquake|p2a: Pelipper", "|-damage|p2a: Pelipper|60/100"]
_HIT_BY = ["|move|p2a: Pelipper|Hurricane|p1a: Garchomp", "|-damage|p1a: Garchomp|60/100"]


def test_a_mega_copied_with_transform_needs_no_stone() -> None:
    turns = ["|-transform|p1a: Garchomp|p2a: Pelipper", "|detailschange|p1a: Garchomp|Scrafty-Mega, L50"]
    assert "Mega Stone" not in _item("Focus Sash", *turns)
    for forme in ("Garchomp-Mega-Z", "Garchomp-M-Mega"):
        assert "Mega Stone" in _item("Focus Sash", f"|detailschange|p1a: Garchomp|{forme}, L50")


def test_another_item_changes_one_action_at_a_time() -> None:
    answer = _item("Life Orb", *_EARTHQUAKE, *_HIT_BY)
    assert "Turn 1: Ana's Garchomp's Earthquake into Bob's Pelipper, with Pelipper at 100% HP: 30-40% (no KO) would become 40-50%" in answer
    assert "Hurricane" not in answer  # Life Orb does not change the damage its holder takes
    assert "does not say who would have won" in answer


def test_an_assumed_item_is_never_compared_with_the_new_one() -> None:
    """An assumed Berry halved the hit, so any other item seemed to double the damage taken."""
    berry = MetaContext(pokemon_stats={"Garchomp": PokemonMetaSummary(top_items={"occaberry": 0.9}),
                                       "Pelipper": PokemonMetaSummary(top_items={"occaberry": 0.9})})
    assert "Hurricane" not in _item("Life Orb", *_HIT_BY, meta=berry)
    assert "30-40%" in _item("Life Orb", *_EARTHQUAKE, meta=berry)  # nor does the other side get an assumed Berry
    shown = ["|-enditem|p1a: Garchomp|Occa Berry|[eat]"]  # eaten later: it held the Berry when it was hit
    assert "Hurricane into Ana's Garchomp, with Garchomp at 100% HP: 15-20%" in _item("Life Orb", *_HIT_BY, *shown)


def test_choice_scarf_shows_what_it_would_have_blocked_and_outsped() -> None:
    answer = _item("Choice Scarf", *_EARTHQUAKE, "|turn|2", "|move|p1a: Garchomp|Protect|p1a: Garchomp",
                   engine=_Engine(first="Pelipper"))
    assert "Turn 2: it used Protect, after Earthquake." in answer
    assert "it would go from acting after to acting before Bob's Pelipper" in answer
    switched = ["|switch|p1a: Dragonite|Dragonite, L50|100/100", "|turn|3", "|switch|p1a: Garchomp|Garchomp, L50|100/100",
                "|turn|4", "|move|p1a: Garchomp|Protect|p1a: Garchomp"]
    assert "Moves it could not have chosen" not in _item("Choice Scarf", *_EARTHQUAKE, "|turn|2", *switched)


def test_items_the_app_cannot_work_out_are_named() -> None:
    assert "does not have Choice Band" in _item("Choice Band", *_EARTHQUAKE)
    assert "cannot say what would have changed" in _item("Sitrus Berry", *_EARTHQUAKE)
    assert "has no recorded battle" in _item("Life Orb", who=("", "Dragonite"))


# -- one on one ------------------------------------------------------------------------------------


def _matchup(engine: _Engine, meta: MetaContext | None = None, *turns: str) -> str:
    shown = [*_EARTHQUAKE, *_HIT_BY, *turns]
    return _answer(Lookup(kind=LookupKind.MATCHUP, pokemon=(("p1", "Garchomp"), ("p2", "Pelipper"))), _state(*shown), engine, meta)


_HITS = {("Garchomp", "Earthquake"): (50.0, 60.0), ("Pelipper", "Hydro Pump"): (34.0, 40.0)}
_HYDRO = ["|move|p2a: Pelipper|Hydro Pump|p1a: Garchomp", "|-damage|p1a: Garchomp|20/100"]


_ONE_HIT = {**_HITS, ("Garchomp", "Earthquake"): (110.0, 130.0)}
_WINS = "Ana's Garchomp wins if its first hit lands"


def test_only_a_sure_knockout_by_the_faster_one_names_a_winner() -> None:
    assert _WINS in _matchup(_Engine(_ONE_HIT), None, *_HYDRO)
    slower = _matchup(_Engine(_ONE_HIT, first="Pelipper"), None, *_HYDRO)
    assert "wins" not in slower and "Ana's Garchomp is ahead" in slower
    almost = _matchup(_Engine({**_HITS, ("Garchomp", "Earthquake"): (99.0, 130.0)}), None, *_HYDRO)
    assert "wins" not in almost and "Ana's Garchomp is ahead" in almost


def test_a_longer_exchange_never_names_a_winner() -> None:
    """Snarl lowers the next hit and Speed Boost can change who moves first, so a hit count cannot settle it."""
    answer = _matchup(_Engine(_HITS), None, *_HYDRO)  # 2 hits against 3, and it moves first
    assert "wins" not in answer and "Ana's Garchomp is ahead, but effects during a longer exchange" in answer


@pytest.mark.parametrize("stats", [
    PokemonMetaSummary(top_items={"focussash": 0.9}), PokemonMetaSummary(top_items={"occaberry": 0.9}),
    PokemonMetaSummary(top_abilities={"sturdy": 0.9}), PokemonMetaSummary(top_abilities={"intimidate": 0.9}),
    PokemonMetaSummary(top_abilities={"prankster": 0.9}), PokemonMetaSummary(top_moves={"suckerpunch": 0.9}),
])
def test_anything_that_can_stop_the_knockout_means_no_winner(stats: PokemonMetaSummary) -> None:
    meta = MetaContext(pokemon_stats={"Pelipper": stats})
    engine = _Engine({**_ONE_HIT, ("Garchomp", "Earthquake"): (220.0, 260.0)})  # still a knockout through a Berry
    answer = _matchup(engine, meta, *_HYDRO)
    assert "wins" not in answer and "can change that. These numbers do not settle" in answer


def _abilities(garchomp: str, pelipper: str) -> MetaContext:
    return MetaContext(pokemon_stats={"Garchomp": PokemonMetaSummary(top_abilities={garchomp: 0.9}),
                                      "Pelipper": PokemonMetaSummary(top_abilities={pelipper: 0.9})})


@pytest.mark.parametrize("garchomp, pelipper, weather", [
    ("roughskin", "drizzle", "Rain"), ("drought", "keeneye", "Sun"), ("sandstream", "keeneye", "Sand"), ("roughskin", "snowwarning", "Snow"),
    ("drizzle", "drizzle", "Rain"), ("roughskin", "keeneye", ""),
    ("drought", "drizzle", ""),  # the log shows neither weather while both were on the field
    ("cloudnine", "drizzle", ""), ("roughskin", "sandspit", "")])
def test_a_one_on_one_has_the_weather_its_own_pokemon_bring(garchomp: str, pelipper: str, weather: str) -> None:
    """Without it, Pelipper's Weather Ball was a 50 BP Normal move and it "lost" to Incineroar (ADR-150)."""
    engine = _Engine(_HITS)
    _matchup(engine, _abilities(garchomp, pelipper), *_HYDRO)
    assert {request.attacker.species for request in engine.requests} == {"Garchomp", "Pelipper"}
    assert {request.field.weather for request in engine.requests} == {weather}  # both damages and the speed


def test_the_answer_says_which_weather_it_used() -> None:
    assert "at full HP, in rain from Drizzle that is assumed to stay, with no terrain" in _matchup(_Engine(_HITS), _abilities("roughskin", "drizzle"))
    assert "at full HP with no weather, terrain" in _matchup(_Engine(_HITS), _abilities("roughskin", "keeneye"))
    assert "at full HP with no weather (each one brings a different one, and neither was up at a move with both on the field), terrain" in _matchup(_Engine(_HITS), _abilities("drought", "drizzle"))


_SUN, _RAIN = "|-weather|SunnyDay|[from] ability: Drought|[of] p1a: Garchomp", "|-weather|RainDance|[from] ability: Drizzle|[of] p2a: Pelipper"
_ENDED = "|-weather|none"
_LEAVES = "|switch|p1a: Ditto|Ditto, L50|100/100"


@pytest.mark.parametrize("turns, weather", [
    ([_SUN, *_HYDRO, _RAIN, *_HYDRO], "Rain"), ([_RAIN, *_HYDRO, _SUN, *_HYDRO], "Sun"),
    ([_SUN, *_HYDRO, _ENDED, *_HYDRO], "Sun"),  # it ended, and nothing replaced it
    ([_SUN, *_HYDRO, "|-weather|Sandstorm", *_HYDRO], "Sun"),  # weather that neither of the two brings
    ([_SUN, *_HYDRO, _LEAVES, _RAIN, "|move|p2a: Pelipper|Hydro Pump|p1a: Ditto"], "Sun")])  # rain came after they were apart
def test_two_different_weathers_are_settled_by_the_last_one_the_log_shows(turns: list[str], weather: str) -> None:
    engine = _Engine(_HITS)
    answer = _matchup(engine, _abilities("drought", "drizzle"), *turns)
    assert {request.field.weather for request in engine.requests} == {weather}
    ability = {"Rain": "Drizzle", "Sun": "Drought"}[weather]
    assert (f"in {weather.lower()} from {ability} that is assumed to stay (each one brings a different weather, and this is the one "
            "that was up at the last move with both on the field), with no terrain") in answer


def test_a_weather_that_was_calculated_does_not_leave_the_winner_open() -> None:
    assert _WINS in _matchup(_Engine(_ONE_HIT), _abilities("roughskin", "drizzle"), *_HYDRO)
    assert "wins" not in _matchup(_Engine(_ONE_HIT), _abilities("drought", "drizzle"), *_HYDRO)


def _held(item: str = "", ability: str = "", move: str = "") -> MetaContext:
    return MetaContext(pokemon_stats={"Garchomp": PokemonMetaSummary(top_abilities={move or "roughskin": 0.9}), "Pelipper": PokemonMetaSummary(
        top_items={item: 0.9} if item else {}, top_abilities={ability: 0.9} if ability else {})})


_SASH = "|-enditem|p2a: Pelipper|Focus Sash"
_TWO_KNOCKOUTS = {**_ONE_HIT, ("Pelipper", "Hydro Pump"): (110.0, 130.0)}


def test_a_focus_sash_that_is_only_the_usual_item_leaves_the_result_open() -> None:
    """Guessed Sashes that changed the winner were wrong about 9 of 11 knockouts in stored games (ADR-151)."""
    answer = _matchup(_Engine(_TWO_KNOCKOUTS), _held("focussash"), *_HYDRO)
    assert "does 110-130%. It needs 1 to 2 hits, because a likely Focus Sash stops a knockout from full HP." in answer
    assert "ahead" not in answer and "wins" not in answer


@pytest.mark.parametrize("meta, turns, name", [(_held(), [_SASH], "Focus Sash"), (_held(ability="sturdy"), [], "Sturdy")])
def test_a_knockout_from_full_hp_takes_one_more_hit_through_a_focus_sash_or_sturdy(meta: MetaContext, turns: list[str], name: str) -> None:
    answer = _matchup(_Engine(_TWO_KNOCKOUTS), meta, *_HYDRO, *turns)
    assert f"does 110-130%. It needs 2 hits, because {name} stops a knockout from full HP." in answer
    assert "Bob's Pelipper is ahead" in answer  # it takes the hit and knocks out Garchomp in one


def test_the_extra_hit_is_only_for_a_knockout_in_one() -> None:
    assert "It needs 2 hits. " in _matchup(_Engine(_HITS), None, *_HYDRO, _SASH)
    assert "It needs 2 hits, because" in _matchup(_Engine({**_HITS, ("Garchomp", "Earthquake"): (90.0, 107.0)}), None, *_HYDRO, _SASH)
    assert "It needs 1 hit. " in _matchup(_Engine(_ONE_HIT), _held(ability="sturdy", move="moldbreaker"), *_HYDRO)


def test_a_move_that_hits_several_times_goes_through_a_focus_sash() -> None:
    class Several(_Engine):
        def calculate(self, request: CalcRequest) -> DamageResult:
            return super().calculate(request).model_copy(update={"description": f"{request.move} (2 hits) vs. x"})

    assert "It needs 1 hit. " in _matchup(Several(_ONE_HIT), None, *_HYDRO, _SASH)


def _hits(damage: tuple[float, float], item: str, *, guess: bool = False, move: str = "Earthquake", ability: str = "") -> tuple[tuple[float, float], str]:
    result = DamageResult(attacker="A", defender="B", move=move, min_percent=damage[0], max_percent=damage[1], description="")
    saved = saved_by(result, PokemonSet(species="A", ability=ability or None), PokemonSet(species="B", item=item, item_is_guess=guess))
    return LookupAnswers.hit_count(result, saved), saved


@pytest.mark.parametrize(("damage", "item", "hits"), [
    ((55.0, 60.0), "Sitrus Berry", (3, 3)),  # 45 left, heals to 70, 15 left; the high roll leaves 40, 65, 5
    ((62.5, 70.0), "Sitrus Berry", (2, 2)), ((40.0, 45.0), "Sitrus Berry", (3, 4)), ((30.0, 33.0), "Sitrus Berry", (4, 5)),
    ((100.0, 120.0), "Sitrus Berry", (1, 1)), ((50.0, 52.0), "Leftovers", (3, 3)), ((54.0, 60.0), "Leftovers", (2, 2)), ((5.0, 6.0), "Leftovers", (math.inf, math.inf))])
def test_healing_from_the_item_is_in_the_hit_count(damage: tuple[float, float], item: str, hits: tuple[float, float]) -> None:
    """Sitrus Berry heals 25% once at half HP or less, Leftovers 6.25% after each turn (ADR-156)."""
    exact = _healed_by_hand(damage, item)
    assert exact == hits and _hits(damage, item)[0] == hits


def _healed_by_hand(damage: tuple[float, float], item: str) -> tuple[float, float]:
    def count(hit: float) -> float:
        left, berry = 10_000, item == "Sitrus Berry"
        for number in range(1, 200):
            left -= round(hit * 100)
            if left <= 0:
                return number
            if berry and left <= 5_000:
                left, berry = left + 2_500, False
            left = min(10_000, left + 625) if item == "Leftovers" else left
        return math.inf
    return count(damage[1]), count(damage[0])


def test_a_healing_item_that_is_only_the_usual_one_widens_the_count() -> None:
    assert _hits((55.0, 58.0), "Sitrus Berry", guess=True) == ((2, 3), "a likely Sitrus Berry")
    assert _hits((62.5, 70.0), "Sitrus Berry", guess=True) == ((2, 2), "")  # it changes nothing, so it is not named


@pytest.mark.parametrize(("item", "move", "ability"), [
    ("Sitrus Berry", "Knock Off", ""), ("Leftovers", "Knock Off", ""), ("Sitrus Berry", "Bug Bite", ""), ("Leftovers", "Psychic Noise", ""), ("Sitrus Berry", "Earthquake", "Unnerve")])
def test_an_item_that_is_taken_or_blocked_does_not_heal(item: str, move: str, ability: str) -> None:
    assert _hits((50.0, 52.0), item, move=move, ability=ability) == ((2, 2), "")


def test_the_answer_says_that_the_item_heals() -> None:
    engine = _Engine({**_HITS, ("Garchomp", "Earthquake"): (100.0, 116.0)})  # the fake engine halves it for a Berry
    answer = _matchup(engine, None, *_HYDRO, "|-enditem|p2a: Pelipper|Sitrus Berry|[eat]")
    assert "does 50-58%. It needs 3 hits, because Sitrus Berry heals 25% once at half HP or less." in answer
    assert "counts Sitrus Berry, Leftovers" in answer


def test_a_mega_has_its_own_ability_and_not_the_one_it_had_before() -> None:
    """The log shows Unnerve, which stops a Berry, and then a Mega Evolution that loses it (ADR-156)."""
    class Mega(_Engine):
        def forme_ability(self, gen: int, species: str) -> str:
            return "Sand Force" if species == "Garchomp-Mega" else ""

    engine = Mega({**_HITS, ("Garchomp", "Earthquake"): (100.0, 116.0)})
    log = ["|-ability|p1a: Garchomp|Unnerve", *_HYDRO, "|-enditem|p2a: Pelipper|Sitrus Berry|[eat]"]
    evolves = ["|detailschange|p1a: Garchomp|Garchomp-Mega, L50", "|-mega|p1a: Garchomp|Garchomp|Garchompite"]
    assert "Sitrus Berry heals 25%" not in _matchup(engine, None, *log)
    assert "Sitrus Berry heals 25%" in _matchup(engine, None, *log, *evolves)


class _Drains(_Engine):
    """Garchomp has 200 HP and Pelipper 150; the description carries the damage, as the real engine's does."""

    def calculate(self, request: CalcRequest) -> DamageResult:
        found = super().calculate(request)
        full = 200 if request.defender.species == "Garchomp" else 150
        low, high = (round(full * share / 100) for share in (found.min_percent, found.max_percent))
        return found.model_copy(update={"description": f"{request.attacker.species} {request.move} vs. {request.defender.species}: {low}-{high} ({found.min_percent} - {found.max_percent}%)"})


_GOTCHA = {("Garchomp", "Earthquake"): (50.0, 52.0), ("Pelipper", "Matcha Gotcha"): (30.0, 36.0)}
_SIPS = ["|move|p2a: Pelipper|Matcha Gotcha|p1a: Garchomp", "|-damage|p1a: Garchomp|60/100"]


def test_a_move_that_drains_heals_its_user_each_turn(tmp_path: Path) -> None:
    """Matcha Gotcha gives back half the damage: 30-36 of 150 HP here, or 20-24% (ADR-156)."""
    answer = _matchup(_Drains(_GOTCHA), None, *_SIPS)
    assert "Earthquake (shown in this game) does 50-52%. It needs 3 hits, because Matcha Gotcha heals 20-24% each turn." in answer
    audit = audit_lookup(Asked(BY_KEY["matchup"], ""), read_battle(_log(*_EARTHQUAKE, *_HIT_BY, *_SIPS)), answer, tmp_path)
    assert audit.problems == [] and audit.unread == []
    for wrong in (answer.replace("needs 3 hits, because", "needs 2 hits, because"), answer.replace("heals 20-24%", "heals 40-48%"),
                  answer.replace("needs 3 hits, because Matcha Gotcha heals 20-24% each turn.", "needs 2 hits.")):
        assert wrong != answer and audit_lookup(Asked(BY_KEY["matchup"], ""), read_battle(_log(*_EARTHQUAKE, *_HIT_BY, *_SIPS)), wrong, tmp_path).problems, wrong
    assert "each turn" not in _matchup(_Drains({**_GOTCHA, ("Garchomp", "Earthquake"): (110.0, 120.0)}), None, *_SIPS)


_STATS = {"Garchomp": PokemonMetaSummary(top_moves={"dracometeor": 0.9, "dragonclaw": 0.9}),
          "Pelipper": PokemonMetaSummary(top_moves={"hurricane": 0.9, "weatherball": 0.9, "solarbeam": 0.9})}


def _best(damage: dict[tuple[str, str], tuple[float, float]], attacker: PokemonSet, defender: PokemonSet, weather: tuple[str, ...] = ()) -> str:
    found = LookupAnswers(_Engine(damage), FakeDex(), 0).best_move(attacker, defender, MetaContext(pokemon_stats=_STATS), 0, weather)
    return to_id(found[1].move) if found else ""


@pytest.mark.parametrize(("ability", "move"), [("drizzle", "hurricane"), ("drought", "solarbeam"), ("keeneye", "weatherball")])
def test_the_weather_a_pokemon_brings_makes_some_moves_reliable(ability: str, move: str) -> None:
    """Hurricane never misses in rain and Solar Beam needs no charge in sun (ADR-156)."""
    damage = {("Pelipper", "hurricane"): (80.0, 95.0), ("Pelipper", "solarbeam"): (85.0, 97.0), ("Pelipper", "weatherball"): (30.0, 35.0)}
    assert _best(damage, PokemonSet(species="Pelipper", ability=ability), PokemonSet(species="Garchomp")) == move


@pytest.mark.parametrize(("damage", "move"), [((101.0, 120.0), "dracometeor"), ((90.0, 107.0), "dragonclaw")])
def test_a_move_that_gets_weaker_counts_only_when_one_hit_is_enough(damage: tuple[float, float], move: str) -> None:
    hits = {("Garchomp", "dracometeor"): damage, ("Garchomp", "dragonclaw"): (55.0, 65.0)}
    assert _best(hits, PokemonSet(species="Garchomp"), PokemonSet(species="Pelipper")) == move


def test_a_move_that_depends_on_full_hp_is_never_a_sure_knockout() -> None:
    hits = {("Garchomp", "Eruption"): (120.0, 140.0), ("Garchomp", "dragonclaw"): (55.0, 65.0)}
    assert _best(hits, PokemonSet(species="Garchomp", moves=["Eruption"]), PokemonSet(species="Pelipper")) == "dragonclaw"


def test_head_smash_counts_without_recoil() -> None:
    hits = {("Garchomp", "Head Smash"): (70.0, 85.0), ("Garchomp", "dragonclaw"): (55.0, 65.0)}
    assert _best(hits, PokemonSet(species="Garchomp", moves=["Head Smash"], ability="Rock Head"), PokemonSet(species="Pelipper")) == "headsmash"
    assert _best(hits, PokemonSet(species="Garchomp", moves=["Head Smash"], ability="Flash Fire"), PokemonSet(species="Pelipper")) == "dragonclaw"


def test_a_mega_uses_the_moves_of_the_mega_s_own_sets() -> None:
    """Mega Raichu Y was compared with Thunderbolt, which only Raichu without its Mega runs (ADR-159)."""
    stats = {"Raichu": PokemonMetaSummary(top_moves={"thunderbolt": 0.5}), "Raichu-Mega-Y": PokemonMetaSummary(top_moves={"grassknot": 0.9})}
    answers = LookupAnswers(_Engine({("Raichu", "thunderbolt"): (90.0, 95.0)}), FakeDex(), 0)

    def best(known: dict[str, PokemonMetaSummary]) -> tuple[str, str] | None:
        found = answers.best_move(PokemonSet(species="Raichu", battle_formes=["Raichu-Mega-Y"]), PokemonSet(species="Pelipper"), MetaContext(pokemon_stats=known), 0)
        return (found[0], to_id(found[1].move)) if found else None

    assert best(stats) == ("on 90.0% of Raichu-Mega-Y sets", "grassknot")
    assert best({"Raichu": stats["Raichu"]}) == ("on 50.0% of Raichu sets", "thunderbolt")


@pytest.mark.parametrize(("species", "forme", "used"), [("Floette-Eternal", "Floette-Mega", "Floette-Mega"), ("Charizard", "Charizard-Mega-Y", "Charizard-Mega-Y"),
                                                       ("Meowstic", "Meowstic-M-Mega", "Meowstic-M-Mega"), ("Ditto", "Floette-Mega", "Ditto")])
def test_a_set_is_filled_from_the_entry_of_the_forme_it_had(species: str, forme: str, used: str) -> None:
    """Mega Floette, on 17% of teams, was filled from the few Floette-Eternal that never Mega Evolve; Ditto keeps its own."""
    stats = {name: PokemonMetaSummary(top_items={name: 0.9}) for name in (species, forme)}
    assert usage_of(PokemonSet(species=species, battle_formes=[forme]), MetaContext(pokemon_stats=stats)) == (used, stats[used])


@pytest.mark.parametrize(("mine", "theirs", "move"), [("No Guard", "", "Zap Cannon"), ("", "No Guard", "Zap Cannon"), ("Static", "", "Thunderbolt")])
def test_no_guard_makes_inaccurate_moves_reliable(mine: str, theirs: str, move: str) -> None:
    hits = {("Raichu", "Zap Cannon"): (80.0, 95.0), ("Raichu", "Thunderbolt"): (50.0, 60.0)}
    assert _best(hits, PokemonSet(species="Raichu", moves=["Zap Cannon", "Thunderbolt"], ability=mine), PokemonSet(species="Pelipper", ability=theirs)) == to_id(move)


@pytest.mark.parametrize(("garchomp", "pelipper", "terrain"), [
    ("grassysurge", "keeneye", "Grassy"), ("roughskin", "psychicsurge", "Psychic"), ("electricsurge", "keeneye", "Electric"), ("mistysurge", "keeneye", "Misty"),
    ("hadronengine", "keeneye", "Electric"), ("roughskin", "keeneye", ""), ("grassysurge", "psychicsurge", "")])
def test_a_one_on_one_has_the_terrain_its_own_pokemon_bring(garchomp: str, pelipper: str, terrain: str) -> None:
    """Rillaboom's Wood Hammer into Garchomp was calculated without Grassy Terrain, which Smogon gives as the reason to fear it (ADR-159)."""
    engine = _Engine(_HITS)
    _matchup(engine, _abilities(garchomp, pelipper), *_HYDRO)
    assert {request.field.terrain for request in engine.requests} == {terrain}


def test_two_different_terrains_are_settled_by_the_last_one_the_log_shows() -> None:
    engine = _Engine(_HITS)
    answer = _matchup(engine, _abilities("grassysurge", "psychicsurge"), "|-fieldstart|move: Psychic Terrain|[from] ability: Psychic Surge|[of] p2a: Pelipper", *_HYDRO)
    assert {request.field.terrain for request in engine.requests} == {"Psychic"}
    assert ("at full HP, in Psychic Terrain from Psychic Surge that is assumed to stay (each one brings a different terrain, and this is the one "
            "that was up at the last move with both on the field), with no weather, screens") in answer


def test_the_answer_says_which_weather_and_terrain_it_used(tmp_path: Path) -> None:
    answer = _matchup(_Engine(_HITS), _abilities("grassysurge", "drizzle"))
    assert "at full HP, in rain from Drizzle and Grassy Terrain from Grassy Surge that are assumed to stay, with no screens or other field effects" in answer
    assert "The healing of Grassy Terrain is not counted." in answer
    asked, battle = Asked(BY_KEY["matchup"], ""), read_battle(_log(*_EARTHQUAKE, *_HIT_BY))
    assert not [problem for problem in audit_lookup(asked, battle, answer, tmp_path).problems if "field" in problem]
    for wrong in (answer.replace("Grassy Terrain from Grassy Surge", "Psychic Terrain from Grassy Surge"), answer.replace("rain from Drizzle", "sun from Drizzle"),
                  answer.replace("in rain from Drizzle and Grassy Terrain from Grassy Surge that are", "in rain from Drizzle that is")
                  .replace("vs. ", "vs. Pelipper in Grassy Terrain ")):
        assert wrong != answer and [problem for problem in audit_lookup(asked, battle, wrong, tmp_path).problems if "field" in problem], wrong


def test_the_best_move_is_the_one_that_needs_the_fewest_hits() -> None:
    """Brave Bird does more damage than Dual Wingbeat, but only the second goes through a Focus Sash."""
    class Twice(_Engine):
        def calculate(self, request: CalcRequest) -> DamageResult:
            found = super().calculate(request)
            return found.model_copy(update={"description": "Dual Wingbeat (2 hits)"}) if to_id(request.move) == "dualwingbeat" else found

    engine = Twice({("Garchomp", "Brave Bird"): (150.0, 180.0), ("Garchomp", "Dual Wingbeat"): (110.0, 130.0)})
    mine = PokemonSet(species="Garchomp", moves=["Brave Bird", "Dual Wingbeat"])
    for item, move in (("Focus Sash", "dualwingbeat"), ("", "bravebird")):
        found = LookupAnswers(engine, FakeDex(), 0).best_move(mine, PokemonSet(species="Pelipper", item=item), MetaContext(), 0)
        assert found is not None and to_id(found[1].move) == move


def test_no_move_to_compare_does_not_mean_no_damage() -> None:
    answer = _matchup(_Engine(_HITS))  # Pelipper only showed Hurricane, which is below 80% accuracy
    assert "That does not mean it cannot do damage" in answer
    assert "wins" not in answer and "ahead" not in answer


def test_an_effect_that_only_works_once_gives_no_hit_count() -> None:
    sitrus = MetaContext(pokemon_stats={"Pelipper": PokemonMetaSummary(top_items={"Occa Berry": 0.9})})
    answer = _matchup(_Engine(_HITS), sitrus, *_HYDRO)
    assert "There is no hit count" in answer and "ahead" not in answer


def test_only_shown_or_common_reliable_moves_are_compared() -> None:
    usage = MetaContext(pokemon_stats={"Pelipper": PokemonMetaSummary(
        top_moves={"Knock Off": 0.9, "Weather Ball": 0.45, "Wave Crash": 0.1})})
    engine = _Engine({("Pelipper", "Knock Off"): (90, 95), ("Pelipper", "Wave Crash"): (90, 95),
                      ("Pelipper", "Weather Ball"): (50, 55)})
    assert "Weather Ball (on 45.0% of Pelipper sets) does 50-55%" in _matchup(engine, usage)


# -- usage -------------------------------------------------------------------------------------------


def test_usage_shows_the_real_shares_and_never_calls_them_the_best() -> None:
    meta = MetaContext(pokemon_stats={
        "Garchomp": PokemonMetaSummary(top_items={"choicescarf": 0.816, "lifeorb": 0.0001}, top_abilities={"roughskin": 1.0},
                                       top_moves={"Earthquake": 0.964}, source="fmt@1760"),
        "Garchomp-Mega": PokemonMetaSummary(top_items={"garchompite": 1.0}, source="fmt@1760")})
    answer = _answer(Lookup(kind=LookupKind.USAGE, pokemon=(("p1", "Garchomp"),)), _state(*_EARTHQUAKE), meta=meta)
    assert "- Items: Choice Scarf 81.6%\n- Abilities: Rough Skin 100.0%\n- Moves: Earthquake 96.4%" in answer
    assert "**Garchomp-Mega: Highest rating tier with data** (fmt@1760)" in answer and "cannot be combined" in answer
    assert "**Ana's Garchomp in this game:** item not shown; ability not shown; moves Earthquake." in answer
    assert "does not fit with Protect" in answer and "not what would help this team most" in answer
    base = meta.pokemon_stats["Garchomp"]  # a tier without Mega data falls back to its base
    fallback = MetaContext(pokemon_stats={"Garchomp": base, "Garchomp-Mega": base})
    assert "Garchomp-Mega" not in _answer(Lookup(kind=LookupKind.USAGE, pokemon=(("", "Garchomp"),)), _state(), meta=fallback)
    assert "no usage data for Dragonite" in _answer(Lookup(kind=LookupKind.USAGE, pokemon=(("", "Dragonite"),)), _state(), meta=meta)


# -- the whole product ---------------------------------------------------------------------------------


def _run(chaos: Path, question: str, llm: FakeLLM, *, dex: object | None = None) -> tuple[Any, list[str]]:
    memory = InMemoryConversationMemory()
    service = AnalysisService(
        parser=ShowdownReplayParser(), selector=LLMSelectionService(llm, prompts=PROMPTS),
        evidence=build_evidence(chaos, dex=dex), llm=llm, memory=memory, prompts=PROMPTS)
    result = service.analyze(AnalysisRequest(session_id="s", replay_raw_text=f"|tier|[Gen 9 Champions] VGC 2026 Reg M-B\n{_log(*_EARTHQUAKE)}",
                                             question=question))
    return result, [message.content for message in memory.load("s")]


def test_a_lookup_makes_no_explanation_call(sample_chaos_path: Path) -> None:
    llm = FakeLLM(json.dumps({"focus_species": [], "matchups": []}), "The Sash saves it.")
    result, _ = _run(sample_chaos_path, "What if Garchomp had held a Focus Sash?", llm, dex=FakeDex())
    assert llm.calls == []  # no explanation call (ADR-105) and no matchup selection either (ADR-128)
    assert result.mode == "bo1_lookup" and "never fainted" in result.answer and FREE_TEXT_NOTICE not in result.answer


def test_free_text_shows_a_notice_that_never_enters_the_memory(sample_chaos_path: Path) -> None:
    llm = FakeLLM(json.dumps({"focus_species": [], "matchups": []}), "Some advice.")
    result, saved = _run(sample_chaos_path, "What if they held other items?", llm, dex=FakeDex())
    assert result.mode == "bo1_free_text" and result.answer == noticed("Some advice.")
    assert saved[-1] == "Some advice."


# -- against the independent readers -----------------------------------------------------------------------


@pytest.mark.parametrize("case", [c for c in load_cases() if c["group"] != "series" and "refused" not in c["situations"]],
                         ids=lambda case: case["id"])
def test_every_focus_sash_answer_matches_the_log(case: dict[str, Any], tmp_path: Path) -> None:
    """Every Pokemon of every stored BO1 game, not only the ones the testbench asks about."""
    (game,) = case["games"]
    battle = read_battle(game["log"])
    state = ShowdownReplayParser().parse(game)
    for mon in battle.mons:
        asked = Asked(BY_KEY["what_if"], "", battle.names[mon.player], "", 0, mon.name)
        answer = _answer(Lookup(kind=LookupKind.ITEM, pokemon=((mon.player, mon.name),), item="Focus Sash"), state)
        audit = audit_lookup(asked, battle, answer, tmp_path)
        assert audit.problems == [] and audit.unread == [], (mon.player, mon.name)


def test_the_lookup_audit_can_fail(tmp_path: Path) -> None:
    battle = read_battle(_log("|move|p2a: Pelipper|Hurricane|p1a: Garchomp", "|-damage|p1a: Garchomp|28/100",
                              "|move|p2b: Sableye|Foul Play|p1a: Garchomp", "|-damage|p1a: Garchomp|0 fnt", "|faint|p1a: Garchomp"))
    asked = Asked(BY_KEY["what_if"], "", "Ana", "Bob", 1, "Garchomp")
    right = "Works. Sableye's Foul Play knocked it out on turn 1, when it had 28% HP."
    assert sash_reference(asked, battle) is not None and audit_lookup(asked, battle, right, tmp_path).problems == []
    for wrong in (right.replace("28%", "90%"), right.replace("Foul Play", "Hurricane"), right.replace("turn 1", "turn 2"),
                  right + " It would have left it at 1 HP.", "The log shows that it already held Focus Sash.", "It never fainted.",
                  "It needs its Mega Stone."):
        audit = audit_lookup(asked, battle, wrong, tmp_path)
        assert audit.problems or audit.unread, wrong

    (tmp_path / "fmt-0.json").write_text(json.dumps({"data": {"Garchomp": {
        "Abilities": {"roughskin": 10}, "Items": {"lifeorb": 4}, "Moves": {"earthquake": 9}, "usage": 0.30151}}}), encoding="utf-8")
    usage = Asked(BY_KEY["usage"], "")
    shown = "**Garchomp: This game's rating tier** (fmt@0)\n- Items: Life Orb 40.0%\n- Moves: Earthquake 90.0%"
    assert audit_lookup(usage, battle, shown, tmp_path).problems == []
    for wrong in (shown.replace("90.0%", "22.5%"), shown.replace("Life Orb", "Leftovers"), shown.replace("Garchomp:", "Pelipper:")):
        assert audit_lookup(usage, battle, wrong, tmp_path).problems
    assert audit_lookup(usage, battle, shown.replace("Garchomp:", "Garchomp-Four:"), tmp_path).problems == []
    assert audit_lookup(usage, battle, shown.replace("Garchomp:", "Garchomp-Mega:"), tmp_path).problems
    assert audit_lookup(usage, battle, "Garchomp usually runs Life Orb.", tmp_path).unread
    teams = shown.replace("(fmt@0)\n", "(fmt@0)\n- On 30.15% of teams\n")
    assert audit_lookup(usage, battle, teams, tmp_path).problems == [] and audit_lookup(usage, battle, teams.replace("30.15", "3.02"), tmp_path).problems
    lower = shown.replace("(fmt@0)", "(fmt@0 (lower tier))")
    assert audit_lookup(usage, battle, lower, tmp_path).checked == audit_lookup(usage, battle, shown, tmp_path).checked
    assert audit_lookup(usage, battle, lower.replace("90.0%", "9.0%"), tmp_path).problems
    skipped = f"{shown}\n\n**Garchomp: Highest rating tier with data** - unknown source\n- Items: Life Orb 99.0%"
    assert audit_lookup(usage, battle, skipped, tmp_path).unread  # a list that was not read is never ignored
    none = "The app has no usage data for {} in this regulation, so it cannot say what is common."
    assert audit_lookup(usage, battle, none.format("Pelipper"), tmp_path, "fmt").problems == []
    assert audit_lookup(usage, battle, none.format("Garchomp"), tmp_path, "fmt").problems
    assert audit_lookup(usage, battle, none.format("Pelipper"), tmp_path, "other").problems  # no file to confirm it with

    matchup = Asked(BY_KEY["matchup"], "")
    good = _matchup(_Engine(_HITS), None, *_HYDRO)
    assert audit_lookup(matchup, battle, good, tmp_path).problems == []
    for old, new in (("needs 2 hits", "needs 3 hits"), ("(120 against 60)", "(60 against 120)"),
                     ("Ana's Garchomp is ahead", "Bob's Pelipper is ahead"), ("does 50-60%", "does 20-25%"),
                     ("By the hit counts and speed alone, Ana's Garchomp is ahead, but",
                                                           "With these sets, Ana's Garchomp wins if its first hit lands:")):
        assert old in good
        wrong_matchup = audit_lookup(matchup, battle, good.replace(old, new), tmp_path)
        assert wrong_matchup.problems or wrong_matchup.unread, new
    assert audit_lookup(matchup, battle, "Garchomp wins.", tmp_path).unread
    rain = _matchup(_Engine(_HITS), _abilities("roughskin", "drizzle"), *_HYDRO).replace("Hydro Pump vs. ", "Hydro Pump vs. Garchomp in Rain")
    assert audit_lookup(matchup, battle, rain, tmp_path).problems == []
    for wrong in ("in sun from Drizzle", "in sun from Drought"):
        assert audit_lookup(matchup, battle, rain.replace("in rain from Drizzle", wrong), tmp_path).problems, wrong
    eaten = "|-enditem|p2a: Pelipper|Sitrus Berry|[eat]"
    heals = _matchup(_Engine({**_HITS, ("Garchomp", "Earthquake"): (100.0, 116.0)}), None, *_HYDRO, eaten).replace(" vs. sitrusberry", " vs. Pelipper")
    fed = read_battle(_log(*_EARTHQUAKE, *_HIT_BY, *_HYDRO, eaten))
    assert audit_lookup(matchup, fed, heals, tmp_path).problems == []
    assert audit_lookup(matchup, battle, heals.replace("Sitrus Berry heals 25% once at half HP or less", "Leftovers heals 6.25% after each turn"), tmp_path).problems
    for wrong in (heals.replace("needs 3 hits", "needs 2 hits"), heals.replace("needs 3 hits, because Sitrus Berry heals 25% once at half HP or less.", "needs 2 hits.")):
        assert wrong != heals and audit_lookup(matchup, fed, wrong, tmp_path).problems, wrong
    healed_turn = "|-heal|p2a: Pelipper|60/100|[from] item: Leftovers"
    rested = _matchup(_Engine({**_HITS, ("Garchomp", "Earthquake"): (50.0, 52.0)}), None, *_HYDRO, healed_turn)
    assert "It needs 3 hits, because Leftovers heals 6.25% after each turn." in rested
    assert audit_lookup(matchup, read_battle(_log(*_EARTHQUAKE, *_HIT_BY, *_HYDRO, healed_turn)), rested, tmp_path).problems == []
    guess = _matchup(_Engine(_ONE_HIT), _held("focussash"), *_HYDRO)
    assert audit_lookup(matchup, battle, guess, tmp_path).problems == []
    assert audit_lookup(matchup, battle, guess.replace("1 to 2 hits", "2 hits"), tmp_path).problems
    sash = _matchup(_Engine(_ONE_HIT), None, *_HYDRO, _SASH)
    battle = read_battle(_log(*_EARTHQUAKE, *_HIT_BY, _SASH))
    assert audit_lookup(matchup, battle, sash, tmp_path).problems == []
    held = read_battle(_log(*_EARTHQUAKE, *_HIT_BY, "|-enditem|p2a: Pelipper|Leftovers"))
    assert audit_lookup(matchup, held, sash, tmp_path).problems  # the log shows another item
    assert audit_lookup(matchup, battle, guess, tmp_path).problems  # the log shows it, so it is no guess
    assert audit_lookup(matchup, battle, _matchup(_Engine(_ONE_HIT), None, *_HYDRO), tmp_path).problems  # the Sash was ignored
    assert audit_lookup(matchup, battle, sash.replace("does 110-130%", "does 50-60%"), tmp_path).problems
    assert audit_lookup(matchup, battle, sash.replace("Earthquake vs.", "Earthquake (3 hits) vs."), tmp_path).problems
    log = _log(*_EARTHQUAKE, *_HIT_BY, _SUN, *_HYDRO, _RAIN, *_HYDRO)
    last = _matchup(_Engine(_HITS), _abilities("drought", "drizzle"), _SUN, *_HYDRO, _RAIN, *_HYDRO)
    assert audit_lookup(matchup, read_battle(log), last, tmp_path).problems == []
    assert audit_lookup(matchup, read_battle(log), last.replace("in rain from Drizzle", "in sun from Drought"), tmp_path).problems
    unmet = _matchup(_Engine(_HITS), _abilities("drought", "drizzle"))
    assert audit_lookup(matchup, battle, unmet, tmp_path).problems == []
    assert audit_lookup(matchup, read_battle(log), unmet, tmp_path).problems
    assert audit_lookup(matchup, battle, good.replace("Hydro Pump vs. ", "Hydro Pump vs. Garchomp in Rain"), tmp_path).problems


@pytest.mark.parametrize(("species", "forme"), [("Floette-Eternal", "Floette-Mega"), ("Meowstic", "Meowstic-M-Mega"), ("Charizard", "Charizard-Mega-Y")])
def test_a_usage_answer_shows_the_mega_whatever_the_usage_data_calls_it(species: str, forme: str) -> None:
    meta = MetaContext(pokemon_stats={species: PokemonMetaSummary(top_items={"choicescarf": 0.99}, source="tier"),
                                      forme: PokemonMetaSummary(top_items={"megastone": 1.0}, source="tier"),
                                      "Garchomp-Mega": PokemonMetaSummary(top_items={"garchompite": 1.0}, source="tier")})
    answer = _answer(Lookup(kind=LookupKind.USAGE, pokemon=(("", species),)), _state(), meta=meta)
    assert f"**{forme}: " in answer and "Garchomp-Mega" not in answer


def test_a_usage_answer_puts_the_forme_on_most_teams_first() -> None:
    meta = MetaContext(pokemon_stats={"Charizard": PokemonMetaSummary(top_items={"choicescarf": 0.99}, usage=0.0002, source="tier"),
                                      "Charizard-Mega-Y": PokemonMetaSummary(top_items={"charizarditey": 1.0}, usage=0.3015, source="tier")})
    answer = _answer(Lookup(kind=LookupKind.USAGE, pokemon=(("", "Charizard"),)), _state(), meta=meta)
    assert answer.index("**Charizard-Mega-Y: ") < answer.index("**Charizard: ")
    assert "- On 30.15% of teams\n" in answer and "- On 0.02% of teams\n" in answer and "does not have how often" not in answer
