# Reference set (ADR-094)

Use the **frozen cases** only to measure the product. Use the **labelled claims** to develop it.

| Part | What it has | Use |
|---|---|---|
| `manifest.json`, `cases/` | 38 frozen cases with 50 new games: 30 BO1 games and 8 complete BO3 series | Final measurement only |
| `claims.json`, `development/` | 83 labelled claims, and 22 of the BO1 games they come from (the others are in `tests/fixtures/testbench/sample`) | Building and testing claim checks |

All games are anonymized public replays. BO3 claims use the games in `tests/fixtures/series`.

## Rules for the frozen cases

1. **Do not generate, read or tune on answers** for these cases during development. The coaching testbench and checkup
   leave these games out when they pick replays (`fresh_cases`).
2. Before each measurement, register the protocol and freeze the rules, as in ADR-092. Add every run to the log below.
3. The cases become **development data** once someone reads their answers to guide a change, or changes a rule because of
   their results. The next measurement then needs a new version with new games. Never edit version 1.
4. `python -m scripts.reference_set.build --check` confirms that the cases and their answer keys have not changed. The tests
   check this too.

| Date | Commit | Purpose | Answers read? |
|---|---|---|---|
| 2026-12-02 | 9d6cbfd | Final measurement of version 1 (ADR-118, results in ADR-119) | **Yes**: version 1 is now development data |

**Version 1 is development data since 2026-12-02.** Its answers were read to write the report, and one fact error found
in them was fixed (ADR-119). The next final measurement needs version 2 with new games.

### Protocol registered on 2026-12-02 (ADR-118)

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

## Answer key

`scripts/reference_set/log_facts.py` reads each raw log and **imports nothing from the product**. For each game, it has:

- the players, winner, number of turns and Pokemon brought;
- every move, switch and faint, in order;
- for each move: its user, its target as written in the log, the Pokemon on the field, the weather, terrain, Trick Room
  and Tailwind;
- observed damage, from the existing independent reader.

To see the key for one case, run `python -m scripts.reference_set.build --show <case>`. The manifest stores a hash of each
key. In every frozen game, a test compares the key with the product's parser. It does not compare move targets or
observed damage.

**Not covered:** abilities, items, status, stat changes, screens and other field effects. No frozen case has known spreads.
The only real series with known spreads is the development series 2709311277.

## How the cases were chosen

The criteria were set before the cases were chosen, using only logs and metadata. No answer was generated. Candidates are
sorted by a fixed hash of their replay number:

- **For each regulation (Reg M-B and Reg M-C):** 8 BO1 games with a species brought by both sides, 7 without one, and 4 BO3
  series. Mirrors are more common here than in normal play, on purpose.
- **Every game:** has a winner and no forfeit, custom rules or Illusion user.
- **BO1:** at least 6 turns. The three question types have 10 cases each.
- **BO3:** games are numbered in the room metadata and consecutive, team sheets are open, and one player has exactly two wins.
- **Independence:** replay numbers found in our other caches, test fixtures, docs or scripts were left out. Each player
  appears in at most one case.

More Reg M-B games were downloaded until every group was full. The criteria did not change. These are recent public
uploads, not a random sample of all games.

## Labelled claims

Each claim is an **exact quote** from a stored answer, with a label, its evidence and what settles it: `log`, `engine`
or `our_rule`. `our_rule` means a product rule, such as ADR-085, and not a fact about the battle.

| | Errors | Correct |
|---|---|---|
| BO1 | 52 | 25 |
| BO3 (free text only; code writes the verified facts) | 3 | 3 |

Correct claims are included so that a check that flags everything does not look good. A label applies only to the quoted
claim, not to the rest of the answer. For a correct claim, the category says what was checked.

### Error categories, shared by BO1 and BO3

Use the **first** category, in this order, that explains what is wrong:

1. **attribution:** the wrong side, Pokemon, move, target, turn or battle state, **even inside advice**. Example: telling
   Player B to switch out Player A's Farigiraf.
2. **calculation:** a wrong damage, HP, speed or KO figure.
3. **causality:** a cause or effect that contradicts the log. Example: "preventing" an Earthquake that had already been used.
4. **certainty:** a chance, assumption or unknown stated as certain, or the reverse. Example: calling a 37.5% chance to KO
   "guaranteed".
5. **advice:** the facts are right, but the advised play was not possible, was already made or was for the wrong player.

The subtypes are in `scripts/reference_set/claims.py`. BO1 and BO3 share the categories but keep their own rules.

To score the product's checks on the claims, run `python -m scripts.reference_set.score_claims`. It calls no model and needs
Node for the engine evidence. A claim counts as flagged when the product would remove its sentence (ADR-095).

### Limits

- The claims were not chosen at random, so **their proportions are not error rates**.
- `calculation` has three errors and `certainty` one, and BO3 has only three errors. Add more before measuring a check
  on those groups.
- Every label has `reviewed_by: "assistant"`, because the assistant that writes the checks also wrote the labels. When the
  user confirms or corrects a label, change it to `"user"`. The user's decision wins.
- Strategic quality is not labelled; it needs human review.
