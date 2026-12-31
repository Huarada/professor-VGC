"""Lookup questions are answered by code from the log, the engine and the usage data (ADR-105)."""

from __future__ import annotations

import json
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
    SpeedComparison,
)
from src.services.analysis_service import AnalysisService
from src.services.explanation import FREE_TEXT_NOTICE
from src.services.lookup_answers import LookupAnswers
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
        "Abilities": {"roughskin": 10}, "Items": {"lifeorb": 4}, "Moves": {"earthquake": 9}}}}), encoding="utf-8")
    usage = Asked(BY_KEY["usage"], "")
    shown = "**Garchomp: This game's rating tier** (fmt@0)\n- Items: Life Orb 40.0%\n- Moves: Earthquake 90.0%"
    assert audit_lookup(usage, battle, shown, tmp_path).problems == []
    for wrong in (shown.replace("90.0%", "22.5%"), shown.replace("Life Orb", "Leftovers"), shown.replace("Garchomp:", "Pelipper:")):
        assert audit_lookup(usage, battle, wrong, tmp_path).problems
    assert audit_lookup(usage, battle, shown.replace("Garchomp:", "Garchomp-Four:"), tmp_path).problems == []
    assert audit_lookup(usage, battle, shown.replace("Garchomp:", "Garchomp-Mega:"), tmp_path).problems
    assert audit_lookup(usage, battle, "Garchomp usually runs Life Orb.", tmp_path).unread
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
