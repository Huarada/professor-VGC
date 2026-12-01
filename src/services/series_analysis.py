"""Best-of-three coaching without changing the BO1 pipeline or battle state."""

from __future__ import annotations

import logging
import json
import time
import uuid
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from threading import Condition

from src.domain.bo3_inference.interpretation import interpret_checkpoint
from src.domain.bo3_inference.models import Bo3InferenceEvidence
from src.domain.bo3_inference.narration import coaching_context
from src.domain.champions import forbidden_references, require_champions_format
from src.domain.exceptions import (
    ContextTooLargeError,
    LLMProviderError,
    SeriesValidationError,
    UnsupportedRulesError,
)
from src.domain.interfaces import (
    AnalysisPipeline,
    ConversationMemory,
    LLMProvider,
    LogParser,
    ProgressReporter,
    PromptRepository,
    RegulationCatalog,
)
from src.domain.models import (
    AnalysisEvidence,
    AnalysisRequest,
    AnalysisResult,
    ChatMessage,
    GameState,
)
from src.domain.narrative_claims import NarrativeClaimPlan
from src.domain.regulation import Regulation, RegulationScope, normalize_species
from src.domain.series import (
    Bo3AnalysisRequest,
    Bo3AnalysisResult,
    Bo3Evidence,
    Bo3ReviewTiming,
    SeriesGameEvidence,
)
from src.services.bo3_claim_plan import (
    TOO_LARGE_NOTICE,
    build_claim_plan,
    prompt_claim_plan,
    render_claim_plan,
)
from src.services.bo3_evidence_publication import publish_to
from src.services.bo3_inference.coordinator import Bo3InferenceCoordinator
from src.services.bo3_prompt_context import (
    checked_bo3_message,
    compact_bo3_context,
    encode_context,
)
from src.services.bo3_review_telemetry import ReviewProfiler, active_review
from src.services.explanation import explain_bo3
from src.services.ground_truth import build_result, parse_replay
from src.services.regulation_guard import RegulationGuard


_LOGGER = logging.getLogger(__name__)


def _identity(name: str) -> str:
    return "".join(c for c in name.lower() if c.isalnum())


def _revealed(state: GameState, names: dict[str, str]) -> dict[str, dict[str, dict[str, list[str]]]]:
    """Only log-revealed facts; no Chaos guesses or end-of-game state carryover."""
    result: dict[str, dict[str, dict[str, list[str]]]] = {}
    for side in state.sides:
        result[names[side.player]] = {
            mon.species: {
                "moves": list(mon.moves),
                "abilities": [mon.ability] if mon.ability else [],
                "items": [mon.item] if mon.item else [],
                "formes": list(mon.battle_formes),
            }
            for mon in side.team if mon.species in side.brought()
        }
    # Consumed items can be absent from the final set but visible in snapshots.
    for event in state.outcome.events if state.outcome else []:
        if event.state is None:
            continue
        for side in state.sides:
            for species, facts in result[names[side.player]].items():
                mon = event.state.mon(side.player, species)
                if mon.item and mon.item not in facts["items"]:
                    facts["items"].append(mon.item)
    return result


def prepare_series(
    parser: LogParser, request: Bo3AnalysisRequest, pinned: Regulation | None = None,
) -> tuple[Bo3Evidence, list[GameState]]:
    """Validate every game before any paid call; preserve chronological knowledge."""
    if forbidden_references(request.question):
        raise UnsupportedRulesError("Only Pokemon Champions coaching with Mega Evolution is supported.")
    states = [parse_replay(parser, AnalysisRequest(session_id=request.session_id,
              replay_json=game if isinstance(game, dict) else None,
              replay_raw_text=game if isinstance(game, str) else None)) for game in request.games]
    players: list[str] = []
    identities: dict[str, str] = {}
    score: dict[str, int] = {}
    games: list[SeriesGameEvidence] = []
    regulation: Regulation | None = None
    fingerprints: set[str] = set()
    replay_ids: set[str] = set()
    last_started_at: int | None = None
    previews: dict[str, set[str]] = {}
    limitations: list[str] = []
    for number, (source, state) in enumerate(zip(request.games, states), 1):
        require_champions_format(state.format_id)
        current = RegulationScope(pinned).bind(state.format_id)
        if current is None or (regulation is not None and current != regulation):
            raise SeriesValidationError("Every BO3 replay must identify the same Champions regulation.")
        regulation = current
        if any(wins >= 2 for wins in score.values()):
            raise SeriesValidationError("A BO3 ends at two wins; a later game cannot belong to this series.")
        replay_id = state.replay_id or ""
        fingerprint = json.dumps(state.model_dump(mode="json", exclude={"rating", "replay_id"}), sort_keys=True)
        if fingerprint in fingerprints or (replay_id and replay_id in replay_ids):
            raise SeriesValidationError("The same game was supplied more than once.")
        fingerprints.add(fingerprint)
        if replay_id:
            replay_ids.add(replay_id)
        if state.started_at is not None:
            if last_started_at is not None and state.started_at < last_started_at:
                raise SeriesValidationError("BO3 games are out of chronological order according to battle timestamps.")
            last_started_at = state.started_at
        if len(state.sides) != 2 or {s.player for s in state.sides} != {"p1", "p2"}:
            raise SeriesValidationError("Each BO3 game must contain p1 and p2.")
        keys = [_identity(s.player_name) for s in state.sides]
        if not all(keys) or len(set(keys)) != 2:
            raise SeriesValidationError("BO3 needs two distinct player names to follow players across games.")
        if not players:
            players = [s.player_name for s in state.sides]
            identities = dict(zip(keys, players))
            score = dict.fromkeys(players, 0)
        if set(keys) != set(identities):
            raise SeriesValidationError("The same two players must appear in every BO3 game.")
        names = {s.player: identities[_identity(s.player_name)] for s in state.sides}
        before = dict(score)
        outcome = state.outcome
        if outcome is None or not outcome.events:
            raise SeriesValidationError("BO3 requires battle logs, not team-only JSON.")
        if outcome.winner_player is None and number < len(states):
            raise SeriesValidationError("Only the last supplied game may have an unknown result.")
        winner = names.get(outcome.winner_player or "")
        if winner:
            score[winner] += 1
        else:
            limitations.append(f"Game {number} has no recorded winner; its result remains unknown.")
        brought = {names[s.player]: list(s.brought()) for s in state.sides}
        if any(len(s.team) > 6 or len(s.brought()) > 4 for s in state.sides):
            raise SeriesValidationError("Champions teams have at most six Pokemon and bring at most four.")
        # Compare declared previews only; different bring-four choices are legal.
        raw = source if isinstance(source, str) else str(source.get("log", ""))
        for side in state.sides:
            if f"|poke|{side.player}|" in raw:
                team = {normalize_species(mon.species) for mon in side.team}
                name = names[side.player]
                if name in previews and previews[name] != team:
                    raise SeriesValidationError("A player's declared team changed between BO3 games.")
                previews[name] = team
        leads: dict[str, list[str]] = {name: [] for name in players}
        for event in outcome.events:
            if event.kind == "move":
                break
            if event.kind == "switch" and event.actor_player in names and event.actor:
                lead = leads[names[event.actor_player]]
                if event.actor not in lead and len(lead) < 2:
                    lead.append(event.actor)
        changes = [name for name in players if games and set(leads[name]) != set(games[-1].leads[name])]
        games.append(SeriesGameEvidence(
            number=number, winner=winner, score_before=before, score_after=dict(score),
            players_by_side=names, leads=leads, brought=brought, revealed=_revealed(state, names),
            known_before=[{"game": g.number, "revealed": g.revealed} for g in games],
            lead_changes=changes,
        ))
    assert regulation is not None  # Request validation requires at least one game.
    series_winner = next((name for name, wins in score.items() if wins == 2), None)
    if not series_winner:
        limitations.append("Incomplete series: no series winner can be asserted.")
    if any(state.started_at is None for state in states):
        limitations.append("Battle timestamps are missing for at least one game; the supplied order cannot be fully verified.")
    return Bo3Evidence(format_id=regulation.format_id, players=players, games=games,
                       score=score, complete=series_winner is not None, winner=series_winner,
                       limitations=limitations), states


class Bo3AnalysisService:
    """Review isolated games through any backend, then synthesize typed evidence."""

    def __init__(self, *, parser: LogParser, pipeline_factory: Callable[[], AnalysisPipeline],
                 llm: LLMProvider, prompts: PromptRepository, pinned: Regulation | None = None,
                 regulation_catalog: RegulationCatalog | None = None,
                 guard: RegulationGuard | None = None,
                 memory: ConversationMemory | None = None,
                 inference: Bo3InferenceCoordinator | None = None,
                 progress: ProgressReporter | None = None, parallel_reviews: int = 1,
                 overlap_synthesis: bool = True,
                 on_deterministic_ready: Callable[[Bo3Evidence, Bo3InferenceEvidence | None], None] | None = None) -> None:
        self._parser = parser
        # Game reviews are isolated (own request, session and pipeline), so they
        # may run concurrently; 1 keeps the sequential order and per-game progress.
        self._parallel_reviews = max(1, parallel_reviews)
        self._overlap_synthesis = overlap_synthesis
        self._pipeline_factory = pipeline_factory
        self._llm = llm
        self._system = prompts.get("series_system")
        self._pinned = pinned
        self._catalog = regulation_catalog
        self._guard = guard or RegulationGuard(None)
        self._memory = memory
        self._inference = inference
        self._progress = progress
        self._on_deterministic_ready = on_deterministic_ready

    def _report(self, message: str) -> None:
        if self._progress is not None:
            self._progress(message)

    def analyze(self, request: Bo3AnalysisRequest) -> Bo3AnalysisResult:
        inference_started = time.perf_counter()
        self._report("Stage 1 of 3 — Checking replay order, players, regulation and teamsheets...")
        evidence, states = prepare_series(self._parser, request, self._pinned)
        if self._inference and request.inference_options.enabled:
            self._report("Stage 1 of 3 — Reconstructing attacks and finding stat spreads compatible with their damage...")
        inferred = self._inference.analyze(request, evidence, states) if self._inference else None
        inference_seconds = time.perf_counter() - inference_started
        if self._on_deterministic_ready is not None:
            self._on_deterministic_ready(evidence, inferred)
        run_id = uuid.uuid4().hex
        prepared: list[tuple[int, AnalysisRequest]] = []
        for source, game in zip(request.games, evidence.games):
            game_request = AnalysisRequest(
                session_id=f"{request.session_id}:bo3:{run_id}:{game.number}",
                replay_json=source if isinstance(source, dict) else None,
                replay_raw_text=source if isinstance(source, str) else None,
                question=request.question, provider=request.provider,
                series_context={"game": game.number, "players_by_side": game.players_by_side,
                                "score_before": game.score_before, "known_before": game.known_before,
                                "set_inference": {
                                    "perspective": inferred.perspective,
                                    "checkpoints": [checkpoint.model_dump(mode="json") for checkpoint in inferred.checkpoints
                                                    if checkpoint.game == game.number],
                                } if inferred else None},
            )
            if inferred and game_request.series_context is not None:
                game_request.series_context["trusted_stat_spread_findings"] = [
                    interpret_checkpoint(checkpoint).model_dump(mode="json") for checkpoint in inferred.checkpoints
                    if checkpoint.game == game.number
                ]
            if inferred:
                checkpoint = next((entry for entry in inferred.checkpoints
                                   if entry.game == game.number and entry.phase == "after_game"), None)
                if checkpoint is not None:
                    game_request = game_request.model_copy(update={"bo3_claim_plan": build_claim_plan(
                        checkpoint, request.question, inferred.damage_citations)})
            if game_request.series_context is not None:
                game_request = game_request.model_copy(update={"series_context": compact_bo3_context(game_request.series_context)})
            prepared.append((game.number, game_request))

        published: dict[int, AnalysisResult] = {}
        publication = Condition()

        def review(item: tuple[int, AnalysisRequest]) -> tuple[AnalysisResult, Bo3ReviewTiming, float]:
            number, game_request = item
            profile = ReviewProfiler()
            started = time.perf_counter()

            def ready(game_evidence: AnalysisEvidence) -> None:
                preview = build_result(request=game_request, evidence=game_evidence,
                                       answer="", provider=game_request.provider)
                with publication:
                    published[number] = preview
                    publication.notify_all()

            try:
                with active_review(profile), publish_to(ready):
                    pipeline = self._pipeline_factory()
                    game_result = pipeline.analyze(game_request)
            except LLMProviderError as exc:
                raise LLMProviderError(f"BO3 game {number} review: {exc}") from exc
            finally:
                if self._memory is not None:
                    self._memory.clear(game_request.session_id)
            finished = time.perf_counter()
            return game_result, profile.snapshot(number, game_result.provider, finished - started), finished

        count = len(prepared)
        workers = min(self._parallel_reviews, count)
        reviews_started = time.perf_counter()
        summary: tuple[str, NarrativeClaimPlan | None] | None = None
        synthesis_seconds = 0.0
        if workers == 1:
            results = []
            for item in prepared:
                focus = {
                    1: "Establishing the opening plan and key turning points.",
                    2: "Checking adjustments using the moves and sets revealed in game 1.",
                    3: "Checking game-three adjustments using evidence from games 1 and 2.",
                }[item[0]]
                self._report(f"Stage 2 of 3 — Reviewing game {item[0]} of {count}: "
                             f"AI analysing leads, turn-by-turn decisions and damage evidence with the computed stat ranges. {focus}")
                results.append(review(item))
        else:
            # Progress stays on the calling thread; Streamlit cannot be updated from workers.
            self._report(f"Stage 2 of 3 — Reviewing games 1-{count} of {count} in parallel: "
                         "AI analysing leads, turn-by-turn decisions and damage evidence with the computed stat ranges.")
            with ThreadPoolExecutor(max_workers=workers) as pool:
                futures = [pool.submit(review, item) for item in prepared]
                with publication:
                    while len(published) < count and not all(future.done() for future in futures):
                        publication.wait(timeout=0.25)
                    all_evidence_ready = len(published) == count
                    previews = [published[number] for number, _ in prepared] if all_evidence_ready else []
                for future in futures:
                    if future.done():
                        future.result()  # Surface a known review failure before paying for synthesis.
                if all_evidence_ready and self._overlap_synthesis:
                    started = time.perf_counter()
                    summary = self._summarize(request, evidence, inferred, previews)
                    synthesis_seconds = time.perf_counter() - started
                    if any(not future.done() for future in futures):
                        self._report("Stage 3 of 3 — Finishing the remaining game explanations...")
                results = [future.result() for future in futures]  # game order is preserved
        reviews_wall_seconds = max(finished for _, _, finished in results) - reviews_started
        review_timings = [timing for _, timing, _ in results]
        games = [game_result for game_result, _, _ in results]
        if summary is None:
            started = time.perf_counter()
            summary = self._summarize(request, evidence, inferred, games)
            synthesis_seconds = time.perf_counter() - started
        answer, plan = summary
        return Bo3AnalysisResult(session_id=request.session_id,
                                 answer=answer, evidence=evidence, games=games, inference=inferred, bo3_claim_plan=plan,
                                 review_timings=review_timings, inference_seconds=inference_seconds,
                                 reviews_wall_seconds=reviews_wall_seconds,
                                 synthesis_seconds=synthesis_seconds)

    def _summarize(
        self, request: Bo3AnalysisRequest, evidence: Bo3Evidence,
        inferred: Bo3InferenceEvidence | None, games: list[AnalysisResult],
    ) -> tuple[str, NarrativeClaimPlan | None]:
        """Explain typed series evidence without waiting for game narration."""
        payload = {
            "question": request.question, "series": evidence.model_dump(mode="json"),
            "set_inference": inferred.model_dump(mode="json") if inferred else None,
            "trusted_stat_spread_findings": [interpret_checkpoint(checkpoint).model_dump(mode="json")
                for checkpoint in inferred.checkpoints] if inferred else [],
            "game_evidence": [result.model_dump(mode="json", exclude={
                "answer", "session_id", "question", "agent_tool_calls", "bo3_claim_plan",
                "regulation_warnings", "provider",
            }) for result in games],
        }
        final_checkpoint = next((entry for entry in reversed(inferred.checkpoints) if entry.phase == "after_game"), None) if inferred else None
        plan = build_claim_plan(final_checkpoint, request.question, inferred.damage_citations) if final_checkpoint is not None and inferred else None
        if plan is not None:
            payload["verified_claim_plan"] = prompt_claim_plan(plan)
        try:
            compact_payload = compact_bo3_context(dict(coaching_context(payload)))
        except ContextTooLargeError:
            if plan is None:
                raise  # without verified findings there is nothing to show instead
            _LOGGER.warning("The BO3 series summary did not fit the context limit; only verified findings are shown")
            return render_claim_plan(plan, tuple(claim.id for claim in plan.claims), notice=TOO_LARGE_NOTICE), plan

        def explain(correction: str) -> str:
            self._report("Stage 3 of 3 — Revising the series explanation against the battle evidence..." if correction else
                         "Stage 3 of 3 — AI comparing games: lead changes, revealed moves, stat-range findings and adaptations...")
            try:
                answer = self._llm.complete(
                    system=self._system, messages=[ChatMessage(role="user", content=(
                        checked_bo3_message(encode_context(compact_payload) + "\n" + correction)
                    ))], temperature=0.2, json_mode=plan is not None,
                )
            except LLMProviderError as exc:
                raise LLMProviderError(f"BO3 series summary: {exc}") from exc
            if not answer.strip():
                raise LLMProviderError("The BO3 explanation was empty.")
            return answer

        answer = explain_bo3(explain, plan=plan)
        self._report("Stage 3 of 3 — Checking the final explanation against Champions rules and the registered teams...")
        if self._catalog is not None:
            roster = self._catalog.roster(evidence.format_id)
            violations = self._guard.violations(answer, roster)
            if violations:
                answer = explain_bo3(
                    explain, self._guard.correction_note(violations, evidence.format_id), plan=plan,
                )
                if self._guard.violations(answer, roster):
                    raise SeriesValidationError("The series summary included Pokemon outside its regulation.")
        return answer, plan
