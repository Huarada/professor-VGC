"""Coaching-quality testbench for BO1 and BO3 answers, driven by the OpenAI API (any provider works).

    python -m scripts.coaching_testbench --provider openai --out docs/validation/coaching

    python -m scripts.coaching_testbench --corpus sample --limit 85   # the anonymized real games (ADR-102)

Every case is a full pipeline pass over a recorded replay or series (real calculator, real Chaos tiers from
``data/chaos-cache``, the configured orchestrator), and every answer is stored verbatim in a Markdown report. Code-written
BO1 reviews are scored by ``review_testbench``. Answers written by the model (BO1 free text and BO3) are scored two ways,
so two runs (a prompt change, another model) can be compared side by side:

- deterministic checks, no model involved: contradictions with the log (wrong side, a faint on the wrong turn),
  damage claims verified against the damage the raw log shows (the log-grounded benchmark's extractor and verifier),
  percentages that appear nowhere in the evidence, expected structure, turning-point coverage, warnings and fallbacks;
- a rubric judge (one model call, temperature 0): grounded, actionable, specific, consistent, honest about
  uncertainty, 1-5 each. The judge is subjective and a small model is a weak judge: read the deterministic columns first.

Real player names are replaced by "Player A/B" before anything is written to disk.
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import re
import statistics
import subprocess
import sys
import time
from dataclasses import dataclass, replace
from datetime import date
from pathlib import Path
from typing import TYPE_CHECKING, Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

if TYPE_CHECKING:
    from scripts.review_selection import Asked

SERIES_DIR = ROOT / "tests" / "fixtures" / "series"
REPLAY_DIR = ROOT / "tests" / "fixtures" / "replays"
CHAOS_CACHE = ROOT / "data" / "chaos-cache"
FRESH_DIR = ROOT / "data" / "replays" / "cache"  # git-ignored; filled by replay_corpus

QUESTIONS = {
    "turning": "What was the turning point of this game and what should the loser have done differently?",
    "coach_loser": (
        "Coach the losing player: what should they change in their leads, their moves and their use of Protect and "
        "speed control to win this matchup next time? Ground every recommendation in this game."),
    "decisions": (
        "Which decisions by each player were the best and the worst, and why? Include targeting and Protect choices."),
    "coach_series": (
        "Coach both players after this series: what should each change in their leads, bring-four choices and move "
        "choices next time? Ground every recommendation in the games and say what the replays do not show."),
    "spread": (
        "Analyze the original Champions stat-point spreads for both players across this BO3. Use only the public "
        "teamsheets, recorded battle events and verified damage calculations. For each Pokemon report the compatible "
        "native stat-point interval for HP, Atk, Def, SpA, SpD and Spe, and distinguish narrowed intervals from "
        "unresolved ones. State clearly when the replay does not contain enough information."),
}
SECTIONS = ("result", "turning point", "decisions", "what to change")
RUBRIC = ("grounded", "actionable", "specific", "consistent", "honest")


_ANSWERED_AS = {"bo1_review": "review", "bo1_lookup": "lookup"}  # ExplanationMode -> Case.kind


@dataclass(frozen=True)
class Case:
    id: str
    mode: str  # "bo1" | "bo3"
    question: str
    games: list[dict[str, Any]]
    source: str
    asked: Asked | None = None  # corpus BO1 cases: the question filled in for this game
    group: str = ""  # corpus group: its rates are never mixed with another group's

    @property
    def kind(self) -> str:
        """How the question should be answered: a code-written review or lookup, or text by the model."""
        return self.asked.question.kind if self.asked is not None else "text"


def corpus_cases(group: str, limit: int = 0) -> list[Case]:
    """The stored real games (ADR-102). BO1 questions rotate. A question its game cannot answer moves to the next one.
    Games the product must refuse are left out: the corpus tests check them, without a model."""
    from scripts.battle_log import read_battle
    from scripts.review_selection import QUESTIONS as BO1_QUESTIONS
    from scripts.review_selection import ask
    from scripts.testbench_corpus import load_cases

    cases: list[Case] = []
    for index, entry in enumerate(load_cases(group)):
        if "refused" in entry["situations"]:
            continue
        source = f"anonymized public {'series' if group == 'series' else 'game'}, {', '.join(entry['situations']) or 'no tag'}"
        if group == "series":
            key = ("coach_series", "spread")[index % 2]
            cases.append(Case(f"bo3-{entry['id']}-{key}", "bo3", key, entry["games"], source, group=group))
            continue
        battle = read_battle(entry["games"][0]["log"])
        rotated = [BO1_QUESTIONS[(index + shift) % len(BO1_QUESTIONS)] for shift in range(len(BO1_QUESTIONS))]
        asked = next(found for question in rotated if (found := ask(question, battle)) is not None)
        cases.append(Case(f"bo1-{entry['id']}-{asked.question.key}", "bo1", asked.question.key, entry["games"], source,
                          asked, group))
    return cases[:limit or None]


def reference_cases() -> list[Case]:
    """The frozen reference cases (ADR-094), each with its registered question. Run them only for a registered final
    measurement (tests/fixtures/reference/README.md): reading their answers turns them into development data."""
    from scripts.battle_log import read_battle
    from scripts.reference_set.build import load_case, load_manifest
    from scripts.review_selection import BY_KEY, ask

    cases: list[Case] = []
    for entry in load_manifest()["cases"]:
        stored = load_case(entry["id"])
        games = anonymous_games(list(stored["games"]))
        asked = ask(BY_KEY[entry["question"]], read_battle(str(games[0]["log"]))) if entry["mode"] == "bo1" else None
        cases.append(Case(f"{entry['id']}-{entry['question']}", entry["mode"], entry["question"], games,
                          "frozen reference case", asked, "reference"))
    return cases


def _series_games(series_id: str) -> list[dict[str, Any]]:
    path = SERIES_DIR / f"bo3-public-showteam-{series_id}.json"
    if not path.exists():
        path = SERIES_DIR / f"bo3-public-{series_id}.json"
    return list(json.loads(path.read_text(encoding="utf-8"))["games"])


def group(row_or_id: dict[str, Any] | str) -> str:
    """Rows of different groups are never mixed in one rate: simulated games play at random, and the corpus groups
    (ADR-102) were chosen in different ways. Reviews written by code and answers written by the model also differ."""
    if isinstance(row_or_id, dict) and row_or_id.get("group"):
        return f"{row_or_id['group']}-{row_or_id['kind']}"
    ident = row_or_id if isinstance(row_or_id, str) else row_or_id["id"]
    return "bo1-sim" if ident.startswith("bo1sim-") else ident[:3]


def build_cases(*, quick: bool = False, sim_dir: Path | None = None, sim_games: int = 0) -> list[Case]:
    cases: list[Case] = []
    recorded = sorted(REPLAY_DIR.glob("*.json"))
    for path in recorded[: 1 if quick else None]:
        replay = json.loads(path.read_text(encoding="utf-8"))
        for key in ("turning", "coach_loser", "decisions"):
            cases.append(Case(f"bo1-{path.stem[-10:]}-{key}", "bo1", key, [replay], f"recorded replay {path.stem}"))
    for series_id in ("2698400388", "2702301708", "2712545359")[: 1 if quick else None]:
        game = _series_games(series_id)[0]
        cases.append(Case(f"bo1-m-c-{series_id}-coach_loser", "bo1", "coach_loser", [game],
                          f"game 1 of public series {series_id} (Reg M-C)"))
    series = [("2709311277", ("coach_series", "spread"))] + [(s, ("coach_series",)) for s in
                                                              ("2698400388", "2702301708", "2712545359")]
    for series_id, keys in series[: 1 if quick else None]:
        games = _series_games(series_id)
        for key in keys:
            cases.append(Case(f"bo3-{series_id}-{key}", "bo3", key, games, f"public series {series_id}"))
    if sim_dir is not None and sim_games:
        from scripts.bo1_engine_sweep import load_games

        keys = ("turning", "coach_loser", "decisions")
        for index, (game_id, game) in enumerate(load_games(sim_dir, sim_games)):
            key = keys[index % len(keys)]
            cases.append(Case(f"bo1sim-{game_id}-{key}", "bo1", key, [game], f"simulated game {game_id} (random moves)"))
    return cases


def fresh_cases(count: int, cache_dir: Path = FRESH_DIR) -> list[Case]:
    """Public replays no recorded or frozen reference case (ADR-094) uses, one question each (rotating): few enough for a person to review all of them.

    Forfeits and games under 6 turns are skipped, as they have little to coach. The picks are spread over the cache and
    depend only on its content.
    """
    from scripts.reference_set.build import frozen_numbers

    used = {path.name for path in REPLAY_DIR.glob("*.json")}
    frozen = frozen_numbers()
    eligible: list[tuple[str, dict[str, Any]]] = []
    for path in sorted(cache_dir.glob("*.json")):
        if path.name in used or path.stem.rsplit("-", 1)[-1] in frozen:
            continue
        replay = json.loads(path.read_text(encoding="utf-8"))
        log = str(replay.get("log", ""))
        if "|win|" in log and "forfeit" not in log and "|turn|6" in log:
            eligible.append((path.stem, replay))
    keys = ("turning", "coach_loser", "decisions")
    step = max(1, len(eligible) // count) if count else 1
    return [Case(f"bo1-fresh-{stem.rsplit('-', 1)[-1]}-{keys[i % 3]}", "bo1", keys[i % 3], [replay], f"public replay {stem}")
            for i, (stem, replay) in enumerate(eligible[::step][:count])]


# ---- deterministic checks (pure, unit-tested) ------------------------------------------------------------------

_PERCENT = re.compile(r"\d+(?:\.\d+)?%")
_ADVICE = re.compile(r"\b(?:should|consider|try|avoid|instead|could have|ought|needs? to|recommend)\b", re.I)


_HEADING = re.compile(r"\s*(?:#|\*\*|\d+[.)]\s*\*{0,2})")


def sections_present(answer: str) -> list[str]:
    heads = [re.sub(r"[^a-z ]", "", line).strip() for line in answer.lower().splitlines() if _HEADING.match(line)]
    heads = ["turning point" if head == "hp advantage shift" else head for head in heads]  # a code-written review's title (ADR-168)
    return [name for name in SECTIONS if any(name in head for head in heads)]


def figures_outside_evidence(answer: str, evidence_text: str) -> list[str]:
    return sorted({p for p in _PERCENT.findall(answer) if p not in evidence_text})


def advice_sentences(answer: str) -> int:
    return sum(bool(_ADVICE.search(part)) for part in re.split(r"(?<=[.!?])\s+|\n+", answer))


def presents_turning_point(answer: str, turn: int | None, species: list[str]) -> bool | None:
    """True when a sentence calling something the turning point names the engine's turn, False when such sentences
    name only other turns, None when the answer makes no such claim (or there is no engine turn)."""
    from src.services.turning_claim import claimed_turning_turns

    claims = claimed_turning_turns(answer.replace("### HP advantage shift", "### Turning point"), species)
    if turn is None or not claims:
        return None
    return any(turn in named for named in claims)


def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    done = [r for r in rows if "error" not in r]
    claims = [c for r in done for c in r["damage_claims"]]
    correct = sum(c["verdict"] == "correct" for c in claims)
    judged = sum(c["verdict"] in ("correct", "incorrect", "not_in_log") for c in claims)
    scores = [r["judge"] for r in done if r.get("judge")]
    sash = [r["sash_check"] for r in done if r.get("sash_check")]
    return {
        "sash_contradicted": f"{sum(check['contradicted'] for check in sash)}/{len(sash)}" if sash else None,
        "answers": len(rows), "errors": len(rows) - len(done),
        "seconds_mean": round(statistics.mean(r["seconds"] for r in done), 1) if done else None,
        "with_contradiction": sum(bool(r["contradictions"]) for r in done),
        "damage_claims_correct": f"{correct}/{judged}",
        "with_unsupported_figures": sum(bool(r["figures_outside_evidence"]) for r in done),
        "warnings": sum(len(r["warnings"]) for r in done),
        "judge_mean": {k: round(statistics.mean(s[k] for s in scores), 2) for k in RUBRIC} if scores else None,
    }


# ---- model-backed pieces ---------------------------------------------------------------------------------------

JUDGE_SYSTEM = (
    "You grade one Pokemon VGC coaching answer against the battle evidence it was given. Score each criterion from 1 "
    "(poor) to 5 (excellent), strictly: grounded = every claim traceable to the evidence, nothing invented; actionable "
    "= concrete changes the player can apply next time; specific = names turns, moves and Pokemon; consistent = no "
    "contradiction with the log (sides, turns, faints, who moved first) or with the engine's turning point when the "
    "evidence includes one (it is computed, not an opinion: grade the answer against it; an answer need not discuss the turning point unless the question asks), or by writing HP that REMAINED as damage dealt; honest = states what the "
    "evidence cannot show. USAGE DATA and TOOL RESULTS are evidence too. Engine damage for another situation can differ "
    "from the damage in the log. Return only JSON: {\"grounded\":n,\"actionable\":n,\"specific\":n,\"consistent\":n,"
    "\"honest\":n,\"issues\":[up to three short strings]}.")


def usage_evidence(meta_context: Any) -> str:
    """The usage data the model was given. Without it, the judge calls correct usage figures invented."""
    lines = []
    for tier, stats in (("highest tier", meta_context.pokemon_stats), ("this game's tier", meta_context.current_tier_stats)):
        for name, summary in stats.items():
            shown = [f"{field} " + ", ".join(f"{key} {value:g}" for key, value in getattr(summary, f"top_{field}").items())
                     for field in ("items", "abilities", "moves") if getattr(summary, f"top_{field}")]
            lines.append(f"{name} ({tier}): " + "; ".join(shown))
    return "\n".join(lines)


def judge(
    llm: Any, question: str, answer: str, evidence: str, *, usage: str = "", tools: str = "",
) -> dict[str, Any] | None:
    from src.domain.models import ChatMessage

    body = f"QUESTION:\n{question}\n\n"
    for title, text in (("USAGE DATA", usage[:12000]), ("TOOL RESULTS", tools[:4000])):
        if text:
            body += f"{title}:\n{text}\n\n"
    body += f"EVIDENCE (battle log summary):\n{evidence[:30000]}\n\nANSWER TO GRADE:\n{answer}"
    try:
        raw = llm.complete(system=JUDGE_SYSTEM, messages=[ChatMessage(role="user", content=body)],
                           temperature=0.0, json_mode=True)
        data = json.loads(raw)
        return {**{k: int(data[k]) for k in RUBRIC}, "issues": [str(i) for i in data.get("issues", [])][:3]}
    except Exception as exc:  # noqa: BLE001 - a failed judge call must not hide the answer
        print(f"   judge failed: {type(exc).__name__}", flush=True)
        return None


class _Rejections(logging.Handler):
    """Collects the BO3 narrative-validation rejections the pipeline logs while a case runs."""

    def __init__(self) -> None:
        super().__init__(logging.WARNING)
        self.reasons: list[str] = []

    def emit(self, record: logging.LogRecord) -> None:
        text = record.getMessage()
        if "narrative validation attempt" in text:
            self.reasons.append(text.split("rejected: ", 1)[-1][:160])


_SOCIAL_LINE = re.compile(r"\|(?:j|J|l|L|n|N|c|c:|chat)\|")
_ENTERS = re.compile(r"^\|(?:switch|drag|replace)\|(p[12])[a-d]: ([^|\n]+)\|([^,|\n]+)", re.M)
_POKEMON_REF = re.compile(r"(?<=[| ])(p[12])([a-d]?): ([^|\n]+)")


def _without_nicknames(log: str) -> str:
    """Every nickname in a Pokemon reference ("p1a: Nick") replaced by the species it first entered the field as."""
    species: dict[tuple[str, str], str] = {}
    for player, nick, name in _ENTERS.findall(log):
        if (player, nick) not in species:
            taken = {label for (owner, _), label in species.items() if owner == player}
            default = name == nick or name.startswith(nick + "-")  # no nickname: "Rotom" for Rotom-Wash
            species[(player, nick)] = nick if default else name if name not in taken else f"{name} ({len(species)})"
    return _POKEMON_REF.sub(lambda ref: f"{ref[1]}{ref[2]}: {species.get((ref[1], ref[3]), ref[3])}", log)


def anonymous_games(games: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The games with the players' names replaced by "Player A"/"Player B" BEFORE analysis, so neither the model nor the
    report ever sees them (the model once rewrote a name in a spelling the later replacement missed). Strings are
    rewritten decoded: in JSON text a name after a line break follows the letter of "\n" and would be missed. Each
    player's id (lowercase, no spaces) is replaced too, and social lines are dropped: a rename line carries the old id
    and join/leave/chat lines name spectators; the parser reads none of them. Pokemon nicknames become species first,
    because a nickname can contain a player's name."""
    from src.domain.names import to_id

    names = [str(p) for p in games[0].get("players", []) if str(p)]
    labelled = [(name, f"Player {'AB'[index] if index < 2 else index + 1}") for index, name in enumerate(names)]
    labelled += [(to_id(name), label) for name, label in list(labelled) if len(to_id(name)) >= 3]
    patterns = [(re.compile(rf"(?<![A-Za-z0-9]){re.escape(name)}(?![A-Za-z0-9])", re.I), label)
                for name, label in sorted(labelled, key=lambda pair: -len(pair[0]))]  # longest first

    def scrub(value: Any) -> Any:
        if isinstance(value, str):
            if "\n" in value:
                value = "\n".join(line for line in value.split("\n") if not _SOCIAL_LINE.match(line))
                value = _without_nicknames(value)
            for pattern, label in patterns:
                value = pattern.sub(label, value)
            return value
        if isinstance(value, list):
            return [scrub(item) for item in value]
        if isinstance(value, dict):
            return {key: scrub(item) for key, item in value.items()}
        return value

    return [scrub(game) for game in games]


def series_audits(games: list[dict[str, Any]], per_game: list[Any], reviews: list[dict[str, Any]]) -> dict[str, Any]:
    """Every fact the series summary and each game review can print, checked against the logs (ADR-114)."""
    from scripts.review_audit import audit_review
    from scripts.series_audit import audit_series

    logs = [str(game["log"]) for game in games]
    series = next((record["catalog"] for record in reviews if record["catalog"].get("series")), None)
    audits = [audit_review(log, game.review_catalog.model_dump(mode="json"))
              for log, game in zip(logs, per_game) if game.review_catalog is not None]
    if series is not None:
        audits.append(audit_series(logs, series))
    return {"checks": sum(sum(audit.checked.values()) for audit in audits),
            "problems": [problem for audit in audits for problem in audit.problems],
            "unread": [entry for audit in audits for entry in audit.unread], "summary_catalog": series is not None,
            "series_facts": len(series["facts"]) if series else 0}


def run_case(case: Case, container: Any, judge_llm: Any, claim_llm: Any, args: argparse.Namespace) -> dict[str, Any]:
    from scripts.bo3_depth_benchmark import score_game
    from scripts.faithfulness_benchmark.observed_damage import extract_observed_hits
    from scripts.faithfulness_benchmark.tolerance import ToleranceBand
    from src.adapters.parsers.showdown_parser import ShowdownReplayParser
    from src.domain.models import AnalysisRequest
    from src.domain.series import Bo3AnalysisRequest
    from src.services.answer_checks import advice_issues
    from src.services.answer_checks import narration_issues
    from src.services.side_attribution import owners_by_species
    from scripts.battle_log import read_battle
    from scripts.lookup_audit import audit_lookup
    from scripts.review_selection import BY_KEY, ask, sash_reference
    from scripts.review_testbench import (check_sash_claim, judge_against_baseline, judge_selection, recorded_reviews,
                                          score_review, shown_ids)

    question = case.asked.text if case.asked else QUESTIONS[case.question]
    if not case.group:  # corpus games are stored anonymized
        case = replace(case, games=anonymous_games(case.games))
    if case.mode == "bo1" and case.asked is None:
        case = replace(case, asked=ask(BY_KEY[case.question], read_battle(str(case.games[0]["log"]))))
    rejections = _Rejections()
    logging.getLogger().addHandler(rejections)
    start = time.monotonic()
    if case.mode == "bo1":
        with recorded_reviews() as reviews:
            result: Any = container.build_pipeline(args.provider, args.orchestrator).analyze(
                AnalysisRequest(session_id=case.id, replay_json=case.games[0], question=question, provider=args.provider))
        answer, per_game = result.answer, [result]
        warnings = list(result.regulation_warnings)
        turning = result.turning_point.turn if result.turning_point is not None else None
        evidence = result.battle_result
        if result.turning_point is not None:
            evidence += ("\n\nENGINE TURNING POINT (computed from the logged HP and faints: the earliest turn after which the "
                         "winner stayed at least half a Pokemon's worth of HP ahead until the end): "
                         + result.turning_point.summary + f" Turn {result.turning_point.turn}.")
    else:
        with recorded_reviews() as reviews:
            result = container.build_bo3_pipeline(args.provider, args.orchestrator, thinking_level="low").analyze(
                Bo3AnalysisRequest(session_id=case.id, games=list(case.games), question=question, provider=args.provider))
        answer, per_game = result.answer, list(result.games)
        warnings = [w for g in per_game for w in g.regulation_warnings]
        turning = None
        evidence = "\n\n".join(f"GAME {i + 1}\n{g.battle_result}" for i, g in enumerate(per_game))
    seconds = round(time.monotonic() - start, 1)
    logging.getLogger().removeHandler(rejections)

    row: dict[str, Any] = {
        "players": [str(p) for p in case.games[0].get("players", [])], "group": case.group, "kind": case.kind,
        "id": case.id, "mode": case.mode, "question_key": case.question, "question": question, "source": case.source,
        "seconds": seconds, "chars": len(answer), "answer": answer, "warnings": warnings,
        "answered_as": _ANSWERED_AS.get(result.mode, "text") if case.mode == "bo1" else "review",  # BO3: ADR-112/114
        "turning_point_turn": turning,
        # Model calls by stage: tokens, time, attempts; never content (ADR-127).
        "llm_usage": [call.model_dump(mode="json") for game in per_game for call in game.llm_usage]
        + ([call.model_dump(mode="json") for call in result.summary_llm_usage] if case.mode == "bo3" else []),
        "turning_point": result.turning_point.model_dump(mode="json") if case.mode == "bo1" and result.turning_point else None,
        "replays": [replay_entry(case, i, game, analysis.battle_result)
                    for i, (game, analysis) in enumerate(zip(case.games, per_game))],
    }
    if row["answered_as"] != "text":  # written by code: there is no model prose to check
        row |= {"game_answers": [], "sections": None, "presents_turning_point": None, "contradictions": [],
                "advice_sentences": advice_sentences(answer), "damage_claims": [], "figures_outside_evidence": [],
                "validation_rejections": [], "fallback_notice": False, "judge": None}
        if row["answered_as"] == "lookup" and case.asked is not None and case.asked.question.kind == "lookup":
            audit = audit_lookup(case.asked, read_battle(str(case.games[0]["log"])), answer, Path(args.chaos),
                                 str(case.games[0]["formatid"]))
            row["lookup"] = {"checks": sum(audit.checked.values()), "problems": audit.problems, "unread": audit.unread}
        elif case.mode == "bo3":
            row["game_answers"] = [game.answer for game in per_game]
            row["series_audit"] = series_audits(case.games, per_game, reviews)
            series = next((record["catalog"] for record in reviews if record["catalog"].get("series")), None)
            if series is not None and not args.no_judge:
                shown = shown_ids(series, answer)
                row["selection_judge"] = judge_selection(judge_llm, case.id, question, series, shown)
                row["baseline_judge"] = judge_against_baseline(judge_llm, question, series, shown)
        elif reviews and case.asked is not None:
            catalog = reviews[0]["catalog"]
            row["review"] = score_review(case.asked, str(case.games[0]["log"]), reviews[0], answer)
            row["selection_judge"] = None if args.no_judge else judge_selection(
                judge_llm, case.id, question, catalog, row["review"]["shown"])
            row["baseline_judge"] = None if args.no_judge else judge_against_baseline(
                judge_llm, question, catalog, row["review"]["shown"])
        return row

    parser = ShowdownReplayParser()
    band = ToleranceBand(relative=0.05)
    species = list(owners_by_species(parser.parse(case.games[0])))
    contradictions: list[str] = []
    claims: list[dict[str, Any]] = []
    for game, analysis in zip(case.games, per_game):
        state = parser.parse(game)
        contradictions += narration_issues(analysis.answer, state, turning_point=False)
        contradictions += advice_issues(analysis.answer, state, analysis.turn_checks)
        if case.mode == "bo3":  # BO1 free text is about other situations, whose damage the log cannot confirm
            claims += score_game(claim_llm, game, analysis, extract_observed_hits(str(game["log"])), band)
    sash = sash_reference(case.asked, read_battle(str(case.games[0]["log"]))) if case.asked else None
    evidence_text = result.model_dump_json()
    texts = [answer] + [g.answer for g in per_game]
    return row | {
        "game_answers": [g.answer for g in per_game] if case.mode == "bo3" else [],
        "sections": sections_present(answer) if case.mode == "bo1" else None,
        "presents_turning_point": presents_turning_point(answer, turning, species),
        "advice_sentences": advice_sentences(answer),
        "contradictions": contradictions, "damage_claims": claims,
        "figures_outside_evidence": figures_outside_evidence(" ".join(texts), evidence_text),
        "validation_rejections": rejections.reasons,
        "fallback_notice": "did not pass evidence validation" in answer.lower(),
        "judge": None if args.no_judge else judge(
            judge_llm, question, answer, evidence,
            usage=usage_evidence(result.meta_context) if case.mode == "bo1" else "",
            tools="\n".join(f"{call.tool} {call.arguments}: {call.summary}" for call in result.agent_tool_calls)
            if case.mode == "bo1" else ""),
        "sash_reference": sash[1] if sash else None,
        "sash_check": check_sash_claim(judge_llm, f"{case.asked.loser}'s {case.asked.pokemon}", answer, sash[0])
        if sash and case.asked and not args.no_judge else None,
    }


# ---- report ----------------------------------------------------------------------------------------------------

def render(report: dict[str, Any]) -> str:
    from scripts.review_testbench import render_reviews

    out = [f"# Coaching testbench: {report['provider']} / {report['model']}", "",
           f"- date: {report['date']}", f"- commit: {report['commit']}", f"- orchestrator: {report['orchestrator']}", f"- grader (judge and claim extractor): {report['grader']}",
           f"- cases: {len(report['rows'])}", "",
           "Deterministic columns come first; the judge scores are subjective (one grader-model call per answer).", ""]
    for mode in sorted({group(r) for r in report["rows"]}):
        rows = [r for r in report["rows"] if group(r) == mode]
        s = summarize(rows)
        if any(r.get("lookup") for r in rows):
            found = [r["lookup"] for r in rows if r.get("lookup")]
            wrong = sum("error" not in r and r["answered_as"] != r["kind"] for r in rows)
            out += [f"## {mode.upper()} summary", "",
                    f"{s['answers']} answers, {s['errors']} errors, {s['seconds_mean']} s on average. Code-written lookups: "
                    f"{len(found)}. Answers in the wrong mode: {wrong}.", "",
                    f"- **Checked against the log and usage files:** {sum(entry['checks'] for entry in found)} checks, "
                    f"{sum(len(entry['problems']) for entry in found)} problems, {sum(len(entry['unread']) for entry in found)} "
                    "answers the audit could not read.", ""]
            continue
        if any(r.get("review") for r in rows):
            out += [f"## {mode.upper()} summary", "",
                    f"{s['answers']} answers, {s['errors']} errors, {s['seconds_mean']} s on average", "", *render_reviews(rows)]
            continue
        out += [f"## {mode.upper()} summary", "",
                "| answers | errors | mean s | contradictions | damage claims correct | unsupported figures | warnings |",
                "|---|---|---|---|---|---|---|",
                f"| {s['answers']} | {s['errors']} | {s['seconds_mean']} | {s['with_contradiction']} answers | "
                f"{s['damage_claims_correct']} | {s['with_unsupported_figures']} answers | {s['warnings']} |", ""]
        if s["judge_mean"]:
            out += ["Judge mean (1-5): " + ", ".join(f"{k} {v}" for k, v in s["judge_mean"].items()), ""]
        if s["sash_contradicted"]:
            unverified = sum(r.get("sash_check", {}).get("says") == "unverified" for r in rows if r.get("sash_check"))
            out += [f"Focus Sash answers that claim a benefit the log rules out: {s['sash_contradicted']} "
                    f"({unverified} unverified, counted as not contradicted)", ""]
        out += ["| case | s | sections | turning point | contradictions | claims | figures outside evidence | rejections | judge |",
                "|---|---|---|---|---|---|---|---|---|"]
        for r in rows:
            if "error" in r:
                out.append(f"| {r['id']} | | | | | | | | ERROR {r['error'][:80]} |")
                continue
            claims = r["damage_claims"]
            good = sum(c["verdict"] == "correct" for c in claims)
            j = r["judge"]
            scores = " ".join(str(j[k]) for k in RUBRIC) if j else "-"
            sections = "-" if r["sections"] is None else f"{len(r['sections'])}/4"
            turning = "-" if r["presents_turning_point"] is None else str(r["presents_turning_point"])
            out.append(f"| {r['id']} | {r['seconds']} | {sections} | {turning} | {len(r['contradictions'])} | "
                       f"{good}/{len(claims)} | {len(r['figures_outside_evidence'])} | {len(r['validation_rejections'])} | {scores} |")
        out.append("")
    out += ["## Answers", ""]
    for r in report["rows"]:
        out += [f"### {r['id']}", ""]
        if "error" in r:
            out += [f"Error: {r['error']}", ""]
            continue
        if r.get("lookup"):
            out += [f"Source: {r['source']}. Question: {r['question']}", "",
                    f"Lookup checks: {r['lookup']['checks']}, problems {r['lookup']['problems'] or 'none'}, "
                    f"unread {len(r['lookup']['unread'])}.", "",
                    *(f"> {line}" if line else ">" for line in r["answer"].splitlines()), ""]
            continue
        if r.get("review"):
            review = r["review"]
            missed = [need for need, met in review["needs"].items() if not met["answer"]]
            out += [f"Source: {r['source']}. Question: {r['question'] or '(empty: general review)'}", "",
                    f"Facts: {review['facts']}, problems {review['fact_problems'] or 'none'}, unread "
                    f"{review['unread_facts'] or 'none'}. Shown: {review['shown']}. Needs missed: {missed or 'none'}. "
                    f"Selection judge: {r.get('selection_judge') or 'not run'}.", "",
                    *(f"> {line}" if line else ">" for line in r["answer"].splitlines()), ""]
            continue
        out += [f"Source: {r['source']}. Question: {r['question']}", "",
                f"Checks: contradictions {r['contradictions'] or 'none'}; warnings "
                f"{[w for w in r['warnings'] if 'No usage data' not in w] or 'none'}; narrative-validation rejections "
                f"{len(r['validation_rejections'])}; figures outside evidence "
                f"{r['figures_outside_evidence'] or 'none'}; fallback notice {r['fallback_notice']}.", ""]
        if r["judge"]:
            scores = ", ".join(k + " " + str(r["judge"][k]) for k in RUBRIC)
            out += [f"Judge: {scores}. Issues: {r['judge']['issues'] or 'none'}", ""]
        out += [*(f"> {line}" if line else ">" for line in r["answer"].splitlines()), ""]
    return "\n".join(out)


_PUBLIC_ID = re.compile(r"gen9champions[a-z0-9]+-\d+")


def public_url(ident: str) -> str:
    """The Showdown page of a public replay; simulated games (ids with "sim") have none."""
    return f"https://replay.pokemonshowdown.com/{ident}" if _PUBLIC_ID.fullmatch(ident) else ""


def replay_entry(case: Case, index: int, game: dict[str, Any], timeline: str) -> dict[str, Any]:
    """What the human validating an answer needs to see: the log, the engine's ordered timeline and, if public, its link."""
    ident = str(game.get("id", ""))
    return {"label": "The game" if case.mode == "bo1" else f"Game {index + 1}", "id": ident,
            "players": [str(p) for p in game.get("players", [])], "log": str(game["log"]), "timeline": timeline,
            "url": public_url(ident)}


def rebuild_html(json_path: Path, sim_dir: Path, fresh_dir: Path = FRESH_DIR) -> Path:
    """Rebuild the HTML of a stored run (its JSON has no replays) from the same cases the run used."""
    from scripts.coaching_report_html import render_html
    from scripts.faithfulness_benchmark.run_log_grounded import anonymize
    from src.adapters.parsers.showdown_parser import ShowdownReplayParser
    from src.services.battle_context import outcome_summary

    report = json.loads(json_path.read_text(encoding="utf-8"))
    sim_games = sum(r["id"].startswith("bo1sim-") for r in report["rows"])
    fresh = sum(r["id"].startswith("bo1-fresh-") for r in report["rows"])
    stored = [case for name in ("sample", "hard", "series") for case in corpus_cases(name)]
    cases = {c.id: c for c in build_cases(sim_dir=sim_dir, sim_games=sim_games)
             + (fresh_cases(fresh, fresh_dir) if fresh else []) + stored}
    rows = []
    for row in report["rows"]:
        case = cases[row["id"]]
        if not case.group:
            case = replace(case, games=anonymous_games(case.games))
        parser = ShowdownReplayParser()
        replays = [replay_entry(case, i, game, outcome_summary(parser.parse(game))) for i, game in enumerate(case.games)]
        rows.append(anonymized({**row, "replays": replays, "players": [str(p) for p in case.games[0].get("players", [])]}, anonymize))
    target = json_path.with_suffix(".html")
    target.write_text(render_html({**report, "rows": rows}), encoding="utf-8")
    return target


def anonymized(row: dict[str, Any], anonymize: Any) -> dict[str, Any]:
    """The row with its own players' real names replaced (each case names its players Player A/B)."""
    data: dict[str, Any] = json.loads(anonymize(json.dumps(row, ensure_ascii=False), row.get("players", [])))
    data.pop("players", None)
    return data


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", default="openai")
    parser.add_argument("--orchestrator", default=None, help="adk | langchain | native (default: configured)")
    parser.add_argument("--grader-model", default="gpt-6-luna",
                        help="OpenAI model for the rubric judge and the claim extractor; runs are only comparable with the same one")
    parser.add_argument("--out", type=Path, default=ROOT / "docs" / "validation" / "coaching")
    parser.add_argument("--chaos", default=str(CHAOS_CACHE))
    parser.add_argument("--quick", action="store_true", help="one case per kind, for a smoke run")
    parser.add_argument("--sim-dir", type=Path, default=ROOT / ".cache" / "sim-real-teams-v2",
                        help="simulated series (tools/bo3_sim) for the extra BO1 cases")
    parser.add_argument("--sim-games", type=int, default=0, help="simulated BO1 games to add (0 = none)")
    parser.add_argument("--only", default="", help="substring filter on case ids")
    parser.add_argument("--fresh", type=int, default=0,
                        help="run ONLY this many unused public BO1 replays from --fresh-dir, one question each")
    parser.add_argument("--fresh-dir", type=Path, default=FRESH_DIR,
                        help="folder of public replays for --fresh (e.g. data/replays/cache/regmc for Reg M-C)")
    parser.add_argument("--corpus", choices=("sample", "hard", "series"),
                        help="run ONLY this group of the stored real games (ADR-102); only 'sample' gives rates")
    parser.add_argument("--limit", type=int, default=0, help="with --corpus: how many cases (0 = all)")
    parser.add_argument("--reference-final-measurement", action="store_true",
                        help="run ONLY the 38 frozen reference cases; allowed once per version, after registering the "
                             "protocol in tests/fixtures/reference/README.md (ADR-094, ADR-118)")
    parser.add_argument("--no-judge", action="store_true", help="skip the judges; model answers still use the claim extractor")
    parser.add_argument("--rebuild-html", type=Path, default=None, help="rewrite the HTML of a stored JSON run and exit")
    args = parser.parse_args()
    if args.rebuild_html:
        print(f"wrote {rebuild_html(args.rebuild_html, args.sim_dir, args.fresh_dir)}")
        return

    from scripts.run_local import local_environment
    os.environ.update(local_environment(ROOT, os.environ))
    from scripts.local_runtime import configure_trust
    configure_trust(windows=os.name == "nt")
    from scripts.faithfulness_benchmark.bench_container import build_container
    from scripts.coaching_report_html import render_html
    from scripts.faithfulness_benchmark.run_log_grounded import anonymize

    container = build_container(args.chaos)
    settings = container.settings
    model = getattr(settings, f"{args.provider}_model", args.provider)
    claim_llm = container.build_llm(args.provider)
    grader = args.grader_model if args.provider == "openai" else model
    if args.provider == "openai":
        from src.adapters.llm.openai_provider import OpenAIProvider
        claim_llm = OpenAIProvider(settings.openai_api_key, grader)
    judge_llm = claim_llm
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    report: dict[str, Any] = {"provider": args.provider, "model": model, "orchestrator": args.orchestrator or settings.orchestrator,
                              "grader": grader,
                              "date": date.today().isoformat(), "commit": commit, "rows": []}
    selected = (reference_cases() if args.reference_final_measurement
                else corpus_cases(args.corpus, args.limit) if args.corpus
                else fresh_cases(args.fresh, args.fresh_dir) if args.fresh
                else build_cases(quick=args.quick, sim_dir=args.sim_dir, sim_games=args.sim_games))
    cases = [c for c in selected if args.only in c.id]
    stem = f"{report['date']}-{args.provider}-{model}".replace("/", "_") + ("-quick" if args.quick else "") + (f"-sim{args.sim_games}" if args.sim_games else "") + (f"-fresh{args.fresh}" if args.fresh else "") + (f"-{args.fresh_dir.name}" if args.fresh and args.fresh_dir != FRESH_DIR else "")
    if args.corpus:
        stem += f"-corpus-{args.corpus}{args.limit or ''}"
    if args.reference_final_measurement:
        stem += "-reference-final"
    args.out.mkdir(parents=True, exist_ok=True)
    try:
        for index, case in enumerate(cases, 1):
            print(f"[{index}/{len(cases)}] {case.id} ...", flush=True)
            try:
                row = run_case(case, container, judge_llm, claim_llm, args)
                if row.get("lookup"):
                    print(f"   {row['seconds']}s lookup {row['lookup']}", flush=True)
                elif row.get("review"):
                    print(f"   {row['seconds']}s fact problems={len(row['review']['fact_problems'])} "
                          f"needs={row['review']['needs']} judge={row['selection_judge']}", flush=True)
                else:
                    print(f"   {row['seconds']}s contradictions={len(row['contradictions'])} judge={row['judge']}", flush=True)
            except Exception as exc:  # noqa: BLE001 - one failing case must not end the run
                row = {"id": case.id, "mode": case.mode, "group": case.group, "kind": case.kind, "error": f"{type(exc).__name__}: {str(exc)[:300]}"}
                print(f"   ERROR {row['error']}", flush=True)
            report["rows"].append(row)
            safe = {**report, "rows": [anonymized(r, anonymize) for r in report["rows"]]}
            light = {**safe, "rows": [{k: v for k, v in r.items() if k != "replays"} for r in safe["rows"]]}
            (args.out / f"{stem}.json").write_text(json.dumps(light, ensure_ascii=False, indent=1), encoding="utf-8")
            (args.out / f"{stem}.md").write_text(render(safe), encoding="utf-8")
            (args.out / f"{stem}.html").write_text(render_html(safe), encoding="utf-8")
    finally:
        container.shutdown()
    print(f"wrote {args.out / (stem + '.md')}")


if __name__ == "__main__":
    main()
