"""Answer every player-review case twice, in a blind order (ADR-139).

    python -m scripts.player_review.answers

One answer is the product's (the model picks the facts, OpenAI through ADK); the other is the deterministic reference
selection (the catalog's most important facts, no model). Both are written by the same code and checked by the fact
audit. Which one is A is drawn per case; the key is kept in the git-ignored folder until the ratings are in.
"""

from __future__ import annotations

import json
import os
import random

from scripts.local_runtime import configure_trust
from scripts.player_review.build import CASES, RAW
from scripts.review_audit import audit_review

ANSWERS = CASES.with_name("answers.json")
KEY = RAW / "key.json"


def main() -> None:
    configure_trust(windows=os.name == "nt")
    from src.adapters.parsers.showdown_parser import ShowdownReplayParser
    from src.domain.models import AnalysisRequest
    from src.services.container import Container
    from src.services.review_answer import render_review

    cases = json.loads(CASES.read_text(encoding="utf-8"))["cases"]
    container = Container()
    pipeline = container.build_pipeline("openai", "adk", "auto")
    assembler = container.ground_truth("openai")
    draw = random.Random(139)  # reproducible blind order
    rows, key = [], {}
    try:
        for case in cases:
            request = AnalysisRequest(session_id=f"player-review:{case['id']}", replay_json=case["game"],
                                      question=case["question"], provider="openai")
            product = pipeline.analyze(request).answer
            state = assembler.prepare(ShowdownReplayParser(), request)
            evidence = assembler.assemble(request=request, game_state=state,
                                          selection=assembler.selection_without_model(request, state), history=[])
            catalog = evidence.review_catalog
            assert catalog is not None, case["id"]
            reference = render_review(catalog, catalog.facts)
            audit = audit_review(str(case["game"]["log"]), catalog.model_dump(mode="json"))
            first = draw.random() < 0.5
            key[case["id"]] = {"A": "product" if first else "reference", "B": "reference" if first else "product"}
            rows.append({"id": case["id"], "question_key": case["question_key"], "question": case["question"],
                         "answers": {"A": product if first else reference, "B": reference if first else product},
                         "identical": product == reference,
                         "fact_audit": {"checks": sum(audit.checked.values()), "problems": audit.problems,
                                        "unread": audit.unread}})
            print(f"{case['id']}: audit {sum(audit.checked.values())} checks, {len(audit.problems)} problems"
                  + (", identical answers" if product == reference else ""), flush=True)
    finally:
        container.shutdown()
    ANSWERS.write_text(json.dumps({"version": 1, "rows": rows}, indent=1), encoding="utf-8")
    KEY.write_text(json.dumps(key, indent=1), encoding="utf-8")
    print(f"answers: {ANSWERS}; key (do not share before the ratings are in): {KEY}")


if __name__ == "__main__":
    main()
