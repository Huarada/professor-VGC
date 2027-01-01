# What can a best-of-three reveal about hidden stats?

**Could two different builds survive that attack?** Compare the hits across your games. A second hit can rule out a build that fit the first. If several builds still fit, keep all of them in mind for the rematch.

In **Compare a series**, import the games in order and ask “What can the damage tell us about hidden stat points?” Start with one Pokémon. Check the range for a stat, then follow the cited hit back to its turn. A range of 8–12, for example, leaves several possibilities. Neither endpoint is a confirmed investment.

[See a sample result](../images/bo3-spreads.png) · [Import a series](../bo3-import.md) · [Validation results](validation/README.md)

## Solver design and scope

Status: **direct-damage core implemented (ADR-044)**. This supporting bounded
context runs exclusively through the explicit BO3 use case, within the existing
application. Stages 1-5 below are implemented for eligible direct damage, including
attributed criticals, typed stat dependencies and stable-state logged multi-hit
totals (ADR-059). Speed-order constraints and held-out accuracy evaluation remain deferred.
The machine-readable companion is [`semantics.yaml`](semantics.yaml).

### Usage

In **Compare a series**, expand **Teamsheet and stat-point inference** and optionally paste a JSON sheet
using [`example-teamsheet.json`](example-teamsheet.json). Replace names, slots and
species with those in the series. Omitted fields stay unknown; `item: ""` means
confirmed no item. Native `stat_points` fixes only listed axes. An open teamsheet
need not disclose nature or investment. Never label private values public simply
to narrow the search.

Set `registered_team: true` only when the same registered sets apply throughout.
This carries constraints and confirmed original traits, never HP, boosts, consumed
item state or Mega ability state. Without this assertion, candidates reset each
game. Perspective accepts `public`, a player's name, or `analyst`. Private fields
require the corresponding audience; `available_from_game` prevents future leaks.
Choose percent mode for rounded public HP; exact mode requires actual HP values.

From Python, pass `teamsheet` (dict or JSON string) and `InferenceOptions` in
`Bo3AnalysisRequest` to the existing BO3 pipeline. `result.inference` holds typed
checkpoints; `enabled=False` disables the stage. Default budgets: 12,000 assignments
per checkpoint, 120,000 projections overall, 60 seconds and 4,096 cached projections.
Limits are configurable. Exhaustion yields bounded coverage and preserves sound
prior bounds. Samples never prove uniqueness or an exhaustive damage range.

Only sufficiently known event-time conditions constrain candidates. Missing
items/abilities and unmodeled effects produce explicit exclusions. Multi-hit damage
requires the logged count, neutral held-item state and audited stable abilities;
critical mixtures and interleaved healing/residual damage remain excluded.
A direct-move allowlist is required because
compact Dex metadata omits some dynamic callbacks. Unsupported does not mean
impossible. Chaos never fills unknown fields. Historical conditioned projections
use joint examples, marked `sampled` unless all compatible families are covered;
they do not predict an unmodeled future board. No probabilities are claimed.

Rule provenance: [Showdown validation fixes IVs at 31](https://github.com/smogon/pokemon-showdown/blob/master/sim/team-validator.ts),
[format rules set the 66-point budget](https://github.com/smogon/pokemon-showdown/blob/master/sim/dex-formats.ts),
and [calculator controls cap each stat at 32](https://github.com/smogon/damage-calc/blob/master/src/js/shared_controls.js).
The worker reports its installed engine and local rule-profile versions. No
foreign-generation fallback is permitted.

## 1. Product boundary and sources of authority

Infer **Champions stat points and nature**, with intervals and compatible
hypotheses. The installed generation-0 engine fixes IVs and does not use the IV
input to calculate attributes. IV is consequently not a search dimension. The
existing `evs` field is a legacy transport representation; convert stat points to
that representation only at the engine boundary. Do not display legacy EV-scale
values as native Champions investment.

Only Champions rules and Mega Evolution are supported. Missing engine mechanics
mean an unsupported observation, never a fallback to another game's rules.

| Input | Authority | Use |
|---|---|---|
| Validated teamsheet field | Declared fact, with provenance and availability | Fix that field in the candidate space |
| Ordered replay event | Observed fact | Establish action, target, HP change and runtime conditions |
| Versioned Champions rule profile and engine | Calculation authority | Validate legal profiles and generate damage support |
| Chaos distribution | Statistical prior | Prioritize/rank candidates; never make an unknown field a fact |
| LLM output | Explanation | Explain the typed inference result; cannot remove or invent candidates |

A sheet declares only the fields actually provided. An open sheet must not
implicitly disclose nature or investment. A private full team export can fix
those values for its owner, but cannot become information the opponent knew.
Missing sheet fields remain unknown; conflicting declarations become explicit
conflicts instead of being overwritten by a replay or a metagame guess.

## 2. Architectural diagram: dependency direction

Existing components are marked `existing`; the inference context is implemented.
Solid arrows mean code dependencies. Adapters point to the domain-owned ports
they implement. Dotted arrows show composition or an external infrastructure
connection. The dependency graph is not the chronological processing flow.

```mermaid
flowchart LR
    subgraph presentation ["Presentation"]
        bo1Ui["BO1 UI - existing"]
        bo3Ui["BO3 UI - existing, extended DTO"]
    end
    subgraph application ["Application"]
        bo1["AnalysisPipeline - existing"]
        bo3["Bo3AnalysisService - existing"]
        infer["Bo3InferenceCoordinator - implemented"]
        project["Bo3ProjectionService - implemented"]
    end
    subgraph domain ["Domain: BO3 Set Inference"]
        session["SeriesInferenceSession - aggregate"]
        solver["Joint compatibility - domain rules"]
        snapshot["InferenceCheckpoint - immutable value"]
        ports["Domain Protocols in interfaces.py"]
    end
    subgraph infrastructure ["Infrastructure"]
        sheet["TeamSheetAdapter - implemented"]
        calc["SmogonCandidateProjectionAdapter - implemented"]
        engine["Node worker and Champions engine - existing, extended command"]
        root["Container - existing composition root"]
    end
    bo1Ui --> bo1
    bo3Ui --> bo3
    bo3 --> infer
    infer --> project
    infer --> session
    infer --> solver
    infer --> ports
    project --> snapshot
    project --> ports
    session --> snapshot
    sheet -->|"implements TeamSheetParser"| ports
    calc -->|"implements CandidateProjectionPort"| ports
    calc -.->|"typed IPC, generation 0"| engine
    root -.->|"injects"| bo3
    root -.->|"wires implementations"| calc
    root -.->|"wires implementations"| sheet
```

The existing BO1 `AnalysisRequest`, `AnalysisResult` and damage/speed pipeline
keep their contracts. Use `InferenceOptions` and `Bo3InferenceEvidence` only on the series path. A replay format ending in `bo3` alone does not activate
inference when the user explicitly selected the BO1 use case.

Series-wide set continuity must come from a verified rule profile or an explicit
registered-team declaration. Matching species previews alone does not establish
that hidden spreads stayed the same. Without verified continuity, report that
limitation and keep per-game inference separate instead of intersecting hidden
set hypotheses across games.

`Bo3ProjectionService` creates separate projections conditioned on surviving
hypotheses. It never writes guessed spreads into `GameState` or replaces an
existing neutral matchup verdict. The shared BO1 calculation engine can be
reused through ports without sharing mutable inference state.

## 3. DDD model and ubiquitous language

| Concept | DDD role | Responsibility |
|---|---|---|
| `SeriesInferenceSession` | Aggregate root | Own one series' constraints, candidate relations, checkpoints and revisions |
| `SeriesPokemonId` | Value object | Stable participant plus roster slot, independent of p1/p2, nickname and Mega forme |
| `DeclaredSet` | Value object | Validated sheet fields, source, audience and when each became available |
| `StatPointSpread`, `NatureId` | Value objects | Represent only legal Champions investment and nature |
| `CandidateProfile` | Value object | A possible permanent base set; unknown item/ability fields branch when necessary |
| `BattleObservation` | Value object | One direct hit or eligible speed-order fact, with exact chronology and measurement semantics |
| `RuntimeBattleState` | Value object | HP, stages, field, current item/ability and actual forme at this event |
| `CandidateRelation` | Value object | Joint compatibility between profiles of interacting Pokemon |
| `InferenceCheckpoint` | Value object | Immutable knowledge available at a game/event boundary |
| `ChampionsRuleProfile` | Value object | Versioned caps, total investment budget, legal natures and supported mechanics |
| `JointConstraintSolver` | Domain service | Intersect constraints without discarding relationships between Pokemon |
| `Bo3InferenceCoordinator` | Application service | Sequence parsing, projections, constraint updates and checkpoint creation |

Do not identify a Pokemon by species alone: opposing mirrors must stay separate,
and Mega Evolution must preserve roster identity. Anchor identity to the sheet's
roster slot. If replays and sheets cannot be mapped unambiguously, require an
explicit participant/slot mapping instead of guessing from species or nicknames.

The inference context consumes Battle Reconstruction and Damage & Speed through
published typed contracts. It supplies evidence to BO3 Coaching. It does not own
the log parser, engine mechanics, metagame repository or LLM orchestration.

## 4. Logical diagram: one chronological inference run

```mermaid
flowchart TD
    entry["Explicit BO3 request, ordered replays, available sheets"]
    validate{"Valid series, Champions rules and identity mapping?"}
    refuse["Typed validation error before paid calls"]
    initialize["Create legal candidate space and pre-game checkpoint"]
    nextObservation["Read next event with its runtime state"]
    eligible{"Observation is supported and sufficiently specified?"}
    unknown["Record reason; preserve unresolved candidates"]
    projection["Project joint candidate assignments with Champions engine"]
    relation["Keep assignments with a compatible damage or order witness"]
    conflict{"Proven contradiction with no unresolved support?"}
    reportConflict["Mark conflict; retain evidence and last valid checkpoint"]
    checkpoint["Publish a new immutable knowledge checkpoint"]
    more{"More events in this game?"}
    later{"Another supplied game before the series ended?"}
    reset["Carry base hypotheses; reset all runtime battle state"]
    summarize["Typed result: ambiguity, coverage, limitations and conditioned projections"]
    explain["BO3 UI and guarded LLM explain the result"]
    entry --> validate
    validate -->|"No"| refuse
    validate -->|"Yes"| initialize
    initialize --> nextObservation
    nextObservation --> eligible
    eligible -->|"No"| unknown
    eligible -->|"Yes"| projection
    projection --> relation
    relation --> conflict
    conflict -->|"Yes"| reportConflict
    conflict -->|"No"| checkpoint
    unknown --> more
    reportConflict --> more
    checkpoint --> more
    more -->|"Yes"| nextObservation
    more -->|"No"| later
    later -->|"Yes"| reset
    reset --> nextObservation
    later -->|"No"| summarize
    summarize --> explain
```

New game observations extend the same base-set constraint problem. They do not
copy damage, HP, items currently held, stages, weather or Mega state from the
previous game's runtime. An item stolen during game 1 does not become a permanent
item change in the game 2 base set. Temporary ability changes require the same
separation from the declared initial ability.

## 5. Constraint methodology

Let `Omega0` be all legal joint base-set assignments consistent with declarations
available at the requested checkpoint. Each assignment contains profiles for all
relevant Pokemon. Unknown opposing attacker and defender spreads must be solved
jointly: one observed hit usually cannot identify which side caused the damage.

For a supported observation `o`:

```text
OmegaNext = {assignment in OmegaCurrent |
    exists(engine witness, compatible HP rounding):
        project(assignment, runtime_state(o)) agrees with measured(o)}
```

Apply this intersection only when the engine evaluation and measurement model
are complete for the affected assignments. A projection error or an unexplored
candidate is **unresolved**, not disproven. Per-Pokemon ranges are marginals of
the joint relation; never recombine independently surviving marginals as if every
combination remained legal.

1. **Initialize from legal rules.** Use a versioned Champions rule catalog for
   per-stat caps and the total budget. Do not copy an EV budget from another game.
   Keep every legal profile reachable. Use lazy generation and effective-stat
   equivalence classes to reduce repeated projections; preserve membership so
   identical damage does not falsely imply one exact nature or spread.
2. **Fix declarations with provenance.** Known sheet items, abilities, moves and
   species constrain candidates. Missing fields remain alternatives. If an own
   full export fixes the attacking set, this reduces ambiguity on the opposing
   defender. Preserve the information audience in every explanation.
3. **Extract independent measurements.** Preserve raw HP tokens, numerator,
   denominator and whether the log exposes exact HP or rounded percentages.
   Existing `hp_percent` floats alone cannot recover all original precision.
   Read observed damage from those HP transitions. Never use the current pipeline's projected ranges as observed
   truth. Reuse parser facts through an adapter and validate extraction against
   independent fixtures; runtime code must not import benchmark scripts.
4. **Reconstruct the hit moment.** Include confirmed boosts, weather, terrain,
   screens, spread-target count, Helping Hand, Friend Guard, HP, item effects,
   ability effects and actual Mega forme. Unknown relevant conditions branch or
   make the observation ineligible. Do not call `enrich_set` to silently freeze
   unknown values to the top Chaos choice in the inference path.
5. **Compare integer support and HP semantics.** For exact HP, match a possible
   integer roll. For rounded percentages, test candidate-dependent maximum HP
   against the logging rounding model, rather than subtracting percentages and
   treating the result as exact. A KO is a lower-bound observation; residual
   damage is separate. Model Focus Sash and other survival effects explicitly
   or mark the observation unsupported.
6. **Gate special observations.** Initially admit only direct supported hits and
   explicit measurement kinds. A critical hit, variable multi-hit sequence,
   transformed attributes or an uncertain damage source is excluded with a
   reason until modeled. Ordinary switching or Mega Evolution is not itself a
   reason to discard an otherwise supported hit.
7. **Use speed evidence carefully.** Constrain speed only when priority,
   ordering modifiers, ties and proc effects are accounted for. Earlier action
   alone does not establish a strictly greater speed stat. Define a separate
   eligibility/evaluation strategy and ship it after the direct-damage stage.
8. **Accumulate with causal checkpoints.** For game 2 recommendations, use the
   checkpoint before game 2. A reveal in game 3 may support a separate final
   retrospective review; it cannot rewrite the previously published game 1
   decision-time checkpoint. Public, owner-private and analyst-only knowledge
   remain separate projections of the same evidence ledger.

### Engine contract gap to close first

The existing `DamageResult.damage_rolls` is insufficient for exact inverse
inference: the Node wrapper flattens nested multi-hit arrays, even though its
min/max percentages sum hit extrema. It also does not expose the candidate's
maximum HP or an explicit total-roll semantic type.

Add a domain-owned `CandidateProjectionPort` and a typed `DamageSupport` response
through a new Node IPC command. Return candidate max HP, uncapped integer roll
support, hit semantics and calculation provenance. Reuse the same Champions
engine; do not reimplement its damage formula in Python. Mark multi-hit support
unavailable until total-damage support, per-hit changes and correlations are
represented correctly. Do not interpret a flattened per-hit array as total damage.

The old `CalcEngineAdapter` and `DamageResult` contract can remain stable for BO1.
`CandidateProjectionPort` is justified by these additional inference semantics,
not by a preference for another calculator implementation.

### Ranking and uncertainty

Compatibility is deterministic conditional on modeled rules and inputs. The
actual hidden set remains uncertain. Chaos may order evaluation and rank
surviving candidates; absence from Chaos never proves a candidate impossible.
Do not label a popularity score as a posterior probability or confidence level.
Calibrated probabilities require an explicit likelihood model and held-out
validation, which are outside the first delivery.

Expose outcome and coverage independently:

- Outcome: `not_informative`, `ambiguous`, `identified_within_model`, `conflict`.
- Coverage: `exhaustive`, `bounded`, `unsupported`.
- A bounded search cannot claim identification. Report unresolved regions and
  effective-stat equivalence classes, even when only one evaluated example remains.
- Empty support is a conflict only if no unresolved assignment could explain the
  observation. Do not widen tolerances or replace declarations silently.
- A conflict remains recorded until an explicit input/rule revision resolves it.
  Keeping the last valid checkpoint does not mean silently forgetting the
  conflicting observation when the next event arrives.

Cache projections by engine/rules version, complete candidate assignment and
runtime conditions. Budgets for calls, time and memory must be explicit. Hitting
a budget produces a bounded result, never an apparently exhaustive answer.

## 6. Design patterns and file ownership

| Pattern | Application | Why |
|---|---|---|
| Ports and Adapters / dependency inversion | Protocols in `domain/interfaces.py`; implementations wired in `Container` | Isolate IPC, sheet syntax and storage from rules |
| Specification | Champions legality, declaration consistency and observation eligibility | Make acceptance rules composable and independently testable |
| Strategy | Damage-support evaluation, later speed-order evaluation, optional ranking | Evolve evidence types without branching throughout the orchestrator |
| Factory | Legal candidate-space construction from declarations and a rule profile | Prevent illegal candidate construction and preserve search coverage |
| Memento | Immutable checkpoints plus an append-only evidence ledger | Reproduce the knowledge available before a decision |
| Memoization | Engine projections keyed by all causal inputs and versions | Reduce repeated work without changing inference semantics |

Do not add a database, message bus, event-sourcing framework or repository merely
to satisfy a pattern catalog. Start with request-scoped state. If resumable series
become a requirement, introduce an `InferenceSessionStore` Protocol and explicit
schema/rule/engine-version invalidation then.

```text
src/domain/bo3_inference/
    models.py                 immutable contracts, identity and provenance
    session.py                SeriesInferenceSession aggregate and checkpoints
    candidate_space.py        legal candidate factory and equivalence classes
    constraints.py            specifications and joint compatibility rules
src/domain/interfaces.py      TeamSheetParser, CandidateProjectionPort (includes rules)
src/services/bo3_inference/
    coordinator.py            chronological inference application service
    observation_builder.py    typed observations from existing battle facts
    projection_service.py     projections conditioned on candidate relations
src/adapters/teamsheet/        syntax normalization and field-level provenance
src/adapters/calc/            new candidate-support adapter over existing IPC
src/services/bo3_inference/solver.py bounded joint search and projection budget
src/services/bo3_inference/declarations.py causal declarations and stable identities
src/services/container.py     only composition root
src/services/series_analysis.py BO3-only invocation and typed result integration
src/ui/series.py              candidates, ranges, assumptions and chronology
node_calc/                    additive structured candidate-support IPC command
```

Rule retrieval belongs to `CandidateProjectionPort.rules()`. Optional prior ranking
and persistent session storage have not been introduced.

## 7. Delivery methodology and acceptance gates

| Stage | Deliverable | Acceptance gate |
|---|---|---|
| 1. Rules and sheets | Native stat-point contracts, identity mapping, declared-field provenance and IV policy | Sheet parsing/validation; no guessed private fields; no BO1 contract changes |
| 2. Engine support | Candidate stats/max HP and typed direct-hit damage support | Real-engine fixtures agree with integer rolls; unsupported cases explicit; no foreign-game fallback |
| 3. Single-game inverse inference | Joint candidate constraints and direct-hit observation extraction inside BO3 | A known planted profile remains compatible; incompatible profiles eliminated; ambiguity retained |
| 4. Series chronology | Immutable before/after checkpoints and game resets | p1/p2 swaps, mirrors, Mega identity, changed runtime items and future revelations cannot corrupt prior knowledge |
| 5. Coaching integration | Typed BO3 inference evidence and conditioned projections | Native/LangChain/ADK see the same evidence; LLM cannot invent exact spreads; BO1 output/parity regressions pass |
| 6. Extended evidence and evaluation | Eligible speed constraints; later multi-hit/critical support | Supported mechanisms validated separately; bounded-search and held-out coverage reported honestly |

Use exact private sets as evaluation ground truth, hidden from the inference
input. Measure true-profile retention, reduction of compatible sets, unidentified
equivalence classes, unsupported-observation rate and latency/calc-call budget.
For synthetic fixtures, verify observed HP independently of the extraction path;
engine-generated fixtures alone cannot prove real-game correctness. Supplement
with independently recorded games whose true sets are known. Paid explanation
benchmarks remain separate from deterministic solver validation.

Implementation is recorded in ADR-044. Independent synthetic constraints and
real-engine planted fixtures validate the core. No held-out real-game accuracy
or paid explanation benchmark is claimed.


## 8. Reproducible validation

The [offline testbench](../../scripts/bo3_inference_benchmark/README.md) adds an
independent brute-force oracle and a frozen engine-generated corpus. Run:

```bash
python -m scripts.bo3_inference_benchmark.run --out /tmp/bo3-validation.json
```

The command exits nonzero for failed gates or unavailable infrastructure. CI runs
it on Python 3.12. Inputs and [archived results](validation/README.md) are versioned.
Synthetic retention and engine consistency do not establish held-out accuracy.


### Public-sheet retrieval and necessary local bounds

Pre-battle Showdown `showteam` packed exports are extracted automatically on import
and analysis. Only explicit public item/ability/move/nature fields become facts;
redacted investment remains unknown. `only_game` scopes each public sheet to its
own game. Public and private declarations retain independent provenance and
visibility, and contradictory known fields are refused. Shared official BO3 room
metadata establishes registration continuity without an extra manual assertion.

Protect/Detect and modeled terrain/passive recovery do not disable unrelated
later attacks. Truly unmodeled runtime effects remain explicit exclusions. The
parser uses the correct distinct protocol positions for side and field effects.
Encore, Perish Song counters and observed Follow Me/Rage Powder redirection do
not themselves alter a direct hit's damage formula; they no longer poison later
eligible hits. Perish faints are not used as damage observations. Substitute and
unknown damage-affecting effects still fail conservatively.

If the full Cartesian space exceeds the joint assignment limit, the solver can
exhaustively evaluate one affordable local factor after each game. Observations
with the same Pokemon identities and measured stat axes are evaluated together:
every retained assignment must explain all their rolls, HP rounding and runtime
states. Registered-team continuity permits earlier-game samples; otherwise only
the current game's samples enter a factor. Try a two-sample subset, then individual
factors if the complete group cannot fit the remaining budget. Report exactly the
sample IDs used; a subset never proves compatibility with omitted observations.
The local limit is at most four times `max_assignments`, capped at 100,000; it
shares the global projection/time budgets. Earlier completed proofs are reused in
before-game checkpoints. Partial local searches cannot narrow ranges. Completed
local proofs supply necessary outer bounds while joint coverage stays bounded.
They neither supply fabricated global joint examples nor prove global feasibility.
`local_constraints`, `local_evaluated_assignments` and `necessary_local_bounds`
make that distinction visible. Missing nature remains a dimension of either search,
not a reason to skip otherwise eligible observations.

The default projection budget is 120,000 per request, with a 60-second
time limit and 4,096 cache entries. Existing archived synthetic fixtures explicitly
retain their original 30,000-projection settings. The public-series regression
uses a 60-second validation budget and has no hidden investment ground truth.

### Coaching and replay presentation (ADR-048)

The BO3 field uses the existing BO1 battle panel beside the selected game's
review, before the series narrative. Each game retains its turn position without
making another analysis/model call. The latest inference table opens by default.

Numerical investment belongs to these typed tables. The series narrator explains
declared natures, uncertainty and battle adjustments without baseline spreads or
legacy EV conversions. A narrow allocation-notation guard requests one correction
and raises a typed error if the narrator repeats it. This format guard is not a
general natural-language factuality proof; per-game coaching still follows its
existing ground-truth contract. No arbitrary LLM-driven candidate search is added:
the bounded inverse search already calls the deterministic calculator directly.

Real-series protocol regression: `tests/fixtures/series/bo3-public-showteam-2702605271.json`
contains a public series with player names, nicknames, chat and join/leave
lines anonymized or removed. The actual worker recognizes 4/5/2 eligible samples after normalizing
the optional `move:` prefix on redirection effects and excluding move-choice
restrictions from damage modifiers. Twelve declared natures are recovered in each
game. Hidden investment is unavailable, so sample recovery is not a spread accuracy
measurement. See the [validation notes](validation/README.md).


## 9. Optimized inverse evaluation

Declared nature, item and ability constrain the causal candidate projection; missing
values never become popular metagame guesses. The read-only candidate projection
port uses the same Champions worker as the forward `damage_calc` agent tool. The
inverse search is deterministic and runs before model explanation, so native,
LangChain and ADK receive the same evidence without an LLM choosing the search.
No new unrestricted agent tool or paid-model call is required.

The worker's `calcRolls` path shares the existing rules, Pokemon construction,
field handling and damage calculation, but skips percentage formatting, KO chance
and description generation in the candidate loop. The full calculator API retains
its existing response. An equivalence matrix tests the integer arrays against the
full path across moves, declared items/natures, HP, boosts and field conditions.

The hidden-profile constraint graph is split only at disconnected components.
Combatants joined by any observed hit remain coupled, including reversed roles.
Independent components are solved separately and their compatible-family counts
multiply only when all are exhaustive. Whole compatible examples combine across
disjoint components; marginal ranges never become invented joint solutions.
`search_components` records the decomposition in each checkpoint. A shared
checkpoint assignment allowance and request projection/time limits remain active.
Exhaustive local proofs are prioritized before broader enumeration, and useful
bounds survive a bounded global search.

In an independent synthetic two-pair regression, 66 evaluated assignments replace
1,089 with identical results. With both attacks and defenses unknown, 2,178
assignments replace a 1,185,921-element Cartesian space while preserving each
pair's correlations. These are structural work reductions, not claims of universal
speedup or real-game identification accuracy. Connected, underdetermined battles
can still exhaust budgets and remain ambiguous. Caps remain 32 per stat / 66 total;
IVs remain fixed at 31 and are not inferred.


## 10. Narration recovery (ADR-050)

BO3 coaching receives a projection without numeric investment priors or candidate
allocations; full typed results retain all calculated ranges. After one correction,
repeated allocation prose is replaced wholesale by an explicit notice. The series
and game evidence are preserved rather than losing the analysis to a narrative
format error. Foreign mechanics still fail closed. See [troubleshooting and audit](../troubleshooting.md).


## 11. All six attributes (ADR-051)

BO3 checkpoints include engine-derived ranges for HP, Attack, Defense, Special
Attack, Special Defense and Speed. `AttributeProjectionPort` is a separate domain
port implemented by the candidate worker adapter and injected only in BO3. The
worker uses Champions Pokemon construction and nature rounding; no Python stat
formula or historical EV-scale output is introduced.

Each stat endpoint is evaluated across the allowed natures and point bounds,
respecting the remaining 66-point budget. Marginal endpoints form conservative
outer ranges; they are not joint profile samples and are never fed back as
independent observed evidence. A collapsed attribute interval does not necessarily
identify an exact hidden investment. Units are `level_50_attribute_values`, distinct
from `champions_stat_points` (0-32 per axis). Results exclude items, abilities,
status, boosts and field modifiers. Those effects still participate in supported
causal damage observations, not in card-stat display.

Base and observed Mega forms have separate envelopes using the same point bounds.
A Mega seen later cannot appear in an earlier checkpoint. Attribute projection is
cached per request, batched at 64 and capped at 512 profiles; errors are explicit
unsupported results and cannot erase the damage-inference evidence.
`attribute_projections` is tracked separately from damage `projections`.

For example, Modest Mega Gengar with unknown native Speed investment has an
unboosted Speed interval of **150-182** in the installed Champions engine. It does
not establish the exact value, and it does not justify a narrative claim of
observed Speed 200. Numeric SpeedComparison fields are assumed-set projections,
removed from BO3 coaching context. Narrative attribute allocations remain reserved
for typed tables. Speed-order inverse inference remains outside this delivery.

## 12. Inverse damage scheduling (ADR-052)

Inference calls the deterministic candidate-damage port before any explanation
model. For each eligible hit it enumerates legal native investments and nature
effects, runs the Champions calculator with the event-time item, ability, boosts
and field, and keeps candidates whose possible rolls reproduce the observed HP
transition. Percent HP rounding and censored KOs remain part of compatibility.
The model never supplies candidate damage or selects a spread as fact.

Independent observation components own their local proofs; the parent no longer
enumerates the same local constraints before descending into components. Factors
costing over 48,000 estimated projections are deferred behind smaller factors,
preserving affordable repeated-hit intersections. With declared natures and a
component larger than its assignment budget, joint exploration is capped at 256
after-game assignments and omitted before games. Completed local proofs are
reused; partial samples never tighten the reported bounds. The shared default
deadline is 60 seconds, with the existing 120,000-projection cap.

Completing inverse constraints need not narrow marginal intervals. Unknown attack,
defense and HP can compensate for each other: individual ranges can remain 0-32
even after combinations are rejected. This is not an identified complete spread.
Unmeasured stats remain unknown. Spread recommendation/optimization and speed
inference are separate from this damage-compatibility stage.

## 13. Priority edge cases (ADR-053)

| Boundary | Behavior |
|---|---|
| Duplicate games | Compare parsed battle content as well as replay IDs, across raw/dict/pasted JSON inputs; wrapper ratings and changed IDs cannot hide a duplicate. |
| Game ordering | Reject decreasing known battle timestamps. Missing clocks explicitly limit verification; never sort by upload time. |
| HP measurements | Preserve Champions floor-rounded HP (minimum 1% alive), boundary color qualifiers and overkill KO compatibility. Skip changed denominators, increasing direct-hit HP and zero-HP attackers. |
| Healing and residuals | Update running HP without adding them to the preceding direct hit; set-HP updates both targets. |
| Runtime state | Snapshots preserve causal item consumption/exchange, boosts, screens, weather and observed form changes. Unsupported changed/suppressed abilities remain excluded from inverse inference. |
| Original abilities | Copied runtime abilities do not become permanent registered traits. |
| Mirror species | Faint bookkeeping includes the owning side, so identical species on opposing teams remain distinct. |
| Conflicts | An intersection requiring more than 66 total points is contradictory even if each marginal remains within 0-32; retain prior valid ranges and clear invalid joint examples. |
| Advice | Label improvement suggestions as hypothetical, for future team preparation. Do not present them as original spreads or between-game investment changes. |

Existing tests also cover p1/p2 swaps, nickname changes, incomplete series,
registered-team inconsistency, before-game information boundaries, bounded searches,
Mega calculator support and redirection. These are regression guarantees for
modeled cases, not support for every special move or a general hallucination proof.


## 14. Contextual move coverage and unresolved reports

Inverse eligibility now includes Weather Ball, Solar Beam, Last Respects and
Stone Edge. Their observed direct hits use the same forward calculator: weather
and prior ally faints are causal inputs, not assumed constant power. Last Respects
is limited to the modeled zero-to-three ally-faint count for bring-four battles.
This initial milestone excluded criticals, multi-hit attacks and active Cloud
Nine/Air Lock. ADR-059 supersedes those exclusions for attributed single-hit
criticals, stable-state multi-hit totals and passive weather suppression. Unknown
runtime effects still remain explicit exclusions.

A report with four eligible observations, 256 sampled joint assignments and two
exhaustive local constraints does not identify an original spread. Complete local
constraints can remove correlated combinations while all marginal ranges remain
0-32. The UI explicitly distinguishes this declaration-only case. Coverage changes
can admit additional real hits, but no claim is made that those four newly enabled
moves occurred in a particular replay without its log. Expired rooms cannot be
reconstructed from teamsheet natures and summary counts alone.

BO3 import and analysis reuse the BO1 monochrome Pokeball overlay with task-specific
captions. A shared context manager removes it on success and failure; default BO1
markup is preserved. Import captions never claim that an explanation model is being
called. BO3 captions now update from actual application-stage callbacks rather than a timer; the default BO1 captions remain unchanged (ADR-056).

Analysis callbacks distinguish **stage 1/3** (replays, event-time damage matching,
stat ranges), **stage 2/3** (AI review per game) and **stage 3/3** (series comparison
and final validation). Game numbers use the actual one-to-three supplied games.
During the spread search, callbacks show the attacker, move and defender being
compared, plus completed native damage calculations across the series. Updates
are throttled, cache hits do not inflate counts, and captions stay visible during
long calls. There is no simulated ETA or completion percentage (ADR-060).


## 15. Grounded stat-spread interpretation in the final review

The BO3 model receives trusted_stat_spread_findings built only from validated
checkpoint DTOs. This separates declared native points, compatible inferred
bounds, unresolved axes and complete-spread status. Form findings retain their
own level-50 attribute units and calculated-range provenance; they are not EV
allocations or observed effective Speed. Metagame spread priors and raw assumed-set
speed values remain excluded from coaching context.

The model discusses implications qualitatively. A separate deterministic computed
commentary appears beside each game answer and the series answer. It prints only
validated declared/constrained native-point values, explains incomplete/conflicting
results and explicitly says when no original spread was identified. It does not
relabel teamsheet natures/items/moves as a recovered IV/EV spread. Numeric output
guards still apply to free-form model prose, independently of this computed text.

Observed Mega envelopes also report their engine-derived forme ability. For
example Charizard-Mega-Y has Drought; Solar Power on a base Charizard teamsheet
must not be copied to the Mega label. Unobserved Mega forms remain absent from
earlier checkpoints. Unsupported-hit diagnostics distinguish critical, multi-hit
and unsupported moves, and name active abilities that require extra modeling.
This clarifies limitations without claiming the excluded mechanics are implemented.


The computed commentary also prints HP / Atk / Def / SpA / SpD / Spe numerically
for every available base/observed Mega envelope. Collapsed bounds print one value;
otherwise both endpoints are shown. These are raw level-50 attributes, not training
point allocations, effective battle stats or a guessed maximized spread. Form and
player labels keep opposing copies of a species separate. No midpoint or maximum
is selected as an estimate when the original value remains unresolved.

## 16. Reverse damage narrowing and baseline comparison

Active Fairy Aura and Dark Aura now reach the Champions calculator as global
event-time fields, including an ally's aura. Observed Mega abilities come from
the engine catalog; Floette-Eternal -> Floette-Mega is supported. Switching out
the holder removes its effect. Aura Break and ambiguous aura-holder KOs during
multi-target attacks remain explicitly unsupported.

Additional eligible moves include Electroweb, Discharge, Icy Wind, Kowtow Cleave,
Light of Ruin, Low Kick, Heat Crash, Stomping Tantrum and Expanding Force. Weight,
terrain, spread-hit and prior-failure inputs use the native forward engine.

For registered teams, complete affordable two-game factors get priority over
independent single-hit proofs. The same legal stats must satisfy compatible damage
observations across games, despite different boosts and fields. Evidence is never
borrowed from a future game or across unverified team continuity.

The report compares current intervals with the declaration-only baseline for
each stat and each observed form. For example, 0-32 -> 9-14 removes 27 of 33
integer point values: **81.8% interval reduction**. This is a planted independent
test result, not measured accuracy on the user's replay. Card-stat reductions use
their own level-50 units. Percentages are neither confidence nor win probabilities;
unchanged intervals show 0%, and marginal endpoints never form one legal spread.
Old cached results without baseline fields require a new analysis to show this
comparison. Contradictory evidence does not earn a new reduction claim.

## 17. Damage-class validation and full catalog audit (ADR-059)

Damage inference applies to eligible attacks generally, not only Fairy Aura.
The worker classifies every move in its installed Champions catalog. As of the
2026-10-31 audit: **526 catalog moves**, **345 damaging moves**, **322 conditionally
eligible** (including **15 multi-hit moves**) and **23 excluded damage moves**.
These are catalog eligibility counts, not replay coverage, species/move legality
proofs or damage accuracy. Missing state, unsupported abilities/items and exhausted
search budgets can prevent an eligible move from constraining any stat.

| Damage class | Native calculation and inverse dependencies |
|---|---|
| Physical/special | Correct offensive stat and target defense, nature, item, ability, status, boosts, screens, terrain, weather and spread state |
| Alternate stats | Body Press uses the user's Def; Foul Play uses target Atk; Psyshock/Psystrike/Secret Sword use Def; Wonder Room dependencies remain causal |
| Category from stats | Shell Side Arm searches both offensive and defensive axes instead of assuming its nominal category |
| HP-dependent | Eruption, Water Spout, Flail, Reversal and Final Gambit search attacker HP and enumerate integer HP consistent with the published reading |
| Fixed damage | Fixed damage constrains HP compatibility without pretending to measure Atk/Def |
| Speed-dependent power | Electro Ball/Gyro Ball add both Speed axes; this is damage evidence, not an observed move-order constraint |
| Criticals | Critical protocol tags are side/target-qualified; mixed spread targets retain separate critical flags; native boost/screen/ability rules apply |
| Full-HP survival | Focus Sash and Sturdy censor the observed single-hit damage at HP-1 only when active; partial HP, Magic Room and Mold Breaker are respected |
| Multi-hit | Observed legal hit count, independent per-hit roll sums and surviving intermediate prefixes; never flatten one-hit arrays into total damage |
| Global effects | Active Fairy/Dark Aura, ally-only Friend Guard and passive Cloud Nine/Air Lock use the event-time board |

The 23 excluded damage moves have specific required-context explanations, including
received-hit counters, observed action order, party-dependent Beat Up, charge-stage
boost chronology, delayed Future Sight and OHKO attacks. Multi-hit cases with items,
reactive abilities, critical mixtures or interleaved healing/residuals remain
unresolved even when their move is catalog-eligible. The solver retains uncertainty
instead of rejecting a profile using an incomplete projection.

Audit locally without models, replay downloads or API costs:

```powershell
npm --prefix node_calc run audit:inverse
node node_calc/scripts/auditInverseCoverage.js --all
```

Node tests classify the whole installed catalog and compare all supported single-hit
rolls across five field/HP/critical contexts against the forward engine. Multi-hit
tests independently compose native per-hit roll arrays and reject early-KO prefixes.
Python tests plant hidden stats, verify retained truth and actual narrowing for
different attack classes, and test parser attribution and exclusion conditions.
This does not replace held-out replay accuracy evaluation.

## 18. Explanation context limits (ADR-061)

BO3 calculation/export data and explanation input are separate views. The narrator
receives compact ordered evidence, informative spread findings and coverage, while
full before/after attributes and candidate diagnostics remain in the result tables.
Identical findings reference earlier checkpoints for the same Pokemon; shared
caveats and column headers avoid repeatedly sending the same text and field names.
Null is unknown. Context packing never changes a calculated stat or cuts battle
chronology. Optional omissions are marked, and unknown ranges do not become zero.

The shared per-game builder covers native, ADK and LangChain. Series synthesis
uses the same budget policy, without resending every game's metagame and strategy
data. Context JSON is capped at 100,000 UTF-8 bytes; rendered explanation bodies at
110,000 bytes. These are byte safeguards rather than exact model-token estimates.
Essential evidence exceeding the cap produces a local actionable error before the
explanation call. The model is not switched and no paid retry is used to shrink it.

The regression for replays 2702605273 / 2702606439 / 2702607924 keeps all move rows,
score and full result tables. In an offline structural reproduction, the old series
payload was about 433,000 characters; the compact series body is about 80,000 UTF-8
bytes and individual game bodies about 41,000 / 62,000 / 41,000 bytes. These sizes
use fake forward projections and native inference metadata, not a live provider
token measurement or a paid explanation-quality evaluation.


## 19. Certified marginal bounds and honest unresolved results (ADR-062)

Large affordable known-nature local factors use endpoint feasibility search.
Each excluded endpoint requires exhaustive rejection of every legal completion;
a supported witness preserves the endpoint. Exhausted searches retain only
certified exclusions and can resume at later checkpoints. Per-game budgets are
shared across components. Completed local marginal proofs do not enumerate the
full joint spread space. Partial constraints are reported separately.

A zero interval reduction means the displayed numbers are unchanged theoretical
bounds, not recovered stats. Compatible attacks across games may narrow some
attributes while leaving others untouched. No midpoint, common set or assumed
maximum replaces missing evidence. Declared teamsheet traits remain facts in the
compact model context and are not rewritten as typical competitive guesses.

Rage Fist is eligible when its causal direct-hit counter is known. Champions
resets that counter on switching; residual damage does not count and each observed
multi-hit damage event counts separately. The native engine caps power at 350.
Unknown counter history remains unsupported. Restart existing workers after an
engine update before producing a fresh analysis.


## 20. Lossless explanation context fallback (ADR-063)

If the normal BO3 prompt projection still exceeds 100,000 UTF-8 bytes, repeated
values and object-field schemas are shared through bo3_evidence_encoding at the
context root. bo3_value_ref expands an exact JSON value; bo3_table maps ordered
rows to its named column schema. Nested encodings use the same root dictionary.
This preserves all supplied chronological evidence and trusted inference values;
it neither estimates missing stats nor changes the full UI/export DTOs. The
110,000-byte rendered-message cap remains. Truly oversized unique evidence fails
before the explanation request with actual/allowed sizes; this is not API quota
exhaustion. Restart the app before running a fresh analysis after this update.


## 21. Queryable series evidence (ADR-064)

SeriesEvidenceIndex contains eligible damage observations for one analysis only.
Queries select registered participant/slot IDs, actual attribute dependencies,
move, role and game/event cutoff. Earlier-game queries cannot use future hits.
Full causal requests retain HP, item, ability, boosts and field state. Species and
Dex number never identify a registered combatant. Unregistered games receive a
fresh index; repeating a session label does not reuse another analysis's data.

The factor planner retrieves multiple cross-game pairs and bounded three-game
combinations. Additional combinations run after primary pairs and affordable
baseline factors, sharing the existing time/projection budget. More retrieval is
not guaranteed interval reduction or a complete spread. Inspect evidence_retrievals
in the result or Evidence consulted across games in the BO3 UI for query filters
and exact matched observation IDs. These are considered hits, not certified proofs.


## 22. Verified explanation claims (ADR-065)

When an inference checkpoint is available, the BO3 narrator selects IDs from a
code-built verified_claim_plan and returns strict JSON with claim_ids and analysis.
It cannot supply alternative factual values. Source references identify the
checkpoint, registered Pokemon and calculated/declaration field; a query match is
never substituted for proof. Required claims prevent informative bounds and
unresolved-spread status from disappearing behind generic team descriptions.

The shared guard validates the draft, retries once with concrete errors, then
renders approved facts or a deterministic fallback. Strategic commentary is
explicitly interpretation and cannot claim a proven unique winning move. Full
source catalogs are retained as bo3_claim_plan in result DTOs; prompt source_ref
strings share the plan checkpoint/game and each claim's participant/slot scope.
The numerical UI tables and computed commentary remain complete and independent
of model compliance. No additional generation stage or paid judge is required.


## 23. Champions HP and per-game search reservations (ADR-066)

Champions public HP uses floor(100 * HP / maxHP), clamped to 1 for living Pokemon.
100% means full HP; 0 means fainted. Exact/private HP still fixes the denominator.
This differs from the generic mainline ceil display. Suffixes 20/100y and 20/100r
resolve the true 20% boundary; 50/100g and 50/100y resolve the 50% boundary. Preserve
these qualifiers in both native witness generation and Python compatibility checks.
The native inference rule version is v2-floor-hp. Re-run older analyses; ranges
computed with the previous rounding policy are not automatically revalidated.

Every projection route, including fallback joint enumeration, shares an enforced
per-game time/projection reservation. Exhausting a game's allowance retains sound
bounds and leaves resources for later games. It never justifies excluding untested
profiles. Unused allocations are redistributed among remaining games.

The user-reported own-account BO3 (2709311277, 2709313348, 2709316498)
is saved separately from its known spreads. All 44 eligible hits, 15 involving
Floette, agree with the supplied profiles. Blind inference never receives those
hidden values. A separate validation oracle fixing the OTHER known values leaves
Floette SpA 27-32; this is conditional evidence, not a public inferred interval or
an exact recovered original spread. An alternative legal Floette spread with
Atk 5 / SpA 27 / SpD 2 / Spe 32 also matches all 44 modeled direct hits with the
other supplied profiles unchanged. This does not certify the full HP timeline.
Default public inference still leaves Floette at 0-32; the conditional result must
not replace those bounds. More appearances do not guarantee identification.
The deterministic cross-game synthetic HP example is now 9-14 under floor HP;
historical 6-18 results used the superseded ceil policy.

Narrative fallback now logs static validation reasons and attempt numbers without
logging generated prose, so rejected explanation format can be diagnosed separately
from damage inference.

## 24. Recorded BO3 testbench with held-out spreads

Run from the repository root, with Node dependencies and the Python environment
installed. No network, generation model, embeddings or persistent database is used:

```powershell
.venv-windows\Scripts\python.exe -m pytest tests/test_real_series_testbench.py -q
.venv-windows\Scripts\python.exe -m scripts.bo3_real_series_benchmark --out real-series-report.json
```

The recorded inputs are the three replays listed in section
23. Their user-supplied native spreads live in a separate truth fixture. The public
inference test receives neither that fixture nor its points. The report scores
damage using the held-out values and labels the conditional sweep separately.

The 87-case regression matrix covers:

- Each of the 44 direct hits individually, including 15 involving Floette.
- All-game and middle-game side swaps, nickname changes, and combined changes:
  causal requests and registered owner/slot identities must stay equivalent.
- Seven counterfactual controls removing real aura, burn, Last Respects faint
  count, spread damage, boosts, Life Orb or terrain inputs; native rolls must
  change in the expected direction. These controls are not claims of alternate
  battle outcomes.
- Mega abilities, stat-stage resets between games, Sitrus healing and the correct
  pre-attack HP after recoil/burn. Two consecutive-attack pairs also require a
  shared integer HP witness across both attacks.
- Earlier-game cutoffs, progressive bounds, known-spread retention, separation of
  the two Garchomp, and unresolved bounds for the unplayed Charizard.
- Negative controls: an intentionally wrong legal reference spread or unavailable
  native projection must fail the report without silently dropping damage rows.
  Unsupported candidates remain unresolved rather than being certified excluded.

The saved [real-series report](validation/real-series-2709311277.json) contains input
SHA-256 digests, engine/rule metadata, per-hit support/failure, integer HP witnesses,
KO censoring, exclusions, and the exact hits rejecting each Floette SpA candidate.
It also runs a separate public search before loading the reference spreads and
records its per-game bounds, coverage, truth retention and resource limits
(12,000 projections / 12,000 assignments). These limits make the benchmark quick;
they are not the application's default search budget. Time-limited bounds can
vary with execution conditions. Regenerate the report when reviewing calculator
changes using the command above.

With every other supplied attribute fixed for validation, Floette's cumulative
compatible SpA points are 17-32 after game 1, 27-32 after game 2, and 27-32 after
game 3. These are conditional results, not public inferred bounds. The separate
12,000-projection public run (per-hit tables, ADR-068) narrows Gholdengo HP points
from 0-32 to 0-30, 4-29 and 4-29 across the three games, retaining the true 27;
Floette SpA remains unresolved at 0-32 while its HP and Def narrow to 0-13 and 0-11. Regression checks require actual certified narrowing, not merely keeping
the truth inside unchanged intervals. Seventeen of
the 44 damage observations end in KOs, which reveal only a lower damage threshold.
Local witness agreement and the two joined pairs do not certify a full consistent
HP trajectory for the entire battle. One known-spread series is a regression
corpus, not a general accuracy estimate.


Follow the [deterministic validation plan](TEST_PLAN.md) for acceptance gates,
expected per-game values, commands and the optional manual application check.
The real-series report schema is version 2; every named acceptance check must pass,
including complete coverage, declared natures and certified public narrowing.


## 25. Per-hit feasibility tables and arc consistency (ADR-068)

Every eligible hit depends on at most three undeclared investment axes (normally
the attack stat of its source and the target's HP and defense). The Node worker
evaluates all 33^k native-point combinations of those axes in one `candidateTable`
call, using the same `project` semantics as `candidateBatch`: `1` agrees with the
observed after-HP, `0` does not or is an illegal spread, `?` is unsupported and
never excludes anything. Damage rolls are shared across the target's HP investment
except for mechanics that read its HP (Multiscale's full-HP flag, Hard Press,
Pain Split, fixed damage); a per-cell oracle test pins this equivalence.

Python intersects tables over identical axes cell by cell, then removes a value
only when one table (or the 66-point budget) has no supporting combination left.
These are sound outer bounds of a relaxation: they never claim joint families,
uniqueness or a globally consistent HP timeline. Values inside a range that no
table supports are reported as `excluded_points`. Re-running propagation without
each hit lists, per stat, the hits whose individual removal loosens that bound
(`single_observation_bounds`); the findings text names them, because one
mis-modeled hit could make such a bound wrong.

The BO3 result also retains a compact, analysis-local citation for each eligible
hit: game, event, move, attacker, target and the logged before/after HP display.
The results table and verified narration show these details beside narrowed
native-point intervals. A certified hit linked to an axis is labeled as related
evidence, since several hits can constrain it jointly; it is not presented as
a standalone proof or exact damage value. The narration leads with the numerical
interval reduction when one exists and still states that other axes may remain
unresolved. Citations are excluded from duplicated raw context sent to the model;
only bounded, verified claim citations enter the explanation input.

Hits with undeclared natures, more than three axes or no table support keep the
ADR-062 marginal-endpoint search, which also remains selectable through
`InferenceOptions.search = "legacy"` (`services/bo3_inference/legacy/`). Compare
both with `python -m scripts.bo3_real_series_benchmark --search legacy --out PATH`.
On the recorded series at the same 12,000-projection cap, tables certify 10/28/44
hits and narrow 6/15/19 stats after games 1-3; the legacy search certifies one
hit per game and narrows one stat. All true values stay inside every range and
outside every excluded value. Table time is roughly 0.5-3 s per hit depending on
machine load, so the 60-second default can leave later hits without tables;
those hits are skipped explicitly, never counted as evidence.

## 26. Independent table workers (ADR-071)

At each causal checkpoint, the solver collects distinct uncached hit tables.
The adapter evaluates up to four tables concurrently on separate Champions
Node workers, then returns results in the original request order before arc
consistency runs. The table math, unsupported-cell semantics, 66-point budget,
and BO1 calculator are unchanged. `PROFESSORVGC_BO3_TABLE_WORKERS=1` selects
the sequential capacity on CPU-constrained deployments; the default is 4.

A cold comparison on the recorded three-game series measured 21.47 s with one
worker and 7.90 s with four, with identical checkpoints, point bounds,
exclusions and projection counts. This is an inference-stage measurement on
one local machine. Game-review explanation calls and the series summary remain
separate model-latency costs.

## 27. Series synthesis overlaps game narration (ADR-072)

Each review publishes its typed, calculated evidence as soon as its ground-truth
stage finishes. Once all games have published, the series coordinator can ask
the model for a summary while the three per-game explanation calls are still
running. It awaits every explanation before returning the complete result.

```mermaid
flowchart LR
    I[BO3 inference] --> R[Parallel game evidence assembly]
    R --> P[Ordered evidence publication]
    P --> S[Series summary model call]
    R --> E[Parallel game explanation calls]
    S --> J[Complete result]
    E --> J
```

The summary consumes the same ordered battle and stat evidence, never generated
game answers. BO1 has no publication subscriber. Set
`PROFESSORVGC_BO3_OVERLAP_SYNTHESIS=false` if a model provider cannot sustain
the extra concurrent request; this restores summary-after-reviews execution.

## Champions stat points (moved from the README on 2026-12-02)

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
Details: [methodology](README.md) and
[example teamsheet](example-teamsheet.json).
