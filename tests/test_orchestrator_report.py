"""Orchestrator comparison from testbench reports (ADR-128)."""

from scripts.orchestrator_report import chosen_overlap, cost, render, summarize


def _call(stage="fact_choice", model="gpt-4o-mini", tokens=(1000, 100), ok=True, attempts=1):
    return {"stage": stage, "backend": "x", "model": model, "input_tokens": tokens[0], "output_tokens": tokens[1],
            "seconds": 1.0, "attempts": attempts, "ok": ok}


def _report(name, shown, calls):
    review = {"fact_problems": [], "needs": {"key_plays": {"model": True, "answer": True}}, "first_reply_valid": True,
              "calls": 1, "shown": shown}
    return {"orchestrator": name, "model": "gpt-4o-mini",
            "rows": [{"id": "c1", "seconds": 2.0, "review": review, "llm_usage": calls}, {"id": "c2", "error": "boom"}]}


def test_cost_uses_dated_prices_and_refuses_unknown_models_or_counts():
    assert cost([_call()]) == (1000 * 0.15 + 100 * 0.60) / 1_000_000
    assert cost([_call(model="openai/gpt-4o-mini-2024-07-18")]) is not None
    assert cost([_call(model="gpt-6-luna")]) == (1000 * 0.10 + 100 * 0.50) / 1_000_000
    assert cost([_call(model="some-other-model")]) is None
    assert cost([_call(tokens=(None, 5))]) is None


def test_summary_and_overlap():
    a = _report("adk", ["P1", "C1"], [_call("selection"), _call(), _call(ok=False, attempts=2)])
    b = _report("native", ["P1"], [_call("selection"), _call()])
    first = summarize(a)
    assert first["errors"] == 1 and first["failed_calls"] == 1 and first["retried_calls"] == 1
    assert first["stages"]["fact_choice"]["calls"] == 2 and first["calls_per_answer"] == 3
    assert chosen_overlap([a, b]) == {"adk vs native": 0.5}
    assert "| cost_usd |" in render([first, summarize(b)], chosen_overlap([a, b]))
