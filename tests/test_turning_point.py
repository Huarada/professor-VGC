"""The decisive turn is computed from the log, never chosen by the model."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.adapters.memory.conversation_memory import InMemoryConversationMemory
from src.adapters.parsers.showdown_parser import ShowdownReplayParser
from src.domain.models import AnalysisRequest, GameState
from src.services.analysis_service import AnalysisService
from src.services.ground_truth import parse_replay
from src.services.selection_service import LLMSelectionService
from src.services.battle_context import outcome_summary
from src.services.turning_point import asks_turning_point, find_turning_point
from tests.conftest import PROMPTS, FakeLLM, build_evidence

_REPLAYS = Path(__file__).parent / "fixtures" / "replays"


def _replay(replay_id: str) -> dict:
    return json.loads((_REPLAYS / f"gen9championsvgc2026regmb-{replay_id}.json").read_text(encoding="utf-8"))


def _state(replay_id: str) -> GameState:
    return parse_replay(ShowdownReplayParser(), AnalysisRequest(session_id="s", replay_json=_replay(replay_id), question="q"))


def _service(chaos_path: Path, llm: FakeLLM) -> AnalysisService:
    return AnalysisService(
        parser=ShowdownReplayParser(), selector=LLMSelectionService(llm, prompts=PROMPTS),
        evidence=build_evidence(chaos_path), llm=llm, memory=InMemoryConversationMemory(), prompts=PROMPTS)


@pytest.mark.parametrize(("replay_id", "turn", "faints"), [
    # Triple KO on turn 11: the winner finished ahead and the loser never recovered.
    ("2691404852", 11, {"p1 Sneasler fainted", "p1 Kingambit fainted", "p2 Basculegion fainted"}),
    ("2691414894", 1, {"p1 Kingambit fainted", "p1 Froslass fainted"}),
    ("2691463439", 2, {"p2 Klefki fainted"}),
])
def test_turning_point_on_recorded_games(replay_id: str, turn: int, faints: set[str]) -> None:
    point = find_turning_point(_state(replay_id))
    assert point is not None
    assert (point.turn, point.rule) == (turn, "lead_held_to_the_end")
    chosen = point.candidates[0]
    assert chosen.turn == turn and set(chosen.faints) == faints and chosen.lead >= 0.5
    assert len(point.candidates) == 3 and len({c.turn for c in point.candidates}) == 3


def _two_on_two(*turns: str) -> GameState:
    log = "\n".join([
        "|player|p1|Ana|1|", "|player|p2|Bob|2|", "|teamsize|p1|2", "|teamsize|p2|2",
        "|poke|p1|Garchomp, L50|", "|poke|p1|Basculegion, L50|", "|poke|p2|Rotom-Wash, L50|", "|poke|p2|Sableye, L50|",
        "|start", "|switch|p1a: Garchomp|Garchomp, L50|100/100", "|switch|p1b: Basculegion|Basculegion, L50|100/100",
        "|switch|p2a: Rotom|Rotom-Wash, L50|100/100", "|switch|p2b: Sableye|Sableye, L50|100/100", *turns])
    return parse_replay(ShowdownReplayParser(), AnalysisRequest(session_id="s", replay_raw_text=log, question="q"))


@pytest.mark.parametrize(("after_the_hit", "hp"), [
    ("|-damage|p1b: Basculegion|60/100|[from] Recoil", 160.0),  # recoil
    ("|-damage|p1b: Basculegion|54/100|[from] Sandstorm\n|upkeep", 154.0),  # end-of-turn damage
    ("|-damage|p1b: Basculegion|40/100\n|-heal|p1b: Basculegion|65/100|[from] item: Sitrus Berry", 165.0),
])
def test_hp_is_read_after_everything_that_happened_in_the_turn(after_the_hit: str, hp: float) -> None:
    """It used to miss everything after the last move's direct hits (ADR-100)."""
    point = find_turning_point(_two_on_two(
        "|turn|1", "|move|p1b: Basculegion|Wave Crash|p2a: Rotom", "|-damage|p2a: Rotom|0 fnt", "|faint|p2a: Rotom",
        after_the_hit, "|turn|2", "|move|p1a: Garchomp|Earthquake|p2b: Sableye", "|-damage|p2b: Sableye|0 fnt",
        "|faint|p2b: Sableye", "|win|Ana"))
    assert point is not None and point.turn == 1
    assert next(row for row in point.candidates if row.turn == 1).winner_hp == hp


def test_damage_after_the_last_hit_can_change_the_turning_point() -> None:
    point = find_turning_point(_two_on_two(
        "|turn|1", "|move|p1a: Garchomp|Earthquake|p2a: Rotom", "|-damage|p2a: Rotom|40/100",
        "|turn|2", "|move|p1a: Garchomp|Earthquake|p2a: Rotom", "|-damage|p2a: Rotom|30/100",
        "|move|p2a: Rotom|Recover|p2a: Rotom", "|-heal|p2a: Rotom|80/100",  # back to a 20-point lead
        "|turn|3", "|move|p1a: Garchomp|Earthquake|p2a: Rotom", "|-damage|p2a: Rotom|0 fnt", "|faint|p2a: Rotom", "|win|Ana"))
    assert point is not None and (point.turn, point.rule) == (3, "lead_held_to_the_end")


def test_the_last_turn_counts_damage_after_its_final_hit() -> None:
    state = _two_on_two(
        "|turn|1", "|move|p1b: Basculegion|Wave Crash|p2a: Rotom", "|-damage|p2a: Rotom|0 fnt", "|faint|p2a: Rotom",
        "|-damage|p1b: Basculegion|38/100|[from] Recoil", "|win|Ana")
    assert state.outcome is not None and state.outcome.hp_by_turn[1]["p1:Basculegion"] == 38.0


def test_the_winner_is_the_side_that_won_the_game() -> None:
    state = _state("2691404852")
    point = find_turning_point(state)
    assert point is not None and state.outcome is not None
    assert state.outcome.winner_player == point.winner_player == "p2"


def test_no_turning_point_for_forfeits_or_missing_logs() -> None:
    state = _state("2691404852")
    assert state.outcome is not None
    forfeited = state.model_copy(update={"outcome": state.outcome.model_copy(update={"forfeited_player": "p1"})})
    assert find_turning_point(forfeited) is None
    assert find_turning_point(state.model_copy(update={"outcome": None})) is None
    no_winner = state.outcome.model_copy(update={"winner_player": None})
    assert find_turning_point(state.model_copy(update={"outcome": no_winner})) is None


def test_bo1_context_carries_the_turning_point_and_bo3_does_not(sample_chaos_path: Path) -> None:
    llm = FakeLLM(json.dumps({"focus_species": [], "matchups": []}), "ok")
    service = _service(sample_chaos_path, llm)
    result = service.analyze(AnalysisRequest(session_id="s", replay_json=_replay("2691414894"), question="Which turn decided it?"))
    assert result.turning_point is not None and result.turning_point.turn == 1
    sent = llm.calls[-1]["messages"][-1].content
    assert '"turning_point"' in sent and "led 4 Pokemon to 2" in sent
    bo3 = service.analyze(AnalysisRequest(
        session_id="t", replay_json=_replay("2691414894"), question="q", series_context={"game": 1}))
    assert bo3.turning_point is None


def test_context_omits_the_field_without_a_log(sample_chaos_path: Path, sample_replay_path: Path) -> None:
    llm = FakeLLM(json.dumps({"focus_species": [], "matchups": []}), "ok")
    replay = json.loads(sample_replay_path.read_text(encoding="utf-8"))
    result = _service(sample_chaos_path, llm).analyze(AnalysisRequest(session_id="s", replay_json=replay, question="q"))
    assert result.turning_point is None and "turning_point" not in llm.calls[-1]["messages"][-1].content


def test_a_question_that_does_not_ask_what_decided_the_game_is_told_to_skip_the_section(sample_chaos_path: Path) -> None:
    llm = FakeLLM(json.dumps({"focus_species": [], "matchups": []}), "ok")
    service = _service(sample_chaos_path, llm)
    service.analyze(AnalysisRequest(session_id="s", replay_json=_replay("2691414894"), question="What if they held other items?"))
    assert "write no Turning point section" in llm.calls[-1]["messages"][-1].content


def test_a_game_review_prints_the_turning_point_only_when_asked(sample_chaos_path: Path) -> None:
    service = _service(sample_chaos_path, FakeLLM(json.dumps({"focus_species": [], "matchups": []}), '{"fact_ids": ["P1"]}'))
    coaching = service.analyze(AnalysisRequest(
        session_id="s", replay_json=_replay("2691414894"), question="Coach the losing player."))
    why = service.analyze(AnalysisRequest(session_id="t", replay_json=_replay("2691414894"), question="Why did I lose?"))
    assert "HP advantage" not in coaching.answer and "### HP advantage shift\n**Turn 1.**" in why.answer
    assert "the play to review can be on another turn." in why.answer


def test_turning_point_intent() -> None:
    asked = ["", "What was the turning point?", "When did the HP advantage shift?", "Why did the advantage shift on turn 3?", "Why did I lose this game?", "Qual foi o ponto de virada?", "Por que eu perdi?"]
    assert all(asks_turning_point(q) for q in asked)
    unasked = ["Which decisions by each player were the best and the worst?", "Coach the losing player: what should they change?"]
    assert not any(asks_turning_point(q) for q in unasked)


_BENCH = ("|player|p1|Ana|1|", "|player|p2|Bob|2|", "|teamsize|p1|3", "|teamsize|p2|2", "|tier|[Gen 9 Champions] VGC 2026 Reg M-C",
          "|switch|p1a: Garchomp|Garchomp, L50|100/100", "|switch|p1b: Basculegion|Basculegion, L50|100/100",
          "|switch|p2a: Rotom|Rotom-Wash, L50|100/100", "|switch|p2b: Sableye|Sableye, L50|100/100",
          "|turn|1", "|move|p2a: Rotom|Thunderbolt|p1b: Basculegion", "|-damage|p1b: Basculegion|0 fnt", "|faint|p1b: Basculegion",
          "|turn|2", "|move|p1a: Garchomp|Earthquake|p2a: Rotom", "|-damage|p2a: Rotom|0 fnt", "|faint|p2a: Rotom",
          "|turn|3", "|move|p1a: Garchomp|Earthquake|p2b: Sableye", "|-damage|p2b: Sableye|0 fnt", "|faint|p2b: Sableye", "|win|Ana")


def test_a_pokemon_brought_but_never_sent_in_is_still_left() -> None:
    """Ana brought three and only two entered: the log's team size says so (ADR-162)."""
    state = ShowdownReplayParser().parse("\n".join(_BENCH))
    point = find_turning_point(state)
    assert point is not None and point.turn == 2
    assert (point.candidates[0].winner_alive, point.candidates[0].loser_alive, point.candidates[0].winner_hp) == (2, 1, 200.0)


def test_the_free_text_timeline_says_how_many_pokemon_each_side_has_left() -> None:
    state = ShowdownReplayParser().parse("\n".join(_BENCH))
    told = outcome_summary(state, named_sides=True)
    for header in ("Turn 1 [Pokemon left: Ana 3, Bob 2]:", "Turn 2 [Pokemon left: Ana 2, Bob 2]:", "Turn 3 [Pokemon left: Ana 2, Bob 1]:"):
        assert header in told
    assert "Pokemon left" not in outcome_summary(state)
    unknown = ShowdownReplayParser().parse("\n".join(line for line in _BENCH if "teamsize" not in line))
    assert "Pokemon left" not in outcome_summary(unknown, named_sides=True)
