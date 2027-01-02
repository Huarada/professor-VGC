"""Build the player-review set: new public games, never used in development, anonymized (ADR-139).

    python -m scripts.player_review.build [--per-format 4]

Downloads recent public replays into a git-ignored folder, keeps games no development or frozen set uses, one per player
and none by a player of a frozen game, with a winner, no forfeit and at least six turns. Almost every recent player
already appears somewhere in the 1,681 downloaded development games, so only the games themselves are kept apart. The player who lost asks one of
three questions the app suggests (ADR-171). Only the anonymized games are written to the repository; the original ids stay in the ignored folder.
"""

from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path
from typing import Any

import requests

from scripts.battle_log import read_battle
from scripts.coaching_testbench import FRESH_DIR, REPLAY_DIR
from scripts.local_runtime import configure_trust
from scripts.reference_set.build import frozen_numbers
from scripts.testbench_corpus import leaks, private_games

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "replays" / "player-review"
CASES = ROOT / "docs" / "validation" / "player-review" / "cases.json"
FORMATS = ("gen9championsvgc2026regmb", "gen9championsvgc2026regmc")
QUESTIONS = {"turning": "When did the HP advantage shift?", "coach_loser": "Why did I lose?",
             "decisions": "Was the loss a team issue or did I misplay?"}  # as web/src/App.tsx suggests them
_API = "https://replay.pokemonshowdown.com"
_AGENT = "replay-fetch/1.0"  # generic: no project details go to an outside service


def download(format_id: str, count: int, out: Path) -> list[Path]:
    """The ``count`` most recent public replays of ``format_id``, saved in ``out``."""
    out.mkdir(parents=True, exist_ok=True)
    session = requests.Session()
    session.headers["User-Agent"] = _AGENT
    ids: list[str] = []
    before: int | None = None
    while len(ids) < count:
        page = session.get(f"{_API}/search.json", params={"format": format_id, **({"before": before} if before else {})},
                           timeout=20).json()
        if not page:
            break
        ids += [entry["id"] for entry in page if not entry.get("private")]
        before = page[-1]["uploadtime"]
        time.sleep(0.5)
    paths = []
    for replay_id in ids[:count]:
        target = out / f"{replay_id}.json"
        if not target.exists():
            response = session.get(f"{_API}/{replay_id}.json", timeout=20)
            if not response.ok:
                continue
            target.write_text(response.text, encoding="utf-8")
            time.sleep(0.5)
        paths.append(target)
    return paths


def _players(replay: dict[str, Any]) -> set[str]:
    return {str(name).casefold() for name in replay.get("players", [])}


def eligible(paths: list[Path], development: list[Path], frozen: set[str]) -> list[dict[str, Any]]:
    """Games no development or frozen set uses, one per player and none by a frozen game's player, with something to
    coach."""
    used = {path.name for path in development}
    players: set[str] = set()
    for path in development:
        if path.stem.rsplit("-", 1)[-1] in frozen:
            players |= _players(json.loads(path.read_text(encoding="utf-8")))
    kept = []
    for path in paths:
        replay = json.loads(path.read_text(encoding="utf-8"))
        log = str(replay.get("log", ""))
        if (path.name in used or path.stem.rsplit("-", 1)[-1] in frozen or _players(replay) & players
                or "|win|" not in log or "forfeit" in log or "|turn|6" not in log):
            continue
        players |= _players(replay)  # one game per player, so no player dominates the ratings
        kept.append(replay)
    return kept


def loser(log: str) -> str:
    """The player who asks: the one who lost."""
    battle = read_battle(log)
    return next(name for side, name in battle.names.items() if side != battle.winner)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--per-format", type=int, default=8)
    parser.add_argument("--download", type=int, default=300, help="recent replays to fetch per format")
    args = parser.parse_args()
    configure_trust(windows=os.name == "nt")
    # every replay the testbench, reference and benchmark sets were drawn from, and the recorded cases
    development, frozen = sorted([*FRESH_DIR.rglob("*.json"), *REPLAY_DIR.glob("*.json")]), frozen_numbers()
    games: list[dict[str, Any]] = []
    for format_id in FORMATS:
        found = eligible(download(format_id, args.download, RAW / format_id), development, frozen)
        print(f"{format_id}: {len(found)} eligible new games")
        games += found[:args.per_format]
    cases = []
    for index, replay in enumerate(games):
        key = list(QUESTIONS)[index % len(QUESTIONS)]
        case_id = f"pr-{index + 1:02d}-{key}"
        (game,) = private_games([replay], case_id)  # battle lines only: no names, nicknames, numbers, links or times
        if found := leaks([replay], [game]):
            raise SystemExit(f"{case_id} still holds identifying text: {found}")
        cases.append({"id": case_id, "question_key": key, "question": QUESTIONS[key], "player": loser(game["log"]),
                      "game": {"formatid": game["formatid"], "log": game["log"]}})
    CASES.parent.mkdir(parents=True, exist_ok=True)
    CASES.write_text(json.dumps({"version": 2, "cases": cases}, indent=1), encoding="utf-8")
    print(f"{len(cases)} cases written to {CASES.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
