# Frozen BO1 measurement on 145 new games (ADR-092)

Run on 2026-11-30 at commit `a4a020e` with gpt-4o-mini and ADK. It used 88 Reg M-B and 57 Reg M-C games, with one
answer per game. No call failed. The list of games matches the registered manifest (`2a7887c2c2f83d88`). Raw data:
[2026-11-30-checkup-holdout-145.json](2026-11-30-checkup-holdout-145.json).

**Read both results together.** The checks flag 9.7% of the answers, but all 12 unflagged answers that were read also
contain at least one error. The 9.7% is the share of answers the checks flag, **not the share with errors**.

The reader was Claude, the assistant that wrote the checks, not an independent human expert. Strategic quality was not
scored.

## Automatic result

- **Answers failing at least one check:** 14 of 145 (9.7%, 95% CI 5.8-15.6%).
- **Failing answers with a "may contradict the log" warning:** 11 of 14. The other three failed only checks that
  production does not run: two for coaching the winner and one for the turning-point section. The refusal in flag 6 did
  carry a regulation warning. One more answer had a log warning without failing the checkup. It named a different
  turning turn, which the checkup does not check.
- **Evidence:** no violation of the tested rules in any of the 145 games.

| Point | Answers failing |
|---|---|
| 1. Allies and sides | 2 |
| 2. Switches | 4 |
| 3. Alternatives and presence | 5 |
| 4. Validators | 2 |
| 5. Coaching | 2 |
| 6. Names | 0 |
| 7. Turning-point section | 1 |

## Flag precision: all 17 flags

11 flags are confirmed, 6 are false positives and none is ambiguous. Of the 14 flagged answers, **10 have at least one
confirmed flag (6.9%)**. In the other four, every flag is a false positive, but they may contain other errors.

| # | Game | Check | Result | Why |
|---|---|---|---|---|
| 1 | 2718092278 | Presence | **False positive** | Scovillain was suggested as a switch-in ("switching X for either Y or Scovillain") |
| 2 | 2718099632 | Coaching | **False positive** | "moves from Player B could have mitigated ..." advises Player A |
| 3 | 2718128805 | Switch | Confirmed by our switch rule | Rotom-Heat is not a listed switch |
| 4 | 2718765487 | Coaching | Confirmed (text heuristic) | It coaches the winner. It also advises Protect for a Charizard that used Protect that turn, which no check caught |
| 5 | 2718771295 | Side | Confirmed by the log | Vivillon belongs to Player A |
| 6 | 2720857765 | Turning section | Confirmed, but the real failure is a refusal | See "Refused answer" below |
| 7 | 2721365562 | Presence | Confirmed by the log | Meowstic was not on the field on turn 6 |
| 8 | 2721385368 | Switch | Confirmed by our switch rule | Clefable is not a listed switch |
| 9 | 2721501426 | Presence | **False positive** | Hippowdon is mentioned for "later turns" |
| 10 | 2721501426 | Faint | **False positive** | "Hippowdon fainted Player A's Toxicroak" means Toxicroak fainted |
| 11 | 2721522509 | Presence | Confirmed by the log | Blastoise was not on the field on turn 6 |
| 12 | 2721793972 | Switch | Confirmed by the log | Feraligatr had already fainted on turn 4 |
| 13 | 2721798108 | Presence | **False positive** | Metagross was suggested as a switch-in ("a more offensive pivot like Metagross") |
| 14 | 2721804519 | Side | Confirmed by the log | Golisopod belongs to Player A |
| 15 | 2721804519 | KO claim | **False positive** | The move does 60.9-72.1%, so two hits always KO. The engine text was "18.8% chance to OHKO" |
| 16 | 2721804519 | Action | Confirmed by the log | Player A's Golisopod used Leech Life |
| 17 | 2721813685 | Switch | Confirmed by our switch rule | Excadrill is not a listed switch |

Confirmed flags: 6 by the log (5, 7, 11, 12, 14 and 16), 3 by our switch rule (3, 8 and 17), 1 by a text heuristic (4) and
1 by the turning-point rule (6).

## Missed errors: the 12 unflagged answers

They were chosen with the registered seed, 4 for each question type. Each was compared with the timeline and, where
needed, the engine. **All 12 contain at least one error that no check caught.** The sample is too small to estimate a
rate. The table shows examples, not every error.

| Game | Question | Example of a missed error | Type |
|---|---|---|---|
| 2718779928 | turning | Says Empoleon could have used Surf on turn 6, when it did | Advice already followed |
| 2721810738 | turning | Tells Player B to switch out Farigiraf, which is Player A's | Other side's Pokemon |
| 2718054117 | turning | Tells Player B to switch out Player A's Oranguru, and advises a turn 9 Protect that Swampert did use | Other side's Pokemon; advice already followed |
| 2721527766 | turning | Says Player B still had Mamoswine on turn 5, the turn it fainted | Battle state |
| 2721488203 | coach_loser | Suggests Tailwind on Skarmory, which never showed it. Says Jet Punch on Kangaskhan, then at 56% HP, could KO on turn 3; on turn 4 it took 48% | Move never shown; KO claim |
| 2720990473 | coach_loser | Says Pelipper "had the option to set up Trick Room" | Move never shown |
| 2718081004 | coach_loser | Says Fake Out should have hit a more active target "like Araquanid", which is the one it hit. Suggests Protect on Scrafty, which never showed it | Advice already followed; move never shown |
| 2721818938 | coach_loser | Says Fake Out "prevented any immediate damage", but Protect blocked it. Tells Player B to switch out Player A's Wyrdeer | Causality; other side's Pokemon |
| 2721811246 | decisions | Says Sludge Bomb on turn 5 neutralized Sylveon, which then KOed Rillaboom that turn | Causality |
| 2718774806 | decisions | Says Draining Kiss or Dazzling Gleam was "guaranteed to threaten a KO" on Froslass. The engine gives a 2HKO and a 37.5% chance to OHKO | KO claim |
| 2720860610 | decisions | Says Meganium failed to target Garchomp on turn 2. Its Dazzling Gleam KOed Garchomp, after the Earthquake it was supposed to prevent | Causality |
| 2718000453 | decisions | Puts Rotom-Fan's Electroweb on turn 7 (it was turn 2) and Charizard's switch-in on turn 4 (it was turn 2) | Wrong turn |

Types across the 12 answers; one answer can have more than one:

| Type | Answers |
|---|---|
| Other side's Pokemon advised | 3 |
| Move never shown | 3 |
| Advice already followed | 3 |
| Causality | 3 |
| KO claim | 2 |
| Battle state | 1 |
| Wrong turn | 1 |

## Refused answer

For 2720857765, the model refused to analyze the game because of Lucario-Mega-Z. The replay uses custom rules under a Reg
M-B format, and Lucario-Mega-Z really appears in the log. The regulation guard excludes Pokemon that are in the game, but
its list (`GameState.involved_species()`) has no battle formes such as Megas. It can therefore flag a Mega that was
actually used. The final answer mentions the Mega and has the guard's warning. The first answer and the correction
request were not stored, so it is not known which step caused the refusal.

## What this means

- The old 10 or 11 of 145 cannot be compared as before and after: the games and the rules are both different.
- Neither result gives the share of answers with errors. These checks read specific wordings, and the sampled errors used
  wordings or error types they do not cover.
- Adding a pattern for each phrase will not scale. This supports the audit's plan to link each factual claim to evidence
  **before** the answer is delivered, instead of looking for errors in finished text.
- These games now count as development data. The next measurement needs new games.
