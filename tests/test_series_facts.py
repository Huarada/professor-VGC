"""The BO3 series summary's own facts, checked by an auditor that reads the raw logs (ADR-114)."""

from __future__ import annotations

import pytest

from scripts.battle_log import read_battle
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


def _before(catalog, game):
    return [fact for fact in catalog["facts"] if fact["turn"] == -1 and fact["game"] == game]


_THREE = [entry for entry in load_cases("series") if len(entry["games"]) == 3]


@pytest.mark.parametrize("entry", _THREE, ids=lambda entry: entry["id"])
def test_advice_before_a_game_ignores_that_game_and_later_ones(entry):
    """ADR-137: game 3 reveals more (new Pokemon, moves, knockouts), but the advice before game 2 is what a player knew
    after game 1 only; the advice before game 3 does not change when game 3 is left out."""
    games = entry["games"]
    _, full = _series(entry)
    _, two = _series({**entry, "games": games[:2]})
    assert _before(full, 2) == _before(two, 2)
    from src.services.series_facts import before_game

    evidence, states = prepare_series(ShowdownReplayParser(), Bo3AnalysisRequest(session_id="s", games=games))
    for name in evidence.players:  # the game being prepared for, and the ones after it, can be anything
        changed = evidence.model_copy(update={"games": [*evidence.games[:2], evidence.games[0].model_copy(
            update={"number": 3})]})
        assert before_game(3, name, changed, [*states[:2], states[0]]) == before_game(3, name, evidence, states)


@pytest.mark.parametrize("entry", _THREE, ids=lambda entry: entry["id"])
def test_swapping_the_games_changes_the_advice_to_what_the_new_first_game_showed(entry):
    """ADR-137: with games 2 and 1 swapped, the advice before the second game comes from the old game 2 only, which the
    independent auditor checks against that log alone."""
    from scripts.series_audit import _before as audit_before
    from scripts.review_audit import Audit
    from src.services.series_facts import before_game

    games = entry["games"]
    evidence, states = prepare_series(ShowdownReplayParser(), Bo3AnalysisRequest(session_id="s", games=games))
    swapped = evidence.model_copy(update={"games": [evidence.games[1].model_copy(update={"number": 1}),
                                                    evidence.games[0].model_copy(update={"number": 2})]})
    out = Audit()
    for name in evidence.players:
        for fact in before_game(2, name, swapped, [states[1], states[0]]):
            audit_before(fact.model_dump(mode="json"), [read_battle(str(games[1]["log"])),
                                                       read_battle(str(games[0]["log"]))], out)
    assert not out.problems and not out.unread


def test_wrong_changes_and_advice_before_a_game_are_caught():
    entry = next(entry for entry in _THREE if _series(entry)[1]["result"].count("Changes since") >= 1
                 and _before(_series(entry)[1], 2))
    logs, catalog = _series(entry)

    def problems(**change):
        return audit_series(logs, {**catalog, **change}).problems

    lines = catalog["result"].split("\n")
    index = next(i for i, line in enumerate(lines) if "Changes since" in line)
    changed = lines[index]
    assert problems(result="\n".join([*lines[:index], changed.replace("for the first time", "for the first time; Player A "
                                                                      "brought Pikachu for the first time"), *lines[index + 1:]]))
    assert problems(result="\n".join([*lines[:index], changed.split(" Changes since")[0], *lines[index + 1:]]))  # left out
    fact = _before(catalog, 2)[0]
    for key, old, new in (("reason", "game 1", "games 1-2"), ("effect", "only game 1", "only games 1-2"),
                          ("game", 2, 3)):
        wrong = {**fact, key: new if key == "game" else fact[key].replace(old, new, 1)}
        assert wrong != fact and audit_series(logs, {**catalog, "facts": [wrong]}).problems + \
            audit_series(logs, {**catalog, "facts": [wrong]}).unread, (key, old)
