# Web job timing (ADR-129)

How long an analysis takes in the React/FastAPI version, measured the way the browser sees it: time waiting for a
worker, time to verified evidence (BO3) and time in the worker. Produced by `scripts/web_job_timing.py`:

```powershell
.\.venv-windows\Scripts\python.exe -m scripts.web_job_timing --bo1 12 --bo3 3 --out docs/validation/web-jobs
```

The script starts the real local API: the SQLite job store, its two background workers, OpenAI gpt-4o-mini, ADK and
the local Chaos dumps. It submits anonymized corpus games, one browser session per job, and polls each status every
0.2 s. There are two rounds on different games:

- **sequential**: one job at a time, so nothing queues;
- **burst**: all 15 jobs at once (12 BO1, 3 BO3) on two workers, so they queue.

Client times work on any commit, so the same script was run on three commits on 2026-12-02:

- `pre128`: before ADR-128;
- `master`: ADR-128, with a new container for each job;
- `branch`: ADR-129, where each worker reuses its container.

Raw rows are in the JSON files next to this page.

## Results

Median seconds per job; each version was run once.

**Sequential (no queue): time in the worker**

| job | before ADR-128 | ADR-128 | ADR-129 |
|---|---|---|---|
| BO1 review | 9.7 | 9.4 | **3.1** |
| BO1 lookup | 9.2 | 8.2 | **2.1** |
| BO1 free text | 17.0 | 15.9 | **13.1** |
| BO3 series | 46.2 | 43.3 | **37.2** |
| whole round (15 jobs) | 290.8 | 275.1 | **186.2** |

**Burst (15 jobs at once, 2 workers): what a user waits for**

| job | queue wait | total |
|---|---|---|
| BO1 review | 26.6 → 19.1 → **7.9** | 40.1 → 26.8 → **11.2** |
| BO1 lookup | 38.8 → 26.1 → **10.0** | 46.6 → 35.7 → **13.1** |
| BO1 free text | 44.5 → 33.1 → **11.2** | 73.0 → 53.5 → **21.8** |
| BO3 series | 116.9 → 80.4 → **39.7** | 150.2 → 124.2 → **67.2** |
| whole round | | 178.8 → 171.9 → **98.9** |

The arrows go from before ADR-128, to ADR-128, to ADR-129.

## What this shows

- **ADR-128 had a small effect on web jobs.** It saved 0.3-1.1 s per BO1 job (median), about 5% of the sequential round. That is far
  less than the testbench's 3.5 s → 1.8 s, because every web job first spent about 10 s building a new container, and
  that hid the gain.
- **The real cost was the container for each job.** A profile of one lookup with a fresh container (no model call):
  - 4.9 s loading the Chaos tiers;
  - 2.2 s starting the Node dex worker and its strategy search;
  - about 1.5 s starting the calculator and reading the species list.

  With a reused container the same lookup took 0.8 s. ADR-129 makes each worker thread keep its container, and the
  round fell by about a third (sequential) and by almost half (burst).
- **Queue wait follows job time.** With two workers, a queued job waits for the jobs ahead of it. Shorter jobs made the
  median queue wait two to three times shorter.
- **The first job after a start was slow** (about 24 s for a review): importing ADK, LiteLLM and their pydantic
  schemas, then opening Firestore and the Node workers. ADR-134 runs a warm-up at startup: a first lookup sent a minute
  after the start fell from 16-20 s to 4-7 s.

## Limits

- Each version ran once on one machine, with real OpenAI latency, so differences of 1-2 s are within the noise.
- The local API, not Cloud Run: Cloud Tasks dispatch, Firestore and Storage are not included. Chaos data came from local
  dumps; production reads Firestore, whose cost per container was not measured.
- Each job's server timing (`timing` in the status response, and one log line per job) is recorded from ADR-129 on.
  Production queue times can be read from Cloud Run logs without this script.
