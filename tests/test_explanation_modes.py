"""One function picks the explanation mode, and every backend uses that mode's prompt (ADR-098)."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from src.adapters.llm.prompts import FilePromptRepository
from src.adapters.parsers.showdown_parser import ShowdownReplayParser
from src.domain.lookups import Lookup, LookupKind
from src.domain.models import AnalysisEvidence, AnalysisRequest, ExplanationMode, MetaContext, SelectionPlan
from src.domain.review_facts import ReviewCatalog
from src.services.explanation import MODEL_MODES, explanation_mode, explanation_system_prompt
from src.services.ground_truth import parse_replay
from tests import test_adk_orchestrator as adk
from tests import test_langchain_orchestrator as langchain
from tests.conftest import FakeDex, build_evidence
from tests.test_decision_review import _LOG_ATTACKED

_REVIEW, _FREE, _BO3 = ExplanationMode.BO1_REVIEW, ExplanationMode.BO1_FREE_TEXT, ExplanationMode.BO3_REVIEW
_LOOKUP = ExplanationMode.BO1_LOOKUP
_ASKED = {_REVIEW: "What should the loser have done?", _FREE: "What if they held other items?",
          _BO3: "What should the loser have done?", _LOOKUP: "What if Garchomp had held a Focus Sash?"}


def _request(mode: ExplanationMode) -> AnalysisRequest:
    return AnalysisRequest(session_id=mode.value, replay_raw_text=_LOG_ATTACKED,
                           question=_ASKED[mode], series_context={"game": 1} if mode is _BO3 else None)


@pytest.mark.parametrize("mode", list(ExplanationMode))
def test_the_request_decides_the_mode_and_the_evidence_carries_it(sample_chaos_path, mode) -> None:
    request = _request(mode)
    state = parse_replay(ShowdownReplayParser(), request)
    evidence = build_evidence(sample_chaos_path, dex=FakeDex()).assemble(
        request=request, game_state=state, selection=SelectionPlan(), history=[])
    assert evidence.mode is mode and (evidence.lookup_answer is not None) == (mode is _LOOKUP)
    # A team change is found by keyword, so it never replaces a review; the other lookups understood the whole question
    # (ADR-145). Neither replaces a BO3 review.
    by_keyword = Lookup(kind=LookupKind.TEAM_CHANGE, pokemon=(("p1", ""),))
    assert explanation_mode(request, state, by_keyword) is (_LOOKUP if mode is _FREE else mode)
    understood = Lookup(kind=LookupKind.USAGE, pokemon=(("", "Garchomp"),))
    assert explanation_mode(request, state, understood) is (_BO3 if mode is _BO3 else _LOOKUP)


def test_a_team_without_a_log_has_no_game_to_review() -> None:
    request = _request(_REVIEW)
    state = parse_replay(ShowdownReplayParser(), request)
    assert explanation_mode(request, state.model_copy(update={"outcome": None})) is _FREE


@pytest.mark.parametrize("fields", [
    {"mode": _BO3}, {"mode": _FREE, "series_context": {"game": 1}}, {"mode": _REVIEW},
    {"mode": _FREE, "review_catalog": ReviewCatalog(result="", advised=(), facts=())},
    {"mode": _LOOKUP}, {"mode": _FREE, "lookup_answer": "x"},
])
def test_evidence_must_match_its_mode(fields) -> None:
    with pytest.raises(ValidationError):
        AnalysisEvidence(selection=SelectionPlan(), meta_context=MetaContext(), **fields)


@pytest.mark.parametrize("mode", MODEL_MODES)
def test_one_agent_pipeline_uses_the_right_prompt_and_tools_for_every_mode(
    sample_chaos_path, mode,
) -> None:
    """The mode used to be fixed when the pipeline was built, so it could disagree with the request."""
    sent: list[str] = []
    offered: list[set[str]] = []
    bound: list[int] = []

    class RecordingModel(adk._FakeAdkModel):
        async def generate_content_async(self, llm_request, stream=False):
            sent.append(str(llm_request.config.system_instruction))
            offered.append(set(llm_request.tools_dict))
            async for response in super().generate_content_async(llm_request, stream):
                yield response

    class RecordingChat(langchain._ToolCapableFakeChatModel):
        def bind_tools(self, tools, **kwargs):
            bound.append(len(tools))
            return self

        def _generate(self, messages, *args, **kwargs):
            sent.append(str(messages[0].content))
            return super()._generate(messages, *args, **kwargs)

    reviews = mode in (_REVIEW, _BO3)  # a series game is written by code too (ADR-112)
    reply = '{"fact_ids": ["P1"]}' if reviews else "ok"
    expected = explanation_system_prompt(FilePromptRepository(), mode, tools=True)
    adk._build(sample_chaos_path, RecordingModel(["{}", reply])).analyze(_request(mode))
    assert expected in sent[-1]
    assert offered[-1] == (set() if reviews else {"damage_calc", "chaos_meta_stats", "smogon_strategy"})
    chat = RecordingChat(messages=iter([langchain.AIMessage(content="{}"), langchain.AIMessage(content=reply)]))
    langchain._build(sample_chaos_path, chat).analyze(_request(mode))
    assert sent[-1] == expected
    assert bound == ([] if reviews else [3])  # create_agent binds tools only when the mode has some
