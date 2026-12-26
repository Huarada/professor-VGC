"""In-memory Firestore and Storage with the few calls the cloud stores make."""

from __future__ import annotations

import operator
from collections.abc import Iterator
from typing import Any

from google.api_core.exceptions import AlreadyExists, NotFound, PreconditionFailed
from google.cloud import firestore


class FakeSnapshot:
    def __init__(self, ref: FakeRef) -> None:
        self.reference = ref
        data = ref.parent.docs.get(ref.id)
        self._data = dict(data) if data is not None else None
        self.exists = data is not None

    def to_dict(self) -> dict[str, Any] | None:
        return dict(self._data) if self._data is not None else None


class FakeRef:
    def __init__(self, collection: FakeCollection, doc_id: str) -> None:
        self.parent, self.id = collection, doc_id

    def collection(self, name: str) -> FakeCollection:
        return self.parent.nested.setdefault((self.id, name), FakeCollection(name))

    def get(self, transaction: Any = None) -> FakeSnapshot:
        if transaction is not None:
            assert not transaction.wrote, "Firestore transactions cannot read after writing"
        return FakeSnapshot(self)

    def create(self, data: dict[str, Any]) -> None:
        if self.id in self.parent.docs:
            raise AlreadyExists(self.id)
        self.parent.docs[self.id] = dict(data)

    def set(self, data: dict[str, Any], merge: bool = False) -> None:
        self.parent.docs[self.id] = {**(self.parent.docs.get(self.id, {}) if merge else {}), **data}

    def update(self, changes: dict[str, Any]) -> None:
        if self.id not in self.parent.docs:
            raise NotFound(self.id)
        record = self.parent.docs[self.id]
        for name, value in changes.items():
            record[name] = record.get(name, 0) + value.value if isinstance(value, firestore.Increment) else value

    def delete(self) -> None:
        self.parent.docs.pop(self.id, None)


class FakeCollection:
    def __init__(self, name: str) -> None:
        self.name = name
        self.docs: dict[str, dict[str, Any]] = {}
        self.source: FakeCollection | None = None  # the stored collection behind a query
        self.nested: dict[tuple[str, str], FakeCollection] = {}

    def document(self, doc_id: str) -> FakeRef:
        return FakeRef(self, doc_id)

    def where(self, *, filter: Any) -> FakeCollection:  # noqa: A002 - Firestore's own argument name
        def value(key: str, doc: dict[str, Any]) -> Any:
            return key if filter.field_path == "__name__" else doc.get(filter.field_path)

        wanted = filter.value.id if filter.field_path == "__name__" else filter.value
        compare = {"==": operator.eq, ">=": operator.ge, "<": operator.lt}[filter.op_string]
        return self._view({key: doc for key, doc in self.docs.items() if compare(value(key, doc), wanted)})

    def _view(self, docs: dict[str, dict[str, Any]]) -> FakeCollection:
        view = FakeCollection(self.name)
        view.docs, view.source = docs, self.source or self
        return view

    def order_by(self, field: str, direction: str) -> FakeCollection:
        assert field == "__name__" and direction == firestore.Query.DESCENDING
        return self._view(dict(sorted(self.docs.items(), reverse=True)))

    def limit(self, count: int) -> FakeCollection:
        return self._view(dict(list(self.docs.items())[:count]))

    def stream(self) -> Iterator[FakeSnapshot]:
        return iter([FakeSnapshot(FakeRef(self.source or self, key)) for key in list(self.docs)])


class FakeTransaction:
    """Enough of the client's transaction for the real ``firestore.transactional`` decorator."""

    _max_attempts = 1
    _read_only = False
    _id = b"tx"

    def __init__(self) -> None:
        self.wrote = False

    def _clean_up(self) -> None: ...
    def _begin(self, retry_id: bytes | None = None) -> None: ...
    def _commit(self) -> None: ...
    def _rollback(self) -> None: ...

    def create(self, ref: FakeRef, data: dict[str, Any]) -> None:
        self.wrote = True
        ref.create(data)

    def set(self, ref: FakeRef, data: dict[str, Any], merge: bool = False) -> None:
        self.wrote = True
        ref.set(data, merge=merge)

    def update(self, ref: FakeRef, changes: dict[str, Any]) -> None:
        self.wrote = True
        ref.update(changes)


class FakeBatch:
    def __init__(self) -> None:
        self._refs: list[FakeRef] = []

    def delete(self, ref: FakeRef) -> None:
        self._refs.append(ref)

    def commit(self) -> None:
        for ref in self._refs:
            ref.delete()


class FakeFirestore:
    def __init__(self) -> None:
        self.collections: dict[str, FakeCollection] = {}
        self.fail: Exception | None = None
        self.closed = False

    def collection(self, name: str) -> FakeCollection:
        if self.fail:
            raise self.fail
        return self.collections.setdefault(name, FakeCollection(name))

    def transaction(self) -> FakeTransaction:
        return FakeTransaction()

    def batch(self) -> FakeBatch:
        return FakeBatch()

    def close(self) -> None:
        self.closed = True


class FakeBucket:
    def __init__(self) -> None:
        self.files: dict[str, str] = {}

    def blob(self, path: str) -> FakeBlob:
        return FakeBlob(self, path)


class FakeBlob:
    def __init__(self, bucket: FakeBucket, path: str) -> None:
        self._bucket, self._path = bucket, path

    def upload_from_string(self, text: str, *, content_type: str, if_generation_match: int | None = None) -> None:
        assert content_type == "application/json"
        if if_generation_match == 0 and self._path in self._bucket.files:
            raise PreconditionFailed(self._path)
        self._bucket.files[self._path] = text

    def download_as_text(self) -> str:
        if self._path not in self._bucket.files:
            raise NotFound(self._path)
        return self._bucket.files[self._path]

    def delete(self) -> None:
        if self._path not in self._bucket.files:
            raise NotFound(self._path)
        del self._bucket.files[self._path]
