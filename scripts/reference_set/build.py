"""Select, freeze and check the reference cases (ADR-094).

    python -m scripts.reference_set.build --pool data/replays/cache/reference_pool   # once: selects and freezes
    python -m scripts.reference_set.build --check                                    # the cases still match the manifest
    python -m scripts.reference_set.build --show bo1-123                             # one case's answer key

Selection looks only at logs and metadata, never at a generated answer. No model is called here.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Any, Iterable

from scripts.reference_set.log_facts import game_facts

ROOT = Path(__file__).resolve().parents[2]
REFERENCE = ROOT / "tests" / "fixtures" / "reference"
MANIFEST = REFERENCE / "manifest.json"
SEED = "reference-v1"
FORMATS = ("gen9championsvgc2026regmb", "gen9championsvgc2026regmc")
MIRRORS, OTHERS, SERIES = 8, 7, 4  # per format: BO1 games with and without a mirrored species, BO3 series
MIN_TURNS = 6  # BO1: shorter games have little to coach
BO1_QUESTIONS = ("turning", "coach_loser", "decisions")
_SERIES = re.compile(r"(game-bestof3-[a-z0-9-]+)")
_GAME = re.compile(r"Game (\d)")
_ID = re.compile(r"(\d{6,})")


def number(game: dict[str, Any]) -> str:
    found = _ID.search(str(game["id"]))
    return found[1] if found else str(game["id"])


def digest(value: Any) -> str:
    """SHA-256 of the canonical JSON, so line endings and formatting do not matter."""
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def usable(game: dict[str, Any]) -> bool:
    """A finished game under the official rules whose log names every Pokemon (no forfeit, no Illusion user)."""
    log = str(game.get("log", ""))
    return ("|win|" in log and "forfeit" not in log and "custom rules" not in log and "|replace|" not in log
            and not re.search(r"\|poke\|p[12]\|(?:Zoroark|Zorua)", log) and len(game.get("players", [])) == 2)


def series_key(game: dict[str, Any]) -> tuple[str, int] | None:
    """(series room, game number) from the room's own metadata line; player names never establish a series."""
    line = next((x for x in str(game["log"]).splitlines() if x.startswith("|uhtml|bestof|")), "")
    room, position = _SERIES.search(line), _GAME.search(line)
    return (room[1], int(position[1])) if room and position else None


def complete_series(games: Iterable[dict[str, Any]]) -> list[list[dict[str, Any]]]:
    """Series with consecutive games, open team sheets, usable logs and a player who won exactly two."""
    rooms: dict[str, dict[int, dict[str, Any]]] = {}
    for game in games:
        key = series_key(game)
        if key is not None:
            rooms.setdefault(key[0], {})[key[1]] = game
    found = []
    for numbered in rooms.values():
        ordered = [numbered[position] for position in sorted(numbered)]
        wins = Counter(match[1] for game in ordered if (match := re.search(r"^\|win\|(.+)$", game["log"], re.M)))
        if (sorted(numbered) == list(range(1, len(ordered) + 1)) and max(wins.values(), default=0) == 2
                and len({tuple(sorted(game["players"])) for game in ordered}) == 1
                and all(usable(game) and "|showteam|" in game["log"] for game in ordered)):
            found.append(ordered)
    return found


def has_mirror(game: dict[str, Any]) -> bool:
    brought = game_facts(str(game["log"]))["brought"]
    return bool(set(brought["p1"]) & set(brought["p2"]))


def select(pool: list[dict[str, Any]], used: set[str]) -> list[dict[str, Any]]:
    """The cases, in a fixed pseudo-random order by id. Each player appears in at most one case."""
    fresh = [game for game in pool if number(game) not in used]
    seen: set[str] = set()
    cases: list[dict[str, Any]] = []

    def take(candidates: list[list[dict[str, Any]]], count: int) -> list[list[dict[str, Any]]]:
        chosen: list[list[dict[str, Any]]] = []
        for games in sorted(candidates, key=lambda g: hashlib.sha256(f"{SEED}:{number(g[0])}".encode()).hexdigest()):
            names = {str(name).casefold() for name in games[0]["players"]}
            if len(chosen) < count and not names & seen:
                seen.update(names)
                chosen.append(games)
        if len(chosen) < count:
            raise ValueError(f"The pool has only {len(chosen)} of the {count} cases needed.")
        return chosen

    for format_id in FORMATS:
        for games in take(complete_series(g for g in fresh if g["formatid"] == format_id + "bo3"), SERIES):
            cases.append({"id": f"bo3-{number(games[0])}", "mode": "bo3", "format": games[0]["formatid"],
                          "question": "coach_series", "mirror": any(map(has_mirror, games)), "games": games})
        single = [g for g in fresh if g["formatid"] == format_id and usable(g) and f"|turn|{MIN_TURNS}\n" in g["log"]]
        for mirror, count in ((True, MIRRORS), (False, OTHERS)):
            for games in take([[g] for g in single if has_mirror(g) is mirror], count):
                position = sum(case["mode"] == "bo1" for case in cases)
                cases.append({"id": f"bo1-{number(games[0])}", "mode": "bo1", "format": format_id,
                              "question": BO1_QUESTIONS[position % len(BO1_QUESTIONS)], "mirror": mirror, "games": games})
    return cases


def answer_key(case: dict[str, Any]) -> list[dict[str, Any]]:
    """The independently read facts of each game."""
    return [game_facts(game["log"]) for game in case["games"]]


def load_manifest() -> dict[str, Any]:
    manifest: dict[str, Any] = json.loads(MANIFEST.read_text(encoding="utf-8"))
    return manifest


def load_case(case_id: str) -> dict[str, Any]:
    case: dict[str, Any] = json.loads((REFERENCE / "cases" / f"{case_id}.json").read_text(encoding="utf-8"))
    return case


def frozen_numbers() -> set[str]:
    """Replay numbers of every frozen game: no development run may use them."""
    return {number(game) for entry in load_manifest()["cases"] for game in load_case(entry["id"])["games"]}


def problems() -> list[str]:
    """Ways the stored cases differ from the manifest (empty = still frozen)."""
    manifest = load_manifest()
    found = []
    listed = {entry["id"] for entry in manifest["cases"]}
    stored = {path.stem for path in (REFERENCE / "cases").glob("*.json")}
    found += [f"{case_id}: listed or stored, but not both" for case_id in sorted(listed ^ stored)]
    for entry in manifest["cases"]:
        if entry["id"] not in stored:
            continue
        case = load_case(entry["id"])
        if digest(case) != entry["case_sha256"]:
            found.append(f"{entry['id']}: the case changed")
        if digest(answer_key(case)) != entry["answer_key_sha256"]:
            found.append(f"{entry['id']}: the answer key changed")
    return found


def used_ids() -> set[str]:
    """Replay ids already used: every other cached replay, and every id in tracked fixtures and reports."""
    cache = ROOT / "data" / "replays" / "cache"
    ids = {found[1] for path in cache.rglob("*.json")
           if path.parent.name != "reference_pool" and (found := _ID.search(path.name))}
    for folder in (ROOT / "tests" / "fixtures", ROOT / "docs", ROOT / "scripts"):
        for path in folder.rglob("*"):
            if path.suffix in {".json", ".md", ".html", ".py"} and REFERENCE not in path.parents:
                ids |= set(re.findall(r"\b(\d{10})\b", path.read_text(encoding="utf-8", errors="ignore")))
    return ids


def freeze(pool_dir: Path) -> None:
    from scripts.coaching_testbench import anonymous_games

    if MANIFEST.exists():
        raise SystemExit("The reference set is already frozen. A new selection needs a new version (see ADR-094).")
    pool = [json.loads(path.read_text(encoding="utf-8")) for path in sorted(pool_dir.glob("*.json"))]
    entries = []
    (REFERENCE / "cases").mkdir(parents=True)
    for case in select(pool, used_ids()):
        games = [{key: game[key] for key in ("id", "formatid", "players", "log", "rating") if key in game}
                 for game in case["games"]]
        case = {**case, "games": anonymous_games(games)}
        (REFERENCE / "cases" / f"{case['id']}.json").write_text(json.dumps(case, ensure_ascii=False) + "\n", encoding="utf-8")
        entries.append({**{key: case[key] for key in ("id", "mode", "format", "question", "mirror")},
                        "games": len(games), "case_sha256": digest(case), "answer_key_sha256": digest(answer_key(case))})
    manifest = {"version": 1, "frozen_on": date.today().isoformat(), "seed": SEED, "cases": entries}
    MANIFEST.write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
    print(f"froze {len(entries)} cases, {sum(entry['games'] for entry in entries)} games")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--pool", type=Path, help="folder of downloaded replays to select from")
    action.add_argument("--check", action="store_true")
    action.add_argument("--show", metavar="CASE", help="print one case's answer key")
    args = parser.parse_args()
    if args.pool:
        freeze(args.pool)
    elif args.show:
        print(json.dumps(answer_key(load_case(args.show)), ensure_ascii=False, indent=1))
    else:
        found = problems()
        print("\n".join(found) or "The reference set matches its manifest.")
        sys.exit(bool(found))


if __name__ == "__main__":
    main()
