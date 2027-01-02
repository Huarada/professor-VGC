"""A code-written answer about a Pokemon reads the usage entry of the forme players use, not only the base's (ADR-165)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from scripts.battle_log import read_battle
from scripts.lookup_audit import audit_counters, audit_team_change
from src.adapters.chaos.chaos_adapter import ChaosAdapter
from src.adapters.chaos.chaos_repository import ChaosRepository
from src.adapters.parsers.showdown_parser import ShowdownReplayParser
from src.adapters.smogon.smogon_strategy_adapter import ChaosStrategyAdapter
from src.domain.models import AnalysisRequest, MetaContext, PokemonMetaSummary, PokemonSet, SelectionPlan
from src.domain.regulation import RegulationScope
from src.services.ground_truth import GroundTruthAssembler
from src.services.matchup_evaluator import likely_forme
from src.services.regulation_guard import RegulationGuard
from tests.conftest import FakeCalcEngine, FakeDex

_MB = "gen9championsvgc2026regmb"


class _Calc(FakeCalcEngine):
    def species_names(self, gen: int) -> list[str]:
        return ["Garchomp", "Incineroar", "Charizard", "Charizard-Mega-Y", "Rotom-Wash", "Ditto"]


def _entry(usage: float, item: str, counters: dict[str, Any]) -> dict[str, Any]:
    return {"usage": usage, "Abilities": {"Blaze": 100}, "Items": {item: 100}, "Moves": {"Heat Wave": 100},
            "Spreads": {"Timid:0/0/0/32/0/32": 100}, "Teammates": {}, "Checks and Counters": counters}


def _log(mega: bool) -> str:
    return "\n".join([
        "|tier|[Gen 9 Champions] VGC 2026 Reg M-B", "|player|p1|Player A|", "|player|p2|Player B|", "|start",
        "|switch|p1a: Garchomp|Garchomp, L50|100/100", "|switch|p1b: Incineroar|Incineroar, L50|100/100",
        "|switch|p2a: Charizard|Charizard, L50|100/100", "|turn|1",
        *(["|detailschange|p2a: Charizard|Charizard-Mega-Y, L50", "|-mega|p2a: Charizard|Charizard|Charizardite Y"] if mega else []),
        "|move|p2a: Charizard|Heat Wave|p1a: Garchomp", "|-damage|p1a: Garchomp|0 fnt", "|faint|p1a: Garchomp", "|win|Player B"])


def _answer(path: Path, question: str, log: str, base_counters: dict[str, Any] | None = None) -> str:
    (path / f"{_MB}-1760.json").write_text(json.dumps({"info": {"metagame": _MB, "cutoff": 1760}, "data": {
        "Charizard": _entry(0.0002, "lifeorb", base_counters or {}),
        "Charizard-Mega-Y": _entry(0.3, "charizarditey", {"Rotom-Wash": {"n": 200, "p": 0.7, "d": 0.02}}),
        **{name: _entry(0.1, "sitrusberry", {}) for name in ("Garchomp", "Incineroar", "Rotom-Wash")}}}), encoding="utf-8")
    repo, calc = ChaosRepository(path), _Calc()
    chaos = ChaosAdapter(repository=repo)
    assembler = GroundTruthAssembler(
        meta_provider=chaos, calc_engine=calc, strategy_provider=ChaosStrategyAdapter(repository=repo), scope=RegulationScope(None),
        regulation_catalog=chaos, guard=RegulationGuard(calc), dex=FakeDex(), counters_source=chaos)
    request = AnalysisRequest(session_id="s", replay_raw_text=log, question=question)
    state = assembler.prepare(ShowdownReplayParser(), request)
    return assembler.assemble(request=request, game_state=state, selection=SelectionPlan(), history=[]).lookup_answer or ""


@pytest.mark.parametrize("mega", [True, False])  # the log shows the Mega, or only the base forme
def test_counters_are_read_from_the_mega_and_the_answer_names_it(tmp_path: Path, mega: bool) -> None:
    answer = _answer(tmp_path, "What beats Charizard?", _log(mega))
    assert "**Rotom-Wash**: beat Charizard-Mega-Y in 70.0% of about 200 weighted encounters" in answer
    told = "The usage data counts Charizard and its Mega Evolutions apart. These figures are for Charizard-Mega-Y."
    right = audit_counters(answer, tmp_path)
    assert told in answer and right.problems == [] and right.unread == [] and "one on one with it" in answer
    for old, new in (("beat Charizard-Mega-Y in", "beat Charizard in"), ("are for Charizard-Mega-Y", "are for Charizard"), (told, "")):
        assert audit_counters(answer.replace(old, new), tmp_path).problems, old


def test_counters_to_a_pokemon_in_neither_team_are_read_from_its_mega_too(tmp_path: Path) -> None:
    answer = _answer(tmp_path, "What beats Charizard?", _log(False).replace("Charizard", "Ditto"))
    assert "beat Charizard-Mega-Y in 70.0%" in answer and audit_counters(answer, tmp_path).problems == []


def test_a_thin_table_of_a_high_tier_does_not_hide_the_counters_of_a_lower_one(tmp_path: Path) -> None:
    thin = {"Ditto": {"n": 21, "p": 0.5, "d": 0.11}}  # a table, but nothing in it is a counter
    (tmp_path / f"{_MB}-1800.json").write_text(json.dumps({"info": {"metagame": _MB, "cutoff": 1800}, "data": {
        "Charizard": _entry(0.0002, "lifeorb", {}), "Charizard-Mega-Y": _entry(0.3, "charizarditey", thin)}}), encoding="utf-8")
    answer = _answer(tmp_path, "What beats Charizard?", _log(True))
    assert f"({_MB}@1760" in answer and "beat Charizard-Mega-Y in 70.0%" in answer and audit_counters(answer, tmp_path).problems == []


def test_a_team_change_reads_the_counters_of_the_mega_the_log_shows(tmp_path: Path) -> None:
    answer = _answer(tmp_path, "Which Pokemon should I replace?", _log(True), {"Ditto": {"n": 200, "p": 0.9, "d": 0.01}})
    assert "**Rotom-Wash**: beat Charizard-Mega-Y in 70.0%" in answer and "Ditto" not in answer
    battle = read_battle(_log(True))
    right = audit_team_change(battle, answer, tmp_path)
    assert right.problems == [] and right.unread == []
    assert audit_team_change(battle, answer.replace("beat Charizard-Mega-Y in", "beat Charizard in"), tmp_path).problems


@pytest.mark.parametrize("mega", [True, False])
def test_what_the_log_shows_is_followed_by_the_set_of_the_forme_players_use(tmp_path: Path, mega: bool) -> None:
    answer = _answer(tmp_path, "What item did Charizard have?", _log(mega))
    assert "**Charizard-Mega-Y: Highest rating tier with data**" in answer and "On 30.00% of teams" in answer
    assert "0.02%" not in answer


def test_a_mega_without_an_entry_never_gets_the_counters_of_its_base(tmp_path: Path) -> None:
    for cutoff, data in ((1760, {"Charizard": _entry(0.1, "lifeorb", {"Ditto": {"n": 200, "p": 0.9, "d": 0.01}})}),
                         (1500, {"Charizard-Mega-Y": _entry(0.3, "charizarditey", {"Rotom-Wash": {"n": 200, "p": 0.7, "d": 0.02}})})):
        (tmp_path / f"{_MB}-{cutoff}.json").write_text(json.dumps({"info": {"metagame": _MB, "cutoff": cutoff}, "data": data}), encoding="utf-8")
    counters, source = ChaosAdapter(tmp_path).get_counters("Charizard-Mega-Y", metagame=_MB)
    assert [counter.species for counter in counters] == ["Rotom-Wash"] and source.startswith(f"{_MB}@1500")


@pytest.mark.parametrize(("item", "formes", "expected"), [
    (None, [], "Charizard-Mega-Y"), ("Charizardite X", [], "Charizard-Mega-X"), ("Life Orb", [], "Charizard"),
    (None, ["Charizard-Mega-X"], "Charizard-Mega-X"), (None, ["Ditto-Mega"], "Charizard-Mega-Y")])
def test_the_log_decides_the_forme_before_the_usage_data(item: str | None, formes: list[str], expected: str) -> None:
    meta = MetaContext(pokemon_stats={
        "Charizard": PokemonMetaSummary(usage=0.0002, top_items={"lifeorb": 1.0}),
        "Charizard-Mega-X": PokemonMetaSummary(usage=0.02, top_items={"charizarditex": 1.0}),
        "Charizard-Mega-Y": PokemonMetaSummary(usage=0.3, top_items={"charizarditey": 1.0})})
    assert likely_forme(PokemonSet(species="Charizard", item=item, battle_formes=formes), meta) == expected
