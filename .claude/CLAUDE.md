# CLAUDE.md — ProfessorVGC

> Project memory for AI assistants (Claude in VS Code, Claude Code, etc.).
> **Language policy: this file, all code, identifiers, comments, prompts and docs
> are written in ENGLISH**, because the project targets the international dev
> community. Keep it that way in every change.


> **The React app is the product (ADR-131).** `web/` (React) with `src/api` (FastAPI) is the version we prioritize and run; the Streamlit UI (`src/ui`) is deprecated. Every user-visible change must reach the React app (through `src/api/projection.py` and `web/src`) and be checked there, in a real browser, before it is called done. Do not start the Streamlit app to test or demo; Streamlit gets no new features, only fixes that keep it running.


## 1. What this project is

ProfessorVGC (the product name) analyzes Pokémon **VGC**
battles. It combines:

- a **deterministic** layer — exact damage/speed from Smogon's `@smogon/calc`
  (via a Node subprocess) plus a structured reconstruction of the battle log;
- a **probabilistic** layer — metagame usage stats (Smogon *Chaos* files and the
  official `@pkmn/smogon` data) for likely sets, threats and synergies;
- an **LLM orchestration** layer (Google ADK by default; LangChain or native) that turns the above into
  a natural-language coaching explanation.

The guiding principle: **the LLM explains ground truth; it never invents it.**

**BO3 context (ADR-061, replaced by ADR-112/114):** BO3 models receive only fact catalogs, never the full
inference or calculation evidence; full DTOs stay in results.

**Game boundary (ADR-043):** the application supports Pokemon Champions VGC
regulations only. Mega Evolution is the only permitted special battle mechanic.
Reject foreign formats/mechanics before any model call; filter external knowledge
and fail closed if generated text still references unsupported mechanics after
one correction. Missing Champions calc support never falls back to another game.

**Reverse narrowing (ADR-058):** active Fairy/Dark Aura is an event-time global
calculator input, including passive allies. Resolve Mega abilities from the engine
catalog; retain exclusions for Aura Break and ambiguous multi-target aura-holder KO
timing. Prioritize affordable registered cross-game factors without bypassing budgets
or causal checkpoints. Compare inferred native bounds and raw attribute envelopes
with declaration-only baselines using inclusive integer counts. A reduction is
outer-interval narrowing, never confidence, joint-family count or hidden-set accuracy.

**BO3 table concurrency (ADR-071):** Independent exact per-hit tables may run on
up to four Node workers through the optional batch port
(`PROFESSORVGC_BO3_TABLE_WORKERS`, default 4). Associate responses with
their original observation IDs before series propagation; preserve checkpoint
order, unknown cells as feasible and the existing inference deadlines. The
single-table port and BO1 calculator behavior remain available.

**BO3 synthesis overlap (ADR-072):** The shared evidence assembler publishes
typed per-game evidence into the current request scope before game narration.
The series summary may start after all games have published, concurrently with
their explanation calls. It never consumes generated game answers or later
knowledge for an earlier checkpoint. Await all reviews before returning the
result. Disable with `PROFESSORVGC_BO3_OVERLAP_SYNTHESIS=false` if provider
concurrency is limited; BO1 has no publication subscriber.

**BO3 review context prefetch (ADR-073):** Start full-roster metagame and strategy
lookups after replay preparation, concurrently with matchup selection in each
isolated game review. Reuse the typed result only when the selected focus and
regulation format match; otherwise load the ordinary context. Keep BO1 sequential
and preserve evidence parity across ADK, LangChain and native. Disable with
`PROFESSORVGC_BO3_PREFETCH_CONTEXT=false` when provider concurrency is limited.

**BO3 Gemini depth (ADR-074):** The UI defaults to Low and offers Medium for
Gemini BO3 only. Carry the selected thinking level into both game-review agents
and the direct series-summary call for ADK, LangChain and native. Keep it scoped
to one pipeline instance; BO1, OpenAI and deterministic inference retain their
existing behavior. Do not claim a speedup without a matched latency and
faithfulness comparison.

**BO3 progressive evidence (ADR-075):** Publish the validated score, typed
inverse bounds and damage citations on the Streamlit script thread immediately
after deterministic inference, before any game-review model call. Dismiss the
full-screen loader and keep an inline AI status until the complete result has
rendered. The callback is request-local and never calls Streamlit from parallel
workers. Retain verified evidence if later narration fails; do not present
unresolved bounds as exact spreads or spend an extra quota slot.

**Attack semantics (ADR-059):** reverse inference is not aura-specific. Native move
metadata identifies real offensive/defensive axes, stat ownership, HP/speed inputs,
fixed damage and conditional categories. Criticals are side/target-qualified.
Stable-state multi-hit support requires a logged legal count, independent native
roll sums and surviving intermediate prefixes; never use flattened one-hit arrays
as totals. Reactive items/abilities, critical mixtures, healing/residual interleaving
and missing causal counters remain explicit exclusions. `npm --prefix node_calc run
audit:inverse` inventories the installed catalog; eligibility is not accuracy or
proof of legal species/move combinations. Preserve BO1 default calculator behavior.

**BO3 (ADR-043):** `domain/series.py` and `services/series_analysis.py` define a
separate use case over the unchanged BO1 pipeline contract. Accept 1–3 ordered
replays, validate all before quota/model calls, follow players by normalized name
(p1/p2 may swap), require one regulation and consistent declared team previews,
stop at two wins. Keep incomplete series explicit. Per-game state and memory are
isolated; `series_context.known_before` contains only earlier observed reveals,
never later knowledge or Chaos guesses. Synthesize typed evidence, not generated
answers. `Container.validate_series` / `build_bo3_pipeline` expose this flow;
the UI has explicit BO1/BO3 modes with separate result and replay-stepper state.

---

## 2. Methodology (agreed and approved in conversation) — read first

These are hard invariants. Do not regress them.

1. **Determinism vs. probability are separated.** Damage, speed and “what actually
   happened” are deterministic and come from the engine/log. Sets/threats/synergy
   are probabilistic and come from Chaos/Smogon stats. Never mix the two sources
   of authority.
2. **The battle log is ground truth for ordering and causality.** The parser
   reconstructs an ordered timeline of actions; the LLM must follow it exactly and
   never assert who moved first / who KO'd whom beyond what the timeline shows. A
   Pokémon with no `used <move>` line before it faints did **not** act.
3. **Speed and damage are field-aware — at the moment of each move.** Weather,
   terrain, Tailwind, Trick Room, Reflect/Light Screen/Aurora Veil, Helping Hand,
   Friend Guard, plus each Pokémon's status, held item (revealed / consumed /
   Tricked) and current HP are taken from the log **as they were when that move
   was used** (the parser stamps a `BattleSnapshot` on every move event) and
   passed to the engine. A later turn's state is never applied to an earlier
   turn — nor a later move's state to an earlier move of the same turn (Tailwind
   or Trick Room set mid-turn applies from that move on). Gravity, Magic Room and
   Wonder Room reach the engine too. Speed results report *who moves first*
   (Trick Room inverts) and list the conditions. The whole-game spotlight
   verdicts (`MatchupEvaluator`) are a **neutral baseline** instead — no weather,
   terrain, screens, Tailwind, Trick Room, stages or status, full HP — because no
   single moment's state applies to a whole game (ADR-038).
4. **Per-turn verification (feedback loop).** For every move actually used, the
   engine is re-consulted **turn by turn** under that move's battle state —
   projected damage vs. the logged result (KO text from the target's real HP),
   the speed order, better confirmed moves into **every** opposing target,
   incoming KO threats, and Protect / switch / speed-control options built only
   from moves and Pokémon confirmed this game. The ground truth is not compiled
   once for the whole game.
5. **Matchups are cross-side only.** The 1st AI (selection) may never pair two
   Pokémon from the same roster; a deterministic guardrail enforces it. A Pokémon is
   identified by player + species, never by species alone: both sides can bring the
   same one (ADR-093). BO3 inference uses participant + roster slot.
   Only free text asks the model for a selection: reviews and lookups get a deterministic
   plan of every cross-side matchup, because their output does not depend on it (ADR-128).
   Free text gets full checks for the turns its question needs (`turns_for_question`) and every
   other move as `summary_only` (never dropped: the model invented dropped moves, ADR-130); JSON
   sent to a model is compact. Measure such changes with `scripts/orchestrator_report.py` and
   `scripts/free_text_judge.py`. Web workers reuse one container per thread and record job
   timing (ADR-129); measure with `scripts/web_job_timing.py`. At startup one job thread runs a code-written lookup on
   `src/api/warm_up_replay.json` to pay the first job's imports and connections (ADR-134).
6. **Metagame context covers all in-play Pokémon** (both sides), not just the
   leads or the selection focus.
7. **Chaos rating tiers.** Use the **highest** rating cutoff (e.g. `-1760`) as the
   *ideal* suggestion, and also surface the **current** bracket that the match's
   rating falls into (`cutoff <= rating < next cutoff`).
8. **Regulation boundary (ADR-035).** Every analysis is bound to ONE regulation:
   the one the controller pins (`PROFESSORVGC_REGULATION=mb|mc|<format id>`, or
   the UI sidebar), or the replay's own in `auto` (Bo3 shares its Bo1 data). All
   data is queried with that regulation's format only — an explicitly requested
   format is never swapped for "the newest", the agent tools are bound to it, and
   a Chaos tier whose `info.metagame` names another format is rejected. Pinned:
   no fallback to any other regulation and a replay from another regulation is
   refused (`RegulationMismatchError`) before any LLM call. Auto: older
   regulations of the same game may fill gaps, up to
   `PROFESSORVGC_REG_FALLBACK_DEPTH` (3), never a newer one. Pokemon outside the
   regulation's own usage data are filtered from the evidence, and the answer is
   checked by `RegulationGuard` (one automatic correction, then a user warning).
   Pokemon in the game itself, battle formes (a Mega) included, are never flagged.
   A game with custom rules that change legality (anything but best-of and open
   team sheets) gets a notice that its legality may differ (ADR-116).
9. **Official Smogon data is preferred for strategy prose.** When enabled,
   `@pkmn/smogon` `analyses` provide natural-language strategy; `stats` drive
   team-synergy suggestions; `sets` drive moveset/item/ability/EV advice. Chaos is
   the fallback. Everything degrades gracefully if the network is down.
10. **No placeholder code.** Every file is complete and runnable. Typed contracts
    (Pydantic v2) at every boundary. Tests accompany features.

---

## 3. Architecture & layers (Clean Architecture + SOLID)

Dependencies point inward. Business code depends only on **Protocols** in
`src/domain/interfaces.py`; concrete adapters are injected at the single
composition root `src/services/container.py`.

| Layer | Package | Rule |
|-------|---------|------|
| Domain (core) | `src/domain` | Pydantic models, Protocols, exceptions. Zero framework deps. |
| Adapters (infra) | `src/adapters` | Chaos, Showdown parser, Node calc IPC, Smogon (Chaos-derived + official), OpenAI/Gemini, LangChain, memory, generic Node IPC. |
| Services (use cases) | `src/services` | Orchestration (native + LangChain), selection, matchup eval, turn simulator, suggestions, DI container. |
| Presentation (primary) | `src/api`, `web` | FastAPI jobs + React over the same services: THE product (ADR-076, ADR-131, §25). |
| Presentation (deprecated) | `src/ui` | Streamlit. Kept running, no new features (ADR-131). |
| Polyglot subsystem | `node_calc` | Node workers: `@smogon/calc` (damage/speed) and `@pkmn/smogon` (official data), each behind a stdin/stdout IPC boundary. |

**Ports (Protocols):** `LogParser`, `MetaStatsProvider`, `CalcEngineAdapter`,
`StrategyKnowledgeProvider`, `SmogonSuggestionSource`, `PromptRepository`,
`EmbeddingProvider`, `ConversationMemory`, `LLMProvider`, `SelectionStrategy`,
`AnalysisPipeline`.

**Three interchangeable orchestrators** behind `AnalysisPipeline`:
`AdkAnalysisOrchestrator` (Google ADK, default), `LangChainAnalysisOrchestrator`
(LCEL) and `AnalysisService` (native). All three receive the same injected
`GroundTruthAssembler` (`src/services/ground_truth.py`), which builds the typed
`AnalysisEvidence` once — so switching orchestration never changes a damage roll
(pinned by `tests/test_backend_parity.py`). Each orchestrator only owns how it
runs selection and explanation. The agents' tools are one framework-agnostic
core (`EvidenceTools`) wrapped per framework and injected by the container.
No module in `src/services` or `src/ui` imports `src/adapters`; only the
container does. `src/api` follows the same rule, and
`tests/test_layer_boundaries.py` enforces it (ADR-091).

---

## 4. Directory map

```
professor-VGC/
├── node_calc/                      # Node subsystems
│   ├── calc_server.js              # @smogon/calc IPC (damage, field-aware speed, moveInfo, formeResolves)
│   ├── smogon_dex_server.js        # @pkmn/smogon IPC (analyses/sets/stats/species)
│   └── src/{calcEngine.js,smogonDex.js}
├── src/
│   ├── domain/{models,interfaces,exceptions,replay_view_models}.py
│   ├── adapters/
│   │   ├── parsers/showdown_parser.py        # input shapes (replay JSON / raw log / team JSON)
│   │   ├── parsers/showdown_log/             # the ONE log parser: GameState + the panel's BattleReplay
│   │   │                                     #   (protocol, roster, timeline, combatants, field_ledger,
│   │   │                                     #   state, replay_frames, handlers/, reader)
│   │   ├── replay_url_fetcher.py             # Showdown replay URL -> replay JSON
│   │   ├── calc/smogon_calc_adapter.py       # Python side of @smogon/calc IPC (CalcField -> engine field)
│   │   ├── chaos/{chaos_repository,chaos_adapter,chaos_tier_index,firestore_chaos_repository,species_normalize}.py
│   │   ├── smogon/{smogon_strategy_adapter,smogon_dex_adapter,composite_strategy,semantic_strategy_retriever,archetype_signals}.py
│   │   ├── llm/{openai_provider,gemini_provider,langchain_provider,adk_provider,base}.py
│   │   ├── llm/{openai,gemini}_embedding_provider.py
│   │   ├── llm/evidence_tools.py             # the agents' 3 tools, framework-agnostic
│   │   ├── llm/{adk_tools,langchain_tools}.py  # thin per-framework wrappers of evidence_tools
│   │   ├── llm/prompts/{*.txt,__init__.py}   # prompt artifacts + FilePromptRepository
│   │   ├── memory/conversation_memory.py
│   │   ├── usage/firestore_usage_quota.py     # daily quota counters (ADR-036/140)
│   │   ├── firestore_client.py                # shared Firestore client factory
│   │   └── node_ipc.py                        # generic Node IPC client
│   ├── services/
│   │   ├── ground_truth.py                   # GroundTruthAssembler -> AnalysisEvidence (shared by all backends)
│   │   ├── analysis_service.py               # native pipeline
│   │   ├── langchain_orchestrator.py         # LCEL pipeline
│   │   ├── adk_orchestrator.py               # Google ADK pipeline (default)
│   │   ├── selection_service.py + selection_logic.py   # 1st AI + cross-side guard
│   │   ├── matchup_evaluator.py              # deterministic verdicts (neutral field, mirror-safe set index)
│   │   ├── turn_simulator.py                 # per-move ground-truth verification + Protect reads
│   │   ├── battle_moment.py                  # MoveMoment: battle state at one move (field, HP, status, items)
│   │   ├── decision_review.py                # incoming threats + Protect/switch/speed-control options
│   │   ├── battle_context.py                 # rosters/candidates/outcome summary
│   │   ├── turning_point.py                  # BO1 decisive turn + whether the question asks for it
│   │   ├── wasted_actions.py, side_labels.py # BO1 lost actions / partner synergies; owner names
│   │   ├── explanation.py                    # explanation modes: choice, prompt, input, validation (ADR-098)
│   │   ├── lookup_questions.py, lookup_answers.py # BO1 answers with no explanation call (ADR-105)
│   │   ├── game_log_answers.py               # one turn, faint, set, luck from the log (ADR-145)
│   │   ├── question_topics.py, topic_answers.py, asked_facts.py # what a question asks for, and its facts (ADR-146)
│   │   ├── follow_ups.py            # completes a follow-up from the earlier questions (ADR-147)
│   │   ├── judgement_questions.py, direct_answers.py # which judgement is asked for, and its short answer (ADR-148)
│   │   ├── review_facts.py, review_answer.py # BO1 code-written reviews (ADR-097)
│   │   ├── answer_checks.py                  # BO1 narration checks entry point + the correction note (ADR-090)
│   │   ├── {side_attribution,faint_timing,action_claims,turning_claim,damage_wording,order_claims,advice_claims,advice_scope}.py  # BO1 answer checks
│   │   ├── concept_tracking.py               # recurring-topic signal from memory
│   │   ├── suggestion_service.py             # improvement intent + sets/stats
│   │   ├── usage_quota.py                    # daily quota per visitor and site (ADR-036/140)
│   │   └── container.py                      # composition root (DI) — the only service that imports adapters
│   ├── api/                                  # FastAPI beta: jobs, projections, worker (ADR-076)
│   ├── ui/app.py                             # Streamlit entry point (+ theme, landing, loading, battle_panel, results, audio, icons)
│   └── config.py                             # env-driven Settings
├── data/chaos/                     # raw Chaos dumps for the offline Firestore tooling (never edit)
├── data/replays/                   # optional replay dataset
├── sample_data/                    # bundled sample chaos + replay
├── scripts/                        # usage data download, Firestore sync, faithfulness benchmark, coaching testbench + checkup, reference set
├── tools/bo3_sim/                  # simulated series with known spreads (ADR-077)
├── web/                            # React client of the API (beta)
├── tests/                          # pytest (fakes; no network/keys needed)
├── ADR.md                          # architecture decision records
├── DATA.md                         # data layout + tiers + fallback + official Smogon
└── CLAUDE.md                       # this file
```

---

## 5. Configuration (environment, prefix `PROFESSORVGC_`)

Read by `src/config.py` (`Settings`, pydantic-settings; `.env` supported).

| Var | Default | Purpose |
|-----|---------|---------|
| `PROFESSORVGC_ORCHESTRATOR` | `adk` | `adk` (Google Agent Development Kit), `langchain` (LCEL) or `native`. |
| `PROFESSORVGC_DEFAULT_PROVIDER` | `gemini` | `openai` or `gemini` (BYOK). |
| `PROFESSORVGC_OPENAI_API_KEY` / `PROFESSORVGC_GEMINI_API_KEY` | — | Bring your own key. |
| `PROFESSORVGC_OPENAI_MODEL` / `PROFESSORVGC_GEMINI_MODEL` | gpt-6-luna / gemini-3.5-flash | Model ids. Every OpenAI call goes out with reasoning off (`openai_reasoning`, ADR-157), or `temperature` and tools are refused. Gemini model is validated at Settings CONSTRUCTION time (a `field_validator`, `src/config.py`) — this project requires 3.5+; an older id fails immediately at app startup, not lazily on first Gemini call. `require_modern_gemini_model` (`src/adapters/llm/base.py`, reusing the same parser) re-checks at every point-of-use as defense in depth against an already-running process holding a stale cached `Settings`. |
| `PROFESSORVGC_BO3_PARALLEL_REVIEWS` | `3` | Concurrent BO3 game reviews (1-3, ADR-069); `1` restores sequential calls if the provider rate-limits. |
| `PROFESSORVGC_REGULATION` | `auto` | Regulation controller: `auto` (the replay's own), `mb`, `mc`, or a full format id — pinned = that regulation's data and Pokemon only (ADR-035). |
| `PROFESSORVGC_REGULATION_FORMAT_PREFIX` | `gen9championsvgc2026reg` | Prefix that turns a short code (`mb`) into a format id. |
| `PROFESSORVGC_REG_FALLBACK_DEPTH` | `3` | Max previous regulations to search (auto mode only; pinned = 0). |
| `PROFESSORVGC_CHAOS_TOP_N` | `3` | Top-N kept per category. |
| `PROFESSORVGC_CHAOS_SOURCE` | `firestore` | Chaos usage data: `firestore`, or `local` = `data/chaos-cache/`, filled by `scripts/fetch_usage_data.py` (ADR-160). The local launchers pick `local` when neither this nor a project id is set. Never `data/chaos/`. |
| `PROFESSORVGC_FIRESTORE_PROJECT_ID` / `..._DATABASE_ID` / `..._CHAOS_COLLECTION` / `..._CREDENTIALS_PATH` | — / `(default)` / `chaos_tiers` / — | The Firestore Chaos data source. Credentials path empty = Application Default Credentials. |
| `PROFESSORVGC_GEMINI_DAILY_ANALYSIS_LIMIT` / `..._OPENAI_DAILY_ANALYSIS_LIMIT` / `..._TOTAL_DAILY_ANALYSIS_LIMIT` | `0` | Analyses per UTC day, counted in Firestore: per visitor (client IP or IPv6 /64, HMAC'd) for each provider, and in total for the site. `0` = unlimited, which the public cloud API refuses (ADR-036, ADR-140). |
| `PROFESSORVGC_USAGE_QUOTA_SECRET` / `..._USAGE_QUOTA_COLLECTION` | — / `usage_quota` | The secret keys the visitor HMAC and is required when a limit is set. |
| `PROFESSORVGC_USE_SMOGON_DEX` | `false` | Enable official `@pkmn/smogon` analyses/sets/stats. |
| `PROFESSORVGC_SMOGON_DEX_TIMEOUT_SECONDS` | `30` | Timeout for the dex worker. |
| `PROFESSORVGC_USE_SEMANTIC_STRATEGY` | `false` | Rank Smogon analysis passages against the question via embeddings (needs `USE_SMOGON_DEX=true`); see ADR-027. |
| `PROFESSORVGC_OPENAI_EMBEDDING_MODEL` / `PROFESSORVGC_GEMINI_EMBEDDING_MODEL` | text-embedding-3-small / models/text-embedding-004 | Embedding model ids. |
| `PROFESSORVGC_SEMANTIC_STRATEGY_TOP_K` | `3` | Passages kept per species after ranking. |
| `PROFESSORVGC_NODE_BINARY` | `node` | Node executable. |
| `PROFESSORVGC_CALC_GEN` | `9` | Legacy Smogon dex metadata generation; application damage/speed always use Champions generation 0. |
| `PROFESSORVGC_CALC_TIMEOUT_SECONDS` | `20` | Calc IPC timeout. |

---

## 6. Data layout (see DATA.md for full detail)

> **⚠️ NEVER edit, delete, "fix", reformat, or otherwise modify any file inside
> `data/chaos/` — for any reason, under any circumstances, even to "correct" a
> value that looks wrong.** These are raw, externally-sourced Smogon Chaos
> usage-stat dumps; this codebase only ever *reads* them (see `ChaosAdapter`/
> `ChaosRepository`). If a Chaos-derived number in the app looks wrong, the bug
> is in how the code parses/uses that file (fix the adapter/service code and
> add a test), or the file itself needs to be *replaced* by the user with a
> fresh dump from Smogon — an AI assistant must never hand-edit the JSON. This
> rule is absolute and does not get relaxed by a specific task's phrasing.

- **Chaos files:** name them `<metagame>-<ratingCutoff>.json`, e.g.
  `gen9championsvgc2026regmb-1760.json`, and drop all tiers in `data/chaos/`.
  The repository selects the *ideal* (max cutoff) and *current* (rating bracket)
  tiers and walks regulation fallback within the same game family.
- **Species name resolution** is case/forme-insensitive and trims trailing forme
  segments progressively (`Raichu-Mega-Y` → `Raichu-Mega` → `Raichu`).
- **Official Smogon (`PROFESSORVGC_USE_SMOGON_DEX=true`):** `analyses/sets/stats` fetched
  at runtime via `@pkmn/smogon`; needs network; falls back to Chaos when down.
- **Empty sections** mean the data isn't in the loaded files — add the right tier
  and/or previous-regulation files. It is a data-availability issue, not a bug.

---

## 7. The analysis pipeline (maps to the drawio flow)

```
replay JSON/log + question
  → LogParser.parse            (clean/determinism: rosters, ordered timeline, field, rating)
  → SelectionStrategy.select   (1st AI, memory-aware, cross-side matchups only)
  → GroundTruthAssembler       (shared by every backend; builds AnalysisEvidence):
      → MetaStatsProvider          (Chaos tiers + reg fallback; covers ALL in-play mons)
      → MatchupEvaluator           (damage + speed verdicts on a neutral baseline)
      → TurnReplaySimulator        (per move, at that move's battle state: projected-vs-actual,
                                    speed, alternatives into every target, KO threats,
                                    Protect/switch/speed-control options, Protect reads)
      → StrategyKnowledgeProvider  (official Smogon analyses → Chaos fallback)
      → [if requested] SuggestionService (official sets + usage stats: synergy/adjustments)
  → [BO1, about the game] code-written review (2nd AI only selects fact ids; §26)
  → otherwise: explanation (2nd AI) (memory-aware, ground-truth-locked prompt; agent
                                backends may call the read-only EvidenceTools)
  → regulation guard           (one correction, then a warning)
  → [BO1 free text] checks     (log + engine; one correction, then failed sentences removed; §26)
  → AnalysisResult             (UI DTO)
```

---

## 8. Determinism & anti-hallucination invariants (guarded by prompts + code)

- Timeline order **is** the move order; the explanation prompt forbids contradicting it.
- Speed verdicts carry `conditions` (Tailwind/paralysis/scarf/Trick Room) and mean
  “moves first”, not raw stat.
- An unrevealed spread is backed off the most-used Chaos spread (never invented);
  a Mega/forme uses its real stats when the engine knows it, otherwise the verdict
  carries a `stat_caveat`. The `description` string states the exact spread used.
- **Each game is calculated under its own game's rules:** Pokemon Champions
  formats use `@smogon/calc` generation 0 (stat points 0-32, Mega Sol, no Tera),
  chosen per game by `calc_generation(format_id)`; spreads stay in the EV scale
  in Python (stat points x 8) and the Node engine converts them back. Never
  write `gen or default`: 0 is a real generation (ADR-041).
- Usage data names abilities/items/natures by **id** (`lifeorb`), logs by display
  name (`Life Orb`): the Node engine resolves both through the dex, and Python
  compares them with `src/domain/names.to_id`, never as raw strings. A Mega /
  Primal always uses its own ability (ADR-039).
- Defensive advice (Protect / switch / speed control) is precomputed in
  `decision_options` from confirmed moves and brought Pokémon only; the prompt
  forbids recommending one that is not listed.
- Fainted-before-acting is explicit; never attribute a KO to such a Pokémon.

---

## 9. Maintainability patterns / how to extend

- **New LLM vendor:** add an adapter in `src/adapters/llm/`, register in
  `Container.build_llm` / `build_chat_model`. Nothing else changes.
- **New calc backend (Rust/HTTP/…):** implement `CalcEngineAdapter`, swap in the
  container. Domain/services untouched (polyglot isolation).
- **New orchestration backend:** implement `AnalysisPipeline` owning only
  selection + explanation; take the shared `GroundTruthAssembler`, a
  `PromptRepository` and (for agents) the injected tools; register in
  `Container.build_pipeline` and add it to `tests/test_backend_parity.py`.
- **New evidence:** add it once in `GroundTruthAssembler`/`AnalysisEvidence`
  (and `build_explanation_context` in `explanation.py`); every backend gets it.
- **New agent tool:** add a method to `EvidenceTools` (Gemini-safe signature:
  no default values); add its LangChain schema in `langchain_tools.py`.
- **New battle-log fact:** add a handler method to the matching group in
  `src/adapters/parsers/showdown_log/handlers/` (one method per protocol command); if a calc needs it, put it in the per-move
  `BattleSnapshot` and read it through `MoveMoment`.
- **Different meta source/schema:** implement `MetaStatsProvider` (a single
  `build_match_context`) and/or `StrategyKnowledgeProvider`; wire in the container.
- **Node subsystems** talk one JSON line in / one JSON line out via
  `src/adapters/node_ipc.py`. Network calls must return `{ok:false,error}` so the
  Python side can fall back — never let a subsystem crash the pipeline.
- **Style:** complete implementations (no TODOs), full type hints, Google-style
  docstrings, domain-specific exceptions (`ProfessorVGCError` subclasses), prompts in
  `src/adapters/llm/prompts/*.txt` (never hardcoded in logic).
- **Tests:** every feature has pytest coverage using fakes (no network/keys/Node
  required). Run `pytest -q` before committing. Keep the suite green.
- **Clean code — keep it lean (debuggability first):**
  - A comment states a non-obvious *why* in at most 2 lines. No incident
    stories ("reported", "confirmed live", "was X, now Y"): those go in the
    commit message or an ADR, and the comment cites it (`ADR-0NN`).
  - Docstrings: a one-line summary; `Args`/`Returns`/`Raises` only when not
    obvious from the signature. Don't restate the code.
  - **Docstrings the model reads are behavior, not docs:** `EvidenceTools`
    methods, `adk_tools.py` / `langchain_tools.py`, and Pydantic models used as
    `output_schema` / `args_schema`. Change them only on purpose.
  - Small functions with one job; no dead code (delete it, git keeps it).
  - CI's `lint` job runs `ruff check --select F` (unused imports/variables,
    undefined names) and `vulture src vulture_whitelist.py --min-confidence 80`.
    Whitelist a false positive with a one-line reason; never silence real dead code.

---

## 10. Bug-fix & feature log (chronological — the working branch)

1. **fix(parser):** full replay downloads (JSON with a `log` field) pasted as text
   raised “Replay contains no sides/teams”. String path now decodes then delegates
   to the dict path (which reads `log`). Moves attributed to the `|move|` mon.
   Descriptive parser errors + a UI tip.
2. **feat(analysis):** extract the battle **result** (winner, faints, rosters) as
   ground truth; enforce **cross-side** matchups; Chaos name resolution; `DATA.md`.
3. **feat(parser):** ordered **action timeline** to stop hallucinated causality
   (e.g. a mon that fainted before acting is shown as not acting).
4. **feat(context):** metagame context covers **all in-play** Pokémon, not the focus.
5. **feat(calc):** **field-aware** speed/damage — Tailwind, paralysis, Trick Room,
   weather; speed verdict = “moves first” + conditions.
6. **feat(chaos):** rating-tier selection (**ideal** high-elo + **current** bracket)
   and **regulation fallback** (same game, ≤3 regs) + progressive forme resolution.
7. **feat(analysis):** **per-turn** ground-truth verification (projected vs actual
   damage, speed each turn) — the feedback loop.
8. **feat(smogon):** official **`@pkmn/smogon`** `analyses/sets/stats` behind
   `PROFESSORVGC_USE_SMOGON_DEX`, with a composite strategy provider (official → Chaos).
9. **feat(orchestration):** third `AnalysisPipeline` backend, **Google ADK**
   (`AdkAnalysisOrchestrator`), made the **default** `PROFESSORVGC_ORCHESTRATOR`.
   Schema-constrained (`output_schema`) tool-less agent for selection; a bounded
   tool-calling agent for explanation, wired to the same three deterministic
   tools as the LangChain backend (`adk_tools.py` mirrors `langchain_tools.py`).
   Gemini goes through ADK's native model path; OpenAI goes through ADK's own
   documented `LiteLlm` wrapper. `native` and `langchain` remain fully available.
10. **feat(chaos):** optional **Google Cloud Firestore** backend for Chaos
    data (`PROFESSORVGC_CHAOS_BACKEND=local|firestore`, default `local`,
    zero behavior change). Tier/regulation-fallback selection was extracted
    into a storage-agnostic `ChaosTierIndex` shared by both
    `ChaosRepository` (local files) and the new `FirestoreChaosRepository`;
    `ChaosAdapter`/`ChaosStrategyAdapter` now accept either via a
    `ChaosRepositoryLike` Protocol, injected once and shared between them
    by `Container` (halves reads vs. each building its own). Storage layout:
    one tiny doc per tier, one doc PER SPECIES (keyed by a normalized id) so
    a lookup is always a single direct read, never a collection scan or a
    whole-tier download — see `firestore_chaos_repository.py`'s docstring.
    `scripts/migrate_chaos_to_firestore.py` populates it from the existing
    local files (read-only, never edits them).
11. **feat(config):** two hard guarantees, both enforced in code, not
    just config defaults: (a) `Settings.gemini_model` has a `field_validator`
    (`src/config.py`) requiring Gemini 3.5+ — fails at Settings CONSTRUCTION
    time (app startup), before any provider is even selected;
    `require_modern_gemini_model` (`src/adapters/llm/base.py`) re-checks at
    every point a Gemini client actually gets built, as defense in depth for
    an already-running process holding a stale cached `Settings`. (b) The
    `local`/`PROFESSORVGC_CHAOS_BACKEND` config knob was removed entirely —
    `Container.chaos_repository()` now unconditionally builds a
    `FirestoreChaosRepository`, with no fallback and no way to select local
    files for the live app. `ChaosRepository` (local files) and the
    `data/chaos/` directory remain relevant only to the offline migration/
    sync tooling (`scripts/migrate_chaos_to_firestore.py`,
    `scripts/sync_smogon_chaos_to_firestore.py`, each with its own
    `--source`/CLI-level default, not a `Settings` field anymore) and to
    this project's own fast, network-free tests — never wired into the
    running app itself anymore. **Replaced by ADR-160:** the app can read local files again.
12. **refactor(architecture):** one shared `GroundTruthAssembler` →
    `AnalysisEvidence` for all three backends (parity-tested); one
    framework-agnostic `EvidenceTools` core; `PromptRepository` and
    `SmogonSuggestionSource` ports in the domain (services/UI no longer import
    adapters); frozen value objects; parser, simulator and UI split into
    cohesive modules (ADR-030).
14. **feat(regulation):** regulation controller (`auto` / pinned Reg M-B / M-C),
    no "newest" default for a requested format, regulation-bound agent tools,
    rejection of Chaos tiers whose data names another format, legal-species
    roster (`RegulationRoster`) with evidence filtering and an answer guard,
    format read from the log's `|tier|` line, UTF-8 calc IPC (ADR-035).
13. **fix(analysis):** per-move battle state — weather wars, status from the
    turn it happened (cures removed), terrain/screens/Helping Hand/Friend
    Guard, revealed/consumed/Tricked items, current HP in KO chances
    (`BattleSnapshot`); weather was previously sent as Showdown ids that
    `@smogon/calc` ignored. Mirror-safe `(player, species)` set index; move
    category/Protect/speed-control from the engine (`moveInfo`) instead of a
    hand-kept list; incoming threats + Protect/switch/speed-control options and
    retarget alternatives per move (ADR-031).
14. **feat(quota):** per-visitor daily OpenAI quota for the public Cloud Run
    deployment (`UsageQuotaStore` port, `UsageQuotaService`, Firestore slot
    documents claimed with `create()`; refused over the limit, fail-closed)
    (ADR-036).
15. **fix(field):** whole-game verdicts on a neutral baseline (they used the
    longest weather/terrain, any Tailwind/Trick Room ever set and the end-of-game
    status); Tailwind/Trick Room per move, not per turn; Gravity/Magic Room/
    Wonder Room sent to the engine; Protosynthesis/Quark Drive activated
    (`boostedStat: 'auto'`); timeline headers show a replaced weather/terrain as
    `Sun → Rain` and mark an expiry (ADR-038).
16. **fix(calc):** abilities/items/natures back-filled from usage data (ids such
    as `lifeorb`, `scrappy`) were silently ignored by `@smogon/calc`; resolved
    through the dex now, Megas use their own ability, Friend Guard / Choice Scarf
    compared by id. Engine calibration 53.2% -> 55.5% non-KO, 86.5% -> 90.6% KO
    (paired McNemar p = 0.020) (ADR-039).
17. **fix(calc):** every calibration miss outside the EV/nature envelope traced:
    Illusion unmasked before parsing, nickname identity across Mega switch-ins,
    forme/Transform per move, attacker HP and fainted allies in the request
    (Eruption, Last Respects, Supreme Overlord), usage data from lower cutoffs
    and Megas' own entries, resist berries the log contradicts, Disguise, moves
    the engine cannot project refused; EV envelope pinned to the projection's
    request. Non-KO 57.7%, KOs 93.9%, unexplained misses 32 -> 2 (ADR-040).
18. **feat(calc):** Pokemon Champions formats calculated under Champions' own
    rules (`@smogon/calc` generation 0, stat points; `calc_generation`), per
    game; a generation of 0 no longer swallowed by `or` / `||`; a Pokemon or
    move missing from the Champions data was originally handled by a labelled
    fallback (ADR-041); ADR-043 removes that fallback and refuses the projection.
19. **fix(calc):** multi-hit moves report the total (not one hit's), projected for
    the hits the log shows (`|-hitcount|`); abilities revealed by `[from]
    ability: X` are used; guard recognizes Megas in prose and a legal Mega makes
    its base legal; spread moves that hit one target take no 0.75x; Ally
    Switch (`|swap|`) read; Psych Up, Stomping Tantrum / Temper Flare after a
    failed move, Focus Sash survivals as lower bounds; linters pinned. Method and
    corrections: ADR.md "Read first" (ADR-042).
20. **Later work** is recorded in the ADRs only: React/FastAPI beta (ADR-076), BO3
    validation (ADR-077), BO1/BO3 prompts, checks and coaching testbench (ADR-078 to
    ADR-088). **BO1 coaching bugs, fixes and open items: ADR-089.** Keep it up to date.

Test count grew alongside these.

---

## 11. Running & testing

```bash
python -m pip install -r requirements.txt
cd node_calc && npm install && cd ..     # @smogon/calc (+ @pkmn/* if using official data)
cp .env.example .env                     # fill a provider key; optionally enable smogon dex
python scripts/fetch_usage_data.py       # Smogon usage data, no Firestore needed (ADR-160)
pytest -q                                # all green; no network or keys required (Node tests skip without Node)
mypy src                                 # strict; CI runs both on Python 3.10 and 3.12
streamlit run src/ui/app.py
# Validation against REAL games (ADR-033):
python -m scripts.faithfulness_benchmark.replay_corpus --count 40          # public replays -> data/replays/cache
python -m scripts.faithfulness_benchmark.run_engine_calibration --chaos local   # projections vs real damage, no LLM
python -m scripts.faithfulness_benchmark.run_log_grounded --provider openai     # AI claims vs real damage (API calls)
python -m scripts.smogon_testbench                                       # one-on-ones vs Smogon's analyses, no LLM (ADR-149)
python -m scripts.smogon_pair_testbench --games 1                        # every reviewed pair in every wording, no LLM, minutes (ADR-159)
python -m scripts.smogon_team_testbench                                  # sets, partners and role tags vs Smogon, no LLM (ADR-158)
python -m scripts.smogon_text_judge RUN.json --out DIR                    # PAID: partners, sets and roles in free text vs Smogon (ADR-158)
# Node engine smoke test:
cd node_calc && npm run smoke
```

---

## 12. Environment constraints & known limitations

- **Official Smogon data needs network at runtime** (`data.pkmn.cc`). If blocked,
  the app falls back to the Chaos data automatically.
- **Projected per-turn damage** uses the revealed set where the log reveals it
  and the most-used Chaos spread otherwise; treat it as a baseline, not the exact
  roll (the prompt already frames it this way).
- **The local `data/chaos/gen9championsvgc2026regmb-*.json` dumps are singles
  (BSS) data**: their own `info.metagame` is `gen9championsbssregmb`. The code now
  rejects them (and any tier whose data names another format); replace them with
  the real VGC dumps from Smogon (`sync_smogon_chaos_to_firestore.py` reads Smogon
  directly). Never edit them by hand (§6).
- **Battle state is exact per move**, Tailwind and Trick Room included (ADR-038).
  Turn windows are only the fallback for a move without a `BattleSnapshot`.
- **Projected damage vs. reality** (ADR-042, `docs/validation-evidence.md`): on 40
  real Reg M-B games, within ±2pp ±5%, the projected range contained the real
  damage for 59.7% (95% CI 54.5–64.7%) of non-KO hits (Reg M-C: 66.8%). Misses
  outside any EV/nature spread: 0 (Reg M-B) and 1 (Reg M-C, Guard Split).
  Grounded vs raw-log-only claims, re-run 2026-10-20: 61.2% vs 52.2% (p = 0.013 counting
  claims as independent; not significant per game, ADR-124). Current product, 2026-12-02:
  135/135 vs 221/370, +40.3 points (95% CI 33.9–47.0 per game). These are historical runs:
  re-measure after a change to the code they cover. Report benchmark results pooled over
  distinct games, with 95% intervals, and test them per game
  (`scripts/faithfulness_benchmark/clustered_stats.py`): claims from one game are not
  independent. Treat projections as
  a baseline; the log's observed damage is what happened. Correctness claims
  about the AI must come from `run_log_grounded.py`, not the projection-based
  `run.py` (circular).
- **Switch options** are kept only when the strongest confirmed hits of both
  opponents, added up, leave the switch-in more than half the HP it came in with
  (ADR-085, ADR-144).
- **Projected damage is an estimate** (the log hides sets): say so wherever it is
  shown, and never present it as what happened (ADR-144).
- **Empty meta/strategy sections** = missing Chaos data (tier or
  previous regulation), not a code bug — load it with the scripts in DATA.md.
- The tier files shipped under `data/chaos/` are **samples** to demonstrate the
  mechanism; replace them with the real Smogon Chaos dumps for the format.

---

## 13. Contributing, branches and releases

Human contributors and AI assistants follow the same flow
(`CONTRIBUTING.md`): sync `master` (`git pull --ff-only`), branch as
`<type>/<short-kebab-description>` (`feat/`, `fix/`, `refactor/`, `test/`,
`docs/`, `chore/`, `ci/`), Conventional Commit messages, `git pull --rebase
origin master` again before opening the PR, one concern per PR, squash-merge
only after CI (pytest on 3.10/3.12, Node tests, `mypy --strict`) is green.
Never force-push `master`, never bypass checks. Security reports go through
`SECURITY.md`. The web app is published with `scripts/deploy_web.sh` from
`Dockerfile.web` (`docs/web-deployment.md`); `Dockerfile` is only the deprecated
Streamlit app. There are no
patch/bundle handoff scripts any more.


## 14. BO3 set inference (ADR-044)

Only `Bo3AnalysisService` invokes `Bo3InferenceCoordinator`; BO1 does not instantiate
this context. Domain contracts, legal candidate families, HP compatibility and
append-only checkpoints live in `domain/bo3_inference`. Application coordination,
causal observations, bounded joint search and historical projections live in
`services/bo3_inference`. Domain ports are `TeamSheetParser` and
`CandidateProjectionPort`; only Container wires concrete adapters.

- IVs are fixed at 31, not searched. Native stat points: cap 32/stat, total 66.
  Only the calc adapter converts to legacy `evs` transport (*8).
- Unknowns stay unknown; never fill them from Chaos. Preserve field provenance,
  audience and availability; future species/reveals cannot enter earlier checkpoints.
- Explicit registered-team continuity carries joint constraints and original traits,
  never runtime state. Otherwise candidates reset each game.
- Integer HP witnesses model public display rounding, candidate max HP, censored
  KO damage and exact HP mode. Unsupported observations cannot reject candidates.
- Bound assignments, engine calls, time and LRU memory. Samples cannot establish
  uniqueness or narrow global ranges. Preserve sound prior bounds on exhaustion;
  retain explicit conflicts and last valid ranges.
- Only eligible direct damage is used. ADR-059 added side/target-qualified critical hits
  and audited multi-hit totals (logged legal count, stable state). Critical mixtures
  and unstable or incomplete multi-hit states stay unresolved. Inferring Speed from
  move order remains deferred. The worker owns move eligibility. LLMs explain typed evidence;
  example families are not complete exact spreads. See `docs/bo3-inference/README.md`.

- Offline inference bench: `python -m scripts.bo3_inference_benchmark.run --out PATH`.
  CI runs the frozen corpus on Python 3.12. Inputs/results live under
  `docs/bo3-inference/validation`; regeneration is explicit. Engine consistency,
  independent analytic search checks and held-out game accuracy are distinct claims.


## 15. BO3 replay acquisition (ADR-045)

`Container.import_bo3_replays` wires `SeriesReplayImporter` to a domain-owned
`SeriesReplayGateway` implemented by `ShowdownSeriesGateway`. Acquisition is
request-scoped and separate from inference/analysis. The UI imports a room, any
replay or a batch, then lets the user review before Analyze BO3. Never consume
quota, call a model, log in, post chat or upload a replay during import.

Only numbered room/protocol metadata establishes series membership and game order.
Usernames alone never establish it. Missing slots stay missing; manual inputs
without metadata retain supplied order with a warning. Keep BO1 fetching stable.
Public room discovery uses a bounded guest WebSocket; expired rooms can fall back
to uploaded replay links and bounded public search. Hosts/IDs, redirects, sizes,
time and read counts are bounded. See `docs/bo3-import.md` for limits and tests.


## 16. Public BO3 sheets and local constraints (ADR-046)

`ReplayTeamSheetParser` extracts pre-battle `showteam` exports in BO3 only. Public
item/ability/move/nature fields retain source, audience, availability and `only_game`.
Never default a blank nature or redacted investment. Import prefills the form;
analysis re-extracts independently. Verified shared official BO3 room metadata can
establish registration continuity. Manual private facts remain private; conflicts
are refused. Cosmetic gender changes are irrelevant to registered investment.

Protect/Detect and modeled terrain/passive recovery do not disable later direct
hits. Keep genuinely unknown state excluded. Side/field protocol positions differ.
For large joint searches, one affordable exhaustive local factor after each game
can supply `necessary_local_bounds`; before-game checkpoints reuse prior proofs.
Local examples never become global joint evidence, and bounded coverage cannot
prove uniqueness/global feasibility. Local limits share projection/time budgets;
default projections 120,000, deadline 60 seconds, cache 4,096. Public-series
regression uses 60 seconds and has no hidden investment truth. See ADR-046.


## 17. Expired public BO3 room recovery (ADR-047)

Container injects `SeriesReplayIndex` via `JsonSeriesReplayIndex` at the Git-ignored
`.cache/bo3-series/index.json`. Remember only numbered references explicitly marked
public/no-password by the server, never private/unclassified links or full logs.
When a room is unavailable, re-fetch and revalidate indexed references; missing or
newly private games remain missing. Preserve original room errors when no index or
uploaded seed is known. Never guess IDs or read production data from test fixtures.
The index is bounded (64 series, 3 refs, 512 KB reads), atomic, and local to the
installation. Disk persistence does not imply cross-deployment/cloud durability.


## 18. BO3 damage samples and visible field (ADR-048)

Local factors group observations by Pokemon identities and measured stat axes,
intersecting each selected sample's supported rolls at its own runtime state.
Try full groups, affordable two-sample subsets, then single hits. Retain strict
resource limits, reported sample IDs, registered-team continuity and causal
checkpoints. Partial local searches never justify new bounds. Encore, Perish Song
counters and observed Follow Me/Rage Powder redirection do not alter direct-hit
damage; unknown effects and Substitute remain excluded.

Series coaching reserves numerical investment for typed inference tables. Its
allocation-notation guard requests one correction, then fails explicitly; it is
not a complete semantic factuality validator. BO1 narration remains unchanged.
The existing battle panel is visible beside the selected BO3 game's review,
before the series narrative, with independent persisted turn positions. Navigation
does not analyze again. The latest inference checkpoint opens by default.

Normalize the optional `move:` prefix on real `-singleturn` effects. Throat Chop
and Disable also constrain move choice, not observed direct damage. Public series
2702605271 freezes this protocol with twelve known natures and 4/5/2 eligible hits
verified by the real worker; its hidden investment is not evaluation ground truth.


### BO3 investment-unit boundary (ADR-048 follow-up)

Since ADR-112/114, BO3 answers are written by code, so no model prose can state an
allocation. Numerical investment is printed only from typed tables. `CandidateSummary`
validates native bounds within 0-32, without summing marginal maxima as a joint allocation.


## 19. Optimized BO3 inverse search (ADR-049)

Candidate projection uses Node `calcRolls`, sharing the existing calculation path
while omitting KO/description work. The forward calculator response stays stable.
Domain `observation_components` splits only disconnected hidden-profile graphs;
application `component_search` solves them with shared assignment and request-wide
engine/time limits. Never split shared combatants or recombine marginal ranges.
Multiply counts only for exhaustive components; report `search_components` and
preserve prior/local proofs when later work is bounded. All backends receive the
same inverse evidence before explanation; no free-form LLM numerical search.


## 20. Overview and architecture documentation

`README.md` is the concise product/setup entry point. `docs/architecture.md` is
the current runtime/dependency/BO3 reference; canonical Mermaid sources live in
`docs/diagrams/*.mmd` (runtime, dependencies, BO1, BO3, BO3 inference and
review scheduling). Keep embedded blocks
and `docs/architecture-blueprint.html` synchronized. Legacy fig2/fig3 SVGs are
historical, not current references. Archived explanation benchmark details live
in `docs/validation-evidence.md`; do not present them as current hidden-spread
accuracy. The implemented series format is BO3 (up to three games, two wins),
distinct from the bring-four rule within each VGC battle.


## 21. BO3 narration recovery and environment isolation (ADR-050)

BO3 narrator context omits numeric investment fields/prior spreads; full typed
result evidence retains them. After one failed correction, allocation-bearing
model prose is replaced entirely by an explicit notice, preserving deterministic
results rather than aborting a whole series. Foreign mechanics still fail closed.
Log omission reasons, never raw model text. BO1 narrative context stays unchanged.
Mechanical HP damage and explicitly labeled effective/base speed are not investment.
On Windows use `.venv-windows/Scripts/python.exe`; keep WSL `.venv` separate and do
not repair unrelated global packages by uninstalling dependencies used elsewhere.
See `docs/troubleshooting.md` for reproduction and validation commands.


## 22. BO3 six-attribute ranges (ADR-051)

`AttributeProjectionPort` and immutable envelopes derive all six raw level-50
attributes through the existing Champions worker. Bounds are conservative outer
ranges from native point ranges/natures, with per-endpoint budget legality; they
are neither observed stats nor joint examples. Keep raw attributes, native points
and effective battle values in separate units. Only base and already-observed
Mega forms appear at each checkpoint. The request cache/batch/profile limits bound
this extra work; engine failures never erase damage-inference results. BO1 does
not invoke this port. BO3 narrator context excludes numeric speed projections
and raw attribute envelopes; typed tables own attribute values.

## 23. Priority edge-case boundaries (ADR-053)

Parsed GameState carries replay_id and the first protocol started_at clock.
Series duplicate detection checks IDs and semantic content independently of
wrapper rating. Known battle clocks must not decrease; missing clocks limit
order verification, and upload times never establish battle chronology.
Set-HP updates all targets; faint markers are player-qualified. Copied abilities
remain runtime facts rather than original registered abilities. Inverse inference
rejects inconsistent HP transitions and preserves previous valid bounds when a
combined minimum exceeds 66 points. Recommendation context explicitly identifies
hypothetical advice for future team preparation, not original or between-game
registered investments. Never describe unresolved 0-32 marginals as a full spread.


## 24. Computed coaching findings (ADR-057)

Keep raw Chaos spreads and assumed-set Speed out of BO3 narration. Validated
checkpoint bounds may reach the model only through trusted_stat_spread_findings,
with native-point versus level-50 attribute units and explicit unresolved status.
Free-form prose remains numerically guarded; deterministic commentary alongside
answers owns printed stat values. Do not label nature/item lists as identified
spreads. Preserve game/phase scope and distinguish base declared abilities from
engine-derived observed Mega forme abilities. Exclusion reasons name unsupported
mechanisms rather than silently guessing their damage effects.

BO3 marginal endpoint proofs and partial exclusions follow ADR-062. Never treat them as complete joint spreads. Rage Fist uses observed Champions hits since latest switch, not legacy lifetime hits.

BO3 result display (2026-11-01): keep the loading context open through replay parsing, battlefield rendering, stat tables and series commentary, not only pipeline.analyze(). Existing-result navigation uses a display-only loading phase without rerunning inference or consuming quota. UI regression checks loading remains active inside the result renderers.

Series-local evidence retrieval follows ADR-064: fresh SeriesEvidenceIndex per analysis, participant/slot identity, causal cutoffs, preserved runtime requests, no persistent spread memory. Keep raw evidence_retrievals out of LLM prompts. Query matches are not certified constraints.

BO3 answers are written by code (ADR-112, ADR-114). Each game gets the BO1 review catalog. The series summary
(`series_facts.build_series_catalog`) adds the score, each game's leads and Pokemon brought, and the opposing Pokemon
that made the most knockouts across the games; each game line lists what changed since the game before, and
"Before game N" advice is built from games 1 to N-1 only (ADR-137, tested by swapping games); game facts keep their game, and a player is named, never p1/p2, because
sides swap between games. The model only returns fact ids. Code prints the required findings of the verified claim plan
(ADR-065) after the facts. `scripts/series_audit.py` checks every series fact against the logs and must never import
`src`; add a format there, with a wrong version the tests catch, whenever a series fact is added or reworded.

Champions HP and search fairness follow ADR-066: public HP floors, clamps alive values to 1%, treats 100% as full, and preserves 20/50 boundary color suffixes. Never apply generic ceil witnesses. Enforce per-game reservations at ProjectionBudget.project so fallback search cannot exhaust later games. Known-spread fixtures are validation-only; blind inference reads public logs, not their truth file.

Direct Gemini completion deadlines follow ADR-067: configurable 90s per attempt / 180s total per complete(), shared monotonic budget including backoff, at most three transient attempts, SDK retries disabled. BO3 synthesis uses this provider independently of the ADK per-agent ceiling. Preserve stage-specific transport errors and never silently shorten causal evidence to work around timeouts.

Spread search follows ADR-068: exact per-hit Node tables (`candidateTable`, at most three axes) intersected by arc consistency and the 66-point budget. Unsupported cells never exclude; interior exclusions and single-hit dependencies are published, never hidden. The ADR-062 search lives in `services/bo3_inference/legacy/` and stays selectable (`InferenceOptions.search="legacy"`, benchmark `--search legacy`); keep both sound and comparable.

BO3 game reviews run concurrently (ADR-069): each already has its own request, session and pipeline, results keep game order, progress is reported only from the calling thread, and the series summary still waits for all reviews. Never let a review depend on another game's generated answer.


## 25. React/FastAPI: the product (ADR-076, ADR-131)

ADR-131 makes `web/` (React) and `src/api` (FastAPI) the version we prioritize; Streamlit
is deprecated (see the rule at the top of this file). The rollout gates in
`docs/react-migration.md` still apply to the cloud deployment. They
use the same BO1/BO3 services and never implement battle rules. Local jobs and BO1
conversations use SQLite. Cloud uses Firestore, private Cloud Storage and Cloud Tasks;
the job and its quota slot are created in one transaction. `/internal/run/{job_id}`
verifies the Cloud Tasks OIDC token. The quota visitor comes from our proxy's
X-Forwarded-For entry (`PROFESSORVGC_TRUSTED_PROXY_HOPS`, default 1), never from a
client-controlled address. The `PROFESSORVGC_WEB_*` variables are in `.env.example`.

- **Who the user is (ADR-167):** `GameState.asker` is the side the user chose, set only in `parse_replay`. Code that needs "my" side asks
  `advised_players` or `player_meant`, and whose Pokemon "my X" is comes from `owner_meant`; never assume the loser. A name in the question comes first, and with no choice the loser is advised.
- **Examples (ADR-169):** `web/public/examples/` holds real results recorded by `scripts/build_examples.py` (paid). Never edit them by
  hand; record them again after changing what an answer says. `npm --prefix web run build:demo` builds the static site with only the examples.
  They live in the Examples tab (ADR-178); an example's result never shows in the Your replay tab, and the demo has no tabs.
- **Public demo (ADR-179):** `.github/workflows/demo.yml` publishes `build:demo` to GitHub Pages after each change to `web/` on master. It is a static site: never give it a key
  or a call to a model. Update its notice, the top of `README.md` and `docs/guia-jogadores.md` when the online app opens.
- **No denial after an answer (ADR-170):** pass `told` to `review_answer` when facts or a verdict are printed first, so the review does
  not say that it found none.
- **Local usage data (ADR-176):** the app downloads a missing regulation by itself (`Container._require_local_data`). An error a visitor can see never asks for a
  command. `smogon_download.py` stays standard library only, because the sync image imports it.
- **Vendored calculator (ADR-177):** `@smogon/calc` is the official build in `node_calc/vendor/` until npm has a release after 0.12.0. Before you change its version, compare the
  rolls of both on the same hits, and look for abilities that add a stat stage the log already shows. Add a new regulation's items to `_ITEMS_SINCE`.
- **New regulation (ADR-175):** it comes out before `@smogon/calc` supports it. An unknown Pokemon, move, item or ability raises in `rulesFor`, never computes
  without it, and `calculator_gaps_notice` names it in the result. Check real games of the new regulation before you say that it is supported.
- **Feedback (ADR-174):** `web/src/Feedback.tsx` copies a text and sends nothing. Never put a pasted log in it. Sending it to the server needs ADR-141's
  expiry, deletion and privacy line first.
- **Player review (ADR-171):** before inviting raters, record the answers again if the product changed, and never tune rules on them while ratings are
  open. Never print or share `key.json`.
- **First change (ADR-168):** `review_answer.top_change` picks the change shown above the result, and only from those the
  answer prints. Never let it say something the answer does not. The user reads "HP advantage shift", never "turning point".
- **Turn links (ADR-166):** `web/src/turnLinks.ts` links each "turn N" of an answer to the replay, shown from before that
  turn. Answers keep writing "turn N"; a series answer also names the game ("Game 2, turn 5"), or the turn gets no link.
  `npm --prefix web test` covers the interface.
- **Jobs (ADR-141):** every job must end. A delivery that finds a live lease raises `JobBusy` (503), so Cloud Tasks
  retries; never answer 204 for work that is not finished. Jobs, results and conversations live one day, and
  `delete_owner` removes a visitor's data. A new stored field or place needs an expiry, deletion there and a line in
  `web/src/Privacy.tsx`. Test cloud code with `tests/fake_firestore.py`.
- **Public input (ADR-142):** every new public field needs a size limit, and every endpoint that fetches or parses
  before the quota needs `check_rate`.
- **Language (ADR-143):** English only. `require_english` refuses other languages before the quota.
- **Memory (ADR-143):** a BO1 conversation is `conversation_id(owner, replay)`; `clear(owner)` also clears `owner:...`.


## 26. BO1 coaching evidence, checks and validation (ADR-078 to ADR-105)

- **Prompts (ADR-078/081/099/112):** BO1 reviews and each game of a BO3 use only `explanation_bo1_review.txt`, and
  their agent has no tools: the model picks fact ids and code writes the answer. A BO3 game also prints its verified
  spread findings, rendered by code. BO1 free text adds `explanation_bo1_structure.txt` to the shared prompt. Never put
  one mode's rules in the shared file.
- **Evidence (BO1):** the engine chooses `turning_point` (ADR-079). Every Pokemon is
  named with its owner, and only `actual_damage_percent` is damage dealt (ADR-082).
  `wasted_actions` lists losses against opponents; partner effects go to `ally_synergies`,
  and effectiveness lines apply only to their own target (ADR-083/084). The timeline
  has a "Loser:" line. Partner-block exclusion, safe switches and Protect-aware
  alternatives are computed in shared code, so they also apply to BO3 reviews (ADR-083/085/086).
- **Code-written reviews (BO1, ADR-097):** for a question about the game (the default,
  `reviews_this_game`), `build_review_catalog` writes every fact and reason. The model returns only
  `{"fact_ids": [...]}` and `review_answer` renders the rest. Asked about both players, a section the model chose for one also shows the other's top fact
  (ADR-135). Each piece of advice prints an **Effect:** for its turn only, or says it cannot be evaluated; never claim
  a better chance of winning (ADR-136). Never print its text or add a free comment:
  comments were wrong or empty in both prototypes. Advice needs a rule that says why it was better, and
  nothing that makes it unplayable, visible only in hindsight or dependent on another move order. When in
  doubt, leave it out. Check rule changes by reading real advice, not only counts. Answers are in English.
- **Evidence must not contradict the log (ADR-161):** the model repeats what the evidence says. A speed check compares Speed only, so it
  says when the log shows the other order. A projected immunity is dropped when the log shows damage. An assumed item is labelled as
  assumed. Each switch line says whom the Pokemon replaced and whether it had fainted.
- **Only possible plays, and every Pokemon counted (ADR-162):** `MoveMoment` decides what a player could choose (no second Protect in a row, no charge move
  without its charge, nothing from or at a Pokemon that came in that turn, nothing else under Encore). Count Pokemon left with `SideState.unseen()`, never from
  `brought()` alone: it lists only those that entered. Measure free text with `scripts/claim_accuracy.py`, then read each "wrong" by hand. The answer checks are
  frozen: a new one needs an error in 3 games that survives an evidence fix.
- **Data on the Pokemon named (ADR-163):** free text gets usage and strategy data for the Pokemon the question names, sent out or not. `PokemonMetaSummary.usage` is the share
  of teams with that exact forme: a base forme and its Mega are counted apart, so never present a base forme's set as the usual one without it. Find Megas with `names.megas_of`, never
  by prefix. Keep Smogon's prose on partners out of the model's input: it tests the answers.
- **"I" is not the game (ADR-164):** a question that names a Pokemon is about the recorded game only with a stronger tie than "I", "my" or "that" (`_STRONG_TIE`).
  Pass `names_pokemon` wherever `reviews_this_game` or `explanation_mode` is called.
- **Which forme to look up (ADR-165):** a code-written answer about one Pokemon takes its usage entry from `matchup_evaluator.likely_forme` (the Mega the log shows, else the forme on most
  teams) and names it. Never look up only the base name.
- **Explanation modes (ADR-098):** `explanation.explanation_mode` is the only place that chooses
  `BO1_REVIEW`, `BO1_LOOKUP`, `BO1_FREE_TEXT` or `BO3_REVIEW`. `AnalysisEvidence.mode` carries the choice and is checked
  against its data. Prompt, input and validation all read it; never infer the mode from other fields or fix it
  when building a pipeline. The agent addendum is shared, so never put a mode's output contract in it.
- **Lookups (BO1, ADR-105):** `parse_lookup` accepts an item, one-on-one or usage question only if it understands all
  of it; any extra condition goes to free text. A team-change question ("which Pokemon should X replace") is a
  `TEAM_CHANGE` lookup written by `services/team_change.py` (ADR-133): log counts come from the events, never from the
  engine's checks; options beat the threat by Checks and Counters or by the engine, and those most often on teams like this one come first (Teammates tables,
  ADR-159); Smogon is quoted verbatim, labelled with its format, fetched by code, never a model tool, and never used to rank; `scripts/lookup_audit.audit_team_change` re-reads every figure. The table lists status moves, each option is compared with every other
  opposing Pokemon brought, and the answer never ranks a Pokemon's worth by damage or calls one on one a sure team
  improvement (ADR-138). `LookupAnswers` writes the whole answer from the log, engine and usage
  data, with no explanation call. Never compare an assumed item with the new one. Only name a one-on-one winner when
  the faster one surely knocks out the other before it acts; longer exchanges never have a winner. Usage shows what is
  common, not best. `scripts/lookup_audit.py` must never import `src`. It cannot judge a conclusion, so read every
  named winner after a rule change. The free-text notice is added in `build_result`, so it never enters the memory.
- **Questions about the log (BO1, ADR-145):** `services/game_log_answers.py` answers one turn, one faint, what a Pokemon did
  or showed, and luck, from the log only. A lookup wins over a review, except a team change; a question that asks for a
  judgement is never a lookup. A review that names one or two turns or one Pokemon starts with `named_facts`. Never remove
  or add timeline events to change what is shown: stored BO3 evidence uses their positions; use `told_events`. A new
  format needs its check in `audit_game_log` and a wrong version the tests catch.
- **Follow-ups (ADR-147):** `ground_truth.in_context` completes a question from the user's earlier ones, never from the answers, before
  selection, evidence and explanation. All three backends call it; memory and the result keep the words typed. A present-tense
  question with no word that ties it to the game is free text, not a review.
- **Short answers (ADR-148):** a judgement question starts with a verdict, its reasons and how far to trust it, all written by code.
  Compare a new signal with the results of stored games before using it, and state its strength in the answer. Never judge a support
  Pokemon by damage or one-on-ones. A new sentence needs its check in `scripts/verdict_audit.py` (never imports `src`).
- **Advice against Smogon (ADR-149):** `scripts/smogon_testbench.py` compares the one-on-ones in the answers with Smogon's Champions
  analyses. "Smogon does not say" is never an error, and the result is read against its base rate. Run it after changing
  one-on-ones, and record each contradiction you decide in `tests/fixtures/smogon_alignment/reviews.json`. Never save a new
  baseline to hide a drop. An analysis layout the reader does not know looks like "Smogon does not say": check `unread` after Smogon adds text (ADR-159). If the app quotes these analyses, keep some for testing only.
- **Weather and terrain in a one-on-one (ADR-150, ADR-159):** they come from the two Pokemon's own abilities. When they bring different ones, the log
  settles it (the last move with both on the field), or there is none. The answer always says which it used.
- **Hit counts (ADR-151):** a one-on-one passes `saved_by` to every hit count, so Focus Sash and Sturdy take one more hit.
  Sitrus Berry, Leftovers and draining moves heal in it (ADR-156). Code that reads a set's ability needs `enrich_set`: it gives a Mega its own.
  A Pokemon's common moves and set come only from `matchup_evaluator.usage_of`, so a Mega never gets the moves of its base forme (ADR-159).
- **Role tags (ADR-158):** a tag in `archetypes` means one thing the Pokemon does, from a move that 25% of its players run. Protect gives none, and no
  signal is an empty list. Never add a tag for a team style.
  A guessed Sash (`item_is_guess`) only leaves the result open. After changing one-on-ones, measure the figures the answers
  quote again (ADR-152): right side of knockouts, better one-on-ones against wins. Measure only with Smogon's VGC dumps
  (`scripts/faithfulness_benchmark/chaos_corpus.py`): `data/chaos` holds Singles dumps, and a copy with a VGC name gave wrong figures.
- **One turn (ADR-153, ADR-155):** `turn_verdicts.py` says whether a Pokemon should have protected or switched. It separates what was known
  then (attacks already shown) from what happened, and a verdict stands alone, with no yes or no.
- **Spreads (ADR-154, ADR-155):** `spread_answers.py` searches the fewest stat points to survive a hit or be faster. `_spread_lookup` refuses
  any word it does not know. A new sentence needs its check in `scripts/spread_audit.py`.
- **Answer what was asked (ADR-146):** `services/question_topics.py` finds a question's topics by keyword. A plain question gets
  only `services/topic_answers.py`; a judgement gets those facts, then a review whose catalog `narrowed_catalog` has cut to the
  turn, topic, move or Pokemon named. Never fill an empty one with other facts: it says the app gives no verdict. A question
  about nothing here gets `HELP` with no model call. A BO3 answer starts with `series_facts`. A new topic needs its check in
  `scripts/topic_audit.py` (never imports `src`) and a wrong version the tests catch. Measure new wordings on questions
  written before the change.
- **Free-text answer checks (BO1):** these cover questions beyond the game. `narration_issues` covers sides, faints, actions, damage
  wording, move order, hits through Protect (ADR-161) and the turning turn. `advice_issues` covers KO claims, switches, presence, the other side's Pokemon
  and moves the log never shows for that Pokemon (ADR-096).
  Together they allow one correction retry. Each sentence that still fails is then removed and named in
  `regulation_warnings`; an issue without a quote stays a warning (ADR-095). Never loop. They read limited wording and do not prove that an answer is correct.
- **Turning-point section:** `asks_turning_point` decides from keywords in the question
  (ADR-087). The correction note must never ask for the section.
- **Fix evidence before adding a text rule (ADR-010).** Text rules cause false positives
  and can hide real errors (ADR-089, item 3.7). For every rule change, test a real error it
  must catch and a correct sentence it must ignore. Compare old and new flags on stored
  answers, and check each difference against its source.
- **Fact audit (ADR-102):** `scripts/review_audit.py` checks every fact a review can print against its own reading of
  the log and must never import `src`. If you add or reword a fact, add its format there plus a wrong version that the
  tests must catch. An unknown format is reported as `unread` and fails the corpus tests.
- **Stored games (ADR-102):** `tests/fixtures/testbench/` holds anonymized public games. Only `sample` gives rates; `hard`
  games were chosen for rare situations. Never store names, nicknames, replay numbers, links or real times, never commit
  the list of original replays (`data/replays/cache/`), and never add a frozen game or its players.
- **Selection checks (ADR-102):** read what the answer shows, not only what the model chose (ADR-099). Report needs no fact
  can meet (`unavailable`) apart. The questions were written for the testbench, not collected from users. The
  selection judge also judges a deliberately worse control, to test whether the judge itself can be trusted.
- **Judges (ADR-103):** give a judge the same evidence as the model, and compare it with hand labels before using its
  verdict. To check a fact, the model only finds and quotes the claim; code checks the quote and decides. The 1-5
  scores do not show whether an answer is right. Never compare damage for a hypothetical with the log.
- **Validation:** `python -m scripts.coaching_testbench` (reports with a judge;
  `--fresh N --fresh-dir DIR` for unseen games) and `python -m scripts.coaching_checkup
  --dir DIR --count N --answers N` (pass/fail per review point). With `--answers 0`, the
  checkup makes no model calls; answers and judges use paid API calls. Compare judge scores
  only with the same grader. Simulated games test facts, not coaching quality. Do not
  estimate an error rate on answers used to adjust the rules.
- **Reference set (ADR-094):** build and test claim checks with `tests/fixtures/reference/claims.json`.
  Keep the frozen `cases/` for a final measurement with a registered protocol: never
  generate, read or tune on their answers during development. Follow the rules and log
  every run in `tests/fixtures/reference/README.md`. Its answer key must never import `src`.
  `python -m scripts.reference_set.score_claims` scores the checks on the claims (no model calls).
- **Privacy:** testbench and checkup replays go through `anonymous_games` before analysis
  (player names and ids, social lines and Pokemon nicknames). Never commit real player names.
