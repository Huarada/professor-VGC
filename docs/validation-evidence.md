# How reliable is a replay review?

**Can you trust a damage number?** We compare it with the HP lost in the recorded battle. That check can catch an incorrect hit or target. Whether a player should have switched instead is a separate question for coaching review.

[Player example](demo.md) · [Engineering case study](engineering-case-study.md) · [BO3 validation](bo3-inference/validation/README.md) · [Project overview](../README.md)

## Results to read first

| Question | Recorded evidence | Interpretation |
|---|---|---|
| Did the damage claims match the battle? | [40-game comparison, 2026-12-02](validation/ab-benchmark/2026-12-02-per-game.json) · 135/135 structured, 221/370 raw-log baseline | +40.3 percentage points, 95% interval 33.9–47.0. The denominator counts matched claims. The analysis groups them by game. |
| Did an independent check catch mistakes? | [38 frozen cases](../ADR.md#decision-119) · one error in 6,805 checks | The Instruct fix passed rechecking. The original evaluation still had an error. |
| Did the inferred ranges contain known stats? | [Simulated series](../ADR.md#decision-121) · 19,440/19,440 | A wide range can contain the truth without identifying the build. |
| Does a player find the advice useful? | [Blind comparison protocol](validation/player-review/README.md) · 16 games | Human judgment is evaluated separately. No win-rate improvement is claimed. |

These measurements describe specific historical versions. The earlier comparison below used a different answer pipeline. See [the per-game analysis](../ADR.md#decision-124) before comparing runs.

## Historical benchmarks on real games

Measured, not asserted — against what **actually happened** in real public
Showdown games, not against the pipeline's own numbers.

**The external truth is the battle log.** An independent reader
([`observed_damage.py`](../scripts/faithfulness_benchmark/observed_damage.py),
which imports nothing from `src/`) takes the damage each hit really did from
the raw `-damage` lines. Both the AI's damage claims and the engine's projected
damage ranges are checked against it, on 40 recent public
`gen9championsvgc2026regmb` replays.

**Agreement is judged within a tolerance band, not as an exact match:** ±2
percentage points because the log shows HP rounded to whole percents, plus a
relative **±5%** because a real Pokémon's EVs/nature differ from the one spread
the projection assumes. Every rate carries a **95% confidence interval**
(Wilson), and the comparison an exact interval for its odds ratio.

| Checked against the real log (±2pp ±5%) | Rate (95% CI) |
|---|---|
| AI damage claims — **A**: the grounded pipeline | **61.2% (56.4–65.8%)**, 251/410 |
| AI damage claims — **B**: the same LLM given only the raw log | 52.2% (47.1–57.3%), 190/364 |
| A vs B | odds ratio **1.45 (1.08–1.94)**, p = 0.013 counting claims as independent; **per game (ADR-124): not significant** for the stored equivalent run, 8.9 points (95% CI −0.7 to 18.1), p = 0.08 |
| Claims about hits that never happened | A: 11 · B: 87 |
| Engine projection contains the real damage (non-KO hits, no LLM) | **59.7% (54.5–64.7%)**, 209/350 |
| Engine projection reaches a real KO | 94.7% (90.7–97.0%), 195/206 |
| Engine misses explained by EV/nature variance alone | 100% (97.5–100%), 152/152 |

> **Engine rows re-measured (ADR-039, ADR-040).** Same 40 games, 588 observed
> hits. Usage data names abilities and items by id (`lifeorb`) and the calc
> engine silently ignored them (ADR-039: non-KO 53.2% -> 55.5%). Then every
> miss that no EV/nature spread explained (32) was traced to a cause:
> Illusion, Last Respects / Eruption / Supreme Overlord missing the battle
> state they scale with, usage data not found for rare species or Megas,
> Transform, forme timing, a resist berry the log shows was not there, moves
> the engine cannot project — all fixed (ADR-040: non-KO 57.7%, KOs 93.9%,
> mean miss 11.4pp -> 8.9pp). Pokemon Champions games are now calculated under
> Champions' own damage rules and stat points (ADR-041), multi-hit moves
> count the hits the log shows, and abilities the log reveals through
> `[from] ability:` are used, and a spread move that hit one target takes no
> 0.75x reduction (ADR-042: Reg M-B non-KO 59.7%, Reg M-C 66.8%, no Reg M-B
> miss left outside the EV/nature envelope; Focus Sash survivals now count as
> the lethal hits they were). The AI-claim rows (A vs B) were re-run on the
> current code (gpt-4o-mini, 40 games, 2 runs of 20) and use the official
> usage data.

> **Data note (ADR-035).** All rows use the official September 2026 VGC usage
> data. (Earlier versions used bundled dumps that turned out to be singles
> stats: the engine row was 47.9% then, and the first A vs B run used them.)

The conclusion does not hinge on the tolerance chosen — the same claims
re-scored:

| Relative tolerance | A (95% CI) | B (95% CI) | Odds ratio (95% CI) | p |
|---|---|---|---|---|
| 0% (±2pp only) | 58.8% (54.0–63.4%) | 50.8% (45.7–55.9%) | 1.38 (1.03–1.85) | 0.030 |
| **5%** | **61.2% (56.4–65.8%)** | **52.2% (47.1–57.3%)** | **1.45 (1.08–1.94)** | **0.013** |
| 10% | 65.4% (60.6–69.8%) | 53.3% (48.2–58.4%) | 1.65 (1.23–2.23) | 0.0007 |
| 15% | 69.8% (65.1–74.0%) | 56.3% (51.2–61.3%) | 1.79 (1.32–2.43) | 0.0001 |

**What it means.**

- **Grounding helps, modestly.** About 9 points more claims consistent with
  the log, significant at every tolerance, and eight times fewer invented hits.
  It is not the 80× an earlier, circular benchmark suggested.
- **The ceiling is the assumed sets, not the engine.** Unrevealed
  EVs/natures/items/abilities are backed off the single most-used Chaos set.
  In the re-measured Reg M-B rows above, every engine miss fits some other
  EV/nature spread (152/152). Projected damage is a baseline; the log's observed
  damage is what happened.
- **Analyse per game (ADR-124).** Claims from one answer about one game are not independent, so the Fisher test
  above overstates the evidence. `python -m scripts.faithfulness_benchmark.clustered_stats` resamples whole games
  (bootstrap) and swaps A and B within games (permutation). The per-claim data of the 251/410 run was not kept; the
  stored equivalent run (229/382 vs 191/374, the same 40 games) gives 8.9 points, 95% CI −0.7 to 18.1, p = 0.08, A
  higher in 20 games and B in 12: **not significant**. The same 40 games re-run on 2026-12-02 with the current product,
  whose BO1 answers are written by code, give 135/135 against 221/370: 40.3 points (95% CI 33.9–47.0), p < 0.0001,
  A higher in 32 games and B in none. A's 22 claims about hits not in the log are hypothetical options or knockout
  sentences without a move, which the claim matcher cannot tie to one hit. Per-game counts:
  `docs/validation/ab-benchmark/2026-12-02-per-game.json`.
- **Pool runs over distinct games.** LLM output varies from run to run: each
  run of 20 games alone was borderline at ±5% (p = 0.054 and 0.039).
  Results are reported pooled over different games, with intervals.

Methodology, every run, the sensitivity analysis, the EV/nature envelope and
the bias audit: [`scripts/faithfulness_benchmark/README.md`](../scripts/faithfulness_benchmark/README.md)
("Round 6"); decisions: ADR-033 and ADR-034 in [`ADR.md`](../ADR.md).

<details>
<summary>Earlier rounds: faithfulness to the evidence (circular for damage)</summary>

The first benchmark rounds used hand-authored fixtures and checked each claim
against the pipeline's **own projected ranges** — the very numbers Condition A
was given. That measures faithfulness to the evidence, not correctness, and
judges Condition B against assumptions it never saw, which is why its odds
ratios were so large:

| Provider / model | Orchestrator | Grounded | Naive | Odds ratio | p |
|---|---|---|---|---|---|
| OpenAI gpt-4o-mini | native | 92.0% | 12.6% | 80.0 | <0.0001 |
| OpenAI gpt-4o-mini | adk | 72.2% | 14.1% | 15.23 | <0.0001 |
| OpenAI gpt-4o-mini | langchain | 73.8% | 14.1% | 17.14 | <0.0001 |
| Gemini 3.5-flash | adk (default) | 73.3% | 11.0% | 22.27 | 2.70e-15 |

Use these only as evidence that the explanation repeats its evidence
faithfully; cite the real-game table above for correctness.

</details>

### Free text, claim by claim (ADR-130)

gpt-4o checked every factual claim in the 16 free-text answers against the whole game's evidence. It caught 45 of 45
planted false claims. Contradicted claims were 3/118 before ADR-128, 4/121 after it, and 1/131 with summary-only turns.
The sample is too small for a significant difference. Reports: [free-text-judge](validation/free-text-judge/). Web job
times: [web-jobs](validation/web-jobs/README.md) (ADR-129).

### Reproduce

```bash
python -m scripts.faithfulness_benchmark.replay_corpus --count 40              # public replays -> data/replays/cache (git-ignored)
python -m scripts.faithfulness_benchmark.chaos_corpus                          # official VGC usage tiers -> data/chaos-cache (git-ignored)
python -m scripts.faithfulness_benchmark.run_engine_calibration --chaos data/chaos-cache  # engine vs real damage, no LLM
python -m scripts.faithfulness_benchmark.run_log_grounded --provider openai --chaos data/chaos-cache --limit 20             # games 1-20 (API calls)
python -m scripts.faithfulness_benchmark.run_log_grounded --provider openai --chaos data/chaos-cache --limit 20 --offset 20 # games 21-40
python -m scripts.faithfulness_benchmark.rescore_log_grounded out/RUN1.json out/RUN2.json --relative-tolerance 0.05  # pool + any band, no API calls
```

`--relative-tolerance` sets the band (default 0.05); `rescore_log_grounded`
refuses to pool runs that share a game.

Faithfulness runs on the hand-authored fixtures (A vs. B against the
pipeline's own evidence; LLM calls):

```bash
python -m scripts.faithfulness_benchmark.run --limit 2                          # smoke test, 2 fixtures
python -m scripts.faithfulness_benchmark.run                                    # all 30 fixtures + Fisher's exact test
python -m scripts.faithfulness_benchmark.run --orchestrator adk --provider gemini
python -m scripts.faithfulness_benchmark.run_orchestrator_comparison            # adk vs langchain vs native
python -m scripts.faithfulness_benchmark.style_blindness_check                  # judge bias self-audit
python -m scripts.faithfulness_benchmark.damage_error_metrics out/RUN.json      # MAE/RMSE of a saved run, no API calls
pytest tests/test_faithfulness_benchmark_verify.py tests/test_percent_classifier.py tests/test_benchmark_stats.py -q  # harness only, offline
```

Reports go to `scripts/faithfulness_benchmark/out/` (git-ignored). Every
command and option: [scripts/faithfulness_benchmark/README.md](../scripts/faithfulness_benchmark/README.md#running-it).

## BO3 performance and supporting measurements (2026-12-02)

#### BO3 analysis depth: Low vs Medium (measured)

Matched runs of the full BO3 pipeline (Gemini 3.5 Flash, ADK) on the recorded public series
2709311277: same three replays, 2 questions (stat-spread analysis, turn-by-turn damage), 2 repeats per
depth, order alternated. `python -m scripts.bo3_depth_benchmark --repeats 2` reproduces it; raw runs are
in [depth-benchmark.json](bo3-inference/validation/depth-benchmark.json).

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

### Measured results

Inference is validated against series where the true spreads are known. The key property is
**soundness**: a narrowed range must always contain the real value. Narrowing is judged on strong,
sound claims, not on how many stats are narrowed. All numbers below come from simulated series
played with the Showdown simulator on real public team sheets under Reg M-C; simulations are
longer and give more hits than real games, so narrowing is optimistic. Method and per-source
caveats: [CORPUS.md](bo3-inference/CORPUS.md) and [ADR-077](../ADR.md).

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
