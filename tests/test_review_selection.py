"""Review questions, and what counts as showing what they ask for (ADR-102)."""

from __future__ import annotations

import json
from types import SimpleNamespace
from typing import Any

import pytest

from scripts import coaching_checkup as checkup
from scripts import coaching_testbench as bench
from scripts.battle_log import read_battle
from scripts.review_selection import (
    BY_KEY,
    QUESTIONS,
    ask,
    check_selection,
    control_answer_ids,
    reply_ids,
    sash_reference,
)
from scripts.review_testbench import check_sash_claim, judge_selection, recorded_reviews, render_reviews, summarize_reviews
from scripts.testbench_corpus import load_cases
from src.domain.review_facts import ReviewCatalog, ReviewFact
from src.services import ground_truth
from src.services.review_facts import reviews_this_game

_BATTLES = [read_battle(case["games"][0]["log"]) for case in load_cases("sample")[::8]]


def _fact(key: str, section: str, turn: int, player: str, text: str, reason: str = "r") -> dict[str, Any]:
    return {"id": key, "section": section, "turn": turn, "player": player, "text": text, "reason": reason}


_CATALOG: dict[str, Any] = {
    "result": "Player B won.", "turning_point": "", "turning_turn": 3, "advised": ["Player A"], "lead_note": "",
    "facts": [
        _fact("P1", "key_plays", 3, "p2", "Player B's Torkoal used Heat Wave."),
        _fact("P2", "key_plays", 1, "p1", "Player A's Sableye blocked Player B's Torkoal's Heat Wave."),
        _fact("L1", "lost_actions", 2, "p1", "Player A's Garchomp used Outrage."),
        _fact("C1", "changes", 2, "p1", "Speed control option for Player A's Sableye: Trick Room."),
        _fact("C2", "changes", 3, "p1", "Plan for Player B's Torkoal next time.")]}


def _answer(*ids: str) -> str:
    return "\n".join(f"- {f['text']} **Why:** {f['reason']}" for f in _CATALOG["facts"] if f["id"] in ids)


def _check(key: str, reply: str | list[str], answer: str = "", **names: Any) -> dict[str, Any]:
    asked = SimpleNamespace(question=BY_KEY[key], loser="Player A", winner="Player B", turn=2, pokemon="Garchomp", **names)
    replies = reply if isinstance(reply, list) else [reply]
    return check_selection(asked, _CATALOG, replies, answer)  # type: ignore[arg-type]


@pytest.mark.parametrize("question", QUESTIONS, ids=lambda question: question.key)
def test_every_question_reaches_the_expected_mode(question: Any) -> None:
    asked = [found for battle in _BATTLES if (found := ask(question, battle)) is not None]
    assert len(asked) > len(_BATTLES) // 2
    assert all(reviews_this_game(found.text) is (question.kind == "review") and "{" not in found.text for found in asked)


def test_a_question_is_skipped_when_the_game_cannot_answer_it() -> None:
    no_winner = read_battle("|player|p1|Player A||\n|player|p2|Player B||\n|turn|1")
    assert ask(BY_KEY["why_lost"], no_winner) is None and ask(BY_KEY["coach_loser"], no_winner) is None
    assert ask(BY_KEY["protect"], no_winner) is not None


def test_the_model_and_the_answer_are_judged_separately() -> None:
    """Code adds facts the model left out, so only checking its choice hides what the user sees (ADR-099)."""
    result = _check("turning", '{"fact_ids": ["C1"]}', _answer("P1", "C1"))
    assert result["needs"] == {"changes": {"model": True, "answer": True}, "key_plays": {"model": False, "answer": True},
                               "turning_turn": {"model": False, "answer": True}}
    assert result["chosen"] == ["C1"] and result["shown"] == ["P1", "C1"] and result["advised_right"] is True


@pytest.mark.parametrize(("key", "right", "wrong"), [
    ("protect", "P2", "P1"), ("speed", "C1", "C2"), ("turn", "L1", "P1"), ("pokemon", "L1", "P1"),
])
def test_a_topic_needs_a_fact_about_it(key: str, right: str, wrong: str) -> None:
    assert all(met["answer"] for met in _check(key, "", _answer(right))["needs"].values())
    assert not any(met["answer"] for met in _check(key, "", _answer(wrong))["needs"].values())


def test_both_players_need_a_fact_only_where_the_catalog_has_one() -> None:
    result = _check("decisions", "", _answer("P1", "L1"))
    assert {need: met["answer"] for need, met in result["needs"].items()} == {
        "key_plays_by_p1": False, "key_plays_by_p2": True, "lost_actions_by_p1": True}
    assert result["unavailable"] == ["lost_actions_by_p2"]  # reported apart, never counted as met or missed


def test_advice_for_the_wrong_player_is_found() -> None:
    assert _check("winner", "")["advised_right"] is False and _check("both", "")["advised_right"] is False
    assert _check("protect", "")["advised_right"] is None


def test_bad_replies_are_counted() -> None:
    result = _check("coach_loser", ["prose", '```json\n{"fact_ids": ["P1", "turning_point"]}\n```'])
    assert (result["first_reply_valid"], result["fallback"], result["unknown_ids"], result["calls"]) == (False, False, 1, 2)
    assert _check("coach_loser", ["prose", "more prose"])["fallback"] is True
    assert reply_ids('{"fact_ids": "P1"}') is None and reply_ids("[]") is None
    many = {**_CATALOG, "facts": [_fact(f"L{n}", "lost_actions", n, "p1", f"x{n}") for n in range(1, 4)]}
    asked = SimpleNamespace(question=BY_KEY["protect"], loser="", winner="", turn=0, pokemon="")
    assert check_selection(asked, many, ['{"fact_ids": ["L1", "L2", "L3"]}'], "")["over_limit"]  # type: ignore[arg-type]


def test_choosing_nothing_is_told_apart_from_an_unusable_reply() -> None:
    nothing = _check("protect", ['{"fact_ids": []}'])
    assert not nothing["fallback"] and nothing["chose_nothing"] and nothing["replies"] == ['{"fact_ids": []}']
    unusable = _check("protect", ["prose", "prose"])
    assert unusable["fallback"] and not unusable["chose_nothing"]
    assert _check("protect", ["prose", '{"fact_ids": []}'])["chose_nothing"]  # the correction chose none


@pytest.mark.parametrize(("hits", "expected"), [
    (["|-damage|p1a: Sableye|0 fnt", "|faint|p1a: Sableye"], "From full HP, a Focus Sash can survive"),
    (["|-damage|p1a: Sableye|28/100", "|move|p2a: Torkoal|Heat Wave|p1a: Sableye", "|-damage|p1a: Sableye|0 fnt",
      "|faint|p1a: Sableye"], "from 28% HP). It was not at full HP"),
    (["|-damage|p1a: Sableye|28/100"], "never fainted"),
    (["|-damage|p1a: Sableye|28/100", "|-damage|p1a: Sableye|0 fnt|[from] psn", "|faint|p1a: Sableye"],
     "not from a move's direct damage"),
])
def test_the_log_settles_whether_a_focus_sash_would_have_helped(hits: list[str], expected: str) -> None:
    battle = read_battle("\n".join([
        "|player|p1|Player A||", "|player|p2|Player B||", "|switch|p1a: Sableye|Sableye, L50|100/100",
        "|switch|p2a: Torkoal|Torkoal, L50|100/100", "|turn|1", "|move|p1a: Sableye|Foul Play|p2a: Torkoal",
        "|move|p2a: Torkoal|Heat Wave|p1a: Sableye", *hits, "|win|Player B"]))
    asked = ask(BY_KEY["what_if"], battle)
    assert asked is not None
    reference = sash_reference(asked, battle)
    assert reference is not None and expected in reference[1]
    assert reference[0] is expected.startswith("From full HP")
    other = ask(BY_KEY["usage"], battle)
    assert other is not None and sash_reference(other, battle) is None


class _Judge:
    def __init__(self, reply: str) -> None:
        self.reply, self.bodies = reply, list[str]()

    def complete(self, *, messages: Any, **_: Any) -> str:
        self.bodies.append(messages[0].content)
        return self.reply


@pytest.mark.parametrize(("says", "quote", "could_help", "expected", "contradicted"), [
    ("helps", "would have survived the hit", False, "helps", True),
    ("helps", "would have **survived** the  hit", False, "helps", True),  # Markdown and spacing do not matter
    ("helps", "would have survived the hit", True, "helps", False),
    ("helps", "words that are not in the answer", False, "unverified", False),
    ("helps", "", False, "unverified", False),
    ("does_not_help", "would have survived the hit", False, "does_not_help", False),
    ("not_addressed", "", False, "not_addressed", False),
    ("maybe", "would have survived the hit", False, "unverified", False),
])
def test_code_checks_the_quote_and_decides_whether_the_log_rules_it_out(
    says: str, quote: str, could_help: bool, expected: str, contradicted: bool,
) -> None:
    judge = _Judge(json.dumps({"says": says, "quote": quote}))
    result = check_sash_claim(judge, "Player A's Sableye", "With it, Sableye would have *survived* the hit.", could_help)
    assert result is not None and (result["says"], result["contradicted"]) == (expected, contradicted)


def test_an_unusable_sash_reply_is_not_scored() -> None:
    assert check_sash_claim(_Judge("not json"), "x", "y", False) is None


def test_the_judge_compares_the_real_selection_with_a_worse_one_in_either_order() -> None:
    assert control_answer_ids(_CATALOG, ["P1", "C1"]) == ["P2", "C2"]
    verdicts, first = set(), set()
    for case_id in map(str, range(12)):
        judge = _Judge('{"better": "A", "reason": "x"}')
        result = judge_selection(judge, case_id, "q", _CATALOG, ["P1", "C1"])
        assert result is not None
        verdicts.add(result["preferred"])
        section_a = judge.bodies[0].split("SELECTION A:")[1].split("SELECTION B:")[0]
        first.add("real" if "Torkoal used Heat Wave" in section_a else "control")
        assert (result["preferred"] == "real") == ("Torkoal used Heat Wave" in section_a)
    assert verdicts == first == {"real", "control"}  # always answering "A" cannot look like good judgement
    everything = [fact["id"] for fact in _CATALOG["facts"]]
    assert judge_selection(_Judge("{}"), "1", "q", _CATALOG, everything) is None  # no different control exists
    assert judge_selection(_Judge("not json"), "1", "q", _CATALOG, ["P1"]) is None


def _row(**override: Any) -> dict[str, Any]:
    review = {**_check("turning", '{"fact_ids": ["C1"]}', _answer("P1", "C1")),
              "facts": 5, "fact_checks": 9, "fact_problems": [], "unread_facts": []}
    return {"id": "bo1-sample-mb-01-turning", "group": "sample", "kind": "review", "question_key": "turning", "seconds": 1.0,
            "review": review, "selection_judge": {"preferred": "real", "reason": ""}, **override}


def test_the_summary_shows_wrong_modes_fact_problems_and_missed_needs() -> None:
    bad = _row()
    bad["review"] = {**bad["review"], "fact_problems": ["x"], "unread_facts": ["y"],
                     "needs": {"key_plays_by_p1": {"model": True, "answer": False}}}
    summary = summarize_reviews([_row(), bad, _row(review=None), _row(error="boom", review=None)])
    assert (summary["reviews"], summary["fact_problems"], summary["unread_facts"]) == (2, 1, 1)
    assert summary["answered_in_the_wrong_mode"] == 1 and summary["missed_in_answer"] == {"key_plays": 1}
    assert summary["needs_met_in_answer"] == "3/4" and summary["judge"]["real"] >= 2
    assert summary["unavailable"] == {}
    assert "Answers in the wrong mode: 1" in "\n".join(render_reviews([_row(), _row(review=None)]))
    assert render_reviews([]) == []


def test_replies_are_recorded_without_changing_the_answer() -> None:
    catalog = ReviewCatalog(result="Player B won.", advised=("Player A",), facts=(
        ReviewFact(id="P1", section="key_plays", player="p1", turn=1, text="t", reason="r"),))
    original = ground_truth.review_answer
    expected = original(lambda _: '{"fact_ids": ["P1"]}', catalog)
    with recorded_reviews() as records:
        assert ground_truth.review_answer(lambda _: '{"fact_ids": ["P1"]}', catalog) == expected
    assert records == [{"catalog": catalog.model_dump(mode="json"), "replies": ['{"fact_ids": ["P1"]}']}]
    assert ground_truth.review_answer is original


def test_corpus_groups_and_kinds_never_share_a_rate() -> None:
    cases = [case for name in ("sample", "hard", "series") for case in bench.corpus_cases(name)]
    assert len({case.id for case in cases}) == len(cases)
    assert {bench.group({"id": case.id, "group": case.group, "kind": case.kind}) for case in cases} == {
        "sample-review", "sample-lookup", "sample-text", "hard-review", "hard-lookup", "hard-text", "series-text"}
    asked = {case.question for case in cases if case.group == "sample"}
    assert asked == set(BY_KEY) and len(bench.corpus_cases("sample", 5)) == 5
    assert all(case.asked is not None for case in cases if case.mode == "bo1")


def test_the_checkup_fails_a_review_on_its_facts_selection_and_player() -> None:
    review = _row()["review"]
    assert not any(checkup.review_failures(review, "### Result", "Coach the losing player.", []).values())
    bad = {**review, "fact_problems": ["wrong"], "unread_facts": ["new text"], "advised_right": False,
           "needs": {"changes": {"model": True, "answer": False}}}
    fails = checkup.review_failures(bad, "### HP advantage shift\nRobert won.", "Coach the losing player.", ["Robert"])
    assert len(fails["8_facts"]) == 2 and len(fails["9_selection"]) == 2 and fails["7_turning"] and fails["6_names"]


def test_the_report_keeps_the_review_details() -> None:
    row = _row(mode="bo1", question="", source="s", answer="one\n\ntwo", warnings=[], contradictions=[], damage_claims=[],
               figures_outside_evidence=[], judge=None)
    report = {"provider": "p", "model": "m", "date": "d", "commit": "c", "orchestrator": "o", "grader": "g", "rows": [row]}
    text = bench.render(json.loads(json.dumps(report)))
    assert "## SAMPLE-REVIEW summary" in text and "(empty: general review)" in text and "> one" in text



def test_the_model_selection_is_compared_with_the_product_without_a_model_in_both_orders() -> None:
    """ADR-118: a verdict counts only when it survives swapping the order."""
    from scripts.review_testbench import baseline_answer_ids, judge_against_baseline

    baseline = baseline_answer_ids(_CATALOG)
    assert baseline and judge_against_baseline(_Judge("{}"), "q", _CATALOG, baseline) == {"preferred": "same", "reasons": []}
    other = ["P1", "C1"]  # a smaller selection than the fallback, which shows every fact here
    assert set(other) != set(baseline)
    always_a = judge_against_baseline(_Judge('{"better": "A", "reason": "x"}'), "q", _CATALOG, other)
    assert always_a is not None and always_a["preferred"] == "split"  # position bias is not a preference
    ties = judge_against_baseline(_Judge('{"better": "tie", "reason": "x"}'), "q", _CATALOG, other)
    assert ties is not None and ties["preferred"] == "tie"
    assert judge_against_baseline(_Judge("not json"), "q", _CATALOG, other) is None
    assert judge_against_baseline(_Judge('{"better": "C"}'), "q", _CATALOG, other) is None


def test_a_consistent_preference_for_the_model_counts() -> None:
    from scripts.review_testbench import baseline_answer_ids, judge_against_baseline

    baseline = baseline_answer_ids(_CATALOG)
    other = ["P1", "C1"]  # a smaller selection than the fallback, which shows every fact here
    assert set(other) != set(baseline)
    marker = "Player A's Garchomp used Outrage."  # only the baseline shows it

    class _Prefers:
        def complete(self, *, system: str, messages: Any, temperature: float, json_mode: bool) -> str:
            section_a = messages[0].content.split("SELECTION A:")[1].split("SELECTION B:")[0]
            return json.dumps({"better": "B" if marker in section_a else "A", "reason": "r"})

    result = judge_against_baseline(_Prefers(), "q", _CATALOG, other)
    assert result is not None and result["preferred"] == "real"
