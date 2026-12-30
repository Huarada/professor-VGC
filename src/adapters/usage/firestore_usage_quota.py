"""Firestore-backed :class:`UsageQuotaStore`.

Each bucket is one counter document, ``{collection}/{bucket}``, raised in a
transaction, so two concurrent analyses racing for the last slot cannot both
get it. One read per claim, whatever the limit is (ADR-140).

Every document carries ``expires_at`` (two days after the last claim), so a
Firestore TTL policy on that field can delete old counters automatically; the
quota itself never reads old days, so cleanup is housekeeping only.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, cast

from src.domain.exceptions import UsageQuotaError


class FirestoreUsageQuotaStore:
    """``UsageQuotaStore`` over a Firestore collection."""

    def __init__(self, client: Any, collection: str = "usage_quota") -> None:
        self._client = client
        self._collection = collection

    def claim(self, bucket: str, slots: int) -> int | None:
        from google.cloud import firestore

        try:
            ref = self._client.collection(self._collection).document(bucket)

            @firestore.transactional
            def take(tx: Any) -> int | None:
                count = int((ref.get(transaction=tx).to_dict() or {}).get("count", 0))
                if count >= slots:
                    return None
                tx.set(ref, {"count": count + 1, "expires_at": datetime.now(timezone.utc) + timedelta(days=2)})
                return count + 1

            return cast("int | None", take(self._client.transaction()))
        except Exception as exc:  # noqa: BLE001 - many concrete gRPC/auth exception types
            raise UsageQuotaError(f"Unable to record usage in Firestore: {exc}") from exc

    def claimed(self, bucket: str, slots: int) -> int:
        try:
            snapshot = self._client.collection(self._collection).document(bucket).get()
            return min(slots, int((snapshot.to_dict() or {}).get("count", 0)))
        except Exception as exc:  # noqa: BLE001 - many concrete gRPC/auth exception types
            raise UsageQuotaError(f"Unable to read usage from Firestore: {exc}") from exc

    def close(self) -> None:
        """Release the underlying gRPC channel."""
        self._client.close()
