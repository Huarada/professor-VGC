"""Stable, browser-facing views of analysis results and deterministic findings."""

from __future__ import annotations

from typing import Any

from src.domain.bo3_inference.citations import bound_evidence, describe_hit
from src.domain.bo3_inference.interpretation import interpret_checkpoint
from src.domain.bo3_inference.models import Bo3InferenceEvidence, InferenceCheckpoint
from src.domain.models import AnalysisResult
from src.domain.replay_view_models import BattleReplay
from src.domain.series import Bo3AnalysisResult, Bo3Evidence
from src.services.review_answer import top_change


def checkpoint_view(checkpoint: InferenceCheckpoint, inference: Bo3InferenceEvidence) -> dict[str, Any]:
    """One checkpoint's findings; each narrowed bound carries the hits behind it and whether one hit proves it alone
    or they only do together (ADR-123), the same text the Streamlit page showed."""
    view = interpret_checkpoint(checkpoint).model_dump(mode="json")
    summaries = {summary.pokemon_id: summary for summary in checkpoint.summaries}
    for entry in view["pokemon"]:
        evidence: dict[str, str] = {}
        summary = summaries.get(entry["pokemon_id"])
        for stat, change in entry["range_reductions"].items():
            if summary is None or not change or not change["removed_integer_values"]:
                continue
            label, hits = bound_evidence(checkpoint, summary, stat, inference.damage_citations)
            if hits:
                evidence[stat] = label + ": " + "; ".join(describe_hit(hit, (entry["pokemon_id"], stat)) for hit in hits) + "."
        entry["bound_evidence"] = evidence
    return view


def inference_view(inference: Bo3InferenceEvidence | None) -> dict[str, Any] | None:
    if inference is None:
        return None
    return {
        "iv_policy": inference.iv_policy,
        "units": inference.units,
        "perspective": inference.perspective,
        "continuity": inference.continuity,
        "limitations": list(inference.limitations),
        "checkpoints": [checkpoint_view(checkpoint, inference)
                        for checkpoint in inference.checkpoints if checkpoint.phase == "after_game"],
        "damage_citations": [citation.model_dump(mode="json") for citation in inference.damage_citations],
    }


def preview_view(evidence: Bo3Evidence, inference: Bo3InferenceEvidence | None) -> dict[str, Any]:
    return {"schema_version": 1, "mode": "bo3", "evidence": evidence.model_dump(mode="json"),
            "inference": inference_view(inference)}


def game_view(result: AnalysisResult, replay: BattleReplay, number: int) -> dict[str, Any]:
    # warnings: custom-rules and regulation notices (ADR-116) and sentences removed for contradicting the log (ADR-095).
    change = top_change(result.review_catalog, result.answer)
    return {"number": number, "answer": result.answer, "warnings": list(result.regulation_warnings),
            "top_change": change.model_dump(include={"turn", "text", "reason", "effect"}) if change else None,
            "battle_result": result.battle_result,
            "regulation": result.regulation.model_dump(mode="json") if result.regulation else None,
            "verdicts": [item.model_dump(mode="json") for item in result.verdicts],
            "turn_checks": [item.model_dump(mode="json") for item in result.turn_checks],
            "protect_reads": [item.model_dump(mode="json") for item in result.protect_reads],
            "replay": replay.model_dump(mode="json")}


def bo1_view(result: AnalysisResult, replay: BattleReplay) -> dict[str, Any]:
    return {"schema_version": 1, "mode": "bo1", "answer": result.answer,
            "game": game_view(result, replay, 1)}


def bo3_view(result: Bo3AnalysisResult, replays: list[BattleReplay]) -> dict[str, Any]:
    return {"schema_version": 1, "mode": "bo3", "answer": result.answer,
            "preview": preview_view(result.evidence, result.inference),
            "games": [game_view(game, replay, number) for number, (game, replay)
                      in enumerate(zip(result.games, replays), 1)]}
