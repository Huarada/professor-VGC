"""Per-visitor daily usage quota (ADR-036): the service's limits, buckets and
HMAC'd visitor keys over an in-memory store, the Firestore store's atomic
slot claims over a fake client, and the Container wiring."""

from __future__ import annotations

from datetime import datetime, timezone

import pytest
from google.api_core.exceptions import ServiceUnavailable

from src.adapters.usage.firestore_usage_quota import FirestoreUsageQuotaStore
from src.config import Settings
from src.domain.exceptions import ConfigurationError, UsageLimitExceededError, UsageQuotaError
from src.domain.interfaces import UsageQuotaStore
from src.services.container import Container
from src.services.usage_quota import UsageQuotaService, visitor_network
from tests.fake_firestore import FakeFirestore


class InMemoryQuotaStore:
    """``UsageQuotaStore`` fake: slots are just a set of taken (bucket, n)."""

    def __init__(self) -> None:
        self.taken: set[tuple[str, int]] = set()

    def claim(self, bucket: str, slots: int) -> int | None:
        for slot in range(1, slots + 1):
            if (bucket, slot) not in self.taken:
                self.taken.add((bucket, slot))
                return slot
        return None

    def claimed(self, bucket: str, slots: int) -> int:
        return sum((bucket, slot) in self.taken for slot in range(1, slots + 1))


def _clock(day: int) -> datetime:
    return datetime(2026, 10, day, 23, 59, tzinfo=timezone.utc)


def _service(store: InMemoryQuotaStore, *, day: int = 2, limit: int = 4) -> UsageQuotaService:
    return UsageQuotaService(store, {"openai": limit}, secret="s3cret", clock=lambda: _clock(day))


def test_in_memory_store_satisfies_the_port():
    assert isinstance(InMemoryQuotaStore(), UsageQuotaStore)


def test_four_analyses_then_refused():
    quota = _service(InMemoryQuotaStore())
    assert quota.remaining("openai", "203.0.113.7") == 4
    assert [quota.consume("openai", "203.0.113.7") for _ in range(4)] == [3, 2, 1, 0]
    with pytest.raises(UsageLimitExceededError, match="4 openai analyses"):
        quota.consume("openai", "203.0.113.7")
    assert quota.remaining("openai", "203.0.113.7") == 0


def test_quota_is_per_visitor_and_per_day():
    store = InMemoryQuotaStore()
    today = _service(store, day=2)
    for _ in range(4):
        today.consume("openai", "203.0.113.7")
    assert today.remaining("openai", "198.51.100.9") == 4  # another visitor
    assert _service(store, day=3).remaining("openai", "203.0.113.7") == 4  # next UTC day


def test_unlimited_provider_never_touches_the_store():
    store = InMemoryQuotaStore()
    quota = _service(store)
    assert quota.limit("gemini") == 0
    assert quota.consume("gemini", "203.0.113.7") is None
    assert quota.remaining("gemini", "203.0.113.7") is None
    assert UsageQuotaService(None, {"openai": 4}, secret="x").consume("openai", "v") is None
    assert store.taken == set()


def test_visitor_is_stored_only_as_an_hmac():
    store = InMemoryQuotaStore()
    _service(store).consume("openai", "203.0.113.7")
    ((bucket, _),) = store.taken
    assert "203.0.113.7" not in bucket
    assert bucket.startswith("2026-10-02_openai_")
    other_secret = UsageQuotaService(store, {"openai": 4}, secret="other", clock=lambda: _clock(2))
    assert other_secret.remaining("openai", "203.0.113.7") == 4  # key depends on the secret


def test_the_site_total_covers_every_visitor_and_provider():
    store = InMemoryQuotaStore()
    quota = UsageQuotaService(store, {"openai": 2, "gemini": 2}, total_limit=3, secret="s", clock=lambda: _clock(2))
    assert [quota.consume("gemini", "203.0.113.7"), quota.consume("gemini", "203.0.113.7")] == [1, 0]
    for _ in range(5):  # a visitor over their own limit cannot use up everyone else's
        with pytest.raises(UsageLimitExceededError, match="per visitor"):
            quota.consume("gemini", "203.0.113.7")
    assert quota.consume("openai", "198.51.100.9") == 1
    with pytest.raises(UsageLimitExceededError, match="all of its analyses for today"):
        quota.consume("openai", "192.0.2.1")


def test_what_is_left_counts_the_site_total_too():
    quota = UsageQuotaService(InMemoryQuotaStore(), {"openai": 4, "gemini": 4}, total_limit=3, secret="s", clock=lambda: _clock(2))
    assert quota.remaining("gemini", "203.0.113.7") == 3  # more would be refused
    for _ in range(3):
        quota.consume("openai", "198.51.100.9")
    assert quota.remaining("gemini", "203.0.113.7") == 0


def test_a_site_total_works_without_visitor_limits():
    quota = UsageQuotaService(InMemoryQuotaStore(), {}, total_limit=1, secret="s", clock=lambda: _clock(2))
    assert quota.consume("gemini", "203.0.113.7") is None
    with pytest.raises(UsageLimitExceededError):
        quota.consume("openai", "203.0.113.7")


def test_one_ipv6_network_is_one_visitor():
    quota = _service(InMemoryQuotaStore())
    quota.consume("openai", "2001:db8:1:2::1")
    assert quota.remaining("openai", "2001:db8:1:2:ffff::9") == 3
    assert quota.remaining("openai", "2001:db8:1:3::1") == 4
    assert visitor_network("::ffff:203.0.113.7") == "203.0.113.7" == visitor_network("203.0.113.7")
    assert visitor_network("a-session-id") == "a-session-id"


# --- Firestore store over a fake client ----------------------------------- #


def test_firestore_store_counts_up_to_the_limit():
    db = FakeFirestore()
    store = FirestoreUsageQuotaStore(db, collection="usage_quota")
    assert [store.claim("b", 2) for _ in range(3)] == [1, 2, None]
    assert store.claimed("b", 2) == 2 and store.claimed("other", 2) == 0
    (counter,) = db.collections["usage_quota"].docs.values()
    assert counter["count"] == 2 and counter["expires_at"]
    store.close()
    assert db.closed


def test_firestore_store_fails_closed():
    db = FakeFirestore()
    db.fail = ServiceUnavailable("firestore down")
    store = FirestoreUsageQuotaStore(db)
    with pytest.raises(UsageQuotaError):
        store.claim("b", 4)
    with pytest.raises(UsageQuotaError):
        store.claimed("b", 4)


# --- Container wiring ------------------------------------------------------ #


def test_container_without_a_limit_needs_no_firestore():
    container = Container(Settings(_env_file=None, firestore_project_id=None))
    quota = container.usage_quota()
    assert quota.limit("openai") == 0
    assert container.usage_quota() is quota


def test_container_requires_a_secret_when_a_limit_is_set():
    container = Container(Settings(_env_file=None, openai_daily_analysis_limit=4))
    with pytest.raises(ConfigurationError, match="USAGE_QUOTA_SECRET"):
        container.usage_quota()


def test_negative_limit_is_rejected_by_settings():
    with pytest.raises(ValueError):
        Settings(_env_file=None, openai_daily_analysis_limit=-1)


def test_gemini_and_the_site_total_are_wired_and_the_client_is_closed(monkeypatch):
    db = FakeFirestore()
    monkeypatch.setattr("src.services.container.build_firestore_client", lambda *_: db)
    container = Container(Settings(_env_file=None, gemini_daily_analysis_limit=1, total_daily_analysis_limit=5,
                                   usage_quota_secret="s"))
    assert container.usage_quota().consume("gemini", "203.0.113.7") == 0
    with pytest.raises(UsageLimitExceededError):
        container.usage_quota().consume("gemini", "203.0.113.7")
    container.shutdown()  # the API builds a container per submission, so an open channel would leak each time
    assert db.closed


def test_settings_name_the_limits_a_public_deployment_lacks():
    assert len(Settings(_env_file=None).unset_spending_limits) == 4
    complete = Settings(_env_file=None, gemini_daily_analysis_limit=1, openai_daily_analysis_limit=1,
                        total_daily_analysis_limit=1, usage_quota_secret="s")
    assert complete.unset_spending_limits == []
