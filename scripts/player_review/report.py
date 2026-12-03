"""Report the players' blind ratings per question type (ADR-139).

    python -m scripts.player_review.report RATINGS_DIR [--out docs/validation/player-review/report.md]

RATINGS_DIR holds one JSON file per rater: a document exported from the page's store (``ratings/<id>``) or the text a
rater copied with "Copy all my ratings". Raters are named R1, R2, ... in file order; no account id reaches the report.
Strategic quality is the players' judgement here: no model's score stands in for it.
"""

from __future__ import annotations

import argparse
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import mean
from typing import Any

from scripts.player_review.answers import ANSWERS, KEY

CRITERIA = ("useful", "feasible", "justified")


def load_ratings(folder: Path) -> list[dict[str, Any]]:
    """Each rater's profile and cases, from exported store documents or copied text."""
    raters = []
    for path in sorted(folder.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        data = data.get("data", data)  # an exported store document wraps its fields
        if isinstance(data.get("cases"), dict):
            raters.append({"profile": data.get("profile", {}), "cases": data["cases"]})
    return raters


def sign_test(wins: int, losses: int) -> float:
    """Two-sided exact binomial p-value for wins against losses, ties left out."""
    n = wins + losses
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, k) for k in range(min(wins, losses) + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def build_report(raters: list[dict[str, Any]], key: dict[str, dict[str, str]], rows: list[dict[str, Any]]) -> str:
    by_id = {row["id"]: row for row in rows}
    lines = ["# Player review of coaching answers", "",
             f"{len(raters)} raters, {len(rows)} cases. Each case shows the product's answer (the model picks the facts) "
             "and the deterministic reference selection (the most important facts, no model), in a blind order.", "",
             "| Rater | Experience | Highest level | Cases rated |", "|---|---|---|---|"]
    for n, rater in enumerate(raters, 1):
        profile = rater["profile"]
        lines.append(f"| R{n} | {profile.get('experience') or '-'} | {profile.get('level') or '-'} | {len(rater['cases'])} |")
    scores: dict[str, dict[str, dict[str, list[int]]]] = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    prefs: dict[str, list[str]] = defaultdict(list)
    errors: list[str] = []
    per_answer: dict[tuple[str, str], list[float]] = defaultdict(list)
    for n, rater in enumerate(raters, 1):
        for case_id, rating in rater["cases"].items():
            if case_id not in by_id or case_id not in key:
                continue
            kind, identical = by_id[case_id]["question_key"], by_id[case_id]["identical"]
            for label in ("A",) if identical else ("A", "B"):
                who = "same" if identical else key[case_id][label]
                for criterion in CRITERIA:
                    scores[kind][who][criterion].append(int(rating[label][criterion]))
                per_answer[(case_id, label)].append(mean(int(rating[label][c]) for c in CRITERIA))
                errors += [f"- {case_id}, {'both answers (identical)' if identical else who}, R{n}: {text}"
                           for text in rating[label].get("errors", [])]
            if not identical:
                choice = rating.get("preference", "")
                prefs[kind].append(key[case_id].get(choice, "same") if choice in ("A", "B") else "same")
    for kind in sorted({row["question_key"] for row in rows}):
        lines += ["", f"## {kind.replace('_', ' ')}", "", "| Answer | Ratings | " + " | ".join(c.title() for c in CRITERIA) + " |",
                  "|---|---|---|---|---|"]
        for who in ("product", "reference", "same"):
            found = scores[kind].get(who)
            if found:
                lines.append(f"| {who} | {len(found['useful'])} | "
                             + " | ".join(f"{mean(found[c]):.2f}" for c in CRITERIA) + " |")
        wins, losses = prefs[kind].count("product"), prefs[kind].count("reference")
        lines += ["", f"Preference: product {wins}, reference {losses}, no real difference {prefs[kind].count('same')} "
                      f"(two-sided sign test p = {sign_test(wins, losses):.3f})."]
        rated = [(mean(values), case_id, label) for (case_id, label), values in per_answer.items()
                 if by_id[case_id]["question_key"] == kind]
        if rated:
            for verdict, (score, case_id, label) in (("Best rated", max(rated)), ("Worst rated", min(rated))):
                who = "identical" if by_id[case_id]["identical"] else key[case_id][label]
                lines.append(f"{verdict}: {case_id} ({who}), mean {score:.2f}. Its first lines: "
                             + " ".join(by_id[case_id]["answers"][label].splitlines()[:3])[:300])
    lines += ["", "## Every serious error", ""] + (errors or ["None was reported."])
    lines += ["", "*These are the judgements of the raters listed above on 16 new games. A model's rating is not used as a "
                  "measure of strategic quality. With this few raters and cases, a difference is a hint, not a proof.*"]
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ratings", type=Path)
    parser.add_argument("--out", type=Path, default=ANSWERS.with_name("report.md"))
    args = parser.parse_args()
    rows = json.loads(ANSWERS.read_text(encoding="utf-8"))["rows"]
    report = build_report(load_ratings(args.ratings), json.loads(KEY.read_text(encoding="utf-8")), rows)
    args.out.write_text(report, encoding="utf-8")
    print(f"report: {args.out}")


if __name__ == "__main__":
    main()
