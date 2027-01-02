"""Abstract contracts (ports) for every external dependency.

Business logic (services) depends only on these ``Protocol`` types, never on
concrete adapters. Concrete infrastructure is injected at composition time
(see ``src/services/container.py``). This is the Dependency Inversion
Principle: swapping the calc engine, the LLM vendor or the memory backend
touches only an adapter, never the domain or the services.
"""

from __future__ import annotations

from typing import Any, Callable, Literal, Protocol, Sequence, runtime_checkable

from src.domain.bo3_inference.models import (
    AttributeBoundsRequest,
    AttributeEnvelope,
    DamageSupport,
    MoveSupport,
    ProjectionRequest,
    RuleProfile,
    TableRequest,
    TableSupport,
    TeamSheet,
)
from src.domain.exceptions import CalcEngineError
from src.domain.models import (
    AnalysisRequest,
    AnalysisResult,
    CalcRequest,
    CounterStat,
    ChatMessage,
    DamageResult,
    GameState,
    MetaContext,
    MoveInfo,
    PokemonMetaSummary,
    SelectionPlan,
    SmogonStrategy,
    TeamFit,
    SpeedComparison,
)
from src.domain.regulation import RegulationRoster
from src.domain.series import Bo3AnalysisRequest, Bo3AnalysisResult
from src.domain.series_import import ImportedReplay, ReplayLocation, SeriesRoomGame


@runtime_checkable
class ProgressReporter(Protocol):
    """Receive an actual application-stage transition without framework coupling."""

    def __call__(self, message: str, /) -> None: ...


@runtime_checkable
class ReplayTeamSheetParser(Protocol):
    """Extract only public, explicitly published team fields from replay protocol."""

    def parse(self, games: Sequence[dict[str, Any] | str]) -> TeamSheet:
        ...


@runtime_checkable
class SeriesReplayIndex(Protocol):
    """Persist only verified public replay references, never private links or battle logs."""

    def get(self, series_id: str) -> tuple[SeriesRoomGame, ...]:
        ...

    def put(self, series_id: str, games: tuple[SeriesRoomGame, ...]) -> None:
        ...


@runtime_checkable
class SeriesReplayGateway(Protocol):
    """Read public replay/room evidence; never log in or upload battles."""

    def locate(self, url: str) -> ReplayLocation:
        ...

    def replay(self, location: ReplayLocation) -> ImportedReplay:
        ...

    def room_games(self, series_id: str) -> tuple[SeriesRoomGame, ...]:
        ...

    def related(self, replay: ImportedReplay) -> tuple[ReplayLocation, ...]:
        ...


@runtime_checkable
class LogParser(Protocol):
    """Parses a raw Showdown replay/log into a deterministic GameState."""

    def parse(self, replay: dict[str, Any] | str) -> GameState:
        """Parse a replay into a structured :class:`GameState`.

        Raises:
            LogParsingError: If the replay cannot be interpreted.
        """
        ...


@runtime_checkable
class MetaStatsProvider(Protocol):
    """Provides compact metagame statistics for a set of species (Chaos)."""

    def build_match_context(
        self,
        species: Sequence[str],
        *,
        metagame: str | None = None,
        rating: int | None = None,
    ) -> MetaContext:
        """Build the consolidated metagame context for the given species.

        ``metagame`` selects the format (defaults to the newest available);
        ``rating`` selects the current ladder tier bracket. Raises:
            ChaosDataError: If the underlying dataset is missing/malformed.
        """
        ...


@runtime_checkable
class CalcEngineAdapter(Protocol):
    """Deterministic damage-calc engine (backed by Node ``@smogon/calc``)."""

    def calculate(self, request: CalcRequest) -> DamageResult:
        """Run a single deterministic damage calculation.

        Raises:
            CalcEngineError: On transport failure or invalid engine output.
        """
        ...

    def compare_speed(self, request: CalcRequest) -> SpeedComparison:
        """Deterministically compare the speed of attacker and defender.

        Raises:
            CalcEngineError: On transport failure or invalid engine output.
        """
        ...

    def move_info(self, gen: int, move: str) -> MoveInfo:
        """Static move data from the engine's dex (category, spread target,
        Protect-family, speed control) — never a hand-kept list.

        Raises:
            CalcEngineError: On transport failure or invalid engine output.
        """
        ...

    def forme_resolves(self, gen: int, species: str) -> bool:
        """Whether the engine has stats for this exact forme (e.g. a Mega);
        if not, callers fall back to base stats.

        Raises:
            CalcEngineError: On transport failure or invalid engine output.
        """
        ...

    def forme_ability(self, gen: int, species: str) -> str:
        """The ability a calculation gives this forme (a Mega's own); "" when it uses the set's (ADR-156).

        Raises:
            CalcEngineError: On transport failure or invalid engine output.
        """
        ...

    def close(self) -> None:
        """Release any long-lived engine resources (subprocess, sockets)."""
        ...


@runtime_checkable
class TeamFitSource(Protocol):
    """The usage data's "Teammates" tables (ADR-159)."""

    def get_team_fit(self, team: Sequence[str], *, metagame: str | None = None) -> tuple[list[TeamFit], str]:
        """The Pokemon that most often share a team with these, best first, and the tier read; ``([], "")`` without data."""
        ...


@runtime_checkable
class CountersSource(Protocol):
    """The usage data's "Checks and Counters" table (ADR-133)."""

    def get_counters(
        self, species: str, *, metagame: str | None = None, usable: Callable[[CounterStat], bool] | None = None,
    ) -> tuple[list[CounterStat], str]:
        """Every listed counter of ``species`` from the highest rating tier of the format that has the table, and that
        tier's label; ``([], "")`` when no tier has it. With ``usable``, a tier needs one counter that passes it."""
        ...


@runtime_checkable
class SmogonAnalysisSource(Protocol):
    """Smogon's official written analyses for one format (ADR-133)."""

    def get_analyses_raw(self, species: str, *, metagame: str | None = None) -> list[dict[str, Any]]:
        """The analyses for exactly that format; empty when Smogon has none."""
        ...


@runtime_checkable
class StrategyKnowledgeProvider(Protocol):
    """Narrative strategy/archetype knowledge from Smogon."""

    def get_strategy(
        self, species: str, *, metagame: str | None = None, question: str | None = None
    ) -> SmogonStrategy:
        """Return strategy knowledge for a species (walks reg fallback).

        Args:
            species: The Pokemon species to look up.
            metagame: Format id, for regulation-fallback resolution.
            question: The user's question, if any. May only narrow which
                prose becomes ``overview``; never changes structured fields.

        Raises:
            StrategyKnowledgeError: If the source is unavailable.
        """
        ...


@runtime_checkable
class RegulationCatalog(Protocol):
    """Which Pokemon belong to a regulation, from that regulation's own data."""

    def roster(self, format_id: str) -> RegulationRoster:
        """The regulation's legal species (from its own tiers only — empty when
        it has no data loaded, never another format's) plus every species the
        other regulations of the same game list.

        Raises:
            ChaosDataError: If the underlying dataset is unavailable.
        """
        ...


@runtime_checkable
class SpeciesCatalog(Protocol):
    """Every species name the engine knows, to recognize Pokemon in prose."""

    def species_names(self, gen: int) -> list[str]:
        """Display names (e.g. ``"Iron Hands"``, ``"Charizard-Mega-Y"``).

        Raises:
            CalcEngineError: On transport failure or invalid engine output.
        """
        ...


@runtime_checkable
class DexCatalog(Protocol):
    """The items and abilities the engine knows in a generation (0 = Champions)."""

    def dex_names(self, gen: int, kind: Literal["items", "abilities"]) -> list[str]:
        """Display names (e.g. ``"Focus Sash"``).

        Raises:
            CalcEngineError: On transport failure or invalid engine output.
        """
        ...


@runtime_checkable
class SmogonSuggestionSource(Protocol):
    """Official Smogon sets/usage stats used for team-improvement suggestions."""

    def get_sets(self, species: str, *, metagame: str | None = None) -> list[dict[str, Any]]:
        """Official competitive sets for a species.

        Raises:
            StrategyKnowledgeError: If the source is unavailable.
        """
        ...

    def get_stats(self, species: str, *, metagame: str | None = None) -> PokemonMetaSummary:
        """Official usage statistics for a species.

        Raises:
            StrategyKnowledgeError: If the source is unavailable.
        """
        ...

    def get_teammates(self, species: str, *, metagame: str | None = None) -> dict[str, float]:
        """Teammate usage percentages for a species.

        Raises:
            StrategyKnowledgeError: If the source is unavailable.
        """
        ...


@runtime_checkable
class PromptRepository(Protocol):
    """Source of the versioned prompt artifacts (never inlined in logic)."""

    def get(self, name: str) -> str:
        """Return the prompt text registered under ``name``.

        Raises:
            ConfigurationError: If no such prompt exists.
        """
        ...


@runtime_checkable
class EmbeddingProvider(Protocol):
    """Bring-your-own-key text embeddings (only for semantic Smogon retrieval)."""

    def embed(self, texts: Sequence[str]) -> list[list[float]]:
        """Return one embedding vector per input text, same order.

        Raises:
            LLMProviderError: On any transport/auth failure.
        """
        ...


@runtime_checkable
class ConversationMemory(Protocol):
    """Per-session conversational memory (the *NECESSITA MEMÓRIA* nodes)."""

    def load(self, session_id: str) -> list[ChatMessage]:
        """Return the ordered message history for a session."""
        ...

    def append(self, session_id: str, message: ChatMessage) -> None:
        """Append one message to a session's history."""
        ...

    def clear(self, session_id: str) -> None:
        """Drop all history for a session and for those nested under it (``{session_id}:...``)."""
        ...


@runtime_checkable
class LLMProvider(Protocol):
    """Bring-your-own-key LLM abstraction (OpenAI, Gemini, ...)."""

    name: str

    def complete(
        self,
        *,
        system: str,
        messages: Sequence[ChatMessage],
        temperature: float = 0.2,
        json_mode: bool = False,
    ) -> str:
        """Return a completion string for the given prompt.

        Raises:
            LLMProviderError: On transport-level failure.
        """
        ...


@runtime_checkable
class SelectionStrategy(Protocol):
    """1st AI: decide which species/matchups the question is about."""

    def select(
        self,
        *,
        request: AnalysisRequest,
        game_state: GameState,
        history: Sequence[ChatMessage],
    ) -> SelectionPlan:
        """Produce a focused :class:`SelectionPlan` (falls back to a
        deterministic plan when the model output is unusable)."""
        ...


@runtime_checkable
class AnalysisPipeline(Protocol):
    """End-to-end analysis port (native, LangChain and ADK implement it)."""

    def analyze(self, request: AnalysisRequest) -> AnalysisResult:
        """Run one full analysis turn and return the UI DTO."""
        ...


@runtime_checkable
class Bo3AnalysisPipeline(Protocol):
    """Ordered series use case; deliberately separate from the BO1 contract."""

    def analyze(self, request: Bo3AnalysisRequest) -> Bo3AnalysisResult:
        """Review independent games and synthesize their deterministic series evidence."""
        ...


@runtime_checkable
class TeamSheetParser(Protocol):
    """Parse declarations without filling hidden set information."""

    def parse(self, payload: dict[str, Any] | str | None) -> TeamSheet:
        ...


@runtime_checkable
class CandidateProjectionPort(Protocol):
    """Additional Champions support semantics; BO1's calc contract stays stable."""

    def rules(self) -> RuleProfile:
        ...

    def move_support(self, move: str) -> MoveSupport:
        ...

    def forme_abilities(self, formes: Sequence[str]) -> dict[str, str]:
        """Known single-ability Mega formes; omitted keys remain unresolved."""
        ...

    def project_batch(self, requests: Sequence[ProjectionRequest]) -> list[DamageSupport]:
        ...


@runtime_checkable
class CandidateTablePort(Protocol):
    """Optional bulk evaluation of one hit over its investment axes (ADR-068)."""

    def project_table(self, request: TableRequest) -> TableSupport:
        ...


@runtime_checkable
class CandidateTableBatchPort(Protocol):
    """Optional independent table projections with per-request failures."""

    @property
    def parallel_table_capacity(self) -> int:
        ...

    def project_tables(self, requests: Sequence[TableRequest]) -> list[TableSupport | CalcEngineError]:
        ...


@runtime_checkable
class AttributeProjectionPort(Protocol):
    """Derive six unboosted Champions attributes from necessary investment bounds."""

    def attributes_batch(self, requests: Sequence[AttributeBoundsRequest]) -> list[AttributeEnvelope]:
        ...


@runtime_checkable
class UsageQuotaStore(Protocol):
    """Atomic counter behind the usage quota; a bucket is one day's count of
    one visitor and provider, or of the whole site."""

    def claim(self, bucket: str, slots: int) -> int | None:
        """Atomically take the next slot and return its number, ``1..slots``; ``None`` if full."""
        ...

    def claimed(self, bucket: str, slots: int) -> int:
        """How many of ``bucket``'s ``slots`` are already taken."""
        ...
