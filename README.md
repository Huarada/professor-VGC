# ProfessorVGC

[![CI](https://github.com/Huarada/professor-VGC/actions/workflows/ci.yml/badge.svg)](https://github.com/Huarada/professor-VGC/actions/workflows/ci.yml)

Pokemon Champions VGC battle analysis: reconstruct the replay, calculate mechanical
evidence, then explain decisions with an LLM. **Mega Evolution is the only supported
special battle mechanic.** Missing engine support remains an explicit limitation.

## What it solves

Replays show every move and every hit, but not what the players hid. ProfessorVGC reads the
replays, calculates the mechanics with the same engine the game uses, and only then lets a
language model explain, so every number in the answer comes from a verified calculation.

**1. Hidden information: which EVs did they run?** Open team sheets list species, item, ability,
moves and nature, but never stat points. Across a best-of-three, every damage roll that is
compatible with a hidden spread rules some values out. The BO3 table shows the surviving range for
each stat, so you can read, for example, that a Garchomp has HP 0-2, or that a Floette-Eternal has
Def 0-11. "Unknown" is shown when the evidence does not support a tighter range.

![BO3 spread inference table: per-Pokemon nature and stat-point ranges after game 3](docs/images/spread-inference-table.png)

*Ranges after game 3 of a test series (44 eligible damage observations). These are bounds that are
consistent with what was observed, never a confirmed spread.*

**2. Which turn decided the game?** Each game is reviewed turn by turn in a battle viewer, with HP,
stat boosts and KOs per field. The review cites the logged events and explains the turning points
the evidence supports. It does not claim a proven unique winning move.

![Battle viewer at turn 4: both fields, HP bars and stat boosts](docs/images/battle-viewer.png)

### How the answer is built

The model never calculates or invents numbers. It receives typed, verified evidence and a plan of
the claims it may make, and a validator checks its text against the log before it is shown.

```mermaid
flowchart LR
    replay["Replays and team sheets"] --> parse["Parse and validate regulation"]
    parse --> truth["Ground truth: damage, speed, inverse spread ranges"]
    truth --> calc["Champions calculator, Node worker"]
    truth --> plan["Claim plan: what may be said"]
    context["Metagame and strategy, labeled as assumptions"] --> plan
    plan --> llm["LLM explanation: Gemini or OpenAI via ADK, LangChain or native"]
    llm --> guard["Validate: rules, roster, numbers against the log"]
    guard -->|"rejected: correction loop"| llm
    guard --> result["Answer with citations, ranges and battle viewer"]
```

The system diagram below shows where each piece runs.

```mermaid
flowchart LR
    ui["React or Streamlit UI"] --> api["FastAPI and services"]
    api --> importer["Replay importer: public Showdown logs"]
    api --> bo3["BO3: inverse inference and game reviews"]
    api --> bo1["BO1 pipeline"]
    bo3 --> calc["Node workers: Champions calculator"]
    bo1 --> calc
    bo3 --> provider["LLM providers"]
    bo1 --> provider
    api --> data["Firestore, Smogon data"]
```

Detailed diagrams: [BO1](#bo1-one-battle), [BO3](#bo3-series-analysis-and-inverse-spread-inference),
[game-review scheduling](#bo3-game-review-scheduling) and [measured results](#measured-results).

## Main features

| Feature | What it does |
|---|---|
| **BO1 review** | Analyze one battle: observed damage, assumed-set damage projections, speed, KO threats and Protect/switch options. |
| **BO3 review** | Import up to three ordered games; track players, score, leads and adaptations. Isolated game reviews run concurrently; two wins end the series. |
| **Reverse spread inference, BO3 only** | Cross compatible damage across registered games using typed attack/stat mechanics; show initial/current intervals and measured reduction. |
| **Battle viewer** | Review each game's battlefield and move-by-move evidence with separate navigation state. |
| **Metagame and team advice** | Add regulation-scoped usage data and strategy context; statistical profiles remain assumptions. |
| **Interchangeable backends** | Google ADK, LangChain or native orchestration; Gemini or OpenAI providers. |

A VGC roster has at most six Pokemon and brings at most four per game. This is
separate from **BO3: best of three games**. BO1 and BO3 are explicit, separate use cases.

## IVs, EVs and Champions stat points

Champions uses **0-32 native stat points per stat, at most 66 total**. IVs are fixed
at **31** and are not inferred. Historical EV-scale transport values are internal
to the calculator integration and must not be presented as native investment.

In BO3, public teamsheets supply declared facts; hidden investment stays unknown.
The solver checks legal profile families against supported damage observations,
accounting for nature, items, abilities, field conditions and HP visibility.
Multiple hits can constrain the same hidden profile. Independent confrontations
are solved separately, using the same engine as the forward damage tool.

The BO3 attribute table also derives **all six level-50 attributes** (HP, Atk,
Def, SpA, SpD and Spe) from compatible native investment bounds and natures.
These are unboosted outer ranges, separate from effective battle modifiers and
assumed-set speed projections. Base and previously observed Mega forms are listed
separately; unrelated range extrema cannot be combined into a single legal set.

Results expose ranges, compatible examples, coverage and unsupported observations.
A bounded search cannot identify an exact spread. Series constraints carry only
with verified registered-team continuity; battle HP, boosts and consumption reset
between games. Private/future information cannot justify earlier decisions.
Supported damage classes include per-target criticals, HP-dependent power,
alternative offensive/defensive stats, fixed damage, speed-based power and logged
multi-hit totals under stable conditions. Attack eligibility never substitutes for
known runtime state; unsupported effects remain explicit. Speed-order inference
and some counter/delayed mechanics remain deferred. Audit the entire installed
move catalog with `npm --prefix node_calc run audit:inverse`.
Details: [methodology](docs/bo3-inference/README.md) and
[example teamsheet](docs/bo3-inference/example-teamsheet.json).

## Architecture

The **React/FastAPI beta** runs alongside Streamlit and uses the same BO1/BO3
services and Champions calculator. It publishes verified BO3 score, damage
citations and stat-point intervals before the model finishes. Local jobs use
SQLite; multi-instance jobs use Firestore, private Cloud Storage and Cloud Tasks.

```mermaid
flowchart LR
    browser["React: BO1, BO3, replay viewer"] --> api["FastAPI /api/v1"]
    api --> store["Job store and artifacts"]
    api --> queue["Local executor or Cloud Tasks"]
    queue --> runner["Analysis runner"]
    runner --> bo1["BO1 pipeline"]
    runner --> bo3["BO3 series and inverse inference"]
    bo1 --> calc["Champions Node calculator"]
    bo3 --> calc
    bo1 --> models["Gemini or OpenAI"]
    bo3 --> models
    runner --> store
```

Run the beta locally after installing `requirements.txt` and the `node_calc`
dependencies:

```powershell
python scripts/run_web_local.py
```

In another terminal:

```powershell
cd web
npm ci
npm run dev
```

Open `http://127.0.0.1:5173`. For one served build, run `npm run build` in
`web` before starting Uvicorn, then open `http://127.0.0.1:8503`.
`Dockerfile.web` builds the beta image; the original `Dockerfile` builds Streamlit.

BO1 and BO3 have separate entry points and result models. `Container` injects
infrastructure adapters through domain-owned ports (Clean Architecture). These
arrows show runtime flow, not Python import dependencies.

### BO1: one battle

One replay produces one review. Deterministic damage/speed evidence and labeled
metagame assumptions ground the explanation; reverse spread inference is BO3-only.

For questions about the game, code writes every fact and reason, and the model only
selects which ones to show. Its own text is never printed (ADR-097). These answers are
in English. Some questions about something else are also answered by code, with no
explanation call: what another item would have changed, how two Pokemon compare one on one,
and what a Pokemon usually runs (ADR-105). Other questions get a free-text answer with a
notice that only some of its claims are checked. After the rules and roster guard, free-text BO1 answers are checked against the log and the engine. Narration checks cover sides, faints, actions, damage wording and the turning
turn. Advice checks cover KO claims, switches, which Pokemon could act, the other side's
Pokemon and moves never shown. If they find a problem, the model gets one correction.
Sentences that still fail are removed and named in a warning.
These checks read limited wording and do not prove that an answer is correct. BO3
reviews use their claim contract instead.

```mermaid
flowchart TD
    input["Streamlit BO1: one replay and question"] --> pipeline["AnalysisPipeline: ADK, LangChain or native"]
    pipeline --> parse["Parse replay and validate Champions regulation"]
    parse --> selection["Structured matchup selection with deterministic validation"]
    selection --> truth["GroundTruthAssembler: typed battle evidence"]
    truth --> calc["CalcEngineAdapter: forward damage and speed"]
    calc --> worker["Node worker: Champions calculator"]
    truth --> context["Regulation-scoped Chaos and strategy adapters"]
    context --> sources["Firestore and official Smogon data"]
    truth --> about{"Question about this game?"}
    about -->|"yes or unclear"| catalog["Code writes the facts and their reasons"]
    catalog --> choose["LLM selects fact IDs: one correction, then the top facts"]
    choose --> render["Code writes the whole answer"]
    render --> result
    about -->|"clearly not: hypothetical, sets or metagame"| known{"Item, matchup or usage question code fully understands?"}
    known -->|"yes"| lookup["Code answers from the log, engine and usage data: no explanation call"]
    lookup --> result
    known -->|"no"| explain["LLM explanation with evidence, read-only tools and a notice"]
    explain --> guard["Rules and roster guard: at most one correction each"]
    guard --> checks{"Issues found by narration and advice checks?"}
    checks -->|"no"| result["AnalysisResult: answer, evidence, warnings and battle viewer"]
    checks -->|"yes"| retry["One corrected answer, guarded again"]
    retry --> recheck["Repeat the checks; remove each failed sentence and name it in the warnings"]
    recheck --> result
```

### BO3: series analysis and inverse spread inference

A series contains up to three ordered games and ends at two wins. Import is
read-only and makes no model call. Analysis first computes inverse constraints,
then reviews each game through a fresh instance of the shared battle pipeline.
Independent hit tables can use four Node workers. Within each BO3 game review,
metagame and strategy data are prefetched while the model selects matchups.
The series summary starts when every game's typed evidence is ready and can run
alongside the per-game explanations. It never uses generated game answers.
Once inverse inference finishes, BO3 shows its verified score, stat-point
intervals, level-50 attribute ranges and supporting damage citations while the
AI reviews continue. The full-screen loading indicator ends at this point;
an inline status remains until the game and series explanations are ready.
If an explanation fails, the verified evidence stays visible for that attempt.
The submission still uses one daily analysis slot.

```mermaid
flowchart TD
    input["Streamlit BO3: ordered replays and optional teamsheet"] --> importer["SeriesReplayImporter: published or finished-room logs"]
    importer --> validate["Validate 1-3 games, players, regulation and score"]
    validate --> service["Bo3AnalysisService"]
    service --> inverse["Bo3InferenceCoordinator: before/after-game checkpoints"]
    inverse --> facts["Public declarations and eligible event-time damage, including active auras"]
    facts --> solve["Bounded inverse search: legal stat-point and nature families"]
    solve --> candidate["CandidateProjectionPort: Champions damage rolls"]
    candidate --> match["Match HP transitions and intersect registered cross-game constraints"]
    match --> inferred["Typed ranges, coverage and unsupported observations"]
    inferred --> attributes["AttributeProjectionPort: all six level-50 attribute ranges"]
    attributes --> reduction["Compare declared baseline and current intervals: integer values ruled out"]
    reduction --> preview["Streamlit: publish score, stat ranges and damage evidence"]
    preview --> reviews["Fresh per-game AnalysisPipeline: BO1 engine reused"]
    reduction --> result
    service --> reviews
    reviews --> isolated["Independent battle state and temporary memory per game"]
    isolated --> selection["LLM selects cross-side matchups"]
    isolated --> prefetch["Prefetch full-roster metagame and strategies"]
    selection --> gameEvidence["GroundTruthAssembler: verified game evidence"]
    prefetch --> gameEvidence
    gameEvidence --> explanation["Per-game LLM explanation"]
    gameEvidence --> publication["Publish ordered typed evidence"]
    publication --> synthesis["Series LLM summary overlaps game explanations"]
    inferred --> synthesis
    explanation --> result
    synthesis --> guard["Validate rules, roster and numerical narration"]
    guard --> result["Bo3AnalysisResult: score, game reviews, inference tables and summary"]
```

### BO3 game-review scheduling

This is the per-game scheduling inside the shared pipeline. The selection model
still runs and is validated; prefetch changes only when the same data is read.
If a selected focus needs data outside the prefetched roster, the assembler
recomputes that context before explaining. BO1 keeps its sequential path.

```mermaid
flowchart LR
    replay["Validated BO3 game"] --> selection["LLM matchup selection"]
    replay --> prefetch["Metagame and strategy prefetch"]
    selection --> evidence["GroundTruthAssembler: same typed evidence"]
    prefetch --> evidence
    evidence --> explanation["Per-game explanation"]
    evidence --> publication["Publish ordered game evidence"]
    publication --> summary["Series summary while explanations continue"]
    explanation --> result["Complete BO3 result"]
    summary --> result
```

Registered-team continuity carries compatible set constraints between games;
HP, boosts, item consumption and per-game memory remain isolated. Checkpoints
respect when information became available. Investment uses 0-32 points per stat,
at most 66 total; IVs are fixed at 31. Bounded search results remain uncertain.

Both flows share the parser, regulation guard, Champions Node calculator,
Chaos/strategy adapters and Gemini/OpenAI integrations. The BO3 candidate and
attribute ports use the same calculator engine as forward projections. BO3
spread findings retain game/event/move citations and verified claim plans; the
model explains those results but cannot establish an unmeasured exact spread.
The evidence index is scoped to one series, never to a Pokemon species across
unrelated analyses.

See the [shared infrastructure overview](docs/diagrams/architecture.mmd),
[BO1 Mermaid source](docs/diagrams/bo1-architecture.mmd),
[BO3 Mermaid source](docs/diagrams/bo3-architecture.mmd),
[game-review scheduling source](docs/diagrams/review-prefetch.mmd),
[architecture and source map](docs/architecture.md), and
[browser diagram viewer](docs/architecture-blueprint.html).
The [React migration runbook](docs/react-migration.md) tracks implemented and
remaining gates. The older diagrams describe the Streamlit runtime.

## Run locally

Requires Python 3.10+ and Node.js 20+. From the repository root, in PowerShell:

```powershell
python -m venv .venv-windows
.\.venv-windows\Scripts\python.exe -m pip install -r requirements.txt
Push-Location node_calc
npm ci
Pop-Location
if (!(Test-Path .env)) { Copy-Item .env.example .env }
```

Edit `.env` with your provider key, `PROFESSORVGC_FIRESTORE_PROJECT_ID`, and either
`PROFESSORVGC_FIRESTORE_CREDENTIALS_PATH` or Application Default Credentials.
Choose the provider with `PROFESSORVGC_DEFAULT_PROVIDER=gemini|openai` and backend
with `PROFESSORVGC_ORCHESTRATOR=adk|langchain|native`. Use one value for each.
BO3 defaults to three concurrent game reviews, four calculator table workers,
context prefetch during selection, and series-summary overlap. The corresponding
`.env.example` settings can be lowered or disabled on a constrained deployment.
For Gemini BO3, the **Analysis depth** control defaults to **Low** and offers
**Medium** for a more deliberate model explanation. The choice applies to
matchup selection, each game review and the series summary through ADK,
LangChain and native orchestration. It does not change the deterministic damage
engine or stat-point search. OpenAI retains its provider-defined behavior, and
BO1 keeps its existing model settings. Low may reduce latency, but the actual
time and narrative quality depend on the provider response.
The running app reads Chaos data from Firestore; data-loading instructions and
optional Smogon/semantic retrieval are in [DATA.md](DATA.md).

```powershell
python scripts/run_local.py
```

Open **http://localhost:8501**. This Windows environment is separate from any WSL
`.venv`. On Linux/macOS, create an environment with `python3 -m venv .venv` and use
`.venv/bin/python` instead of the Windows executable; copy the configuration with
`cp .env.example .env` only when `.env` does not already exist.

## Analyze a BO3

Select **Best of three**. In **Import BO3**, paste a series-room URL, an uploaded
game replay, or several replay URLs. Review the imported order, public teamsheets
and HP visibility before selecting **Analyze BO3**. Import does not call a model
or consume an analysis slot. Analysis does call the configured provider.

Example series, in game order (Reg M-C):

```text
https://replay.pokemonshowdown.com/gen9championsvgc2026regmcbo3-2702605273
https://replay.pokemonshowdown.com/gen9championsvgc2026regmcbo3-2702606439
https://replay.pokemonshowdown.com/gen9championsvgc2026regmcbo3-2702607924
```

Use regulation `auto` or `mc`. Published replays can be unavailable; import does
not infer missing game IDs. See [import and expired-room recovery](docs/bo3-import.md).
In BO1, paste a replay URL, JSON or log and ask about that individual battle.

## Validation

```powershell
.\.venv-windows\Scripts\python.exe -m pytest -q
.\.venv-windows\Scripts\python.exe -m mypy src
.\.venv-windows\Scripts\python.exe -m scripts.bo3_inference_benchmark.run --out bo3-validation.json
Push-Location node_calc
npm test
npm run smoke
Pop-Location
```

Tests use fakes and the local engine without model keys. The standalone inverse
bench requires the Node worker and fails explicitly if it is unavailable. Its
26 synthetic series / 78 games and 17 independent analytic cases test consistency
and search logic, not held-out real-game spread-identification accuracy.
[Inference results and limitations](docs/bo3-inference/validation/README.md).

Log-grounded A/B benchmark over 40 games, analysed per game (claims from one game are not
independent; ADR-124): on the current product, damage claims consistent with the log are
**135/135** for the grounded pipeline against **221/370** for the same model given only the
log, a difference of **40.3 points (95% CI 33.9-47.0, game-level bootstrap)**, permutation
p < 0.0001, better in 32 games and worse in none. The historical free-text run (61.2% against
52.2%, p = 0.013 when every claim counted as independent) is **not significant per game**:
8.9 points, 95% CI -0.7 to 18.1, p = 0.08. These measure answers, not inverse-inference accuracy.
[Evidence and benchmark history](docs/validation-evidence.md).

BO1 coaching has two more tools. Generated answers and the testbench judge use paid API
calls. With `--answers 0`, the checkup makes none, but still needs replays in the folder,
the Node calculator and local Chaos data:

```powershell
.\.venv-windows\Scripts\python.exe -m scripts.coaching_checkup                            # free: facts of the stored games
.\.venv-windows\Scripts\python.exe -m scripts.coaching_testbench --corpus sample --limit 38  # paid: model answers
```

Known bugs, fixes, results and limits: [ADR-088 and ADR-089](ADR.md).

### BO3 analysis depth: Low vs Medium (measured)

Matched runs of the full BO3 pipeline (Gemini 3.5 Flash, ADK) on the recorded public series
2709311277: same three replays, 2 questions (stat-spread analysis, turn-by-turn damage), 2 repeats per
depth, order alternated. `python -m scripts.bo3_depth_benchmark --repeats 2` reproduces it; raw runs are
in [depth-benchmark.json](docs/bo3-inference/validation/depth-benchmark.json).

| Metric | Low | Medium |
|---|---|---|
| Wall time, spread question (2 runs) | 59.1 / 32.6 s | 49.2 / 53.3 s |
| Wall time, damage question (2 runs) | 50.3 / 36.9 s | 68.7 / 62.4 s |
| Mean wall time, all 4 runs | **44.7 s** | **58.4 s** (+30%) |
| Mean game-review phase | 29.0 s | 51.6 s |
| Mean series summary | 23.6 s | 38.1 s |
| Damage claims supported by the log (damage question) | 40/59 = 67.8%; 10 claims absent from the log | 39/49 = 79.6%; 5 claims absent from the log |
| Fisher's exact, Low vs Medium, exploratory | odds ratio 0.54 (0.20-1.41), p = 0.20 | |
| Narrative validation rejections (from run logs) | 5 across 3 of 4 runs | 0 |
| Verified bounds identical across depths | yes (same digest in all 8 runs) | yes |
| Known-spread regression (shared deterministic search) | 44/44 logged attacks compatible; reference points retained in all 3 checkpoints | same |

How to read it:

- Low was faster in 3 of the 4 matched pairs and about 14 s faster on average. The first Low run also
  paid the cold-cache inverse search (21 s instead of about 2.5 s), so the Low advantage is slightly
  understated.
- Medium did not prove more accurate (exploratory p = 0.20, 108 extracted claims). Both depths
  produced stat bounds from the same deterministic checkpoint, so the spread intervals never differ.
- The one visible quality signal is that Low triggered the narrative-validation correction loop in 3 of 4
  runs (numerical attributes, a base-form ability assigned to a Mega, malformed claim JSON) and Medium in
  none. The guards caught and corrected each case, and no run fell back to the generic notice, so the
  user-facing result stayed safe. Rejections come from console logs, not the saved JSON.
- Limits: 8 runs, one series, one provider. The spread question yielded only 4 checkable damage claims,
  so the Fisher test uses the damage question. It counts claims absent from the log as failures.
  Claims within the same answer are dependent, so Fisher's independence assumption is unmet and its
  p-value and confidence interval are descriptive only. The checker does not grade strategic reasoning.
  Treat the 14 s as an estimate, not a guarantee. The 89-test recorded-series regression was rerun
  on 13 November 2026; the known spreads were held out from public inference.

## Measured results

Inference is validated against series where the true spreads are known. The key property is
**soundness**: a narrowed range must always contain the real value. Narrowing is judged on strong,
sound claims, not on how many stats are narrowed. All numbers below come from simulated series
played with the Showdown simulator on real public team sheets under Reg M-C; simulations are
longer and give more hits than real games, so narrowing is optimistic. Method and per-source
caveats: [CORPUS.md](docs/bo3-inference/CORPUS.md) and [ADR-077](ADR.md).

| Measure (110 series, 7,920 stats, 1,320 Pokemon) | Result |
|---|---|
| Stats whose range contains the true value | **7,920 / 7,920 (100%)** |
| Narrowed claims that are sound | **663 / 663** (95% CI 99.4-100%) |
| Stats narrowed (interval or interior holes) | 663 (8.4%, CI 7.8-9.0%) |
| Stats with a narrower min-max interval | 537 (6.8%) |
| Width <= 16 of 33 values (half the range) | 153 (1.9%), all sound |
| Width <= 8 | 57 (0.7%), all sound |
| Pokemon with at least one narrowed stat | 310 (23.5%) |
| Pokemon with a stat of width <= 16 | 102 (7.7%) |
| Mean fraction of range removed | 2.9% |
| Narrowed stats that rest on a single observation | 95.6% |
| Public series from real players (22, no spreads published) | 0 errors, 0 conflicts |

Proposed release gates (not yet adopted in the ADR): every narrowed claim sound; at least 1.5% of stats at width <= 16, 0.5% at width <= 8
and 20% of Pokemon with a narrowed stat (floors, not aspirations); 0 errors or conflicts on the real
public series. Accuracy on real human spreads is not measured, because those spreads are hidden.

## Project documentation

- [Architecture and source map](docs/architecture.md)
- [BO3 inference methodology](docs/bo3-inference/README.md) and [testbench](scripts/bo3_inference_benchmark/README.md)
- [Data and Firestore setup](DATA.md), [configuration](.env.example) and [Docker image](Dockerfile)
- [Architectural decisions](ADR.md) and [project invariants](.claude/CLAUDE.md)
- [Contributing](CONTRIBUTING.md), [security](SECURITY.md) and [Apache License 2.0](LICENSE)


Troubleshooting: [BO3 narration recovery and isolated environments](docs/troubleshooting.md).
