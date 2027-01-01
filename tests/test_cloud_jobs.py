"""The cloud job store over an in-memory Firestore and Storage (ADR-140, ADR-141)."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

import pytest
from google.api_core.exceptions import NotFound

from src.api import cloud_jobs
from src.api.app import create_app
from src.api.cloud_jobs import CloudJobStore
from src.api.jobs import ActiveAnalysisConflict, IdempotencyConflict, JobBusy
from src.api.runner import AnalysisRunner
from src.domain.exceptions import UsageLimitExceededError
from src.services.usage_quota import QuotaClaim
from tests.fake_firestore import FakeBucket, FakeFirestore

_START = datetime(2026, 12, 26, 12, 0, tzinfo=timezone.utc)
_PAYLOAD = {"mode": "bo1", "replay": "log"}


class _Clock:
    now = _START

    def __call__(self) -> datetime:
        return self.now

    def advance(self, **delta: float) -> None:
        self.now += timedelta(**delta)


@pytest.fixture
def clock() -> _Clock:
    return _Clock()


@pytest.fixture
def store(clock: _Clock) -> CloudJobStore:
    return CloudJobStore("p", "b", "d", db=FakeFirestore(), bucket_client=FakeBucket(), clock=clock)


def _create(store: CloudJobStore, key: str = "key-00001", owner: str = "owner", **kwargs: Any) -> str:
    job, created = store.create_with_quota(owner, key, "hash", _PAYLOAD, **kwargs)
    assert created
    return str(job["id"])


def _never() -> Any:
    raise AssertionError("no container may be built")


def test_a_job_keeps_its_artifacts_in_storage_and_its_owner(store: CloudJobStore) -> None:
    job_id = _create(store)
    assert store.claim(job_id)
    store.update(job_id, preview={"score": 1})
    store.update(job_id, state="complete", result={"answer": "ok"})
    assert store.read_payload(job_id) == _PAYLOAD
    assert store.read_preview(job_id) == {"score": 1} and store.read_result(job_id) == {"answer": "ok"}
    assert store.get(job_id, "stranger") is None
    assert store.get(job_id, "owner")["state"] == "complete"  # type: ignore[index]
    assert store.claim(job_id) is False  # a duplicate delivery of finished work


def test_the_jobs_use_the_configured_database(monkeypatch: pytest.MonkeyPatch) -> None:
    """The project's data is in a named database: "(default)" may not even exist."""
    from src.adapters.memory import firestore_conversation_memory

    opened: list[dict[str, Any]] = []
    for module in (cloud_jobs, firestore_conversation_memory):
        monkeypatch.setattr(module.firestore, "Client", lambda **kwargs: opened.append(kwargs) or FakeFirestore())
    monkeypatch.setattr(cloud_jobs, "StorageClient", lambda **_: type("C", (), {"bucket": lambda *_: FakeBucket()})())
    for key, value in {"PROFESSORVGC_WEB_BACKEND": "cloud", "PROFESSORVGC_WEB_ROLE": "worker",
                       "PROFESSORVGC_FIRESTORE_PROJECT_ID": "p", "PROFESSORVGC_WEB_ARTIFACT_BUCKET": "b",
                       "PROFESSORVGC_FIRESTORE_DATABASE_ID": "named", "PROFESSORVGC_WEB_WORKER_URL": "https://w",
                       "PROFESSORVGC_WEB_TASK_SERVICE_ACCOUNT": "t@p"}.items():
        monkeypatch.setenv(key, value)
    create_app(background=False)
    assert opened == [{"project": "p", "database": "named"}] * 2


def test_the_same_key_returns_the_same_job(store: CloudJobStore) -> None:
    job_id = _create(store)
    again, created = store.create("owner", "key-00001", "hash", _PAYLOAD)
    assert again["id"] == job_id and not created
    with pytest.raises(IdempotencyConflict):
        store.create("owner", "key-00001", "other hash", _PAYLOAD)
    assert store.read_payload(job_id) == _PAYLOAD


def test_every_quota_claim_is_checked_before_any_is_spent(store: CloudJobStore) -> None:
    def claims(visitor: str) -> list[QuotaClaim]:
        return [QuotaClaim(visitor, 1, "visitor is full"), QuotaClaim("all", 2, "the site is full")]

    _create(store, owner="a", claims=claims("a"))
    _create(store, owner="b", claims=claims("b"))
    with pytest.raises(UsageLimitExceededError, match="site is full"):
        _create(store, owner="c", claims=claims("c"))
    counts = {key: doc["count"] for key, doc in store.quota.docs.items()}
    assert counts == {"a": 1, "b": 1, "all": 2}  # c paid nothing
    assert len(store.bucket.files) == 2  # and its replay was not kept


def test_a_refused_second_analysis_leaves_no_replay_behind(store: CloudJobStore) -> None:
    _create(store)
    with pytest.raises(ActiveAnalysisConflict):
        _create(store, "key-00002")
    assert len(store.bucket.files) == 1


def test_a_redelivery_waits_for_the_live_worker(store: CloudJobStore, clock: _Clock) -> None:
    job_id = _create(store)
    assert store.claim(job_id)
    clock.advance(minutes=5)
    with pytest.raises(JobBusy):
        AnalysisRunner(store, _never).run(job_id)


def test_progress_renews_the_lease(store: CloudJobStore, clock: _Clock) -> None:
    job_id = _create(store)
    store.claim(job_id)
    clock.advance(minutes=19)
    store.update(job_id, detail="still working")
    clock.advance(minutes=19)
    with pytest.raises(JobBusy):
        store.claim(job_id)


def test_a_dead_worker_ends_the_job_without_a_second_paid_call(store: CloudJobStore, clock: _Clock) -> None:
    job_id = _create(store)
    store.claim(job_id)
    store.update(job_id, paid_started=True)
    clock.advance(minutes=21)
    AnalysisRunner(store, _never).run(job_id)  # Cloud Tasks delivers again after the lease
    job = store.get(job_id, "owner")
    assert job is not None and job["state"] == "failed" and "no automatic paid retry" in job["error"]
    _create(store, "key-00002")


def test_a_worker_that_died_before_paying_is_retried(store: CloudJobStore, clock: _Clock) -> None:
    job_id = _create(store)
    store.claim(job_id)
    clock.advance(minutes=21)
    assert store.claim(job_id)


@pytest.mark.parametrize(("claimed", "silence"), [(True, timedelta(minutes=31)), (False, timedelta(minutes=61))])
def test_an_abandoned_job_frees_its_owner_even_if_no_delivery_returns(
    store: CloudJobStore, clock: _Clock, claimed: bool, silence: timedelta,
) -> None:
    job_id = _create(store)
    if claimed:
        store.claim(job_id)
    with pytest.raises(ActiveAnalysisConflict):
        _create(store, "key-00002")
    clock.now += silence
    job = store.get(job_id, "owner")
    assert job is not None and job["state"] == "failed" and job["error"]  # what the browser polls
    _create(store, "key-00002")
    assert store.claim(job_id) is False  # a late delivery cannot start it again


def test_an_unreadable_payload_fails_the_job(store: CloudJobStore) -> None:
    job_id = _create(store)
    store.bucket.files.clear()
    AnalysisRunner(store, _never).run(job_id)
    job = store.get(job_id, "owner")
    assert job is not None and job["state"] == "failed"


def test_a_job_cannot_be_read_after_it_expires(store: CloudJobStore, clock: _Clock) -> None:
    job_id = _create(store)
    store.claim(job_id)
    store.update(job_id, state="complete", result={"answer": "ok"})
    clock.now = _START + cloud_jobs.RETENTION
    assert store.get(job_id, "owner") is None and store.read_result(job_id) is None
    assert store.by_key("owner", "key-00001") is None
    with pytest.raises(IdempotencyConflict, match="expired"):
        store.create("owner", "key-00001", "hash", _PAYLOAD)
    for collection in (store.jobs, store.owners):
        assert all(doc["expires_at"] for doc in collection.docs.values())  # what the Firestore TTL policy reads


def test_deleting_an_owner_removes_only_their_jobs_and_files(store: CloudJobStore) -> None:
    job_id = _create(store)
    store.claim(job_id)
    store.update(job_id, preview={"score": 1})
    store.update(job_id, state="complete", result={"answer": "ok"})
    kept = _create(store, owner="other")
    store.delete_owner("owner")
    assert list(store.jobs.docs) == [kept] and list(store.owners.docs) == ["other"]
    assert list(store.bucket.files) == [f"web-jobs/{kept}/request.json"]
    with pytest.raises(NotFound):
        store.update(job_id, detail="a late worker cannot bring it back")
    store.delete_owner("owner")  # nothing left, no error
