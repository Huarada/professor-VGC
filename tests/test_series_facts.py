"""The BO3 series summary's own facts, checked by an auditor that reads the raw logs (ADR-114)."""

from __future__ import annotations

import pytest

from scripts.series_audit import audit_series
from scripts.testbench_corpus import load_cases
from src.adapters.parsers.showdown_parser import ShowdownReplayParser
from src.domain.review_facts import ReviewCatalog
from src.domain.series import Bo3AnalysisRequest
from src.services.series_analysis import prepare_series
from src.services.series_facts import build_series_catalog


def _series(entry):
    games = entry["games"]
    evidence, states = prepare_series(ShowdownReplayParser(), Bo3AnalysisRequest(session_id="s", games=games))
    empty = ReviewCatalog(result="", advised=("Player A", "Player B"), facts=())  # the series' own facts only
    catalog = build_series_catalog(evidence, states, [empty] * len(games))
    return [str(game["log"]) for game in games], catalog.model_dump(mode="json")


@pytest.mark.parametrize("entry", load_cases("series"), ids=lambda entry: entry["id"])
def test_every_series_fact_matches_the_logs(entry):
    logs, catalog = _series(entry)
    audit = audit_series(logs, catalog)
    assert not audit.problems and not audit.unread
    assert audit.checked["score"] == 1 and audit.checked["leads"] == len(logs)


def test_wrong_series_facts_are_caught():
    logs, catalog = _series(next(entry for entry in load_cases("series") if entry["id"] == "series-mb-09"))
    lines = catalog["result"].split("\n")
    assert lines[1].startswith("- **Game 1:** Player A won. Leads: Player A Charizard and Tyranitar")

    def problems(**change):
        return audit_series(logs, {**catalog, **change}).problems

    assert problems(result="\n".join([lines[0].replace("2-0", "2-1"), *lines[1:]]))
    assert problems(result="\n".join([lines[0], lines[1].replace("Player A won", "Player B won"), *lines[2:]]))
    # The error found by hand on 2026-12-02: a lead that never happened.
    assert problems(result="\n".join([lines[0], lines[1].replace("Charizard and Tyranitar", "Charizard and Venusaur"),
                                      *lines[2:]]))
    assert problems(result="\n".join([lines[0], lines[1].replace("Garchomp, Mawile", "Garchomp, Kangaskhan"), *lines[2:]]))
    threat = next(fact for fact in catalog["facts"] if fact["text"].startswith("Plan for "))
    wrong = {**threat, "reason": threat["reason"].replace("3 of the 8", "4 of the 8")}
    assert problems(facts=[wrong])


def test_a_series_answer_says_which_game_each_fact_comes_from():
    from src.domain.review_facts import ReviewFact
    from src.services.review_answer import render_review

    facts = (ReviewFact(id="P1", section="key_plays", player="Player A", turn=3, game=2, text="Play.", reason="r"),
             ReviewFact(id="C1", section="changes", player="Player A", turn=0, game=0, text="Plan.", reason="r"),
             ReviewFact(id="C2", section="changes", player="Player A", turn=0, game=1, text="Lead.", reason="r"))
    answer = render_review(ReviewCatalog(result="Player A won the series.", advised=("Player A",), facts=facts,
                                         series=True), facts)
    assert "- **Game 2, turn 3:** Play." in answer
    assert "- **Whole series:** Plan." in answer and "- **Game 1, whole game:** Lead." in answer
    assert answer.index("Whole series") < answer.index("Game 1, whole game")  # series facts first, then by game


def test_a_series_game_with_custom_rules_gets_a_limitation():
    """ADR-116: each game played with rules that change legality is named in the series limitations."""
    from tests.test_bo3_inference import log

    custom = "|raw|<summary><strong>2 custom rules:</strong></summary> + past, Best of = 3</details>"
    request = Bo3AnalysisRequest(session_id="s", games=[log(), log(swapped=True) + "\n" + custom])
    evidence, _ = prepare_series(ShowdownReplayParser(), request)
    notes = [note for note in evidence.limitations if "custom rules" in note]
    assert len(notes) == 1 and notes[0].startswith("Game 2: ") and "(+ past)" in notes[0]
