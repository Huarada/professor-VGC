"""Report the players' blind ratings per question type (ADR-139, ADR-171).

    python -m scripts.player_review.report RATINGS_DIR [--out docs/validation/player-review/report.md]

RATINGS_DIR holds one file per rater: a document exported from the page's store (``.json``) or the feedback text a rater
sent (``.txt``). Raters are named R1, R2, ... in file order; no account id reaches the report. Strategic quality is the
players' judgement here: no model's score stands in for it.
"""

from __future__ import annotations

import argparse
import json
import math
import re
from pathlib import Path
from statistics import mean
from typing import Any

from scripts.player_review.answers import ANSWERS, KEY

_RATING = re.compile(r"(pr-\S+): useful ([1-5])/5, prefers (A|B|neither)")


def load_ratings(folder: Path) -> list[dict[str, Any]]:
    """Each rater's experience, cases and comment, read from the feedback text the page writes."""
    raters = []
    for path in sorted([*folder.glob("*.json"), *folder.glob("*.txt")]):
        text = path.read_text(encoding="utf-8")
        if path.suffix == ".json":
            data = json.loads(text)
            text = data.get("data", data)["text"]  # an exported store document wraps its fields
        rater: dict[str, Any] = {"experience": "-", "cases": {}, "comment": ""}
        case: dict[str, Any] = {}
        for line in map(str.strip, text.splitlines()):
            if found := _RATING.fullmatch(line):
                case = rater["cases"][found[1]] = {"useful": int(found[2]), "prefers": found[3], "problem": ""}
            elif line.startswith("Problem: "):
                case["problem"] = line.removeprefix("Problem: ")
            elif line.startswith("Experience: "):
                rater["experience"] = line.removeprefix("Experience: ")
            elif line.startswith("Comment: "):
                rater["comment"] = line.removeprefix("Comment: ")
        raters.append(rater)
    return raters


def sign_test(wins: int, losses: int) -> float:
    """Two-sided exact binomial p-value for wins against losses, ties left out."""
    n = wins + losses
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, k) for k in range(min(wins, losses) + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def build_report(raters: list[dict[str, Any]], key: dict[str, dict[str, str]], rows: list[dict[str, Any]]) -> str:
    kinds = {row["id"]: row["question_key"] for row in rows}
    rated = [(case_id, n, case) for n, rater in enumerate(raters, 1) for case_id, case in rater["cases"].items() if case_id in kinds]
    lines = ["# Player review of coaching answers", "",
             f"{len(raters)} raters, {len(rows)} cases. Each case shows what both answers say, then what only the product's "
             "answer (the model picks the facts) and only the reference (the most important facts, no model) say, blind.", "",
             "| Rater | Experience | Cases rated |", "|---|---|---|"]
    lines += [f"| R{n} | {rater['experience']} | {sum(m == n for _, m, _ in rated)} |" for n, rater in enumerate(raters, 1)]
    lines += ["", "| Question | Ratings | Useful (1-5) | Prefers product | Prefers reference | Neither | Sign test p |",
              "|---|---|---|---|---|---|---|"]
    for kind in sorted(set(kinds.values())):
        found = [(case_id, case) for case_id, _, case in rated if kinds[case_id] == kind]
        if found:
            chosen = [key[case_id].get(case["prefers"], "neither") for case_id, case in found]
            wins, losses = chosen.count("product"), chosen.count("reference")
            lines.append(f"| {kind} | {len(found)} | {mean(case['useful'] for _, case in found):.2f} | {wins} | {losses} | "
                         f"{chosen.count('neither')} | {sign_test(wins, losses):.3f} |")
    lines += ["", "## Every problem reported", ""]
    lines += [f"- {case_id}, R{n}: {case['problem']}" for case_id, n, case in rated if case["problem"]] or ["None."]
    lines += ["", "## Comments", ""]
    lines += [f"- R{n}: {rater['comment']}" for n, rater in enumerate(raters, 1) if rater["comment"]] or ["None."]
    lines += ["", "*These are the judgements of the raters listed above. With this few raters and cases, a difference is a hint, "
                  "not a proof.*"]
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
