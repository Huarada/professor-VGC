"""Compare the sets, partners and roles the app gives with Smogon's Champions VGC analyses (ADR-158).

    python -m scripts.smogon_team_testbench --chaos data/chaos-cache

Offline but for one download of Smogon's data, and with no model call. For every analysed Pokemon and each regulation it asks the app
what the Pokemon usually runs and reads the answer, and takes the partners and role tags that the app gives to the model that writes free text.
Differences are for a person to read: a set, partner or role that Smogon does not name is not an error by itself.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
import urllib.request
from collections import Counter
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

from scripts.smogon_teams import SetClaim, compare_sets, options_in, partners, role_problems, sets_in, share_above_base, teams_in
from scripts.smogon_testbench import _ROOT, _analyses, offline_container
from scripts.testbench_corpus import load_cases

_SETS = _ROOT / ".cache" / "smogon" / "championsvgc2026-sets.json"
_WORKERS = 4


def load_sets(refresh: bool = False) -> dict[str, Any]:
    if refresh or not _SETS.exists():
        _SETS.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen("https://pkmn.github.io/smogon/data/sets/championsvgc2026.json", timeout=60) as reply:  # noqa: S310 - a fixed https address
            _SETS.write_bytes(reply.read())
    found: dict[str, Any] = json.loads(_SETS.read_text(encoding="utf-8"))
    return found


def _asked(species: Sequence[str], chaos: Path) -> list[tuple[str, str, tuple[SetClaim, ...], list[str], list[str]]]:
    """(format, species, sets the answer prints, partners and role tags given to the model)."""
    from src.domain.models import AnalysisRequest

    games = [game for case in load_cases("sample") for game in case["games"]]
    first = {game["formatid"]: game for game in reversed(games)}
    container, found = offline_container(chaos), []
    try:
        for form, game in sorted(first.items()):
            strategy = container.strategy("gemini")
            for name in species:
                answer = container.build_pipeline("gemini", "native").analyze(AnalysisRequest(
                    session_id=f"{form}{name}", replay_raw_text=json.dumps(game), question=f"What set does {name} usually run?")).answer
                given = strategy.get_strategy(name, metagame=form)
                found.append((form, name, sets_in(answer), list(given.common_teammates), [tag.value for tag in given.archetypes]))
    finally:
        container.shutdown()
    return found


def _replacements(games: Sequence[dict[str, Any]], chaos: Path) -> list[tuple[str, list[str], list[str]]]:
    """(format, team, replacements suggested) for both players of these games."""
    from src.domain.models import AnalysisRequest

    container, found = offline_container(chaos), []
    try:
        for number, game in enumerate(games):
            for player, team in teams_in(game["log"]).items():
                answer = container.build_pipeline("gemini", "native").analyze(AnalysisRequest(
                    session_id=f"{number}{player}", replay_raw_text=json.dumps(game), question=f"Which Pokemon should {player} replace?")).answer
                found.append((game["formatid"], team, options_in(answer)))
    finally:
        container.shutdown()
    return found


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--refresh", action="store_true", help="download Smogon's data again")
    parser.add_argument("--show", type=int, default=15, help="how many differences of each kind to print")
    parser.add_argument("--chaos", type=Path, default=_ROOT / "data" / "chaos-cache")
    args = parser.parse_args()
    analyses, sets = _analyses(args.refresh), load_sets(args.refresh)
    names = [name for name in analyses if "-Mega" not in name]
    games, starts, chaos = [game for case in load_cases("sample") for game in case["games"]], range(_WORKERS), [args.chaos] * _WORKERS
    with ProcessPoolExecutor(_WORKERS) as pool:
        rows = [row for part in pool.map(_asked, [names[start::_WORKERS] for start in starts], chaos) for row in part]
        changes = [row for part in pool.map(_replacements, [games[start::_WORKERS] for start in starts], chaos) for row in part]

    compared = [found for _, _, claims, _, _ in rows for claim in claims if (found := compare_sets(claim, sets, analyses))]
    print(f"{len(rows)} questions, {sum(len(row[2]) for row in rows)} sets printed, {len(compared)} of a forme Smogon has a set for")
    for part, verdicts in (("Most common item", Counter(c.item for c in compared)), ("Four most common moves", Counter(v for c in compared for v in c.moves.values())),
                           ("Most common nature", Counter(c.nature for c in compared))):
        total = sum(verdicts.values())
        print(f"- {part}: " + ", ".join(f"{word} {verdicts[word] / total:.0%}" for word in ("recommended", "named in the text", "not named")))
    apart = [c.points_apart for c in compared if c.points_apart is not None]
    print(f"- Most common spread: median {statistics.median(apart):g} of 66 stat points away from the closest recommended one, {sum(a > 20 for a in apart)} of {len(apart)} more than 20")
    print(f"- Recommended items the answer does not show: {sum(bool(c.missing_items) for c in compared)} answers")
    odd = sorted((c for c in compared if c.item == "not named"), key=lambda c: -next(iter(c.claim.items.values())))
    for c in odd[:args.show]:
        print(f"  {c.claim.species} ({c.claim.source}): {next(iter(c.claim.items.items()))}")

    named = {name: partners(name, analyses) for name in names}
    named = {name: found for name, found in named.items() if found}
    for form in sorted({row[0] for row in rows}):
        share = share_above_base({name: [mate for mate in mates if mate in analyses] for where, name, _, mates, _ in rows if where == form}, named)
        print(f"\nPartners given to the model, {form}: Smogon names {share.named:.0%} of {share.pairs}, against {share.base:.0%} for the same ones elsewhere")

    pairs = [share_above_base({mate: [option for option in options if option in analyses]}, named) for _, team, options in changes for mate in team if options]
    pairs = [share for share in pairs if share.pairs]
    total = sum(share.pairs for share in pairs)
    print(f"\nReplacements suggested in {sum(bool(options) for *_, options in changes)} of {len(changes)} answers, each with each team member: Smogon names "
          f"{sum(share.named * share.pairs for share in pairs) / total:.0%} of {total}, against {sum(share.base * share.pairs for share in pairs) / total:.0%} for the same ones elsewhere")

    tags = Counter(tag for *_, given in rows for tag in given)
    wrong = [(form, name, tag) for form, name, _, _, given in rows for tag in role_problems(name, given, sets, analyses)]
    bad = Counter(tag for _, _, tag in wrong)
    print("\nRole tags with nothing behind them in Smogon: " + ", ".join(f"{tag} {bad[tag]} of {count}" for tag, count in tags.most_common()))
    for form, name, tag in wrong[:args.show]:
        print(f"  {name} ({form}): {tag}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    main()
