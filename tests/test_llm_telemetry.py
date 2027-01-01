"""Model-call telemetry: stage, tokens, time and attempts per call, never content (ADR-127)."""

from __future__ import annotations

import json
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import uuid4

from google.api_core.exceptions import InternalServerError

from src.adapters.llm.openai_provider import OpenAIProvider
from src.domain.models import AnalysisRequest, ChatMessage
from src.domain.telemetry import LLMCall, current_calls, llm_stage, record_llm_call, recording
from tests.conftest import FakeLLM
from tests.test_analysis_service import _build
from tests.test_gemini_recovery import provider_with


def test_calls_are_kept_only_inside_a_ledger_and_under_their_stage():
    record_llm_call(backend="native", model="m", input_tokens=1, output_tokens=1, seconds=0.1)
    assert current_calls() == ()
    with recording() as ledger:
        with llm_stage("selection"):
            record_llm_call(backend="native", model="m", input_tokens=10, output_tokens=2, seconds=0.5)
        record_llm_call(backend="native", model="m", input_tokens=None, output_tokens=None, seconds=None, ok=False)
    assert [call.stage for call in ledger.calls] == ["selection", "other"]
    assert ledger.calls[0].input_tokens == 10 and not ledger.calls[1].ok
    assert set(LLMCall.model_fields) == {"stage", "backend", "model", "input_tokens", "output_tokens", "seconds",
                                         "attempts", "ok"}  # counts and names only: no prompt or answer


def test_openai_reports_its_token_usage():
    provider = OpenAIProvider.__new__(OpenAIProvider)
    provider._model = "gpt-4o-mini"
    reply = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="ok"))],
                            usage=SimpleNamespace(prompt_tokens=120, completion_tokens=7))
    provider._client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=Mock(return_value=reply))))
    with recording() as ledger, llm_stage("fact_choice"):
        assert provider.complete(system="s", messages=[ChatMessage(role="user", content="secret question")]) == "ok"
    (call,) = ledger.calls
    assert (call.stage, call.model, call.input_tokens, call.output_tokens) == ("fact_choice", "gpt-4o-mini", 120, 7)
    assert "secret" not in call.model_dump_json()


def test_gemini_reports_its_retries_and_tokens(monkeypatch):
    monkeypatch.setattr("src.adapters.llm.gemini_provider.time.sleep", Mock())
    model = Mock()
    usage = SimpleNamespace(prompt_token_count=300, candidates_token_count=20, thoughts_token_count=5)
    model.generate_content.side_effect = [InternalServerError("temporary"), SimpleNamespace(text="ok", usage_metadata=usage)]
    with recording() as ledger:
        provider_with(model).complete(system="s", messages=[])
    (call,) = ledger.calls
    assert (call.attempts, call.input_tokens, call.output_tokens, call.ok) == (2, 300, 25, True)


def test_langchain_handler_reports_tokens_and_time():
    from src.services.bo3_review_telemetry import langchain_usage_handler

    handler, run = langchain_usage_handler(), uuid4()
    message = SimpleNamespace(usage_metadata={"input_tokens": 50, "output_tokens": 4})
    with recording() as ledger:
        handler.on_chat_model_start({}, [], run_id=run)
        handler.on_llm_end(SimpleNamespace(generations=[[SimpleNamespace(message=message)]],
                                           llm_output={"model_name": "gpt-4o-mini"}), run_id=run)
    (call,) = ledger.calls
    assert (call.backend, call.model, call.input_tokens, call.output_tokens) == ("langchain", "gpt-4o-mini", 50, 4)
    assert call.seconds is not None


class _CountingLLM(FakeLLM):
    """A provider that reports usage the way the real adapters do."""

    def complete(self, **kwargs):  # type: ignore[no-untyped-def]
        record_llm_call(backend="native", model="fake", input_tokens=100, output_tokens=10, seconds=0.01)
        return super().complete(**kwargs)


def test_an_analysis_result_lists_its_calls_by_stage(sample_chaos_path, sample_replay_path):
    llm = _CountingLLM(selection_json=json.dumps({"focus_species": ["Garchomp"], "matchups": [], "rationale": "t"}),
                       explanation="Garchomp threatens Sinistcha.")
    result = _build(sample_chaos_path, llm).analyze(AnalysisRequest(
        session_id="t", replay_json=json.loads(sample_replay_path.read_text(encoding="utf-8")),
        question="Does Garchomp beat Sinistcha?"))
    stages = [call.stage for call in result.llm_usage]
    assert stages[0] == "selection" and len(stages) == len(llm.calls)
    assert set(stages[1:]) <= {"explanation", "fact_choice"}
    assert current_calls() == ()  # the ledger closes with the analysis


def test_only_free_text_asks_the_model_for_a_matchup_selection(sample_chaos_path, sample_replay_path):
    """ADR-128: reviews and lookups are written by code and never read the model's matchup choice."""
    from scripts.testbench_corpus import load_cases

    replay = load_cases("sample")[0]["games"][0]  # a full anonymized battle log

    def stages(question: str) -> list[str]:
        llm = _CountingLLM(selection_json=json.dumps({"focus_species": ["Garchomp"], "matchups": [], "rationale": "t"}),
                           explanation='{"fact_ids": []}')
        result = _build(sample_chaos_path, llm).analyze(
            AnalysisRequest(session_id="t", replay_json=replay, question=question))
        if result.mode == "bo1_review":
            assert "written by code" in result.selection.rationale and result.verdicts  # verdicts still computed
        return [call.stage for call in result.llm_usage]

    assert stages("What was the turning point of this game?") == ["fact_choice"]
    assert stages("What if they held other items?")[0] == "selection"


def test_free_text_gets_the_turns_its_question_needs():
    """ADR-128: knockout turns and the turning turn always; named turns and Pokemon on top; nothing else."""
    from src.domain.models import TurnCheck, TurnDamageCheck
    from src.services.explanation import turns_for_question

    def check(turn, actor, target, result=""):
        return TurnCheck(turn=turn, actor=actor, actor_player="p1", move="Tackle",
                         damage_checks=[TurnDamageCheck(target=target, target_player="p2", actual_result=result)])

    checks = [check(1, "Garchomp", "Incineroar"), check(2, "Pelipper", "Sinistcha"), check(3, "Garchomp", "Sinistcha", "fainted"),
              check(4, "Kingambit", "Charizard-Mega-Y"), check(5, "Pelipper", "Incineroar")]
    evidence = SimpleNamespace(turn_checks=checks, turning_point=SimpleNamespace(turn=2))
    turns = lambda question: [c.turn for c in turns_for_question(evidence, question)]  # noqa: E731
    assert turns("Which team styles are strongest in this metagame?") == [2, 3]
    assert turns("What if Kingambit had held a Black Glasses?") == [2, 3, 4]
    assert turns("Was Charizard the right lead?") == [2, 3, 4]  # a Mega is found by its base name
    assert turns("What about turn 5?") == [2, 3, 5]


def test_moves_a_question_does_not_need_stay_as_a_summary():
    """ADR-130: dropping them let the model invent moves (a Gliscor 'with Tailwind and Protect' that used Toxic)."""
    from src.domain.models import TurnCheck, TurnDamageCheck
    from src.services.explanation import _summary_only

    check = TurnCheck(turn=2, actor="Gliscor", actor_player="p1", move="Toxic", effects=["poisoned"],
                      damage_checks=[TurnDamageCheck(target="Sinistcha", target_player="p2", actual_result="poisoned",
                                                     projected_min_percent=10.0, description="engine text")])
    assert _summary_only(check) == {"turn": 2, "actor": "Gliscor", "actor_player": "p1", "move": "Toxic",
                                    "effects": ["poisoned"], "summary_only": True,
                                    "damage_checks": [{"target": "Sinistcha", "target_player": "p2",
                                                       "actual_result": "poisoned"}]}
