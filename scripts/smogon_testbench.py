"""Ask the app for advice on the stored sample games and compare it with Smogon's Champions VGC analyses (ADR-149).

Offline but for one download of the analyses, and with no model call: the advice compared here is written by code.
Run ``python -m scripts.smogon_testbench`` after ``scripts.faithfulness_benchmark.chaos_corpus``. It exits with 1 when the advice moved away from Smogon since the stored
baseline, or when a fixed error is back. To review a contradiction, copy its printed line to
``tests/fixtures/smogon_alignment/reviews.json`` with a decision and a note. ``--save-baseline`` stores this run after a change was reviewed.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from collections import Counter
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
from pathlib import Path
from typing import Any

from scripts.smogon_alignment import DECISIONS, Claim, Rates, Review, Verdict, claims_in, judge, megas_in, open_contradictions, rates, returned_errors, two_formes, worse
from scripts.testbench_corpus import load_cases

_SOURCE = "https://pkmn.github.io/smogon/data/analyses/championsvgc2026.json"
_ROOT = Path(__file__).resolve().parent.parent
_CACHE = _ROOT / ".cache" / "smogon" / "championsvgc2026.json"  # Smogon's text is not committed
_STORED = _ROOT / "tests" / "fixtures" / "smogon_alignment"
_WORKERS = 4


def _analyses(refresh: bool) -> dict[str, Any]:
    if refresh or not _CACHE.exists():
        _CACHE.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(_SOURCE, timeout=60) as reply:  # noqa: S310 - a fixed https address
            _CACHE.write_bytes(reply.read())
    found: dict[str, Any] = json.loads(_CACHE.read_text(encoding="utf-8"))
    return found


def offline_container(chaos: Path) -> Any:
    """The app with this usage data and no model: its free text is always empty."""
    from src.adapters.chaos.chaos_repository import ChaosRepository
    from src.config import Settings
    from src.services.container import Container

    class NoModel:
        name = "none"

        def complete(self, **_: Any) -> str:
            return "{}"  # a review then prints the facts the code ranks first

    class Offline(Container):
        repository = ChaosRepository(chaos)

        def chaos_repository(self) -> Any:
            return self.repository

        def build_llm(self, provider: str | None = None, *, thinking_level: Any = None) -> Any:
            return NoModel()

    return Offline(Settings(_env_file=None))  # type: ignore[call-arg]


def _advice(games: Sequence[dict[str, Any]], chaos: Path) -> list[tuple[Claim, frozenset[str]]]:
    """Every one-on-one the app states for both players of these games."""
    from src.domain.models import AnalysisRequest

    container, told = offline_container(chaos), []
    try:
        for number, game in enumerate(games):
            megas, unclear = megas_in(game["log"]), two_formes(game["log"])
            for player in ("Player A", "Player B"):
                for question in (f"Which four should {player} have brought?", f"What could {player} change next time?", f"Which Pokemon should {player} replace?"):
                    answer = container.build_pipeline("gemini", "native").analyze(AnalysisRequest(
                        session_id=f"{number}{question}", replay_raw_text=json.dumps(game), question=question)).answer
                    told += [(claim, megas) for claim in claims_in(answer) if not unclear & {claim.first, claim.second}]
    finally:
        container.shutdown()
    return told


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--refresh", action="store_true", help="download the analyses again")
    parser.add_argument("--save-baseline", action="store_true")
    parser.add_argument("--show", type=int, default=10, help="how many open contradictions to print")
    parser.add_argument("--chaos", type=Path, default=_ROOT / "data" / "chaos-cache", help="usage data from scripts.faithfulness_benchmark.chaos_corpus")
    args = parser.parse_args()
    analyses = _analyses(args.refresh)
    games = [game for case in load_cases("sample") for game in case["games"]]
    with ProcessPoolExecutor(_WORKERS) as pool:
        told = [row for part in pool.map(_advice, [games[start::_WORKERS] for start in range(_WORKERS)], [args.chaos] * _WORKERS) for row in part]
    findings = [judge(claim, analyses, megas) for claim, megas in told]
    reviews = [Review(**row) for row in json.loads((_STORED / "reviews.json").read_text(encoding="utf-8"))]
    now, count = rates(told, analyses), Counter(finding.verdict for finding in findings)
    print(f"{len(games)} games, {len(told)} one-on-ones stated: " + ", ".join(f"{count[verdict]} {verdict.value}" for verdict in Verdict))
    print(f"When Smogon calls Y a threat to X ({now.pairs} pairs): the app has Y winning {now.agrees:.0%}, losing {now.disagrees:.0%}")
    print(f"The same Y against others: winning {now.base_agrees:.0%}, losing {now.base_disagrees:.0%}")
    still_open, back = open_contradictions(findings, reviews), returned_errors(findings, reviews)
    seen = Counter((finding.claim.first, finding.claim.result, finding.claim.second) for finding in findings)
    print(f"Contradictions: {len(open_contradictions(findings, []))} distinct, {len(still_open)} not reviewed. Decisions: {', '.join(DECISIONS)}")
    ranked = sorted(still_open, key=lambda finding: -seen[finding.claim.first, finding.claim.result, finding.claim.second])
    for finding in ranked[:args.show]:
        print(f"\n- The app: {finding.claim.first} {finding.claim.result} {finding.claim.second}")
        print("\n".join(f"  Smogon: {threat.sentence} [{', '.join(threat.conditions) or 'no condition'}]" for threat in finding.evidence))
        print(f"  {json.dumps({**asdict(Review.of(finding, 'effect', '')), 'decision': '?'})}")
    baseline = _STORED / "baseline.json"
    if args.save_baseline:
        baseline.write_text(json.dumps(asdict(now), indent=1) + "\n", encoding="utf-8")
    alarm = worse(now, Rates(**json.loads(baseline.read_text(encoding="utf-8")))) if baseline.exists() else ""
    problems = [alarm] * bool(alarm) + [f"a fixed error is back: {finding.claim}" for finding in back]
    print("\n" + ("\n".join(f"WORSE: {problem}" for problem in problems) or "No worse than the stored baseline."))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    sys.exit(main())
