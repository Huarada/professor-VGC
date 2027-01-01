"""Download Smogon's VGC usage data, so the app runs locally without Firestore (ADR-160).

    python -m scripts.fetch_usage_data                                       # the newest month
    python -m scripts.fetch_usage_data --format gen9championsvgc2026regmb    # the last month of an older regulation

Saves to the git-ignored ``data/chaos-cache/``. Running it again replaces the files with the newest ones and keeps the
other regulations already there.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from scripts import sync_smogon_chaos_to_firestore as smogon
from scripts.faithfulness_benchmark.chaos_corpus import DEFAULT_OUT
from src.adapters.chaos.chaos_tier_index import info_mismatch
from src.domain.regulation import Regulation

_MONTHS_SEARCHED = 12


def _newest_files(format_id: str | None) -> tuple[str, list[str]]:
    """The newest month with the format (any regulation when None), and its files.
    Champions only, and no Bo3 files: a Bo3 game uses its Bo1 data (ADR-043, ADR-035)."""
    for month in smogon._months()[:_MONTHS_SEARCHED]:
        files = [name for name in smogon._list_vgc_files(month)
                 if "champions" in name and (regulation := Regulation.from_format(smogon._metagame(name)))
                 and regulation.format_id == smogon._metagame(name) and format_id in (None, regulation.format_id)]
        if files:
            return month, files
    raise SystemExit(f"Smogon has no usage data for {format_id or 'VGC'} in its last {_MONTHS_SEARCHED} months.")


def fetch(format_id: str | None, out: Path) -> None:
    """Download and check every file first, then save them, so a failure changes nothing."""
    month, names = _newest_files(format_id)
    print(f"Downloading {len(names)} files from Smogon, {month}...")
    bodies: dict[str, bytes] = {}
    for name in names:
        body = smogon._fetch(f"{smogon._STATS_ROOT}{month}/chaos/{name}")
        payload = smogon._decode_payload(body)
        if reason := info_mismatch(smogon._metagame(name), payload.get("info")):
            raise SystemExit(f"{name} {reason}. Nothing was saved.")
        bodies[f"{smogon._tier_id(name)}.json"] = json.dumps(payload, separators=(",", ":")).encode()
    out.mkdir(parents=True, exist_ok=True)
    for name, body in bodies.items():
        partial = out / f"{name}.part"
        partial.write_bytes(body)
        os.replace(partial, out / name)
        print(f"  {name}")
    print(f"Saved to {out}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--format", help="one format id, from the last month that has it (default: the newest month)")
    fetch(parser.parse_args().format, DEFAULT_OUT)


if __name__ == "__main__":
    main()
