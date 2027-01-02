"""Composition root — the ONLY place concrete adapters are instantiated."""

from __future__ import annotations

import threading
from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING

from src.adapters.calc.candidate_projection import SmogonCandidateProjectionAdapter
from src.adapters.calc.smogon_calc_adapter import SmogonCalcAdapter
from src.adapters.chaos.chaos_adapter import ChaosAdapter
from src.adapters.chaos.chaos_repository import (
    ChaosRepository,
    ChaosRepositoryLike,
    StrictRegulationRepository,
)
from src.adapters.chaos.firestore_chaos_repository import FirestoreChaosRepository
from src.adapters.chaos.smogon_download import NotPublishedError, download_usage_data, metagame
from src.adapters.firestore_client import build_firestore_client
from src.adapters.llm.adk_provider import build_adk_model
from src.adapters.llm.adk_tools import build_adk_tools
from src.adapters.llm.evidence_tools import EvidenceTools
from src.adapters.llm.gemini_embedding_provider import GeminiEmbeddingProvider
from src.adapters.llm.gemini_provider import GeminiProvider
from src.adapters.llm.langchain_provider import build_chat_model
from src.adapters.llm.langchain_tools import build_langchain_tools
from src.adapters.llm.openai_embedding_provider import OpenAIEmbeddingProvider
from src.adapters.llm.openai_provider import OpenAIProvider
from src.adapters.llm.prompts import FilePromptRepository
from src.adapters.memory.conversation_memory import InMemoryConversationMemory
from src.adapters.node_ipc import NodeIpcClient
from src.adapters.parsers.showdown_parser import (
    ShowdownReplayParser,
    parse_replay_for_viewer,
)
from src.adapters.replay_url_fetcher import fetch_replay_json, normalize_replay_json_url
from src.adapters.series_replay_index import JsonSeriesReplayIndex
from src.adapters.showdown_series_gateway import ShowdownSeriesGateway
from src.adapters.smogon.composite_strategy import CompositeStrategyProvider
from src.adapters.smogon.semantic_strategy_retriever import SemanticStrategyRetriever
from src.adapters.smogon.smogon_dex_adapter import SmogonDexAdapter
from src.adapters.smogon.smogon_strategy_adapter import ChaosStrategyAdapter
from src.adapters.teamsheet.json_teamsheet import JsonTeamSheetParser
from src.adapters.teamsheet.showdown_teamsheet import ShowdownTeamSheetParser
from src.adapters.usage.firestore_usage_quota import FirestoreUsageQuotaStore
from src.config import Settings, load_settings
from src.domain.bo3_inference.models import Bo3InferenceEvidence
from src.domain.champions import forbidden_references, require_champions_format
from src.domain.exceptions import ChaosDataError, ConfigurationError, UnsupportedRulesError
from src.domain.interfaces import (
    AnalysisPipeline,
    Bo3AnalysisPipeline,
    ConversationMemory,
    CountersSource,
    TeamFitSource,
    EmbeddingProvider,
    LLMProvider,
    ProgressReporter,
    PromptRepository,
    StrategyKnowledgeProvider,
)
from src.domain.models import AnalysisRequest
from src.domain.regulation import Regulation, RegulationScope, parse_regulation_setting
from src.domain.replay_view_models import BattleReplay
from src.domain.series import Bo3AnalysisRequest, Bo3Evidence
from src.domain.series_import import SeriesImportResult
from src.services.adk_orchestrator import AdkAnalysisOrchestrator
from src.services.analysis_service import AnalysisService
from src.services.bo3_inference.coordinator import Bo3InferenceCoordinator
from src.services.ground_truth import GroundTruthAssembler, parse_replay
from src.services.langchain_orchestrator import LangChainAnalysisOrchestrator
from src.services.regulation_guard import RegulationGuard
from src.services.selection_service import LLMSelectionService
from src.services.question_language import require_english
from src.services.series_analysis import Bo3AnalysisService, prepare_series
from src.services.series_import import SeriesReplayImporter
from src.services.usage_quota import UsageQuotaService

if TYPE_CHECKING:
    # langchain_core / google-adk stay lazy: the native path works without them.
    from google.adk.models import BaseLlm
    from langchain_core.language_models import BaseChatModel

_PROVIDERS = {"openai", "gemini"}
_ORCHESTRATORS = {"native", "langchain", "adk"}
_FETCH_COMMAND = "python scripts/fetch_usage_data.py"
_DOWNLOADING = threading.Lock()
"""One download at a time: two browser tabs may ask for the same new regulation."""


class Container:
    """Lazily wires and caches the object graph for one application instance."""

    def __init__(self, settings: Settings | None = None, *, memory: ConversationMemory | None = None) -> None:
        self._settings = settings or load_settings()
        self._candidate_projection: SmogonCandidateProjectionAdapter | None = None
        self._memory: ConversationMemory | None = memory
        self._calc: SmogonCalcAdapter | None = None
        self._dex: SmogonDexAdapter | None = None
        # One repository shared by chaos() and _chaos_strategy(), so reads aren't doubled.
        self._chaos_repo: ChaosRepository | FirestoreChaosRepository | None = None
        self._local_files: dict[str, int] = {}
        # One retriever per provider used, keeping its per-species embedding cache.
        self._semantic_retrievers: dict[str, SemanticStrategyRetriever] = {}
        self._usage_quota: UsageQuotaService | None = None
        self._quota_store: FirestoreUsageQuotaStore | None = None

    @property
    def settings(self) -> Settings:
        return self._settings

    def _resolve_provider(self, provider: str | None) -> str:
        """The requested BYOK provider name (default from settings), validated."""
        name = (provider or self._settings.default_provider).lower()
        if name not in _PROVIDERS:
            raise ConfigurationError(
                f"Unknown provider '{name}'. Available: {sorted(_PROVIDERS)}"
            )
        return name

    def prompts(self) -> PromptRepository:
        return FilePromptRepository()

    def memory(self) -> ConversationMemory:
        if self._memory is None:
            self._memory = InMemoryConversationMemory()
        return self._memory

    @staticmethod
    def firestore_memory(project: str, database: str) -> ConversationMemory:
        """Conversation memory shared by the cloud web instances."""
        from src.adapters.memory.firestore_conversation_memory import FirestoreConversationMemory

        return FirestoreConversationMemory(project, database)

    @staticmethod
    def sqlite_memory(path: Path) -> ConversationMemory:
        """Conversation memory of the local web server."""
        from src.adapters.memory.sqlite_conversation_memory import SqliteConversationMemory

        return SqliteConversationMemory(path)

    def calc_engine(self) -> SmogonCalcAdapter:
        if self._calc is None:
            self._calc = SmogonCalcAdapter(
                server_script=self._settings.calc_server_script,
                node_binary=self._settings.node_binary,
                gen=0,
                timeout_seconds=self._settings.calc_timeout_seconds,
            )
        return self._calc

    def chaos_repository(self) -> ChaosRepositoryLike:
        """The configured Chaos data source (DATA.md), built once and shared by the Chaos adapters.

        Raises:
            ChaosDataError: The local source has no usable file.
        """
        if self._settings.chaos_source == "local" and (files := self._local_data_files()) != self._local_files:
            self._chaos_repo = None  # downloaded since: a worker thread keeps its container between jobs
            self._local_files = files
        if self._chaos_repo is None and self._settings.chaos_source == "local":
            try:
                self._chaos_repo = ChaosRepository(self._local_data_folder(), reg_fallback_depth=self._settings.reg_fallback_depth)
            except ChaosDataError as exc:
                raise ChaosDataError(f"The Smogon usage data is missing or cannot be read. Run: {_FETCH_COMMAND} ({exc})") from exc
        if self._chaos_repo is None:
            self._chaos_repo = FirestoreChaosRepository(
                self._settings.firestore_project_id or "",
                database_id=self._settings.firestore_database_id,
                collection=self._settings.firestore_chaos_collection,
                credentials_path=self._settings.firestore_credentials_path,
                grpc_ca_bundle_path=self._settings.firestore_grpc_ca_bundle_path,
                reg_fallback_depth=self._settings.reg_fallback_depth,
            )
        return self._chaos_repo

    def _local_data_folder(self) -> Path:
        return self._settings.project_root / "data" / "chaos-cache"

    def _local_data_files(self) -> dict[str, int]:
        """Each local data file and when it changed."""
        return {path.name: path.stat().st_mtime_ns for path in self._local_data_folder().glob("*.json")}

    def _has_local_data(self, format_id: str | None) -> bool:
        """Whether a local file covers a format (any format when None). By name: reading them all takes seconds."""
        return any(format_id in (None, metagame(name)) for name in self._local_data_files())

    def _require_local_data(self, regulation: Regulation | None) -> None:
        """Download the usage data of a game's regulation when this computer lacks it (ADR-176). Without the data the
        answer would use another regulation's.

        Raises:
            ChaosDataError: Smogon has no data for it yet, or it could not be downloaded.
        """
        format_id = regulation.format_id if regulation else None
        if self._settings.chaos_source != "local" or self._has_local_data(format_id):
            return
        label = regulation.label if regulation else "VGC"
        with _DOWNLOADING:
            if self._has_local_data(format_id):
                return
            try:
                download_usage_data(format_id, self._local_data_folder())
            except NotPublishedError as exc:
                raise ChaosDataError(f"Smogon has not published usage data for {label} yet, so this battle cannot be reviewed. "
                                     "New data comes out at the start of each month.") from exc
            except ChaosDataError as exc:
                raise ChaosDataError(f"The {label} usage data could not be downloaded from Smogon. Check your internet "
                                     f"connection and try again. ({exc})") from exc

    def _scoped_repository(self, strict: bool) -> ChaosRepositoryLike:
        repository = self.chaos_repository()
        return StrictRegulationRepository(repository) if strict else repository

    def chaos(self, *, strict: bool = False) -> ChaosAdapter:
        """Chaos usage stats; ``strict`` = never leave the requested regulation
        (no fallback to other regulations), used when the controller pins one."""
        return ChaosAdapter(
            repository=self._scoped_repository(strict), top_n=self._settings.chaos_top_n
        )

    def _chaos_strategy(self, *, strict: bool = False) -> ChaosStrategyAdapter:
        return ChaosStrategyAdapter(repository=self._scoped_repository(strict))

    def regulation(self, value: str | None = None) -> Regulation | None:
        """The pinned regulation for ``value`` (default: the configured
        controller), or None for "auto"."""
        return parse_regulation_setting(
            value or self._settings.regulation, self._settings.regulation_format_prefix
        )

    def regulation_choices(self) -> dict[str, str]:
        """Controller options for the UI: value -> label."""
        prefix = self._settings.regulation_format_prefix
        choices = {"auto": "Auto (the replay's regulation)"}
        for code in ("mb", "mc"):
            regulation = parse_regulation_setting(code, prefix)
            if regulation is not None:
                choices[code] = f"{regulation.label} only"
        return choices

    def smogon_dex(self) -> SmogonDexAdapter | None:
        """Official @pkmn/smogon adapter (None when disabled)."""
        if not self._settings.use_smogon_dex:
            return None
        if self._dex is None:
            self._dex = SmogonDexAdapter(
                server_script=self._settings.smogon_dex_script,
                node_binary=self._settings.node_binary,
                gen=self._settings.calc_gen,
                timeout_seconds=self._settings.smogon_dex_timeout_seconds,
            )
        return self._dex

    def build_embedding_provider(self, provider: str | None = None) -> EmbeddingProvider:
        """Instantiate the requested BYOK provider for embeddings (same key
        as chat completions — see PROFESSORVGC_USE_SEMANTIC_STRATEGY)."""
        name = self._resolve_provider(provider)
        if name == "openai":
            return OpenAIEmbeddingProvider(
                api_key=self._settings.openai_api_key,
                model=self._settings.openai_embedding_model,
            )
        return GeminiEmbeddingProvider(
            api_key=self._settings.gemini_api_key,
            model=self._settings.gemini_embedding_model,
        )

    def _semantic_dex(
        self, provider: str | None, dex: SmogonDexAdapter
    ) -> StrategyKnowledgeProvider:
        """``dex`` wrapped with semantic retrieval when enabled (ADR-027), cached per
        provider so its embedding cache survives across turns.
        """
        if not self._settings.use_semantic_strategy:
            return dex
        name = self._resolve_provider(provider)
        cached = self._semantic_retrievers.get(name)
        if cached is None:
            cached = SemanticStrategyRetriever(
                dex,
                self.build_embedding_provider(name),
                top_k=self._settings.semantic_strategy_top_k,
            )
            self._semantic_retrievers[name] = cached
        return cached

    def strategy(
        self, provider: str | None = None, *, strict: bool = False
    ) -> StrategyKnowledgeProvider:
        """Official Smogon analyses with Chaos fallback, or Chaos only; ``provider``
        picks the key for semantic retrieval.
        """
        chaos = self._chaos_strategy(strict=strict)
        dex = self.smogon_dex()
        if dex is not None:
            primary = self._semantic_dex(provider, dex)
            return CompositeStrategyProvider(primary=primary, fallback=chaos)
        return chaos

    def build_llm(self, provider: str | None = None, *, thinking_level: str | None = None) -> LLMProvider:
        """Instantiate the requested BYOK provider (direct SDK, native path)."""
        name = self._resolve_provider(provider)
        if name == "openai":
            return OpenAIProvider(
                api_key=self._settings.openai_api_key, model=self._settings.openai_model
            )
        return GeminiProvider(
            api_key=self._settings.gemini_api_key, model=self._settings.gemini_model,
            timeout_seconds=self._settings.gemini_request_timeout_seconds,
            total_timeout_seconds=self._settings.gemini_total_timeout_seconds,
            thinking_level=thinking_level,
        )

    def build_chat_model(self, provider: str | None = None, *, thinking_level: str | None = None) -> BaseChatModel:
        """Instantiate the requested BYOK provider as a LangChain chat model."""
        return build_chat_model(self._resolve_provider(provider), self._settings, thinking_level=thinking_level)

    def build_adk_model(self, provider: str | None = None) -> "str | BaseLlm":
        """Instantiate the requested BYOK provider as a Google ADK model."""
        return build_adk_model(self._resolve_provider(provider), self._settings)

    def evidence_tools(
        self, provider: str | None = None, scope: RegulationScope | None = None
    ) -> EvidenceTools:
        """The agents' on-demand deterministic tools (one framework-agnostic
        core), bound to the same regulation scope as the evidence stage."""
        scope = scope or RegulationScope(self.regulation())
        chaos = self.chaos(strict=scope.strict)
        return EvidenceTools(
            calc_engine=self.calc_engine(),
            meta_provider=chaos,
            strategy_provider=self.strategy(provider, strict=scope.strict),
            default_gen=0,
            scope=scope,
            regulation_catalog=chaos,
        )

    def ground_truth(
        self, provider: str | None = None, scope: RegulationScope | None = None
    ) -> GroundTruthAssembler:
        """The deterministic evidence stage shared by every orchestrator,
        bound to a regulation scope (pinned by the controller, or auto)."""
        scope = scope or RegulationScope(self.regulation())
        chaos = self.chaos(strict=scope.strict)
        calc = self.calc_engine()
        return GroundTruthAssembler(
            meta_provider=chaos,
            calc_engine=calc,
            strategy_provider=self.strategy(provider, strict=scope.strict),
            default_gen=0,
            suggestion_source=self.smogon_dex(),
            scope=scope,
            regulation_catalog=chaos,
            guard=RegulationGuard(calc, self._settings.calc_gen),
            prefetch_enabled=self._settings.bo3_prefetch_context,
            dex=calc,
            counters_source=chaos if isinstance(chaos, CountersSource) else None,
            fit_source=chaos if isinstance(chaos, TeamFitSource) else None,
            analysis_source=self.smogon_dex(),
            reference_formats=self._settings.smogon_reference_formats,
        )

    def build_native_pipeline(
        self, provider: str | None = None, regulation: str | None = None,
        *, thinking_level: str | None = None,
    ) -> AnalysisPipeline:
        """Assemble the hand-rolled :class:`AnalysisService`."""
        name = self._resolve_provider(provider)
        llm = self.build_llm(name, thinking_level=thinking_level)
        prompts = self.prompts()
        return AnalysisService(
            parser=ShowdownReplayParser(),
            selector=LLMSelectionService(llm, prompts=prompts, temperature=0.0),
            evidence=self.ground_truth(name, RegulationScope(self.regulation(regulation))),
            llm=llm,
            memory=self.memory(),
            prompts=prompts,
        )

    def build_langchain_pipeline(
        self, provider: str | None = None, regulation: str | None = None,
        *, thinking_level: str | None = None,
    ) -> AnalysisPipeline:
        """Assemble the LangChain LCEL orchestrator."""
        name = self._resolve_provider(provider)
        scope = RegulationScope(self.regulation(regulation))
        return LangChainAnalysisOrchestrator(
            parser=ShowdownReplayParser(),
            chat_model=self.build_chat_model(name, thinking_level=thinking_level),
            evidence=self.ground_truth(name, scope),
            memory=self.memory(),
            prompts=self.prompts(),
            tools=build_langchain_tools(self.evidence_tools(name, scope)),
            provider_name=f"langchain:{name}",
        )

    def build_adk_pipeline(
        self, provider: str | None = None, regulation: str | None = None,
        *, thinking_level: str | None = None,
    ) -> AnalysisPipeline:
        """Assemble the Google ADK orchestrator (default backend)."""
        name = self._resolve_provider(provider)
        scope = RegulationScope(self.regulation(regulation))
        return AdkAnalysisOrchestrator(
            parser=ShowdownReplayParser(),
            model=self.build_adk_model(name),
            evidence=self.ground_truth(name, scope),
            memory=self.memory(),
            prompts=self.prompts(),
            tools=build_adk_tools(self.evidence_tools(name, scope)),
            provider_name=f"adk:{name}",
            agent_timeout_seconds=self._settings.agent_timeout_seconds,
            thinking_level=thinking_level,
        )

    def build_pipeline(
        self,
        provider: str | None = None,
        orchestrator: str | None = None,
        regulation: str | None = None,
        *, thinking_level: str | None = None,
    ) -> AnalysisPipeline:
        """Assemble the configured pipeline (orchestrator-agnostic entrypoint).

        ``regulation`` overrides the configured controller for this pipeline:
        "auto", a code such as "mb"/"mc", or a full format id.
        """
        backend = (orchestrator or self._settings.orchestrator).lower()
        if backend not in _ORCHESTRATORS:
            raise ConfigurationError(
                f"Unknown orchestrator '{backend}'. Available: {sorted(_ORCHESTRATORS)}"
            )
        if backend == "adk":
            return self.build_adk_pipeline(provider, regulation, thinking_level=thinking_level)
        if backend == "langchain":
            return self.build_langchain_pipeline(provider, regulation, thinking_level=thinking_level)
        return self.build_native_pipeline(provider, regulation, thinking_level=thinking_level)

    def validate_series(self, request: Bo3AnalysisRequest, regulation: str | None = None) -> Bo3Evidence:
        """Validate the entire ordered series before consuming quota or calling an LLM."""
        require_english(request.question)
        evidence, games = prepare_series(ShowdownReplayParser(), request, self.regulation(regulation))
        if request.inference_options.enabled:
            self.bo3_inference().validate(request, evidence, games)
        self._require_local_data(Regulation.from_format(evidence.format_id))
        return evidence

    def bo3_inference(self, *, progress: ProgressReporter | None = None) -> Bo3InferenceCoordinator:
        """The separate deterministic inference stage; never wired into BO1."""
        if self._candidate_projection is None:
            self._candidate_projection = SmogonCandidateProjectionAdapter(ipc=NodeIpcClient(
                server_script=self._settings.calc_server_script, node_binary=self._settings.node_binary,
                timeout_seconds=self._settings.calc_timeout_seconds,
            ), table_workers=self._settings.bo3_table_workers)
        return Bo3InferenceCoordinator(sheets=JsonTeamSheetParser(), projection=self._candidate_projection,
                                       public_sheets=ShowdownTeamSheetParser(), attributes=self._candidate_projection,
                                       progress=progress)

    def build_bo3_pipeline(
        self, provider: str | None = None, orchestrator: str | None = None,
        regulation: str | None = None, *, progress: ProgressReporter | None = None,
        thinking_level: str = "low",
        on_deterministic_ready: Callable[[Bo3Evidence, Bo3InferenceEvidence | None], None] | None = None,
    ) -> Bo3AnalysisPipeline:
        """BO3 is a separate use case composed over fresh BO1 pipelines."""
        if thinking_level not in ("low", "medium"):
            raise ConfigurationError("BO3 Gemini thinking level must be low or medium.")
        level = thinking_level if self._resolve_provider(provider) == "gemini" else None
        return Bo3AnalysisService(
            parser=ShowdownReplayParser(),
            pipeline_factory=lambda: self.build_pipeline(provider, orchestrator, regulation,
                                                         thinking_level=level),
            llm=self.build_llm(provider, thinking_level=level), prompts=self.prompts(),
            pinned=self.regulation(regulation),
            memory=self.memory(),
            inference=self.bo3_inference(progress=progress), progress=progress,
            parallel_reviews=self._settings.bo3_parallel_reviews,
            overlap_synthesis=self._settings.bo3_overlap_synthesis,
            on_deterministic_ready=on_deterministic_ready,
        )

    def usage_quota(self) -> UsageQuotaService:
        """The daily quota per visitor and for the site (ADR-036, ADR-140); a no-op without a limit.

        Raises:
            ConfigurationError: A limit is set without a usage_quota_secret,
                or the Firestore client cannot be built.
        """
        if self._usage_quota is None:
            limits = {"gemini": self._settings.gemini_daily_analysis_limit,
                      "openai": self._settings.openai_daily_analysis_limit}
            total = self._settings.total_daily_analysis_limit
            secret = self._settings.usage_quota_secret or ""
            if total or any(limits.values()):
                if not secret:
                    raise ConfigurationError(
                        "PROFESSORVGC_USAGE_QUOTA_SECRET is required when a daily "
                        "analysis limit is set (it keys the visitor HMAC)."
                    )
                client = build_firestore_client(
                    self._settings.firestore_project_id or "",
                    self._settings.firestore_database_id,
                    self._settings.firestore_credentials_path,
                    self._settings.firestore_grpc_ca_bundle_path,
                )
                self._quota_store = FirestoreUsageQuotaStore(
                    client, collection=self._settings.usage_quota_collection
                )
            self._usage_quota = UsageQuotaService(self._quota_store, limits, secret=secret, total_limit=total)
        return self._usage_quota

    def data_warnings(self) -> list[str]:
        """Chaos tiers refused because their data names another format (only
        once the repository has been built by an analysis)."""
        if self._chaos_repo is None:
            return []
        command = (_FETCH_COMMAND if self._settings.chaos_source == "local"
                   else "scripts/sync_smogon_chaos_to_firestore.py")
        return [
            f"Chaos tier '{tier}' was ignored: it {reason}. Get it again from Smogon ({command})."
            for tier, reason in self._chaos_repo.rejected_tiers.items()
        ]

    def import_bo3_replays(self, text: str) -> SeriesImportResult:
        """Acquire and validate public BO3 replays without quota or model usage."""
        return SeriesReplayImporter(gateway=ShowdownSeriesGateway(), parser=ShowdownReplayParser(),
                                    public_sheets=ShowdownTeamSheetParser(),
                                    index=JsonSeriesReplayIndex(path=self._settings.project_root / ".cache" /
                                                               "bo3-series" / "index.json")).import_series(text)

    @staticmethod
    def resolve_replay_text(text: str) -> str:
        """The pasted text, or the replay JSON when it is a Showdown replay URL.

        Raises:
            ReplayFetchError: The URL was recognized but could not be fetched.
        """
        url = normalize_replay_json_url(text) if text else None
        return fetch_replay_json(url) if url is not None else text

    def validate_request(self, request: AnalysisRequest, regulation: str | None = None) -> None:
        """Every refusal that costs nothing, up front: the replay must be
        readable and belong to the pinned regulation. Run before the usage
        quota is spent, so an unusable input never costs an analysis.

        Raises:
            UnsupportedLanguageError: The question is not in English.
            LogParsingError: The replay cannot be read.
            RegulationMismatchError: Pinned regulation and replay disagree.
            ChaosDataError: Local usage data is missing for this regulation.
        """
        require_english(request.question)
        game_state = parse_replay(ShowdownReplayParser(), request)
        require_champions_format(game_state.format_id)
        if forbidden_references(request.question):
            raise UnsupportedRulesError("Only Pokemon Champions coaching with Mega Evolution is supported.")
        has_replay = request.replay_json is not None or request.replay_raw_text is not None
        self._require_local_data(RegulationScope(self.regulation(regulation)).bind(
            game_state.format_id, has_replay=has_replay
        ))

    @staticmethod
    def parse_replay_for_viewer(text: str) -> BattleReplay:
        """Turn-by-turn view for the UI's battle panel (same log parser, ADR-037)."""
        return parse_replay_for_viewer(text)

    def shutdown(self) -> None:
        """Release long-lived resources (Node subprocesses, Firestore gRPC channel)."""
        if self._candidate_projection is not None:
            self._candidate_projection.close()
            self._candidate_projection = None
        if self._calc is not None:
            self._calc.close()
            self._calc = None
        if self._dex is not None:
            self._dex.close()
            self._dex = None
        if self._chaos_repo is not None:
            self._chaos_repo.close()
            self._chaos_repo = None
        if self._quota_store is not None:
            self._quota_store.close()
            self._quota_store = None
            self._usage_quota = None
