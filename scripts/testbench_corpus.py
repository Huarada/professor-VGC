"""The testbench's real games: selection, anonymization and loading (ADR-102).

    python -m scripts.testbench_corpus --pool data/replays/cache    # build once, from downloaded public replays
    python -m scripts.testbench_corpus --check                      # the stored games still match the manifest

Three groups, never mixed in one rate:
- ``sample``: BO1 games drawn at random per regulation. Forfeits and short games stay in. Only this group gives rates.
- ``hard``: BO1 games picked because they contain a rare situation.
- ``series``: complete BO3 series with open team sheets.

These are development data. The frozen reference games (ADR-094), and every game by one of their players, are left out.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

from scripts.reference_set.build import FORMATS, complete_series, digest, frozen_numbers, number

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "tests" / "fixtures" / "testbench"
MANIFEST = CORPUS / "manifest.json"
SOURCES = ROOT / "data" / "replays" / "cache" / "testbench_sources.json"  # git-ignored: case -> replay numbers
SEED = "testbench-v1"
SAMPLE, PER_SITUATION, SERIES = 80, 5, 15  # sample and series: per regulation
GROUPS = ("sample", "hard", "series")

# What each situation looks like in a raw log. A game can show several.
SITUATIONS: dict[str, str] = {
    "forfeit": r"^\|-message\|.* forfeited\.", "custom_rules": r"custom rules", "illusion": r"^\|replace\|",
    "trick_room": r"^\|-fieldstart\|move: Trick Room", "tailwind": r"^\|-sidestart\|.*Tailwind",
    "terrain": r"^\|-fieldstart\|move: \w+ Terrain", "screens": r"^\|-sidestart\|.*(?:Reflect|Light Screen|Aurora Veil)",
    "redirection": r"^\|move\|[^|]+\|(?:Follow Me|Rage Powder)\|", "wide_guard": r"^\|-singleturn\|.*Wide Guard",
    "quick_guard": r"^\|-singleturn\|.*Quick Guard", "charge_or_recharge": r"^\|-prepare\||^\|-mustrecharge\|",
    "encore": r"^\|-start\|.*Encore", "taunt": r"^\|-start\|.*Taunt", "disable": r"^\|-start\|.*Disable",
    "confusion": r"^\|-start\|.*confusion", "perish_song": r"^\|-start\|.*perish\d",
    "substitute": r"^\|-start\|.*Substitute", "sleep": r"^\|-status\|.*\|slp", "freeze": r"^\|-status\|.*\|frz",
    "ally_switch": r"^\|swap\|", "transform": r"^\|-transform\|", "forced_switch": r"^\|drag\|",
    "skill_swap": r"Skill Swap", "item_swap": r"^\|move\|[^|]+\|(?:Trick|Switcheroo)\|",
    "hazards": r"^\|-sidestart\|.*(?:Spikes|Stealth Rock|Sticky Web)", "destiny_bond": r"Destiny Bond",
    "survived_on_1": r"^\|-(?:enditem\|.*\|Focus (?:Sash|Band)|ability\|.*\|Sturdy)", "disguise": r"ability: Disguise",
    "self_knockout": r"^\|move\|[^|]+\|(?:Explosion|Self-Destruct|Memento|Final Gambit|Misty Explosion|Healing Wish)\|",
    "recoil_knockout": r"^\|-damage\|.*\|0 fnt\|\[from\] (?:Recoil|item: Life Orb)",
    "residual_knockout": r"^\|-damage\|.*\|0 fnt\|\[from\] (?:brn|psn|tox|Sandstorm|Leech Seed)",
    "delayed_hit": r"Future Sight|Doom Desire", "revival": r"Revival Blessing",
    "refused": r"^\|(?:-terastallize\||move\|[^|]+\|Tera |detailschange\|[^|]+\|Terapagos-Terastal)",
}
_COMPILED = {name: re.compile(pattern, re.M) for name, pattern in SITUATIONS.items()}

# The battle protocol the parser reads. Chat, HTML, timers, spectators and real times are never stored.
_KEPT = frozenset((
    "", "player", "teamsize", "gametype", "gen", "tier", "rule", "poke", "teampreview", "showteam", "start", "turn",
    "upkeep", "win", "tie", "move", "switch", "drag", "replace", "swap", "faint", "cant", "detailschange"))
_SOCIAL_MINOR = frozenset(("-hint", "-anim", "-message"))  # kept only when it records a forfeit


def situations(game: dict[str, Any]) -> list[str]:
    log = str(game["log"])
    found = [name for name, pattern in _COMPILED.items() if pattern.search(log)]
    if len(re.findall(r"^\|turn\|", log, re.M)) < 6:
        found.append("short")
    entered = set(re.findall(r"^\|(?:switch|drag)\|(p[12])[a-d]: [^|]+\|([^,|\n]+)", log, re.M))
    if any(("p2", species) in entered for player, species in entered if player == "p1"):
        found.append("mirror")
    return sorted(found)


def _battle_log(log: str, room: str, position: int) -> str:
    """Only battle lines, with no avatar, rating, real time or link to the original room."""
    lines = [f"|t:|{1_700_000_000 + position * 3600}"]
    if room:
        lines.append(f'|uhtml|bestof|<h2><strong>Game {position}</strong> of <a href="/{room}">a best-of-3</a></h2>')
    for line in log.splitlines():
        parts = line.split("|")
        tag = parts[1] if len(parts) > 1 and line.startswith("|") else None
        if tag == "player" and len(parts) > 3 and parts[3]:
            lines.append(f"|player|{parts[2]}|{parts[3]}||")
        elif tag == "raw" and "custom rules" in line:
            rules = re.sub(r"<[^>]+>", " ", "|".join(parts[2:]))
            lines.append("|raw|" + " ".join(rules.split()))
        elif tag is not None and (tag in _KEPT or (tag.startswith("-") and tag not in _SOCIAL_MINOR)
                                  or (tag == "-message" and line.endswith(" forfeited."))):
            lines.append(line)
    return "\n".join(lines)


def private_games(games: list[dict[str, Any]], case_id: str) -> list[dict[str, Any]]:
    """The games without names, nicknames, replay numbers, links, avatars or real times."""
    from scripts.coaching_testbench import anonymous_games

    out = []
    for position, (game, clean) in enumerate(zip(games, anonymous_games(games), strict=True), 1):
        format_id = str(game["formatid"])
        room = f"game-bestof3-{format_id.removesuffix('bo3')}-{case_id.replace('-', '')}" if len(games) > 1 else ""
        out.append({
            "id": f"{format_id}-{case_id}-g{position}", "formatid": format_id, "players": ["Player A", "Player B"],
            "rating": game.get("rating"), "log": _battle_log(str(clean["log"]), room, position)})
    return out


def leaks(games: list[dict[str, Any]], stored: list[dict[str, Any]]) -> list[str]:
    """Identifying text from the originals that is still in the stored games (empty = none found)."""
    from src.domain.names import to_id

    text = json.dumps(stored, ensure_ascii=False).casefold()
    private: set[str] = set()
    for game in games:
        log = str(game["log"])
        names = {str(name) for name in game["players"]} | set(re.findall(r"^\|player\|p[12]\|([^|\n]+)", log, re.M))
        names |= {name.lstrip(" ☆★@+%#*~&!") for name in re.findall(r"^\|(?:j|J|l|L|n|N|c)\|([^|\n]+)", log, re.M)}
        private |= names | {to_id(name) for name in names} | {number(game)}
    private |= set(re.findall(r"\b\d{9,}\b", "\n".join(str(game["log"]) for game in games)))
    words = [word for word in private if len(word.strip()) >= 4]
    return sorted(word for word in words
                  if re.search(rf"(?<![a-z0-9]){re.escape(word.casefold())}(?![a-z0-9])", text))


def _order(games: list[dict[str, Any]]) -> str:
    return hashlib.sha256(f"{SEED}:{number(games[0])}".encode()).hexdigest()


def _names(game: dict[str, Any]) -> set[str]:
    return {str(name).casefold() for name in game["players"]}


def load_pool(pool: Path) -> list[dict[str, Any]]:
    """Every downloaded game except the frozen ones and other games by their players."""
    games: dict[str, dict[str, Any]] = {}
    for path in sorted(pool.rglob("*.json")):
        game = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(game, dict) and game.get("log") and len(game.get("players", [])) == 2:
            games.setdefault(number(game), game)
    frozen = frozen_numbers()
    if missing := frozen - set(games):
        raise SystemExit(f"{len(missing)} frozen games are not in the pool, so their players cannot be left out.")
    players = set().union(*(_names(games[key]) for key in frozen))
    return [game for key, game in games.items() if key not in frozen and not _names(game) & players]


def select(pool: list[dict[str, Any]], used: set[str]) -> list[dict[str, Any]]:
    """The cases, in a fixed pseudo-random order. Each player is in one sample case or series at most. ``hard`` may
    repeat a player, because some situations are too rare otherwise."""
    cases: list[dict[str, Any]] = []
    seen: set[str] = set()
    taken: set[str] = set()

    def add(group: str, games: list[dict[str, Any]], label: str) -> None:
        taken.update(number(game) for game in games)
        seen.update(_names(games[0]))
        found = sorted({name for game in games for name in situations(game)})
        cases.append({"id": label, "group": group, "format": games[0]["formatid"], "situations": found, "games": games})

    for format_id in FORMATS:
        series = [games for games in complete_series(g for g in pool if g["formatid"] == format_id + "bo3")
                  if not used & {number(game) for game in games}]
        picked = 0
        for games in sorted(series, key=_order):
            if picked < SERIES and not _names(games[0]) & seen:
                picked += 1
                add("series", games, f"series-{format_id[-2:]}-{picked:02}")
    for format_id in FORMATS:
        picked = 0
        for game in sorted((g for g in pool if g["formatid"] == format_id), key=lambda g: _order([g])):
            if picked < SAMPLE and "custom rules" not in game["log"] and not _names(game) & seen:
                picked += 1
                add("sample", [game], f"sample-{format_id[-2:]}-{picked:02}")
    singles = sorted((g for g in pool if g["formatid"] in FORMATS),
                     key=lambda g: ("custom rules" in g["log"], _order([g])))  # official rules first
    tagged = {number(game): situations(game) for game in singles}
    covered = Counter(name for case in cases if case["group"] == "sample" for name in case["situations"])
    for name in sorted({tag for tags in tagged.values() for tag in tags}):
        for game in singles:
            if covered[name] >= PER_SITUATION:
                break
            if name in tagged[number(game)] and number(game) not in taken:
                covered.update(tagged[number(game)])
                add("hard", [game], f"hard-{name.replace('_', '-')}-{covered[name]}")
    return cases


def fingerprint(games: list[dict[str, Any]]) -> str:
    """The battle itself (moves and HP lines): equal for the same game, whatever its id or anonymization."""
    lines = [line for game in games for line in str(game["log"]).splitlines()
             if line.startswith(("|move|", "|-damage|", "|-heal|"))]
    return digest([re.sub(r"(p[12][a-d]?): [^|]+", r"\1", line) for line in lines])


def load_manifest() -> dict[str, Any]:
    manifest: dict[str, Any] = json.loads(MANIFEST.read_text(encoding="utf-8"))
    return manifest


def load_cases(group: str | None = None) -> list[dict[str, Any]]:
    """Stored cases, in manifest order."""
    return [json.loads((CORPUS / entry["group"] / f"{entry['id']}.json").read_text(encoding="utf-8"))
            for entry in load_manifest()["cases"] if group in (None, entry["group"])]


def problems() -> list[str]:
    """Ways the stored games differ from the manifest (empty = unchanged)."""
    manifest = load_manifest()
    listed = {f"{entry['group']}/{entry['id']}": entry for entry in manifest["cases"]}
    stored = {f"{path.parent.name}/{path.stem}": path for group in GROUPS for path in (CORPUS / group).glob("*.json")}
    found = [f"{name}: listed or stored, but not both" for name in sorted(set(listed) ^ set(stored))]
    return found + [f"{name}: the case changed" for name in sorted(set(listed) & set(stored))
                    if digest(json.loads(stored[name].read_text(encoding="utf-8"))) != listed[name]["sha256"]]


def build(pool_dir: Path) -> None:
    if MANIFEST.exists():
        raise SystemExit("The corpus already exists. Changing it makes earlier runs incomparable (see ADR-102).")
    used = set()
    for folder in ("series", "replays"):
        for path in (ROOT / "tests" / "fixtures" / folder).glob("*.json"):
            used |= set(re.findall(r"\b\d{10}\b", path.read_text(encoding="utf-8")))
    entries, sources = [], {}
    cases = select(load_pool(pool_dir), used)
    stored_cases = []
    for case in cases:
        stored = {**case, "games": private_games(case["games"], case["id"])}
        if found := leaks(case["games"], stored["games"]):
            raise SystemExit(f"{case['id']}: {len(found)} private strings would be stored. Nothing was written.")
        sources[case["id"]] = [number(game) for game in case["games"]]
        stored_cases.append(stored)
        entries.append({"id": case["id"], "group": case["group"], "format": case["format"], "games": len(case["games"]),
                        "situations": case["situations"], "sha256": digest(stored)})
    for stored in stored_cases:
        target = CORPUS / stored["group"] / f"{stored['id']}.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(stored, ensure_ascii=False) + "\n", encoding="utf-8")
    MANIFEST.write_text(json.dumps({"version": 1, "seed": SEED, "cases": entries}, indent=1) + "\n", encoding="utf-8")
    SOURCES.write_text(json.dumps(sources, indent=1) + "\n", encoding="utf-8")
    print(Counter(entry["group"] for entry in entries), sum(entry["games"] for entry in entries), "games")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--pool", type=Path, help="folder of downloaded replays, read with its subfolders")
    action.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.pool:
        build(args.pool)
        return
    found = problems()
    print("\n".join(found) or "The testbench games match their manifest.")
    sys.exit(bool(found))


if __name__ == "__main__":
    main()
