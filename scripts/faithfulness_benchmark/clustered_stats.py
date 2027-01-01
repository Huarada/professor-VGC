"""Per-game re-analysis of the log-grounded A/B benchmark (P1-3, ADR-124).

    python -m scripts.faithfulness_benchmark.clustered_stats REPORT.json [REPORT.json ...] [--out FILE.json]

The pooled Fisher test treats every claim as independent, but claims from one answer about one game are not: a model
that misreads a game makes several wrong claims at once. Here the game is the unit. Each game has A's and B's claims
judged against its own log (correct or incorrect; claims about hits that never happened are counted apart, as before).
- difference: pooled A rate minus pooled B rate (correct / judged), as in the original report;
- 95% interval: cluster bootstrap, resampling whole games with replacement;
- p: paired permutation test, swapping A and B within randomly chosen games (both arms answer the same game);
- sign: games where A's rate is higher, lower or equal.
Reports are pooled only when they cover different games, like ``rescore_log_grounded``.
"""

from __future__ import annotations

import argparse
import json
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Any

RESAMPLES = 20_000
SEED = 20261202


@dataclass(frozen=True)
class Game:
    replay: str
    a_correct: int
    a_judged: int
    b_correct: int
    b_judged: int


def games_from(reports: list[dict[str, Any]]) -> list[Game]:
    games: list[Game] = []
    seen: set[str] = set()
    for report in reports:
        for replay in report["replays"]:
            if replay["replay_id"] in seen:
                raise ValueError(f"{replay['replay_id']} is in two reports; pool only different games")
            seen.add(replay["replay_id"])
            a, b = replay["A_grounded"]["damage_claims"], replay["B_naive"]["damage_claims"]
            games.append(Game(replay["replay_id"], a["correct"], a["correct"] + a["incorrect"],
                              b["correct"], b["correct"] + b["incorrect"]))
    return games


def difference(games: list[Game], swapped: frozenset[int] = frozenset()) -> float:
    a_correct = a_judged = b_correct = b_judged = 0
    for index, game in enumerate(games):
        if index in swapped:
            a_correct, a_judged = a_correct + game.b_correct, a_judged + game.b_judged
            b_correct, b_judged = b_correct + game.a_correct, b_judged + game.a_judged
        else:
            a_correct, a_judged = a_correct + game.a_correct, a_judged + game.a_judged
            b_correct, b_judged = b_correct + game.b_correct, b_judged + game.b_judged
    if not a_judged or not b_judged:
        return 0.0
    return a_correct / a_judged - b_correct / b_judged


def analyze(games: list[Game], resamples: int = RESAMPLES, seed: int = SEED) -> dict[str, Any]:
    rng = random.Random(seed)
    observed = difference(games)
    boot = sorted(difference([games[rng.randrange(len(games))] for _ in games]) for _ in range(resamples))
    extreme = sum(abs(difference(games, frozenset(i for i in range(len(games)) if rng.random() < 0.5))) >= abs(observed) - 1e-12
                  for _ in range(resamples))
    rates = [(g.a_correct / g.a_judged, g.b_correct / g.b_judged) for g in games if g.a_judged and g.b_judged]
    a_total, b_total = sum(g.a_judged for g in games), sum(g.b_judged for g in games)
    return {
        "games": len(games), "games_judged_in_both": len(rates),
        "A": f"{sum(g.a_correct for g in games)}/{a_total}", "B": f"{sum(g.b_correct for g in games)}/{b_total}",
        "difference_points": round(100 * observed, 1),
        "bootstrap_95ci_points": [round(100 * boot[int(0.025 * resamples)], 1), round(100 * boot[int(0.975 * resamples) - 1], 1)],
        "permutation_p_two_sided": round((extreme + 1) / (resamples + 1), 6),  # never 0: at least 1/(resamples+1)
        "games_A_higher": sum(a > b for a, b in rates), "games_B_higher": sum(a < b for a, b in rates),
        "games_equal": sum(a == b for a, b in rates),
        "resamples": resamples, "seed": seed,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reports", type=Path, nargs="+")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    result = analyze(games_from([json.loads(path.read_text(encoding="utf-8")) for path in args.reports]))
    print(json.dumps(result, indent=1))
    if args.out:
        args.out.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
