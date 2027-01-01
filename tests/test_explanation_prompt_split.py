"""BO1 free text carries only its own rules; reviews and series games share the short fact-id prompt."""

from __future__ import annotations

import json

from src.adapters.llm.prompts import FilePromptRepository
from src.adapters.memory.conversation_memory import InMemoryConversationMemory
from src.adapters.parsers.showdown_parser import ShowdownReplayParser
from src.domain.models import AnalysisRequest, ExplanationMode
from src.services.analysis_service import AnalysisService
from src.services.explanation import explanation_system_prompt
from src.services.selection_service import LLMSelectionService
from tests.conftest import PROMPTS, FakeLLM, build_evidence

_BO3_ONLY = ("BO3 VERIFIED CLAIM CONTRACT", "verified_claim_plan", "set_inference")
_prompts = FilePromptRepository()


def test_free_text_has_no_series_rules_and_a_series_game_uses_the_review_prompt() -> None:
    bo1 = explanation_system_prompt(_prompts, ExplanationMode.BO1_FREE_TEXT)
    assert not any(marker in bo1 for marker in _BO3_ONLY) and "BO1 ANSWER STRUCTURE" in bo1
    assert bo1.startswith(_prompts.get("explanation_system"))
    # A series game is written by code like a BO1 review (ADR-112): same prompt, no tools, with or without an agent.
    review = explanation_system_prompt(_prompts, ExplanationMode.BO1_REVIEW)
    assert explanation_system_prompt(_prompts, ExplanationMode.BO3_REVIEW, tools=True) == review


def test_the_free_text_agent_prompt_keeps_its_contract_last() -> None:
    bo1 = explanation_system_prompt(_prompts, ExplanationMode.BO1_FREE_TEXT, tools=True)
    assert not any(marker in bo1 for marker in (*_BO3_ONLY, "claim_ids", "fact_ids"))
    assert bo1.index("On-demand tools") < bo1.index("BO1 ANSWER STRUCTURE")


def test_the_review_prompt_is_short_and_holds_only_its_own_contract() -> None:
    review = explanation_system_prompt(_prompts, ExplanationMode.BO1_REVIEW, tools=True)
    assert len(review) < 2500 and review.rstrip().endswith("Write no prose.") and '{"fact_ids": ["ID", ...]}' in review
    assert not any(marker in review for marker in (*_BO3_ONLY, "claim_ids", "BO1 ANSWER STRUCTURE", "On-demand tools",
                                                   "damage_calc", "turn_by_turn_checks"))
    assert review == explanation_system_prompt(_prompts, ExplanationMode.BO1_REVIEW)  # the same in every backend


def test_bo1_prompt_structure_regulation_example_and_callback_order() -> None:
    text = explanation_system_prompt(_prompts, ExplanationMode.BO1_FREE_TEXT)
    assert "Reg M-B" not in text  # the target regulation moves; examples stay generic
    for section in ("1. Result:", "2. Turning point:", "3. Decisions:", "4. What to change:"):
        assert section in text
    assert text.index("REGULATION") < text.index("RECURRING CONCEPTS") < text.index("Absolute rules")
    assert text.index("Predictive / risk-reward analysis (go beyond") < text.index("BO1 ANSWER STRUCTURE")


def test_native_service_picks_the_prompt_per_request(sample_chaos_path, sample_replay_path) -> None:
    llm = FakeLLM(json.dumps({"focus_species": [], "matchups": []}), "ok")
    service = AnalysisService(
        parser=ShowdownReplayParser(), selector=LLMSelectionService(llm, prompts=PROMPTS),
        evidence=build_evidence(sample_chaos_path), llm=llm, memory=InMemoryConversationMemory(), prompts=PROMPTS,
    )
    replay = json.loads(sample_replay_path.read_text(encoding="utf-8"))
    service.analyze(AnalysisRequest(session_id="bo1", replay_json=replay, question="q"))
    explanation = llm.calls[1]["system"]  # calls: [selection, explanation]
    assert "BO3 VERIFIED CLAIM CONTRACT" not in explanation and "BO1 ANSWER STRUCTURE" in explanation
