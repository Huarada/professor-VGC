"""Answer every player-review case twice, in a blind order (ADR-139).

    python -m scripts.player_review.answers

One answer is the product's (the model picks the facts, OpenAI through ADK); the other is the deterministic reference
selection (the catalog's most important facts, no model). Both are written by the same code for the player who lost,
start with the change the page shows first (ADR-168), and are checked by the audits. Which one is A is
drawn per case; the key is kept in the git-ignored folder until the ratings are in.
"""

from __future__ import annotations

import json
import os
import random
from typing import Any

from scripts.battle_log import read_battle
from scripts.local_runtime import configure_trust
from scripts.player_review.build import CASES, RAW
from scripts.review_audit import audit_review
from scripts.verdict_audit import audit_verdict

ANSWERS = CASES.with_name("answers.json")
KEY = RAW / "key.json"


def first_change(catalog: Any, answer: str) -> str:
    """The "Review this first" card the web page shows above this answer, as text; empty when it shows none."""
    from src.services.review_answer import top_change

    change = top_change(catalog, answer)
    if change is None:
        return ""
    title = f"Decision to review, turn {change.turn}" if change.turn else "Plan for the next game"
    return f"**{title}:** {change.text} **Why:** {change.reason}" + (f" **What it changes:** {change.effect}" if change.effect else "")


def main() -> None:
    configure_trust(windows=os.name == "nt")
    from src.adapters.parsers.showdown_parser import ShowdownReplayParser
    from src.domain.models import AnalysisRequest
    from src.services.container import Container

    cases = json.loads(CASES.read_text(encoding="utf-8"))["cases"]
    container = Container()
    pipeline = container.build_pipeline("openai", "adk", "auto")
    assembler = container.ground_truth("openai")
    draw = random.SystemRandom()  # a seed in this file would let a rater work out the key
    rows, key = [], {}
    try:
        for case in cases:
            request = AnalysisRequest(session_id=f"player-review:{case['id']}", replay_json=case["game"],
                                      question=case["question"], player=case["player"], provider="openai")
            product = pipeline.analyze(request).answer
            state = assembler.prepare(ShowdownReplayParser(), request)
            evidence = assembler.assemble(request=request, game_state=state,
                                          selection=assembler.selection_without_model(request, state), history=[])
            catalog = evidence.review_catalog
            assert catalog is not None, case["id"]
            every = json.dumps({"fact_ids": [fact.id for fact in catalog.facts]})
            reference, _ = assembler.explain_within_regulation(lambda _correction, reply=every: reply, evidence, state)
            log = str(case["game"]["log"])
            audits = [audit_review(log, catalog.model_dump(mode="json"))]
            if evidence.short_answer:
                audits.append(audit_verdict(read_battle(log), evidence.short_answer))
            checks = sum(sum(audit.checked.values()) for audit in audits)
            problems, unread = [[line for audit in audits for line in getattr(audit, name)] for name in ("problems", "unread")]
            first = draw.random() < 0.5
            key[case["id"]] = {"A": "product" if first else "reference", "B": "reference" if first else "product"}
            shown = {"A": product if first else reference, "B": reference if first else product}
            rows.append({"id": case["id"], "question_key": case["question_key"], "question": case["question"],
                         "player": case["player"], "answers": shown,
                         "first": {label: first_change(catalog, text) for label, text in shown.items()},
                         "identical": product == reference,
                         "fact_audit": {"checks": checks, "problems": problems, "unread": unread}})
            print(f"{case['id']}: audit {checks} checks, {len(problems)} problems, {len(unread)} unread"
                  + (", identical answers" if product == reference else ""), flush=True)
    finally:
        container.shutdown()
    ANSWERS.write_text(json.dumps({"version": 2, "model": container.settings.openai_model, "rows": rows}, indent=1), encoding="utf-8")
    KEY.parent.mkdir(parents=True, exist_ok=True)
    KEY.write_text(json.dumps(key, indent=1), encoding="utf-8")
    print(f"answers: {ANSWERS}; key (do not share before the ratings are in): {KEY}")


if __name__ == "__main__":
    main()
