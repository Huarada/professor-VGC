"""An answer that starts with a verdict or with facts must not end by saying it found none (ADR-170)."""

from typing import Any

import pytest

from src.domain.review_facts import ReviewCatalog, ReviewFact
from src.services.review_answer import NOTHING_ELSE, NOTHING_FITS, review_answer

_PLAY = ReviewFact(id="P1", section="key_plays", player="p1", turn=3, text="Ana's Pelipper blocked it.", reason="The log shows it.")
_CHANGE = ReviewFact(id="C1", section="changes", player="p1", turn=8, text="Option for Ana's Pelipper: Protect.", reason="It fainted.")


def _said(reply: str, *facts: ReviewFact, told: bool = False, **fields: Any) -> str:
    catalog = ReviewCatalog(result="Bob won.", advised=("Ana",), facts=facts, about="Protect", **fields)
    return review_answer(lambda _correction: reply, catalog, told=told)


def test_a_verdict_is_not_followed_by_no_change_passed() -> None:
    answer = _said('{"fact_ids": ["P1"]}', _PLAY, answered=True)
    assert "No change passed" not in answer and "could change" not in answer and "blocked it" in answer
    assert "No change passed the engine's rules for Protect." in _said('{"fact_ids": ["P1"]}', _PLAY)


def test_a_verdict_keeps_the_changes_there_are() -> None:
    assert "### What Ana could change\n- **Turn 8:**" in _said('{"fact_ids": ["P1"]}', _PLAY, _CHANGE, answered=True)


@pytest.mark.parametrize("first", [{"answered": True}, {"told": True}])
def test_choosing_no_fact_does_not_deny_what_was_printed_first(first: dict[str, bool]) -> None:
    answer = _said('{"fact_ids": []}', _PLAY, **first)
    assert NOTHING_ELSE in answer and NOTHING_FITS not in answer
    assert NOTHING_FITS in _said('{"fact_ids": []}', _PLAY)
