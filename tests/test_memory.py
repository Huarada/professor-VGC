"""Tests for conversation memory adapters."""

from __future__ import annotations

import pytest

from src.adapters.memory.conversation_memory import InMemoryConversationMemory
from src.adapters.memory.firestore_conversation_memory import FirestoreConversationMemory
from src.adapters.memory.sqlite_conversation_memory import SqliteConversationMemory
from src.domain.models import ChatMessage
from tests.fake_firestore import FakeFirestore


def test_in_memory_roundtrip():
    mem = InMemoryConversationMemory()
    mem.append("s1", ChatMessage(role="user", content="hi"))
    mem.append("s1", ChatMessage(role="assistant", content="hello"))
    assert [m.content for m in mem.load("s1")] == ["hi", "hello"]
    mem.clear("s1")
    assert mem.load("s1") == []


@pytest.mark.parametrize("backend", ["memory", "sqlite", "firestore"])
def test_clearing_a_visitor_clears_every_replay_of_theirs(backend, tmp_path):
    """ADR-143: each replay has its own conversation, and the visitor's reset forgets them all."""
    mem = {"memory": InMemoryConversationMemory,
           "sqlite": lambda: SqliteConversationMemory(tmp_path / "m.sqlite3"),
           "firestore": lambda: FirestoreConversationMemory("p", "d", db=FakeFirestore())}[backend]()
    for session in ("owner", "owner:game1", "owner:game2", "owner2:game1", "other"):
        mem.append(session, ChatMessage(role="user", content=session))
    assert [m.content for m in mem.load("owner:game1")] == ["owner:game1"]
    mem.clear("owner:game1")
    assert mem.load("owner:game1") == [] and mem.load("owner:game2")
    mem.clear("owner")
    assert mem.load("owner") == mem.load("owner:game2") == []
    assert mem.load("owner2:game1") and mem.load("other")
