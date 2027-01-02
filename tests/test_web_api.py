"""HTTP contract, idempotency, ownership and progressive BO3 output without paid calls."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from src.adapters.memory.conversation_memory import InMemoryConversationMemory
from src.adapters.memory.sqlite_conversation_memory import SqliteConversationMemory
from src.api.app import create_app
from src.api.jobs import SqliteJobStore
from src.domain.bo3_inference.models import (
    STATS,
    Bo3InferenceEvidence,
    CandidateSummary,
    DamageCitation,
    HPReading,
    InferenceCheckpoint,
    PointRange,
)
from src.domain.exceptions import LLMProviderError, SeriesValidationError
from src.domain.models import AnalysisResult, ChatMessage, MetaContext, SelectionPlan
from src.domain.replay_view_models import BattleReplay, ReplayTurnSnapshot
from src.domain.series import Bo3AnalysisResult, Bo3Evidence, SeriesGameEvidence
from src.domain.series_import import ImportedReplay, ReplayLocation, SeriesImportResult


class _Quota:
    claims = 0

    def consume(self, provider: str, visitor: str) -> None:
        assert provider == "gemini" and visitor
        self.claims += 1


class _Container:
    quota = _Quota()
    fail_explanation = False

    def shutdown(self) -> None:
        pass

    def resolve_replay_text(self, text: str) -> str:
        return text

    def import_bo3_replays(self, source: str) -> SeriesImportResult:
        assert source
        return SeriesImportResult(games=tuple(ImportedReplay(
            location=ReplayLocation(kind="replay", id=f"game-{n}", url=f"https://example.test/game-{n}"),
            payload=f"game {n}", number=n, players=("Alice", "Bob"),
            format_id="gen9championsvgc2026regmc") for n in (1, 2)), series_id="example-series")

    def validate_request(self, request: Any, regulation: str) -> None:
        if "invalid" in (request.replay_raw_text or ""):
            raise SeriesValidationError("Invalid replay")

    def validate_series(self, request: Any, regulation: str) -> None:
        if len(request.games) > 3:
            raise SeriesValidationError("Too many games")

    def usage_quota(self) -> _Quota:
        return self.quota

    def parse_replay_for_viewer(self, text: str) -> BattleReplay:
        return BattleReplay(player_names={"p1": "Alice", "p2": "Bob"},
                            snapshots=[ReplayTurnSnapshot(turn=0, active={"p1": ["Gengar"], "p2": ["Floette"]})])

    def build_pipeline(self, provider: str, orchestrator: str, regulation: str) -> Any:
        class Pipeline:
            def analyze(self, request: Any) -> AnalysisResult:
                return AnalysisResult(session_id=request.session_id, question=request.question,
                                      answer="Verified BO1 explanation", selection=SelectionPlan(),
                                      meta_context=MetaContext(),
                                      regulation_warnings=["This game used 1 custom rule: + past."])
        return Pipeline()

    def build_bo3_pipeline(self, provider: str, orchestrator: str, regulation: str, **kwargs: Any) -> Any:
        outer = self

        class Pipeline:
            def analyze(self, request: Any) -> Bo3AnalysisResult:
                evidence = Bo3Evidence(format_id="gen9championsvgc2026regmc", players=["Alice", "Bob"],
                                       games=[SeriesGameEvidence(number=n, winner="Alice",
                                                                 score_before={"Alice": n - 1, "Bob": 0},
                                                                 score_after={"Alice": n, "Bob": 0},
                                                                 players_by_side={"p1": "Alice", "p2": "Bob"},
                                                                 leads={}, brought={}, revealed={})
                                              for n in range(1, len(request.games) + 1)],
                                       score={"Alice": len(request.games), "Bob": 0},
                                       complete=len(request.games) == 2)
                kwargs["progress"]("Stage 1 of 3 - Checking damage")
                inferred = _inference()
                kwargs["on_deterministic_ready"](evidence, inferred)
                if outer.fail_explanation:
                    raise LLMProviderError("Explanation provider unavailable")
                reviews = [AnalysisResult(session_id=f"{request.session_id}:{n}", question=request.question,
                                          answer=f"Game {n} verified review", selection=SelectionPlan(),
                                          meta_context=MetaContext()) for n in range(1, len(request.games) + 1)]
                return Bo3AnalysisResult(session_id=request.session_id, answer="Series comparison is ready",
                                         evidence=evidence, games=reviews, inference=inferred)
        return Pipeline()


def _inference() -> Bo3InferenceEvidence:
    baseline = {stat: PointRange(minimum=0, maximum=32) for stat in STATS}
    current = {**baseline, "atk": PointRange(minimum=30, maximum=32)}
    summary = CandidateSummary(pokemon_id="Alice:slot1", species="Garchomp", stat_points=current,
                               baseline_stat_points=baseline, natures=("Jolly",), basis="necessary_local_bounds")
    checkpoint = InferenceCheckpoint(id="after-2", game=2, phase="after_game", perspective="public",
                                     outcome="ambiguous", coverage="bounded", observation_ids=("g2:e43",),
                                     local_constraints=("g2:e43",), summaries=(summary,))
    citation = DamageCitation(id="g2:e43", game=2, event_index=43,
                              attacker_id="Alice:slot1", defender_id="Bob:slot1",
                              attacker_species="Garchomp", defender_species="Floette-Eternal",
                              move="Dragon Claw", before=HPReading(numerator=100, denominator=100, mode="percent"),
                              after=HPReading(numerator=40, denominator=100, mode="percent"),
                              dependent_axes={"Alice:slot1": ("atk",)})
    return Bo3InferenceEvidence(continuity="registered_team", checkpoints=(checkpoint,),
                                damage_citations=(citation,))


def _body(mode: str = "bo1") -> dict[str, Any]:
    return {"mode": mode, "provider": "gemini", "orchestrator": "native", "regulation": "auto",
            "question": "What happened?", "replay": "valid replay" if mode == "bo1" else "",
            "games": [] if mode == "bo1" else ["game 1", "game 2"]}


def _app(tmp_path: Path) -> Any:
    _Container.quota = _Quota()
    _Container.fail_explanation = False
    return create_app(store=SqliteJobStore(tmp_path / "jobs.sqlite3"), container_factory=_Container, background=False)


def test_bo1_http_result_idempotency_and_job_ownership(tmp_path: Path) -> None:
    app = _app(tmp_path)
    with TestClient(app) as client:
        response = client.post("/api/v1/analyses", json=_body(), headers={"Idempotency-Key": "one-click-001"})
        assert response.status_code == 202
        job_id = response.json()["id"]
        assert client.get(f"/api/v1/analyses/{job_id}/result").status_code == 202
        app.state.runner.run(job_id)
        result = client.get(f"/api/v1/analyses/{job_id}/result")
        assert result.status_code == 200
        assert result.json()["answer"] == "Verified BO1 explanation"
        assert result.json()["game"]["warnings"] == ["This game used 1 custom rule: + past."]  # shown above the answer
        assert result.json()["game"]["replay"]["snapshots"][0]["active"]["p1"] == ["Gengar"]
        again = client.post("/api/v1/analyses", json=_body(), headers={"Idempotency-Key": "one-click-001"})
        assert again.json()["id"] == job_id
        assert _Container.quota.claims == 1
        changed = client.post("/api/v1/analyses", json=_body("bo3"), headers={"Idempotency-Key": "one-click-001"})
        assert changed.status_code == 409
    with TestClient(app) as stranger:
        assert stranger.get(f"/api/v1/analyses/{job_id}").status_code == 404


def test_bo3_preview_survives_provider_failure(tmp_path: Path) -> None:
    app = _app(tmp_path)
    _Container.fail_explanation = True
    with TestClient(app) as client:
        started = client.post("/api/v1/analyses", json=_body("bo3"), headers={"Idempotency-Key": "series-click-001"})
        assert started.status_code == 202
        job_id = started.json()["id"]
        app.state.runner.run(job_id)
        status = client.get(f"/api/v1/analyses/{job_id}").json()
        assert status["state"] == "failed" and status["preview_ready"]
        preview = client.get(f"/api/v1/analyses/{job_id}/preview").json()
        assert preview["evidence"]["score"] == {"Alice": 2, "Bob": 0}
        assert preview["evidence"]["complete"] is True
        finding = preview["inference"]["checkpoints"][0]["pokemon"][0]
        assert finding["constrained_native_bounds"]["atk"] == {"minimum": 30, "maximum": 32}
        assert finding["range_reductions"]["atk"]["reduction_percent"] == 90.9
        assert finding["bound_evidence"]["atk"].startswith("Joint inference")  # ADR-123 label and hits, as in Streamlit
        assert "Dragon Claw" in finding["bound_evidence"]["atk"]
        assert preview["inference"]["damage_citations"][0]["move"] == "Dragon Claw"
        assert client.get(f"/api/v1/analyses/{job_id}/result").status_code == 202


def test_a_job_reports_its_queue_wait_and_run_time(tmp_path: Path) -> None:
    """ADR-129: queue wait, time to verified evidence and worker time, from both stores' timestamps."""
    from datetime import datetime, timezone

    from src.api.jobs import job_timing

    app = _app(tmp_path)
    with TestClient(app) as client:
        job_id = client.post("/api/v1/analyses", json=_body("bo3"), headers={"Idempotency-Key": "timed-001"}).json()["id"]
        assert client.get(f"/api/v1/analyses/{job_id}").json()["timing"]["queued_seconds"] is None  # not started yet
        app.state.runner.run(job_id)
        timing = client.get(f"/api/v1/analyses/{job_id}").json()["timing"]
    assert 0 <= timing["preview_seconds"] <= timing["run_seconds"]
    assert timing["total_seconds"] == pytest.approx(timing["queued_seconds"] + timing["run_seconds"], abs=0.02)
    start = datetime(2026, 12, 2, 12, 0, 0, tzinfo=timezone.utc)  # Firestore returns datetimes
    cloud = {"created_at": start, "started_at": start.replace(second=7), "finished_at": start.replace(second=37)}
    assert job_timing(cloud) == {"queued_seconds": 7.0, "preview_seconds": None, "run_seconds": 30.0, "total_seconds": 37.0}


def test_a_worker_reuses_its_container_until_a_job_fails(tmp_path: Path) -> None:
    """ADR-129: a fresh container cost ~10 s per job; a failed job must not hand a broken one to the next."""
    made: list[Any] = []

    class _Counted(_Container):
        closed = False

        def __init__(self) -> None:
            made.append(self)

        def shutdown(self) -> None:
            self.closed = True

    _Container.quota = _Quota()
    app = create_app(store=SqliteJobStore(tmp_path / "jobs.sqlite3"), container_factory=_Counted, background=False)

    client = TestClient(app)  # no context manager: leaving one runs the app's shutdown, which closes containers

    def analyse(key: str, mode: str = "bo1") -> None:
        app.state.runner.run(client.post("/api/v1/analyses", json=_body(mode), headers={"Idempotency-Key": key}).json()["id"])

    analyse("reuse-001")
    analyse("reuse-002")
    assert sum(not c.closed for c in made) == 1  # one live container served both jobs (submit's are closed)
    _Container.fail_explanation = True
    analyse("reuse-003", "bo3")
    _Container.fail_explanation = False
    assert all(c.closed for c in made)  # the failed job discarded it
    analyse("reuse-004")
    assert sum(not c.closed for c in made) == 1
    app.state.runner.shutdown()
    assert all(c.closed for c in made)


def test_invalid_input_does_not_consume_quota(tmp_path: Path) -> None:
    app = _app(tmp_path)
    with TestClient(app) as client:
        body = _body()
        body["replay"] = "invalid replay"
        response = client.post("/api/v1/analyses", json=body, headers={"Idempotency-Key": "invalid-001"})
        assert response.status_code == 422
        assert _Container.quota.claims == 0


def test_a_refused_input_is_explained_without_sending_it_back(tmp_path: Path) -> None:
    with TestClient(_app(tmp_path)) as client:
        headers = {"Idempotency-Key": "invalid-002", "Content-Type": "application/json"}
        long = client.post("/api/v1/analyses", json=_body() | {"question": "z" * 4001}, headers=headers)
        assert long.status_code == 422 and "zzz" not in long.text and "4000" in long.json()["detail"][0]["msg"]
        empty = client.post("/api/v1/analyses", json=_body() | {"replay": " "}, headers=headers)
        assert empty.json()["detail"][0]["msg"].startswith("BO1 requires one replay")
        broken = client.post("/api/v1/analyses", content=json.dumps(_body() | {"question": "why \ud800"}), headers=headers)
        assert broken.status_code == 422 and "not valid Unicode" in broken.json()["detail"][0]["msg"]


def test_bo3_import_is_free_and_returns_ordered_games(tmp_path: Path) -> None:
    app = _app(tmp_path)
    with TestClient(app) as client:
        response = client.post("/api/v1/bo3/import", json={"source": "example room"})
        assert response.status_code == 200
        assert [game["number"] for game in response.json()["games"]] == [1, 2]
        assert [game["payload"] for game in response.json()["games"]] == ["game 1", "game 2"]
        assert _Container.quota.claims == 0


def test_the_page_can_read_the_daily_limit_without_spending_it(tmp_path: Path, monkeypatch: Any) -> None:
    from src.domain.exceptions import UsageQuotaError
    from src.services.usage_quota import UsageQuotaService
    from tests.test_usage_quota import InMemoryQuotaStore

    with TestClient(_app(tmp_path)) as client:
        monkeypatch.setattr(_Container, "quota", UsageQuotaService(None, {}, secret=""))
        assert client.get("/api/v1/quota?provider=gemini").json() == {"schema_version": 1, "limit": None, "left": None}
        limited = UsageQuotaService(InMemoryQuotaStore(), {"gemini": 5}, secret="s")
        monkeypatch.setattr(_Container, "quota", limited)
        limited.consume("gemini", "testclient")
        for _ in range(2):
            assert client.get("/api/v1/quota?provider=gemini").json() == {"schema_version": 1, "limit": 5, "left": 4}
        assert client.get("/api/v1/quota?provider=openai").json()["limit"] is None
        assert client.get("/api/v1/quota?provider=other").status_code == 422

        def unreadable(provider: str, visitor: str) -> int:
            raise UsageQuotaError("The quota could not be read")

        monkeypatch.setattr(limited, "remaining", unreadable)
        assert client.get("/api/v1/quota?provider=gemini").status_code == 503


def test_the_players_of_a_replay_are_free_to_read(tmp_path: Path, monkeypatch: Any) -> None:
    from src.domain.exceptions import LogParsingError

    with TestClient(_app(tmp_path)) as client:
        response = client.post("/api/v1/replay/players", json={"replay": "a log"})
        assert response.json() == {"schema_version": 1, "players": ["Alice", "Bob"], "winner": None}
        assert client.post("/api/v1/replay/players", json={"replay": ""}).status_code == 422

        def unreadable(self: Any, text: str) -> BattleReplay:
            raise LogParsingError("No battle log here")

        monkeypatch.setattr(_Container, "parse_replay_for_viewer", unreadable)
        for _ in range(3):  # every failed read gives its slot back
            response = client.post("/api/v1/replay/players", json={"replay": "nothing"})
            assert (response.status_code, response.json()["detail"]) == (422, "No battle log here")
        assert _Container.quota.claims == 0


def test_the_analysis_knows_which_player_the_user_is(tmp_path: Path, monkeypatch: Any) -> None:
    asked: list[tuple[str, str]] = []
    bo1, bo3 = _Container.build_pipeline, _Container.build_bo3_pipeline
    check, check_series = _Container.validate_request, _Container.validate_series

    def watched(build: Any) -> Any:
        def built(self: Any, *args: Any, **kwargs: Any) -> Any:
            pipeline = build(self, *args, **kwargs)
            analyze = pipeline.analyze
            pipeline.analyze = lambda request: (asked.append(("run", request.player)), analyze(request))[1]
            return pipeline
        return built

    def checked(validate: Any) -> Any:
        return lambda self, request, regulation: (asked.append(("check", request.player)), validate(self, request, regulation))[1]

    monkeypatch.setattr(_Container, "build_pipeline", watched(bo1))
    monkeypatch.setattr(_Container, "build_bo3_pipeline", watched(bo3))
    monkeypatch.setattr(_Container, "validate_request", checked(check))
    monkeypatch.setattr(_Container, "validate_series", checked(check_series))
    app = _app(tmp_path)
    with TestClient(app) as client:
        for mode in ("bo1", "bo3"):
            job = client.post("/api/v1/analyses", json=_body(mode) | {"player": "Bob"}, headers={"Idempotency-Key": f"player-{mode}"})
            app.state.runner.run(job.json()["id"])
    assert asked == [("check", "Bob"), ("run", "Bob")] * 2


def test_unreserved_local_job_cannot_start_after_restart(tmp_path: Path) -> None:
    store = SqliteJobStore(tmp_path / "jobs.sqlite3")
    job, created = store.create("owner", "interrupted-key", "request-hash", _body())
    assert created
    assert store.claim(job["id"]) is False
    assert store.recover_after_restart() == []
    assert store.get(job["id"])["state"] == "failed"


def test_local_conversation_survives_restart_and_reset_rotates_session(tmp_path: Path) -> None:
    path = tmp_path / "jobs.sqlite3"
    first = SqliteConversationMemory(path)
    first.append("owner-one", ChatMessage(role="user", content="Remember game one"))
    assert SqliteConversationMemory(path).load("owner-one")[0].content == "Remember game one"
    app = _app(tmp_path)
    with TestClient(app) as client:
        started = client.post("/api/v1/analyses", json=_body(), headers={"Idempotency-Key": "before-reset-001"})
        assert started.status_code == 202
        original_cookie = client.cookies.get("pvgc_session")
        other = client.post("/api/v1/analyses", json=_body(), headers={"Idempotency-Key": "another-click-001"})
        assert other.status_code == 409
        app.state.runner.run(started.json()["id"])
        assert client.delete("/api/v1/conversation").status_code == 204
        assert client.cookies.get("pvgc_session") != original_cookie
        assert client.get(f"/api/v1/analyses/{started.json()['id']}").status_code == 404


def test_a_reset_deletes_the_visitors_analyses(tmp_path: Path) -> None:
    app = _app(tmp_path)
    with TestClient(app) as client:
        job_id = client.post("/api/v1/analyses", json=_body(), headers={"Idempotency-Key": "to-delete-001"}).json()["id"]
        app.state.runner.run(job_id)
        assert client.delete("/api/v1/conversation").status_code == 204
    assert app.state.store.get(job_id) is None


def test_each_replay_has_its_own_conversation() -> None:
    """ADR-143: the answer about one game must not see the questions about another."""
    from src.api.jobs import conversation_id

    first = json.dumps({"log": "|player|p1|A\n|turn|1", "views": 3})
    assert conversation_id("me", first) == conversation_id("me", json.dumps({"log": "|player|p1|A\n|turn|1", "views": 9}))
    assert conversation_id("me", first) == conversation_id("me", "|player|p1|A\r\n|turn|1\n")
    assert conversation_id("me", first) != conversation_id("me", "|player|p1|B\n|turn|1")
    assert conversation_id("me", first) != conversation_id("you", first)
    assert conversation_id("me", first).startswith("me:")  # what clearing the visitor matches


def test_oversized_games_and_bodies_are_refused(tmp_path: Path, monkeypatch: Any) -> None:
    import src.api.app as web

    with TestClient(_app(tmp_path)) as client:
        body = {**_body("bo3"), "games": ["x" * 2_000_001]}
        assert client.post("/api/v1/analyses", json=body, headers={"Idempotency-Key": "too-long-001"}).status_code == 422
    monkeypatch.setattr(web, "_MAX_BODY_BYTES", 1_000)
    with TestClient(_app(tmp_path)) as client:
        def chunks() -> Any:  # no Content-Length
            yield from [b"x" * 600] * 3
        assert client.post("/api/v1/bo3/import", content=chunks()).status_code == 413
        assert client.post("/api/v1/bo3/import", json={"source": "example room"}).status_code == 200
    assert _Container.quota.claims == 0


def test_one_visitor_cannot_flood_imports(tmp_path: Path, monkeypatch: Any) -> None:
    import src.api.app as web
    from src.api.limits import RateLimiter

    monkeypatch.setattr(web, "_CALLS_PER_MINUTE", 2)
    with TestClient(_app(tmp_path)) as client:
        def call(address: str) -> int:
            return client.post("/api/v1/bo3/import", json={"source": "room"},
                               headers={"X-Forwarded-For": address}).status_code
        assert [call("8.8.8.8") for _ in range(3)] == [200, 200, 429]
        assert call("1.1.1.1") == 200
        client.cookies.clear()
        assert call("8.8.8.8") == 429  # a new cookie is not a new visitor
        assert client.post("/api/v1/analyses", json=_body(), headers={
            "Idempotency-Key": "flood-001", "X-Forwarded-For": "8.8.8.8"}).status_code == 429
    now = [0.0]
    limiter = RateLimiter(1, clock=lambda: now[0])
    assert [limiter.allow("v"), limiter.allow("v")] == [True, False]
    now[0] = 60.0
    assert limiter.allow("v")


def test_imports_have_a_concurrency_bound(tmp_path: Path, monkeypatch: Any) -> None:
    import threading

    import src.api.app as web

    entered, release = threading.Event(), threading.Event()

    class _Slow(_Container):
        def import_bo3_replays(self, source: str) -> SeriesImportResult:
            entered.set()
            assert release.wait(10)
            return super().import_bo3_replays(source)

    monkeypatch.setattr(web, "_CONCURRENT_IMPORTS", 1)
    app = create_app(store=SqliteJobStore(tmp_path / "jobs.sqlite3"), container_factory=_Slow, background=False)
    with TestClient(app) as client:
        codes: list[int] = []
        slow = threading.Thread(target=lambda: codes.append(
            client.post("/api/v1/bo3/import", json={"source": "room"}).status_code))
        slow.start()
        assert entered.wait(10)
        assert client.post("/api/v1/bo3/import", json={"source": "room"}).status_code == 503
        release.set()
        slow.join(10)
        assert codes == [200]
        assert client.post("/api/v1/bo3/import", json={"source": "room"}).status_code == 200  # the slot came back


def test_quota_visitor_ignores_client_supplied_forwarded_for(monkeypatch: Any) -> None:
    from types import SimpleNamespace

    from src.api.app import _quota_visitor

    def visitor(header: str) -> str:
        request = SimpleNamespace(headers={"x-forwarded-for": header}, client=SimpleNamespace(host="10.0.0.1"))
        return _quota_visitor(request, "owner")  # type: ignore[arg-type]

    assert visitor("8.8.8.8, 1.1.1.1") == "1.1.1.1"      # spoofed prefix is ignored
    assert visitor("1.1.1.1, 10.0.0.2") == "10.0.0.1"    # last hop private: do not fall back to a spoofable one
    monkeypatch.setenv("PROFESSORVGC_TRUSTED_PROXY_HOPS", "2")
    assert visitor("8.8.8.8, 1.1.1.1, 9.9.9.9") == "1.1.1.1"


def _cloud_env(monkeypatch: Any, role: str) -> None:
    import src.api.app as web

    monkeypatch.setattr(web.Container, "firestore_memory", lambda *_: InMemoryConversationMemory())
    for key, value in {"PROFESSORVGC_WEB_BACKEND": "cloud", "PROFESSORVGC_WEB_ROLE": role,
                       "PROFESSORVGC_FIRESTORE_PROJECT_ID": "p", "PROFESSORVGC_WEB_ARTIFACT_BUCKET": "b",
                       "PROFESSORVGC_WEB_WORKER_URL": "https://worker.example",
                       "PROFESSORVGC_WEB_TASK_SERVICE_ACCOUNT": "tasks@p.iam.gserviceaccount.com"}.items():
        monkeypatch.setenv(key, value)


_LIMITS = {"PROFESSORVGC_GEMINI_DAILY_ANALYSIS_LIMIT": "5", "PROFESSORVGC_OPENAI_DAILY_ANALYSIS_LIMIT": "5",
           "PROFESSORVGC_TOTAL_DAILY_ANALYSIS_LIMIT": "100", "PROFESSORVGC_USAGE_QUOTA_SECRET": "secret"}


@pytest.mark.parametrize("missing", list(_LIMITS))
def test_the_public_cloud_api_refuses_to_start_without_a_spending_limit(monkeypatch: Any, missing: str) -> None:
    _cloud_env(monkeypatch, "api")
    for key, value in _LIMITS.items():
        monkeypatch.setenv(key, "0" if key == missing and key.endswith("LIMIT") else "" if key == missing else value)
    with pytest.raises(RuntimeError, match=missing):
        create_app(background=False)


def test_the_cloud_api_and_worker_share_one_job(monkeypatch: Any) -> None:
    """Submit on the public service, deliver to the private one, read the result back, then delete it."""
    import src.api.app as web
    from src.api.cloud_jobs import CloudJobStore
    from src.services.usage_quota import UsageQuotaService
    from tests.fake_firestore import FakeBucket, FakeFirestore
    from tests.test_usage_quota import InMemoryQuotaStore

    store = CloudJobStore("p", "b", "d", db=FakeFirestore(), bucket_client=FakeBucket())
    quota = UsageQuotaService(InMemoryQuotaStore(), {"gemini": 1}, total_limit=100, secret="s")

    class _Cloud(_Container):
        def usage_quota(self) -> Any:
            return quota

    for key, value in _LIMITS.items():
        monkeypatch.setenv(key, value)
    sent: list[str] = []
    monkeypatch.setattr(web, "CloudTaskDispatcher",
                        lambda **_: type("D", (), {"dispatch": lambda _self, job_id: sent.append(job_id)})())
    monkeypatch.setattr(web, "verify_task_token", lambda *a, **k: True)
    _cloud_env(monkeypatch, "worker")
    worker = TestClient(create_app(store=store, container_factory=_Cloud))
    monkeypatch.setenv("PROFESSORVGC_WEB_ROLE", "api")
    api = TestClient(create_app(store=store, container_factory=_Cloud), base_url="https://testserver")

    def submit(key: str) -> Any:
        return api.post("/api/v1/analyses", json=_body(), headers={"Idempotency-Key": key})

    job_id = submit("cloud-click-001").json()["id"]
    assert sent == [job_id]
    assert store.claim(job_id)
    assert worker.post(f"/internal/run/{job_id}").status_code == 503  # held elsewhere: Cloud Tasks must retry
    store.jobs.docs[job_id]["state"] = "queued"
    assert worker.post(f"/internal/run/{job_id}").status_code == 204
    assert api.get(f"/api/v1/analyses/{job_id}/result").json()["answer"] == "Verified BO1 explanation"
    assert submit("cloud-click-002").status_code == 429
    assert api.delete("/api/v1/conversation").status_code == 204
    assert store.jobs.docs == {} and store.bucket.files == {}


def test_cloud_worker_rejects_unauthenticated_and_foreign_tokens(monkeypatch: Any) -> None:
    import src.api.app as web

    _cloud_env(monkeypatch, "worker")

    def reject(*_a: Any, **_k: Any) -> None:
        raise ValueError("bad token")

    monkeypatch.setattr("google.oauth2.id_token.verify_oauth2_token", reject)
    ran: list[str] = []
    app = create_app(store=_Store(), container_factory=lambda: None, background=False)  # type: ignore[arg-type,return-value]
    app.state.runner.run = ran.append
    client = TestClient(app)
    assert client.post("/internal/run/abc").status_code == 403
    assert client.post("/internal/run/abc", headers={"Authorization": "Bearer forged"}).status_code == 403
    monkeypatch.setattr(web, "verify_task_token", lambda *a, **k: True)
    assert client.post("/internal/run/abc").status_code == 204 and ran == ["abc"]


class _Store:
    pass


def test_warm_up_runs_a_lookup_keeps_the_container_and_forgets_the_turn(tmp_path: Path) -> None:
    """ADR-134: a new process pays its first-job costs before any visitor waits for them."""
    from src.api.runner import AnalysisRunner
    from src.services.lookup_questions import parse_lookup
    from src.adapters.parsers.showdown_parser import ShowdownReplayParser
    from src.domain.lookups import LookupKind

    seen: list[Any] = []
    cleared: list[str] = []

    class _Warm:
        closed = False

        def build_pipeline(self, provider: str) -> Any:
            class Pipeline:
                def analyze(self, request: Any) -> None:
                    seen.append(request)
            return Pipeline()

        def memory(self) -> Any:
            return type("Memory", (), {"clear": lambda _, session: cleared.append(session)})()

        def shutdown(self) -> None:
            self.closed = True

    runner = AnalysisRunner(SqliteJobStore(tmp_path / "jobs.sqlite3"), _Warm)  # type: ignore[arg-type]
    runner.warm_up()
    (request,) = seen
    assert cleared == [request.session_id] and not runner._containers[0].closed
    state = ShowdownReplayParser().parse(request.replay_raw_text)
    lookup = parse_lookup(request.question, state, [], [])
    assert lookup is not None and lookup.kind is LookupKind.TEAM_CHANGE  # no model call
    assert "Player A" in request.replay_raw_text  # the stored game is anonymized

    class _Broken(_Warm):
        def build_pipeline(self, provider: str) -> Any:
            raise RuntimeError("Firestore unreachable")

    broken = AnalysisRunner(SqliteJobStore(tmp_path / "jobs2.sqlite3"), _Broken)  # type: ignore[arg-type]
    broken.warm_up()  # never raises: the first job just starts cold
    assert broken._containers == []
