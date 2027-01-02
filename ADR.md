# Architecture Decision Records — Determinism & Anti-Hallucination Hardening

**Why did the coach say that?** Start with a question below to see the evidence, the decision and its limits. For a walkthrough without code, [open a recorded battle](docs/demo.md).

## Selected decisions

| Question | Decision |
|---|---|
| How can a review cite the exact turn? | [ADR-097](#decision-097) |
| Where do the replay test cases come from? | [ADR-102](#decision-102) |
| Which questions can code answer directly? | [ADR-105](#decision-105) |
| Does the model choose better facts? | [ADR-118](#decision-118) |
| What went wrong on the frozen cases? | [ADR-119](#decision-119) |
| Which damage events help narrow hidden stats? | [ADR-121](#decision-121) |
| Why group claims by game? | [ADR-124](#decision-124) |
| Where does the waiting time come from? | [ADR-129](#decision-129) |
| Why is React the main interface? | [ADR-131](#decision-131) |
| How does a hosted job end or expire? | [ADR-141](#decision-141) |
| How do follow-up questions work? | [ADR-143](#decision-143) |
| How does the coach explain a decision? | [ADR-148](#decision-148) |
| Which model changed after the benchmark? | [ADR-157](#decision-157) |
| How does a replacement fit the rest of a team? | [ADR-159](#decision-159) |

> Companion to [CLAUDE.md](.claude/CLAUDE.md). CLAUDE.md states the invariants; this
> file records **why** each architectural change was made, what alternatives were
> considered, and what trade-offs remain. It began with ADR-001 to ADR-014 (2026-07-24/25)
> and grows with the project; later ADRs correct earlier ones. Written in English per the
> project's language policy (see the header of `.claude/CLAUDE.md`). The BO1 coaching bug
> register is ADR-089.

---

## Read first — How the bugs were found, and the corrections that came from them (ADR-042)

This section comes first because the method matters more than any single
fix: it is how every correction recorded below it from ADR-034 on was found,
and it can be repeated. The corrections of items 1-3 follow, then what the
method showed to be solid. Detail per decision: ADR-039 to ADR-041; the full
log of each stress run is not kept, the scripts are.

### Methodology — five instruments, none of them an LLM

1. **Invariants over real games.** The whole deterministic pipeline (parser,
   simulator, real `@smogon/calc`, official usage data, no LLM) runs on 90
   public replays (40 Reg M-B, 40 Reg M-C, 10 more M-B) in every regulation
   mode (auto, pinned M-B, pinned M-C), and asserts facts that must hold
   whatever the game: nobody acts after fainting, nobody is in two slots, a
   team has at most 6 and a side brings at most 4, damage ranges are ordered
   and non-negative, KO text agrees with the range, every switch option is a
   brought, living, benched Pokemon, a threat comes from a Pokemon on the
   field. 180 analyses, 3,890 per-move checks.
2. **An independent truth.** `observed_damage.py` reads the damage the log
   shows with no import from the product, so a parser bug cannot agree with
   itself. Every projection is compared with it under a stated tolerance
   (±2pp, ±5%), with Wilson intervals.
3. **Forensics, not averages.** Every miss that no EV/nature spread could
   explain was reproduced one by one with the exact calc request and the log
   lines around the hit, and given a cause. The EV envelope is the instrument:
   a miss inside it is investment variance (unknowable); a miss outside it is
   a bug until proven otherwise. That count went 56 -> 32 -> 2 -> 1 -> 0.
4. **Paired change measurement.** A fix is judged on the same hits before and
   after (exact McNemar), and a suspected improvement is ablated (switch only
   it off and re-measure). Changes that could not be measured are said so.
5. **Metamorphic and fault tests.** Swapping p1/p2 must not change any
   projection; renaming every nickname must not either; every prefix of a log
   must parse; killing the Node engine mid-analysis must not poison the next
   call; a truncated or hand-edited replay must be a typed error.

Rules that came out of the work: a benchmark number is only trusted after its
miss list has been read; the benchmark's own bugs are bugs (the EV envelope
once used the wrong request); an exclusion in a metric is a debt, written
down and later paid (multi-hit moves); and a documented number is re-measured
whenever the code under it changes.

### Item 1 — Multi-hit moves reported one hit's damage (largest numeric error)

- **Symptom.** Population Bomb read 10-12% instead of 55-66%; a Triple Axel
  read "19-66%" next to "guaranteed OHKO"; Parental Bond (Mega Kangaskhan)
  under-projected every move it used.
- **Cause.** `@smogon/calc` returns one roll array per hit; the engine
  flattened them and took the extremes of the flattened list, which is a
  single hit. The calibration benchmark excluded multi-hit moves, so it never
  measured this.
- **Correction.** The damage range is the sum over the hits (it matches the
  calc's own `range()` and KO text). Then the exclusion itself was paid: the
  log's `|-hitcount|` is parsed (`BattleEvent.hit_count`), carried as
  `CalcRequest.hits` for the move actually used only (a later alternative or
  threat has no known count), and the engine projects exactly that many hits
  (Triple Axel rises per hit, Bullet Seed rolls 2-5). The benchmark now judges
  multi-hit moves; only critical hits stay excluded.
- **Verification.** Real-engine tests (fail on the old engine); calibration on
  the same games. Honest limit: multi-hit moves are rare (7 uses in 90 games),
  so the calibration moves by 2 judged hits, not by points.

### Items 2 and 3 — Legality per regulation (the Reg M-B / Reg M-C boundary)

- **Item 2 — Megas written in prose slipped past the guard.** The guard knew
  dex spellings (`Garchomp-Mega-Z`); LLM prose says "Mega Garchomp Z" or "Mega
  Salamence". The 6 Reg M-C-only Megas went unflagged in Reg M-B answers: the
  exact leak ADR-035 promises to prevent. Correction: prose spellings
  (`Mega X`, `Mega X Z`) map back to the dex name. Remaining: other shapes
  ("Garchomp Z-Mega") are not matched.
- **Item 3 — A species listed only as its Mega was called illegal.** Usage
  data lists Pidgeot, Banette, Beedrill and Floette in Reg M-B only as
  `X-Mega`, so the roster called the base illegal: a false correction, a false
  visible warning, and the agent tools refused them. Correction: a legal Mega
  makes its base species legal.
- **Verification.** Tests that fail on the old code, and a probe with the real
  dex and the official Reg M-B data.

### Found while closing the multi-hit debt (ADR-042)

Judging the last multi-hit hit left one miss outside the EV envelope: a
Meowscarada's Triple Axel with Protean. The log showed the ability through
`|-start|...|typechange|Ice|[from] ability: Protean`, but only `-ability`
lines were read as reveals, so the usage-data guess (Overgrow, 62%) was
used. The same suffix names Rough Skin, Frisk, Solar Power, Drought and many
more (about 90 lines in the 50 Reg M-B games for the eleven most common alone). Now any `[from] ability: X` reveals X for its
holder (the `[of]` Pokemon when given, else the line's subject). Effect on
Reg M-B: misses outside any EV/nature spread 2 -> 0 (paired: 3 fixed, 1 new);
Reg M-C unchanged (6, not yet investigated).

### What the stress run showed to be solid

180 analyses and 3,890 per-move checks with no crash and no invalid range;
every replay of another regulation refused when pinned and none wrongly
refused; swapping p1/p2 changes no projection; no log prefix breaks the
parser, the simulator or the panel; the Node engine recovers on the next call
after being killed; the replay URL fetcher cannot reach another host.

### Items 4 and 5 — Spread moves on one target; Ally Switch

- **Item 4.** `@smogon/calc` applies the 0.75x spread reduction to every
  spread move in Doubles; the game applies it only when more than one target
  is hit, and the log says so with the `[spread]` tag. The move's own request
  now carries `spread_hit` and the engine drops the reduction when it is
  false (a later alternative or threat keeps the calc's default). Observed over
  projected damage of single-target spread hits: median 1.55 -> 1.08 (n = 10,
  a small sample). Reg M-B calibration: 5 misses fixed, 2 new (p = 0.45); the
  2 new are hits whose target's ally had fainted (a real single target) and
  stay inside the EV envelope.
- **Item 5.** `|swap|` (Ally Switch) was ignored: the slot map stayed inverted
  and later moves and damage lines landed on the wrong Pokemon. The metamorphic
  test (rename every nickname) had exposed it, since matching nicknames
  hid the error. The handler exchanges the two positions in the roster and
  the field ledger. The nickname-rename test now finds nothing in 90 games.
- Limit: Illusion unmasking tracks slots from the log as written and does not
  know about swaps (a Zoroark that Ally-Switches before its disguise breaks).

### The six Reg M-C misses, traced

Method as above: reproduce each with its exact request and log lines.

| Cause | Misses | Correction |
|---|---|---|
| The benchmark's own reader did not know `|swap|` | 2 | the independent reader exchanges the positions too |
| Psych Up (`-copyboost`) ignored | 2 | the user takes the target's stages, as per-stat boost events |
| Stomping Tantrum / Temper Flare after a failed move | 1 | the log's previous move by that Pokemon (missed, blocked, immune, `-fail`) sets `after_failed_move`; the engine doubles the power |
| Guard Split | 1 | **not modelled** (rare; averages Def/SpD with the ally) |

A Focus Sash / Focus Band / Sturdy survival was also a benchmark artifact: the
target stays on 1 HP, so "99% damage" is only a lower bound on a lethal hit.
It is judged like a KO now. Result: Reg M-B non-KO 59.7%, Reg M-C 66.8%,
misses outside any EV/nature spread 0 and 1 (denominators moved between the
non-KO and KO groups, so compare with care). Illusion unmasking is now swap
aware (tested only as a no-op: no real game has both).

### Hardening done alongside

- `mypy`, `ruff` and `vulture` are pinned exactly in `requirements.txt` and CI's
  lint job installs those lines (a newer mypy once reported 68 errors on the
  same code); `pyproject`'s dev extra pins mypy too.
- The UI no longer prints the exception class name (`Analysis failed —
  LogParsingError: ...`); the message is the user-facing text.

### Still open

- Guard Split / Power Split / Heart Swap (stat or stage exchanges between
  Pokemon) are not modelled.
- `Illusion` + Ally Switch together has no test on a real game.

---

## How to read this document

New ADRs use this shape: **Context** (the reported symptom and its
root cause), **Decision** (what was changed and, critically, *why that layer*
and *why that shape*), **Alternatives considered**, **Consequences**
(including honestly-stated residual limitations), and **Files touched**. Some
older entries are shorter. ADR-076 to ADR-088 were written without the last two
headings; on 2026-11-30 "Files touched" was rebuilt from their commits, and
"Alternatives considered" lists only options their text or history records.
"None recorded" means exactly that; no reason was reconstructed afterwards.

The founding decisions (ADR-001 to ADR-014) were constrained by the same
non-negotiable: the project's Clean Architecture boundary (`domain` →
`adapters`/`services` → `ui`, all wiring through `src/services/container.py`).
None of them introduce a new dependency direction, a new orchestration
backend, or a bypass of the `CalcEngineAdapter` / `StrategyKnowledgeProvider`
protocols. Where a fix could have been "patched" at the prompt layer alone
(telling the LLM to just not hallucinate), it wasn't — every fix here moves
the guarantee as far downstream into deterministic code as it will go, and
only asks the LLM to *faithfully report* what determinism already
guarantees. That single principle — **push correctness into the
domain/service layer; only ask the LLM to not contradict it** — is the
thread connecting those ADRs and the later ones (ADR-010 names it explicitly as
its own synthesis record).

---

## ADR-001 — Bench-only Pokémon must never be treated as in-play

**Status:** Accepted · `fix/bench-only-matchup-hallucination`

### Context
The LLM narrated a matchup — *"Raichu → Whimsicott using Zap Cannon: 28.9%–
34.8%"* — for a Pokémon that was team-previewed (`|poke|` line) but **never
switched into the actual battle**. The number itself was a real, correctly
computed calc result; the problem was that the calc was ever run for that
Pokémon at all, and the LLM had no way to know it hadn't played.

Root cause: `GameState.side_of()` mapped every species from `side.team` (the
full 6-mon preview roster) to its owning player. `SelectionStrategy`'s
cross-side fallback (`cross_side_matchups`, used whenever the 1st AI's own
output was empty/unusable) enumerated `side_of.keys()` — i.e. the full
preview roster, not the 4 Pokémon actually brought. Two other roster-derived
call sites (`rosters()`, `candidate_species()`) already correctly used
`side.brought()`; `side_of()` was the one path that hadn't been updated to
match.

### Decision
Make `side_of()` consistent with the rest of the domain model: derive it from
`side.brought()` (Pokémon actually seen switching in), falling back to the
full team **only** for a side that never switched anyone in at all (mirroring
the existing fallback shape in `rosters()`). No new method, no new field —
the fix is a one-line change to an existing domain method's data source,
because the *contract* ("which Pokémon exist for this analysis") already had
a single home (`GameState`) and a single correct definition (`brought()`)
elsewhere in the same class. Introducing a second, competing definition would
have been the actual architecture smell here.

### Alternatives considered
- **Filter at the selection-logic layer instead** (`cross_side_matchups`
  taking an explicit species allow-list). Rejected: this would have fixed the
  fallback path but left `side_of()` itself lying about roster membership to
  every other caller (`turn_simulator.py`, `matchup_evaluator.py` also call
  `game_state.side_of()`). Fixing the source of truth once is strictly safer
  than filtering every consumer.
- **Filter in the prompt** ("ignore Pokémon that didn't switch in"). Rejected
  on principle (see the connecting thread above): the LLM has no reliable way
  to audit that against six team-preview lines buried in a JSON context; the
  guarantee belongs in the domain layer where it can be unit-tested.

### Consequences
- `candidate_species()`, `rosters()`, `side_of()`, and every matchup/turn
  path built on top of them now agree on exactly one definition of "in
  play." Verified live: a real replay's 6-mon preview roster (2 benched per
  side) now correctly reduces to the 4 actually-brought Pokémon everywhere.
- No known regressions: the only consumer relying on the old (broader)
  behavior was the very fallback this fix targets.

### Files touched
`src/domain/models.py` (`GameState.side_of()`), `tests/test_bench_only_exclusion.py` (new).

---

## ADR-002 — Never fabricate a move; preserve move history across Mega Evolution

**Status:** Accepted · `fix/bench-only-matchup-hallucination` (2nd commit)

### Context
A verdict read *"Garchomp → Talonflame using Tackle: 11.1%–12.4%"* — Tackle
is not a move that Garchomp used, or plausibly runs, in this replay. Two
independent bugs compounded:

1. **Parser identity fragmentation.** Showdown's log distinguishes a
   Pokémon's stable per-slot *nickname* (`p2a: Staraptor`) from its current
   *appearance* (`details`, e.g. `Staraptor-Mega, L50` after Mega Evolving).
   The switch/drag handler was registering roster entries by `details`
   (current appearance) instead of by the *nick* (stable identity). The
   consequence: the moment a Pokémon Mega Evolved and was later switched back
   in, it was re-registered as a **second, brand-new PokemonSet** — with an
   empty moveset — under the post-Mega name, orphaning the moves already
   recorded against the pre-Mega name. (This is also why an earlier
   diagnostic run showed a 4-Pokémon team listed as 5 entries: `Raichu` +
   `Raichu-Mega-Y`, `Staraptor` + `Staraptor-Mega`.)
2. **A hardcoded fallback move.** `MatchupEvaluator._candidate_moves()`
   returned `mon.moves or [_DEFAULT_MOVE]` (`_DEFAULT_MOVE = "Tackle"`). Any
   Pokémon with zero recorded moves — whether genuinely (never acted) or
   because of bug #1 — silently got a fabricated move instead of being
   skipped.

### Decision
- **Fix identity at the source**, in the parser: the switch/drag handler now
  resolves a `key` — the existing bucket entry keyed by `nick` if one already
  exists, else the current `species` string (first appearance) — and
  registers/tracks under that stable key. This exactly mirrors logic
  `_handle_move` *already* used independently (`nick if nick in bucket else
  ...`) to attribute moves correctly; the switch handler was the one place
  that hadn't adopted the same rule. Making both agree, rather than adding a
  reconciliation pass afterward, keeps the parser a single linear pass with
  no second normalization stage.
- **Remove the fallback, don't relabel it.** `_candidate_moves()` now returns
  `list(mon.moves)` — nothing else. A Pokémon with no confirmed moves simply
  produces no verdict for that pairing (`_best_move_verdict` returns `None`,
  already handled by the existing `if best is None: continue`). No new
  control flow was needed — the "skip gracefully" path already existed; it
  was being bypassed by a value that always evaluated truthy in a `mon.moves
  or [...]` expression.

### Alternatives considered
- **Keep both post-/pre-Mega entries and merge them at read time**
  (`index_sets`). Rejected: this would require every future consumer of
  `side.team` to know about the merge convention, whereas fixing the parser
  once means every downstream layer sees one clean identity per Pokémon, by
  construction.
- **Replace `Tackle` with a "smarter" generic filler** (e.g. the Pokémon's
  highest-base-power learnable move from the dex). Rejected outright: this
  is exactly the class of fabrication CLAUDE.md's anti-hallucination
  invariants forbid — a plausible-sounding number is *worse* than no number,
  because it's indistinguishable from ground truth to the reader.

### Consequences
- Roster counts are now accurate (verified live: 4 Pokémon per side, not 5).
- A Pokémon's confirmed moveset is now the *union* of everything it used
  across the whole game, correctly attributed regardless of when it Mega
  Evolved — this is also what makes ADR-004 possible (the optimal-play
  feedback loop needs a trustworthy, non-fragmented moveset to enumerate).
- Residual, explicitly accepted limitation: using the **pre-Mega base
  species** as the one identity for all turns (including post-Mega ones) is
  a stat approximation for Mega'd Pokémon. This was already true before the
  fix in a less consistent form; ADR-005 makes it an honest, visible caveat
  instead of a silent one.

### Files touched
`src/adapters/parsers/showdown_parser.py`, `src/services/matchup_evaluator.py`,
`tests/test_matchup_no_fabricated_moves.py` (new).

---

## ADR-003 — Resolve a real published Smogon format instead of failing on a fictional one

**Status:** Accepted · `fix/smogon-dex-context`

### Context
Every species queried through the official `@pkmn/smogon` integration came
back as "No usage data available," even for staple VGC Pokémon. Two
independent misconfigurations, not a single bug:

1. `ORACLE_USE_SMOGON_DEX` was unset (defaults `false`) — the official-data
   path was never engaged at all.
2. `ORACLE_CHAOS_DATA_PATH` pointed at a single 8-species demo file
   (`sample_data/...json`) instead of the full tiered directory
   (`data/chaos/`), so even the Chaos **fallback** was starved of data for
   most of the roster, including a species (Basculegion) that the existing
   regulation-fallback logic could already have found in an older-regulation
   tier — the mechanism worked; the directory it was pointed at was wrong.
3. Once enabled, the Node layer (`smogonDex.js`) always queried
   `@pkmn/smogon` with the replay's *literal* format id — a project-specific
   fictional/future regulation (`gen9championsvgc2026regmb`) that Smogon's
   real host has never published. Confirmed live: `analyses()` silently
   returned empty, and `stats()`/`sets()` **threw**, because the library
   tries to `JSON.parse()` the host's 404 HTML response as if it were data.

### Decision
- **Config, not code, for #1 and #2** — this was a deployment/environment
  problem, not an architectural one; the composition root (`Container`) and
  the Chaos regulation-fallback (`ChaosRepository`) already implement exactly
  the behavior wanted, once pointed at the right inputs.
- **Graceful degrade-and-retry inside the adapter, for #3.** `smogonDex.js`
  now retries every lookup unscoped (no format filter) whenever the caller's
  literal format returns nothing, and every fetch is wrapped so a bad/unknown
  format degrades to "no data" instead of throwing. `analyses()` additionally
  sorts VGC-tagged formats first, since a VGC-focused tool should prefer real
  VGC strategy prose over, say, a Singles NU analysis, when both exist.

### Alternatives considered
- **Hardcode a list of "current" real VGC format ids to try** (e.g.
  `gen9vgc2025regh`). Rejected: this goes stale every time Smogon ships a new
  regulation and requires a code change to keep working. Deriving the
  preferred format from `analyses()`'s own unscoped response (which already
  enumerates every format Smogon has data for, this generation) is
  self-updating and needs no maintenance.
- **Silently swallow the error and keep showing "no data."** Rejected: this
  was the status quo, and it made a config/format problem indistinguishable
  from "this Pokémon genuinely isn't analyzed" (which is also a real,
  legitimate case — see Raichu below).

### Consequences
- Verified live: 7 of 8 previously-empty species now return real official
  Smogon data (via a real, published format that isn't the literal replay
  format); the 8th (Raichu) still correctly shows nothing from Smogon,
  because Smogon has genuinely never published a written analysis for it in
  any Gen 9 format — an honest negative, not a bug.
- `CompositeStrategyProvider`'s official→Chaos fallback order is unchanged;
  this ADR only makes the "official" side actually reachable.

### Files touched
`node_calc/src/smogonDex.js`, `.env` / `.env.example` (config, not committed
secrets), no Python changes.

---

## ADR-004 — Per-turn optimal-play feedback loop (deterministic counterfactuals)

**Status:** Accepted · `feat/turn-optimal-play-feedback-loop`

### Context
The existing `TurnReplaySimulator` already re-consulted the calc engine for
every real action, every turn — but only for the move actually used, i.e. it
could confirm *"was the logged result close to the projection,"* never
*"was there a better play available."* The user asked for exactly that:
re-run the engine, per turn, across every confirmed move for that Pokémon,
ranked toward OHKO, and expose the top few as explicit ground truth.

### Decision
Extend the *existing* per-turn loop rather than build a parallel one. A new
`TurnReplaySimulator._best_alternatives()` re-runs `calc.calculate()` for
every move in `attacker.moves` (the same real, non-fabricated moveset ADR-002
guarantees — deliberately reusing that guarantee rather than re-deriving a
moveset by some other means) against that turn's real target and real field
conditions, filters out status moves (reusing the existing `_STATUS_MOVES`
set), and sorts `(is_ko_guaranteed, max_percent)` descending, keeping the top
4. Because `simulate()` already iterates every turn of the whole game, this
loop's coverage is automatically exhaustive — **no restructuring of the
simulator's control flow was needed**, which is the strongest evidence this
was the right layer for the feature: the architecture already had the shape
the new requirement needed.

A new domain type, `OptimalMoveOption`, was added rather than reusing
`DamageResult` verbatim — `DamageResult` carries fields (`damage_rolls`,
`attacker`/`defender` echoed as strings) that are redundant at this
per-alternative granularity and would have bloated the JSON context sent to
the explanation LLM for no benefit.

### Alternatives considered
- **Compute this once per Pokémon (like `MatchupEvaluator`'s spotlight
  matchups) instead of per turn.** Rejected: the whole point is that the
  *field conditions* (Tailwind, Trick Room, an opponent's current HP/status)
  differ turn to turn, so "what was optimal" is only meaningful when
  evaluated against that turn's exact real state — a single aggregate
  calculation could not honestly answer the question asked.
- **Have the LLM rank the alternatives itself from raw per-move damage
  numbers.** Rejected per the connecting thread: ranking-by-KO-then-damage
  is a deterministic, testable rule; leaving it to the LLM reintroduces
  exactly the class of inconsistency (arithmetic on numbers as text) this
  whole session has been closing off.

### Consequences
- `TurnCheck.best_alternatives` (≤4, ranked) is now part of the exhaustive
  per-turn ground truth, verified live to produce genuinely actionable
  counterfactuals (e.g. a real turn where the move used had only a 77.7%
  chance to 2HKO while a confirmed alternative was a guaranteed 2HKO), and to
  respect type immunities the same way the rest of the engine does (0%
  correctly shown for an Electric move into a Ground-type).
- Prompt updated to require citing `best_alternatives`' own numbers rather
  than a guess when judging or proposing a better line for a past turn.

### Files touched
`src/domain/models.py` (`OptimalMoveOption`, `TurnCheck.best_alternatives`),
`src/services/turn_simulator.py`, `src/adapters/llm/prompts/explanation_system.txt`,
`tests/test_turn_simulator_best_alternatives.py` (new).

---

## ADR-005 — Make every approximation visible instead of silent

**Status:** Accepted · `feat/deterministic-transparency-and-forme-caveat`

### Context
Two related transparency gaps surfaced once ADR-004 shipped:

1. The **UI** had two verdict blocks — a small "spotlight matchups" list and
   a separate, collapsed "turn-by-turn" list — with no labeling to say which
   one was exhaustive. A user reasonably read the small, always-collapsed
   block as "the" deterministic output and was confused that it held only
   one entry.
2. A specific damage figure (Zap Cannon vs Basculegion, 81.0%–96.4%) didn't
   match the user's own manual calculation (131.6%–156.1%) for the *same*
   nominal matchup. Root cause, confirmed by directly querying the calc
   engine: the attacking Raichu had Mega Evolved into a **custom forme**
   (`Raichu-Mega-Y`) this specific mod defines, which simply does not exist
   in the standard `@pkmn/dex` package the calc engine is built on — verified
   live, the engine has zero stat data for it. Every calc for that Pokémon
   was silently computed against its un-evolved base stats. This is a true
   data-availability gap: the mod's custom stat block isn't published
   anywhere our tooling (or, realistically, any offline tooling) can reach.

### Decision
Since the *number itself* cannot be made correct without data that doesn't
exist anywhere accessible, the decision was to make the **approximation
explicit** everywhere it appears, rather than attempt a fix that would either
(a) silently keep using base stats, or (b) guess at custom stats and risk
manufacturing a second, fabricated number — which ADR-002 already established
as unacceptable.

- `PokemonSet.battle_formes: list[str]` — the parser (reusing the exact
  identity-merge logic from ADR-002, which already distinguishes "current
  appearance" from "stable identity") now *records* an observed forme change
  without re-fragmenting the roster.
- `MatchupEvaluator.forme_caveat()` turns that into a plain-language note,
  wired into both `MatchupVerdict.stat_caveat` and `TurnCheck.stat_caveat` —
  the two existing "one verdict" containers, not a new parallel structure.
- Every damage figure (spotlight matchup, per-turn check, and best
  alternative) now also carries the calc engine's own `description` string
  (e.g. `"0 SpA Raichu Zap Cannon vs. 0 HP / 0 SpD Basculegion: ..."`) — this
  data already existed inside `DamageResult.description` from the very first
  version of the calc adapter; it simply hadn't been propagated onto the two
  newer, narrower result types (`TurnDamageCheck`, `OptimalMoveOption`).
- The explanation prompt now *requires* citing `stat_caveat` when non-empty
  and the EV/nature spread from `description` when presenting a headline
  number — closing the loop so the LLM cannot present an approximated figure
  as if it were exact.
- UI: relabeled both expanders with entry counts and a one-line explanation
  of which is exhaustive; the turn-by-turn one now defaults to expanded.

### Alternatives considered
- **Attempt to model the custom Mega's stats** (e.g. by inferring a
  plausible stat boost from observed damage rolls). Rejected: this is
  reverse-engineering a fabrication from evidence, which is a more
  sophisticated but not fundamentally different violation of the "never
  invent data" invariant than the ADR-002 `Tackle` fallback was.
  Transparency about a genuine limitation is the only honest option here.
- **Hide Mega'd Pokémon from calc entirely** (skip verdicts/turns involving
  them). Rejected: a *base-stat approximation with a clear caveat* is more
  useful to a VGC coach than no analysis at all for a Pokémon that plays a
  central role in the game — and the timeline/turn-by-turn ground truth
  (actual damage taken, actual faints) is completely unaffected by this
  limitation regardless, since that comes from the log, not the calc engine.

### Consequences
- No damage number in this pipeline can now be silently wrong about a Mega
  Evolution or other unrecognized forme — the reader always has both the
  spread assumption (`description`) and, when relevant, the forme caveat.
- This is the first ADR in the session that adds a *user-facing* honesty
  signal rather than only fixing an internal correctness bug — a deliberate
  shift once the underlying data gap was confirmed to be unfixable with
  available tooling.

### Files touched
`src/domain/models.py` (`PokemonSet.battle_formes`, `MatchupVerdict.stat_caveat`,
`TurnCheck.stat_caveat`, `TurnDamageCheck.description`,
`OptimalMoveOption.description`), `src/adapters/parsers/showdown_parser.py`,
`src/services/matchup_evaluator.py`, `src/services/turn_simulator.py`,
`src/ui/app.py`, `src/adapters/llm/prompts/explanation_system.txt`,
`tests/test_forme_caveat.py` (new).

---

## ADR-006 — Make Protect-family blocks a first-class, quantified event

**Status:** Accepted · `feat/protect-prediction-risk-reward`

### Context
The explanation narrated Protect plays superficially ("X used Protect, a
defensive play to avoid damage") with no quantified stakes and no reasoning
about the decision itself. Root cause: when a Protect-family move blocked a
**spread** move, the blocking Pokémon never receives a `-damage` log line —
so it silently vanished from the reconstructed `BattleEvent` entirely. Neither
the ordered timeline text nor `turn_by_turn_checks` ever recorded that the
move *had been aimed at them*, or what it would have dealt had the read been
wrong. The LLM had nothing quantified to reason about, only bare narration —
this was a data-availability gap in the timeline reconstruction, not a
prompting problem, and it needed a parser-level fix before any prompt change
could produce genuine depth.

### Decision
- Parse the previously-unhandled `-activate|POKEMON|move: X` log tag: when
  `X` is a Protect-family move, record the blocking species on a **new,
  separate** `BattleEvent.blocked` list — deliberately NOT merged into
  `targets`, so no existing target-order-dependent logic (`_speed_for`,
  `_best_alternatives`, which both key off `targets[0]`) is disturbed.
- Render the block directly in the ordered timeline text (e.g. `"Ceruledge
  blocked (Protect)"` next to the move's real hit), since `battle_result` is
  the LLM's primary ground-truth read of causality.
- `TurnReplaySimulator._damage_checks` now ALSO computes projected damage
  against `blocked` targets (tagged `actual_result="blocked (Protect)"`) —
  additive to the existing per-target loop, not a new code path.
- Prompt: a new "Predictive / risk-reward analysis" section requiring every
  Protect-read turn to be quantified from this new data, classifying moves as
  spread (protect-resistant, no read required) vs. single-target (a genuine
  commitment), and framing a genuine 50/50 turn briefly in game-theory terms.

### Alternatives considered
- **Add `blocked` species directly into `targets`.** Rejected: chronologically,
  the `-activate` block line usually precedes the real `-damage` line for a
  spread move's other target, so a naive append would have made the blocked
  (unhit) Pokémon `targets[0]` — silently redirecting `_speed_for` and
  `_best_alternatives` onto the wrong, unhit defender. A separate list has no
  such ordering hazard.
- **Infer the block purely from prompt reasoning** ("if Protect appears near
  a spread move in the timeline, assume it was blocked"). Rejected per the
  session's guiding principle: an inference is not a guarantee, and the actual
  declared target of a move (`p2a: Ceruledge` in the log's `move` line itself)
  is a fact the parser can capture exactly, once.

### Consequences
- Verified live against the reported replay: Ceruledge's turn-1 Protect is
  now known to have blocked a specific, quantified projected hit — turning
  "avoided damage" into an actual number the LLM can cite.
- No change to `targets`-consuming code paths; `blocked` is purely additive.

### Files touched
`src/domain/models.py` (`BattleEvent.blocked`), `src/adapters/parsers/showdown_parser.py`,
`src/services/turn_simulator.py`, `src/adapters/llm/prompts/explanation_system.txt`,
`tests/test_protect_block_detection.py` (new).

---

## ADR-007 — Tell the calc engine this is a Doubles game

**Status:** Accepted · follow-up to `feat/protect-prediction-risk-reward`

### Context
Testing ADR-006 surfaced a second, independent, and considerably larger
problem: a user's own manual calculation for a spread-move Earthquake didn't
match ours (ours read as a "guaranteed OHKO"; theirs did not), and — separate
from that — the LLM's answer cited yet a *third*, fabricated number for the
same figure (a hallucination `NEVER recompute a number` rules hadn't fully
suppressed).

Investigating the first discrepancy found the real, previously-undiscovered
bug: `node_calc/src/calcEngine.js` constructed `@smogon/calc`'s `Field` object
without ever setting `gameType`, which **defaults to `"Singles"`**. Confirmed
directly against the library: `@smogon/calc` only applies the standard 0.75x
spread-move damage reduction (the mechanic that already exists for any move
hitting 2+ Pokémon in a real Doubles battle) when `field.gameType ===
"Doubles"`. Since this entire project analyzes VGC — which is *always*
Doubles — every spread-move calculation ever run (Earthquake, Rock Slide,
Heat Wave, Muddy Water, and every other multi-target move used throughout
this session's examples) had been silently overstated by the missing ~25%
reduction (a ~1.33x inflation). Live comparison for the exact reported
matchup: Garchomp's Earthquake vs. Ceruledge read as **113.3–136% ("guaranteed
OHKO")** under the old default; the correct Doubles figure is **85.3–101.3%
("12.5% chance to OHKO")** — a materially different, and much less certain,
result.

### Decision
Hardcode `gameType: 'Doubles'` into both `Field` constructions in
`calcEngine.js` (`calcDamage` and `compareSpeed`), unconditionally — not
threaded through as a configurable parameter from Python. This project has no
Singles mode and CLAUDE.md states its scope as VGC-only; a config knob for a
mode the product never runs in would be speculative generality, not
flexibility. The one caveat (see Consequences) is accepted rather than
engineered around, for the same reason.

Separately, since the LLM's own fabricated number surfaced *while* fixing
this, the prompt gained a dedicated rule forbidding any recomputation
(doubling/halving/summing/averaging) of a context figure, plus a rule against
implying causality between non-adjacent turns without a named, still-active
mechanism — both failure modes seen in the same reported answer.

### Alternatives considered
- **Pass `gameType` per-request from Python, computed from the actual number
  of live opposing Pokémon that turn.** More "correct" in the rare edge case
  where a spread move only has one legal target left (partner already
  fainted) — real Pokémon does not apply the reduction there. Rejected as
  disproportionate: it requires threading turn-specific board state through
  every calc call for a rare edge case, when the overwhelmingly common case
  (2 live targets) is exactly what the global default now handles correctly.
  Documented as a residual limitation instead (see Consequences).
- **Leave it configurable with `Doubles` as the new default.** Rejected: no
  caller in this codebase, now or foreseeably, would ever pass `Singles` —
  a parameter nobody varies is not a parameter, per the project's own
  "no placeholder/speculative code" convention (CLAUDE.md §2.10).

### Consequences
- Every spread-move damage figure computed by this project, retroactively,
  was too high by ~33%. This is a strict accuracy improvement with no
  known downside for VGC analysis.
- Residual, explicitly accepted limitation: because `gameType` is now a
  static "Doubles" setting rather than turn-aware, a spread move calculated
  for a turn where only ONE opposing Pokémon was actually alive/targetable
  (its partner already fainted) will still have the reduction applied, which
  very slightly understates that specific edge case. This is judged
  acceptable against the alternative of leaving the far more common case
  wrong by a full third.
- Verified live: single-target moves (e.g. Zap Cannon) are byte-for-byte
  unaffected, confirming the fix is scoped exactly to spread moves as
  intended.

### Files touched
`node_calc/src/calcEngine.js`, `src/adapters/llm/prompts/explanation_system.txt`,
`tests/test_calc_engine_gametype.py` (new — the first integration test in the
suite to exercise the real Node subprocess rather than the in-memory fake,
because this specific bug class lives entirely in how the Node side talks to
`@smogon/calc` and no fake could have caught it).

---

## ADR-008 — Precompute the Protect-read classification instead of asking the LLM to derive it

**Status:** Accepted · follow-up to `feat/protect-prediction-risk-reward`

### Context
Even after ADR-006 gave the LLM fully quantified block/spread data and ADR-007
fixed the underlying numbers, a real reported answer for "how did the winner
predict the loser's Protect" was still shallow — no numbers cited, and its
central claim was backwards. Live re-verification of the exact reported
replay through the real `TurnReplaySimulator`/`@smogon/calc` (bypassing only
the LLM call, blocked by network policy in the verification sandbox) showed
the ground truth actually says the opposite of the reported answer: the
answer credited the winner's turn-5 Heat Wave as "predicting" the loser's
Garchomp Protect, but Heat Wave is a **spread** move that guaranteed-hits
Staraptor regardless (41.3–48.8%, and Staraptor dies to the same-turn
follow-up) while the blocked Garchomp only avoided 13.7–16.4% chip — no real
threat. That Protect was a **misallocated** read on the losing side, not a
prediction by the winner. The one genuine single-target read in the game
(turn 2, Garchomp blocking Close Combat) went uncredited entirely.

Root cause: ADR-006's prompt section asked the LLM to derive this
classification itself — spread-vs-single-target, "was this an immediate
threat", "was this misallocated relative to a teammate lost the same turn"
— from raw percents and KO-chance text, in prose, under a long rule list.
`gpt-4o-mini` (this project's default model) does not reliably do that
multi-step classification correctly even with explicit rules present. This
is a prompting-robustness problem, not a data-availability one — the exact
numbers needed were already sitting in `turn_by_turn_checks`, just not
pre-classified.

### Decision
Add `TurnReplaySimulator.build_protect_reads(checks, game_state) ->
list[ProtectRead]`, run once after `simulate()` (needs the full turn list,
since "did a teammate faint this exact turn" lives in a different
`TurnCheck` than the block itself). It is a pure derived read over data
`simulate()` already computed — no new engine calls, no new HP-tracking
ledger (confirmed nothing like that exists anywhere in the parser/models
today, and building one correctly would additionally require parsing
`-heal` lines, which the parser doesn't handle — real scope creep for no
need here). Each `ProtectRead` carries: `is_spread_move`/`is_genuine_read`
(from the existing `"spread"` effects tag); `was_immediate_ko_threat`
(`"OHKO" in value_denied.projected_ko_text` — a controlled vocabulary
`@smogon/calc`'s own `kochance().text` already produces, where multi-hit
texts like `"guaranteed 2HKO"` never contain the substring `"OHKO"`);
`misallocated` (not an immediate threat AND a same-side teammate fainted
that same turn, found by scanning the other `TurnCheck`s for that turn);
`value_denied`/`other_targets_hit` (the exact `TurnDamageCheck` entries to
quote). `explanation_system.txt`'s "Predictive / risk-reward analysis"
section was rewritten to primarily instruct: look up the matching
`protect_reads` entry and report its precomputed fields, rather than
re-deriving the classification from scratch. This is the same principle as
every prior ADR: push the guarantee into deterministic code; only ask the
LLM to faithfully report it.

A second, independent bug surfaced live-verifying this against the exact
reported replay: turn 5's block resolved to the wrong player entirely.
`GameState.side_of()` (pre-existing, used everywhere species need a player)
is a global species -> single-player map built with `dict.setdefault` —
when BOTH sides bring a same-named species (this replay has a Garchomp on
BOTH teams, an ordinary VGC mirror, not an edge case), the second side's
Garchomp silently collapses onto whichever side was inserted first. This
flipped turn 5's `blocker_player` to p1 instead of p2, which zeroed out
`misallocated`/`teammate_fainted` for exactly the turn this ADR's example is
built around. Fixed locally, without touching `side_of()` itself (too many
existing call sites, including ADR-001's cross-side matchup logic, rely on
its current global semantics — redesigning the species-keyed domain model to
be player-aware everywhere is a much larger change than this fix warrants):
`build_protect_reads` now resolves a blocker's player by checking which
side's `brought()` roster actually contains that species, preferring the
side OPPOSITE the attacker (a Protect block is virtually always against an
opposing move) before ever falling back to the lossy global map.

### Alternatives considered
- **Track HP per Pokémon per turn to judge "was this Pokémon actually in KO
  range".** More general than the koChance-text check, but requires the
  parser to also handle `-heal`/drain/recoil correctly to stay accurate —
  real new scope with real correctness risk, for a signal the calc engine's
  own KO-chance text already gives for free at the same trust level as every
  other number this project already treats as ground truth.
- **Just tighten the prompt wording further (add more rules/examples).**
  Already tried once (ADR-006); a live re-check with the same replay shows
  it wasn't sufficient. Adding more prose rules does not fix a model
  reliably failing a multi-step classification task — moving the
  classification into code does.
- **Merge concentrated/split-fire detection into the same precomputed
  structure.** Deferred: it requires pairing two attackers' target choices
  within a turn, a distinct and non-trivial aggregation. Left as prose
  guidance in the prompt (unchanged from ADR-006) rather than silently
  dropped, with the gap noted here for a future pass.

### Consequences
- Live-verified against the exact reported replay: turn 1 (Ceruledge blocks
  spread Earthquake) → `is_genuine_read=False`; turn 2 (Garchomp blocks
  single-target Close Combat) → `is_genuine_read=True, misallocated=False`;
  turn 5 (Garchomp blocks spread Heat Wave while Staraptor dies) →
  `is_genuine_read=False, misallocated=True, teammate_fainted="Staraptor"`,
  `blocker_player="p2"` (correct side, post mirror-match fix) — matching the
  corrected read of the game, opposite of the original shallow answer.
- `AnalysisResult.protect_reads` also surfaces in the Streamlit transparency
  panel (`src/ui/app.py`), same pattern as `verdicts`/`turn_checks`.
- The mirror-match fix is local to `build_protect_reads`; `side_of()` itself
  is untouched, so its existing (lossy-on-mirror) behavior elsewhere in the
  codebase is unchanged — an explicitly accepted residual limitation outside
  this feature's scope, not newly introduced by it.
- Residual limitation, stated rather than hidden: the LLM call itself could
  not be re-verified live in the environment this fix was built in (network
  to OpenAI/Gemini blocked there) — the deterministic layer and its five new
  regression tests (including one dedicated to the mirror-match fix) are
  verified directly; a live answer should be spot-checked against the new
  `protect_reads` context after merging.

### Files touched
`src/domain/models.py` (`ProtectRead`, `AnalysisResult.protect_reads`),
`src/services/turn_simulator.py` (`build_protect_reads`,
`_resolve_blocker_player`), `src/services/analysis_service.py`,
`src/services/langchain_orchestrator.py`,
`src/adapters/llm/prompts/explanation_system.txt`, `src/ui/app.py`,
`tests/test_protect_reads.py` (new).

---

## ADR-009 — Actually send the observed Mega forme to the calc engine

**Status:** Accepted · `fix/upgrade-smogon-calc-for-champions-megas`

### Context
User report, with a working repro: calling `@smogon/calc` directly —
`new Pokemon(gen, 'Staraptor-Mega', {...})` — gives correct Mega Staraptor
stats and a real damage number, but this project's pipeline reported it had
no data for that forme (or several others) and silently fell back to base
Staraptor. Two independent, stacked bugs, both live-verified against the
real Node subprocess before any fix was written:

1. **Pinned dependency version.** `node_calc/package.json` pinned
   `"@smogon/calc": "^0.10.0"`. Diffing the installed 0.10.0's gen-9 species
   data against the current published 0.11.0 (what an unpinned
   `npm install @smogon/calc` — what the user ran — actually gets) found
   **49 new Mega-forme entries** added in 0.11.0, including `Staraptor-Mega`
   and, confirmed directly, `Raichu-Mega-Y` — the exact species ADR-005
   investigated and declared a genuine, permanent data-availability gap
   ("does not exist anywhere our tooling can reach"). That conclusion was
   correct against 0.10.0 at the time; it stopped being true the moment
   0.11.0 shipped, and nothing in this project was watching for that.
2. **The calc was never actually asked for the observed forme, in any
   version.** `src/adapters/parsers/showdown_parser.py`'s `record_forme`
   deliberately keeps a Mega-Evolved Pokemon's stable roster identity in
   `PokemonSet.species` (e.g. `"Staraptor"`) and records the observed
   appearance separately in `battle_formes` — a correct ADR-002/ADR-005
   decision, made so the roster/moveset merge never fragments into two
   Pokemon. But `SmogonCalcAdapter._mon_payload` only ever read
   `mon.species` — it never looked at `battle_formes` at all. So even with
   0.11.0 installed and Mega Staraptor's data available, every calc call
   for it still computed on base stats. `MatchupEvaluator.forme_caveat`'s
   docstring claim ("the calc engine has no data for non-standard formes")
   was only ever half true: the engine was simply never asked.

### Decision
- Bump `@smogon/calc` to `^0.11.0` (`node_calc/package.json`); confirmed via
  `node -e` that no exported API (`Field`, `Move`, `Pokemon`, `calculate`,
  `kochance()`, `fullDesc()`, `getFinalSpeed`) changed shape between
  versions, and `@smogon/calc` has no runtime dependency on `@pkmn/dex`/
  `@pkmn/data` (only a `@types/node` dev dependency) — zero peer-conflict
  risk with this project's other Node deps.
- `node_calc/src/calcEngine.js`: `buildPokemon` now accepts an optional
  `battleForme` on the spec. It tries that forme first via a
  `speciesResolves(gen, name)` check (`!!gen.species.get(toID(name))` — the
  library's species lookup only matches the lowercased/stripped `id` form,
  not the display name, confirmed live: `gen.species.get('Charizard-Mega-Y')`
  is `false`, `gen.species.get('charizardmegay')` is a real object) and
  falls back to the base `species` exactly as before when it doesn't
  resolve — preserving ADR-005's safety net for whatever the *next* unknown
  custom forme turns out to be, in a future format or before the next
  `@smogon/calc` release catches up.
- `SmogonCalcAdapter._mon_payload` now sends `battleForme:
  mon.battle_formes[-1]` (last observed) whenever `battle_formes` is
  non-empty. `PokemonSet.species` is untouched — the fix is scoped to the
  one place that talks to the calc engine, not the identity model.
- A new tiny read-only IPC command, `formeResolves`, exposes
  `speciesResolves` directly (`SmogonCalcAdapter.forme_resolves`, added to
  the `CalcEngineAdapter` Protocol). `MatchupEvaluator.forme_caveat` changed
  from a `@staticmethod` that unconditionally warned whenever
  `battle_formes` was non-empty, to an instance method that only warns when
  `forme_resolves` (cached per `(gen, species)` for the evaluator's
  lifetime — one extra IPC round-trip per distinct forme per analysis run)
  says the engine genuinely couldn't resolve it. A caveat on an exact
  number is exactly the kind of dishonesty this project's own transparency
  rules (ADR-005) exist to prevent — the fix is symmetric with that ADR's
  spirit, not a departure from it.

### Alternatives considered
- **Thread a per-call "usedBaseFormeFallback" flag through `DamageResult`/
  `SpeedComparison`/`TurnDamageCheck`/`OptimalMoveOption` instead of a
  dedicated existence-check command.** Would avoid the extra IPC round-trip
  entirely. Rejected: four DTOs (plus their `.model_dump()` surface reaching
  the LLM prompt and the UI) would need new fields for what is, in the end,
  a cosmetic decision (whether to print a disclaimer) — a much larger blast
  radius than a tiny, cacheable, side-effect-free existence check that
  keeps "is the number right" (calcEngine.js) and "should we disclaim it"
  (`forme_caveat`) as two independently reasoned-about, single-responsibility
  concerns.
- **Just bump the version and stop there.** Rejected as incomplete: live
  testing showed this alone does nothing for the actual numbers, because
  bug 2 exists independently of the library version — `_mon_payload` never
  read `battle_formes` in 0.10.0 either. Shipping only the version bump
  would have looked like a fix (the user's `Staraptor-Mega` case specifically
  would start "existing" in our dependency tree) while leaving every Mega'd
  Pokemon's damage numbers exactly as wrong as before.

### Consequences
- Live-verified: `Staraptor-Mega` Brave Bird vs. a neutral Sinistcha now
  reads 154.7–183.5% (guaranteed OHKO, real Mega Atk/Spe) through the full
  `MatchupEvaluator.evaluate()` path, versus 104.1–123.2% on base Staraptor
  stats — and `stat_caveat` for that verdict is now `""` (previously would
  have been a "base stats used" note on an already-correct number, or, pre
  version-bump, on a genuinely-approximated one).
- ADR-005's own motivating example, `Raichu-Mega-Y`, is now itself
  resolvable — that ADR's "does not exist anywhere accessible" framing is
  explicitly superseded for this specific species (ADR-005 as a mechanism
  — record the forme, caveat when unresolved — remains fully valid and is
  what THIS ADR builds on, not replaces).
- Residual, explicitly accepted limitation: a forme published to Showdown
  battles used for real replays but not yet in whatever `@smogon/calc`
  version is pinned at analysis time will still silently compute on base
  stats — now correctly caveated (via the live `forme_resolves` check)
  rather than silently wrong, but not exact. The dependency will need
  bumping again whenever `@smogon/calc` catches up to newly-added Champions
  Megas; nothing in this fix automates that.

### Files touched
`node_calc/package.json` (`@smogon/calc` `^0.10.0` -> `^0.11.0`),
`node_calc/src/calcEngine.js` (`toID`, `speciesResolves`, `buildPokemon`,
`formeResolves`), `node_calc/calc_server.js` (`formeResolves` command),
`src/adapters/calc/smogon_calc_adapter.py` (`_mon_payload`,
`forme_resolves`), `src/domain/interfaces.py` (`CalcEngineAdapter.
forme_resolves`), `src/services/matchup_evaluator.py` (`forme_caveat`
instance method + cache), `tests/conftest.py` (`FakeCalcEngine.
forme_resolves`), `tests/test_forme_caveat.py`,
`tests/test_calc_engine_mega_forme.py` (new).

---

## ADR-010 — Stage synthesis: verify live, push every judgment call into deterministic code

**Status:** Accepted · synthesis, no independent code change — formalizes the
shared principle behind ADR-008 and ADR-009 (`fix/precompute-protect-read-
classification`, `fix/upgrade-smogon-calc-for-champions-megas`)

### Context
Two reports arrived in the same working stage, superficially unrelated:
(1) predictive "who read whose Protect" analysis reads as shallow or
outright backwards; (2) the calc engine claims to have no data for Mega
Evolutions it demonstrably has. Root-causing both surfaced the *same*
underlying failure shape, twice:

- In both cases, some layer of the pipeline was left to make a judgment
  call it was never actually equipped to make correctly. ADR-008: the LLM
  was asked to classify spread-vs-single-target and misallocation from raw
  percentages, in prose, under a long rule list — a multi-step
  classification `gpt-4o-mini` doesn't reliably get right no matter how the
  rules are worded. ADR-009: `MatchupEvaluator.forme_caveat` assumed,
  unconditionally and permanently, that "the calc engine has no data for
  non-standard formes" — true when first written (ADR-005), but a static
  belief nothing ever re-checked against reality as the underlying library
  changed.
- In both cases, **live-verifying the reported symptom against the real
  deterministic engine — before designing a fix — surfaced a second,
  compounding bug the original report never mentioned.** ADR-008's
  live re-check of the exact reported replay found `GameState.side_of()`
  misattributing a blocked Pokemon to the wrong player whenever both sides
  field the same species (an ordinary VGC mirror match, not an edge case).
  ADR-009's live re-check of the user's own repro found that the calc
  adapter never read `PokemonSet.battle_formes` *at all*, independent of
  which `@smogon/calc` version was installed — so bumping the dependency
  alone would have looked like a fix while changing nothing.

Neither compounding bug was hypothesis-reachable from the original report
text alone; both were only found by actually running the real engine
against the real reported case and checking the output number-by-number.

### Decision
Record the shared principle explicitly, since it should now govern how this
codebase is extended, not just describe two commits after the fact:

1. **Never let an LLM prompt, or a static assumption written down once, make
   a classification a deterministic check could answer instead.** When a
   question has a real, checkable answer ("does the engine's dex resolve
   this species?", "was this move spread or single-target?", "did a
   teammate die this exact turn?"), compute it once in Python/Node and hand
   the LLM (or the caveat logic) the conclusion — never the raw ingredients
   and a hope that prose reasoning gets it right. This is CLAUDE.md §1's
   "the LLM explains ground truth; it never invents it" applied one layer
   deeper: it also means don't let a hardcoded assumption silently stand in
   for ground truth that a live check could provide instead.
2. **Reproduce a reported bug live against the real engine before designing
   the fix, not just against the in-memory fakes.** The fakes exist for
   fast regression coverage *after* the real root cause is known and fixed
   — they cannot themselves diagnose a bug that lives in real dependency
   data or real IPC behavior. Both fixes in this stage found a second real
   bug this way; a fix designed only from the bug report's own description
   would have shipped past it.
3. **When a live check becomes possible where only a static assumption
   existed before, retire the assumption — don't let an old caveat keep
   firing once what it warned about is verifiably no longer true.** A stale
   "this number is approximate" disclaimer on a now-exact number is its own
   flavor of the dishonesty ADR-005's transparency rules exist to prevent;
   correctness-signaling has to stay live, not just correctness itself.

### Alternatives considered
- **Leave ADR-008 and ADR-009 as two disconnected point-fixes.** Rejected:
  the recurring shape (unverified judgment call; stale static assumption;
  a second bug only live verification could find) is exactly the kind of
  pattern this project's ADR corpus exists to make checkable for future
  contributors, not merely coincidental between two nearby commits. Naming
  it once, explicitly, turns "we happened to do this twice" into "this is
  how we do it here."

### Consequences
- A new "does the engine actually know X" check added to this codebase
  should default to a live, cached lookup (the `forme_resolves` pattern),
  not a comment asserting a permanent limitation.
- New LLM-facing analysis in this codebase should default to precomputing
  the classification in Python (the `protect_reads` pattern) and let the
  prompt only narrate the precomputed conclusion, reserving prose reasoning
  for genuinely open judgment calls the data doesn't settle either way.
- A bug report against this codebase should be reproduced against the real
  Node engine (and, network permitting, the real LLM) before a fix is
  designed — the sandboxed environment this stage was built in couldn't
  reach the LLM providers, which is why both fixes explicitly document that
  as a residual verification gap rather than silently skipping it.

### Files touched
None — this is a synthesis record. See ADR-008 and ADR-009 for the concrete
code changes it formalizes.

---

## ADR-011 — Wrap the LangChain explanation call so a provider failure never reaches the UI raw

**Status:** Accepted · `fix/upgrade-smogon-calc-for-champions-megas`

### Context
User report with a full traceback: an exhausted OpenAI quota
(`openai.RateLimitError` / `insufficient_quota` / `credit_balance_exhausted`,
HTTP 429) crashed the Streamlit app with a raw Python stack trace instead of
a readable message, even though `src/ui/app.py` already has a
`try/except OracleVGCError` block (added in an earlier session) specifically
to render provider/parsing/calc failures as a friendly `st.error(...)`.

Root cause: that existing handler only catches `OracleVGCError` and its
subclasses. `OpenAIProvider`/`GeminiProvider` (the native orchestrator's LLM
adapters) already wrap every SDK exception into `LLMProviderError` — an
`OracleVGCError` — so the native pipeline was already safe. But
`ORACLE_ORCHESTRATOR` defaults to `langchain`, and
`LangChainAnalysisOrchestrator` never routes through those adapters at all:
it builds its own LCEL chains directly around the raw LangChain chat model
(`RunnableLambda | chat_model | StrOutputParser()`), for streaming/parsing
reasons unrelated to error handling. The selection-chain call already
tolerates failure (a bare `except Exception: raw = "{}"`, falling back to an
empty plan), but the explanation-chain call — the literal crash site in the
report's traceback — had no error handling at all, so any raw SDK exception
(quota, rate limit, auth, network) reached Streamlit unhandled. A dead-code
class, `LangChainLLMProvider` in `src/adapters/llm/langchain_provider.py`,
already implements exactly this wrapping pattern but is never used by the
orchestrator, which builds its own chain around the bare chat model instead.

### Decision
- Wrap the explanation chain's `.invoke()` call in
  `LangChainAnalysisOrchestrator.analyze()` in a
  `try/except Exception -> raise LLMProviderError(...) from exc`, the same
  shape already used in `OpenAIProvider.complete()`, `GeminiProvider.complete()`,
  and `LangChainLLMProvider.complete()` — one consistent pattern across
  every LLM call site in the codebase, native or LangChain-backed. This
  alone routes a provider failure into the SAME `except OracleVGCError`
  branch `app.py` already had, no UI changes required to stop the crash.
- Since the existing UI tip text only suggested "check your API keys" (right
  advice for an auth failure, not for an exhausted-quota one), `app.py`
  gained a small `_error_tip(exc)` helper that recognizes common
  quota-exhaustion and rate-limit substrings in an `LLMProviderError`'s own
  message (`"insufficient_quota"`, `"credit_balance_exhausted"`, `"rate
  limit"`, `"429"`, `"resource_exhausted"`, ...) and points at the specific
  fix — add billing, or switch provider in the sidebar (since deterministic
  calc/Chaos data is provider-independent, only the final explanation needs
  the LLM) — falling back to the previous generic tip for anything else.
  This is presentation-layer string formatting, not business logic, so it
  stays inside `src/ui/app.py` per the Clean Architecture boundary.

### Alternatives considered
- **Route `LangChainAnalysisOrchestrator` through the existing (currently
  unused) `LangChainLLMProvider` instead of hand-building LCEL chains.**
  Would delete the duplicate error-wrapping logic this ADR adds, but
  requires rebuilding the selection chain's JSON-mode/streaming behavior on
  top of a `LLMProvider.complete()`-shaped call, a materially larger,
  riskier change than the two-line fix this bug actually needed. Noted as a
  reasonable follow-up refactor, not done here.
- **Catch the raw exception in `app.py` instead of the orchestrator.** Would
  require the UI layer to know about LangChain/OpenAI/Gemini SDK exception
  types directly, breaking the "UI is a pure view" rule (CLAUDE.md §3) that
  every other failure category already respects by raising a typed
  `OracleVGCError` from the service/adapter layer instead.

### Consequences
- Live-verified with a raising fake chat model standing in for a failed SDK
  call (`tests/test_langchain_orchestrator.py`): the exception surfaces as
  `LLMProviderError` from `analyze()`, not a raw SDK exception — the same
  contract the native orchestrator already guaranteed.
- Deterministic calc/Chaos/turn-check data computed before the explanation
  call is simply discarded on this failure path, same as before — a partial
  result is not returned. Documented as unchanged behavior, not addressed by
  this fix (the report was specifically about the crash, not about wanting a
  partial analysis).
- `LangChainLLMProvider` remains unused dead code; left as-is (out of scope
  — see Alternatives).

### Files touched
`src/services/langchain_orchestrator.py`, `src/ui/app.py`,
`tests/test_langchain_orchestrator.py`.

---

## ADR-012 — Capture a forfeit as ground truth; forbid cross-side attribution in synthesis prose

**Status:** Accepted · `fix/detect-forfeit-and-side-attribution`

### Context
User report with a real replay and the actual generated answer: a game that
ended when `42 s` (p1) forfeited (`|-message|42 s forfeited.` immediately
before `|win|SiniVGC`) produced an explanation with two compounding
fabrications:

1. An invented framing — "SiniVGC (p2) emerged victorious... with a score of
   3-2, showcasing strategic plays and effective decision-making throughout
   the three turns" — describing a normal, fought-to-conclusion team wipeout
   that never happened. The game was 3 turns of real play followed by a
   forfeit; nothing in the data supports "effective decision-making
   throughout" implying a complete, earned victory.
2. A genuine cross-side misattribution in the concluding synthesis: "the
   winning play for SiniVGC was... Annihilape's early damage on Gholdengo...
   allowing p2 to capitalize on their speed advantage." Annihilape is p1's
   (the LOSING side's) Pokemon — its own damage output got credited to the
   winner's strategy.

Root-caused (confirmed by grep before writing any fix): the parser never
handled the `-message` log tag at all — no code path referenced it. So
`battle_result` for this game carried a `winner`, a KO-derived score, and
the 3-turn timeline, with **zero indication the match ended by forfeit**.
Left with only "here's 3 turns and a winner," the explanation model filled
the gap with a generic, plausible-sounding "how a competitive game is won"
narrative — exactly the shape of hallucination this project's prompt rules
already fight, but for a gap the deterministic layer had never closed. The
misattribution (finding #2) is independent of the forfeit and not explained
by it alone: nothing in the existing "Absolute rules" explicitly forbade
crediting a losing side's own move to the winning side's strategy in a
free-form synthesis paragraph (as opposed to misquoting a specific number,
which is already forbidden) — a real gap in its own right.

### Decision
- `BattleOutcome` gains `forfeited_player`/`forfeited_name` (`src/domain/models.py`).
  `ShowdownReplayParser` now parses `-message` lines matching `"<name>
  forfeited."` and resolves the name to a player via the existing
  `player_names` map (`src/adapters/parsers/showdown_parser.py`) — the same
  identity-resolution approach `winner_name` -> `winner_player` already used,
  no new pattern introduced.
- `outcome_summary()` (`src/services/battle_context.py`) renders an
  `"IMPORTANT — ... FORFEITED"` line as the FIRST line of `battle_result`
  whenever present — ahead of even the winner line, since it reframes how
  every other line in the summary should be read.
- `explanation_system.txt` gained two absolute rules: (a) every timeline
  action keeps its actual side's ownership through to any later synthesis/
  conclusion paragraph — citing a side's "strategy" or "why they won" must
  only draw on that side's own actions; (b) when the new IMPORTANT/FORFEITED
  line is present, state the forfeit plainly and do not invent a "how the
  winner earned it" narrative, a full-wipeout score, or an outcome for a
  Pokemon that was never brought in.

### Alternatives considered
- **Only fix the misattribution rule, treat the forfeit narrative as a
  downstream symptom that a stricter "don't overclaim" prompt rule would
  also cover.** Rejected: the forfeit is a real, checkable fact the log
  already states outright (`-message`) — leaving it undetected means every
  future forfeited game keeps handing the LLM an artificial gap to fill,
  regardless of how the prose rules are worded. This project's own working
  principle (ADR-010) is to close data gaps in deterministic code first;
  prompting around a fixable gap would have been the wrong layer.
- **Treat any `-message` line as generically informational text appended to
  the timeline**, rather than a dedicated `forfeited_player` field. Rejected:
  `-message` covers many unrelated Showdown notices (turn timer events,
  Endless Battle Clause, etc.); a forfeit specifically changes how the ENTIRE
  summary must be interpreted (it isn't just another timeline line, it
  reframes the winner/score lines above it), which justified a first-class
  field and a placement ahead of those lines, not a mid-timeline mention.

### Consequences
- Live-verified against the exact reported replay: `battle_result` now opens
  with `"IMPORTANT — 42 s (p1) FORFEITED this game..."` before the winner
  line, and the parsed `BattleOutcome.forfeited_player == "p1"`.
- The cross-side attribution rule is general-purpose, not forfeit-specific —
  it also guards a normal, fully-played game's concluding paragraph against
  the same class of mistake.
- Residual, explicitly accepted limitation: forfeit detection matches the
  exact `"<name> forfeited."` text Pokémon Showdown emits for a manual
  forfeit; a disconnect-timeout or other `-message` wording this project
  hasn't seen an example of yet would not be caught by the same check and
  would need its own pattern added when found.

### Files touched
`src/domain/models.py` (`BattleOutcome.forfeited_player`/`forfeited_name`),
`src/adapters/parsers/showdown_parser.py`, `src/services/battle_context.py`,
`src/adapters/llm/prompts/explanation_system.txt`,
`tests/test_forfeit_detection.py` (new).

---

## ADR-013 — Back-fill nature/EVs from Chaos instead of a bare 0-EV baseline

**Status:** Accepted · `fix/chaos-ev-backfill`

### Context
User report with a concrete number: `"0 SpA Choice Specs Gholdengo Shadow
Ball vs. 0 HP / 0 SpD Annihilape: 188-224 (101.6 - 121%) -- guaranteed
OHKO"`. Correctly flagged as unrealistic given the very Chaos data this
project already loads for this exact metagame — Gholdengo's real top spread
there is `Timid:2/0/0/32/0/32` (Timid, 256 SpA/256 Spe), not 0 SpA.

Root cause: `MatchupEvaluator.enrich_set()` already back-fills `ability` and
`item` from `meta.pokemon_stats[species].top_abilities`/`top_items` when a
replay doesn't reveal them — but never touched `nature`/`evs` at all, even
though `PokemonMetaSummary.top_spreads` already carried exactly this
information. That field, however, is a **human-readable display string**
(e.g. `"Jolly (16 HP / 256 Atk / 0 Def / 0 SpA / 0 SpD / 256 Spe)"`, built by
`ChaosAdapter._convert_ev_divider` for the LLM prompt) — nothing in the
codebase ever parsed it back into a machine-usable nature + EV spread for a
`CalcRequest`. So every calc request whose Pokemon didn't have a
replay-revealed spread silently fell back to the Node engine's own default
(0 EVs/neutral nature) — CLAUDE.md's own documented behavior ("Projected
damage assumes default EVs / base forme") was accurate as a description of
the code, but a needlessly pessimistic default given the exact data needed
to do much better was sitting one field over, unused.

### Decision
- `PokemonMetaSummary` gains `top_spread_nature: str | None` and
  `top_spread_evs: StatSpread | None` — the SAME single most-used spread
  `top_spreads[0]` already represents, but structured. `ChaosAdapter`
  refactors its existing `_convert_ev_divider` parsing into a shared
  `_parse_spread` helper so the display string and the new structured field
  are derived from the exact same parse, not two independent
  interpretations of the same raw Chaos string that could drift apart.
- `MatchupEvaluator.enrich_set()` (the single shared point both
  `MatchupEvaluator.evaluate()` and `TurnReplaySimulator.simulate()` already
  call for every calc request — see ADR's own "no orchestration-backend
  divergence" pattern) now also back-fills `nature`/`evs` from
  `top_spread_nature`/`top_spread_evs` when the `PokemonSet` doesn't already
  have them — a replay-revealed spread (currently never populated by the
  parser, but the check is there for when it is) always wins over the Chaos
  guess; only an actually-missing value gets filled.
- `explanation_system.txt`'s existing guidance on `DamageResult.description`
  updated to describe the new provenance: when a replay doesn't reveal a
  spread, the calc now uses the ideal tier's single most-common competitive
  spread from Chaos, not an arbitrary 0-EV baseline — still an assumption
  (not a confirmed set), and the rule to quote `description`'s exact numbers
  rather than presenting them as confirmed is unchanged, just re-grounded in
  the more realistic default.

### Alternatives considered
- **Parse `top_spreads`' display strings back into numbers at the point of
  use.** Rejected: re-deriving structured data from a string built
  specifically for LLM prose is fragile (any future change to the display
  format silently breaks the calc path) and duplicates parsing logic that
  already exists once, correctly, in `_convert_ev_divider`. Splitting the
  existing parse into a shared helper and exposing both outputs from the
  same call is strictly more robust for the same amount of code.
- **Use an average/blended spread across the top-N spreads instead of just
  the single most-used one.** Rejected: an averaged spread is not a spread
  any real player actually runs — it can land on EV totals or nature
  combinations nobody would build, undermining exactly the "don't invent
  data" principle this project holds everywhere else. The single most-used
  real spread is the best-supported single guess the data provides.

### Consequences
- Live-verified against the exact reported matchup, using the real Node
  engine and this project's actual `data/chaos/gen9championsvgc2026regmb-
  1760.json`: Gholdengo's Shadow Ball now computes as `"256 SpA Choice Specs
  Gholdengo Shadow Ball vs. 0 HP / 176 SpD Annihilape: 188-224 (101.6 -
  121%)"` — note the percentage happens to land close to the old 0-EV number
  for THIS specific matchup only because Annihilape's own top Chaos spread
  also invests heavily in SpD (176), not because the fix had no effect;
  confirmed the SpA change alone (0 EVs -> 256 EVs, same defender) moves
  Gholdengo's Shadow Ball from 188-224 to 252-296 in isolation.
- Every damage/speed calc in this project now uses a materially more
  realistic default whenever a replay doesn't reveal the real spread — this
  applies retroactively to every existing calc request, not just Gholdengo/
  Annihilape.
- Residual, explicitly accepted limitation: Chaos's own "Spreads" stat is a
  rounded/bucketed aggregate over many real players' sets (values are
  multiples of 8), so a converted spread can slightly exceed the real
  in-game 510 EV cap (confirmed live: this project's actual Gholdengo and
  Annihilape top spreads both total 528) — an artifact of Smogon's own data
  format, not introduced by this fix, and not correctable without guessing
  at which stat to shave down (which ADR-002/ADR-005's "never fabricate"
  principle forbids).
- **CLAUDE.md gained a new, permanent, unconditional rule** (§6): never
  edit/modify any file inside `data/chaos/` for any reason — they are raw,
  externally-sourced data this project only reads. Prompted directly by this
  task, since the fix belongs entirely in code (this ADR), never in the data.

### Files touched
`src/domain/models.py` (`PokemonMetaSummary.top_spread_nature`/
`top_spread_evs`), `src/adapters/chaos/chaos_adapter.py` (`_parse_spread`,
`_structured_top_spread`), `src/services/matchup_evaluator.py`
(`enrich_set`), `src/adapters/llm/prompts/explanation_system.txt`,
`CLAUDE.md` (§6 — the `data/chaos/` edit prohibition),
`tests/test_chaos_ev_backfill.py` (new).

---

## ADR-014 — A fully independent parser/model pair for the Showdown-like battle panel

**Status:** Accepted · `feat/showdown-battle-panel`

### Context
The user asked for a Showdown-like visual battle panel (team sprites, HP
bars, a turn-by-turn stepper) next to the existing Q&A. A first draft of the
plan proposed extending `ShowdownReplayParser`/`GameState`/`BattleOutcome`/
`AnalysisResult` — the exact parser and domain models the tested,
already-working LLM pipeline depends on, hardened across ADR-006 through
ADR-013 this session — to add a turn-by-turn HP ledger (which doesn't exist
anywhere in this codebase: `BattleEvent.results` only carries transient
per-move strings, and `-heal`/residual `-damage` outside a move context
aren't parsed at all today). **The user reviewed and explicitly rejected
that plan**, requiring instead that the UI's battle ledger be built by a
totally independent code path sharing no class, helper, or mutable state
with the LLM parser — so this UI feature carries zero regression risk to the
LLM pipeline, and vice versa, no matter how either evolves later.

### Decision
- New, from-scratch domain models in `src/domain/replay_view_models.py`
  (`ReplayPokemonState`, `ReplayTurnSnapshot`, `BattleReplay`) — not an
  addition to `src/domain/models.py`, so the independence is visible at the
  file level, not just in code review.
- New, from-scratch parser, `parse_replay_for_viewer()` in
  `src/adapters/parsers/replay_viewer_parser.py` — re-walks the same raw
  `|`-delimited log text with its own `_split_ref`/HP-field-parsing helpers
  (intentionally duplicated from `showdown_parser.py`, never imported),
  builds its own HP/forme/status/active-roster/field-condition ledger, and
  snapshots it at every turn boundary.
- `src/ui/app.py` calls `parse_replay_for_viewer()` on the same pasted text
  the LLM pipeline receives, as a second, unrelated parse — never routed
  through `pipeline.analyze()` or `AnalysisResult`. The two failure domains
  are kept genuinely separate: a malformed replay for the viewer renders
  "nothing to visualize" without touching the LLM call, and an LLM/provider
  failure (verified live: this sandbox can't reach OpenAI/Gemini, matching
  ADR-011) still leaves the battle panel fully rendered in the left column.
- Verified live (not guessed) against Showdown's actual sprite CDN before
  writing any UI code: the `dex` sprite folder's ID convention is "lowercase
  first segment, single hyphen, remaining segments concatenated with no
  separator" (`Charizard-Mega-Y` → `charizard-megay`, confirmed 200 OK).
  Several of this project's own Champions-format custom Megas —
  `Staraptor-Mega`, `Raichu-Mega-Y`, `Tatsugiri-Curly[-Mega]` — 404 at every
  naming variant tried, the same ~49-species gap ADR-009 already documented
  for `@smogon/calc`'s dex. Every sprite/avatar image renders with a
  client-side `onerror` cascade (see `_cascade_img_html`, the Follow-up
  below) so a missing image never shows as broken.
- Two bugs found and fixed during implementation, both by the project's own
  test-first discipline catching them before they shipped:
  - **Mirror-species collision.** Every per-Pokemon tracker
    (`hp_percent`/`formes`/`statuses`) is keyed by `(player, species)`, not
    a bare species string — otherwise both sides bringing the same species
    (an ordinary VGC occurrence, and literally what this session's own test
    replay has) would overwrite each other's HP in one dict entry. The exact
    bug class ADR-008 fixed for the LLM pipeline's `GameState.side_of()`;
    guarded here independently, from scratch, since this module shares no
    code with that fix.
  - **Un-turn-scoped forme/status/weather lookups.** The first
    implementation looked up `formes`/`statuses`/`weather` from the
    fully-parsed, final-state dicts when building EVERY snapshot (only
    `hp_percent` was correctly copied per turn boundary) — a Mega Evolution
    or weather change on turn 5 was retroactively showing on the turn-1
    snapshot too. Caught by the first test run
    (`tests/test_replay_viewer_parser.py::test_leads_snapshot`), fixed by
    snapshotting all four trackers together at every turn boundary.
- A third bug, found via `streamlit.testing.v1.AppTest` (not just pytest):
  tying the entire result-rendering area (including the stepper itself) to
  `if st.button("Analyze"...)` meant Streamlit's own rerun-on-any-widget-
  interaction model made the whole panel vanish the instant the stepper's
  own prev/next buttons or slider were used (`st.button(...)` only
  evaluates `True` on the exact run it was clicked). Fixed by computing
  once on click, storing into `st.session_state`, and rendering
  unconditionally from there on every rerun — a standard Streamlit pattern,
  but one the plan's design hadn't accounted for since it predates having a
  stepper to click.

### Follow-up (same PR, before merge): a genuinely Showdown-authentic field stage, no emoji

Shipped in the same branch/PR after the user reviewed a first working version
(stacked HP cards, generic emoji for weather/winner/forfeit) and asked for
two more things: match the real client's actual visual layout (a field
scene — background, front/back sprites, avatars — not a card list), and
replace every emoji standing in for a battle *situation* (weather, Tailwind,
winner, ...) with the real asset the Showdown client itself uses for that
situation, sourced from the client repository the user linked
(`github.com/smogon/pokemon-showdown-client`).

- **Field stage, not cards.** `_battle_stage_html` composes one absolutely-
  positioned scene: a real Showdown background (`fx/bg.png`, confirmed live
  as the client's own default field image, not guessed), the opponent's
  Pokemon as FRONT sprites near the top, the player's own side as BACK
  sprites near the bottom (larger, "closer to camera"), each with a
  Showdown-style HP info box (name, `L50`, colored bar, HP%, status/stat-
  boost badges) above it, both sides' avatars + team-icon trays in the
  corners, and a turn badge. `parse_replay_for_viewer` gained two more
  independent trackers for this: `boosts` (net stat stage per Pokemon,
  parsed from `-boost`/`-unboost`, reset on every switch-in — stat stages
  don't persist across a switch in the real game either) and `team`/
  `avatars` (from `|poke|`/`|player|` lines, previously unused by this
  module).
- **Sprite ID convention turned out to be per-species idiosyncratic, not one
  rule.** Live-testing beyond the original `charizard-megay`-style rule
  found it fails for species whose real name itself contains a hyphen —
  `Porygon-Z` needs `porygonz` (hyphen dropped), `Kommo-o` needs `kommoo`,
  while `Charizard-Mega-Y` needs `charizard-megay` (hyphen kept) — and there
  is no way to tell which rule applies from the string alone without
  Showdown's own species table. `_sprite_id_candidates` now returns both
  candidate forms; `_cascade_img_html` tries every one across every sprite
  tier (animated → static, front/back as appropriate) before ever reaching
  the pokéball placeholder.
- **Emoji → real asset, backed by the actual client CSS, not guessed.**
  Fetched `battle.css` from the linked repository directly and grepped its
  `.weather`/`.statbar` rules for real filenames before writing any
  replacement code:
  - Weather AND Trick Room (Showdown internally models Trick Room as a
    "weather" for this exact purpose) get their real `fx/weather-*.{jpg,png}`
    icon — every filename used was curl-verified live (`sunnyday`,
    `raindance`, `sandstorm`, `hail` (also covers `snow`/`snowscape`),
    `strongwind`, the four terrains, `gravity`, `magicroom`, `trickroom`,
    `wonderroom`).
  - **Tailwind deliberately stays icon-less.** The client's own CSS has no
    background-image rule for it either — Tailwind is real-game plain text
    there too, so a plain text badge (no icon) is the *faithful* choice, not
    a shortcut. Recorded here so a future contributor doesn't "fix" this by
    inventing an icon that doesn't exist in the game.
  - The winner banner replaced a trophy emoji (no such asset exists in the
    real client) with the winning trainer's own avatar image — something
    the client *does* show — via the same `_avatar_urls`/`_cascade_img_html`
    already built for the side headers.
  - The forfeit banner dropped its icon entirely: the real client renders a
    forfeit as a plain log line, no graphic, so a plain colored-text banner
    matches it more faithfully than any icon would.
  - Status-condition badges (PAR/BRN/PSN/SLP/FRZ) were already text badges,
    not images — cross-checked against `battle.css`'s `.statbar span.par`
    etc. rules and confirmed the *real* client does the same thing (colored
    text, not an icon), so no change was needed there beyond what ADR-014's
    first draft already had.
  - Scope: only emoji standing in for a *battle situation* were touched
    (weather/conditions, winner, forfeit). App-chrome emoji unrelated to any
    in-game situation (the page title/logo, the sidebar's API-key hint, the
    technical debug panels' generic `st.warning`/`st.info` icons) were left
    alone — the Showdown client has no equivalent for "here's where you
    configure your API key," so there is nothing to substitute in. (Swept in
    a later pass — see ADR-015 — once the user asked for those too.)
- **Visual verification without a browser tool.** Neither pytest nor
  `AppTest` can confirm a design *looks* right — they only confirm it
  doesn't crash. The actual generated HTML (same functions, real replay
  data) was wrapped in a small standalone preview page and published as a
  private Artifact so the user could visually confirm the redesign before
  it shipped, rather than only after `streamlit run`-ing it themselves.

### Alternatives considered
- **Extend the LLM pipeline's parser/models (the rejected first draft).**
  Smaller diff, no duplicated low-level parsing. Rejected by the user
  specifically: any risk, however small, to the already-hardened LLM
  pipeline was judged not worth it for a UI-only feature, and the ADR-010
  synthesis principle ("reproduce a bug against the real engine before
  fixing," "push judgment into deterministic code") applies just as much to
  *not introducing* new coupling as to fixing existing bugs.
- **Have `replay_viewer_parser.py` reuse `showdown_parser.py`'s private
  `_split_ref`/`_split_details` helpers instead of duplicating them.**
  Rejected: importing from the LLM parser's internals, even read-only
  static methods, is still a dependency that makes a future refactor of
  that file a two-module concern instead of one — the isolation the user
  asked for is about coupling, not just about which file owns the domain
  model.

### Consequences
- Zero lines changed in `src/adapters/parsers/showdown_parser.py`,
  `src/domain/models.py`, `src/services/analysis_service.py`, or
  `src/services/langchain_orchestrator.py` across BOTH the original panel
  and the Follow-up redesign — confirmed by running the full suite
  throughout (`104` passing before this feature, `111` after the first
  working version, `113` after the Follow-up's `boosts`/`team`/`avatars`
  additions, every pre-existing test file byte-for-byte unmodified).
- A small, accepted amount of duplicated low-level parsing between the two
  parser files — the deliberate cost of the isolation, not an oversight.
- Residual, explicitly accepted limitation (matching this project's
  convention): `-sethp` (Pain Split, Endeavor) isn't tracked by the viewer
  parser — rare in VGC, affected HP would lag until the next tracked change.
- No Streamlit-level pytest coverage added to the permanent suite (matching
  this project's existing convention that the UI has none) — but this ADR's
  own verification WAS done with `streamlit.testing.v1.AppTest`, live,
  during implementation (see Decision), which is how the session-state bug
  above was actually caught; future UI changes should consider the same
  tool for anything involving `st.session_state`/reruns, even without
  committing the test.
- A numeric Showdown avatar ID (as opposed to a named one like `"red"`) has
  no resolvable filename without the client's internal numbered-avatar
  table, which isn't published anywhere this project's tooling can reach —
  `_avatar_urls` falls back straight to a default avatar for those,
  explicitly accepted rather than guessed at.

### Files touched
`src/domain/replay_view_models.py` (new),
`src/adapters/parsers/replay_viewer_parser.py` (new), `src/ui/app.py`,
`tests/test_replay_viewer_parser.py` (new).

---

## ADR-015 — Server-verified sprites, no emoji anywhere on the page, and a lab-themed page background

**Status:** Accepted · `feat/showdown-battle-panel`

### Context
Three follow-up requests on the battle panel and page chrome ADR-014
shipped, none touching the LLM pipeline:

1. **Reported:** Kommo-o and a custom Mega Delphox intermittently rendered
   as a broken image even though the correct sprite URL was already present
   later in `_cascade_img_html`'s client-side `onerror` fallback list —
   relying purely on the browser retrying a sequence of failed image loads
   proved unreliable in at least one deployment. Live `curl` confirmed both
   URLs actually resolve (`ani/kommoo.gif` → 200, matching one of the two
   candidates `_sprite_id_candidates` already generates); the failure mode
   is the client-side retry sequence itself, not a missing candidate.
2. The user asked for every emoji on the page — not just the battle-UI ones
   ADR-014's Follow-up already swept — to be replaced with a pokéball or a
   minimalist Pikachu glyph, chosen by context.
3. The user asked for the battle panel's plain default background to become
   a laboratory interior (a Mewtwo-containment-chamber feel), then, after
   approving that, asked separately for the **whole page's** backdrop
   (currently flat black) to also read as a Pokemon research/training lab,
   documented so it's easy to swap for a real image later, and scrolling
   with a parallax feel as the Q&A/analysis content scrolls past it.

### Decision

**1. Sprite/avatar resolution moved server-side, with safe failure
handling.** `_url_is_reachable()` issues one cached `requests.head()` per
candidate URL; `_resolve_primary()` moves the first server-verified
candidate to the front of the list before `_cascade_img_html` ever builds
the `<img>` tag, so the emitted primary `src` is already correct in the
common case — the client-side `onerror` cascade (ADR-014) is kept, but
demoted to a pure defensive fallback instead of the primary resolution
mechanism. Diagnosing this live in this sandbox surfaced a second, sharper
bug before it could ship: a plain `except requests.RequestException: ok =
False` conflated "the URL doesn't exist" with "the check itself failed"
(here: `SSLError: CERTIFICATE_VERIFY_FAILED — unable to get local issuer
certificate`, the same class of local CA-trust issue already seen this
session with the OpenAI/Gemini clients, not expected in the user's real
deployment) — and was caching that failure as a permanent negative. Fixed
so **only a definitive HTTP response is ever cached**; a network-level
exception returns `False` for that one call without writing to
`_URL_REACHABLE_CACHE`, so a flaky check never permanently and wrongly
demotes a working sprite. Verified two ways: (a) confirmed the exception is
this sandbox's known SSL issue by reproducing it directly; (b) confirmed
the reordering logic itself is correct by re-running the same check with
TLS verification disabled for the diagnostic only (never shipped) — the
real `kommoo.gif` URL was correctly identified as reachable and moved to
front, `kommo-o.gif` correctly identified as not.
- **2. Two self-contained, hand-drawn SVG glyphs replace every remaining
  emoji.** `_POKEBALL_ICON` (branding/neutral notices: the page icon, the
  title bar, the sidebar's API-key tip, the "no metagame data" info box) and
  `_PIKACHU_ICON` (a noteworthy moment: a stat caveat, a misallocated-Protect
  warning, or the inline marker on the alternative that was actually
  played). Both are inline `data:image/svg+xml` URIs — no network dependency,
  same reliability principle as the sprite fix above, a decorative glyph
  can't 404 either. `st.info`/`st.warning` in this Streamlit version take an
  `icon=` param that only accepts a single emoji character or a Material
  Symbols shortcode — neither can render a custom SVG — so those call sites
  dropped `icon=` and inline the glyph into the Markdown body instead via
  `_icon_md()` (`![](data:...)`, plain CommonMark image syntax, since
  `st.info`/`st.warning` bodies in this Streamlit version render Markdown
  only, not raw HTML). `_icon_html()` covers the remaining spots that
  already use `unsafe_allow_html=True` (the title bar, the inline "used"
  marker in the turn-by-turn caption list).
- **3. Two separate lab-themed CSS backgrounds, not one.** The battle
  panel's own stage background (`_LAB_BACKGROUND_CSS`, approved first) stays
  a self-contained gradient — Showdown's own `fx/` background set is
  entirely outdoor/field-themed with nothing resembling an indoor lab, so
  there was no real asset to reuse, and a gradient can never 404. A second,
  distinct constant, `_PAGE_BACKGROUND_CSS`, does the same for the whole
  app: a cooler, greener teal (reads as a different room of the same
  facility rather than a duplicate of the battle stage), a faint blueprint
  grid, a soft ceiling-light glow, and a dark scrim baked into the same
  layered value so text in the Q&A/expanders/sidebar stays legible over it.
  Applied via a new `_inject_global_styles()`, injected right after
  `st.set_page_config`, targeting Streamlit's own stable `data-testid`
  hooks (`[data-testid="stAppViewContainer"]`) rather than `body` — Streamlit
  scrolls an inner container, not the page body itself, so `body`-level
  background rules would not have picked up the parallax effect.
  `background-attachment: fixed` + `background-size: cover` is the entire
  parallax mechanism: the wallpaper stays anchored to the viewport while
  the page's content scrolls over it.
- **Documented for hand-editing, not just left in a comment.** Both the
  inline comment above `_PAGE_BACKGROUND_CSS` and a new "Customizing the
  page background" section in `README.md` give the exact snippet to drop in
  a real image (`linear-gradient(scrim), url('...')`, keeping the scrim
  layer for legibility) and name `_LAB_BACKGROUND_CSS` as the separate knob
  for the battle-stage background specifically — the user asked to have
  this noted down for future reference, not just implemented.
- **Visual verification without a browser tool, again (per ADR-014's
  precedent).** The real HTML from `_battle_stage_html`, `_icon_html`, and
  the real `_PAGE_BACKGROUND_CSS` value were assembled into a small
  standalone Artifact preview — including a live, scrollable demo box using
  the actual background value with `background-attachment: fixed`, so the
  parallax effect itself could be checked, not just the static gradient —
  published for the user to confirm before shipping, the same pattern
  ADR-014 established.

### Alternatives considered
- **Keep resolving sprites client-side only, just reorder the fallback
  list.** Doesn't fix the reported bug: the failure was in the browser's
  own retry sequence, not candidate ordering, so no server-side change
  would be needed if that were the sole cause — but ordering alone can't
  rule out the reported bug recurring, since the root mechanism (why the
  cascade sometimes doesn't complete) was never fully pinned down; verifying
  server-side removes the dependency on that mechanism entirely regardless
  of its exact cause.
- **Cache every `_url_is_reachable()` outcome, including exceptions.**
  Simpler, one cache write path. Rejected once the SSL diagnosis above
  showed it actively makes sprite resolution *worse* than no server-side
  check at all in any environment with a local network/TLS hiccup — a
  transient failure would have permanently and silently demoted a working
  sprite for the lifetime of the process.
- **Map every emoji onto Streamlit's built-in Material Symbols (`icon=
  ":material/...:"`).** Available with zero new SVG work. Rejected: the
  user specifically asked for pokéball/Pikachu symbols, not a generic icon
  set — Material Symbols aren't Pokemon-themed and wouldn't satisfy the
  actual ask.
- **Source a real lab photo/illustration for the page background instead of
  CSS.** Rejected for the same reliability reason as the battle-stage
  background: no such asset exists in Showdown's own CDN (already
  confirmed absent while building ADR-014's Follow-up), and any third-party
  image URL reintroduces exactly the kind of external-fetch fragility Task
  1 in this same ADR was written to remove. Documented instead as a clearly
  marked, easy hand-edit for the user's own image if they want one later.

### Consequences
- `requirements.txt` gained `requests>=2.31` (Streamlit's own dependency
  tree already vendors it transitively, but pinning it directly here
  documents that `src/ui/app.py` now depends on it on its own terms, not by
  accident of Streamlit's install).
- Full suite still green (`113` passing, unchanged — no new pytest coverage
  was added for this ADR; consistent with this project's existing
  convention that the UI has no permanent pytest coverage, and this ADR's
  own verification instead used `streamlit.testing.v1.AppTest` live plus
  the published Artifact preview, per ADR-014's established pattern).
- `_url_is_reachable`'s HEAD requests add up to one small network round-trip
  per distinct sprite/avatar URL per process lifetime (cached after that) —
  accepted latency cost for the reliability gained; a slow or unreachable
  network degrades gracefully to the pre-existing client-side cascade
  behavior rather than blocking or erroring.
- Zero lines changed in `src/adapters/parsers/showdown_parser.py`,
  `src/domain/models.py`, `src/services/analysis_service.py`, or
  `src/services/langchain_orchestrator.py` — this ADR is UI-chrome-only,
  same boundary ADR-014 established.

### Files touched
`src/ui/app.py`, `requirements.txt`, `README.md`.

### Follow-up (next session): the reachability cache never actually survived a rerun

**Reported:** turn-stepping (the ◀/slider/▶ stepper) became noticeably
slower after this ADR shipped, where it used to be fast.

Root cause: `_URL_REACHABLE_CACHE: dict[str, bool] = {}` was a plain
module-level dict, and Streamlit re-executes the *entire script* top to
bottom on every rerun — every stepper click, slider drag, or button press
is a full rerun. That top-level assignment re-ran every single time too,
silently resetting the "cache" back to empty before it was ever read. The
result: every turn-step was re-doing live network HEAD requests against
Showdown's CDN for every sprite/avatar on screen, with the caching layer
providing zero actual benefit — worse than doing nothing, since it added
network latency the pure client-side `onerror` cascade never had.

Fixed by moving the check into a new `_http_head_ok()`, decorated with
`st.cache_data` — Streamlit's own primitive for state that must survive a
rerun — and keeping `_url_is_reachable()` as a thin wrapper that catches
`requests.RequestException` around it. This also preserves the "never
cache a network failure as a permanent negative" guarantee from this ADR's
main Decision for free: `st.cache_data` only memoizes a function's
*return value*, never an exception, so a timeout/DNS/TLS failure is simply
retried on the next call rather than being written into the cache as a
false negative. A bonus over the original hand-rolled dict: `st.cache_data`
is shared across sessions on the same server process too, so in a real
multi-user deployment this cost is now paid once per URL ever, not once
per URL per user.

Verified with a new AppTest-driven check (`requests.head` mocked and
call-counted, two full `at.run()` reruns simulating two stepper clicks):
before the fix, re-visiting an already-rendered turn made the same number
of HEAD calls as the first visit; after the fix, it makes zero.

---

## ADR-016 — Full rename: Oracle / OracleVGC → ProfessorVGC

**Status:** Accepted · `feat/professorvgc-rename`

### Context
The user asked to remove every reference to "Oracle"/"OracleVGC" from the
product, because the open-source product being built now
is definitively Professor VGC. This is a breaking change for anyone with an
existing `.env` (the settings' env-var prefix is part of the change), so
before touching code the user was asked, via `AskUserQuestion`, what the new
env-var prefix should be — confirmed: `PROFESSORVGC_`.

### Decision
- **Env-var prefix**: `Settings.model_config.env_prefix` in `src/config.py`
  changed from `"ORACLE_"` to `"PROFESSORVGC_"`. Every field name on
  `Settings` is unaffected (pydantic-settings derives the env var from
  `env_prefix + field_name.upper()`, and no field is itself named after the
  product), so this one line is the entire functional surface of the
  rename on the Python config side.
- **Exception hierarchy**: `OracleVGCError` (the domain base exception every
  other domain exception derives from, in `src/domain/exceptions.py`)
  renamed to `ProfessorVGCError`, no backward-compatible alias — the user
  asked for this "definitivamente" (definitively), and this project's own
  convention (CLAUDE.md §10, "No placeholder code") is complete,
  non-provisional changes, not deprecated shims. Both of its two live call
  sites (`src/ui/app.py`'s import + `except` clause; a docstring/comment
  in `src/services/langchain_orchestrator.py` and
  `tests/test_langchain_orchestrator.py` referencing it by name) updated
  along with it.
- **Every `ORACLE_*` string literal** — error messages naming the env var a
  missing key should be set in (`gemini_provider.py`, `openai_provider.py`,
  `langchain_provider.py`), the UI's own tip text, `.env.example`, and the
  user's own local `.env` (preserving the real API key value untouched;
  `.env` is `.gitignore`d, confirmed before editing it, so this edit never
  touches version control) — renamed to `PROFESSORVGC_*`.
- **Docs**: `README.md`'s title, `DATA.md`'s intro line, and `CLAUDE.md`'s
  title/config table/exception-name mention updated. `CLAUDE.md` is this
  project's own live instruction file (loaded every session) — kept
  internally consistent with the renamed code rather than left describing a
  prefix that no longer exists.
- **Package metadata**: `pyproject.toml`'s `name = "oracle-vgc"` →
  `"professorvgc"`; `node_calc/package.json` and its `package-lock.json`
  `"oracle-vgc-calc"` → `"professorvgc-calc"`. Neither string is imported or
  referenced anywhere at runtime — pure distribution metadata — so this is
  a zero-risk rename.
- **UI title** (`src/ui/app.py`) already read plain "ProfessorVGC" with no
  "OracleVGC" suffix and no emoji — done in the prior session pass (see
  ADR-015) — so no further change was needed there for this ADR.
- **Historical documents deliberately left alone or only lightly touched:**
  - **`ADR.md`'s own pre-existing entries (ADR-001 through ADR-015)** are
    untouched. They are a chronological record of decisions as they were
    made, against the code as it was at the time — rewriting `OracleVGCError`
    to `ProfessorVGCError` inside them would misrepresent what the code
    actually was when those bugs were fixed. Same principle already applied
    in ADR-014's Follow-up note pointing forward to ADR-015 instead of
    editing itself.
  - **`APPLY_FIX_PR.md`, `PUBLISH_TO_GITHUB.md`, `open_pr.sh`,
    `publish_github.sh`** are vestigial one-time delivery documents/scripts
    from an early point in this project's history (predating the
    now-working `gh`-CLI branch/PR/merge workflow this session and every
    recent one uses — see the persistent memory note on `gh` auth being
    resolved). Only their product-name headers/comments and the `ORACLE_*`
    env-var mentions inside them were updated; their actual repository
    identifiers (`https://github.com/Huarada/oracle-vgc.git`,
    `oracle-vgc.bundle`, the suggested repo name `oracle-vgc`) were left
    exactly as-is.
  - **The GitHub repository itself, and this local working-copy folder,
    keep the name `oracle-vgc`.** Renaming a live GitHub repository changes
    every existing clone/bookmark/CI reference pointing at it — a much
    larger, harder-to-reverse action than anything else in this ADR, and
    the user's own ask was about the *product* ("o produto ... é
    definitivamente Professor VGC"), not the repository's URL slug. Left
    untouched; flagged to the user rather than decided silently.
  - `data/chaos/` was not touched, per the standing, absolute rule in
    CLAUDE.md §6 (this rule predates and is unrelated to this rename, but
    is repeated here since a careless project-wide find/replace could
    otherwise have swept through it).

### Alternatives considered
- **Keep `OracleVGCError` as a deprecated alias of `ProfessorVGCError`.**
  Zero risk to any external code importing the old name. Rejected: nothing
  in this codebase or its published history is a stable public API another
  project depends on (it's an application, not a library), and the user's
  own wording ("definitivamente") reads as wanting a clean cut, matching
  CLAUDE.md's no-placeholder-code convention.
- **Also rename the GitHub repository / local folder.** Would make the
  rename total. Rejected for this pass: strictly more disruptive than
  anything the user asked for (breaks existing links), and reversible
  later in a dedicated step if the user wants it, whereas doing it
  silently inside an otherwise code-focused ADR would not be.
- **Rewrite `OracleVGCError` mentions inside past ADR-001..015 entries for
  full-repo consistency.** Rejected: an ADR log's value is as an accurate
  record of what was true when each decision was made; editing history to
  match the present would remove that value for no functional benefit
  (nothing reads ADR.md as executable truth).

### Consequences
- **Breaking change for any existing `.env`** predating this ADR: every
  `ORACLE_*` variable must be renamed to `PROFESSORVGC_*` or `Settings()`
  silently falls back to that field's default instead of the configured
  value (pydantic-settings has no cross-prefix fallback). The user's own
  local `.env` was updated as part of this same change specifically to
  avoid that trap; `.env.example` documents the new names for anyone else
  setting up a fresh copy.
- Full suite still green (`113` passing, unchanged) — verified with
  `pytest -q` and, since `Settings`/exception changes are exercised at
  import time by nearly every module, a `streamlit.testing.v1.AppTest`
  smoke run confirming the UI still starts cleanly end to end.
- `src/domain/exceptions.py`'s docstring, `src/__init__.py`'s module
  docstring, and every `ConfigurationError` message naming a required key
  now consistently say "ProfessorVGC"/`PROFESSORVGC_*` — no code path left
  telling a user to set an env var that no longer does anything.

### Files touched
`src/config.py`, `src/domain/exceptions.py`, `src/ui/app.py`,
`src/__init__.py`, `src/adapters/llm/gemini_provider.py`,
`src/adapters/llm/openai_provider.py`,
`src/adapters/llm/langchain_provider.py`,
`src/services/langchain_orchestrator.py` (comment),
`tests/test_langchain_orchestrator.py` (comment), `pyproject.toml`,
`.env.example`, `.env` (untracked, not part of the commit),
`node_calc/package.json`, `node_calc/package-lock.json`, `README.md`,
`DATA.md`, `CLAUDE.md`, `APPLY_FIX_PR.md`, `PUBLISH_TO_GITHUB.md`,
`open_pr.sh`, `publish_github.sh`.

---

## ADR-017 — A dedicated, self-wiring folder for background images

**Status:** Accepted · `feat/background-assets-folder`

### Context
The user asked whether the repo had a dedicated place to put background
images and, if not, to create one wherever made most sense in the folder
hierarchy. This followed directly from ADR-015's documented customization
path (hand-edit `_PAGE_BACKGROUND_CSS`'s Python source to splice in a
`url(...)`) — an in-progress, uncommitted edit was already sitting in
`src/ui/app.py` at the time (`url('SEU_LINK_OU_CAMINHO_DA_IMAGEM_AQUI')`,
a literal placeholder never filled in), which had *also* deleted the
pure-CSS gradient fallback entirely — the page background was, at that
moment, silently broken (scrim-only, no gradient, an unresolvable `url()`).

### Decision
- New folder: `src/ui/assets/backgrounds/`, colocated with the
  presentation layer (`src/ui`) rather than under the repo-root `data/`
  (external Chaos dumps) or `sample_data/` (bundled test/demo fixtures) —
  neither of those categories fits a UI-only styling asset, and CLAUDE.md
  §3 already scopes `src/ui` as "Presentation... pure view," making this
  the layer a background image actually belongs to.
- **No code edit required to use it.** `_find_background_image()` looks
  for `page.<ext>` (whole-app backdrop) and/or `battle-stage.<ext>`
  (battle-panel backdrop), `<ext>` any of `.jpg/.jpeg/.png/.webp`; if
  found, `_image_data_uri()` base64-encodes it into a `data:` URI layered
  under the same dark legibility scrim ADR-015 established, replacing the
  built-in gradient for that one backdrop. Both are independent and
  optional — the folder starts empty, which is a complete, working default
  (the gradients from ADR-015 are the fallback), not a placeholder state.
- **The expensive part is cached correctly this time.** `_image_data_uri`
  is `st.cache_data`-decorated, keyed on `(path, mtime)` — a deliberate
  callback to the ADR-015 follow-up shipped one session earlier, which
  found that a *bare module-level dict* is not a working cross-rerun cache
  in Streamlit (the whole script re-executes on every rerun, wiping it).
  Reading and base64-encoding a multi-MB wallpaper on every single stepper
  click would have reintroduced that exact class of bug in a new spot;
  keying on mtime additionally makes a replaced file picked up on the next
  load without a server restart, which a bare content-only cache key
  wouldn't give for free.
- Wrote a README inside the new folder itself (not just in the top-level
  `README.md`) naming the two expected filenames, explaining why it starts
  empty, and giving basic size/format guidance — discoverable by anyone
  who opens the folder looking for "where do I put this," not only by
  someone who already found the top-level docs first.
- The stray in-progress edit found in `src/ui/app.py` (see Context) was
  superseded by this change rather than just reverted: the underlying
  gradient gained back its `_DEFAULT` suffix and remains intact as the
  fallback, and the flow the user was reaching for (get an image in
  somehow) now works without needing to touch Python source at all.

### Alternatives considered
- **A repo-root `assets/`, sibling to `data/`.** Groups all non-code
  resources at the top level. Rejected: `data/` and `sample_data/` are
  both *input data* the deterministic/probabilistic layers read (Chaos
  dumps, sample replays) — a UI styling image is a different category
  entirely, and CLAUDE.md's existing layer boundaries already give
  presentation-only assets an obvious home inside `src/ui`.
- **Streamlit's built-in static-file serving**
  (`enableStaticServing=true` + a `static/` folder next to the script,
  served at a URL). Would avoid the base64-encoding step. Rejected: it
  requires a `.streamlit/config.toml` change and has had rougher edges
  across Streamlit versions/deployment targets; the data-URI approach is
  the same self-contained pattern already used everywhere else in this
  file for icons and the sprite placeholder (ADR-015), works identically
  in every deployment target with zero extra configuration, and the
  st.cache_data fix above removes its main performance downside.
- **Cache by content hash instead of mtime.** Slightly more correct
  (survives a file being copied back with an identical mtime but different
  content, or vice versa). Rejected as unneeded complexity: hashing the
  full file to key its own cache defeats the point of caching the
  expensive read in the first place; mtime is the standard, good-enough
  signal for "did this file change" in a single-operator local-edit
  workflow like this one.

### Consequences
- Full suite still green (`113` passing, unchanged — no pytest coverage
  added, consistent with this project's no-UI-pytest convention; verified
  instead with a dedicated script that drops a real 1×1 PNG into the new
  folder, confirms `_background_css()` switches from the gradient to a
  `data:image/png;base64,...` URI, confirms re-touching the file is still
  correct, then removes it and confirms the fallback returns — plus the
  existing `pytest -q` + `AppTest` smoke run).
- A background image is now embedded directly into the page's HTML via
  `st.markdown`, base64-encoded — this is Streamlit-appropriate but means
  a very large image measurably grows every page load's payload; the
  folder's own README calls this out with a concrete size guideline (a
  few hundred KB, not tens of MB) rather than leaving it undiscovered.
- `src/ui/assets/backgrounds/` currently ships empty (no image checked
  in) — deliberate, per Context/Decision above, not an oversight.

### Files touched
`src/ui/app.py`, `src/ui/assets/backgrounds/README.md` (new),
`README.md`.

---

## ADR-018 — A full-viewport loading overlay, and closing the gap between the stepper and the answer

**Status:** Accepted · `feat/loading-overlay`

### Context
Two related complaints, from a screenshot of a real analysis: (1) the
battle panel's stepper visibly became ready/interactive before the Answer
text finished rendering, reading as confusing — did it finish or not? —
rather than as still-in-progress; (2) the existing "still working"
indicator was `st.spinner()`'s small inline text next to the button, easy
to miss, and the user asked for a big, centered, black-and-white spinning
pokéball instead, unambiguous at a glance.

Root cause of (1), once traced through the actual render order in
`main()`: both the battle panel and the Answer are already gated behind
the *same* click — nothing in the results area renders until the whole
Analyze handler finishes, so there's no code path where the Answer is
computed after the stepper within that handler. The real gap sits one
level lower: `_render_battle_panel()`'s sprite images get server-side
verified with a HEAD request (ADR-015) the first time a given species'
sprite URL is ever seen in this server process — `st.cache_data`-cached
after that (ADR-015's follow-up), but a cache MISS means a real network
round trip. That check used to happen in the unconditional render block
*after* `st.spinner()`'s coverage had already ended (the spinner only
wrapped `pipeline.analyze()`), so a first-ever view of some species showed
nothing explaining the extra beat before the battle panel appeared — and
because the battle panel (left column) is built before the Answer (right
column) in code order, any such delay reads specifically as "the stepper
got here first, the answer is still catching up," matching the report
exactly.

### Decision
- **`_loading_overlay_html()`**: a `position:fixed;inset:0` dark scrim with
  a centered, large (120px) spinning pokéball, pure CSS `@keyframes`
  rotation, z-indexed above everything. Reuses `_PLACEHOLDER_SPRITE` — the
  black-and-white pokéball already used elsewhere in this file for a
  missing sprite — rather than the branded red/white `_POKEBALL_ICON`,
  matching what was explicitly asked for (monochrome, not colored) and
  giving the "still working" state a visual identity distinct from normal
  page chrome.
- Swapped `with st.spinner(...)` for `st.empty()` holding this overlay,
  so it can be cleared with one explicit call (`loading.empty()`) inside a
  `finally` block — guaranteed to clear even if `pipeline.analyze()`
  raises, matching the existing `ProfessorVGCError` handling exactly (only
  the presentation of "busy" changed, not the error-handling control flow).
- **Closed the actual gap**: after `pipeline.analyze()` succeeds, and
  still inside the same overlay-covered `try` block, one throwaway call to
  `_battle_stage_html(replay, replay.snapshots[turn_index])` for exactly
  the turn about to render (the final/most-informative one, same one
  `turn_index` is already reset to) — its return value is discarded; it
  exists purely to populate `_http_head_ok`'s `st.cache_data` cache for
  every sprite that specific turn needs. By the time the overlay clears
  and the real unconditional render block runs, that call is a 100% cache
  hit, so the left (battle panel) and right (Answer) columns' Python work
  both become effectively instant and paint within the same tight
  back-to-back sequence, closing the visible gap between them.
- Verified end to end with a dedicated `AppTest` script driving the actual
  "Analyze" click (a fake, no-network `Pipeline.analyze` — matching this
  project's convention that tests never require real keys), which
  confirms: no exception, the result is stored, AND the overlay's own
  `alt="Loading"` marker is absent from every rendered markdown block
  afterward (proving `loading.empty()` genuinely cleared it rather than
  leaving a stuck full-screen spinner — the one failure mode that would be
  strictly worse than the original small spinner).
- Republished the session's standing visual-verification Artifact pattern
  (ADR-014/015) with the real dumped overlay markup, live-animating, for
  the user to confirm before merge — a CSS keyframe animation is exactly
  the kind of thing `pytest`/`AppTest` cannot judge "looks right."

### Alternatives considered
- **Pre-warm every turn's sprites, not just the one about to render.**
  Would also make stepping to OTHER turns instant on the very first visit.
  Rejected for this pass: multiplies the number of upfront HEAD checks
  (and thus the overlay's total up-time) by the number of turns in the
  replay, working against the exact "app feels slow" complaint this ADR
  is fixing; the existing lazy-per-turn resolution (only the turn actually
  viewed gets checked) stays the right default, this ADR only removes the
  *invisible, unexplained* instance of that cost.
- **Restructure the two columns to build both HTML strings fully before
  issuing any `st.*` render call, to shrink the browser-side stagger
  between them.** Would give a marginal, sub-frame improvement on top of
  the fix already made. Rejected as unnecessary complexity once the
  actual, measurable gap (the sprite HEAD-check network cost) was
  identified and closed — the residual gap between two adjacent, purely
  local `st.markdown` calls is not perceptible.
- **Keep `st.spinner()`, just make its text more prominent.** Minimal
  change. Rejected: doesn't address the actual reported confusion (a big,
  unmissable, centered indicator was explicitly asked for), and doesn't
  touch the real latency-gap root cause at all.

### Consequences
- Full suite still green (`113` passing, unchanged — no new pytest
  coverage added, consistent with this project's no-UI-pytest convention;
  verified instead with the dedicated `AppTest`-driven script described
  above, plus the existing smoke run).
- The overlay now also covers the sprite pre-warm call's duration, so a
  first-ever analysis touching many new species takes very slightly longer
  to show ANY result (everything is front-loaded into one busy window)
  rather than showing the battle panel first and the answer a beat later —
  a deliberate trade: a single, longer, clearly-explained wait reads better
  than two shorter ones with an actual "is it done?" ambiguity in between.
- `st.spinner()`'s own text ("Running deterministic calcs + LLM
  reasoning...") is gone; the overlay is purely visual (spinner only, no
  status text) per what was asked for ("simbolo grande... rodando").

### Files touched
`src/ui/app.py`.

---

## ADR-019 — Highlight the Answer/turn-checks/protect-reads slice matching the stepper's current turn

**Status:** Accepted · `feat/turn-highlight`

### Context
The user asked for the LLM's answer text (and, by extension, the
structured per-turn sections) to be highlighted according to whichever
turn the battle-panel stepper is currently on — e.g. moving the slider to
turn 3 should highlight turn 3's write-up in the Answer, so the visual
battle state and the narrative stay visibly tied together.

### Decision
- `_current_turn_number(replay)`: maps the stepper's `turn_index` (an
  array index into `replay.snapshots`) to the actual in-game turn number
  that snapshot represents (0 for "Leads") — the same numbering the LLM's
  answer and `TurnCheck.turn`/`ProtectRead.turn` are already keyed by.
- **Turn-by-turn checks and Protect reads** (structured, already
  turn-tagged domain data): trivial and fully reliable — each entry's own
  `.turn` field is compared directly against the current turn, and its
  header line is wrapped in Streamlit's native `:orange-background[...]`
  markdown directive when it matches.
- **The Answer** (free-form LLM prose) is the harder case: no guaranteed
  structure. `_TURN_HEADER_RE` matches a turn breakdown ONLY at the start
  of a line — `"**Turn 3**:"`, `"3. **Turn 3**:"`, plain `"Turn 3:"` — via
  `re.MULTILINE`'s `^` anchor, deliberately never a mid-sentence,
  incidental mention like "...capitalized on the play from Turn 3..."
  inside a closing summary paragraph, which would otherwise be wrongly
  treated as a new segment boundary. `_highlight_answer_by_turn` then
  wraps the segment from a matching header to the next header (or end of
  text) in the same `:orange-background[...]` directive. If the answer
  never breaks itself down by turn — a normal, common case for many
  questions that aren't asking for a turn-by-turn walkthrough — no match
  is found and the text renders completely unchanged, verified
  byte-for-byte identical in a test.
- **Deliberately not a raw HTML `<mark>` tag.** A tag placed at the exact
  start of a markdown line risks CommonMark's "HTML block" rule (any tag
  alone at a line's start, until the next blank line, has its *contents*
  passed through as raw text rather than re-parsed as markdown) — which
  would silently stop the enclosed `**bold**`/list markdown from
  rendering as anything but literal asterisks. Streamlit's own colored-text
  directive has no such ambiguity (it's a first-class part of Streamlit's
  markdown dialect, not raw HTML) and needs no `unsafe_allow_html=True`.
- A directive can't cleanly span a blank-line paragraph break, so if a
  single turn's write-up happens to contain more than one paragraph, only
  the first is highlighted — a harmless degradation (a partial highlight),
  not a rendering break, and not worth the complexity of handling multi-
  paragraph segments for what both this project's own prompt style and the
  reported example write one short paragraph/list-item per turn.

### Alternatives considered
- **Parse the answer into real HTML first (via a markdown library), then
  highlight at the HTML level.** Sidesteps the CommonMark HTML-block edge
  case entirely and would allow raw `<mark>` styling. Rejected: adds a new
  dependency and a second markdown implementation that has to faithfully
  match Streamlit's own rendering (tables, links, etc.) merely to avoid an
  edge case Streamlit's own directive syntax already avoids for free.
- **Match "Turn N" anywhere in the text, not just at a line start.**
  Simpler regex. Rejected: verified against a realistic multi-turn answer
  (the exact style from the reported example) that this incorrectly
  triggers on incidental mentions like the opening sentence ("...in Turn
  5, where Garchomp used Rock Slide...") and the closing summary
  ("Garchomp's Rock Slide in Turn 5 was the decisive play...") — either
  wrongly starting a new segment mid-sentence or wrongly highlighting the
  summary paragraph for whatever turn number it happens to mention.
- **Highlight the whole answer text differently per turn (e.g. dim
  everything except the current turn) instead of a positive highlight on
  just the matching slice.** More visually dramatic. Rejected: a bigger
  visual change than asked for, and dimming risks readability for the
  (common) case where the answer only has a light or no turn breakdown at
  all — a bare highlight degrades to "nothing highlighted," a dimming
  scheme would degrade to "everything dimmed," which reads as broken.

### Consequences
- Full suite still green (`113` passing, unchanged — no new pytest
  coverage added, consistent with this project's no-UI-pytest convention).
  Verified instead with two dedicated scripts: one exercising
  `_highlight_answer_by_turn` directly against a realistic multi-turn
  answer (confirms the exact incidental-mid-sentence-mention edge case is
  handled, confirms nested `**bold**` markdown survives inside the
  directive, confirms a non-matching turn leaves the text byte-identical);
  one full end-to-end `AppTest` driving the real Analyze click plus a
  simulated stepper move (fake pipeline, no network/keys), confirming the
  highlighted turn flips correctly in the actual rendered output when the
  slider moves.
- A Turn-checks/Protect-read entry for a turn the Answer never explicitly
  narrates still highlights correctly (they're independent mechanisms —
  structured data compared directly, prose matched by header) even when
  the Answer-side regex finds nothing to highlight for that same turn.

### Files touched
`src/ui/app.py`.

---

## ADR-020 — Explicit per-side rosters, confirmed ability events, and a tighter hypothetical-claim rule

**Status:** Accepted · `fix/analysis-quality-roster-abilities`

### Context
User report with a real generated answer, three distinct issues:
1. **Cross-side confusion**: the synthesis paragraph named Kommo-o and
   Sinistcha — both on the LOSING side (p1) — as part of the WINNING
   side's (p2) plan.
2. **An unguarded hypothetical claim**: "Incineroar used Fake Out on
   Whimsicott instead of opting for Flare Blitz, which would have
   guaranteed an OHKO" ignored that Whimsicott's most likely item (Chaos
   top item) is exactly the kind that survives a lethal hit at 1 HP — the
   claim asserted a guaranteed KO without acknowledging that assumption.
3. **"Missing turn-by-turn ability description"** — no ability
   (Intimidate, Trace, Download, ...) ever appeared anywhere in the
   context the explanation model receives.

The user also asked directly whether a recent merge had changed the LLM's
input pipeline and made analysis quality worse. Checked via `git log` on
every file the analysis pipeline touches
(`analysis_service.py`/`langchain_orchestrator.py`/`battle_context.py`/
`selection_service.py`/`selection_logic.py`/the prompt files): the most
recent change to any of them before this ADR was ADR-018's rename PR,
which touched one comment string. **No PR from this session's UI work
(ADR-014 through ADR-019) touches the LLM pipeline at all** — confirmed,
not assumed. The reported issues are pre-existing gaps this pass is the
first to find and fix, not a regression from recent UI work.

Root-caused each issue by reading the actual context-construction code,
not guessing:
1. `outcome_summary()` (`src/services/battle_context.py`) — the function
   that builds `battle_result`, the trusted-context block the prompt calls
   GROUND TRUTH — never states either side's roster anywhere. Every
   timeline line DOES carry its own `p1`/`p2` prefix (`_render_move`
   already renders `"{actor_player} {actor} used {move}"`), but there was
   no single, authoritative, high-salience statement of "who is on which
   side" — the model had to reconstruct it by tracking every event's
   inline prefix consistently across a potentially long timeline, and
   got it wrong in the concluding synthesis paragraph specifically (the
   part of the answer furthest from the actual timeline lines).
2. Verified the deterministic side of item-awareness is actually sound:
   `MatchupEvaluator.enrich_set()` already back-fills `item` from Chaos
   `top_items` (confirmed via `chaos_adapter.py` that `_top_items` sorts
   descending by usage, so "first" genuinely means "most common") for
   BOTH attacker and defender in every calc call `turn_simulator.py`
   makes, including `best_alternatives` — and `@smogon/calc`'s own
   `fullDesc()` (wired through in `node_calc/src/calcEngine.js`) already
   reflects an item like a Focus-Sash-style survival mechanic in its
   `is_ko_guaranteed`/`ko_chance_text` output. The gap wasn't the data —
   it was that the prompt never required the model to (a) ground a
   hypothetical "would have KO'd" claim in an actual computed
   `best_alternatives` entry, or (b) disclose that the entry's own
   item is itself usually a Chaos-derived assumption, not a
   replay-confirmed one.
3. `showdown_parser.py` had no branch for the `-ability` log tag AT ALL —
   grepped to confirm before writing anything. Showdown emits this
   specifically when an ability actively triggers and is therefore
   observable (Intimidate on switch-in, Trace, Download, ...) — never for
   a passive ability that never activates — so this is exactly the kind
   of "real, checkable ground truth the log already states outright"
   ADR-012 established as the right layer to fix a gap like this in.

### Decision
- **Explicit roster lines.** `outcome_summary()` now renders one
  `"<p1/p2> roster (<name>): <species>, <species>, ...."` line per side
  (via the module's own existing `rosters()` helper — already computing
  `side.brought()`, the species actually switched in, not the full
  6-mon team-preview list), placed right after the winner/score/turn-count
  lines and before the ordered timeline — the single authoritative anchor
  for side membership. The prompt's own description of `battle_result` now
  names these lines explicitly and instructs the model to re-check a
  Pokemon's side against its roster line specifically when writing a late
  synthesis paragraph, rather than trusting memory of earlier reasoning.
- **Confirmed ability events.** `showdown_parser.py` gained a `-ability`
  branch: resolves the acting Pokemon via the same `_split_ref`/
  `slot_species` pattern every other branch uses, appends a new
  `BattleEvent(kind="ability", ...)` into the same ordered timeline
  switches/faints/moves already flow through (so it's automatically
  GROUND TRUTH per the prompt's existing framing, no prompt restructuring
  needed), and back-fills the confirmed ability directly onto the
  `PokemonSet` (first reveal wins, never overwritten) so any later calc
  request for that Pokemon uses its real ability instead of a
  Chaos-guessed one. `TurnReplaySimulator.simulate()`'s move loop already
  filters to `kind == "move"`, so the new event kind is inert there by
  construction — verified with a dedicated test, not just asserted.
- **A new absolute rule** in `explanation_system.txt`: any "X would have
  KO'd/secured the game instead" claim about a move not actually used that
  turn must cite that turn's own `best_alternatives`/`deterministic_verdicts`
  entry and its `ko_chance_text`/`is_ko_guaranteed` — if the alternative
  isn't in there (never confirmed for that Pokemon this game, so the
  engine couldn't check it), say it isn't confirmed rather than asserting
  what it "would have" done; and when such a claim hinges on an
  assumed item/ability, disclose that the same way the file already
  requires disclosing an assumed EV spread.

### Alternatives considered
- **Prompt-only fix for the cross-side confusion** (e.g. "always double
  check which side a Pokemon is on"). Rejected on this project's own
  established precedent (ADR-010/ADR-012): a fixable gap in the
  deterministic context is the wrong thing to paper over with a prompt
  instruction alone — the roster line closes the actual gap the model was
  filling in by inference; the added prompt guidance is defense in depth
  on top of that, not a replacement for it.
- **Track and thread stat-boost stages (Intimidate's actual Atk drop, etc.)
  into every calc request**, so a damage projection after a boost/unboost
  event reflects the real modified stat. This would be a materially
  deeper fix — every `CalcRequest.field` call site would need a live
  per-Pokemon boost-stage ledger (the same category of stateful tracking
  `replay_viewer_parser.py` already built independently for the UI panel,
  per ADR-014, but nothing analogous exists yet for the LLM pipeline's
  `GameState`/`FieldConditions`). Scoped OUT of this pass: the user's
  report was about ability *visibility* ("missing turn-by-turn ability
  description") and item/roster correctness specifically, not about
  boost-adjusted damage numbers, and folding a stateful-tracking feature
  of this size into the same pass as three narrower, independently
  verifiable fixes would raise this ADR's risk for no ask actually made.
  Recorded here as a real, known, NOT-yet-closed gap for a future pass —
  a damage projection computed after an Intimidate (or any other boost)
  in the same game still does not reflect that stat change.
- **Re-derive a Pokemon's side from its species string via `side_of()`
  inside the prompt-building step instead of a text line.** `side_of()`
  already exists (`GameState.side_of()`, a species -> single-player map)
  and is used deterministically elsewhere (protect-read blocker
  resolution, cross-side selection guardrails) — but it's a Python-side
  lookup the LLM has no access to; the fix has to be something the model
  actually reads in its own context, which is exactly what the roster
  line is.

### Consequences
- Full suite: `120` passing (was `113`; `+7` — `test_ability_events.py`
  new, `4` tests; `test_roster_summary.py` new, `3` tests). Every
  pre-existing test file unmodified except this ADR's own additions.
- `battle_result` (and, via the same `outcome_summary()` call, the
  selection-stage prompt too — `selection_service.py`/`selection_logic.py`
  both already consume it) now carries strictly more ground truth than
  before for every game with at least one observed ability trigger; no
  existing field or format changed, so this is additive only.
- Live-checked against a realistic multi-mon example (own script, not a
  unit test) that the rendered `battle_result` text reads cleanly with the
  new roster lines and an interleaved ability-activation line in the
  timeline, in the expected chronological position.
- Residual, explicitly accepted gap (see Alternatives): stat-boost stages
  are still not threaded into calc requests — a damage number computed
  after an Intimidate/setup move in the same game is still computed
  without that stage applied. Not new to this ADR; now explicitly recorded
  rather than silently absent.
- Could not verify against the live OpenAI/Gemini API in this sandbox
  (the same local TLS trust-store issue noted in ADR-015 blocks outbound
  HTTPS here) — verification for this ADR is therefore code-level
  (parser/context-builder unit tests, a live-printed `outcome_summary()`
  sample) rather than a live before/after model response comparison; the
  user's own deployment, where outbound HTTPS already works (confirmed by
  their own screenshots earlier this session), is where the actual prompt
  change's effect on model output should be judged.

### Files touched
`src/adapters/parsers/showdown_parser.py`, `src/services/battle_context.py`,
`src/adapters/llm/prompts/explanation_system.txt`,
`tests/test_ability_events.py` (new), `tests/test_roster_summary.py` (new).

---

## ADR-021 — Stat-stage-aware damage/speed calcs, with a per-switch reset ledger

**Status:** Accepted · `feat/boost-aware-calc`

### Context
Direct follow-up to the gap ADR-020 explicitly scoped out: "a damage
projection computed after an Intimidate (or any other boost) in the same
game still does not reflect that stat change." The user asked for this to
be closed, and specifically flagged the mechanic that makes it non-trivial:
a Pokemon's stat stages reset to neutral the moment it switches back out
and in again, so a correct fix needs a stateful, switch-aware ledger, not
a single game-wide "this Pokemon has +N atk" fact.

### Decision
- **New ground truth, captured at the source.** `showdown_parser.py` gained
  a `-boost`/`-unboost` branch (the five stats that actually feed
  `@smogon/calc`'s damage/speed calc — atk/def/spa/spd/spe; accuracy/
  evasion changes are real events too but neither the calc nor this
  project's field model uses them, so they're deliberately not tracked),
  recorded as its own ordered `kind="boost"` `BattleEvent` (`effects =
  [stat, signed delta as string]`) — flowing into `battle_result`'s
  timeline exactly like the `kind="ability"` events ADR-020 added, so it's
  automatically GROUND TRUTH per the prompt's existing framing.
- **`PokemonSet.boosts: dict[str, int]`** — explicitly documented as NOT a
  fixed attribute like ability/item: a point-in-time snapshot for the exact
  calc it's attached to, never back-filled from Chaos (a stage isn't a
  "typical set" property).
- **The ledger lives in `TurnReplaySimulator.simulate()`**, the one place
  that already walks `game_state.outcome.events` in strict chronological
  order. Previously the loop skipped every non-"move" event outright; it
  now also processes `"switch"` (resets that identity's ledger entry to
  empty — same mechanic `replay_viewer_parser.py`'s independent UI-side
  ledger already uses, per ADR-014) and `"boost"` (accumulates, clamped to
  the real -6..+6 range) events as it passes them, so by the time a later
  "move" event is reached, `boost_ledger[(player, species)]` already
  reflects the exact state at that point — no separate pre-pass, no
  time-indexed lookup structure, just read the live dict at the moment
  it's needed. `MatchupEvaluator.enrich_set()` gained a `boosts` parameter
  purely to apply this snapshot onto a fresh `PokemonSet` copy (never
  mutating the shared indexed set `sets` — the same non-mutation discipline
  it already used for ability/item/nature/EVs).
- **Threaded into every calc call site that builds a defender/attacker**,
  not just the move's own attacker: `_damage_checks`, `_best_alternatives`,
  `_speed_for`, and `_stat_caveat` all now resolve `boost_ledger.get(
  (side_of.get(target_name), target_name), {})` for whichever Pokemon
  they're building — so a target's own defensive/speed stage (e.g. a
  Calm-Mind'd SpD, or a paralysis-adjacent Speed drop) affects the
  numbers exactly the same way the attacker's stage does.
- **Node/IPC pass-through**: `smogon_calc_adapter.py`'s `_mon_payload`
  includes `boosts` when non-empty; `calcEngine.js`'s `buildPokemon` maps
  it straight to `@smogon/calc`'s own `Pokemon` constructor option — a
  single library-native feature already implements the stat-multiplier
  math correctly for both `calculate()` (damage) and `getFinalSpeed()`
  (the same object's `.stats.spe`), so no calc math was hand-rolled here.
- **Prompt updated** (`explanation_system.txt`): states plainly that every
  turn_by_turn_checks/deterministic_verdicts figure already has the real,
  active stage applied — the model must NOT manually adjust a number for a
  boost/drop it sees in the timeline (it's already reflected), and should
  cite the timeline's stage-change line as the reason when a figure looks
  surprising relative to base stats, rather than assuming the number is
  wrong.

### Alternatives considered
- **Precompute boost "windows" like Tailwind/Trick Room** (`[start_turn,
  end_turn]` pairs per stage level). Rejected: a stage isn't a single
  continuous span the way Tailwind is — it can change value multiple times
  within the SAME turn (a boost, then later that same turn an unrelated
  drop), and correctness depends on event ORDER within a turn, not just
  turn number. A live, ordered-walk ledger is simpler and exactly as
  precise as the source data allows, with no windowing data structure to
  get subtly wrong.
- **Track the ledger inside the parser itself** (mirroring
  `replay_viewer_parser.py`'s independent UI-side implementation exactly).
  Rejected: the parser's own stated job (see its module docstring) is
  structural extraction, not point-in-time calc-request construction — the
  ledger only has one consumer (`TurnReplaySimulator`), so building it
  where it's used keeps the parser's output the same flat, chronological
  event list it already produces, with no new cross-cutting field on
  `GameState`/`FieldConditions` for a single caller.
- **Apply boosts in `MatchupEvaluator.evaluate()`'s spotlight matchups
  too.** Rejected for this pass: those matchups are explicitly framed in
  the prompt as "not necessarily matchups that occurred in the timeline" —
  arbitrary attacker/defender pairs with no inherent point in time, so
  "which stage snapshot applies" has no well-defined answer there the way
  it does for `turn_by_turn_checks`' actual, timestamped actions.

### Consequences
- Full suite: `134` passing (was `120`; `+14` — `test_boost_tracking.py`
  (7, ledger correctness against a recording fake), `test_boost_events_
  parsing.py` (4, parser-level), `test_calc_engine_boosts.py` (3, REAL
  Node-subprocess integration, matching the existing `test_calc_engine_
  gametype.py`/`test_calc_engine_mega_forme.py` pattern — a fake can't
  catch a break anywhere in the Python-payload/IPC-transport/JS-options
  chain). Every pre-existing test file unmodified.
- **Live-verified end to end** (parser → `TurnReplaySimulator` → the REAL
  Node `@smogon/calc` subprocess, not a script in isolation): an
  Intimidate-carrying Incineroar's switch-in measurably lowers a later
  Earthquake's projected damage from 22.2–26.7% to 14.8–17.8% against the
  same target in the same game — and `@smogon/calc`'s own `fullDesc()`
  string surfaces the exact stage applied ("-1 0 Atk Garchomp Earthquake
  vs. ..."), so the model has a directly citable number, not just a
  changed percentage to take on faith.
- `MatchupEvaluator.evaluate()`'s spotlight matchups remain stage-unaware
  (see Alternatives) — an explicitly accepted, narrower scope than
  `turn_by_turn_checks`, not an oversight.
- Could not verify the prompt wording's actual effect on a live model
  response in this sandbox (same local TLS trust-store issue as ADR-015/
  ADR-020) — the deterministic half (every number this ADR touches) is
  fully live-verified against the real engine; the prompt half should be
  judged in the user's own deployment.

### Files touched
`src/domain/models.py` (`PokemonSet.boosts`, `BattleEvent.kind` comment),
`src/adapters/parsers/showdown_parser.py`,
`src/services/matchup_evaluator.py` (`enrich_set`),
`src/services/turn_simulator.py`,
`src/adapters/calc/smogon_calc_adapter.py` (`_mon_payload`),
`node_calc/src/calcEngine.js` (`buildPokemon`),
`src/adapters/llm/prompts/explanation_system.txt`,
`tests/test_boost_tracking.py` (new), `tests/test_boost_events_parsing.py`
(new), `tests/test_calc_engine_boosts.py` (new).

---

## ADR-022 — A dedicated, self-wiring folder for background music

**Status:** Accepted · `feat/background-music`

### Context
The user asked for the option to add background music to the page,
expecting a dedicated drop folder for the audio file — the same shape of
ask ADR-017 already answered for background images, now for audio.

### Decision
- New folder: `src/ui/assets/audio/`, alongside
  `src/ui/assets/backgrounds/` — same rationale as ADR-017 for why this
  lives under the presentation layer rather than the repo-root `data/`
  (input data the deterministic/probabilistic layers read, not a UI
  asset).
- **No code edit required to use it.** `_find_audio_file()` looks for a
  single `theme.<ext>` file (`.mp3`, `.mp4`/`.m4a`, `.wav`, `.ogg`, tried
  in that order — first match wins if more than one is present);
  `_render_background_music()` renders it via Streamlit's own native
  `st.audio()` widget in the sidebar. An empty folder is the complete,
  working default — no player shown at all, not a gap.
- **`st.audio()` given the file path directly, no manual encoding.**
  Unlike the background-image feature (ADR-017), which has to hand-build a
  `data:` URI because a raw CSS `background` property has no other way to
  reach a local file, `st.audio()` is a first-class Streamlit widget that
  accepts and serves a local file path on its own — simpler, and nothing
  here needed the `st.cache_data`-keyed-by-mtime treatment ADR-017's image
  loader required: that was specifically about avoiding a base64-encode
  of a multi-MB file on every single Streamlit rerun (every stepper
  click); `st.audio()` doesn't force this project's own code to read the
  file into memory at all, so there's no equivalent cost to cache away.
- **Never autoplays.** Browsers block audio-with-sound autoplay before any
  page interaction regardless of what a framework requests, and forcing it
  on landing would be poor UX even on a browser that did allow it —
  `autoplay=False` simply matches reality and expected behavior. `loop=
  True` by default, since this is meant as ambient background music, not
  a one-shot clip.
- Documented in the new folder's own README (discoverable by anyone who
  opens it looking for "where do I put this") and in the top-level
  `README.md`'s customization section, alongside the background-image one
  — matching ADR-017's precedent of documenting in both places.

### Alternatives considered
- **Autoplay by default, muted, then unmute on first interaction** (a
  common pattern for background audio on marketing sites). Rejected:
  meaningfully more complexity (tracking "has the user interacted yet",
  wiring a mute/unmute transition) for a UX pattern that's arguably worse
  than just showing visible controls the visitor clicks once — especially
  for a coaching/analysis tool being used for focused reading, not a
  landing-page moment.
- **Hand-build an `<audio>` tag via `st.markdown(unsafe_allow_html=True)`**
  (matching the background-image feature's own data-URI approach).
  Rejected: `st.audio()` already does exactly this, natively, with a
  proper player UI, without needing raw HTML or base64 encoding — reaching
  past the framework's own built-in widget here would only add risk
  (the CommonMark/raw-HTML edge cases ADR-019 specifically had to design
  around) for no benefit.

### Consequences
- Full suite unchanged (`134` passing — no pytest coverage added, matching
  this project's no-UI-pytest convention). Verified instead with a
  dedicated script: drops a real, valid WAV file into the new folder,
  confirms `_find_audio_file()` detects it with the right MIME type, drives
  a real `AppTest` run confirming `st.audio()` renders with no exception,
  then removes the file and confirms the app still starts cleanly with no
  player at all.
- `src/ui/assets/audio/` currently ships empty (no track checked in) —
  deliberate, per Decision above, not an oversight.

### Files touched
`src/ui/app.py`, `src/ui/assets/audio/README.md` (new), `README.md`.

### Follow-up (same session): an explicit on/off checkbox

The user asked for a dedicated way to turn the music off, beyond the
player's own native pause control. Added a `"Background music"`
`st.checkbox` (default checked, real widget `key="music_enabled"` so it
persists across reruns on its own) right above the player — both the
checkbox and the player are skipped together when no track is present, so
this never shows an on/off control for a feature that isn't there.
Unchecking it removes the `st.audio` widget from the page entirely rather
than muting or pausing it in place — the most complete "off" available,
since this project holds no live handle to the browser's own audio
element between reruns to instruct it to pause instead.

Verified with a dedicated `AppTest`-driven script (a real checkbox
interaction, not a bare function call, using `AppTest.get("audio")` since
audio has no dedicated shortcut accessor the way button/checkbox do):
confirms the checkbox defaults to checked with the player rendered,
unchecking removes the player while the checkbox itself stays, and
re-checking brings it back — plus the no-track case still shows neither.

### Follow-up (same session): autoplay requested at the user's explicit ask

`st.audio(...)`'s `autoplay` flag flipped from `False` to `True`, per an
explicit follow-up request to have the track start as soon as the page
loads. Documented honestly rather than silently complying: this is a
*request* to the browser, not something this app or Streamlit can force
— browsers enforce their own autoplay-with-sound policy (e.g. Chrome's
Media Engagement Index) and commonly block it outright on a visitor's
first-ever visit to the site regardless of what the page asks for, only
relaxing it once they've interacted with the page/domain before. Nothing
server-side can detect or override that. The `"Background music"`
checkbox and the player's own visible controls remain the fallback for
whenever a browser does block it — unchanged from the prior follow-up,
now doing double duty as the recovery path for this one too.

No test added for the flag flip itself (a `True`/`False` constructor
argument, and the actual playback behavior it requests is a
browser-enforced runtime policy no test in this suite can observe) — the
existing on/off-checkbox `AppTest` script continues to cover the parts
that are actually testable (the widget renders/un-renders correctly).

---

## ADR-023 — Accept a Showdown replay URL, not just pasted JSON/log text

**Status:** Accepted · `feat/replay-url-input`

### Context
The user asked to improve the "paste a replay" input step so it also
accepts a Showdown replay URL directly — pointing at a concrete example:
`https://play.pokemonshowdown.com/battle-gen9championsvgc2026regmb-2661950350`
(the live/replay-viewer link a user actually copies from their browser)
resolves to `https://replay.pokemonshowdown.com/gen9championsvgc2026regmb-
2661950350.json` (the raw JSON), which is what the app already knows how
to parse — it just never had a way to get there from the first URL on its
own.

### Decision
- New adapter, `src/adapters/replay_url_fetcher.py`: `normalize_replay_
  json_url(text) -> str | None` (pure — recognizes the two URL shapes
  Showdown itself produces, `play.pokemonshowdown.com/battle-<id>` and
  `replay.pokemonshowdown.com/<id>[.json]`, both normalizing to the same
  canonical JSON endpoint; returns `None` for anything else, including
  pasted JSON/log text, so it's safe to call unconditionally on whatever
  the user pasted) and `fetch_replay_json(url, timeout) -> str` (one GET
  request, raising the new `ReplayFetchError` — never a raw `requests`
  exception — on any network failure, non-200 response, or empty body).
  Deliberately scoped to only these two Showdown hosts, not "try to fetch
  any http(s) URL as replay data" — a URL to something else fails fast and
  clearly instead of being silently treated as a replay source.
- New exception, `ReplayFetchError(ProfessorVGCError)` — deliberately
  distinct from the existing `LogParsingError`: a RETRIEVAL failure (the
  content was never obtained at all) is a different failure mode from
  content that was obtained but couldn't be parsed, and the UI's existing
  `_error_tip()` gives each its own tailored hint.
- Kept as a standalone adapter, not a new `Protocol`/DI-registered port
  the way `LogParser`/`CalcEngineAdapter`/etc. are. Unlike those, this
  logic has no swappable implementations to abstract over (there's only
  one Showdown), and it exists purely to pre-process the "paste a replay"
  input before EITHER existing parse path (the LLM pipeline's
  `ShowdownReplayParser` and the UI's independent `replay_viewer_parser`)
  runs — not a new capability either of those parsers needs to know about.
- Wired into `src/ui/app.py`'s Analyze handler, inside the existing
  loading-overlay window (ADR-018) and BEFORE both `parse_replay_for_
  viewer` and the `AnalysisRequest` are built: if the pasted text
  normalizes to a replay URL, it's fetched and the fetched JSON — not the
  raw URL text — becomes what both parsers and the LLM request receive.
  A fetch failure short-circuits into the exact same `last_error`/
  `last_result` session-state path every other failure already uses,
  so the existing error-rendering code needed no changes.
- Text-area label/placeholder updated to mention the URL option, with the
  user's own reported URL shape as the example.

### Alternatives considered
- **A full `ReplaySource` `Protocol` + container-registered adapter**,
  matching the pattern for `LogParser`/`CalcEngineAdapter`/etc. Rejected:
  those ports exist because this project genuinely swaps implementations
  (openai/gemini, native/langchain, Chaos-derived/official Smogon) —
  there's no analogous "swap the replay source" need here, and adding a
  Port for a single fixed external service would be complexity with no
  corresponding flexibility gained.
- **Accept a bare replay ID** (just `gen9championsvgc2026regmb-2661950350`,
  no URL) as a third input shape. Rejected as unrequested scope creep, and
  riskier: a bare alphanumeric-hyphen-numeric string is far more likely to
  accidentally collide with something inside pasted raw log text than a
  full `https://` URL is, which the normalizer would then need extra logic
  to rule out.
- **Try to fetch ANY `http(s)://` URL pasted in, not just the two Showdown
  hosts.** Rejected: a non-Showdown URL isn't a replay source at all —
  fetching it would either fail confusingly deep inside JSON parsing (a
  worse error than "not a recognized replay URL") or, worse, silently
  "succeed" by fetching arbitrary attacker-controlled content into the
  replay pipeline. Scoping to the two known Showdown hosts closes that off
  entirely.

### Consequences
- Full suite: `150` passing (was `134`; `+17`, with `1` skipped — `test_
  replay_url_fetcher.py`: pure `normalize_replay_json_url` tests (no
  network), `fetch_replay_json` tests against a mocked `requests.get`
  covering success/404/empty-body/network-exception, and one LIVE test
  against the real reported URL that skips — not fails — when the network
  is unavailable, matching `test_calc_engine_gametype.py`'s established
  pattern). Also verified with a dedicated end-to-end `AppTest` script
  (mocked fetch + fake pipeline, no network/keys) confirming the pasted
  URL is normalized to the exact right endpoint, the LLM pipeline receives
  the FETCHED content rather than the raw URL text, and the independent
  battle-panel parser does too.
- **Live-verified against the user's own exact reported URL** before
  writing any UI code: confirmed live via `curl` (bypassing this
  sandbox's known-broken local CA trust store, same class of issue as
  ADR-015/ADR-020/ADR-021) that the derived JSON endpoint returns HTTP 200
  with real replay content, then fed that real content through BOTH
  `ShowdownReplayParser` and `replay_viewer_parser` directly — both
  succeeded end to end (winner, sides, snapshots all resolved correctly)
  — before any of the UI wiring was written, so the feature was proven
  against genuine data first, not assumed to work from the normalizer
  tests alone.
- Pasting a URL whose fetch fails now shows a specific, actionable error
  (via `_error_tip`'s new `ReplayFetchError` branch) instead of the
  generic parse-failure message a raw URL string would previously have
  produced by falling straight into `ShowdownReplayParser`/
  `parse_replay_for_viewer` and failing to parse as either JSON or a log.

### Files touched
`src/adapters/replay_url_fetcher.py` (new), `src/domain/exceptions.py`
(`ReplayFetchError`), `src/ui/app.py`, `tests/test_replay_url_fetcher.py`
(new).

---

## ADR-024 — Archetype awareness: fix a dead ability-signal bug, surface Mega Evolution as ground truth

**Status:** Accepted · `fix/archetype-aware-explanation`

### Context
User report with a real replay and the actual generated answer: a Gengar
+ Archaludon vs. Raichu game where the explanation said "the decisive
moment was Raichu's Focus Blast, which secured the knockout of
Archaludon... forced p1 [to] forfeit" — accurate as a narration of events,
but missing WHY: by the user's own read, the team's plan hinged on
Archaludon as its wallbreaker behind a Perish-Trap-style core (Gengar
traps via Shadow Tag after Mega Evolving), so losing it left no path
forward — a "so what" the raw event sequence alone doesn't convey, but
the archetype/strategy data this project already gathers should support
explaining.

Investigated the actual data flow (not guessed) before writing anything:
`SmogonStrategy.archetypes` already existed and was already fed into
every explanation prompt (`strategies: [s.model_dump() for s in
strategies]`) — so the pipeline was already *trying* to give the model
this. Two independent, concrete gaps explain why it didn't help here:

1. **A genuinely dead signal.** Both strategy adapters'
   `_infer_archetypes` scanned only MOVE names for archetype signals — one
   of them (`ChaosStrategyAdapter`) even had a `"shadowtag": Archetype.
   PERISH_TRAP` entry in that move-name table, which could never match
   anything, since Shadow Tag is an ABILITY, never a move. Confirmed live
   against this project's own loaded Chaos data for this exact format:
   Gengar's tracked abilities there never include Shadow Tag at all in any
   loaded tier (`cursedbody` is the only entry in every tier) — an
   independent, separate limitation of how Chaos usage stats capture an
   ability only gained via in-battle Mega Evolution, not something a code
   fix here can correct, but exactly why the SECOND fix below matters more
   for this specific case.
2. **The decisive fact itself was invisible.** `-mega`/`detailschange` log
   lines were already parsed — but only into `PokemonSet.battle_formes`,
   silently, for the calc's stat-approximation caveat. Nothing ever put
   "Gengar Mega Evolved" into `battle_result`'s ordered timeline, the ONE
   context block the prompt calls GROUND TRUTH. Live-verified: re-parsing
   the user's exact reported replay showed a Chaos-derived `archetypes`
   tag of `balance` for Gengar (matching limitation #1 above) — but the
   REAL fact the model actually needed, "Gengar transformed into
   Gengar-Mega," was simply never in its context at all before this fix.

### Decision
- **New shared module**, `src/adapters/smogon/archetype_signals.py`:
  `infer_archetypes(moves, abilities)` — one implementation, not the two
  near-identical, already-drifted `_ARCHETYPE_SIGNALS` copies each adapter
  carried (the same duplication smell ADR-013 flagged for spread parsing).
  Move signals unchanged (Perish Song, Trick Room, Tailwind, setup moves,
  Protect/Fake Out) minus the dead `shadowtag` entry; a NEW ability-signal
  table (Shadow Tag, Arena Trap, Magnet Pull → `PERISH_TRAP`) closes the
  actual bug. Both `ChaosStrategyAdapter` and `SmogonDexAdapter` now pass
  their top abilities through alongside moves.
- **`showdown_parser.py`'s `detailschange` handler now ALSO appends a
  `kind="forme_change"` `BattleEvent`** (`"{player} {key} transformed
  into {species}."`) into the same ordered timeline switches/faints/
  abilities/boosts already flow through — automatically GROUND TRUTH per
  the prompt's existing framing, no prompt restructuring needed for the
  fact itself to appear. The pre-existing silent `battle_formes`
  bookkeeping is untouched (still feeds the calc stat-caveat).
  `TurnReplaySimulator.simulate()`'s event loop already only processes
  `"move"` after handling `"switch"`/`"boost"`, so the new kind is inert
  there by construction — verified with a dedicated test, not just
  assumed.
- **New prompt rule**: a "transformed into" timeline line is a CONFIRMED
  forme change, and the model MAY apply its own general knowledge of that
  specific forme's real mechanics (ability, typing, stats — e.g. Mega
  Gengar's ability being Shadow Tag) to explain what changed and why it
  mattered. Explicitly distinguished from the existing "never invent a
  move/set not in the data" rule: a forme's defining mechanics are public
  game knowledge applied to a confirmed, timeline-stated fact, not a guess
  about this specific Pokemon's unconfirmed set.
- **New guidance**: when a single KO or a forfeit reads as the deciding
  moment, explain WHY beyond "it fainted" — cross-reference that Pokemon's
  own `archetypes`/`overview`/`common_teammates` and any confirmed forme
  change against what the rest of the team did, and say so when the data
  actually supports identifying the team's core piece. Also documents what
  the existing `"balance"` archetype tag means (no strong signal either
  way) so the model doesn't overstate it into a specific plan.

### Alternatives considered
- **Only fix the archetype-signal bug, skip the timeline event.** Rejected
  once live-verification showed it wouldn't actually change the outcome
  for the exact reported case — Chaos's own ability-usage tracking simply
  doesn't capture Gengar's Mega-Evolution-only Shadow Tag in the loaded
  data for this format, an independent limitation. The archetype-signal
  fix is real and worth keeping (it will correctly tag species whose
  trapping ability isn't Mega-dependent, e.g. Arena-Trap Dugtrio), but
  isn't sufficient alone.
- **Try to merge the replay-observed Mega Evolution into `SmogonStrategy`
  server-side** (e.g. force an archetype tag onto a species whenever a
  forme change is observed). Rejected: `SmogonStrategy` is explicitly
  PROBABILISTIC, metagame-wide data (CLAUDE.md's core determinism-vs-
  probability separation) — baking a single game's observed fact into it
  would blur that boundary. The right layer for a single game's own fact
  is the deterministic timeline, which is exactly where the forme-change
  event now lives; connecting it to what the forme's mechanics imply is
  the kind of synthesis this project's own working principle (ADR-010)
  already delegates to the explanation model, given the right ground truth.
- **Let the model infer forme changes from move/ability lists alone**
  (e.g. notice Gengar suddenly has access to Shadow Tag-flavored framing
  without an explicit timeline line). Rejected: silently expecting the
  model to notice an implicit signal is exactly the shape of gap ADR-020/
  021 already fixed for rosters and abilities — state the fact plainly in
  ground truth rather than hope it's inferred correctly.

### Consequences
- Full suite: `162` passing (was `150`; `+12` — `test_archetype_signals.py`
  (8, including a `ChaosStrategyAdapter`-level test with a synthetic
  Shadow-Tag trapper), `test_forme_change_events.py` (4)). Every
  pre-existing test file unmodified.
- **Live-verified against the user's own exact reported replay**, the
  full non-LLM context-construction pipeline (parser → `outcome_summary`
  → `collect_strategies` against this project's real, loaded Chaos data
  for this format): confirmed the rebuilt `battle_result` now explicitly
  states "p1 Gengar transformed into Gengar-Mega." and "p2 Raichu
  transformed into Raichu-Mega-Y." in the ordered timeline, alongside the
  roster/ability/boost ground truth ADR-020/021 already added — and
  confirmed, honestly, that the archetype-tag fix alone does NOT flip
  Gengar's tag to `perish_trap` for this specific game (Chaos's own data
  limitation, documented above), so the forme-change timeline fix is the
  one actually carrying this report's fix, not the archetype-signal one.
- Could not verify the prompt wording's actual effect on a live model
  response in this sandbox (same local TLS trust-store issue as ADR-015/
  020/021/023) — the deterministic half (every fact this ADR adds to
  context) is fully live-verified against the real reported replay and
  this project's real Chaos data; the prompt half should be judged in the
  user's own deployment against the same replay.
- `smogon_dex_adapter.py` and `smogon_strategy_adapter.py` both shrank
  (each lost its own `_ARCHETYPE_SIGNALS`/`_infer_archetypes`/`_norm`
  copy) in favor of the one shared module — less code, and the two
  providers' archetype taxonomy can no longer drift apart the way it
  already had (one had `shadowtag`, the other didn't).

### Files touched
`src/adapters/smogon/archetype_signals.py` (new),
`src/adapters/smogon/smogon_strategy_adapter.py`,
`src/adapters/smogon/smogon_dex_adapter.py`,
`src/adapters/parsers/showdown_parser.py`, `src/domain/models.py`
(`BattleEvent.kind` comment), `src/adapters/llm/prompts/
explanation_system.txt`, `tests/test_archetype_signals.py` (new),
`tests/test_forme_change_events.py` (new).

---

## ADR-025 — CI (pytest + mypy on every PR), and a genuinely green suite regardless of install path

**Status:** Accepted · `feat/ci-and-clean-typecheck`

### Context
Direct feedback, two findings: (1) no `.github/workflows/` at all — 162
tests existed but nothing ran them automatically on a PR; (2) the test
suite did NOT actually pass 100% out of the box in every documented
install path — `test_langchain_orchestrator.py`/`test_langchain_provider.py`
import `langchain_core` at module level, so an environment missing it
fails those two files at COLLECTION time (an error, not the clean skip
the README's "runs with fakes, no Node or API keys required" line implies)
— a real contradiction between documentation and actual behavior in a
project whose own CLAUDE.md holds every other layer to a "no placeholder
code" standard.

### Decision
- **New `.github/workflows/ci.yml`**: a `test` job (matrix: Python 3.10 —
  the `pyproject.toml` floor — and 3.12) that also sets up Node and runs
  `npm install` in `node_calc/` before `pytest`, so the calc-engine
  integration tests (`test_calc_engine_gametype.py`/`test_calc_engine_
  mega_forme.py`/`test_calc_engine_boosts.py`) exercise the REAL
  `@smogon/calc` subprocess in CI rather than hitting their own
  environment-unavailable skip path — a stronger signal than a CI run
  that quietly skips its own integration coverage. A separate `typecheck`
  job runs `mypy src`. Triggers on every `pull_request` (any target
  branch) and every `push` to `master`.
- **Before wiring `mypy` into CI, actually ran it** — `mypy --strict src`
  had never been run in this project's history and reported 65 errors
  across 16 files. Adding a check that starts permanently red is a worse
  signal than no check at all, so this ADR includes fixing all 65: real
  missing/incomplete annotations (function signatures, generic type args
  like bare `dict`/`list`/`Sequence`), two genuine latent bugs caught in
  the process (`node_ipc.py`/`smogon_calc_adapter.py`'s IPC response
  parsing returned whatever `json.loads` produced with NO shape check —
  a non-dict response from the Node subprocess would have propagated
  silently instead of raising `CalcEngineError`; now validated), a real
  type-correctness fix (`ChatOpenAI`'s `api_key` now wrapped in
  `SecretStr`, matching its actual accepted type, not just satisfying
  mypy), and a small number of narrow, comment-justified `# type:
  ignore[...]` for genuine third-party stub gaps (`google-generativeai`
  not exporting `configure`/`GenerativeModel` from its package root
  despite both being real, stable public API — verified, not assumed).
  `TYPE_CHECKING`-only imports (`langchain_core.language_models.
  BaseChatModel`, `openai.types.chat.ChatCompletion`, etc.) restore real
  typing for these values without turning any of this project's
  deliberately-lazy optional-dependency imports into hard, top-level ones
  — the exact same "degrade gracefully" property finding #2 below
  depends on was never compromised to satisfy mypy.
- **Fix #2, both remedies from the report, not just one**: `test_
  langchain_orchestrator.py`/`test_langchain_provider.py` now open with
  `pytest.importorskip("langchain_core")` before their own module-level
  imports (matching this project's existing `test_calc_engine_*.py`
  convention for Node-unavailable environments — the exact same idiom,
  just applied to the one gap that didn't have it yet), AND `pyproject.
  toml`'s `dev` extra changed from a bare `["pytest", "mypy"]` (missing
  everything these two files' own imports need) to `["pytest", "mypy",
  "professorvgc[openai,gemini]"]` — a self-referential extra (verified
  live with `pip install -e ".[dev]" --dry-run` — pip 26.2 resolves it
  correctly) that makes `pip install -e ".[dev]"` alone a complete,
  self-sufficient test environment, matching what `pip install -r
  requirements.txt` already provided. `requirements.txt` also gained
  `mypy>=1.9` (previously only in `pyproject.toml`'s now-fixed `dev`
  extra) and `pyproject.toml`'s base `dependencies` gained `requests>=2.31`
  (already required by `src/ui/app.py` since ADR-015, but never declared
  there) — closing a second, smaller instance of the same
  docs-vs-`pyproject.toml` drift class this whole ADR is about.

### Alternatives considered
- **Just add the two `importorskip` guards, leave `pyproject.toml`'s `dev`
  extra as-is.** Rejected: doesn't actually fix `pip install -e ".[dev]"`
  as a viable, complete setup path — it would still work (tests skip
  cleanly now instead of erroring), but a `dev` extra that can't run the
  full test suite for real is itself a smaller instance of the same
  documentation-vs-reality gap being fixed here.
- **Skip fixing the 65 mypy errors; ship `mypy` in CI with `continue-on-
  error: true` or scoped to only the newest modules.** Rejected: either
  produces a check that LOOKS like type safety but doesn't enforce it (a
  permanently-soft-failing or partial check is arguably a worse signal to
  a careful reviewer than no check, since it looks like coverage that
  isn't real), and the real fix — while larger — surfaced two genuine
  latent bugs (see Decision) that a soft-landed version would have left
  buried.
- **Silence the third-party stub gaps with a blanket per-module `# type:
  ignore` or a `[[tool.mypy.overrides]]` block disabling checking for
  `gemini_provider.py`/`openai_provider.py` entirely.** Rejected: both
  files have real logic worth type-checking (parameter/return shapes,
  the message-building code) alongside the handful of SDK-stub-specific
  lines; a whole-file exemption would have thrown away checking on
  everything else in those files too. Narrow, per-line, commented ignores
  keep the exemption exactly as small as the actual gap.

### Consequences
- Full suite: `162` passing, `1` skipped in this environment (langchain_
  core installed here) — verified separately, live, in a genuinely
  langchain_core-unavailable simulation (a `sys.meta_path` finder that
  raises `ModuleNotFoundError` for that one package, run in a subprocess
  so it can't affect this session's own interpreter): `155` passing, `3`
  skipped, exit code `0` — a real, reproduced confirmation that the
  reported contradiction is closed, not just reasoned about.
- `mypy src` — `Success: no issues found in 44 source files`. This is now
  a real, enforced baseline: any future change that removes an annotation,
  reintroduces a bare generic, or breaks one of the `TYPE_CHECKING`-only
  import boundaries fails CI, not just a local, easy-to-skip habit.
- The two IPC response-shape bugs found and fixed while chasing `no-any-
  return` errors (`node_ipc.py`, `smogon_calc_adapter.py`) were latent,
  not exercised by this project's own tests before (both use in-memory
  fakes that only ever return well-shaped dicts) — a concrete example of
  strict type-checking catching something the existing test suite
  structurally could not.
- README's Setup/Tests sections updated to mention both install paths
  (`requirements.txt` and `pip install -e ".[dev]"`) and `mypy src`
  explicitly, plus a CI status badge.

### Files touched
`.github/workflows/ci.yml` (new), `pyproject.toml`, `requirements.txt`,
`README.md`, `tests/test_langchain_orchestrator.py`,
`tests/test_langchain_provider.py`, and (mypy-clean fixes only, no
behavior changes beyond the `SecretStr` wrap noted above)
`src/services/suggestion_service.py`, `src/adapters/chaos/
chaos_repository.py`, `src/adapters/node_ipc.py`, `src/adapters/parsers/
replay_viewer_parser.py`, `src/adapters/calc/smogon_calc_adapter.py`,
`src/services/selection_service.py`, `src/services/matchup_evaluator.py`,
`src/services/turn_simulator.py`, `src/services/analysis_service.py`,
`src/adapters/llm/langchain_tools.py`, `src/adapters/llm/
openai_provider.py`, `src/adapters/llm/gemini_provider.py`, `src/adapters/
llm/langchain_provider.py`, `src/services/langchain_orchestrator.py`,
`src/services/container.py`, `src/ui/app.py`.

---

## ADR-026 — Port a Figma-designed visual language onto the Streamlit UI (light "battle notebook" theme)

**Status:** Accepted · `feat/design-port-lab-notebook`

### Context
A separate Figma Make prototype (`OracleFrontEndExample/`) was built for
this project as a design reference: React 19 + Vite + Tailwind v4, a single
mocked `App.tsx` with no real backend — a light sky-blue "battle notebook"
palette (ink-navy text, blue/green/gold/purple accents), Lora + Nunito +
Space Mono typography, glass-morphism cards, an animated canvas background
(a graph-paper grid with "Pokémon equations" writing themselves), a
staged loading screen, and color-coded insight cards. The request was to
reuse it to improve this project's actual front end.

The two stacks are not interoperable at the code level — Streamlit
(server-rendered Python, no React runtime) cannot execute the prototype's
JSX/TypeScript components. Confirmed with the user (AskUserQuestion, three
framed options: port the design into Streamlit / adopt React as the real
frontend behind a new API / run both in parallel) which register of reuse
was wanted; **port the design system into the existing Streamlit app** was
chosen — keeps the current architecture, deployment, and zero-risk
separation from the LLM pipeline (per ADR's opening "battle panel plan"
constraint) fully intact.

### Decision
- **`.streamlit/config.toml`** (new): a `[theme]` block (`base="light"`,
  `primaryColor="#2563a8"`, ink-navy `textColor`) — Streamlit's own
  documented theming mechanism drives every native widget (buttons,
  sliders, text inputs, expanders, alerts) correctly and consistently,
  instead of hand-overriding dozens of internal Streamlit CSS classes one
  by one (fragile across Streamlit versions; this project is already on
  1.60).
- **Design tokens** (`_DESIGN_TOKENS_CSS` in `app.py`): the prototype's
  actual palette and type roles as CSS custom properties (`--pvgc-ink`,
  `--pvgc-blue`, `--pvgc-green`, `--pvgc-gold`, `--pvgc-purple`,
  `--pvgc-font-display/body/mono`), loaded once via a Google Fonts
  `@import` (Lora/Nunito/Space Mono) and referenced everywhere below rather
  than repeating literal hex values across this file's many `_*_html()`
  builders.
- **Component theming** (`_COMPONENT_THEME_CSS`): applies the tokens to
  Streamlit's stable `data-testid` hooks — headings get the display font,
  captions and widget labels get the mono font (uppercase, letter-spaced,
  matching the prototype's input labels), expanders and bordered
  containers become frosted "glass cards" (translucent white,
  `backdrop-filter: blur`, soft blue border), the sidebar gets the same
  glass treatment, and the primary "Analyze" button gets the prototype's
  navy→blue gradient CTA styling.
- **Page background swap**: `_PAGE_BACKGROUND_CSS_DEFAULT` changed from
  the previous dark teal "research lab" gradient to a light sky-blue
  gradient plus a faint graph-paper grid — a static/CSS stand-in for the
  prototype's animated canvas (see Alternatives below for why the canvas
  itself wasn't ported). The battle-replay panel's OWN backdrop
  (`_LAB_BACKGROUND_CSS_DEFAULT`) deliberately stays dark and unchanged —
  it already reads as "a different, darker room of the same facility" per
  its original ADR-015 rationale, and its HP boxes/side-headers are styled
  for a dark backdrop regardless of the page theme around it.
- **User-dropped background image scrim fixed for both themes**:
  `_background_css()` previously hardcoded one dark scrim for any
  user-dropped image at either backdrop. Now takes a `scrim` parameter —
  the battle stage keeps the dark scrim, the page gets a new light-blue
  scrim — because switching the page's default text color to ink-navy
  would otherwise make a user's dropped photo (still darkened by the old
  scrim) illegible under dark-on-dark text. A real correctness fix this
  port required, not just an aesthetic choice.
- **Loading overlay rebuilt**: the prototype's staged loading screen
  (pulsing ring, rotating status captions, progress dots) reproduced as
  **pure CSS keyframe animations**, not the original's `setInterval`-driven
  React state — script tags injected via `st.markdown(unsafe_allow_html=
  True)` are not reliably executed (Streamlit renders that HTML via
  `innerHTML`, and browsers do not execute dynamically-inserted `<script>`
  tags from that path), so a direct JS port would have silently done
  nothing. Every caption/dot span shares one keyframe rule and duration,
  differing only by `animation-delay`, so they take turns being visible
  with zero JavaScript — verified by inspecting the generated CSS
  directly (`{i * step}s` offsets, matching `%` windows) since there is no
  way to screenshot a running Streamlit session in this environment.
  Keeps the existing monochrome pokéball sprite (explicitly requested
  earlier, not colored) rather than switching to the prototype's red/white
  one.
- **Hero header + footer**: the prototype's sticky nav (logo, name, a
  pulsing "AI ready" status dot) and minimal footer (fan-tool disclaimer)
  ported as normal-flow HTML blocks — not `position: sticky`, since a
  truly sticky child of Streamlit's own scroll container is unreliable
  across versions.
- **Follow-up (same PR, before merge): the idle-state marketing content**.
  First pass ported only the palette/typography/component chrome and
  skipped the prototype's hero copy, tag pills, feature-card grid (with
  its hand-drawn Garchomp/Mewtwo/Pikachu icons), decorative grass row, and
  scattered-equations background texture — judged out of scope for a
  functioning tool's real page. Direct feedback (two screenshots of the
  actual rendered prototype) called this "mediocre, well short of what was
  planned" — the richer landing content was in fact wanted, not just the
  token system. Added: `_hero_section_html()` (headline, subtitle, tag
  pills — copy corrected to what this project actually does: turn-by-turn
  verified damage, ground-truth-locked LLM narration, Chaos + official
  Smogon metagame — not the prototype's generic mock copy), `_feature_
  cards_html()` (the three feature cards, with the ported mascot SVGs
  inlined directly rather than as `_POKEBALL_ICON`/`_PIKACHU_ICON`-style
  data URIs, since they're only ever used in one HTML context each),
  `_grass_row_html()` (ported almost verbatim; its per-blade jitter was
  client-side `Math.random()` — reproduced with a `random.Random(42)`
  locally-seeded generator instead, so the layout is stable across
  Streamlit reruns rather than jittering on every widget interaction),
  and `_ambient_background_html()` (a fixed, click-through, deterministically
  -positioned layer of faint formulas standing in for the prototype's
  animated canvas — using this project's OWN real formulas, e.g. the
  actual damage formula and the 508 EV cap, not decorative flavor text).
  All four are gated on a new `is_idle` flag (`session_state` has no
  `last_replay`/`last_result` yet) so they disappear once a real analysis
  exists, matching the prototype's own `phase === 'idle'`-only rendering
  and keeping the real Answer/battle panel from being pushed further down
  the page on every subsequent visit.

### Alternatives considered
- **Adopt the React prototype as the real frontend** (rejected, per the
  user's own choice among the three framed options): would need a new
  JSON API layer wrapping the existing pipeline, a second deploy target,
  and would replace a tested, working presentation layer for the sake of
  its aesthetics alone — the fastest, lowest-risk way to get "this
  design" is to paint it onto the layer that already works, not rebuild
  the layer.
- **Port the animated canvas background verbatim** (rejected): the
  prototype's `requestAnimationFrame` canvas (floating particles, a
  typewriter effect over `Σ DMG(t) = ATK × TYPE_EFF × STAB`-style
  equations) needs real JS execution, which — per the loading-overlay
  finding above — `st.markdown`'s injected HTML does not reliably provide.
  `st.components.v1.html` can run real JS in a sandboxed iframe, but only
  as a fixed-size embedded box, not a page-wide `position: fixed`
  backdrop sitting behind Streamlit's own chrome — fighting that iframe
  boundary for a purely decorative background was judged not worth the
  fragility. The static gradient + grid keeps the visual identity
  (sky-blue, graph-paper) without the unreliable mechanism.
- **Custom color-coded "insight cards" replacing `st.info`/`st.warning`**
  (rejected): the prototype's Strength/Watch Out/Key Play cards are a nice
  pattern, but this file's existing `st.info`/`st.warning` calls rely on
  Streamlit's own Markdown rendering for inline code spans and bold text
  (e.g. `` `PROFESSORVGC_CHAOS_DATA_PATH` ``); replacing them with hand-built
  HTML would mean manually reimplementing that formatting and re-escaping
  every interpolated value (Pokémon species names, etc.) with no
  proportionate payoff. Left as native Streamlit alerts, which already
  pick up sensible theme-driven coloring from the new light base theme.

### Consequences
- Zero changes to any adapter/service/domain file — this is presentation
  only (`src/ui/app.py`, `.streamlit/config.toml`). `pytest -q` (162
  passed, 1 skipped) and `mypy --strict src` (0 issues) both unaffected,
  matching this project's existing convention that the UI carries no
  pytest coverage of its own (verified instead via `streamlit.testing.v1.
  AppTest`, live rendering of every new `_*_html()` builder to check for
  malformed CSS/unresolved template braces, and a published Artifact
  preview of the actual extracted CSS applied to representative content,
  for visual sign-off neither pytest nor `AppTest` can give).
- The page's overall look flips from dark teal to a light sky-blue theme —
  a real, visible identity change, done deliberately per the user's
  request to reuse the prototype's actual design rather than adapt it to
  the previous dark palette.

## ADR-027 — Semantic retrieval over official Smogon analysis prose (RAG, scoped correctly)

**Status:** Accepted · `feat/semantic-strategy-retrieval`

### Context
Direct question, in two parts: (1) does this app's conversation memory need
to become RAG-based instead of the current "replay the full history every
turn" design; (2) if not there, where — if anywhere — would retrieval
actually earn its keep in this project.

On (1): conversation memory here is one short thread about ONE battle —
at most a few dozen short messages, comfortably inside any modern LLM's
context window. RAG solves a different problem (a large, mostly-irrelevant
corpus that doesn't fit in context); reaching for it on a bounded,
single-topic thread would be solving a scale problem this project doesn't
have, and reads as reaching for a trendy technique over engineering
judgment. **Decision: conversation memory stays exactly as it is** (`src/
adapters/memory/conversation_memory.py`, unchanged) — no code in this ADR
touches it.

On (2): `SmogonDexAdapter.get_strategy()` (the official-Smogon strategy
source) had a real, previously-undiagnosed gap. `@pkmn/smogon`'s
`analyses()` call returns EVERY format Smogon has published analysis for a
species, each with its own `overview`/`comments`, and — per `node_calc/
src/smogonDex.js`'s own `mapAnalysis()`, already being returned over IPC —
a `description` per individually named SET. `get_strategy()` only ever read
`analyses[0]` ("newest/most relevant format first", a fixed heuristic) and
only that entry's `overview`/`comments`, never any set's own `description`,
never any other format. A question like "how does it handle Trick Room" got
whatever the first format's general overview happened to say, not the
passage that actually discusses that. This IS the right-shaped problem for
retrieval: multiple candidate passages of real prose, ranking by relevance
to the actual question, already sitting unread in an existing API response.

### Decision
- **`StrategyKnowledgeProvider.get_strategy`** gains an optional `question:
  str | None = None` parameter (domain port, `src/domain/interfaces.py`).
  Every existing implementer (`ChaosStrategyAdapter`, `SmogonDexAdapter`,
  `CompositeStrategyProvider`) accepts and either ignores it (Chaos has no
  free-text to rank) or forwards it. `matchup_evaluator.collect_strategies`
  and both orchestrators (`analysis_service.py`/`langchain_orchestrator.py`)
  thread `request.question` through. Never changes a strategy's STRUCTURED
  fields (`common_sets`/`archetypes`) — only ever narrows which prose becomes
  `overview`; the deterministic/probabilistic separation (CLAUDE.md §2.1)
  stays intact, retrieval only touches the narrative layer.
- **New `EmbeddingProvider` port** (`src/domain/interfaces.py`) + two BYOK
  adapters, `OpenAIEmbeddingProvider`/`GeminiEmbeddingProvider` (`src/
  adapters/llm/*_embedding_provider.py`), mirroring the existing chat
  provider adapters exactly (`text-embedding-3-small` / `models/text-
  embedding-004`, same key the user already configured for chat — no new
  credential to manage).
- **New `SemanticStrategyRetriever`** (`src/adapters/smogon/
  semantic_strategy_retriever.py`), a `StrategyKnowledgeProvider` decorator
  around `SmogonDexAdapter`: chunks every analysis's overview+comments AND
  every set's own description (via a new `SmogonDexAdapter.
  get_analyses_raw()`), embeds each chunk plus the question, ranks by cosine
  similarity, and builds `overview` from only the top-k passages (default 3),
  tagged with their real format/set provenance. `common_sets`/`archetypes`
  are aggregated across ALL formats' sets, not just the top-ranked one's —
  strictly broader than `SmogonDexAdapter.get_strategy()`'s own default
  (analysis `[0]` only) as a side benefit.
- **Deliberately NOT a vector database.** The corpus per species is a
  handful of short paragraphs, not a large document store — an in-memory
  `list[_Chunk]` plus a ~10-line pure-Python cosine similarity (`math`
  only, no numpy/faiss/pinecone/chroma) is the right-sized implementation.
  Pulling in a vector-database dependency for a dataset this small would be
  the same "solving a scale problem that doesn't exist" mistake identified
  in part (1), just in a place that superficially looks more RAG-shaped.
- **Cached per (species, metagame) inside the retriever**, and the retriever
  itself is cached per LLM-provider name inside `Container` (new `_semantic_dex`/
  `_semantic_retrievers`) — a session's chunk embeddings are computed once
  per species ever asked about, not once per follow-up question, since
  `Container.build_native_pipeline`/`build_langchain_pipeline` (and
  therefore a fresh `strategy()` call) run on every single `analyze()` — see
  `test_chunk_index_is_cached_across_questions_for_the_same_species`.
  Verified precisely: 1 batched embed call for N document chunks + 1 call
  per question asked, never N+1 per question.
- **Graceful degradation, twice over**: no `question` provided -> skips
  straight to `SmogonDexAdapter.get_strategy()` (nothing to rank against);
  any failure in the embedding path (missing key, network, quota, no
  indexable prose at all) -> the SAME fallback, never a new way for this
  optional enhancement to break the pipeline. `SmogonStrategy.retrieval_note`
  (new, informational-only field) records which path actually ran, for the
  UI's existing "Strategies" debug expander — deliberately excluded from
  what the LLM prompt sees (`build_explanation_context` now dumps strategies
  with `exclude={"retrieval_note"}`), so the explanation narrates the
  battle, never its own retrieval plumbing.
- **Opt-in**: `PROFESSORVGC_USE_SEMANTIC_STRATEGY` (default `false`),
  requires `PROFESSORVGC_USE_SMOGON_DEX=true` (nothing to retrieve over
  otherwise). `PROFESSORVGC_{OPENAI,GEMINI}_EMBEDDING_MODEL` and
  `PROFESSORVGC_SEMANTIC_STRATEGY_TOP_K` are tunable.

### Alternatives considered
- **Vector-search the conversation history too** (rejected — see Context):
  wrong-shaped problem for this project's actual conversation length.
- **A hosted vector database** (Pinecone/Chroma/Weaviate) for the Smogon
  passages (rejected): real infra + a new external dependency for a corpus
  that fits in a Python list; the in-memory approach costs nothing extra
  to deploy and is exactly as correct at this scale.
- **Re-embed on every question** (rejected): wasteful and slower for a
  multi-question conversation about the same Pokemon; per-retriever caching
  (scoped to the container, not per-request) removes the redundant work
  entirely for the common case without adding a persistence layer.

### Consequences
- No changes to `conversation_memory.py`, `ConversationMemory`, or anything
  the earlier discussion actually flagged as a real gap there (unbounded
  growth) — that remains open, tracked separately, not silently
  substituted by this ADR's unrelated retrieval work.
- New test coverage: `tests/test_semantic_strategy_retriever.py` (7 tests,
  a deterministic bag-of-words `FakeEmbeddingProvider` proving real ranking
  behavior — a passage that actually mentions "trick room" outranks one that
  doesn't, not just "the code runs"), `tests/test_embedding_providers.py`
  (2, constructor validation, no network — same convention as the untested-
  by-design `OpenAIProvider`/`GeminiProvider` chat adapters), `tests/
  test_container_semantic_strategy.py` (4, composition-root wiring:
  enabled/disabled/dex-off/cached-per-provider). `pytest -q`: 175 passed,
  1 skipped (was 162). `mypy --strict src`: 0 issues across 47 files (was
  44) — new files fully typed from the start, no retrofit needed.
- Real network/API verification isn't possible in this sandbox (the
  standing `CERTIFICATE_VERIFY_FAILED` limitation noted in earlier ADRs);
  the ranking LOGIC is verified precisely via the fake, but a live
  OpenAI/Gemini embedding call should be exercised once in the user's real
  deployment before relying on it.

## Cross-cutting notes

- **Test discipline.** Every ADR above shipped with new pytest coverage
  (`tests/test_bench_only_exclusion.py`, `tests/test_matchup_no_fabricated_moves.py`,
  `tests/test_turn_simulator_best_alternatives.py`, `tests/test_forme_caveat.py`,
  `tests/test_protect_block_detection.py`, `tests/test_calc_engine_gametype.py`,
  `tests/test_protect_reads.py`, `tests/test_calc_engine_mega_forme.py`,
  `tests/test_langchain_orchestrator.py`, `tests/test_forfeit_detection.py`,
  `tests/test_chaos_ev_backfill.py`, `tests/test_replay_viewer_parser.py`)
  and was additionally verified live against real replay JSON and, where
  relevant, the real `@smogon/calc` / `@pkmn/smogon` engines — not only the
  in-memory fakes (ADR-007 specifically required this, since its bug lived
  entirely in Node-side library configuration a fake cannot model; ADR-008
  likewise verified live against the exact reported replay; ADR-009, ADR-012
  and ADR-013 likewise, against the user's own reported repro each time;
  ADR-014 additionally used `streamlit.testing.v1.AppTest` to catch a
  session-state bug no unit test would have caught, and a published Artifact
  preview of the real generated HTML to get visual sign-off neither pytest
  nor `AppTest` can give). Suite grew from 66 (start of session) to 113
  passing.
- **No orchestration-backend divergence.** `AnalysisService` (native) and
  `LangChainAnalysisOrchestrator` share `MatchupEvaluator` and
  `TurnReplaySimulator` unchanged, so every fix above applies identically to
  both backends — a direct benefit of the pre-existing shared-core design
  called out in CLAUDE.md §3. **Exception: ADR-011** is LangChain-orchestrator-
  specific by nature (its bug was the LCEL chain bypassing the native
  orchestrator's already-correct `OpenAIProvider`/`GeminiProvider` error
  wrapping) — the native backend never needed this fix. **ADR-014 is
  UI-only** and touches neither orchestrator.
- **Known, accepted residual limitations** (unchanged from before this
  session except where noted, now more visible rather than newly
  introduced): default EVs/nature when a replay never reveals a spread;
  base-forme stats for any Pokémon in a battle form the CURRENTLY INSTALLED
  `@smogon/calc` version's dex doesn't (yet) recognize — narrowed by ADR-009
  from "the calc engine has no data for non-standard formes" (was never
  fully true) to "not yet published in the pinned dependency version",
  live-checked and honestly caveated rather than assumed; the Doubles
  spread-reduction is applied even on the rare turn where a spread move only
  has one legal live target (ADR-007).

---

## ADR-028 — Wire the dormant agentic tool-calling path into the LangChain explanation stage

**Status:** Accepted · `feat/agentic-explanation-followup`

### Context
`src/adapters/llm/langchain_tools.py` already wrapped `CalcEngineAdapter`,
`MetaStatsProvider` and `StrategyKnowledgeProvider` as three LangChain
`StructuredTool`s (`damage_calc`, `chaos_meta_stats`, `smogon_strategy`), with
a docstring stating the intent plainly: "so a LangChain agent
(`langchain.agents.create_agent`) can call them on demand for interactive
follow-up questions." A repo-wide search found this file referenced nowhere
else — not `Container`, not `LangChainAnalysisOrchestrator`, not a single
test. It was a fully-built, never-connected capability: the explanation
stage (2nd AI) received one precomputed JSON payload
(`build_explanation_context` — deterministic calc verdicts + turn-by-turn
checks + Protect reads + Chaos meta context + Smogon strategies + optional
improvement suggestions) and produced prose from it in a single completion,
with no way to reach back into any of those sources for a question that
payload didn't already cover (a hypothetical item/EV spread, a species not
in this game, a different rating tier).

### Decision
Wire `build_langchain_tools` into `LangChainAnalysisOrchestrator`'s
explanation stage, replacing the bare `chat_model` completion with a bounded
`langchain.agents.create_agent(model=chat_model, tools=[...], system_prompt=
...)` call — the exact API the dormant docstring already named, confirmed
directly against the installed `langchain>=1.0` (1.3.14) before writing any
code. Every design choice below keeps this an *additive* capability, never a
second source of truth:

- **The precomputed context is untouched and still sent first.** The agent's
  `system_prompt` is `explanation_system.txt` plus a new, narrow addendum
  (`explanation_agent_addendum.txt`) that explicitly tells the model: only
  call a tool for something the JSON context does NOT already contain; NEVER
  call one to re-derive or "confirm" a number already given (that would
  reintroduce exactly the double-computation ADR-007's anti-recompute rule
  exists to forbid); and always present a tool's result as a fresh/
  hypothetical figure, distinct from the real game's ground truth.
- **Every tool degrades instead of raising.** `langchain_tools.py`'s three
  functions previously let a domain exception (`CalcEngineError`/
  `ChaosDataError`/`StrategyKnowledgeError`) propagate straight into the
  agent loop. Rewrote each to return `{"ok": False, "error": str(exc)}` on
  failure and `{"ok": True, **result.model_dump()}` on success — the exact
  `{ok:false,error}` convention this project already uses at the Node IPC
  boundary (`node_ipc.py`/`calc_server.js`), now applied one layer up so a
  bad on-demand lookup (an unrecognized species/move) ends the tool call, not
  the whole `analyze()` turn.
- **Bounded, not open-ended.** `agent.invoke(..., config={"recursion_limit":
  self._agent_max_steps})`, default 10 LangGraph steps (roughly a handful of
  tool round-trips) — a runaway loop is a cost/latency risk this project has
  no reason to accept for what is, by design, a rare escape hatch.
- **A new typed result, `AgentToolInvocation`** (`tool`, `arguments`, `ok`,
  `summary`), and `AnalysisResult.agent_tool_calls: list[AgentToolInvocation]`
  — populated by walking the agent's returned LangGraph message trace
  (`AIMessage.tool_calls` matched to its `ToolMessage` by id), never guessed.
  Empty for the overwhelmingly common case where the agent never calls a
  tool, and always empty for the native `AnalysisService`, which has no
  agent loop at all.
- **UI alert.** Per explicit request: whenever `agent_tool_calls` is
  non-empty, `app.py` now shows an `st.info`/`st.warning` banner (warning if
  any call has `ok=False`) naming which tools ran and how many, plus an
  expander listing each call's arguments and result/error — so a user seeing
  a richer answer than the precomputed context alone would produce can tell
  it came from a live, on-demand lookup and not a silent extra number.
- **Scoped to the LangChain backend only**, deliberately. `langchain_tools.py`
  is LangChain-specific by construction (`StructuredTool`, `create_agent`);
  giving the native `AnalysisService` an equivalent would mean hand-rolling a
  second tool-calling loop against the raw OpenAI/Gemini SDKs — real,
  separate scope, not a two-line addition. This is the same shape of decision
  as ADR-011 leaving `LangChainLLMProvider` unused rather than forcing
  parity immediately: the two backends still guarantee identical GROUND
  TRUTH numbers (unchanged by this ADR), only one of them can now also fetch
  a NEW number on demand.

### Alternatives considered
- **A third, fixed "organizer" LLM call between the deterministic stages and
  the explanation stage**, instead of an agent loop. Considered and rejected
  after discussion: the actual goal was supporting genuine follow-up/
  counterfactual questions ("what if this held a different item?"), not
  restructuring the payload the final explanation already receives in full.
  A fixed extra call would also have reintroduced the exact anti-pattern
  ADR-008/ADR-010 already named and walked back — asking a model to do a
  job (curate/prioritize precomputed ground truth) a deterministic function
  can do more reliably — for no capability the agentic path doesn't already
  provide more directly.
- **Give the native `AnalysisService` a hand-rolled tool loop for parity.**
  Rejected for this change: real, separate scope (see Decision), and no
  report has asked for it yet; noted here as a reasonable future extension,
  not silently dropped.
- **Let a raised tool exception propagate and rely on `create_agent`'s own
  default error handling.** LangGraph's `ToolNode` does have a default
  error-to-`ToolMessage` fallback, but it produces an opaque generic string,
  not the structured `{"ok": False, "error": ...}` shape
  `AgentToolInvocation.ok` needs to parse deterministically — handling it
  explicitly in `langchain_tools.py` keeps "was this on-demand lookup
  trustworthy" a checkable fact, not a guess from string content.

### Consequences
- Verified live (this repo's own installed `langchain==1.3.14`): a scripted
  agent turn that calls `damage_calc` with a hypothetical item, receives the
  `{"ok": true, ...}` result, and answers from it — end to end through
  `LangChainAnalysisOrchestrator.analyze()` — produces exactly one
  `AgentToolInvocation(tool="damage_calc", ok=True, ...)`; a scripted failure
  (an unrecognized move) produces `ok=False` with the engine's own error
  text, and the turn still completes rather than raising past `analyze()`.
- `tests/test_langchain_orchestrator.py`'s existing fakes needed one change:
  `GenericFakeChatModel.bind_tools()` raises `NotImplementedError`
  unconditionally, and `create_agent` always calls it (even for a turn that
  never uses a tool) — a `_ToolCapableFakeChatModel(GenericFakeChatModel)`
  overriding `bind_tools` to a no-op fixes every existing test with no
  behavior change to what they assert.
- `AnalysisResult.agent_tool_calls` defaults to `[]` via Pydantic
  `default_factory`, so every other caller/test constructing an
  `AnalysisResult` without it is unaffected.

### Files touched
`src/domain/models.py` (`AgentToolInvocation`, `AnalysisResult.agent_tool_calls`),
`src/adapters/llm/langchain_tools.py` (`{ok,...}`/`{ok:false,error}` wrapping),
`src/adapters/llm/prompts/explanation_agent_addendum.txt` (new),
`src/services/langchain_orchestrator.py` (`_build_explanation_agent`,
`_agent_messages`, `_extract_tool_invocations`), `src/ui/app.py` (alert +
expander), `tests/test_langchain_orchestrator.py` (`_ToolCapableFakeChatModel`,
`_SelectivelyFailingCalcEngine`, three new tests).

---

## ADR-029 — Give the explanation model a clean remaining-HP number instead of a string to derive one from

**Status:** Accepted · follow-up to `scripts/faithfulness_benchmark`

### Context
The faithfulness mini-benchmark (see its own `README.md`) found the
explanation model's remaining `damage_range` errors were never a data
problem — every calc-engine figure it was checked against was independently
confirmed correct, including Chaos-derived EV/nature spreads (verified live:
`Container.chaos().build_match_context(...)` returns a real top usage
spread, e.g. Garchomp's Jolly 16 HP/256 Atk/256 Spe, and the resulting calc
`description` matches exactly). The remaining errors were narration
mistakes with perfectly correct data already sitting in context:

1. Reading a `damage_checks` entry's `actual_result` string ("ended at 60%
   HP" — REMAINING HP) and restating it as if it were the damage the hit
   DEALT (a different figure, `projected_min/max_percent`) — e.g. citing
   "60% damage" for a hit whose real `projected_max_percent` was ~40%.
2. Quoting the raw damage-points number embedded inside a `description`
   string (e.g. the "158" in `"158-188 (81 - 96.4%)"`) as if it were itself
   a percentage, instead of the parenthesized figure.

Both are citation/derivation mistakes, not missing-information mistakes —
the model had every correct number available; it sometimes combined or
mislabeled two adjacent-but-different figures while composing prose.

### Decision
Per this project's own established principle (ADR-004/008/010): push the
guarantee as far downstream into deterministic code as it will go; only
ask the LLM to faithfully report what's already there — and prompt-only
tightening alone is not reliably sufficient for a model failing an inline
derivation (ADR-008/010 already found this on live evidence, for a
different derivation task). Rather than only adding a stricter prompt rule,
remove the derivation step itself:

- New field `TurnDamageCheck.actual_hp_remaining_percent: float | None` —
  the exact same fact `actual_result`'s string already encodes (remaining
  HP after the hit; `0.0` on a faint; `None` for a Protect block, where no
  HP changed), now also available as a plain, separately-labeled number
  the model can cite verbatim instead of parsing a string or subtracting
  from 100 in its own head.
- `TurnReplaySimulator._actual_results()` already parsed this number out of
  the log's `->NN%` result fragment to build the string — it was simply
  being discarded once formatted. Extended to return `(text, float | None)`
  per species instead of just `text`, so both facts come from the exact
  same parse of `event.results` and can never drift out of sync with each
  other. A `faint` maps to `0.0` (not `None`) since "0% HP left" is exactly
  what a faint means. A `blocked (...)` entry maps to `None` — nothing hit
  that Pokemon this move, so there is no HP-remaining fact to report at all.
- `explanation_system.txt` gained two sentences immediately next to the
  existing `actual_result`/`damage_checks` explanation, naming both
  confusions above explicitly and forbidding computing one figure from the
  other — reinforcing, not replacing, the structural fix.

This is deliberately the smallest change that removes the derivation: no
new calc-engine call, no new parsing logic (the number was already being
parsed, just not kept), no change to `actual_result`'s existing string or
any other field, and — confirmed by grepping the whole repo before making
the change — exactly one constructor site (`turn_simulator.py::
_damage_checks`) and one caller of `_actual_results()` exist, so the
blast radius is fully contained to one file plus one new, optional,
default-`None` domain field.

### Alternatives considered
- **Track HP per Pokemon turn-by-turn to compute an independent "damage
  dealt" figure and cross-check it against the calc's projection.**
  Rejected: this is the exact scope ADR-008 already declined for the same
  reason ("requires the parser to also handle -heal/drain/recoil correctly
  to stay accurate — real new scope with real correctness risk") for a fact
  `projected_min/max_percent` already provides at the same trust level as
  every other number this project treats as ground truth. A second,
  independently-computed "actual damage" figure risks becoming a second,
  competing source of truth — not a fix for a citation mistake.
- **Prompt-only fix (add the clarification sentences, no new field).**
  Considered first, but ADR-008/010 already found, on live evidence for a
  different task, that tightening wording alone does not reliably stop a
  model from failing something it could also simply be handed the answer
  to. Since this project's whole guiding thread is not repeating that
  lesson, the field ships alongside the sentences, not instead of them.
- **Restructure the whole `turn_by_turn_checks` payload shape.** Rejected
  as disproportionate: the failure is narrowly two adjacent-figure
  confusions, not a shape problem — a full restructure would touch the
  UI's own rendering (`src/ui/app.py`) and every existing test for a fix
  one additive field and two prompt sentences already cover.

### Consequences
- Fully additive and backward compatible: `actual_hp_remaining_percent`
  defaults to `None`, no existing field, method signature, UI rendering,
  or test needed to change to keep working — verified: all 203 pre-existing
  tests pass unchanged, `mypy --strict` clean.
- Flows through to both orchestrators and the UI automatically via the
  existing `AnalysisResult.turn_checks[].damage_checks[]` DTO chain — no
  change needed in `analysis_service.py`, `langchain_orchestrator.py`, or
  the composition root.
- Residual, stated rather than assumed: this ADR ships the mechanism and
  three new unit tests confirming the field is populated correctly
  (damaging hit, faint, Protect block) — it does not re-run
  `scripts/faithfulness_benchmark` against a live LLM to confirm the
  citation-error rate actually drops, since that requires new LLM calls
  this change alone doesn't need. A follow-up benchmark run is the natural
  way to verify the effect; noted here as not yet done, not claimed as
  already proven.

### Files touched
`src/domain/models.py` (`TurnDamageCheck.actual_hp_remaining_percent`),
`src/services/turn_simulator.py` (`_actual_results`, `_parse_percent`,
`_damage_checks`), `src/adapters/llm/prompts/explanation_system.txt`,
`tests/test_turn_simulator.py` (3 new/extended tests).

## ADR-030 — One shared evidence stage, one tool core, ports for prompts (architecture debt pay-down)

**Status:** Accepted

### Context
An architecture review found structural debt that made the three
orchestration backends (native, LangChain, Google ADK) able to drift apart:

1. **P1** — the deterministic sequence (meta context → verdicts → per-turn
   checks → Protect reads → strategies → improvements → explanation context
   → memory → `AnalysisResult`) was copy-pasted into all three
   orchestrators. A new piece of evidence had to be added three times; the
   LangChain and ADK backends imported `build_explanation_context` from the
   native backend's module (a sibling dependency).
2. **P1** — `adk_tools.py` and `langchain_tools.py` reimplemented the same
   three agent tools.
3. **P2** — services imported adapters (`adapters.llm.prompts.load_prompt`,
   the tool builders, `langchain_provider.to_lc_messages`); the
   `SmogonSuggestionSource` port lived in `services`, not `domain`. The UI
   also imported two adapters directly (replay viewer parser, replay URL
   fetcher).
4. **P3** — a `_noop()` "placeholder anchor" contradicted the "no
   placeholder code" rule; only `StatSpread` was immutable; `ui/app.py` was
   ~1,700 lines and the Showdown parser was one ~580-line method.

### Decision
- **`GroundTruthAssembler`** (`src/services/ground_truth.py`) builds a typed,
  frozen **`AnalysisEvidence`** (domain model) once per turn. Shared helpers
  live next to it: `parse_replay`, `build_explanation_context`,
  `build_explanation_input`, `remember_turn`, `build_result`. Each
  orchestrator now owns only *how* it runs selection and explanation, and
  receives the assembler by constructor injection (composition, not a base
  class). A parity test (`tests/test_backend_parity.py`) asserts the three
  backends return identical evidence for the same input.
- **`EvidenceTools`** (`src/adapters/llm/evidence_tools.py`) is the single
  implementation of `damage_calc` / `chaos_meta_stats` / `smogon_strategy`,
  with Gemini-safe signatures (no defaults). `adk_tools.py` passes its bound
  methods through; `langchain_tools.py` wraps them as `StructuredTool`s.
  The container builds the tool list and injects it into the orchestrator.
- **New ports** in `domain/interfaces.py`: `PromptRepository` (implemented by
  `FilePromptRepository` over the existing `.txt` prompts) and the moved
  `SmogonSuggestionSource`. The LangChain orchestrator passes OpenAI-style
  role/content dicts (natively accepted by LangChain) instead of importing
  the adapter's message converter. The UI reaches the replay fetcher and the
  viewer parser through `Container.resolve_replay_text` /
  `Container.parse_replay_for_viewer`. After this change no module in
  `src/services` or `src/ui` imports `src/adapters` except the composition
  root.
- `Container._resolve_provider` replaces four copies of the provider
  normalization/validation block.
- **Value objects are frozen** (`PokemonSet`, `CalcRequest`, `DamageResult`,
  `SpeedComparison`, `MatchupVerdict`, `TurnCheck`, `ProtectRead`,
  `SelectionPlan`, `ChatMessage`, `FieldConditions`, ... and every new
  model). The parser builds rosters with a private mutable `_MonDraft` and
  freezes them at the end. `BattleEvent.kind` is a `Literal`.
  `GameState`/`BattleEvent` stay mutable: they are the aggregate and the
  record the parser builds incrementally.
- **Module splits:** the log protocol moved to
  `showdown_log_reader.py` (one handler per protocol command, dispatch
  table); the per-turn simulator was split into `battle_moment.py` (the
  battle state at one move) and `decision_review.py`; `ui/app.py` was split
  into `theme`, `landing`, `loading`, `battle_panel`, `results`, `audio`,
  `icons` (code moved verbatim by an AST script; `tests/test_ui_smoke.py`
  drives the real app through `streamlit.testing.AppTest`).
- `_noop()` was removed (nothing referenced it).

### Alternatives considered
- *Template-method base class for the orchestrators* — rejected in favour
  of composition: the backends differ in constructor shape and async model
  (ADK), and a base class would couple them more than one injected stage.
- *Moving the framework orchestrators to `src/adapters/orchestration/`* —
  would make their framework imports "legal", but they depend on services
  (the assembler, selection logic), which adapters may not import.

### Consequences
- Adding evidence means one edit in `GroundTruthAssembler`; parity is
  tested, not assumed.
- Orchestrator and selection-service constructors changed (they now take
  `evidence`, `prompts` and, for agents, `tools`); every construction site
  is the container or a test.
- `showdown_log_reader.py` was still long (~840 lines) because the protocol
  surface grew (see ADR-031); ADR-032 split it into a package by
  responsibility.

### Files touched
`src/services/{ground_truth,analysis_service,langchain_orchestrator,adk_orchestrator,selection_service,suggestion_service,container}.py`,
`src/adapters/llm/{evidence_tools,adk_tools,langchain_tools}.py`,
`src/adapters/llm/prompts/__init__.py`, `src/domain/{interfaces,models}.py`,
`src/ui/*.py`, tests (`test_backend_parity.py`, `test_evidence_tools.py`,
`test_ui_smoke.py`, updated constructors in the orchestrator tests).

---

## ADR-031 — Every per-move re-check uses the battle state at that move; decisions beyond "hardest hit"

**Status:** Accepted

### Context
A review by an experienced VGC player found the per-turn ground truth wrong
in ways a player would notice:

1. **Weather** was one value for the whole game (the last `-weather` line),
   so a weather war (Charizard-Mega-Y sun vs. rain) mis-calculated every
   earlier turn. Worse, verified live while fixing this: the value sent was
   the Showdown id (`SunnyDay`), which `@smogon/calc` silently ignores —
   weather had **never** changed a calc (Heat Wave: 21.9% plain, 21.9% with
   "SunnyDay", 32.8% with "Sun").
2. **Status** was whole-game: a burn from turn 6 lowered turn-1 physical
   damage, and cures were never removed.
3. **Terrain, Reflect, Light Screen, Aurora Veil, Helping Hand and Friend
   Guard** never reached the calc (each changes damage by 25–50%).
4. **Items** revealed or consumed in the log were ignored (always Chaos's top
   item), and KO chances assumed a full-HP target.
5. **"Best alternatives"** only compared the damage of already-seen moves
   into the same target — no Protect, switch, retarget or speed control.
6. **Mirror matches** collapsed: `index_sets` keyed sets by species.
7. **`_STATUS_MOVES`** was a hand-kept, incomplete list.

### Decision
- The parser (the only component that reads the raw log) keeps a running
  ledger of HP, status, held item, weather, terrain, screens and who is on
  the field, and stamps a frozen **`BattleSnapshot`** on every move event.
  It also records side-qualified **`TargetHit`**s per move and emits ordered
  timeline events for weather/terrain/screen/status/cure/item changes, so
  the explanation model can narrate a weather war or a consumed berry.
  Helping Hand is attached to the boosted move (`effects` "helping hand").
  Protocol ids are translated to in-game names (`Sun`, `Electric`, ...).
- `FieldConditions` keeps a turn-level summary (weather/terrain/screen
  windows, end-of-game statuses) for the timeline headers and the
  whole-game verdicts, which use the condition that covered most turns.
- **`MoveMoment`** (`battle_moment.py`) is the one view every per-move
  check reads: enriched sets with the status/item/stages at that move, a
  typed **`CalcField`** (weather, terrain, Trick Room, Tailwind, screens,
  Helping Hand, Friend Guard from the ally's confirmed or Chaos ability),
  and the defender's current HP (`CalcRequest.defender_hp_percent`). A
  revealed item applies from the start of the game (it was held all along);
  a consumed/removed one is "no item" and blocks the Chaos guess; a Tricked
  one applies from the swap.
- The Node engine builds the `Field` from that spec (weather/terrain name
  mapping, side flags) and sets `curHP`, so KO text reflects real HP.
- **Decision review** (`decision_review.py`): per move, `incoming_threats`
  (each opposing active's strongest confirmed attack into the actor at its
  real HP, `can_ko`, `moves_first`) and — only when a threat can KO —
  `decision_options`: Protect (a confirmed Protect-family move), switch (a
  brought, non-fainted, benched Pokemon and the most it would take), speed
  control (a confirmed Tailwind/Trick Room/speed drop/paralysis move that
  flips the order, verified with a second speed calc). `best_alternatives`
  now covers every opposing target (retarget). Engine calls are memoized
  per simulation.
- **Move data comes from the engine:** a `moveInfo` command (category and
  target from `@smogon/calc`; Protect-family and speed-control flags from
  `@pkmn/dex`, already a dependency) behind `CalcEngineAdapter.move_info`.
  `_STATUS_MOVES` was deleted. Unknown moves count as damaging so the
  engine itself rejects them.
- Sets are indexed by `(player, species)`; verdict and Protect-read side
  resolution prefer the side opposite the attacker.
- `explanation_system.txt` documents the new fields and forbids recommending
  a Protect/switch/speed-control play that is not in `decision_options`.

### Alternatives considered
- *Ordered state events replayed by the simulator* (no snapshot) — the
  events are emitted for the narrative anyway, but reconstructing HP from
  them would miss residual damage and duplicate the parser's bookkeeping.
  The snapshot keeps the parser as the single reader of the log.
- *Turn-level windows for weather* — cannot represent a mid-turn weather
  change, which is exactly the weather-war case.
- *A curated speed-control list* — replaced by `@pkmn/dex` move effects.

### Consequences
- Turn checks carry more data (threats/options); the decision review only
  adds options when a KO is possible, to avoid noise on safe turns.
- Tailwind and Trick Room still use turn windows (unchanged behaviour); a
  Tailwind set mid-turn counts for the whole turn.
- Switch options assume the switch-in takes the threat's strongest
  confirmed hit; they do not model the opponent re-targeting.
- Not yet re-measured with the live faithfulness benchmark (needs API
  calls); the deterministic parts are covered by tests, including Node
  integration tests against the real engine (`test_calc_engine_field.py`).

### Files touched
`src/adapters/parsers/{showdown_parser,showdown_log_reader}.py` (now the `showdown_log` package, ADR-032),
`src/services/{battle_moment,decision_review,turn_simulator,matchup_evaluator,battle_context}.py`,
`src/adapters/calc/smogon_calc_adapter.py`, `node_calc/src/calcEngine.js`,
`node_calc/calc_server.js`, `src/domain/models.py`,
`src/adapters/llm/prompts/explanation_system.txt`, `src/ui/{results,battle_panel}.py`,
tests (`test_battle_state_per_move.py`, `test_decision_review.py`,
`test_calc_engine_field.py`, updated `test_field_conditions.py`,
`test_boost_tracking.py`).

---

## ADR-032 — Split the Showdown log reader into a package by responsibility

**Status:** Accepted · follow-up to ADR-030/031

### Context
After ADR-031 the log reader (`showdown_log_reader.py`) was one ~840-line
class mixing five concerns: protocol vocabulary, roster identity, the
ordered timeline, per-Pokemon battle state (HP/status/items/field presence)
and field conditions, plus ~35 handler methods touching all of them.

### Decision
Replace it with the package `src/adapters/parsers/showdown_log/`, moving
code without changing behavior:

| Module | Responsibility |
|---|---|
| `protocol.py` | wire-format vocabulary and fragment parsing (pure functions) |
| `roster.py` | players, `MonDraft`, stable `(player, key)` identity |
| `timeline.py` | ordered events, current move, faints, `BattleOutcome` |
| `combatants.py` | HP, status, held items, field presence (+ their timeline events) |
| `field_ledger.py` | Tailwind, Trick Room, weather, terrain, screens and their windows |
| `state.py` | `ParseState` aggregate, per-move `BattleSnapshot`, final `GameState` |
| `handlers/` | one `HandlerGroup` per concern (flow, roster, actions, field, conditions) |
| `reader.py` | line splitting and dispatch (`read_log`) |

`dispatch_table` merges every group's routes and refuses a command handled
twice. `tests/test_showdown_log_package.py` pins the exact command set.

### Verification
Characterization against the pre-split reader: 43 inputs (40 real
`gen9championsvgc2026regmb` replays downloaded from replay.pokemonshowdown.com,
the synthetic decision-review logs and the bundled sample) produced
byte-identical `GameState.model_dump_json()` output; the full suite and
`mypy --strict` stayed green.

### Consequences
The largest module is now ~140 lines. Adding a protocol command means one
method in the matching handler group (or a new group registered in
`HANDLER_GROUPS`). The package keeps the anti-corruption rule: no protocol
string leaves it.

### Files touched
`src/adapters/parsers/showdown_log/**` (new), `src/adapters/parsers/showdown_log_reader.py`
(removed), `src/adapters/parsers/showdown_parser.py` (import),
`tests/test_showdown_log_package.py`.

---

## ADR-033 — Validate against real games: a log-grounded benchmark and an engine calibration

**Status:** Accepted

### Context
The faithfulness benchmark's headline (`damage_range`, A 92.0% vs B 12.6%)
was partially circular. A `damage_range` claim was "correct" when it matched
the pipeline's own projected range — the exact numbers Condition A had been
handed — so it measured *faithfulness to the evidence*, not *correctness*.
It also judged Condition B (raw log only) against Chaos-spread assumptions B
never saw, and every fixture was a hand-authored log whose HP values were
chosen by the author, not produced by a real game. A high score therefore
gave false confidence: it could not detect a projection that is itself wrong.

### Decision
Use the battle log as an external truth, read independently of the product:

- `observed_damage.py` reads `-damage` / `-heal` / `-crit` lines straight
  from the raw protocol (it imports nothing from `src/`, pinned by a test)
  and yields every direct hit with the target's HP before/after, flagging
  crits, multi-hit moves, spread hits and KOs (a KO is only a lower bound).
- `run_engine_calibration.py` (no LLM) compares every projected
  `TurnDamageCheck` range with the observed damage of that same hit.
- `run_log_grounded.py` scores both conditions' `damage_range` claims against
  the observed damage (`log_claims.py`), reports claims about hits that never
  happened as `not_in_log`, and cross-tabulates the old projection-based
  verdict against the log verdict for Condition A (`circularity_matrix`).
- `replay_corpus.py` downloads recent public replays into a git-ignored
  cache; three anonymized real replays (player names replaced, chat removed,
  nicknames replaced by species) are versioned as test fixtures.
- `--chaos local` lets tooling read the same `data/chaos/` dumps the
  migration script uploads (read-only), so calibration runs offline.

### Result — engine calibration (40 real `gen9championsvgc2026regmb` games, no LLM)
569 observed hits, 530 judged (25 crit/multi-hit excluded, 14 without a
projection). The projected range contained the real damage for **39.6% of
non-KO hits**; KOs were consistent with the projection 82.8% of the time;
misses were off by 9.6 percentage points on average (*corrected in ADR-034: 12.7pp; 9.6 averaged in the hits inside the range*) (median observed/
projected ratio 1.22: the engine under-projects more often than not). Causes
seen in the misses: unrevealed abilities that change typing or immunities
(Liquid Voice, Scrappy), offensive items and spreads that differ from the
single most-used Chaos spread, and 10 species with no Chaos coverage. Mega
formes are not the cause (all 23 seen resolve in the engine).

### Result — AI claims vs. real games (20 games, gpt-4o-mini, native)
`damage_range` claims consistent with the log: **A 110/155 (71.0%) vs B
96/173 (55.5%)**, Fisher odds ratio 1.96, two-sided p=0.0043; claims about
hits that never happened: A 4, B 14. Cross-tabulating Condition A's 159
claims, the old projection-based verdict agreed with the log on only 92 of
155 judged claims: 26 of the 98 it called correct were wrong or never
happened, and 38 of the 61 it called incorrect were actually right (the
model reported the real damage it read in the log).

### Consequences
- The grounding effect is real but about 2x, not the ~80x the circular
  metric suggested.
- The old n=30 result stays in the README but is labelled for what it is:
  faithfulness to the evidence. Correctness claims must cite the
  log-grounded numbers.
- The calibration gap is a product finding, not a benchmark artifact:
  projected damage is a baseline under assumed sets, and the explanation
  must keep framing it that way. Inferring the opponent's likely set from the
  damage actually observed is the natural next step.

### Files touched
`scripts/faithfulness_benchmark/{observed_damage,engine_calibration,log_claims,replay_corpus,bench_container,run_engine_calibration,run_log_grounded}.py`,
`scripts/faithfulness_benchmark/{ground_truth,run}.py`, `tests/test_log_grounded_benchmark.py`,
`tests/fixtures/replays/*.json`, `.gitignore`.

---

## ADR-034 — Tolerance bands and confidence intervals instead of exact matches

**Status:** Accepted · refines ADR-033

### Context
ADR-033 judged a damage figure "correct" only within ±2pp of the reference
and reported bare point estimates. Two problems: (1) a projection is computed
under ONE assumed spread, while real Pokémon carry different EVs/natures, so
an exact match is the wrong bar; (2) a single rate over a few hundred claims
is only known to within several points, and LLM output varies from run to
run — a point estimate invites over-reading.

### Decision
- `ToleranceBand` (`scripts/faithfulness_benchmark/tolerance.py`): agreement
  within the reference widened by ±2pp (HP display rounding) and a relative
  ±5% (default) per bound for spread variance. Used by both the engine
  calibration and the claim verifier; every report prints its band.
- 95% Wilson intervals for every rate; the odds ratio's exact 95% interval
  next to Fisher's test.
- Sensitivity tables re-score the same data at 0/5/10/15%.
- EV/nature envelope (`ev_envelope.py`): each miss's exact calc request
  re-run at minimum and maximum investment → misses explained by spread alone.
- Saved runs are re-scored without LLM calls (`rescore_log_grounded.py`);
  runs are pooled only over **distinct** games (`--offset`), overlapping runs
  are refused.
- Fix: the "mean miss" averaged in the hits inside the range; it now covers
  misses only (9.6pp → 12.7pp).

### Result (revalidated on `master` with `@smogon/calc` 0.12)
- Engine, 40 games, ±2pp ±5%: projection contains the real damage for 47.9%
  (95% CI 42.7–53.2%) of non-KO hits; KOs reachable 83.3% (77.4–87.9%);
  69.6% (63.0–75.4%) of misses fit some other EV/nature spread. The calc
  upgrade changed no rate by more than 0.5pp.
- AI claims, 40 distinct games (two runs of 20), ±2pp ±5%: A 59.9%
  (55.0–64.7%) vs B 51.1% (46.0–56.1%), odds ratio 1.43 (1.06–1.93),
  p=0.016; significant at every tolerance from 0% (p=0.049) to 15%
  (p=0.0008). Each run of 20 games alone was NOT significant at ±5%
  (p=0.088 and p=0.10), and an earlier run on games 1–20 gave OR 1.86.

### Consequences
- The grounding advantage is real but modest (~9 points, OR ~1.4–1.7);
  conclusions need pooled runs over distinct games, reported with intervals.
- 30% of engine misses are not explained by EVs/natures — unrevealed
  abilities, items and Chaos coverage gaps remain the larger product issue.

### Files touched
`scripts/faithfulness_benchmark/{tolerance,ev_envelope,log_grounded_scoring,rescore_log_grounded,engine_calibration,log_claims,stats,replay_corpus,run_engine_calibration,run_log_grounded}.py`,
`tests/test_benchmark_tolerance_and_intervals.py`, benchmark `out/` reports, READMEs.

---

## ADR-035 — Regulation controller: one regulation's data and Pokemon per analysis

**Status:** Accepted

### Context
Pokemon Champions runs two VGC regulations at once (Reg M-B and Reg M-C, each
with a Bo3 variant), and their legal Pokemon differ: in the official September
2026 Smogon data, 31 Pokemon exist only in Reg M-C (Rillaboom, Salamence,
Baxcalibur, Garchomp-Mega-Z, ...) and 4 only in Reg M-B. A Reg M-C Pokemon must
never appear as part of a Reg M-B analysis. Auditing the data path found these
leaks:

1. `ChaosTierIndex.resolve_metagame` replaced an explicitly requested but
   unloaded format with **the newest** one — a Reg M-B game with no Reg M-B
   data loaded was analyzed with Reg M-C data.
2. The agent tools (`chaos_meta_stats`, `smogon_strategy`) passed no format at
   all, so they always read the newest regulation.
3. A pasted raw log lost its format (the `|tier|` line was ignored), and a Bo3
   format id never matched its regulation's data.
4. Nothing stopped the LLM from naming a Pokemon from another regulation out of
   its own memory.
5. The bundled `data/chaos/gen9championsvgc2026regmb-*.json` files contain
   **singles (BSS)** stats (`info.metagame = gen9championsbssregmb`), served as
   VGC data with no check.

### Decision
- **Controller:** `PROFESSORVGC_REGULATION=auto|mb|mc|<format id>` (+ a UI
  sidebar selector that overrides it per analysis). Domain: `Regulation`
  (format parsing, Bo3 → Bo1, labels), `RegulationScope` (per-analysis binding
  shared by the evidence stage and the agent tools), `RegulationRoster`.
- **Binding before any LLM call:** `GroundTruthAssembler.prepare` parses the
  replay and binds the scope; a pinned scope raises `RegulationMismatchError`
  for a replay of another regulation.
- **Data:** every source is queried with the bound regulation's Bo1 format; a
  requested format is never swapped for the newest; pinned analyses read Chaos
  through `StrictRegulationRepository` (no fallback at all); `auto` keeps the
  older-regulation fallback (never newer). Smogon dex calls were already
  exact-format only.
- **Integrity:** both repositories reject a tier whose `info.metagame` names
  another format (reported in the UI), and the Firestore writer refuses to
  upload one; the writer also stores a `species_index` per tier.
- **Legality:** `RegulationRoster` = species with data in the regulation's own
  tiers + species any regulation of the same game lists; a forme listed
  elsewhere (a Mega) must be listed here too. Evidence (threats, teammates,
  improvement suggestions) is filtered by it, the agent tools refuse illegal
  species, the prompt receives `regulation.legal_species`, and
  `RegulationGuard` scans the answer against the engine's species dictionary:
  one automatic correction, then `regulation_warnings` shown to the user.
- **Parser:** the log reader reads `|tier|` into the format id.
- **Fix found on the way:** `SmogonCalcAdapter` decoded Node's UTF-8 output with
  the Windows code page (any accented name killed the reader thread) and then
  blocked reading the stderr of a live process — now UTF-8, and it kills the
  process before draining stderr.

### Verification
15 tests (`tests/test_regulation_controller.py`) cover every leak path. On real
data (official Sept 2026 VGC tiers for Reg M-B and M-C, real replays, real
engine): 10 Reg M-B games pinned to M-B → 0 games with a Reg M-C-only Pokemon in
the evidence; 3 Reg M-C games pinned to M-B → 3 refused; `auto` on a Reg M-C
game binds Reg M-C; an answer naming Rillaboom and Garchomp-Mega-Z is flagged.

### Consequences
- The benchmark's earlier `--chaos local` runs (ADR-033/034) used the singles
  dumps described above; their engine-calibration numbers must be re-measured
  with real VGC data.
- A pinned regulation with no data loaded yields no usage data and an explicit
  "legality not verified" warning, rather than another regulation's data.

### Files touched
`src/domain/{regulation,interfaces,models,exceptions}.py`,
`src/adapters/chaos/{chaos_tier_index,chaos_repository,firestore_chaos_repository,chaos_adapter}.py`,
`src/adapters/llm/evidence_tools.py`, `src/adapters/calc/smogon_calc_adapter.py`,
`node_calc/{calc_server.js,src/calcEngine.js}`,
`src/adapters/parsers/showdown_log/{state.py,handlers/flow.py}`,
`src/services/{ground_truth,regulation_guard,analysis_service,langchain_orchestrator,adk_orchestrator,container}.py`,
`src/config.py`, `src/ui/{app,results}.py`, `src/adapters/llm/prompts/explanation_system.txt`,
`scripts/chaos_firestore_writer.py`, tests, docs.

---

### ADR-035 follow-up — engine calibration re-measured with official VGC data
`chaos_corpus.py` downloads the official Smogon tiers (integrity-checked) into
the git-ignored `data/chaos-cache/`; `--chaos <directory>` points the benchmark
at them. Same 40 games, ±2pp ±5%: projection contains the real damage for
**52.1% (95% CI 46.8–57.3%)** of non-KO hits (was 47.9% with the singles
dumps), KOs reachable 84.4% (78.6–88.8%), 68.6% (61.7–74.7%) of misses explained
by EV/nature variance, mean miss 12.0pp. The difference is within the
intervals: the singles data was wrong, but the dominant error source remains
unrevealed sets. The LLM-claim runs (ADR-034) used the singles data for
Condition A; they were re-run on 2026-10-20 with the official data and the
fixes of ADR-035 to ADR-042: A 61.2% vs B 52.2%, odds ratio 1.45 (1.08-1.94),
p = 0.013 (40 games, 2 runs of 20).

---

## ADR-036 — Per-visitor daily quota for the OpenAI provider

**Status:** Accepted

### Context
The Cloud Run deployment is public and has no per-user key field: every
analysis spends the operator's own provider keys. OpenAI is the expensive
one, so it needs a hard cap per visitor; Gemini stays uncapped (bounded only
by Cloud Run's instance ceiling).

### Decision
- **Rule:** `PROFESSORVGC_OPENAI_DAILY_ANALYSIS_LIMIT` analyses per visitor
  per UTC day (`0` = unlimited, the local default). One Analyze click = one
  analysis, however many model calls it makes. Over the limit the analysis is
  **refused** with `UsageLimitExceededError` before any pipeline is built — no
  silent fallback to another provider. The sidebar shows the analyses left.
- **Port + service:** `UsageQuotaStore` (domain) claims numbered slots of a
  bucket atomically; `UsageQuotaService` (services) owns limits, the UTC day
  and the bucket key. The Container builds the Firestore store only when a
  limit is set, so an unlimited setup never touches Firestore.
- **Storage:** one Firestore document per slot, `usage_quota/{bucket}_{n}`,
  written with `create()` (fails if it exists). That makes a claim atomic
  without a transaction — two tabs racing for the last slot cannot both win —
  and keeps the adapter trivially fakeable. Docs carry `expires_at` for an
  optional TTL policy.
- **Visitor:** the client IP — the right-most public `X-Forwarded-For` entry
  (the one Google's front end appends; entries to its left are
  client-supplied), else the socket peer, else the browser session. Stored
  only as an HMAC-SHA256 under `PROFESSORVGC_USAGE_QUOTA_SECRET` (required
  when a limit is set), never in clear.
- **Fail closed:** a Firestore error while checking the quota refuses the
  OpenAI analysis (`UsageQuotaError`) instead of letting it through unmetered.
- `build_firestore_client` moved to `src/adapters/firestore_client.py`,
  shared by the Chaos repository and the quota store.

### Consequences
- Visitors behind one NAT share a quota; a visitor who changes network gets a
  new one. Good enough to cap spend on a demo, not an authentication system.
- Each OpenAI analysis costs up to `limit` document writes; the sidebar reads
  the count once per session and provider.

### Files touched
`src/domain/{exceptions,interfaces}.py`, `src/services/{usage_quota,container}.py`,
`src/adapters/firestore_client.py`, `src/adapters/usage/firestore_usage_quota.py`,
`src/adapters/chaos/firestore_chaos_repository.py`, `src/config.py`,
`src/ui/app.py`, `tests/test_usage_quota.py`, `tests/test_ui_smoke.py`, docs.

---

## ADR-037 — One battle-log parser for the analysis and the battle panel

**Status:** Accepted (supersedes ADR-014)

### Context
ADR-014 kept a second, standalone parser (`replay_viewer_parser.py`, 395
lines) for the battle panel, so the panel could never regress the analysis.
It duplicated almost everything the analysis parser already tracks (HP,
status, formes, field, winner) and drifted: on 50 real replays it reset HP to
100% whenever Showdown wrote a colour-suffixed HP (`50/100g`), and it showed
protocol weather ids (`SunnyDay`) where the analysis uses in-game names.

### Decision
- `showdown_log` is the only parser. It also tracks what only the panel used
  (avatars, team-preview order, current forme, stat stages, Gravity/Magic
  Room/Wonder Room) and records a `TurnFrame` at every `|turn|` boundary.
- `read_replay(text)` builds the panel's `BattleReplay` from those frames and
  the field windows the parser already closes; `parse_replay_for_viewer`
  (input shapes) lives in `showdown_parser.py`. The panel models are unchanged.
- The panel is still fed by its own call and never by `AnalysisResult`, so a
  panel failure still cannot affect an answer.

### Verification
Old vs. new output on 50 cached real replays: identical rosters, avatars,
teams, winners, active slots, statuses, formes and stat stages. Remaining
differences, all intended: weather by in-game name; move lines carry the
analysis timeline's effects/results (a KO is on the move's line); a weather
that expired during a turn still shows on that turn; and 17 frames where the
old parser had reset HP to 100% on a colour-suffixed HP field.

### Consequences
One place to fix protocol bugs for both views (the colour-suffixed HP is
fixed next, for both). A bug in the shared parser can now reach the panel
and the analysis alike — covered by both test suites.

---

## ADR-038 — Field conditions: neutral whole-game verdicts, per-move Tailwind/Trick Room, rooms

**Status:** Accepted

### Context
An end-to-end check (real parser -> `TurnReplaySimulator` -> real `@smogon/calc`)
on a game with a weather war, a terrain replacement, expiries, a mid-turn
Tailwind and Gravity found that the per-move damage calcs already used the
weather and terrain of each move's own moment, but:

1. **Whole-game verdicts** (`MatchupEvaluator`) ran every matchup under the
   weather/terrain that lasted longest, Tailwind/Trick Room if they were ever
   set, and each Pokemon's status at the END of the game. Two Pokemon that
   only met in rain were judged in sun; a burn from the last turn halved a
   physical verdict for the whole game.
2. **Tailwind / Trick Room** came from turn windows, not from the move's
   snapshot: a move used before a mid-turn Tailwind was calculated (speed
   included) as if it were up.
3. The **timeline header** sent to the LLM listed every weather/terrain that
   touched a turn (`weather Sun; weather Rain`), reading as two at once, and
   did not mark an expiry.
4. **Gravity, Magic Room and Wonder Room** were tracked for the battle panel
   only; a Ground move into a Flying type under Gravity was projected at 0%.
5. **Protosynthesis / Quark Drive** never activated: `@smogon/calc` ignores
   them unless `boostedStat` is set (no such Pokemon is in the Reg M-B/M-C
   data today).

### Decision
- A whole-game verdict is a **neutral baseline**: empty `CalcField`, no status,
  no stages, full HP (held items still count). No single moment's state can
  represent a whole game; the real conditions of every move are in the
  per-move re-checks. The prompt and the UI say so. `FieldConditions` loses the
  helpers that only served the old behavior (`dominant_*`, `had_*`,
  `final_statuses`).
- `BattleSnapshot` carries `tailwind`, `trick_room` and `rooms`; `MoveMoment`
  reads them (turn windows remain the fallback without a snapshot).
- `CalcField` gains `gravity`, `magic_room`, `wonder_room`, sent to the
  engine's `Field`.
- The Node engine sets `boostedStat: 'auto'` for Protosynthesis/Quark Drive, so
  `@smogon/calc` checks Sun / Electric Terrain / Booster Energy itself.
- `FieldWindow.open_at_end` tells "still up when the log stopped" from an
  expiry; the header reads `weather Sun → Rain` and `(ended this turn)`.

### Consequences
Verdict numbers change wherever a game had weather, terrain, Tailwind, Trick
Room or a lasting status: they now describe the matchup on a clean field. The
engine-calibration benchmark compares per-move projections, which already used
each move's weather/terrain; Tailwind/Trick Room do not change damage, so its
numbers are unaffected except for games with Gravity, rooms or paradox
abilities.

---

## ADR-039 — Usage-data names (ids) reach the calc engine

**Status:** Accepted

### Context
Smogon's Chaos usage data names abilities, items and natures by **id**
(`lifeorb`, `scrappy`, `friendguard`, `jolly`); battle logs use display
names (`Life Orb`). `@smogon/calc` only matches display names and **silently
ignores** an unknown ability/item string. So every ability and item the
pipeline back-filled from usage data (an unrevealed set's most common item
and ability) was missing from every calc: per-move projections, better
alternatives, incoming threats and verdicts. Examples on the real engine:
Garchomp's Dragon Claw with a back-filled Life Orb 40.2–47.6% instead of
52.4–61.9%; Hisuian Decidueye's Close Combat into Froslass "0% (immune)"
instead of 137.9–162.8% (Scrappy). The Python side compared display names
too, so a back-filled Friend Guard or Choice Scarf was never recognized. No
test caught it because the bundled `sample_data` fixture uses display names,
unlike the real data.

### Decision
- The Node engine resolves every ability, item and nature through the
  `@smogon/calc` dex (`canonicalName`), accepting ids and display names
  alike; Chaos's `nothing` / `noability` mean none.
- A Mega / Primal forme always uses its own single ability (Gardevoir-Mega is
  Pixilate whatever the base revealed or usage data back-filled). Required
  here: with valid names, a back-filled base ability would otherwise start
  overriding the Mega's.
- Python compares abilities/items by id (`src/domain/names.to_id`): Friend
  Guard and the Choice Scarf speed label.
- Tests use the real id format (`tests/test_chaos_id_names.py`).

### Verification
Engine calibration, same 40 games and 549 judged hits, ±2pp ±5%: non-KO
53.2% -> 55.5%, KOs 86.5% -> 90.6%, misses outside any EV/nature spread
56 -> 32; paired, 29 misses fixed vs. 13 new (exact McNemar p = 0.020). The
new misses are hits where the most common item was not the one held (a
resist berry the log shows was not there); before, they matched only
because the item was dropped.

### Consequences
Projections now assume usage data's most common item and ability, as
intended: right more often, and visibly wrong when this Pokemon held
something else. Possible follow-up: rule out a back-filled item the log
contradicts (a resist berry that did not trigger on a super-effective hit).

---

## ADR-040 — Every calibration miss outside the EV/nature envelope, traced and fixed

**Status:** Accepted

### Context
After ADR-039, 32 of the engine-calibration misses lay outside any EV/nature
spread — something other than investment was wrong. Each was reproduced with
the exact calc request and the log lines around the hit.

### Findings and decisions
- **Benchmark:** the EV envelope used the first recorded request with the same
  attacker/defender/move/HP — often a better-alternative or threat calc made
  at another moment. It is now pinned to the projection's own request (by its
  result description). 9 of the 32 were spread variance after all.
- **Illusion** (Zoroark in 5 of 50 Reg M-B games): `unmask_illusions` rewrites
  the log before the handlers — a `|replace|` re-attributes everything since
  that slot's switch-in; the "same" Pokemon entering a second slot while on
  the field is the side's Illusion user (unless a later `|replace|` settles
  it). The switch event says "(disguised as X by Illusion)". The benchmark's
  independent log reader got its own equivalent rule.
- **Identity:** a nicknamed Pokemon switching back in as a Mega reused its
  roster entry only when the nickname was a species; nicknames now map to
  their roster key.
- **Forme timing:** `MonState.forme` stamps the appearance AT each move; a
  Mega it evolves into later, or Mimikyu-Busted while the Disguise holds, no
  longer apply earlier. `-transform` (Imposter) sets the target's species and
  ability. The engine models an intact Disguise (0 damage unless Mold Breaker).
- **Battle state the engine scales with:** `CalcRequest.attacker_hp_percent`
  (Eruption / Water Spout / Dragon Energy, Flail / Reversal, pinch abilities)
  and `attacker_allies_fainted` (Supreme Overlord; Last Respects' 50 + 50 per
  fainted ally, which `@smogon/calc` 0.12 does not implement — the power is
  shown in the description).
- **Usage data lookup:** a species missing from the top bracket is looked up
  in the same format's lower cutoffs (labelled "lower tier"; allowed when a
  regulation is pinned, it is the same regulation), and a Mega's own entry
  (Champions lists `X-Mega` apart) is preferred for its set. Ablation: without
  the Mega entry the non-KO rate is 55.5% instead of 57.7%.
- **Log contradicts a back-filled item:** a resist berry the calc applied must
  be eaten in the log; if not, the target never held it and the hit is
  re-projected without it.
- **Moves the engine cannot project:** Counter / Mirror Coat / Metal Burst /
  Comeuppance / Bide / Endeavor are refused (no projection) instead of "0%
  (immune)"; Super Fang / Ruination / Nature's Madness are computed exactly
  (half the target's current HP, type immunity respected).

### Verification
Same 40 games, ±2pp ±5%: non-KO 55.5% -> 57.7% (52.5–62.7%), KOs 90.6% ->
93.9% (89.7–96.5%), mean miss 11.5pp -> 8.9pp, misses outside any EV/nature
spread 32 -> 2; 554 hits judged (Illusion hits match again). On 90 real games
(Reg M-B and M-C) the invariant audit — nobody acts after fainting, no Pokemon
in two slots, at most 6 on a team and 4 brought, the panel shows every faint
— finds nothing. `tests/test_unexplained_misses.py` pins every cause.

### Consequences and open item
Projections now follow the Pokemon actually on the field at each move. The
two misses left are a Pokemon Champions mechanic (Mega Sol) and one
Heliolisk-into-Hydrapple hit. **Open:** `@smogon/calc` 0.12 implements
Champions' own damage rules as generation 0 (stat points instead of EVs),
while this project uses generation 9 rules with stat points converted to EVs.
Stats agree; Champions-only damage rules do not. Switching mechanics per
format is the next step.

---

## ADR-041 — Pokemon Champions games under Pokemon Champions rules

**Status:** Accepted

### Context
`@smogon/calc` 0.12 implements Pokemon Champions as **generation 0**
(`mechanics/champions.js`): stat points (0-32 per stat, one point = one stat
point at level 50) instead of EVs, no Terastallization or Dynamax, Mega Sol,
Aura Guard, its own Mold Breaker list. The project calculated every game —
Champions included — with one global `calc_gen = 9` (Scarlet/Violet rules),
converting usage data's stat points to EVs (x 8). Stats agreed through that
conversion; damage rules did not: Meganium-Mega's Mega Sol (moves act as in
sun, so sand's Rock Sp. Def boost does not apply) projected 45-54% where the
real game showed 74%. A generation of 0 would also have been swallowed by
`request.gen or self._gen` (Python) and `request.gen || 9` (Node).

### Decision
- `calc_generation(format_id, default)` (domain): Champions formats -> 0,
  anything else -> the configured `calc_gen`. The simulator, the verdicts
  (`MatchupEvaluator.for_format`) and the agent's damage tool derive it per
  game; every request carries it and nothing coerces 0 away.
- Spreads stay in the EV scale on the Python side (stat points x 8); the Node
  engine converts them back to stat points under generation 0 (capped at 32).
  Calc descriptions then show stat points, and the explanation prompt says so.
- A Pokemon or move missing from the Champions data (a regulation newer than
  the installed `@smogon/calc`) falls back to Scarlet/Violet rules for that
  calc, and the description says "[Scarlet/Violet rules: X not in the Pokemon
  Champions data]" rather than failing. Move effect flags come from `@pkmn/dex`
  generation 9 (it has no Champions generation).

### Verification
Ablation on the same games (±2pp ±5%): Reg M-B, 40 games, non-KO 57.7% ->
58.0%, misses outside any EV/nature spread 2 -> 1 (paired: 1 fixed — the Mega
Sol hit, now 67.8-81.4% — 0 new); Reg M-C, 40 games, identical (65.1%, 0 and
0). Coverage: the generation-0 data has every species, move, item and ability
seen in 90 real games and the official usage data. `tests/test_champions_mechanics.py`.

### Consequences
Each game is calculated under its own game's rules. The measured effect is
small because stats already agreed and Champions-only rules are rare in these
hits; it grows as Champions-specific mechanics do. When `@smogon/calc` lags a
new regulation, the fallback keeps projections flowing and labelled.

**Superseded by ADR-043:** the cross-game fallback above is no longer permitted.

---

## ADR-043 — Champions-only rules and an isolated best-of-three review

### Context
BO3 format ids already shared their regulation's BO1 usage data, but there was
no series-level analysis. The app still accepted foreign formats and set fields,
and the Champions engine could fall back to another game's rules. The product
now explicitly supports Champions regulations with Mega Evolution only.

### Decision
- Keep `AnalysisPipeline.analyze(AnalysisRequest)` as the BO1 contract. Add typed
  BO3 request/evidence/result models and a separate service composed over any
  of the three existing backends. The final synthesis uses the injected
  `LLMProvider` port and its own versioned prompt.
- Validate all supplied games before model calls: 1–3 ordered logs, one Champions
  regulation, the same named players, consistent declared team previews, no
  duplicate game and no game after two wins. One supplied game or an unknown
  final result is an incomplete series, never a guessed winner.
- Track player identity independently of side ids. Each game gets a fresh
  pipeline scope and a unique conversation session. Prior observed reveals are
  scouting context only; never copy HP, field, stages, moves or items into the
  later battle state. Changes of leads are observed facts; intent is not.
- Build the series score, leads, brought Pokemon and revelation history in
  deterministic code. Final synthesis reads typed per-game evidence and never
  generated per-game prose. Check its rules and regulation boundary too.
- Enforce the Champions boundary in input validation, structured Pokemon sets,
  external-knowledge filtering, agent tools and generated-answer validation.
  Correct a foreign-mechanic answer once, then refuse it. Remove the active
  foreign-mechanic set field and its Python/Node forwarding. Direct engine
  payloads reject unsupported mechanic fields, items, formes and moves.
- Remove ADR-041's cross-game fallback. Missing Champions engine support means
  an unavailable projection, not a calculation using another game's rules.
  Generation-9 dex metadata remains useful for move flags and strategy lookup;
  it cannot select the application's damage or speed rules.
- The UI defaults to BO1 and exposes BO3 explicitly, with separate result and
  stepper keys. A BO3 submission consumes one existing daily analysis slot,
  regardless of its internal per-game and synthesis calls, as ADR-036 defines.

### Alternatives considered
Concatenating logs would corrupt per-game state and chronology. Using shared
conversation history would allow future-game knowledge to justify earlier
decisions. Prompt-only mechanic restrictions would leave engine and tool bypasses.

### Consequences
BO1 retains its independent-game flow. Series identity requires named players;
team-only JSON cannot establish game order or outcomes. No inferred open-team-sheet
knowledge, hidden sets or series winner is claimed. Every supplied log must name
its regulation. Older benchmark figures remain historical: no new paid benchmark
was run for this feature, and changed engine coverage must be re-measured before
claiming updated accuracy.

### Files touched
`src/domain/{champions,series,models,exceptions,regulation}.py`, the shared evidence
stage, `services/{series_analysis,container}.py`, agent tools/prompts, Smogon and
calc adapters, Node calc/dex workers, UI mode/results/stepper, sample replay and
regression tests. Raw `data/chaos` dumps are unchanged.


---

## ADR-044 — BO3-only joint stat-point and nature inference

**Status:** Accepted (direct-damage core). **Date:** 2026-10-21.

### Context

ADR-043 isolated BO3 review but did not constrain hidden investment. Damage couples
attacker and defender hypotheses; solving only the defender against a Chaos guess
would turn a prior into a fact. Champions uses fixed IVs and native stat points.
The approved architecture and semantic methodology live in `docs/bo3-inference`.

### Decision

Add a supporting context invoked only by the BO3 service. Domain candidate families
preserve unmeasured legal completions and equivalent natures. Application search
joins eligible damage constraints across all involved Pokemon. Marginal ranges
are presentation summaries, never recombined into invented joint solutions.

Optional strict JSON sheets carry field source, visibility and availability.
Conflicting registrations fail before model calls. Explicit registered-team
continuity carries earlier joint constraints and original revealed traits, never
HP, boosts, weather, consumption or Mega ability state. Future/private revelations
cannot fill earlier unknowns. Without continuity, candidate spaces reset each game.

`CandidateProjectionPort` provides versioned rules and integer damage support via
an additive Node command over the existing Champions engine. The adapter alone
converts native points to legacy transport (*8). IVs are fixed at 31, per-stat
points capped at 32 and total budget at 66. See primary rule sources in the
methodology guide. No foreign-generation fallback is permitted; Mega Evolution
remains the only allowed special transformation.

Public HP uses integer witnesses compatible with rounding and candidate maximum
HP; exact mode requires actual HP denominators. KO damage is censored. Assignment,
projection, time and LRU cache bounds yield explicit bounded coverage. Partial or
unsupported search cannot prove uniqueness or eliminate unresolved regions.
Previously sound bounds survive budget exhaustion. Conflicts remain recorded with
last valid ranges. Historical projections declare sampled or exhaustive support.

Compact Dex metadata omits dynamic callbacks, so eligibility uses an explicit
constant-power direct-move allowlist, independently of the engine damage formula.
Unknown items/abilities and unmodeled state are exclusions. Speed, critical hits,
multi-hit inference, prior ranking and persistent sessions remain deferred.

### Alternatives considered

- Solving against most-used Chaos spreads: rejected because hidden attacker and
  defender hypotheses are correlated.
- Reusing BO1 percentage projections: insufficient integer support/max-HP semantics.
- Enumerating every full spread: replaced by lazy relevant-axis families with
  explicit legal completions and exhaustive/bounded coverage.

### Consequences and validation

All backends receive shared typed BO3 evidence. BO1 wiring and calculation
contracts stay independent. Incomplete information can leave results uninformative;
compatible ranges do not necessarily identify an exact spread. No probabilities,
held-out real-game accuracy or paid explanation benchmark are claimed.

Tests cover independent planted constraints, real-engine hidden-profile retention,
joint relationships, legal completions, exact/public HP, p1/p2 swaps, private/future
knowledge, runtime resets, registered continuity, contradictions, engine failure,
resource exhaustion, shared-series prompt isolation and existing BO1/backend parity.

### Files touched

`domain/bo3_inference`, `services/bo3_inference`, domain ports/series DTOs, teamsheet
and candidate-calc adapters, additive parser observation fields, candidate worker
commands, composition root, BO3 service/UI, prompts, documentation and tests.


### ADR-044 follow-up ? reproducible validation benches

Add `scripts/bo3_inference_benchmark` as offline evaluation tooling, without hooks
into production inference. A 17-case analytic oracle enumerates every attack /
defense pair independently of candidate generation and compares counts, extrema,
examples and uniqueness. A frozen 26-series corpus covers physical/special damage,
three hidden profiles, exact/rounded HP, low/middle/high rolls, side and nickname
invariance, and two resource-exhaustion controls. Evaluation truth remains separate
from submitted sheets. Per-case judgments, corpus hash, engine/rule versions,
latency and projection counts are archived under `docs/bo3-inference/validation`.

CI runs the corpus on Python 3.12 and fails on bad judgments or missing engine
infrastructure. Synthetic engine-generated observations demonstrate consistency,
not held-out accuracy. Marginal retention and truth-support probes are reported
separately; neither claims visibility into the solver's entire joint relation.
No independent recorded-game corpus or paid explanation benchmark is claimed.


---

## ADR-045 — Import a BO3 from one series/replay URL or a batch of links

**Status:** Accepted. **Date:** 2026-10-22.

### Context

Three independent replay fields require users to open each Showdown game. The
reported series room links all three games, while the two supplied replay URLs
were game 3 and game 2; blindly preserving paste order would corrupt chronology.
The official `server/room-battle-bestof.ts` emits numbered room links and per-game
`bestof`/`next` protocol metadata. Rooms are ephemeral and uploaded replays may be
unavailable independently. Repeated opponents can play multiple unrelated sets.

### Decision

Add immutable acquisition DTOs and a domain-owned `SeriesReplayGateway` port.
`ShowdownSeriesGateway` normalizes allowlisted Champions URLs, reads public room
protocol through a short-lived guest WebSocket connection, fetches uploaded replay
JSON and supplies bounded replay-search candidates. Container wires it to the
request-scoped `SeriesReplayImporter`; UI calls only the composition-root method.

The application accepts a room, any replay or a batch of URLs; it deduplicates,
verifies exact series identity, orders by explicit game numbers and validates
consistent series inputs. Search never accepts candidates merely because names
match. Missing games retain their slots and block ordinary analysis when they
leave a gap. Without series metadata, explicit manual inputs preserve paste order
with a warning. Failed imports preserve existing inputs; successful imports clear
the previous BO3 result. BO1 fetching remains independent.

The separate Import BO3 action performs no quota consumption, model calls, login,
chat or upload. Analyze BO3 remains the explicit action that incurs ordinary
analysis quota/calls. Live rooms can expire; any uploaded replay can seed archived
metadata/search discovery. If neither source is accessible, explain the limitation
and retain manual inputs rather than inventing identifiers or bypassing privacy.

Use existing requests plus an explicit `websockets>=15,<16` dependency. Bound host,
path, redirects, response/frame size, request time and discovery counts. The server
endpoint is the official client default. See `docs/bo3-import.md` for exact limits.

Live validation also found that the Champions guard rejected the official JSON's
human-readable `format` label, even when `formatid` was valid. Normalize that
label exactly as protocol tier labels are normalized; keep `formatid` strict and
continue rejecting foreign formats and mechanics.

### Alternatives considered

- Guess adjacent battle IDs: rejected; only explicit links/metadata identify games.
- Group by usernames or timestamps: rejected because the same players can rematch.
- Require a browser extension or session credentials: unnecessary for public room
  and replay evidence, and adds installation/authentication friction.
- Automatically upload each battle: requires player/session authority; excluded.

### Consequences and validation

One paste can populate all available published games, with an explicit review step.
Room expiry, unavailable uploads and bounded search remain visible limitations.
Tests cover real protocol shapes, reversed/duplicate input, expired-room fallback,
missing slots, mismatched series/ordinals, unrelated rematches, allowlisted URLs,
redirect/size/time limits, WebSocket closure, chat isolation, public JSON labels
and UI imports without paid pipelines. Live read-only validation recovered games
1/2/3 from the exact room reported by the user, with no model or Firestore access.

### Files touched

`domain/series_import.py`, domain gateway port, `adapters/showdown_series_gateway.py`,
`services/series_import.py`, Container, BO3 UI import view, Champions JSON format
validation, dependency declarations, documentation and acquisition/UI tests.


---

## ADR-046 — Retrieve public BO3 sheets and preserve useful local inference

**Status:** Accepted. **Date:** 2026-10-22.

### Context

The reported series contains `showteam` protocol exports with all twelve natures,
items, abilities and moves, but import populated only replay inputs. Inference
therefore treated public facts as unknown. A second issue marked Protect turns
and Grassy Surge as permanent unsupported state: field-start arguments were read
at the side-start position. Once eligible hits were restored, a full Cartesian
search across many hidden sets exhausted assignments without useful global output.

### Decision

Add a domain `ReplayTeamSheetParser` port and an adapter for pre-battle packed
public exports. Inject it into BO3 acquisition and inference. Preserve only fields
explicitly present; do not supply a default nature or treat redacted investments
as zero. Scope each sheet to its game, retain field provenance/audience, merge
manual private inputs using stable roster identities and reject contradictions.
Ignore spectator chat and late exports for earlier decisions. Known public items,
abilities and moves also appear in typed checkpoint summaries for the narrator.

The official server BO3 context uses a registered team across its games; matching
explicit room IDs permit continuity. Previews/names alone do not. Validate that
known public fields do not change within that registered context. Cosmetic gender
changes do not change registered investment. Import prefills sheets; direct BO3
analysis re-extracts them so the behavior does not depend on UI state.

Read field-start and side-start effects at their respective protocol positions.
Protect/Detect and related modeled blocking effects do not invalidate unrelated
later hits; blocked hits remain excluded. Modeled terrain and raw HP updates handle
passive recovery. Unmodeled effects continue to fail conservatively. Skip known
unsupported survival mechanics before spending candidate projection budget.

When a joint space exceeds the assignment limit, evaluate at most one affordable
local damage factor after each game, exhaustively. Its assignment cap is four times
the joint limit, at most 100,000, under the same projection/time budget. Cache only
completed proofs. Necessary marginal bounds may tighten a bounded joint result;
local examples never become global witnesses. Mark their basis and scope explicitly,
and do not claim uniqueness or global feasibility. Before-game checkpoints reuse
only earlier proofs. Default projections rise to 120,000, still capped by the
20-second deadline. Users can configure budgets; archived fixtures keep theirs.

### Alternatives considered

- Guess popular natures/sets: rejected; public declared facts and hidden search
  dimensions must remain distinct.
- Treat missing nature as unsupported: rejected; the legal nature space is known.
- Narrow from sampled Cartesian candidates: rejected because omitted regions may
  contain valid sets. Only completed local constraints justify additional bounds.
- Remove all runtime exclusions: rejected; unsupported mechanics remain explicit.

### Consequences and validation

The real public series now supplies all twelve known natures and eligible damage.
At least one investment range narrows while global coverage remains bounded. Full
hidden investment is unavailable, so this is not an accuracy/retention benchmark.
No paid explanation calls are used. Tests freeze the user-reported public series
in a dedicated series-fixture namespace and cover extraction, redaction, privacy,
chronology, conflicts, partial/global distinction, resource bounds, the real calc
worker and UI prefill without a paid pipeline. Synthetic analytic and engine
validation benches remain separate.

### Files touched

Public teamsheet adapter/port, BO3 import DTO/service/UI, inference declarations,
checkpoint summaries, bounded local solver, parser effect eligibility, composition
root, explanation prompts, regression fixtures/tests and documentation.


---

## ADR-047 — Remember verified public BO3 links across live-room expiry

**Status:** Accepted. **Date:** 2026-10-22.

### Context

The user-reported room genuinely expired, although its published game replays
remained available. The importer could recover from a game replay, but a room-only
input lost the already known mapping. Ephemeral room state is not durable series
storage, and guessing adjacent IDs or loading an example fixture is unacceptable.

### Decision

Add a domain `SeriesReplayIndex` port and a bounded atomic JSON adapter, wired only
in Container. After import, persist numbered references only for replays explicitly
marked public by current server metadata, with no password. Private/unclassified
references and battle payloads are not stored. The runtime index is ignored by Git.

If room discovery fails, reuse known references but download each replay anew and
verify exact series identity/ordinal. Deleted or newly private indexed games remain
missing. Indexed partial sets may seed forward-link/search discovery. Keep existing
room/replay validation and request budgets. Save failures produce a warning without
blocking imported games. Preserve the original room failure when no seed/index is
available. A previously unseen expired room still needs one uploaded game seed.

Use a 64-series / three-reference cap, a 512 KB read limit, versioned typed JSON,
shared-process locking and atomic file replacement. This is local filesystem
persistence, not cross-deployment or cloud persistence. No hardcoded series IDs or
production reads from test fixtures. Container uses `.cache/bo3-series/index.json`.

### Alternatives considered

- Continue relying only on live rooms: loses import UX after ordinary room expiry.
- Guess the first battle ID or group by usernames: cannot prove membership.
- Store private links or full logs: unnecessary for durable public discovery.
- Introduce a cloud database: not required for this local testing workflow.

### Consequences and validation

Known public series can be imported through the original room URL after restart,
subject to replay availability and local disk persistence. On another machine or
fresh deployment, import an uploaded game once. Tests cover restart/new instances,
fresh downloads, absent/malformed/unwritable indexes, bounded merging/eviction,
private/unclassified exclusion, deleted/newly private games and strict series/slot
checks. Live validation imported the user's supplied public game-3 URL, learned
three verified references, then successfully imported the expired room URL with
all three games and twelve declared natures. No paid model calls were used.


## ADR-048 - Intersect BO3 damage samples and expose the existing battlefield

**Status:** Accepted. **Date:** 2026-10-22.

### Context

A generated series review substituted standard 32/32 builds for unresolved hidden
investment and described native stat points using a legacy EV scale. The parser
also treated Encore, Perish Song counters and redirection as permanently unknown
damage state. The existing BO3 battlefield was buried below the series prose and
game review, so users could not readily discover the turn navigator.

### Decision

Keep inverse calculation in the deterministic application service behind
CandidateProjectionPort. Group observations using stable Pokemon identities and
measured axes; each legal assignment must explain every selected sample with its
own runtime state and integer roll/HP support. Prefer complete groups, then a
two-sample subset and individual factors under the existing shared budgets. Only
completed exhaustive factors narrow bounds. Report every sample ID used; never
claim global feasibility from a local proof or a subset. Preserve registered-team
continuity and decision-time knowledge boundaries.

Do not exclude direct damage merely because move choice was constrained by Encore,
a Perish counter exists, or redirection selected the observed target. The actual
hit target remains authoritative. Perish faints are not damage samples. Unknown
effects, Substitute, critical and multihit inference remain conservative.

Numerical investment is rendered from typed inference tables, with the latest
checkpoint expanded. The series narrator describes natures, uncertainty and
coaching without numerical builds. Add a narrow notation guard and one corrective
retry, then a typed error. It does not claim to validate all natural-language
facts, and per-game coaching retains its existing contract. No additional
LLM-driven arithmetic or unbounded calculator tool loop is introduced.

Reuse the BO1 battlefield component in BO3 columns before the narrative. Render
the navigator before computing the selected-turn highlight. Keep non-widget
per-game turn positions across game selection and clear them on a new analysis;
navigation never consumes another analysis slot. BO1 widgets remain independent.

### Alternatives considered

- Recommend popular 32/32 builds: unsupported by replay evidence.
- Search candidates through autonomous model tool calls: duplicates deterministic
  logic while making cost, bounds and reproducibility harder to enforce.
- Accept partial factor marginals as inferred bounds: unsound exclusion of
  unsearched assignments.
- Ignore all unsupported effects: may falsely exclude the actual hidden spread.

### Consequences and validation

Independent roll-support tests show two samples tightening Atk from 5-32 to 10-32
and Def to 0-22 without using the second game in the first checkpoint. Conflicting
samples produce an explicit conflict. Unregistered games remain separate. Other
tests cover known non-damage effects, unknown-effect exclusions, allocation-format
correction/failure and UI navigation without analysis calls or BO1 state changes.
The frozen offline corpus remains 26/26 series (78 games), plus 17/17 independent
oracle cases, retaining all planted outer-range truths with 31,945 projections.
No paid model calls or held-out real-game accuracy measurement is claimed.

### Files touched

Parser inference eligibility, local factor search, series narration contract and
prompt, BO3 UI, regression tests and inference methodology/semantics documentation.

### Real-series protocol follow-up

The user supplied room `game-bestof3-gen9championsvgc2026regmcbo3-2702605271`.
Its live room had expired. Public player search located three uploaded games;
their own metadata confirmed the exact room and game numbers. Importing an
uploaded seed learned the verified public references, and a new importer then
recovered all three games using the original expired-room URL.

Unlike synthetic examples, real `-singleturn` redirection uses `move: Rage Powder`
and `move: Follow Me`. Normalize that optional prefix before eligibility checks.
Throat Chop and Disable constrain move choice rather than observed direct-hit
damage, so they join Encore in the explicit non-damage-effect allowlist. Unknown
effects and Substitute remain excluded. Freeze the public battle protocol without
spectator chat as a separate real-series fixture. Regression tests verify all
twelve natures in each game, the 1-2 score, replay frames and damage eligibility
with the actual worker: 4, 5 and 2 samples instead of 1, 1 and 0.

The real investment remains hidden. Recovering eleven samples does not establish
an exact spread or an inference accuracy score; bounded search and supported
mechanics still limit the result. No model calls are needed for this validation.


### ADR-048 follow-up ? close the per-game legacy-investment narration gap

A user reported allocations up to 252 in a BO3 analysis. The candidate generator
already used a 32-point per-stat cap and 66-point total budget. However, the shared
explanation prompt still contained a legacy allocation example and an obsolete
cross-game fallback explanation. Only the series synthesis enforced numerical
investment-free prose, and that guard was conditional on inference being enabled.
Per-game explanations could therefore expose inconsistent investment units.

Remove the legacy example/fallback text. Centralize the bounded mechanics and BO3
allocation output guard in `ground_truth.explain_champions_only`; all backends use
it for BO3 game reviews, and the synthesis uses it even without inference. Request
one correction, then fail explicitly, sharing a single two-attempt budget for
mechanics and allocation errors. Typed tables remain the source of numerical
investment. Recognize explicit EV quantities and Portuguese stat notation.

Validate CandidateSummary ranges within 0-32. Do not sum marginal maxima: different
maxima may belong to incompatible joint assignments. Internal legacy calc transport
and BO1 evidence calculations are unchanged. Regression tests cover per-game BO3
versus BO1 policy, disabled inference, invalid bounds, valid marginal ranges and
Portuguese/EV notation. No paid explanation benchmark is run; the original full
analysis text is still needed to assess its other claims.


## ADR-049 — Roll-only inverse calculation and independent-component search

**Status:** Accepted. **Date:** 2026-10-24.

### Context

BO3 reverse damage inference already uses declared nature/items/abilities and the
Champions engine, but its candidate loop generated descriptions and KO analyses
that inference does not consume. Enumerating a Cartesian product also multiplied
independent hidden profiles which share no damage constraint.

### Decision

Add an internal `calcRolls` facade over the same calculation path, returning exact
integer rolls and bypassing KO/description/percentage work. Candidate projection
uses it; the full forward calculator's default API is unchanged. Do not duplicate
the damage formula or ask an LLM to deduce numbers.

Partition the observed profile graph into connected components. Every hit joins
its attacker and defender, regardless of side, game or role; known runtime field
conditions remain part of each calculation. Solve independent components under
a shared checkpoint assignment allowance and request-wide projection/time budget.
Preserve nature equivalences, profile completion rules and the 66-point per-mon
budget inside each component. Only multiply exhaustive counts and combine whole
compatible examples across disjoint components. Keep affordable local proofs
before broad searches so optimization does not erase previously available bounds.
Expose `search_components` on checkpoints; partial coverage never proves uniqueness.

### Alternatives considered

- More unconstrained `damage_calc` agent calls: cannot ensure causal evidence,
  completeness or budget discipline and would create backend-dependent search.
- Splitting every hit independently: unsound when one hidden profile participates
  in multiple hits; retain connected components instead.
- A second Python damage formula: rejected in favor of the existing engine.

### Consequences and validation

Native, ADK and LangChain consume the same deterministic inverse evidence; no
additional model calls or BO1 inference hooks. Ambiguity and unsupported mechanics
remain explicit. Independent controlled regressions compare 66 versus 1,089
assignments with identical results, and preserve 23 x 23 correlated solutions
using 2,178 evaluations instead of a 1,185,921-element space. Engine tests compare
roll-only and full integer support over declared natures/items and causal states.
These checks do not establish held-out inference accuracy or portable latency.


## ADR-050 — Preserve BO3 evidence when model investment prose cannot be validated

**Status:** Accepted. **Date:** 2026-10-25.

### Context

The shared BO3 allocation guard introduced in the ADR-048 follow-up correctly
rejected model-generated investment, but after one correction it raised a provider
error and aborted the whole series. This included correctly computed inference
and game evidence. At the same time, narrative context exposed legacy Chaos spread
values and full numeric inference examples, encouraging the model to restate the
very investment the narrative policy forbids. Some mechanical HP/speed quantities
could also be recognized as investment when an assumed-set paragraph was used.

Environment audit found unrelated conflicts in the global interpreter and a WSL
`.venv` configuration without a Windows executable. Neither explains this exact
error string, which originates in our output guard; a separate Windows environment
provides isolation without uninstalling shared packages or changing the WSL setup.

### Decision

Project a BO3-only coaching context which omits numeric investment fields and
allocation-bearing descriptive text, while preserving damage fields, declared
traits, causal state, provenance and coverage. Keep the full typed evidence and
numeric inference tables unchanged in result DTOs. BO1 context remains unchanged.

After at most two explanation attempts, repeated numerical allocations cause the
unsafe narrative to be replaced wholesale by an explicit deterministic notice.
The computed series/game evidence remains available and the rest of the BO3 flow
can complete. Do not silently salvage or certify parts of the rejected prose.
Record the omission reason without logging model text. Foreign mechanics still
fail closed after the same bounded correction, and real provider failures remain
typed errors. Mechanical HP damage and explicitly labeled actual/base speed are
not investment allocations.

### Consequences and validation

A model that ignores the output contract can reduce coaching detail, but cannot
turn an invented spread into a valid result or discard completed deterministic
analysis. The notice is transparent about the omitted narrative; it does not claim
model correctness or an exact hidden spread. No paid model benchmark was run.

Regression tests cover repeated allocations without series failure, disabled
inference, unchanged BO1 context, source immutability, numeric-table preservation,
legacy-prior exclusion, mechanical quantities, bounded calls, private-text-safe
logging and continued rejection of foreign mechanics. Full offline validation and
isolated-environment dependency checks are recorded in troubleshooting guidance.


## ADR-051 — Engine-derived ranges for all six BO3 attributes

**Status:** Accepted. **Date:** 2026-10-26.

### Context

A user interpreted narrated speed projections as accurately inferred attributes
and requested all six stats. Those values were ordinary assumed-set calculations,
not numerical observations from move order. A concrete counterexample is Modest
Mega Gengar: the installed Champions engine produces unboosted Speed 150-182 over
native investment 0-32, contradicting the quoted narrative's exact 200.

### Decision

Add `AttributeProjectionPort`, typed requests and attribute envelopes. The existing
Node Champions integration evaluates all six raw level-50 attributes across known
nature alternatives and necessary point bounds. Respect the 66-point budget for
each endpoint. Display conservative outer ranges separately from native point
ranges and effective battle values. Do not recombine marginal extrema into a
complete set or feed these derived values back as new observed constraints.

The BO3 coordinator enriches immutable checkpoints through a request-scoped cached
service: batches up to 64 and at most 512 unique profiles. Failure adds unsupported
attribute envelopes and preserves inference. Track attribute projections separately
from damage evaluations. Container wires the additional port only in BO3; BO1's
contracts and calculation path remain independent.

Base and observed Mega formes get separate envelopes. Only forms available before
a checkpoint are included; runtime fields, ability effects and items never modify
these raw card attributes. Existing damage observations retain their causal item,
ability and field semantics. Remove numeric assumed-set speed comparisons from
BO3 narrator context and instruct the narrator not to call them observed/inferred.

### Consequences and validation

Every supported roster member can show all six legal attribute ranges, even when
not all are narrowed by battle evidence. This does not infer six exact hidden
investments or add speed-order inference. Unknown natures and unsupported species
remain explicit, with no foreign-generation fallback.

Tests cover engine endpoints against native profiles, a fully declared 66-point
spread, remaining-budget caps, invalid inputs, request caching, engine failure,
source immutability, public Mega availability and six-column UI rendering. The
real 2702605271 fixture verifies the 150-182 Mega Gengar interval after transformation
and absence of that forme in the before-game checkpoint. No paid model evaluation
or held-out hidden-set accuracy is claimed.

## ADR-052: Prioritize complete inverse damage constraints across BO3 games

**Status:** Accepted (2026-10-26).

**Context:** The reported public BO3 could exhaust its 20-second budget without
finishing a local constraint. Parent and component searches could repeat local
work, and large joint searches competed with later games for the same budget.

**Decision:** Keep inverse inference deterministic over the existing calculator
port. Compute local factors inside independent components only, defer factors
estimated above 48,000 projections behind cheaper ones, and retain affordable
repeated-hit intersections. For known natures and an oversized component, cap
after-game joint sampling at 256 assignments and skip before-game sampling.
Reuse complete local proofs and preserve causal knowledge boundaries. Raise the
default request deadline to 60 seconds, retaining the 120,000 projection limit.
BO1 is unchanged; no LLM inference tool loop or alternate damage formula is added.

**Consequences:** A completed local constraint can reject correlated combinations
while leaving every marginal point interval at 0-32. Report ambiguity rather than
inventing a complete spread. Unsupported damage mechanics remain excluded. The
real public replay regression checks completed inverse work under default limits,
legal ranges and causal checkpoints, not hidden-set accuracy. Existing planted
and analytic tests cover actual narrowing, correlations and conflicting samples.

**Files:** Inference models, solver, local-factor scheduler, regression tests and
BO3 methodology documentation.

## ADR-053: Fail explicitly on ambiguous BO3 identity, HP and merged bounds

**Status:** Accepted (2026-10-30).

**Context:** Replay wrappers could evade duplicate detection by changing IDs or
ratings. Battle order was accepted without checking available protocol clocks.
Multi-target set-HP updates covered only the first combatant, copied abilities
could become original-set facts, and independently legal marginal bounds could
intersect into an impossible total investment.

**Decision:** Carry replay ID and the first protocol battle timestamp in the
parsed GameState. Check both IDs and semantic battle fingerprints, excluding
wrapper rating/ID, and reject decreasing known battle clocks. Missing clocks
remain an explicit ordering limitation; upload time is not battle chronology.
Update every combatant on a set-HP line. Keep copied abilities as runtime state
and record the copying source as original only for known copying abilities.
Qualify faint markers by player as well as species and turn.

Exclude inconsistent direct-hit HP denominators, increasing target HP and zero-HP
attackers from inverse constraints. Preserve ceiling-rounded public HP and censored
KO compatibility. Conflicting bound intersections, including minimum investment
over 66, retain previous valid ranges and discard incompatible joint examples.
Hypothetical advice gains explicit provenance and future-team-preparation scope;
the UI explains that 0-32 is unresolved and marginal bounds are not a full spread.

**Consequences:** Some malformed or unverifiable inputs are rejected or reported
as unsupported instead of producing false conflicts or fabricated precision.
Logs without clocks cannot prove chronological order. Unsupported mechanics stay
unsupported; these changes do not establish general LLM factual correctness or
real-world hidden-spread identification accuracy. Parser fixes also benefit BO1;
inverse logic and advisory scope remain BO3-specific.

**Validation:** Regression cases cover cross-format duplicates, battle clocks,
HP healing/residual transitions, two-target set-HP, item exchange/consumption,
boosts/screens/weather, copied abilities, mirror-species faints, total-budget
conflicts, censored KOs, percentage rounding and hypothetical advice provenance.


## ADR-054: Recover explicitly linked public finished games on replay HTTP 404

**Status:** Accepted (2026-10-30).

**Context:** A reported 2-0 series exposed two valid child battle links, but both
published replay URLs returned 404. Their public finished battle room logs were
still available. The importer previously discarded them and emitted a generic
upload error; the failure was availability, not a missing third game.

**Decision:** Prefer published replay JSON. On a typed HTTP 404 only, read the
explicit child battle room through the existing bounded guest WebSocket transport.
Require a recorded result and both player names, then apply the same Champions
format, official BO3 metadata and series validation. Never upload, log in, guess
IDs or silently fall back on authentication/server failures. Record acquisition
provenance and a source URL. Do not index recovered room logs as published public
replay references. Preserve per-game errors when no games can be imported.

**Consequences:** Completed 2-0 series can import two games while their public
rooms remain available. Unfinished games remain missing, and expired unpublished
rooms still require an uploaded replay. UI text explains import versus publication
and links recovered games to their actual public room source. No model calls or
analysis quota are used during acquisition.

**Validation:** Offline tests cover two-game completion, no guessed third game,
disconnected player metadata, unfinished/expired rooms, publication-index exclusion,
404 recovery and refusal to hide 401/403/500/503 failures. A read-only live check
of series 2707033960 recovered two games and the recorded 0-2 result.


## ADR-055: Admit modeled contextual hits and share the BO3 loading lifecycle

**Status:** Accepted (2026-10-30).

**Context:** A user report showed four eligible damage observations, 256 bounded
joint samples and two complete local constraints, with declaration-only marginal
ranges. This establishes that inference ran, not an identified original spread.
The inverse allowlist excluded some moves whose forward causal inputs were already
modeled. BO3 also used a different loading indicator from BO1.

**Decision:** Admit observed Weather Ball, Solar Beam, Last Respects and Stone Edge
hits through the existing engine; compare inverse witnesses against forward rolls
across weather and ally-faint conditions. Limit Last Respects to modeled bring-four
counts and exclude global weather-suppression abilities until represented. Preserve
critical/multi-hit exclusions and uncertainty; do not invent investments to fill a
declaration-only table. Explain that local constraints need not tighten marginals.

Reuse the monochrome BO1 overlay with task-specific BO3 captions and a shared
context manager that removes the placeholder in finally. Default BO1 behavior
remains compatible. Import remains read-only and never calls an analysis model.

**Validation:** Node comparisons cover four moves, five weather states and three
ally-faint counts, plus causal damage changes and unsupported counts/moves. UI tests
cover shared markup, escaping, import errors and cleanup on both success and failure.
No particular spread or use of these moves is asserted for an expired user replay.


## ADR-056: Report real BO3 stages using Pokemon terminology

**Status:** Accepted (2026-10-30).

**Context:** A fixed BO3 loading caption used "compatible investments" and did not
change with the actual stage. Timed caption rotation would not establish progress.

**Decision:** Add a framework-independent ProgressReporter callback port, injected
per analysis through Container into BO3 review and inference services. Emit stage
transitions before validation, per-game damage matching, stat-range calculation,
per-game review, summary generation/revision and final checks. The UI updates the
same monochrome Pokeball placeholder on each callback and clears it in finally.
Messages identify the game and total when appropriate. Disabled inference emits
no false spread-inference stage. Use stat points/stat spreads in visible captions
and coaching terminology. BO1 default behavior and inference mathematics remain
unchanged; service/domain layers never import Streamlit.

**Validation:** Tests assert callbacks precede actual engine/model operations,
distinguish both games, replace prior overlay captions, preserve cleanup and BO1
markup, and run the BO3 UI end to end without network or paid model calls.


## ADR-057: Bridge validated stat findings into coaching and computed commentary

**Status:** Accepted (2026-10-30).

**Context:** Broad numerical-prose protection also removed all native-point and
attribute bounds from the model context. Reviews could therefore repeat teamsheet
traits while failing to discuss actual stat constraints. A reported answer also
assigned a base-form ability to a Mega forme.

**Decision:** Derive immutable, typed findings from validated inference checkpoints:
declared versus constrained native bounds, unresolved stats, coverage and complete
spread status, plus separately unit-labeled unboosted attribute envelopes. Inject
these findings into per-game and series coaching contexts without restoring Chaos
spread priors or assumed-set Speed. Preserve causal checkpoint/game scope.

Keep the free-form numerical guard. Render an additional deterministic commentary
alongside each game and series answer, using only computed findings. Explain when
no original spread was identified and distinguish card stats from native training
points. Mega forme abilities come from the same installed calculator, never from
an assumed base ability or a hardcoded species lookup. Improve exclusion messages
with the actual unsupported mechanism/ability; do not silently enable those cases.

**Validation:** Tests cover context survival, raw-prior exclusion, unchanged source
DTOs, declaration-only uncertainty, native-range rendering, conflict caveats,
per-game scope and actual final-model input. UI integration checks both computed
commentaries; Node verifies Charizard-Mega-Y Drought versus unknown base ability.
No paid explanation-quality evaluation or hidden-set accuracy claim is made.

## ADR-058: Reverse damage constraints with active auras and measured narrowing

**Status:** Accepted (2026-10-31).

**Context:** Global Fairy Aura was excluded even though the Champions calculator
supports it. Affordable single-hit factors could consume each game's local-proof
slot before a cross-game factor could constrain shared stats. Displayed attribute
ranges did not quantify improvement over the declared-information baseline.

**Decision:** Resolve observed Mega abilities from the installed engine catalog,
including Floette-Eternal becoming Floette-Mega. Forward active Fairy/Dark Aura
as global event-time fields, including passive allies, without stacking the effect
twice. Remove the aura after its holder switches out. Refuse ambiguous multi-target
aura-holder KO timing and Aura Break, which the Champions backend does not model.
Enable additional direct/weight/terrain/previous-failure moves only through the
same native calculator and their explicit causal inputs; keep unsupported mechanics
excluded. Mega Evolution remains the only permitted special battle mechanic.

Prioritize affordable two-game factors sharing relevant stat axes for registered
teams, retaining causal checkpoints, proof caching and search caps. Unverified
continuity resets evidence. Incomplete searches never establish tighter bounds.

Store declaration-only baseline native bounds and natures separately from inferred
bounds. Project both through the same engine for each base/observed Mega form.
Report nested integer-interval reductions as `(initial_count-current_count) /
initial_count`, with inclusive endpoints. Show initial/current native points and
raw attribute ranges separately. Report zero when unchanged; suppress new reduction
claims on conflict. This measures outer-interval narrowing, never confidence,
joint candidate counts, hidden-set accuracy or a recommended complete spread.

**Validation:** A native planted Moonblast case tests passive Floette-Mega Aura,
switch removal, legal hidden SpD retention and actual narrowing. An independent
exhaustive arithmetic oracle proves two games narrow HP from 0-32 to 6-18 (60.6%)
while each alone leaves 0-32; unregistered teams do not share that proof. Native
Node tests compare contextual inverse rolls with forward rolls and verify aura
causality/no double stacking. Text tests distinguish native points from raw stats
and suppress percentage claims on contradictory evidence. No expired replay or
real hidden spread is reconstructed from summaries alone.

## ADR-059: Validate reverse damage by attack semantics across the Champions catalog

**Status:** Accepted (2026-10-31).

**Context:** An aura-specific fix did not resolve the broader limitation: a short
direct-move allowlist and category-only search axes excluded common attacks and
could not model alternate attacking/defending stats, HP or speed-dependent power.
Flattened multi-hit arrays cannot represent total observed damage.

**Decision:** Keep an explicit audited native-calculator eligibility policy and
classify the entire installed Champions move catalog. Publish a read-only offline
audit command, distinguishing catalog eligibility from runtime support and accuracy.
Each excluded damaging move identifies the missing causal input. Missing state
never becomes a neutral assumption or a generation fallback.

Extend typed move/observation metadata with offensive stat ownership, attack and
defense axes, fixed-damage independence, attacker HP, speed and category-dependent
axes. The solver enumerates those actual dimensions, including Wonder Room; no
damage formulas or species ability tables are duplicated in Python. Search budgets
and exhaustive-proof requirements remain unchanged.

Record criticals by side and target and forward them through both calculator ports;
a critical against one spread target must not affect its other targets. Add
HP-dependent, fixed-damage, alternate-stat and speed-power attacks. Full-HP Focus
Sash/Sturdy censor observed single-hit damage only when active, respecting partial
HP, item suppression and ability bypass. Block unmodeled item counters and reactive
abilities. Passive Cloud Nine/Air Lock suppress weather at event time. Exclude
ambiguous global/ally-effect-holder KOs during multi-target attacks.

For audited multi-hit moves, require the observed legal count and stable neutral
items/abilities. Compose independent per-hit native roll support, with a bounded
sumset, rejecting prefixes that KO before the final logged hit. Do not reuse the
BO1 flattened array as a total. Missing counts, critical mixtures, reactive states,
interleaved healing/residuals and unmodeled item interactions remain unresolved.
BO1 default forward behavior is preserved; critical input is optional and false
by default. Mega Evolution remains the only permitted special mechanic.

**Validation:** Whole-catalog classification, five contextual forward/inverse roll
comparisons for every eligible single-hit move, independent native per-hit sum
composition, early-KO/count guards, critical boost cancellation, item/ability
survival and native planted reverse searches across attack classes. Real saved
series regression now admits 26 eligible hits (7/11/8), including criticals and
Focus Sash targets, without asserting any original hidden spread is recovered.
The installed audit has 321 conditionally eligible damage moves out of 345; the
remaining 24 have explicit unsupported-input reasons. These are eligibility
counts, not held-out accuracy or complete replay-mechanic coverage.

## ADR-060: Show three real BO3 stages with game-specific calculator progress

**Status:** Accepted (2026-10-31).

**Context:** A generic damage-matching caption could remain visible through a long
search and did not distinguish calculator work from AI game review or synthesis.

**Decision:** Label real callbacks as stage 1/3 (replay and damage/stat validation),
stage 2/3 (AI review of each game) and stage 3/3 (series comparison and final checks).
Keep the current game and actual supplied-game count separate from the three stages.
During inference, show the attacker, move, target HP comparison and completed native
projection count; reuse the request-scoped reporter and throttle batch updates to
once a second. Cache hits do not increase the calculation count. Report checkpoint
coverage and completed constraints honestly, without a guessed ETA or percentage.

Keep a single real-stage caption continuously visible instead of cycling/fading it.
Allow long descriptions to wrap at responsive widths with higher contrast. Preserve
the monochrome Pokeball and finally-based cleanup on success or error. No UI import
enters calculation/application services and no model or calculation is added merely
to animate progress.

**Validation:** Tests verify callback ordering for all three stages and all three
games, actual completed-work counters, throttling/cache behavior, persistent escaped
captions, cleanup and the end-to-end BO3 Streamlit flow with isolated BO1 results.

## ADR-061: Bounded, deduplicated BO3 explanation contexts

**Status:** Accepted (2026-10-31).

**Context:** A reported three-game review exceeded a 128,000-token provider window
with 159,126 input tokens. The synthesis serialized full per-game DTOs, raw inverse
checkpoints and a second full set of interpreted findings. Per-game prompts also
pretty-printed this evidence. Most attribute-reduction entries were unchanged or
uninformative. These duplicates are useful in full UI/export data, not in every
model message. An offline structural reproduction over the saved reported replays
produced about 433,000 characters for the old synthesis payload.

**Decision:** Introduce a shared BO3-only explanation-context projection used by
all three backends through the existing common input builder, plus series synthesis.
Keep full evidence/result DTOs intact. Keep chronological battle text, move rows,
observed HP/damage, causal conditions, score, knowledge checkpoints, informative
native bounds, coverage and uncertainty. Do not summarize generated game answers
as if they were evidence.

Use compact JSON, explicit column headers for repeated turn/damage fields and
scoped shared-text references for repeated caveats. Null remains unknown. Replace
unchanged Pokemon findings only with backward references to an earlier supplied
checkpoint for the same identity. Omit duplicate raw candidate summaries, zero-gain
reduction details and theoretical uninformative attribute values; retain their
unresolved status and full calculated tables in results. Synthesis does not resend
metagame profiles, strategy texts and every alternative from each game review.
Optional omissions are declared; they never imply no alternatives exist.

Bound serialized context to 100,000 UTF-8 bytes and the rendered explanation body
to 110,000 bytes, reserving space for question/correction and leaving headroom for
the reported provider window. These are byte limits, not estimated token counts or
a guarantee for every model/tool-history configuration. If essential evidence still
exceeds the budget, raise a local typed error without cutting its chronology or
calling the explanation provider. BO1 serialization and model choice are unchanged.

**Validation:** Offline saved-three-replay regression uses native inference metadata,
deterministic fake forward projections and a recording fake LLM. Synthesis is below
85,000 bytes; each game message below 75,000 bytes. Tests verify all turn identities
and battle-result text, legal backward references, full result attributes, immutable
sources, idempotence, optional-omission markers, lossless caveat references and
UTF-8 limits. No paid model quality/faithfulness evaluation is claimed.


## ADR-062 — Certified marginal boundary search and grounded spread narration

**Date:** 2026-10-31. **Status:** Accepted.

**Problem:** A large joint search could finish one local factor and leave every
marginal unchanged. The explanation then substituted typical competitive sets for
known teamsheet facts, obscuring the difference between theoretical bounds and
inferred evidence.

**Decision:** For affordable known-nature factors, test marginal endpoints by
searching legal completions. A supported witness establishes endpoint feasibility;
an endpoint is excluded only after exhaustive rejection of all its completions.
Preserve certified exclusions on budget exhaustion and resume partial factors at
later causal checkpoints. Share per-game local budgets across components and
prioritize compatible cross-game factors. Small factors retain exhaustive joint
enumeration. Certified marginals never imply an enumerated joint family count or
an identified complete spread. Unsupported evaluations cannot exclude candidates.

Preserve declared nature, item and moves in compact interpreted findings. BO3
narration rejects ungrounded typical/maximized original-spread prose, retries once
and falls back safely. Explicitly label zero reduction as unchanged theoretical
bounds; separate partial exclusions from completed local constraints.

Rage Fist uses observed direct hits, including individual multi-hit damage events.
The Champions counter resets on switch (Showdown data/mods/champions/scripts.ts),
unlike the legacy generation mechanic. Missing history is unknown, never an
assumed counter. Residual damage does not increment it. The native calculator
receives this causal counter for both forward and inverse requests.

**Validation:** Independent exhaustive synthetic oracle checks exact marginal
endpoints, partial-budget soundness and resumed proofs. Parser/forward tests check
Rage Fist counters and Champions switch resets; native tests check damage power,
cap and missing-counter rejection. Saved public series tests cover all eligible
observations without claiming recovery of an original full spread. Unresolved
stats remain unresolved, including unobserved bench members.


**Recorded validation:** 770 Python tests and 32 Node tests passed; mypy checked
122 source files, Ruff F checks and Vulture passed. Offline benchmark: 26/26
synthetic series (78 games), 17/17 independent oracle cases, all planted truths
retained. A saved real three-game run admitted 29 cumulative damage observations;
game 1 retained its initial marginal ranges. Under the default timed budget the
final outer bounds narrowed Vivillon Def to 0?23 and Grimmsnarl SpD to 2?32 native
points. These timed-run endpoints can vary with completed work; they establish
neither a full original spread nor measured real-world inference accuracy. No
paid model evaluation was performed.


## ADR-063 — Lossless BO3 evidence encoding before the context guard

**Date:** 2026-10-31. **Status:** Accepted.

**Context:** After inverse-search improvements, the saved three-game series with
native forward calculations and default inference generated approximately 89 KB
of synthesis input, close to the 100 KB application guard. The earlier regression
used fake forward projections and an almost-empty inference budget. Different
mechanical detail or more informative bounds could exceed that margin.

**Decision:** Keep the existing context/message byte caps. After normal semantic
projection and explicitly marked optional-advice reductions, use lossless encoding
before rejecting oversized evidence. Root-scoped dictionaries share repeated JSON
values and ordered field-name schemas for arrays of objects. Each table row stays
in its supplied position; every value can be reconstructed. Shared-value references
are acyclic and backward-only. Equal ordered keys are required for table rows, so
missing fields never become null. Nested references use the root dictionary while
game/checkpoint identities and existing scoped references retain their semantics.
Do not re-project an already compacted context or discard its table metadata.
Full result DTOs and BO1 serialization remain unchanged. Count partial constraints
in narrator diagnostics rather than repeating their raw identifiers.

**Alternatives:** Raising the guard only moves the failure toward the provider's
context window. Truncating turns or shortening the BO3 loses evidence. Additional
model summarization introduces cost and a new factual-faithfulness boundary; this
change uses deterministic serialization instead.

**Consequences:** Explanation prompts document dictionary/table expansion for all
backends. Truly oversized unique evidence still fails locally before an explanation
call; the error includes actual/allowed bytes and identifies an application context
limit instead of suggesting API quota exhaustion. This does not guarantee unlimited
replay lengths or every model window. No paid-model understanding evaluation is
claimed.

**Validation:** Independent decoder tests reconstruct all values, missing/null,
empty/zero/false, Unicode, chronological rows, player-side swaps and inferred bounds
from a >200 KB three-game fixture. The reported-series regression also uses the
native forward calculator and default inference with a stricter 80 KB test budget,
in addition to the original fake projection case. Oversized unique evidence and
message caps retain their fail-before-provider regressions.

**Files:** services/bo3_context_encoding.py, services/bo3_prompt_context.py,
explanation/series prompts and their offline regression tests.


**Recorded checks:** Full suite: 775 passed (two existing dependency warnings).
Final focused context suite, including nested-context rebasing: 13 passed. Mypy:
123 source files clean; Ruff F/I on changed Python files, repository F checks,
Vulture and whitespace checks passed. The synthetic 360-row three-game context
shrunk from 229,739 to 55,324 UTF-8 bytes with exact independent reconstruction.
No OpenAI/Gemini generation requests or paid faithfulness evaluation were made.


## ADR-064 — Analysis-local indexed BO3 damage evidence

**Date:** 2026-11-01. **Status:** Accepted.

**Context:** Flat accumulated observations already retained earlier games, but
local planning selected only one representative per game/dependency group. We need
exact, inspectable historical queries without conflating same-species Pokemon or
borrowing spreads from another player's team or analysis.

**Decision:** Introduce the domain SeriesEvidenceIndex, instantiated with a fresh
scope on each coordinator invocation and reset per game without registered-team
continuity. Only participant/registered-slot IDs identify combatants. Atomically
append eligible observations with duplicate/conflict checks and defensive snapshots.
Query by game/event cutoff, identity, attacker/defender role, move and actual stat
dependencies. Preserve every observation's full event-time calculator request.
Dependencies are a shared domain function also used by the solver, including
Wonder Room, alternate stat ownership, HP/category/speed-dependent damage.

Use indexed retrieval to plan same-dependency cross-game constraints, bounded to
four representatives per game, 48 exploratory pairs and eight three-game triples
per group. Preserve existing primary-pair and affordable-factor priorities before
exploratory pairs, so additional retrieval cannot simply crowd out baseline work.
Existing proof/projection caches remain per-analysis and all search budgets apply.
Retrieved evidence is not proof: only supported exhaustive rejections exclude
candidates, and partial search never establishes a complete original spread.

Store scoped query filters and matched observation IDs in evidence_retrievals for
result inspection and the BO3 diagnostic expander. Do not repeat raw query traces
in explanation inputs. No external storage, semantic/vector retrieval, model
memory, cross-analysis cache or new API request is introduced. BO1 is unchanged.

**Validation:** Exact query tests cover game/event cutoffs, same-species opposing
players, reused session labels, fresh instances, mutation isolation, atomic
conflicting duplicates, alternate stats, component boundaries and multi-game
pairs/triples. The independent cross-game damage oracle still narrows hidden HP
from 0?32 to 6?18 only with registered continuity; traces remain separated for
unregistered games. Offline benchmarks preserve all planted truths.


**Recorded checks:** Final full suite: 781 passed, with two existing dependency
warnings. Mypy: 126 source files clean; Ruff F checks, Vulture and whitespace
checks passed. Offline benchmark: 26/26 synthetic series (78 games), 17/17
independent oracle cases and all planted truths retained. The independent causal
cross-game test preserves HP bounds of 6?18 only for registered continuity.
Retrieval does not guarantee additional narrowing on every real replay or a
complete original spread. No paid explanation/embedding calls were made.


## ADR-065 — Verified BO3 claim catalog and structured narration boundary

**Date:** 2026-11-01. **Status:** Accepted.

**Problem:** Free-form coaching replaced computed partial bounds with generic set
lists, conflated base/Mega abilities, denied available information and implied an
unsupported unique winning decision. Prompt instructions alone did not enforce
completeness or factual values.

**Decision:** Build an immutable NarrativeClaimPlan from the validated after-game
checkpoint, separately for each game and the final series summary. Claims carry
stable IDs, registered participant/slot identity, kind, typed value and a source
checkpoint/field/basis. Bounds reference the calculated checkpoint field, never
arbitrary retrieved hits or query counts. The catalog is generated by code; model
output cannot create or edit a factual value. Reject foreign identity references,
future/different-checkpoint sources, malformed bound fields and non-native ranges.
Conflict checkpoints do not credit retained bounds as new findings.

The narrator returns a strict JSON draft with claim_ids and analysis. Validate
membership, duplicate IDs, required claims, schema and known conflicting prose.
Required claims include each Pokemon's unresolved/known spread status, informative
point bounds and observed forme abilities. Set-related questions also require
available nature/item/move facts. Free analysis is strategic interpretation; trait
lists, speculative standard sets, original numerical allocations, explicit base/
Mega ability contradictions and unproven unique-winning/forfeit causation are
rejected. One bounded correction is allowed. Persistent failure displays a
code-rendered factual explanation with coverage/limitations instead of invalid
model prose. Unsupported-rule attempts cannot survive this deterministic fallback.

Render every factual value from the approved catalog after validation. Store the
full catalog with per-game and series result DTOs for inspection. Explanation
inputs share the source checkpoint/identity scope and use lossless encoding earlier
above a 70 KB soft target, retaining the existing 100 KB context and 110 KB rendered
message hard caps. Do not repeat per-game catalogs in series synthesis. The shared
GroundTruthAssembler guard covers native, LangChain and ADK; BO1 and BO3 requests
without an available inference checkpoint retain their existing contracts.

**Limits:** The catalog validates checkpoint-derived facts, not a claim of complete
spread recovery. Free strategic prose has conservative deterministic checks and is
labeled interpretation; this is not a general semantic proof of every sentence,
nor a proof that one move uniquely caused a victory. Paid-model faithfulness and
format-compliance quality still require separate evaluation. No new paid model
stage, semantic judge, embedding call or permanent spread memory is introduced.

**Validation:** Domain/source/cutoff tests; valid draft and correction recovery;
unknown/duplicate IDs, omitted bounds/status, model-supplied values, wrong Mega
ability, common-set substitution, no-information denial and unique-win claims.
Native/LangChain/ADK fakes render identical approved facts. Saved three-game context
regression retains chronology under the stricter 80 KB test budget. Plain BO1 and
inference-disabled behavior remain covered separately.


**Recorded checks:** Final full suite: 796 passed (two existing dependency
warnings). Mypy checked 129 source files; Ruff F checks, changed-file import checks,
Vulture and whitespace checks passed. Structured-draft/source tests and the
three-backend parity regression passed. The saved three-game native damage/default
inference context case passed with the 80 KB test limit; no chronology or approved
claim values were truncated. Validation used fake generation models and the native
calculator, without paid explanation, embedding or semantic-judge requests.


## ADR-066 - Correct Champions HP witnesses and reserve search for later games

**Date:** 2026-11-04. **Status:** Accepted. Supersedes earlier ceil-display assumptions.

**Context:** Known-spread user testing showed little interval reduction and no
Floette bounds despite repeated appearances. The three real games reproduced
8/26/42 eligible observations and search exhaustion before game 3. One of those
42 hits disagreed with the supplied spreads. The inverse HP reader also discarded
two genuine direct hits adjacent to a 20/100y measurement.

**Decision:** Match the Champions public HP protocol: floor rather than ceil,
minimum one percent while alive, exact full HP at 100%, and zero only when fainted.
Preserve y/r at 20% and g/y at 50% as strict boundary qualifiers. Exact mode remains
exact. Apply the same semantics in native before-HP witness generation and Python
after-HP checks. Version the inference rules as v2-floor-hp and regenerate synthetic
percent fixtures from the corrected independent display renderer. Earlier results
require a fresh analysis; do not silently reuse their constraints.

Enforce per-game reservations in ProjectionBudget.project(), not merely local
factor planning: fallback enumeration must not consume all later games' allowance.
Allocate remaining projections/time across remaining games, retain certified bounds
when a local reservation expires, and keep the global caps. Cache reuse and existing
conservative proof rules remain. Report the per-game limit as incomplete work.

Save the public logs and user-provided spreads in separate fixture files. Only
public logs/declarations enter blind inference; known hidden points are used solely
for native damage calibration and checking retention in resulting bounds. Source:
https://raw.githubusercontent.com/smogon/pokemon-showdown/master/sim/pokemon.ts
(getHealth, Champions branch); the native species catalog matches the relevant
Showdown Mega species, so no guessed base-stat adjustment was applied.

**Validation:** All 44 direct damage observations now match the supplied profiles,
including 15 involving Floette; no observations are excluded in this saved series.
A held-out conditional oracle with other attributes fixed allows Floette SpA 27-32,
so even this stronger information does not uniquely establish 32. This conditional
result is not reported as the public inferred range. A second legal profile with
Floette Atk 5 / SpA 27 / SpD 2 / Spe 32 (other axes zero) also matches all 44
modeled direct hits while the other Pokemon retain their supplied values. This
is a counterexample to unique identification from these local damage constraints,
not a proof of full replay timeline feasibility. The default public search still
leaves Floette at 0-32; do not substitute the conditional oracle for public bounds.
Unit/native tests cover 100%,
minimum alive HP, boundary colors, censored KOs, resource reservations and blind
truth retention. The corrected independent cross-game HP case is 9-14, replacing
its historical ceil-based 6-18. Synthetic fixtures are regenerated explicitly.

Log static narrative-validation reasons on rejected attempts without raw generated
text, to distinguish explanation fallback from inference failures. No paid model
calls or persistent spread memory are introduced.


**Recorded checks (2026-11-10):** Full Python suite: 804 passed, with two existing
dependency warnings. The five held-out real-series tests also passed separately
with an independent after-HP oracle that checks the color qualifiers. Node: 33
passed. Strict mypy checked 129 source files; Ruff F, changed-file import ordering,
Vulture and whitespace checks passed. Regenerated synthetic testbench: 26/26 series
(78 games), plus 17/17 analytic oracle cases. These synthetic checks measure solver
consistency, not real-game spread recovery accuracy. No paid model calls were made.


**Expanded recorded-series testbench (2026-11-10):** Added 64 real-data
regressions and an offline JSON report runner, separate from the synthetic corpus.
Each of the 44 recorded direct hits is checked individually; controls exercise
side/nickname invariance, seven native causal effects, integer-HP continuity for
two consecutive attack pairs, healing/recoil/burn, Mega abilities, stage resets,
causal checkpoints and owner-scoped identity. Wrong-reference and unsupported
projection controls fail visibly. Missing native support remains unresolved,
never a certified rejection of a candidate.

The runner performs public inference before opening the held-out truth fixture.
Its 12,000-projection / 12,000-assignment work cap produces Gholdengo HP bounds
0-30, 2-30 and 4-30 after successive games, retaining the known 27 points.
Floette's public bounds remain 0-32. The separate conditional sweep, fixing
other known attributes, yields SpA 17-32 / 27-32 / 27-32. Reports include source
hashes, engine/rule provenance, per-hit witnesses, explicit unsupported results,
KO censoring, candidate exclusions and unresolved candidates. No paid models,
embeddings or permanent spread memory are involved. See bo3-inference README
section 24 and validation/real-series-2709311277.json for commands and caveats.


Expanded-suite checks: 868 Python tests passed (two existing dependency warnings).
Strict mypy passed for 130 files including the real-series runner. Ruff F checks,
new-file import ordering and whitespace checks passed. The recorded report passed
44/44 direct observations without exclusions; all checks were offline.


**Deterministic acceptance review (2026-11-10):** Report schema v2 adds named
coverage, nature, chronology/completeness, resource, truth-retention and certified
narrowing gates. Lost/duplicate/empty damage collections can no longer pass merely
because the remaining rows match. The independent HP oracle checks before and
after readings and rejects out-of-range integer HP. Twenty-three additional
regressions cover these gaps, repeatability and reference-load ordering: the
real-series matrix now has 87 cases. Full suite: 891 passed (two existing warnings);
Node: 33 passed; strict mypy: 130 files; Ruff F/import and whitespace checks passed.
The regenerated recorded report passes all 12 named gates and all 44 damage rows.
Manual app/model checks were not run. The reproducible test plan is documented in
docs/bo3-inference/TEST_PLAN.md, including the distinction between public bounds,
conditional validation and exact hidden-spread identification.


**Local gRPC trust correction (2026-11-10):** The local launcher previously set
GRPC_DEFAULT_SSL_ROOTS_FILE_PATH from its optional bundle before the application
could honor its configured CA. After a local inspection-root rotation, this
shadowed the valid application bundle and caused Firestore certificate failures.
Resolve inherited transport overrides first, then the application's inherited or
.env setting, then the optional local fallback, before loading SDKs. Python's
Windows trust-store integration remains separate from native gRPC trust. No TLS
verification, global environment, credentials or cloud data is modified.

Checks: seven launcher tests passed; full suite 893 passed with two existing
warnings; strict mypy and changed-file Ruff/import checks passed. A bounded,
read-only Firestore query succeeded with certificate verification enabled, and
the local Streamlit server was restarted on port 8502 with a healthy response.


## ADR-067 - Bound direct Gemini completion time across transient retries

**Date:** 2026-11-10. **Status:** Accepted.

**Context:** The BO3 final summary uses the direct provider even when per-game
reviews use ADK. That provider hard-coded a 30-second RPC deadline, independent
of the ADK agent's 240-second ceiling. A reported 504 surfaced without indicating
which BO3 stage failed. The error establishes a missed deadline, not its precise
remote cause. Google documents DEADLINE_EXCEEDED as an unfinished timed request:
https://ai.google.dev/gemini-api/docs/api-errors.

**Decision:** Configure direct calls with GEMINI_REQUEST_TIMEOUT_SECONDS (90 by
default) and GEMINI_TOTAL_TIMEOUT_SECONDS (180), both under the PROFESSORVGC_
prefix. Validate finite positive values before SDK calls. Each completion has one
monotonic budget, including retry delays and SDK request time. Clip each attempt
to the smaller of its configured timeout and remaining time. Keep at most three
attempts for the existing transient 500/503/504 classes and disable nested SDK
retries. Do not retry permanent request/auth errors or accept an already-late
response. Report model, attempts and configured budget on timeout; log static
metadata without prompt or remote exception payloads. BO3 failures identify the
game review or final series summary. Do not silently truncate chronology or
substitute invented analysis after a transport failure.

**Consequences:** More headroom for direct BO3 synthesis; no change to the ADK
agent ceiling, inference rules, context caps, model choice or maximum attempt
count. Each complete() call owns its budget; this is not a whole-series deadline.
Remote server deadlines may still expire. Failed analyses are not automatically
resumed or represented as completed coaching. The existing legacy Gemini SDK is
retained; migration is separate from this timeout correction.

**Validation:** Fake-clock tests cover shared deadlines (90s + 1s backoff + 89s),
short total budgets, rejected late responses, transient recovery, permanent-error
no-retry, invalid settings, factory wiring, metadata-only logs and stage labels.
No paid Gemini calls are used for these checks.


**Alternatives considered:** Raising only the ADK agent ceiling would leave the
direct synthesis RPC deadline unchanged. Unbounded retries and shortening the
recorded chronology were rejected. A legacy-SDK migration is a separate change.
**Files:** src/config.py, adapters/llm/gemini_provider.py, services/container.py,
services/series_analysis.py, .env.example and the Gemini/BO3 regression tests.
**Recorded checks:** 904 Python tests passed (two existing dependency warnings),
strict mypy passed for 129 source files, and Ruff F/import, Vulture and whitespace
checks passed. The restarted local app is healthy on port 8502. Provider behavior
was checked with mocks/fake clocks; no paid validation call was requested.


## ADR-068 - Exact per-hit tables with arc consistency; legacy search kept selectable

**Date:** 2026-11-10. **Status:** Accepted. Replaces ADR-062's endpoint search as the default.

**Context:** On the recorded 2709311277 series the ADR-062 search
enumerated whole joint products per endpoint, so its budget certified one hit per
game and narrowed one stat at the 12,000-projection benchmark cap (eleven in the
app). A user-reported Whimsicott HP lower bound equal to the true value (2) looked
suspicious. An independent brute-force oracle showed it is correct: Overheat is
1.5x STAB then 2x effective, so damage 106/107 (needed for 0/1 HP points) is never
produced while 108 is. It also showed that almost every bound rests on one hit.

**Decision:** Every eligible hit depends on at most three undeclared axes, so the
Node worker evaluates all 33^k combinations in one `candidateTable` call reusing
`project` ('1' agrees, '0' rejected or illegal, '?' unsupported and never
excluding). Rolls are memoized across the target's HP investment except where the
Champions mechanics read its HP (Multiscale full-HP flag, Hard Press, Pain Split,
fixed damage). Python intersects tables over identical axes, then applies arc
consistency plus the 66-point budget. Removed values are sound outer-bound
exclusions of that relaxation. Interior unsupported values are published as
`excluded_points`; a leave-one-out rerun publishes `single_observation_bounds`,
and the findings text names those hits. `CandidateTablePort` is optional: ports
without it, undeclared natures, more than three axes or `search="legacy"` keep the
ADR-062 search, moved unchanged to `services/bo3_inference/legacy/`.

**Alternatives considered:** Faster IPC alone (measured: the calculator, not the
pipe, dominated); monotonic band pruning (rounding creates holes, so pruning on
damage envelopes needs separate proofs); a numpy dependency in the domain
(Python `int` bitmasks propagate 44 tables in 0.03 s); deleting the legacy search
(kept so a regression can be compared directly, as requested).

**Consequences:** Same cap: 10/28/44 certified hits and 6/15/19 narrowed stats
after games 1-3, versus 1/1/1 and 1/1/1. Floette HP/Def narrow to 0-13/0-11; SpA
stays 0-32. Every true value stays inside every range and outside every excluded
value. Tables cost about 0.5-3 s per hit with load, so under the 60-second default
later hits can be skipped (explicitly reported, sound). The adapter caches up to
256 tables as pure engine results, not spread memory. Arc consistency can be
weaker than an exhaustive joint search when hits share some but not all axes; the
exhaustive enumeration still runs whenever its space fits. Bounds remain only as
trustworthy as the per-hit model: a single-observation bound is flagged, not hidden.
BO1 is unchanged.

**Found by the complete tables:** on the public 2702605271 series, three Mega Garchomp-Z
Earth Power hits in game 3 were impossible under every spread, producing a false
conflict. The attacker read 50%y, which is exactly half HP and needs an even
maximum; its HP points were not a variable, so zero points (odd maximum) rejected
every candidate for a reason unrelated to damage. `relevant_axes` now treats a
color-qualified attacker reading like an exact one (both algorithms). Those hits
have four axes and are skipped by tables; the series no longer conflicts.
Residual: an uncolored attacker reading is always representable only when its
maximum HP is at least 100, which holds for Champions level-50 species except a
few with very low base HP.

**Files:** node_calc/src/candidateSupport.js, node_calc/calc_server.js,
src/domain/bo3_inference/{models,session,candidate_space,dependencies}.py, domain/interfaces.py,
adapters/calc/candidate_projection.py, services/bo3_inference/{propagation,solver,
component_search}.py, services/bo3_inference/legacy/, ui/spread_summary.py,
scripts/bo3_real_series_benchmark.py, tests and docs/bo3-inference.


**Also fixed:** `candidateBatch` mapped `project` directly, so `Array.map` passed its
index and array into the new optional `rolls`/`build` parameters and every batch
projection failed; dispatch now passes only the request (Node regression test).
The prompt-context regression test's artificial limit rose from 80 KB to 90 KB:
more certified bounds reach `trusted_stat_spread_findings` (85,153 bytes on the
2702605271 series). The 100 KB production context and 110 KB message caps are unchanged.

**Recorded checks (2026-11-10):** Python 914 passed, 1 skipped (two existing
warnings); Node 40 passed; strict mypy 131 files; Ruff F and Vulture clean; CI green
on Python 3.10/3.12 (PR #78). Per-cell oracle tests compare tables with uncached
`project`; a deliberate mutation removing fixed damage from the HP-sensitive key
fails the Super Fang case. The adapter table cache cut the real-series module from
about 10 to 2.4 minutes.


## ADR-069 - Run isolated BO3 game reviews concurrently

**Date:** 2026-11-10. **Status:** Accepted.

**Context:** After inference, the BO3 service reviewed games one after another,
each through a fresh BO1 pipeline with its own request, session id and memory.
No review reads another game's generated answer: each receives only typed
evidence and its own inference checkpoints. Sequential calls therefore added
latency without adding information.

**Decision:** Build all game requests first, then review them in a thread pool
of `PROFESSORVGC_BO3_PARALLEL_REVIEWS` workers (default 3, range 1-3). Results keep
game order; each session is still cleared after its review; a failure keeps its
"BO3 game N review" label. Progress is emitted only from the calling thread
(Streamlit cannot be updated from workers): one message announces the parallel
stage. With 1 worker, the previous sequential loop and per-game messages remain.
The per-visitor quota is consumed once per BO3 analysis, before this stage, so it
is unaffected. ADK runs `asyncio.run` per call, and Node IPC and memory are locked.

**Alternatives considered:** asyncio across backends (the native and LangChain
paths are synchronous); starting game reviews while later games are still being
inferred (reviews need their checkpoints; gains would be small and ordering
riskier); parallelizing the series summary (it needs every review).

**Consequences:** Stage 2 takes roughly the longest single review instead of the
sum (not measured with a paid model). Three simultaneous model requests can hit a
provider rate limit; HTTP 429 is not retried, so the analysis fails with the game
named and operators can set the variable to 1. Shared Node calls are serialized by
their lock. Generated text, evidence and inference are unchanged.

**Files:** src/services/series_analysis.py, src/config.py, src/services/container.py,
.env.example, tests/test_bo3_parallel_reviews.py.


## ADR-070 - Measure BO3 game reviews before changing agent behavior

**Date:** 2026-11-11. **Status:** Accepted.

**Context:** An ADK + Gemini 3.5 Flash BO3 run took 20.8 s for inverse tables,
56.1 s for three game reviews already running in parallel, and 24.1 s for the
series summary. The review wall time did not reveal how much was model waiting,
tool use, selection, or deterministic evidence assembly. LangChain is an
alternative review backend and needs the same diagnostic coverage.

**Decision:** A review-local profiler records selection, evidence assembly and
explanation durations, model round trips, and tool calls with durations and
counts by tool name. ADK uses its model/tool callbacks; LangChain uses a
request-local callback handler. BO3 owns and clears the profiler separately for
each concurrent game. The result includes per-game and stage wall times, shown
in a diagnostic expander. No prompt, tool arguments, response text, player name
or hidden spread is recorded. BO1 has no active profiler. Existing agent step
limits and tool availability remain unchanged until a measured candidate passes
the fidelity benchmark.

**Validation:** Fake ADK and LangChain model/tool loops both report three model
round trips and one damage tool call without changing the returned answer.
Parallel review tests retain game order and memory isolation; static checks and
the full offline suite remain required. A paid real-provider comparison is a
separate measurement and is not inferred from fake-model timings.

**Measured follow-up:** On the recorded 3-game public BO3 with Gemini 3.5 Flash,
ADK used two model calls and zero tools per review; review wall time was 58.3 s.
LangChain initially used three model calls and zero tools per review, because
each explanation failed the BO3 JSON contract once; review wall time was 92.4 s.
The LangChain adapter had converted Gemini text-block content to Python's list
representation instead of extracting its text. Using `AIMessage.text` preserved
the JSON response. A repeat LangChain run used two model calls and zero tools
per review, with no narration fallback; review wall time was 63.8 s. These are
single-run observations with provider variance, not portable latency promises.
No ADK tool-loop budget was reduced, since no review called a tool in this run.

**Recorded checks (2026-11-10):** Python 917 passed, 1 skipped; strict mypy and
Ruff F/Vulture clean; CI green (PR #79). A `threading.Barrier(3)` test only passes
when the three reviews overlap; run with one worker it fails with
`BrokenBarrierError`.

**Interface validation (2026-11-11):** `src/ui/app.py` was driven through Streamlit
`AppTest` (BO3 mode, three replay links, the spread question, Analyze BO3) with the
real container, Node worker, Firestore and Gemini 3.5 Flash through ADK. Measured
critical path: inference 20.8 s (44/44 tables certified, no time cut), three
concurrent reviews 51.6/54.7/56.1 s, series synthesis 24.1 s, total 101.7 s
(about 110 s including rendering). Summing the measured reviews estimates about
207 s sequentially; that baseline was not run. No narrative correction attempt was
needed. Final findings equalled the deterministic run, and every held-out true
value stayed inside its range and outside the excluded values. The generated
strategic text matched the logs (game 1 Tailwind, game 2 Garchomp KO, game 3
Basculegion priority); "proved decisive" remains interpretation, not a proven cause.

Gaps found: the findings text lists only narrowed stats (unresolved ones appear in
the tables, not as explicit 0-32 lines); dependencies cite game and event, not the
move or attacker; Pokemon with interior exclusions but no narrowed interval
(Volcarona) do not show them. Environment issues, not code: the local Avast CA
bundle used for `REQUESTS_CA_BUNDLE` had expired (BO3 import fails; the configured
`combined-ca-bundle.pem` works with verification on), a Windows clock three hours
ahead made Google reject Firestore JWTs (`invalid_grant`), and a harness must call
`configure_trust` as `scripts/local_runtime.py` does or ADK TLS fails.

Next latency steps, by risk: instrument review internals (selection, explanation
agent calls, tools); run tables on several Node workers (inference about 21 s to
6-8 s on four cores, results identical); then consider fewer agent calls or the
native orchestrator for BO3 reviews only after a faithfulness benchmark. Starting
reviews before inference finishes would not shorten the path: game 3's review
needs the full inference.

## ADR-071 - Parallelize independent BO3 hit tables

**Date:** 2026-11-11. **Status:** Accepted.

**Context:** Review telemetry identifies explanation model waiting as the largest
per-game cost (roughly 28-45 s in the measured runs, with zero tool calls). Before
those reviews, 44 independent per-hit feasibility tables occupied about 21 s on
one Node worker. Each table is a pure result of a single Champions calculator
request. The series-level arc consistency and causal checkpoints depend on all
completed tables but not on their computation order.

**Decision:** Add an optional batch table port. The BO3 propagation service
collects distinct uncached requests at each checkpoint, checks the existing
deadline before admitting them, and associates returned results with their
original observation IDs. The calculator adapter evaluates up to four tables
concurrently on separate Node IPC workers and returns results in request order.
Its bounded engine-result cache and worker initialization are synchronized.
`PROFESSORVGC_BO3_TABLE_WORKERS` controls capacity from one to four; default
four, with one available for CPU-constrained deployments. Capacity one uses the
existing per-table deadline checks rather than queuing a whole batch.
The single-table port remains available to fakes and older adapters. BO1 and
the deterministic inference rules are unchanged.

**Alternatives considered:** Python threads over one IPC client serialize at
its request lock; increasing the model's speed cannot shorten deterministic
table work; changing table mathematics or search budgets risks unsound bounds.

**Consequences:** A cold, controlled local comparison on the same three public
replays took 21.47 s with one worker and 7.90 s with four workers: 13.57 s saved
(2.72x) in the deterministic inference stage. All six checkpoint signatures,
native-point bounds, exclusions, and projection counts matched exactly. This
measures the inference stage on one machine, not end-to-end provider latency.
Each analysis can launch four Node workers, increasing peak CPU and memory.
The explanation model remains the main latency source; a change to its calls
requires separate fidelity validation.

**Application measurement:** The same recorded BO3 with ADK and Gemini 3.5
Flash completed in 107.14 s: inference 7.71 s, three parallel reviews 56.86 s,
series synthesis 40.11 s. Each review still used two model calls and no tools.
The earlier ADK run took 122.7 s (inference 21.30, reviews 58.28, synthesis
40.61), but the provider timings vary between runs. The controlled local
inference comparison above is the evidence for the deterministic speedup.
The matching LangChain/Gemini run completed in 108.01 s (inference 7.88,
reviews 51.11, synthesis 46.65); it also used two model calls and zero tools
per game. The earlier LangChain run took 116.46 s (inference 20.79, reviews
63.79, synthesis 29.40). The summary time increased between these two runs,
showing why a single end-to-end model run cannot establish a stable speedup.

**Files:** src/domain/interfaces.py, src/services/bo3_inference/propagation.py,
src/adapters/calc/candidate_projection.py, src/adapters/node_ipc.py,
src/config.py, src/services/container.py, .env.example,
tests/test_parallel_candidate_tables.py.

## ADR-072 - Overlap BO3 series synthesis with game narration

**Date:** 2026-11-11. **Status:** Accepted.

**Context:** After parallelizing hit tables, the BO3 critical path is dominated
by model requests: three game explanations run concurrently, then the series
summary starts. The summary payload deliberately excludes generated game
answers and consumes typed game evidence. Waiting for the answers creates an
unnecessary serial dependency of roughly 30-40 seconds in measured runs.

**Decision:** The shared GroundTruthAssembler publishes an immutable
AnalysisEvidence when it completes, through a request-scoped observer. BO3
registers one observer per isolated review. Once all supplied games publish,
the coordinator builds the same ordered series evidence payload and starts the
summary while per-game explanations continue. It still awaits all reviews
before returning the final result. A pipeline that does not publish evidence
uses the former sequential summary path. BO1 has no observer. No model call,
damage calculation, game narration input or inference rule is removed.
Summary input excludes regulation warnings and the review backend name; neither
is game evidence. An exact-payload test compares overlapped and sequential
summary inputs. `PROFESSORVGC_BO3_OVERLAP_SYNTHESIS=false`
restores the former dependency if a provider cannot handle the extra concurrent
model request. Review wall time is measured from its own completions, separately
from summary time.

**Alternatives considered:** Removing the selection model or replacing game
explanations with templates changes coaching behavior and needs a separate
fidelity study; reducing prompt evidence risks losing causal or stat citations;
changing models would alter quality and provider requirements.

**Consequences:** Peak model concurrency can rise from three to four requests,
so a rate-limited provider may need the opt-out. The final UI result still
contains all game reviews and the checked series answer. The observer carries
no cross-series memory and is reset at the end of each review. A barrier test
proves the summary starts while all three game narratives are still pending.
If a game explanation later fails, a summary request may already have been
made; the overall analysis still fails rather than returning a partial result.
End-to-end provider latency must be measured separately because concurrent
requests may contend for provider capacity.

**Measured ADK run:** On the recorded three-game BO3 with Gemini 3.5 Flash,
wall time was 88.56 s: inference 19.73 s, reviews wall 65.58 s, series summary
26.23 s. The summary overlapped the reviews; summing these stage durations
would count roughly 23 s twice. Every game still used two model calls and no
tools, and all 82 after-game local constraints were retained. The immediately
preceding non-overlapped run took 107.14 s (inference 7.71, reviews 56.86,
summary 40.11). These single provider runs have substantial variation, so
their 18.58 s wall-time difference is an observation, not a controlled speedup.
The same-run overlap is the causal scheduling gain.

**Measured LangChain run:** The same replay series and question with Gemini
completed in 68.57 s: inference 7.82 s, reviews wall 58.16 s, summary 28.82 s.
The stage durations sum to 94.80 s because roughly 26.23 s overlapped. The
preceding non-overlapped LangChain run took 108.01 s (inference 7.88, reviews
51.11, summary 46.65). Both runs used two model calls and zero tools per game,
with 82 after-game local constraints. This supports the scheduling improvement
on both orchestration backends but remains a single-run provider comparison.

**Repeat validation (2026-11-11):** The complete offline suite passed: 930
Python tests, one skipped, 40 Node tests; strict mypy, Ruff F and diff checks
passed. The Python suite itself took 61.16 s, separate from product latency.
On the same three public replays and question, a fresh ADK/Gemini run took
70.52 s (inference 7.83, reviews 60.19, summary 38.34; 35.83 s overlapped).
A fresh LangChain/Gemini run took 62.44 s (inference 7.85, reviews 52.15,
summary 18.71; 16.27 s overlapped). Both completed the series with 82 local
constraints, two model calls and no tool calls per game. The prior overlapped
runs took 88.56 s and 68.57 s respectively. This spread across single runs
shows provider and machine variance; it does not establish a stable percentile
or a causal speedup from the wall-time comparisons alone.

**Files:** src/services/bo3_evidence_publication.py,
src/services/ground_truth.py, src/services/series_analysis.py, src/config.py,
src/services/container.py, .env.example, tests/test_bo3_parallel_reviews.py.

## ADR-073 - Prefetch BO3 metagame and strategy context during matchup selection

**Date:** 2026-11-11. **Status:** Accepted.

**Context:** Once table inference and game/summary overlap were optimized, a
game review still spent roughly 5-9 seconds selecting cross-side matchups,
followed by 9-12 seconds assembling evidence. Metagame and strategy lookups
within assembly do not depend on the selected matchup: `context_species`
already includes every brought Pokemon and observed Mega forme, while all
three selection implementations sanitize their focus to the game's roster.
This independent work previously waited for the selection model response.

**Decision:** After replay parsing and regulation binding, BO3 reviews start
one request-local task that loads the regulation roster, full-roster metagame
context and strategy passages through the existing ports. The selection model
runs on the caller thread at the same time. The shared `GroundTruthAssembler`
then joins the validated selection with this typed context and runs the same
turn simulator, matchup evaluator, suggestion builder and explanation path.
If the selected focus or bound format differs from the prefetched input, the
assembler recomputes the context sequentially. BO1 remains sequential. ADK,
LangChain and native use one shared prefetch helper; no model/tool call is
removed and no game evidence is truncated. Set
`PROFESSORVGC_BO3_PREFETCH_CONTEXT=false` to restore the former order.

**Alternatives considered:** Eliminating the selection model changes matchup
focus; shortening explanation context risks losing causal/stat evidence; doing
metagame and strategy lookups on more independent workers increases thread and
external-service concurrency without an established benefit. The single
prefetch worker only overlaps those lookups with selection.

**Consequences:** The same ports are called with the same species, format,
rating and question; their result is reused once. Peak work per game adds one
local task during selection but no additional remote request in the normal
path. A mismatched focus can waste one prefetch and then fall back safely.
Typed-evidence parity and backend parity are tested without a paid model.
Provider latency remains variable and must be measured separately before
claiming an end-to-end speedup.

**Measured on the recorded three-game BO3 (2026-11-11):** With Gemini 3.5
Flash, the same question and ADK backend, one prefetch-enabled run took 60.99 s
end to end; the three evidence stages took 4.81, 4.68 and 4.87 s. A run with
prefetch disabled took 77.23 s; its evidence stages took 10.87, 9.66 and
9.17 s. The mean evidence-stage duration fell from 9.90 to 4.79 s in these
runs. Review wall time was 50.65 s with prefetch and 42.37 s without, because
individual explanation calls also varied. The series-summary calls took
36.80 and 51.15 s respectively, so the 16.24 s end-to-end difference cannot
be attributed solely to prefetch. A separate LangChain run with prefetch
enabled took 51.62 s end to end, with evidence stages of 2.08, 3.25 and
1.22 s. All three runs retained 82 after-game local constraints and used two
model calls and zero tool calls per game. These are individual provider runs,
not a latency distribution or an accuracy benchmark; the deterministic tests
cover typed-evidence parity.

**Files:** src/services/evidence_prefetch.py, src/services/ground_truth.py,
src/services/{adk_orchestrator,langchain_orchestrator,analysis_service}.py,
src/config.py, src/services/container.py, .env.example,
tests/test_evidence_prefetch.py, tests/test_backend_parity.py,
README.md, docs/architecture.md, docs/diagrams/review-prefetch.mmd.

## ADR-074 - Let BO3 users choose Gemini analysis depth

**Date:** 2026-11-11. **Status:** Accepted.

**Context:** The BO3 critical path is dominated by model calls. Gemini 3.5 Flash
supports Low and Medium thinking levels; its provider default is Medium. A
global reduction would change the quality of every explanation without a user
choice. The reverse damage and stat-point solver is deterministic and does not
depend on Gemini thinking depth.

**Decision:** Show a required Low/Medium control in the Gemini BO3 form, with
Low selected by default. Pass that setting to both ADK agents, the LangChain
game model, the native game model and the direct Gemini series-summary call.
Use the current Google Gen AI SDK for BO3 direct calls because the older direct
SDK does not expose `thinking_level`. Leave BO1 and OpenAI model construction
unchanged. Validate the choice before consuming an analysis slot.

**Consequences:** Low may reduce provider latency, while Medium remains
available for deeper narrative reasoning. Neither option changes the replay,
teamsheet, calculator output or inferred bounds. The existing narrative guards
still apply. A lower thinking level is not a guarantee of faster or equally
faithful answers; compare both choices on the same BO3 questions before
claiming a latency or quality result. Native BO3 Gemini now requires
`google-genai>=1.51` directly.

**Recorded comparison (2026-11-11):** `scripts/bo3_depth_benchmark.py`, 8 full BO3 runs on public
series 2709311277. Verified bounds were identical across depths. Mean wall time Low 44.7 s vs Medium
58.4 s. Damage claims correct against the log: Low 81.6% (40/49) vs Medium 88.6% (39/44), Fisher p = 0.40
(not significant). Low needed the narrative correction loop in 3 of 4 runs, Medium in none, and no run
fell back. Small sample; see README "BO3 analysis depth".

**Files:** src/ui/series.py, src/services/container.py,
src/services/adk_orchestrator.py, src/adapters/llm/gemini_provider.py,
src/adapters/llm/langchain_provider.py, requirements.txt, pyproject.toml,
tests/test_bo3_thinking_level.py, tests/test_ui_smoke.py,
tests/test_adk_orchestrator.py, README.md, docs/architecture.md.

## ADR-075 - Publish deterministic BO3 evidence before AI narration

**Date:** 2026-11-11. **Status:** Accepted.

**Context:** A complete BO3 analysis waits for three model-backed game reviews
and a model-backed series summary. The reverse calculator already finishes
first and has a validated score, native-point bounds, level-50 attribute ranges
and damage citations. Keeping a full-screen loader over those results makes the
application appear idle during the longer narration stage.

**Decision:** `Bo3AnalysisService` invokes one optional request-local callback
after deterministic inference and before constructing any game-review pipeline.
The Streamlit caller renders only the typed score and inference tables on its
script thread, closes the full-screen loader, and shows an inline status while
the model work continues. The complete per-game and series explanations appear
when the existing single submission finishes. If narration fails, the verified
preview remains visible for that attempt. The callback is absent for non-UI
callers; BO1 is unchanged.

**Consequences:** Time to first useful result is bounded by import, validation,
and inverse inference rather than the full AI path. Total computation time and
the one-slot quota are unchanged. Rendering the tables before model calls adds
some main-thread UI work; end-to-end latency may rise slightly. No Streamlit
operation occurs in the parallel review threads. The preview retains the same
uncertainty labels as the final inference view and never contains speculative
model text.

**Single live check (2026-11-11):** On the recorded three-game BO3 with Gemini
3.5 Flash at Low depth and ADK, the deterministic callback fired at 11.76 s;
the complete service result arrived at 41.96 s. The preview contained 44
eligible damage citations, and the final inference retained 82 after-game
local constraints. The timer included service construction and analysis over
already available replay payloads; it excluded Streamlit rendering and any
network replay import or extra UI validation. This validates the publication
order and does not guarantee a 15 s browser result or a stable percentile.

**Files:** src/services/series_analysis.py, src/services/container.py,
src/ui/series.py, tests/test_bo3_progress.py, tests/test_ui_smoke.py,
README.md, docs/architecture.md, docs/diagrams/bo3-architecture.mmd,
docs/architecture-blueprint.html.

## ADR-076 - Introduce React as a parallel presentation adapter

**Status:** accepted for beta, 2026-11-18. Streamlit remains the production
reference until held-out replay, quota, accessibility and cloud rollout gates
pass. React displays versioned projections from the existing Python services;
it does not implement battle rules or infer hidden spreads.

The FastAPI adapter accepts BO1 and BO3 separately, validates before
scheduling, and publishes verified BO3 evidence ahead of model narration.
Local development persists jobs and BO1 conversation state in SQLite. Cloud
deployments use Firestore metadata, private Cloud Storage artifacts and
authenticated Cloud Tasks dispatch to a private worker. A cloud job and its
daily quota slot are created in one Firestore transaction. Idempotency keys
scope retries to one browser session and request hash.

The original Streamlit Dockerfile and workflows remain available for rollback.
Cloud infrastructure and live provider parity are rollout gates. See
`docs/react-migration.md`.

**Alternatives considered:** None recorded.

**Files touched:** PR #86 (shared with ADR-077): `src/api/`, `web/`, `Dockerfile.web`, `scripts/{run_web_local,web_runtime}.py`,
`src/adapters/memory/{firestore,sqlite}_conversation_memory.py`, `src/config.py`,
`src/services/{container,usage_quota}.py`, `docs/{react-migration,architecture}.md`, CI and tests.

## ADR-077 - Validate BO3 inference against simulated and real series

**Status:** accepted, 2026-11-18. Extends ADR-044 and ADR-068; changes no runtime behavior.

Soundness and tightness of BO3 spread inference need games whose true spreads are known, and
public replays never publish them. Three sources are kept separate, because each supports a different claim:

1. **Simulated series with known spreads** (`tools/bo3_sim`, the official Showdown simulator, the
   `champions` mod). Random teams or, with `--teams`, the open team sheets of real series with newly drawn
   spreads (random or metagame-shaped, several variants per team). Scored by `scripts.bo3_truth_corpus`.
   Supports: no false claims (soundness) and how much the engine narrows. Does not support: accuracy on human
   play, since the bots choose moves at random and damage is the simulator's own code.
2. **Own-account series with spreads written before play** (`docs/bo3-inference/CORPUS.md`). Supports the same
   metrics on real play, at small volume.
3. **Real public series without spreads** (`scripts.bo3_public_series_check`). Supports: real logs parse,
   validate and never produce a `conflict`. Does not support any accuracy claim.

Decisions:

- Reg M-C is not shipped by `pokemon-showdown` 0.11.11. The generator registers it at run time with the M-B
  mod and rules and the `Obtainable` legality filter lifted. It reproduces the mod's mechanics, not the
  M-C banlist or any unpublished data change. Without `--teams` the default format stays M-B.
- A soundness miss is a bug and fails the run. Reporting 0-32 everywhere is also sound, so soundness is
  always read with the share narrowed and the mean range removed. A narrowed stat that rests on one
  observation is reported as fragile.
- Truth files are scoring data only, opened after the search ends. Corpus outputs live in `.cache/`
  (Git-ignored); only the recorded real series are fixtures.
- The 160-series run exposed three parser defects, fixed with tests in PR #94: Skill Swap and Wandering
  Spirit abilities, Pickpocket and Magician holders, and a flung berry eaten by the target. Swapped abilities
  are excluded from original-set attribution, in line with ADR-053.

Result: 160 simulated series (random teams), 11,520 of 11,520 stats sound and 840 of 840 narrowed claims sound (lower
95% bound 99.5%); 7.3% of stats narrowed, 1.9% of the range removed on average, 96.8% of the narrowed stats
single-observation, Speed almost never. 22 real public series: no error or conflict. Numbers and commands:
`docs/bo3-inference/CORPUS.md`.

Real-team run: 110 series over 22 real team sheets (spreads drawn per series, Reg M-C): 7,920 of 7,920 stats sound
and 663 of 663 narrowed claims sound (lower bound 99.4%), 8.4% of stats narrowed, 2.9% of the range removed. The
first run, before the overlay, found two
unsound Attack stats, both traced to stale simulator data, not to the search or the calculator:
`pokemon-showdown` 0.11.11 (the newest npm release) lacks the Champions punch flag on Double Shock, the powers of
Slash and Meteor Assault, and gives five Mega formes placeholder abilities (including Golisopod-Mega). The
generator now applies `tools/bo3_sim/master-overlay.json`, which holds only the differences from the Showdown
master, so simulated games follow the data live replays are played with. The calculator already matched the
master on all of them, so no calculator change was needed; `championsMoveData.test.js` pins the Double Shock
fact. A first attempt to "fix" Double Shock in the calculator was wrong and was reverted: it compared against
plain Gen 9 data instead of the Champions mod. Simulated games are also longer and give more eligible hits than
real ones (CORPUS.md), so narrowing rates measured on simulations are optimistic.

Consequences: the claim is "no false statement observed", not "spreads are identified". Narrowing on
random spreads is small and fragile, so UI and narration keep presenting ranges as unresolved marginals
(ADR-057, ADR-062). Hidden-spread accuracy on human play still needs spreads from real players.

KPI revision: narrowing is judged by strong, sound claims, not by the mean fraction of range removed. Required:
soundness 100% of narrowed claims. Reported: claims at width <= 16 and <= 8 and the share of Pokemon with at
least one. On the 110-series real-team run: 537 stats interval-narrowed (all sound), 153 at width <= 16 (1.9%),
57 at width <= 8 (0.7%); 23.5% of Pokemon have a narrowed stat, 7.7% a width <= 16 one. Details in CORPUS.md.

Security hardening (web API): the cloud worker route `/internal/run/{job_id}` now verifies the Cloud Tasks OIDC token
(Google signature, audience = worker URL, email = task service account) and returns 403 otherwise, on top of Cloud Run IAM.
The usage-quota visitor is the X-Forwarded-For entry added by our own proxy (`PROFESSORVGC_TRUSTED_PROXY_HOPS`, default 1),
not the last public address in a client-controlled header.

**Alternatives considered:** Changing the Double Shock calculation was tried and reverted: it compared against plain Gen 9 data. The mean
fraction of range removed was replaced as the KPI by strong, sound claims.

**Files touched:** PRs #86, #91-#94: `tools/bo3_sim/`, `scripts/{bo3_truth_corpus,bo3_public_series_check,bo3_real_series_benchmark}.py`,
`src/adapters/parsers/showdown_log/{state,reader}.py` and `handlers/{actions,conditions}.py`,
`node_calc/test/championsMoveData.test.js`, `docs/bo3-inference/CORPUS.md`, fixtures and tests. Security hardening:
`src/api/{app,cloud_queue}.py`.

## ADR-078 - Keep BO3 rules out of BO1 explanation calls and give BO1 a fixed answer structure

Status: accepted. The explanation prompt had grown to 34.5 KB, of which about 30% was BO3-only text sent on every BO1
call. It is now `explanation_system.txt` (BO1 and shared rules) plus `explanation_bo3_addendum.txt`, appended only for
BO3 game reviews: per request in the native service (`series_context`), and by the `series` flag that
`build_bo3_pipeline` passes to the ADK and LangChain pipelines. No other line was removed: only the callback block and the
regulation example changed. The callback ("recurring concepts") is now an optional follow-up placed after the context
list instead of "before anything else"; the regulation example no longer names Reg M-B or M-C; BO1 answers follow
Result, Turning point, Decisions and What to change.

Verification: the BO1 pipeline with a fake LLM produced identical evidence and context messages before and after
ADR-075/076 on four replays. A live check with gpt-4o-mini (3 replays, 1 question, 1 run each, so indicative only): system
prompt 33.9 KB to 27.3 KB, every answer followed the structure, percentages cited per answer rose from 0-2 to 2-6 and every
cited percentage appears in the supplied context. The small model still mislabels sides in some advice (for example
suggesting a switch to a Pokemon on the opposing team) both before and after, so side attribution is not solved by the prompt.

**Alternatives considered:** None recorded.

**Files touched:** PR #95: `src/adapters/llm/prompts/{explanation_system,explanation_bo3_addendum}.txt`,
`src/services/{ground_truth,analysis_service,adk_orchestrator,langchain_orchestrator,container}.py` and tests. ADR-081
later moved the BO1 structure to `explanation_bo1_structure.txt`.

## ADR-079 - Compute the BO1 turning point in the engine and check side attribution after the answer

Status: accepted. The BO1 prompt asked the model to explain "the turning point" without defining it, and gpt-4o-mini
picked the last KO of a Pokemon already at 2% HP. `services/turning_point.py` now computes it from the log: material
per side (sum of the HP percent of every brought Pokemon, a faint counts 0) at the end of each turn; the turning point is
the earliest turn after which the winner stayed at least half a Pokemon's worth of HP ahead until the end
(`lead_held_to_the_end`), or the turn with the largest swing when no turn qualifies. It is absent for forfeits and games
without a winner, BO1 only (BO3 keeps its claim contract), exposed as `AnalysisEvidence.turning_point` and in the context.
It measures material on the board, not intent, and the prompt says so. On the three recorded games it returns turn 11
(a triple KO), turn 1 (a double KO) and turn 2 (the first KO).

`services/side_attribution.py` checks the answer for the three claims that are unambiguous in text (a possessive such
as "Player A's Kingambit", a `p1`/`p2` prefix, and a switch between Pokemon of opposing teams). A species brought by
both sides is never flagged. One correction retry, then a user warning, never a loop.

Verification: 13 new tests; a live gpt-4o-mini run on the three replays now names the engine's turn each time. The
side check found no issue in the nine earlier live answers: the "switch to Kingambit" example reported earlier was not an
error, because both players brought Kingambit. The check is a guard, not a measured fix. The model can still misplace
events inside the chosen turn (it moved a turn-12 KO into turn 11 in one answer), so narration of that turn is unverified.

Addendum (faint timing): `services/faint_timing.py` also checks "Pokemon X fainted on turn N" against the log's faint list. A
claim is checked only when its sentence names exactly one turn (or says "this turn" right after a sentence that did), has
a clear victim ("fainted", "knock out Player A's Dragonite") and no hypothetical word (would, could, guaranteed, ...);
a Mega forme counts as its base Pokemon and a species on both sides matches either player unless the text names one.
It shares the single correction retry with the side check. Against 15 stored live answers it flagged 3, each the same real
error (a turn-12 KO of Dragonite placed on turn 11), and nothing else; one false positive (an Altaria-Mega) was found and
fixed first. It misses claims that are less explicit than these patterns, so it raises the chance that the narration
is right without proving it.

**Alternatives considered:** Letting the model choose the turning point was the previous behavior; it chose the KO of a Pokemon at 2% HP. A
correction loop was ruled out: one retry, then a warning.

**Files touched:** PR #96: `src/services/{turning_point,side_attribution,ground_truth}.py`, `src/domain/models.py`,
`explanation_system.txt`. PR #97 (addendum): `src/services/{faint_timing,side_attribution,ground_truth}.py`. Tests in both.

## ADR-080 - A coaching-quality testbench driven by the OpenAI API

Status: accepted. `scripts/coaching_testbench.py` runs 17 full pipeline passes (12 BO1 and 5 BO3: three recorded Reg M-B
replays with three coaching questions, game 1 of three public Reg M-C series, the recorded series with a coaching and a
spread question, three public Reg M-C series with a coaching question) against the real calculator, the Chaos tiers in
`data/chaos-cache` and the configured orchestrator, and stores every answer verbatim in
`docs/validation/coaching/<date>-<provider>-<model>.md` (plus the JSON) so two runs can be compared later. Real player
names are replaced per case before anything is written.

Per answer: contradictions with the log (side and faint-timing checks), damage claims checked against the raw log,
percentages found nowhere in the evidence, expected BO1 structure, whether the engine's turning point is named, warnings,
BO3 narrative-validation rejections and fallback notices, plus a 1-5 rubric from one grader-model call (grounded, actionable,
specific, consistent, honest). The grader defaults to the run model; a same-model judge scored every BO1 answer 4-5 in a
smoke run, so use `--grader-model gpt-4o` for a stricter judge. The rubric is subjective; read the deterministic columns first.
Baseline (gpt-4o-mini, gpt-4o grader) is in the first report; no human grading has been done.

Addendum (simulated games): the simulator of ADR-077 now feeds the BO1 side of the testbench. `scripts/bo1_engine_sweep.py`
runs the real BO1 evidence stack with a scripted LLM over every simulated game (268 games, about 1 s each, no API call) and
checks that it finishes, returns one per-move check per move event, names the log's winner in the turning point, and that
the faint-timing validator never flags a true statement built from the log nor misses the same statement moved to another
turn (0 problems, 0 false positives in 3,126 true statements, 0 of 1,238 wrong-turn statements missed; the statements use
the validator's own phrasings, so this is a regression check, not a measure of free text). `--sim-games N` adds N simulated
games as separate `bo1-sim` cases to the coaching report. The simulator picks moves at random, so those cases test the
engine and the narration checks, not advice quality, and are never pooled with real replays. The rubric judge now also
receives the engine's turning point: without it a first run flagged "incorrect turning point" in 17 of 24 answers that cited
the engine's turn. The stored baseline is the full 41-case run (12 BO1, 24 simulated BO1, 5 BO3) with the final judge.

Addendum (turning-point claim): `services/turning_claim.py` checks that the BO1 answer presents the engine's turn as THE turning
point. A sentence that calls something the turning point (or decisive, pivotal, "decided the game") claims the turn named
closest to the marker, a bare heading takes the turn from the next sentence, and the answer passes when any such sentence
claims the engine's turn, so a secondary swing is allowed; an answer with no such claim is not flagged. A mismatch shares the single
correction retry of `narration_issues` (BO3 answers are not checked). The testbench column `presents_turning_point` replaces
`mentions_turning_point`, which only showed that the number appeared somewhere. Over the 36 stored BO1 answers the strict
check found 36 of 36 presenting the engine's turn, so the judge's remaining "inconsistent with engine turning point"
remarks do not come from naming another turn; the guard now protects against regressions.

**Alternatives considered:** A judge on the run's own model was the first default; it scored every BO1 answer 4-5. The
`mentions_turning_point` column was replaced because it only showed that the number appeared somewhere.

**Files touched:** PR #98: `scripts/coaching_testbench.py`. PR #99: `scripts/{bo1_engine_sweep,coaching_testbench}.py`. PR #100:
`src/services/{turning_claim,faint_timing,side_attribution}.py`, `scripts/coaching_testbench.py`. Tests and stored reports
in `docs/validation/coaching/`.

## ADR-081 - Stop BO3 narrative-validation rejections that were format errors, and add a human validation report

Status: accepted. The coaching testbench (ADR-080) showed 33 narrative-validation rejections over 5 BO3 cases with gpt-4o-mini
(6 to 8 per series, almost every game review rejected once). Measured causes: (1) the BO1 answer structure had been placed in the
shared explanation prompt, so BO3 reviews answered in prose instead of the JSON contract; it now lives in
`explanation_bo1_structure.txt`, appended only to BO1 calls; (2) copying up to 20 claim-ID hashes was error prone, so
`validate_draft` now repairs the ID list (adds every required ID, drops unknown, other-checkpoint and repeated IDs) instead of
rejecting it, which is safe because every fact is rendered from the verified catalog and never from model text, and the BO3
prompts say the application adds the required IDs; (3) a reply fenced in a code block or wrapped in a sentence is now read as
JSON; (4) "Calm Mind", "Brave Bird", "Adamant Orb" and "Lax Incense" were read as natures. The closing line of a BO3 review
asks for the JSON object, the series summary asks the provider for JSON mode, and the test fake no longer answers every JSON
request with the selection reply.

Result on the same 41 cases: rejections 33 to 5 (the BO3 coaching question 0 to 1 per series; the spread question still falls back
once, because its analysis may not restate traits and a question about spreads invites it), BO3 judge means grounded 3.0 to 3.6,
consistent 3.6 to 4.0. BO3 wall time rose from 57 s to 89 s in that run; the cause was not isolated. The first run is kept as
`...-sim24-before-bo3-fix.md`. Each run now also writes `<stem>.html` (`scripts/coaching_report_html.py`): one offline file with
the formatted answer, the checks, the engine's turning point, the replay (engine timeline, raw log, download, Showdown link for
public games) and a verdict box per answer, saved in the browser and exportable as JSON, for a human to validate. The JSON and
Markdown reports omit the replays.

Addendum (replay links): every card of the HTML report now opens with its replay links (a Showdown page for public games, never for
simulated ones, whose ids contain "sim"; a best-effort "watch in Showdown viewer" page built from the log in the shape of Showdown's
own replay pages, which needs internet and was not tested in a browser here; the engine timeline). `--rebuild-html JSON` rewrites
the HTML of a stored run from the same cases, because the JSON reports omit the replays.

**Alternatives considered:** Rejecting a draft for wrong claim IDs was the previous behavior; repairing the list is safe because facts are
rendered from the catalog, never from model text.

**Files touched:** PR #101: `src/adapters/llm/prompts/{explanation_agent_addendum,explanation_bo1_structure,explanation_bo3_addendum,explanation_system,series_system}.txt`,
`src/services/{analysis_service,bo3_narrative_validation,ground_truth,series_analysis}.py`,
`scripts/{coaching_report_html,coaching_testbench}.py`. PR #102 (replay links): the same two scripts. Tests in both.

## ADR-082 - Name the owner of every Pokemon in BO1, list wasted actions, check who used what on which turn

Status: accepted. A human reviewer (five of the stored coaching answers, two near-mirror games where both teams bring
Basculegion, Froslass, Kingambit and Sneasler) found the errors the automatic checks missed: a failed Sucker Punch of one side's
Kingambit credited to the other side's, Protect "allowing" an opponent to protect, an Aqua Jet aimed at the wrong target, a
Fake Out into an immune Ghost not noticed, "best" and "worst" decisions swapped, and an opening "Turning Point" section written for
questions that did not ask for it. The side, faint and turning-point validators of ADR-079 stay silent on mirror species by design
and the model had to map "p1" onto "Player A" itself.

Changes (BO1 only; BO3 keeps p1/p2 and its claim contract):

- Every side marker is rendered with the player's name: timeline lines ("Ana's Kingambit used Sucker Punch"), every `*_player` field
  and every p1/p2 token of the explanation context (`services/side_labels.py`), and `OptimalMoveOption` gained `target_player`.
  `AnalysisEvidence.battle_result` therefore differs between BO1 and a BO3 game review; the backend parity test excludes that field.
- A hit in the timeline reads "Ana's Dragonite left at 2% HP" (it was `Dragonite->2%`, read as damage) and a damage check carries
  `actual_damage_percent`. The explanation prompt says only that field is damage dealt. The earlier claim that the log-grounded
  damage checker was wrong on "47%" was itself wrong: the answers said "dealing 47%" for a hit that left 47% (it dealt 53%).
- `wasted_actions` (`services/wasted_actions.py`): every move the log marks `-immune`, `-fail`, `-miss` or blocked by Protect, per
  turn, with the owner and target. The parser records the target of an immune or missed move (`BattleEvent.unaffected_targets`).
- `action_claim_issues` (`services/action_claims.py`), part of `narration_issues` and its one correction retry: a sentence that
  names exactly one turn, a Pokemon (with its owner if written) and "used <move>" must match a logged action of that Pokemon on that
  turn, and the target written right after the move must be one the log ties to it. Counterfactual sentences and "instead of ..."
  clauses are skipped. It runs on mirror species too: "Bob's Kingambit used Sucker Punch" is flagged when only Ana's did.
  The faint check also reads "..., which had 2% HP, causing a faint" and "this pivotal turn" continues the previous sentence's turn.
- The BO1 prompt asks for a Turning point section only when the question asks what decided the game; best and worst decisions must not
  be swapped and advice must still have been possible at that moment (`explanation_bo1_structure.txt`).

On the five reviewed answers the new check flags the wrong Sucker Punch attribution in all three answers of that game and flags
nothing in the six other recorded BO1 answers. It does not read vague phrasing, or an action described without its turn.

Addendum (HP left versus damage dealt): `remaining_hp_as_damage_issues` (`services/damage_wording.py`, part of `narration_issues`)
flags "dealing 47% to Scovillain" when 47% is the HP the target had left after a logged hit that dealt 53%; it is silent when the
figure matches the real damage or the wording is "left at 47%". On 9 recorded BO1 answers it flags 1, a true error. The log-grounded
damage checker (`percent_classifier.py`) read "left Player B's Scovillain at 47%" as damage once player names lengthened the
phrase past its 20-character window, and a second "at 79%" of the same list; both are fixed, so named sides do not turn correct
remaining-HP wording into false "incorrect" claims.

Correction (judge comparison): the 2026-11-25 BO1 run was graded by gpt-4o-mini (the grader defaulted to the run model) and the
2026-11-24 run by gpt-4o, so the rise first reported for ADR-082 compared two judges. Re-graded with gpt-4o, the 2026-11-25
answers show NO judge improvement: recorded games (12) grounded 3.08 to 2.83, actionable 3.75 to 3.67, specific 4.0 to 3.83,
consistent 3.08 to 2.83, honest 2.58 to 2.83; simulated (24) 3.21/3.75/4.12/3.0/2.96 to 3.12/3.58/4.0/3.0/3.17. What ADR-082 did
change is what its deterministic checks and the section count measure. The testbench now defaults the OpenAI grader to gpt-4o.

**Alternatives considered:** Making the model map `p1`/`p2` to player names was the previous behavior; it confused mirror teams.

**Files touched:** PR #105: `src/services/{side_labels,wasted_actions,action_claims,damage_wording,faint_timing,side_attribution,battle_context,turn_simulator,ground_truth}.py`,
`src/adapters/parsers/showdown_log/handlers/actions.py`, `src/domain/models.py`, both BO1 prompts,
`scripts/coaching_testbench.py`, `scripts/faithfulness_benchmark/percent_classifier.py` and tests. Judge correction: PR #106.

## ADR-083 - A partner is never an opponent: ally synergies, opponent-only wasted actions and Protect reads

Status: accepted. A human review found the worst answer of a set came from our own evidence (ADR-082): `wasted_actions` listed a
Sludge Wave whose immune "target" was the user's own Tinkaton, and the prompt called every entry a verified lost action, so the
model named a good spread-move synergy as the worst decision. `protect_reads` counted a Protect against the partner's own
Discharge as a read, and nothing said that Discharge was feeding the partner's Lightning Rod.

Changes:

- The parser records on each move what happened to the user's partner (`BattleEvent.ally_effects`: immune, protected, ability,
  boosted, healed). The move's lines end at the next move, switch, turn, upkeep or blank line, so a switch-in's Intimidate or an
  end-of-turn heal is not credited to it.
- `wasted_actions` lists only what was lost against the opponent: partner targets are never listed, and a move that damaged an
  opponent (or triggered something useful in the partner) is not a lost action.
- `ally_synergies` (BO1) lists the partner effects; each move entry carries `own_partner_synergy` and its partner damage checks
  `own_partner`. The timeline marks "[its own partner]" and names who was immune or missed.
- `protect_reads` omits blocks of the partner's move, and partner damage is not counted in `other_targets_hit` (BO1 and BO3).
- The speed line of a move compares against an opponent; a spread move could list the partner first.

Checked on 378 stored games (50 public replays, 268 simulated, 60 public series games): the recorded partner effects agree turn by
turn with a separate reading of the raw protocol lines in all of them (201 effects), no wasted action or Protect read involves a
partner, wasted actions fell from 2680 to 2209 (43 had a partner as target; the rest were moves that did damage an opponent) and 13
partner blocks left the reads.

With gpt-4o-mini, "best and worst decisions" on four real games with partner interactions, four answers each before and after,
read by hand: answers that called a partner synergy a mistake or confused partner with opponent fell from 8/16 to 3/16 (small
sample, one reader). A gpt-4o checker was tried and rejected as unreliable here: it flagged correct sentences about opponents.
Not covered: damage the partner really took stays visible and may fairly be criticised; BO3 gets no synergy list.

**Alternatives considered:** A gpt-4o checker was tried and rejected: it flagged correct sentences about opponents.

**Files touched:** PR #107: `src/adapters/parsers/showdown_log/{state,reader,timeline}.py` and `handlers/actions.py`, `src/domain/models.py`,
`src/services/{wasted_actions,turn_simulator,side_labels,ground_truth}.py`, both BO1 prompts and tests.

## ADR-084 - Effectiveness lines belong to their target; counterfactual words are read per clause

Status: accepted. After ADR-083, 3 of 16 answers still erred about partners or turns. Two causes were traced to our code:

- A Showdown effectiveness line (`-immune`, `-miss`, `-resisted`, `-supereffective`) names ONE target, but the parser turned it into
  a flag of the whole move. Garchomp's Earthquake that damaged both opponents while its Levitate partner was immune reached the
  model as `effects: ["spread", "immune"]`, and the answer called the Earthquake wasted. A line about the user's own partner now
  goes to `BattleEvent.partner_effects`, not `effects`; the timeline says "<partner> [its own partner] immune". Stomping Tantrum's
  failed-move rule reads both lists, so `after_failed_move` is unchanged in all 378 stored games (49 partner flags left `effects`).
- The faint and action checks skipped a whole sentence when any counterfactual word appeared in it. "(Turn 2): ... it fainted
  Rotom-Fan, significantly decreasing ... offensive potential" (Rotom-Fan fainted on turn 3) was skipped for "potential". The
  guard now reads only the clause holding the claim (`clause_around`, split at , ; : ( ) and dashes). On 68 stored BO1 answers
  this adds exactly that one flag and removes none.

With gpt-4o-mini, the same four games x four "best and worst decisions" answers, read by hand: partner mistakes 0/16 (ADR-083:
3/16), and every answer on that game puts the Sludge Wave KO of Manectric on turn 2. Small sample, one reader. The model can still
make other errors; the faint check now reaches more sentences, so its correction retry may run more often.

**Alternatives considered:** The two previous behaviors were replaced: one effectiveness flag for the whole move, and skipping a whole
sentence for one counterfactual word.

**Files touched:** PR #108: `src/adapters/parsers/showdown_log/handlers/actions.py`, `src/domain/models.py`,
`src/services/{faint_timing,action_claims,side_labels}.py` and tests.

## ADR-085 - Suggest a switch only when the switch-in keeps more than half its HP against either opponent

Status: accepted. A human review rejected "switch Grimmsnarl to Venusaur, taking at most 91.7% from Pelipper's Hurricane": a
switch-in left at a sliver is not an answer. `decision_options` offered any bench Pokemon that would survive, and judged it only
against the threats that could KO the actor, so the other opponent's hit on the switch-in was ignored.

A switch option is now listed only when the strongest confirmed hit of EITHER opponent on the field leaves the switch-in more than
half the HP it came in with (`_SAFE_SWITCH_SHARE`); `max_percent_taken` and the summary name that hit. Double-targeting the
switch-in (two hits in one turn) is still not modelled.

On the 50 public Reg M-B replays with the real calculator: switch options 347 to 114; options costing 50% or more 187 to 0
(maximum taken 97.2% to 49.5%); 46 more were removed because the other opponent hit the switch-in harder; no option was added.
gpt-4o-mini, two reviewed games x three answers, old and new code: the Venusaur switch advice appeared 6 times in the old answers
and 0 in the new. The model can still advise a switch that is not listed (seen once); a check for that belongs to the validators.

**Alternatives considered:** Offering any switch-in that survives, judged only against the threats to the actor, was the previous behavior.

**Files touched:** PR #109: `src/services/decision_review.py`, `explanation_system.txt`, `tests/test_decision_review.py`.

## ADR-086 - Check BO1 advice against the engine: KO claims, switches, presence, Protect targets and the loser

Status: accepted. The user asked to apply their manual review (8 answers) to games they did not review and fix the causes in bulk.
Their findings became checkable error classes; each was confirmed on 38 unreviewed public replays (one question each) before it
was fixed, and every validator flag on those answers was read against the log.

Evidence fixes:
- A Pokemon behind its own Protect that turn is never a `best_alternatives` target and never an `incoming_threats` attacker (it
  could not be hit and did not attack); `_protected_by_turn` reads the log (Wide Guard and the like are excluded).
- The named BO1 timeline states the loser ("Loser: <name>. Coaching 'the losing player' means coaching <name>.") and the answer
  structure keeps loser coaching on that player's own choices.
- The shared prompt no longer calls projected damage "damage dealt" (it contradicted the BO1 rule to quote actual_damage_percent).

New checks (`services/advice_claims.py`, joined to the BO1 correction retry, and to the testbench contradictions):
- `ko_claim_issues`: a categorical KO claim ("guaranteed OHKO", "2HKO") about the move named last before it and the Pokemon named
  closest before it must match a KO text the engine computed for that pair ON THAT TURN (the same move is a 2HKO into a full-HP
  target and an OHKO later), or a one-hit KO the log shows. Hedged wording ("potential", "risk") and probabilities are not judged.
- `switch_advice_issues`: an advised switch must be one of the engine's `decision_options` (ADR-085), on the named turn if any;
  narrated switches are skipped. The model still advised unlisted switches after ADR-085 (2 of 4 answers on one game).
- `presence_issues`: advice about turn N must not name a Pokemon that was not on the field that turn, tell a Pokemon to Protect when
  it did, or suggest attacking a target that was behind Protect. Switch-ins, suggested leads and attackers ("from X", "X's move")
  are not subjects; only a sentence naming its own turn is read.
- `action_claim_issues` checks both Pokemon of "X and Y used M".

Precision, read by hand: on the 38 baseline answers the checks flag 10 sentences, all real errors (wrong side, wrong turn, move not
used, a Pokemon not on the field, Protect already used, two unlisted switches, an invented guaranteed OHKO). Earlier drafts flagged
switch-ins, narration and a Pokemon's own Protect; those rules were tightened and pinned by tests. An LLM auditor (gpt-4o, the
user's categories, the engine evidence) was used only to find candidate classes: on the user's three reviewed answers it found the
main errors but also flagged sentences the user accepted, so its counts are not reported as error rates.

The testbench now replaces player names in the replay before analysis, so the model never sees them; the two names that leaked in
the 2026-11-26 report files (written by the model in other spellings) were removed.

Result on the same 38 replays, rerun with these changes (gpt-4o-mini, one answer each): errors the checks can see that remain in the
final answers fell from 10 to 5 (each remaining one is now shown to the user as a warning after the one correction retry). Judge
means (gpt-4o) did not move beyond noise (grounded 3.34 to 3.16, consistent 3.16 to 3.37, honest 3.39 to 3.18), and the auditor's
broad counts stayed flat (114 to 112 flags): most of what it flags are strategic judgments these checks do not reach. The run is
stored as `docs/validation/coaching/2026-11-27-*-fresh38.*` for human validation.

Addendum (names): the first version of the testbench anonymizer ran on JSON text, where a name after a line break follows the "n"
of "\n" and was skipped; it now rewrites decoded strings. Every stored coaching report was re-checked against the players of its
cases; remaining real names (in spellings the model changed, including in the 2026-11-24 reports) were replaced.

**Alternatives considered:** An LLM auditor as the error measure was rejected for low precision (used for triage only). Anonymizing only the
report, after the analysis, was the previous behavior; it missed names the model respelled.

**Files touched:** PR #110: `src/services/{advice_claims,action_claims,side_attribution,battle_context,decision_review,turn_simulator,ground_truth}.py`,
both BO1 prompts, `scripts/coaching_testbench.py`, tests and stored reports.

## ADR-087 - Tell the model in code when a BO1 question does not ask for a turning point

Status: accepted (2026-11-27)

After ADR-086, answers to coaching and decision questions carried a "Turning point" section in 4 of 25 cases (1 of 25 before),
although the BO1 structure prompt asks for it only when the question asks what decided the game. A probe on the same 25 questions,
two answers each, recorded the first answer and the correction retry separately: 0 of 50 first answers had the section, 3 of the 10
retried answers did. The cause was the side-attribution correction note, which told the model to "present turning_point.turn as the
turning point" on every retry; ADR-086 added more checks, so more answers were retried.

Decision: `asks_turning_point(question)` (services/turning_point.py) decides the intent in code (what decided or turned the game,
why it was won or lost, a general review, in English and Portuguese; an empty question is a general review). When a BO1 question
does not ask, the explanation input says so explicitly. The correction note now says only that any turning point named is
turning_point.turn. The evidence is unchanged: turning_point stays in the context for a one-sentence mention.

Result (gpt-4o-mini, same probe): unasked questions 0 of 50 answers with the section (7 retried), against 3 of 50 before; the 13
turning-point questions kept the section in 13 of 13 (2 retried). The samples are small; the probe is a targeted check, not a rate.

**Alternatives considered:** Relying only on the prompt's "ONLY when the question asks" rule was the previous behavior. The input line and the
new correction note shipped together, so their separate effects were not measured.

**Files touched:** PR #111: `src/services/{turning_point,ground_truth,side_attribution}.py`, `tests/test_turning_point.py`.

## ADR-088 - A pass/fail checkup of the six BO1 coaching fixes over every downloaded game

Status: accepted (2026-11-28)

The user cannot read every answer, so `scripts/coaching_checkup.py` checks each fix (ADR-083 to ADR-087) on its own, on
every game in a replay folder, in two layers. The evidence layer needs no model: no lost action or Protect read against the
actor's own partner, every switch option keeps more than half the switch-in's HP, no alternative or threat aimed at a Pokemon
the raw log shows behind Protect that turn (read from `-singleturn`, not from the simulator under test), the timeline names
the loser, and no real player name reaches the model. The answer layer checks the final OpenAI answer with the production
validators (side, switch, presence, KO, action, faint and damage-wording checks), two text heuristics (a partner synergy
called a waste; a loser-coaching answer coaching the winner) and the turning-point rule. Tests make some checks fail,
not all of them (see the correction below).

Real public Reg M-C games are downloaded with `replay_corpus --format gen9championsvgc2026regmc` into
`data/replays/cache/regmc` (git-ignored). On a machine whose Python does not trust the local issuer, the command fails with a certificate error:
`replay_corpus` does not call `configure_trust`. These games were downloaded by calling its `download` function after
`configure_trust` (system trust store); TLS was never disabled.

What the first run found, and fixed here:
- Names: a Showdown rename line (`|n|`) carried a player's id (lowercase, no spaces) past the testbench anonymizer, and
  join, leave and chat lines named spectators. The anonymizer now also replaces each player's id and drops those social
  lines (the parser reads none of them). The four stored HTML reports embedded such lines; they were rebuilt, and only the
  social lines changed (turn, faint and answer counts are identical).
- Validator rules changed as false positives (two of the five had no observed case, see the correction below): a narrated Protect ("used
  Protect while it could have used Moonblast") read as advice; another Pokemon's Protect ("should have seen Sneasler use
  Protect against Excadrill") credited to the target; a lead pair ("lead with Sneasler and Whimsicott"); a switch the log
  shows on that turn read as advice; and a KO claim about an uncomputed move attributed to an earlier computed move (only
  computed moves were recognized). The faint check also told the model "X fainted at all in the log" when X never fainted.

Result (gpt-4o-mini answers, one per game; 107 Reg M-C and 38 Reg M-B games; answers re-scored with the final checks,
generated before the last three validator fixes): the evidence layer passed in 145 of 145 games for every item after the
anonymizer fix (one name leak in 107 games before it). Final answers failing a check: allies 1, switches 3, alternatives 2,
validators 6, coaching 1, names 0, turning point 0; 10 of 145 answers (6.9%, 95% CI 3.8-12.2%) fail at least one. These
checks see only claims the log, the engine or our own rules can settle: strategic quality is not measured.

**Correction (2026-11-30).** The first version of this ADR, the PR #113 description and its commit message claimed more than
was verified:

- "Every check has a test that makes it fail" was false. No test makes the answer checks for switches (2) or validators (4)
  fail, and the evidence test of item 1 covers Protect reads, not wasted actions or synergies. The production validators have
  their own tests, with the gaps listed in ADR-089. The missing tests were added later (ADR-089, open item 2).
- "Every remaining failure was read against the log and is a real error" was false when written. The logs of all 10 answers
  were read on 2026-11-30 and none contradicts its flag, but they settle only part of them: 5 rest on logged facts (one is
  ambiguous: "a defensive play with either Whimsicott or Gholdengo" may mean a switch-in), 4 on the engine's numbers or the
  ADR-085 switch rule, and 1 on a text heuristic.
- The run did not store warnings, so "reached the user as a warning" was not measured. The coach-the-winner heuristic exists
  only in the checkup, so that failure cannot produce a warning.
- **10 is an undercount.** Comparing the #110 and #113 advice checks on the same 145 answers, #113 removes 5 flags: 2 on one
  narrated switch and 2 on narrated Protects (correct removals), and 1 real error: "in Turn 2, Protect could have saved
  Kingambit", when Kingambit did use Protect on turn 2. Requiring the Pokemon to come before the advice hides this word
  order. At least 11 of 145 answers (7.6%, 95% CI 4.3-13.1%) fail, with alternatives 3 instead of 2. Open: ADR-089, 3.7.
- Two of the five "false positives" were misattributed while debugging. The lead-pair flag came from another sentence (the
  Whimsicott one above) and the KO flag from a real error ("Weather Ball ... guaranteed 2HKO", engine: 47.3%). Those rules
  change no flag on the 145 answers. They have tests but no observed case.
- The rules were adjusted on the answers they were then scored on. The rate is not an estimate for new games; that needs
  games no rule was tuned on, with the rules frozen before the run.

**Alternatives considered:** Human review of every answer is not feasible. Reusing the simulator's Protect reading was rejected as circular.
After the last three rule changes, the stored answers were re-scored instead of generated again.

**Files touched:** PR #113: `scripts/{coaching_checkup,coaching_testbench}.py`, `src/services/{advice_claims,faint_timing}.py`, tests, stored
reports. PR #112 (`--fresh-dir`): `scripts/coaching_testbench.py`.

## ADR-089 — Register of the BO1 coaching bugs, fixes and improvements (six review points)

Status: accepted (2026-11-30); kept up to date. The first version was documentation only.

### Context
The user reviewed five answers of the 2026-11-24 report and three of the 2026-11-26 report. The second review led to six work
items: allies, switches,
alternatives, validators, coaching and names. Their bugs and fixes are spread over ADR-082 to ADR-088, pull requests and tests.
Some were in our evidence, some in the checks written to catch errors, and some in how we measured or reported results.

### Decision
Keep one register with the cause, fix and guard of each bug. The earlier ADRs keep the reasoning and measurements. Update this
register when a BO1 coaching bug is found, including one in a check or report. "None" in the Guard column means that no dedicated
regression test exists. Tests are named without their `test_` prefix.

### 1. Allies

| # | Bug and cause | Fix | Guard |
|---|---|---|---|
| 1.1 | A spread move was called wasted because the user's own immune partner counted as a target (Sludge Wave, Tinkaton). | `wasted_actions` lists only losses against the opponent (#107, ADR-083). | `immune_partner_of_a_spread_move_is_a_synergy_not_a_lost_action` |
| 1.2 | A Protect against the partner's own move counted as a Protect read. | Partner blocks leave `protect_reads` (#107). | `partner_protect_against_own_spread_move_is_not_a_read` |
| 1.3 | Nothing said what a move did for the partner (Discharge into Lightning Rod). | The parser records `ally_effects`; BO1 evidence lists `ally_synergies` (#107). | `ability_and_boost_triggered_in_the_partner_are_listed`, `healing_the_partner_is_a_synergy_even_if_it_does_nothing_to_the_opponent` |
| 1.4 | A spread move's speed line could compare the user with its partner. | It compares against an opponent (#107). | `the_speed_line_of_a_spread_move_compares_with_an_opponent_not_the_partner_hit_first` |
| 1.5 | One target's effectiveness line became a flag of the whole move, so an Earthquake that hit both opponents read as "immune" because of its partner. | Lines about the partner go to `partner_effects`; the failed-move rule reads both lists (#108, ADR-084). | `effectiveness_lines_about_the_partner_are_not_the_moves_effects`, `a_move_only_its_partner_was_immune_to_still_counts_as_failed_for_stomping_tantrum` |
| 1.6 | In mirrors, the model had to map `p1`/`p2` to players and credited moves to the wrong side. | Every Pokemon in the BO1 context carries its owner's name (#105, ADR-082). | `label_text_and_fields_use_the_player_name`, `action_claim_credits_a_move_to_the_side_that_used_it` |

### 2. Switches

| # | Bug and cause | Fix | Guard |
|---|---|---|---|
| 2.1 | A switch-in that would barely survive was suggested (Venusaur taking up to 91.7%). | It must keep more than half the HP it came in with (#109, ADR-085). | `a_switch_in_that_would_lose_half_its_hp_is_not_suggested` |
| 2.2 | Only threats to the Pokemon leaving were considered, not the other opponent. | The strongest confirmed hit of either opponent decides (#109). | `the_switch_in_is_judged_against_the_other_opponent_too` |
| 2.3 | The model advised switches the engine did not list. | `switch_advice_issues` joins the correction retry (#110, ADR-086). | `only_switches_the_engine_lists_may_be_advised` |
| 2.4 | Check bug: a review of a switch that happened was read as advice. | A switch of that species logged on the named turn is narration (#113). | `a_switch_the_log_shows_on_that_turn_is_narration` |
| 2.5 | Check bug: listed and logged switches were compared by species, so in a mirror one player's switch could hide bad advice to the other. | They are compared by player. The player comes from the owner or from "Ana should ... switching to X"; if neither is written, both count. | `in_a_mirror_one_sides_switch_does_not_hide_advice_to_the_other` |

### 3. Alternatives

| # | Bug and cause | Fix | Guard |
|---|---|---|---|
| 3.1 | Alternatives targeted a Pokemon behind its own Protect. | Protected Pokemon are not alternative targets (#110, ADR-086). | `no_alternative_or_threat_points_at_a_pokemon_behind_protect` |
| 3.2 | A Pokemon that used Protect was listed as a threat that turn. | It is not an incoming threat (#110). | Same test |
| 3.3 | Advice named a Pokemon off the field, a Protect already used or a protected target. | `presence_issues` joins the correction retry (#110). | `presence_advice_names_only_pokemon_that_could_follow_it` |
| 3.4 | Check bug: "used Protect while it could have used ..." was read as Protect advice. | A narrated Protect is not advice (#113). | Case added to the test in 3.3 |
| 3.5 | Check bug: "Sneasler use Protect against Excadrill" was credited to Excadrill. | The Pokemon must come before the advice; "Protect against X" is not an attack on X (#113). **This caused 3.7.** | Case added to the test in 3.3 |
| 3.6 | Preventive, no observed case: the second Pokemon of a suggested lead pair could be read as a presence claim. | Lead pairs are excluded (#113). | `a_lead_pair_is_not_a_presence_claim` |
| 3.7 | Regression from #113: "Protect could have saved Kingambit" was missed although Kingambit used Protect that turn. | That word order has its own rule, with "instead of", "rather than" and "not" excluded. | `protect_advice_is_read_in_both_word_orders` |
| 3.8 | Check bug: presence and Protect facts were kept by species, so in a mirror one copy's Protect was charged to the other. | Facts are kept by player. If no owner is written, both copies must match; Protect advice uses the one player named earlier on the line, if any. | `in_a_mirror_presence_is_read_for_the_named_side` |
| 3.9 | Check bug: a Pokemon switched out during a turn counted as off the field, so advice about its choice that turn was flagged. | The Pokemon a switch replaces counts as on the field that turn. | `a_pokemon_switched_out_on_a_turn_was_on_the_field_for_its_choices` |

### 4. Validators and figures

| # | Bug and cause | Fix | Guard |
|---|---|---|---|
| 4.1 | Moves were placed on the wrong side, turn or target. | `action_claim_issues` checks them against the log (#105, ADR-082). | `action_claim_checks_turn_and_target_but_not_counterfactuals` |
| 4.2 | Only the first Pokemon of "X and Y used M" was checked. | Both are checked (#110). | `both_pokemon_of_an_x_and_y_used_claim_are_checked` |
| 4.3 | The model claimed KOs stronger than the calculation. | `ko_claim_issues` compares move, target and turn (#110). Review of its drafts added three rules: use that turn's result, take the Pokemon closest before the claim, and treat a possessive as the attacker. | `a_guaranteed_ohko_the_engine_computed_as_a_2hko_on_that_turn_is_flagged`, `the_target_is_the_pokemon_named_closest_before_the_claim`, `the_attacker_named_with_a_possessive_is_not_taken_as_the_target`, `hedged_or_probability_ko_wording_and_unknown_pairs_are_left_alone` |
| 4.4 | HP remaining was written as damage dealt. | The timeline says "left at N% HP", checks carry `actual_damage_percent`, and `damage_wording.py` flags the error (#105). | `named_timeline_has_owners_and_remaining_hp_wording`, `remaining_hp_written_as_damage_is_flagged_but_damage_and_remaining_wording_are_not` |
| 4.5 | The shared prompt still called projected damage "damage dealt". | Wording corrected (#110). | `the_prompts_call_only_the_actual_damage_damage_dealt` |
| 4.6 | Faints in relative clauses were not read. | The faint check reads them (#105). | `faint_in_a_relative_clause_is_placed_on_its_turn` |
| 4.7 | One counterfactual word hid every claim in its sentence. | Only the claim's clause is checked for such words (#108, ADR-084). | `wrong_faint_turn_is_flagged_despite_a_counterfactual_word_later_in_the_sentence`, `a_counterfactual_word_in_another_clause_does_not_hide_a_wrong_faint` |
| 4.8 | Preventive, no observed case: a KO claim about an uncomputed move could be matched to an earlier computed move. | Every move of the game is recognized; an uncomputed pair is not judged (#113). | `a_claim_about_an_uncomputed_move_does_not_fall_back_to_an_earlier_move` |
| 4.9 | Check bug: for a Pokemon that never fainted, the correction sent to the model said it "fainted at all in the log". | It now says "never fainted in this game" (#113). | `a_pokemon_that_never_fainted_is_said_to_have_never_fainted` |
| 4.10 | Benchmark bug: longer player names made the damage checker read remaining HP as damage. | Wider window and list continuation (#105). | `percent_classifier_reads_remaining_hp_after_a_long_player_name` |

### 5. Coaching focus

| # | Bug and cause | Fix | Guard |
|---|---|---|---|
| 5.1 | The evidence did not name the loser, and answers coached the winner. | The BO1 timeline has a "Loser:" line and the prompt uses it (#110, ADR-086). One checkup answer still coached the winner; production has no check for this. | `the_named_timeline_states_the_loser` (evidence only) |
| 5.2 | Answers swapped a side's best and worst decisions. | Prompt rule only (#105). | None |
| 5.3 | Questions that did not ask for a turning point got that section. | The prompt limits it (#105). Intent is now decided in code, and the correction note no longer asks for the section on every retry (#111, ADR-087). | `turning_point_intent`, `a_question_that_does_not_ask_what_decided_the_game_is_told_to_skip_the_section` |

### 6. Player names

| # | Bug and cause | Fix | Guard |
|---|---|---|---|
| 6.1 | Names were replaced only in the report, so spellings the model had changed were missed. | The testbench anonymizes the replay before analysis (#110, ADR-086). | `games_are_anonymized_before_analysis_without_touching_move_names` |
| 6.2 | The first version processed JSON text and missed a name after `\n`. | Decoded strings are processed (fixed within #110). | `a_name_right_after_a_line_break_is_anonymized` |
| 6.3 | A rename line carried a player's id. | Player ids are replaced too (#113, ADR-088). | `player_ids_and_spectators_never_reach_the_model` |
| 6.4 | Join, leave and chat lines put spectator names in the stored HTML reports. | Social lines are dropped; four reports were rebuilt (#113). | Same test |
| 6.5 | Pokemon nicknames, which can contain personal text or a player's name, stayed in the replay logs of the stored HTML reports. | The anonymizer replaces each nickname with the species it entered the field as, before it replaces player names. All four HTML reports were regenerated; two of them changed. | `pokemon_nicknames_become_species_without_changing_the_battle` |
| 6.6 | The 23 tracked BO3 series fixtures (60 games) had real player names, nicknames and social lines. The names also appeared in tests, scripts, docs and validation reports. | The testbench anonymizer was applied to the fixtures, and the other references were relabelled. Each parsed battle is unchanged except for the labels. The truth file keeps the same spreads and team order. The reference validation was not rerun. | `series_fixtures_are_already_anonymous` |

This anonymization is for the testbench and checkup. Normal product analyses use the names in the submitted replay.

### Measurement and reporting bugs

| # | Bug | Correction |
|---|---|---|
| M.1 | The judge was not given the engine's turning point and flagged correct answers. | It receives the turning point (ADR-080). |
| M.2 | A reported judge improvement compared gpt-4o-mini with gpt-4o. | Re-graded with gpt-4o: no improvement. The OpenAI grader now defaults to gpt-4o (#106, ADR-082). |
| M.3 | The damage checker was first blamed for flagging "dealing 47%", which was a real error. | Corrected in ADR-082. The separate 4.10 bug was real. |
| M.4 | Three checkup heuristics gave false positives: waste wording near a partner, an unowned mirror name and a passive sentence about the winner. | Narrowed and tested (#113). |
| M.5 | ADR-088 and PR #113 overstated test coverage, manual verification and warnings, and gave two wrong causes. | Corrected in ADR-088. The PR description was corrected on 2026-11-30; the commit message cannot be changed. |
| M.6 | Rules were adjusted and scored on the same answers, which hid regression 3.7. | Failures corrected from 10 to at least 11; a run on new games is open. |

### Feature improvements

- **Evidence:** named sides, `actual_damage_percent`, `target_player`, `wasted_actions`, `ally_synergies`, partner marks, safe switch
  options, Protect-aware alternatives and threats, and the "Loser:" line.
- **Answer checks:** actions, faints, damage wording, KO claims, switches and presence share one correction retry with the existing
  side and turning-point checks. Issues that remain become warnings. BO3 keeps its claim contract.
- **Question intent:** the turning-point section is decided in code, in English and Portuguese, by keyword.
- **Validation:** unseen replays (`--fresh`, `--fresh-dir`), a fixed OpenAI grader, anonymized inputs, 150 downloaded Reg M-C
  replays (107 eligible) and the six-point checkup.

### Latest result (145 answers, development data)

| Point | Evidence failures | Answers with a known error | What they are |
|---|---|---|---|
| 1. Allies | 0 of 145 | 1 | A Pokemon credited to the wrong side |
| 2. Switches | 0 of 145 | 3 | Switches the engine did not list |
| 3. Alternatives | 0 of 145 | 3 (the stored report says 2) | An attack into Protect; a Pokemon off the field (ambiguous, no longer flagged since 3.8-3.9); a Protect already used (3.7, missed by #113) |
| 4. Validators | not checked | 6 | KO claims that are too strong; moves or faints on the wrong turn or side |
| 5. Coaching | 0 of 145 | 1 | Advice for the winner (text heuristic) |
| 6. Names | 0 of 145 (1 of 107 Reg M-C games before 6.3) | 0 | |

One answer can fail several points: at least 11 of 145 answers (7.6%, 95% CI 4.3-13.1%) have a known error. "0 of 145" means no
violation of the rules the checkup tests, not proof that the evidence is correct. ADR-088 lists the limits of this run. The JSON
reports keep the original count of 10.

### Open items
1. (Done: 3.7.) An unowned mirror species can still hide an error. In the ambiguous Whimsicott answer, the context suggests the
   loser's copy, which was off the field, but the winner's copy had started the turn on it. The old rule flagged the answer only
   because of bug 3.9.
2. (Done.) Tests now cover 1.4, 4.2, the wording in 4.5 and the checkup gaps listed in ADR-088. Ten rules they cover were
   broken one at a time, and a test failed each time. The checks for side and for a missing turning-point section were
   added after that and not checked this way.
3. (Done: ADR-092.) 14 of 145 new answers fail a check, but all 12 unflagged answers that were read also contain errors.
4. A first-run flag on "should have aimed to target Sylveon ... earlier in the match" looked like a false positive because the
   advice was not about the flagged turn. That answer was not stored, so it was not settled or fixed.
5. (Done: 2.5.) A mirror switch with no owner or advised player written is still compared with both players.
6. (Nicknames done: 6.5. In 531 replays, 49 with nicknames, no nickname remained in a Pokemon reference and the parsed battle
   was unchanged. In the two changed reports, only Pokemon references differ.) The tracked BO3 fixtures were anonymized
   next: see 6.6. Player names and nicknames remain in earlier commits. On 2026-11-30 the owner decided to **keep the git
   history**: rewriting it would change commit hashes and disrupt clones and pull requests, without removing existing copies.
7. Coaching the winner has no production check. Swapped decisions (5.2) and other strategic judgments have no deterministic check.
8. Not modelled: both opponents hitting the switch-in in the same turn; likely unrevealed moves (such as Weather Ball) and usual
   bring order (such as Kingambit last), which need usage data.
9. (Done.) `replay_corpus` calls `configure_trust`. It downloaded 220 replays on the machine from ADR-088, with TLS verification on.
10. Found by ADR-092 and not fixed: the six false positives (two suggested switch-ins and a Pokemon mentioned for later turns
    read as presence claims; "X fainted Y", fixed by ADR-095; a KO text with a chance to OHKO not accepted as a certain 2HKO; and "from Player B
    could have"), the kinds of error missed in the 12 answers, and the regulation guard's missing battle formes.
11. Found by ADR-094 and not fixed: replays with custom rules can carry an official format name. The product accepts most of them
    and does not say that their legality may differ from the official regulation.
12. Each text rule can add false positives or hide real errors. Prefer fixing the evidence (ADR-010), and compare old and new
    rules on stored answers before merging a rule change.

### Alternatives considered
- Leaving this history in separate ADRs and pull requests: rejected because bugs in the checks, such as 3.7, were easy to miss.
- Fixing 3.7 in the first version: left for its own change, so that version remained documentation only.
- For 3.8, staying silent whenever a mirror owner is unwritten: rejected because it hid a real error (an unowned Basculegion on a
  line about Player A).

### Rule comparison for 2.5 and 3.7-3.9 (2026-11-30)
Old and new checks were compared on 300 stored BO1 answers (recorded, public and simulated games). The report files can hold more than
one answer about the same game. There were four differences, all checked against the logs. The 3.7 error is flagged again.
Three "not on the field" flags are gone: two Pokemon had started the turn on the field, and the third is the mirror case in
open item 1. The other checks did not change. Two draft rules were corrected because of this comparison: one flagged "switching ...
instead of using Protect would have preserved Charizard", and one hid the Basculegion error above. At least two of the answers no
longer flagged contain other errors that no check detects.

### Consequences
The register shows which fixes lack a guard and which rules have no observed case. It must be kept up to date; the linked ADRs and
tests remain the detailed record.

### Files touched
`ADR.md`, `.claude/CLAUDE.md`, `.claude/skills/professorvgc-architect/` (skill and references), `README.md`,
`docs/architecture.md`, `docs/diagrams/bo1-architecture.mmd`, `docs/architecture-blueprint.html`. Fixes 2.5 and 3.7-3.9:
`src/services/advice_claims.py`, `tests/test_advice_claims.py`.

## ADR-090 — One entry point for the BO1 answer checks and one Protect rule

Status: accepted (2026-11-30). Refactor; no behavior change.

### Context
`side_attribution.narration_issues` imported other checks inside the function because two of them, `faint_timing` and
`action_claims`, import `side_attribution`. "Who was behind Protect this turn" was implemented in both `turn_simulator.py` and
`advice_claims.py`, so the engine and the check on its advice could drift apart. `_forme_bases` was private but imported by two
other modules.

### Decision
- `services/answer_checks.py` holds `narration_issues` and `correction_note`. It imports the checks, and none of them imports it.
- `battle_moment.protected_by_turn` is the only production Protect rule. The simulator uses it directly, and the advice checks
  convert its result to base species.
- `battle_context.forme_bases` is public, next to the other roster queries.
- `scripts/coaching_checkup.py` keeps its own reading of the raw log, so the checkup stays independent.

### Alternatives considered
- Sharing only the list of Protect moves: rejected because the rule around it would still be duplicated.
- Moving the advice checks into `answer_checks.py`: not needed to remove the cycle. Their callers already combine the two results.

### Consequences
The flags on 300 stored answers are identical before and after. So are the turn checks, Protect reads and timelines of 98 real
games (same hash). No runtime import cycle remains among the `src/services/*.py` modules (subpackages were not checked);
`evidence_prefetch` imports `ground_truth` only for type checking.

### Files touched
`src/services/{answer_checks,side_attribution,faint_timing,action_claims,advice_claims,battle_context,battle_moment,turn_simulator,ground_truth}.py`,
`scripts/coaching_testbench.py`, `tests/test_bo1_side_labels_and_actions.py`, `.claude/CLAUDE.md`, the skill's
`architecture-debt.md`, `docs/architecture.md`.

## ADR-091 — The API gets its conversation memory from the container; a test enforces the layers

Status: accepted (2026-11-30). No behavior change.

### Context
`src/api/app.py` (ADR-076) imported and created the Firestore and SQLite conversation memories. This broke the rule that only
`services/container.py` knows the adapters. No test checked that rule.

### Decision
- `Container.firestore_memory(project)` and `Container.sqlite_memory(path)` create the memories and return the
  `ConversationMemory` port. The API still chooses which one to use, because that depends on its deployment settings. Each method
  imports its adapter only when called, so the Streamlit app does not load either one.
- `tests/test_layer_boundaries.py` reads every import in `src/{domain,adapters,services,ui,api}`, including imports inside
  functions. It fails if a layer imports one it must not know. `container.py` is the only exception.

### Alternatives considered
- Moving the local/cloud choice into `Settings` and `Container.memory()`: rejected because only the API uses that choice.
- An import-linter dependency: unnecessary for a check this small.

### Consequences
The job store and task queue remain in `src/api`. They belong to the API, so `JobStore` also stays there for now (debt list, P3).

### Files touched
`src/services/container.py`, `src/api/app.py`, `tests/{test_layer_boundaries,test_web_api}.py`, `CONTRIBUTING.md`,
`.claude/CLAUDE.md`, the architect skill and `docs/architecture.md`.

## ADR-092 — Measure the BO1 answers on new games with frozen rules

Status: accepted (2026-11-30); results added 2026-11-30. The protocol below was written before any answer was generated
(#120) and has not been changed.

### Context
The 145-answer result in ADR-088 was measured on answers that had also been used to adjust the rules, so it says nothing
reliable about new games (ADR-089, M.6). That run did not store warnings either.

### Decision: the protocol
- **Games:** the most recent public replays on 2026-11-30, 110 Reg M-B and 110 Reg M-C, in `data/replays/cache/holdout`
  (git-ignored). No replay id appears in the earlier caches, test fixtures or stored reports, and no battle repeats a cached one.
  The testbench rule (a winner, no forfeit, at least 6 turns) leaves 145 games: 88 Reg M-B and 57 Reg M-C. Every eligible game
  is used, with one question each. SHA-256 of the sorted case sources, first 16 digits: `2a7887c2c2f83d88`. Before the run, only
  eligibility, format, rating and duplicates were checked.
- **Run:** one answer per game, gpt-4o-mini with the configured orchestrator, at the commit that merges this ADR. The report
  stores the commit, model, orchestrator, answers and warnings. Failed calls are counted and not repeated.
- **Frozen rules:** prompts, evidence, checks and checkup rules do not change between this commit and the published result. If
  the run finds a bug, it is fixed afterwards and the published numbers stay the same.
- **Main result:** the share of answers that fail at least one check, with a Wilson 95% interval, plus the result for each
  point. Also reported: how many of those answers have a "may contradict the log" warning. Such a warning is counted per answer,
  so it may be about a different error.
- **Flag precision:** every flag is compared with the raw log and, where needed, the engine's evidence. It is classified as
  confirmed, false positive or ambiguous. Flags that depend on our switch rule or a text heuristic are counted separately.
- **Missed errors:** 12 answers with no flag, 4 per question type, are compared with the timeline. They are chosen with
  `random.Random(20261130).sample` from the sorted case ids of each question type, in the order turning, coach_loser, decisions.
  This sample can show which errors the checks miss, but it is too small to estimate their rate.
- **Reader:** Claude, the assistant that wrote the checks, not an independent human expert. Strategic quality is not scored.

### Alternatives considered
- Comparing these games with the 145 old ones as before and after: rejected because the games and the rules both differ.
- An LLM judge as the main measure: rejected for low precision (ADR-086).
- Several answers per game: more expensive, and answers about the same game are not independent.

### Results (commit `a4a020e`, every flag read)
Full tables: `docs/validation/coaching/2026-11-30-checkup-holdout-145.md`. The protocol was followed, and no call failed.

- **Main result:** 14 of 145 answers fail at least one check (9.7%, 95% CI 5.8-15.6%): allies 2, switches 4, alternatives 5,
  validators 2, coaching 2, names 0, turning-point section 1. Of those 14, 11 have a log warning. The other three failed only
  checks that production does not run. The evidence rules passed in all 145 games.
- **Flag precision:** of 17 flags, 11 are confirmed: 6 by the log, 3 by our switch rule, 1 by a text heuristic and 1 by the
  turning-point rule. Six are false positives. Ten of the 145 answers (6.9%) have at least one confirmed flag.
- **Missed errors:** **all 12 unflagged answers that were read contain at least one error.** Examples are advice about the other
  side's Pokemon, moves never shown, advice that was already followed, and wrong causes, KO claims, battle state or turns. The
  sample is too small for a rate, but it shows that 9.7% is the share the checks flag, not the share of answers with errors.
- **Refused answer:** the model refused one custom-rules game because of a Mega used in it. The regulation guard's in-game list
  leaves out battle formes, so it can flag a Mega that was used. The step that caused the refusal was not recorded.
- **Decision:** do not respond by adding a pattern for each phrase. Link each factual claim to evidence before delivery.

### Consequences
Failing a check does not prove an error, and passing every check does not prove an answer is correct. The games are recent
public uploads, not a random sample of all players. After this result, these games count as development data.

### Files touched
`scripts/coaching_checkup.py` (warnings, commit, model, failed calls and overall summary),
`scripts/faithfulness_benchmark/replay_corpus.py` (system trust store), `tests/test_coaching_checkup.py`. Results:
`docs/validation/coaching/2026-11-30-checkup-holdout-145.{json,md}`.

## ADR-093 — Matchups and speed order identify a Pokemon by player and species

Status: accepted (2026-11-30). First P0 finding of the 2026-11-30 audit.

### Context
Both sides brought the same species in 75 of 200 development games (38%). Matchup selection used `GameState.side_of()`, which
gives each species to one player. When both sides had a Garchomp, only p1's counted:

- Garchomp against Garchomp was dropped because the names were equal.
- p2's Garchomp against p1's other Pokemon was dropped as a same-side pair. In the 39 mirror games of a 98-game comparison, 482
  of the 1,224 real cross-side matchups (39%) could not be selected.
- A verdict did not say which player owned each Pokemon.
- Speed results only named the two Pokemon. In a mirror, the decision review could not tell which would move first, so it left
  the order unknown and could miss speed-control options. It did not report a wrong order.

With a replay, the per-move facts already identified Pokemon by player and species.

### Decision
- `Matchup` (attacker player, attacker, defender player, defender) replaces pairs of names in `SelectionPlan`. `MatchupVerdict`
  and the speed results also say who owns each Pokemon.
- The selection model writes each Pokemon's side ("p1 Garchomp"). If it does not, every cross-side pair the names can mean is
  kept. A Pokemon is never given to a player who did not bring it. The existing matchup limit still applies.
- `SpeedComparison.attacker_first` comes from the calculator adapter, which knows both speeds. It is empty for a tie.
  `owned_by()` adds the players after the calculation, so cached results can be reused safely.
- **Roster slot:** the audit proposed player + slot + Pokemon. Within one game, player + species is enough: none of 936 recorded
  or simulated teams repeats a species, and battle slots change during a game. BO3 inference, which follows Pokemon across
  games, keeps participant + roster slot.
- `side_of()` remains for input without player data. Its docstring says that it keeps only one owner for a mirrored species.

### Alternatives considered
- Changing `side_of()` to return several owners: rejected because each caller would still have to choose one.
- Dropping a mirrored name without a side: rejected because it would still lose valid matchups.
- Comparing speed by name plus speed value: rejected because the values can be equal, and the adapter already knows the order.

### Consequences
Evidence before and after, on 98 development games with the real calculator and no model calls (the new fields were ignored):

- **59 games without a mirror:** turn checks, Protect reads and timelines are identical.
- **39 games with a mirror:** all 1,224 cross-side matchups can be selected, up from 742. The speed order of 34 threats is now
  known; none was lost or reversed. One speed-control option was added. Nothing else changed.

Tests cover mirrors, p1/p2 swaps, nicknames, names without a side, and the real calculator (including Trick Room and ties). The
selection prompt changed, but its effect on answers was not measured. This does not fix the text errors found in ADR-092, such
as advice about the other side's Pokemon.

### Files touched
`src/domain/models.py`, `src/adapters/calc/smogon_calc_adapter.py`,
`src/services/{selection_logic,selection_service,adk_orchestrator,langchain_orchestrator,matchup_evaluator,turn_simulator,decision_review}.py`,
`src/adapters/llm/prompts/{selection_system,explanation_system}.txt`, `src/ui/results.py`,
`scripts/faithfulness_benchmark/damage_error_metrics.py`, tests, `.claude/CLAUDE.md` and the architect skill's `ddd-map.md`.

## ADR-094 — A frozen reference set with an independent answer key and labelled claims

Status: accepted (2026-11-30). Step 1 of the audit plan; needed before the coaching-fidelity work.

### Context
ADR-092 showed that the checks miss many errors: all 12 unflagged answers that were read had at least one. Its 145 games are
now development data. The next fidelity work needs two separate things: known errors to build on, and new games for the final
measurement.

### Decision
- **Frozen cases** (`tests/fixtures/reference/cases`): 38 cases with 50 new games: 30 BO1 games and 8 complete BO3 series, split
  evenly between Reg M-B and M-C. The selection rules were set first and used only logs and metadata. No answer was generated.
  The manifest stores hashes of each case and its answer key. Any later run is listed in the reference README. If someone reads
  its answers to guide a change, or changes a rule because of its results, version 1 becomes development data.
- **Independent answer key** (`scripts/reference_set/log_facts.py`): it reads the raw log without importing the product. It
  covers actions, switches, faints, the board and main field effects at each move, and observed damage.
- **Labelled claims** (`claims.json`): 55 exact quotes from stored development answers, each with its evidence. There are 35
  errors (32 BO1, 3 BO3) and 20 correct statements. The 22 BO1 games behind them are stored too.
- **Shared error categories for BO1 and BO3:** attribution, calculation, causality, certainty and advice. A claim gets the first
  category, in that order, that explains the error. BO1 and BO3 keep their own rules.
- **Separation:** the testbench and checkup game picker (`fresh_cases`) leaves frozen games out. A test confirms that no frozen
  replay number appears in the other JSON files under `tests/fixtures` or `docs/validation`.

### Cross-check
Across the whole download pool, the key and the product's parser were compared on 1,212 games that the product accepts and that
have no `replace` line, covering 27,029 moves. They agree on 1,211 games: the winner, turns, Pokemon brought, moves, switches,
faints, board, weather, terrain, Trick Room and Tailwind. The other game has an Illusion user that is never revealed. The parser
resolves it and the key does not, so selection leaves out teams with Zoroark or Zorua. In CI, a test compares these facts, apart
from the switch list, in every frozen game. Move targets and observed damage were not compared with the parser.

**Also found:** 115 of the 1,223 pool games checked use custom rules under an official format name. The product rejects 11 of them for
unsupported mechanics and accepts the other 104, whose legality may differ from the official regulation. The selection leaves
them all out. ADR-089 lists this as open.

### Alternatives considered
- Reusing the 145 games from ADR-092: rejected because their results are already known.
- Using the product's parser as the answer key: rejected because a parser bug would also be in the key.
- Storing each full answer key: rejected because it can be rebuilt from the stored log. The stored hash shows any change.
- Labelling only errors: rejected because a check that flags everything would look perfect.
- Labels from an LLM judge: rejected for low precision (ADR-086).

### Consequences
Claim checks can now be tested on known errors and correct statements without using the frozen games. The labels were not
sampled at random, so their proportions are not error rates. The assistant wrote them, and the user has not reviewed them yet.
Calculation and certainty have one error each, and BO3 has three, which is too few to measure a check on those groups. The key
does not cover abilities, items, status, stat changes or screens. No frozen case has known spreads. This does not change the
product's answers.

### Files touched
`scripts/reference_set/`, `tests/fixtures/reference/`, `tests/test_reference_set.py`, `scripts/coaching_testbench.py`,
`.claude/CLAUDE.md` and the architect skill.

## ADR-095 — A BO1 sentence that still contradicts the log is removed, not delivered

Status: accepted (2026-12-01). First step of the coaching-fidelity work (audit P0-2b).

### Context
After the one correction retry, a BO1 answer that still failed a check was delivered unchanged, with a warning. The user could
read the wrong statement before the warning. `claims.json` (ADR-094) makes it possible to measure the checks on known errors
and known correct statements without the frozen cases.

### Decision
- After the retry, `without_flagged` (`services/answer_checks.py`) removes every sentence that a remaining issue quotes. It keeps
  the list marker of a line, and drops a line left with only markdown. Each removal is listed in the warnings as "Removed from the
  answer because it contradicts the log: ...". An issue that quotes no text, such as the turning turn, or whose quote is not found
  stays as the old "may contradict the log" warning. All three backends use this shared step.
- The "not on the field" issue now quotes the whole clause, not only the Pokemon's name, so the removal finds the right sentence.
- The faint check no longer reads "Hippowdon fainted Player A's Toxicroak" as Hippowdon fainting (ADR-089, item 10). Across 364
  stored BO1 answers, this was the only change in its flags.
- `scripts/reference_set/score_claims.py` scores the checks on `claims.json`: a claim counts as flagged when the product would
  remove its sentence. It calls no model; the engine evidence needs Node.

### Results on the labelled claims (development data)
| | Before | After |
|---|---|---|
| Errors removed | 8 of 35 flagged, but delivered with a warning | 8 of 35 |
| Correct claims flagged | 1 of 20 | 0 of 20 |

By category, 6 of 13 advice errors and 2 of 15 attribution errors are caught. None of the causality, calculation, certainty or
BO3 errors are caught: BO3 reviews do not run these checks. The claims were not sampled at random, so these are not rates.

### Alternatives considered
- Keeping the warning only: rejected because the wrong statement still reached the user first.
- A second retry: rejected; the checks must never loop, and each call is paid.
- Replacing the sentence with the checker's explanation: rejected for now because a false positive would then add a wrong
  statement. The warning names what was removed and why.
- Removing the whole paragraph: rejected because it removes correct content as well.

### Consequences
A known contradiction no longer reaches the user as a statement. A false positive now removes a correct sentence, so the cost of
each false positive is higher. ADR-092 found 6 among 17 flags, and one of those is fixed here. Removing a sentence can leave the
next sentence without its subject. Coverage is still the main gap: 27 of the 35 labelled errors pass every check. The next steps
are checks for advice about the other side's Pokemon, moves never shown and plays already made, then BO3.

### Files touched
`src/services/{answer_checks,ground_truth,advice_claims,faint_timing}.py`, `scripts/reference_set/score_claims.py`,
`scripts/coaching_checkup.py`, tests, `tests/fixtures/reference/README.md`, `.claude/CLAUDE.md`.

## ADR-096 — BO1 advice must be for the advised player's own Pokemon and moves the log shows

Status: accepted (2026-12-01). Second step of the coaching-fidelity work (audit P0-2b).

### Context
After ADR-095, 27 of the 35 labelled errors in `claims.json` still passed every check. The most common kind was advice for a
Pokemon the advised player could not control, such as "Player B should have switched out Farigiraf" when Player A brought
Farigiraf. Advice with a move the Pokemon never used came next: CLAUDE.md §8 already limits advice to confirmed moves.

### Decision
- `services/advice_scope.py`:
  - `own_side_advice_issues` flags advice telling a player to switch out, or Protect with, a Pokemon that only the other player
    brought. The advised player is the last player named before the action, if a modal verb follows the name, or else the player
    in a header such as "Player B should have:" above a list. A mirrored species is never flagged.
  - `unshown_move_issues` flags "X could have used M", "X had the option to set up M" and "using Protect on X" when X never
    used M in the game. Only moves that some Pokemon used in the game are recognized. In the first form, X must come right before
    the advice word: in "Diggersby, whereas it could have used Freeze-Dry", the move belongs to someone else.
- `presence_issues` now also reads "should have used Protect on X" (ADR-089, 3.7 style) when X did Protect on that turn.
- `advice_issues` moved to `answer_checks.py`, the single entry point (ADR-090). The correction note asks for moves the log shows.
- The checkup counts the new issues under items 1 and 3.

### Results
On `claims.json` (development data), the checks now remove 14 of 35 errors, up from 8, and still flag 0 of 20 correct claims:
advice 8 of 13, attribution 6 of 15. On 361 stored BO1 answers, the changed rules add 14 flags and remove none. All 14 were checked
against the log: 9 wrong-side switches, 4 moves never used and 1 Protect already used. (The 4 moves and one
advised player were confirmed independently only after the merge. The conclusion did not change.) A first draft also bound a move to the last
Pokemon before it; on the stored answers this gave 10 false positives, so it was narrowed as described. An existing test caught a
false positive of the new Protect form ("consider replacing Protect on X"), so it requires "use Protect on X".

### Alternatives considered
- Leaving moves to the prompt rule only: rejected because the stored answers break it.
- Any move a Pokemon can learn: rejected because BO1 has no team sheet; the rule is moves the log shows.
- Binding a move to the nearest Pokemon before it: rejected for the false positives above.

### Consequences
"Using Protect with X" is flagged when X never used Protect, even though most Pokemon carry it. That is the product's rule, not
a fact about the battle. A move no Pokemon used, such as an unseen Tailwind, is not recognized, so that advice still passes.
Causality, calculation, certainty and BO3 errors are still not caught.

### Files touched
`src/services/{advice_scope,advice_claims,answer_checks,ground_truth}.py`, `scripts/{coaching_checkup,coaching_testbench}.py`,
`scripts/reference_set/score_claims.py`, tests, `.claude/CLAUDE.md`.

<a id="decision-097"></a>

## ADR-097 — BO1 reviews are written by code; the model only selects the facts

Status: accepted (2026-12-01). The user chose this format. Third step of the coaching-fidelity work (audit P0-2b).

### Context
After ADR-096, 21 of the 35 labelled errors still passed every check. Their wording varies too much for one rule per phrase
(ADR-010, ADR-092). Two prototypes on the 22 development games (gpt-4o-mini, one run each) let the model select facts from a
catalog and add a comment:

- **Comments limited to names and numbers in the facts:** of 85 points, 23 were flagged automatically (possibly with false
  alarms). Reading found at least 20 more with clear errors, such as "secure a KO" next to a guaranteed 2HKO, swapped sides and
  plays already made.
- **Comments with no names, numbers or KO claims:** of 135 points, 67 comments were rejected. Most of the rest were generic.

Only the text written by code was reliable. The user chose facts and reasons written by code, with no free comment.

### Decision
- **Catalog** (`services/review_facts.py`): key plays, lost actions, changes, the result, the turning point and the leads. Each
  fact has a computed reason. The advice is for the players the question names. Otherwise it is for both players if the question
  says so, or else for the loser.
- **The model only selects:** it returns `{"fact_ids": [...]}`. Unknown ids are dropped. An unusable reply gets one correction, then
  the most important facts are used. `review_answer.py` writes the whole answer. It always shows the turning turn's main play when
  the question asks about it, and the top advice if there is any. With no facts, the model is not called.
- **Advice rules:** an engine alternative is not advice by itself. Without these rules, the 22 games had 129 defensive options
  and 1,515 alternatives.
  - *Another move or target:* only if the engine's KO text is exactly "guaranteed OHKO", the move used knocked out no opponent
    and was not a guaranteed OHKO itself. It is left out if:
    - the move is conditional, delayed, below 80% accuracy without the right weather, or could hit its own partner;
    - the target fainted, was hit earlier or had used Substitute, or an opponent switched in, redirected or guarded that turn;
    - the Pokemon may have been locked or restricted, or held a Choice item;
    - the replacement could change who acts first. A status or priority move is replaced only if no opponent acted later.
  - *Protect:* only if it would have blocked the exact move that knocked the Pokemon out later that turn, and the Pokemon had not
    used a Protect-type move on the turn before. *Switch:* only if the Pokemon was knocked out later that turn, was not known to be
    trapped, and the projected damage is above 0%. 0% only means that no move able to hit the switch-in was shown.
  - Neither a move nor an option is advised when the action itself knocked out an opponent.
  - *Speed control:* never on the last turn or for a Pokemon that fainted that turn, and each piece of advice appears once.
  - *Leads:* a turn-1 switch option with all four leads on the field, no field conditions and the lead at full HP.
  - *Main threat:* the opposing Pokemon whose moves made at least two knockouts.
- **Routing** (`reviews_this_game`): questions about the game are the default. Only questions clearly about something else
  (hypotheticals, matchups, sets or the metagame) keep free text, the agents' tools (ADR-028) and the checks from ADR-095 and 096.
- **Prompt leak fixed:** `explanation_agent_addendum.txt`, used in every mode, held a copy of the BO3 contract. It was removed. The BO3
  file already had the same text. `explanation_system_prompt` now puts the tool rules before the mode's rules, so each mode's
  contract still comes last.

### Validation (development data; the frozen cases were not used)
- **Independent log reader:** in 260 games, it checked 3,287 moves, 1,299 knockouts and 1,257 loss counts in the facts. It also
  checked 58 replaced moves and 65 later knockouts in the advice. All 21 disagreements are in 4 games whose log reveals a
  Zoroark's Illusion, which the reader cannot resolve (ADR-094). They do not show which side is right. The other 256 games have
  none. This does not check damage, reasons based on engine projections, or whether advice is good.
- **Reading the advice:** the first rules gave 40 suggestions in the 22 games. Reading them showed bad advice, such as replacing
  Protect with a slower attack. The stricter rules left 19, and 11 games had none. With the main-threat fact, all 22 have at least
  one. In 100 games, reading the advice (not the main threats) led to the 0%, full-HP and accuracy rules. Of the 260 games, 245
  have at least one change, in a run where advice could be for either player.
- **Full product (ADK, gpt-4o-mini) on the 22 games:** before the prompt fix, only 1 of 22 first replies was usable, because 21
  used the BO3 key `claim_ids`. The other 21 needed a second paid call. After it, all 22 were usable on the first call. No run
  used the fallback. The turning-turn rule was added after these runs and is covered by tests. The existing text checks, without
  the KO and switch checks, found nothing in the 22 answers.
- **BO3 after the prompt change:** one live series had no contract rejection and no fallback. This shows that the contract works.
  It does not show that quality is unchanged.

### Alternatives considered
- Verified facts plus an "Interpretation (not verified)" section: rejected by the user, because it could still be wrong.
- Keeping free text and adding checks: rejected by the user and for the reasons in ADR-092.
- Code selects everything, with no model: kept only as the fallback, because it cannot follow the question.
- Falling back to free text when the catalog fails: rejected because it would bring the errors back without notice.
- Using code-written reviews for every question: rejected because it would remove hypotheticals, sets and metagame questions.

### Consequences
A BO1 review cannot contain a claim made up by the model. It can still be wrong if the parser, the engine, an assumed set or a
rule is wrong, and the model can select facts that are less useful. Selection was read in some answers but not scored.

- **Language:** these answers are in English even when the question is not. Free text answered in the question's language.
- **Style and coverage:** answers are less conversational. Many sound plans have no rule, so they are not suggested.
- **Not modelled:** the list of priority moves does not cover every ability that changes priority (such as Gale Wings or
  Triage). Unrevealed items, such as Focus Sash, can still make a projected KO wrong.
- **Routing uses keywords**, so a mixed or unusual question can take the wrong path. Free text can still contain errors.
- **`claims.json`** labels model prose, so `score_claims` now measures only free-text checks. The checkup and testbench also
  read prose and need to be redesigned for this format (next task).
- BO3 free text is unchanged.

### Files touched
`src/domain/{review_facts,models}.py`, `src/services/{review_facts,review_answer,ground_truth,analysis_service}.py`,
`src/services/{adk_orchestrator,langchain_orchestrator,bo3_narrative_validation}.py`, the BO1 and agent prompts, tests, README,
architecture docs and the BO1 diagram, `.claude/CLAUDE.md` and the architect skill.

## ADR-098 — One explanation mode per request, chosen in one place

Status: accepted (2026-12-01). The user approved splitting the modes before the BO3 free-text work.

### Context
The explanation stage has three output contracts: fact ids for BO1 reviews (ADR-097), prose for other BO1 questions, and
verified claims for BO3 game reviews. No single value said which one applied. ADK and LangChain fixed the prompt when the
pipeline was built (`series=True`), while the input, validation and native backend checked `series_context`, `review_catalog` or
`bo3_claim_plan`. Nothing ensured that they agreed. Mixed contracts had already caused a real bug: a BO3 contract in the BO1
prompt doubled the paid calls (ADR-097).

### Decision
- **One choice:** `explanation_mode(request, game_state)` returns `BO1_REVIEW`, `BO1_FREE_TEXT` or `BO3_REVIEW`. It needs the game as
  well as the question, because a team without a log has no game to review.
- **Checked data:** `AnalysisEvidence.mode` is required. Evidence whose series data or review catalog does not match its mode is
  rejected when it is built.
- **One module:** `services/explanation.py` holds the choice, prompts, inputs and text validation. They were moved out of
  `ground_truth.py`, which still runs the regulation and log checks. `explain_champions_only(bo3=...)` became
  `explain_champions_only` for BO1 free text and `explain_bo3` for BO3.
- **Agents:** ADK and LangChain build one explanation agent per mode and pick it with `evidence.mode`. The `series` flag was removed
  from both backends and the container. The number of model calls does not change.
- **Still shared:** the parser, engine, evidence, regulation check and all three backends.

### Validation
- **Same requests and answers:** a fake model recorded each backend before and after the change. For each backend, it covered the
  22 development games (reviews), 12 free-text runs on 4 games, one team without a log, and one BO3 series with and without
  inference. Most first replies were deliberately invalid, to trigger corrections. All 111 runs and 357 calls were
  identical: system prompts, messages, tool names, the native backend's JSON flag, answers and warnings. No paid calls were
  made. This does not cover inputs outside that set or tool calls made by a real model.
- **Build time** (median of 15, test fakes): ADK went from 4.8 to 5.4 ms and LangChain from 11.1 to 22.5 ms.
- New tests check the choice of mode, reject mismatched evidence, and check that one ADK or LangChain pipeline sends the right
  prompt in all three modes. Full suite: 1247 passed, 1 skipped.

### Alternatives considered
- Separate BO1 and BO3 pipelines: rejected because every engine, parser and evidence fix would be needed twice.
- Inferring the mode from the evidence fields: rejected because building those fields already needs the choice.
- A class per mode: not needed for three small sets of functions.

### Consequences
Adding a mode means adding its rules, input and validation. A missing rules or input entry raises an error, but a new mode without
its own validation would use the BO1 free-text checks. All three BO1 and BO3 agents are built for each pipeline, even though a
request uses only one.
BO1 reviews still use the long shared prompt; the next change gives them their own.

### Files touched
`src/domain/models.py`, `src/services/{explanation,ground_truth,evidence_prefetch,review_facts,series_analysis,container}.py`, the three
backends, tests, `docs/architecture.md`, `.claude/CLAUDE.md` and the architect skill.

## ADR-099 — BO1 reviews have their own short prompt and no tools

Status: accepted (2026-12-01). Second part of the mode split (ADR-098).

### Context
A BO1 review only asks the model for fact ids. Even so, agents received about 35 KB of instructions, almost all for writing prose and
using tools. The review contract came last and told the model to ignore them. This cost tokens on every call, and the
instructions could conflict again (ADR-097).

### Decision
- BO1 reviews use only `explanation_bo1_review.txt` (1.6 KB), in all three backends. The shared rules, the tool rules and the
  free-text answer structure are left out, and the review contract was removed from the free-text prompt.
- `explanation_tools` gives the BO1 review agent no tools. BO1 free text and BO3 still share the common and tool rules.
- The prompt says that ids come only from `review_catalog.facts`, that the result, turning point and leads have no id, and that a
  coaching answer also needs the plays and lost actions that show what went wrong.

### Validation (the 22 development games; the frozen cases were not used)
Full product, ADK and gpt-4o-mini. Each prompt was run twice on the 22 games, because the same prompt gives different choices from
run to run. Scores use the model's first reply. All runs had the same catalogs, with no tool calls or second model calls.

Before any run, the checks were fixed: each choice must fit its question type, wherever the catalog allows it. A new prompt
would pass if every first reply was valid and it met at least as many checks as the lower old run.

**The first draft passed but was worse.** It met 38 of 40 checks in both runs, against 36 for the old prompt. But coaching answers
fell from 4.3-4.7 facts to 1.5-1.7 and the model chose no key plays for them. It also used ids that do not exist 4 and 5 times,
mostly `turning_point`. The prompt was corrected, and two requirements were added **after seeing these results**: at least one key
play in coaching answers (10 more checks) and no unknown ids.

| | Old prompt | First draft | Final prompt |
|---|---|---|---|
| Valid first replies | 22, 22 | 22, 22 | 22, 22 |
| Original checks met, of 40 | 36, 36 | 38, 38 | 37, 38 |
| All checks met, of 50 | 45, 45 | 38, 38 | 47, 48 |
| Unknown ids (code drops them) | 0, 0 | 4, 5 | 0, 1 |
| Facts shown per coaching answer | 4.3, 4.7 | 1.5, 1.7 | 5.3, 5.0 |
| Replies over a section limit (code trims them) | 6, 5 | 4, 4 | 6, 7 |
| Typical first reply (median, seconds) | 1.69, 1.63 | 1.39, 1.37 | 1.61, 1.64 |

The final prompt meets the original rule but **not** the no-unknown-ids requirement: one run had one unknown id. It was not tuned
again for that single case.

- **More lost actions:** coaching answers show 10 or 11 of the advised side's 12 lost actions, up from 4 to 6. They also show 4 to 6
  of the other side's, up from 2 or 3. Turning-point answers show 8 to 10 of the other side's, up from 4 or 5. These help the
  loser less.
- **Speed:** there was no clear gain. Token use was not measured.
- **Reading:** six pairs of old and new answers were read in full.
- **Other backends:** LangChain and native were each run once on 6 games with the final prompt. All first replies were valid.
- **Requests** (the same fake-model recording as ADR-098): BO3 is byte-identical in all three backends. In free text, only the
  review contract and the blank lines around it are gone from the prompt. Review messages are unchanged, and their system prompt
  is at most 1.7 KB. Review agents have no tools. All 111 fake-model answers are the same.

These are small counts from games used during development, so they do not prove that the choices improved. Two runs of the same
prompt also do not cover all of its variation. The checks measure whether the choice fits the question, not whether it is good
coaching. Other models, including Gemini, and other question wordings were not tested.

### Alternatives considered
- Keep the long prompt and only remove the tools: rejected because the prose rules would still conflict with the contract.
- Shipping the first draft because it passed the rule: rejected after looking at what the answers showed.

### Consequences
Changes to the free-text rules no longer affect BO1 reviews. Rules that should apply to both must be added to both. Checks of
selection quality must look at what each answer shows, not only at whether it meets a minimum. The testbench redesign needs to
include this.

### Files touched
`src/adapters/llm/prompts/{explanation_bo1_review,explanation_bo1_structure}.txt`, `src/services/{explanation,adk_orchestrator,
langchain_orchestrator}.py`, tests, `docs/architecture.md`, `.claude/CLAUDE.md` and the architect skill.

## ADR-100 — The turning point reads HP once the turn is really over

Status: accepted (2026-12-01). Found by the independent log audit for the testbench work, and corrects ADR-079.

### Context
ADR-079 says each side's HP is read at the end of every turn. In practice, it used the HP recorded before the turn's last move,
plus that move's direct hits. Everything after that was missing: recoil, healing moves, berries, weather, poison and other
residual effects. Some of it was counted on the next turn instead, and the last turn never counted it. The error could change
both the printed HP and the turn chosen. No earlier check saw this, because the testbench used the engine's own turning point as
its reference.

### Decision
- The parser already saved HP at the end of each turn for the replay panel. `BattleOutcome.hp_by_turn` now exposes it. The last
  turn uses the final HP in the log.
- `turning_point.py` reads `hp_by_turn`, and the partial reconstruction was removed. The rule and its 50% margin do not change.

### Validation
- **Independent reading:** a separate reader, which imports nothing from `src`, recomputed the HP totals, the number of Pokemon left
  and the chosen turn. It used 1,149 cached public games, with no frozen game and none of the players in those games. 12 use
  mechanics the product refuses. Of the other 1,137, 1,045 have a turning point.
  - **Before:** the turn was wrong in 89 games (8.5%). In 323 more, the turn was right but at least one HP total was wrong.
  - **After:** 5,225 checks, no differences.
- Four disputed games were checked by hand in the raw log, and the independent reading was right in all four. The causes were recoil,
  `Recover`, a Sitrus Berry and a turn just below the 50% margin.
- New tests cover recoil, end-of-turn damage, berries, healing moves, a changed turn and the last turn.
- These are public games, not a random sample of all games, so 8.5% is not a rate for every user.

### Consequences
- BO1 reviews, BO1 free text and the turning-point check now use the corrected turn. BO3 reviews do not use it.
- Turning-point figures and scores from earlier reports were measured against the old turn. Do not compare them with new runs.
- `hp_by_turn` is not added to any prompt.

### Files touched
`src/domain/models.py`, `src/adapters/parsers/showdown_log/state.py`, `src/services/turning_point.py` and
`tests/test_turning_point.py`.

## ADR-101 — A blocked knockout shows the blocker's HP

Status: accepted (2026-12-01). Found by the same log audit as ADR-100.

### Context
A block can avoid a knockout even when the projected damage is far below 100%, if the blocker's HP is low. The review left out that
HP, so "44.1-51.6% damage (guaranteed OHKO)" looked like an error. The engine's result was based on the right HP. Only the text
left it out. In the audited games, 649 blocks in 444 of 1,137 games had this problem.

### Decision
A block that avoided a possible knockout now starts with the blocker's HP, such as "Pelipper had 40% HP." The HP comes from
`target_hp_before_percent`, which the engine already used.

### Validation
- The same independent audit was run on 1,137 games with the real engine. All 649 blocks now show the HP, and it matches the log
  within one point. With ADR-100 included, the audit makes 103,727 checks on 18,156 facts. It went from 1,186 differences to none.
- It checks engine figures for consistency only, not whether the projected damage or the advice is right.
- A new test checks the exact text.

### Files touched
`src/services/review_facts.py` and `tests/test_review_facts.py`.

<a id="decision-102"></a>

## ADR-102 — A testbench of real games that audits every fact

Status: accepted (2026-12-01). The user asked for more real games, with names hidden, and for better tests.

### Context
The testbench missed errors for three reasons:
- **Size and variety:** it used 3 recorded BO1 games, game 1 of 3 series, and 4 of the 23 public series already stored. Its unseen
  games left out forfeits and games shorter than 6 turns, and it had only three BO1 questions.
- **Wrong target:** its checks looked for mistakes in model prose. Since ADR-097, code writes BO1 reviews, so those checks had
  almost nothing to find.
- **No independent reference:** it used the engine's own turning point as the right answer, so it could not see ADR-100's error. In
  ADR-099, an answer met minimum checks while showing far fewer useful facts.

### Decision
- **Real games** (`scripts/testbench_corpus.py`, `tests/fixtures/testbench`): 249 public games in 220 cases. The random `sample` is the only
  group used for rates. `hard` covers rare situations, including mechanics the product must refuse. `series` has complete BO3
  series. Frozen games, and all other games by their players, are left out.
- **Privacy:** only an allow-list of battle lines is stored. Names, nicknames, replay numbers, links, avatars and real times
  are removed or replaced. The build stops if it finds a private string from the originals. Older fixtures still have replay
  numbers: removing them now would not remove them from the git history, which is kept.
- **Fact audit** (`scripts/review_audit.py`, `battle_log.py`): its own log reader checks every fact in the catalog, shown or not, as
  well as the result, leads and turning point. It imports nothing from `src`. A text it does not recognize is reported as `unread`.
- **Selection** (`scripts/review_selection.py`): 17 questions, 4 of them free text. For each one, the testbench compares what the model
  chose with what the answer shows. Needs that no catalog fact can meet are reported as `unavailable`.
- **Judge** (`scripts/review_testbench.py`): it compares the real selection with a deliberately worse one, in an order that
  varies by case. How often it prefers the real one says whether the judge can be trusted, not whether the advice is good.
- **Reports and checkup:** groups and answer types never share a rate, and answers in the wrong mode are counted. Text checks
  apply only to text the model wrote. The checkup uses the stored sample by default and adds items 8 (facts) and 9 (selection).
  It skips the names item for stored games, where it could never fail. Those games are checked by tests instead.

### Validation
- **Finding errors:** in 1,137 public games, the audit found ADR-100 and ADR-101's errors (1,186 differences). After both fixes, its
  103,727 checks found none, and it read all 18,156 facts. Four of the disputed turning points were also checked by hand.
- **The audit can fail:** tests change each kind of fact to make it wrong, and all 28 wrong versions are caught. One change that
  stays true is accepted. Unknown texts are reported.
- **The audit was wrong first:** it did not recognize an Illusion in two games, and it did not allow for knockouts that also need
  damage after the hit, such as a sandstorm. Both were fixed in the audit, and the product did not change.
- **Anonymization:** it did not change any move, HP value, knockout or result in 263 games of an earlier, larger selection, and the
  build found no private string. Tests check every stored line, that no game is repeated, and that none is in the frozen set
  or in older fixtures.
- **In CI:** the tests check the facts of every stored BO1 game with a fake damage engine, so checks on engine figures are
  skipped. They also check that refused games are refused and that all series are valid. With the real engine, the checkup
  found no failures in the sample or in the hard games.
- **First live run (14 answers):** it already found two things the old testbench could not: a play the model chose was cut from the
  answer, and one question had no facts about speed control. The full run is reported separately.

### Alternatives considered
- Only adding more games: rejected because prose checks would still find almost nothing in code-written reviews.
- Keeping replay numbers so readers can open the original: rejected because the page shows the players' names.
- Downloading the games at test time: rejected because tests would need a network and public replays can disappear.
- Scoring selections from 1 to 5 with a judge: rejected because there would be no way to check the judge.

### Consequences
- A new or reworded fact needs a matching audit format, or the corpus tests fail.
- The stored games add about 1.4 MB of text. Changing them makes earlier runs impossible to compare.
- The audit cannot judge strategy or the engine's projected damage. The questions are ours, not real users' questions.
- These are development games. They do not replace the final measurement on the frozen cases.

### Files touched
`scripts/{battle_log,review_audit,review_selection,review_testbench,testbench_corpus}.py`, `scripts/coaching_{testbench,checkup,report_html}.py`,
`tests/fixtures/testbench`, tests, README, `docs/architecture.md`, `.claude/CLAUDE.md` and the architect skill.

## ADR-103 — Judges get the model's evidence, and code decides whether a claim is wrong

Status: accepted (2026-12-01). Corrects the testbench after its first full run (ADR-102).

### Context
Reading the answers from that run against the logs showed that some results came from the testbench, not the product:
- **Missing evidence:** the 1-5 judge did not receive the usage data that the model had. It gave the 11 answers about common items
  a mean of 1.45 for `grounded`. But all 22 item percentages that could be extracted, from 8 of those answers, match the usage
  files.
- **Wrong comparison:** in BO1 free text, damage for hypothetical situations was compared with the damage in the log.
- **Missed errors:** 11 answers said what would change if a Pokemon had held a Focus Sash. The Sash works only from full HP. Checked
  by hand against the logs, 10 claim a benefit that the log rules out, and the other does not say what the Sash would do. A Sash
  would not have prevented any knockout in these games. The text checks found nothing, and the judge's mean `grounded` score was 2.91.
- **Lost replies:** the report did not keep the model's replies. It also did not separate a valid empty choice ("no fact answers
  this") from an unusable reply.

### Decision
- The judge now also receives the usage data for both tiers and the stored summaries of tool results. BO1 free-text damage is no
  longer compared with the log.
- **Focus Sash check:** the log says whether a Sash could have helped (`sash_reference`). The grader model only reports what the
  answer says and quotes it. Code checks that the quote is in the answer, then decides whether the log rules it out
  (`check_sash_claim`). A missing or changed quote is `unverified`, never an error.
- Reports keep the model's replies and count `chose_nothing` apart from unusable replies.

### Validation
- **Usage:** regrading the same 11 answers raised their mean `grounded` score from 1.45 to 4.73. Stored answers had no tool results,
  so the new judge did not see any.
- **A first attempt failed:** given the log's proof and asked whether the answer agreed, gpt-4o said "yes" for 10 of the 11 answers and
  matched only 1 hand label. This verdict was removed.
- **Focus Sash:** the new check matches all 11 hand labels, made before it existed. It flagged none of 11 control answers with the
  right conclusion. The controls were easy, because they copy the proof almost word for word. All 11 games have the same truth (the
  Sash does not help), so this is not an accuracy rate, and the check has not been tested on real answers where the Sash does help.
- **The 1-5 scores still miss errors:** after the fix, the same Focus Sash answers got a mean `grounded` score of 3.09, higher than
  before, although 10 were wrong. Do not use this score to decide whether facts are right.
- Full suite: 1793 passed, 1 skipped.

### Alternatives considered
- Asking the judge to compare the answer with the proof: rejected, because it failed as described above.
- Regular expressions for the Sash claims: rejected because the wording varies too much (ADR-092).
- Generating the 43 answers again: not needed, because only their grades were wrong.

### Consequences
Scores from before this change are not comparable for BO1 free text. Each Focus Sash answer needs one more grader call. Other
free-text facts still have no such check.

### Files touched
`scripts/{coaching_testbench,review_selection,review_testbench}.py`, tests and `.claude/CLAUDE.md`.

## ADR-104 — A move's usage is the share of sets that have it

Status: accepted (2026-12-01). Found while building the code-written answers for usage questions.

### Context
In the usage files, each set counts once in abilities and items, but four times in moves, because it has four moves. `ChaosAdapter`
divided each move by the total of all moves, so every move showed **a quarter of its real usage**. For example, 96.4% of Infernape sets
have Fake Out at the top Reg M-B tier, but the product used 24.1%. Items and abilities were right. The old test could not catch this,
because its data was impossible: Fake Out had a weight of 3,000 with only 1,000 sets.

### Decision
Divide moves by the weight of all sets, which is the abilities total. Items and abilities do not change. Nothing in `data/chaos` was
edited.

### Validation
- **Raw files:** for both regulations, at the top and lowest tiers, every Pokemon with data has four move slots per set. In all
  four files, only empty slots go above 100% of sets. They were already left out.
- The corrected test uses four move slots per set and fails with the old code.

### Consequences
- The order of each Pokemon's moves and the damage calculations do not change, because neither uses these percentages.
- Move percentages in the model's context and tools are now four times higher, so earlier answers and reports that quote them are
  wrong. The 22 item percentages checked in the 2026-12-01 report are still right.
- `smogon_dex_adapter` reads its shares from another source and was not changed or checked.

### Files touched
`src/adapters/chaos/chaos_adapter.py`, `src/domain/models.py` and `tests/test_chaos_adapter.py`.

<a id="decision-105"></a>

## ADR-105 — Item, matchup and usage questions are answered by code

Status: accepted (2026-12-01). First fix from the 2026-12-01 validation, approved by the user: code decides what can be proved.

### Context
In that run, 10 of 11 Focus Sash answers claimed a benefit the log rules out, and the product's checks found none. Reading the other
free-text answers showed the same kind of problem:
- **Sets:** a Choice Scarf next to Protect or Calm Mind, and "256 HP / 256 SpA", although Champions allows at most 32 per stat.
- **Matchups:** a Pokemon that needs three hits would win "before" the other can respond, 67-80% damage had a "62.5% chance to OHKO",
  and a winner was named with no figure for its damage.

There are too many ways to word these mistakes for one text rule each (ADR-092). But all four kinds of question in that run can be
answered from the log, the engine or the usage data.

### Decision
- **New mode, `BO1_LOOKUP`:** `parse_lookup` recognizes three kinds of question: another item, a one-on-one matchup, and usage or sets.
  The whole question must match. Any extra condition, such as "with Tailwind up", sends it to free text. `LookupAnswers` writes
  the whole answer and the explanation model is not called. The earlier matchup-selection call still happens.
- **Item:** a Focus Sash is checked against the HP before the knockout. For other items, the engine recalculates each action. If the
  Pokemon's item is unknown, the comparison starts from no item, and other Pokemon never get an assumed Berry. Otherwise, a
  difference could come from the assumption. A Choice item lists the moves it would have blocked. Items that can be used up,
  a Mega Stone holder, and items missing from the engine's Champions list (such as Choice Band) are explained, not calculated.
- **Matchup:** code shows each side's damage, hits and speed. It names a winner only when the faster one surely knocks out the other
  before it acts, and no priority move, item or ability that the rules know about can stop it. Otherwise, it can only say who is
  ahead by the numbers. It leaves out hit counts when a one-time effect, such as a Berry, is part of the calculation.
- **Usage:** code shows the real shares, and each Mega separately. Data for a base form is never shown as its Mega. It says that common
  does not mean best, and shows what the Pokemon revealed in this game.
- **Engine names:** the new `dexNames` command lists the engine's items and abilities, because an unknown item could change nothing
  without any error.
- **Other questions** still use free text, with a notice that only some claims are checked. The notice is added to the result, so it
  never enters the conversation memory.
- **Testbench:** `scripts/lookup_audit.py` checks the answers without importing `src`. The four old free-text questions are now
  lookups, and two open questions were added so that free text is still measured. Results include the mode.

### Validation
- **Every Pokemon:** for all 1,505 Pokemon in the 197 stored BO1 games that can be analyzed, the Focus Sash answer agrees with the
  independent reading of the log.
- **Real engine, no model:** all four testbench questions, wherever a game could answer them, gave 777 questions. All were recognized.
  There were 8,364 checks, no problems and no unread answers.
- **Full product** (ADK, gpt-4o-mini, 37 hard games): every lookup and review used the expected mode. The 8 lookups passed all 80
  checks and took 2.8 s on average. The free-text answers (4 of them to the new questions) are not measured by this change.
- **Reading the answers found problems the audit could not:**
  - The first version named 32 winners. Their arithmetic was right, but several conclusions were wrong. Snarl weakens the next hit,
    Kingambit often has Sucker Punch, "no move to compare" was read as no damage, and Rage Fist was left out because the engine
    could not calculate it. Only a sure first-hit knockout now names a winner: 1 of 176 matchups, which was read by hand.
  - When the item was unknown, a comparison could start from an assumed item, and the base form's usage could appear as a Mega.
- **Checks that cover more cases found more:** Ditto copying Scrafty-Mega needed no Mega Stone, and Meowstic becomes Meowstic-M-Mega,
  which the first Mega fix missed. A usage question asked for a player's name when both had the Pokemon. The audit also skipped some
  usage lists without saying so; now it must read all of them.
- Full suite: 2045 passed, 1 skipped. All 42 Node tests pass.

### Alternatives considered
- More text checks: rejected for the reason above.
- Letting the model comment on the code's answer: rejected, because comments were wrong or empty before (ADR-097).
- Naming the winner of a longer exchange with a list of abilities to avoid: tried and removed. It missed moves, and the list
  would never be complete.

### Consequences
- These answers are in English, less conversational and often say that the numbers do not settle the question. They need one
  fewer model call.
- The engine can still be wrong, for example about type changes (the next fix). Details the log does not show are assumed, and the
  answer says so.
- The questions must be in English and use one of the known wordings. Others still use free text, where mistakes remain possible.
- "Moves that it could not have chosen" follows the logged moves. It does not cover moves called by other moves or an item lost
  or received during the battle.
- The questions changed, so this testbench is not comparable with the 2026-12-01 run.

### Files touched
`src/domain/{lookups,models,interfaces}.py`, `src/services/{lookup_questions,lookup_answers,explanation,ground_truth,turn_simulator,
review_facts,container}.py`, the ADK and LangChain backends, the calculator and its adapter, the testbench scripts, tests, README,
architecture docs, the BO1 diagram, `.claude/CLAUDE.md` and the architect skill.

## ADR-106 — The engine uses types changed during the battle

Status: accepted (2026-12-01). Second fix from the 2026-12-01 validation.

### Context
Protean, Libero, Soak, Reflect Type and other effects can change a Pokemon's type. The engine always used its original types. In one
game, Protean had made Meowscarada Electric, so Aura Sphere was no longer super effective. The engine projected 77.8-91.5%, but the
log shows 44%. The fact audit only checks engine figures for consistency, so it could not find this.

### Decision
- **Parser:** `MonState` records changed types at each move. Switching, a new forme or Transform restores the Pokemon's own types.
  After Reflect Type, the types are `unknown` until the log shows them at the end of the turn. An added third type is also `unknown`.
- **Protean and Libero:** their bonus ends once they change the type. It comes back when the Pokemon enters, Mega Evolves or
  transforms. Their first move still gets the bonus, because it starts before the type changes.
- **Engine:** the changed types replace both of the Pokemon's own types. `@smogon/calc` merges the override into its own type list, so
  `["Electric"]` alone became `["Electric", "Dark"]`. A single type is now padded with `???`, which is neutral to every move.
  `unknown`, three or misspelled types are refused, never guessed, so that calculation is left out.

### Validation
- **Against observed damage** (real engine, every usable downloaded game with a type change): 100 games, one of them refused for other
  mechanics. Of the 1,615 earlier damage checks in the other 99, 96 projections changed and one is no longer calculated. Of those 96, 41
  can be compared; the rest were knockouts, blocks, critical hits or had no damage to compare.

  | | Old | New |
  |---|---|---|
  | Within 2 points of the observed damage | 0 of 41 | 26 of 41 |
  | Closer to the observed damage than the other version | 2 | 39 |

- **The hits where the new version is farther** (2): for Play Rough, White Herb had removed an Attack drop, but the parser
  does not apply that yet (fixed separately). Two errors had partly canceled each other out. The Bellibolt hit was not explained.
- **In the same games, Protean or Libero worked once per stay on the field in 81 of 84 stays.** In the other 3, Greninja Mega Evolved
  between the two activations. The first version of this fix, and its test, wrongly kept the ability used after a Mega.
- New Python tests cover each log format, when types and abilities are restored, and whether the types reach the engine. New Node tests
  cover replacing both types, the attacker's bonus and refused types.
- Observed damage also depends on assumed sets, so the old and new versions can both be wrong for other reasons.

### Consequences
- Damage checks, alternatives, incoming threats and Protect reads use the changed types, and so does the advice built on them.
- BO3 spread inference still leaves out hits after a type change, as before. Matchup lookups start from each Pokemon's own types.
- Protean's type change is only known after the log shows it, so projections of a future move do not include it.

### Files touched
`src/domain/models.py`, the Showdown log parser, `src/services/battle_moment.py`, `src/adapters/calc/smogon_calc_adapter.py`,
`node_calc/src/calcEngine.js` and tests.

## ADR-107 — Stat stages that are cleared, set, swapped or inverted are applied

Status: accepted (2026-12-01). Found while checking ADR-106 against observed damage.

### Context
The parser read normal stat changes and Psych Up, but ignored every other line that changes stages: White Herb (68 of the 1,149
downloaded games), Belly Drum (3), Curious Medicine (3), Haze, Clear Smog, Power Swap, Heart Swap, Topsy-Turvy and Spectral Thief.
For example, the engine kept an Intimidate drop after White Herb had removed it, and never used Belly Drum's +6 Attack.

### Decision
Each line becomes the stage changes it causes. Psych Up now uses the same rule. The log state and the damage calculations read
these changes, so they stay the same as each other. Haze affects every Pokemon on the field.

### Validation
- **Against observed damage** (real engine, 80 downloaded games with one of these lines; 1,324 damage checks): 102 projections
  changed. 40 can be compared. The rest were knockouts, blocks, critical hits or had no damage to compare.

  | | Old | New |
  |---|---|---|
  | Within 2 points of the observed damage | 2 of 40 | 24 of 40 |
  | Closer to the observed damage than the other version | 4 | 36 |

- Play Rough, farther after ADR-106, is now closer than it was before this fix (37.2-44.2% against 35% observed). The 4 hits where the
  new version is farther were not traced. Observed damage also depends on assumed sets.
- Tests cover every command, both in the log state and in the calculation. The downloaded games only have White Herb, Belly Drum, Psych
  Up and Curious Medicine, so the others are only covered by these tests.

### Consequences
Damage checks, advice and Protect reads use the correct stages. The model's timeline also lists these changes, like any other stat
change. Stages passed by Baton Pass are still not tracked. BO3 spread inference still leaves out hits after most of these lines.

### Files touched
`src/adapters/parsers/showdown_log/handlers/conditions.py` and tests.

## ADR-108 — A long BO3 series still gets an answer

Status: accepted (2026-12-01). Third fix from the 2026-12-01 validation. Extends ADR-061 and ADR-063.

### Context
One of the 18 stored series failed: its summary was 188 bytes over the 100,000-byte limit after every reduction, so the user got
no answer. After the recent fixes, it was 234 bytes over. Three other summaries were above 90,000 bytes, so other long series
could fail too. The largest part was the spread findings before and after every game: 52 KB in the series that failed. The
last checkpoint already has every interval narrowed so far.

### Decision
- **Only when nothing else fits,** leave out earlier spread checkpoints: first the ones before each game, then all but the last.
  Battle text, turns and the last checkpoint stay complete, and the limit does not change.
- **Declared:** the context says how many were left out. The prompt says that this does not mean nothing was known then, and that
  the last checkpoint also uses later games, so it cannot be used to judge earlier decisions.
- **If it still does not fit,** the summary shows the verified findings and the real reason. Before, this was an error. The old
  notice, "did not pass evidence validation", would have been false. Without verified findings (inference off), the error stays,
  because there is nothing to show instead.
- `ContextTooLargeError` tells this limit apart from provider errors.

### Validation
- **All 158 contexts from the 18 series** (real inference and engine, fake model): all fit. Only the failing summary needed the new
  reduction. It left out 3 of 6 checkpoints and has 93,933 bytes. The others use the same path as before.
- **With the real model** (ADK, gpt-4o-mini): the series that failed now gets its analysis in 86 s, with no rejected draft. Its text was
  not checked for accuracy. BO3 free text is still an open item.
- Tests cover each reduction, what is always kept, what is declared, an unchanged source, the final error, and the summary notice.

### Alternatives considered
- Raising the limit: rejected, because it only moves the failure closer to the model's own limit (ADR-063).
- Always leaving out earlier checkpoints: rejected, because most series fit with all of them.
- Cutting turns or asking a model to summarize them: rejected, as in ADR-061 and ADR-063.

### Consequences
In the longest series, the model cannot compare every step of how the spread ranges narrowed. Full tables are still in the results.
A game review that does not fit still fails. The largest of the 94 game contexts had 71,814 bytes.

### Files touched
`src/domain/exceptions.py`, `src/services/{bo3_prompt_context,bo3_claim_plan,explanation,series_analysis}.py`, the series prompt, the
testbench and tests.

## ADR-109 — Choosing no fact is an answer, not an error

Status: accepted (2026-12-02). Fifth fix from the 2026-12-01 validation. Extends ADR-097.

### Context
Both review fallbacks in the 2026-12-01 run were questions about Protect in games with no facts about blocks. Each case was run twice
more. All 8 replies, two per run, were a valid `{"fact_ids": []}`: the model correctly said that nothing fit. The product treated
that as an unusable reply. It paid for a correction call, then showed the most important plays as if they answered the question.

### Decision
- An empty list is a valid choice. The answer shows the result, the turning point and the leads when asked for, then says that no fact
  the app checked answers the question. There is no correction call and no fallback.
- Ids that are all unknown, or a reply that is not the JSON object, are still unusable: one correction, then the most important facts.
- The prompt is unchanged, so the model is not encouraged to choose nothing more often.
- The testbench counts these answers apart from fallbacks.

### Validation
Tests cover an empty list (one call, no plays, the note), unknown ids and prose (one correction, then the fallback), and how the
testbench counts them. The 2026-12-01 replies above are the only live evidence. How often the model chooses nothing when a fact
does fit was not measured.

### Consequences
Answers no longer show plays that do not answer the question. If the model wrongly chooses nothing, the answer has no plays. The
testbench's `chose_nothing` count should be watched for that.

### Files touched
`src/services/review_answer.py`, `scripts/{review_selection,review_testbench}.py` and tests.

## ADR-110 — Speed control facts, and the play limit keeps each player

Status: accepted (2026-12-02). Sixth and seventh fixes from the 2026-12-01 validation. Extends ADR-097.

### Context
- **Speed control had no facts.** For questions about speed control, none of the 11 catalogs had a fact that answered them,
  though 6 of those logs had Tailwind or Trick Room. The parser already recorded the turns each one was up.
- **The play limit could hide a player.** All 4 missed needs were in questions about both players. In 2, the model chose a play
  by the missing player, and code kept the first three plays, all by the other player.

### Decision
- New key plays: "X set up Tailwind for turns A-B.", "X set up Trick Room for turns A-B." and "X ended Trick Room.". The turns
  come from the parser's field windows, and the setter from the move on the first turn. A window still up when the game ended
  ends on the last turn. A window with no matching move gets no fact.
- The reasons are fixed rules: Tailwind doubles the side's Speed; under Trick Room, slower Pokemon move first within the same
  priority.
- These facts come after the hits, so a fallback still shows the biggest plays first.
- The limit stays at three plays. If the model chose a play by a player who has none in the first three, that play replaces the
  least important play of a player who has more than one. The turning turn's play, which comes first, stays.
- The independent auditor reads the windows from the log itself and checks each new format.

### Validation
- **Catalogs of 1,137 development games** (real parser and engine, no model): 784 speed facts in 579 games. The auditor found 0
  problems and 0 unread facts in 106,090 checks, including 767 setups and 17 Trick Rooms ended early.
- Tests cover the facts and their audit (true and wrong), and the limit.
- Not measured: whether the model now chooses these facts for speed questions, which needs a paid run.

### Consequences
Speed questions can now be answered with checked facts. The facts do not say whether the speed order changed who moved first.
A Tailwind or Trick Room set by something other than its move (none seen) gets no fact.

### Files touched
`src/services/{review_facts,review_answer}.py`, `scripts/review_audit.py` and tests.

## ADR-111 — BO3 summary rejections, read one by one

Status: accepted (2026-12-02). Fourth problem from the 2026-12-01 validation. Extends ADR-061.

### Context
On 2026-12-01, 8 of 17 BO3 summaries lost their analysis, and no rejected text was saved. On 2026-12-02 the 18 series were run
again (ADK, gpt-4o-mini) and every draft was recorded with its rejection reasons: 81 drafts, 20 rejected. 4 of 18 answers lost
their analysis, all to spread questions.

Each rejection was read:
- **The 4 lost analyses were right to be rejected.** In each one, both drafts copied the whole table of natures, items, abilities
  and intervals into the prose, with errors such as "HP: 50" and the wrong ability. The verified table is already shown.
- **The coaching drafts were recovered by the correction.** 4 of 7 were rejected only because they used "ability to" as a plain
  phrase ("its bulk and ability to sponge hits"). The rest suggested other items or moves, which the evidence does not support.

### Decision
- "ability to" no longer counts as a trait claim. Every other rule stays.
- No other filter changes: the recorded rejections do not show them being too strict.

### Validation
On the 13 recorded trait rejections, 3 are no longer rejected and 10 still are. A test covers the plain phrase and two real trait
claims.

### Consequences
Fewer paid corrections in coaching answers. Spread answers that try to retype the table still fall back to the verified
findings. Not measured: how often the plain word "item" or "moveset" in valid advice is rejected.

### Files touched
`src/services/bo3_narrative_validation.py` and tests.

## ADR-112 — Each game of a BO3 is written by code

Status: accepted (2026-12-02). Applies ADR-097 to the games of a series. The user decided that BO3 answers work like BO1.

### Context
Each game of a series was explained by the model in prose, checked by regular expressions (ADR-061, ADR-111). On 2026-12-02 the
BO3 answers of 4 series were read against the logs: 2 had factual errors the checks cannot see, such as advice to "keep"
a lead the player never used. The BO1 review has had no such errors since code wrote it (ADR-097).

### Decision
- A game in a series gets the same fact catalog as a BO1 review. The model returns only fact ids, with the short review prompt
  and no tools, in every backend. Code writes the answer.
- When the game has a verified spread plan, code prints its required findings after the review. The model writes no
  "strategic interpretation" any more.
- The BO3 prompt addendum and the per-game prose input are removed. The series summary is unchanged here (see ADR-114).

### Consequences
A game review in a series can no longer state a lead, item or move the log does not show. It also no longer compares the game
with the other games: that belongs to the series summary. A series game is reviewed for the players the question names, or both.

### Files touched
`src/domain/models.py`, `src/services/{explanation,ground_truth}.py`, the removed `explanation_bo3_addendum.txt`,
`.claude/CLAUDE.md` and tests.

## ADR-113 — Paid check of the fact choice; the model's order decides the cut

Status: accepted (2026-12-02). Validates ADR-110 with paid runs. The user allowed paid runs with the OpenAI key only.

### Context
ADR-110 added speed control facts without measuring whether the model chooses them. The other backends and repeated runs had
not been measured either.

### Validation
Each of the 197 sample and hard games got two questions ("How did speed control affect this game?" and the coaching question)
through the real pipeline: ADK twice, LangChain and native, all with gpt-4o-mini. That is 393 answers per run, with no judge.
- 0 errors and 0 fact audit problems in the 1,572 answers. The first reply was valid in 389 or 390 of 393 in every run.
- Speed question: 106 games have speed facts. The model chose one in 105 of them in every backend.
- Coaching question: every answer that could show advice and key plays showed them, in every backend.
- Repeated ADK run: the same ids in 75 of 393 answers (mean Jaccard 0.67). The facts that answer the question are kept; the
  extra facts change between runs.

### Problem found and decision
A speed fact the model chose was missing from 2 to 5 of the 106 answers, depending on the run. The model chose more than three
plays, with the speed fact first. Code cut the list in the catalog's order, which ranks knockouts higher, so the speed fact was
dropped. Now the model's order decides which chosen facts stay within a section's limit. The answer is still printed in turn
order, and the turning turn's play and one play per player (ADR-110) still come first.

### Consequences
The answer keeps what the model put first for this question. The model's order is not checked: a model that lists facts at
random gets a random cut, as before.

### Files touched
`src/services/review_answer.py`, `ADR.md` and tests.

## ADR-114 — The BO3 series summary is written by code

Status: accepted (2026-12-02). Completes ADR-112. The user decided that BO3 answers work like BO1.

### Context
After ADR-112 only the series summary was still model prose. The two factual errors found by hand on 2026-12-02 were both
in it: advice to "keep" Kangaskhan as a lead it never was, and "Farigiraf and Mawile" as leads when Mawile never led.

### Decision
- `series_facts.build_series_catalog` builds one catalog for the series. Its result, always printed, gives the score and
  each game's winner, leads and Pokemon brought. Its facts are every game's facts, tagged with their game, plus, for each
  advised player, the opposing Pokemon that made the most knockouts against them across the series (at least two).
- The model gets the same short review prompt and returns fact ids. Code prints the answer, then the required findings of
  the final verified claim plan and the series limitations.
- A series fact names its player, not p1/p2, because the sides can swap between games. Facts print as "Game N, turn T".
- Removed with the prose: the series prompt, the BO3 draft validator, the BO3 context compaction (which could fail a whole
  series, ADR-108), the allocation and spread prose checks, and the regulation check of the summary. A code-written answer
  names only Pokemon from the logs.
- `scripts/series_audit.py` reads the raw logs, without importing `src`, and checks the score, each game's winner, leads and
  Pokemon brought, and the knockout counts. Game facts in the summary are checked by the review auditor on their own game.
  The coaching testbench now audits BO3 answers instead of extracting claims from prose.

### Validation
- Without a model, on the 18 corpus series: 47 games, 4,256 checks, 0 problems and 0 unread facts. The tests change a
  score, a winner, a lead (the error found by hand), a Pokemon brought and a knockout count; the auditor catches each one.
- Paid run (ADK, gpt-4o-mini, OpenAI key only), the 18 series with their testbench questions: 8,380 checks of the
  printed facts (summary and game reviews), 0 problems, 0 unread. Series mb-09, whose prose named leads that never
  happened, now lists each game's real leads.
- Not measured: whether the chosen facts are the best ones for the question (no judge was run).

### Consequences
A series answer can no longer state a lead, move or result that the logs do not show. It also cannot explain why a player
changed plans: the facts say what changed, not why. Lead changes between games are visible in the result lines, not
judged. With no fact to choose, as with a series of forfeits, no model call is made.

### Files touched
`src/services/{series_facts,series_analysis,review_answer,explanation,bo3_claim_plan,container}.py`,
`src/domain/{review_facts,models,narrative_claims}.py`, removed `src/services/{bo3_prompt_context,bo3_context_encoding,
bo3_narrative_validation}.py`, `src/domain/bo3_inference/narration.py` and `series_system.txt`, new
`scripts/series_audit.py`, `scripts/{coaching_testbench,review_testbench}.py`, `.claude/CLAUDE.md` and tests.

## ADR-115 — Validation record of 2026-12-02 and what stays open

Status: accepted (2026-12-02). Records the checks run after the seven fixes of ADR-104 to ADR-111, and the user's decisions,
so that nothing found is lost. The code changes are in ADR-112 to ADR-114.

### Checks without a model
- **Gliscor Earthquake (sample-mb-15), explained, not a bug.** The engine projected 53.9-63.8% against 78% in the log. The
  assumed set has only 2 Attack points. With maximum Attack the range is 78.6-93.1%, which contains the observed hit. The
  answer states the assumed set, so nothing was changed.
- **All 43 free-text questions** of the testbench now get code-written lookups (ADR-105). Each was read by hand: no wrong
  conclusion. The only mismatch is cosmetic: our percentage can differ by 0.1 from the floored figure in `@smogon/calc`'s own
  description. It was left as is.
- **BO3 prose, 4 series read against the logs:** 2 had factual errors the prose checks could not see (a lead "kept" that
  never happened, and leads "Farigiraf and Mawile" when Mawile never led). This led to ADR-112 and ADR-114.

### Paid checks (OpenAI key only, gpt-4o-mini)
- Fact choice on 197 games, two questions each, with ADK twice, LangChain and native: see ADR-113. This found the cut that
  ignored the model's order, which is now fixed.
- The 18 corpus series with code-written answers: 8,380 checks, 0 problems (ADR-114).

### Decisions by the user
- BO3 answers work like BO1: code writes the facts, the model picks ids (done in ADR-112 and ADR-114).
- The replay numbers kept in 89 older tracked fixtures stay. `frozen_numbers()` relies on them to keep the frozen games out of
  development work. New fixtures still store no names, nicknames, replay numbers or links, and the git history is not
  rewritten.
- Paid runs use only the OpenAI key. No Gemini runs were made, so the Gemini provider is not validated by these runs.

### Still open
- Regulation guard without battle formes (Megas), and replays with custom rules accepted under an official format name with no
  notice (ADR-089 items 10 and 11).
- Five check false positives, which now affect only BO1 free text (ADR-092).
- Selection quality is not scored: no judge was run on the BO3 answers or on the ADR-113 runs. The checks prove the printed
  facts are true, not that they are the best for the question.
- The paid BO3 run used ADK only. LangChain and native were not run on series.
- Unexplained engine gap: Bellibolt's Parabolic Charge (ADR-106).
- The registered final measurement on the frozen reference cases, and the P1 items: spread inference (the part that needs new
  real series is paused), evidence clarity and the statistics of the A/B benchmark (p = 0.013 is provisional).

### Files touched
`ADR.md`.

## ADR-116 — Megas used in the game are legal in it, and custom rules get a notice

Status: accepted (2026-12-02). Closes ADR-089 items 10 (the battle formes part) and 11.

### Context
- ADR-092: the model refused one custom-rules game because of a Mega used in it. The regulation guard compares the answer
  with the regulation's legal list and lets through every species in the game itself. That list came from
  `GameState.involved_species()`, which left out battle formes. So a Mega that was used, but that the regulation's usage
  data does not list, counted as a violation, and the model was told to remove it.
- ADR-094: 115 of 1,223 pool games use custom rules under an official format name. The product accepted most of them with
  no notice, although their legality may differ from the official regulation.

### Decision
- `involved_species()` includes each Pokemon's battle formes. Its other callers only gain the formes too: the BO1
  lookup check and the benchmark's list of real species.
- The parser reads Showdown's custom rules box (`|raw|... N custom rules: ...`, singular for one rule) into
  `GameState.custom_rules`.
- `regulation.legality_rules` leaves out rules that only change how the match is played: best of N and open team sheets,
  in each spelling seen. Any other rule (`+ past`, `+ all items`, `+Absol-Mega`, `evasion clause`, a list of bans) leads to a
  notice. It names up to six rules and says that the usage data and legality checks used are those of the official
  regulation. In BO1 and each game of a series it is the first regulation warning. In the series summary it is a
  limitation, "Game N: ...".
- Custom-rules games are still accepted. Rejecting them would refuse games whose only change is the best-of or team sheet
  rule, and users do play these rooms.

### Validation
- Regression tests: a Mega used in the game is not flagged (the test fails without the fix); rules are read, also in the
  singular form; format-only rules give no notice; the notice is capped at six rules; BO1 warnings and the series limitation.
- On the 153 cached games with a custom rules box: 124 get the notice, 17 only change best-of or team sheets and get none,
  and 12 are rejected by the parser for unsupported mechanics, as before. No corpus series has custom rules.

### Consequences
A game whose custom rules allow Pokemon outside the regulation is still analyzed with the official usage data, but the user is
told. The guard still flags a Pokemon that is not in the game and not in the regulation, even if the room's rules allowed it.

### Files touched
`src/domain/{models,regulation}.py`, `src/adapters/parsers/showdown_log/{reader,state}.py`,
`src/services/{ground_truth,series_analysis}.py`, `.claude/CLAUDE.md` and tests.

## ADR-117 — The five remaining check false positives

Status: accepted (2026-12-02). Closes the false positives of ADR-092 (ADR-089 item 10). Since ADR-097 and ADR-105 these checks
read only open BO1 free text, plus the coaching checkup script.

### Context
ADR-092 classified 17 flags on 145 holdout answers. Six were false positives; "X fainted Y" was fixed in ADR-095. The other
five:
1. Presence: "switching X for either Y or Scovillain". A suggested switch-in was read as a Pokemon on the field. The words
   before it were longer than the rule's 40-character window and its one-word gap after "for".
2. Presence: "a more offensive pivot like Metagross", after "switched Incineroar out for". The same gap, and "pivot like"
   was not known.
3. Presence: "countering Player B's Hippowdon in later turns". It is about the turns to come, not the turn named.
4. KO claim: the move does 60.9-72.1%, so two hits always KO, but the engine's text said only "18.8% chance to OHKO". A
   "guaranteed 2HKO" claim had no text to match.
5. Coaching (checkup script): "moves from Player B could have mitigated..." was read as coaching Player B, the winner.

### Decision
- Presence: the window before the Pokemon is 60 characters. After "switch/swap/bring/brought/go ... to/into/for/in/with",
  up to five words without a comma may come before the Pokemon. "pivot like" and "switch-in such as" mark a switch-in. A
  clause that says "for later", "later turns", "later in the game" or "in the back" is not read as a claim about that turn.
- KO claims: each damage range also gives the guaranteed KO it proves, when the minimum damage times the number of hits
  covers the HP. The HP before the hit is used when it is known. For the engine's alternatives, whose HP is not stored, full
  HP is assumed, so a stronger claim is never accepted by mistake.
- Checkup: a player name after "from", "by", "of" or "against" is not the one coached.

### Validation
- Regression tests built from each quoted sentence. Sentences that are real errors are still flagged: "On turn 1, Venusaur
  should have used Protect" and a second clause after a comma.
- On the 361 stored BO1 answers of earlier validation runs, the presence check now raises exactly 3 fewer flags: the
  Scovillain, Hippowdon and Metagross sentences. It raises no new flag, and the confirmed presence errors are still flagged.
  The KO and checkup changes were not re-run on stored answers, because the stored rows do not keep the engine's checks.

### Consequences
A sentence that both suggests a switch-in and wrongly places that Pokemon on the field in the same clause is no longer
flagged. These checks are text heuristics and still prove nothing about an answer they pass.

### Files touched
`src/services/advice_claims.py`, `scripts/coaching_checkup.py`, `ADR.md` and tests.

<a id="decision-118"></a>

## ADR-118 — Selection quality is scored against the product without a model; the final measurement is registered

Status: accepted (2026-12-02). Part of P0-2b. The user allowed paid runs with the OpenAI key only.

### Context
Since ADR-097, ADR-112 and ADR-114, the model only chooses which code-written facts to show. The audits prove that every fact
is true, but nothing scored the choice. The only judge (ADR-102) compared the real selection with a deliberately worse one,
which tests the judge, not the choice. The final measurement on the frozen cases (ADR-094) had never been run, and its
protocol must be registered first.

### Decision
- **Selection quality:** the judge compares the model's selection with what the product shows without a model: its
  fallback, the catalog's most important facts within the section limits. Each pair is asked in both orders; only a verdict
  that survives the swap counts ("split" otherwise). Identical selections are "same", without a call. The comparison with
  the worse control stays, as the check that the judge can tell selections apart. The BO3 series summary is judged too.
- **Final measurement:** `coaching_testbench --reference-final-measurement` runs the 38 frozen cases with their registered
  questions. The protocol below is written in `tests/fixtures/reference/README.md` before the run.

### Development results (2026-12-02, ADK, gpt-4o-mini choosing, gpt-4o judging)
- Sample, 160 games: 0 crashes, 112 reviews, 0 fact problems. Judge against the worse control: real 82, control 18, tie 4
  (sign test p = 1e-9), so the judge is valid on BO1. **Model against no model: better in 51, worse in 7**, tie 5, split by
  the order 34, same selection 11, nothing shown 4 (sign test on 51 to 7, p = 1e-9).
- By question, the model was never better for "decisions" (worse 2, split 4, same 3). It was better in most "why_lost",
  "protect", "turn" and "pokemon" answers. The groups are small (8 or 9 answers).
- Series, 18 cases: 8,380 checks, 0 problems. 9 spread questions show no chosen fact (the verified spread findings answer
  them). On the 9 others, the judge did not prefer the real selection to the worse control (5 to 4), so its model against
  no model result (3 to 4, 2 split) says nothing.
- Reports: `docs/validation/coaching/2026-12-02-selection-quality-corpus-{sample,series}.{md,json}`.

### Registered protocol of the final measurement
- **What runs:** the 38 frozen cases of version 1, each with its registered question (30 BO1: 10 turning, 10 coach_loser,
  10 decisions; 8 BO3 coach_series). Command: `python -m scripts.coaching_testbench --reference-final-measurement
  --orchestrator adk --out docs/validation/reference`. Product model: the configured OpenAI model (gpt-4o-mini). Judge:
  gpt-4o, temperature 0. OpenAI key only. Commit: the merge commit of the pull request that adds this protocol.
- **Once:** one run. A case that crashes is run once more, and both attempts are reported. No change to the product, the
  questions, the audits or the judge between registering and running.
- **Primary outcomes, reported whatever they are:**
  1. Fact fidelity: problems and unread facts found by the independent audits (`review_audit` on every BO1 catalog fact,
     `series_audit` plus `review_audit` on every BO3 summary and game fact). Expected: 0 problems.
  2. BO1 needs met in the answer (`review_selection`), per question type.
  3. BO1 selection quality: the model's selection against the product's selection without a model, judged in both orders.
     Only verdicts that survive the swap count. One-sided sign test on "model better" against "no model better", alpha
     0.05. The result counts only if the judge is valid on the same cases: it must prefer the real selection to the worse
     control more often than the reverse, with a one-sided sign test at alpha 0.05. Otherwise it is "inconclusive".
- **Secondary outcomes:** crashes, answers in the wrong mode, first replies that are valid, advice for the right player,
  and BO3 selection verdicts. BO3 verdicts are descriptive only, because the judge failed its control check on series
  during development (5 to 4).
- **Not measured:** strategic quality judged by people. The engine's projected damage. Free text (no frozen question is
  answered in free text).
- **After the run:** the answers will be read to write the report, so version 1 becomes development data. A later
  measurement needs version 2 with new games.

### Alternatives considered
- Scoring each selection from 1 to 5: rejected in ADR-102, because nothing checks such scores.
- One order per pair, varied by case: rejected for this comparison, because 34 of 112 verdicts changed with the order.
- Dropping the model and always showing the fallback: rejected for BO1 by the 51 to 7 result. It may still be right for
  "decisions" questions, which need more data.

### Consequences
The model's choice is now measured, not assumed. The judge is one model, so "better" means better in its opinion; the
control check only shows that it can tell clearly worse selections apart. No judge was found valid for series summaries.

### Files touched
`scripts/{review_testbench,coaching_testbench}.py`, `tests/fixtures/reference/README.md`, `docs/validation/coaching/`,
`ADR.md` and tests.

<a id="decision-119"></a>

## ADR-119 — Result of the registered final measurement, and the Instruct fact error it found

Status: accepted (2026-12-02). Runs the protocol registered in ADR-118 on the 38 frozen cases of ADR-094.

### Results
- **Run:** commit 9d6cbfd (the registered one), ADK, gpt-4o-mini choosing, gpt-4o judging, OpenAI key only. One run;
  no case crashed, so none was run again. Case ids in the stored report are replaced by `ref-bo1-NN` and `ref-bo3-NN`,
  because the original ids contain replay numbers; the HTML page, which embeds the replays, is not stored.
- **Primary 1, fact fidelity:** BO1, 30 reviews: 3,083 checks, 0 problems, 0 unread facts. BO3, 8 series: 3,722 checks,
  **1 problem** (counted twice, in the summary and in game 2), 0 unread. A "could have aimed Play Rough at Raichu" fact said
  "The move used knocked out no opponent", but an Instructed repeat of that Play Rough knocked out Archaludon the same turn.
  Fixed after the run (ADR-119).
- **Primary 2, needs met in the answer (BO1):** turning 29/29, coach_loser 20/20, decisions 27/33. The six misses: for a
  question about both players' decisions, the model chose no key play of one player (4) or no lost action of one player (2).
- **Primary 3, selection quality (BO1):** the judge is valid on these cases: it preferred the real selection to the worse
  control 22 times and the control 8 times (sign test p = 0.008). Model against no model: better 2, worse 0, tie 0, changed
  with the order 24, same selection 4. Sign test on 2 to 0: p = 0.25. **The model's choice was not shown to be better than
  the product without a model.** In development the advantage came mostly from other question types; for these three
  types the development verdicts were also mostly split or same.
- **Secondary:** 0 answers in the wrong mode, 30/30 first replies valid, advice for the right player 20/20 (10 questions
  advise both). BO3 judge: real 4, control 4 against the worse control, so its model against no model verdicts (2 better,
  3 worse, 2 split, 1 same) are not interpretable, as registered.

### Decision
- A "sure knockout" option is not offered when any move of the same Pokemon knocked out an opponent that turn. An Instructed
  or Dancer repeat is a second move event; only the first one's damage checks were read. Regression test in
  `tests/test_review_facts.py` (fails without the fix).
- Version 1 of the reference set is now development data. Its answers were read, and the fix above was made because of them.

### Open after this measurement
- The model's selection beat the product without a model on development data (51 to 7), but not on the frozen cases (2 to
  0, with 24 verdicts that changed with the order). For turning, coach_loser and decisions questions, the fallback may be as
  good; this is not decided.
- For decisions questions about both players, the model sometimes chooses nothing about one of them (6 of 33 needs).
- No judge was found valid for BO3 series summaries.
- The next final measurement needs reference version 2 with new games and a new registered protocol.

### Files touched
`src/services/review_facts.py`, `tests/test_review_facts.py`, `tests/fixtures/reference/README.md`,
`docs/validation/reference/`, `ADR.md`.

## ADR-120 — Spread inference keeps hits after stage lines, type changes and entry hazards

Status: accepted (2026-12-02). Part of P1-1 (spread inference), the part that needs no new real series.

### Context
A damage hit is used by the BO3 spread search only when everything that affects its damage is modeled. Some effects stop
inference for the rest of the game once they appear. `scripts/bo3_exclusion_frequency.py` now counts the reasons over every
public series we hold, without opening a truth file. On the 23 public fixture series, 262 of 784 hits (33%) were excluded.
The main reasons were a copied or changed ability (94 hits), `-clearnegativeboost` from White Herb (78), Roost (59), Toxic
Spikes (48) and a type change (31). Two of them were already modeled elsewhere: the parser applies every stage line since
ADR-107, and the engine takes changed types since ADR-106. Entry hazards act on switch-in, not on a hit's damage.

### Decision
- Stage lines (`-setboost`, `-swapboost`, `-invertboost`, `-clearboost`, `-clearallboost`, `-clearpositiveboost`,
  `-clearnegativeboost`) no longer exclude later hits. `-endability` and `-transform` still do.
- Baton Pass now excludes later hits. It passes stages with no stage line, so the parser cannot see them; before this change
  nothing excluded it.
- `typechange` and `typeadd` no longer exclude hits. The Pokemon's current types are passed to the engine. A hit whose
  changed types the log does not show (`["unknown"]`) is excluded with its own reason.
- Spikes, Stealth Rock, Toxic Spikes and Sticky Web no longer exclude hits.

### Validation
| Set | Usable hits before | After | Soundness after | Narrowed stats before | After |
|---|---|---|---|---|---|
| 23 public fixture series | 522 | 598 | 0 conflicts (22 checked) | 170 | 195 |
| 110 simulated series, real teams | 3,175 | 3,347 | 7,920/7,920; narrowed 688/688 | 663 | 688 |
| 160 simulated series | 5,739 | 6,141 | 11,520/11,520; narrowed 905/905 | 840 | 905 |
| Recorded series 2709311277 | | | 72/72 | 21 | 21 |

Tests: each newly kept effect keeps the hit, Baton Pass and unknown types exclude it, and the changed type reaches the engine
(7 tests, all failing before the change).

### Still excluded (largest first, public fixtures after this change)
Copied or changed ability (94 hits, 5 series), Roost (59), Flash Fire (25), a global or ally effect holder fainting during a
multi-target move (6). In the simulated sets, confusion, Focus Punch, Uproar, Imprison, Disguise and Future Sight also
exclude many hits; simulated games choose moves at random, so their frequencies are not those of real play.

### Consequences
About 15% more public hits reach the search, and narrowing grows a little (2.1% of the range removed instead of 1.9% on the
160 simulated series). Almost every narrowed stat still rests on one hit (96.5%). This does not change what is shown as
certain: ranges stay marginal bounds.

### Files touched
`src/adapters/parsers/showdown_log/reader.py`, `src/services/bo3_inference/observations.py`, new
`scripts/bo3_exclusion_frequency.py`, `ADR.md` and tests.

<a id="decision-121"></a>

## ADR-121 — Trace, Roost and Flash Fire no longer hide the rest of a game from spread inference

Status: accepted (2026-12-02). Continues ADR-120 (P1-1).

### Context
After ADR-120 the largest remaining exclusions on the public fixtures were a copied or changed ability (94 hits), Roost (59) and
Flash Fire (25). Every copied ability in the public and simulated logs came from Trace, plus two Receiver lines. Roost and the
ability lines stopped inference for the rest of the game, although Roost changes types for one turn only.

### Decision
- Trace, Receiver and Power of Alchemy no longer exclude later hits. Their `-ability` line shows the copied ability, which the
  parser already keeps as the holder's current ability until it switches out; its original ability stays the copier. Other
  ability changes (Mummy, Role Play, Skill Swap between allies, which does not announce the abilities) still exclude.
- Roost no longer excludes later turns. A hit whose attacker or target used Roost earlier in the same turn is excluded.
- Flash Fire and Trace leave the list of unmodeled active abilities: Trace itself does nothing to damage, and an activated Flash
  Fire still excludes later hits through its `-start` line.

### Validation
| Set | Usable hits after ADR-120 | After | Soundness | Narrowed stats after ADR-120 | After |
|---|---|---|---|---|---|
| 23 public fixture series | 598 | 764 (97% of 784) | 0 conflicts | 195 | 238 |
| 110 simulated series, real teams | 3,347 | 4,297 | 7,920/7,920; narrowed 892/892 | 688 | 892 |
| 160 simulated series | 6,141 | 6,511 | 11,520/11,520; narrowed 975/975 | 905 | 975 |
| Recorded series 2709311277 | | | 72/72 | 21 | 21 |

Tests: Trace keeps the hit; Mummy and Role Play still exclude; Roost excludes only its own turn; an activated Flash Fire still
excludes. The Trace and earlier-turn Roost cases fail before the change.

### Still excluded on the public fixtures
A Skill Swap between allies (9 hits), a global or ally effect holder fainting during a multi-target move (6), Roost in the
same turn (3), Protean (1) and one unsupported move.

### Files touched
`src/adapters/parsers/showdown_log/reader.py`, `src/services/bo3_inference/observations.py`, `ADR.md` and tests.

## ADR-122 — The value of one more hit

Status: accepted (2026-12-02). Part of P1-1: how much a newly usable hit narrows a spread.

### Decision
`scripts/bo3_hit_value.py` reads the scored final checkpoints of a simulated corpus (`bo3_truth_corpus`) and the public logs.
It reports two views: points removed against the number of usable hits that can bound each stat (HP: hits taken; Def/SpD:
physical/special hits taken; Atk/SpA: physical/special hits dealt), and, between two runs, the points removed gained per hit
gained. It never reads a truth file itself.

### Results (before ADR-120 against after ADR-121)
| | 160 simulated series | 110 simulated series, real teams |
|---|---|---|
| New usable hits | 772 | 1,122 |
| Points removed gained / lost | 1,273 / 0 | 2,838 / 85 |
| Points per new hit | 1.65 | 2.53 |
| Series with new hits that narrowed more | 22 of 28 | 28 of 39 |

Points removed per stat (of 33), by usable hits that can bound it:

| Hits | 0 | 1 | 2 | 3-4 | 5-8 | 9+ |
|---|---|---|---|---|---|---|
| 160 simulated | 0.01 | 0.62 | 1.23 | 1.79 | 2.68 | 3.39 |
| Real teams | 0.06 | 1.38 | 1.86 | 3.45 | 4.35 | 5.97 |
| Share narrowed, real teams | 0.4% | 10.8% | 15.9% | 29.5% | 40.5% | 48.6% |

### Consequences
Each extra hit is worth about two points of one stat on average, with diminishing but continuing returns; no stat gets close to
being identified. The curve is correlational: Pokemon that take or deal more hits also stay longer in games. The 85 points lost
on real teams come from series whose larger set of hits made the bounded search certify fewer endpoints; every bound stayed
sound. Simulated games choose moves at random, so these values are not those of human play.

### Files touched
`scripts/bo3_hit_value.py`, `ADR.md` and tests.

## ADR-123 — Each narrowed bound shows its hits, turns, HP lost and constraint chain

Status: accepted (2026-12-02). P1-2 (evidence clarity).

### Context
A narrowed stat-point bound listed up to three related hits as "game N event K", with the move, the two Pokemon and the HP
readings, under a long label. The event index is internal, the HP lost had to be worked out, nothing said which other stats
the hit depends on, and the label did not say plainly whether the bound rests on one hit or on several together.

### Decision
- Every observation and citation keeps its turn. A hit reads "game 2, turn 6: Grassy Glide by Rillaboom into Floette-Eternal,
  97% -> 32% (65% lost)". Results saved before this change have no turn and keep "event K".
- Each hit names its constraint chain: the other stats its damage calculation depends on, such as "jointly with Gholdengo
  Def, Kingambit Atk". The bounded stat itself is not repeated.
- The evidence is marked as one of: "Direct observation" (each listed hit is needed on its own: without it the bound would be
  looser), "Joint inference" (the hits constrain the interval together, no single one proves it) or "Joint inference,
  budget-limited" (the hits exclude endpoint values together). The rules are the same as before; only the wording changed.
- The same text reaches the BO3 answer's verified findings, the Streamlit spread summary and range table ("Evidence" column),
  and the React list of logged damage (turn instead of event).

### Example (recorded series 2709311277, final checkpoint)
"Gholdengo (Player A), HP: 0-32 -> 4-29 native points. Direct observation: each listed hit is needed on its own ...: game 1,
turn 5: Sucker Punch by Kingambit into Gholdengo, 100% -> 20% (80% lost); jointly with Gholdengo Def, Kingambit Atk; game 2,
turn 4: ..."

### Consequences
A reader can find each hit in the replay and see what else it assumes. The HP lost is a logged reading, not exact damage, as
before. No bound changed.

### Files touched
`src/domain/bo3_inference/{models,citations}.py`, `src/services/bo3_inference/observations.py`,
`src/services/bo3_claim_plan.py`, `src/ui/{series,spread_summary}.py`, `web/src/{App.tsx,types.ts}`, `ADR.md` and tests.

<a id="decision-124"></a>

## ADR-124 — The A/B benchmark is analysed per game

Status: accepted (2026-12-02). P1-3 (statistics). Replaces the provisional p = 0.013 of ADR-035's follow-up.

### Context
The log-grounded A/B benchmark reported 61.2% against 52.2% of damage claims consistent with the log, odds ratio 1.45, Fisher
p = 0.013. Fisher's test counts every claim as independent, but one answer about one game makes many claims, and a model that
misreads a game makes several wrong ones at once. The audit asked for a per-game re-analysis.

### Decision
- `scripts/faithfulness_benchmark/clustered_stats.py` treats the game as the unit: the pooled difference of rates, a 95%
  interval from a bootstrap that resamples whole games (20,000 resamples, fixed seed), a paired permutation test that swaps A
  and B within games, and the count of games where each condition did better.
- The per-claim data behind 251/410 against 190/364 was never kept (generated reports left the tree in #46, and that later
  re-run was not saved). The stored run of the same 40 games (git history) is analysed instead, and the benchmark was re-run
  on the current product.

### Results
| Run | A | B | Difference (95% CI, per game) | Permutation p | Games A higher / B higher / equal |
|---|---|---|---|---|---|
| Stored free-text run (October 2026) | 229/382 | 191/374 | 8.9 points (−0.7 to 18.1) | 0.08 | 20 / 12 / 1 |
| Current product (2026-12-02, gpt-4o-mini) | 135/135 | 221/370 | 40.3 points (33.9 to 47.0) | < 0.0001 | 32 / 0 / 1 |

Seven games have no judged claim in one condition. In the current run A's answers are the code-written reviews (ADR-097), so
every damage figure in them comes from the log; its 22 claims "not in the log" are hypothetical options ("would have taken at
most 38.2%") or knockouts without the move, which the claim matcher cannot tie to one hit.

### Consequences
The historical free-text advantage is **not significant** once claims are grouped by game; the p = 0.013 is withdrawn from the
README and the evidence page. The current product's advantage is large and holds per game, because its figures are copied
from the log by code rather than written by the model; this measures the answer format as much as grounding. Both runs use
one model and 40 games; the judge that extracts claims is a model too.

### Files touched
`scripts/faithfulness_benchmark/clustered_stats.py`, `docs/validation/ab-benchmark/2026-12-02-per-game.json`, `README.md`,
`docs/validation-evidence.md`, `ADR.md` and tests.

## ADR-125 — How the P1 work of 2026-12-02 was done, and the bugs found on the way

Status: accepted (2026-12-02). Companion to ADR-119 to ADR-124: it records the method and the reasons behind each change,
and every defect found while doing them, including process mistakes.

### How each change was made, and why
- **Instruct knockout (ADR-119).** Found by the registered final measurement: the independent series audit flagged a "could
  have aimed Play Rough" fact that said the move knocked out no opponent. Reading the log showed an Instructed repeat of the
  same move did. Why the product missed it: `_sure_ko` read only the damage checks of the first move event, and an Instructed
  or Dancer repeat is a second event. Fix: no sure-knockout advice when any move of the same Pokemon knocked out an opponent
  that turn. A regression test fails without it. After the fix the 38 reference cases were run again end to end (ADK,
  gpt-4o-mini): 0 problems in 3,083 BO1 and 3,706 BO3 checks, and the wrong advice is gone.
- **Exclusion frequency (ADR-120).** Why: the audit asked which effects keep hits out of spread inference, to model what
  unlocks the most. How: `scripts/bo3_exclusion_frequency.py` reuses `collect` (the public-only observation step), groups the
  reasons, and counts "alone" (hits that one fix would free). It never opens a truth file, so it can run on any public series.
  It showed that most exclusions were not unmodeled mechanics but stale rules: the parser had applied stage lines since
  ADR-107 and the engine had taken changed types since ADR-106, yet inference still dropped every later hit of the game.
- **Soundness first (ADR-120, ADR-121).** Why: a bound that excludes the true spread is worse than no bound. How: every
  change was validated on the simulated corpora with known spreads (160 random-team series and 110 real-team series, 19,440
  stats), on 22 public series (a conflict would show a mechanic modeled wrongly) and on the recorded real series, before and
  after. Every stat and every narrowed stat stayed sound.
- **Baton Pass (ADR-120).** Found by reading ADR-107's limits while removing the stage-line exclusion: Baton Pass hands
  stages over with no stage line, and nothing excluded it. Once inference trusts the parser's stages this would become a
  wrong input, so it now excludes later hits.
- **Unknown types (ADR-120).** Found while passing types to the engine: the parser stores `["unknown"]` when a type change is
  not shown, and the engine rejects it. Such a hit is now excluded with its own reason instead of failing.
- **Trace, Roost, Flash Fire (ADR-121).** How: the logs were searched for every `-ability ... [from]` line (all were Trace and
  Receiver) and every Flash Fire activation, and the parser's handling was read: the copied ability is the holder's current
  one until it switches out. Roost was scoped to its own turn and user, because that is all it changes.
- **Value of one more hit (ADR-122).** Why: to decide whether modeling more effects is worth it. How: the scored final
  checkpoints of the simulated corpora were joined with the public hit counts per stat, and runs before and after the changes
  were compared per series.
- **Evidence clarity (ADR-123).** Why: a narrowed bound must say what it rests on in a way a player can check in the replay.
  How: the turn was added to observations and citations; the rest is wording built from data the search already kept
  (leave-one-out dependencies and dependent stat axes).
- **Per-game statistics (ADR-124).** Why: claims from one answer are not independent, so a test that counts each claim
  overstates the evidence. How: a bootstrap over games and a permutation test within games, on the stored run and on a new run.

### Bugs and mistakes found on the way
1. **Merged before CI (process).** PR #153 was merged before any check had started. The command watched the checks, piped the
   output through `tail` and chained the merge with `&&`; with "no checks reported" the pipeline still succeeded. CI on master
   then passed on the merged commit, so no broken code landed. Fix: merges now wait until the pull request lists its checks,
   and the merge depends on the watch's own exit code. PRs #154 to #156 used it.
2. **`run_log_grounded` could not reach OpenAI on Windows.** Every call failed with "Connection error" because the benchmark
   container never trusted the Windows certificate store; only scripts that called `configure_trust` themselves worked. The
   P1-3 re-run first used a wrapper. Fix: `bench_container.build_container`, which every model benchmark uses, configures it.
   Certificate verification stays on. Test: `tests/test_bench_container.py`.
3. **Contaminated baseline in the hit-value measurement.** The first "before" count loaded the old log reader but the new
   observation rules, so it was too high (6,055 instead of 5,739 usable hits on the 160 series). Caught because it did not
   match the totals measured before the change. Fix: both files were loaded from commit 1ccce7a; the totals then matched.
4. **Contradictory evidence label.** The first wording said "one logged hit sets this bound" while listing two hits. Caught by
   printing the text for the recorded series. Each listed leave-one-out hit is needed on its own, possibly for a different end
   of the interval; the label now says so.
5. **A test that encoded the old rule.** `test_copied_ability_is_runtime_state_not_the_original_set` required Trace to
   exclude later hits. Its other assertions (current ability is the copied one, original stays Trace) still hold; the last one
   now requires the exclusion only for Skill Swap.
6. **Lost data.** The per-claim data behind the 251/410 A/B result was never stored, so that exact run cannot be re-analysed.
   The stored run of the same games and a new run were analysed instead (ADR-124). Per-game counts are now kept in
   `docs/validation/ab-benchmark/`.

### Files touched
`scripts/faithfulness_benchmark/bench_container.py`, `tests/test_bench_container.py`, `ADR.md`.

## ADR-126 — A short README with screenshots of the app, and the team-tray icon fix

Status: accepted (2026-12-02). Requested by the user: a README that people can read quickly, with screenshots at the top.

### Context
The README had grown to 461 lines of architecture, diagrams and measurement tables, and parts were out of date: it still
described the BO3 series summary as model prose checked by a validator, which ADR-112 and ADR-114 replaced with code-written
answers. Its two screenshots showed real player names, which new material must not contain.

### Decision
- The README keeps only what a reader needs: what the app does, why its answers can be trusted (one diagram and a table of
  current measured results with links to their ADRs), how to run it, how to test it, and where the documentation is.
- Nothing was dropped: the stat-point notes moved to `docs/bo3-inference/README.md`, the architecture text and diagrams to
  `docs/architecture.md` (with a note that diagram nodes about a series LLM summary describe the earlier design), and the
  Low/Medium depth benchmark and the earlier spread table to `docs/validation-evidence.md`. Their relative links were fixed and
  checked.
- New screenshots are taken from the running Streamlit app with Playwright and the local Chrome (Playwright is not a project
  dependency), on an anonymized corpus game, with OpenAI. The old images with real names were removed from the tree; the
  git history is kept.

### Bug found while taking the screenshots
The team tray showed a broken image for Grimmsnarl. Tray icons came only from Showdown's `sprites/dex` folder, which has no
Pokemon from Generation 8 on (`dex/grimmsnarl.png` is a 404, `gen5/grimmsnarl.png` exists). Fix: the static battle sprite is
added after the dex icon in the browser's fallback cascade. A test covers it, and the new screenshot shows the icon.

### Files touched
`README.md`, `docs/images/`, `docs/architecture.md`, `docs/validation-evidence.md`, `docs/bo3-inference/README.md`,
`src/ui/battle_panel.py`, `tests/test_bo3_loading.py`, `ADR.md`.

## ADR-127 — Model-call telemetry by stage, for every backend

Status: accepted (2026-12-02). P2 (telemetry), needed before comparing orchestrators.

### Context
Only BO3 game reviews had timings (`Bo3ReviewTiming`: seconds and call counts, no tokens). Nothing recorded tokens, retries
or which stage a call belonged to, so the cost and latency of ADK, LangChain and native could not be compared, and a slow
or failing stage could not be found without reading logs.

### Decision
- `src/domain/telemetry.py` keeps one ledger per analysis (a context variable). Each model call becomes an `LLMCall`: stage,
  backend, model, input and output tokens, seconds, attempts and whether it succeeded. It holds counts and names only: no
  prompt, message, tool argument, answer or player data. A test checks the field list.
- Calls are reported where each backend sees them: the OpenAI and Gemini providers (native; Gemini also reports its own
  retry attempts and counts thinking tokens as output), an ADK after-model callback (usage metadata; timed by invocation id,
  because ADK passes a different context object before and after a call), and a LangChain callback attached to every
  selection and explanation call.
- Stages are named in shared code: `selection` in each backend, `fact_choice` or `explanation` in
  `explain_within_regulation` (so all three backends label it the same way), and `series_summary` for BO3.
- `AnalysisResult.llm_usage` lists the calls of one analysis; a BO3 game keeps its own, and `Bo3AnalysisResult` adds
  `summary_llm_usage`. The coaching testbench stores them per row.
- Prices are not in the product, because they change: `scripts/orchestrator_report.py` holds a dated price table.

### Validation
Unit tests for the ledger, OpenAI tokens, Gemini retries and tokens, the LangChain callback and a full native analysis. A live
OpenAI run on 3 games per backend recorded the selection and fact-choice calls with tokens and seconds in all three backends.
The first ADK run had no seconds, which led to the invocation-id key above.

### Not covered
Queue time before an analysis starts (the web job queue) is not measured here, and SDK-internal retries of OpenAI and
LiteLLM are invisible: only the product's own retries count as attempts.

### Files touched
`src/domain/{telemetry,models,series}.py`, `src/adapters/llm/{openai_provider,gemini_provider}.py`,
`src/services/{adk_orchestrator,langchain_orchestrator,analysis_service,ground_truth,series_analysis,bo3_review_telemetry}.py`,
`scripts/{coaching_testbench,orchestrator_report}.py`, `ADR.md` and tests.

## ADR-128 — Orchestrators compared; context chosen from the question

Status: accepted (2026-12-02). P2: compare ADK, LangChain and native on the same cases before changing orchestration, and
select context from the question and the planned facts (no permanent spread memory, no global vector store).

### Comparison (before any change)
The 160 sample games and 18 series of the testbench, gpt-4o-mini, OpenAI key only, one run per backend, with the telemetry
of ADR-127 (`scripts/orchestrator_report.py`; reports in `docs/validation/orchestrators/`):
- Quality is the same in all three: 0 errors, 0 fact problems, needs met 139/144, valid first replies 108/111, 0 issues left
  in the 16 free-text answers. Median answer time 3.1 s (LangChain) to 3.8 s (native); cost $0.186-0.189 per 160 answers. ADK
  sends about 13% more selection tokens (its own prompt wrapping). Same facts shown: Jaccard 0.81-0.92 between backends.
- Decision: keep all three backends and the ADK default; the data gives no reason to change orchestration. The cost was
  not in the backend but in two stages, below.

### Where the tokens went, and the decisions
1. **Selection the answer never used.** Every BO1 answer started with a model call that picks matchups (1,200-2,200 input
   tokens, up to 11 s). Reviews are built from every turn's checks and lookups from the question, and the context already
   covers every Pokemon in play, so the choice changed nothing: on 144 review and lookup answers, the catalog, the lookup
   answer and the turn checks were identical under three very different selections (no model call). Now
   `GroundTruthAssembler.selection_without_model` gives those modes a deterministic plan (every cross-side matchup, with a
   rationale that says so), in all three backends. Free text still asks the model. The verdicts panel is still filled.
2. **Free-text context.** It averaged about 87,000 characters (about 34,000 input tokens per call with the prompt), 58% of
   it the checks of every turn, even for a question about the metagame. Now `turns_for_question` keeps the turns with a
   knockout and the turning turn, plus every turn the question names and every turn a Pokemon it names took part in; the
   ordered timeline still covers the whole game. JSON sent to the model is compact (no indentation), for free text and for
   review catalogs. Measured on the 16 free-text cases: 87,058 to 45,616 characters per case.

### Result (after, same cases and settings)
| | Before | After |
|---|---|---|
| BO1 model calls per answer | 1.82 | 0.93-0.94 |
| BO1 tokens per answer | 7,261-7,389 | 4,237-4,545 |
| BO1 cost per 160 answers | $0.186-0.189 | $0.109-0.117 |
| BO1 median / p90 seconds | 3.1-3.8 / 9.6-10.9 | 1.6-2.2 / 7.5-9.3 |
| BO1 quality | 0 fact problems, needs 139/144, 0 free-text issues | 0 fact problems, needs 140-142/144, 0 free-text issues |
| Series tokens per answer | 14,361-14,882 | 8,430-8,472 |
| Series cost per 18 answers | $0.041-0.043 | $0.023 |
| Series median seconds | 18.5-20.4 | 19.7-19.9 (the spread search dominates) |

### Consequences
Answers cost about 40% less and BO1 answers arrive about twice as fast, with no measured loss. The free-text checks are text
heuristics, so "0 issues" is a weak signal there; no judge was run on free text. A free-text question about a turn that had
no knockout and that it does not name loses that turn's detailed checks (the timeline still has it). Retries inside the
OpenAI SDK are still invisible (ADR-127).

### Files touched
`src/services/{ground_truth,explanation,adk_orchestrator,langchain_orchestrator,analysis_service}.py`,
`scripts/orchestrator_report.py`, `docs/validation/orchestrators/`, `ADR.md` and tests.

<a id="decision-129"></a>

## ADR-129 — Web job timing, and one reused container per worker

Status: accepted (2026-12-02). Asked by the user: measure the queue wait of web jobs (left unmeasured in ADR-127/128) and
check whether ADR-128's speed-up is real for a user of the web version.

### What was missing
Web jobs (`src/api`) had no timestamps: nothing could say how long a job waited for a worker or ran. The testbench measures
the pipeline alone, not the job around it.

### Decisions
1. **Timestamps on every job.** Both stores record `created_at`, `started_at` (claimed by a worker), `preview_at` (first
   verified BO3 evidence) and `finished_at` (complete or failed, including the restart and lost-lease failures). SQLite adds
   the columns on start-up if they are missing; Firestore stores datetimes. `job_timing()` turns them into queue, preview,
   worker and total seconds. The status response carries them as `timing`, and the runner logs one line per job (seconds
   only, no content), so Cloud Run logs give production queue times.
2. **`scripts/web_job_timing.py`.** Starts the real local API (two workers, real pipeline, OpenAI, local Chaos dumps),
   submits anonymized corpus games from one browser session each and polls them. It runs a sequential round (no queue) and
   a burst round (15 jobs on two workers). The rounds use different games, so a reused container cannot answer from a
   cache. Times are taken on the client, so the same script runs on older commits.
3. **One container per worker thread, reused.** A first measurement found web BO1 jobs taking 8-17 s when the testbench
   took about 2 s. A profile of one lookup (no model call) on a fresh container showed:
   - 4.9 s loading the Chaos tiers;
   - 2.2 s starting the Node dex worker and its strategy search;
   - about 1.5 s starting the calculator.

   With a reused container the same lookup took 0.8 s. `AnalysisRunner` now keeps one container per worker thread
   (`threading.local`) and uses it for one job at a time. That is the reuse the Streamlit app already makes of a session's
   container, so no container is shared between threads. A job that fails discards its container, so the next job starts
   clean. The app's shutdown closes all of them.

### Measurement bug found and fixed
The first timing run used the same games in both rounds. With a reused container the burst round's series reached their
verified evidence in 4 s instead of 32 s, because the container had cached the same games. That run was discarded. The
script now gives each round different games (checked: no shared case id), and all three commits were measured again.

### Result (same script and games; median seconds; one run per commit)
| | before ADR-128 | ADR-128 | ADR-129 |
|---|---|---|---|
| Sequential, worker time: review / lookup / free text / series | 9.7 / 9.2 / 17.0 / 46.2 | 9.4 / 8.2 / 15.9 / 43.3 | 3.1 / 2.1 / 13.1 / 37.2 |
| Sequential round, 15 jobs | 290.8 s | 275.1 s | 186.2 s |
| Burst, queue wait: review / lookup / free text / series | 26.6 / 38.8 / 44.5 / 116.9 | 19.1 / 26.1 / 33.1 / 80.4 | 7.9 / 10.0 / 11.2 / 39.7 |
| Burst round, 15 jobs | 178.8 s | 171.9 s | 98.9 s |

The report is in `docs/validation/web-jobs/`.

### Consequences
- ADR-128 was real but small on the web, about 5% of the sequential round. The container built for each job hid it.
- ADR-129 cuts a BO1 review or lookup from about 9 s to 2-3 s, and the burst round by 45%. Queue waits fall by the same
  ratio, because a queued job waits for the jobs ahead of it.
- The first job of a new process still pays about 24 s of imports (ADK, LiteLLM, pydantic schemas). Cloud Run pays this
  on every new instance. It is not addressed here.
- One run per commit on one machine with real OpenAI latency, so 1-2 s differences are noise. Cloud Tasks, Firestore and
  Storage were not measured, and production reads Chaos from Firestore, not from local dumps.

### Files touched
`src/api/{jobs,cloud_jobs,runner,app}.py`, `scripts/web_job_timing.py`, `docs/validation/web-jobs/`,
`tests/test_web_api.py`.

## ADR-130 — A claim-by-claim judge for free text, and summary-only turns

Status: accepted (2026-12-02). Asked by the user: run a judge on the free-text answers if it makes sense for the
architecture. ADR-128 had said "no judge was run on free text".

### Where the judge lives
`scripts/free_text_judge.py` is testbench tooling. It reads `coaching_testbench` JSON reports and calls a stronger model
(gpt-4o, temperature 0, OpenAI key only) than the one that answers (gpt-4o-mini). The product does not call it, because a
model checking a model at run time would add cost and latency without a guarantee. The product's guarantees stay in code.
The existing 1-5 rubric judge was not reused, because a score cannot say which sentence is wrong.

### How it judges
- **Full evidence.** For each free-text answer, the judge rebuilds the whole-game trusted context from the anonymized
  replay, with no model call: every turn's checks, the result and the usage data. That is the context before ADR-128, so
  the judge can see what a trimmed context left out.
- **Claim by claim.** It lists each factual claim about the game and marks it supported, contradicted or unsupported.
  Advice and hypotheticals are not claims. "Partly supported" counts as unsupported.
- **Validated before use.** A copy of each answer gets one planted false claim: a Pokemon that never fainted "was knocked
  out on turn 1". A judge that misses it would make "no contradictions" meaningless. Each contradiction it reports on a
  real answer is listed in full for a person to check.

### Results (16 free-text answers per version, ADK, sample corpus)
| | before ADR-128 | ADR-128 | with summary-only turns |
|---|---|---|---|
| Planted false claims caught | 15/15 (45/45 for all three) | | |
| Claims checked | 118 | 121 | 131 |
| Contradicted | 3 (2.5%) | 4 (3.3%) | 1 (0.8%) |
| Unsupported | 18.6% | 14.9% | 21.4% |
| Answers with a contradiction | 3 | 3 | 1 |

A first pass over all six runs (three backends, before and after ADR-128) agreed: contradictions in 2 of 45 answers before
and 5 of 46 after. It lost 11 answers to unusable replies (the "partly supported" label), which is now mapped.

### Bug found: ADR-128 dropped turns the model then invented
Two contradictions after ADR-128 traced to the trimmed context:
- an answer gave Gliscor "Tailwind and Protect" when it used Toxic: the full context has 4 of Gliscor's turns, the trimmed
  one had 1;
- an answer called a failed Parting Shot a safe pivot: that turn's check had been dropped.

The deterministic text checks saw neither. This was the risk ADR-128 named.
**Fix:** every move stays in `turn_by_turn_checks`, in order. Turns the question does not need are reduced to who used
what on whom and what the log recorded, marked `summary_only`, and the prompt says to cite no engine figures for them. The
prompt's promise that the list is exhaustive is true again.
**Cost:** BO1 tokens per answer went from 4,336 to 4,690 (+8%), and the cost per 160 answers from $0.111 to $0.120. That is
still 37% below the cost before ADR-128. Median time stayed 1.8 s, and quality was unchanged (0 fact problems, needs met
142/144; `docs/validation/orchestrators/2026-12-02-sample-summary-only.md`).

### Consequences
- The judge's sensitivity to a planted knockout is high: 45 of 45.
- The other contradictions are game-knowledge or reading errors (a score written as 2-4, Bug Buzz called a spread move,
  a team member credited to the wrong player) that no context choice explains.
- With 16 answers per version the differences are not statistically significant. The judge shows that the cause is gone,
  not that the rate is now lower.
- The judge rarely says the metagame questions are fully answered ("yes" in 0-1 of 16). One game cannot show a metagame,
  and the answers say so.

### Files touched
`scripts/free_text_judge.py`, `src/services/explanation.py`, `src/adapters/llm/prompts/explanation_system.txt`,
`docs/validation/free-text-judge/`, `docs/validation/orchestrators/2026-12-02-sample-summary-only.md`,
`tests/test_free_text_judge.py`, `tests/test_llm_telemetry.py`, README (speed and cost), CLAUDE.md, `docs/validation-evidence.md`.

<a id="decision-131"></a>

## ADR-131 — The React app is the product; P0/P1/P2 parity fixes

Status: accepted (2026-12-03). User decision: the React app (`web/` with `src/api`) is the version we always prioritize,
because it carries the visual identity we want. The Streamlit UI (`src/ui`) is deprecated.

### Decision (a guardrail to follow to the letter)
- Every user-visible change must reach the React app: the API projection (`src/api/projection.py`) carries it, `web/src`
  renders it, `npm --prefix web run build` passes, and someone has seen it in a browser on `scripts/run_web_local.py`
  (port 8503). Only then is it done.
- Do not launch Streamlit to test or demo. It gets no new features, only fixes that keep it running.
- Screenshots and documentation show the React app.
- Recorded in `.claude/CLAUDE.md` (top rule, the layers table and §25), the `professorvgc-architect` skill (hard
  constraint 5 and the review checklist), `CONTRIBUTING.md` and the README.

### Validation: does every P0/P1/P2 change reach React?
Most changes live in the shared services, so both UIs get them through the answer text: mirror identity (P0-1),
code-written BO1 and BO3 answers, lookups and fact checks (P0-2), the custom-rules notice in BO3 series limitations
(ADR-116), the free-text context (ADR-128/130), telemetry (ADR-127) and job timing (ADR-129). Three gaps showed only in
React:
1. **BO1 warnings were not shown.** `regulation_warnings` never reached the API. That list holds the custom-rules and
   regulation notices (ADR-116) and the sentences removed for contradicting the log (ADR-095), so a React user never saw
   them. Now `game_view` sends `warnings`, and React shows them above each game's answer.
2. **Narrowed bounds had no evidence.** React listed baseline → current only. ADR-123's label (direct observation or
   joint inference) and the hits behind each bound, with turn and HP lost, were Streamlit-only. Now `checkpoint_view`
   adds `bound_evidence` per stat, computed by the same `bound_evidence` and `describe_hit`, and React prints it under
   each narrowed interval.
3. **Team-tray icons (ADR-126):** no gap. The React viewer already falls back to the gen5 sprites.

Checked in a browser with Playwright and OpenAI: a BO1 review of an anonymized corpus game, and a BO3 series
(`series-mb-07`) with 27 evidence lines under its narrowed bounds. Not covered there: no on-screen warning was triggered,
because that game has none. The warning path is covered by a test.

### README
New screenshots from the React app: landing, a BO1 review, and the BO3 stat-point inference with bound evidence. All
use anonymized games. "Run locally" now starts the React app.

### Files touched
`src/api/projection.py`, `web/src/{App.tsx,types.ts,style.css}`, `tests/test_web_api.py`, `docs/images/`, README,
`CONTRIBUTING.md`, `.claude/CLAUDE.md`, `.claude/skills/professorvgc-architect/SKILL.md`.

## ADR-132 — Key-play reasons that add something, and team questions routed out of the review

Status: accepted (2026-12-03). User feedback on a real game: the fixed review format (key plays, lost actions, what the
loser could change) is the expected behaviour and is wanted, but:
1. a knockout's reason was weak: "It was a knockout. By the end of turn 7, A had lost 1 and B had lost 2 Pokemon."
   If a Pokemon fainted, the count went up; the reason repeated the fact;
2. "which pokemon the loser team should change beforehand, to increase their chances of winning?" got the standard
   play review, which does not answer a team-building question.

### Decisions
1. **A knockout's reason says how sure it was and what it changed.** Both parts come from code:
   - the engine's range against the HP the target had: "The engine projected 115.1-137% against 90% HP: every roll
     knocks it out" ("only some rolls knock it out"; "it took more damage than projected for the assumed sets"; or "the
     engine had no projection");
   - the position, only when the knockout changed it: who it put ahead ("It put A ahead on knockouts, 2-1"), a tie
     ("It evened the knockouts at 1-1"), or "B had one Pokemon left". Otherwise nothing; a plain count is not shown.

   A big hit without a knockout now compares the damage with the engine ("The engine projected 40-48% for Pelipper: 49%
   is within the projection"), with the old sentence kept only when there is no projection.
2. **Team-building questions leave the review.** Questions that replace, swap out or substitute a Pokemon, ask which
   Pokemon to change or bring instead, or ask what to change "beforehand" or "before the game" count as beyond the
   recorded game (`_BEYOND_GAME`). Coaching questions ("coach", "should have", "decision") still win. Routing of the 17
   testbench questions and of the 160 corpus questions is unchanged (112 of 160 reviews before and after); only the new
   team-change phrasings moved.

### Checks
- The independent auditor (`scripts/review_audit.py`, which never imports `src`) reads every new sentence. It checks
  the stated HP against the log, the roll verdict against the stated range, the lead, tie and last-Pokemon claims
  against the log's faints, and the big-hit damage against the log. Anything else is reported as unread. It passes on
  every stored corpus game. A bug found on the way: splitting reasons into sentences at ". " broke "Mr. Rime"; the
  split now only cuts before a known sentence start.
- Checked on the user's game through the React API (OpenAI). The review shows the new reasons. The team question gets
  an answer about which Pokemon to change.

### Consequences and open item
The team-change answer is BO1 free text, which the model writes. It addresses the question but is not deterministic,
and the app checks only some of its claims. On the user's game it suggested a fast Pokemon "while still supporting Trick
Room". A code-written team-change lookup could answer it the way reviews are answered: which of the loser's Pokemon did
little, which opposing Pokemon decided the game, and which legal options resist it. That is left for the user to decide.

### Files touched
`src/services/review_facts.py`, `scripts/review_audit.py`, `tests/test_review_facts.py`, `tests/test_review_audit.py`.

## ADR-133 — A code-written answer to "which Pokemon should I replace?", with Smogon quotes

Status: accepted (2026-12-03). The user asked for it after ADR-132 sent team-building questions out of the review. They
suggested calling the Smogon wiki through tool calling to support the "why" and the suggested swaps, even at some cost in
time.

### Why not the model with a Smogon tool
The free-text answer to this question (ADR-132) suggested a fast Pokemon "while still supporting Trick Room". A model that
calls a Smogon tool still chooses what to say. The user also wants answers to stay deterministic. So code calls the Smogon
lookup, the same source the agent tool uses, and code writes the answer. The model is not called at all.

### What the answer contains (new `LookupKind.TEAM_CHANGE`, `services/team_change.py`)
1. **What decided the game.** The opposing Pokemon with the most knockouts against the player, then the most damage.
   Megas and other formes count under their team entry.
2. **A table of the player's Pokemon.** From the log: moves used, damage dealt, knockouts and moves with no effect. From
   the engine: each one's best hit into that Pokemon, that Pokemon's best hit back, and who moves first.
3. **Which of them lose one on one.** The threat needs fewer hits, or as many while moving first. The answer says damage
   does not show support moves, so it never says which Pokemon "did least".
4. **Options.** They come from the usage data's Checks and Counters table for the threat:
   - ranked by Smogon's own score, p − 4d, so small samples rank low;
   - at least 20 weighted encounters and more than 50.0% won;
   - legal in the regulation, and not already on the team (Megas and formes included).

   Each option gets an engine one-on-one. The top rating tier usually has no table, so `ChaosAdapter.get_counters` reads
   the highest tier of the same format that has one (a new `CountersSource` port). Other regulations are never read.
5. **Smogon quotes.** Smogon had no analyses for Champions (it does now, and they are quoted first: ADR-159). So the answer quotes, word for word, the first sentence of the
   option's own analysis that names the threat. It takes the first format that has one, among the Scarlet/Violet VGC
   formats in `smogon_reference_formats`, and labels it with that format. The footer says it is a different game and that
   the quotes are not checked. Quotes come only from the option's own analysis; one from the threat's analysis named the
   option as a teammate ("Sneasler can also threaten Fairy-types"). A new `SmogonAnalysisSource` port fetches them; it
   is the existing dex adapter.

The player is the one the question names, else the winner when it asks about the winner, else the loser. With no
winner, there is no lookup.

### Independent audit and bugs it found
`scripts/lookup_audit.audit_team_change` never imports `src`. It re-reads every figure from the raw log and the usage
files: the knockout count, each Pokemon's moves, damage and knockouts, and each option's encounters and share. It also
checks that each option is new and above 50%, and confirms the "never hit" and "hit them the most" cases. Run with the
real engine on all 196 stored games: from 400 problems to 0, and 0 unread. Along the way it found:
- **Weighted encounters.** Checks and Counters `n` is rating-weighted (97.16), not a count. The answer truncated it to
  "97 encounters" and rounded 50.5% to "50%". It now says "about 97 weighted encounters" and gives one decimal.
- **The engine's checks skip targets it cannot calculate** (a Vivillon-Garden knockout was missing). Damage and
  knockouts are now read from the log's events.
- **HP colour letters (pre-existing bug).** The log adds a colour letter at the 50% and 20% boundaries ("50/100g").
  `damage_wording._percent`, now `logged_percent`, returned no HP for those hits, so the "remaining HP written as damage"
  check skipped them too. Fixed at the source.
- **Formes and Megas.** Aegislash-Blade was not mapped to Aegislash. Floette-Mega was offered to a team with
  Floette-Eternal.
- **Wrong wording.** "Its knockouts came from…" appeared for a threat with no knockouts.
- **Judgments the data cannot support.** A first "did the least" line named a support Pokemon (Whimsicott, 0% damage)
  and was replaced by the one-on-one rule. Options that won 39% were shown as beating the threat.

### Time
Measured warm, with code only and no model: 0.5 s median and 0.7 s p90 per answer. The first Smogon lookup of a format
costs about 1.2 s, and later ones are cached.

### Validation
`tests/test_team_change.py` (208 tests, no network) covers:
- question routing and player choice;
- option filtering;
- quoting;
- the HP colour letter;
- the counters tier;
- every stored game's answer, audited.

Checked in the React app on an anonymized game and on the user's game (OpenAI selected, no model call made). The answer's
table scrolls sideways inside the card.

### Limits
- Checks and Counters ignores the rest of each team.
- The engine uses common sets at full HP with no field.
- The app does not judge roles or synergy, and the answer says so.
- A quoted sentence names the threat but may not be about beating it.
- Smogon text describes another game.

### Files touched
`src/domain/{lookups,models,interfaces}.py`, `src/config.py`, `src/adapters/chaos/chaos_adapter.py`,
`src/services/{team_change,lookup_questions,lookup_answers,review_facts,ground_truth,container,damage_wording}.py`,
`scripts/lookup_audit.py`, `tests/test_team_change.py`, README, `.claude/CLAUDE.md`.

## ADR-134 — Warm up a new web process before its first visitor

Status: accepted (2026-12-03). Asked by the user: fix the open item "cold start, about 24 s for the first job of each
new process" left by ADR-129.

### Context
A profile of a cold BO1 lookup, outside the server, split the cost in two:
- About 13 s of imports while building the pipeline: ADK and LiteLLM (about 6 s), the OpenAI SDK for the embedding
  provider (about 4 s), and the Firestore client (about 4.5 s).
- About 12 s in the first analysis: opening the Firestore gRPC channel and the first Chaos reads (about 7 s), starting
  the Node calculator and dex workers, and the first Smogon read.

The second analysis of the same game took 1 s. Everything slow is paid once per process, or once per container.

### Decision
When the local server starts, one job thread runs a warm-up: a code-written team-change lookup on a stored anonymized
game (`src/api/warm_up_replay.json`, testbench game sample-mc-72). It makes no model call, and it keeps that thread's
container (ADR-129). The turn it writes to the conversation memory is cleared. The warm-up session id cannot match a
visitor's, because owner cookies are random 43-character tokens. A failed warm-up is logged, and its container is
discarded, so the first job only starts cold, as before.

Only one thread warms up. `ThreadPoolExecutor` starts its second thread only when the first is busy, so:
- a job sent during the warm-up runs at once on the second thread;
- an idle server's first job lands on the warm thread.

The first measurement warmed both threads. A job sent at startup then waited 22.7 s in the queue and took 30 s in all,
so that version was dropped.

The cloud worker runs Cloud Tasks requests on server threads, so it warms up in its own thread and then discards the
container. Only the process-wide imports carry over. The cloud API role runs no jobs and does not warm up. Tests never
start the warm-up: it is attached to the server's startup event, and the tests' clients do not run it.

### Result
Method: a fresh server process on a spare port, and one BO1 team-change lookup (OpenAI, ADK) on a game other than the
warm-up's. The time is the job's total from the API. Master is compared with this change, on 2026-12-03, one run each.

| First job | master | warm-up |
|---|---|---|
| 60 s after start, game sample-mb-15 | 20.1 s | 6.6 s |
| 60 s after start, game sample-mc-23 | 16.0 s | 4.0 s |
| Sent as soon as the server answers, sample-mb-15 | 20.1 s (above) | 22.8 s |

The 4-7 s left are reads of the species that are new to this process: every new game pays them, warm or not. A job sent
at startup pays about 3 s more, because the warm-up's imports compete for the CPU.

The first attempt reported a 0.8 s first job. A server from an earlier run was still answering on the port, because
`terminate()` on Windows stops only the launcher. The measurement now ends the whole process tree, and those runs were
discarded.

### Consequences
- A server that has been up for a minute answers its first BO1 lookup in seconds. That is the usual case locally.
- Cloud Run throttles the CPU outside requests unless CPU is always allocated, so the cloud worker's warm-up may not
  finish before its first task. This was not measured. Cloud Tasks, Firestore and Storage were not measured either.
- One run per case on one machine with real Firestore latency, so differences of 1-2 s are noise.

### Files touched
`src/api/{app,runner}.py`, `src/api/warm_up_replay.json`, `tests/test_web_api.py`,
`docs/validation/web-jobs/README.md`, README, `.claude/CLAUDE.md`.

## ADR-135 — A review about both players covers each one in every section the model chose

Status: accepted (2026-12-03). Asked by the user as item P4 of a new priority list: questions about both players'
decisions must cover each player when pertinent facts exist, and nothing unsupported may be added to fill a section.

### Context
In the registered final measurement (ADR-119), "decisions" questions ("Which decisions by each player were the best and
the worst, and why?") met 27 of 33 needs. In all six misses, the model chose key plays or lost actions, but only for
one player: 4 misses in key plays and 2 in lost actions, while the catalog had facts for the other player too. The limit
rule of ADR-110 only kept a player's fact the model had chosen. It could not add one the model left out.

### Decision
When the answer is for both players (`catalog.advised` has two names), a section the model chose for one player also
gets the other player's most important fact in that section, if the catalog has one (`_missing_players` in
`review_answer.py`). The ADR-110 limit rule then keeps one fact per player.

- A section the model did not choose stays out, so code never adds a section to fill the answer.
- Added facts come from the same verified catalog (`scripts/review_audit.py` checks every one), so nothing unsupported
  is added.
- Questions about one player are unchanged.

The ADR-110 test that asserted the old behaviour (three plays by p1 only, for a question about both players) now
expects p2's play.

### Result (no model calls)
The 30 frozen BO1 cases were rebuilt with the same evidence stage, and the model's stored replies were used instead of
new calls. The old rule reproduced the stored "shown" facts in 30 of 30 cases.

| Needs met in the answer | before | after |
|---|---|---|
| decisions (10 cases) | 27/33 | 33/33 |
| turning + coach_loser (20 cases) | 49/49 | 49/49 |

Reference version 1 is development data since ADR-119, so this is not a new final measurement. In the React app, a
decisions question on an anonymized game showed key plays of both players.

### Consequences
- An answer about both players can now show a fact the model did not choose. It is the other player's most important
  fact in a section the model judged relevant, not a judgement that it is that player's best or worst decision.
- The section limits are unchanged, so another fact of the first player can be dropped to make room.

### Files touched
`src/services/review_answer.py`, `tests/test_review_facts.py`, `.claude/CLAUDE.md`.

## ADR-136 — Each piece of advice says what it would change on its turn, or that it cannot be evaluated

Status: accepted (2026-12-03). Asked by the user as item P5: advice such as "should have protected, attacked or
switched" must be checked against the state at that moment, tell "would avoid a knockout" apart from "would raise the
chance of winning" (the second needs an extra strategic reason), point to its turn and evidence, and state when the
alternative cannot be evaluated instead of recommending it with certainty.

### Context
The code-written advice (ADR-097) already used the state at that move: the confirmed moves and the bench, the target,
the target's HP, the projected damage, and the speed order from the engine. The "Why" gave the evidence. Two things
were missing:
- what the alternative would change, and what it would cost;
- for speed control, that the effect cannot be judged on the turn it is used.

The answer's footer said only that an option "does not predict what the opponent would have done next". No fact
claimed a better chance of winning, but no fact said so either.

### Decision
`ReviewFact.effect` (new, empty by default) holds what the advice would change on its turn. It is written by code and
printed as **Effect:** after the **Why:**.

| Advice | Effect |
|---|---|
| A sure knockout with another move or target | It would have knocked out X this turn, if the move hit. |
| Protect, or a switch, before a knockout | It would have avoided this knockout this turn, but X would not have used its move. |
| Speed control | Not evaluated for this turn: the new order applies from the next turn, and the threat could still knock X out first. |
| Lead option | X would have stayed out of turn 1's KO range, but the opposing leads could have chosen other moves. |
| Plan for the main threat | none: a strategic point whose reason gives the knockouts and their turns |

No effect claims a better chance of winning. The footer now says that an option's effect is only for its turn, and
that the app does not predict what the opponent would have done next or whether the game would have been won.

`scripts/review_audit.py` rebuilds each effect from the fact's own text, without importing `src`. A missing or changed
effect is a problem. New wrong versions that the tests must catch:
- "and win the game" in place of "this turn, if the move hit";
- "would still have used" in place of "would not have used".

### Result (no model calls)
- 197 stored games with the test engine: 17,915 checks, 0 problems, 0 unread.
- The 30 BO1 reference games (development data) with the real engine and Firestore: 3,621 checks, 0 problems. Advice
  kinds found: 18 better moves, 6 Protect, 7 switches, 3 speed control, 2 leads and 42 plans, each with the effect in
  the table above.
- In the React app, a coaching question showed the switch option with its effect and the new footer.

### Consequences
- Speed control advice still appears, labelled as not evaluated for its turn. Dropping it would hide a real option; the
  label keeps it from reading as a sure fix.
- The effect does not weigh what is lost beyond the move not used, such as a Swords Dance boost later in the game.
- A paid run was not needed: the model still only picks fact ids.

### Files touched
`src/domain/review_facts.py`, `src/services/{review_facts,review_answer}.py`, `scripts/review_audit.py`,
`tests/test_review_audit.py`, `.claude/CLAUDE.md`.

## ADR-137 — BO3 advice for the next game, from the earlier games only

Status: accepted (2026-12-03). Asked by the user as item P6:
- compare the leads, choices and reveals of earlier games to suggest an adaptation for the next game, using only what
  the player would know by then;
- describe observed changes without stating the opponent's intent as fact;
- prove with tests that swap the games and add information revealed later that no advice uses future data.

### Context
The series summary (ADR-114) printed each game's leads and Pokemon brought, plus one whole-series "Plan for X next
time" fact. Nothing compared one game with the one before it. Nothing was advice before a game: the only series advice
used every game, including the last.

### Decision
- **Changes in each game's line.** After game 1, each game line ends with "Changes since game N-1:". It lists each
  player whose lead differs from the game before ("led A and C instead of A and B") and the Pokemon a player brought for
  the first time. It only states what happened and gives no reason for it.
- **Advice before each game.** For each advised player and each game N from 2 on, `before_game` builds facts from
  `evidence.games[:N-1]` and `states[:N-1]` only:
  - "Plan for X's Y." when that opposing Pokemon made at least two of this player's knockouts in games 1 to N-1, with
    each knockout listed;
  - "Plan a lead against X's A and B." when the opponent led the same pair in every one of games 1 to N-1.
  
  Each has the effect "It uses only games 1-(N-1); later games are left out, and the opponent can bring or lead
  differently". They are printed under "Before game N", a new `BEFORE_GAME` turn value (-1), and the model only picks
  their ids, as before.
- **Audit.** `scripts/series_audit.py` (still no `src` import):
  - rebuilds each before-game fact and its effect from the logs of games 1 to N-1 only;
  - checks every listed change, and that no change is left out.

### Tests that prove no future data is used
- On the 11 stored three-game series:
  - the advice before game 2 is the same with and without game 3;
  - the advice before game 3 is the same when game 3 is replaced by another game.
- With games 1 and 2 swapped, the advice before the second game is checked by the auditor against the old game 2's log
  alone.
- A deliberate leak, building from games 1 to N instead of 1 to N-1, failed 40 tests.
- Wrong versions caught: an invented "brought for the first time", a change left out, a span that includes game N, an
  effect naming the wrong span, and a fact moved to a later game.

### Result
- 18 stored series: 47 game lines with 28 "Changes since" clauses, and 85 before-game facts (41 threats, 44 leads).
  0 problems and 0 unread.
- In the React app, a stored three-game series (anonymized, OpenAI) showed the changes in each game line and a "Before
  game 2" plan, with its effect.

### Consequences
- A repeated lead or a threat is an observation, not a prediction. The effect says that the opponent can choose
  differently, and nothing says why they changed.
- The advice names what to plan for, not how: it does not pick a counter-lead or a set. ADR-133's team-change answer
  does that for BO1 only.
- One earlier game is enough for a lead fact before game 2. It may be weak evidence; it is labelled "in game 1".

### Files touched
`src/domain/review_facts.py`, `src/services/{series_facts,review_answer}.py`, `scripts/series_audit.py`,
`tests/{test_series_facts,test_bo3_parallel_reviews}.py`, `.claude/CLAUDE.md`.

## ADR-138 — The team-change answer shows status moves and the rest of the opposing team

Status: accepted (2026-12-03). Asked by the user as item P7:
- refine the team-change lookup (ADR-133) to weigh an option against the four Pokemon brought and support roles, not
  only one on one;
- keep quotes from other formats clearly labelled;
- never call a support Pokemon useless for dealing little damage, and never present a one-on-one edge as a sure way
  to improve the team.

### Context
ADR-133's answer compared each option with the threat only. It said that the Pokemon losing one on one "are the places
where a replacement that handles it would help most", which reads as a verdict. Its only note on support was a general
sentence. The footer already said that a replacement gives up what the replaced Pokemon did, and the Smogon quotes
were already labelled with their format.

### Decision
- The table has a new "Status moves" column. It lists the status moves (the Protect family left out) and the speed
  control moves each Pokemon used, from the log, with each move classified by the engine's move data. A first version
  called the column "Support moves". In the React app it listed Swords Dance, a boost to the user, so it was renamed.
- "Lose one on one" no longer calls those Pokemon the places to replace. It now says that losing one on one does not
  make a Pokemon the one to replace, names the status moves of the Pokemon that lose ("moves whose value damage does
  not measure"), and says the app does not judge which Pokemon did least for the team.
- Each option is also compared one on one with every other Pokemon the opponent brought: it beats, loses to, or neither
  surely against each. The options header says that beating one Pokemon is not a guarantee that the team does better.
- The Smogon labelling is unchanged.

`scripts/lookup_audit.audit_team_change` adds these checks:
- each listed status move was used by that Pokemon;
- each option's "Against the others" line names every other Pokemon the opponent brought, once each;
- the "not a guarantee" sentence is there when options are shown;
- the answer never says "useless", "did (the) least" outside the app's own disclaimer, or "will win" or "will improve".

A test feeds a wrong version of each check, and the auditor catches all of them.

### Result (no model calls)
- 196 stored games (test engine, sample usage data): 767 rows checked, 0 problems. That data has no Checks and Counters
  entries, so no options appear there.
- The 30 BO1 reference games (development data) with the real engine and Firestore:
  - 30 answers, with 55 options compared with the rest of the opposing team;
  - 16 answers name status moves of the Pokemon that lose one on one;
  - 0 problems in the new checks.
  - The option figures could not be checked locally: Firestore holds the VGC usage data, but the local Reg M-B file is
    singles data (`gen9championsbssregmb`, see CLAUDE.md §12) and there is no local Reg M-C file. The figures check
    is still tested on its own data.
- In the React app: the "Status moves" column, and the note naming Banette's Swords Dance and Incineroar's Helping Hand.

### Consequences
- The rest-of-team comparison is still one on one, at full HP with no field effects. It does not model doubles
  positioning, partners or roles such as redirection.
- Damaging support moves such as Fake Out are not listed as status moves, because the engine classifies them as
  attacks.
- The app still does not choose which Pokemon to replace.

### Files touched
`src/services/team_change.py`, `scripts/lookup_audit.py`, `tests/test_team_change.py`, `.claude/CLAUDE.md`.

## ADR-139 — A blind review of coaching answers by experienced players

Status: accepted (2026-12-03). Asked by the user as item P3:
- build a new set of games and questions, apart from the development cases;
- compare the current answer with the deterministic reference selection;
- have experienced players rate usefulness, feasibility and justification blind, and record each serious error on its
  own;
- report per question type with good and bad examples, and never claim strategic superiority from another model's
  score.

### Context
Every quality figure so far came from audits, which check facts, and from model judges (ADR-103, ADR-118). The final
measurement (ADR-119) did not show the model's selection to be better than the product without a model (2 to 0, with 24
verdicts that changed with the order). Nobody who plays the game had judged the advice.

### Decision
`scripts/player_review/` builds the set, the answers, the rating page data and the report.
- **Games.** 16 recent public games (8 Reg M-B, 8 Reg M-C).
  - Excluded: anything in the 1,681 development replays or the frozen set, any player of a frozen game, a second game
    by the same player, forfeits and games under 6 turns.
  - An earlier filter also dropped every player seen in the development replays. It kept 2 games, because almost every
    recent player appears there, so only games are now kept apart.
  - Anonymized with `private_games`, and checked with `leaks`.
  - The download uses a generic user agent, with no project details.
- **Questions.** The testbench's turning, coach_loser and decisions questions, in rotation: 6, 5 and 5.
- **Answers.** Each case gets the product's answer (gpt-4o-mini through ADK, OpenAI key only) and the reference
  selection (`render_review(catalog, catalog.facts)`, no model). They are labelled A and B in a seeded random order,
  and the key stays in a git-ignored file until the ratings are in.
  - 5 of 16 pairs are identical; the page shows them once.
  - Fact audit on all cases: 1,615 checks, 0 problems.
- **Rating page.** A private claude.ai page:
  - it shows each game as plain turns;
  - raters score usefulness, feasibility and justification (1 to 5), add each serious error separately, and choose a
    preference;
  - each rater writes only their own document (`ratings/{self}`, write `self`), which only the owner and editors read;
  - "Copy all my ratings" covers raters who cannot write to the store.
- **Report.** `report.py` unblinds per question type. It gives:
  - mean scores, preferences with a sign test, and the best and worst rated answer;
  - every serious error on its own line, with its case, answer and rater (R1, R2, ..., never an account id).
  
  Its last line says that a model's rating is not used as a measure of strategic quality.

### Alternatives considered
- Asking a model to rate strategy: rejected, as the user asked. Judges were only checked against hand labels for facts
  (ADR-103).
- Showing the raters which answer used the model: rejected; it would no longer be blind.

### Consequences
- The ratings are not in yet: the user has to invite experienced players. The report, the examples and the errors per
  question type come after that.
- 16 cases and a handful of raters can show large differences and serious errors, not small effects.
- After the report is read, this set is development data, like reference version 1.
- A rater must be invited by e-mail as an editor or contributor to write to the store. Otherwise they send the copied
  text.
- Follow-up, asked by the user: each case on the page links to its original replay on Pokemon Showdown, so raters can
  watch the game.
  - The links are rebuilt by anonymizing each downloaded replay again and matching it with its case (16 of 16).
  - They are written to the git-ignored `links.json` and published only with the private page. The rule that the
    repository keeps no link or replay number still holds.
  - A replay shows the real player names. That does not reveal which answer used the model.

### Files touched
`scripts/player_review/{__init__,build,answers,page,report}.py`, `docs/validation/player-review/`,
`tests/test_player_review.py`, `.gitignore`.

## ADR-140 — The quota covers both providers, the whole site and IPv6 networks

Status: accepted (2026-12-26); changes ADR-036.

### Context
ADR-036 capped only OpenAI, because Gemini was cheap and Streamlit was the app. Gemini is now the React app's default
provider, so the default path had no limit at all. The one-analysis-at-a-time rule depends on a cookie, which a script
can drop. Two addresses of one IPv6 /64 counted as two visitors, although one host controls the whole network.

### Decision
- `PROFESSORVGC_GEMINI_DAILY_ANALYSIS_LIMIT` works like the OpenAI one. `PROFESSORVGC_TOTAL_DAILY_ANALYSIS_LIMIT` covers
  all visitors and both providers.
- An IPv6 visitor is counted by its /64, in the service, so both UIs follow it.
- A visitor's own limit is checked before the site's, so a visitor over their limit cannot use up everyone else's.
- One counter document per bucket, raised in a transaction, replaces one document per slot: a site limit of 100 would
  have needed up to 100 reads per analysis. In cloud mode every counter and the job are written in one transaction.
- The public cloud API does not start without the three limits and the secret. Local use stays unlimited by default.

### Alternatives considered
- A default limit instead of refusing to start: rejected, the right figure depends on the operator's budget.
- A CAPTCHA or accounts: later, if the limits prove too weak.

### Consequences
- When the site's limit is reached, everybody waits until 00:00 UTC. Someone with many addresses can cause that, but
  cannot raise the bill above it.
- Analyses are counted, not money. The provider's own spending limit is an operator step (`docs/web-deployment.md`).
- Counts of the day of the upgrade restart, because the document format changed.

### Files touched
`src/services/{usage_quota,container}.py`, `src/adapters/usage/firestore_usage_quota.py`, `src/config.py`,
`src/api/{app,cloud_jobs}.py`, `src/domain/interfaces.py`, `.env.example`, `tests/{test_usage_quota,test_web_api}.py`.

<a id="decision-141"></a>

## ADR-141 — Every cloud job ends, expires and can be deleted; one script deploys the web app

Status: accepted (2026-12-26); completes ADR-076.

### Context
Reproduced with an in-memory Firestore: when a worker died during a job, the next delivery found the lease active, did
nothing and answered 204. Cloud Tasks then dropped the task, the job stayed "running" for ever, and its visitor could
not start another one. `CloudJobStore` had no tests. It also always opened the `(default)` Firestore database, while the
project's data is in a named one. Replays, which contain player names, had no expiry.

### Decision
- **A held job is an error.** `claim` raises `JobBusy`, the worker answers 503, and Cloud Tasks delivers again for up to
  an hour, longer than the 20-minute lease. Progress renews the lease.
- **Nothing stays open.** An unreadable payload fails the job. A job whose lease ended 10 minutes ago, or that waited an
  hour in the queue, reads as failed and no longer blocks its visitor, even if no delivery returns.
- **Fixed worker threads.** Jobs run on a pool of `PROFESSORVGC_WEB_WORKER_JOBS` threads (default 1). Each thread keeps
  its own Node processes (ADR-129), and the web server retires its threads without closing them.
- **Retention is one day,** the life of the cookie that owns a job. After that the API denies it. Firestore TTL and a
  bucket rule delete the data. "Reset and delete my data" deletes it at once. A refused submission keeps no replay.
- **Both stores use `PROFESSORVGC_FIRESTORE_DATABASE_ID`.**
- `scripts/deploy_web.sh` creates both services, the queue, the bucket and the retention rules. The footer has a privacy
  notice with the operator's contact, which the script requires.

### Alternatives considered
- Renaming `Dockerfile.web` to `Dockerfile`: rejected. A build trigger that deploys Streamlit from `Dockerfile` would
  start publishing the React image to that service. Its header now points to the script.
- Retrying a paid call after a crash: rejected, as in ADR-076.

### Consequences
- Tested with in-memory Firestore and Storage, both roles together, and a dry run of the script. **Not tested on Google
  Cloud**; `docs/web-deployment.md` has the checklist to finish first.
- A visitor whose worker died waits up to 30 minutes before the job reads as failed.
- The local SQLite store has no automatic expiry; the same button deletes its data.

### Files touched
`src/api/{app,cloud_jobs,jobs,runner}.py`, `src/adapters/memory/firestore_conversation_memory.py`,
`src/services/container.py`, `scripts/{deploy_web.sh,cloudbuild.web.yaml,web_storage_lifecycle.json}`, `Dockerfile`,
`Dockerfile.web`, `.gitattributes`, `web/src/{App,Privacy}.tsx`, `docs/web-deployment.md`,
`tests/{fake_firestore,test_cloud_jobs,test_web_api}.py`.

## ADR-142 — Limits on public input before any quota applies

Status: accepted (2026-12-26).

### Context
A BO1 replay was limited to 2 million characters, but a BO3 game was not: 30 million were accepted. `/bo3/import` had no
limit on calls and can hold a server thread for a minute while it reads Showdown.

### Decision
- Each BO3 game has the BO1 limit. `BodyLimit` refuses a body over 12 MB while it arrives, also without a declared length.
- One visitor may import or submit 20 times a minute, by the quota's address rule, not by cookie.
- At most four imports run at once in one process; the next one gets 503.

### Consequences
The counts are per process, so the real limit is multiplied by the number of API instances (two in the deploy script).
They protect the server; the quota protects the bill.

### Files touched
`src/api/{limits,app,contracts}.py`, `tests/test_web_api.py`.

<a id="decision-143"></a>

## ADR-143 — Questions beyond the game, English only, and one conversation per replay

Status: accepted (2026-12-26); extends ADR-105.

### Context
Of 24 legitimate questions we tried, 12 got a review of the game although they asked something else, such as "How much
damage would Moonblast do to Incineroar?" or "Is Protect good?". The rules that choose the answer read English, so
Portuguese questions were routed by chance. BO1 follow-ups shared one conversation per browser, so an answer could see
questions about another game.

### Decision
- `_GENERAL` recognizes present-tense and "would" questions about the rules, a pair of Pokemon or future games. Naming
  a moment of the battle ("on turn 3", "this game") keeps the review. Anything still unknown stays a review, whose facts
  code writes.
- "Is A faster than B?", "Does A outspeed B?" and "How much does A do to B?" get the existing one-on-one lookup, which
  already gives both sides' damage and the speed order. They need no model.
- A question that is not in English is refused before the quota, with a message that says so. The check counts common
  words, so names alone are always accepted. The user asked for English only for now, so the older Portuguese patterns
  stay but the app no longer reaches them.
- A BO1 conversation belongs to one visitor and one replay, identified by its log. Clearing a visitor clears them all.

### Alternatives considered
- Free text for every unknown question: rejected. A review cannot state a false claim about the game; free text can.
- Asking a model to choose the kind of question: rejected for now; it adds a call and cannot be tested offline.

### Consequences
- More questions reach free text, the only answer a model writes. Lookups take some of them away again. The checks on
  free text did not change, and the last measurement (1 contradicted claim in 131, ADR-130) is from only 16 answers.
- A short question in another language with no common word can still pass.

### Files touched
`src/services/{review_facts,lookup_questions,question_language,container}.py`, `src/domain/exceptions.py`,
`src/api/{jobs,runner}.py`, `src/adapters/memory/*.py`, `web/src/App.tsx`, `tests/{test_question_language,test_lookups,
test_review_facts,test_memory,test_web_api}.py`.

## ADR-144 — A switch-in must survive both opponents, and projected damage is called an estimate

Status: accepted (2026-12-26); changes ADR-085.

### Context
A switch was suggested when the strongest hit of either opponent left the switch-in more than half its HP. In doubles
both can aim at it on the same turn, so "would have taken at most 20%" could be false. Separately, the real damage was
inside the projected range in 59.7% of hits without a knockout, because the log hides sets, and the page showed those
ranges as raw data without saying so.

### Decision
- The strongest confirmed hits of both opponents are added up, and the total must stay under half of the switch-in's HP.
  The advice names both moves and prints the total. An opponent behind its own Protect still counts for nothing.
- Reviews say that projected damage is an estimate. The page shows a table of estimated and real damage instead of JSON.

### Consequences
- Fewer switches are suggested. How many fewer was not measured.
- Only moves shown in the game count, so an unseen stronger move can still do more.
- This makes the advice safer, not better: strategic quality still needs the players' ratings of ADR-139.

### Files touched
`src/services/{decision_review,review_facts,review_answer}.py`, `src/domain/models.py`,
`src/adapters/llm/prompts/explanation_system.txt`, `web/src/{App,DamageEstimates}.tsx`, `web/src/{types.ts,style.css}`,
`tests/test_decision_review.py`.

## ADR-145 — Questions about one turn, Pokemon or lucky event are answered from the log

Status: accepted (2026-12-26).

**Context.** An offline sweep sent about 190 realistic questions through the real parser, engine and usage data, with the
model replaced. None crashed, but many got the wrong kind of answer. "What happened on turn 1?" and "Why did Pelipper
faint?" both got the general review, which did not mention turn 1 or Pelipper. Every question the router does not know
becomes a review, the review's facts cover the whole game, and the model only chooses among them, so no prompt could fix
it. Common wordings ("A vs B", "best item for A", "what counters B", "is B scarfed") also missed the existing lookups or
went to a review because of one keyword ("should ... have").

**Decision.**
- New lookups, written by `services/game_log_answers.py` with no model call: one turn (`TURN`), how a Pokemon fainted
  (`FAINT`), what one or every Pokemon did (`ACTIONS`), what a set showed (`SHOWN`) and critical hits and misses (`LUCK`).
  `COUNTERS` lists the Checks and Counters options for one Pokemon, and how the other player's Pokemon do against it.
- A lookup now wins over a review, because `parse_lookup` understands the whole question. A team change does not: it is
  found by keyword. A judgement ("was turn 2 a mistake?") is never a lookup.
- A BO1 review whose question names one or two turns, or one Pokemon, starts with the log's facts about them
  (`named_facts`, `AnalysisEvidence.review_focus`). This covers the wordings no pattern lists.
- Usage answers also show the most common spreads, in Champions stat points (0-32). The text said "256 Atk", the engine's
  internal scale; free text read the same wrong figure.
- "What should I replace X with?" is about the player who has X, not always the loser.
- Parser: an eaten Berry is no longer held again when the log prints its healing, which gave Knock Off and Acrobatics the
  wrong power (3 of 4,169 stored hits). The event stays in the timeline, because stored BO3 evidence names hits by their
  position; `told_events` hides it from answers and prompts. Flame Orb and Toxic Orb are recorded from their status line.
- API: a 422 answer no longer sends the input back, and text that is not valid Unicode gets a 422 instead of a 500. A
  replay with a byte order mark is read, and a failed download no longer shows the network library's error.

**Alternatives considered.** More patterns alone: in a batch of 28 wordings written after the second round of patterns, 18
of the 24 that asked for a fact still fell to a review or free text. Letting the model answer from the timeline: it could then invent, and it costs a
call. Filtering the review to the named turn: many turns have no fact, and the review would be empty.

**Consequences.** `scripts/lookup_audit.audit_game_log` and `audit_counters` re-read every figure and never import `src`.
All 197 supported stored BO1 games pass, one answer per turn and per Pokemon. The sweep's questions were written by us,
not collected from users. BO3 questions still always get the series review. What the model picks for a review was not
measured again. Luck leaves out flinches, sleep turns, full paralysis and damage rolls, and the answer says so.

**Files touched.** `src/domain/{lookups,models}.py`, `src/services/{game_log_answers,lookup_questions,lookup_answers,
team_change,explanation,review_facts,ground_truth,battle_context}.py`, `src/adapters/parsers/showdown_parser.py`,
`src/adapters/parsers/showdown_log/{combatants,handlers/conditions}.py`, `src/adapters/{replay_url_fetcher,
chaos/chaos_adapter}.py`, `src/api/{app,contracts}.py`, `scripts/{lookup_audit,battle_log}.py`, tests.

## ADR-146 — A question gets the part of the game it asks about

Status: accepted (2026-12-26).

**Context.** After ADR-145, different questions still got the same answer. On 108 questions tagged with the answer they
should get, one identical review came back 56 times and 32 answers were right. "Who won?", "What were the leads?", "Who
had Tailwind up?" and "hello" all got the general review. There were two causes. Every question no exact pattern knew
became a review, and a review's facts cover the whole game, so "Should I have switched on turn 2?" listed plays of turns
11 and 14.

**Decision.**
- `question_topics.py` finds what a question names, by keyword: result, knockouts, leads, Pokemon brought, speed control,
  weather, terrain, screens, Mega, Protect, switches, status, shown sets, luck, totals. A keyword is enough because each topic's
  answer (`topic_answers.py`) lists everything the log has on it; exact patterns are still needed where a condition would
  change a computed result.
- A plain question gets only that. A judgement ("should", "good", "worth") gets those facts and then the review.
- `narrowed_catalog` leaves the model only the facts on the turn, topic, move or Pokemon named. With none left, the answer
  says the app's rules found nothing to point out and gives no verdict, with no model call. Questions about the whole
  game keep the full catalog.
- A question with no word about a game, a play or Pokemon gets a text on what the app can answer, with no model call. A
  review given to a question the app did not recognize says that it is a general one.
- Looser wordings for one or two named Pokemon (`_by_words`). Two Pokemon in the past tense get what they did to each other.
- A BO3 answer starts with the same facts, from the game named or from every game. Naming a game keeps only its facts.
- A Berry that the log removes in two lines is told once.

**Alternatives considered.** Only more exact patterns: ADR-145 showed that they miss most new wordings. Asking the model
for the topic: it would cover more wordings, but it costs a call and could not be measured without paid calls. It is
the next step if real questions often miss. ADR-145 rejected filtering a review to its turn because it could be empty; with the turn's log
printed first, an honest "no verdict" is better than unrelated plays.

**Consequences.** `scripts/topic_audit.py` re-reads every topic from the raw log for all 197 supported stored BO1 games.
Writing it found that a Ditto copying a Mega counted as a Mega Evolution, that Meowstic's Mega was left out, and that
Ally Switch broke the switch list. On 68 questions written before the last wording changes and run once on two games, 114
of 136 answers were right, against 24 for the code before this ADR; the most repeated answer fell from 39 times to 7. We
wrote these questions, so they do not measure real users. The model was replaced, so its choice of facts and its free text
were not measured. Keywords can misfire: "What's the weather in London?" gets the game's weather.

**Files touched.** `src/domain/{lookups,review_facts}.py`, `src/services/{question_topics,topic_answers,asked_facts,
game_log_answers,lookup_questions,lookup_answers,review_facts,review_answer,ground_truth,series_analysis,battle_context}.py`,
`scripts/{topic_audit,lookup_audit}.py`, `tests/{test_question_topics,test_game_log_answers,test_lookups}.py`.

## ADR-147 — A follow-up is about the conversation, and a rules question is not about the game

Status: accepted (2026-12-26).

**Context.** We collected what VGC players ask: the review checklists of vgcguide.com and Victory Road, the Smogon After
Action Report and 66 questions of its "simple questions" thread. From these we wrote 103 questions and 22 two-step
conversations, with the expected answer tagged before any run. The code before this ADR answered 1 of the 22
conversations and 62 of 100 answers on the first half of the questions. There were two causes:
- The rules that choose an answer read only the last question, although the memory held the conversation. "Why did it
  faint?" and "was that a mistake?" reviewed the whole game, and "and the back?" was not recognized.
- Every question the rules did not know was taken to be about the game, so "What is the difference between open and
  closed team sheets?" got a review.

**Decision.**
- `follow_ups.completed_question` completes a question from the user's earlier ones before anything reads it: a new Pokemon or
  turn replaces the old one, a pronoun becomes the Pokemon, a question with no subject gets the last one. It reads only the
  user's messages, because an answer names many Pokemon and turns. Small talk does not become the subject.
- `ground_truth.in_context` is the one shared step, called by all three backends. The memory and the result keep the words the
  user typed, and the answer starts with how a follow-up was understood, so a wrong reading can be seen.
- A present-tense question is about the recorded game only when a word ties it to that game ("I", "did", "this game").
  Otherwise it goes to free text.
- "Are you sure?" gets a fixed text on what comes from the log and what is an estimate, with no model call.
- "Would I have won if...?" first says that the app does not replay a game with a different play.
- A turn's answer also counts the Pokemon each side has lost by then.
- A key play whose damage was above the projection now names the critical hit. The engine projects a normal hit, so the reason
  used to blame the assumed set.

**Alternatives considered.** Letting the model rewrite the follow-up: it may cover more wordings, but it costs a call on
every question and could not be measured without paid calls. Using the last answer as context: it names too many
things to choose from. Only adding words to the patterns: on reserved questions that got 70 of 102 answers right and left the rules
questions wrong, so the default was changed instead.

**Consequences.** Measured once on questions and conversations written before the last rules, new code against the code of
ADR-145: 70 of 80 answers against 40, and 18 of 20 conversations against 5. The misses were then fixed, so later runs on these
sets are not evidence. We adapted the questions from public pages, and the model was replaced, so neither real users
nor free text were measured. More questions now reach free text, which costs a call and is checked less than a review. A BO3
series still has no conversation memory. Asking "why?" after a whole-game review gives the same review again.

**Files touched.** `src/domain/lookups.py`, `src/services/{follow_ups,ground_truth,analysis_service,adk_orchestrator,
langchain_orchestrator,question_topics,lookup_questions,lookup_answers,asked_facts,review_facts,game_log_answers,turning_point}.py`,
`scripts/{lookup_audit,review_audit}.py`, `tests/{test_follow_ups,test_backend_parity,test_question_topics,test_review_facts,
test_review_audit}.py`.

<a id="decision-148"></a>

## ADR-148 — A judgement question starts with a verdict, its reasons and how far to trust it

Status: accepted (2026-12-29).

**Context.** After ADR-146 and ADR-147 the answer was about the right subject, but it often did not judge. On 160 stored
games, "Was my lead good?" ended in "gives no verdict" in 149, "Which four should I have brought?" in all 160, and "What could
I change?" only named the main threat, with no plan, in 103. We also read 56 pieces of concrete advice by hand. Most
were defensible, and four kinds were not: Protect for a Pokemon with 1-6% HP, "every roll knocks it out" from full HP without
mentioning a Focus Sash, Zap Cannon as speed control, and a speed order that changed by 91 against 89.

**Decision.**
- `judgement_questions` finds the judgement asked for: the lead, guessing the opposing lead, the four, Protect, when to
  protect, luck, an early loss, the least useful Pokemon, or team against plays. A plain fact or a general question gets none.
- `direct_answers` writes a verdict, its reasons and "How far to trust this". Code writes all of it; the model is not asked.
- A signal was compared with the results of the stored games before it was used, and the answer states its strength:
  - Used: the side ahead after turn 3 won 57 of 84; one-on-ones named the right side of 68% of 616 knockouts.
  - Used as weak: Pokemon that usually run Fake Out or Tailwind led about 42% of the time, against 33% for any Pokemon.
  - Not used: one-on-ones between the leads matched the winner in 35 of 74 games, and being ahead after turn 1 in 48 of 102.
    A critical hit or miss that changed a knockout favoured the winner in 22 games and the loser in 19, so luck is listed, never blamed.
- One-on-ones and damage do not measure support, so a Pokemon with a support move is not called a bad pick or a wasted loss.
- "When should I have protected?" only counts a knockout by a move the opponent had already shown, so it is not hindsight.
- The plan for the main threat says who of the six beats it one on one, or to attack it with two Pokemon.
- The four bad kinds of advice are gone: no Protect or switch at 25% HP or less, or for the last Pokemon; a Focus Sash caveat;
  no inaccurate speed control; a speed order must change by more than 10%.
- A review starts with the section asked for: "What could I change?" with the changes, "What was the turning point?" with it.
- A judgement with a rule is never "not recognized" and never goes to free text.

**Alternatives considered.** Letting the model write the verdict: it can cover more, but its claims could not be checked, and
measuring it needs paid calls. Judging a lead by one-on-ones: the data did not support it. A win probability: 160 games are too
few to fit one. Leaving "no verdict": honest, but it did not answer the question.

**Consequences.** `scripts/verdict_audit.py` re-reads the figures of nine questions on 160 games from the raw log: no wrong
figure and no unread line. Finding the right judgement was measured on four sets, each written before its run and run once
before the rules were fixed for it: 80 of 90, 31 of 50, 26 of 40 and 31 of 40. In the last set all 13 plain questions were left alone, and
the misses were new wordings of a judgement, which still get the related facts. The rules match words, so other wordings will be missed.
The strengths come from the same stored games the rules were checked on. No strong player has reviewed the advice. Questions on
switching, Mega timing and Trick Room still get facts without a verdict. A BO3 series gets no short answer.

**Files touched.** `src/domain/{models,review_facts}.py`, `src/services/{direct_answers,judgement_questions,decision_review,
explanation,ground_truth,review_answer,review_facts,team_change,turning_point}.py`, `scripts/{verdict_audit,review_audit}.py`,
`tests/{test_direct_answers,test_review_audit}.py`.

## ADR-149 — The advice is compared with Smogon's analyses, and silence is not an error

Status: accepted (2026-12-29).

**Context.** The figures in an answer are checked against the log, but no outside source checked the advice. Reading every
answer by hand does not scale. Smogon publishes VGC analyses for Champions (69 Pokemon, 63% of the team slots in the 160 stored
games). ADR-133 said there were none; that is no longer true.

**Decision.**
- `scripts/smogon_alignment.py` reads "Y threatens X" from "Checks and Weaknesses" and keeps the sentence and its conditions
  (rain, Trick Room, Choice Scarf). It reads the one-on-ones from the answer the user sees, and never imports `src`.
- Each one-on-one is aligned, contradicts, or "Smogon does not say". Only a stated threat is evidence.
- The result is compared with a base rate: the same Y against analysed Pokemon that do not name it.
- `scripts/smogon_testbench.py` runs the app on the stored games and fails when agreement with Smogon drops by more than 2
  points against `baseline.json`, or when a contradiction marked `app_fixed` is back.
- **Where to read why a contradiction was accepted:** `tests/fixtures/smogon_alignment/reviews.json`, one line each, with the two Pokemon,
  the decision and the reason in `note`. Read it before judging or changing a one-on-one. `python -m scripts.smogon_testbench --show 50`
  prints the ones not decided yet, with Smogon's sentences.
- A contradiction is decided once in that file: `app_wrong`, `app_fixed`, `effect`, `condition` or `misread`. The key holds
  the sentences, so it opens again when Smogon changes its text.
- Smogon's text is downloaded to `.cache/`, not committed. It comes from `pkmn.github.io/smogon`, a project that republishes Smogon's
  analyses as JSON, not from an official Smogon API. The copy is only renewed with `--refresh`.

**Alternatives considered.** Two classes, aligned or not: Smogon is silent on 93% of the one-on-ones, so silence would count as
error. A model as the judge: paid, and its reading could not be checked. A fixed target such as 90% agreement: Smogon describes
doubles and the app computes one-on-ones, so full agreement is not expected.

**Consequences.** On 120 hand-labelled mentions the reader made no false threat and missed one. First run: 9,755 one-on-ones, 542
aligned, 160 contradict. When Smogon names Y as a threat to X (205 pairs) the app has Y winning 55% and losing 22%, against 35%
and 35% for the same Y elsewhere. There are 51 distinct contradictions; 24 are decided and 27 are open. The decisions were made by
reading the sentences, not by a strong player. One was an app error: a one-on-one ignored the weather a Pokemon
brings with its own ability (fixed in ADR-150). Only one-on-ones are compared; leads,
turns and luck are not, because the analyses rarely cover them. If the app starts to quote these analyses, some must be kept for
testing only, or the check is circular.

**Files touched.** `scripts/{smogon_alignment,smogon_testbench}.py`, `tests/test_smogon_alignment.py`,
`tests/fixtures/smogon_alignment/{reviews,baseline}.json`.

## ADR-150 — A one-on-one has the weather its own Pokemon bring

Status: accepted (2026-12-29).

**Context.** The comparison with Smogon (ADR-149) found that the app had Pelipper losing to Incineroar. The engine supports weather,
and damage at a real moment of the game uses the weather in the log. A one-on-one is not a moment of the game, so it sent no
field at all: Weather Ball was a 50 BP Normal move (12-14%) instead of a 100 BP Water move in rain (103-123%).

**Decision.**
- `lookup_answers._own_weather` finds the weather from both abilities: Drizzle, Drought, Orichalcum Pulse, Sand Stream or Snow
  Warning. Both damages and the speed use it, so every answer with a one-on-one gets it from one place.
- When the two bring different weather, the log settles it: the one of the two that was up at the last move used with both on
  the field (`weather_together`). If there was no such move, or the Pokemon is a replacement that was not in the game, no weather is
  used and the answer says so. Cloud Nine and Air Lock also mean none.
- The answer names the weather and says that it is assumed to stay. A weather that was calculated no longer leaves a sure
  knockout unsettled.

**Alternatives considered.** The weather that was up in the game: it can come from a third Pokemon and change between turns.
Letting the slower Pokemon's weather win, as when both enter together: in a game they often enter at different times.

**Consequences.** On the same 160 games, one-on-ones that contradict Smogon fell from 160 to 140 and aligned ones rose from 542 to
561. The share of the 205 threat pairs that agree went from 55% to 56%. In the stored single games, 35 pairs bring different weather; 16 were on the
field together, and the log settled all 16. Three pairs became new contradictions; one needs Tailwind or
Trick Room and two are open. Weather lasts five turns in a game, and damage from sand each turn is not counted. Terrain is still left
out: no Pokemon above 0.5% usage in this regulation brings one. A Mega whose log only shows its earlier ability gets no weather.
The neutral baseline of the selected matchups in the evidence is unchanged.

**Files touched.** `src/services/{lookup_answers,team_change}.py`, `scripts/{battle_log,lookup_audit}.py`,
`tests/{test_lookups,test_team_change}.py`, `tests/fixtures/smogon_alignment/reviews.json`.

## ADR-151 — A one-on-one counts Focus Sash and Sturdy

Status: accepted (2026-12-30).

**Context.** Reviewing the contradictions of ADR-149, the app had Aerodactyl losing to Mega Froslass because Ice Beam knocks it out
in one hit. That Aerodactyl held a Focus Sash: it is left at 1 HP, moves first and wins with two Rock Slides.

**Decision.**
- `lookup_answers.saved_by` says when Focus Sash or Sturdy stops a knockout from full HP. That knockout then takes at least two hits
  in every hit count, winner and comparison, and the answer names the reason: "(2 hits with Focus Sash)".
- `PokemonSet.item_is_guess` marks an item that is only the most common one. A guessed Focus Sash leaves the result open ("1 to 2
  hits, because a likely Focus Sash stops a knockout from full HP"); only one the log shows changes the winner.
- A move that hits several times and Parental Bond go through both. Mold Breaker, Teravolt and Turboblaze ignore Sturdy.
- `smogon_alignment` takes a set for the Mega's only when its text names the Mega more often than the plain Pokemon. One mention
  was enough before, so Venusaur's own checks were read as Mega Venusaur's.

**Alternatives considered.** Only warning that an item can change the result, as the short answer about two Pokemon already did: the
comparisons with several Pokemon have no room for it, and the outcome can be computed. Counting a guessed Sash like a shown one, as
the first version did: on the stored knockouts where a guessed Sash changed the result, the old winner was right 16 times and wrong 5.
With a Sash the log shows, the new winner was right 8 times and the old one 4. Focus Band: it works by chance.

**Consequences.** Of 7,769 distinct one-on-ones with a sure winner, 49 now have the other winner and 319 have none; 14 that had none now have one.
Where a one-on-one names a winner, it was right in 412 of 585 stored knockouts (70.4%), from 424 of 605 (70.1%): no real change.
On the pairs where Smogon names a threat, the app agrees in 55% and disagrees in 20%, from 57% and 21%. Damage that breaks a Sash first, such as sand or a partner's attack, is not counted, and
neither was healing from Sitrus Berry or Leftovers until ADR-156.

*Corrected on 2026-12-31:* the first figures of this ADR and of ADR-152 were measured with Singles usage data. `data/chaos` holds Singles
dumps, which the app rejects; a test copy had been given a VGC name. Every figure here was measured again with Smogon's VGC dumps.

**Files touched.** `src/domain/models.py`, `src/services/{lookup_answers,matchup_evaluator,team_change}.py`,
`scripts/{lookup_audit,smogon_alignment}.py`, `tests/{test_lookups,test_team_change,test_smogon_alignment}.py`, `tests/fixtures/smogon_alignment/{reviews,baseline}.json`.

## ADR-152 — An end-to-end round on the questions players ask most

Status: accepted (2026-12-31).

**Context.** 48 wordings of the 16 questions players ask most, and 6 about pairs and the four, were asked about 160 stored games: 2,880
answers, with the network blocked and the free-text model replaced by a stub. None crashed, and the audits found no wrong figure in
1,854. The defects were in what was answered: "What does my team struggle against?" was read as the move Struggle; "Which Protects
made a difference?" and a plan ("Should I Protect if they can double into my partner?") went to the wrong kind of answer; a question
about a win condition, a risk or a habit got a general review as if that answered it; and 13 of 84 "should it have protected on turn N"
questions named a Pokemon that had already fainted, with no word about it.

The figures the answers quote were measured again too (see the correction in ADR-151). The player with the better one-on-ones won 77 of 136
games, little better than chance, but a player with at least 4 more pairings lost than won was the loser 41 times and the winner 21.
Having 2 or more turns with a better option holds up: 35 losers, 5 winners. Luck does not: the luckier player won 23 games and lost 19.

**Decision.**
- A move whose name is an everyday word (`topic_answers._ALSO_WORDS`) needs its capital letter.
- `review_facts.asks_future_plan` keeps "Should I ... if they ..." out of the review and the Protect verdict.
- `asked_facts.unplayed_note` says first that the app does not work out a win condition, weigh a risk or see habits across games.
- A question about a turn says when the Pokemon it names had already fainted.
- The cause of a loss (ADR-148) blames the plays from 2 such turns and the matchup from 4 such pairings, and never luck; otherwise "The app
  cannot settle this".
- One-on-ones are quoted as right for 71% of 589 knockouts (measured after ADR-155).

**Alternatives considered.** Answering win condition, risk and habits with a model: nothing in the evidence could check it. Blaming
the matchup for any gap: only a wide one tells winners from losers. Dropping it, as the first version did: that rested on the wrong data.

**Consequences.** More answers say that the app cannot tell. Not covered yet: a plan against Trick Room, adapting between games, and a
practice plan. ADR-153 and ADR-154 cover turns and spreads. The free-text answers
were routed but not judged, because no model was called. The figures must be measured again whenever one-on-ones change.

**Files touched.** `src/services/{asked_facts,direct_answers,judgement_questions,question_topics,review_facts,topic_answers}.py`,
`scripts/{lookup_audit,review_audit}.py`, `tests/{test_direct_answers,test_game_log_answers,test_question_topics,test_review_audit,test_smogon_alignment}.py`.

## ADR-153 — Whether a Pokemon should have protected or switched on one turn

Status: accepted (2026-12-31).

**Context.** "Should Garchomp have protected on turn 3?" got the facts of the turn and no verdict. A verdict from the result alone is
hindsight: the player did not know the opponent's choice. In 160 stored games, a Pokemon that an attack the opponent had already used surely
knocked out fell to an attack that turn 409 times out of 840 (49%); the others, 355 out of 2,787 (13%). When such an attack only might
knock out, it was 21%, the same as any Pokemon on the field.

**Decision.**
- `turn_verdicts.turn_verdict` gives one verdict per Pokemon, and separates what was known from what happened. Protect or a switch "was the
  better play, by what was known then" only when it fell to an attack, an already shown attack was a sure knockout, it did not trade its
  knockout and it had more than `WORTH_SAVING` HP. Otherwise it was better only in hindsight, a fair option, a close call, not needed or impossible.
- `DecisionReviewer.danger` uses only moves shown before that turn. A switch needs a safe Pokemon on the bench: at most half of its HP lost to
  the strongest shown attacks of both opponents.
- Protect must be shown or on at least half of its usual sets. Otherwise the answer says so and gives the verdict it would have had.
- `scripts/verdict_audit.py` reads each verdict again from the raw log.

**Alternatives considered.** Asking a model: nothing could check it. Counting attacks that only might knock out: they do not tell the
Pokemon that fell. Calling every knockout a mistake: most of them came from attacks not shown yet.

**Consequences.** 1,920 answers over the stored games had no audit problem. The verdict does not read the opponent's likely choice, the partner's
play or the value of the lost turn, and says so.

**Files touched.** `src/services/{turn_verdicts,direct_answers,decision_review,turn_simulator,battle_moment,ground_truth}.py`,
`scripts/verdict_audit.py`, `tests/test_turn_verdicts.py`.

## ADR-154 — Stat points to survive an attack and to be faster

Status: accepted (2026-12-31).

**Context.** "What EVs let Incineroar survive Garchomp and still outspeed something?" went to free text, which cannot calculate. Champions has 66
stat points, at most 32 in one stat, so the answer can be searched exactly.

**Decision.** `LookupKind.SPREAD` and `spread_answers.SpreadSearch`: the fewest HP plus Def or Sp. Def points for which every roll of one hit from
full HP is survived, and the fewest Spe points that move first. The answer states the points left, what the usual spread does, the attack
and why it was chosen, and says when no spread is enough or both goals do not fit. With no attack named, it takes the shown or common
attack with the most damage, even an inaccurate one. `scripts/spread_audit.py` does the sums again from the text.

**Alternatives considered.** Trying every spread: the same results in 8 of 8 cases compared, with many more engine calls. Changing the nature
or item too: that is another set, and the question does not ask for it.

**Consequences.** 640 answers had no audit problem; the slowest took 4 seconds. One hit only: no healing, chip damage, critical hits,
screens or stat changes, and the answer says so.

**Files touched.** `src/domain/lookups.py`, `src/services/{spread_answers,lookup_answers,lookup_questions,review_facts}.py`,
`scripts/spread_audit.py`, `tests/test_spread_answers.py`.

## ADR-155 — What a stress round found that the tests had not

Status: accepted (2026-12-31).

**Context.** 202 stored games, including the hard ones (5 of which the parser refuses), were asked ADR-153 and ADR-154 questions in 28 wordings, with the sides swapped and with
odd player names. Nothing crashed and swapping sides changed no verdict, but five defects showed up:
- The engine has no plain "Aegislash", so every damage, speed and one-on-one with it was missing without a word. The same for cosmetic
  formes such as Vivillon-Garden. All other species in the Regulation M-B and M-C usage data resolve.
- "Should it have stayed in?" got "yes, a switch was the better play".
- 9 of 11 wordings of spread questions written for the test were not understood. Longer patterns did not generalize: 7 of 16 new wordings.
- 168 of 366 Protect options and 134 of 207 switch options in the review rested on an attack not shown before that turn, without saying so.
- An attacker whose known attacks do 0% was reported as having no attack.

**Decision.**
- `calcEngine.engineSpecies` maps plain Aegislash to the engine's "Both" (attacks as Blade, is hit as Shield) unless the log shows a forme, and a
  cosmetic forme to its base.
- Verdicts have no yes or no and stand alone: "a switch was the better play", "Protect was not needed, it survived".
- `_spread_lookup` takes out what to survive and what to outspeed; the rest must name one Pokemon and hold only known words, so any other
  condition is refused. The attack must be a move the engine knows.
- An option resting on an attack not shown before says "this is clear only in hindsight", and `review_audit` checks it both ways.

**Alternatives considered.** Leaving those options out: the play is still worth knowing for next time. Working out yes or no from the
wording: one missed negation would invert the answer.

**Consequences.** All 28 spread wordings written before and after the change are understood, and the 20 with another condition are refused.
Figures measured again: 416 of 589 knockouts (70.6%), and Smogon 56% agreed and 20% disagreed over 237 pairs (39% and 38% against others). The stored
baseline now uses VGC data. 63 distinct contradictions remain, 45 of them not reviewed. A mirror needs the player's name.

**Files touched.** `node_calc/src/{calcEngine,candidateSupport}.js`, `node_calc/test/formeNames.test.js`,
`src/services/{turn_verdicts,lookup_questions,lookup_answers,ground_truth,review_facts,direct_answers}.py`, `scripts/{review_audit,verdict_audit}.py`,
`tests/fixtures/smogon_alignment/baseline.json`, and their tests.

## ADR-156 — One-on-ones count healing, the Mega's ability and the moves the weather makes reliable

Status: accepted (2026-12-31).

**Context.** ADR-155 left 45 distinct contradictions with Smogon not reviewed. Reading them next to the app's own figures showed that several
were errors of the app, with few causes:
- Healing from Sitrus Berry, Leftovers and draining moves such as Matcha Gotcha was ignored.
- The best move left out Hurricane and Thunder in rain, Blizzard in snow, Head Smash with Rock Head, and moves such as Draco Meteor even
  when one use is a sure knockout. It also took the most damage even when another move needed fewer hits.
- After a Mega Evolution the engine used the Mega's ability, but the code that reads the set (weather, Unnerve, Sturdy) kept the old one.
- A replacement was offered when its share in the usage data was barely above half.

One error was the validator's: a sentence about Mega Charizard Y was compared with a game that had Mega Charizard X.

**Decision.**
- `saved_by` and `hit_count` simulate the hits: Sitrus Berry heals 25% once at half HP or less, Leftovers 6.25% after each turn, and a draining
  move its share of the damage. The answer says so only when it changes the count. A guessed item only widens it, as in ADR-151.
- `_best_move` accepts the moves the weather makes reliable, and a one-use move only as a sure knockout. It takes the fewest hits first.
- `CalcEngineAdapter.forme_ability` gives a Mega's own ability, and `enrich_set` puts it in the set.
- A replacement needs a share above half by more than its deviation. When the engine has it losing, the answer says that the two disagree.
- `smogon_alignment` compares a sentence that names Mega X, Y or Z only with a game that had that Mega.
- `lookup_audit` computes healing again from the text, without the app's code.

**Alternatives considered.** Asking for two deviations above half: 233 of 320 replacement answers then had no option. Counting the healing of
an item only when the log shows it: a likely one would then change nothing and go unsaid.

**Consequences.** 410 of 577 knockouts (71.1%), from 416 of 589 (70.6%): no real change. Of two Pokemon in the same four, the one with better duels
did more damage 60.7% of the time. Over 223 pairs, the app agrees with Smogon in 58% and disagrees in 16% (37% and 35% against others), from 56% and 20%.
Part of that comes from naming a winner less often: 9,317 one-on-ones stated on the stored games, from 10,619. Of those Smogon speaks about, 19% contradict it, from 24%.
44 distinct contradictions remain, from 63, and all are reviewed (reasons in `tests/fixtures/smogon_alignment/reviews.json`): Smogon means an effect, a condition or something else. These decisions
were made by the coding assistant from Smogon's text, not by a strong player. Five errors fixed here are marked `app_fixed`, so
the testbench fails if they return. 119 of 320 replacement answers have no option, and say so. Recoil, priority, status and chip
damage are still not counted.

**What agreement with Smogon does not show.** Smogon speaks about only 8% of the one-on-ones stated. Partners and team building, sets, items and
moves, the role of a Pokemon, and the free text a model writes are not compared with Smogon at all. The validator shows that the one-on-ones are
coherent with Smogon, not that the strategy is good. ADR-158 later compared partners, sets, roles and free text.

**Files touched.** `node_calc/{calc_server.js,src/calcEngine.js}`, `src/domain/interfaces.py`, `src/adapters/calc/smogon_calc_adapter.py`,
`src/services/{lookup_answers,review_facts,team_change,matchup_evaluator,turn_simulator,direct_answers}.py`,
`scripts/{lookup_audit,smogon_alignment,review_audit}.py`, `scripts/faithfulness_benchmark/ev_envelope.py`,
`tests/fixtures/smogon_alignment/{reviews,baseline}.json`, and their tests.

<a id="decision-157"></a>

## ADR-157 — GPT-6 Luna replaces gpt-4o-mini, with reasoning off

Status: accepted (2026-12-31).

**Context.** OpenAI shuts down `gpt-4o-mini` (the product's default) and `gpt-4o` (the judge) on 2027-01-14 and names `gpt-6-luna` as the
replacement. Changing only the model id fails: Luna reasons by default, and OpenAI's documentation says that it then refuses tools in Chat Completions.
LiteLLM (the ADK backend) refused `temperature` before sending the request. For the other two backends this was not tried against the API.

**Decision.**
- `gpt-6-luna` is the default model, the default grader of `coaching_testbench` and the default judge of `free_text_judge`.
- `base.openai_reasoning` sends `reasoning_effort: none` in the three backends. GPT-4 models refuse that setting and get none.
- LangChain is held to Chat Completions, as the other two backends.
- `tests/test_openai_requests.py` checks the request each backend sends, without a network.

**Alternatives considered.** Leaving reasoning on: every call would have to drop `temperature`, and tools would need the Responses API in three
backends. `gpt-6.2-sol`: 20 times the price, and it refuses reasoning off, so this code does not support it.

**Consequences.** Both models answered the 16 free-text questions of the stored games once each, judged claim by claim by Luna:

| | gpt-4o-mini | gpt-6-luna |
|---|---|---|
| Claims supported | 39% of 371 | 88% of 277 |
| Claims contradicted | 22 (5.9%) | 8 (2.9%) |
| Answers with a contradiction | 10 of 16 | 7 of 16 |
| Mean cost of an answer | $0.0055 | $0.0029 |

- The judge caught 29 of 30 planted errors; its reply to the other was unusable. It is the same model as one of the two it judged, so its 8 contradictions
  of Luna were read by the coding assistant: one is a clear error (a 6.3% chance to knock out called enough), the rest are imprecise wording or wrong flags.
- 40 other questions ran in each backend, 28 of them reviews: no error, no fallback and no wrong fact. 3 BO3 series ran in ADK and 1 in each of the others.
- The judge checks facts against the log and the usage data. It does not say whether the advice is good, and errors the judge missed were not looked for.
- One run per question, so small differences mean nothing. Results judged by `gpt-4o` before cannot be compared with new ones.
- 14 of the 16 answers address the question only in part, with either model: the usage data has no team styles.

**Files touched.** `src/config.py`, `src/adapters/llm/{base,openai_provider,langchain_provider,adk_provider}.py`,
`scripts/{coaching_testbench,free_text_judge,orchestrator_report,web_job_timing}.py`, `.env.example`, `tests/{test_openai_requests,test_orchestrator_report}.py`.

## ADR-158 — Compare partners, sets, roles and free text with Smogon, and give each role tag one meaning

Status: accepted (2026-12-31).

**Context.** The validator of ADR-149 compares only one-on-ones. Partners, sets, roles and the text a model writes had never been compared with
Smogon's Champions analyses. The first comparison of roles found an app error: `safe_swapper` had nothing behind it in Smogon in 93 of 119 cases,
because Protect set it and nearly every VGC set has Protect. Tailwind set `hyper_offense`. A move with 5% use could also set a tag, being among the six
most common. These tags reach the model as evidence, and 7 of Luna's 8 answers about team styles repeated them as facts ("`safe_swapper` appears
across many of the listed species").

**Decision.**
- `scripts/smogon_teams.py` reads the partners in "Good Partners and Synergies" and compares sets and role tags. `scripts/smogon_team_testbench.py`
  asks the app and prints the comparison, with no model call. Neither fails a build: Smogon never lists bad partners or bad items, so
  "not named" is not an error by itself. A share of partners is read against how often Smogon names the same Pokemon for others.
- `scripts/smogon_text_judge.py` (paid) has a model list the claims about partners, sets and roles in a free-text answer and say whether Smogon agrees,
  contradicts or is silent. Code drops a verdict whose Smogon quote is not in the text sent, word for word. Agreement on partners also needs a
  quote about two of the Pokemon the claim names. Each answer is read twice, the second time with three planted claims that Smogon's sets and text contradict.
- Each role tag now means one thing the Pokemon does: `speed_control`, `redirection`, `screens`, `fake_out`, `pivot`, besides `trick_room`, `sweeper` and
  `perish_trap`. Protect sets none. In the usage data, a move sets a tag only when 25% of the Pokemon's players run it.
- `safe_swapper`, `hyper_offense`, `balance` and `unknown` are gone. No signal is now an empty list: Luna presented `balance`, which meant "nothing
  found", as a role. This replaces the tag list and the BALANCE fallback of ADR-024; its ability signals stay.

**Alternatives considered.** Keeping the tags and telling the prompt to distrust them: a wrong fact would still be in the evidence. Tuning the 25% to
raise agreement: it was chosen once and not adjusted. Counting an unnamed partner as a contradiction: Smogon names examples, not a full list.

**Consequences.** With the real usage dumps of regulations M-B and M-C (67 Pokemon in each):

| Comparison | Result |
|---|---|
| Most common item, four most common moves, nature | in a set Smogon recommends in 94%, 96% and 86% |
| Most common spread | median 1 of 66 stat points from the closest recommended one; 32 of 206 are more than 20 away |
| Partners given to the model | Smogon names 59% (M-B) and 42% (M-C), against 32% and 24% for the same ones elsewhere |
| Replacements suggested, with each member of the team | Smogon names 24%, against 22% elsewhere: **no better than chance as partners** (ranked by fit since ADR-159) |
| Role tags with nothing behind them in Smogon | 103 of 167 before, 16 of 98 after |

- The 16 left come from moves that at least 25% of players run, or from one of the three most common abilities. Smogon does not mention them.
- The replacements are chosen because they beat one Pokemon, and the answer says that the app does not judge what a Pokemon does for the team. Ranking
  them by how well they fit the team is open.
- Free text, the same 16 questions of the stored games, answered once before and once after the tags changed:

| | Before | After |
|---|---|---|
| Answers about team styles that repeat `safe_swapper` or `hyper_offense` | 7 of 8 | 0 of 8 |
| Role claims Smogon agrees with | 49 of 116 (42%) | 87 of 140 (62%) |
| Partner claims Smogon agrees with | 5 of 28 | 5 of 27 |
| Set claims Smogon agrees with | 8 of 17 | 11 of 20 |
| Claims flagged as contradicting Smogon | 1 | 1 |
| Claims about the game supported / contradicted (`free_text_judge`) | 88% / 2.9% | 86% / 2.4% |

- Contradictions, read by the coding assistant. Before: Incineroar advised against Kingambit, whose Defiant turns Intimidate into an Attack boost; a real gap.
  After: Mega Gengar "can pressure" Mega Charizard Y, which Smogon has knocking it out; both can be true.
- Of the 8 claims the second judge flagged after the change, 3 are clear errors about the game (who moved first in two, a knockout in one), against 1 before.
  None involves a role tag. With one run per question this does not show a change.

**What this does not show.**
- The text judge caught 87 of 96 planted claims (91%), all blunt ones. In 30 agreements read by hand, about 6 had a weak or unrelated quote, so 62% is an
  upper bound. It is also the model that wrote the answers.
- The partner reader got 32 of 33 partners right in 45 random sentences and missed 5.
- Most partner claims in free text (22 of 27) are about pairs on which Smogon is silent: they are neither confirmed nor refuted.
- All readings and decisions here are the coding assistant's, not a strong player's.
- LangChain and native get the same evidence, but the 16 answers were generated only with ADK.

**Files touched.** `src/domain/models.py`, `src/adapters/smogon/{archetype_signals,smogon_strategy_adapter}.py`,
`src/adapters/llm/prompts/explanation_system.txt`, `scripts/{smogon_teams,smogon_team_testbench,smogon_text_judge,smogon_testbench}.py`,
`tests/{test_archetype_signals,test_smogon_teams,test_smogon_text_judge}.py`.

<a id="decision-159"></a>

## ADR-159 — Test every reviewed pair in every wording, and rank replacements by how well they fit the team

Status: accepted (2026-12-31).

**Context.** The validator of ADR-149 asked three questions per game. A pair it had reviewed was never asked about directly, so an answer that changed
with the wording, or two answers with opposite winners, could pass. The validator itself had not been tested either. ADR-158 had also shown that the
suggested replacements were no better than chance as partners: they were chosen only because they beat one Pokemon.

**Decision.**
- `scripts/smogon_pair_testbench.py` takes each pair in `reviews.json`, in both orders, in stored games with the two on opposite sides, and asks every
  wording. It makes no model call. It fails on a question that code did not answer, wordings that give different answers, opposite winners (unless the answer says that the usage
  data and the engine disagree), a contradiction nobody reviewed, or a fixed error that is back.
- The validator reads an analysis that has no title over its checks. If it cannot find where the partners start, it reads nothing, and `unread` names the
  Pokemon. A Pokemon that was not read no longer counts as one on which Smogon is silent.
- An `app_fixed` review guards its pair whatever Smogon's sentences are now. It was tied to the exact sentences, and two guards had stopped working when
  Smogon edited its text.
- A species on both teams that ended in different formes is not judged, because the answer names only the species (`two_formes`, 6 of 160 games).
- A pair that both teams have is two one-on-ones, so different winners there are not an error (`both_teams`).
- One-on-ones: a Mega's moves come from its own usage entry (`usage_of`); No Guard on either side makes moves always hit; terrain from an ability counts, as
  weather does (ADR-150). The healing of Grassy Terrain is not counted, and the answer says so.
- Replacements: the 12 Pokemon that fit the other five best, by the "Teammates" tables of the usage data, are tried against the threat. The usage data or the engine must have
  them beating it. If the two disagree, the answer says so and lists that option last. Smogon's Champions analyses are quoted first, but **never used
  to rank**: they stay independent, so they can still check the ranking.

**Alternatives considered.** Ranking by the partners Smogon names: it would make the check circular, and Smogon names examples only. Keeping only Checks and
Counters: 112 of 313 answers then had no option. Undoing the engine changes because fewer knockouts were named right: see below.

**Consequences.** Regulations M-B and M-C, real VGC usage dumps, 160 stored games:

| Check | Before | After |
|---|---|---|
| Smogon calls Y a threat to X: the app has Y winning / losing | 223 pairs compared | 377 pairs: 62% / 15%; the same Y against others 36% / 36% |
| Contradictions not reviewed | 45 of 76, once the untitled layout was read | 0 of 70 |
| Replacement answers with a suggestion | 201 of 320 | 304 of 320 |
| Suggested replacement and each teammate, named together by Smogon | 24%, against 22% elsewhere | 28%, against 18% elsewhere |
| Right side of the knockouts in the stored games, when the app names one | 410 of 577 (71.1%) | 402 of 575 (69.9%) |

- The fit was tested without Smogon's text: hide one member of 371 real teams and rank the candidates. The hidden one is in the first 3 in 49% of 1,110 tries, against 14%
  by chance.
- The validator read all 2,247 reversed statements planted in 1,392 real answers, and each of the 612 verdicts that should flip did.
- Read by hand: 45 of 45 accepted sentences describe a problem. In the untitled layout, 66 of 70 do.
- Pair testbench, last run: 100 reviews, 8,382 questions, and 0 of each problem it looks for. A run with three games per pair (94 reviews, 15,605 questions) had found
  one pair with opposite winners, which was the validator's mistake, and 6 contradictions to review. Its saved answers were checked again after the fix: 0. The auditor
  that never imports `src` re-read its 330 one-on-one answers and 404 replacement answers: 0 problems.
- The three engine changes lose 8 knockouts in 575. Of the 37 duels that changed, 9 went from right to wrong and 4 from wrong to right, which chance alone can give
  (sign test, p = 0.27). The changed calculations that were read are right, and the old ones used moves the Mega does not run. The changes stay, and the answers
  quote the new figures.

**What this does not show.**
- Every decision in `reviews.json` is the coding assistant's, not a strong player's. "Condition" and "effect" mean that the one-on-one leaves something out, not
  that its advice is safe.
- The app still does not judge what the replaced Pokemon did for the team, and the answer says so.
- When the two Pokemon bring different terrains, no audit checks the one that the log settles.
- 32 of the 198 ordered pairs are in no stored game with the two on opposite sides, so nobody asked about them directly.
- `Lycanroc-Dusk` and `Ceruledge` are the only analyses not read: they point to another regulation.
- The partner quotes shown to the user are still read only under a "Good Partners" title.

**Files touched.** `src/adapters/chaos/chaos_adapter.py`, `src/config.py`, `src/domain/{interfaces,models}.py`, `src/services/{container,direct_answers,explanation,
follow_ups,ground_truth,judgement_questions,lookup_answers,lookup_questions,matchup_evaluator,review_facts,spread_answers,team_change}.py`,
`scripts/{lookup_audit,review_audit,smogon_alignment,smogon_pair_testbench,smogon_teams,smogon_testbench}.py`, `tests/fixtures/smogon_alignment/reviews.json`,
`tests/{test_direct_answers,test_game_log_answers,test_lookups,test_review_audit,test_smogon_alignment,test_smogon_pair_testbench,test_smogon_teams,test_team_change,test_team_fit}.py`.


## ADR-160 — The app can read usage data from local files again

Status: accepted (2027-01-01). Replaces the rule that Firestore is the app's only source of usage data (`.claude/CLAUDE.md` section 10, item 11).

**Context.** Every full analysis needed a Google Cloud project with a loaded Firestore database, even on a contributor's own computer. Nobody sets that
up only to try the project. Asking for a model API key is acceptable. `ChaosRepository` already read local files with the same selection rules,
but only tests and benchmarks used it.

**Decision.**
- `PROFESSORVGC_CHAOS_SOURCE` is `firestore` (default, so the cloud does not change) or `local`. The local source reads `data/chaos-cache/` and never `data/chaos/`,
  whose files hold Singles data under VGC names.
- The local launchers choose `local` when neither the source nor a Firestore project id is set, in the environment or in `.env`.
- `scripts/fetch_usage_data.py` downloads the newest month that has VGC data. It checks `info.metagame` on every file before it saves any. It takes Champions formats
  only (ADR-043) and skips the Bo3 files, because a Bo3 game uses its Bo1 data.
- Smogon's newest month may hold only the newest regulation: 2026-11 has Reg M-C and no Reg M-B. `--format` gets one regulation from the last month that has it,
  within the last 12 months.
- With the local source, a missing folder or a regulation that was not downloaded stops the request before the analysis starts, and the error gives the command to run.
  The app would otherwise answer without usage data and not say why.

**Alternatives considered.** Falling back from Firestore to local files when Firestore fails: an old local copy could then answer in the cloud without notice.
Making `local` the default: a cloud deployment that lost its settings would look for files that are not there. Committing the data: about 45 MB that changes
every month. Downloading at startup: it hides a slow network step inside the first analysis.

**Consequences.**
- A new clone needs Python, Node, one download and a model API key. It needs no cloud account.
- The Firestore source does not check that the regulation has data, as before.
- Each job thread keeps its parsed files in memory, so the app must be restarted after another regulation is downloaded.
- Daily quotas are still counted in Firestore. They are off by default.

**Files touched.** `scripts/{fetch_usage_data,run_local,sync_smogon_chaos_to_firestore}.py`, `src/config.py`, `src/services/container.py`,
`src/adapters/chaos/chaos_repository.py`, `tests/{test_fetch_usage_data,test_container_chaos_backend,test_local_environment}.py`, `.env.example`, `.claude/CLAUDE.md`,
`DATA.md`, `README.md`, `CONTRIBUTING.md`, `docs/{getting-started,troubleshooting,architecture}.md`, `docs/data/firestore-setup.md`.


## ADR-161 — Free-text evidence must not contradict the log

Status: accepted (2027-01-01).

**Context.** With `gpt-6-luna`, free-text answers stated battle facts that the log contradicts, and no check caught them. Reading 22 answers against their
logs, then a second set of 22, showed that most of these errors were already in the evidence the model received:

| Error in the answer | What the evidence said |
|---|---|
| "Garchomp's Choice Scarf" as a fact | The speed label did not say that the item was assumed from usage data |
| Wrong Pokemon switched out, or a replacement "after a knockout" that never happened | "sent out X", without whom it replaced |
| "Wyrdeer moved before Whimsicott" | A speed check that compares Speed only: 460 of 1,465 in the sample games disagree with the logged order |
| "The move had no effect" on a move that did damage | A projected 0% on 17 of 2,266 logged damaging hits (without usage data) |
| "Trick Room was already up" before the move that set it | A turn header that says `Trick Room` for the whole turn |
| "Protect would have saved it from 1% HP" | A threat from an opponent that had already attacked that turn |
| "Muddy Water hit through Protect" | The prompt asked the model to call spread moves "protect-resistant" |
| "Seed Bomb knocked Swampert out", when its own recoil did | "Swampert fainted.", without a cause |

**Decision.** Fix the evidence first (ADR-010):
- Assumed items are labelled as assumed. Switch lines name the Pokemon replaced and say whether it had fainted. Faint lines say when no move that hit it was the cause.
- A speed check adds a condition when the log shows the other order. The turn header says when Trick Room started or ended.
- A projected immunity is dropped when the log shows damage. The engine refuses Beat Up, Spit Up and the one-hit knockout moves, which it reported as immune.
- An opponent that already used its move this turn is no longer a threat in `incoming_threats` or a reason for a Protect option. Its damage still counts when
  a switch is checked, because a Pokemon switched in at the start of the turn would have faced it.
- The prompt says that the Protect stopped the spread move for the Pokemon that protected.

Then three narrow checks in `order_claims.py`, for what the model can still misread: move order on one named turn, a hit through a Protect that held, and a knockout
credited to a move that never took that Pokemon's last HP. They go through the existing single correction and removal (ADR-095).

**Alternatives considered.** Only adding text checks: each one reads limited wording, and the evidence would keep causing the errors. Adding timeline events for Trick Room:
stored BO3 evidence uses event positions. Removing the speed check when it disagrees with the log: the Speed figures are still useful, for example to explain a priority move.

**Results.**
- Sample games after the change: 0 of 1,465 speed checks disagree with the log without saying so, and the only 2 projected zeros left are Mimikyu's Disguise.
- On 66 stored answers the three checks flag 3 sentences, and all 3 are real errors. Reference claims: 14 of 35 errors caught (13 before), 0 of 20 correct claims flagged.
- 22 games not used before, same questions, old and new code: the judge contradicted 7 of 332 claims with the old code and 3 of 298 with the new one. The new checks
  flag one old answer and no new one. Reading the sentences of the new answers that name a turn found no confirmed error.

**What this does not show.** One answer per game, read by the coding assistant, and the judge is the same model that wrote the answers. It is too small to give an error rate.
In the reference claims, no causality, calculation or certainty error is caught yet. Loose wording of the final score ("won 2-0") is not checked.

**Consequences.** A review offers no Protect option against an opponent that had already attacked. The evidence of free-text answers is slightly longer.

**Files touched.** `node_calc/src/calcEngine.js`, `src/adapters/calc/smogon_calc_adapter.py`, `src/adapters/llm/prompts/explanation_system.txt`,
`src/adapters/parsers/showdown_log/handlers/roster.py`, `src/domain/models.py`, `src/services/{answer_checks,battle_context,battle_moment,decision_review,order_claims,turn_simulator}.py`,
`src/ui/results.py`, `tests/{test_decision_review,test_evidence_certainty,test_order_and_protect_claims,test_unexplained_misses}.py`, `.claude/CLAUDE.md`.

## ADR-162 — Measure free text claim by claim, and offer only plays that were possible

**Context.** We measured how many claims in GPT-6 Luna's free-text answers are wrong. `scripts/claim_accuracy.py` lets a model find and quote each claim; code then
decides it from `scripts/battle_log.py`, which never imports `src`. What that reader cannot settle is "not verified". Every answer was also read by hand against its log,
because the reader sees only a closed list of claims.

| Round | Games | Claims | Wrong, found by hand | Share of claims |
|---|---|---|---|---|
| 1, before any change | 40 | 904 | about 27 | 3.0% |
| 2, other games, after the first fix | 42 | 1,003 | about 21 | 2.1% |

The answer checks left no warning on these answers, so they caught none of these errors. Four BO3 series were also audited: 2,104 facts, no problem.

**Causes in the evidence.**
- Round 1, about 11 errors: the code-written reviews already left out plays that were impossible, but the evidence for free text did not. It offered Protect right after a
  Protect that had worked, charge moves as threats without their charge turn, attacks from and at a Pokemon that came in that same turn, and other moves under Encore.
- Round 2, 3 games (and one in round 1): a wrong count of the Pokemon left. Only the turning point had counts, and they left out a Pokemon that was brought but never entered.
  This also affected code-written answers: in 35 of 211 stored games with a turning point, the app named another turn. `review_audit` and `verdict_audit` counted in the same
  way, so they agreed with the error.

**Decision.**
- Possible plays are decided once, in `battle_moment.MoveMoment`, for threats, options and alternatives. `choice_note` says what the player could not know or choose.
  A move whose target is random (Outrage) is not offered as an alternative while two opponents stand.
- The parser reads `|teamsize|`. `SideState.unseen()` counts the Pokemon that never entered, and they have full HP. Each turn header of the free-text timeline says how many
  Pokemon each player has left. The audits read the team size on their own.
- The opening verdict quotes new rates, measured with the same method: the side ahead after turn 1 won 58 of 95 games (47% of 102 with the old count), after turn 3 65 of 87 (68% of 84).
- The answer checks did not change. A new check needs an error in at least 3 games that survives the evidence fix, is settled by the log or the engine, and flags no correct
  sentence. Work on this stops after two rounds, or below 1 wrong claim in 100 with no serious error.

**Result.** The target was not reached. In round 2 no answer repeated the round 1 causes. The remaining errors have no common cause: a wrong target or cause on one turn, a wrong
first mover, HP read before an item healed. The worst is a knockout credited to two attackers when they hit different targets. After the count fix, 16 new answers on 8 of these
games had no wrong count. Those games inspired the fix, so this does not give a new rate.

**What this does not show.** The difference between the rounds (3.0% and 2.1%) is small enough to be chance. One assistant read the answers, and the same assistant wrote the fixes.
Claims from one game are not independent.

**Alternatives considered.** More text checks: the remaining errors are all different, and each check reads limited wording (ADR-010). Counting only Pokemon seen: wrong whenever
the winner kept one back.

**Consequences.** About 2 in 100 claims in free text are wrong, and its notice stays. Turning points of stored games change. 20 errors and 8 correct claims joined
`claims.json`: the checks catch 0 of the 20 and flag 0 of the 28 correct claims.

**Files touched.** `src/domain/models.py`, `src/adapters/parsers/showdown_log/{roster,state,combatants}.py`, its `handlers/{roster,conditions}.py`,
`src/services/{battle_moment,battle_context,decision_review,turn_simulator,turning_point,review_facts,direct_answers,explanation}.py`,
`src/adapters/llm/prompts/explanation_system.txt`, `scripts/{claim_accuracy,battle_log,review_audit,verdict_audit}.py`, `scripts/reference_set/claims.py`, their tests and `.claude/CLAUDE.md`.

---

## ADR-163 — Give free text the data on the Pokemon the question names

**Context.** We asked GPT-6 Luna 84 general questions about sets, partners and roles, one per stored game, and compared the answers with Smogon's Champions analyses
(`scripts/smogon_text_judge.py`). The earlier measurements asked mostly about the battle, so they did not show these problems.

**Causes, all in the code around the model.**
- The evidence covered only Pokemon that entered the battle. 16 of 60 free-text answers said that the app had no data on the Pokemon in question, although it had.
- An official Smogon entry always came with an empty partner list, because Smogon names partners only in prose. `smogon_team_testbench` runs without the official entries, so it
  could not see this.
- The model and the usage answers did not know how many teams use each forme. In Regulation M-B, Charizard-Mega-Y is on 30% of teams and plain Charizard on 0.02%, so some answers recommended the
  set of a base forme that almost nobody plays. A usage answer about Floette-Eternal left out Floette-Mega.
- The list of legal Pokemon lacked Aegislash, because the engine names only its stances. An answer called it illegal.
- 18 of the 84 general questions got a review of the game.

**Decision.**
- `GroundTruthAssembler` adds usage and strategy data for up to six legal Pokemon that a free-text question names, and for their Megas.
- `CompositeStrategyProvider` takes the partners from the usage data when the official entry has none.
- `PokemonMetaSummary.usage` is the share of teams with that forme. Usage answers print it and start with the most used forme; `lookup_audit` checks it. `names.megas_of` finds
  the Megas of a species.
- "Would", "compare" and "describe" follow the rule of ADR-147: without a word that ties the question to the game, it is free text. So are questions about "a team".
- Smogon's prose on partners does not go to the model, so it can still be used to test the answers. The answer checks did not change.

**Result.** The same 84 questions, before and after:

| | Before | After |
|---|---|---|
| Answers that say there is no data on the Pokemon asked about | 16 | 0 |
| General questions that got a game review | 18 | 0 |
| Partner claims: Smogon agrees / contradicts | 12 / 3 | 41 / 1 |
| Role claims: Smogon agrees / contradicts | 157 / 4 | 219 / 6 |
| Set claims: Smogon agrees / contradicts | 85 / 16 | 135 / 34 |

"After" has 78 free-text answers and "before" has 60. We read by hand the contradictions of an intermediate run and of 36 free-text answers to new questions. Most compare the most used set, which the
answer reports correctly, with the set that Smogon recommends. One was a clear model error: Psychic Surge as Gardevoir's ability.

On 40 answers to battle questions, `claim_accuracy` settled 405 claims and called 16 wrong. Against the log, 1 is wrong (who moved first in a turn). 490 claims stayed "not verified".

**What this does not show.** The 84 questions found the faults, so their "after" figures are not a rate for new questions. On 60 other general questions, 24 got a game review before the last
routing change and 12 after it. Those 12 say "I" or "my", which usually means the game. The stored games were used before, the questions were not. The judge missed about a third of the planted false partner
claims, so 1 contradiction is a lower bound.

**Files touched.** `src/domain/{models,names}.py`, `src/adapters/chaos/chaos_adapter.py`, `src/adapters/smogon/composite_strategy.py`,
`src/services/{ground_truth,lookup_answers,regulation_guard,review_facts}.py`, `src/adapters/llm/prompts/explanation_system.txt`, `scripts/lookup_audit.py`, their tests and
`.claude/CLAUDE.md`.

## ADR-164 — "I" alone does not tie a question about a Pokemon to the game

**Context.** "I want to start using Charizard. What should I know?" got a review of the recorded game. ADR-147 and ADR-159 treat "I", "my" and "that" as a tie to the game. That is
right for "How do I improve?", but people also use those words when they ask about a Pokemon in general.

**Decision.** When the question names a Pokemon, `reviews_this_game` needs a stronger tie: the past tense, a turn, this game, "my leads" or a player's name (`_STRONG_TIE`).
Questions that name no Pokemon keep the old rule. The assembler passes `names_pokemon` for any species in the question: on a team, by its base name, or in neither team.

**Result.** We wrote 42 general questions and a set of battle questions, used half to adjust the rule and kept the other half apart. No model call is needed to measure routing.

| General questions sent to a review, lookup or topic answer | Before | After |
|---|---|---|
| Half used to adjust the rule | 170 of 220 | 32 of 220 |
| Held-out half | 140 of 200 | 20 of 200 |

Each count is a question asked about several stored games. No battle question in either half was sent to free text.

**Still wrong.** "I never know what item to put on X" is read as a question about the item the log shows. "I'm new to VGC, is X a good pick for me?" is read as a judgement about the game, and
"my team needs speed control, which Pokemon helps?" as a topic. The questions were written by us, not collected from users.

**Files touched.** `src/services/{review_facts,explanation,lookup_questions,ground_truth}.py`, their tests and `.claude/CLAUDE.md`.

## ADR-165 — Code-written answers read the forme that players use

**Context.** "I want a counter to Charizard" got "the usage data has no Checks and Counters entry", although Smogon's file for Regulation M-B has 161 entries for Charizard-Mega-Y. "What item
did Lopunny have?" showed the usual set of a forme on 0.02% of teams next to a log with a Mega. Two causes, both in the code:
- `_counters_answer`, `_shown` and the team-change answer looked up only the base name. The usage data lists each Mega on its own (ADR-163).
- `get_counters` stopped at the highest rating tier with any table, even when nothing in it was a counter (too few encounters, or not clearly above half). Regulation M-C's Staraptor-Mega
  has pairs with 400 encounters in the 1630 tier and 5,000 in the 1500 tier, and got no answer.

**Decision.**
- `matchup_evaluator.likely_forme` chooses the entry: the Mega the log shows, else the forme on most teams. A Mega is left out when the log shows an item that is not among its common items.
- The counters answer names that forme, says that the data counts the formes apart, and uses it in the engine figures. The team-change answer uses the Mega only when the log shows it.
- `get_counters` takes a `usable` test, and the counters answer reads the highest tier with a usable counter. The thresholds of ADR-156 did not change. A tier without an entry for a Mega no
  longer gives the table of its base.
- The team-change answer does not use the `usable` test: the engine already covers what the usage data does not settle (ADR-159).
- `lookup_audit` checks the forme in both answers.

**Result.** No model calls, real usage files, 12 stored games per regulation. We asked "What beats X?" for every Pokemon with a Mega:

| 245 questions | Before | After |
|---|---|---|
| No counter named | 139 | 10 |
| Counters of a Mega | 0 | 190 |
| Counters of the base forme | 106 | 45 |

The audit found no wrong figure in either version.

**What this does not show.** The lower tiers include weaker players, and the answer only names its tier. Checks and Counters says who won an encounter, not why.

**Files touched.** `src/domain/interfaces.py`, `src/adapters/chaos/chaos_adapter.py`, `src/services/{matchup_evaluator,ground_truth,team_change,lookup_answers}.py`, `scripts/lookup_audit.py`,
`tests/test_mega_usage.py` and `.claude/CLAUDE.md`.

## ADR-166 — A turn in the answer opens the replay from before that turn

**Context.** Answers cite turns, but the player had to find each one in the replay by hand. A replay frame holds the end of its turn, so opening "turn 14" there shows the result
of the decision instead of the decision. Also, the Analyze button did not change until the server had answered, and the React app had no interaction tests.

**Decision.**
- `web/src/turnLinks.ts` turns each "turn N" of a rendered answer into a button. The link is made on the screen from the finished text, so answers and their audits do not change.
- The viewer opens as "Before turn N": the board at the end of the turn before, without that turn's log. "Show what happened" plays turn N. "Back to the text" returns to the link.
- A series turn needs a game: the one named right after it or last before it, else the one in the heading or parent item. Without one, or after "before game 2", it gets no link.
- On a wide screen the replay stays beside the text. On a phone the page scrolls to it.
- Analyze shows "Starting…" and is disabled from the click.
- Vitest, Testing Library and happy-dom test the interface in CI. Vitest needs Node 22, so the CI job uses it, as `docs/getting-started.md` already asked.

**Alternatives considered.** Links written by the model: they can be wrong or missing. Turn numbers as data from the API: code-written facts have them, but free text does not.

**What this does not show.** Nobody outside the project has used it yet. A general statement such as "use Fake Out on turn 1" also gets a link to turn 1 of the recorded game.

**Files touched.** `web/src/{App,ReplayViewer}.tsx`, `web/src/{turnLinks,types}.ts`, `web/src/style.css`, `web/tests/`, `web/{package,package-lock}.json`, `web/vite.config.ts`,
`.github/workflows/ci.yml`, `README.md`, `docs/getting-started.md`, `.claude/CLAUDE.md`.

## ADR-167 — The user says which player they are

**Context.** The advice went to the player who lost. A winner who asked "Was my lead good?" got a verdict on the opponent's lead, unless the question had their Showdown name in it.

**Decision.**
- After a replay is pasted, the page asks "Which player are you?" with the two names and "Neither". `POST /api/v1/replay/players` reads the names. It calls no model, uses no analysis and
  has the rate limit and the concurrency bound of the BO3 import.
- The choice is optional. With "Neither", the loser is advised as before. The page keeps the name for the next replay only when that player is in it.
- `AnalysisRequest.player` carries the name, and `parse_replay` turns it into `GameState.asker`. A name works in a series where the players change sides. A name that is not in the replay is refused.
- Order: a player named in the question, both players if it says so, the loser or the opponent if it asks about them, then the user, then the loser.
- Free text gets a line that says who "I" and "my" mean.
- When both teams have the Pokemon, "my", "their", "my opponent's" and "I lost" give its owner (`side_labels.owner_meant`), in lookups, facts, short verdicts and follow-ups. Without such a
  word, the app still asks whose it is. When only one team has it, the word changes nothing.
- A winner is not offered the suggested questions about losing.

**Alternatives considered.** Adding the name to the question: a name also ties a question to the game (ADR-159), so general questions would get a review. Making the choice mandatory: an
extra step for somebody who only watches a game.

**Result.** No model calls, 32 stored games, real usage data:
- 10 questions per game: with the loser chosen, all 320 answers were the same as with no choice. With the winner chosen, all 224 reviews and 32 team-change answers were for the winner.
- The audits found no wrong fact in those answers, nor in 224 short verdicts for winners.
- Asked "How could I have played better?", the app had a change to suggest to 9 of 32 winners and 28 of 32 losers. It tells the others that no change passed its rules.
- In 21 stored games where both teams brought the same Pokemon, 420 of 420 questions with "my" or "their" got an answer about the right one.

**What this does not show.** Advice for winners was checked for facts, not for usefulness.

**Files touched.** `src/api/{app,contracts,runner}.py`, `src/domain/{models,series}.py`, `src/services/{ground_truth,series_analysis,side_labels,review_facts,lookup_questions,asked_facts,follow_ups,battle_context}.py`,
`web/src/{App,Privacy}.tsx`, `web/src/{api,types}.ts`, `web/src/style.css`, `web/tests/app.test.tsx`, `tests/{test_asking_player,test_web_api}.py`, `README.md`,
`docs/{guia-jogadores,troubleshooting}.md`, `.claude/CLAUDE.md`.

## ADR-168 — The result starts with one change to review, and the turning point is called an HP advantage shift

**Context.** The result started with the score and the plays, and the advice came last. "Turning point" read as the reason the game was lost, but the code only measures HP. In 64 stored games, 22
losers had top advice about one turn, and it was the turn of the HP shift in only 4.

**Decision.**
- A card above the replay and the answer, "Review this first", shows one change with its reason, its effect and a button that opens the replay before that turn. A plan for the next game has no
  turn of its own, so the turns in its reason are links.
- Code chooses it (`review_answer.top_change`): the most important change among those the answer prints. Advice known only in hindsight, or with an effect the app cannot evaluate, comes last.
- There is no card when the answer starts with its own verdict (ADR-148), prints no change, or is a lookup or free text. The card never adds a statement: it repeats one from the answer.
- The projection sends it as `top_change` in each game. The pipeline, the prompts and the model input are the same.
- The section "Turning point" is now "HP advantage shift". Its note says that the play to review can be on another turn. "What was the turning point?" still works, and "When did the HP advantage
  shift?" gives the same answer. The page suggests the second one.

**Alternatives considered.** Letting the model choose the card: it already chooses which changes are printed, and the order of importance is a rule. Moving the changes to the top of the text: the
answer to "Why did I lose?" would start with something else. Renaming the field `turning_point` everywhere: many files for no visible change.

**Result.** No model calls for the first two points.
- 32 stored games, asked "Why did I lose?" for each player: 28 of 32 losers and 9 of 32 winners got a card, 16 about one turn and 21 with a plan.
- The old and the new wording of the question gave the same answer for all 64 players, and the audit found no wrong fact.
- Real app in Edge with OpenAI: one game on a desktop and on a phone-sized screen, a question with a verdict (no card) and a series. The links opened the right turn, with no page errors.

**What this does not show.** Whether players find the advice useful. The card of a series is in each game: its summary has none. Free text written by the model may still say "turning point".

**Files touched.** `src/api/projection.py`, `src/services/{review_answer,review_facts,turning_point,judgement_questions,follow_ups}.py`, `scripts/{review_audit,coaching_testbench}.py`,
`web/src/{App,Answer,TopChange}.tsx`, `web/src/{types.ts,style.css}`, `web/tests/`, `tests/`, `README.md`, `docs/architecture.md`, `.claude/CLAUDE.md`.

## ADR-169 — Ready-made examples in the page, and a static demo site

**Context.** A visitor could not see a result without a replay, a wait and an analysis. The recorded examples were screenshots in `docs/demo.md`, and the app is not hosted yet because of its cost.

**Decision.**
- The page has four examples above the form: three questions about one battle and one about a series. They open at once, call no model and use no analysis.
- They are real results. `scripts/build_examples.py` runs the same pipeline and projection as the API on anonymized stored games and writes `web/public/examples/*.json`, without the fields the
  page does not read. It makes paid model calls, so it is run by hand, and each answer is read before it is committed.
- A note above an example says who asked what, when it was recorded, and that we picked the battle because the app had something to say about it.
- `npm --prefix web run build:demo` builds the same page with only the examples, in `web/dist-demo`. Its paths are relative, so any static host works, also in a subfolder. CI builds it.
- `tests/test_examples.py` fails when the parser would now show a game differently, when a player name or a replay number is in a file, or when the page and the files list different examples.

**Alternatives considered.** A second, separate demo page: it would drift from the product. Recording the API's requests and replaying them: more code for the same result. Free analyses for visitors:
they need the server, and each one costs money.

**Result.** In Edge, on a desktop and a phone-sized screen, the four examples opened from a subfolder of a static server with no API request and no page error. The demo is about 1.5 MB. This check found
an error the simulated browser did not: `scrollIntoView` returns a promise in current browsers, and React took it for a cleanup function.

**What this does not show.** The examples are not typical: for many games the app has less to say. Their text does not change when the answer rules do, so record them again after such a change. The demo is not published.

**Files touched.** `scripts/build_examples.py`, `web/src/{App,ExamplePicker,ReplayViewer}.tsx`, `web/src/{examples.ts,style.css}`, `web/public/examples/`, `web/package.json`, `web/tests/examples.test.tsx`,
`tests/test_examples.py`, `.github/workflows/ci.yml`, `.gitignore`, `README.md`, `docs/{demo,getting-started,web-deployment}.md`, `.claude/CLAUDE.md`.

## ADR-170 — An answer never ends by denying what it said first

**Context.** Two contradictions, found while reading the recorded examples (ADR-169):
- "When should I have protected?" got the verdict "could have protected on turn 8", then "No change passed the engine's rules for Protect". In 40 stored games this second sentence followed a
  verdict in 31.
- "How did the leads change across the series?" listed the leads of each game, then said that none of the facts answers the question. One game's review could do the same when the model chose no fact.

**Cause.** The review is written without knowing what is printed before it. The verdict and the changes also use different rules: a change needs a move to replace, and a Pokemon knocked out
before it acted has none.

**Decision.**
- After a verdict, the section on changes is left out when it has nothing to list. Changes that exist are still shown.
- After a verdict or facts, "None of the facts..." becomes "The app found no other play to show for this question".
- With nothing printed first, both old sentences stay.

**Alternatives considered.** Adding a Protect change for a Pokemon that had not acted: a new kind of advice, with its own rule and audit. Dropping the note in every case: the reader would not know why no plays are listed.

**Result.** No model calls. 40 stored games and 12 questions: after a verdict, neither old sentence appears. In 64 games asked when to protect, the only listed change agreed with its verdict.

**Files touched.** `src/services/{review_answer,ground_truth,series_analysis}.py`, `tests/{test_answer_denials,test_bo3_narration,test_direct_answers}.py`, `.claude/CLAUDE.md`.

## ADR-171 — The player review rates the product of today

**Context.** The blind review of ADR-139 was ready on 2026-12-03, and nobody has rated it: the page's store is empty. Since then the default model, the rules, the answer's sections and the questions
the app suggests have changed, and the key that says which answer is the product's is not on this computer. Ratings of the old answers would describe a product that no longer exists.

**Decision.**
- The same 16 anonymized games stay. The player who lost now asks, with three questions the page suggests: "When did the HP advantage shift?", "Why did I lose?" and "Was the loss a team issue or
  did I misplay?". A test fails when the page stops suggesting one.
- Both answers go through the product's own path, so each has its verdict. Above each is the "Review this first" card the web page shows for it.
- The verdicts are audited too, not only the facts.
- A and B are drawn without a seed. The seed was in the script, so a rater could have worked out the key.
- Less work for a rater, as the user asked. The page gives three random games, one per question, and more only on request. About 80% of the text is the same in A and B, so it is shown once, and then what
  each adds. Two choices per game replace six scores and a preference: how useful the advice is, and which version is better. Problems and a comment are optional.
- The feedback is a short text that a person can read, sent by itself when the rater may write to the page's store and copied with one button otherwise. `report.py` reads that same text.

**Alternatives considered.** New games: the old ones were never rated or used to tune rules, so they are still unseen. Asking the app's lookup questions as well: both answers would be identical.

**Result.** 16 cases, no identical pair, 1,698 checks, 0 problems. In Edge, on a desktop and a phone-sized screen, three games were rated from the first click to `report.py`. Ratings survived a reload, and with a
simulated store also a second device.

**What this does not show.** Nothing yet about usefulness: that needs the players. The score is for the advice as a whole, so only the preference compares
the two versions. Separate scores for feasible and justified are gone: the optional problem covers them. The three questions do not cover lookups, free text or series.

**Files touched.** `scripts/player_review/{build,answers,page,report}.py`, `docs/validation/player-review/`, `tests/test_player_review.py`, `.claude/CLAUDE.md`.

## ADR-173 — The page opens on OpenAI

**Context.** The page opened on Gemini. Since ADR-157 the coaching testbenches, the player review and the recorded examples run on OpenAI (gpt-6-luna), so a visitor who changed nothing got the model we had
tested least.

**Decision.** The page and the API's `provider` field start on OpenAI. Gemini stays one click away in Settings.

**What does not change.** `PROFESSORVGC_DEFAULT_PROVIDER` stays `gemini`: it only serves scripts that name no provider, and their recorded results depend on it.

**Consequence.** A local setup with only a Gemini key must choose Gemini in Settings. On a public site, the OpenAI daily limit is now the one most visitors meet.

**Findings.** In Edge, battle and series analyses with the page's default returned OpenAI answers, on a desktop and (battle) a phone-sized screen. Not tested: a real Gemini analysis started from the page.
ADR-172 (how many analyses are left) was written before this one and is on its own branch, so its number can appear later in this file.

**Files touched.** `web/src/App.tsx`, `src/api/contracts.py`, `web/tests/app.test.tsx`, `README.md`, `docs/{getting-started,web-deployment}.md`.

## ADR-174 — A tester rates the answer they just got, and copies the feedback

**Context.** Beta testers will use the app on their own battles. Telling us what was wrong meant writing a message from nothing, usually without the question, the replay or the answer, and an answer is not the
same twice. The user asked for feedback that is quick to give and easy to receive.

**Decision.**
- Below each finished analysis, a card asks for one score from 1 to 5 and an optional comment, in the words of the player review (ADR-171). A series is rated once.
- "Copy my feedback" copies a short readable text: score, comment, question, player, model, replay links, and the answer itself. The answer stops at 3,000
  characters, and a series gives only its own explanation: with every game's review the first version had 33,000. The tester pastes it wherever they already talk to us.
- The page sends and stores nothing on the server. The card says what the text holds, and "See the text" shows it. When the browser refuses to copy, the same text opens for copying by hand.
- What was asked stays in the browser tab, next to the job id, so a reload or an edited question does not change it. A pasted log is never kept or copied, only links.
- The recorded examples and the demo have no card: nobody asked those questions.

**Alternatives considered.** Sending the feedback to our server: it needs storage, an expiry, deletion and a privacy line (ADR-141) before we know if testers use it. A GitHub issue or an email link: one needs
an account, the other shows an address and cuts long texts.

**Findings.** In Edge, a real battle (desktop and phone-sized screen) and a real series (desktop) were rated and copied; a reload kept the question, and nothing overflowed. Not tested: pasting into each chat
app, whose own limit can be shorter than the text. Nobody outside the project has used the card yet.

**Files touched.** `web/src/{Feedback,Segmented,App}.tsx`, `web/src/types.ts`, `web/tests/feedback.test.tsx`, `README.md`, `.claude/CLAUDE.md`.

## ADR-172 — The page says what an analysis is and how many are left

**Context.** Above the button, the page said "Each submission uses one analysis slot". It did not say what a slot is, that a second question costs another one, or that a public site has a daily limit per
visitor (ADR-036, ADR-140). A visitor found the limit by being refused. The count existed in the code, but only the deprecated Streamlit page showed it, and it left out the site's total: it
could say "4 left" and then refuse.

**Decision.**
- The text by the button says what one analysis is: one question about this battle, or about the whole series.
- With a limit, it also says how many are left for the chosen model, and when the count starts again in the visitor's own time.
- `GET /api/v1/quota` reads the count and spends nothing. It has the same rate limit as the other public calls.
- `remaining` is never more than what the site has left.
- With none left, the button still works: the server decides, and a page left open past midnight must not block anyone. If the count cannot be read, only the explanation is shown.

**Alternatives considered.** Sending the count with each submission: a visitor would not see it before the first one. A count that covers both models together: the limits are per model.

**Files touched.** `src/api/app.py`, `src/services/usage_quota.py`, `web/src/{AnalysisCost,App}.tsx`, `web/src/{api,types}.ts`, `web/tests/limit.test.tsx`, `tests/{test_usage_quota,test_web_api}.py`.

**Files touched.** `web/src/{Feedback,Segmented,App,AnalysisCost}.tsx`, `web/tests/feedback.test.tsx`, `README.md`, `.claude/CLAUDE.md`.

## ADR-175 — What the calculator does not know is left out and named

**Context.** Reg M-D came out in December 2026, before a `@smogon/calc` release that supports it (0.12.0 is the newest, from September). Measured on the 51 newest public Reg M-D games, with no model calls:
- 6 games failed as a whole. `formeAbility` raised an error for a Mega the calculator lacks (Latias, Heatran, Tatsugiri), although it answers "" for an unknown forme in every other generation.
- The calculator computes as if an unknown item were not there: Earthquake did 100-118 with and without Choice Band. Assault Vest alone is 9% of the items in Reg M-D, so an answer could
  state a wrong range as verified.

**Decision.**
- `formeAbility` answers "" for a forme the calculator lacks, in Champions too.
- `rulesFor` refuses an unknown item or ability, as it already did for a Pokemon and a move. The hit then has no estimate. This also covers the most common item, used when the log shows none, the
  speed comparison and the BO3 stat ranges, which a wrong damage table would narrow wrongly.
- The result shows one notice that names what the calculator lacks in that game.

**Alternatives considered.** Our own multipliers for the new items: a second set of battle rules, to be kept equal to the calculator's. Refusing only items that change damage: a list to maintain for each release.

**Result.** 0 of the same 51 games fail. Every item and ability in the Reg M-B and M-C usage data is known, so those answers do not change. A new calculator release needs no change here: the notice goes away by itself.

**What this does not fix.** Until then, Reg M-D reviews have fewer damage estimates: Heatran, Regieleki and Regidrago are each on about 15% of the teams.

**Files touched.** `node_calc/src/calcEngine.js`, `src/services/ground_truth.py`, `node_calc/test/championsBoundary.test.js`, `tests/test_calculator_gaps.py`, `.claude/CLAUDE.md`.

## ADR-176 — The local app downloads the usage data it lacks

**Context.** With local data (ADR-160), a battle of a regulation that was not downloaded was refused with a command to run. When Reg M-D came out, the user ran that command and it failed: it only works from the repository root, which the message did not
say, and with the project's Python, while the terminal used another one. After a correct run the app also had to be restarted. A beta tester should not need a terminal.

**Decision.** Replaces two points of ADR-160, the refusal and the restart.
- A battle or series whose regulation has no local file downloads it from Smogon, then goes on. One download runs at a time, and nothing is saved unless every file is checked.
- The container compares the data folder before it uses its loaded copy, so a worker thread sees new files without a restart.
- Without a connection, the message says to check it and try again. When Smogon has not published the regulation yet, the message says when data comes out. Neither gives a command.
- After 4 seconds of waiting, the page says that a new regulation may be downloading its data.
- The presence of the data is checked by file name. It used to read every file, about 7 s on each submission.
- `scripts/fetch_usage_data.py` remains, to refresh the data each month. It runs from any folder with any Python. The download code is in `src/adapters/chaos/smogon_download.py`, which the Firestore sync also uses.

**Why the reason against it no longer holds.** ADR-160 refused a download at startup because it hid a slow step. This one runs only when it is needed, and the page says so.

**What does not change.** The cloud reads Firestore, never downloads, and depends on the monthly sync.

**Result.** In Edge, with no Reg M-D file: the first battle took 64 s, with the app's own start, and the second 16 s. No command and no restart.

**Files touched.** `src/adapters/chaos/smogon_download.py`, `src/services/container.py`, `scripts/{fetch_usage_data,sync_smogon_chaos_to_firestore}.py`, `web/src/App.tsx`, `web/tests/app.test.tsx`,
`tests/{test_container_chaos_backend,test_fetch_usage_data,test_sync_smogon_chaos_to_firestore}.py`, `docs/{getting-started,troubleshooting}.md`, `DATA.md`, `.claude/CLAUDE.md`, `.env.example`.

## ADR-177 — Reg M-D damage comes from a pinned build of the official calculator

**Context.** ADR-175 left out what `@smogon/calc` 0.12.0 does not know, which in Reg M-D is Heatran, Regieleki, Regidrago, Choice Band, Choice Specs, Assault Vest and more. The user asked for these to be
calculated. smogon/damage-calc has supported Reg M-D since 2026-12-04 (#866, #869), with no npm release since September.

**Decision.**
- `node_calc/vendor/` holds the official source at commit `68de34c8`, built without changes (157 kB, MIT). `package.json` points to it, so `npm ci` and both Docker images install the same bytes. Its
  README says how to build it again and how to go back to npm.
- Special Order and Download do nothing in our calculations: the new build adds their stat stage by itself, and the log already shows it, so it would count twice.
- The parser reads when Slow Start starts and ends. While it lasts, Attack and Speed are halved.
- An item that a later regulation added does not exist in an older game (`item_exists`): the calculator has one list for all of Champions.
- ADR-175 stays for the next regulation.

**Alternatives considered.** Waiting for npm: Reg M-D is the regulation played now. Adding the Pokemon and multipliers ourselves: a second set of battle rules. A GitHub dependency: npm cannot install
a package from a subfolder of a repository.

**Result.**
- 90,450 hits with Reg M-C Pokemon, items and abilities: the same rolls in both versions.
- Every Pokemon, item, ability and move in the Reg M-D usage data is known. 0 of 51 recent games fail.
- Against the damage in those games, without the hits that knocked out: 85% of 102 hits with a new Pokemon are within 20% of the projected range, and 79% of 355 hits without one. Most sets are not shown in
  the log, so neither can be 100%.

**What this does not cover.** The stat-point ranges of a BO3 were not measured on Reg M-D series. The official Smogon sets may not have Reg M-D yet. Not tested: the Docker images with the vendored package
(Docker was not running), and that Firestore has Reg M-D data, which must be confirmed before Cloud Run.

**Files touched.** `node_calc/{package.json,package-lock.json,vendor/,src/calcEngine.js,src/candidateSupport.js}`, `Dockerfile`, `Dockerfile.web`, `src/domain/{models,regulation}.py`,
`src/adapters/parsers/showdown_log/`, `src/adapters/calc/smogon_calc_adapter.py`, `src/services/{battle_moment,lookup_answers}.py`, `src/services/bo3_inference/observations.py`,
`node_calc/test/{championsBoundary,dexNames}.test.js`, `tests/test_calculator_gaps.py`, `.claude/CLAUDE.md`.

## ADR-178 — The examples have their own tab

**Context.** ADR-169 put the four examples above the form. On a phone they filled almost a whole screen before the first field, and a returning player met them on every visit. The user asked for a tab in the top
menu and a cleaner page.

**Decision.** Replaces the position chosen in ADR-169.
- The header has two tabs: **Your replay**, with the form and the visitor's own result, and **Examples**, with the four examples and the one that is open.
- The open tab is in the address (`#examples`), so the browser's Back button returns to the form, and the examples can be shared as a link.
- The two results stay apart: an example never replaces the visitor's own review, and a typed replay is still there on return. The feedback card shows only with the visitor's own result.
- The static demo has no tabs: the examples are all it has.

**Alternatives considered.** A router package: one more dependency for two views. A folded block above the form: still between the title and the first field.

**Findings.** In Edge at 1366, 390 and 320 pixels wide, all four examples opened, Back kept the typed text, and the direct link worked. At 320 pixels the second tab was first cut off while the page reported
no overflow, because the page clips what does not fit: measure the position of an element, not only the page's width. On a screen that narrow the tabs now go below the name.

**What this does not show.** A new visitor must now open a tab to find the examples. Whether they do is a question for the beta.

**Files touched.** `web/src/{App,ExamplePicker}.tsx`, `web/src/style.css`, `web/tests/examples.test.tsx`, `.claude/CLAUDE.md`.

## ADR-179 — The demo is public on GitHub Pages, and the README opens with it

**Context.** The demo of ADR-169 was built by CI but not published. The README began with three goal cards and "The hosted app is offline", and the site link on the repository page led to the old Cloud Run address,
which answers 404. A visitor had nothing to open. The user wants the value to be clear in the first 15 seconds.

**Decision.**
- `.github/workflows/demo.yml` publishes the demo to https://huarada.github.io/professor-VGC/ after each change to `web/` on master.
- The demo only shows the four recorded reviews. It has no key and no call to a model: in a static site, any visitor could copy a key from the page's code and spend with it.
- A notice above the examples says so, and that reviewing your own replay needs the app on your computer until the online version opens. It used to come after the examples.
- The README begins with what a player gets, the demo link, a real recorded review that also opens the demo, and the same limit in one sentence. The Portuguese guide says the same.

**Alternatives considered.** Announcing the demo only in the repository's description: it has no picture, and phones show little of it. Letting the demo call a model through a server: that is the Cloud Run app, with
its limits and cost.

**Findings.** In Edge the four examples opened with requests only to the page's own files, Google Fonts and Pokémon Showdown's images, and no file holds a key. Whether a new visitor understands the value in
15 seconds was not measured.

**Files touched.** `.github/workflows/demo.yml`, `web/src/{App.tsx,style.css}`, `web/tests/examples.test.tsx`, `README.md`, `docs/{demo,getting-started,guia-jogadores}.md`, `docs/images/`, `.claude/CLAUDE.md`.
