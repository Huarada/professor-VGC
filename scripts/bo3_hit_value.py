"""How much one more damage hit narrows a spread (P1-1, ADR-122).

    python -m scripts.bo3_hit_value --dir .cache/sim-corpus-200 --scores .cache/adr121-sim-200.json \
        [--baseline .cache/adr120-sim-200.json --baseline-hits .cache/adr120-freq-sim-corpus-200.json \
         --hits .cache/adr121-freq-sim-corpus-200.json] --out .cache/hit-value.json

Two views, both on the final checkpoint of each series, after the blind search (``bo3_truth_corpus``) has scored it:
- the curve: for each stat a hit can bound, the points removed against the number of usable hits that could bound it
  (HP: every hit taken; Def/SpD: physical/special hits taken; Atk/SpA: physical/special hits dealt; Speed: none);
- the change: with two runs of the same series (before and after a modeling change), the points removed gained per
  usable hit gained, per series and in total.
Hit counts come from the public logs only (``collect``); the truth enters only through the stored scores.
"""

from __future__ import annotations

import argparse
import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

_BUCKETS = ("0", "1", "2", "3-4", "5-8", "9+")


def bucket(count: int) -> str:
    return "0" if count == 0 else "1" if count == 1 else "2" if count == 2 else "3-4" if count <= 4 else (
        "5-8" if count <= 8 else "9+")


def relevant_hits(hits: list[Any]) -> Counter[tuple[str, str]]:
    """(pokemon id, stat) -> usable hits that can bound that stat."""
    found: Counter[tuple[str, str]] = Counter()
    for hit in hits:
        found[(hit.defender_id, "hp")] += 1
        defense, attack = ("def", "atk") if hit.category == "Physical" else ("spd", "spa")
        found[(hit.defender_id, defense)] += 1
        found[(hit.attacker_id, attack)] += 1
    return found


def final_scores(path: Path) -> dict[str, list[dict[str, Any]]]:
    """Series -> stat scores of its last checkpoint."""
    runs = json.loads(path.read_text(encoding="utf-8"))["runs"]
    result = {}
    for run in runs:
        if run.get("scores"):
            last = max(score["game"] for score in run["scores"])
            result[run["series"]] = [score for score in run["scores"] if score["game"] == last]
    return result


def curve(scores: dict[str, list[dict[str, Any]]], counts: dict[str, Counter[tuple[str, str]]]) -> dict[str, Any]:
    removed: dict[str, list[int]] = defaultdict(list)
    for series, rows in scores.items():
        for row in rows:
            if row["stat"] == "spe":
                continue
            removed[bucket(counts.get(series, Counter())[(row["pokemon_id"], row["stat"])])].append(row["removed"])
    return {name: {"stats": len(removed[name]), "mean_points_removed": round(statistics.mean(removed[name]), 2),
                   "narrowed_share": round(sum(value > 0 for value in removed[name]) / len(removed[name]), 3)}
            for name in _BUCKETS if removed[name]}


def change(before: dict[str, list[dict[str, Any]]], after: dict[str, list[dict[str, Any]]],
           hits_before: dict[str, int], hits_after: dict[str, int]) -> dict[str, Any]:
    gained_points = gained_hits = series_with_new_hits = series_narrowed_more = lost_points = 0
    for series in sorted(set(before) & set(after)):
        new_hits = hits_after.get(series, 0) - hits_before.get(series, 0)
        delta = sum(row["removed"] for row in after[series]) - sum(row["removed"] for row in before[series])
        gained_hits += new_hits
        gained_points += max(delta, 0)
        lost_points += max(-delta, 0)
        series_with_new_hits += new_hits > 0
        series_narrowed_more += new_hits > 0 and delta > 0
    return {"series": len(set(before) & set(after)), "new_hits": gained_hits, "points_gained": gained_points,
            "points_lost": lost_points, "points_per_new_hit": round(gained_points / gained_hits, 3) if gained_hits else None,
            "series_with_new_hits": series_with_new_hits, "of_them_narrowed_more": series_narrowed_more}


def hit_counts_from_frequency(path: Path) -> dict[str, int]:
    """Series -> usable hits, from a ``bo3_exclusion_frequency`` report."""
    runs = json.loads(path.read_text(encoding="utf-8"))["runs"]
    return {run["file"].removeprefix("bo3-public-").removesuffix(".json"): run["eligible"] for run in runs if "eligible" in run}


def main() -> int:
    from scripts.bo3_real_series_benchmark import ROOT, collect
    from src.adapters.calc.candidate_projection import SmogonCandidateProjectionAdapter
    from src.adapters.node_ipc import NodeIpcClient

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path, required=True)
    parser.add_argument("--scores", type=Path, required=True)
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--hits", type=Path)
    parser.add_argument("--baseline-hits", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    scores = final_scores(args.scores)
    adapter = SmogonCandidateProjectionAdapter(ipc=NodeIpcClient(
        server_script=ROOT / "node_calc" / "calc_server.js", timeout_seconds=15))
    counts: dict[str, Counter[tuple[str, str]]] = {}
    try:
        for series in scores:
            games = json.loads((args.dir / f"bo3-public-{series}.json").read_text(encoding="utf-8"))["games"]
            counts[series] = relevant_hits(collect(adapter, games)[5])
    finally:
        adapter.close()
    report: dict[str, Any] = {"curve": curve(scores, counts)}
    if args.baseline and args.hits and args.baseline_hits:
        report["change"] = change(final_scores(args.baseline), scores, hit_counts_from_frequency(args.baseline_hits),
                                  hit_counts_from_frequency(args.hits))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
