"""Download Smogon's VGC usage data for running the app locally without Firestore (ADR-160).

    python scripts/fetch_usage_data.py                                       # the newest month
    python scripts/fetch_usage_data.py --format gen9championsvgc2026regmb    # the last month of an older regulation

The app does this by itself when a battle needs a regulation that is not there (ADR-176). Run it to refresh the data each
month. It works from any folder, needs no installed package, saves to the git-ignored ``data/chaos-cache/`` and keeps the
other regulations already there.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_ROOT))  # repo root, for `src` imports

from src.adapters.chaos.smogon_download import download_usage_data
from src.domain.exceptions import ChaosDataError


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--format", help="one format id, from the last month that has it (default: the newest month)")
    format_id = parser.parse_args().format
    out = _ROOT / "data" / "chaos-cache"
    print("Downloading from Smogon, this can take a minute...")
    try:
        saved = download_usage_data(format_id, out)
    except ChaosDataError as exc:
        raise SystemExit(str(exc)) from exc
    print("\n".join([*(f"  {name}" for name in saved), f"Saved to {out}"]))


if __name__ == "__main__":
    main()
