"""BO3 answers are written by code: model prose never reaches them (ADR-112, ADR-114)."""

import pytest

from src.adapters.parsers.showdown_parser import ShowdownReplayParser
from src.adapters.teamsheet.json_teamsheet import JsonTeamSheetParser
from src.domain.bo3_inference.models import InferenceOptions
from src.domain.models import AnalysisResult, MetaContext, SelectionPlan
from src.services.bo3_inference.coordinator import Bo3InferenceCoordinator
from src.services.review_answer import NOTHING_ELSE, NOTHING_FITS
from src.services.series_analysis import Bo3AnalysisService
from tests.conftest import PROMPTS, FakeLLM, game_catalog
from tests.test_bo3_analysis import game, request
from tests.test_bo3_inference import AnalyticProjection


def service(llm):
    class Pipeline:
        def analyze(self, req):
            return AnalysisResult(session_id=req.session_id, question=req.question, answer="Game review.",
                                  selection=SelectionPlan(), meta_context=MetaContext(), review_catalog=game_catalog())

    return Bo3AnalysisService(
        parser=ShowdownReplayParser(), pipeline_factory=Pipeline, llm=llm, prompts=PROMPTS,
        inference=Bo3InferenceCoordinator(sheets=JsonTeamSheetParser(), projection=AnalyticProjection()),
    )


def test_the_summary_model_text_is_never_printed():
    """The summary is written by code (ADR-114): allocation prose from the model cannot reach the answer."""
    llm = FakeLLM("{}", "Baseline build: 32 HP / 32 SpD.")
    result = service(llm).analyze(request(game()))
    assert "Baseline build" not in result.answer and result.answer.startswith("### Result")
    assert "won the series" in result.answer or "The series is incomplete" in result.answer
    assert "Verified teamsheet and spread findings" in result.answer
    assert result.bo3_claim_plan is not None and result.inference is not None and result.games


def test_without_inference_the_summary_has_no_spread_findings():
    req = request(game()).model_copy(update={"inference_options": InferenceOptions(enabled=False)})
    result = service(FakeLLM("{}", '{"fact_ids": []}')).analyze(req)
    assert result.bo3_claim_plan is None and result.inference is None
    assert "Verified teamsheet" not in result.answer and result.answer.startswith("### Result")


def test_a_series_that_lists_its_leads_does_not_say_it_found_no_answer():
    req = request(game()).model_copy(update={"question": "How did the leads change across the series?"})
    answer = service(FakeLLM("{}", '{"fact_ids": []}')).analyze(req).answer
    assert answer.startswith("### Game 1: Leads") and NOTHING_ELSE in answer and NOTHING_FITS not in answer


@pytest.mark.parametrize("bo3", [True, False])
def test_a_series_game_prints_no_model_text_and_bo1_free_text_is_unchanged(sample_chaos_path, bo3):
    from src.domain.models import AnalysisRequest
    from tests.conftest import build_evidence

    assembler = build_evidence(sample_chaos_path)
    req = AnalysisRequest(session_id="units", replay_raw_text=game(), question="What if they held other items?",
                          series_context={"game": 1} if bo3 else None)
    state = assembler.prepare(ShowdownReplayParser(), req)
    evidence = assembler.assemble(request=req, game_state=state, selection=SelectionPlan(), history=[])
    calls = []

    def explain(correction):
        calls.append(correction)
        return "Recommended EVs: 252 SpA / 252 Spe."

    answer, _ = assembler.explain_within_regulation(explain, evidence, state)
    if bo3:  # the game review is written by code; the model's text is never printed (ADR-112)
        assert answer.startswith("### Result") and "252" not in answer
        assert len(calls) <= 2  # at most one correction; no call at all when the catalog is empty
    else:
        assert "252 SpA" in answer and len(calls) == 1


@pytest.mark.parametrize("lower,upper", [(0, 252), (0, 33), (-1, 32), (20, 19)])
def test_typed_summary_cannot_expose_legacy_or_invalid_stat_point_bounds(lower, upper):
    from pydantic import ValidationError

    from src.domain.bo3_inference.models import CandidateSummary, PointRange

    with pytest.raises(ValidationError, match="0-32"):
        CandidateSummary(pokemon_id="Alice:slot1", species="Garchomp", natures=("Adamant",),
                         basis="declarations", stat_points={"atk": PointRange(minimum=lower, maximum=upper)})


def test_marginal_bounds_are_not_rejected_for_summing_above_the_joint_budget():
    from src.domain.bo3_inference.models import STATS, CandidateSummary, PointRange

    summary = CandidateSummary(pokemon_id="Alice:slot1", species="Garchomp", natures=("Adamant",),
        basis="declarations", stat_points={stat: PointRange(minimum=0, maximum=32) for stat in STATS})
    assert sum(bound.maximum for bound in summary.stat_points.values()) == 192


@pytest.mark.parametrize("bo3", [True, False])
def test_bo3_games_send_no_usage_spreads(sample_chaos_path, bo3):
    from src.domain.models import AnalysisRequest
    from src.services.explanation import build_explanation_context, build_explanation_input
    from tests.conftest import build_evidence

    assembler = build_evidence(sample_chaos_path)
    req = AnalysisRequest(session_id="context", replay_raw_text=game(), series_context={"game": 1} if bo3 else None)
    state = assembler.prepare(ShowdownReplayParser(), req)
    evidence = assembler.assemble(request=req, game_state=state, selection=SelectionPlan(), history=[])
    if bo3:  # a series game sends only its fact catalog: no usage spreads at all (ADR-112)
        sent = build_explanation_input("", evidence)
        assert "review_catalog" in sent and "top_spreads" not in sent and "meta_context" not in sent
    else:
        projected = build_explanation_context(evidence)
        assert all("top_spreads" in stat for stat in projected["meta_context"]["pokemon_stats"].values())
    assert all(hasattr(stat, "top_spreads") for stat in evidence.meta_context.pokemon_stats.values())

