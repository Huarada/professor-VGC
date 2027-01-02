"""Execute validated analysis jobs without tying work to a browser connection."""

from __future__ import annotations

import logging
import threading
from collections.abc import Callable
from pathlib import Path
from typing import Any

from src.api.contracts import AnalysisInput
from src.api.jobs import JobStore, conversation_id, job_timing
from src.api.projection import bo1_view, bo3_view, preview_view
from src.domain.bo3_inference.models import InferenceOptions
from src.domain.exceptions import ProfessorVGCError
from src.domain.models import AnalysisRequest
from src.domain.series import Bo3AnalysisRequest
from src.services.container import Container

_LOG = logging.getLogger(__name__)
_WARM_UP_REPLAY = Path(__file__).with_name("warm_up_replay.json")  # an anonymized stored game (ADR-134)
_WARM_UP_SESSION = "warm-up"  # owner cookies are random 43-character tokens, so this never names a real visitor


class AnalysisRunner:
    """Runs jobs on the calling thread with that thread's container (ADR-129).

    A fresh container per job spent about 10 s before any analysis (Chaos tiers, the Node calculator and dex workers),
    so each worker thread keeps one and reuses it, one job at a time: the sequential reuse the Streamlit app already
    makes of a session's container. A job that fails discards it, so the next job starts clean."""

    def __init__(self, store: JobStore, container_factory: Callable[[], Container] = Container) -> None:
        self.store = store
        self.container_factory = container_factory
        self._local = threading.local()
        self._lock = threading.Lock()
        self._containers: list[Container] = []

    def _container(self) -> Container:
        container: Container | None = getattr(self._local, "container", None)
        if container is None:
            container = self.container_factory()
            self._local.container = container
            with self._lock:
                self._containers.append(container)
        return container

    def _discard(self) -> None:
        container: Container | None = getattr(self._local, "container", None)
        self._local.container = None
        if container is not None:
            with self._lock:
                self._containers.remove(container)
            container.shutdown()

    def warm_up(self, *, keep: bool = True) -> None:
        """Pay a new process's first-job costs before a visitor waits for them (ADR-134).

        One code-written lookup (no model call) imports the model SDKs and opens the Firestore channel, the Node
        workers and the Smogon worker. ``keep`` leaves this thread's container ready for its jobs."""
        try:
            container = self._container()
            request = AnalysisRequest(session_id=_WARM_UP_SESSION, question="Which Pokemon should the loser replace?",
                                      replay_raw_text=_WARM_UP_REPLAY.read_text(encoding="utf-8"))
            try:
                container.build_pipeline(request.provider).analyze(request)
            finally:
                container.memory().clear(_WARM_UP_SESSION)
        except Exception:  # noqa: BLE001 - a failed warm-up only means the first job pays the cost itself
            _LOG.warning("Warm-up failed; the first job will start cold.", exc_info=True)
            keep = False
        if not keep:
            self._discard()

    def shutdown(self) -> None:
        """Release every worker thread's container (Node subprocesses, Firestore channels)."""
        with self._lock:
            containers, self._containers = self._containers, []
        for container in containers:
            container.shutdown()

    def run(self, job_id: str) -> None:
        """Run one delivery of a job; a finished or unknown job is a no-op.

        Raises:
            JobBusy: Another worker still holds it; the delivery must be retried, or a dead worker's job never ends.
        """
        if not self.store.claim(job_id):
            return
        job = self.store.get(job_id)
        if job is None:
            return
        mode = "unread"
        try:
            inputs = AnalysisInput.model_validate(self.store.read_payload(job_id))
            mode = inputs.mode
            container = self._container()
            if inputs.mode == "bo1":
                self.store.update(job_id, stage="reviewing", detail="Checking the replay and damage evidence")
                bo1_request = AnalysisRequest(session_id=conversation_id(job["owner"], inputs.replay), replay_raw_text=inputs.replay,
                                              question=inputs.question, player=inputs.player, provider=inputs.provider)
                self.store.update(job_id, paid_started=True)
                bo1_result = container.build_pipeline(inputs.provider, inputs.orchestrator, inputs.regulation).analyze(bo1_request)
                replay = container.parse_replay_for_viewer(inputs.replay)
                self.store.update(job_id, state="complete", stage="complete", detail="Analysis ready",
                                  result=bo1_view(bo1_result, replay))
            else:
                games: list[dict[str, Any] | str] = list(inputs.games)
                bo3_request = Bo3AnalysisRequest(session_id=f"{job['owner']}:{job_id}", games=games,
                                                 question=inputs.question, player=inputs.player, provider=inputs.provider,
                                                 teamsheet=inputs.teamsheet,
                                                 inference_options=InferenceOptions(
                                                     enabled=inputs.inference.enabled,
                                                     perspective=inputs.inference.perspective,
                                                     hp_mode=inputs.inference.hp_mode))

                def report(message: str) -> None:
                    stage = "inferring" if "Stage 1" in message else "reviewing"
                    self.store.update(job_id, stage=stage, detail=message)

                def deterministic_ready(evidence: object, inferred: object) -> None:
                    from src.domain.bo3_inference.models import Bo3InferenceEvidence
                    from src.domain.series import Bo3Evidence

                    assert isinstance(evidence, Bo3Evidence)
                    assert inferred is None or isinstance(inferred, Bo3InferenceEvidence)
                    self.store.update(job_id, stage="reviewing", detail="Verified battle evidence is ready; AI reviews continue",
                                      preview=preview_view(evidence, inferred), paid_started=True)

                bo3_result = container.build_bo3_pipeline(
                    inputs.provider, inputs.orchestrator, inputs.regulation,
                    progress=report, thinking_level=inputs.thinking_level,
                    on_deterministic_ready=deterministic_ready,
                ).analyze(bo3_request)
                replays = [container.parse_replay_for_viewer(text) for text in inputs.games]
                self.store.update(job_id, state="complete", stage="complete", detail="Series analysis ready",
                                  result=bo3_view(bo3_result, replays))
        except ProfessorVGCError as exc:
            self._discard()
            self.store.update(job_id, state="failed", stage="failed", detail="Analysis failed", error=str(exc))
        except Exception:  # noqa: BLE001 - persist unexpected job failure and keep verified preview
            self._discard()
            _LOG.exception("Analysis job %s failed", job_id)
            self.store.update(job_id, state="failed", stage="failed", detail="Analysis failed",
                              error="Analysis failed unexpectedly. Verified evidence, if available, remains below.")
        finally:
            # One line per job for the queue-time report and Cloud Run logs (ADR-129): seconds only, no content.
            _LOG.info("Analysis job %s mode=%s timing=%s", job_id, mode, job_timing(self.store.get(job_id) or {}))
