"""The player-review set (ADR-139): new anonymized games, blind answers, and a report that keeps every serious error."""

from __future__ import annotations

import json
import re
from pathlib import Path

from scripts.battle_log import read_battle
from scripts.player_review.build import CASES, QUESTIONS
from scripts.player_review.page import readable
from scripts.player_review.report import build_report, load_ratings, sign_test


def test_the_stored_games_carry_no_names_numbers_links_or_real_times() -> None:
    cases = json.loads(CASES.read_text(encoding="utf-8"))["cases"]
    assert len(cases) == 16 and {case["question_key"] for case in cases} == set(QUESTIONS)
    for case in cases:
        first, log = case["game"]["log"].split("\n", 1)
        assert first == "|t:|1700003600"  # the fixed time private_games writes, never the real one
        assert set(case["game"]) == {"formatid", "log"}
        assert not re.search(r"\d{9,}|https?://|\|(?:c|j|l|chat|html|uhtml|inactive)\|", log), case["id"]
        named = {name for name in re.findall(r"^\|player\|p[12]\|([^|\n]*)", log, re.M) if name}
        assert named == {"Player A", "Player B"}, case["id"]


def test_the_page_reads_the_game_as_plain_turns() -> None:
    log = "\n".join(["|player|p1|Player A||", "|player|p2|Player B||", "|poke|p1|Garchomp, L50, M|",
                     "|switch|p1a: Garchomp|Garchomp, L50|100/100", "|turn|1",
                     "|move|p1a: Garchomp|Protect|p1a: Garchomp", "|move|p2a: Torkoal|Heat Wave|p1a: Garchomp",
                     "|-damage|p1a: Garchomp|40/100", "|faint|p1a: Garchomp", "|win|Player B"])
    game = readable(log)
    assert game["teams"] == {"Player A": ["Garchomp"], "Player B": []}
    assert game["turns"][1]["lines"] == ["Player A's Garchomp used Protect", "Player B's Torkoal used Heat Wave into "
                                         "Player A's Garchomp", "  Player A's Garchomp: 40/100 HP",
                                         "  Player A's Garchomp fainted", "Player B won"]


def test_the_report_unblinds_by_question_type_and_keeps_every_problem_and_comment(tmp_path: Path) -> None:
    rows = [{"id": "pr-01-turning", "question_key": "turning"}, {"id": "pr-02-decisions", "question_key": "decisions"}]
    key = {"pr-01-turning": {"A": "reference", "B": "product"}, "pr-02-decisions": {"A": "product", "B": "reference"}}
    first = ("Coaching answer review\nExperience: 1 to 3 years\n\npr-01-turning: useful 5/5, prefers B\n"
             "Problem: Turn 3: Garchomp did not faint\n\npr-02-decisions: useful 2/5, prefers neither\n\nComment: Too long")
    (tmp_path / "r1.json").write_text(json.dumps({"data": {"text": first, "cases": {}}}), encoding="utf-8")
    (tmp_path / "r2.txt").write_text("pr-01-turning: useful 2/5, prefers A\r\npr-99-gone: useful 1/5, prefers A\r\n", encoding="utf-8")
    report = build_report(load_ratings(tmp_path), key, rows)
    assert "| turning | 2 | 3.50 | 1 | 1 | 0 | 1.000 |" in report and "| decisions | 1 | 2.00 | 0 | 0 | 1 | 1.000 |" in report
    assert "- pr-01-turning, R1: Turn 3: Garchomp did not faint" in report and "- R1: Too long" in report
    assert "| R1 | 1 to 3 years | 2 |" in report and "| R2 | - | 1 |" in report and "pr-99" not in report
    assert sign_test(5, 0) == 0.0625 and sign_test(0, 0) == 1.0


def test_the_loser_asks_a_question_the_app_suggests() -> None:
    page = (Path(__file__).parents[1] / "web" / "src" / "App.tsx").read_text(encoding="utf-8")
    for case in json.loads(CASES.read_text(encoding="utf-8"))["cases"]:
        assert case["question"] == QUESTIONS[case["question_key"]] and f"'{case['question']}'" in page
        battle = read_battle(case["game"]["log"])
        assert case["player"] == next(name for side, name in battle.names.items() if side != battle.winner)


def test_the_answers_are_audited_and_for_the_player_who_asked() -> None:
    cases = {case["id"]: case for case in json.loads(CASES.read_text(encoding="utf-8"))["cases"]}
    rows = json.loads(CASES.with_name("answers.json").read_text(encoding="utf-8"))["rows"]
    shown = {row["id"]: row for row in json.loads((CASES.parent / "page" / "cases.json").read_text(encoding="utf-8"))}
    assert [row["id"] for row in rows] == list(cases) == list(shown)
    for row in rows:
        assert row["fact_audit"]["checks"] and not row["fact_audit"]["problems"] and not row["fact_audit"]["unread"]
        assert row["question"] == cases[row["id"]]["question"] and "### Turning point" not in "".join(row["answers"].values())
        assert shown[row["id"]]["answers"] == row["answers"] and shown[row["id"]]["player"] == cases[row["id"]]["player"]
        assert row["identical"] == (row["answers"]["A"] == row["answers"]["B"])
        for label, first in row["first"].items():
            assert not first or first.split("**")[2].split(" **Why:")[0].strip() in row["answers"][label]
