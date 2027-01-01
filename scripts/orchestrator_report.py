"""Compare ADK, LangChain and native on the same testbench cases: quality, calls, tokens, time and cost (P2, ADR-128).

    python -m scripts.orchestrator_report RUN_ADK.json RUN_LANGCHAIN.json RUN_NATIVE.json [--out FILE.md]

Each input is a ``coaching_testbench`` JSON report of the same cases with one orchestrator. Quality comes from the
independent audits the testbench already runs; usage comes from each row's ``llm_usage`` (ADR-127). Prices change, so
they live here, dated, and never in the product.
"""

from __future__ import annotations

import argparse
import json
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Any

# US dollars per million tokens (input, output), OpenAI list prices checked on 2026-12-31.
PRICES = {"gpt-6-luna": (0.10, 0.50), "gpt-6.2-sol": (2.00, 10.00), "gpt-4o-mini": (0.15, 0.60), "gpt-4o": (2.50, 10.00)}


def _model_price(model: str) -> tuple[float, float] | None:
    name = model.rsplit("/", 1)[-1]
    return next((price for key, price in sorted(PRICES.items(), key=lambda item: -len(item[0])) if name.startswith(key)),
                None)


def cost(calls: list[dict[str, Any]]) -> float | None:
    """Dollars for these calls; None when a model has no known price or a call has no token count."""
    total = 0.0
    for call in calls:
        price = _model_price(call["model"])
        if price is None or call["input_tokens"] is None or call["output_tokens"] is None:
            return None
        total += (call["input_tokens"] * price[0] + call["output_tokens"] * price[1]) / 1_000_000
    return total


def summarize(report: dict[str, Any]) -> dict[str, Any]:
    rows = [row for row in report["rows"]]
    done = [row for row in rows if "error" not in row]
    calls = [call for row in done for call in row.get("llm_usage", [])]
    stages: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for call in calls:
        stages[call["stage"]].append(call)
    reviews = [row["review"] for row in done if row.get("review")]
    needs = [entry["answer"] for review in reviews for entry in review["needs"].values()]
    per_answer = [len(row.get("llm_usage", [])) for row in done]
    tokens = [sum((call["input_tokens"] or 0) + (call["output_tokens"] or 0) for call in row.get("llm_usage", []))
              for row in done]
    money = cost(calls)
    return {
        "orchestrator": report.get("orchestrator"), "model": report.get("model"), "cases": len(rows),
        "errors": len(rows) - len(done),
        "fact_problems": sum(len(review["fact_problems"]) for review in reviews)
        + sum(len(row["series_audit"]["problems"]) for row in done if row.get("series_audit"))
        + sum(len(row["lookup"]["problems"]) for row in done if row.get("lookup")),
        "needs_met": f"{sum(needs)}/{len(needs)}",
        # Free text is checked by the narration and advice checks; their remaining issues are its quality signal.
        "text_answers": sum(1 for row in done if row.get("answered_as") == "text"),
        "text_contradictions": sum(len(row.get("contradictions", [])) for row in done if row.get("answered_as") == "text"),
        "first_reply_valid": f"{sum(review['first_reply_valid'] for review in reviews if review['calls'])}/"
                             f"{sum(1 for review in reviews if review['calls'])}",
        "seconds_median": round(statistics.median(row["seconds"] for row in done), 1) if done else None,
        "seconds_p90": round(sorted(row["seconds"] for row in done)[int(0.9 * (len(done) - 1))], 1) if done else None,
        "calls_per_answer": round(statistics.mean(per_answer), 2) if per_answer else None,
        "tokens_per_answer": round(statistics.mean(tokens)) if tokens else None,
        "calls_without_tokens": sum(call["input_tokens"] is None for call in calls),
        "failed_calls": sum(not call["ok"] for call in calls),
        "retried_calls": sum(call["attempts"] > 1 for call in calls),
        "cost_usd": round(money, 4) if money is not None else None,
        "stages": {stage: {"calls": len(items),
                           "input_tokens": sum(call["input_tokens"] or 0 for call in items),
                           "output_tokens": sum(call["output_tokens"] or 0 for call in items),
                           "seconds": round(sum(call["seconds"] or 0 for call in items), 1)}
                   for stage, items in sorted(stages.items())},
    }


def chosen_overlap(reports: list[dict[str, Any]]) -> dict[str, float | None]:
    """Mean Jaccard of the facts each pair of orchestrators showed for the same case."""
    shown = [{row["id"]: set(row["review"]["shown"]) for row in report["rows"] if row.get("review")} for report in reports]
    names = [str(report.get("orchestrator")) for report in reports]
    result: dict[str, float | None] = {}
    for i in range(len(reports)):
        for j in range(i + 1, len(reports)):
            common = set(shown[i]) & set(shown[j])
            scores = [len(shown[i][key] & shown[j][key]) / len(shown[i][key] | shown[j][key])
                      for key in common if shown[i][key] | shown[j][key]]
            result[f"{names[i]} vs {names[j]}"] = round(statistics.mean(scores), 2) if scores else None  # nothing to compare
    return result


def render(summaries: list[dict[str, Any]], overlap: dict[str, float | None]) -> str:
    keys = ["cases", "errors", "fact_problems", "needs_met", "text_answers", "text_contradictions", "first_reply_valid", "seconds_median", "seconds_p90",
            "calls_per_answer", "tokens_per_answer", "calls_without_tokens", "failed_calls", "retried_calls", "cost_usd"]
    out = ["| | " + " | ".join(str(s["orchestrator"]) for s in summaries) + " |",
           "|---|" + "---|" * len(summaries)]
    out += [f"| {key} | " + " | ".join(str(s[key]) for s in summaries) + " |" for key in keys]
    out += ["", "Tokens by stage (input / output):", ""]
    stages = sorted({stage for s in summaries for stage in s["stages"]})
    out += ["| stage | " + " | ".join(str(s["orchestrator"]) for s in summaries) + " |", "|---|" + "---|" * len(summaries)]
    for stage in stages:
        cells = [f"{s['stages'][stage]['calls']} calls, {s['stages'][stage]['input_tokens']} / "
                 f"{s['stages'][stage]['output_tokens']}" if stage in s["stages"] else "-" for s in summaries]
        out.append(f"| {stage} | " + " | ".join(cells) + " |")
    out += ["", "Same facts shown (mean Jaccard per case): " + ", ".join(f"{k} {'n/a' if v is None else v}" for k, v in overlap.items())]
    return "\n".join(out) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reports", type=Path, nargs="+")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    reports = [json.loads(path.read_text(encoding="utf-8")) for path in args.reports]
    text = render([summarize(report) for report in reports], chosen_overlap(reports))
    print(text)
    if args.out:
        args.out.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
