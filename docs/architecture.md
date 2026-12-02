# Architecture

Current source view: 2026-11-30. Streamlit and React/FastAPI are parallel
presentation adapters over shared BO1/BO3 services and a Champions Node calculator.
The React beta has separate API and worker roles for cloud deployment.

```mermaid
flowchart LR
    react["React/TypeScript"] --> api["FastAPI public adapter"]
    api --> jobs["JobStore: SQLite or Firestore + Storage"]
    api --> dispatch["Local executor or Cloud Tasks"]
    dispatch --> runner["AnalysisRunner"]
    streamlit["Streamlit"] --> container["Container: shared composition root"]
    runner --> container
    container --> bo1["BO1 pipeline"]
    container --> bo3["BO3 service + inverse solver"]
    bo1 --> node["Champions Node calculator"]
    bo3 --> node
    runner --> jobs
```

## Runtime interactions

Arrows show calls between components and external systems, not import direction.
The Streamlit viewer consumes parsed replay snapshots. The importer reads published
Showdown data and validates order before analysis; it does not invoke an LLM.

```mermaid
flowchart LR
    subgraph presentation ["Presentation"]
        ui["Streamlit: BO1, BO3 and battle viewer"]
    end
    subgraph application ["Python application"]
        importer["SeriesReplayImporter"]
        series["Bo3AnalysisService"]
        single["BO1 pipelines: ADK, LangChain or native"]
        evidence["GroundTruthAssembler"]
        inverse["Bo3InferenceCoordinator"]
    end
    subgraph infrastructure ["Adapters and workers"]
        calc["Forward and candidate calc adapters"]
        worker["Node workers: Champions damage and speed engine"]
        meta["Chaos adapter"]
        strategy["Strategy adapters and optional Node dex"]
        provider["LLM provider adapters"]
    end
    subgraph external ["External systems"]
        showdown["Public Showdown replays"]
        firestore["Google Cloud Firestore"]
        smogon["Official Smogon data"]
        llm["Gemini or OpenAI"]
    end
    ui --> importer
    importer --> showdown
    ui --> single
    ui --> series
    importer -->|"validated ordered games"| series
    series -->|"isolated game reviews"| single
    series --> inverse
    single --> evidence
    evidence --> calc
    evidence --> meta
    evidence --> strategy
    inverse -->|"typed integer damage support"| calc
    calc -->|"JSON-line IPC"| worker
    meta --> firestore
    strategy --> smogon
    single --> provider
    series -->|"typed series evidence"| provider
    provider --> llm
```

BO1 pipelines share `GroundTruthAssembler` for deterministic evidence. Selection
and explanation are separate model stages; ADK/LangChain explanation agents can
use read-only `damage_calc`, `chaos_meta_stats` and `smogon_strategy` tools.
The native backend calls the provider directly. BO3 first runs inverse inference,
including up to four independent Champions table workers, then starts isolated
game reviews in parallel. Each BO3 review prefetches full-roster metagame and
strategy data during model selection. The assembler joins that context with the
validated selection, calculates the same turn evidence and publishes it to the
series coordinator. The series summary can run while the game explanations
continue; the complete result waits for all of them. Neither the summary nor
numeric tables are inferred from generated game prose.
Immediately after inverse inference, an optional application callback publishes
the typed series evidence and stat-point results on the Streamlit script thread.
The full-screen import/calculation loader closes, the verified tables render,
and an inline status follows the later AI work. The callback never runs inside
parallel game-review workers; a model failure leaves the published deterministic
result visible in that UI attempt. The series still consumes one analysis slot
and returns one complete result only after all game reviews and synthesis finish.
In Gemini BO3, the presentation passes a request-local Low or Medium thinking
choice into the composition root. The ADK and LangChain game models and the
direct Gemini series-summary provider receive the same setting; Low is the
default. The deterministic inverse solver and BO1 model configuration do not
read this choice. OpenAI keeps its own provider behavior.

## BO1 review and answer checks

For questions about the game, code writes every fact and reason, and the model only
selects which ones to show. Its own text is never printed (ADR-097). That call has its
own short prompt and no tools (ADR-099). These answers are in English. Some questions about something else are also answered by code,
with no explanation call: what another item would have changed, how two Pokemon compare one on
one, and what a Pokemon usually runs (ADR-105). Other questions get a free-text answer with a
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

The question decides whether the answer has a Turning point section
(`asks_turning_point`, ADR-087). Known bugs and open items are in ADR-089.

## BO3 game-review scheduling

The arrows below are data dependencies. The two branches from a validated game
run concurrently. A selected focus outside the prefetched species causes a
sequential recomputation, preserving the previous evidence semantics. BO1 keeps
the sequential selection-then-evidence path.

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

The worker pool hosts both the forward calculator and candidate-support commands.
Reverse inference reuses the same Champions engine through `CandidateProjectionPort`.
`calcRolls` skips description and KO-analysis overhead. A separate Node dex worker
can retrieve optional official Smogon data. Chaos usage and enabled quota storage
use Firestore; a bounded local index stores verified public series links, not
private replay content. Ephemeral local caches do not imply cloud durability.

## Dependency direction

```mermaid
flowchart LR
    uiLayer["UI"] --> services["Application services"]
    services --> domain["Domain models, rules and Protocol ports"]
    adapters["Infrastructure adapters"] -->|"implement ports"| domain
    container["Container composition root"] -.->|"injects"| services
    container -.->|"constructs"| adapters
```

| Responsibility | Source |
|---|---|
| Game/series contracts, Champions rules and ports | `src/domain/models.py`, `series.py`, `champions.py`, `interfaces.py` |
| Inference contracts, legal families, HP compatibility and graph components | `src/domain/bo3_inference/` |
| BO1 evidence and interchangeable orchestration | `src/services/ground_truth.py`, `analysis_service.py`, `adk_orchestrator.py`, `langchain_orchestrator.py` |
| BO1 evidence for coaching | `src/services/turning_point.py`, `wasted_actions.py`, `side_labels.py`, `decision_review.py` |
| Explanation modes: choice, prompt, input and validation | `src/services/explanation.py` |
| BO1 code-written reviews: facts, advice rules, selection and rendering | `src/domain/review_facts.py`, `src/services/review_facts.py`, `review_answer.py` |
| BO1 lookups: recognized questions and code-written answers | `src/domain/lookups.py`, `src/services/lookup_questions.py`, `lookup_answers.py` |
| BO1 free-text answer checks and correction note | `src/services/answer_checks.py`, `side_attribution.py`, `faint_timing.py`, `action_claims.py`, `turning_claim.py`, `damage_wording.py`, `advice_claims.py`, `advice_scope.py` |
| Coaching validation | `scripts/coaching_testbench.py`, `scripts/coaching_checkup.py`, `scripts/review_testbench.py` (reviews), `scripts/review_audit.py` (facts against the log) and `scripts/testbench_corpus.py` (real games) |
| React/FastAPI beta | `src/api/`, `web/` |
| BO3 context prefetch and isolated game sessions | `src/services/evidence_prefetch.py`, `series_analysis.py`, `bo3_evidence_publication.py` |
| Progressive deterministic BO3 presentation | `src/services/series_analysis.py`, `src/ui/series.py`, `src/ui/loading.py` |
| Reverse search, local proofs, component solving and checkpoints | `src/services/bo3_inference/` |
| Public series acquisition and remembered public links | `src/services/series_import.py`, `src/adapters/showdown_series_gateway.py`, `src/adapters/series_replay_index.py` |
| Replay parsing and viewer snapshots | `src/adapters/parsers/showdown_log/` |
| Forward/candidate engine adapters, teamsheets and model tools | `src/adapters/calc/`, `teamsheet/`, `llm/evidence_tools.py` |
| Shared mechanics and JSON-line worker dispatch | `node_calc/src/calcEngine.js`, `candidateSupport.js`, `node_calc/calc_server.js` |
| Composition and presentation | `src/services/container.py`, `src/ui/` |

Domain code has no adapter or service dependency. Services consume domain ports;
`Container` is the composition root that knows concrete adapters;
`tests/test_layer_boundaries.py` enforces the dependency rule. The UI invokes
application use cases and renders typed results. Ports and Adapters separates
external formats; immutable value objects/checkpoints, candidate factories and
memoized projections preserve the same inference semantics across backends.

## BO3 inverse flow

```mermaid
flowchart LR
    input["Ordered BO3 replays and optional teamsheet"] --> validate["Validate Champions rules and series identity"]
    validate --> facts["Read public declarations and causal battle state"]
    facts --> eligible{"Damage observation supported?"}
    eligible -->|"yes"| components["Keep shared profiles coupled; split independent components"]
    components --> profiles["Generate legal stat-point and nature families"]
    profiles --> calc["Champions calcRolls: nature, item, ability and field"]
    calc --> match["Match observed integer or rounded HP changes"]
    match --> checkpoints["Before and after checkpoints with ranges and joint examples"]
    eligible -->|"no"| unresolved["Record unsupported observation; preserve unresolved profiles"]
    unresolved --> checkpoints
    checkpoints --> coach["Typed tables and BO3 coaching"]
```

1. Validate one to three ordered Champions games: same players/regulation,
   consistent registered previews, no games after two wins.
2. Extract public declarations and event-time observations with audience and
   availability. A declared nature/item is a fact; a metagame profile is a prior.
3. Generate legal native stat-point families: 0-32 per stat, at most 66 total;
   IVs are fixed at 31. Unmeasured axes retain legal completions, not assumed zeros.
4. Evaluate supported damage under its actual HP, boosts, weather, terrain and
   other modeled state. Exact HP and rounded public HP have different constraints;
   KO damage is censored. Unsupported mechanics cannot eliminate candidates.
5. Preserve correlations within each connected profile component. Solve disjoint
   components independently, retain exhaustive local proofs, and bound assignments,
   engine calls, time and cache size. Partial search cannot establish uniqueness.
6. Publish before/after checkpoints, outer ranges and compatible joint examples.
   Samples are not exact full spreads. Carry constraints only under registered-set
   continuity; reset runtime state and exclude future/private knowledge.

BO1 does not invoke this inference context. Speed inference remains deferred;
attributed critical hits and stable-state logged multi-hit totals have modeled
support, while unsupported mechanics remain explicit. Numerical BO3 investment belongs to typed
tables; explanation guards omit repeatedly unvalidated allocation prose while
preserving computed results. Unsupported mechanics still fail closed.
Full methodology and limitations: [BO3 inference](bo3-inference/README.md).

## Diagram maintenance and validation

Canonical Mermaid sources: [runtime](diagrams/architecture.mmd),
[dependency direction](diagrams/dependencies.mmd), [BO1 flow](diagrams/bo1-architecture.mmd),
[BO3 flow](diagrams/bo3-inference.mmd) and [game-review scheduling](diagrams/review-prefetch.mmd).
The README and this document embed the BO1 and review-scheduling diagrams. Keep those
blocks and the [HTML viewer](architecture-blueprint.html) synchronized when wiring
or responsibilities change. The HTML viewer needs network access to load Mermaid;
Markdown and `.mmd` sources remain readable offline.

The old `fig2-containers.svg` and `fig3-components.svg` are historical illustrations
and are not the current architecture reference. For validation evidence, see
[the BO3 snapshot](bo3-inference/validation/README.md) and
[archived log-grounded measurements](validation-evidence.md). Architectural
decisions remain in [ADR.md](../ADR.md).
