"""Ask about every reviewed pair in every wording, and check the answers against each other and against Smogon (ADR-159).

    python -m scripts.smogon_pair_testbench --chaos data/chaos-cache

For each pair in ``tests/fixtures/smogon_alignment/reviews.json`` it takes stored games with the two on opposite sides and asks each question
the app answers with a one-on-one, in many wordings. No model call. It exits with 1 when a question is not answered by code, two wordings
of one question differ, two answers name opposite winners, a contradiction with Smogon has no review, or a fixed error is back.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from scripts.smogon_alignment import Claim, Review, both_teams, claims_in, disputed, judge, megas_in, open_contradictions, opposites, returned_errors, two_formes
from scripts.smogon_teams import teams_in
from scripts.smogon_testbench import _ROOT, _STORED, _analyses, offline_container
from scripts.testbench_corpus import load_cases

# {a} and {b} are the pair, {me} the owner of a. Within a kind, every wording must get the same answer.
WORDINGS: dict[str, tuple[str, ...]] = {
    "one on one": (
        "Does {a} beat {b}?", "does {a} beat {b} one on one", "Can {a} beat {b} in a 1v1?", "Would {a} win against {b}?", "{a} vs {b}", "{a} versus {b}?", "{a} against {b}",
        "Does {a} win vs {b}?", "Who wins, {a} or {b}?", "which one wins {a} or {b}", "Does {a} outspeed {b}?", "Is {a} faster than {b}?", "is {a} slower than {b}?",
        "Who is faster, {a} or {b}?", "How much damage does {a} do to {b}?", "how much does {a} deal to {b}", "Can {a} OHKO {b}?", "Can {a} one-shot {b}?", "does {a} KO {b}",
        "Can {a} survive {b}?", "Can {a} take a hit from {b}?", "How does {a} fare against {b}?", "Does {a} threaten {b}?", "Is {a} a good check to {b}?", "Is {a} good against {b}?"),
    "counters": (
        "What beats {b}?", "What counters {b}?", "who checks {b}", "Which Pokemon beats {b}?", "What is the best counter to {b}?", "best answer to {b}", "How do I beat {b}?",
        "How can I counter {b}?", "how should I deal with {b}?", "How do I handle {b}?", "What is good against {b}?", "What stops {b}?", "Which Pokemon can deal with {b}?"),
    "four": ("Which four should {me} have brought?", "What four should {me} have brought?", "Did {me} bring the right four?", "Which Pokemon should {me} have brought?", "Which 4 should {me} bring against this team?"),
    "next time": ("What could {me} change next time?", "What should {me} do differently next time?", "What can {me} improve next time?", "What should {me} do better next time?"),
    "replace": ("Which Pokemon should {me} replace?", "Which Pokemon should {me} swap out?", "Who should {me} replace on this team?"),
    "replace this one": ("What should {me} replace {a} with?", "What can {me} replace {a} with?", "Which Pokemon should {me} replace {a} with?", "Which Pokemon should replace {me}'s {a}?",
                         "What could replace {a} on {me}'s team?", "Should {me} replace {a}?"),
}
_FREE = "FREE TEXT"
_WORKERS, _GAMES = 8, 3


@dataclass(frozen=True)
class Asked:
    game: int
    pair: tuple[str, str]
    """The first one asked about, then the other."""
    kind: str
    question: str
    answer: str


def games_with(pair: tuple[str, str], games: Sequence[dict[str, Any]]) -> list[tuple[int, str]]:
    """The games in which the two are on opposite sides, and who has the first."""
    found = []
    for number, game in enumerate(games):
        teams = teams_in(game["log"])
        owner = next((player for player, team in teams.items() if pair[0] in team and any(pair[1] in other for name, other in teams.items() if name != player)), None)
        if owner is not None and sum(pair[0] in team for team in teams.values()) == 1 == sum(pair[1] in team for team in teams.values()):
            found.append((number, owner))
    return found


def differing(asked: Sequence[Asked]) -> list[tuple[Asked, Asked]]:
    """For each game, pair and kind, one question per answer that is not the one most wordings got, next to one that got it."""
    groups: dict[tuple[int, tuple[str, str], str], list[Asked]] = defaultdict(list)
    for row in asked:
        groups[row.game, row.pair, row.kind].append(row)
    found = []
    for rows in groups.values():
        common, _ = Counter(row.answer for row in rows).most_common(1)[0]
        usual = next(row for row in rows if row.answer == common)
        found += [(usual, row) for answer, row in {row.answer: row for row in rows}.items() if answer != common]
    return found


def _ask(jobs: Sequence[tuple[int, str]], chaos: Path) -> dict[tuple[int, str], str]:
    """The answer to each question about each game."""
    from src.domain.models import AnalysisRequest, ExplanationMode

    games = [game for case in load_cases("sample") for game in case["games"]]
    container, found = offline_container(chaos), {}
    try:
        for number, question in jobs:
            result = container.build_pipeline("gemini", "native").analyze(AnalysisRequest(
                session_id=f"{number}{question}", replay_raw_text=json.dumps(games[number]), question=question))
            found[number, question] = _FREE if result.mode is ExplanationMode.BO1_FREE_TEXT else result.answer
    finally:
        container.shutdown()
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--chaos", type=Path, default=_ROOT / "data" / "chaos-cache")
    parser.add_argument("--games", type=int, default=_GAMES, help="how many games to use for each pair")
    parser.add_argument("--show", type=int, default=10)
    parser.add_argument("--save", type=Path, help="write every question and answer to this JSON file")
    args = parser.parse_args()
    analyses = _analyses(False)
    reviews = [Review(**row) for row in json.loads((_STORED / "reviews.json").read_text(encoding="utf-8"))]
    games = [game for case in load_cases("sample") for game in case["games"]]
    pairs = list(dict.fromkeys(pair for review in reviews for pair in ((review.winner, review.loser), (review.loser, review.winner))))
    wanted = [(number, pair, kind, wording.format(a=pair[0], b=pair[1], me=owner)) for pair in pairs for number, owner in games_with(pair, games)[:args.games]
              for kind, wordings in WORDINGS.items() for wording in wordings]
    jobs = list(dict.fromkeys((number, question) for number, _, _, question in wanted))
    absent = sorted({pair for pair in pairs if not games_with(pair, games)})
    with ProcessPoolExecutor(_WORKERS) as pool:
        answers = {job: answer for part in pool.map(_ask, [jobs[start::_WORKERS] for start in range(_WORKERS)], [args.chaos] * _WORKERS) for job, answer in part.items()}
    asked = [Asked(number, pair, kind, question, answers[number, question]) for number, pair, kind, question in wanted]
    if args.save:
        args.save.write_text(json.dumps([row.__dict__ for row in asked], ensure_ascii=False), encoding="utf-8")
    print(f"{len(reviews)} reviews, {len(pairs)} ordered pairs, {len({(number, pair) for number, pair, _, _ in wanted})} games of a pair, {len(jobs)} different questions. Pairs in no stored game: {absent or 'none'}")

    problems = Counter[str]()
    free = [row for row in asked if row.answer == _FREE]
    for (kind, words), count in Counter((row.kind, re.sub("|".join(map(re.escape, (*row.pair, "Player A", "Player B"))), "_", row.question)) for row in free).most_common(args.show):
        print(f"NOT ANSWERED BY CODE, {count} times ({kind}): {words}")
    problems["not answered by code"] = len(free)
    differ = differing([row for row in asked if row.answer != _FREE])
    for usual, other in differ[:args.show]:
        print(f"DIFFERENT ANSWERS (game {other.game}): {usual.question!r} and {other.question!r}")
    problems["wordings that differ"] = len(differ)

    by_game: dict[int, list[tuple[str, Claim]]] = defaultdict(list)
    doubts: dict[tuple[int, str], frozenset[Claim]] = {}
    for row in asked:
        by_game[row.game] += [(row.question, claim) for claim in claims_in(row.answer)]
        doubts[row.game, row.question] = disputed(row.answer)
    megas = {number: megas_in(games[number]["log"]) for number in by_game}
    unclear = {number: two_formes(games[number]["log"]) for number in by_game}
    for number, told in by_game.items():
        for pair, (one, two) in opposites([(question, claim) for question, claim in told if claim not in doubts[number, question]], both_teams(games[number]["log"])).items():
            problems["opposite winners"] += 1
            if problems["opposite winners"] <= args.show:
                print(f"OPPOSITE WINNERS (game {number}) {pair}: {sorted(one)[:2]} and {sorted(two)[:2]}")
    findings = [judge(claim, analyses, megas[number]) for number, told in by_game.items()
                for claim in {claim for _, claim in told} if not unclear[number] & {claim.first, claim.second}]
    print(f"{len(findings)} one-on-ones: " + ", ".join(f"{count} {verdict.value}" for verdict, count in Counter(found.verdict for found in findings).items()))
    still_open, back = open_contradictions(findings, reviews), returned_errors(findings, reviews)
    for finding in still_open[:args.show]:
        print(f"NOT REVIEWED: {finding.claim}\n" + "\n".join(f"  Smogon: {threat.sentence}" for threat in finding.evidence)
              + f"\n  {json.dumps(Review.of(finding, 'effect', '').__dict__)}")
    problems["contradictions not reviewed"], problems["fixed errors that are back"] = len(still_open), len(back)
    print("\n".join(f"{name}: {count}" for name, count in problems.items()))
    return 1 if any(problems.values()) else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    sys.exit(main())
