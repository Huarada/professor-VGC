"""Shared Cloud Run job store: Firestore metadata and private Storage artifacts."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable, Sequence
from datetime import datetime, timedelta, timezone
from typing import Any, cast

from google.api_core.exceptions import NotFound, PreconditionFailed
from google.cloud import firestore
from google.cloud.storage import Client as StorageClient

from src.api.jobs import ActiveAnalysisConflict, IdempotencyConflict, JobBusy
from src.domain.exceptions import UsageLimitExceededError
from src.services.usage_quota import QuotaClaim

RETENTION = timedelta(days=1)  # as long as the browser cookie that owns a job, so nothing outlives its reader
_LEASE = timedelta(minutes=20)
# Past these, no delivery is expected to finish the job: Cloud Tasks retries every 5 minutes for an hour (ADR-141).
_SILENT_LEASE = timedelta(minutes=10)
_SILENT_QUEUED = timedelta(hours=1)
_ABANDONED = {"state": "failed", "stage": "failed", "detail": "Analysis interrupted",
              "error": "The analysis stopped before it finished. Verified evidence, if available, remains below."}


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _abandoned(record: dict[str, Any], now: datetime) -> bool:
    if record["state"] == "running":
        return bool(record["lease_until"] + _SILENT_LEASE <= now)
    return record["state"] == "queued" and bool(record["created_at"] + _SILENT_QUEUED <= now)


class CloudJobStore:
    def __init__(self, project: str, bucket: str, database: str, collection: str = "web_analysis_jobs",
                 quota_collection: str = "usage_quota", *, db: Any = None, bucket_client: Any = None,
                 clock: Callable[[], datetime] = _utc_now) -> None:
        self.db: Any = db or firestore.Client(project=project, database=database)
        self.bucket: Any = bucket_client or StorageClient(project=project).bucket(bucket)
        self._now = clock
        self.jobs = self.db.collection(collection)
        self.owners = self.db.collection(f"{collection}_owners")
        self.quota = self.db.collection(quota_collection)

    @staticmethod
    def _id(owner: str, key: str) -> str:
        return hashlib.sha256(f"{owner}:{key}".encode()).hexdigest()[:40]

    def _upload(self, path: str, value: dict[str, Any], *, create_only: bool = False) -> None:
        blob = self.bucket.blob(path)
        try:
            blob.upload_from_string(json.dumps(value, separators=(",", ":")),
                                    content_type="application/json",
                                    if_generation_match=0 if create_only else None)
        except PreconditionFailed:
            if not create_only:
                raise

    def _download(self, path: str) -> dict[str, Any]:
        return cast(dict[str, Any], json.loads(self.bucket.blob(path).download_as_text()))

    def _delete_file(self, path: str) -> None:
        try:
            self.bucket.blob(path).delete()
        except NotFound:
            pass

    def by_key(self, owner: str, key: str) -> dict[str, Any] | None:
        return self.get(self._id(owner, key), owner)

    def create(self, owner: str, key: str, request_hash: str,
               payload: dict[str, Any]) -> tuple[dict[str, Any], bool]:
        return self.create_with_quota(owner, key, request_hash, payload)

    def create_with_quota(self, owner: str, key: str, request_hash: str,
                          payload: dict[str, Any], *,
                          claims: Sequence[QuotaClaim] = ()) -> tuple[dict[str, Any], bool]:
        job_id = self._id(owner, key)
        payload_ref = f"web-jobs/{job_id}/request.json"
        self._upload(payload_ref, payload, create_only=True)
        job_ref = self.jobs.document(job_id)
        owner_ref = self.owners.document(owner)
        now = self._now()
        expires = now + RETENTION

        @firestore.transactional
        def insert(tx: Any) -> bool:
            existing: Any = job_ref.get(transaction=tx)
            if existing.exists:
                existing_data = existing.to_dict() or {}
                if existing_data["request_hash"] != request_hash:
                    raise IdempotencyConflict("Idempotency-Key was already used for another analysis.")
                if existing_data["expires_at"] <= now:
                    raise IdempotencyConflict("That analysis has expired. Reload the page and submit it again.")
                return False
            lock: Any = owner_ref.get(transaction=tx)
            active_id = (lock.to_dict() or {}).get("active_id") if lock.exists else None
            abandoned_ref: Any = None
            if active_id:
                active_ref = self.jobs.document(active_id)
                active: Any = active_ref.get(transaction=tx)
                active_data = active.to_dict() or {}
                if active_data.get("state") in ("queued", "running"):
                    if not _abandoned(active_data, now):
                        raise ActiveAnalysisConflict("An analysis is already running in this browser session.")
                    abandoned_ref = active_ref
            # Firestore transactions cannot read after writing, so every counter is read first.
            counters = []
            for claim in claims:
                ref = self.quota.document(claim.bucket)
                counter: Any = ref.get(transaction=tx)
                count = int((counter.to_dict() or {}).get("count", 0))
                if count >= claim.limit:
                    raise UsageLimitExceededError(claim.refusal)
                counters.append((ref, count + 1))
            for ref, count in counters:
                tx.set(ref, {"count": count, "expires_at": now + timedelta(days=2)})
            if abandoned_ref is not None:
                tx.update(abandoned_ref, {**_ABANDONED, "finished_at": now, "revision": firestore.Increment(1)})
            tx.create(job_ref, {"id": job_id, "owner": owner, "request_key": key,
                                "request_hash": request_hash, "payload_ref": payload_ref,
                                "state": "queued", "stage": "queued", "detail": "Waiting for an analysis worker",
                                "revision": 0, "error": None, "paid_started": False,
                                "preview_ref": None, "result_ref": None, "lease_until": None,
                                "created_at": now, "expires_at": expires})
            tx.set(owner_ref, {"active_id": job_id, "expires_at": expires})
            return True

        try:
            created = cast(bool, insert(self.db.transaction()))
        except (ActiveAnalysisConflict, UsageLimitExceededError):
            self._delete_file(payload_ref)  # refused, so no job will ever own the uploaded replay
            raise
        record = self.get(job_id, owner)
        assert record is not None
        return record, created

    def get(self, job_id: str, owner: str | None = None) -> dict[str, Any] | None:
        snapshot: Any = self.jobs.document(job_id).get()
        if not snapshot.exists:
            return None
        record = cast(dict[str, Any], snapshot.to_dict())
        now = self._now()
        if (owner is not None and record["owner"] != owner) or record["expires_at"] <= now:
            return None
        if _abandoned(record, now):
            record.update(_ABANDONED)
        record["payload"] = None
        record["preview"] = {"ready": True} if record.get("preview_ref") else None
        record["result"] = {"ready": True} if record.get("result_ref") else None
        return record

    def read_payload(self, job_id: str) -> dict[str, Any]:
        record = self.get(job_id)
        if record is None:
            raise KeyError(job_id)
        return self._download(record["payload_ref"])

    def read_preview(self, job_id: str) -> dict[str, Any] | None:
        record = self.get(job_id)
        return self._download(record["preview_ref"]) if record and record.get("preview_ref") else None

    def read_result(self, job_id: str) -> dict[str, Any] | None:
        record = self.get(job_id)
        return self._download(record["result_ref"]) if record and record.get("result_ref") else None

    def claim(self, job_id: str) -> bool:
        ref = self.jobs.document(job_id)
        transaction = self.db.transaction()

        @firestore.transactional
        def claim_one(tx: Any) -> bool:
            snapshot: Any = ref.get(transaction=tx)
            if not snapshot.exists:
                return False
            record = snapshot.to_dict() or {}
            now = self._now()
            if record["state"] == "running":
                if record["lease_until"] > now:
                    raise JobBusy(job_id)
                if record.get("paid_started"):
                    tx.update(ref, {"state": "failed", "stage": "failed",
                                    "detail": "Previous model call interrupted",
                                    "error": "The worker stopped during a model call. Verified evidence remains available; no automatic paid retry was made.",
                                    "revision": firestore.Increment(1), "finished_at": now})
                    return False
            elif record["state"] != "queued":
                return False
            tx.update(ref, {"state": "running", "stage": "validating",
                            "detail": "Preparing verified battle evidence",
                            "lease_until": now + _LEASE,
                            "revision": firestore.Increment(1), "started_at": now})
            return True

        return cast(bool, claim_one(transaction))

    def update(self, job_id: str, *, stage: str | None = None, detail: str | None = None,
               preview: dict[str, Any] | None = None, result: dict[str, Any] | None = None,
               state: str | None = None, error: str | None = None,
               paid_started: bool | None = None) -> None:
        now = self._now()
        changes: dict[str, Any] = {"revision": firestore.Increment(1), "lease_until": now + _LEASE}
        if preview is not None:
            path = f"web-jobs/{job_id}/preview.json"
            self._upload(path, preview)
            changes["preview_ref"] = path
            changes["preview_at"] = now  # the runner publishes one preview per job
        if state in ("complete", "failed"):
            changes["finished_at"] = now
        if result is not None:
            path = f"web-jobs/{job_id}/result.json"
            self._upload(path, result)
            changes["result_ref"] = path
        for name, value in (("stage", stage), ("detail", detail), ("state", state),
                            ("error", error), ("paid_started", paid_started)):
            if value is not None:
                changes[name] = value
        self.jobs.document(job_id).update(changes)

    def delete_owner(self, owner: str) -> None:
        """Remove a visitor's jobs with their inputs and results now, instead of when they expire."""
        for snapshot in list(self.jobs.where(filter=firestore.FieldFilter("owner", "==", owner)).stream()):
            record = snapshot.to_dict() or {}
            for name in ("payload_ref", "preview_ref", "result_ref"):
                if record.get(name):
                    self._delete_file(record[name])
            snapshot.reference.delete()
        self.owners.document(owner).delete()
