"""The testbench's real games: anonymous, separate from the frozen set, varied, and true to the log (ADR-102)."""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

import pytest

from scripts import testbench_corpus as corpus
from scripts.reference_set.build import load_case
from scripts.reference_set.build import load_manifest as load_reference
from scripts.review_audit import audit_review
from src.adapters.parsers.showdown_parser import ShowdownReplayParser
from src.domain.exceptions import UnsupportedRulesError
from src.domain.models import AnalysisRequest, SelectionPlan
from src.domain.series import Bo3AnalysisRequest
from src.services.ground_truth import parse_replay
from src.services.series_analysis import prepare_series
from tests.conftest import build_evidence

_CASES = corpus.load_cases()
_FIXTURES = Path(__file__).parent / "fixtures"
# Checks that compare the damage engine's figures with the log: these tests use a fake engine.
_ENGINE = {"advice sure knockout", "option knockout range", "read knockout range", "read sure knockout",
           "switch keeps half its HP", "speed order"}


def test_the_stored_games_match_their_manifest_and_cover_every_situation() -> None:
    assert corpus.problems() == []
    groups = Counter(case["group"] for case in _CASES)
    assert groups["sample"] == 2 * corpus.SAMPLE and groups["hard"] >= 30 and groups["series"] >= 15
    covered = Counter(name for case in _CASES for name in case["situations"])
    assert set(corpus.SITUATIONS) | {"short", "mirror"} <= set(covered)
    # Both are in the sample, because the old testbench left them out of its unseen games.
    sample = Counter(name for case in _CASES if case["group"] == "sample" for name in case["situations"])
    assert sample["forfeit"] and sample["short"] and not sample["custom_rules"]


@pytest.mark.parametrize("case", _CASES, ids=lambda case: case["id"])
def test_no_stored_game_identifies_its_players(case: dict[str, Any]) -> None:
    for game in case["games"]:
        assert set(game) == {"id", "formatid", "players", "rating", "log"}
        assert game["players"] == ["Player A", "Player B"] and not re.search(r"\d{6,}", game["id"])
        for line in game["log"].splitlines():
            parts = line.split("|")
            assert line.startswith("|"), line
            if parts[1] == "player":
                assert re.fullmatch(r"\|player\|p[12]\|(?:Player [AB]\|\|)?", line), line  # nameless when someone leaves
            elif parts[1] in ("t:", "uhtml"):  # written by us: a fake time, and a fake room for each series
                assert re.fullmatch(r"\|t:\|17000\d{5}", line) or (len(case["games"]) > 1 and case["id"].replace("-", "") in line)
            elif parts[1] == "win":
                assert parts[2] in ("Player A", "Player B")
            else:
                assert parts[1] in corpus._KEPT or parts[1].startswith("-") or "custom rules" in line, line
                assert parts[1] != "-message" or re.fullmatch(r"\|-message\|Player [AB] forfeited\.", line)
                assert not re.search(r"\d{7,}|https?:", line), line
            if parts[1] in ("switch", "drag"):  # no nickname: Pokemon go by species
                name, species = parts[2].split(": ", 1)[1], parts[3].split(",")[0]
                assert species.startswith(name.split(" (")[0]) or name.split("-")[0] == species.split("-")[0], line


def test_private_strings_are_removed_and_a_leak_is_found() -> None:
    log = "\n".join([
        "|j|☆lurker77", "|t:|1792967935", "|player|p1|Real Name|167|1500", "|player|p2|Other One|12|1400",
        '|html|<td align="left">realname</td>', '|uhtml|bestof|<a href="/game-bestof3-gen9championsvgc2026regmb-2704541786">x</a>',
        "|c|☆lurker77|gg Real Name", "|raw|Real Name's rating: 1500", "|raw|<b>2 custom rules:</b> + past", "|inactive|Other One has 10 seconds",
        "|start", "|switch|p1a: realname jr|Garchomp, L50|100/100", "|switch|p2a: Torkoal|Torkoal, L50|100/100", "|turn|1",
        "|move|p1a: realname jr|Protect|p1a: realname jr", "|-message|Other One forfeited.", "|win|Real Name"])
    game = {"id": "gen9championsvgc2026regmb-2704541786", "formatid": "gen9championsvgc2026regmb", "uploadtime": 1792967999,
            "players": ["Real Name", "Other One"], "rating": 1450, "log": log, "views": 3}
    (stored,) = corpus.private_games([game], "hard-x-1")
    assert corpus.leaks([game], [stored]) == []
    assert stored["log"].splitlines() == [
        "|t:|1700003600", "|player|p1|Player A||", "|player|p2|Player B||", "|raw|2 custom rules: + past", "|start",
        "|switch|p1a: Garchomp|Garchomp, L50|100/100", "|switch|p2a: Torkoal|Torkoal, L50|100/100", "|turn|1",
        "|move|p1a: Garchomp|Protect|p1a: Garchomp", "|-message|Player B forfeited.", "|win|Player A"]
    leaked = {**stored, "log": stored["log"] + "\n|raw|realname and lurker77 2704541786"}
    assert corpus.leaks([game], [leaked]) == ["2704541786", "lurker77", "realname"]


def test_the_list_of_original_replays_is_never_committed() -> None:
    ignored = (Path(__file__).resolve().parents[1] / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert corpus.SOURCES.relative_to(corpus.ROOT).as_posix().startswith("data/replays/cache/")
    assert any(line.strip().strip("/") == "data/replays/cache" for line in ignored)


def test_no_game_is_repeated_or_also_in_another_set() -> None:
    def prints(games: list[dict[str, Any]]) -> set[str]:
        return {corpus.fingerprint([game]) for game in games}

    stored = [corpus.fingerprint([game]) for case in _CASES for game in case["games"] if "|move|" in game["log"]]
    assert len(set(stored)) == len(stored)
    frozen = prints([game for entry in load_reference()["cases"] for game in load_case(entry["id"])["games"]])
    assert len(frozen) == 50 and not frozen & set(stored)
    for path in (_FIXTURES / "series").glob("bo3-public-*.json"):
        assert not prints(json.loads(path.read_text(encoding="utf-8"))["games"]) & set(stored)
    for path in (_FIXTURES / "replays").glob("*.json"):
        assert not prints([json.loads(path.read_text(encoding="utf-8"))]) & set(stored)


def test_a_fingerprint_ignores_names_but_not_the_battle() -> None:
    def game(nick: str, hp: int) -> list[dict[str, Any]]:
        return [{"log": f"|move|p1a: {nick}|Protect|p1a: {nick}\n|-damage|p2a: {nick}|{hp}/100"}]

    assert corpus.fingerprint(game("A", 50)) == corpus.fingerprint(game("B", 50)) != corpus.fingerprint(game("A", 51))


@pytest.mark.parametrize("case", [case for case in _CASES if case["group"] != "series"], ids=lambda case: case["id"])
def test_every_fact_of_every_stored_game_matches_the_log(case: dict[str, Any], sample_chaos_path: Path) -> None:
    (game,) = case["games"]
    question = "Coach both players: what was the turning point, and were the leads right?"
    request = AnalysisRequest(session_id=case["id"], replay_json=game, question=question)
    if "refused" in case["situations"]:
        with pytest.raises(UnsupportedRulesError):
            parse_replay(ShowdownReplayParser(), request)
        return
    state = parse_replay(ShowdownReplayParser(), request)
    evidence = build_evidence(sample_chaos_path).assemble(
        request=request, game_state=state, selection=SelectionPlan(), history=[])
    assert evidence.review_catalog is not None
    audit = audit_review(game["log"], evidence.review_catalog.model_dump(mode="json"))
    assert audit.unread == [] and sum(audit.checked.values()) > 0
    assert [problem for problem in audit.problems if problem.split(":")[0] not in _ENGINE] == []


@pytest.mark.parametrize("case", [case for case in _CASES if case["group"] == "series"], ids=lambda case: case["id"])
def test_every_stored_series_is_a_valid_bo3(case: dict[str, Any]) -> None:
    evidence, states = prepare_series(ShowdownReplayParser(), Bo3AnalysisRequest(session_id=case["id"], games=case["games"]))
    assert evidence.complete and max(evidence.score.values()) == 2 and len(states) == len(case["games"])
