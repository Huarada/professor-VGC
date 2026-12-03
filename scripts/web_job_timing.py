"""Time web analysis jobs end to end, the way the React client sees them (ADR-129).

    python -m scripts.web_job_timing --bo1 12 --bo3 3 --out docs/validation/web-jobs

Starts the real local API (SQLite job store, its two background workers, the real pipeline with OpenAI and the local
Chaos dumps), submits anonymized corpus games from one browser session each, and polls every job's status. Two rounds,
on different games: ``sequential`` (one job at a time: no queue) and ``burst`` (every job at once: more jobs than
workers, so they queue).

For each job it records, from the client side: when the job started running (queue wait), when the verified evidence
was ready (BO3), and when the answer was ready. Client times work on any commit, so the same run can be repeated on an
older commit to compare. When the server reports its own ``timing`` (ADR-129) it is stored too. Model calls are paid.
"""

from __future__ import annotations

import argparse
import json
import os
import statistics
import sys
import tempfile
import time
import uuid
from datetime import date
from pathlib import Path
from typing import Any

ROOT = Path.cwd()  # the checkout being measured: run from its root
sys.path.insert(0, str(ROOT))

POLL_SECONDS = 0.2


def jobs(bo1: int, bo3: int, offset: int = 0) -> list[dict[str, Any]]:
    """Corpus games with their questions: BO1 kinds in turn (review, lookup, text), then BO3 series. Each round takes
    other games (``offset``), so a reused container cannot answer from what an earlier round cached."""
    from scripts.coaching_testbench import QUESTIONS, anonymous_games, corpus_cases

    by_kind: dict[str, list[Any]] = {}
    for case in corpus_cases("sample"):
        by_kind.setdefault(case.kind, []).append(case)
    kinds = ["review", "lookup", "text"]
    picked = [by_kind[kinds[i % 3]][offset * -(-bo1 // 3) + i // 3] for i in range(bo1)]
    out = [{"id": case.id, "mode": "bo1", "kind": case.kind, "question": case.asked.text if case.asked else "",
            "replay": json.dumps(anonymous_games(case.games)[0])} for case in picked]
    out += [{"id": case.id, "mode": "bo3", "kind": "series", "question": QUESTIONS[case.question],
             "games": [json.dumps(game) for game in anonymous_games(case.games)]}
            for case in corpus_cases("series")[offset * bo3:(offset + 1) * bo3]]
    return out


def body(job: dict[str, Any]) -> dict[str, Any]:
    common = {"mode": job["mode"], "provider": "openai", "orchestrator": "adk", "question": job["question"]}
    return common | ({"replay": job["replay"]} if job["mode"] == "bo1" else {"games": job["games"]})


def run_round(app: Any, picked: list[dict[str, Any]], *, burst: bool) -> list[dict[str, Any]]:
    from fastapi.testclient import TestClient

    rows: list[dict[str, Any]] = []
    pending: list[tuple[dict[str, Any], Any, str, dict[str, Any]]] = []

    def submit(job: dict[str, Any]) -> None:
        client = TestClient(app)  # one browser session per job: an owner may run one analysis at a time
        sent = time.monotonic()
        response = client.post("/api/v1/analyses", json=body(job), headers={"Idempotency-Key": uuid.uuid4().hex})
        response.raise_for_status()
        pending.append((job, client, response.json()["id"], {"sent": sent, "accepted": time.monotonic()}))

    def poll_all() -> None:
        while pending:
            for item in list(pending):
                job, client, job_id, seen = item
                status = client.get(f"/api/v1/analyses/{job_id}").json()
                now = time.monotonic()
                if status["state"] != "queued":
                    seen.setdefault("running", now)
                if status["preview_ready"]:
                    seen.setdefault("preview", now)
                if status["state"] in ("complete", "failed"):
                    pending.remove(item)
                    rows.append(row(job, status, seen | {"done": now}))
                    client.close()
            time.sleep(POLL_SECONDS)

    for job in picked:
        submit(job)
        if not burst:
            poll_all()
    poll_all()
    return rows


def row(job: dict[str, Any], status: dict[str, Any], seen: dict[str, float]) -> dict[str, Any]:
    def span(start: str, end: str) -> float | None:
        return round(seen[end] - seen[start], 2) if start in seen and end in seen else None

    return {"id": job["id"], "mode": job["mode"], "kind": job["kind"], "state": status["state"],
            "error": status["error"], "submit_seconds": span("sent", "accepted"), "queued_seconds": span("accepted", "running"),
            "preview_seconds": span("running", "preview"), "run_seconds": span("running", "done"),
            "total_seconds": span("sent", "done"), "server_timing": status.get("timing")}


def summary(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Median and slowest seconds per kind of job; failed jobs are counted, not timed."""
    out = []
    for kind in ("review", "lookup", "text", "series"):
        done = [r for r in rows if r["kind"] == kind and r["state"] == "complete"]
        if not done and not any(r["kind"] == kind for r in rows):
            continue
        line: dict[str, Any] = {"kind": kind, "jobs": len(done), "failed": sum(r["kind"] == kind and r["state"] != "complete"
                                                                         for r in rows)}
        for key in ("submit_seconds", "queued_seconds", "preview_seconds", "run_seconds", "total_seconds"):
            values = [r[key] for r in done if r[key] is not None]
            line[key] = (round(statistics.median(values), 1), round(max(values), 1)) if values else None
        out.append(line)
    return out


def render(report: dict[str, Any]) -> str:
    out = [f"# Web job timing — {report['date']}", "", f"- commit: {report['commit']}",
           f"- jobs: {report['bo1']} BO1 + {report['bo3']} BO3 series, OpenAI {report['model']}, ADK, local SQLite store, "
           f"{report['workers']} workers", "- seconds as median / slowest; client-side, polled every "
           f"{POLL_SECONDS}s", ""]
    for name, rows in report["rounds"].items():
        out += [f"## {name}", "", "| kind | jobs | failed | submit | queue wait | to verified evidence | in worker | total |",
                "|---|---|---|---|---|---|---|---|"]
        for line in summary(rows):
            cells = ["-" if line[k] is None else f"{line[k][0]} / {line[k][1]}"
                     for k in ("submit_seconds", "queued_seconds", "preview_seconds", "run_seconds", "total_seconds")]
            out.append(f"| {line['kind']} | {line['jobs']} | {line['failed']} | " + " | ".join(cells) + " |")
        wall = report["wall_seconds"][name]
        out += ["", f"Wall clock for the round: {wall} s.", ""]
    return "\n".join(out) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bo1", type=int, default=12)
    parser.add_argument("--bo3", type=int, default=3)
    parser.add_argument("--rounds", default="sequential,burst")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    from scripts.run_local import local_environment

    os.environ.update(local_environment(ROOT, os.environ))
    from scripts.coaching_testbench import CHAOS_CACHE
    from scripts.faithfulness_benchmark.bench_container import LocalChaosContainer, build_container
    from src.api.app import create_app
    from src.api.jobs import SqliteJobStore
    from src.services.container import Container

    build_container(str(CHAOS_CACHE)).shutdown()  # trusts the Windows certificate store (ADR-125)
    report: dict[str, Any] = {"date": date.today().isoformat(), "bo1": args.bo1, "bo3": args.bo3, "workers": 2,
                              "model": os.getenv("PROFESSORVGC_OPENAI_MODEL", "gpt-4o-mini"), "rounds": {},
                              "wall_seconds": {},
                              "commit": os.popen("git rev-parse --short HEAD").read().strip()}
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:  # Windows keeps SQLite open
        store = SqliteJobStore(Path(folder) / "jobs.sqlite3")
        memory = Container.sqlite_memory(store.path)

        def factory() -> Container:
            container = LocalChaosContainer(memory=memory)
            container.chaos_dir = CHAOS_CACHE
            return container

        app = create_app(store=store, container_factory=factory, background=True)
        for offset, name in enumerate(args.rounds.split(",")):
            picked = jobs(args.bo1, args.bo3, offset)
            start = time.monotonic()
            report["rounds"][name] = run_round(app, picked, burst=name == "burst")
            report["wall_seconds"][name] = round(time.monotonic() - start, 1)
            print(f"{name}: {report['wall_seconds'][name]} s", flush=True)
    args.out.mkdir(parents=True, exist_ok=True)
    stem = args.out / f"{report['date']}-{report['commit']}"
    stem.with_suffix(".json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    stem.with_suffix(".md").write_text(render(report), encoding="utf-8")
    print(render(report))


if __name__ == "__main__":
    main()
