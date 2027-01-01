# Coaching validation, 2026-12-01

First full run on the anonymized real games (ADR-102). Product commit `4f95b59`, ADK, gpt-4o-mini; gpt-4o was the grader. One run
per case. These games are used for development. **The frozen reference cases were not used.**

| Group | Cases run | Execution errors |
|---|---|---|
| `sample` (the only group used for rates) | 160 BO1: 125 reviews, 35 free text | 0 |
| `hard` (rare situations, not for rates) | 37 BO1: 29 reviews, 8 free text. The other 5 use mechanics the product must refuse and are checked by tests | 0 |
| `series` | 18 BO3 | 1 |

## What works: BO1 reviews written by code

| | `sample` | `hard` |
|---|---|---|
| Catalog facts / checks against the log | 1,932 / 10,159 | 459 / 2,388 |
| Differences from the log / facts the audit could not read | **0 / 0** | **0 / 0** |
| Answers in the expected mode | 125/125 | 29/29 |
| Advice for the right player (where checked) | 95/95 | 23/23 |
| First reply usable | 122/124 | 29/29 |
| Needs shown in the answer (only those the catalog can meet) | 154/158 | 43/43 |

One sample review did not call the model because its catalog was empty.

**Selection judge:** in the sample, it preferred the real selection to a deliberately worse one in 92 of 118 pairs. It chose the worse
one in 16 and neither in 10. For questions about speed control (both groups), it had no preference in 7 of 11. This measures
the judge, not the coaching.

## What does not work

Ordered by suggested priority. **None of these is fixed in this report's PR.**

1. **Free text states things the log rules out, and the product's checks miss it.** In all 11 Focus Sash answers (9 `sample`, 2 `hard`),
   the Sash would not have prevented any knockout. 10 answers claim a benefit. The other does not say what the Sash would do. The text
   checks found nothing in any of the 43 free-text answers. This is one type of question, **not the product's error rate**, and not all
   43 answers were read in full.
2. **Engine damage ignores type changes** (such as Protean and Libero). In `sample-mc-71`, Meowscarada had become Electric, so Aura
   Sphere was no longer super effective. The engine projected 77.8-91.5%, but the log shows 44%, close to half of that range. In the
   1,149 downloaded development games, 99 have a type change. In 70, Pokemon took 120 direct hits after changing type. Only hits
   whose effectiveness changes are wrong, and that number was not measured. Damage bonuses for moves of the attacker's own type may
   also be wrong. The fact audit checks engine figures only for consistency, so it could not find this.
3. **BO3 can fail at the context limit.** Series `mb-01` needed 100,188 bytes after compaction, and the limit is 100,000. A user
   would get no answer.
4. **BO3 summaries often lose their analysis.** In 8 of 17 answers, the model's summary text failed validation twice and only
   the verified findings were shown: 6 of 9 spread answers and 2 of 8 coaching answers. One game review had the same problem. No
   rejected text was saved, so this does not show whether each rejection was right.
5. **An honest "no fact answers this" is treated as an error.** Both review fallbacks were questions about Protect in games with no
   facts about blocks. The original replies were not saved. When each case was run twice more, all 8 replies (two per run) were a valid
   empty list. The product pays for a second call, then shows unrelated plays as if they answered the question.
6. **Speed control has no facts.** None of the 11 catalogs (9 `sample`, 2 `hard`) had one for these questions. The logs of 6 of those
   games have Tailwind or Trick Room.
7. **The three-play limit can leave out one player.** All 4 missed needs were in questions about both players' best and worst
   decisions. In 2, the model chose the missing play and code cut it. In the other 2, the model did not choose it.

**Not explained:** in `sample-mb-15`, Earthquake with Helping Hand was projected at 53.9-63.8%, but the log shows 78%, with no critical hit
and no type change. The projection uses an assumed set, which may be the reason, but this was not confirmed.

## Problems in the testbench itself

ADR-103 fixes these. The stored reports keep the **original** scores.

- **The judge had no usage data.** For the 11 questions about common items, its mean `grounded` score was 1.45. After it received the usage
  data, the score for the **same answers** was 4.73. All 22 item percentages that could be extracted, from 8 answers, match the
  usage files. The 4.73 is still the judge's opinion.
- **BO1 damage claims in free text are not valid in the stored reports** (8/15 correct in `sample`, 1/2 in `hard`). They compare
  hypothetical damage with the log.
- **The 1-5 scores miss factual errors.** The 11 Focus Sash answers had a mean `grounded` score of 2.91, and 3.09 after the fix, even though
  10 of them were wrong.
- **The Focus Sash check** matches all 11 hand labels and flags none of 11 easy controls. The Sash helps in none of the 11 games, so
  this is not an accuracy rate.
- **No facts and missed facts are different.** In the sample, 18 needs for changes had no matching fact (9 were in games that ended
  in a forfeit). Those questions do not count as missed.

| Free text, both groups | Answers | Mean `grounded`, original | Mean `grounded`, corrected judge |
|---|---|---|---|
| What if it had held a Focus Sash | 11 | 2.91 | 3.09 |
| One-on-one matchup | 10 | 2.70 | 3.00 |
| Item and moveset | 11 | 3.09 | 3.55 |
| Common items | 11 | 1.45 | 4.73 |

The answers were not generated again. The stored run did not keep their tool results, so the corrected judge did not see
them. Grades vary between runs, so do not read small changes as improvements.

## BO3 scores

The original judge's means over 17 answers were: grounded 3.82, actionable 2.65, specific 4.35, consistent 4.47 and honest 4.06. **They do
not measure BO3 quality well:** `actionable` does not fit the 9 questions that only ask for spreads, and answers that lost
their analysis can still score 5 for `grounded`. The product's text checks found no contradictions, but item 1 shows how much
those checks can miss. BO3 facts were not checked by the new audit or compared with the logs by hand.

## Limits

- The games are recent public uploads, not a random sample of all games, and the questions were written for the testbench.
- There was one run per case with one model. Gemini, LangChain and the native backend were not tested.
- The audit does not check whether advice is good or whether projected damage is right, as item 2 shows.
- Earlier reports use other games, questions and judges, so their scores cannot be compared with these.

## Files

- `2026-12-01-openai-gpt-4o-mini-corpus-{sample,hard,series}.{md,json}`: the original run.
- `2026-12-01-corpus-rejudged-free-text.json`: old and corrected grades for the 43 free-text answers.
- `2026-12-01-corpus-focus-sash-check.json`: the log proof, label and check for each Focus Sash answer, and its control.
- To build an HTML report: `python -m scripts.coaching_testbench --rebuild-html <json file>`.
