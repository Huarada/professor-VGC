# How do you check a coach’s advice against a replay?

A plausible sentence can still be wrong. A model may recommend Focus Sash for a Pokémon that was already below full HP. The useful test is whether the item could have worked **at the moment of the hit**.

## From a prompt to a checkable decision

The [lookup implementation](../src/services/lookup_answers.py) records three recurring problems with free text. The model could overlook prior damage, recommend Protect on an unsuitable set or name a matchup winner its own numbers did not support. More precise instructions still left the model responsible for applying the rule.

For a Focus Sash question the system can instead inspect the turn and the target's HP, check the conditions for surviving a hit and explain the result. The [independent reference](../scripts/review_selection.py) reads the raw battle to check whether the knockout was from a direct move and whether the target was at full HP. Surviving one hit does not establish survival through a multi-hit attack.

## Where the model helps

- **Lookups** use rules and calculations for questions that have a direct answer.
- **Structured reviews** build a [catalog of facts](../src/services/review_facts.py). The model chooses relevant facts and code renders the text. A separate [audit](../scripts/review_audit.py) checks the answer against the log.
- **Open-ended questions** allow free text. Some claims can be checked automatically. The user sees a warning about the limits.

## What changed in the benchmark?

On 2026-12-02, the structured system and the raw-log baseline were evaluated on the same 40 games using gpt-4o-mini. Of the damage claims matched to logged hits, **135 of 135** were consistent for the structured system and **221 of 370** for the baseline. The reported difference was 40.3 percentage points, with a 95% interval of 33.9–47.0 points. The analysis resampled entire games because claims within a game are related.

The two approaches produced different numbers of claims. An additional 22 statements from the structured system could not be tied to one logged hit, including hypothetical plays. The result measures consistency among matched claims. It leaves open whether the coach chose the most useful play to discuss.

[Per-game counts](validation/ab-benchmark/2026-12-02-per-game.json) · [Statistical decision](../ADR.md#decision-124) · [Benchmark history](validation-evidence.md)

## What remains hard?

A catalog can omit the best alternative. In the [frozen evaluation](../ADR.md#decision-119), a factual error involving Instruct surfaced even with structured output. A regression check after the fix is useful for maintenance, but the case is now familiar. Keep fresh games for future estimates.

For coaching quality, [blind player review](validation/player-review/README.md) asks experienced players to compare answers. A useful next test is whether the suggested action was defensible using only what the player knew before the turn.

[Architecture](architecture.md) · [Back to ProfessorVGC](../README.md)
