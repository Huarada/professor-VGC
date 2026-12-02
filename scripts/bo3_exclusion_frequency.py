"""Why public BO3 damage hits are left out of spread inference, and how often (P1-1).

    python -m scripts.bo3_exclusion_frequency --out .cache/exclusion-frequency.json

Every direct damage hit in a public series is either an observation the search may use or excluded with a reason
(``observations.observations``). This counts the reasons over every public series we hold, so the next modeling work goes
where it unlocks the most hits. A hit can have several reasons only through the game's runtime exclusions, which are joined
with "; "; the other reasons come from an ordered check, so only the first one that applies is known. "alone" counts the
hits that modeling that one reason would make usable; it is an upper bound, because a later check could still exclude them.
No spread is read: this never opens a truth file.
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from scripts.bo3_real_series_benchmark import FIXTURES, ROOT, collect

_ID = re.compile(r"^g\d+:e\d+:p[12]:[^:]+: ")


def reasons(exclusion: str) -> list[str]:
    """The reasons of one excluded hit, without its observation id, each one generic enough to group."""
    text = _ID.sub("", exclusion)
    # Only the game's runtime exclusions are joined with "; "; this one reason contains "; " itself.
    parts = [text] if text.startswith("A global/ally effect holder fainted") else text.split("; ")
    found: list[str] = []
    for part in parts:
        if part.startswith("Active ability requires additional runtime/stat modeling: "):
            abilities = re.findall(r"\(([^)]+)\)", part)
            found += [f"Active ability: {ability}" for ability in sorted(set(abilities))] or [part]
        elif part.startswith("Unsupported move: "):
            found.append("Unsupported move")
        else:
            found.append(part)
    return found


def series_files(directories: Iterable[Path]) -> list[Path]:
    """Every public series file (``bo3-public-*.json``) in the folders; truth files are never listed."""
    return sorted(path for directory in directories for path in directory.glob("bo3-public-*.json"))


def count(per_series: list[dict[str, Any]]) -> dict[str, Any]:
    blocked: Counter[str] = Counter()
    alone: Counter[str] = Counter()
    series_with: Counter[str] = Counter()
    for run in per_series:
        seen: set[str] = set()
        for found in run.get("excluded", []):
            blocked.update(found)
            seen.update(found)
            if len(found) == 1:
                alone[found[0]] += 1
        series_with.update(seen)
    done = [run for run in per_series if "error" not in run]
    eligible, excluded = sum(run["eligible"] for run in done), sum(len(run["excluded"]) for run in done)
    return {"series": len(per_series), "errors": [run["file"] + ": " + run["error"] for run in per_series if "error" in run],
            "hits": eligible + excluded, "eligible": eligible, "excluded": excluded,
            "reasons": [{"reason": reason, "hits": hits, "alone": alone[reason], "series": series_with[reason]}
                        for reason, hits in blocked.most_common()]}


def run_file(adapter: Any, path: Path) -> dict[str, Any]:
    try:
        games = json.loads(path.read_text(encoding="utf-8"))["games"]
        _request, _evidence, _states, _sheet, _initial, hits, skipped = collect(adapter, games)
    except Exception as exc:  # noqa: BLE001 - one series that cannot be read must not hide the others
        return {"file": path.name, "error": f"{type(exc).__name__}: {str(exc)[:200]}"}
    return {"file": path.name, "eligible": len(hits), "excluded": [reasons(item) for item in skipped]}


def main() -> int:
    from src.adapters.calc.candidate_projection import SmogonCandidateProjectionAdapter
    from src.adapters.node_ipc import NodeIpcClient

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--dir", type=Path, action="append", help="folders of bo3-public-*.json (default: the fixtures)")
    args = parser.parse_args()
    files = series_files(args.dir or [FIXTURES])
    adapter = SmogonCandidateProjectionAdapter(ipc=NodeIpcClient(
        server_script=ROOT / "node_calc" / "calc_server.js", timeout_seconds=15))
    try:
        runs = [run_file(adapter, path) for path in files]
    finally:
        adapter.close()
    summary = count(runs)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps({"summary": summary, "runs": runs}, indent=1) + "\n", encoding="utf-8")
    print(f"{summary['series']} series, {summary['hits']} hits: {summary['eligible']} usable, {summary['excluded']} excluded; "
          f"errors: {len(summary['errors'])}")
    for row in summary["reasons"][:25]:
        print(f"{row['hits']:5d} hits ({row['alone']:4d} alone) in {row['series']:3d} series  {row['reason']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
