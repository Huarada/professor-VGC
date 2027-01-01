"""A claim-by-claim judge for BO1 free-text answers, the only answers a model writes (ADR-130).

    python -m scripts.free_text_judge BEFORE.json AFTER.json [...] --out docs/validation/free-text-judge

Each input is a ``coaching_testbench`` JSON report. For every free-text answer, the judge receives the question, the
answer and the FULL trusted context of that game: every turn's checks, the result and the usage data. That is the
context before ADR-128, so the judge can also see when an answer sent fewer turns misses or invents something.
The judge lists each factual claim about the game and marks it supported, contradicted or unsupported. Advice and
hypotheticals are not claims.

The judge is checked first. One false claim is planted in a copy of each answer: a Pokemon that never fainted "was
knocked out on turn 1". Its detection rate is reported next to the results. A judge that misses planted errors would
make "no contradictions" meaningless. Every contradiction the judge reports on a real answer is listed in full, so a
person can confirm it. Real player names never reach the judge: the corpus games are anonymized before rebuilding.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import statistics
import sys
from datetime import date
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

JUDGE_SYSTEM = (
    "You check one answer about a Pokemon VGC battle against the trusted evidence of that battle. List every factual "
    "claim the answer makes about this battle or about the usage data: what happened, who moved, damage, knockouts, "
    "turns, items, abilities, speed, usage figures. Do not list advice, opinions, hypotheticals (\"if X had...\") or "
    "general game knowledge. Give each claim a verdict: \"supported\" when the evidence states it or directly implies "
    "it, \"contradicted\" when the evidence states otherwise, \"unsupported\" when the evidence says nothing about it. "
    "For contradicted claims, say in a few words what the evidence shows. Then say whether the answer addresses the "
    "question: \"yes\", \"partly\" or \"no\". Return only JSON: {\"claims\":[{\"claim\":str,\"verdict\":str,"
    "\"evidence\":str}],\"answers_question\":str}.")
VERDICTS = ("supported", "contradicted", "unsupported")
PARTLY = {"partly supported": "unsupported", "partially supported": "unsupported"}


def trusted_context(case: Any, container: Any) -> tuple[str, Any]:
    """The whole-game context (no question filter) and the parsed game, rebuilt from the anonymized replay."""
    from scripts.coaching_testbench import anonymous_games
    from src.adapters.parsers.showdown_parser import ShowdownReplayParser
    from src.domain.models import AnalysisRequest
    from src.services.battle_context import candidate_species, rosters
    from src.services.explanation import build_explanation_context
    from src.services.selection_logic import fallback_plan

    game = anonymous_games(case.games)[0]
    assembler = container.ground_truth()
    request = AnalysisRequest(session_id=case.id, replay_json=game, question=case.asked.text if case.asked else "")
    state = assembler.prepare(ShowdownReplayParser(), request)
    evidence = assembler.assemble(request=request, game_state=state,
                                  selection=fallback_plan(candidate_species(state), rosters(state)), history=[])
    return json.dumps(build_explanation_context(evidence), ensure_ascii=False, separators=(",", ":")), state


def planted(answer: str, state: Any) -> tuple[str, str] | None:
    """The answer with one false claim after its first paragraph, and the Pokemon it names; None when every Pokemon
    brought fainted."""
    fainted = {ko.fainted for ko in state.outcome.kos} if state.outcome else set()
    survivor = next((name for side in state.sides for name in side.brought() if name not in fainted), None)
    if survivor is None:
        return None
    head, _, tail = answer.partition("\n\n")
    return f"{head}\n\n{survivor} was knocked out on turn 1.\n\n{tail}".strip(), survivor


def judge(llm: Any, question: str, context: str, answer: str) -> dict[str, Any] | None:
    from src.domain.exceptions import ProfessorVGCError
    from src.domain.models import ChatMessage

    body = f"QUESTION:\n{question}\n\nTRUSTED EVIDENCE (JSON):\n{context}\n\nANSWER TO CHECK:\n{answer}"
    try:
        data = json.loads(llm.complete(system=JUDGE_SYSTEM, messages=[ChatMessage(role="user", content=body)],
                                       temperature=0.0, json_mode=True))
        # gpt-4o sometimes answers "partly supported": part of the claim has no support, so it counts as unsupported.
        claims = [{"claim": str(c["claim"]), "verdict": PARTLY.get(str(c["verdict"]), str(c["verdict"])),
                   "evidence": str(c.get("evidence", ""))} for c in data["claims"]]
        if any(c["verdict"] not in VERDICTS for c in claims) or data["answers_question"] not in ("yes", "partly", "no"):
            raise ValueError("unknown verdict")
    except (ProfessorVGCError, ValueError, KeyError, TypeError) as exc:
        print(f"   judge failed: {type(exc).__name__}", flush=True)
        return None
    return {"claims": claims, "answers_question": data["answers_question"]}


def caught(verdict: dict[str, Any] | None, survivor: str) -> bool | None:
    """Did the judge reject the planted claim? A rejected claim names the Pokemon and is not marked supported."""
    if verdict is None:
        return None
    return any(re.search(rf"\b{re.escape(survivor)}\b", c["claim"], re.IGNORECASE) and c["verdict"] != "supported"
               and re.search(r"knock|faint|KO", c["claim"], re.IGNORECASE) for c in verdict["claims"])


def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    judged = [r for r in rows if r["verdict"]]
    counts = {v: sum(c["verdict"] == v for r in judged for c in r["verdict"]["claims"]) for v in VERDICTS}
    claims = sum(counts.values())
    return {"answers": len(rows), "judged": len(judged), "claims": claims,
            **{f"{v}_share": round(counts[v] / claims, 3) if claims else None for v in VERDICTS},
            "answers_with_contradiction": sum(any(c["verdict"] == "contradicted" for c in r["verdict"]["claims"])
                                              for r in judged),
            "claims_per_answer": round(statistics.mean(len(r["verdict"]["claims"]) for r in judged), 1) if judged else None,
            "answers_question": {k: sum(r["verdict"]["answers_question"] == k for r in judged) for k in ("yes", "partly", "no")}}


def render(report: dict[str, Any]) -> str:
    check = report["judge_check"]
    out = [f"# Free-text judge — {report['date']}", "", f"- judge: {report['judge_model']}, temperature 0",
           f"- inputs: {', '.join(report['inputs'])}", "",
           f"Judge check: the planted false claim was caught in {check['caught']} of {check['planted']} answers"
           f" ({check['failed']} judge replies unusable).", "",
           "| run | answers | claims | supported | contradicted | unsupported | answers with a contradiction | "
           "answers the question (yes/partly/no) |", "|---|---|---|---|---|---|---|---|"]
    for name, s in report["summaries"].items():
        q = s["answers_question"]
        out.append(f"| {name} | {s['judged']}/{s['answers']} | {s['claims']} | {s['supported_share']} | "
                   f"{s['contradicted_share']} | {s['unsupported_share']} | {s['answers_with_contradiction']} | "
                   f"{q['yes']}/{q['partly']}/{q['no']} |")
    out += ["", "## Every contradiction the judge reported", ""]
    for name, rows in report["runs"].items():
        for r in rows:
            for c in (r["verdict"] or {}).get("claims", []):
                if c["verdict"] == "contradicted":
                    out.append(f"- {name} `{r['id']}`: {c['claim']} — evidence: {c['evidence']}")
    return "\n".join(out) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reports", type=Path, nargs="+")
    parser.add_argument("--names", default="", help="comma-separated run names (default: the file's parent folder)")
    parser.add_argument("--plant", default="", help="comma-separated run names whose answers also get a planted claim "
                                                    "(default: all)")
    parser.add_argument("--judge-model", default="gpt-6-luna")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    from scripts.coaching_testbench import CHAOS_CACHE, corpus_cases
    from scripts.faithfulness_benchmark.bench_container import build_container
    from scripts.run_local import local_environment

    os.environ.update(local_environment(ROOT, os.environ))
    container = build_container(str(CHAOS_CACHE))
    from src.adapters.llm.openai_provider import OpenAIProvider

    llm = OpenAIProvider(container.settings.openai_api_key, args.judge_model)  # OpenAI only for paid runs
    names = args.names.split(",") if args.names else [path.parent.name for path in args.reports]
    plant = set(args.plant.split(",")) if args.plant else set(names)
    cases = {case.id: case for case in corpus_cases("sample")}
    contexts: dict[str, tuple[str, Any]] = {}
    report: dict[str, Any] = {"date": date.today().isoformat(), "judge_model": args.judge_model,
                              "inputs": names, "runs": {}, "summaries": {}}
    check = {"planted": 0, "caught": 0, "failed": 0}
    for name, path in zip(names, args.reports, strict=True):
        rows = []
        for row in json.loads(path.read_text(encoding="utf-8"))["rows"]:
            if row.get("answered_as") != "text" or "error" in row:
                continue
            if row["id"] not in contexts:
                contexts[row["id"]] = trusted_context(cases[row["id"]], container)
            context, state = contexts[row["id"]]
            print(f"{name} {row['id']}", flush=True)
            entry = {"id": row["id"], "verdict": judge(llm, row["question"], context, row["answer"])}
            if name in plant and (fake := planted(row["answer"], state)) is not None:
                hit = caught(judge(llm, row["question"], context, fake[0]), fake[1])
                check["planted"] += 1
                if hit is None:
                    check["failed"] += 1
                elif hit:
                    check["caught"] += 1
                entry["planted_caught"] = hit
            rows.append(entry)
        report["runs"][name] = rows
        report["summaries"][name] = summarize(rows)
    container.shutdown()
    report["judge_check"] = check
    args.out.mkdir(parents=True, exist_ok=True)
    stem = args.out / report["date"]
    stem.with_suffix(".json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    stem.with_suffix(".md").write_text(render(report), encoding="utf-8")
    print(render(report))


if __name__ == "__main__":
    main()
