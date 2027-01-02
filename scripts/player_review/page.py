"""The data the blind rating page shows: each case's question, a readable game, and answers A and B (ADR-139).

    python -m scripts.player_review.page

The page never learns which answer is the product's: the key stays in the git-ignored folder. Each case's link to its
original replay is written to that folder too (``links.json``) and published only with the private page, because a
replay shows the players' names: the repository keeps no link or replay number.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from scripts.player_review.build import CASES, RAW
from scripts.testbench_corpus import private_games

PAGE_DATA = CASES.parent / "page" / "cases.json"
LINKS = RAW / "links.json"
_SLOT = re.compile(r"(p[12])[a-d]?: ([^|]+)")


def readable(log: str) -> dict[str, object]:
    """Teams from the preview and one list of plain lines per turn, read from the battle protocol."""
    names = {"p1": "Player A", "p2": "Player B"}
    teams: dict[str, list[str]] = {"p1": [], "p2": []}
    turns: list[dict[str, object]] = [{"turn": 0, "lines": []}]

    def who(slot: str) -> str:
        found = _SLOT.match(slot)
        return f"{names[found[1]]}'s {found[2].strip()}" if found else slot

    for line in log.splitlines():
        parts = line.split("|")[1:]
        if not parts:
            continue
        tag, args = parts[0], parts[1:]
        source = next((arg[len("[from] "):] for arg in args if arg.startswith("[from] ")), "")
        lines: list[str] = turns[-1]["lines"]  # type: ignore[assignment]
        if tag == "poke" and len(args) >= 2:
            teams[args[0]].append(args[1].split(",")[0])
        elif tag == "turn":
            turns.append({"turn": int(args[0]), "lines": []})
        elif tag in ("switch", "drag") and len(args) >= 3:
            lines.append(f"{who(args[0]).split(chr(39) + 's ')[0]} sends out {args[1].split(',')[0]} ({args[2].split()[0]} HP)")
        elif tag == "move" and len(args) >= 2:
            target = f" into {who(args[2])}" if len(args) > 2 and _SLOT.match(args[2]) and who(args[2]) != who(args[0]) else ""
            lines.append(f"{who(args[0])} used {args[1]}{target}")
        elif tag == "-damage" and len(args) >= 2:
            lines.append(f"  {who(args[0])}: {args[1].split()[0]} HP" + (f" ({source})" if source else ""))
        elif tag == "-heal" and len(args) >= 2:
            lines.append(f"  {who(args[0])} healed to {args[1].split()[0]} HP" + (f" ({source})" if source else ""))
        elif tag == "faint":
            lines.append(f"  {who(args[0])} fainted")
        elif tag in ("-crit", "-miss", "-supereffective", "-resisted", "-immune"):
            text = {"-crit": "critical hit", "-miss": "missed", "-supereffective": "super effective",
                    "-resisted": "resisted", "-immune": "no effect"}[tag]
            lines.append(f"  {text} on {who(args[-1] if tag == '-miss' else args[0])}")
        elif tag in ("-boost", "-unboost") and len(args) >= 3:
            lines.append(f"  {who(args[0])}: {args[1]} {'+' if tag == '-boost' else '-'}{args[2]}")
        elif tag == "-status" and len(args) >= 2:
            lines.append(f"  {who(args[0])} is now {args[1]}")
        elif tag == "-activate" and len(args) >= 2 and "Protect" in args[1]:
            lines.append(f"  {who(args[0])} protected itself")
        elif tag in ("-weather", "-fieldstart", "-sidestart") and args and args[0] != "none":
            lines.append(f"  {(args[1] if tag == '-sidestart' else args[0]).replace('move: ', '')} started")
        elif tag == "cant" and len(args) >= 2:
            lines.append(f"{who(args[0])} could not move ({args[1]})")
        elif tag == "detailschange" and len(args) >= 2:
            lines.append(f"  {who(args[0])} became {args[1].split(',')[0]}")
        elif tag == "win" and args:
            lines.append(f"{args[0]} won")
    return {"teams": {names[side]: mons for side, mons in teams.items()}, "turns": turns}


def replay_links(cases: list[dict[str, object]], raw: Path = RAW) -> dict[str, str]:
    """Each case's original replay URL, found by anonymizing every downloaded replay the same way as the case."""
    by_log: dict[str, str] = {}
    for path in sorted(raw.glob("*/*.json")):
        replay = json.loads(path.read_text(encoding="utf-8"))
        if "log" not in replay or "id" not in replay:
            continue
        for case in cases:
            (game,) = private_games([replay], str(case["id"]))
            by_log.setdefault(game["log"], f"https://replay.pokemonshowdown.com/{replay['id']}")
    return {str(case["id"]): by_log[case["game"]["log"]] for case in cases  # type: ignore[index]
            if case["game"]["log"] in by_log}  # type: ignore[index]


def main() -> None:
    cases = {case["id"]: case for case in json.loads(CASES.read_text(encoding="utf-8"))["cases"]}
    answers = json.loads(CASES.with_name("answers.json").read_text(encoding="utf-8"))["rows"]
    rows = [{"id": row["id"], "question_key": row["question_key"], "question": row["question"], "player": row["player"],
             "format": "Reg M-B" if cases[row["id"]]["game"]["formatid"].endswith("regmb") else "Reg M-C",
             "game": readable(str(cases[row["id"]]["game"]["log"])), "answers": row["answers"], "first": row["first"],
             "identical": row["identical"]} for row in answers]
    PAGE_DATA.parent.mkdir(parents=True, exist_ok=True)
    PAGE_DATA.write_text(json.dumps(rows, separators=(",", ":")), encoding="utf-8")
    links = replay_links(list(cases.values()))
    LINKS.parent.mkdir(parents=True, exist_ok=True)
    LINKS.write_text(json.dumps(links, indent=1), encoding="utf-8")
    print(f"{len(links)} of {len(rows)} replay links (git-ignored): {LINKS}")
    print(f"{len(rows)} cases, {PAGE_DATA.stat().st_size // 1024} KB: {PAGE_DATA}")


if __name__ == "__main__":
    main()
