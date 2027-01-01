# Final measurement of reference version 1 (2026-12-02)

Protocol: ADR-118 and `tests/fixtures/reference/README.md`, registered in commit 9d6cbfd before the run.
Full rows: `2026-12-02-openai-gpt-4o-mini-reference-final.{md,json}`.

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

## What this does not show

- Strategic quality judged by people. The judge is one model; "better" is its opinion, checked only against clearly worse
  selections.
- The engine's projected damage. The audits check what the log shows, not what the engine assumes.
- 38 cases are few: a rate of 0 problems in 6,805 checks does not prove that no fact type can be wrong.
