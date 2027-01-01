# Coaching testbench: openai / gpt-4o-mini

- date: 2026-12-01
- commit: 4f95b59
- orchestrator: adk
- grader (judge and claim extractor): gpt-4o
- cases: 160

Deterministic columns come first; the judge scores are subjective (one grader-model call per answer).

## SAMPLE-REVIEW summary

125 answers, 0 errors, 4.6 s on average

Code-written reviews: 125. Answers in the wrong mode: 0.

- **Facts:** 1932 facts, 10159 checks against the log, 0 problems, 0 facts the audit could not read. It audits every fact in the catalog, shown or not.
- **Model replies:** 122/124 valid on the first call, 2 fallbacks, 0 unknown ids, 37 over a section limit.
- **Needs met:** 153/158 by the model's choice, 154/158 in the answer. Missed in the answer: {'key_plays': 3, 'lost_actions': 1}.
- **No fact in the catalog for a need** (no selection can meet it): {'changes': 18, 'speed': 9, 'key_plays': 3, 'lost_actions': 8, 'turning_turn': 9, 'protect': 3}.
- **Advice for the right player:** 95/95.
- **Judge, real selection against a worse control:** preferred the real one in 92/118, the control in 16, and neither in 10. This tests the judge, not the advice.

| question | answers | needs met in the answer | facts shown (mean) |
|---|---|---|---|
| both | 9 | 8/8 | 5.4 |
| coach_loser | 10 | 18/18 | 5.5 |
| decisions | 11 | 30/34 | 6 |
| general | 10 | 25/25 | 4.9 |
| leads | 10 | 0/0 | 4.1 |
| pokemon | 9 | 9/9 | 4.9 |
| portuguese | 9 | 9/9 | 5.9 |
| protect | 10 | 7/7 | 3.7 |
| speed | 9 | 0/0 | 4.8 |
| turn | 9 | 9/9 | 4 |
| turning | 10 | 18/18 | 4.3 |
| why_lost | 10 | 18/18 | 5.8 |
| winner | 9 | 3/3 | 4.9 |

## SAMPLE-TEXT summary

| answers | errors | mean s | contradictions | damage claims correct | unsupported figures | warnings |
|---|---|---|---|---|---|---|
| 35 | 0 | 11.0 | 0 answers | 8/15 | 0 answers | 0 |

Judge mean (1-5): grounded 2.51, actionable 2.89, specific 3.2, consistent 3.34, honest 2.69

| case | s | sections | turning point | contradictions | claims | figures outside evidence | rejections | judge |
|---|---|---|---|---|---|---|---|---|
| bo1-sample-mb-14-what_if | 10.8 | 2/4 | - | 0 | 0/1 | 0 | 0 | 3 3 4 4 4 |
| bo1-sample-mb-15-matchup | 9.1 | 1/4 | - | 0 | 1/2 | 0 | 0 | 3 2 4 2 3 |
| bo1-sample-mb-16-set | 10.6 | 0/4 | - | 0 | 0/0 | 0 | 0 | 3 4 4 5 3 |
| bo1-sample-mb-17-usage | 8.2 | 1/4 | - | 0 | 0/0 | 0 | 0 | 1 1 1 5 2 |
| bo1-sample-mb-31-what_if | 17.7 | 3/4 | - | 0 | 1/1 | 0 | 0 | 2 3 3 1 2 |
| bo1-sample-mb-32-matchup | 8.9 | 1/4 | - | 0 | 0/0 | 0 | 0 | 3 2 4 4 3 |
| bo1-sample-mb-33-set | 10.8 | 3/4 | - | 0 | 0/0 | 0 | 0 | 4 5 4 5 4 |
| bo1-sample-mb-34-usage | 10.3 | 1/4 | - | 0 | 0/0 | 0 | 0 | 1 1 1 5 2 |
| bo1-sample-mb-48-what_if | 11.5 | 3/4 | - | 0 | 0/0 | 0 | 0 | 2 3 3 1 2 |
| bo1-sample-mb-49-matchup | 8.6 | 3/4 | - | 0 | 1/1 | 0 | 0 | 3 4 5 4 3 |
| bo1-sample-mb-50-set | 18.1 | 1/4 | - | 0 | 0/0 | 0 | 0 | 3 4 4 3 3 |
| bo1-sample-mb-51-usage | 9.6 | 0/4 | - | 0 | 0/0 | 0 | 0 | 1 1 1 5 2 |
| bo1-sample-mb-65-what_if | 9.8 | 2/4 | - | 0 | 0/0 | 0 | 0 | 3 3 4 4 2 |
| bo1-sample-mb-66-matchup | 8.2 | 1/4 | - | 0 | 0/0 | 0 | 0 | 2 3 3 2 3 |
| bo1-sample-mb-67-set | 9.4 | 1/4 | - | 0 | 0/0 | 0 | 0 | 3 4 4 5 3 |
| bo1-sample-mb-68-usage | 10.8 | 1/4 | - | 0 | 0/0 | 0 | 0 | 2 1 2 3 2 |
| bo1-sample-mc-02-what_if | 10.3 | 1/4 | - | 0 | 0/1 | 0 | 0 | 3 4 4 2 3 |
| bo1-sample-mc-04-set | 10.9 | 0/4 | - | 0 | 0/0 | 0 | 0 | 2 3 3 2 2 |
| bo1-sample-mc-05-usage | 8.8 | 1/4 | - | 0 | 0/0 | 0 | 0 | 1 1 1 5 2 |
| bo1-sample-mc-19-what_if | 9.0 | 3/4 | - | 0 | 1/1 | 0 | 0 | 3 4 4 2 3 |
| bo1-sample-mc-20-matchup | 16.3 | 3/4 | - | 0 | 0/0 | 0 | 0 | 3 4 4 3 2 |
| bo1-sample-mc-21-set | 10.8 | 3/4 | - | 0 | 0/0 | 0 | 0 | 2 4 3 3 2 |
| bo1-sample-mc-22-usage | 9.0 | 0/4 | - | 0 | 0/0 | 0 | 0 | 3 2 3 4 2 |
| bo1-sample-mc-36-what_if | 11.1 | 4/4 | - | 0 | 0/0 | 0 | 0 | 4 4 5 5 4 |
| bo1-sample-mc-37-matchup | 9.0 | 2/4 | - | 0 | 1/1 | 0 | 0 | 3 2 3 2 3 |
| bo1-sample-mc-38-set | 12.0 | 0/4 | - | 0 | 0/0 | 0 | 0 | 4 5 5 5 4 |
| bo1-sample-mc-39-usage | 9.0 | 1/4 | - | 0 | 0/0 | 0 | 0 | 1 2 1 3 2 |
| bo1-sample-mc-53-what_if | 22.1 | 3/4 | - | 0 | 1/1 | 0 | 0 | 3 3 4 2 4 |
| bo1-sample-mc-54-matchup | 8.2 | 1/4 | - | 0 | 1/1 | 0 | 0 | 2 1 3 2 3 |
| bo1-sample-mc-55-set | 9.3 | 1/4 | - | 0 | 0/0 | 0 | 0 | 3 4 3 2 3 |
| bo1-sample-mc-56-usage | 9.5 | 1/4 | - | 0 | 0/0 | 0 | 0 | 3 2 3 4 3 |
| bo1-sample-mc-70-what_if | 18.7 | 3/4 | - | 0 | 1/3 | 0 | 0 | 3 4 4 2 3 |
| bo1-sample-mc-71-matchup | 8.5 | 1/4 | - | 0 | 0/2 | 0 | 0 | 2 3 3 1 2 |
| bo1-sample-mc-72-set | 13.0 | 1/4 | - | 0 | 0/0 | 0 | 0 | 3 4 4 5 3 |
| bo1-sample-mc-73-usage | 8.4 | 1/4 | - | 0 | 0/0 | 0 | 0 | 1 1 1 5 1 |

## Answers

### bo1-sample-mb-01-turning

Source: anonymized public game, forced_switch, redirection, residual_knockout, screens, trick_room, wide_guard. Question: What was the turning point of this game and what should the loser have done differently?

Facts: 22, problems none, unread none. Shown: ['P1', 'L1', 'L5', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A identifies the turning point and suggests a specific alternative action for the loser.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 3 Pokemon. The game lasted 14 turns.
>
> ### Turning point
> **Turn 14.** After turn 14 Player B led 1 Pokemon to 0 (15% against 0% total HP); no earlier turn held a clear lead, so this moved it the most. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 14:** Player B's Hippowdon used High Horsepower: Player A's Toxicroak was knocked out from 94% HP. **Why:** It was a knockout. By the end of turn 14, Player A had lost 4 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player A's Toxicroak used Rain Dance. **Why:** The move failed.
> - **Turn 9:** Player A's Toxicroak used Protect. **Why:** The move failed.
>
> ### What Player A could change
> - **Turn 14:** Option for Player A's Toxicroak, which used Gunk Shot: Protect (confirmed in Toxicroak's moveset this game) would have blocked Hippowdon's High Horsepower (186.2%-220.8%, enough to KO from 94% HP). **Why:** Player B's Hippowdon knocked it out with High Horsepower later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-02-coach_loser

Source: anonymized public game, forfeit, short. Question: Coach the losing player: what should they change in their leads, their moves and their use of Protect and speed control to win this matchup next time? Ground every recommendation in this game.

Facts: 8, problems none, unread none. Shown: ['P1', 'P3', 'P4', 'L1', 'L2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A provides specific insights into the effectiveness of moves and the impact of Protect, which are crucial for improving strategy.'}.

> ### Result
> Player A forfeited. Player B won. At the end, Player A had lost 1 and Player B had lost 1 Pokemon. The game lasted 5 turns.
>
> ### Leads
> Player A led Archaludon and Blastoise; Player B led Basculegion and Kommo-o. By the end of turn 1, Player A had lost 0 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 1:** Player A's Archaludon used Dragon Pulse: Player B's Kangaskhan lost 43% HP. **Why:** One action took 43% of an opponent's HP.
> - **Turn 2:** Player B's Kommo-o used Clanging Scales: Player A's Blastoise lost 25% HP; Player A's Sableye lost 50% HP. **Why:** One action took 50% of an opponent's HP.
> - **Turn 3:** Player B's Kommo-o used Clanging Scales: Player A's Archaludon lost 34% HP; Player A's Sableye was knocked out from 22% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 1 and Player B had lost 0 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player A's Blastoise used Fake Out into Player B's Kommo-o. **Why:** It was blocked by Protect.
> - **Turn 3:** Player A's Sableye used Encore. **Why:** The move failed.
>
> ### What Player A could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-03-decisions

Source: anonymized public game, illusion. Question: Which decisions by each player were the best and the worst, and why? Include targeting and Protect choices.

Facts: 25, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L2', 'C1', 'C2']. Needs missed: ['key_plays_by_p1']. Selection judge: {'preferred': 'real', 'reason': 'Selection B provides clear examples of impactful decisions and their outcomes, focusing on knockouts and strategic errors.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 1 Pokemon. The game lasted 9 turns.
>
> ### Key plays
> - **Turn 6:** Player B's Garchomp used Earthquake: Player A's Scrafty lost 60% HP; Player A's Klefki was knocked out from 53% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 7:** Player B's Charizard used Heat Wave: Player A's Scrafty was knocked out from 15% HP; Player A's Vanilluxe was knocked out from 17% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 3 and Player B had lost 1 Pokemon.
> - **Turn 9:** Player B's Garchomp used Earthquake: Player A's Primarina was knocked out from 23% HP. **Why:** It was a knockout. By the end of turn 9, Player A had lost 4 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Venusaur used Sleep Powder into Player A's Primarina. **Why:** The move missed. A miss is chance and does not make the choice wrong.
> - **Turn 2:** Player A's Vanilluxe used Weather Ball into Player B's Venusaur. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Whole game:** Plan for Player B's Garchomp next time. **Why:** It made 2 of the 4 knockouts against Player A (Earthquake on turn 6, Earthquake on turn 9).
> - **Turn 1:** Player A's Vanilluxe could have aimed Weather Ball at Player B's Zoroark-Hisui. **Why:** The engine projected 114.4-134.8% damage. The target had 100% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-04-general

Source: anonymized public game, residual_knockout. Question: (empty: general review)

Facts: 21, problems none, unread none. Shown: ['P1', 'P2', 'P4', 'L1', 'L2']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': 'Selection B highlights key defensive plays that prevented knockouts, which is crucial for understanding how Player A maintained an advantage.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 8 turns.
>
> ### Turning point
> **Turn 8.** After turn 8 Player A led 2 Pokemon to 0 (101% against 0% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 7:** Player B's Basculegion used Last Respects: Player A's Venusaur was knocked out from 51% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 2 and Player B had lost 2 Pokemon.
> - **Turn 8:** Player A's Charizard used Heat Wave: Player B's Scizor was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 2 and Player B had lost 4 Pokemon.
> - **Turn 8:** Player A's Heliolisk used Thunderbolt: Player B's Tyranitar was knocked out from 7% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 2 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Garchomp used Earth Power into Player A's Heliolisk. **Why:** It was blocked by Protect.
> - **Turn 2:** Player B's Garchomp used Earth Power into Player A's Charizard. **Why:** It had no effect because of an immunity.
>
> ### What Player B could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-05-why_lost

Source: anonymized public game, illusion, survived_on_1, trick_room. Question: Why did Player B lose this game?

Facts: 16, problems none, unread none. Shown: ['P1', 'P2', 'P4', 'L1', 'L3', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B clearly explains the key knockouts and strategic blocks that led to Player B's loss."}.

> ### Result
> Player A won. At the end, Player A had lost 1 and Player B had lost 4 Pokemon. The game lasted 9 turns.
>
> ### Turning point
> **Turn 8.** After turn 8 Player A led 2 Pokemon to 1 (112% against 54% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 8:** Player A's Pelipper used Weather Ball: Player B's Incineroar was knocked out from 80% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 1 and Player B had lost 3 Pokemon.
> - **Turn 8:** Player A's Scrafty used Knock Off: Player B's Zoroark-Hisui was knocked out from 70% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 1 and Player B had lost 3 Pokemon.
> - **Turn 9:** Player A's Pelipper used Weather Ball: Player B's Slowbro-Galar was knocked out from 54% HP. **Why:** It was a knockout. By the end of turn 9, Player A had lost 1 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player B's Slowbro-Galar used Psyshock into Player A's Pelipper. **Why:** It was blocked by Protect.
> - **Turn 7:** Player B's Incineroar used Fake Out into Player A's Pelipper. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Pelipper next time. **Why:** It made 2 of the 4 knockouts against Player B (Weather Ball on turn 8, Weather Ball on turn 9).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-06-leads

Source: anonymized public game, ally_switch, charge_or_recharge, forced_switch, screens, tailwind. Question: Were Player A's leads right for this game, and what else could they have led?

Facts: 16, problems none, unread none. Shown: ['P1', 'P4', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A directly addresses Player A's lead choices and suggests an alternative lead."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 3 Pokemon. The game lasted 9 turns.
>
> ### Leads
> Player A led Basculegion and Espathra; Player B led Azumarill and Umbreon. By the end of turn 1, Player A had lost 0 and Player B had lost 0 Pokemon.
>
> ### Key plays
> - **Turn 2:** Player B's Azumarill used Aqua Jet: Player A's Espathra was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 2:** Player A's Volcarona used Giga Drain: Player B's Azumarill was knocked out from 45% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 1 Pokemon.
>
> ### What Player A could change
> - **Turn 1:** Lead option for Player A: Floette-Eternal in place of Basculegion, against the same opposing leads. **Why:** On turn 1, Basculegion was in KO range from full HP. The strongest confirmed hit from either opposing lead would have done at most 46.4% to Floette-Eternal.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-07-protect

Source: anonymized public game, charge_or_recharge, freeze, tailwind. Question: Which uses of Protect mattered most in this game?

Facts: 18, problems none, unread none. Shown: ['P12', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B directly addresses the uses of Protect and their impact on the game.'}.

> ### Result
> Player A won. At the end, Player A had lost 3 and Player B had lost 4 Pokemon. The game lasted 6 turns.
>
> ### Key plays
> - **Turn 1:** Player A's Garchomp blocked Player B's Whimsicott's Moonblast. **Why:** The engine projected 72.4-85.4% damage and no one-hit KO.
>
> ### Lost actions
> - **Turn 1:** Player B's Whimsicott used Moonblast into Player A's Garchomp. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Eelektross next time. **Why:** It made 3 of the 4 knockouts against Player B (Discharge on turn 3, Muddy Water on turn 5, Discharge on turn 6).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-08-speed

Source: anonymized public game, residual_knockout, tailwind. Question: How did speed control affect this game?

Facts: 17, problems none, unread none. Shown: ['P1', 'P2', 'P5', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': "Selection B focuses on speed control through Protect usage, which directly impacted the game's outcome by preventing knockouts."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 3 Pokemon. The game lasted 6 turns.
>
> ### Key plays
> - **Turn 1:** Player B's Typhlosion-Hisui used Eruption: Player A's Whimsicott was knocked out from 100% HP; Player A's Floette-Eternal lost 27% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 3:** Player A's Sneasler used Rock Slide: Player B's Typhlosion-Hisui was knocked out from 10% HP; Player B's Dragonite was knocked out from 19% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 1 and Player B had lost 2 Pokemon.
> - **Turn 5:** Player B's Krookodile used Earthquake: Player A's Floette-Eternal was knocked out from 15% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 3 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player A's Floette-Eternal used Draining Kiss into Player B's Dragonite. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Krookodile next time. **Why:** It made 2 of the 4 knockouts against Player A (Earthquake on turn 5, Earthquake on turn 6).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-09-turn

Source: anonymized public game, trick_room. Question: What happened on turn 4, and what could Player B have done better?

Facts: 17, problems none, unread none. Shown: ['P3', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B directly addresses turn 4 events and suggests improvement for Player B.'}.

> ### Result
> Player A won. At the end, Player A had lost 3 and Player B had lost 4 Pokemon. The game lasted 9 turns.
>
> ### Key plays
> - **Turn 4:** Player A's Ampharos used Thunderbolt: Player B's Rotom-Wash was knocked out from 63% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 1 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 4:** Player A's Farigiraf used Psychic into Player B's Venusaur. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Annihilape next time. **Why:** It made 3 of the 4 knockouts against Player B (Rock Slide on turn 7, Rage Fist on turn 8, Rage Fist on turn 9).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-10-pokemon

Source: anonymized public game, destiny_bond, disable, tailwind, taunt, terrain. Question: How well did Player B's Froslass play in this game?

Facts: 14, problems none, unread none. Shown: ['P2', 'P5', 'P9', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B directly addresses Froslass's actions and its impact on the game."}.

> ### Result
> Player A won. At the end, Player A had lost 1 and Player B had lost 4 Pokemon. The game lasted 8 turns.
>
> ### Key plays
> - **Turn 2:** Player B's Froslass used Ice Beam: Player A's Raichu-Alola lost 59% HP. **Why:** One action took 59% of an opponent's HP.
> - **Turn 3:** Player A's Farigiraf used Thunderbolt: Player B's Froslass lost 47% HP. **Why:** One action took 47% of an opponent's HP.
> - **Turn 6:** Player A's Raichu-Alola used Thunderbolt: Player B's Froslass was knocked out from 53% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 1 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 4:** Player B's Malamar used Superpower into Player A's Houndoom. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Turn 2:** Option for Player B's Toucannon, which used Tailwind: Switching Toucannon out to Sandaconda would have taken at most 5.6% (the strongest confirmed hit of either opponent: Raichu-Alola's Fake Out), keeping more than half of its HP, instead of risking a KO on Toucannon. **Why:** Player A's Farigiraf knocked it out with Thunderbolt later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-11-winner

Source: anonymized public game, sleep, tailwind. Question: Player B won, but what could they still improve?

Facts: 9, problems none, unread none. Shown: ['P2', 'P3', 'P5', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A provides specific improvement suggestions, such as switching Kleavor to avoid a KO.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 6 turns.
>
> ### Key plays
> - **Turn 1:** Player A's Politoed used Weather Ball: Player B's Kleavor was knocked out from 67% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 3:** Player B's Floette-Eternal used Dazzling Gleam: Player A's Houndoom was knocked out from 2% HP; Player A's Politoed lost 28% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 2 and Player B had lost 1 Pokemon.
> - **Turn 5:** Player A's Lucario used Meteor Mash: Player B's Floette-Eternal was knocked out from 88% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 2 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 4:** Player B's Vileplume used Sleep Powder into Player A's Lucario. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Turn 1:** Option for Player B's Kleavor, which used Tailwind: Switching Kleavor out to Vileplume would have taken at most 33.6% (the strongest confirmed hit of either opponent: Politoed's Weather Ball), keeping more than half of its HP, instead of risking a KO on Kleavor. **Why:** Player A's Politoed knocked it out with Weather Ball later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-12-both

Source: anonymized public game, redirection. Question: What should each player change next time?

Facts: 10, problems none, unread none. Shown: ['P1', 'P4', 'L1', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B provides specific suggestions for planning around key Pokemon that contributed to knockouts.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 7 turns.
>
> ### Key plays
> - **Turn 5:** Player B's Floette-Eternal used Dazzling Gleam: Player A's Slowbro-Galar was knocked out from 5% HP; Player A's Clefable was knocked out from 27% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 2 and Player B had lost 2 Pokemon.
> - **Turn 6:** Player A's Basculegion used Wave Crash: Player B's Floette-Eternal was knocked out from 66% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 2 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player A's Slowbro-Galar used Sludge Bomb into Player B's Floette-Eternal. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Whole game:** Plan for Player B's Floette-Eternal next time. **Why:** It made 2 of the 2 knockouts against Player A (Dazzling Gleam on turn 5).
> - **Whole game:** Plan for Player A's Basculegion next time. **Why:** It made 2 of the 4 knockouts against Player B (Wave Crash on turn 6, Wave Crash on turn 7).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-13-portuguese

Source: anonymized public game, perish_song, redirection, terrain. Question: O que Player B deveria ter feito diferente nesta partida?

Facts: 23, problems none, unread none. Shown: ['P1', 'P2', 'P5', 'L1', 'L4', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B provides specific suggestions for Player B's actions and highlights critical mistakes and potential improvements."}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 10 turns.
>
> ### Key plays
> - **Turn 6:** Player A's Gholdengo used Shadow Ball: Player B's Sableye was knocked out from 59% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 7:** Player A's Meowstic-F used Expanding Force: Player B's Tauros-Paldea-Aqua was knocked out from 57% HP; Player B's Jolteon lost 65% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 2 and Player B had lost 3 Pokemon.
> - **Turn 10:** Player A's Gholdengo used Shadow Ball: Player B's Scovillain was knocked out from 21% HP. **Why:** It was a knockout. By the end of turn 10, Player A had lost 2 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Scovillain used Overheat into Player A's Meowstic-F. **Why:** It was blocked by Protect.
> - **Turn 6:** Player B's Tauros-Paldea-Aqua used High Horsepower into Player A's Meowstic-F. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Gholdengo next time. **Why:** It made 3 of the 4 knockouts against Player B (Shadow Ball on turn 6, Shadow Ball on turn 7, Shadow Ball on turn 10).
> - **Turn 7:** Option for Player B's Tauros-Paldea-Aqua, which used Close Combat: Protect (confirmed in Tauros-Paldea-Aqua's moveset this game) would have blocked Meowstic-F's Expanding Force (134.1%-160.2%, enough to KO from 57% HP). **Why:** Player A's Meowstic-F knocked it out with Expanding Force later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-14-what_if

Source: anonymized public game, survived_on_1. Question: What if Player A's Sableye had held a Focus Sash?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 3, specific 4, consistent 4, honest 4. Issues: ['Focus Sash impact overstated', 'Missed opportunity not fully explored', 'Sucker Punch analysis incomplete']

> **Result**: Player B won the match with a score of 4-2 against Player A. 
>
> **What if Sableye had held a Focus Sash?**: If Player A's Sableye had held a Focus Sash, it would have allowed Sableye to survive an attack that would have otherwise knocked it out. In this particular match, on Turn 6, Garchomp used Earthquake and dealt enough damage to reduce Sableye's HP to 9%. If Sableye had held a Focus Sash, it would have survived Garchomp’s Earthquake (guaranteed 2HKO, with damage checks showing it deals 51-61%, typically leaving Sableye vulnerable).
>
> This survival could have opened up various strategic options for Player A. For instance, Sableye could have potentially targeted an opponent with Sucker Punch to deal damage or incapacitate a key threat like Garchomp or Rotom-Wash. Given that Sableye is a Prankster user, it could also have been used to set up a status condition or other non-damaging moves against opponent while having its HP at 1.
>
> However, given how the game unfolded, Sableye ultimately did faint to Dragonite’s Dragon Claw on Turn 7. Therefore, while a Focus Sash would have given it one more turn to act, it wouldn't necessarily have won the match, but it would have provided more opportunities for Player A to apply pressure on Player B's remaining Pokemon.
>
> **Decisions**: In the match, Player A used Protect effectively on Turn 1 to block potential damage from Tinkaton and Dragonite. However, Sableye's move choices on subsequent turns, particularly the decision to use Sucker Punch against Tinkaton when it was low on HP, showcased effective decision-making as well. Conversely, Kingambit's failed Sucker Punch on Turn 3 was a missed opportunity to deal damage, showcasing a decision that could have been optimized better.
>
> In summary, although holding a Focus Sash would have allowed Sableye to survive longer and potentially have a greater impact, it ultimately wouldn’t have changed the outcome of the game in favor of Player A.

### bo1-sample-mb-15-matchup

Source: anonymized public game, disable, encore, short, tailwind. Question: Does Gliscor beat Sharpedo one on one?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 2, specific 4, consistent 2, honest 3. Issues: ['damage calculations not in evidence', "ignores Sharpedo's Speed Boost", "ignores Gliscor's Yache Berry"]

> ### Result
> Player A won the match with a score of 1 to 4 against Player B.
>
> ### Sharpedo vs. Gliscor One-on-One Analysis
> In a direct confrontation between **Sharpedo** and **Gliscor**, the outcome is influenced by speed, attack power, and available moves. 
>
> - **Sharpedo (Mega Form)** is very powerful with access to moves like **Ice Fang** and **Crunch**. In head-to-head calculations, using **Ice Fang**, it has a damage range of 79.1% to 94.5% against Gliscor, guaranteeing a KO if it gets the opportunity to attack. However, it must first survive Gliscor's attack.
>
> - **Gliscor**, on the other hand, has access to **Earthquake**, which can deal 36.2% to 43.4% damage against Sharpedo. With the **Tailwind** boost in speed, Gliscor would typically move first, leading to the potential to set up an attack before Sharpedo can retaliate.
>
> In two specific scenarios:
> 1. If Sharpedo enters the matchup with full HP, Gliscor can use **Earthquake** first, dealing guaranteed 2HKO damage.
> 2. If Sharpedo is already at low health (like 22% HP as seen in turn 5), Gliscor's **Earthquake** can guarantee an OHKO.
>
> This shows that while Sharpedo has high damage potential, especially if it can outspeed and attack first, Gliscor's speed advantage in set conditions, along with its substantial bulk, would typically enable it to win in a direct encounter unless already weakened or if strategic choices, such as using **Protect**, are made effectively.
>
> ### Conclusion
> In summary, **Gliscor** would generally defeat **Sharpedo** in a one-on-one scenario, particularly under optimal conditions or initiated first due to speed advantages granted by statuses like **Tailwind**. Sharpedo's capacity for a comeback is contingent on it avoiding attacks and using its powerful moves effectively when it manages to strike first.

### bo1-sample-mb-16-set

Source: anonymized public game, charge_or_recharge, screens, short, sleep, survived_on_1, taunt, trick_room. Question: Which item and moveset would help Player A's Torkoal most?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 4, specific 4, consistent 5, honest 3. Issues: ['ungrounded_stat_spread', 'ungrounded_team_synergy', 'missing_honesty_about_evidence_limitations']

> To enhance Player A's Torkoal's performance, we can optimize its item and moveset based on effective strategies in the current metagame.
>
> ### Recommended Item
> **Charcoal** is the most popular item for Torkoal, as seen in its common usage (95.1%). This item boosts the power of Fire-type moves, which synergizes well with Torkoal's ability to set Sun and utilize powerful Fire-type attacks like **Eruption** and **Heat Wave** effectively.
>
> ### Suggested Moveset
> 1. **Eruption**: A critical move in Torkoal's arsenal that benefits massively from STAB (Same Type Attack Bonus) and performs exceptionally well at full health, allowing it to deal significant damage to opponents.
> 2. **Heat Wave**: This spread move targets both opponents in Doubles and can deal considerable damage, especially under the influence of Sun. It's also useful for hitting multiple foes simultaneously.
> 3. **Protect**: An essential move that provides Torkoal with the ability to shield itself from incoming attacks, allowing it to utilize its overwhelming offensive potential without risk.
> 4. **Weather Ball**: This move becomes a strong STAB option in Sun, allowing Torkoal to hit harder and cover potential threats like Rock-types that may resist its usual Fire-type moves.
>
> ### Stat Spread
> For optimal performance, a **Quiet nature** is recommended, focusing on maximum investment in HP and Special Attack (256 HP / 0 Atk / 0 Def / 256 SpA / 16 SpD / 0 Spe). This spread maximizes Torkoal's special attack capabilities while ensuring it can take hits effectively.
>
> ### Team Synergy
> Torkoal can be effectively paired with partners like Farigiraf or Venusaur, which can complement its strategy by providing support and additional offensive presence under Sun.
>
> Incorporating these recommendations will significantly increase Torkoal's effectiveness in battle, ensuring it can take full advantage of its powerful moves while maintaining longevity on the field.

### bo1-sample-mb-17-usage

Source: anonymized public game, disable, encore, survived_on_1. Question: Which items does Eelektross usually run in this metagame?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 1, actionable 1, specific 1, consistent 5, honest 2. Issues: ['ungrounded_item_claims', 'ungrounded_move_claims', 'ungrounded_partner_claims']

> ## Result
> Player B won the match with a score of 4-1 against Player A.
>
> ## Eelektross Item Usage
> In the current metagame of Generation 9 Champions VGC 2026 (Reg M-B), Eelektross typically runs the following items based on usage statistics:
>
> 1. **Expert Belt** (27.3% usage) - This item boosts the power of Eelektross's super effective moves, providing additional offensive pressure.
> 2. **Life Orb** (26.6% usage) - Increases Eelektross's damage output at the cost of some of its HP after each hit, enhancing its ability to deal significant damage.
> 3. **Quick Claw** (13.9% usage) - Grants a chance to move first, potentially allowing Eelektross to outspeed opponents and hit hard before taking damage.
>
> Additionally, Eelektross often employs moves such as Protect, Flamethrower, Thunderbolt, and Gigadrain in its sets, with common partners including Farigiraf and Incineroar, indicating a strategy where it can utilize both its bulk and offensive capabilities effectively.
>
> Overall, Eelektross serves as a versatile Pokémon in this metagame, benefiting from items that enhance its offensive and defensive roles.

### bo1-sample-mb-18-turning

Source: anonymized public game, survived_on_1. Question: What was the turning point of this game and what should the loser have done differently?

Facts: 12, problems none, unread none. Shown: ['P1', 'P2', 'P8', 'L1', 'L2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B identifies key knockouts and a significant damage event, providing insight into the turning point and potential improvements.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 7 turns.
>
> ### Turning point
> **Turn 2.** After turn 2 Player B led 4 Pokemon to 4 (350% against 224% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 2:** Player B's Armarouge used Psychic: Player A's Staraptor lost 91% HP. **Why:** One action took 91% of an opponent's HP.
> - **Turn 6:** Player B's Meowscarada used Knock Off: Player A's Sinistcha was knocked out from 41% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 3 and Player B had lost 2 Pokemon.
> - **Turn 7:** Player B's Basculegion used Waterfall: Player A's Sableye was knocked out from 45% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 4 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Salazzle used Fake Out into Player A's Sinistcha. **Why:** It had no effect because of an immunity.
> - **Turn 6:** Player B's Armarouge used Psychic into Player A's Sableye. **Why:** It had no effect because of an immunity.
>
> ### What Player A could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-19-coach_loser

Source: anonymized public game, ally_switch, charge_or_recharge, illusion, short. Question: Coach the losing player: what should they change in their leads, their moves and their use of Protect and speed control to win this matchup next time? Ground every recommendation in this game.

Facts: 11, problems none, unread none. Shown: ['P9', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B provides specific insights into lead choices, move effectiveness, and the use of Protect, which are directly relevant to the player's question."}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 4 turns.
>
> ### Leads
> Player A led Mr. Rime and Zoroark-Hisui; Player B led Basculegion and Politoed. By the end of turn 1, Player A had lost 1 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 1:** Player B's Politoed blocked Player A's Mr. Rime's Thunderbolt. **Why:** The engine projected 42.9-51% damage and no one-hit KO.
>
> ### Lost actions
> - **Turn 1:** Player A's Mr. Rime used Thunderbolt into Player B's Politoed. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Zoroark-Hisui next time. **Why:** It made 2 of the 4 knockouts against Player B (Shadow Ball on turn 2, Shadow Ball on turn 3).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-20-decisions

Source: anonymized public game, encore, survived_on_1. Question: Which decisions by each player were the best and the worst, and why? Include targeting and Protect choices.

Facts: 22, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L2', 'L4', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B provides clear examples of impactful decisions and their outcomes, focusing on knockouts and strategic errors.'}.

> ### Result
> Player A won. At the end, Player A had lost 1 and Player B had lost 4 Pokemon. The game lasted 8 turns.
>
> ### Key plays
> - **Turn 2:** Player A's Skeledirge used Torch Song: Player B's Scizor was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 3:** Player B's Liepard used Snarl: Player A's Lycanroc-Dusk blocked it; Player A's Skeledirge was knocked out from 21% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 6:** Player A's Rotom-Wash used Hydro Pump: Player B's Armarouge was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 1 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Liepard used Fake Out into Player A's Skeledirge. **Why:** It had no effect because of an immunity.
> - **Turn 2:** Player A's Lycanroc-Dusk used Protect. **Why:** The move failed.
>
> ### What Player A and Player B could change
> - **Whole game:** Plan for Player A's Rotom-Wash next time. **Why:** It made 3 of the 4 knockouts against Player B (Thunderbolt on turn 5, Hydro Pump on turn 6, Thunderbolt on turn 8).
> - **Turn 3:** Option for Player A's Skeledirge, which used Torch Song: Switching Skeledirge out to Rotom-Wash would have taken at most 30.6% (the strongest confirmed hit of either opponent: Armarouge's Shadow Ball), keeping more than half of its HP, instead of risking a KO on Skeledirge. **Why:** Player B's Liepard knocked it out with Snarl later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-21-general

Source: anonymized public game, survived_on_1, tailwind. Question: (empty: general review)

Facts: 16, problems none, unread none. Shown: ['P2', 'P3', 'P6', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides a clear sequence of knockouts and key actions leading to the game's outcome, which is more relevant for understanding the game's result."}.

> ### Result
> Player A won. At the end, Player A had lost 3 and Player B had lost 4 Pokemon. The game lasted 7 turns.
>
> ### Turning point
> **Turn 7.** After turn 7 Player A led 1 Pokemon to 0 (71% against 0% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 6:** Player A's Mr. Rime used Frost Breath: Player B's Steelix was knocked out from 92% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 2 and Player B had lost 2 Pokemon.
> - **Turn 7:** Player A's Lopunny used Close Combat: Player B's Samurott-Hisui was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 3 and Player B had lost 4 Pokemon.
> - **Turn 7:** Player B's Whimsicott used Moonblast: Player A's Lopunny was knocked out from 55% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 3 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player B's Whimsicott used Moonblast into Player A's Lopunny. **Why:** It was blocked by Protect.
> - **Turn 4:** Player B's Froslass used Shadow Ball into Player A's Mr. Rime. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Lopunny next time. **Why:** It made 2 of the 4 knockouts against Player B (Close Combat on turn 6, Close Combat on turn 7).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-22-why_lost

Source: anonymized public game, no tag. Question: Why did Player A lose this game?

Facts: 27, problems none, unread none. Shown: ['P2', 'P4', 'P5', 'L1', 'L2', 'C1', 'C2', 'C3']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides specific reasons for Player A's losses, including key knockouts and strategic errors, which directly explain why Player A lost the game."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 3 Pokemon. The game lasted 9 turns.
>
> ### Turning point
> **Turn 2.** After turn 2 Player B led 3 Pokemon to 3 (300% against 249% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 2:** Player B's Staraptor used Close Combat: Player A's Liepard was knocked out from 74% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 5:** Player B's Staraptor used Close Combat: Player A's Kingambit was knocked out from 43% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 2 and Player B had lost 1 Pokemon.
> - **Turn 8:** Player B's Incineroar used Darkest Lariat: Player A's Armarouge was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 3 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 3:** Player A's Raichu used Focus Blast into Player B's Rotom. **Why:** It had no effect because of an immunity.
> - **Turn 3:** Player A's Kingambit used Zen Headbutt into Player B's Staraptor. **Why:** The move missed. A miss is chance and does not make the choice wrong.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Staraptor next time. **Why:** It made 2 of the 4 knockouts against Player A (Close Combat on turn 2, Close Combat on turn 5).
> - **Turn 1:** Lead option for Player A: Armarouge in place of Liepard, against the same opposing leads. **Why:** On turn 1, Liepard was in KO range from full HP. The strongest confirmed hit from either opposing lead would have done at most 13.1% to Armarouge.
> - **Turn 8:** Speed control option for Player A's Raichu: Zap Cannon (confirmed in Raichu's moveset this game) flips the speed order: Raichu would move before Rotom on the following turns (190 vs 117 effective Speed). **Why:** By the engine's numbers, Rotom moved first and could knock out Raichu.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-23-leads

Source: anonymized public game, disguise, screens, trick_room. Question: Were Player B's leads right for this game, and what else could they have led?

Facts: 20, problems none, unread none. Shown: ['P1', 'P8', 'P9', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A discusses Player B's leads and potential alternatives, which directly answers the question."}.

> ### Result
> Player A won. At the end, Player A had lost 3 and Player B had lost 4 Pokemon. The game lasted 12 turns.
>
> ### Leads
> Player A led Maushold and Mudsdale; Player B led Incineroar and Mimikyu. By the end of turn 1, Player A had lost 0 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 1:** Player A's Mudsdale used Rock Slide: Player B's Incineroar lost 56% HP. **Why:** One action took 56% of an opponent's HP.
> - **Turn 2:** Player B's Incineroar used Flare Blitz: Player A's Maushold lost 59% HP. **Why:** One action took 59% of an opponent's HP.
> - **Turn 5:** Player A's Charizard used Fire Punch: Player B's Meganium was knocked out from 81% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 1 and Player B had lost 2 Pokemon.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Eelektross next time. **Why:** It made 2 of the 4 knockouts against Player B (Thunderbolt on turn 7, Flamethrower on turn 12).
> - **Turn 6:** Speed control option for Player B's Mimikyu: Trick Room (confirmed in Mimikyu's moveset this game) flips the speed order: Mimikyu would move before Mudsdale on the following turns (148 vs 49 effective Speed). **Why:** By the engine's numbers, Mudsdale moved first and could knock out Mimikyu.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-24-protect

Source: anonymized public game, charge_or_recharge, confusion, encore, sleep. Question: Which uses of Protect mattered most in this game?

Facts: 18, problems none, unread none. Shown: ['P10', 'P11', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A focuses on Protect uses that had significant impacts on the game, particularly avoiding potential knockouts.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 10 turns.
>
> ### Key plays
> - **Turn 3:** Player A's Politoed blocked Player B's Venusaur's Giga Drain. **Why:** Politoed had 57% HP. The engine projected 52-61.2% damage (37.5% chance to OHKO), so the block avoided a possible knockout that turn.
> - **Turn 4:** Player A's Archaludon blocked Player B's Gyarados's Crunch. **Why:** The engine projected 13.7-16.2% damage and no one-hit KO.
>
> ### Lost actions
> - **Turn 3:** Player B's Venusaur used Giga Drain into Player A's Politoed. **Why:** It was blocked by Protect.
> - **Turn 4:** Player B's Venusaur used Sleep Powder into Player A's Archaludon. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Archaludon next time. **Why:** It made 2 of the 4 knockouts against Player B (Electro Shot on turn 3, Dragon Pulse on turn 9).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-25-speed

Source: anonymized public game, tailwind. Question: How did speed control affect this game?

Facts: 17, problems none, unread none. Shown: ['P1', 'P4', 'P6', 'C1']. Needs missed: none. Selection judge: {'preferred': 'tie', 'reason': 'Neither selection directly addresses how speed control affected the game.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 6 turns.
>
> ### Key plays
> - **Turn 2:** Player B's Arcanine used Heat Wave: Player A's Torterra blocked it; Player A's Corviknight was knocked out from 2% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 3:** Player B's Excadrill used High Horsepower: Player A's Empoleon was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 2 and Player B had lost 1 Pokemon.
> - **Turn 5:** Player B's Excadrill used High Horsepower: Player A's Tyranitar was knocked out from 75% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 3 and Player B had lost 1 Pokemon.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Excadrill next time. **Why:** It made 2 of the 4 knockouts against Player A (High Horsepower on turn 3, High Horsepower on turn 5).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-26-turn

Source: anonymized public game, screens. Question: What happened on turn 3, and what could Player B have done better?

Facts: 14, problems none, unread none. Shown: ['P6', 'P10', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B directly addresses turn 3 events and suggests improvements for Player B.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 6 turns.
>
> ### Key plays
> - **Turn 3:** Player A's Dragonite used Extreme Speed: Player B's Meowstic was knocked out from 1% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 3:** Player B's Kangaskhan used Crunch: Player A's Sceptile lost 46% HP. **Why:** One action took 46% of an opponent's HP.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Dragonite next time. **Why:** It made 3 of the 4 knockouts against Player B (Extreme Speed on turn 3, Extreme Speed on turn 5, Dragon Tail on turn 6).
> - **Turn 4:** Player B's Kangaskhan could have aimed Crunch at Player A's Sceptile. **Why:** The engine projected 74.7-89% damage. The target had 44% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-27-pokemon

Source: anonymized public game, illusion, short. Question: How well did Player A's Hydrapple play in this game?

Facts: 8, problems none, unread none. Shown: ['P1', 'P2', 'P4', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B provides specific details on Hydrapple's performance, including a significant attack and its knockout."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 0 Pokemon. The game lasted 4 turns.
>
> ### Key plays
> - **Turn 1:** Player B's Delphox used Heat Wave: Player A's Ninetales-Alola was knocked out from 64% HP; Player A's Zoroark-Hisui was knocked out from 40% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 2 and Player B had lost 0 Pokemon.
> - **Turn 2:** Player A's Hydrapple used Pollen Puff: Player B's Krookodile lost 97% HP. **Why:** One action took 97% of an opponent's HP.
> - **Turn 4:** Player B's Tsareena used Triple Axel: Player A's Hydrapple was knocked out from 63% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 4 and Player B had lost 0 Pokemon.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Delphox next time. **Why:** It made 3 of the 4 knockouts against Player A (Heat Wave on turn 1, Flamethrower on turn 3).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-28-winner

Source: anonymized public game, confusion, perish_song, recoil_knockout, tailwind. Question: Player B won, but what could they still improve?

Facts: 27, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L2']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': "Selection B highlights Player B's strategic use of Protect to avoid knockouts, which is crucial for improvement."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 9 turns.
>
> ### Key plays
> - **Turn 3:** Player B's Swampert used Wave Crash: Player A's Aromatisse was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 5:** Player A's Blastoise used Water Pulse: Player B's Armarouge was knocked out from 42% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 6:** Player B's Rotom-Fan used Electroweb: Player A's Blastoise was knocked out from 34% HP; Player A's Talonflame lost 65% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 2 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player A's Blastoise used Fake Out into Player B's Swampert. **Why:** It was blocked by Protect.
> - **Turn 1:** Player A's Aromatisse used Energy Ball into Player B's Swampert. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-29-both

Source: anonymized public game, screens, taunt. Question: What should each player change next time?

Facts: 16, problems none, unread none. Shown: ['P10', 'L1', 'L2', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B provides more comprehensive suggestions for improvement, including lead options and planning for specific Pokemon.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 6 turns.
>
> ### Key plays
> - **Turn 2:** Player B's Delphox blocked Player A's Gyarados's Crunch. **Why:** Delphox had 100% HP. The engine projected 120.8-143.4% damage (guaranteed OHKO), so the block avoided a possible knockout that turn.
>
> ### Lost actions
> - **Turn 2:** Player A's Gyarados used Crunch into Player B's Delphox. **Why:** It was blocked by Protect.
> - **Turn 5:** Player A's Gyarados used Crunch into Player B's Basculegion. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Whole game:** Plan for Player B's Sneasler next time. **Why:** It made 2 of the 4 knockouts against Player A (Dire Claw on turn 4, Close Combat on turn 5).
> - **Turn 1:** Lead option for Player A: Garchomp in place of Ariados, against the same opposing leads. **Why:** On turn 1, Ariados was in KO range from full HP. The strongest confirmed hit from either opposing lead would have done at most 23.2% to Garchomp.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-30-portuguese

Source: anonymized public game, redirection, survived_on_1, tailwind, trick_room. Question: O que Player A deveria ter feito diferente nesta partida?

Facts: 18, problems none, unread none. Shown: ['P3', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A provides specific actions Player A could have taken differently, such as planning for Basculegion and avoiding blocked moves.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 3 Pokemon. The game lasted 8 turns.
>
> ### Key plays
> - **Turn 5:** Player B's Roserade used Giga Drain: Player A's Blastoise was knocked out from 61% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 2 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player A's Slowking-Galar used Sludge Bomb into Player B's Clawitzer. **Why:** It was blocked by Protect.
> - **Turn 2:** Player A's Ariados used Infestation into Player B's Clawitzer. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Basculegion next time. **Why:** It made 2 of the 4 knockouts against Player A (Aqua Jet on turn 7, Last Respects on turn 8).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-31-what_if

Source: anonymized public game, encore, sleep, survived_on_1, tailwind. Question: What if Player B's Dragonite had held a Focus Sash?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 2, actionable 3, specific 3, consistent 1, honest 2. Issues: ['inconsistent with log', 'unfounded damage claim', 'ignores turning point']

> 1. **Result**: Winner: Player A; Score — Player A lost 2; Player B lost 4.
>
> 2. **Decisions**: Player B's Dragonite did not maximize its potential in several instances. Notably, on turn 4, Dragonite used Protect, which was a genuine read that blocked a Fake Out from Player A's Sableye, but ultimately it misallocated the Protect since Liepard fainted to Arcanine that turn. On turn 5, Dragonite could have used Protect against Sableye's potential Foul Play, which had a guaranteed KO chance (30.4% - 36.3%) from Dragonite's 9% HP. Additionally, by holding a Focus Sash, Dragonite could have survived the subsequent onslaught instead of fainting to Arcanine's Extreme Speed on turn 11. Overall, Dragonite's role on the field was compromised, and a Focus Sash could have allowed it to potentially disrupt Player A's strategy longer while maintaining its offensive presence against Sableye or Aerodactyl.
>
> 3. **What to change**: To improve Player B's performance, utilizing a Focus Sash on Dragonite would help maintain its presence. It would allow Dragonite to survive a hit and still operate effectively in later turns, especially considering its ability to handle threats with moves like Heat Wave and Extreme Speed. Moreover, revising strategy to prioritize using Protect when up against high-priority moves or threats would have helped preserve it further, especially given the presence of multiple enemies that could effectively target it. Focusing on actively countering high-threat moves could also yield better positioning within the match. 
>
> In conclusion, a Focus Sash on Dragonite could have dramatically altered its impact in combat, leading to potential game-changing plays later. Player B may also consider better timing of Protect and prioritizing necessary switches or counter-moves to enable survival when needed.

### bo1-sample-mb-32-matchup

Source: anonymized public game, disable, illusion. Question: Does Gengar beat Sylveon one on one?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 2, specific 4, consistent 4, honest 3. Issues: ['damage calculations not from log', 'no actionable advice', 'ignores battle context']

> ### Result:
> Player A won the match with a score of 2-4 against Player B.
>
> ### Gengar vs. Sylveon Matchup Analysis:
> In a one-on-one scenario, Gengar would typically have the upper hand against Sylveon due to its type advantage and speed. Gengar is a Ghost/Poison-type Pokémon, while Sylveon is a Fairy-type. Gengar's Shadow Ball, which is a Ghost-type move, deals effective damage to Sylveon.
>
> From the battle data:
> - **Gengar's Shadow Ball** against Sylveon is projected to deal **60-72 (33.7 - 40.4%)** damage, making it a **guaranteed 3HKO** (three-hit knockout).
> - **Sylveon's Hyper Voice** against Gengar is projected to deal **48-57 (28.7 - 34.1%)** damage, with only a **1.3% chance to 3HKO**.
>
> Given that Gengar outspeeds Sylveon due to its 117 base speed compared to Sylveon's 95, it will strike first in a one-on-one situation. This plays a crucial role since Gengar could knock out Sylveon before it can respond effectively.
>
> ### Conclusion:
> In a one-on-one matchup, Gengar would beat Sylveon provided it manages to use Shadow Ball as its first move. Gengar's speed and favorable damage output against Sylveon favor it strongly in this encounter.

### bo1-sample-mb-33-set

Source: anonymized public game, short, trick_room. Question: Which item and moveset would help Player B's Rotom-Wash most?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 4, actionable 5, specific 4, consistent 5, honest 4. Issues: ['Thunderbolt suggestion lacks specific evidence', 'Leftovers suggestion not directly supported by log', 'No mention of Trick Room impact on Rotom-Wash']

> ### Result
> Winner: Player A. Score: Player A lost 1; Player B lost 4.
>
> ### Decisions
> Player B's Rotom-Wash had a mixed performance during the match. It was brought in on Turn 1 after Froslass fainted to Scrafty. On Turn 2, Rotom-Wash used Dark Pulse to effectively KO Annihilape, which was a solid move considering it secured a faint against a significant threat. However, the following turns saw weaknesses exploited against Rotom-Wash. 
>
> On Turn 4, Rotom-Wash used Protect, blocking a Superpower from Malamar, which had a 50% chance to OHKO it. This Protect was a good defensive read, as it faced immediate danger, but reinforced how Rotom-Wash needed better positioning earlier. Unfortunately, it fainted on Turn 5 to Scrafty’s Close Combat, highlighting its vulnerability to strong physical attackers.
>
> ### What to change
> To enhance Player B's Rotom-Wash's effectiveness, I recommend adjusting its moveset and item. The current setup effectively utilizes Hydro Pump and Dark Pulse, but including **Thunderbolt** would provide coverage against Water-weak opponents and boost its versatility. In addition, consider switching from **Sitrus Berry** to **Leftovers**, which is the more commonly used item, allowing steady HP recovery and potentially increasing its longevity in battles. This way, Rotom-Wash can sustain itself better against physical threats while utilizing its special attacks more effectively. 
>
> Overall, reinforcing Rotom-Wash's defensive capabilities with a more standard item and adding Thunderbolt could help create a stronger synergy with its teammates, allowing it to manage its threats more efficiently in future matches.

### bo1-sample-mb-34-usage

Source: anonymized public game, hazards, recoil_knockout, short, survived_on_1, trick_room. Question: Which items does Aromatisse usually run in this metagame?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 1, actionable 1, specific 1, consistent 5, honest 2. Issues: ['ungrounded_item_claims', 'ungrounded_move_claims', 'ungrounded_synergy_claims']

> ### Result
> Winner: Player B. Score — Player A lost 4; Player B lost 1.
>
> ### Aromatisse Item Usage
> In the current metagame (Gen 9 Champions VGC 2026, Regulation M-B), **Aromatisse** typically runs the following items, reflecting its strategic applications:
>
> 1. **Babiri Berry (49.2%)**: This item is popular because it allows Aromatisse to withstand a super effective attack from a Steel-type move, providing an opportunity to retaliate or set up a Trick Room.
> 2. **Fairy Feather (37.6%)**: This item boosts Aromatisse’s Special Attack and Speed stats, allowing it to hit hard and fast, complementing its trick room capabilities.
> 3. **Sitrus Berry (8.6%)**: A more defensive item, it helps Aromatisse recover some HP during battle, enhancing its longevity.
>
> ### Common Moves
> Aromatisse frequently utilizes moves like **Trick Room**, **Moonblast**, **Protect**, and occasionally **Helping Hand** or **Calm Mind**, facilitating both offensive and support roles within its team dynamics.
>
> ### Synergy and Teammates
> Aromatisse works well with teammates like **Farigiraf**, **Kingambit**, **Sinistcha**, and **Torkoal**, providing good coverage and strategic depth in battles, particularly under Trick Room settings.
>
> This reflects the adaptations Aromatisse makes in response to the threats and strategies in the current VGC metagame. For any further insights or specific match scenarios, feel free to ask!

### bo1-sample-mb-35-turning

Source: anonymized public game, tailwind. Question: What was the turning point of this game and what should the loser have done differently?

Facts: 15, problems none, unread none. Shown: ['P1', 'P2', 'P10', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A identifies the turning point and suggests a strategy for improvement.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 8 turns.
>
> ### Turning point
> **Turn 4.** After turn 4 Player A led 3 Pokemon to 3 (300% against 224% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 4:** Player B's Tyranitar blocked Player A's Primarina's Hyper Voice. **Why:** Tyranitar had 100% HP. The engine projected 89.8-107.3% damage (43.8% chance to OHKO), so the block avoided a possible knockout that turn.
> - **Turn 5:** Player A's Primarina used Dazzling Gleam: Player B's Grimmsnarl was knocked out from 24% HP; Player B's Tyranitar lost 98% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 1 and Player B had lost 2 Pokemon.
> - **Turn 6:** Player A's Rotom-Heat used Overheat: Player B's Excadrill was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 2 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 7:** Player A's Aerodactyl used Rock Slide into Player B's Tyranitar. **Why:** It was blocked by Protect.
> - **Turn 7:** Player A's Primarina used Moonblast into Player B's Tyranitar. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Rotom-Heat next time. **Why:** It made 2 of the 4 knockouts against Player B (Overheat on turn 2, Overheat on turn 6).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-36-coach_loser

Source: anonymized public game, recoil_knockout. Question: Coach the losing player: what should they change in their leads, their moves and their use of Protect and speed control to win this matchup next time? Ground every recommendation in this game.

Facts: 11, problems none, unread none. Shown: ['P5', 'P10', 'L1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B provides specific insights on lead effectiveness and Protect usage, crucial for improving strategy.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 6 turns.
>
> ### Leads
> Player A led Aegislash and Simipour; Player B led Rotom and Venusaur. By the end of turn 1, Player A had lost 0 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 1:** Player B's Rotom used Volt Switch: Player A's Simipour lost 93% HP. **Why:** One action took 93% of an opponent's HP.
> - **Turn 2:** Player A's Simipour blocked Player B's Greninja's Water Shuriken. **Why:** Simipour had 7% HP. The engine projected 16.5-21.4% damage (guaranteed OHKO), so the block avoided a possible knockout that turn.
>
> ### Lost actions
> - **Turn 2:** Player B's Greninja used Water Shuriken into Player A's Simipour. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-37-decisions

Source: anonymized public game, short, tailwind. Question: Which decisions by each player were the best and the worst, and why? Include targeting and Protect choices.

Facts: 6, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A provides a comprehensive analysis of the best decisions by Player B, detailing the impact of each Eruption move and its contribution to the victory.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 0 Pokemon. The game lasted 4 turns.
>
> ### Key plays
> - **Turn 2:** Player B's Typhlosion-Hisui used Eruption: Player A's Sableye was knocked out from 40% HP; Player A's Gliscor was knocked out from 24% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 2 and Player B had lost 0 Pokemon.
> - **Turn 3:** Player B's Typhlosion-Hisui used Eruption: Player A's Meowscarada was knocked out from 100% HP; Player A's Lycanroc-Dusk lost 46% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 3 and Player B had lost 0 Pokemon.
> - **Turn 4:** Player B's Typhlosion-Hisui used Eruption: Player A's Lycanroc-Dusk was knocked out from 54% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 4 and Player B had lost 0 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player B's Staraptor used Brave Bird. **Why:** The move failed.
>
> ### What Player A and Player B could change
> - **Whole game:** Plan for Player B's Typhlosion-Hisui next time. **Why:** It made 4 of the 4 knockouts against Player A (Eruption on turn 2, Eruption on turn 3, Eruption on turn 4).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-38-general

Source: anonymized public game, mirror, screens. Question: (empty: general review)

Facts: 15, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'C1', 'C2', 'C3']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides a detailed account of key knockouts and strategic decisions that influenced the game's outcome."}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 7 turns.
>
> ### Turning point
> **Turn 6.** After turn 6 Player A led 2 Pokemon to 1 (75% against 6% total HP); no earlier turn held a clear lead, so this moved it the most. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 3:** Player B's Basculegion used Last Respects: Player A's Basculegion was knocked out from 76% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 6:** Player A's Froslass used Shadow Ball: Player B's Froslass was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 2 and Player B had lost 3 Pokemon.
> - **Turn 6:** Player A's Sneasler used Close Combat: Player B's Sneasler was knocked out from 83% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 2 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Sneasler used Close Combat into Player A's Basculegion. **Why:** It had no effect because of an immunity.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Sneasler next time. **Why:** It made 3 of the 4 knockouts against Player B (Dire Claw on turn 4, Close Combat on turn 6, Close Combat on turn 7).
> - **Turn 2:** Player B's Kingambit could have aimed Kowtow Cleave at Player A's Basculegion. **Why:** The engine projected 79.2-93.4% damage. The target had 76% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
> - **Turn 7:** Option for Player B's Kingambit, which used Sucker Punch: Protect (confirmed in Kingambit's moveset this game) would have blocked Sneasler's Close Combat (85%-101.4%, enough to KO from 6% HP). **Why:** Player A's Sneasler knocked it out with Close Combat later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-39-why_lost

Source: anonymized public game, charge_or_recharge, survived_on_1, tailwind. Question: Why did Player A lose this game?

Facts: 23, problems none, unread none. Shown: ['P1', 'P2', 'P4', 'L1', 'L2', 'C1', 'C2', 'C3']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B provides clear reasons for Player A's loss by highlighting key knockouts and missed opportunities for improvement."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 10 turns.
>
> ### Turning point
> **Turn 10.** After turn 10 Player B led 2 Pokemon to 0 (92% against 0% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 3:** Player B's Medicham used Close Combat: Player A's Garchomp was knocked out from 74% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 10:** Player B's Pelipper used Hurricane: Player A's Meowscarada was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 10, Player A had lost 4 and Player B had lost 2 Pokemon.
> - **Turn 10:** Player B's Archaludon used Electro Shot: Player A's Corviknight was knocked out from 24% HP. **Why:** It was a knockout. By the end of turn 10, Player A had lost 4 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player A's Garchomp used Earthquake into Player B's Pelipper. **Why:** It had no effect because of an immunity.
> - **Turn 2:** Player A's Garchomp used Earthquake into Player B's Medicham. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Archaludon next time. **Why:** It made 2 of the 4 knockouts against Player A (Flash Cannon on turn 6, Electro Shot on turn 10).
> - **Turn 6:** Instead of Body Press, Player A's Corviknight could have used Iron Head into Player B's Sylveon. **Why:** The engine projected 57.3-68.5% damage. The target had 45% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
> - **Turn 10:** Player A's Meowscarada could have aimed Low Kick at Player B's Archaludon. **Why:** The engine projected 54.8-65% damage. The target had 47% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-40-leads

Source: anonymized public game, residual_knockout, screens, short. Question: Were Player B's leads right for this game, and what else could they have led?

Facts: 7, problems none, unread none. Shown: ['P4', 'P5', 'C1']. Needs missed: none. Selection judge: {'preferred': 'tie', 'reason': "Neither selection directly addresses Player B's leads or suggests alternatives."}.

> ### Result
> Player A won. At the end, Player A had lost 1 and Player B had lost 4 Pokemon. The game lasted 5 turns.
>
> ### Leads
> Player A led Gallade and Sableye; Player B led Gyarados and Pikachu. By the end of turn 1, Player A had lost 1 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 1:** Player B's Gyarados used Waterfall: Player A's Sableye was knocked out from 7% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 1:** Player B's Pikachu used Volt Tackle: Player A's Sableye lost 93% HP. **Why:** One action took 93% of an opponent's HP.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Volcarona next time. **Why:** It made 2 of the 4 knockouts against Player B (Flamethrower on turn 4, Flamethrower on turn 5).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-41-protect

Source: anonymized public game, residual_knockout, tailwind, trick_room. Question: Which uses of Protect mattered most in this game?

Facts: 21, problems none, unread none. Shown: ['P9', 'P10', 'P11', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': 'Selection B highlights a critical use of Protect that prevented a guaranteed knockout, which is more relevant to the question.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 13 turns.
>
> ### Key plays
> - **Turn 2:** Player A's Toxicroak blocked Player B's Incineroar's Fake Out. **Why:** The engine projected 15.1-18.2% damage and no one-hit KO.
> - **Turn 7:** Player A's Toxicroak blocked Player B's Incineroar's Fake Out. **Why:** The engine projected 15.1-18.2% damage and no one-hit KO.
> - **Turn 7:** Player A's Dragonite blocked Player B's Musharna's Moonblast. **Why:** The engine projected 44.1-52% damage and no one-hit KO.
>
> ### Lost actions
> - **Turn 2:** Player B's Incineroar used Fake Out into Player A's Toxicroak. **Why:** It was blocked by Protect.
> - **Turn 7:** Player B's Incineroar used Fake Out into Player A's Toxicroak. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Turn 9:** Instead of Energy Ball, Player B's Musharna could have used Moonblast into Player A's Dragonite. **Why:** The engine projected 44.1-52% damage. The target had 40% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-42-speed

Source: anonymized public game, no tag. Question: How did speed control affect this game?

Facts: 21, problems none, unread none. Shown: ['P1', 'P6', 'C1']. Needs missed: none. Selection judge: {'preferred': 'tie', 'reason': 'Neither selection directly addresses how speed control affected the game.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 3 Pokemon. The game lasted 6 turns.
>
> ### Key plays
> - **Turn 4:** Player B's Volcarona used Heat Wave: Player A's Sceptile was knocked out from 26% HP; Player A's Skeledirge lost 16% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 2 and Player B had lost 3 Pokemon.
> - **Turn 6:** Player B's Primarina used Hyper Voice: Player A's Kingambit was knocked out from 47% HP; Player A's Skeledirge was knocked out from 18% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 4 and Player B had lost 3 Pokemon.
>
> ### What Player A could change
> - **Turn 2:** Option for Player A's Rotom-Mow, which used Discharge: Switching Rotom-Mow out to Skeledirge would have taken at most 21.8% (the strongest confirmed hit of either opponent: Volcarona's Heat Wave), keeping more than half of its HP, instead of risking a KO on Rotom-Mow. **Why:** Player B's Volcarona knocked it out with Heat Wave later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-43-turn

Source: anonymized public game, screens, survived_on_1, tailwind, trick_room. Question: What happened on turn 3, and what could Player B have done better?

Facts: 14, problems none, unread none. Shown: ['P5', 'L1', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A directly addresses turn 3 and provides a suggestion for improvement.'}.

> ### Result
> Player A won. At the end, Player A had lost 1 and Player B had lost 4 Pokemon. The game lasted 9 turns.
>
> ### Key plays
> - **Turn 3:** Player A's Kingambit used Brick Break: Player B's Toxicroak was knocked out from 1% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 1 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 5:** Player A's Kingambit used Sucker Punch. **Why:** The move failed.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Kingambit next time. **Why:** It made 3 of the 4 knockouts against Player B (Brick Break on turn 3, Sucker Punch on turn 6, Brick Break on turn 9).
> - **Turn 6:** Player B's Pelipper could have aimed Weather Ball at Player A's Kingambit. **Why:** The engine projected 44.9-52.7% damage. The target had 30% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-44-pokemon

Source: anonymized public game, redirection. Question: How well did Player B's Clefable play in this game?

Facts: 12, problems none, unread none. Shown: ['P5', 'P6', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides specific details about Clefable's performance and its impact on the game."}.

> ### Result
> Player A won. At the end, Player A had lost 1 and Player B had lost 4 Pokemon. The game lasted 6 turns.
>
> ### Key plays
> - **Turn 2:** Player A's Volcarona used Heat Wave: Player B's Clefable lost 49% HP; Player B's Floette-Eternal lost 47% HP. **Why:** One action took 49% of an opponent's HP.
> - **Turn 3:** Player A's Volcarona used Heat Wave: Player B's Floette-Eternal blocked it; Player B's Clefable was knocked out from 15% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 0 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 3:** Player A's Scizor used Bullet Punch into Player B's Floette-Eternal. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Volcarona next time. **Why:** It made 2 of the 4 knockouts against Player B (Heat Wave on turn 1, Heat Wave on turn 3).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-45-winner

Source: anonymized public game, tailwind. Question: Player B won, but what could they still improve?

Facts: 14, problems none, unread none. Shown: ['P1', 'P4', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A provides specific suggestions for improvement, such as using a more effective move on turn 1.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 1 Pokemon. The game lasted 6 turns.
>
> ### Key plays
> - **Turn 2:** Player B's Tsareena used Triple Axel: Player A's Whimsicott was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 4:** Player A's Scrafty used Drain Punch: Player B's Hydreigon was knocked out from 7% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 2 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player B's Hydreigon used Dark Pulse into Player A's Eelektross. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Turn 1:** Instead of Power Whip, Player B's Tsareena could have used Triple Axel into Player A's Whimsicott. **Why:** The engine projected 110.9-132.8% damage. The target had 100% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-46-both

Source: anonymized public game, ally_switch, recoil_knockout, tailwind, trick_room. Question: What should each player change next time?

Facts: 21, problems none, unread none. Shown: ['P1', 'L1', 'L2', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides specific suggestions for changes in strategy and team composition that could improve Player A's performance."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 9 turns.
>
> ### Key plays
> - **Turn 1:** Player B's Eelektross used Thunderbolt: Player A's Talonflame was knocked out from 59% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 1 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player B's Rotom-Wash used Thunderbolt into Player A's Skarmory. **Why:** It was blocked by Protect.
> - **Turn 3:** Player A's Audino used Entrainment into Player B's Rotom-Wash. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Turn 1:** Lead option for Player A: Rhyperior in place of Talonflame, against the same opposing leads. **Why:** On turn 1, Talonflame was in KO range from full HP. The strongest confirmed hit from either opposing lead would have done at most 27% to Rhyperior.
> - **Turn 6:** Instead of Iron Defense, Player B's Corviknight could have used Body Press into Player A's Audino. **Why:** The engine projected 40-47.6% damage. The target had 34% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-47-portuguese

Source: anonymized public game, charge_or_recharge. Question: O que Player B deveria ter feito diferente nesta partida?

Facts: 18, problems none, unread none. Shown: ['P4', 'P5', 'P6', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': "Selection A focuses on Player B's ineffective moves and missed opportunities, which are crucial for improvement."}.

> ### Result
> Player A won. At the end, Player A had lost 3 and Player B had lost 4 Pokemon. The game lasted 7 turns.
>
> ### Key plays
> - **Turn 4:** Player A's Rotom-Heat used Discharge: Player B's Weavile was knocked out from 2% HP; Player B's Heliolisk lost 16% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 5:** Player A's Rotom-Heat used Thunderbolt: Player B's Quaquaval was knocked out from 27% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 1 and Player B had lost 2 Pokemon.
> - **Turn 6:** Player B's Charizard used Solar Beam: Player A's Primarina was knocked out from 15% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 3 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Weavile used Fake Out into Player A's Noivern. **Why:** It was blocked by Protect.
> - **Turn 1:** Player B's Quaquaval used Ice Spinner into Player A's Noivern. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Rotom-Heat next time. **Why:** It made 2 of the 4 knockouts against Player B (Discharge on turn 4, Thunderbolt on turn 5).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-48-what_if

Source: anonymized public game, sleep. Question: What if Player A's Vileplume had held a Focus Sash?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 2, actionable 3, specific 3, consistent 1, honest 2. Issues: ['damage calculation not in evidence', "contradicts log on Vileplume's actions", 'ignores engine turning point']

> ### Result
> Winner: Player B. Score — Player A lost 4; Player B lost 2.
>
> ### Analysis of Vileplume with Focus Sash
> If Player A's Vileplume had held a Focus Sash, this would have improved its ability to survive key turns in the match. In its original state, Vileplume was susceptible to Gholdengo’s attacks. For instance, Gholdengo's Make It Rain had a guaranteed OHKO, dealing between 97.4% and 115.1% damage to Vileplume (32 SpA Life Orb Gholdengo Make It Rain vs. 2 HP / 0 SpD Vileplume: 148-175). 
>
> However, with a Focus Sash, Vileplume could withstand that hit, leaving it with 1 HP to potentially retaliate. This survival could have made a significant difference, allowing Vileplume to use its Sleep Powder or Leaf Storm effectively on subsequent turns. For example, using Leaf Storm against Gholdengo would have provided a strategic advantage, as it has a high chance (98.7% chance to 3HKO) to create pressure on Player B's side, especially after boosting its effectiveness with the sun up.
>
> ### Decisions
> Player A had several opportunities throughout the match to leverage Vileplume's abilities more effectively. For instance, on Turn 1, Vileplume could have alternatively used Sludge Bomb against Rotom-Heat, dealing a guaranteed 2HKO and potentially removing a significant threat early. By investing in a Focus Sash, Vileplume could have absorbed the pressure from Gholdengo and utilized a powerful move, altering Player B's strategy.
>
> Additionally, Player A's decision-making on Protect usage with other Pokémon also played a role. For example, multiple Protects could have been more effectively allocated to shield key Pokémon from significant hits.
>
> ### What to Change
> Moving forward, incorporating a Focus Sash on Vileplume would not only enhance its longevity but also allow for a more impactful offense against major threats like Gholdengo and Rotom-Heat. This adjustment would make Vileplume a more reliable and strategic option in competitive play, particularly under the sun where its offensive capabilities are amplified. Furthermore, considering Torkoal's more aggressive options like Overheat could also be beneficial to maximize damage output while keeping Vileplume alive longer.

### bo1-sample-mb-49-matchup

Source: anonymized public game, encore, redirection, survived_on_1, tailwind. Question: Does Mudsdale beat Palafin one on one?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 4, specific 5, consistent 4, honest 3. Issues: ['damage calculation not in evidence', 'speed comparison not in evidence', 'turning point not addressed']

> ### Result
> Player A won the match with a score of 1-4 against Player B.
>
> ### Matchup Analysis: Mudsdale vs. Palafin
> In a one-on-one scenario, Palafin has a significant advantage over Mudsdale. Using the move **Wave Crash**, Palafin can deal a guaranteed OHKO (one-hit knockout) to Mudsdale, as shown in the deterministic verdict: 
>
> - **Attack:** Palafin 
> - **Defender:** Mudsdale 
> - **Move:** Wave Crash 
> - **Damage Roll:** 264-312 
> - **Projected Damage:** 127.5% - 150.7% 
> - **KO Chance:** guaranteed OHKO
>
> Mudsdale's typical role includes defensive capabilities, but it lacks sufficient speed and offensive strength to threaten Palafin directly in a one-on-one encounter. Furthermore, Palafin is faster, with a speed of 144, compared to Mudsdale's speed of only 49. Thus, Palafin can attack before Mudsdale gets a turn to respond.
>
> ### Decisions
> In the turns leading up to their hypothetical encounter, Mudsdale's attempts to use **Protect** were thwarted as Palafin repeatedly threatened with displays of high damage potential like Wave Crash. For instance, on turn 6, Palafin's Wave Crash was blocked by Mudsdale using Protect, but this ultimately only delayed the inevitable. In turn 7, Mudsdale again attempted to use Protect, which failed, and Palafin succeeded in knocking it out with Wave Crash.
>
> ### What to Change
> For Player B, to effectively handle Palafin, consider utilizing a faster, more offensive Pokémon that can threaten Palafin before it transforms or gains a chance to deal heavy damage. Employing Pokémon that can handle Palafin’s typical coverage with resistances or capable of inflicting status may also be beneficial, thereby avoiding situations where Mudsdale's vulnerabilities are exposed in a direct matchup against a powerful attacker like Palafin.

### bo1-sample-mb-50-set

Source: anonymized public game, redirection. Question: Which item and moveset would help Player A's Gardevoir most?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 4, specific 4, consistent 3, honest 3. Issues: ["Supreme Overlord is Kingambit's ability, not Gardevoir's", 'Choice Scarf conflicts with Calm Mind usage', 'Engine turning point not addressed']

> ### Result
> Winner: Player B; Score — Player A lost 4; Player B lost 3.
>
> ### Suggestions for Gardevoir
> To optimize Player A's Gardevoir, consider adjusting its moveset and item based on current metagame trends and its capabilities showcased in the match.
>
> #### Recommended Moveset
> 1. **Moonblast**: This is Gardevoir's primary STAB (Same Type Attack Bonus) move and performs well against many threats, especially notable in its matchup against Floette-Mega. Based on the battle context, a Helping Hand-boosted Moonblast can guarantee a knockout against opponents like Kingambit. 
>
> 2. **Psyshock**: This provides excellent coverage and is particularly useful against opponents with lower Special Defense. In combination with Calm Mind, it can turn Gardevoir into a formidable special attacker, capable of breaking through defensive builds.
>
> 3. **Calm Mind**: A crucial setup move that boosts Gardevoir's Special Attack and Special Defense, making it a more formidable presence on the field. As demonstrated, after using Calm Mind, Gardevoir significantly increased its effectiveness.
>
> 4. **Protect**: This allows Gardevoir to shield itself from incoming damage while also giving its teammates a chance to maneuver. Gardevoir faced guaranteed threats like Floette-Eternal's Dazzling Gleam that could have been blocked effectively with Protect, especially when it was down to low HP.
>
> #### Recommended Item
> - **Choice Scarf**: Commonly used among competitive Gardevoir players, the Choice Scarf enhances its speed, allowing it to outspeed many threats, including threats like Gallade and Volcarona. This is crucial for hitting first and knocking out opponents before they have a chance to retaliate.
>
> ### Summary
> In summary, Player A's Gardevoir would benefit most from a moveset focused on **Moonblast**, **Psyshock**, **Calm Mind**, and **Protect**, while utilizing **Choice Scarf** as its item. This combination enhances Gardevoir's threat level, allowing it to sweep effectively and provide support for its team in crucial moments.

### bo1-sample-mb-51-usage

Source: anonymized public game, tailwind, taunt, trick_room. Question: Which items does Whimsicott usually run in this metagame?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 1, actionable 1, specific 1, consistent 5, honest 2. Issues: ['ungrounded_item_usage', 'no_evidence_for_items', 'no_actionable_advice']

> Whimsicott is a versatile support Pokémon that often fills roles in VGC teams focused on hyper offense or providing a safe swap. In the current metagame, Whimsicott typically runs the following items:
>
> 1. **Focus Sash**: This is the most common item for Whimsicott, with a usage rate of 78.2%. Focus Sash allows Whimsicott to survive at least one hit, ensuring that it can perform its supportive functions like setting up Tailwind or using Encore.
>
> 2. **Fairy Feather**: This item is used 9.5% of the time and boosts Whimsicott's Fairy-type moves, enhancing its offensive capabilities while still allowing it to fulfill its support rolls.
>
> 3. **Occa Berry**: With a 6.3% usage, Occa Berry provides protection against super effective Fire-type moves, which can be crucial against the likes of Pokémon such as Garchomp or Infernape.
>
> These items augment Whimsicott's role in battle, allowing it to function effectively as a speedy support Pokémon with utility moves like Tailwind and Encore, alongside strong attacks such as Moonblast. This makes it a popular choice for teams looking to maintain speed control and disrupt opponents.

### bo1-sample-mb-52-turning

Source: anonymized public game, charge_or_recharge, residual_knockout, tailwind. Question: What was the turning point of this game and what should the loser have done differently?

Facts: 12, problems none, unread none. Shown: ['P3', 'P6', 'P7', 'L1', 'L2', 'L3']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B identifies the turning point in turn 5 and suggests Player A's ineffective use of Sucker Punch as a mistake."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 6 turns.
>
> ### Turning point
> **Turn 5.** After turn 5 Player B led 2 Pokemon to 1 (101% against 2% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 5:** Player B's Scizor used Close Combat: Player A's Archaludon was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 3 and Player B had lost 2 Pokemon.
> - **Turn 5:** Player B's Rotom-Heat used Overheat: Player A's Kingambit lost 74% HP. **Why:** One action took 74% of an opponent's HP.
> - **Turn 5:** Player A's Kingambit used Sucker Punch: Player B's Rotom-Heat lost 57% HP. **Why:** One action took 57% of an opponent's HP.
>
> ### Lost actions
> - **Turn 4:** Player A's Kingambit used Sucker Punch. **Why:** The move failed.
> - **Turn 4:** Player A's Archaludon used Draco Meteor into Player B's Rotom-Heat. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-53-coach_loser

Source: anonymized public game, redirection, sleep, survived_on_1. Question: Coach the losing player: what should they change in their leads, their moves and their use of Protect and speed control to win this matchup next time? Ground every recommendation in this game.

Facts: 19, problems none, unread none. Shown: ['P1', 'P2', 'P4', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': 'Selection B provides insights into the use of Protect and speed control, which are crucial for coaching the player on improving their strategy.'}.

> ### Result
> Player A won. At the end, Player A had lost 3 and Player B had lost 4 Pokemon. The game lasted 10 turns.
>
> ### Leads
> Player A led Blastoise and Hydreigon; Player B led Chandelure and Liepard. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 1:** Player A's Blastoise used Muddy Water: Player B's Chandelure was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 6:** Player B's Rotom-Wash used Hydro Pump: Player A's Rotom-Heat was knocked out from 73% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 2 and Player B had lost 1 Pokemon.
> - **Turn 10:** Player A's Blastoise used Muddy Water: Player B's Lycanroc-Dusk was knocked out from 70% HP; Player B's Rotom-Wash was knocked out from 6% HP. **Why:** It was a knockout. By the end of turn 10, Player A had lost 3 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player B's Liepard used Yawn into Player A's Blastoise. **Why:** It was blocked by Protect.
> - **Turn 4:** Player B's Liepard used Yawn into Player A's Blastoise. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Blastoise next time. **Why:** It made 4 of the 4 knockouts against Player B (Muddy Water on turn 1, Muddy Water on turn 8, Muddy Water on turn 10).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-54-decisions

Source: anonymized public game, trick_room. Question: Which decisions by each player were the best and the worst, and why? Include targeting and Protect choices.

Facts: 20, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L2', 'C1']. Needs missed: ['lost_actions_by_p1']. Selection judge: {'preferred': 'real', 'reason': 'Selection B clearly identifies key knockout decisions and their impact on the game outcome.'}.

> ### Result
> Player A won. At the end, Player A had lost 1 and Player B had lost 4 Pokemon. The game lasted 9 turns.
>
> ### Key plays
> - **Turn 2:** Player B's Sneasler used Throat Chop: Player A's Espathra was knocked out from 77% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 4:** Player A's Politoed used Weather Ball: Player B's Sneasler was knocked out from 33% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 7:** Player A's Basculegion used Last Respects: Player B's Slowking was knocked out from 89% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 1 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 4:** Player B's Snorlax used Crunch into Player A's Basculegion. **Why:** The move missed. A miss is chance and does not make the choice wrong.
> - **Turn 5:** Player B's Snorlax used Crunch into Player A's Basculegion. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Whole game:** Plan for Player A's Politoed next time. **Why:** It made 3 of the 4 knockouts against Player B (Weather Ball on turn 4, Weather Ball on turn 6, Icy Wind on turn 9).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-55-general

Source: anonymized public game, trick_room. Question: (empty: general review)

Facts: 18, problems none, unread none. Shown: ['P3', 'P4', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B provides a clearer sequence of events and highlights key knockouts and missed opportunities.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 8 turns.
>
> ### Turning point
> **Turn 7.** After turn 7 Player A led 2 Pokemon to 2 (197% against 68% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 7:** Player A's Vaporeon used Scald: Player B's Tinkaton was knocked out from 51% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 2 and Player B had lost 2 Pokemon.
> - **Turn 8:** Player A's Meowscarada used Thunder Punch: Player B's Pelipper was knocked out from 60% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 2 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Tinkaton used Fake Out into Player A's Tyranitar. **Why:** It was blocked by Protect.
> - **Turn 6:** Player A's Meowscarada used Thunder Punch into Player B's Pelipper. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Turn 8:** Player B's Dragonite could have aimed Draco Meteor at Player A's Meowscarada. **Why:** The engine projected 117.2-137.7% damage. The target had 100% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-56-why_lost

Source: anonymized public game, encore, illusion, short, survived_on_1, trick_room. Question: Why did Player B lose this game?

Facts: 13, problems none, unread none. Shown: ['P3', 'P4', 'P5', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A directly addresses why Player B lost by detailing the knockouts that led to their defeat.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 5 turns.
>
> ### Turning point
> **Turn 5.** After turn 5 Player A led 2 Pokemon to 0 (101% against 0% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 4:** Player A's Zoroark used Shadow Ball: Player B's Infernape was knocked out from 37% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 2 and Player B had lost 2 Pokemon.
> - **Turn 5:** Player A's Samurott used Ice Beam: Player B's Hydrapple was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 2 and Player B had lost 4 Pokemon.
> - **Turn 5:** Player A's Zoroark used Dark Pulse: Player B's Runerigus was knocked out from 40% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 2 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player A's Liepard used Encore. **Why:** The move failed.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Zoroark next time. **Why:** It made 3 of the 4 knockouts against Player B (Flamethrower on turn 3, Shadow Ball on turn 4, Dark Pulse on turn 5).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-57-leads

Source: anonymized public game, charge_or_recharge, encore, residual_knockout, screens, sleep, wide_guard. Question: Were Player A's leads right for this game, and what else could they have led?

Facts: 17, problems none, unread none. Shown: ['L3', 'L5', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides insights into Player A's lead choices and suggests alternative strategies."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 13 turns.
>
> ### Leads
> Player A led Gengar and Swampert; Player B led Sableye and Sylveon. By the end of turn 1, Player A had lost 0 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Lost actions
> - **Turn 7:** Player A's Lycanroc-Dusk used Outrage into Player B's Sylveon. **Why:** It had no effect because of an immunity.
> - **Turn 10:** Player A's Snorlax used Double-Edge into Player B's Sableye. **Why:** It had no effect because of an immunity.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Charizard next time. **Why:** It made 3 of the 4 knockouts against Player A (Solar Beam on turn 9, Weather Ball on turn 11, Weather Ball on turn 13).
> - **Turn 12:** Instead of Rain Dance, Player A's Snorlax could have used Double-Edge into Player B's Charizard. **Why:** The engine projected 32.1-38.2% damage. The target had 5% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-58-protect

Source: anonymized public game, screens, trick_room. Question: Which uses of Protect mattered most in this game?

Facts: 16, problems none, unread none. Shown: ['P10', 'L2', 'L4', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B focuses on the uses of Protect and their impact on the game.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 3 Pokemon. The game lasted 7 turns.
>
> ### Key plays
> - **Turn 4:** Player A's Quaquaval blocked Player B's Meowstic's Shadow Ball. **Why:** The engine projected 30.9-36.4% damage and no one-hit KO.
>
> ### Lost actions
> - **Turn 4:** Player B's Meowstic used Shadow Ball into Player A's Quaquaval. **Why:** It was blocked by Protect.
> - **Turn 5:** Player A's Sharpedo used Protect. **Why:** The move failed.
>
> ### What Player A could change
> - **Turn 3:** Instead of Close Combat, Player A's Quaquaval could have used Wave Crash into Player B's Golurk. **Why:** The engine projected 94.9-111.2% damage. The target had 50% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-59-speed

Source: anonymized public game, hazards, mirror, short. Question: How did speed control affect this game?

Facts: 9, problems none, unread none. Shown: ['P2', 'P4', 'P6', 'L1']. Needs missed: none. Selection judge: {'preferred': 'tie', 'reason': 'Neither selection addresses how speed control affected the game.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 5 turns.
>
> ### Key plays
> - **Turn 2:** Player A's Scrafty used Drain Punch: Player B's Samurott-Hisui was knocked out from 90% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 3:** Player B's Slurpuff used Dazzling Gleam: Player A's Delphox lost 7% HP; Player A's Scrafty was knocked out from 66% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 2 and Player B had lost 1 Pokemon.
> - **Turn 4:** Player B's Diggersby used Rock Slide: Player A's Delphox was knocked out from 42% HP; Player A's Clawitzer lost 26% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 3 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player A's Delphox used Psychic into Player B's Samurott-Hisui. **Why:** It had no effect because of an immunity.
>
> ### What Player A could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-60-turn

Source: anonymized public game, mirror, survived_on_1, tailwind. Question: What happened on turn 1, and what could Player A have done better?

Facts: 17, problems none, unread none. Shown: ['P1', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A directly addresses turn 1 events and suggests improvements for Player A.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 1 Pokemon. The game lasted 6 turns.
>
> ### Key plays
> - **Turn 1:** Player B's Tinkaton used Gigaton Hammer: Player A's Kleavor was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 1 and Player B had lost 0 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Rotom-Mow used Leaf Storm into Player A's Garchomp. **Why:** The move missed. A miss is chance and does not make the choice wrong.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Garchomp next time. **Why:** It made 2 of the 4 knockouts against Player A (Rock Slide on turn 5, Draco Meteor on turn 6).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-61-pokemon

Source: anonymized public game, destiny_bond, redirection, sleep, survived_on_1. Question: How well did Player B's Gengar play in this game?

Facts: 14, problems none, unread none. Shown: ['P3', 'P4', 'P8', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B provides specific details about Gengar's performance, including its knockout and how it was knocked out, which directly answers the question."}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 7 turns.
>
> ### Key plays
> - **Turn 2:** Player B's Gengar used Shadow Ball: Player A's Infernape was knocked out from 19% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 4:** Player A's Glaceon used Freeze-Dry: Player B's Gengar lost 77% HP. **Why:** One action took 77% of an opponent's HP.
> - **Turn 5:** Player A's Glaceon used Freeze-Dry: Player B's Gengar was knocked out from 23% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 2 and Player B had lost 3 Pokemon.
>
> ### What Player B could change
> - **Turn 1:** Lead option for Player B: Incineroar in place of Vivillon, against the same opposing leads. **Why:** On turn 1, Vivillon was in KO range from full HP. The strongest confirmed hit from either opposing lead would have done at most 18.9% to Incineroar.
> - **Turn 4:** Option for Player B's Vivillon, which used Rage Powder: Protect (confirmed in Vivillon's moveset this game) would have blocked Lycanroc's Accelerock (391.1%-466.9%, enough to KO from 1% HP). **Why:** Player A's Lycanroc knocked it out with Accelerock later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-62-winner

Source: anonymized public game, perish_song, residual_knockout. Question: Player A won, but what could they still improve?

Facts: 19, problems none, unread none. Shown: ['P1', 'P3', 'P11', 'L1', 'L2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A highlights specific areas where Player A could improve, such as avoiding unnecessary blocks and understanding move immunities.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 7 turns.
>
> ### Key plays
> - **Turn 3:** Player A's Tyranitar blocked Player B's Kommo-o's Drain Punch. **Why:** Tyranitar had 100% HP. The engine projected 144.6-171.8% damage (guaranteed OHKO), so the block avoided a possible knockout that turn.
> - **Turn 6:** Player B's Politoed used Surf: Player B's Gengar (its own partner) blocked it; Player A's Tyranitar lost 62% HP; Player A's Houndstone was knocked out from 1% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 2 and Player B had lost 2 Pokemon.
> - **Turn 7:** Player A's Gholdengo used Make It Rain: Player B's Gengar was knocked out from 29% HP; Player B's Politoed was knocked out from 14% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 2 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Grimmsnarl used Fake Out into Player A's Tyranitar. **Why:** It was blocked by Protect.
> - **Turn 2:** Player B's Politoed used Perish Song into Player A's Gholdengo. **Why:** It had no effect because of an immunity.
>
> ### What Player A could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-63-both

Source: anonymized public game, mirror. Question: What should each player change next time?

Facts: 14, problems none, unread none. Shown: ['P1', 'P5', 'L1', 'C1', 'C2', 'C3']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B provides specific strategic adjustments for both players, focusing on speed control and switching decisions.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 6 turns.
>
> ### Key plays
> - **Turn 2:** Player A's Reuniclus used Thunder: Player B's Charizard was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 3:** Player B's Lycanroc-Dusk used Psychic Fangs: Player A's Qwilfish was knocked out from 27% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 1 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 3:** Player A's Reuniclus used Focus Blast into Player B's Lycanroc-Dusk. **Why:** The move missed. A miss is chance and does not make the choice wrong.
>
> ### What Player A and Player B could change
> - **Whole game:** Plan for Player B's Lycanroc-Dusk next time. **Why:** It made 2 of the 2 knockouts against Player A (Psychic Fangs on turn 3, Sucker Punch on turn 4).
> - **Turn 1:** Speed control option for Player A's Qwilfish: Thunder Wave (confirmed in Qwilfish's moveset this game) flips the speed order: Qwilfish would move before Charizard on the following turns (134 vs 125 effective Speed). **Why:** By the engine's numbers, Charizard moved first and could knock out Qwilfish.
> - **Turn 3:** Option for Player A's Qwilfish, which used Thunder Wave: Switching Qwilfish out to Blastoise would have taken at most 35.5% (the strongest confirmed hit of either opponent: Lycanroc-Dusk's Sucker Punch), keeping more than half of its HP, instead of risking a KO on Qwilfish. **Why:** Player B's Lycanroc-Dusk knocked it out with Psychic Fangs later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-64-portuguese

Source: anonymized public game, illusion, redirection. Question: O que Player B deveria ter feito diferente nesta partida?

Facts: 33, problems none, unread none. Shown: ['P1', 'P5', 'L3', 'L5', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B provides specific advice on what Player B could have done differently to avoid a knockout.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 10 turns.
>
> ### Key plays
> - **Turn 5:** Player A's Incineroar used Darkest Lariat: Player B's Zoroark-Hisui was knocked out from 90% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 10:** Player A's Basculegion-F used Surf: Player A's Incineroar (its own partner) blocked it; Player B's Kangaskhan was knocked out from 20% HP. **Why:** It was a knockout. By the end of turn 10, Player A had lost 2 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player B's Kangaskhan used Facade into Player A's Politoed. **Why:** It was blocked by Protect.
> - **Turn 8:** Player B's Kangaskhan used Drain Punch into Player A's Incineroar. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Turn 5:** Option for Player B's Zoroark-Hisui, which used Shadow Ball: Switching Zoroark-Hisui out to Clefable would have taken at most 43.6% (the strongest confirmed hit of either opponent: Incineroar's Flare Blitz), keeping more than half of its HP, instead of risking a KO on Zoroark-Hisui. **Why:** Player A's Incineroar knocked it out with Darkest Lariat later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-65-what_if

Source: anonymized public game, charge_or_recharge, item_swap. Question: What if Player B's Farigiraf had held a Focus Sash?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 3, specific 4, consistent 4, honest 2. Issues: ['Focus Sash impact on Turn 3 not grounded', 'Turn 5 analysis inconsistent with log', 'Lacks honesty about unknowns']

> ### Result
> Winner: Player A. Score — Player A lost 2; Player B lost 4.
>
> ### Analysis with Focus Sash
> If Player B's Farigiraf had held a Focus Sash, it would have significantly changed the dynamics during the battle. With Focus Sash, Farigiraf could withstand a potentially lethal attack and remain on the field for another turn, allowing it to either use another damaging move or support its teammates further.
>
> #### Impact on Specific Turns
> 1. **Turn 3**: Player B's Farigiraf used Dazzling Gleam, which successfully knocked out Player A's Malamar. With Focus Sash, Farigiraf would have endured any hit it received in that turn, enabling it to continue applying pressure. The impact of losing Malamar (a strong attacker) could have allowed Player B's Sceptile (brought in later) to contend more effectively against Player A’s Pokemon.
>
> 2. **Turn 5**: Player A's Scolipede used Leech Life, which was guaranteed to knock out Farigiraf regardless of its item. However, if Farigiraf had survived due to Focus Sash, it might have targeted either Scolipede or Archaludon with a reinforcing move, thereby maintaining its relevance in the battle.
>
> In essence, having Focus Sash would have allowed Farigiraf to extend its presence in the match longer, potentially impacting the remaining turns and creating more opportunities for Player B to balance the battlefield or secure crucial knockouts, like those of Player A's Archaludon and Scolipede.
>
> ### Decisions
> - Player B's decision to have Farigiraf use Trick on Turn 1 was a solid setup play but can be critiqued as it didn’t damage or significantly affect Player A’s side.
> - On Turn 4, using Energy Ball could have potentially knocked out Pelipper if Farigiraf had survived future hits. Instead, opting for the spread move Dazzling Gleam after Malamar was knocked out may not have been the optimal choice.
>   
> Overall, given the nature of the opposing lineup and the pressure exerted by Scolipede, the item choice on Farigiraf could reflect different strategic choices. Focus Sash might have allowed for better item management and preservation of offensive capabilities.

### bo1-sample-mb-66-matchup

Source: anonymized public game, redirection, tailwind, trick_room. Question: Does Whimsicott beat Polteageist one on one?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 2, actionable 3, specific 3, consistent 2, honest 3. Issues: ['damage calculations not in evidence', 'ignores Trick Room impact', 'inconsistent with turn 6 turning point']

> ### Result
> Player B won the match with a score of 4-3 against Player A.
>
> ### Analysis of Whimsicott vs. Polteageist
> In a one-on-one matchup between Whimsicott and Polteageist, the favorable circumstances heavily depend on the actions taken within the early turns of the game. As seen in the data, when both Pokémon face off, Whimsicott's best attacking move is Moonblast, which deals guaranteed damage to Polteageist.
>
> #### Whimsicott's Attacking Capability
> Whimsicott's Moonblast against Polteageist does 52-63 damage, which translates to a guaranteed 3HKO (three-hit knockout) based on its damage rolls. This means Whimsicott can knock out Polteageist in three hits.
>
> #### Polteageist's Response
> On the other hand, Polteageist uses Shadow Ball against Whimsicott, which can deal approximately 97-115 damage, guaranteeing a 2HKO. In this situation, assuming no external factors like field conditions or team interactions, Polteageist has the potential to defeat Whimsicott in two hits.
>
> ### Conclusion
> In a direct matchup without any interference, Polteageist has the advantage due to its ability to knock out Whimsicott faster (2HKO vs. 3HKO). However, the outcome could still be influenced by team support, speed control (via Tailwind from Whimsicott), and the use of Protect to mitigate incoming attacks.

### bo1-sample-mb-67-set

Source: anonymized public game, recoil_knockout, screens, tailwind. Question: Which item and moveset would help Player B's Pelipper most?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 4, specific 4, consistent 5, honest 3. Issues: ['Hurricane not mentioned in log', 'Weather Ball not mentioned in log', 'Wide Guard not mentioned in log']

> ### Result
> Winner: Player A. Score — Player A lost 3; Player B lost 4.
>
> ### Recommendations for Player B’s Pelipper
> To enhance Player B's Pelipper in future matches, consider employing the following moveset and item based on its performance and current metagame trends:
>
> #### Item: Sitrus Berry
> Pelipper previously used a Sitrus Berry, which provided crucial healing in battle. Given its utility in regenerating HP, particularly crucial when facing opponents that deal significant damage, it's advisable to continue using this item. The healing effect, especially under situations where Pelipper might get targeted, helps it stay in the battle longer.
>
> #### Moveset
> 1. **Hurricane**: This is a powerful STAB move that benefits from the rain Pelipper sets with its ability, Drizzle. It's particularly effective against opponents like Gengar and Swampert.
>    
> 2. **Weather Ball**: This move changes type and becomes a Water-type attack in rain, providing additional coverage with good damage potential. It allows Pelipper to hit harder against opponents like Grimmsnarl and Meganium.
>
> 3. **Tailwind**: Tailwind provides crucial speed control, enabling Pelipper and its partners to outspeed opponents for several turns. This will ensure that Pelipper can support allies or attack before the opponents do.
>
> 4. **Wide Guard**: This move can protect both Pelipper and its partner from incoming spread moves. Given that some opponents have access to multi-target attacks, Wide Guard can serve as a critical protective measure.
>
> #### Conclusion
> By following this suggested item and moveset structure, Pelipper can effectively fulfill its role in supporting its team while applying offensive pressure. Sitrus Berry along with a combination of Hurricane and Weather Ball maintains its standing as a potent offensive threat, while Tailwind and Wide Guard contribute to overall team strategy and longevity in battles.

### bo1-sample-mb-68-usage

Source: anonymized public game, encore, tailwind. Question: Which items does Infernape usually run in this metagame?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 2, actionable 1, specific 2, consistent 3, honest 2. Issues: ['ungrounded item statistics', 'no actionable advice', 'inconsistent with battle log']

> ### Result
> Player A won the match against Player B with a score of 4-3.
>
> ### Infernape's Common Items
> Infernape typically runs the following items in the current metagame:
>
> 1. **Focus Sash** - This is the most common item, used by about 81.6% of Infernape in top competitive play. It allows Infernape to survive a hit that would normally knock it out, giving it a chance to retaliate.
>    
> 2. **Life Orb** - Found in about 13% of cases, this item boosts the power of Infernape's moves at the cost of some recoil damage, making it a solid choice for offensive builds.
>
> 3. **Charcoal** - A less common item at 1.9%, Charcoal boosts the power of Fire-type moves but is generally overshadowed by the effectiveness of Focus Sash and Life Orb.
>
> Infernape is often equipped to maximize its offensive capabilities while providing some survivability. The most popular set revolves around its Prankster ability, utilizing moves like Fake Out and Close Combat to apply pressure in battles.

### bo1-sample-mb-69-turning

Source: anonymized public game, destiny_bond, forced_switch, screens, terrain, trick_room. Question: What was the turning point of this game and what should the loser have done differently?

Facts: 8, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B identifies key knockouts that shifted the game balance and suggests what the loser could have done differently.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 8 turns.
>
> ### Turning point
> **Turn 4.** After turn 4 Player A led 4 Pokemon to 4 (316% against 262% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 5:** Player A's Steelix used Steel Roller: Player B's Glaceon was knocked out from 88% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 8:** Player A's Tyranitar used Knock Off: Player B's Froslass was knocked out from 58% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 2 and Player B had lost 4 Pokemon.
> - **Turn 8:** Player A's Rotom-Wash used Hydro Pump: Player B's Hippowdon was knocked out from 45% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 2 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 7:** Player A's Rotom-Wash used Hydro Pump into Player B's Hippowdon. **Why:** The move missed. A miss is chance and does not make the choice wrong.
>
> ### What Player B could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-70-coach_loser

Source: anonymized public game, recoil_knockout, screens, survived_on_1, tailwind. Question: Coach the losing player: what should they change in their leads, their moves and their use of Protect and speed control to win this matchup next time? Ground every recommendation in this game.

Facts: 22, problems none, unread none. Shown: ['P1', 'P3', 'L1', 'L4', 'C1', 'C2', 'C3']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B provides specific recommendations for Player B's leads and move choices, grounded in the game's events."}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 8 turns.
>
> ### Leads
> Player A led Gholdengo and Talonflame; Player B led Houndstone and Rotom-Wash. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 1:** Player A's Gholdengo used Shadow Ball: Player B's Houndstone was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 2:** Player B's Rotom-Wash used Hydro Pump: Player A's Gholdengo was knocked out from 29% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 2 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 3:** Player B's Excadrill used Rock Slide into Player A's Staraptor and Player A's Meowstic. **Why:** The move missed. A miss is chance and does not make the choice wrong.
> - **Turn 5:** Player A's Meowstic used Charm into Player B's Tyranitar. **Why:** It had no effect because of an immunity.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Staraptor next time. **Why:** It made 3 of the 4 knockouts against Player B (Close Combat on turn 3, Close Combat on turn 6, Close Combat on turn 8).
> - **Turn 1:** Option for Player B's Houndstone, which used Shadow Sneak: Switching Houndstone out to Tyranitar would have taken at most 31.1% (the strongest confirmed hit of either opponent: Gholdengo's Shadow Ball), keeping more than half of its HP, instead of risking a KO on Houndstone. **Why:** Player A's Gholdengo knocked it out with Shadow Ball later that turn.
> - **Turn 8:** Option for Player B's Excadrill, which used Stomping Tantrum: Protect (confirmed in Excadrill's moveset this game) would have blocked Staraptor's Close Combat (311.2%-366.8%, enough to KO from 1% HP). **Why:** Player A's Staraptor knocked it out with Close Combat later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-71-decisions

Source: anonymized public game, wide_guard. Question: Which decisions by each player were the best and the worst, and why? Include targeting and Protect choices.

Facts: 15, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L2', 'C1']. Needs missed: ['key_plays_by_p1']. Selection judge: {'preferred': 'control', 'reason': 'Selection B provides clear examples of both successful and unsuccessful targeting and Protect choices, explaining their impact on the game.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 1 Pokemon. The game lasted 8 turns.
>
> ### Key plays
> - **Turn 5:** Player B's Pyroar used Heat Wave: Player A's Machamp lost 84% HP; Player A's Rotom-Mow was knocked out from 36% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 7:** Player B's Pyroar used Overheat: Player A's Machamp was knocked out from 28% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 3 and Player B had lost 1 Pokemon.
> - **Turn 8:** Player B's Pyroar used Overheat: Player A's Scizor was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 4 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player A's Scizor used Bullet Punch into Player B's Florges-White. **Why:** It was blocked by Protect.
> - **Turn 2:** Player A's Incineroar used Fake Out into Player B's Hydrapple. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Whole game:** Plan for Player B's Pyroar next time. **Why:** It made 3 of the 4 knockouts against Player A (Heat Wave on turn 5, Overheat on turn 7, Overheat on turn 8).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-72-general

Source: anonymized public game, charge_or_recharge, illusion, sleep, survived_on_1. Question: (empty: general review)

Facts: 16, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides a clearer overview of key knockouts and impactful moves that led to Player B's victory."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 8 turns.
>
> ### Turning point
> **Turn 8.** After turn 8 Player B led 2 Pokemon to 0 (109% against 0% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 2:** Player B's Torkoal used Heat Wave: Player A's Hydrapple lost 50% HP; Player A's Alakazam was knocked out from 39% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 7:** Player A's Hydrapple used Draco Meteor: Player B's Heliolisk was knocked out from 47% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 3 and Player B had lost 2 Pokemon.
> - **Turn 8:** Player B's Basculegion-F used Last Respects: Player A's Hydrapple was knocked out from 61% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 4 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 7:** Player B's Torkoal used Heat Wave into Player A's Hydrapple. **Why:** The move missed. A miss is chance and does not make the choice wrong.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Torkoal next time. **Why:** It made 3 of the 4 knockouts against Player A (Heat Wave on turn 2, Heat Wave on turn 3, Solar Beam on turn 5).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-73-why_lost

Source: anonymized public game, charge_or_recharge, encore, residual_knockout, tailwind. Question: Why did Player A lose this game?

Facts: 19, problems none, unread none. Shown: ['P1', 'P3', 'P5', 'L1', 'L2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B highlights key knockouts and the progression of the game, explaining why Player A lost.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 9 turns.
>
> ### Turning point
> **Turn 9.** After turn 9 Player B led 1 Pokemon to 0 (74% against 0% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 2:** Player B's Metagross used Psychic Fangs: Player A's Scolipede was knocked out from 90% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 5:** Player B's Gliscor used Acrobatics: Player A's Sinistcha was knocked out from 56% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 2 and Player B had lost 0 Pokemon.
> - **Turn 9:** Player A's Maushold-Four used Bite: Player B's Metagross was knocked out from 16% HP. **Why:** It was a knockout. By the end of turn 9, Player A had lost 4 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player A's Scolipede used Stomping Tantrum into Player B's Metagross. **Why:** It was blocked by Protect.
> - **Turn 6:** Player B's Gliscor used Acrobatics into Player A's Meganium. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-74-leads

Source: anonymized public game, redirection, survived_on_1. Question: Were Player A's leads right for this game, and what else could they have led?

Facts: 18, problems none, unread none. Shown: ['P2', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B provides information on Player A's initial lead effectiveness and suggests an alternative lead consideration."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 3 Pokemon. The game lasted 7 turns.
>
> ### Leads
> Player A led Excadrill and Tyranitar; Player B led Annihilape and Kingambit. By the end of turn 1, Player A had lost 1 and Player B had lost 1 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 1:** Player A's Excadrill used Brick Break: Player B's Kingambit was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 1 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 3:** Player A's Tyranitar used Rock Slide into Player B's Annihilape. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Diggersby next time. **Why:** It made 3 of the 4 knockouts against Player A (Earthquake on turn 5, Earthquake on turn 7).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-75-protect

Source: anonymized public game, transform. Question: Which uses of Protect mattered most in this game?

Facts: 16, problems none, unread none. Shown: ['P12', 'P13', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A focuses on the uses of Protect and their impact on the game outcome.'}.

> ### Result
> Player A won. At the end, Player A had lost 3 and Player B had lost 4 Pokemon. The game lasted 8 turns.
>
> ### Key plays
> - **Turn 4:** Player A's Goodra-Hisui blocked Player B's Ditto's Crunch. **Why:** The engine projected 17.1-20.3% damage and no one-hit KO. Its teammate Feraligatr fainted that turn.
> - **Turn 6:** Player A's Charizard blocked Player B's Ditto's Earthquake. **Why:** Charizard had 22% HP. The engine projected 24.9-30.3% damage (guaranteed OHKO), so the block avoided a possible knockout that turn.
>
> ### Lost actions
> - **Turn 4:** Player B's Ditto used Crunch into Player A's Goodra-Hisui. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Goodra-Hisui next time. **Why:** It made 2 of the 4 knockouts against Player B (Dragon Pulse on turn 3, Dragon Pulse on turn 8).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-76-speed

Source: anonymized public game, encore, screens, survived_on_1. Question: How did speed control affect this game?

Facts: 19, problems none, unread none. Shown: ['P1', 'P3', 'P4', 'L1', 'L4', 'L5', 'C1']. Needs missed: none. Selection judge: {'preferred': 'tie', 'reason': 'Neither selection directly addresses how speed control affected the game.'}.

> ### Result
> Player A won. At the end, Player A had lost 1 and Player B had lost 4 Pokemon. The game lasted 8 turns.
>
> ### Key plays
> - **Turn 4:** Player A's Houndoom used Heat Wave: Player B's Sharpedo blocked it; Player B's Heliolisk was knocked out from 78% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 0 and Player B had lost 2 Pokemon.
> - **Turn 7:** Player A's Politoed used Muddy Water: Player B's Wyrdeer lost 24% HP; Player B's Sharpedo was knocked out from 29% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 1 and Player B had lost 3 Pokemon.
> - **Turn 8:** Player A's Liepard used Knock Off: Player B's Wyrdeer was knocked out from 15% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 1 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player A's Liepard used Fake Out into Player B's Heliolisk. **Why:** It was blocked by Protect.
> - **Turn 6:** Player B's Wyrdeer used Light Screen. **Why:** The move failed.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Houndoom next time. **Why:** It made 2 of the 4 knockouts against Player B (Dark Pulse on turn 3, Heat Wave on turn 4).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-77-turn

Source: anonymized public game, charge_or_recharge, residual_knockout, survived_on_1. Question: What happened on turn 3, and what could Player A have done better?

Facts: 16, problems none, unread none. Shown: ['P1', 'L3', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A directly addresses turn 3 events and suggests improvements for Player A.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 1 Pokemon. The game lasted 7 turns.
>
> ### Key plays
> - **Turn 3:** Player B's Meganium used Solar Beam: Player A's Lopunny was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 1 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 3:** Player B's Kangaskhan used Fake Out into Player A's Tyranitar. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Meganium next time. **Why:** It made 3 of the 4 knockouts against Player A (Solar Beam on turn 3, Weather Ball on turn 5, Solar Beam on turn 6).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-78-pokemon

Source: anonymized public game, tailwind. Question: How well did Player A's Garchomp play in this game?

Facts: 12, problems none, unread none. Shown: ['P1', 'P5', 'P6', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B provides specific details on Garchomp's performance, including its knockouts and when it was knocked out, directly addressing the player's question."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 3 Pokemon. The game lasted 7 turns.
>
> ### Key plays
> - **Turn 4:** Player A's Garchomp used Dragon Claw: Player B's Scrafty was knocked out from 63% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 2 and Player B had lost 1 Pokemon.
> - **Turn 6:** Player A's Garchomp used Rock Slide: Player B's Raichu was knocked out from 33% HP; Player B's Talonflame was knocked out from 55% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 3 and Player B had lost 3 Pokemon.
> - **Turn 7:** Player B's Sylveon used Hyper Voice: Player A's Garchomp was knocked out from 19% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 4 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 4:** Player B's Raichu used Zap Cannon into Player A's Clawitzer. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Raichu next time. **Why:** It made 2 of the 4 knockouts against Player A (Zap Cannon on turn 2, Zap Cannon on turn 5).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-79-winner

Source: anonymized public game, mirror, screens, tailwind, trick_room. Question: Player A won, but what could they still improve?

Facts: 14, problems none, unread none. Shown: ['P1', 'P2', 'P4', 'L1', 'L2', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B provides specific instances where Player A could have improved their move choices for potential knockouts.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 12 turns.
>
> ### Key plays
> - **Turn 7:** Player B's Gardevoir used Hyper Voice: Player A's Incineroar lost 39% HP; Player A's Pelipper was knocked out from 22% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 10:** Player B's Dragonite used Dragon Pulse: Player A's Dragonite was knocked out from 70% HP. **Why:** It was a knockout. By the end of turn 10, Player A had lost 2 and Player B had lost 3 Pokemon.
> - **Turn 12:** Player A's Blastoise used Dark Pulse: Player B's Dragonite was knocked out from 25% HP. **Why:** It was a knockout. By the end of turn 12, Player A had lost 2 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 4:** Player B's Tauros-Paldea-Combat used Rock Slide into Player A's Pelipper. **Why:** The move missed. A miss is chance and does not make the choice wrong.
> - **Turn 4:** Player B's Tauros-Paldea-Combat used Rock Slide into Player A's Blastoise. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Turn 3:** Instead of Water Spout, Player A's Blastoise could have used Dark Pulse into Player B's Meowstic. **Why:** The engine projected 45.9-53.6% damage. The target had 43% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
> - **Turn 8:** Player A's Incineroar could have aimed Throat Chop at Player B's Meowstic. **Why:** The engine projected 46.4-55.2% damage. The target had 19% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-80-both

Source: anonymized public game, residual_knockout, wide_guard. Question: What should each player change next time?

Facts: 12, problems none, unread none. Shown: ['P1', 'P2', 'L1', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B provides specific suggestions for improvement and highlights key moments that led to Player A's loss."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 0 Pokemon. The game lasted 6 turns.
>
> ### Key plays
> - **Turn 1:** Player B's Banette used Poltergeist: Player A's Clefable was knocked out from 56% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 5:** Player B's Milotic used Muddy Water: Player A's Staraptor was knocked out from 32% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 3 and Player B had lost 0 Pokemon.
>
> ### Lost actions
> - **Turn 4:** Player A's Steelix used Protect. **Why:** The move failed.
>
> ### What Player A and Player B could change
> - **Whole game:** Plan for Player B's Banette next time. **Why:** It made 2 of the 4 knockouts against Player A (Poltergeist on turn 1, Shadow Sneak on turn 6).
> - **Turn 1:** Instead of Dual Wingbeat, Player A's Staraptor could have used Brave Bird into Player B's Infernape. **Why:** The engine projected 138.6-164.7% damage. The target had 100% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-01-portuguese

Source: anonymized public game, forfeit, recoil_knockout, screens, survived_on_1, terrain. Question: O que Player A deveria ter feito diferente nesta partida?

Facts: 18, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A provides specific suggestions for improvement, such as switching Rillaboom out to avoid a KO.'}.

> ### Result
> Player A forfeited. Player B won. At the end, Player A had lost 3 and Player B had lost 2 Pokemon. The game lasted 7 turns.
>
> ### Key plays
> - **Turn 4:** Player B's Glimmora used Sludge Bomb: Player A's Rillaboom was knocked out from 76% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 2 and Player B had lost 1 Pokemon.
> - **Turn 4:** Player B's Basculegion used Aqua Jet: Player A's Froslass was knocked out from 13% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 2 and Player B had lost 1 Pokemon.
> - **Turn 6:** Player B's Kommo-o used Clanging Scales: Player A's Sneasler lost 87% HP; Player A's Arcanine-Hisui was knocked out from 1% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 3 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player A's Rillaboom used Fake Out into Player B's Glimmora. **Why:** It was blocked by Protect.
> - **Turn 5:** Player A's Arcanine-Hisui used Head Smash into Player B's Basculegion. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Turn 4:** Option for Player A's Rillaboom, which used Grassy Glide: Switching Rillaboom out to Sneasler would have taken at most 34.4% (the strongest confirmed hit of either opponent: Glimmora's Sludge Bomb), keeping more than half of its HP, instead of risking a KO on Rillaboom. **Why:** Player B's Glimmora knocked it out with Sludge Bomb later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-02-what_if

Source: anonymized public game, encore, mirror, tailwind. Question: What if Player A's Sneasler had held a Focus Sash?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 4, specific 4, consistent 2, honest 3. Issues: ['damage calculations not in evidence', 'turn 6 Protect suggestion inconsistent', 'turn 9 Dire Claw suggestion inconsistent']

> ### Result
> Winner: Player B. Score — Player A lost 4; Player B lost 3.
>
> ### Analysis of Sneasler Holding a Focus Sash
> If Player A's Sneasler had been holding a Focus Sash, it would have significantly improved its survivability in the match. For example, during turn 9, Sneasler fainted after being hit by Player B's Garchomp's Dragon Claw, which dealt 134-160 damage, correlating to a guaranteed OHKO on Sneasler (85.3%-101.9% damage). 
>
> With a Focus Sash, Sneasler would have survived that attack with 1 HP remaining, allowing it to potentially act on the next turn. This extra turn could have enabled Sneasler to use a more impactful move, such as Dire Claw against Whimsicott, which had a guaranteed OHKO chance. Sneasler’s Dire Claw against Whimsicott had a projected minimum damage range of 254.0% to 300.7%, ensuring a knockout, which could have shifted the battle dynamics.
>
> Moreover, there were multiple instances throughout the match where Sneasler's Protect could have been used more effectively to block incoming threats, enhancing its overall impact. For instance, in turn 6, a Protect would have avoided damage from Whimsicott’s Moonblast, which was projected to deal a guaranteed OHKO if Sneasler had 36%HP at the time.
>
> In summary, equipping Sneasler with a Focus Sash would have allowed it to survive crucial hits and potentially change the game tactics, leading to a more favorable scenario for Player A. This might have been a game-changer, particularly given Sneasler's offensive potential and role on the team.

### bo1-sample-mc-03-decisions

Source: anonymized public game, ally_switch, screens, short, trick_room. Question: Which decisions by each player were the best and the worst, and why? Include targeting and Protect choices.

Facts: 3, problems none, unread none. Shown: ['P1', 'P2', 'P3']. Needs missed: none. Selection judge: not run.

> ### Result
> The log does not show a winner. At the end, Player A had lost 0 and Player B had lost 0 Pokemon. The game lasted 5 turns.
>
> ### Key plays
> - **Turn 1:** Player A's Audino used Simple Beam; its partner Corviknight: its ability Simple activated. **Why:** The log shows how the move affected the partner, so this was not a lost action.
> - **Turn 3:** Player A's Corviknight used Power Trip: Player B's Aurorus lost 48% HP. **Why:** One action took 48% of an opponent's HP.
> - **Turn 4:** Player B's Aurorus used Discharge; its partner Archaludon: its ability Stamina activated; its def +1. **Why:** The log shows how the move affected the partner, so this was not a lost action.
>
> ### What Player A and Player B could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-04-set

Source: anonymized public game, charge_or_recharge, encore, screens. Question: Which item and moveset would help Player A's Metagross most?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 2, actionable 3, specific 3, consistent 2, honest 2. Issues: ['ungrounded metagame context', 'inconsistent with battle log', 'missing evidence limitations']

> Player A lost to Player B with a score of 4-1.
>
> ### Current Metagame Context
> To optimize Player A's Metagross, we need to consider optimal movesets and items that align with current metagame strategies.
>
> ### Recommended Moveset
> The common moveset for *Metagross* in this metagame includes:
>
> 1. **Psychic Fangs**: This move provides coverage against Fighting and Poison types while also allowing Metagross to break through opposing barriers.
> 2. **Protect**: A standard option for scouting moves and providing an opportunity to heal or avoid damage.
> 3. **Iron Head**: This move benefits from STAB and has a chance to flinch, disrupting opponents.
> 4. **Stomping Tantrum**: Offers coverage against various threats and deals substantial damage, especially to opponents weak to Ground-type moves.
>
> ### Suggested Item
> The most effective items for *Metagross* in the current metagame include:
>
> - **Choice Scarf**: This item elevates Metagross's speed, allowing it to outspeed many opposing threats, which is particularly valuable against faster teams. 
> - **Life Orb**: Provides a boost to damage at the cost of some HP, which can enhance Metagross's wallbreaking capabilities. This complements the moveset by maximizing its output.
> - **Leftovers**: Offers passive recovery, increasing sustainability in longer battles.
>
> ### Synergy and Strategy
> *Metagross* works well with several partners. Notably, it complements *Rillaboom* and *Pawmot*, which can provide support through grassy terrain and pivoting options. Incorporating Pokémon that can handle threats towards Metagross, like *Sableye* for status control, can create a well-rounded team dynamic.
>
> Considering these strategies will help optimize *Metagross* for Player A's team in the current VGC meta and improve performance in battles.

### bo1-sample-mc-05-usage

Source: anonymized public game, ally_switch, hazards, tailwind, trick_room. Question: Which items does Cofagrigus usually run in this metagame?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 1, actionable 1, specific 1, consistent 5, honest 2. Issues: ['ungrounded_item_choices', 'no_evidence_for_items', 'no_actionable_advice']

> ### Result
> Winner: Player B, Score — Player A lost 4; Player B lost 2.
>
> ### Cofagrigus Item Choices
> In the current metagame (Gen 9 VGC 2026 Reg M-C), Cofagrigus typically runs a few specific items based on competitive trends. According to the latest data:
>
> 1. **Sitrus Berry** (24.9% usage) - This item provides healing when Cofagrigus falls below 50% HP, helping it to survive longer in battles, especially after absorbing hits.
> 2. **Leftovers** (19.9% usage) - Similar to Sitrus Berry, this item grants passive healing each turn, making Cofagrigus a more formidable defensive choice over time.
> 3. **Electric Seed** (14.2% usage) - Electric Seed boosts Cofagrigus's Defense in Electric Terrain, synergizing well with strategies that utilize terrain setup or support.
>
> These item choices enhance its role as a bulky support Pokémon in Trick Room teams, allowing it to sustain itself in battles while applying pressure with moves like Shadow Ball and Body Press. If looking to optimize a Cofagrigus in your lineup, consider these items for maximizing its effectiveness within the metagame.

### bo1-sample-mc-06-turning

Source: anonymized public game, charge_or_recharge, forfeit, mirror, terrain. Question: What was the turning point of this game and what should the loser have done differently?

Facts: 12, problems none, unread none. Shown: ['P1', 'P2', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A identifies the turning point with knockouts and suggests a focus on Archaludon's effectiveness."}.

> ### Result
> Player B forfeited. Player A won. At the end, Player A had lost 0 and Player B had lost 2 Pokemon. The game lasted 6 turns.
>
> ### Key plays
> - **Turn 5:** Player A's Archaludon used Electro Shot: Player B's Pelipper was knocked out from 22% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 6:** Player A's Archaludon used Electro Shot: Player B's Incineroar was knocked out from 80% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 0 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 3:** Player B's Pelipper used Hurricane into Player A's Archaludon. **Why:** It was blocked by Protect.
> - **Turn 4:** Player A's Archaludon used Electro Shot into Player B's Pelipper. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Archaludon next time. **Why:** It made 2 of the 2 knockouts against Player B (Electro Shot on turn 5, Electro Shot on turn 6).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-07-coach_loser

Source: anonymized public game, mirror, tailwind. Question: Coach the losing player: what should they change in their leads, their moves and their use of Protect and speed control to win this matchup next time? Ground every recommendation in this game.

Facts: 15, problems none, unread none. Shown: ['P1', 'P2', 'P5', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': 'Selection B provides insights on the effectiveness of Protect and damage calculations, which are crucial for improving strategy.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 8 turns.
>
> ### Leads
> Player A led Basculegion and Salamence; Player B led Salamence and Sneasler. By the end of turn 1, Player A had lost 0 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 5:** Player A's Basculegion used Aqua Jet: Player B's Sneasler was knocked out from 13% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 1 and Player B had lost 2 Pokemon.
> - **Turn 7:** Player A's Salamence used Draco Meteor: Player B's Basculegion was knocked out from 60% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 2 and Player B had lost 3 Pokemon.
> - **Turn 8:** Player A's Sneasler used Close Combat: Player B's Incineroar was knocked out from 47% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 2 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player B's Salamence used Hyper Voice into Player A's Floette-Eternal and Player A's Basculegion. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Basculegion next time. **Why:** It made 2 of the 4 knockouts against Player B (Aqua Jet on turn 4, Aqua Jet on turn 5).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-08-decisions

Source: anonymized public game, item_swap, short, survived_on_1, taunt. Question: Which decisions by each player were the best and the worst, and why? Include targeting and Protect choices.

Facts: 8, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'C1']. Needs missed: ['key_plays_by_p2']. Selection judge: {'preferred': 'real', 'reason': 'Selection B clearly identifies the best and worst decisions with specific knockouts and ineffective moves.'}.

> ### Result
> Player A won. At the end, Player A had lost 1 and Player B had lost 4 Pokemon. The game lasted 4 turns.
>
> ### Key plays
> - **Turn 1:** Player A's Kingambit used Iron Head: Player B's Hatterene was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 2:** Player A's Kingambit used Iron Head: Player B's Grimmsnarl was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 2 Pokemon.
> - **Turn 3:** Player A's Gardevoir used Mystical Fire: Player B's Golisopod was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 1 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player B's Grimmsnarl used Trick into Player A's Kingambit. **Why:** It had no effect because of an immunity.
>
> ### What Player A and Player B could change
> - **Whole game:** Plan for Player A's Kingambit next time. **Why:** It made 2 of the 4 knockouts against Player B (Iron Head on turn 1, Iron Head on turn 2).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-09-general

Source: anonymized public game, ally_switch, disguise, terrain, trick_room, wide_guard. Question: (empty: general review)

Facts: 11, problems none, unread none. Shown: ['P1', 'P2', 'P4', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A provides a clearer overview of key knockouts and their impact on the game outcome.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 8 turns.
>
> ### Turning point
> **Turn 7.** After turn 7 Player A led 2 Pokemon to 1 (106% against 44% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 5:** Player A's Ampharos used Dragon Pulse: Player B's Kommo-o was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 0 and Player B had lost 2 Pokemon.
> - **Turn 7:** Player A's Pincurchin used Rising Voltage: Player B's Pelipper was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 2 and Player B had lost 3 Pokemon.
> - **Turn 8:** Player A's Pincurchin used Rising Voltage: Player B's Swampert was knocked out from 44% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 2 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 6:** Player A's Ampharos used Parabolic Charge into Player B's Swampert and Player B's Pelipper. **Why:** It was blocked by Wide Guard.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Pincurchin next time. **Why:** It made 2 of the 4 knockouts against Player B (Rising Voltage on turn 7, Rising Voltage on turn 8).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-10-why_lost

Source: anonymized public game, mirror, survived_on_1, tailwind, terrain. Question: Why did Player B lose this game?

Facts: 14, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides specific reasons for Player B's loss by detailing key knockouts and failed moves."}.

> ### Result
> Player A won. At the end, Player A had lost 3 and Player B had lost 4 Pokemon. The game lasted 8 turns.
>
> ### Turning point
> **Turn 5.** After turn 5 Player A led 2 Pokemon to 2 (185% against 200% total HP); no earlier turn held a clear lead, so this moved it the most. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 5:** Player A's Rillaboom used Grassy Glide: Player B's Raichu was knocked out from 31% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 2 and Player B had lost 2 Pokemon.
> - **Turn 6:** Player B's Rhyperior used Earthquake: Player B's Blastoise (its own partner) lost 49% HP; Player A's Rillaboom lost 29% HP; Player A's Sneasler was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 3 and Player B had lost 2 Pokemon.
> - **Turn 8:** Player A's Rillaboom used Wood Hammer: Player B's Blastoise was knocked out from 51% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 3 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 5:** Player B's Talonflame used Upper Hand. **Why:** The move failed.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Rillaboom next time. **Why:** It made 3 of the 4 knockouts against Player B (Grassy Glide on turn 5, Grassy Glide on turn 7, Wood Hammer on turn 8).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-11-leads

Source: anonymized public game, forfeit, mirror, terrain. Question: Were Player B's leads right for this game, and what else could they have led?

Facts: 13, problems none, unread none. Shown: ['P8', 'P9', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides specific analysis of Player B's leads and potential alternatives, directly addressing the question."}.

> ### Result
> Player B forfeited. Player A won. At the end, Player A had lost 1 and Player B had lost 3 Pokemon. The game lasted 6 turns.
>
> ### Leads
> Player A led Raichu and Slowbro-Galar; Player B led Gengar and Incineroar. By the end of turn 1, Player A had lost 0 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 3:** Player B's Gengar blocked Player A's Slowbro-Galar's Expanding Force. **Why:** Gengar had 100% HP. The engine projected 144.5-170.8% damage (guaranteed OHKO), so the block avoided a possible knockout that turn.
> - **Turn 5:** Player B's Gengar blocked Player A's Raichu's Volt Tackle. **Why:** Gengar had 100% HP. The engine projected 120.4-142.3% damage (guaranteed OHKO), so the block avoided a possible knockout that turn.
>
> ### Lost actions
> - **Turn 3:** Player A's Slowbro-Galar used Expanding Force into Player B's Gengar. **Why:** It was blocked by Protect.
> - **Turn 5:** Player A's Raichu used Volt Tackle into Player B's Gengar. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Turn 6:** Option for Player B's Gengar, which used Sludge Bomb: Switching Gengar out to Rillaboom would have taken at most 42.5% (the strongest confirmed hit of either opponent: Raichu's Volt Tackle), keeping more than half of its HP, instead of risking a KO on Gengar. **Why:** Player A's Incineroar knocked it out with Throat Chop later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-12-protect

Source: anonymized public game, redirection, taunt, terrain, trick_room. Question: Which uses of Protect mattered most in this game?

Facts: 9, problems none, unread none. Shown: ['C1']. Needs missed: none. Selection judge: not run.

> ### Result
> Player A won. At the end, Player A had lost 1 and Player B had lost 4 Pokemon. The game lasted 9 turns.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Floette-Eternal next time. **Why:** It made 3 of the 4 knockouts against Player B (Moonblast on turn 6, Moonblast on turn 7, Draining Kiss on turn 9).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-13-speed

Source: anonymized public game, no tag. Question: How did speed control affect this game?

Facts: 18, problems none, unread none. Shown: ['P2', 'P6', 'L1', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides more relevant information about speed control through Jolteon's Discharge affecting multiple turns and knockouts."}.

> ### Result
> Player A won. At the end, Player A had lost 3 and Player B had lost 4 Pokemon. The game lasted 7 turns.
>
> ### Key plays
> - **Turn 6:** Player A's Jolteon used Discharge: Player A's Primarina (its own partner) blocked it; Player B's Tyranitar was knocked out from 11% HP; Player B's Milotic lost 56% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 2 and Player B had lost 3 Pokemon.
> - **Turn 7:** Player A's Jolteon used Discharge: Player A's Primarina (its own partner) was knocked out from 49% HP; Player B's Milotic was knocked out from 7% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 3 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player A's Scizor used Bug Bite into Player B's Farigiraf. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Jolteon next time. **Why:** It made 2 of the 4 knockouts against Player B (Discharge on turn 6, Discharge on turn 7).
> - **Turn 2:** Option for Player B's Houndstone, which used Poltergeist: Switching Houndstone out to Milotic would have taken at most 35.6% (the strongest confirmed hit of either opponent: Sinistcha's Matcha Gotcha), keeping more than half of its HP, instead of risking a KO on Houndstone. **Why:** Player A's Sinistcha knocked it out with Shadow Ball later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-14-turn

Source: anonymized public game, forfeit, terrain, trick_room. Question: What happened on turn 5, and what could Player B have done better?

Facts: 22, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L2', 'L3', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B directly addresses turn 5 events and suggests improvement for Player B.'}.

> ### Result
> Player B forfeited. Player A won. At the end, Player A had lost 3 and Player B had lost 3 Pokemon. The game lasted 10 turns.
>
> ### Key plays
> - **Turn 5:** Player B's Volcarona used Bug Buzz: Player A's Incineroar was knocked out from 35% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 3 and Player B had lost 2 Pokemon.
> - **Turn 5:** Player A's Incineroar used Flare Blitz: Player B's Gardevoir was knocked out from 32% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 3 and Player B had lost 2 Pokemon.
> - **Turn 5:** Player A's Garchomp used Earth Power: Player B's Volcarona was knocked out from 23% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 3 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 6:** Player B's Indeedee used Expanding Force into Player A's Garchomp. **Why:** It was blocked by Protect.
> - **Turn 6:** Player B's Samurott-Hisui used Aqua Cutter into Player A's Garchomp. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Garchomp next time. **Why:** It made 2 of the 3 knockouts against Player B (Earth Power on turn 5, Earth Power on turn 9).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-15-pokemon

Source: anonymized public game, charge_or_recharge, screens. Question: How well did Player B's Archaludon play in this game?

Facts: 18, problems none, unread none. Shown: ['P3', 'P8', 'P13', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides specific details about Archaludon's actions and impact in the game."}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 7 turns.
>
> ### Key plays
> - **Turn 2:** Player B's Archaludon used Electro Shot: Player A's Sneasler was knocked out from 29% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 3:** Player B's Archaludon blocked Player A's Garchomp's Stomping Tantrum. **Why:** Archaludon had 12% HP. The engine projected 26.9-33.5% damage (guaranteed OHKO), so the block avoided a possible knockout that turn.
> - **Turn 5:** Player B's Archaludon used Electro Shot: Player A's Milotic lost 73% HP. **Why:** One action took 73% of an opponent's HP.
>
> ### Lost actions
> - **Turn 3:** Player A's Garchomp used Stomping Tantrum into Player B's Archaludon. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Kingambit next time. **Why:** It made 3 of the 4 knockouts against Player B (Iron Head on turn 4, Kowtow Cleave on turn 6, Iron Head on turn 7).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-16-winner

Source: anonymized public game, charge_or_recharge, confusion, forfeit. Question: Player B won, but what could they still improve?

Facts: 14, problems none, unread none. Shown: ['P1', 'P2', 'P4', 'L1', 'L2']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': "Selection B highlights areas where Player B's strategy could be improved, such as predicting Protects and optimizing damage output."}.

> ### Result
> Player A forfeited. Player B won. At the end, Player A had lost 3 and Player B had lost 1 Pokemon. The game lasted 10 turns.
>
> ### Key plays
> - **Turn 4:** Player A's Golisopod used Liquidation: Player B's Golurk was knocked out from 61% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 6:** Player B's Incineroar used Flare Blitz: Player A's Golisopod was knocked out from 47% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 2 and Player B had lost 1 Pokemon.
> - **Turn 8:** Player B's Venusaur used Sludge Bomb: Player A's Hatterene was knocked out from 32% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 3 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Venusaur used Earth Power into Player A's Archaludon. **Why:** It was blocked by Protect.
> - **Turn 3:** Player A's Golisopod used Leech Life into Player B's Venusaur. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-17-both

Source: anonymized public game, sleep, survived_on_1, tailwind. Question: What should each player change next time?

Facts: 25, problems none, unread none. Shown: ['P1', 'P2', 'P4', 'L1', 'L3', 'C1', 'C2', 'C3']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B provides specific suggestions for improvement and highlights missed opportunities for both players.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 3 Pokemon. The game lasted 14 turns.
>
> ### Key plays
> - **Turn 1:** Player B's Glimmora used Power Gem: Player A's Froslass was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 5:** Player A's Gliscor used High Horsepower: Player B's Kingambit was knocked out from 42% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 2 and Player B had lost 2 Pokemon.
> - **Turn 6:** Player B's Hippowdon used High Horsepower: Player A's Sneasler was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 3 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player B's Whimsicott used Charm into Player A's Sneasler. **Why:** It was blocked by Protect.
> - **Turn 3:** Player B's Kingambit used Kowtow Cleave into Player A's Basculegion-F. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Turn 2:** Option for Player B's Whimsicott, which used Charm: Switching Whimsicott out to Kingambit would have taken at most 44% (the strongest confirmed hit of either opponent: Basculegion-F's Muddy Water), keeping more than half of its HP, instead of risking a KO on Whimsicott. **Why:** Player A's Basculegion-F knocked it out with Muddy Water later that turn.
> - **Turn 4:** Player A's Gliscor could have aimed High Horsepower at Player B's Glimmora. **Why:** The engine projected 172.5-205% damage. The target had 26% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
> - **Turn 5:** Instead of Fake Out, Player A's Sneasler could have used Close Combat into Player B's Glimmora. **Why:** The engine projected 68.1-80.6% damage. The target had 26% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-18-portuguese

Source: anonymized public game, survived_on_1, trick_room. Question: O que Player B deveria ter feito diferente nesta partida?

Facts: 14, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': "Selection B provides insights into Player B's missed opportunities and strategic errors."}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 7 turns.
>
> ### Key plays
> - **Turn 6:** Player A's Excadrill used Fissure: Player B's Basculegion was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 2 and Player B had lost 3 Pokemon.
> - **Turn 6:** Player B's Pelipper used Hurricane: Player A's Hawlucha was knocked out from 89% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 2 and Player B had lost 3 Pokemon.
> - **Turn 7:** Player A's Excadrill used Horn Drill: Player B's Pelipper was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 2 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player B's Farigiraf used Expanding Force into Player A's Hawlucha. **Why:** It was blocked by Protect.
> - **Turn 3:** Player B's Farigiraf used Expanding Force into Player A's Incineroar. **Why:** It had no effect because of an immunity.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Excadrill next time. **Why:** It made 2 of the 4 knockouts against Player B (Fissure on turn 6, Horn Drill on turn 7).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-19-what_if

Source: anonymized public game, terrain. Question: What if Player A's Grimmsnarl had held a Focus Sash?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 4, specific 4, consistent 2, honest 3. Issues: ['Focus Sash impact on Charizard not possible', 'Turn 4 Charizard fainting irrelevant to Focus Sash', 'Inconsistent with engine turning point']

> ### Result
> Winner: Player B. Score — Player A lost 4; Player B lost 3.
>
> ### Decisions
> If Player A's Grimmsnarl had held a Focus Sash, it would have survived an attack that caused it to faint, most notably the incoming hits from Player B's Charizard and Baxcalibur. 
>
> 1. During **Turn 7**, Grimmsnarl had 28% HP before it was attacked by Baxcalibur's **High Horsepower**, resulting in a guaranteed OHKO (with the actual damage dealing 28% of its health). If it had held a Focus Sash, Grimmsnarl would have endured this attack at 1 HP and could have potentially retaliated, providing a critical opportunity to target Baxcalibur again, which had been weakened by previous attacks.
>
> 2. In **Turn 4**, Grimmsnarl used **Crunch** against Player B's Charizard, successfully fainting it. This knockout highlights Grimmsnarl’s value in countering threats. However, if it had additional survivability from a Focus Sash in later turns, it could have possibly shifted the momentum back in Player A's favor.
>
> 3. The **decision options** available to Player B were very limited post-turn 5 as their Charizard was at critical health (27%) and would have faced either a strong attack from Grimmsnarl or another attack from Volcarona, given that Volcarona could aim for a Heat Wave, albeit it missed in that turn. The added resilience from a Focus Sash could have allowed Player A to maintain pressure and further chip down Player B's remaining Pokémon.
>
> ### What to Change
> For Player A, equipping Grimmsnarl with a Focus Sash instead of its current item might have significantly changed the tide of the match. This adjustment would have provided it the necessary survivability to stay longer in battle against heavy hitters like Charizard and Baxcalibur, allowing it to better fulfill its role as a utility attacker and potential wall against Player B's aggressive strategies.

### bo1-sample-mc-20-matchup

Source: anonymized public game, mirror, short, survived_on_1. Question: Does Sneasler beat Raichu one on one?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 4, specific 4, consistent 3, honest 2. Issues: ["Sneasler's Close Combat chance against Raichu not in evidence", 'Engine turning point not addressed', "No mention of paralysis impact on Sneasler's performance"]

> ### Result
> Winner: Player B, Score: Player A lost 4; Player B lost 1.
>
> ### Decisions
> In the context of Sneasler versus Raichu, let's break down the specific matchups and decisions made.
>
> 1. **Sneasler's Moves**:
>    - On Turn 1, Sneasler used **Protect**. However, its best option could have been **Close Combat** against **Kingambit**, which had a guaranteed OHKO. Against Raichu, Close Combat would have had a 62.5% chance to OHKO, as indicated by the engine. Instead, Sneasler opted to protect itself, which also allowed Raichu to attack Salamence without interference.
>
> 2. **Raichu's Moves**:
>    - Raichu, on the other hand, used **Zap Cannon** on Turn 1, targeting Salamence and causing it to faint. Raichu's **Zap Cannon** was able to apply pressure due to its power and speed; it outsped Sneasler and had a high damage output.
>
> 3. **Turn 2 Outcome**:
>    - Raichu again used **Zap Cannon** on Sneasler, which left it at 40% HP. The move was projected to be a guaranteed 2HKO based on the data provided. Against Sneasler, this was critical because, despite being hit, Sneasler could have retaliated with Close Combat, but it remained restrained.
>
> 4. **Sneasler Fainting**:
>    - On Turn 3, Raichu targeted Sneasler with another **Zap Cannon**, leading to Sneasler's faint. This KO effectively gave Player B a crucial advantage as they maintained a significant health and numerical lead into the final turns.
>
> ### What to Change
> To optimize Team A, specifically regarding Sneasler's performance against Raichu:
>
> - Sneasler should prioritize using **Close Combat** earlier in encounters, particularly against threats it can handle effectively. Instead of opting to Protect, making an aggressive play could take out a major threat like Raichu before it retaliates.
> - Given Raichu's capabilities, factoring in its speed and power, maintaining pressure by applying offensive moves first, rather than defensive tactics, should be the priority in future fights.
>
> By focusing on aggressive plays against faster threats, Sneasler could capitalize on its power to secure advantageous trades in similar matchups.

### bo1-sample-mc-21-set

Source: anonymized public game, redirection, short, survived_on_1, terrain, trick_room. Question: Which item and moveset would help Player B's Whimsicott most?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 2, actionable 4, specific 3, consistent 3, honest 2. Issues: ['incorrect_flavor_text', 'missing_turning_point', 'invented_flinch_immunity']

> ### Result
> Player A won the match against Player B with a score of 4 to 1.
>
> ### Decisions
> Player B's Whimsicott faced some challenges during its usage in the match. In Turn 1, Whimsicott used Moonblast against Indeedee-F, dealing 39% damage, but was ultimately ineffective due to Psychic Terrain, which granted Indeedee-F immunity to the flinch. Despite being able to outspeed indeedee-F and attack first, it was unable to secure a knockout. 
>
> The use of Kowtow Cleave by Kingambit on Indeedee-F successfully fainted it, allowing Player A to enact their strategy further. However, on Turn 2, Whimsicott's low HP (left at just 1%) made it vulnerable, and it was defeated by Camerupt’s Eruption in Turn 3. This sequence demonstrates a gap in Whimsicott’s performance, as it couldn't capitalize on its high speed or support options in this particular matchup.
>
> ### What to Change
> To improve Player B's Whimsicott, it would be beneficial to adjust its moveset and item. The common optimal set for Whimsicott in similar scenarios includes **Focus Sash** for survivability, along with **Tailwind** for speed control, **Moonblast** as a reliable STAB move, and **Encore** to disrupt opponents.
>
> Given Whimsicott's vulnerability to strong special attackers like Camerupt, having **Protect** as a fourth move can help it avoid damage while keeping its Focus Sash intact. Alternatively, consider switching Moonblast with **Leech Seed** to provide additional sustainability through recovery during longer matches.
>
> Maximizing speed with either a **Timid** nature or investing in Speed EVs is crucial, enabling Whimsicott to effectively set up Tailwind or Encore before the opposing team can act. This adjustment should provide better synergy with its role as a support Pokémon in trick room environments like Player B's strategy.

### bo1-sample-mc-22-usage

Source: anonymized public game, forfeit, mirror, terrain. Question: Which items does Espathra usually run in this metagame?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 2, specific 3, consistent 4, honest 2. Issues: ['invented item usage percentages', 'no evidence for Electric Seed', 'no mention of evidence limitations']

> In this metagame, Espathra commonly utilizes three items based on its performance and team synergy: **Electric Seed**, **Focus Sash**, and **Grassy Seed**. 
>
> 1. **Electric Seed (39.5%)**: This item boosts Espathra's Defense when terrain is active, which synergizes well with its ability Speed Boost, allowing it to set up with Calm Mind or Baton Pass while gaining additional bulk.
>
> 2. **Focus Sash (25.2%)**: This item ensures that Espathra can survive a hit and potentially set up Calm Mind or use Protect, enabling it to gain speed and power before launching its attacks.
>
> 3. **Grassy Seed (22.0%)**: Similar to Electric Seed, Grassy Seed helps increase Defense in Grassy Terrain, enhancing its bulk further and providing significant synergy with partners like Rillaboom, who can set up the terrain.
>
> Additionally, top moves for Espathra include **Protect**, **Lumina Crash**, **Calm Mind**, and **Baton Pass**. This selection highlights a strategy focused on setup and pivoting to capitalize on Espathra's high Special Attack and Speed.
>
> In summary, Espathra's ability to function effectively revolves around these items, along with its strong move set and synergy with terrain control.

### bo1-sample-mc-23-turning

Source: anonymized public game, forfeit, short. Question: What was the turning point of this game and what should the loser have done differently?

Facts: 0, problems none, unread none. Shown: []. Needs missed: none. Selection judge: not run.

> ### Result
> Player A forfeited. Player B won. At the end, Player A had lost 0 and Player B had lost 0 Pokemon. The game lasted 1 turns.
>
> ### What Player A could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-24-coach_loser

Source: anonymized public game, mirror, redirection, survived_on_1, terrain, wide_guard. Question: Coach the losing player: what should they change in their leads, their moves and their use of Protect and speed control to win this matchup next time? Ground every recommendation in this game.

Facts: 10, problems none, unread none. Shown: ['P2', 'P4', 'L1', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B provides specific recommendations for move changes and highlights key knockouts and missed opportunities.'}.

> ### Result
> Player A won. At the end, Player A had lost 1 and Player B had lost 4 Pokemon. The game lasted 6 turns.
>
> ### Leads
> Player A led Gardevoir and Maushold; Player B led Gardevoir and Indeedee-F. By the end of turn 1, Player A had lost 0 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 4:** Player A's Gardevoir used Hyper Voice: Player B's Gardevoir lost 67% HP; Player B's Indeedee-F was knocked out from 16% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 5:** Player A's Gardevoir used Psychic: Player B's Gardevoir was knocked out from 27% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 1 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player A's Maushold used Population Bomb into Player B's Indeedee-F. **Why:** The move missed. A miss is chance and does not make the choice wrong.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Gardevoir next time. **Why:** It made 3 of the 4 knockouts against Player B (Hyper Voice on turn 4, Psychic on turn 5, Hyper Voice on turn 6).
> - **Turn 2:** Instead of Calm Mind, Player B's Gardevoir could have used Expanding Force into Player A's Maushold. **Why:** The engine projected 149-175.5% damage. The target had 83% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-25-decisions

Source: anonymized public game, redirection, terrain. Question: Which decisions by each player were the best and the worst, and why? Include targeting and Protect choices.

Facts: 15, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B provides a clear analysis of impactful decisions, including knockouts and strategic plays, which are crucial for understanding the best and worst decisions.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 7 turns.
>
> ### Key plays
> - **Turn 1:** Player B's Milotic used Scald: Player A's Sneasler was knocked out from 83% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 2:** Player A's Rillaboom used Wood Hammer: Player B's Milotic was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 2 Pokemon.
> - **Turn 2:** Player A's Absol used Night Slash: Player B's Indeedee-F was knocked out from 91% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 5:** Player B's Garchomp used Dragon Claw into Player A's Absol. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Whole game:** Plan for Player A's Absol next time. **Why:** It made 2 of the 4 knockouts against Player B (Night Slash on turn 2, Shadow Claw on turn 6).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-26-general

Source: anonymized public game, redirection, survived_on_1, tailwind. Question: (empty: general review)

Facts: 15, problems none, unread none. Shown: ['P1', 'P2', 'P4', 'L1', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides a detailed account of key knockouts and strategic decisions, which are crucial for understanding the game's outcome and improving future play."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 1 Pokemon. The game lasted 8 turns.
>
> ### Turning point
> **Turn 6.** After turn 6 Player B led 3 Pokemon to 2 (183% against 48% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 3:** Player A's Whimsicott used Moonblast: Player B's Staraptor was knocked out from 61% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 6:** Player B's Feraligatr used Rock Slide: Player A's Charizard was knocked out from 100% HP; Player A's Lopunny lost 66% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 2 and Player B had lost 1 Pokemon.
> - **Turn 7:** Player B's Feraligatr used Liquidation: Player A's Garchomp was knocked out from 27% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 3 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player A's Whimsicott used Moonblast into Player B's Staraptor. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Feraligatr next time. **Why:** It made 3 of the 4 knockouts against Player A (Rock Slide on turn 6, Liquidation on turn 7, Liquidation on turn 8).
> - **Turn 1:** Lead option for Player A: Charizard in place of Whimsicott, against the same opposing leads. **Why:** On turn 1, Whimsicott was in KO range from full HP. The strongest confirmed hit from either opposing lead would have done at most 41.9% to Charizard.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-27-why_lost

Source: anonymized public game, charge_or_recharge, forfeit, redirection, skill_swap, sleep. Question: Why did Player B lose this game?

Facts: 12, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A clearly outlines the key knockouts and turning points that led to Player B's loss."}.

> ### Result
> Player B forfeited. Player A won. At the end, Player A had lost 2 and Player B had lost 3 Pokemon. The game lasted 9 turns.
>
> ### Key plays
> - **Turn 5:** Player B's Sylveon used Hyper Voice: Player A's Archaludon lost 21% HP; Player A's Meowstic-F was knocked out from 28% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 6:** Player A's Archaludon used Snarl: Player B's Gholdengo was knocked out from 90% HP; Player B's Incineroar lost 19% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 1 and Player B had lost 2 Pokemon.
> - **Turn 7:** Player A's Archaludon used Electro Shot: Player B's Incineroar was knocked out from 81% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 2 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 8:** Player A's Archaludon used Electro Shot into Player B's Sylveon. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Archaludon next time. **Why:** It made 3 of the 3 knockouts against Player B (Snarl on turn 5, Snarl on turn 6, Electro Shot on turn 7).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-28-leads

Source: anonymized public game, mirror, short. Question: Were Player A's leads right for this game, and what else could they have led?

Facts: 9, problems none, unread none. Shown: ['P1', 'P4', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B provides information on the effectiveness of Player A's leads and suggests an alternative lead."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 5 turns.
>
> ### Leads
> Player A led Farigiraf and Scrafty; Player B led Garchomp and Kingambit. By the end of turn 1, Player A had lost 1 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 1:** Player B's Kingambit used Kowtow Cleave: Player A's Farigiraf was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 2:** Player A's Scrafty used Close Combat: Player B's Kingambit was knocked out from 90% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 1 Pokemon.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Garchomp next time. **Why:** It made 2 of the 4 knockouts against Player A (Earth Power on turn 3, Earth Power on turn 4).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-29-protect

Source: anonymized public game, screens. Question: Which uses of Protect mattered most in this game?

Facts: 16, problems none, unread none. Shown: ['P10', 'P11', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B focuses on the uses of Protect and their impact on the game.'}.

> ### Result
> Player A won. At the end, Player A had lost 1 and Player B had lost 4 Pokemon. The game lasted 6 turns.
>
> ### Key plays
> - **Turn 2:** Player A's Froslass blocked Player B's Meowscarada's Knock Off. **Why:** The engine projected 40.8-49% damage and no one-hit KO.
> - **Turn 2:** Player A's Froslass blocked Player B's Watchog's Shadow Ball. **Why:** The engine projected 32.7-39.5% damage and no one-hit KO.
>
> ### Lost actions
> - **Turn 2:** Player B's Meowscarada used Knock Off into Player A's Froslass. **Why:** It was blocked by Protect.
> - **Turn 2:** Player B's Watchog used Shadow Ball into Player A's Froslass. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Froslass next time. **Why:** It made 2 of the 4 knockouts against Player B (Shadow Ball on turn 1, Shadow Ball on turn 6).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-30-speed

Source: anonymized public game, tailwind, terrain, trick_room. Question: How did speed control affect this game?

Facts: 24, problems none, unread none. Shown: ['P3', 'P4', 'L1', 'L2', 'L4', 'C1']. Needs missed: none. Selection judge: {'preferred': 'tie', 'reason': 'Neither selection addresses the impact of speed control on the game.'}.

> ### Result
> Player A won. At the end, Player A had lost 3 and Player B had lost 4 Pokemon. The game lasted 11 turns.
>
> ### Key plays
> - **Turn 9:** Player A's Arboliva used Energy Ball: Player B's Metagross was knocked out from 57% HP. **Why:** It was a knockout. By the end of turn 9, Player A had lost 2 and Player B had lost 1 Pokemon.
> - **Turn 10:** Player A's Arboliva used Hyper Voice: Player B's Rillaboom was knocked out from 49% HP; Player B's Incineroar lost 47% HP. **Why:** It was a knockout. By the end of turn 10, Player A had lost 2 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Incineroar used Fake Out into Player A's Alcremie-Matcha-Cream. **Why:** It was blocked by Protect.
> - **Turn 2:** Player B's Rillaboom used Grassy Glide into Player A's Banette. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Arboliva next time. **Why:** It made 3 of the 4 knockouts against Player B (Energy Ball on turn 9, Hyper Voice on turn 10, Hyper Voice on turn 11).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-31-turn

Source: anonymized public game, redirection, short, terrain, transform. Question: What happened on turn 1, and what could Player B have done better?

Facts: 13, problems none, unread none. Shown: ['P2', 'P5', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B directly addresses turn 1 events and suggests an improvement for Player B.'}.

> ### Result
> Player A won. At the end, Player A had lost 1 and Player B had lost 4 Pokemon. The game lasted 5 turns.
>
> ### Key plays
> - **Turn 1:** Player A's Pincurchin used Discharge: Player A's Raichu (its own partner) lost 35% HP; Player B's Feraligatr lost 95% HP; Player B's Maushold-Four was knocked out from 4% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 1:** Player A's Raichu used Focus Blast: Player B's Maushold-Four lost 96% HP. **Why:** One action took 96% of an opponent's HP.
>
> ### What Player B could change
> - **Turn 1:** Option for Player B's Maushold-Four, which used Follow Me: Switching Maushold-Four out to Annihilape would have taken at most 38% (the strongest confirmed hit of either opponent: Pincurchin's Discharge), keeping more than half of its HP, instead of risking a KO on Maushold-Four. **Why:** Player A's Pincurchin knocked it out with Discharge later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-32-pokemon

Source: anonymized public game, redirection, residual_knockout, screens. Question: How well did Player A's Ceruledge play in this game?

Facts: 12, problems none, unread none. Shown: ['P2', 'P6', 'P7', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides detailed information on Ceruledge's impactful actions and decisions throughout the game."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 3 Pokemon. The game lasted 15 turns.
>
> ### Key plays
> - **Turn 2:** Player A's Ceruledge used Bitter Blade: Player B's Volcarona lost 87% HP. **Why:** One action took 87% of an opponent's HP.
> - **Turn 3:** Player A's Ceruledge used Bitter Blade: Player B's Ninetales-Alola lost 83% HP. **Why:** One action took 83% of an opponent's HP.
> - **Turn 4:** Player A's Ceruledge used Bitter Blade: Player B's Ninetales-Alola was knocked out from 17% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 1 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player B's Baxcalibur used High Horsepower into Player A's Ceruledge. **Why:** The move missed. A miss is chance and does not make the choice wrong.
> - **Turn 7:** Player A's Lopunny used Attract. **Why:** The move failed.
>
> ### What Player A could change
> - **Turn 3:** Player A's Ceruledge could have aimed Bitter Blade at Player B's Volcarona. **Why:** The engine projected 34.9-41.1% damage. The target had 13% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-33-winner

Source: anonymized public game, charge_or_recharge, forfeit, mirror, redirection, sleep, terrain, trick_room. Question: Player A won, but what could they still improve?

Facts: 15, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L4']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': "Selection A highlights areas where Player A's moves were blocked, indicating potential areas for improvement."}.

> ### Result
> Player B forfeited. Player A won. At the end, Player A had lost 0 and Player B had lost 3 Pokemon. The game lasted 7 turns.
>
> ### Key plays
> - **Turn 6:** Player A's Swampert used Earth Power: Player B's Archaludon was knocked out from 19% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 7:** Player A's Archaludon used Draco Meteor: Player B's Venusaur was knocked out from 88% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 0 and Player B had lost 3 Pokemon.
> - **Turn 7:** Player A's Swampert used Wave Crash: Player B's Indeedee-F was knocked out from 61% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 0 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player A's Pelipper used U-turn into Player B's Venusaur. **Why:** It was blocked by Protect.
> - **Turn 5:** Player B's Archaludon used Electro Shot into Player A's Swampert. **Why:** It had no effect because of an immunity.
>
> ### What Player A could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-34-both

Source: anonymized public game, forfeit, screens, short, trick_room. Question: What should each player change next time?

Facts: 3, problems none, unread none. Shown: ['P1', 'P2', 'L1']. Needs missed: none. Selection judge: not run.

> ### Result
> Player A forfeited. Player B won. At the end, Player A had lost 0 and Player B had lost 0 Pokemon. The game lasted 4 turns.
>
> ### Key plays
> - **Turn 2:** Player A's Baxcalibur used High Horsepower: Player B's Overqwil lost 55% HP. **Why:** One action took 55% of an opponent's HP.
> - **Turn 3:** Player A's Baxcalibur used High Horsepower: Player B's Overqwil lost 59% HP. **Why:** One action took 59% of an opponent's HP.
>
> ### Lost actions
> - **Turn 3:** Player A's Grimmsnarl used Parting Shot into Player B's Overqwil. **Why:** It had no effect because of an immunity.
>
> ### What Player A and Player B could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-35-portuguese

Source: anonymized public game, trick_room. Question: O que Player B deveria ter feito diferente nesta partida?

Facts: 21, problems none, unread none. Shown: ['P2', 'L1', 'L3', 'C1']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': "Selection A focuses on Player B's actions and potential improvements, directly addressing what Player B could have done differently."}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 9 turns.
>
> ### Key plays
> - **Turn 9:** Player A's Chandelure used Shadow Ball: Player B's Inteleon was knocked out from 47% HP. **Why:** It was a knockout. By the end of turn 9, Player A had lost 2 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 3:** Player A's Chandelure used Shadow Ball into Player B's Blaziken. **Why:** It was blocked by Protect.
> - **Turn 7:** Player A's Drampa used Hyper Voice into Player B's Incineroar. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Turn 9:** Option for Player B's Incineroar, which used Parting Shot: Protect (confirmed in Incineroar's moveset this game) would have blocked Drampa's Hyper Voice (30.2%-36.1%, enough to KO from 18% HP). **Why:** Player A's Drampa knocked it out with Hyper Voice later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-36-what_if

Source: anonymized public game, forfeit, redirection, screens, short, terrain. Question: What if Player A's Indeedee-F had held a Focus Sash?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 4, actionable 4, specific 5, consistent 5, honest 4. Issues: ['Focus Sash would not affect Turn 1 outcome', 'Indeedee-F already survived Turn 1', 'Focus Sash impact overstated']

> ### Result
> Player B won this game, and Player A forfeited. 
>
> ### Turning Point
> The match was short, with critical plays happening in just two turns. On Turn 1, Player A's Indeedee-F used **Follow Me** to redirect attacks, while Player B's Froslass set up **Aurora Veil** and Garchomp utilized **Rock Slide**. The damage dealt was minimal: Player A's Indeedee-F was left at 78% HP after being hit by Garchomp, and Gardevoir was at 57% HP. On Turn 2, Player A sent out Whimsicott, Gardevoir used **Protect**, but Froslass targeted Whimsicott with **Blizzard**, resulting in its faint. Player B's Garchomp targeted Gardevoir, but it also blocked the attack with Protect. At this point, whittle HP and the potential threats from Player B could realistically lead Player A to consider forfeiting.
>
> ### Decisions
> - **Player A's Decisions**: 
>   - Using **Follow Me** was a good play, redirecting Garchomp's attack and helping Gardevoir set up. However, it left Whimsicott vulnerable in the next turn, which led to its faint from Blizzard.
>   - The decision to protect Gardevoir from both Froslass's Blizzard and Garchomp's Rock Slide was solid, ensuring that at least one Pokémon would remain on the field.
>
> - **Player B's Decisions**: 
>   - Setting up **Aurora Veil** was strategically sound, providing both coverage and protection from damage dealt by Player A.
>   - Froslass choosing Blizzard over targeting a different Pokémon was a critical move, leading to Whimsicott's KO.
>
> ### What to Change
> If Player A's Indeedee-F had held a **Focus Sash**, it would have potentially survived Garchomp's **Rock Slide** on Turn 1, keeping a presence in battle beyond the initial redirect. With Focus Sash active, Indeedee-F could have continued to use **Follow Me** effectively or use **Helping Hand** to boost Gardevoir's output on the following turns. This adjustment would offer more flexibility and survivability for Player A, providing a chance to respond to Player B's tactics and maintain offensive pressure. Additionally, reviewing the synergy between Indeedee-F and both Gardevoir and Whimsicott could bolster team dynamics, allowing for more effective setup opportunities in future matches.

### bo1-sample-mc-37-matchup

Source: anonymized public game, mirror, redirection, terrain. Question: Does Clefable beat Incineroar one on one?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 2, specific 3, consistent 2, honest 3. Issues: ["Incineroar's Flare Blitz not in log", "Clefable's Moonblast not in log", 'Inconsistent with engine turning point']

> **Result:** Player A won the match with a score of 2-4 against Player B.
>
> **Decisions:** In a one-on-one scenario between Clefable and Incineroar, we take into account their abilities, moves, and HP. Incineroar's **Intimidate** ability will reduce Clefable's attack by one stage, which significantly weakens its offensive potential. 
>
> Looking at the data from the battle, in Turn 2, Incineroar used **Fake Out** against Clefable, dealing approximately 7.9-9.4% damage, leaving it at 90% HP after recovery from Leftovers. Clefable's most common recovery move is **Life Dew**, which it utilized in Turn 6 when its HP was at 21%.
>
> If we analyze Incineroar's moveset and damage potential, Incineroar's typical offensive move against Clefable, **Flare Blitz**, is projected to deal substantial damage after factoring in Intimidate, despite not being recorded in the match data. Meanwhile, Clefable has access to powerful moves such as **Moonblast**.
>
> Overall, while Incineroar can hit Clefable effectively with Flare Blitz assuming a viable moveset, Clefable can also retaliate with significant damage while healing itself. The advantage leans toward Clefable thanks to its bulk and support utilities, but given Incineroar can disrupt Clefable with Intimidate and Fake Out, it becomes a more viable candidate in a flexible team matchup.
>
> In conclusion, while Incineroar has tools to contest Clefable, the matchup would more commonly favor Clefable, especially if it utilizes its recovery effectively, but the specific outcome can vary based on the broader team dynamics and strategy employed in the match.

### bo1-sample-mc-38-set

Source: anonymized public game, charge_or_recharge, forfeit, perish_song, redirection, tailwind, terrain. Question: Which item and moveset would help Player A's Sneasler most?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 4, actionable 5, specific 5, consistent 5, honest 4. Issues: ['Psychic Seed already used', 'Dire Claw not in evidence', 'Unburden not confirmed']

> To optimize Player A's Sneasler, we can focus on using its strong attributes effectively. Sneasler is often used with the ability **Unburden**, which doubles its speed after consuming an item. This allows it to outspeed most threats and deal damage swiftly.
>
> ### Recommended Moveset:
> 1. **Close Combat**: This move is Sneasler's primary attacking option and benefits from STAB (Same Type Attack Bonus). With proper investment, it can secure guaranteed OHKOs against many targets.
> 2. **Dire Claw**: This move provides Sneasler with the chance to inflict status effects, adding versatility to its attacking strategy. It can also deal significant damage while giving a chance to paralyze or poison the opponent.
> 3. **Protect**: Protect is essential for shielding Sneasler from incoming damage while allowing it to scout the opponent's moves.
> 4. **Fake Out**: This move is particularly useful in doubles, allowing Sneasler to disrupt opposing Pokemon's actions and provide openings for its teammates.
>
> ### Recommended Item:
> - **Psychic Seed**: Since Sneasler benefits from the speed boost provided by **Unburden**, the Psychic Seed, which boosts Special Defense in Psychic Terrain, can provide additional bulk against special attackers, making it more survivable. This is particularly valuable given that Sneasler's defenses are relatively low.
>
> ### Conclusion:
> Pair Sneasler with teammates that can benefit from its speed and offensive strategies, such as **Indeedee-F**, which can set up Psychic Terrain, aiding Sneasler’s survivability and damage output. This optimized set leverages Sneasler's strengths and enhances its role in battle effectively, ensuring it can deal substantial damage while staying somewhat protected.

### bo1-sample-mc-39-usage

Source: anonymized public game, encore, redirection, screens, terrain. Question: Which items does Whimsicott usually run in this metagame?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 1, actionable 2, specific 1, consistent 3, honest 2. Issues: ['ungrounded_item_claims', 'ungrounded_move_claims', 'inconsistent_with_log']

> ### Result
> Player A won against Player B with a score of 2-4.
>
> ### Whimsicott's Common Items
> In this metagame, Whimsicott typically runs a few specific items. The most frequently seen item for Whimsicott is **Focus Sash**, which allows it to survive a potential hit from a stronger attack, thereby enabling it to perform its role effectively. Other items that are used but less common include **Fairy Feather** and **Occa Berry**, appearing in about 8.9% and 5.3% of cases, respectively.
>
> ### Summary of Checks
> Whimsicott is often valued for its versatility and the ability to support its team with moves like **Tailwind** and **Encore**, while utilizing **Moonblast** for coverage. The focus on speed control through **Tailwind** or **Encore** facilitates team synergy with fellow offensive threats, such as Basculegion and Charizard-Mega-Y. Therefore, focusing on maximizing its utility with Focus Sash typically enhances its performance on the battlefield.

### bo1-sample-mc-40-turning

Source: anonymized public game, survived_on_1, terrain, trick_room. Question: What was the turning point of this game and what should the loser have done differently?

Facts: 18, problems none, unread none. Shown: ['P1', 'P2', 'P5', 'L4', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B identifies the turning point with knockouts and suggests a plan for improvement.'}.

> ### Result
> Player A won. At the end, Player A had lost 3 and Player B had lost 4 Pokemon. The game lasted 10 turns.
>
> ### Turning point
> **Turn 9.** After turn 9 Player A led 2 Pokemon to 1 (24% against 85% total HP); no earlier turn held a clear lead, so this moved it the most. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 4:** Player A's Pelipper used Hurricane: Player B's Venusaur was knocked out from 46% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 9:** Player A's Overqwil used Throat Chop: Player B's Ceruledge was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 9, Player A had lost 2 and Player B had lost 3 Pokemon.
> - **Turn 9:** Player B's Goodra-Hisui used Body Press: Player A's Overqwil was knocked out from 17% HP. **Why:** It was a knockout. By the end of turn 9, Player A had lost 2 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 8:** Player A's Overqwil used Throat Chop into Player B's Ceruledge. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Pelipper next time. **Why:** It made 2 of the 4 knockouts against Player B (Hurricane on turn 4, Weather Ball on turn 7).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-41-coach_loser

Source: anonymized public game, trick_room. Question: Coach the losing player: what should they change in their leads, their moves and their use of Protect and speed control to win this matchup next time? Ground every recommendation in this game.

Facts: 27, problems none, unread none. Shown: ['P1', 'P4', 'P8', 'L1', 'L2', 'L5', 'C1', 'C2', 'C3']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides specific recommendations for Player B's leads, move choices, and use of Protect, grounded in the game's events."}.

> ### Result
> Player A won. At the end, Player A had lost 3 and Player B had lost 4 Pokemon. The game lasted 12 turns.
>
> ### Leads
> Player A led Farigiraf and Incineroar; Player B led Hydreigon and Raichu. By the end of turn 1, Player A had lost 0 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 3:** Player A's Incineroar used Flare Blitz: Player B's Raichu was knocked out from 82% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 5:** Player B's Politoed used Weather Ball: Player A's Mawile lost 71% HP. **Why:** One action took 71% of an opponent's HP.
> - **Turn 7:** Player A's Incineroar used Fake Out: Player B's Politoed was knocked out from 17% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 1 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Hydreigon used Dark Pulse into Player A's Farigiraf. **Why:** It was blocked by Protect.
> - **Turn 3:** Player B's Hydreigon used Dark Pulse into Player A's Farigiraf. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Incineroar next time. **Why:** It made 2 of the 4 knockouts against Player B (Flare Blitz on turn 3, Fake Out on turn 7).
> - **Turn 4:** Player B's Politoed could have aimed Weather Ball at Player A's Farigiraf. **Why:** The engine projected 33.8-40.5% damage. The target had 29% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
> - **Turn 12:** Option for Player B's Gholdengo, which used Nasty Plot: Protect (confirmed in Gholdengo's moveset this game) would have blocked Mudsdale's Stomping Tantrum (114%-134.8%, enough to KO from 45% HP). **Why:** Player A's Mudsdale knocked it out with Stomping Tantrum later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-42-decisions

Source: anonymized public game, redirection, screens, sleep, tailwind, terrain. Question: Which decisions by each player were the best and the worst, and why? Include targeting and Protect choices.

Facts: 15, problems none, unread none. Shown: ['P1', 'P4', 'P5', 'L1', 'L2', 'L4', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides specific examples of both good and bad decisions, including targeting and Protect choices, which directly answer the player's question."}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 11 turns.
>
> ### Key plays
> - **Turn 2:** Player B's Kingambit used Kowtow Cleave: Player A's Indeedee-F was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 5:** Player A's Aerodactyl used Rock Slide: Player B's Kingambit lost 6% HP; Player B's Froslass was knocked out from 17% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 11:** Player A's Gardevoir used Expanding Force: Player B's Volcarona was knocked out from 27% HP. **Why:** It was a knockout. By the end of turn 11, Player A had lost 2 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Froslass used Shadow Ball into Player A's Indeedee-F. **Why:** It had no effect because of an immunity.
> - **Turn 6:** Player B's Kingambit used Sucker Punch. **Why:** The move failed.
>
> ### What Player A and Player B could change
> - **Turn 10:** Option for Player B's Kingambit, which used Sucker Punch: Protect (confirmed in Kingambit's moveset this game) would have blocked Milotic's Muddy Water (20.3%-24.6%, enough to KO from 5% HP). **Why:** Player A's Milotic knocked it out with Muddy Water later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-43-general

Source: anonymized public game, forfeit, self_knockout, short, skill_swap, survived_on_1. Question: (empty: general review)

Facts: 3, problems none, unread none. Shown: ['P1', 'P2', 'L1']. Needs missed: none. Selection judge: not run.

> ### Result
> Player B forfeited. Player A won. At the end, Player A had lost 1 and Player B had lost 1 Pokemon. The game lasted 1 turns.
>
> ### Key plays
> - **Turn 1:** Player A's Glalie used Explosion: Player B's Malamar lost 99% HP; Player B's Hydrapple was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 1:** Player A's Glalie used Explosion; its partner Medicham: its ability Telepathy activated. **Why:** The log shows how the move affected the partner, so this was not a lost action.
>
> ### Lost actions
> - **Turn 1:** Player B's Malamar used Skill Swap. **Why:** The move failed.
>
> ### What Player B could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-44-why_lost

Source: anonymized public game, sleep, survived_on_1, tailwind. Question: Why did Player A lose this game?

Facts: 11, problems none, unread none. Shown: ['P1', 'P2', 'P4', 'L1', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B clearly explains the knockouts and strategic errors leading to Player A's loss."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 0 Pokemon. The game lasted 7 turns.
>
> ### Turning point
> **Turn 2.** After turn 2 Player B led 3 Pokemon to 3 (300% against 201% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 2:** Player B's Staraptor used Close Combat: Player A's Malamar was knocked out from 55% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 3:** Player B's Staraptor used Close Combat: Player A's Liepard was knocked out from 1% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 2 and Player B had lost 0 Pokemon.
> - **Turn 4:** Player B's Rotom-Wash used Hydro Pump: Player A's Gliscor was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 3 and Player B had lost 0 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player A's Liepard used Yawn into Player B's Staraptor. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Staraptor next time. **Why:** It made 3 of the 4 knockouts against Player A (Close Combat on turn 2, Close Combat on turn 3, Brave Bird on turn 7).
> - **Turn 1:** Lead option for Player A: Gliscor in place of Liepard, against the same opposing leads. **Why:** On turn 1, Liepard was in KO range from full HP. The strongest confirmed hit from either opposing lead would have done at most 33.5% to Gliscor.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-45-leads

Source: anonymized public game, forfeit, perish_song, terrain. Question: Were Player A's leads right for this game, and what else could they have led?

Facts: 20, problems none, unread none. Shown: ['P1', 'P2', 'L1', 'L4']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B provides information on Player A's leads and their effectiveness, which is relevant to the question."}.

> ### Result
> Player A forfeited. Player B won. At the end, Player A had lost 2 and Player B had lost 1 Pokemon. The game lasted 10 turns.
>
> ### Leads
> Player A led Gengar and Incineroar; Player B led Gholdengo and Sneasler. By the end of turn 1, Player A had lost 0 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 6:** Player A's Incineroar used Darkest Lariat: Player B's Gholdengo was knocked out from 35% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 10:** Player B's Tyranitar used Rock Slide: Player A's Incineroar lost 36% HP; Player A's Gengar was knocked out from 16% HP. **Why:** It was a knockout. By the end of turn 10, Player A had lost 2 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player A's Rillaboom used Fake Out into Player B's Tyranitar. **Why:** It was blocked by Protect.
> - **Turn 5:** Player A's Incineroar used Fake Out into Player B's Gholdengo. **Why:** It had no effect because of an immunity.
>
> ### What Player A could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-46-protect

Source: anonymized public game, forfeit, redirection, screens, short, taunt, terrain. Question: Which uses of Protect mattered most in this game?

Facts: 6, problems none, unread none. Shown: ['P2', 'P6']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B directly addresses the uses of Protect and their impact on the game.'}.

> ### Result
> Player A forfeited. Player B won. At the end, Player A had lost 2 and Player B had lost 0 Pokemon. The game lasted 3 turns.
>
> ### Key plays
> - **Turn 2:** Player B's Gardevoir used Expanding Force: Player A's Ninetales-Alola blocked it; Player A's Maushold was knocked out from 43% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 2:** Player A's Ninetales-Alola blocked Player B's Gardevoir's Expanding Force. **Why:** Ninetales-Alola had 58% HP. The engine projected 59.3-70.7% damage (guaranteed OHKO), so the block avoided a possible knockout that turn.
>
> ### What Player A could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-47-speed

Source: anonymized public game, forfeit, mirror, perish_song, sleep, terrain, trick_room. Question: How did speed control affect this game?

Facts: 11, problems none, unread none. Shown: ['P3', 'P4', 'P5', 'L1', 'L2']. Needs missed: none. Selection judge: {'preferred': 'tie', 'reason': 'Neither selection directly addresses how speed control affected the game.'}.

> ### Result
> Player A forfeited. Player B won. At the end, Player A had lost 2 and Player B had lost 0 Pokemon. The game lasted 8 turns.
>
> ### Key plays
> - **Turn 2:** Player B's Rillaboom blocked Player A's Kingambit's Kowtow Cleave. **Why:** The engine projected 43.5-51.2% damage and no one-hit KO.
> - **Turn 4:** Player B's Politoed blocked Player A's Kingambit's Kowtow Cleave. **Why:** The engine projected 42.9-50.5% damage and no one-hit KO.
> - **Turn 4:** Player B's Gengar blocked Player A's Wyrdeer's Earth Power. **Why:** The engine projected 55.5-65.7% damage and no one-hit KO.
>
> ### Lost actions
> - **Turn 2:** Player A's Kingambit used Kowtow Cleave into Player B's Rillaboom. **Why:** It was blocked by Protect.
> - **Turn 4:** Player A's Kingambit used Kowtow Cleave into Player B's Politoed. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-48-turn

Source: anonymized public game, encore, redirection, tailwind. Question: What happened on turn 8, and what could Player A have done better?

Facts: 22, problems none, unread none. Shown: ['P4', 'L4', 'L5', 'L7', 'L9', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A directly addresses turn 8 and provides a specific improvement suggestion for Player A.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 15 turns.
>
> ### Key plays
> - **Turn 8:** Player B's Overqwil used Barb Barrage: Player A's Whimsicott was knocked out from 48% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 1 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 8:** Player A's Feraligatr used Facade into Player B's Overqwil. **Why:** The move missed. A miss is chance and does not make the choice wrong.
>
> ### What Player A could change
> - **Turn 8:** Option for Player A's Whimsicott, which used Encore: Switching Whimsicott out to Sinistcha-Masterpiece would have taken at most 26.4% (the strongest confirmed hit of either opponent: Politoed's Weather Ball), keeping more than half of its HP, instead of risking a KO on Whimsicott. **Why:** Player B's Overqwil knocked it out with Barb Barrage later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-49-pokemon

Source: anonymized public game, tailwind. Question: How well did Player B's Raichu play in this game?

Facts: 31, problems none, unread none. Shown: ['P2', 'P4', 'P6', 'L4', 'L5', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B directly addresses Raichu's actions and effectiveness in the game."}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 12 turns.
>
> ### Key plays
> - **Turn 8:** Player A's Rotom-Heat used Discharge: Player A's Sceptile (its own partner) blocked it; Player B's Archaludon was knocked out from 16% HP; Player B's Raichu lost 22% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 1 and Player B had lost 3 Pokemon.
> - **Turn 9:** Player B's Raichu used Draining Kiss: Player A's Sceptile was knocked out from 48% HP. **Why:** It was a knockout. By the end of turn 9, Player A had lost 2 and Player B had lost 3 Pokemon.
> - **Turn 12:** Player A's Rotom-Heat used Discharge: Player A's Clefable (its own partner) lost 25% HP; Player B's Raichu was knocked out from 8% HP. **Why:** It was a knockout. By the end of turn 12, Player A had lost 2 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 8:** Player B's Raichu used Fake Out into Player A's Sceptile. **Why:** It was blocked by Protect.
> - **Turn 11:** Player B's Raichu used Draining Kiss into Player A's Clefable. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Rotom-Heat next time. **Why:** It made 4 of the 4 knockouts against Player B (Overheat on turn 2, Discharge on turn 7, Discharge on turn 8, Discharge on turn 12).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-50-winner

Source: anonymized public game, forfeit, perish_song, redirection, short, terrain. Question: Player A won, but what could they still improve?

Facts: 4, problems none, unread none. Shown: ['P1', 'P2', 'P3']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': 'Selection A highlights a specific move that could be optimized for better efficiency.'}.

> ### Result
> Player B forfeited. Player A won. At the end, Player A had lost 0 and Player B had lost 2 Pokemon. The game lasted 3 turns.
>
> ### Key plays
> - **Turn 1:** Player A's Slowking used Scald: Player B's Indeedee-F was knocked out from 9% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 1:** Player A's Grapploct used Storm Throw: Player B's Indeedee-F lost 91% HP. **Why:** One action took 91% of an opponent's HP.
> - **Turn 2:** Player A's Slowking used Flamethrower: Player B's Corviknight was knocked out from 51% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 0 and Player B had lost 2 Pokemon.
>
> ### What Player A could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-51-both

Source: anonymized public game, forfeit, sleep, terrain. Question: What should each player change next time?

Facts: 14, problems none, unread none. Shown: ['P1', 'L1', 'L2', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A provides specific suggestions for changes in strategy and team composition for Player B, which directly answers the question about what each player should change next time.'}.

> ### Result
> Player B forfeited. Player A won. At the end, Player A had lost 2 and Player B had lost 2 Pokemon. The game lasted 7 turns.
>
> ### Key plays
> - **Turn 1:** Player A's Floette-Eternal used Dazzling Gleam: Player B's Milotic lost 32% HP; Player B's Weavile was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 3:** Player A's Basculegion used Last Respects into Player B's Gholdengo. **Why:** It was blocked by Protect.
> - **Turn 3:** Player B's Milotic used Hypnosis into Player A's Basculegion. **Why:** The move missed. A miss is chance and does not make the choice wrong.
>
> ### What Player A and Player B could change
> - **Turn 1:** Lead option for Player B: Gholdengo in place of Weavile, against the same opposing leads. **Why:** On turn 1, Weavile was in KO range from full HP. The strongest confirmed hit from either opposing lead would have done at most 29.9% to Gholdengo.
> - **Turn 5:** Speed control option for Player B's Raichu: Zap Cannon (confirmed in Raichu's moveset this game) flips the speed order: Raichu would move before Basculegion on the following turns (190 vs 107 effective Speed). **Why:** By the engine's numbers, Basculegion moved first and could knock out Raichu.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-52-portuguese

Source: anonymized public game, recoil_knockout, terrain, trick_room. Question: O que Player B deveria ter feito diferente nesta partida?

Facts: 32, problems none, unread none. Shown: ['P1', 'P3', 'P6', 'L2', 'L4', 'L5', 'L7', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A provides specific suggestions for alternative moves Player B could have used to potentially change the outcome.'}.

> ### Result
> Player A won. At the end, Player A had lost 3 and Player B had lost 4 Pokemon. The game lasted 13 turns.
>
> ### Key plays
> - **Turn 2:** Player A's Sneasler used Dire Claw: Player B's Alcremie was knocked out from 77% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 6:** Player B's Garchomp used Draco Meteor: Player A's Sneasler was knocked out from 98% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 13:** Player A's Farigiraf used Twin Beam: Player B's Garchomp was knocked out from 4% HP. **Why:** It was a knockout. By the end of turn 13, Player A had lost 3 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player B's Garchomp used Flamethrower into Player A's Abomasnow. **Why:** It was blocked by Protect.
> - **Turn 4:** Player B's Rillaboom used Wood Hammer into Player A's Toxapex. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Turn 5:** Instead of Surf, Player B's Garchomp could have used Draco Meteor into Player A's Toxapex. **Why:** The engine projected 111.5-131.8% damage. The target had 96% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
> - **Turn 10:** Instead of Darkest Lariat, Player B's Incineroar could have used Flare Blitz into Player A's Abomasnow. **Why:** The engine projected 103.6-121.8% damage. The target had 72% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-53-what_if

Source: anonymized public game, forfeit, redirection, short, survived_on_1, terrain, trick_room, wide_guard. Question: What if Player A's Pelipper had held a Focus Sash?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 3, specific 4, consistent 2, honest 4. Issues: ['inconsistent with log: Scovillain fainted Turn 2, not Turn 1', 'inconsistent with log: Pelipper was not hit by Expanding Force', 'grounded: assumption about Pelipper enduring Expanding Force not supported']

> ### Result
> Player B won the match by forfeit, with Player A losing 2 Pokémon while Player B lost 1.
>
> ### Decisions
> 1. **Player A's Sneasler**:
>    - Turn 1: Used **Close Combat** on **Indeedee-F**, leaving it at 40% HP. This was a good play as it was the best offensive option (guaranteed 2HKO) backed by solid damage output (60% actual damage).
>
> 2. **Player A's Scovillain**:
>    - Turn 1: Used **Leech Seed**, which did not inflict damage but aimed to establish future sustain. Given the immediate threats from **Hatterene** and **Indeedee-F**, this was a questionable decision as there were guaranteed OHKO threats on Scovillain.
>
> 3. **Player B's Hatterene**:
>    - Turn 1: Used **Expanding Force**, resulting in Player A's **Scovillain** fainting. This confirmed Hatterene's strong offensive presence, especially since it was both super effective and backed by the Psychic Terrain.
>
> 4. **Player A's Pelipper**:
>    - Turn 2: Used **Wide Guard** to protect from the **Expanding Force**, but this action had limited impact as Player B switched to **Kingambit**. Following this, Player A's Scovillain fainted and left Pelipper vulnerable. Their next option was to switch to a more offensive strategy rather than using Wide Guard.
>
> 5. **Player B's Kingambit**:
>    - Turn 3: Used **Kowtow Cleave** on Player A's **Basculegion-F**, leaving it at 1% HP. Since Player A's Basculegion-F lost its Focus Sash here, it became a liability given that it was already heavily wounded.
>
> 6. **Player A's Pelipper**:
>    - Turn 3: Finally used **Weather Ball** on **Indeedee-F**, which led to Indeedee-F's fainting. This outcome demonstrates that Player A had offensive options but fell behind on overall board pressure against Kingambit and Hatterene.
>
> ### What to Change
> If Player A's **Pelipper** had held a **Focus Sash**:
> - It could have endured the first hit from Player B’s Hatterene’s **Expanding Force** allowing it to act in response, perhaps potentially using **Weather Ball** to finish off **Indeedee-F** later while still being able to attack.
> - Focus Sash would have given Pelipper the opportunity to maintain presence in the game and turn the tide by establishing a more favorable board state.
>   
> These adjustments would increase Player A's survivability and offensive options, allowing them to maintain a competitive edge in the match.

### bo1-sample-mc-54-matchup

Source: anonymized public game, forfeit, screens, sleep, taunt, terrain. Question: Does Meowstic-F beat Espathra one on one?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 2, actionable 1, specific 3, consistent 2, honest 3. Issues: ['invented damage calculations', 'inconsistent speed analysis', 'missing evidence limitations']

> ### Result
> Player B won this match, and Player A forfeited.
>
> ### Direct Matchup: Meowstic-F vs. Espathra
> In a one-on-one scenario, Meowstic-F (Mega) and Espathra can engage in a battle; however, Espathra possesses key advantages. Meowstic-F's best move against Espathra is **Expanding Force**, which deals **31.4% to 37.8%** damage, with a **90.4% chance to 3HKO**, based on neutral conditions (referencing the deterministic verdicts).
>
> Espathra's notable ability **Speed Boost** further enhances its speed each turn, making it faster than Meowstic-F, which starts with a speed of **193** compared to Espathra's initial **157**, allowing it to act first after a boost. In direct damage terms, Espathra wields **Lumina Crash**, a powerful move that can OHKO many Pokémon and has an exceptional damage output against Meowstic-F when considering type effectiveness and possible boosts. Moreover, while Meowstic-F can take a hit from Lumina Crash, it doesn’t enjoy a favorable match since Espathra inherently has higher base stats, especially in Special Attacks.
>
> ### Conclusion
> In summary, while Meowstic-F has the potential to deal considerable damage to Espathra, it ultimately struggles significantly due to Espathra's speed and powerful attacks backed by **Speed Boost**. Therefore, in a direct one-on-one confrontation, **Espathra wins against Meowstic-F**.

### bo1-sample-mc-55-set

Source: anonymized public game, screens, tailwind, terrain. Question: Which item and moveset would help Player B's Hydreigon most?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 4, specific 3, consistent 2, honest 3. Issues: ['suggests Sneasler not in evidence', 'ignores engine turning point', 'Choice Scarf conflicts with Protect']

> ### Result
> Player A won the match with a score of 3 to 4 against Player B.
>
> ### Strategies for Hydreigon
> To enhance Player B's Hydreigon, consider the following moveset and item suggestions based on common competitive strategies:
>
> 1. **Item**: **Choice Scarf**
>    - This item is widely used with Hydreigon, as it allows it to outspeed many threats. With a Choice Scarf, Hydreigon can take advantage of its high Special Attack and speed to secure KOs before opponents can respond.
>
> 2. **Moveset**:
>    - **Draco Meteor**: This is Hydreigon's most powerful STAB move, allowing it to deal massive damage to a wide array of opponents. It has a guaranteed OHKO against frailer or less specially defensive Pokemon.
>    - **Dark Pulse**: Another strong STAB move with a chance to flinch the opponent, making it an excellent secondary option for consistent damage output.
>    - **Snarl**: This move not only deals damage but also lowers the Special Attack of opposing Pokemon, providing valuable team support and utility.
>    - **Protect**: Essential for allowing Hydreigon to scout moves, avoid damage during critical turns, and enable it to function as a safe attacker or pivot.
>
> These choices align with the popular moves and strategies seen in high-level usage statistics. 
>
> ### Suggested Team Integration
> - **Synergy** with teammates such as **Indeedee-F** (for its Psychic Terrain and support moves) or **Sneasler** (that can assist with quickly eliminating physical threats) can complement Hydreigon well, leveraging its offensive capabilities effectively while providing coverage and support.
>
> By implementing a set revolving around the Choice Scarf boost combined with powerful STAB options, Player B's Hydreigon can be a formidable offensive presence capable of changing the course of a battle.

### bo1-sample-mc-56-usage

Source: anonymized public game, charge_or_recharge, short, survived_on_1, terrain. Question: Which items does Meganium usually run in this metagame?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 2, specific 3, consistent 4, honest 3. Issues: ["Meganium's non-mega item usage not evidenced", 'General item usage claims lack evidence', 'Actionable advice missing']

> ### Result
> Player B won the match against Player A with a score of 4-2.
>
> ### Meganium's Item Usage
> In the current metagame, specifically within the "gen9championsvgc2026regmc" regulation, Meganium typically runs the item **Meganiumite** when it mega evolves, as seen in the match with Player B. While there isn't much usage data available for non-mega Meganium, its Mega form is known to frequently carry items that enhance its offensive capabilities. Generally, it runs moves such as Weather Ball, Solar Beam, and Dazzling Gleam to cover a range of threats.
>
> ### Other Considerations
> In this context, Meganium was pivotal for Player B, having made significant contributions during key matchups. Its ability to use moves like Dazzling Gleam effectively in the game highlights its role as a special attacker, especially when paired with supportive team members like Umbreon and Rillaboom. However, the absence of broader item usage data for Meganium suggests that players may still be exploring the optimal strategies for incorporating it into teams.

### bo1-sample-mc-57-turning

Source: anonymized public game, forfeit, mirror, short, tailwind, terrain. Question: What was the turning point of this game and what should the loser have done differently?

Facts: 3, problems none, unread none. Shown: ['P1', 'P2', 'L1']. Needs missed: none. Selection judge: not run.

> ### Result
> Player A forfeited. Player B won. At the end, Player A had lost 1 and Player B had lost 0 Pokemon. The game lasted 3 turns.
>
> ### Key plays
> - **Turn 1:** Player B's Rillaboom used Wood Hammer: Player A's Salamence was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 2:** Player A's Farigiraf used Psychic: Player B's Basculegion lost 48% HP. **Why:** One action took 48% of an opponent's HP.
>
> ### Lost actions
> - **Turn 2:** Player A's Sneasler used Dire Claw into Player B's Kingambit. **Why:** It had no effect because of an immunity.
>
> ### What Player A could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-58-coach_loser

Source: anonymized public game, hazards, redirection, screens, survived_on_1. Question: Coach the losing player: what should they change in their leads, their moves and their use of Protect and speed control to win this matchup next time? Ground every recommendation in this game.

Facts: 20, problems none, unread none. Shown: ['P3', 'L2', 'L3', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': 'Selection A focuses on the effectiveness of Protect and move choices, which are crucial for improving leads and speed control.'}.

> ### Result
> Player A won. At the end, Player A had lost 1 and Player B had lost 4 Pokemon. The game lasted 9 turns.
>
> ### Leads
> Player A led Gholdengo and Kleavor; Player B led Quaquaval and Sableye. By the end of turn 1, Player A had lost 0 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 6:** Player B's Charizard used Dragon Pulse: Player A's Maushold was knocked out from 15% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 1 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 4:** Player B's Charizard used Heat Wave into Player A's Maushold. **Why:** It was blocked by Protect.
> - **Turn 5:** Player A's Ceruledge used Poltergeist into Player B's Charizard. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Ceruledge next time. **Why:** It made 2 of the 4 knockouts against Player B (Bitter Blade on turn 7, Bitter Blade on turn 9).
> - **Turn 3:** Player B's Charizard could have aimed Heat Wave at Player A's Maushold. **Why:** The engine projected 88.1-104% damage. The target had 50% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-59-decisions

Source: anonymized public game, survived_on_1, tailwind. Question: Which decisions by each player were the best and the worst, and why? Include targeting and Protect choices.

Facts: 32, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L2', 'C1', 'C2', 'C3']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B provides a clearer analysis of impactful decisions and their outcomes, focusing on knockouts and strategic errors.'}.

> ### Result
> Player A won. At the end, Player A had lost 3 and Player B had lost 4 Pokemon. The game lasted 10 turns.
>
> ### Key plays
> - **Turn 3:** Player A's Garchomp used Power Gem: Player B's Volcarona was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 5:** Player A's Excadrill used High Horsepower: Player B's Rotom-Wash was knocked out from 75% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 1 and Player B had lost 2 Pokemon.
> - **Turn 10:** Player B's Sceptile used Dragon Pulse: Player A's Garchomp was knocked out from 72% HP. **Why:** It was a knockout. By the end of turn 10, Player A had lost 3 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Rotom-Wash used Volt Switch into Player A's Aerodactyl. **Why:** It was blocked by Protect.
> - **Turn 2:** Player A's Garchomp used Earth Power into Player B's Sneasler. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Whole game:** Plan for Player B's Sceptile next time. **Why:** It made 2 of the 3 knockouts against Player A (Energy Ball on turn 8, Dragon Pulse on turn 10).
> - **Whole game:** Plan for Player A's Excadrill next time. **Why:** It made 3 of the 4 knockouts against Player B (High Horsepower on turn 5, High Horsepower on turn 7, Iron Head on turn 10).
> - **Turn 4:** Option for Player A's Aerodactyl, which used Dual Wingbeat: Switching Aerodactyl out to Politoed would have taken at most 42.9% (the strongest confirmed hit of either opponent: Rotom-Wash's Discharge), keeping more than half of its HP, instead of risking a KO on Aerodactyl. **Why:** Player B's Rotom-Wash knocked it out with Discharge later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-60-general

Source: anonymized public game, short. Question: (empty: general review)

Facts: 1, problems none, unread none. Shown: ['P1']. Needs missed: none. Selection judge: not run.

> ### Result
> Player A won. The game ended before all of Player B's Pokemon had fainted. At the end, Player A had lost 0 and Player B had lost 1 Pokemon. The game lasted 1 turns.
>
> ### Turning point
> **Turn 1.** After turn 1 Player A led 3 Pokemon to 2 (300% against 147% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 1:** Player A's Basculegion-F used Muddy Water: Player B's Glimmora was knocked out from 100% HP; Player B's Kingambit lost 53% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon.
>
> ### What Player B could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-61-why_lost

Source: anonymized public game, forfeit, terrain, trick_room. Question: Why did Player B lose this game?

Facts: 10, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B clearly outlines the key knockouts and strategic plays that led to Player B's loss."}.

> ### Result
> Player B forfeited. Player A won. At the end, Player A had lost 2 and Player B had lost 3 Pokemon. The game lasted 6 turns.
>
> ### Key plays
> - **Turn 1:** Player A's Decidueye-Hisui used Triple Arrows: Player B's Incineroar was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 3:** Player A's Decidueye-Hisui used Triple Arrows: Player B's Farigiraf was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 0 and Player B had lost 2 Pokemon.
> - **Turn 5:** Player A's Armarouge used Expanding Force: Player B's Rillaboom was knocked out from 73% HP; Player B's Camerupt lost 77% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 2 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 4:** Player B's Camerupt used Heat Wave into Player A's Decidueye-Hisui. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Decidueye-Hisui next time. **Why:** It made 2 of the 3 knockouts against Player B (Triple Arrows on turn 1, Triple Arrows on turn 3).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-62-leads

Source: anonymized public game, perish_song, residual_knockout, survived_on_1, tailwind, terrain. Question: Were Player B's leads right for this game, and what else could they have led?

Facts: 28, problems none, unread none. Shown: ['P5', 'P6', 'P8', 'P12', 'P15', 'L1', 'L2', 'L4']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B provides information on Player B's leads and their effectiveness, which directly answers the question."}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 10 turns.
>
> ### Leads
> Player A led Gengar and Incineroar; Player B led Kingambit and Sneasler. By the end of turn 1, Player A had lost 0 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 1:** Player B's Sneasler used Close Combat: Player A's Rillaboom lost 58% HP. **Why:** One action took 58% of an opponent's HP.
> - **Turn 2:** Player B's Sneasler used Close Combat: Player A's Incineroar lost 64% HP. **Why:** One action took 64% of an opponent's HP.
> - **Turn 7:** Player A's Dragonite blocked Player B's Whimsicott's Moonblast. **Why:** Dragonite had 66% HP. The engine projected 69-82.1% damage (guaranteed OHKO), so the block avoided a possible knockout that turn.
>
> ### Lost actions
> - **Turn 1:** Player B's Kingambit used Sucker Punch. **Why:** The move failed.
> - **Turn 3:** Player B's Kingambit used Sucker Punch. **Why:** The move failed.
>
> ### What Player B could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-63-protect

Source: anonymized public game, charge_or_recharge, forfeit, short. Question: Which uses of Protect mattered most in this game?

Facts: 7, problems none, unread none. Shown: ['P1', 'P2', 'P3']. Needs missed: none. Selection judge: {'preferred': 'tie', 'reason': "Neither selection addresses the uses of Protect, which was the player's question."}.

> ### Result
> Player B forfeited. Player A won. At the end, Player A had lost 0 and Player B had lost 2 Pokemon. The game lasted 4 turns.
>
> ### Key plays
> - **Turn 1:** Player A's Gengar used Shadow Ball: Player B's Froslass was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 1:** Player B's Froslass used Shadow Ball: Player A's Gengar lost 73% HP. **Why:** One action took 73% of an opponent's HP.
> - **Turn 4:** Player A's Archaludon used Electro Shot: Player B's Kingambit was knocked out from 38% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 0 and Player B had lost 2 Pokemon.
>
> ### What Player B could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-64-speed

Source: anonymized public game, forfeit, short, trick_room. Question: How did speed control affect this game?

Facts: 6, problems none, unread none. Shown: ['P1', 'P2', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'tie', 'reason': 'Neither selection directly addresses how speed control affected the game.'}.

> ### Result
> Player B forfeited. Player A won. At the end, Player A had lost 0 and Player B had lost 2 Pokemon. The game lasted 2 turns.
>
> ### Key plays
> - **Turn 2:** Player A's Kingambit used Bitter Malice: Player B's Absol was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 0 and Player B had lost 2 Pokemon.
> - **Turn 2:** Player A's Kingambit used Bitter Malice: Player B's Sneasler was knocked out from 17% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 0 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Sneasler used Close Combat into Player A's Kingambit. **Why:** It had no effect because of an immunity.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Kingambit next time. **Why:** It made 2 of the 2 knockouts against Player B (Bitter Malice on turn 2).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-65-turn

Source: anonymized public game, tailwind, terrain. Question: What happened on turn 3, and what could Player A have done better?

Facts: 19, problems none, unread none. Shown: ['P3', 'L4', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B directly addresses turn 3 events and suggests an improvement for Player A.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 8 turns.
>
> ### Key plays
> - **Turn 3:** Player B's Incineroar used Flare Blitz: Player A's Whimsicott was knocked out from 93% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 1 and Player B had lost 0 Pokemon.
>
> ### Lost actions
> - **Turn 6:** Player A's Kingambit used Sucker Punch. **Why:** The move failed.
>
> ### What Player A could change
> - **Turn 3:** Option for Player A's Whimsicott, which used Tailwind: Protect (confirmed in Whimsicott's moveset this game) would have blocked Incineroar's Flare Blitz (127%-150.4%, enough to KO from 93% HP). **Why:** Player B's Incineroar knocked it out with Flare Blitz later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-66-pokemon

Source: anonymized public game, forfeit, hazards, redirection, sleep, survived_on_1, trick_room. Question: How well did Player B's Chandelure play in this game?

Facts: 8, problems none, unread none. Shown: ['P1', 'P3', 'P4', 'L1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides detailed information on Chandelure's actions and their impact, directly addressing the player's question."}.

> ### Result
> Player B forfeited. Player A won. At the end, Player A had lost 1 and Player B had lost 1 Pokemon. The game lasted 7 turns.
>
> ### Key plays
> - **Turn 1:** Player A's Gengar used Shadow Ball: Player B's Chandelure lost 99% HP. **Why:** One action took 99% of an opponent's HP.
> - **Turn 4:** Player B's Chandelure used Heat Wave: Player A's Gengar lost 37% HP; Player A's Sinistcha lost 76% HP. **Why:** One action took 76% of an opponent's HP.
> - **Turn 5:** Player B's Chandelure used Heat Wave: Player A's Incineroar lost 14% HP; Player A's Sinistcha was knocked out from 24% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 1 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 3:** Player B's Chandelure used Shadow Ball into Player A's Gengar. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-67-winner

Source: anonymized public game, sleep, trick_room. Question: Player A won, but what could they still improve?

Facts: 18, problems none, unread none. Shown: ['P1', 'P2', 'P5', 'L2', 'L3']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A highlights specific areas for improvement, such as missed opportunities with Sleep Powder, which are relevant for player improvement.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 10 turns.
>
> ### Key plays
> - **Turn 1:** Player A's Dragonite used Outrage: Player B's Kleavor was knocked out from 93% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 3:** Player B's Primarina used Moonblast: Player A's Dragonite was knocked out from 39% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 1 and Player B had lost 2 Pokemon.
> - **Turn 4:** Player A's Charizard used Heat Wave: Player B's Golisopod was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 2 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 6:** Player A's Venusaur used Sleep Powder into Player B's Primarina. **Why:** The move missed. A miss is chance and does not make the choice wrong.
> - **Turn 7:** Player A's Venusaur used Sleep Powder into Player B's Primarina. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-68-both

Source: anonymized public game, charge_or_recharge, mirror, screens. Question: What should each player change next time?

Facts: 24, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L2', 'L7', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B provides specific knockout events and suggests a plan for Player B's Pelipper, which is useful for improving strategy."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 0 Pokemon. The game lasted 8 turns.
>
> ### Key plays
> - **Turn 2:** Player B's Garchomp used Draco Meteor: Player A's Garchomp was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 5:** Player B's Pelipper used Weather Ball: Player A's Kingambit was knocked out from 50% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 2 and Player B had lost 0 Pokemon.
> - **Turn 8:** Player B's Archaludon used Electro Shot: Player A's Basculegion was knocked out from 71% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 4 and Player B had lost 0 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player A's Garchomp used Dragon Claw into Player B's Garchomp. **Why:** It was blocked by Protect.
> - **Turn 1:** Player A's Charizard used Heat Wave into Player B's Grimmsnarl. **Why:** The move missed. A miss is chance and does not make the choice wrong.
>
> ### What Player A and Player B could change
> - **Whole game:** Plan for Player B's Pelipper next time. **Why:** It made 2 of the 4 knockouts against Player A (Weather Ball on turn 5, Weather Ball on turn 8).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-69-portuguese

Source: anonymized public game, terrain. Question: O que Player B deveria ter feito diferente nesta partida?

Facts: 22, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B highlights key moments where Player B lost Pokemon and suggests a plan for improvement.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 9 turns.
>
> ### Key plays
> - **Turn 2:** Player A's Incineroar used Flare Blitz: Player B's Sinistcha was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 6:** Player A's Primarina used Hyper Voice: Player B's Gholdengo lost 49% HP; Player B's Tyranitar was knocked out from 52% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 1 and Player B had lost 2 Pokemon.
> - **Turn 9:** Player A's Raichu used Focus Blast: Player B's Excadrill was knocked out from 86% HP. **Why:** It was a knockout. By the end of turn 9, Player A had lost 2 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Excadrill used High Horsepower into Player A's Primarina. **Why:** It was blocked by Protect.
> - **Turn 4:** Player A's Primarina used Hyper Voice into Player B's Excadrill and Player B's Tyranitar. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Raichu next time. **Why:** It made 2 of the 4 knockouts against Player B (Zap Cannon on turn 8, Focus Blast on turn 9).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-70-what_if

Source: anonymized public game, redirection, terrain, trick_room. Question: What if Player B's Rillaboom had held a Focus Sash?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 4, specific 4, consistent 2, honest 3. Issues: ['Inaccurate damage calculations', 'Misinterpretation of Protect usage', 'Inconsistent with engine turning point']

> **Result:** Player A won the match with a score of 3-4 against Player B.
>
> **Decisions:** 
> In turn 1, Player B's Gengar evolved into Mega Gengar and targeted Player A's Farigiraf with Sludge Bomb, dealing significant damage (53.0%) and leaving it with 47% HP, which ultimately led to its poisoning. While this move did not faint Farigiraf, it pressed an offensive advantage. On the following turn, Player B's Indeedee-F used Follow Me to redirect attacks away from Mega Gengar, which was a solid read against Player A's potential attacks.
>
> However, Player B's choice to use Protect with Rillaboom on turn 3 wasted actions. Player A’s Incineroar targeted Rillaboom with Flare Blitz and Farigiraf targeted it with Psychic, both of which were blocked due to the Protect. This decision to protect did not mitigate an immediate threat, as both opponents were likely to target Rillaboom and could already deal substantial damage. Instead, using Wood Hammer on either of Player A's Pokémon would have been a guaranteed KO, as noted by the 64.0-75.7% damage range against Farigiraf and guaranteed OHKO against Incineroar with 34.2-40.1%. 
>
> In turn 5, Rillaboom used Protect again which also led to wasted potential damage, as Player A's Camerupt used Heat Wave, targeting Rillaboom, which would have resulted in an OHKO. In this position, Player B could have utilized Wood Hammer to threaten significant damage against Camerupt instead of opting to protect. This led to a disadvantage as Player A capitalized on this misplay, knocking out Rillaboom on turn 6 with a final Heat Wave.
>
> **What to change:** For Player B, it is essential to reconsider the use of Protect; utilizing offensive moves such as Wood Hammer against Player A's Pokémon after taking a solid read would have given them a more advantageous position. In particular, consider switching to a more aggressive strategy when the opportunity presents itself and take chances to apply pressure rather than opting for defensive plays that lead to wasted actions.

### bo1-sample-mc-71-matchup

Source: anonymized public game, charge_or_recharge, confusion, forfeit, screens, tailwind. Question: Does Meowscarada beat Archaludon one on one?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 2, actionable 3, specific 3, consistent 1, honest 2. Issues: ['invented damage calculations', 'ignores battle context', 'contradicts log order']

> ### Result:
> Player A won the match, and Player B forfeited, resulting in a score of 1-3.
>
> ### Matchup Analysis: Meowscarada vs. Archaludon
> In a one-on-one scenario between Meowscarada and Archaludon, it is important to analyze their respective moves, abilities, and speeds:
>
> 1. **Speed Order**: Meowscarada, with a speed of 288, is faster than Archaludon, which has a speed of 150. This allows Meowscarada to move first in a head-to-head matchup.
>
> 2. **Damage Potential**: 
>    - **Meowscarada's Best Move**:
>      - **Thunder Punch** deals 13.8% to 16.2% damage to Archaludon. This move is not capable of achieving a KO but can gradually wear down Archaludon.
>    - **Archaludon's Best Move**:
>      - **Aura Sphere** guarantees a 2HKO on Meowscarada, dealing 78.4% to 92.8% damage. This means that Archaludon could knock out Meowscarada in two hits.
>
> 3. **Outcome**: 
>    - Given that Meowscarada cannot secure a knockout against Archaludon with any of its moves and Archaludon can must certainly knock out Meowscarada in two hits, it's clear that Archaludon has a decisive advantage in this matchup.
>
> ### Conclusion:
> In a direct one-on-one encounter, Archaludon decisively defeats Meowscarada due to its high damage output and guaranteed knock-out potential, while Meowscarada lacks the capability to achieve a knockout against Archaludon.

### bo1-sample-mc-72-set

Source: anonymized public game, mirror, recoil_knockout, short, tailwind. Question: Which item and moveset would help Player B's Delphox most?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 4, specific 4, consistent 5, honest 3. Issues: ['Life Orb not grounded', 'Expanding Force needs Psychic Terrain', 'Nasty Plot setup not grounded']

> ### Result
> Winner: Player A. Score — Player A lost 1; Player B lost 4.
>
> ### Moveset and Item Recommendations for Delphox
> To improve Player B's Delphox performance, consider the following moveset and item adjustments based on the current metagame trends and usage:
>
> 1. **Item: Life Orb**
>    - Life Orb is currently the most used item for Delphox, providing a significant boost to its damage output without compromising its bulk too much. This will allow Delphox to hit harder while maintaining its attacking capabilities.
>
> 2. **Recommended Moveset:**
>    - **Expanding Force**: This is a strong STAB move that benefits from Delphox's high Special Attack and can hit both targets in a doubles format when terrain is set. It has great synergy with teammates that can set Psychic Terrain.
>    - **Heat Wave**: As a dual-type attack, Heat Wave allows Delphox to hit Steel and Bug types effectively, while also providing useful burn chance. It's particularly beneficial in doubles for hitting both opponents.
>    - **Protect**: This move is essential for surviving critical turns and avoiding damage. Protect has been widely used to shield Delphox from potentially lethal hits, as seen in the current match where it was used but unfortunately back-to-back.
>    - **Nasty Plot**: This move makes Delphox a significant threat if it can safely set up. Nasty Plot doubles its Special Attack, making its attacks even more formidable. Being a sweeper, Nasty Plot can be key for closing out a match if the opposing threats are handled.
>
> ### Synergy and Strategy
> Delphox generally partners well with Pokémon like **Indeedee-F**, which can set Psychic Terrain to boost Expanding Force and provide defensive support with Follow Me or Helping Hand. Another great teammate would be **Sneasler**, which can Fake Out to provide immediate disruption, allowing Delphox to set up or attack without fear.
>
> ### Current Trends in the Meta
> The analysis also shows that most current sets utilize Modest or Timid natures for maximum Special Attack or Speed, respectively. Common EV spreads include those focused on maximizing Special Attack and Speed, ensuring Delphox can outspeed and outmatch other threats. 
>
> In summary, utilizing Life Orb and the recommended moveset can significantly enhance Delphox's effectiveness in battle, improving synergy with its teammates and leveraging its sweeping potential in the current metagame.

### bo1-sample-mc-73-usage

Source: anonymized public game, ally_switch, mirror, terrain, trick_room. Question: Which items does Staraptor usually run in this metagame?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 1, actionable 1, specific 1, consistent 5, honest 1. Issues: ['ungrounded_item_claims', 'ungrounded_moveset_claims', 'ungrounded_synergy_claims']

> ## Result
>
> Player B won the match with a score of 4-3 against Player A.
>
> ## Item Usage for Staraptor in the Current Metagame
>
> In the current metagame for VGC 2026 (Reg M-C), Staraptor predominantly runs **Choice Scarf** as its item. This is confirmed by the usage statistics, where 99.2% of Staraptor users opt for this item. The Choice Scarf allows Staraptor to outspeed opposing threats, enabling it to capitalize on its high offensive power.
>
> Other items like **Life Orb** (0.2%) and **Focus Sash** (0.1%) are rarely used in comparison. The standard moveset typically includes **Brave Bird**, **Final Gambit**, **Close Combat**, and **U-turn**, where Brave Bird is notably effective against vulnerable opponents due to its high damage output.
>
> ## Insights into Staraptor’s Role
>
> Staraptor plays a significant role in hyper offense teams, often being paired with Pokémon like Farigiraf and Kingambit. The synergy provided by these partners complements Staraptor's aggressive playstyle, while its access to powerful moves allows it to deal substantial damage early in battles.
>
> In conclusion, if you aim to include Staraptor in your team, the **Choice Scarf** is almost universally the best item to leverage its speed and attack potential effectively.

### bo1-sample-mc-74-turning

Source: anonymized public game, charge_or_recharge, forfeit, short, survived_on_1, terrain. Question: What was the turning point of this game and what should the loser have done differently?

Facts: 13, problems none, unread none. Shown: ['P1', 'P2', 'P4', 'L1', 'L2']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': "Selection A identifies the turning point with Raichu's crucial blocks and suggests what the loser could have done differently."}.

> ### Result
> Player A forfeited. Player B won. At the end, Player A had lost 2 and Player B had lost 2 Pokemon. The game lasted 5 turns.
>
> ### Key plays
> - **Turn 1:** Player A's Raichu used Zap Cannon: Player B's Pelipper was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 4:** Player B's Basculegion-F used Muddy Water: Player A's Raichu blocked it; Player A's Rillaboom was knocked out from 6% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 5:** Player B's Archaludon used Electro Shot: Player A's Raichu was knocked out from 48% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 2 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player A's Raichu used Zap Cannon into Player B's Basculegion-F. **Why:** It was blocked by Protect.
> - **Turn 4:** Player B's Archaludon used Electro Shot into Player A's Raichu. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-75-coach_loser

Source: anonymized public game, tailwind. Question: Coach the losing player: what should they change in their leads, their moves and their use of Protect and speed control to win this matchup next time? Ground every recommendation in this game.

Facts: 18, problems none, unread none. Shown: ['P1', 'P2', 'P4', 'L1', 'L2', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B provides specific recommendations for improving targeting and move choices, which are crucial for the player's strategy."}.

> ### Result
> Player A won. At the end, Player A had lost 0 and Player B had lost 4 Pokemon. The game lasted 7 turns.
>
> ### Leads
> Player A led Baxcalibur and Pawmot; Player B led Absol and Skarmory. By the end of turn 1, Player A had lost 0 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 3:** Player A's Pawmot used Mach Punch: Player B's Skarmory was knocked out from 15% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 4:** Player A's Baxcalibur used Ice Shard: Player B's Absol was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 0 and Player B had lost 2 Pokemon.
> - **Turn 6:** Player A's Basculegion used Aqua Jet: Player B's Blaziken was knocked out from 84% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 0 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Absol used Close Combat into Player A's Baxcalibur. **Why:** It was blocked by Protect.
> - **Turn 3:** Player B's Absol used Shadow Claw into Player A's Baxcalibur. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Basculegion next time. **Why:** It made 2 of the 4 knockouts against Player B (Aqua Jet on turn 6, Wave Crash on turn 7).
> - **Turn 3:** Player B's Absol could have aimed Shadow Claw at Player A's Pawmot. **Why:** The engine projected 91.8-108.8% damage. The target had 58% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-76-decisions

Source: anonymized public game, forfeit, screens, short, skill_swap. Question: Which decisions by each player were the best and the worst, and why? Include targeting and Protect choices.

Facts: 10, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': "Selection A focuses on specific decisions and their outcomes, including targeting and Protect choices, which directly answers the player's question."}.

> ### Result
> Player A forfeited. Player B won. At the end, Player A had lost 3 and Player B had lost 0 Pokemon. The game lasted 5 turns.
>
> ### Key plays
> - **Turn 4:** Player B's Gholdengo used Shadow Ball: Player A's Runerigus was knocked out from 78% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 5:** Player B's Gholdengo used Shadow Ball: Player A's Venusaur was knocked out from 55% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 3 and Player B had lost 0 Pokemon.
> - **Turn 5:** Player B's Excadrill used Iron Head: Player A's Grimmsnarl was knocked out from 14% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 3 and Player B had lost 0 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player A's Venusaur used Giga Drain into Player B's Tyranitar. **Why:** It was blocked by Protect.
> - **Turn 2:** Player A's Grimmsnarl used Parting Shot into Player B's Excadrill. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Whole game:** Plan for Player B's Gholdengo next time. **Why:** It made 2 of the 3 knockouts against Player A (Shadow Ball on turn 4, Shadow Ball on turn 5).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-77-general

Source: anonymized public game, forfeit, trick_room. Question: (empty: general review)

Facts: 17, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A highlights the key knockouts and the impact of Baxcalibur, which were crucial to Player B's victory."}.

> ### Result
> Player A forfeited. Player B won. At the end, Player A had lost 3 and Player B had lost 2 Pokemon. The game lasted 7 turns.
>
> ### Key plays
> - **Turn 3:** Player B's Baxcalibur used Glaive Rush: Player A's Charizard was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 1 and Player B had lost 2 Pokemon.
> - **Turn 4:** Player B's Baxcalibur used Glaive Rush: Player A's Greninja was knocked out from 75% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 2 and Player B had lost 2 Pokemon.
> - **Turn 5:** Player B's Baxcalibur used Glaive Rush: Player A's Sableye was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 3 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player A's Greninja used Dark Pulse into Player B's Farigiraf. **Why:** It was blocked by Protect.
> - **Turn 5:** Player A's Sableye used Recover. **Why:** The move failed.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Baxcalibur next time. **Why:** It made 3 of the 3 knockouts against Player A (Glaive Rush on turn 3, Glaive Rush on turn 4, Glaive Rush on turn 5).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-78-why_lost

Source: anonymized public game, screens, terrain. Question: Why did Player B lose this game?

Facts: 14, problems none, unread none. Shown: ['P2', 'P4', 'P10', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B highlights key knockouts and failed moves that directly contributed to Player B's loss."}.

> ### Result
> Player A won. At the end, Player A had lost 3 and Player B had lost 4 Pokemon. The game lasted 7 turns.
>
> ### Turning point
> **Turn 1.** After turn 1 Player A led 4 Pokemon to 4 (390% against 313% total HP); no earlier turn held a clear lead, so this moved it the most. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 1:** Player A's Swampert used Muddy Water: Player B's Indeedee lost 40% HP; Player B's Ninetales-Alola lost 47% HP. **Why:** One action took 47% of an opponent's HP.
> - **Turn 4:** Player A's Arcanine-Hisui used Head Smash: Player B's Charizard was knocked out from 63% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 1 and Player B had lost 2 Pokemon.
> - **Turn 6:** Player A's Gardevoir used Hyper Voice: Player B's Incineroar lost 50% HP; Player B's Indeedee was knocked out from 43% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 3 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 3:** Player B's Ninetales-Alola used Aurora Veil. **Why:** The move failed.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Arcanine-Hisui next time. **Why:** It made 2 of the 4 knockouts against Player B (Flare Blitz on turn 3, Head Smash on turn 4).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-79-leads

Source: anonymized public game, charge_or_recharge, disable, encore, hazards, mirror, survived_on_1, taunt. Question: Were Player B's leads right for this game, and what else could they have led?

Facts: 13, problems none, unread none. Shown: ['P1', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides more relevant information about Player B's leads and their effectiveness."}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 7 turns.
>
> ### Leads
> Player A led Glimmora and Sableye; Player B led Basculegion and Pelipper. By the end of turn 1, Player A had lost 0 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 2:** Player A's Glimmora used Power Gem: Player B's Pelipper was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 0 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Basculegion used Wave Crash into Player A's Glimmora. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Swampert next time. **Why:** It made 3 of the 4 knockouts against Player B (High Horsepower on turn 5, High Horsepower on turn 6, Wave Crash on turn 7).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-80-protect

Source: anonymized public game, encore, forfeit. Question: Which uses of Protect mattered most in this game?

Facts: 8, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'C1']. Needs missed: none. Selection judge: {'preferred': 'tie', 'reason': 'Neither selection addresses the question about the uses of Protect.'}.

> ### Result
> Player B forfeited. Player A won. At the end, Player A had lost 0 and Player B had lost 3 Pokemon. The game lasted 6 turns.
>
> ### Key plays
> - **Turn 1:** Player A's Malamar used Knock Off: Player B's Sinistcha was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 4:** Player A's Whimsicott used Moonblast: Player B's Pelipper was knocked out from 41% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 0 and Player B had lost 2 Pokemon.
> - **Turn 5:** Player A's Malamar used Superpower: Player B's Kingambit was knocked out from 20% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 0 and Player B had lost 3 Pokemon.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Malamar next time. **Why:** It made 2 of the 3 knockouts against Player B (Knock Off on turn 1, Superpower on turn 5).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*
