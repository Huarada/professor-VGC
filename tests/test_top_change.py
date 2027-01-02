"""The one change the page shows first: a fact the answer prints, chosen by code (ADR-168)."""

from types import SimpleNamespace
from typing import Any

import pytest

from src.api.projection import game_view
from src.domain.review_facts import ReviewCatalog, ReviewFact
from src.services.review_answer import render_review, top_change
from src.services.review_facts import HINDSIGHT


def _change(number: int, turn: int, **fields: Any) -> ReviewFact:
    return ReviewFact(**{"id": f"C{number}", "section": "changes", "player": "p1", "turn": turn, "text": f"Change {number}.",
                         "reason": f"Reason {number}.", "effect": f"Effect {number}."} | fields)


def _catalog(*facts: ReviewFact, **fields: Any) -> ReviewCatalog:
    return ReviewCatalog(result="Bob won.", advised=("Ana",), facts=facts, **fields)


def _top(catalog: ReviewCatalog, *chosen: ReviewFact) -> str:
    fact = top_change(catalog, render_review(catalog, chosen or catalog.facts))
    return fact.id if fact else ""


def test_the_most_important_change_comes_first_even_on_a_later_turn() -> None:
    assert _top(_catalog(_change(1, 7), _change(2, 3))) == "C1"


def test_only_a_change_the_answer_prints_is_shown() -> None:
    first, second = _change(1, 7), _change(2, 3)
    assert _top(_catalog(first, second), second) == "C2"
    catalog = _catalog(first)
    assert top_change(catalog, render_review(catalog, (), nothing_fits=True)) is None


@pytest.mark.parametrize("weak", [
    {"reason": f"Bob's Pelipper knocked it out. It had not shown Hurricane before that turn, {HINDSIGHT}."},
    {"effect": "Not evaluated for this turn: the new order applies from the next turn."}])
def test_hindsight_and_unevaluated_advice_come_last(weak: dict[str, str]) -> None:
    weak_fact, plan = _change(1, 7, **weak), _change(2, 0, effect="")
    assert _top(_catalog(weak_fact, plan)) == "C2"
    assert _top(_catalog(weak_fact)) == "C1"  # still shown when it is all there is


def test_a_question_with_its_own_verdict_gets_no_card() -> None:
    assert _top(_catalog(_change(1, 7), answered=True)) == ""
    assert top_change(None, "A free answer.") is None


def test_a_review_with_no_change_gets_no_card() -> None:
    play = _change(1, 2, section="key_plays")
    assert _top(_catalog(play)) == ""


def test_the_browser_gets_the_change_with_its_evidence_and_turn() -> None:
    catalog = _catalog(_change(1, 7))
    result = SimpleNamespace(answer=render_review(catalog, catalog.facts), review_catalog=catalog, regulation_warnings=[], battle_result="",
                             regulation=None, verdicts=[], turn_checks=[], protect_reads=[])
    replay = SimpleNamespace(model_dump=lambda mode: {})
    assert game_view(result, replay, 1)["top_change"] == {  # type: ignore[arg-type]
        "turn": 7, "text": "Change 1.", "reason": "Reason 1.", "effect": "Effect 1."}
    result.review_catalog = None
    assert game_view(result, replay, 1)["top_change"] is None  # type: ignore[arg-type]
