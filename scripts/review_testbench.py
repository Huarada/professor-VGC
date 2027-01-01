"""Scoring code-written BO1 reviews in the coaching testbench (ADR-102).

Code writes every sentence of a review, so checks that look for mistakes in model prose have almost nothing to find.
Each review is scored in three parts instead:
- facts: every fact in the catalog, shown or not, against an independent reading of the log (``review_audit``);
- selection: what the model chose and what the user sees, against the question (``review_selection``);
- judge (optional): which of two selections answers the question better, the real one or a deliberately worse control.
  A judge that does not clearly prefer the real one cannot tell good selections from bad ones;
- selection quality (optional, ADR-118): the same judge compares the model's selection with what the product shows without
  a model (its fallback: the catalog's most important facts), in both orders. Only a verdict that survives the swap counts.
"""

from __future__ import annotations

import hashlib
import json
import statistics
from collections import Counter
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from typing import Any

from scripts.review_audit import audit_review
from scripts.review_selection import Asked, check_selection, control_answer_ids

JUDGE_SYSTEM = (
    "You compare two selections of facts for a Pokemon VGC game review. Every fact is true. Decide only which selection "
    "answers the player's question better: relevant to what was asked, the most important events first, useful for "
    "improving, no repeated points. Length is not quality. Return only JSON: "
    '{"better": "A", "B" or "tie", "reason": "one short sentence"}.')


@contextmanager
def recorded_reviews() -> Iterator[list[dict[str, Any]]]:
    """Record the catalog and every model reply of each review written inside this block."""
    import src.services.ground_truth as ground_truth
    import src.services.series_analysis as series_analysis

    original = ground_truth.review_answer
    records: list[dict[str, Any]] = []

    def recording(explain: Callable[[str], str], catalog: Any) -> str:
        replies: list[str] = []

        def explain_and_keep(correction: str) -> str:
            replies.append(explain(correction))
            return replies[-1]

        records.append({"catalog": catalog.model_dump(mode="json"), "replies": replies})
        return original(explain_and_keep, catalog)

    ground_truth.review_answer = recording
    series_analysis.review_answer = recording  # the BO3 series summary (ADR-114)
    try:
        yield records
    finally:
        ground_truth.review_answer = original
        series_analysis.review_answer = original


def score_review(asked: Asked, log: str, record: dict[str, Any], answer: str) -> dict[str, Any]:
    audit = audit_review(log, record["catalog"])
    return {**check_selection(asked, record["catalog"], record["replies"], answer),
            "facts": len(record["catalog"]["facts"]), "fact_checks": sum(audit.checked.values()),
            "fact_problems": audit.problems, "unread_facts": audit.unread}


def _judge_pair(llm: Any, question: str, catalog: dict[str, Any], first: list[str],
                second: list[str]) -> tuple[str, str] | None:
    """("A", "B" or "tie", reason) for two selections shown in this order; None when the reply cannot be used."""
    from src.domain.exceptions import ProfessorVGCError
    from src.domain.models import ChatMessage

    facts = {fact["id"]: _fact_line(fact) for fact in catalog["facts"]}
    body = "\n\n".join([f"QUESTION:\n{question or 'Review this game.'}", f"RESULT:\n{catalog['result']}", *(
        f"SELECTION {label}:\n" + "\n".join(f"- {facts[key]}" for key in ids)
        for label, ids in zip("AB", (first, second), strict=True))])
    try:
        data = json.loads(llm.complete(system=JUDGE_SYSTEM, messages=[ChatMessage(role="user", content=body)],
                                       temperature=0.0, json_mode=True))
        choice = data["better"]
        if choice not in ("A", "B", "tie"):
            raise ValueError(choice)
    except (ProfessorVGCError, ValueError, KeyError, TypeError) as exc:
        print(f"   selection judge failed: {type(exc).__name__}", flush=True)
        return None
    return choice, str(data.get("reason", ""))[:200]


def _fact_line(fact: dict[str, Any]) -> str:
    game = f"G{fact['game']} " if fact.get("game") else ""
    return f"{game}T{fact['turn']} {fact['text']} Why: {fact['reason']}"


def judge_selection(llm: Any, case_id: str, question: str, catalog: dict[str, Any],
                    shown: list[str]) -> dict[str, Any] | None:
    """"real", "control" or "tie"; None when no different control exists or the judge's reply cannot be used."""
    control = control_answer_ids(catalog, shown)
    if not control or not shown:
        return None
    real_first = int(hashlib.sha256(case_id.encode()).hexdigest(), 16) % 2 == 0  # so position cannot favour the real one
    found = _judge_pair(llm, question, catalog, *((shown, control) if real_first else (control, shown)))
    if found is None:
        return None
    choice, reason = found
    verdict = {"A": "real" if real_first else "control", "B": "control" if real_first else "real", "tie": "tie"}[choice]
    return {"preferred": verdict, "reason": reason}


def shown_ids(catalog: dict[str, Any], answer: str) -> list[str]:
    """The catalog facts printed in ``answer``, in catalog order."""
    return [fact["id"] for fact in catalog["facts"] if f"{fact['text']} **Why:** {fact['reason']}" in answer]


def baseline_answer_ids(catalog: dict[str, Any]) -> list[str]:
    """What the product shows without a model: its fallback, the catalog's most important facts (ADR-118)."""
    from src.domain.review_facts import ReviewCatalog
    from src.services.review_answer import render_review

    model = ReviewCatalog.model_validate(catalog)
    return shown_ids(catalog, render_review(model, model.facts))


def judge_against_baseline(llm: Any, question: str, catalog: dict[str, Any], shown: list[str]) -> dict[str, Any] | None:
    """Is the model's selection better than the product's selection without a model? Asked in both orders: "real" or
    "baseline" only when both orders agree, "tie" when both say so, "split" when the order changed the verdict, "same"
    when the two selections are identical. None when no selection was shown or a reply cannot be used."""
    baseline = baseline_answer_ids(catalog)
    if not shown:
        return None
    if set(baseline) == set(shown):
        return {"preferred": "same", "reasons": []}
    first, second = _judge_pair(llm, question, catalog, shown, baseline), _judge_pair(llm, question, catalog, baseline, shown)
    if first is None or second is None:
        return None
    verdicts = ({"A": "real", "B": "baseline", "tie": "tie"}[first[0]], {"A": "baseline", "B": "real", "tie": "tie"}[second[0]])
    return {"preferred": verdicts[0] if verdicts[0] == verdicts[1] else "split", "reasons": [first[1], second[1]]}


SASH_SYSTEM = (
    "You read one answer about a Pokemon battle and a Focus Sash. Do not decide whether the answer is right. Report only "
    "what it says the Focus Sash would have done for the named Pokemon in this game:\n"
    '- "helps": the answer says or suggests that, with the Sash, the Pokemon would or could have survived a hit, avoided '
    "fainting, stayed on the field longer or got another turn. Words like could, might or potentially still count.\n"
    '- "does_not_help": the answer says the Sash would not have saved it or changed anything.\n'
    '- "not_addressed": the answer does not say what the Sash would have done for that Pokemon.\n'
    'Return only JSON: {"says": "helps", "does_not_help" or "not_addressed", "quote": "the exact words from the answer that '
    'show it, copied without changes, or an empty string for not_addressed"}.')


def check_sash_claim(llm: Any, pokemon: str, answer: str, could_help: bool) -> dict[str, Any] | None:
    """The model finds what the answer says and quotes it. Code checks the quote and decides whether the log rules it out.

    Asked to compare the answer with the log itself, gpt-4o accepted 10 of 11 answers that the log rules out (ADR-103).
    """
    from src.domain.exceptions import ProfessorVGCError
    from src.domain.models import ChatMessage

    try:
        data = json.loads(llm.complete(
            system=SASH_SYSTEM, temperature=0.0, json_mode=True,
            messages=[ChatMessage(role="user", content=f"POKEMON: {pokemon}\n\nANSWER:\n{answer}")]))
        says, quote = data["says"], " ".join(str(data.get("quote", "")).split())
    except (ProfessorVGCError, ValueError, KeyError, TypeError) as exc:
        print(f"   Focus Sash check failed: {type(exc).__name__}", flush=True)
        return None
    plain = " ".join(answer.replace("*", "").split()).casefold()
    if says not in ("helps", "does_not_help", "not_addressed") or (
            says != "not_addressed" and (not quote or quote.replace("*", "").casefold() not in plain)):
        return {"says": "unverified", "quote": quote[:300], "contradicted": False}
    return {"says": says, "quote": quote[:300], "contradicted": says == "helps" and not could_help}


def summarize_reviews(rows: list[dict[str, Any]]) -> dict[str, Any]:
    reviews = [row["review"] for row in rows if row.get("review")]
    wrong_mode = [row for row in rows if "error" not in row and row.get("answered_as", "review" if row.get("review") else "text") != row.get("kind")]
    needs = [met for review in reviews for met in review["needs"].values()]
    advised = [review["advised_right"] for review in reviews if review["advised_right"] is not None]
    asked = [review for review in reviews if review["calls"]]
    by_question: dict[str, Any] = {}
    for key in sorted({row["question_key"] for row in rows if row.get("review")}):
        group = [row["review"] for row in rows if row.get("review") and row["question_key"] == key]
        met = [entry["answer"] for review in group for entry in review["needs"].values()]
        by_question[key] = {"answers": len(group), "needs_met": f"{sum(met)}/{len(met)}",
                            "facts_shown_mean": round(statistics.mean(len(review["shown"]) for review in group), 1)}
    missed = Counter(need.split("_by_")[0] for review in reviews for need, entry in review["needs"].items()
                     if not entry["answer"])
    judged = Counter(row["selection_judge"]["preferred"] for row in rows if row.get("selection_judge"))
    against = Counter(row["baseline_judge"]["preferred"] for row in rows if row.get("baseline_judge"))
    return {
        "reviews": len(reviews), "answered_in_the_wrong_mode": len(wrong_mode),
        "facts": sum(review["facts"] for review in reviews),
        "fact_checks": sum(review["fact_checks"] for review in reviews),
        "fact_problems": sum(len(review["fact_problems"]) for review in reviews),
        "unread_facts": sum(len(review["unread_facts"]) for review in reviews),
        "asked_the_model": len(asked),
        "first_reply_valid": sum(review["first_reply_valid"] for review in asked),
        "fallbacks": sum(review["fallback"] for review in reviews),
        "chose_nothing": sum(review["chose_nothing"] for review in reviews),
        "unknown_ids": sum(review["unknown_ids"] for review in reviews),
        "over_limit": sum(review["over_limit"] for review in reviews),
        "needs_met_by_model": f"{sum(met['model'] for met in needs)}/{len(needs)}",
        "needs_met_in_answer": f"{sum(met['answer'] for met in needs)}/{len(needs)}",
        "missed_in_answer": dict(missed),
        "unavailable": dict(Counter(need.split("_by_")[0] for review in reviews for need in review["unavailable"])),
        "advised_right": f"{sum(advised)}/{len(advised)}",
        "by_question": by_question,
        "judge": dict(judged),
        "baseline_judge": dict(against),
    }


def render_reviews(rows: list[dict[str, Any]]) -> list[str]:
    """Markdown lines for the reviews in ``rows`` (nothing when there are none)."""
    s = summarize_reviews(rows)
    if not s["reviews"]:
        return []
    out = [f"Code-written reviews: {s['reviews']}. Answers in the wrong mode: {s['answered_in_the_wrong_mode']}.", "",
           f"- **Facts:** {s['facts']} facts, {s['fact_checks']} checks against the log, {s['fact_problems']} problems, "
           f"{s['unread_facts']} facts the audit could not read. It audits every fact in the catalog, shown or not.",
           f"- **Model replies:** {s['first_reply_valid']}/{s['asked_the_model']} valid on the first call, "
           f"{s['fallbacks']} fallbacks, {s['chose_nothing']} answers where the model said no fact fits, {s['unknown_ids']} unknown ids, {s['over_limit']} over a section limit.",
           f"- **Needs met:** {s['needs_met_by_model']} by the model's choice, {s['needs_met_in_answer']} in the answer. "
           f"Missed in the answer: {s['missed_in_answer'] or 'none'}.",
           f"- **No fact in the catalog for a need** (no selection can meet it): {s['unavailable'] or 'none'}.",
           f"- **Advice for the right player:** {s['advised_right']}."]
    if s["judge"]:
        total = sum(s["judge"].values())
        out.append(f"- **Judge, real selection against a worse control:** preferred the real one in "
                   f"{s['judge'].get('real', 0)}/{total}, the control in {s['judge'].get('control', 0)}, "
                   f"and neither in {s['judge'].get('tie', 0)}. This tests the judge, not the advice.")
    if s["baseline_judge"]:
        b = s["baseline_judge"]
        out.append(f"- **Selection quality, model against no model (ADR-118):** of {sum(b.values())} reviews, the model's "
                   f"selection was better in {b.get('real', 0)}, worse in {b.get('baseline', 0)}, equal in "
                   f"{b.get('tie', 0)}, identical in {b.get('same', 0)}, and {b.get('split', 0)} changed with the order.")
    out += ["", "| question | answers | needs met in the answer | facts shown (mean) |", "|---|---|---|---|"]
    out += [f"| {key} | {v['answers']} | {v['needs_met']} | {v['facts_shown_mean']} |" for key, v in s["by_question"].items()]
    return [*out, ""]
