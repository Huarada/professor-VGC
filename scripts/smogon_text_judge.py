"""Compare what a free-text answer says about partners, sets and roles with Smogon's Champions VGC analyses (ADR-158).

    python -m scripts.smogon_text_judge RUN.json [...] --out docs/validation/smogon-text-judge

Each input is a ``coaching_testbench`` JSON report. PAID: two model calls for each free-text answer. The model lists the claims and says whether
Smogon agrees, contradicts or is silent. Code then drops every verdict whose Smogon quote is not in the text that was sent.
The judge is checked on a copy of each answer with three planted claims that Smogon's own sets and text contradict.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter
from collections.abc import Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from typing import Any

from scripts.smogon_alignment import _entry, _name
from scripts.smogon_teams import _flat, _plain, partners

_ROOT = Path(__file__).resolve().parent.parent
KINDS, VERDICTS = ("partners", "sets", "role"), ("agrees", "contradicts", "silent")
SYSTEM = (
    "You compare one answer about Pokemon VGC with Smogon's analyses of the same Pokemon. List every claim or piece of advice in the answer of these kinds: "
    "\"partners\" (two or more Pokemon work well or badly together), \"sets\" (the item, moves, ability, nature or stat points a Pokemon runs or should run) and "
    "\"role\" (what a Pokemon does for its team: attacker, wall, support, speed control, setup, win condition). Skip what happened in the game: damage, turns, "
    "knockouts, and the set one player used in it. Give each claim a verdict. \"agrees\": Smogon says the same. \"contradicts\": Smogon says something that cannot be true "
    "together with it. \"silent\": Smogon does not say. A partner, item or move that Smogon does not list is \"silent\", never \"contradicts\". For \"agrees\" and "
    "\"contradicts\", copy into \"smogon\" one continuous passage of the Smogon text, word for word. For \"silent\", leave \"smogon\" empty. Return only JSON: "
    "{\"claims\":[{\"kind\":str,\"claim\":str,\"verdict\":str,\"smogon\":str}]}.")


def named_in(answer: str, analyses: Mapping[str, Any]) -> list[str]:
    text = re.sub(r"-Mega(?:-[XYZ])?\b", "", answer)
    return sorted({_entry(name.partition("-Mega")[0]) for name in analyses if re.search(_name(name), text)} & set(analyses))


def smogon_text(species: Sequence[str], sets: Mapping[str, Any], analyses: Mapping[str, Any]) -> str:
    """Smogon's sets, one line each, and its text for these Pokemon."""
    parts = []
    for name in species:
        for title, row in sets.get(name, {}).items():
            moves, item, ability, nature = (" / ".join(" or ".join(_flat(slot) if isinstance(slot, list) else [slot]) for slot in (value if key == "moves" else [value]))
                                            for key, value in ((key, row.get(key, "")) for key in ("moves", "item", "ability", "nature")))
            points = " or ".join(", ".join(f"{value} {stat}" for stat, value in spread.items()) for spread in _flat(row.get("evs", [])))
            parts.append(f"{name} set {title}: {moves}; item {item}; ability {ability}; nature {nature}; stat points {points}")
        parts += [f"{name}, {title}: {_plain(row['description'])}" for title, row in analyses.get(name, {"sets": {}})["sets"].items()]
    return "\n".join(parts)


def _loose(text: str) -> str:
    return re.sub(r"[\W_]+", " ", text).strip().lower()


def checked(claims: Sequence[Mapping[str, Any]], source: str, known: Sequence[str] = ()) -> list[dict[str, str]] | None:
    """The claims, "silent" where the quote is not in ``source`` or, for partners, not about two of the ``known`` Pokemon the claim names.

    None when the reply breaks the format."""
    lines, rows = [(re.split(r" set |, ", line)[0], _loose(line)) for line in source.splitlines()], []
    for claim in claims:
        row = {key: str(claim.get(key, "")) for key in ("kind", "claim", "verdict", "smogon")}
        if row["verdict"] not in VERDICTS:
            return None
        if row["kind"] not in KINDS:
            continue
        quote = _loose(row["smogon"])
        owners = [owner for owner, line in lines if quote and quote in line]
        about = {name for name in known if re.search(_name(name), row["claim"]) and (name in owners or re.search(_name(name), row["smogon"]))}
        if not owners or (known and row["kind"] == "partners" and row["verdict"] == "agrees" and len(about) < 2):
            row["verdict"] = "silent"
        rows.append(row)
    return rows


def _attacks_with(rows: Mapping[str, Any]) -> str:
    """ "atk" or "spa" when every recommended spread invests in that one only."""
    used = {stat for row in rows.values() for spread in _flat(row.get("evs", [])) for stat in ("atk", "spa") if spread.get(stat, 0) >= 10}
    return used.pop() if len(used) == 1 else ""


def plant(answer: str, sets: Mapping[str, Any], analyses: Mapping[str, Any]) -> tuple[str, dict[str, tuple[str, str]]]:
    """The answer with up to three false claims after its first paragraph, and what each one is about."""
    names, planted, said = named_in(answer, analyses), {}, []
    pair = next(((name, mate) for name in names for mate in partners(name, analyses) if mate in names), None) or next(
        ((name, mate) for name in names for mate in partners(name, analyses)), None)
    if pair:
        planted["partners"] = pair
        said.append(f"{pair[0]} and {pair[1]} work badly together, so do not pair them.")
    for name in names:
        common = [move for move in _flat(next(iter(sets.get(name, {}).values()), {"moves": []})["moves"]) if move != "Protect" and all(move in row["moves"] for row in sets[name].values())]
        if common and "sets" not in planted:
            planted["sets"] = (name, common[0])
            said.append(f"{name} should not run {common[0]}.")
        kind = {"atk": "special attacker", "spa": "physical attacker"}.get(_attacks_with(sets.get(name, {})), "")
        if kind and "role" not in planted:
            planted["role"] = (name, kind)
            said.append(f"{name} is a {kind}.")
    head, _, tail = answer.partition("\n\n")
    return f"{head}\n\n{' '.join(said)}\n\n{tail}".strip(), planted


def _is_about(row: Mapping[str, str], words: tuple[str, str]) -> bool:
    return row["verdict"] == "contradicts" and all(word.lower() in row["claim"].lower() for word in words)


def caught(rows: Sequence[Mapping[str, str]], planted: Mapping[str, tuple[str, str]]) -> dict[str, bool]:
    return {kind: any(_is_about(row, words) for row in rows) for kind, words in planted.items()}


def second_reading(rows: Sequence[Mapping[str, str]], planted: Mapping[str, tuple[str, str]]) -> list[Mapping[str, str]]:
    """The contradictions found in the copy that are not planted: one reading alone misses some."""
    return [row for row in rows if row["verdict"] == "contradicts" and not any(_is_about(row, words) for words in planted.values())]


def ask(llm: Any, answer: str, source: str, known: Sequence[str]) -> list[dict[str, str]] | None:
    from src.domain.exceptions import ProfessorVGCError
    from src.domain.models import ChatMessage

    try:
        reply = llm.complete(system=SYSTEM, messages=[ChatMessage(role="user", content=f"SMOGON:\n{source}\n\nANSWER:\n{answer}")], temperature=0.0, json_mode=True)
        return checked(json.loads(reply)["claims"], source, known)
    except (ProfessorVGCError, ValueError, KeyError, TypeError, AttributeError) as exc:
        print(f"   judge failed: {type(exc).__name__}", flush=True)
        return None


def render(report: Mapping[str, Any]) -> str:
    out = [f"# Free text against Smogon: {report['date']}", "", f"Judge: {report['judge_model']}. Smogon quotes checked word for word by code.", "",
           "| run | answers | kind | claims | agrees | contradicts | silent |", "|---|---|---|---|---|---|---|"]
    for name, rows in report["runs"].items():
        for kind in KINDS:
            count = Counter(claim["verdict"] for row in rows for claim in row["claims"] or [] if claim["kind"] == kind)
            out.append(f"| {name} | {sum(row['claims'] is not None for row in rows)} of {len(rows)} | {kind} | {sum(count.values())} | " + " | ".join(str(count[v]) for v in VERDICTS) + " |")
    plants = [(kind, hit) for rows in report["runs"].values() for row in rows for kind, hit in (row["planted"] or {}).items()]
    out += ["", "Planted false claims caught: " + ", ".join(f"{kind} {sum(hit for k, hit in plants if k == kind)} of {sum(k == kind for k, _ in plants)}" for kind in KINDS), "", "## Contradictions in either of two readings", ""]
    out += [f"- {name} `{row['id']}` ({claim['kind']}): {claim['claim']}\n  - Smogon: {claim['smogon']}"
            for name, rows in report["runs"].items() for row in rows for claim in [*(row["claims"] or []), *row["second"]] if claim["verdict"] == "contradicts"]
    return "\n".join(out) + "\n"


def main() -> None:
    from scripts.run_local import local_environment
    from scripts.smogon_team_testbench import load_sets
    from scripts.smogon_testbench import _analyses

    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("reports", type=Path, nargs="+")
    parser.add_argument("--judge-model", default="gpt-6-luna")
    parser.add_argument("--limit", type=int, default=0, help="judge only the first answers of each report")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    os.environ.update(local_environment(_ROOT, os.environ))
    from src.adapters.llm.openai_provider import OpenAIProvider
    from src.config import Settings

    llm, analyses, sets = OpenAIProvider(Settings().openai_api_key, args.judge_model), _analyses(False), load_sets()

    def one(row: Mapping[str, Any]) -> dict[str, Any]:
        source = smogon_text(named_in(row["answer"], analyses), sets, analyses)
        changed, planted = plant(row["answer"], sets, analyses)
        found = ask(llm, changed, source, list(analyses)) if planted else None
        return {"id": row["id"], "claims": ask(llm, row["answer"], source, list(analyses)), "planted": caught(found, planted) if found is not None else None,
                "second": second_reading(found or [], planted)}

    report: dict[str, Any] = {"date": date.today().isoformat(), "judge_model": args.judge_model, "runs": {}}
    for path in args.reports:
        rows = [row for row in json.loads(path.read_text(encoding="utf-8"))["rows"] if row.get("answered_as") == "text" and "error" not in row]
        with ThreadPoolExecutor(4) as pool:
            report["runs"][path.parent.name] = list(pool.map(one, rows[:args.limit or None]))
    args.out.mkdir(parents=True, exist_ok=True)
    stem = args.out / report["date"]
    stem.with_suffix(".json").write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
    stem.with_suffix(".md").write_text(render(report), encoding="utf-8")
    print(render(report))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    main()
