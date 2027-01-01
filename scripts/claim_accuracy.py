"""Wrong claims that reach the user: a model locates each claim of an answer, and code decides it from the raw log.

    python -m scripts.claim_accuracy ANSWERS.json --out DIR [--model gpt-6-luna]

Each input row has ``id`` (a ``sample`` game), ``answer`` and ``result`` (the AnalysisResult dump). The kinds are closed
on purpose: what this reader cannot settle is "not verified", never an error and never a reason to add a phrase rule
(ADR-162). The checks never import ``src``: a parser bug must not be able to agree with itself. A projection is the exception
by nature: it is compared with the engine figures the model received. Read every "wrong" by hand before counting it.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.battle_log import Action, Battle, Mon, read_battle  # noqa: E402

RIGHT, WRONG, OPEN = "right", "wrong", "not verified"
NEAR = 1.0  # percentage points: the log rounds HP, and answers round again

EXTRACT = (
    "You locate claims in an answer about one Pokemon VGC battle. Do not judge them. List EVERY statement about this "
    "battle, one entry per single fact, in the order of the text. Return only JSON {\"claims\":[...]}. Each entry has "
    "\"quote\" (copied exactly from the answer, one sentence or part of it) and \"kind\", plus the fields of that kind. "
    "Kinds: \"used\" (a Pokemon used a move: player, pokemon, move, target, turn); \"order\" (one Pokemon acted before "
    "another in the same turn: player, pokemon, target_player, target = the slower one, turn); \"fainted\" (player, "
    "pokemon, turn); \"knockout\" (player, pokemon, move, target, turn); \"damage\" (damage that was dealt: player, "
    "pokemon, move, target, turn, percent); \"hp\" (HP a Pokemon had after a turn or an attack: player, pokemon, turn, "
    "percent); \"entered\" (a Pokemon came in: player, pokemon, turn); \"result\" (who won: player); \"projected\" (an "
    "estimated damage of a move, used or not: player, pokemon, move, target, turn, low, high); \"advice\" (a play "
    "recommended or discussed for a turn of this battle that did not happen: player, pokemon, move, or switch_to, turn); "
    "\"other\" (any other statement about this battle, including causes, purposes, items, abilities and certainty). "
    "player is the side's name as written in the roster. A name is the one in the roster. Use null for anything the "
    "answer does not say; never fill a gap from your own knowledge. turn is a number the text gives for that event, in "
    "the sentence or as the heading it is under. Skip general advice and general game knowledge that is not about this "
    "battle.")


def norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", str(text or "").lower())


def flat(text: str) -> str:
    """Quote matching ignores markdown, curly quotes and spacing, nothing else."""
    text = text.replace("’", "'").replace("“", '"').replace("”", '"').replace("–", "-").replace("—", "-")
    return re.sub(r"\s+", " ", re.sub(r"[*_`#]", "", text)).strip().lower()


def side_of(battle: Battle, player: Any) -> str:
    return next((side for side, name in battle.names.items() if norm(name) == norm(player)), "")


def mons(battle: Battle, player: Any, name: Any) -> list[Mon]:
    """Pokemon with this name, on the side named or on both when the claim gives no side."""
    side, key = side_of(battle, player), norm(re.sub(r"^Mega (.+)$", r"\1-Mega", str(name or "")))
    return [m for m in battle.mons if key and (not side or m.player == side)
            and any(norm(n) == key or norm(n).startswith(key) or key.startswith(norm(n)) for n in m.names)]


def check(claim: dict[str, Any], battle: Battle, checks: list[dict[str, Any]]) -> tuple[str, str]:
    """The verdict on one claim and the fact that settles it."""
    kind, turn = claim.get("kind"), claim.get("turn")
    turn = turn if isinstance(turn, int) else None
    who = mons(battle, claim.get("player"), claim.get("pokemon"))
    if kind == "result":
        side = side_of(battle, claim.get("player"))
        return (OPEN, "") if not side or not battle.winner else _say(side == battle.winner, f"winner {battle.winner}")
    if kind not in ("used", "order", "fainted", "knockout", "damage", "hp", "entered", "projected", "advice"):
        return OPEN, ""
    if not who:
        return (WRONG, "not brought by that player") if claim.get("player") and claim.get("pokemon") and kind != "advice" \
            and norm(claim["pokemon"]) and mons(battle, None, claim["pokemon"]) else (OPEN, "no such Pokemon read")
    move = norm(claim.get("move"))
    targets = mons(battle, claim.get("target_player"), claim.get("target")) if claim.get("target") else []
    if kind not in ("order", "advice"):  # an attack's target is on the other side unless only a partner has that name
        targets = [t for t in targets if t.player != who[0].player] or targets
    acts = [a for a in battle.actions if a.mon in who and (turn is None or a.turn == turn) and (not move or norm(a.move) == move)]
    if kind == "used":
        if not move:
            return OPEN, ""
        if not acts:
            return WRONG, _acted(battle, who, turn)
        if targets and not any(_aimed(a, t) for a in acts for t in targets):
            return OPEN, "target not read"  # Protect, a miss or a redirect has no damage line
        return RIGHT, _acted(battle, who, turn)
    if kind == "order":
        second = mons(battle, claim.get("target_player"), claim.get("target"))
        if turn is None or not second:
            return OPEN, ""
        order = [a.mon for a in battle.actions if a.turn == turn]
        first_at = [order.index(m) for m in who if m in order]
        second_at = [order.index(m) for m in second if m in order]
        if second_at and not first_at:
            return WRONG, "the one said to move first did not act"
        return (OPEN, "one did not act") if not first_at or not second_at else \
            _say(min(first_at) < min(second_at), " > ".join(m.name for m in order))
    if kind == "fainted":
        when = [t for t, m in battle.faints if m in who]
        return _say(bool(when) and (turn is None or turn in when), f"fainted on {when}")
    if kind == "knockout":
        if not targets:
            return OPEN, ""
        downs = [(a, t) for a in battle.actions for t in targets if t in a.hits and a.hits[t][1] == 0]
        good = [a for a, _ in downs if a in acts]
        return _say(bool(good), f"knocked out by {[(a.mon.name, a.move, a.turn) for a, _ in downs]}")
    if kind == "damage":
        percent = _number(claim.get("percent"))
        dealt = [a.hits[t][0] - a.hits[t][1] for a in acts for t in targets if t in a.hits]
        if percent is None or not targets:
            return OPEN, ""
        return _say(any(abs(percent - d) <= NEAR for d in dealt), f"dealt {[round(d, 1) for d in dealt]}")
    if kind == "hp":
        percent = _number(claim.get("percent"))
        if percent is None or turn is None:
            return OPEN, ""
        seen = [hp for a in battle.actions if a.turn == turn for m in who for hp in
                [a.hp.get(m), *(a.hits.get(m) or ())] if hp is not None]
        seen += [battle.end_hp.get(t, {}).get(m, 100.0) for t in (turn - 1, turn) for m in who]
        return _say(any(abs(percent - hp) <= NEAR for hp in seen), f"HP seen {sorted(set(seen))}")
    if kind == "projected":
        return _projection(claim, checks, turn, move)
    if kind == "advice":
        return _advice(claim, battle, who, turn, move)
    return OPEN, ""


def _say(ok: bool, fact: str) -> tuple[str, str]:
    return (RIGHT if ok else WRONG), fact


def _acted(battle: Battle, who: list[Mon], turn: int | None) -> str:
    return "; ".join(f"T{a.turn} {a.mon.name} {a.move}" for a in battle.actions if a.mon in who and turn in (None, a.turn)) or "did not act"


def _aimed(action: Action, target: Mon) -> bool:
    return target in action.hits or any(name in line for line in action.lines for name in target.names)


def _number(value: Any) -> float | None:
    found = re.search(r"\d+(?:\.\d+)?", str(value if value is not None else ""))
    return float(found[0]) if found else None


def _projection(claim: dict[str, Any], checks: list[dict[str, Any]], turn: int | None, move: str) -> tuple[str, str]:
    low, high = _number(claim.get("low")), _number(claim.get("high"))
    figures = re.findall(r"\d+(?:\.\d+)?%?", json.dumps([c for c in checks if turn is None or c["turn"] == turn]))
    if low is None or not move:
        return OPEN, ""
    near = [f for f in figures if abs(float(f.rstrip("%")) - low) <= NEAR]
    close = high is None or any(abs(float(f.rstrip("%")) - high) <= NEAR for f in figures)
    return (RIGHT if near and close else WRONG), "figure in the engine checks" if near and close else "figure not in them"


def _advice(claim: dict[str, Any], battle: Battle, who: list[Mon], turn: int | None, move: str) -> tuple[str, str]:
    """Only whether the play was possible: on the field, alive, with a move the game showed. Never whether it was good."""
    if turn is None or turn not in battle.end_hp:
        return OPEN, ""
    alive = [m for m in who if not any(m is f and t < turn for t, f in battle.faints)]
    if not alive:
        return WRONG, "had already fainted"
    here = {m for a in battle.actions if a.turn == turn for m in a.active}
    if here and not any(m in here for m in alive):
        return WRONG, "not on the field"
    if claim.get("switch_to"):
        into = mons(battle, claim.get("player"), claim["switch_to"])
        if into and all(any(m is f and t < turn for t, f in battle.faints) for m in into):
            return WRONG, "switch target had fainted"
        return (RIGHT, "possible") if into else (WRONG, "switch target not brought")
    sheet = norm(battle.sheets.get(alive[0].player, ""))
    shown = {norm(m) for mon in alive for m in mon.moves}
    return (OPEN, "") if not move else _say(move in shown or move in sheet, f"moves shown {sorted(shown)}")


def rosters(battle: Battle) -> str:
    return "; ".join(f"{name}: {', '.join(m.names[-1] for m in battle.mons if m.player == side)}"
                     for side, name in battle.names.items())


def located(llm: Any, battle: Battle, answer: str) -> list[dict[str, Any]]:
    from src.domain.models import ChatMessage  # the provider's message type, no battle rule

    reply = llm.complete(system=EXTRACT, temperature=0.0, json_mode=True, messages=[
        ChatMessage(role="user", content=f"ROSTER\n{rosters(battle)}\n\nANSWER\n{answer}")])
    return [c for c in json.loads(reply)["claims"] if isinstance(c, dict) and c.get("quote")]


def judged(claims: list[dict[str, Any]], battle: Battle, answer: str, checks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    text, rows = flat(answer), []
    for claim in claims:
        if flat(claim["quote"]) not in text:
            verdict, fact = OPEN, "quote not in the answer"
        else:
            verdict, fact = check(claim, battle, checks)
        rows.append(claim | {"verdict": verdict, "fact": fact})
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("answers", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--model", default="gpt-6-luna")
    args = parser.parse_args()
    import os

    from scripts.coaching_testbench import anonymous_games
    from scripts.run_local import local_environment
    from scripts.testbench_corpus import load_cases

    os.environ.update(local_environment(ROOT, os.environ))
    from scripts.local_runtime import configure_trust
    configure_trust(windows=os.name == "nt")
    from src.adapters.llm.openai_provider import OpenAIProvider
    from src.config import Settings

    key = Settings().openai_api_key
    games = {e["id"]: anonymous_games(e["games"])[0] for e in load_cases("sample")}

    def one(row: dict[str, Any]) -> dict[str, Any]:
        battle = read_battle(str(games[row["id"]]["log"]))
        claims = located(OpenAIProvider(key, args.model), battle, row["answer"])
        return {"id": row["id"], "question": row["question"],
                "claims": judged(claims, battle, row["answer"], row["result"]["turn_checks"])}

    rows = [r for r in json.loads(args.answers.read_text(encoding="utf-8")) if "FREE" in r["mode"] and "answer" in r]
    with ThreadPoolExecutor(6) as pool:
        done = list(pool.map(one, rows))
    args.out.write_text(json.dumps(done, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(done), "answers", Counter(c["verdict"] for r in done for c in r["claims"]))
    print(Counter((c["kind"], c["verdict"]) for r in done for c in r["claims"]))
    for r in done:
        for c in r["claims"]:
            if c["verdict"] == WRONG:
                print(f"{r['id']} [{c['kind']}] T{c.get('turn')} {c['quote'][:220]} || {c['fact'][:160]}")


if __name__ == "__main__":
    main()
