# ProfessorVGC

[![CI](https://github.com/Huarada/professor-VGC/actions/workflows/ci.yml/badge.svg)](https://github.com/Huarada/professor-VGC/actions/workflows/ci.yml)

Coaching for Pokemon Champions VGC from your Showdown replays. Paste a game or a best-of-three, ask a question,
and get a review where every fact comes from the battle log and the game's own damage engine.

![ProfessorVGC: paste a replay, choose BO1 or BO3 and the explanation model](docs/images/landing.png)

![A BO1 review: battle viewer on the left; result, turning point, key plays and advice on the right](docs/images/bo1-review.png)

![BO3 stat-point inference: the range each stat can still have, and the hits behind every narrowed bound](docs/images/bo3-spreads.png)

*The React app on real public games with the players anonymized. Everything in the answers was written by code from the
log and the engine; the model only chose which facts answer the question.*

## What it does

- **BO1 review.** Result, the turning point, key plays, lost actions and what the loser could change, each with its
  reason. Advice is only given when the engine shows it would have worked (a Protect that blocks a knockout, a safe switch).
- **Quick answers by code.** "What if it held another item?", "how do these two Pokemon compare?", "what does this
  Pokemon usually run?" and "which Pokemon should the loser replace?" are answered from the log, the engine and usage
  data, with no model call. A replacement answer names the Pokemon that decided the game, the options that beat it by
  the usage data or the engine, with those that fit the rest of the team first, and quotes Smogon's analyses with their format.
- **BO3 series.** Score, each game's winner, leads and Pokemon brought, the opposing Pokemon that caused the most
  knockouts, and a review of every game.
- **Hidden spreads.** Open team sheets never show stat points. Across a series, every observed damage roll rules some out:
  ProfessorVGC shows the range each stat can still have, which hit set each bound and on which turn.
- **Battle viewer.** Step through each turn with HP, stat changes and field effects.
- **Your choice of stack.** Gemini or OpenAI; Google ADK, LangChain or a native pipeline. The evidence is the same.

Pokemon Champions rules apply: 0-32 stat points per stat (66 total), IVs fixed at 31, Mega Evolution as the only special
mechanic, and each regulation's own legal Pokemon. Games played with custom rules get a notice.

## Why the answers can be trusted

```mermaid
flowchart LR
    replay["Replays"] --> parse["Parse the log and check the regulation"]
    parse --> engine["Champions damage engine"]
    parse --> facts["Code writes every fact and its reason"]
    engine --> facts
    facts --> model["The model only picks which facts answer the question"]
    model --> answer["Code prints the answer"]
    facts --> audit["Independent audits re-read the raw log"]
```

In reviews and lookups the model never writes a number or a claim. Other questions get a free-text answer that a model
writes; the app checks only some of its claims and says so below the answer. Questions work in English only for now
([ADR-143](ADR.md)). Independent auditors, which do not import the product's code, re-read every
printed fact against the raw log in the tests and the testbench.

| Measured | Result |
|---|---|
| Final measurement on 38 frozen reference cases (registered before the run) | 6,805 fact checks; 1 error found, fixed and re-checked to 0 ([ADR-119](ADR.md)) |
| Damage claims consistent with the log, 40 real games, per game ([ADR-124](ADR.md)) | 135/135 against 221/370 for the same model reading the raw log; +40.3 points (95% CI 33.9-47.0) |
| Spread ranges that contain the true value (simulated series with known spreads) | 19,440 of 19,440 stats; every narrowed range sound ([ADR-121](ADR.md)) |
| Damage hits usable for spread inference in public series | 764 of 784 (97%) |
| Model's fact choice against the product's own choice without a model ([ADR-118](ADR.md)) | Better in 51 of 58 decided development reviews; not shown better on the frozen cases |

Limits: ranges narrow slowly (about two points of one stat per extra hit) and are never a confirmed spread; strategic
quality is not proven by these numbers. Full evidence: [validation](docs/validation-evidence.md).

## Speed and cost

On the web version (two workers, measured with gpt-4o-mini; the default is now gpt-6-luna, [ADR-157](ADR.md)), a BO1 review or lookup takes about 2-3 s and a free-text answer about
13 s. A BO3 series takes about 37 s. When 15 analyses arrive at once, the median wait for a worker is 8-11 s for BO1 and
40 s for BO3. A BO1 answer costs about $0.0008. Measured on 2026-12-02: [job timing](docs/validation/web-jobs/README.md)
([ADR-129](ADR.md)). The server warms up when it starts, so its first job is not much slower than the rest
([ADR-134](ADR.md)). Free text was checked claim by claim by a stronger model: 1 contradicted claim in 131 ([ADR-130](ADR.md)).

## Run locally

Python 3.10+ and Node.js 20+. In PowerShell, from the repository root:

```powershell
python -m venv .venv-windows
.\.venv-windows\Scripts\python.exe -m pip install -r requirements.txt
npm --prefix node_calc ci
npm --prefix web ci; npm --prefix web run build
if (!(Test-Path .env)) { Copy-Item .env.example .env }   # then add your Gemini or OpenAI key
python scripts/run_web_local.py                           # http://127.0.0.1:8503
```

Usage data comes from Firestore; see [DATA.md](DATA.md). On Linux or macOS use `python3 -m venv .venv` and
`.venv/bin/python`. More in the [web setup](docs/react-migration.md); to publish the site, see [web deployment](docs/web-deployment.md). The older Streamlit UI (`scripts/run_local.py`)
is deprecated ([ADR-131](ADR.md)).

## Tests

```powershell
.\.venv-windows\Scripts\python.exe -m pytest -q    # no model keys needed
.\.venv-windows\Scripts\python.exe -m mypy src
npm --prefix node_calc test
```

Paid checks with real models: `python -m scripts.coaching_testbench --corpus sample` (coaching answers) and
`python -m scripts.faithfulness_benchmark.run_log_grounded` (damage claims against the log).

## Documentation

- [Architecture](docs/architecture.md) and [diagrams](docs/diagrams/)
- [Spread inference](docs/bo3-inference/README.md) and [its corpus](docs/bo3-inference/CORPUS.md)
- [Validation evidence](docs/validation-evidence.md) and [reference set](tests/fixtures/reference/README.md)
- [Decisions, fixes and known limits](ADR.md) and [project rules](.claude/CLAUDE.md)
- [BO3 import](docs/bo3-import.md), [troubleshooting](docs/troubleshooting.md), [data](DATA.md)
- [Contributing](CONTRIBUTING.md), [security](SECURITY.md), [Apache License 2.0](LICENSE)
