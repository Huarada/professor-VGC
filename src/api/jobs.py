"""Durable local job store for API development and single-host deployment.

Production multi-instance deployment requires a shared store and external queue.
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
import time
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Protocol


class IdempotencyConflict(Exception):
    """A key was reused with a different request body."""


class ActiveAnalysisConflict(Exception):
    """An owner already has a running analysis."""


class JobBusy(Exception):
    """Another worker still holds this job, so its delivery must be tried again later."""


_TIMES = ("created_at", "started_at", "preview_at", "finished_at")
_DONE = ("complete", "failed")


def job_timing(job: dict[str, Any]) -> dict[str, float | None]:
    """Seconds a job waited for a worker, until its verified evidence, in the worker and in all (ADR-129).

    ``None`` until both ends are known. Stores keep epoch seconds (SQLite) or datetimes (Firestore)."""
    at = {name: value.timestamp() if isinstance(value, datetime) else value
          for name in _TIMES for value in [job.get(name)]}

    def span(start: str, end: str) -> float | None:
        first, last = at[start], at[end]
        return round(last - first, 2) if first is not None and last is not None else None

    return {"queued_seconds": span("created_at", "started_at"), "preview_seconds": span("started_at", "preview_at"),
            "run_seconds": span("started_at", "finished_at"), "total_seconds": span("created_at", "finished_at")}


def conversation_id(owner: str, replay: str) -> str:
    """The memory one visitor's questions about one replay share (ADR-143).

    Only the log identifies a replay: the rest of Showdown's JSON, such as its view count, changes between fetches."""
    try:
        document = json.loads(replay)
    except ValueError:
        document = None
    log = document.get("log") if isinstance(document, dict) else None
    text = log if isinstance(log, str) else replay
    return f"{owner}:{hashlib.sha256(' '.join(text.split()).encode()).hexdigest()[:16]}"


class JobStore(Protocol):
    def by_key(self, owner: str, key: str) -> dict[str, Any] | None: ...
    def create(self, owner: str, key: str, request_hash: str,
               payload: dict[str, Any]) -> tuple[dict[str, Any], bool]: ...
    def get(self, job_id: str, owner: str | None = None) -> dict[str, Any] | None: ...
    def claim(self, job_id: str) -> bool: ...  # raises JobBusy while another worker holds the job
    def update(self, job_id: str, *, stage: str | None = None, detail: str | None = None,
               preview: dict[str, Any] | None = None, result: dict[str, Any] | None = None,
               state: str | None = None, error: str | None = None,
               paid_started: bool | None = None) -> None: ...
    def read_payload(self, job_id: str) -> dict[str, Any]: ...
    def read_preview(self, job_id: str) -> dict[str, Any] | None: ...
    def read_result(self, job_id: str) -> dict[str, Any] | None: ...
    def delete_owner(self, owner: str) -> None: ...


class SqliteJobStore:
    def __init__(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        with self._connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS analysis_jobs (
                id TEXT PRIMARY KEY, owner TEXT NOT NULL, request_key TEXT NOT NULL,
                request_hash TEXT NOT NULL, payload TEXT NOT NULL, state TEXT NOT NULL,
                stage TEXT NOT NULL, detail TEXT NOT NULL, revision INTEGER NOT NULL,
                preview TEXT, result TEXT, error TEXT, paid_started INTEGER NOT NULL DEFAULT 0,
                quota_claimed INTEGER NOT NULL DEFAULT 0,
                UNIQUE(owner, request_key))""")
            columns = {row[1] for row in db.execute("PRAGMA table_info(analysis_jobs)")}
            if "paid_started" not in columns:
                db.execute("ALTER TABLE analysis_jobs ADD COLUMN paid_started INTEGER NOT NULL DEFAULT 0")
            if "quota_claimed" not in columns:
                db.execute("ALTER TABLE analysis_jobs ADD COLUMN quota_claimed INTEGER NOT NULL DEFAULT 0")
            for name in _TIMES:
                if name not in columns:
                    db.execute(f"ALTER TABLE analysis_jobs ADD COLUMN {name} REAL")

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.path, timeout=15)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA busy_timeout=15000")
        return db

    def by_key(self, owner: str, key: str) -> dict[str, Any] | None:
        with self._connect() as db:
            row = db.execute("SELECT * FROM analysis_jobs WHERE owner=? AND request_key=?", (owner, key)).fetchone()
        return self._record(row) if row else None

    def create(self, owner: str, key: str, request_hash: str, payload: dict[str, Any]) -> tuple[dict[str, Any], bool]:
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT * FROM analysis_jobs WHERE owner=? AND request_key=?", (owner, key)).fetchone()
            if row:
                if row["request_hash"] != request_hash:
                    raise IdempotencyConflict("Idempotency-Key was already used for another analysis.")
                return self._record(row), False
            active = db.execute("""SELECT id FROM analysis_jobs WHERE owner=?
                AND state IN ('queued','running') LIMIT 1""", (owner,)).fetchone()
            if active:
                raise ActiveAnalysisConflict("An analysis is already running in this browser session.")
            job_id = uuid.uuid4().hex
            db.execute("""INSERT INTO analysis_jobs
                (id,owner,request_key,request_hash,payload,state,stage,detail,revision,created_at)
                VALUES (?,?,?,?,?,'queued','queued','Waiting for an analysis worker',0,?)""",
                (job_id, owner, key, request_hash, json.dumps(payload), time.time()))
        return self.get(job_id, owner), True  # type: ignore[return-value]

    def get(self, job_id: str, owner: str | None = None) -> dict[str, Any] | None:
        with self._connect() as db:
            if owner is None:
                row = db.execute("SELECT * FROM analysis_jobs WHERE id=?", (job_id,)).fetchone()
            else:
                row = db.execute("SELECT * FROM analysis_jobs WHERE id=? AND owner=?", (job_id, owner)).fetchone()
        return self._record(row) if row else None

    def read_payload(self, job_id: str) -> dict[str, Any]:
        job = self.get(job_id)
        if job is None:
            raise KeyError(job_id)
        return dict(job["payload"])

    def read_preview(self, job_id: str) -> dict[str, Any] | None:
        job = self.get(job_id)
        return job["preview"] if job else None

    def read_result(self, job_id: str) -> dict[str, Any] | None:
        job = self.get(job_id)
        return job["result"] if job else None

    def claim(self, job_id: str) -> bool:
        with self._connect() as db:
            changed = db.execute("""UPDATE analysis_jobs SET state='running',stage='validating',
                detail='Preparing verified battle evidence',revision=revision+1,started_at=?
                WHERE id=? AND state='queued' AND quota_claimed=1""", (time.time(), job_id)).rowcount
        return bool(changed)

    def delete_owner(self, owner: str) -> None:
        with self._connect() as db:
            db.execute("DELETE FROM analysis_jobs WHERE owner=?", (owner,))

    def mark_quota_claimed(self, job_id: str) -> None:
        with self._connect() as db:
            db.execute("UPDATE analysis_jobs SET quota_claimed=1,revision=revision+1 WHERE id=? AND state='queued'",
                       (job_id,))

    def recover_after_restart(self) -> list[str]:
        """Keep verified previews, fail uncertain running work, resume unstarted jobs."""
        now = time.time()
        with self._connect() as db:
            db.execute("""UPDATE analysis_jobs SET state='failed',stage='failed',
                detail='Submission interrupted',error='The server restarted before the analysis was reserved.',
                revision=revision+1,finished_at=? WHERE state='queued' AND quota_claimed=0""", (now,))
            db.execute("""UPDATE analysis_jobs SET state='failed',stage='failed',
                detail='Analysis interrupted',error='The server restarted during analysis; verified evidence remains available.',
                revision=revision+1,finished_at=? WHERE state='running'""", (now,))
            queued = db.execute("SELECT id FROM analysis_jobs WHERE state='queued' AND quota_claimed=1").fetchall()
        return [row["id"] for row in queued]

    def update(self, job_id: str, *, stage: str | None = None, detail: str | None = None,
               preview: dict[str, Any] | None = None, result: dict[str, Any] | None = None,
               state: str | None = None, error: str | None = None,
               paid_started: bool | None = None) -> None:
        values: list[Any] = []
        changes = []
        for name, value in (("stage", stage), ("detail", detail), ("preview", preview),
                            ("result", result), ("state", state), ("error", error)):
            if value is not None:
                changes.append(f"{name}=?")
                values.append(json.dumps(value) if name in ("preview", "result") else value)
        if paid_started is not None:
            changes.append("paid_started=?")
            values.append(int(paid_started))
        if preview is not None:
            changes.append("preview_at=COALESCE(preview_at,?)")
            values.append(time.time())
        if state in _DONE:
            changes.append("finished_at=?")
            values.append(time.time())
        if not changes:
            return
        values.append(job_id)
        with self._connect() as db:
            db.execute(f"UPDATE analysis_jobs SET {', '.join(changes)},revision=revision+1 WHERE id=?", values)

    @staticmethod
    def _record(row: sqlite3.Row) -> dict[str, Any]:
        record = dict(row)
        for name in ("payload", "preview", "result"):
            if record[name] is not None:
                record[name] = json.loads(record[name])
        return record
