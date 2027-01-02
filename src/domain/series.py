"""Contracts for ordered BO3 review, separate from single-battle analysis."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.domain.telemetry import LLMCall
from src.domain.bo3_inference.models import Bo3InferenceEvidence, InferenceOptions
from src.domain.exceptions import SeriesValidationError
from src.domain.models import AnalysisResult
from src.domain.narrative_claims import NarrativeClaimPlan


class Bo3AnalysisRequest(BaseModel):
    """One to three replays in game order; one game is an incomplete series."""

    session_id: str
    games: list[dict[str, Any] | str]
    question: str = ""
    player: str = ""
    provider: str = "openai"
    teamsheet: dict[str, Any] | str | None = None
    inference_options: InferenceOptions = Field(default_factory=InferenceOptions)

    @field_validator("games")
    @classmethod
    def _bounded_games(cls, games: list[dict[str, Any] | str]) -> list[dict[str, Any] | str]:
        if not 1 <= len(games) <= 3:
            raise SeriesValidationError("A BO3 review needs one to three replays in game order.")
        return games


class SeriesGameEvidence(BaseModel):
    """Observed game facts; player names are stable even when p1/p2 swap."""

    model_config = ConfigDict(frozen=True)

    number: int
    winner: str | None = None
    score_before: dict[str, int]
    score_after: dict[str, int]
    players_by_side: dict[str, str]
    leads: dict[str, list[str]]
    brought: dict[str, list[str]]
    revealed: dict[str, dict[str, dict[str, list[str]]]]
    known_before: list[dict[str, Any]] = Field(default_factory=list)
    lead_changes: list[str] = Field(default_factory=list)


class Bo3Evidence(BaseModel):
    """A score is final only after two wins; absent games are never inferred."""

    model_config = ConfigDict(frozen=True)

    format_id: str
    players: list[str]
    games: list[SeriesGameEvidence]
    score: dict[str, int]
    complete: bool
    winner: str | None = None
    limitations: list[str] = Field(default_factory=list)


class Bo3ReviewTiming(BaseModel):
    """Per-game latency diagnostics; no prompts, arguments or model responses."""

    game: int = Field(ge=1, le=3)
    backend: str
    total_seconds: float = Field(ge=0)
    selection_seconds: float = Field(ge=0)
    evidence_seconds: float = Field(ge=0)
    explanation_seconds: float = Field(ge=0)
    model_calls: int = Field(ge=0)
    model_seconds: float = Field(ge=0)
    tool_calls: int = Field(ge=0)
    tool_seconds: float = Field(ge=0)
    tool_counts: dict[str, int] = Field(default_factory=dict)


class Bo3AnalysisResult(BaseModel):
    """UI DTO: deterministic series evidence and independent per-game reviews."""

    summary_llm_usage: list[LLMCall] = Field(default_factory=list)
    """Model calls of the series summary; each game result keeps its own (ADR-127)."""

    bo3_claim_plan: NarrativeClaimPlan | None = None
    session_id: str
    answer: str
    evidence: Bo3Evidence
    games: list[AnalysisResult]
    inference: Bo3InferenceEvidence | None = None
    review_timings: list[Bo3ReviewTiming] = Field(default_factory=list)
    inference_seconds: float | None = None
    reviews_wall_seconds: float | None = None
    synthesis_seconds: float | None = None
