"""Score the product's answer checks on the labelled claims (development data only, ADR-094).

    python -m scripts.reference_set.score_claims

A claim is flagged when the product would remove its sentence after the correction (ADR-095). Flagged errors are caught;
flagged correct claims are false positives. No model is called; the engine evidence needs Node. Never run this on the
frozen cases.
"""

from __future__ import annotations

import json
import os
from collections import Counter
from typing import Any

from scripts.reference_set.build import ROOT
from scripts.reference_set.claims import answer_text, claim_game, load_claims
from src.services.answer_checks import without_flagged


def removed_by(answer: str, quote: str, issues: list[str]) -> list[str]:
    """The issues that make the product remove the claim's sentence (empty when the claim stays)."""
    kept, removed, _ = without_flagged(answer, issues)
    if quote in kept:
        return []
    return [issue for issue in removed if quote not in without_flagged(answer, [issue])[0]]


def main() -> None:
    from scripts.run_local import local_environment

    os.environ.update(local_environment(ROOT, os.environ))
    from scripts import coaching_testbench as bench
    from scripts.faithfulness_benchmark.bench_container import build_container
    from src.adapters.parsers.showdown_parser import ShowdownReplayParser
    from src.domain.models import AnalysisRequest, SelectionPlan
    from src.services.advice_claims import advice_issues
    from src.services.answer_checks import narration_issues
    from src.services.ground_truth import parse_replay

    container = build_container(str(bench.CHAOS_CACHE))
    evidence: dict[str, Any] = {}
    rows = []
    try:
        for claim in load_claims():
            game = claim_game(claim)
            if game is None:
                rows.append({**claim, "flags": [], "checked": False})
                continue
            key = f"{claim['case']}:{claim.get('game', 0)}"
            if key not in evidence:
                request = AnalysisRequest(session_id=key, replay_json=game, question="", provider="openai")
                state = parse_replay(ShowdownReplayParser(), request)
                checks = container.ground_truth("openai").assemble(
                    request=request, game_state=state, selection=SelectionPlan(), history=[]).turn_checks
                evidence[key] = (state, checks)
            state, checks = evidence[key]
            answer = answer_text(claim)
            issues = narration_issues(answer, state) + advice_issues(answer, state, checks)
            rows.append({**claim, "flags": removed_by(answer, claim["quote"], issues), "checked": True})
    finally:
        container.shutdown()
    for row in rows:
        mark = ("CAUGHT" if row["flags"] else "missed") if row["verdict"] == "error" else ("FALSE+" if row["flags"] else "ok")
        print(f"{mark:7} {row['id']:16} {row.get('category', ''):12} {row.get('subtype', ''):15} {row['quote'][:70]}")
        for issue in row["flags"]:
            print(f"          -> {issue[:150]}")
    errors = [row for row in rows if row["verdict"] == "error"]
    print(json.dumps({
        "errors_caught": f"{sum(bool(r['flags']) for r in errors)}/{len(errors)}",
        "by_category": {cat: f"{sum(bool(r['flags']) for r in errors if r['category'] == cat)}/{n}"
                        for cat, n in Counter(r["category"] for r in errors).items()},
        "correct_flagged": f"{sum(bool(r['flags']) for r in rows if r['verdict'] == 'correct')}/"
                           f"{sum(r['verdict'] == 'correct' for r in rows)}",
        "not_checked": [r["id"] for r in rows if not r["checked"]]}, indent=1))


if __name__ == "__main__":
    main()
