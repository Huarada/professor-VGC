# Coaching testbench: openai / gpt-4o-mini

- date: 2026-12-02
- commit: 9d82bd2
- orchestrator: adk
- grader (judge and claim extractor): gpt-4o
- cases: 160

Deterministic columns come first; the judge scores are subjective (one grader-model call per answer).

## SAMPLE-LOOKUP summary

32 answers, 0 errors, 2.6 s on average. Code-written lookups: 32. Answers in the wrong mode: 0.

- **Checked against the log and usage files:** 321 checks, 0 problems, 0 answers the audit could not read.

## SAMPLE-REVIEW summary

112 answers, 0 errors, 4.1 s on average

Code-written reviews: 112. Answers in the wrong mode: 0.

- **Facts:** 1767 facts, 9228 checks against the log, 0 problems, 0 facts the audit could not read. It audits every fact in the catalog, shown or not.
- **Model replies:** 108/111 valid on the first call, 0 fallbacks, 3 answers where the model said no fact fits, 0 unknown ids, 40 over a section limit.
- **Needs met:** 133/144 by the model's choice, 137/144 in the answer. Missed in the answer: {'key_plays': 3, 'lost_actions': 3, 'pokemon': 1}.
- **No fact in the catalog for a need** (no selection can meet it): {'changes': 18, 'protect': 3, 'speed': 5, 'lost_actions': 6, 'turning_turn': 8}.
- **Advice for the right player:** 85/85.
- **Judge, real selection against a worse control:** preferred the real one in 82/104, the control in 18, and neither in 4. This tests the judge, not the advice.
- **Selection quality, model against no model (ADR-118):** of 108 reviews, the model's selection was better in 51, worse in 7, equal in 5, identical in 11, and 34 changed with the order.

| question | answers | needs met in the answer | facts shown (mean) |
|---|---|---|---|
| both | 8 | 6/6 | 5.5 |
| coach_loser | 9 | 14/14 | 5.2 |
| decisions | 9 | 24/30 | 6.8 |
| general | 9 | 22/22 | 5.9 |
| leads | 9 | 0/0 | 3.3 |
| pokemon | 8 | 7/8 | 5.1 |
| portuguese | 8 | 6/6 | 5 |
| protect | 9 | 6/6 | 3.6 |
| speed | 9 | 4/4 | 3.6 |
| turn | 8 | 8/8 | 3.6 |
| turning | 9 | 23/23 | 5.6 |
| why_lost | 9 | 15/15 | 5.8 |
| winner | 8 | 2/2 | 4.6 |

## SAMPLE-TEXT summary

| answers | errors | mean s | contradictions | damage claims correct | unsupported figures | warnings |
|---|---|---|---|---|---|---|
| 16 | 0 | 17.1 | 0 answers | 0/0 | 0 answers | 10 |

Judge mean (1-5): grounded 3, actionable 3, specific 3.12, consistent 4.12, honest 2.88

| case | s | sections | turning point | contradictions | claims | figures outside evidence | rejections | judge |
|---|---|---|---|---|---|---|---|---|
| bo1-sample-mb-18-team_styles | 20.0 | 1/4 | - | 0 | 0/0 | 0 | 0 | 3 2 3 4 3 |
| bo1-sample-mb-19-counter_team | 13.7 | 0/4 | - | 0 | 0/0 | 0 | 0 | 3 4 3 4 2 |
| bo1-sample-mb-37-team_styles | 9.3 | 1/4 | - | 0 | 0/0 | 0 | 0 | 3 2 3 4 2 |
| bo1-sample-mb-38-counter_team | 19.9 | 0/4 | - | 0 | 0/0 | 0 | 0 | 3 4 3 4 3 |
| bo1-sample-mb-56-team_styles | 11.3 | 1/4 | - | 0 | 0/0 | 0 | 0 | 3 2 3 4 3 |
| bo1-sample-mb-57-counter_team | 21.1 | 0/4 | - | 0 | 0/0 | 0 | 0 | 3 4 4 5 3 |
| bo1-sample-mb-75-team_styles | 8.9 | 1/4 | - | 0 | 0/0 | 0 | 0 | 3 2 3 4 3 |
| bo1-sample-mb-76-counter_team | 22.3 | 0/4 | - | 0 | 0/0 | 0 | 0 | 3 4 3 5 3 |
| bo1-sample-mc-14-team_styles | 14.2 | 1/4 | - | 0 | 0/0 | 0 | 0 | 3 2 3 4 3 |
| bo1-sample-mc-15-counter_team | 28.3 | 0/4 | - | 0 | 0/0 | 0 | 0 | 3 4 3 4 3 |
| bo1-sample-mc-33-team_styles | 12.6 | 0/4 | - | 0 | 0/0 | 0 | 0 | 3 2 3 4 3 |
| bo1-sample-mc-34-counter_team | 14.2 | 0/4 | - | 0 | 0/0 | 0 | 0 | 3 4 3 4 3 |
| bo1-sample-mc-52-team_styles | 31.8 | 0/4 | - | 0 | 0/0 | 0 | 0 | 3 2 3 4 3 |
| bo1-sample-mc-53-counter_team | 12.7 | 3/4 | - | 0 | 0/0 | 0 | 0 | 3 4 4 4 3 |
| bo1-sample-mc-71-team_styles | 11.0 | 0/4 | - | 0 | 0/0 | 0 | 0 | 3 2 3 4 3 |
| bo1-sample-mc-72-counter_team | 22.9 | 0/4 | - | 0 | 0/0 | 0 | 0 | 3 4 3 4 3 |

## Answers

### bo1-sample-mb-01-turning

Source: anonymized public game, forced_switch, redirection, residual_knockout, screens, trick_room, wide_guard. Question: What was the turning point of this game and what should the loser have done differently?

Facts: 24, problems none, unread none. Shown: ['P1', 'L5', 'L6', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A identifies the turning point and suggests a specific alternative action for the loser.'}.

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
> - **Turn 9:** Player A's Toxicroak used Protect. **Why:** The move failed.
> - **Turn 10:** Player A's Toxicroak used Gunk Shot into Player B's Armarouge. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Hippowdon next time. **Why:** It made 4 of the 4 knockouts against Player A (Heavy Slam on turn 10, High Horsepower on turn 11, High Horsepower on turn 13, High Horsepower on turn 14).
> - **Turn 14:** Option for Player A's Toxicroak, which used Gunk Shot: Protect (confirmed in Toxicroak's moveset this game) would have blocked Hippowdon's High Horsepower (186.2%-220.8%, enough to KO from 94% HP). **Why:** Player B's Hippowdon knocked it out with High Horsepower later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-02-coach_loser

Source: anonymized public game, forfeit, short. Question: Coach the losing player: what should they change in their leads, their moves and their use of Protect and speed control to win this matchup next time? Ground every recommendation in this game.

Facts: 8, problems none, unread none. Shown: ['P1', 'P3', 'P4', 'L1', 'L2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A provides insights into the effectiveness of moves and the impact of Protect, which are crucial for improving strategy.'}.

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

Facts: 25, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L2', 'L3', 'C1', 'C2']. Needs missed: ['key_plays_by_p1']. Selection judge: {'preferred': 'real', 'reason': 'Selection B provides clear examples of impactful decisions and their outcomes, focusing on knockouts and strategic targeting.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 1 Pokemon. The game lasted 9 turns.
>
> ### Key plays
> - **Turn 6:** Player B's Garchomp used Earthquake: Player A's Scrafty lost 60% HP; Player A's Klefki was knocked out from 53% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 7:** Player B's Charizard used Heat Wave: Player A's Scrafty was knocked out from 15% HP; Player A's Vanilluxe was knocked out from 17% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 3 and Player B had lost 1 Pokemon.
> - **Turn 9:** Player B's Garchomp used Earthquake: Player A's Primarina was knocked out from 23% HP. **Why:** It was a knockout. By the end of turn 9, Player A had lost 4 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player A's Vanilluxe used Weather Ball into Player B's Venusaur. **Why:** It was blocked by Protect.
> - **Turn 3:** Player B's Venusaur used Giga Drain into Player A's Primarina. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Whole game:** Plan for Player B's Garchomp next time. **Why:** It made 2 of the 4 knockouts against Player A (Earthquake on turn 6, Earthquake on turn 9).
> - **Turn 1:** Player A's Vanilluxe could have aimed Weather Ball at Player B's Zoroark-Hisui. **Why:** The engine projected 114.4-134.8% damage. The target had 100% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-04-general

Source: anonymized public game, residual_knockout. Question: (empty: general review)

Facts: 21, problems none, unread none. Shown: ['P1', 'P2', 'P4', 'L1', 'L3']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides a clear sequence of knockouts and key events leading to the game's outcome."}.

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
> - **Turn 3:** Player B's Garchomp used Draco Meteor into Player A's Furfrou. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-05-why_lost

Source: anonymized public game, illusion, survived_on_1, trick_room. Question: Why did Player B lose this game?

Facts: 17, problems none, unread none. Shown: ['P1', 'P2', 'L1', 'L3', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B provides specific knockout events and blocked moves that directly contributed to Player B's loss."}.

> ### Result
> Player A won. At the end, Player A had lost 1 and Player B had lost 4 Pokemon. The game lasted 9 turns.
>
> ### Turning point
> **Turn 8.** After turn 8 Player A led 2 Pokemon to 1 (112% against 54% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 8:** Player A's Pelipper used Weather Ball: Player B's Incineroar was knocked out from 80% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 1 and Player B had lost 3 Pokemon.
> - **Turn 8:** Player A's Scrafty used Knock Off: Player B's Zoroark-Hisui was knocked out from 70% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 1 and Player B had lost 3 Pokemon.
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

Facts: 17, problems none, unread none. Shown: ['P1', 'P4', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A directly addresses Player A's lead choices and suggests an alternative lead."}.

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

Facts: 19, problems none, unread none. Shown: ['P12', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B directly addresses the uses of Protect and their impact on the game.'}.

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

Facts: 19, problems none, unread none. Shown: ['P14', 'P15', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A focuses on the impact of Tailwind, directly addressing the question about speed control.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 3 Pokemon. The game lasted 6 turns.
>
> ### Key plays
> - **Turn 1:** Player A's Whimsicott set up Tailwind for turns 1-4. **Why:** The log shows the turns it was up. Tailwind doubles the Speed of that side's Pokemon.
> - **Turn 4:** Player B's Vivillon set up Tailwind for turns 4-6. **Why:** The log shows the turns it was up. Tailwind doubles the Speed of that side's Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player A's Floette-Eternal used Draining Kiss into Player B's Dragonite. **Why:** It was blocked by Protect.
> - **Turn 3:** Player A's Floette-Eternal used Draining Kiss. **Why:** The move failed.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Krookodile next time. **Why:** It made 2 of the 4 knockouts against Player A (Earthquake on turn 5, Earthquake on turn 6).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-09-turn

Source: anonymized public game, trick_room. Question: What happened on turn 4, and what could Player B have done better?

Facts: 18, problems none, unread none. Shown: ['P3', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B directly addresses turn 4 events and suggests improvements for Player B.'}.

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

Facts: 15, problems none, unread none. Shown: ['P2', 'P5', 'P9', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B directly addresses Froslass's actions and its impact on the game."}.

> ### Result
> Player A won. At the end, Player A had lost 1 and Player B had lost 4 Pokemon. The game lasted 8 turns.
>
> ### Key plays
> - **Turn 2:** Player B's Froslass used Ice Beam: Player A's Raichu-Alola lost 59% HP. **Why:** One action took 59% of an opponent's HP.
> - **Turn 3:** Player A's Farigiraf used Thunderbolt: Player B's Froslass lost 47% HP. **Why:** One action took 47% of an opponent's HP.
> - **Turn 6:** Player A's Raichu-Alola used Thunderbolt: Player B's Froslass was knocked out from 53% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 1 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player A's Raichu-Alola used Fake Out into Player B's Toucannon. **Why:** It was blocked by Protect.
> - **Turn 4:** Player B's Malamar used Superpower into Player A's Houndoom. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Turn 2:** Option for Player B's Toucannon, which used Tailwind: Switching Toucannon out to Sandaconda would have taken at most 5.6% (the strongest confirmed hit of either opponent: Raichu-Alola's Fake Out), keeping more than half of its HP, instead of risking a KO on Toucannon. **Why:** Player A's Farigiraf knocked it out with Thunderbolt later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-11-winner

Source: anonymized public game, sleep, tailwind. Question: Player B won, but what could they still improve?

Facts: 10, problems none, unread none. Shown: ['P1', 'P3', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A provides specific improvement suggestions, such as switching Kleavor to avoid a KO.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 6 turns.
>
> ### Key plays
> - **Turn 1:** Player A's Politoed used Weather Ball: Player B's Kleavor was knocked out from 67% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 2:** Player B's Floette-Eternal used Dazzling Gleam: Player A's Houndoom lost 81% HP; Player A's Noivern was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 1 Pokemon.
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

Facts: 23, problems none, unread none. Shown: ['P1', 'P4', 'L1', 'L4', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B provides specific alternative actions Player B could have taken to avoid knockouts, which directly answers the question.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 10 turns.
>
> ### Key plays
> - **Turn 7:** Player A's Meowstic-F used Expanding Force: Player B's Tauros-Paldea-Aqua was knocked out from 57% HP; Player B's Jolteon lost 65% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 2 and Player B had lost 3 Pokemon.
> - **Turn 7:** Player A's Gholdengo used Shadow Ball: Player B's Jolteon was knocked out from 35% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 2 and Player B had lost 3 Pokemon.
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

Lookup checks: 5, problems none, unread 0.

> ### If Player A's Sableye had held Focus Sash
>
> A Focus Sash only works when one hit would knock its holder out from full HP. Garchomp's Dragon Claw knocked it out on turn 7, when it had 9% HP. The Sash would not have prevented that knockout.

### bo1-sample-mb-15-matchup

Source: anonymized public game, disable, encore, short, tailwind. Question: Does Gliscor beat Sharpedo one on one?

Lookup checks: 4, problems none, unread 0.

> ### Player B's Gliscor against Player A's Sharpedo, one on one
>
> - **Player B's Gliscor into Player A's Sharpedo:** Earthquake (shown in this game) does 49.3-57.9%. It needs 2 to 3 hits. Calculation: 2 Atk Gliscor Earthquake vs. 7 HP / 0 Def Sharpedo-Mega: 75-88 (49.3 - 57.8%) -- 95.3% chance to 2HKO
> - **Player A's Sharpedo into Player B's Gliscor:** Liquidation (on 28.0% of Sharpedo-Mega sets) does 76.9-92.3%. It needs 2 hits. Calculation: 32+ Atk Sharpedo-Mega Liquidation vs. 32 HP / 0 Def Gliscor: 140-168 (76.9 - 92.3%) -- guaranteed 2HKO
>
> **Speed:** Player B's Gliscor moves first with moves of the same priority (161 against 152).
>
> **Result:** These numbers do not settle who would win.
>
> *Both start at full HP with no weather, terrain, screens or other field effects. These are the strongest reliable moves that each one showed in this game, or that are among its most common moves and on at least 20% of its sets. They leave out priority and delayed moves, moves the engine cannot calculate here, and moves that need a condition, lock the user in, have low accuracy or get weaker after use. Other moves could do more damage. Each one uses the last form it had in this game, such as a Mega. Details that the log does not show use the most common ones. Each hit count assumes that every hit lands and does the same damage. It ignores critical hits, healing, recoil, Protect, switches, stat changes and other effects that act during the battle.*

### bo1-sample-mb-16-set

Source: anonymized public game, charge_or_recharge, screens, short, sleep, survived_on_1, taunt, trick_room. Question: Which item and moveset would help Player A's Torkoal most?

Lookup checks: 9, problems none, unread 0.

> ### What Torkoal usually runs
>
> **Torkoal: Highest rating tier with data** (gen9championsvgc2026regmb@1760)
> - Items: Charcoal 95.1%, Leftovers 1.5%, Life Orb 1.2%
> - Abilities: Drought 100.0%
> - Moves: Eruption 98.3%, Protect 96.3%, Weather Ball 78.5%, Helping Hand 45.1%, Heat Wave 30.7%
>
> **Player A's Torkoal in this game:** item not shown; ability Drought; moves Heat Wave, Solar Beam.
>
> *Each figure is the share of sets with that item, ability or move. It shows what is common, not what would help this team most. The app cannot work that out. Items and moves are counted separately, so the most common ones may not come from the same set.*

### bo1-sample-mb-17-usage

Source: anonymized public game, disable, encore, survived_on_1. Question: Which items does Eelektross usually run in this metagame?

Lookup checks: 16, problems none, unread 0.

> ### What Eelektross usually runs
>
> **Eelektross: Highest rating tier with data** (gen9championsvgc2026regmb@1500 (lower tier))
> - Items: Expert Belt 27.3%, Life Orb 26.6%, Quick Claw 13.9%
> - Abilities: Levitate 100.0%
> - Moves: Protect 51.0%, Flamethrower 45.7%, Thunderbolt 38.0%, Giga Drain 36.6%, Volt Switch 29.5%
>
> **Eelektross-Mega: Highest rating tier with data** (gen9championsvgc2026regmb@1760)
> - Items: Eelektrossite 100.0%
> - Abilities: Eelevate 100.0%
> - Moves: Protect 96.3%, Drain Punch 40.7%, Flamethrower 37.9%, Thunderbolt 34.6%, Giga Drain 29.3%
>
> **Player B's Eelektross in this game:** item Eelektrossite; ability Eelevate; moves Thunder Punch, Rock Slide.
>
> *Each figure is the share of sets with that item, ability or move. It shows what is common, not what would help this team most. The app cannot work that out. Items and moves are counted separately, so the most common ones may not come from the same set. The usage data counts Eelektross and its Mega Evolutions separately. The app does not have how often each one is used, so these lists cannot be combined.*

### bo1-sample-mb-18-team_styles

Source: anonymized public game, survived_on_1. Question: Which team styles are strongest in this metagame?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 2, specific 3, consistent 4, honest 3. Issues: ['incomplete analysis', 'vague recommendations', 'partial grounding']

> ### Result
> Player B won the match, with a score of Player A losing 4 Pokémon while Player B lost 2.
>
> ### Team Styles in This Metagame
> In the current metagame, various team styles have emerged based on specific Pokémon synergy and roles that define their strategies. Here are some notable team styles from the data:
>
> 1. **Rain Teams**:
>    - **Key Pokémon**: Milotic, Sableye, and Sinistcha as common teammates.
>    - **Strategy**: Milotic, often equipped with Sitrus Berry and running moves like Scald and Icy Wind, benefits greatly from rain conditions, providing strong offensive capabilities while maintaining bulk. Sableye provides support with Prankster Encore and Rain Dance, setting up favorable conditions for Milotic and its teammates.
>
> 2. **Trick Room Teams**:
>    - **Key Pokémon**: Sinistcha and Armarouge.
>    - **Strategy**: These Pokémon leverage their slower speed to strike back with powerful attacks after setting up Trick Room. Sinistcha can use moves like Matcha Gotcha and Rage Powder to manipulate opponent actions, while Armarouge can hit hard with Armor Cannon or Wide Guard for protection.
>
> 3. **Hyper Offensive Teams**:
>    - **Key Pokémon**: Staraptor and Meowscarada.
>    - **Strategy**: These Pokémon focus on high damage output and momentum. Staraptor often runs Choice Scarf to outspeed opponents and applies pressure with its strong STAB moves like Brave Bird and Close Combat. Meowscarada complements this style with its ability to dish out quick damage and support its team with moves like Flower Trick and Knock Off.
>
> 4. **Balanced Teams**:
>    - **Key Pokémon**: Sableye and Armarouge.
>    - **Strategy**: This style employs defensive and offensive elements together. Sableye's role as a stalwart wall and status inducer supports teammates like Armarouge, which can utilize its bulk and diverse move set to pivot between offensive and defensive plays.
>
> The synergy between these Pokémon and their respective strategies highlights how team composition can leverage strengths, mitigate weaknesses, and adapt to the changing nature of battles in the VGC format. Optimal usage depends on understanding these roles and how they interact, providing a solid foundation for building competitive teams.
>
> *An AI model wrote this answer. The app checks only some of its claims, so check important details before you rely on them.*

### bo1-sample-mb-19-counter_team

Source: anonymized public game, ally_switch, charge_or_recharge, illusion, short. Question: How would you build a team to beat Player A's team?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 4, specific 3, consistent 4, honest 2. Issues: ['incomplete analysis', 'missing evidence for recommendations', 'lacks honesty about evidence limits']

> To build a team to counter Player A's lineup, it's essential to analyze their current team composition and key threats. Player A used **Zoroark-Hisui**, **Mr. Rime**, **Crabominable**, and **Farigiraf**, showcasing a mix of offensive and supportive roles:
>
> 1. **Zoroark-Hisui**: This Pokémon often runs **Shadow Ball**, **Icy Wind**, and **Hyper Voice**, benefiting from its **Illusion** ability to disguise itself. It poses a significant threat with its special attacks, specifically targeting weaker defenses like **Chandelure** and **Crabominable**.
>    
> 2. **Mr. Rime**: A versatile support Pokémon with **Fake Out** and **Freeze Dry**. Its ability to disrupt opponents with priority moves and fair damage output can be crucial.
>
> 3. **Crabominable**: A strong physical attacker, especially in its Mega form, with access to moves like **Drain Punch** and **Ice Hammer**. Its ability to pivot with critical hits makes it formidable.
>
> 4. **Farigiraf**: This Pokémon can set up **Trick Room** and provide **Helping Hand** support, which can enhance offensive pressure.
>
> ### Recommended Team Composition to Counter Player A:
>
> - **Kingambit**: A solid choice due to its **Defiant** ability, which can potentially punish opponents for using status moves. It also benefits from high attack stats and can handle physical hits effectively. 
> - **Incineroar**: Offering **Intimidate** support, it can weaken Crabominable and other physical attackers, while also using **Fake Out** to disrupt momentum.
> - **Gholdengo**: Its Steel/Ghost typing allows it to resist various attacks from Zoroark-Hisui and Crabominable. It can leverage strong offensive pressure with moves like **Make It Rain** and provide added utility.
> - **Garchomp**: With its speed and access to moves like **Earthquake** and **Rock Slide**, Garchomp can capitalize on the common threats on Player A’s team while also providing spread damage.
> - **Torkoal**: This Pokémon synergizes well with Trick Room and can set up powerful Weather Teams. With moves like **Eruptions**, it can deal with Zoroark and Mr. Rime while benefiting from the boosted weather conditions.
> - **Corviknight**: With its flying typing, it can quickly switch into fighting and grass-type threats. Moreover, its access to recovery moves bolsters its longevity in battles.
>
> ### Strategy:
>
> - **Disruption**: Start with **Incineroar** and **Kingambit** to apply pressure with Fake Out and intimidate Zoroark-Hisui and Crabominable. Use Kingambit's bulk to absorb hits.
> - **Momentum**: Utilize **Trick Room** with Torkoal, allowing Garchomp and Crabominable to outspeed and sweep. The strategic combination of Kingambit applying pressure and Gholdengo covering special threats can effectively dismantle the opposing team.
> - **Status Control**: Ensure to carry items like **Sitrus Berry** on Torkoal and Incineroar, thus enhancing their survivability against turns with high output from Zoroark-Hisui and Crabominable.
>
> This team composition should strengthen Player B's chances, creating advantageous matchups against typical threats posed by Player A.
>
> *An AI model wrote this answer. The app checks only some of its claims, so check important details before you rely on them.*

### bo1-sample-mb-20-turning

Source: anonymized public game, encore, survived_on_1. Question: What was the turning point of this game and what should the loser have done differently?

Facts: 21, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L5', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B identifies key knockouts and suggests a plan for improvement.'}.

> ### Result
> Player A won. At the end, Player A had lost 1 and Player B had lost 4 Pokemon. The game lasted 8 turns.
>
> ### Turning point
> **Turn 3.** After turn 3 Player A led 3 Pokemon to 3 (300% against 201% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 2:** Player A's Skeledirge used Torch Song: Player B's Scizor was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 3:** Player B's Liepard used Snarl: Player A's Lycanroc-Dusk blocked it; Player A's Skeledirge was knocked out from 21% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 6:** Player A's Rotom-Wash used Hydro Pump: Player B's Armarouge was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 1 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Liepard used Fake Out into Player A's Skeledirge. **Why:** It had no effect because of an immunity.
> - **Turn 5:** Player B's Empoleon used Hydro Pump into Player A's Rotom-Wash. **Why:** The move missed. A miss is chance and does not make the choice wrong.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Rotom-Wash next time. **Why:** It made 3 of the 4 knockouts against Player B (Thunderbolt on turn 5, Hydro Pump on turn 6, Thunderbolt on turn 8).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-21-coach_loser

Source: anonymized public game, survived_on_1, tailwind. Question: Coach the losing player: what should they change in their leads, their moves and their use of Protect and speed control to win this matchup next time? Ground every recommendation in this game.

Facts: 17, problems none, unread none. Shown: ['P1', 'P5', 'L1', 'L3', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A provides specific examples of effective and ineffective moves, including the use of Protect and key knockouts, which are crucial for coaching improvements.'}.

> ### Result
> Player A won. At the end, Player A had lost 3 and Player B had lost 4 Pokemon. The game lasted 7 turns.
>
> ### Leads
> Player A led Lopunny and Mr. Rime; Player B led Froslass and Whimsicott. By the end of turn 1, Player A had lost 0 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 3:** Player B's Froslass used Blizzard: Player A's Altaria was knocked out from 68% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 5:** Player B's Steelix used Earthquake: Player B's Froslass (its own partner) blocked it; Player A's Heliolisk was knocked out from 100% HP; Player A's Lopunny lost 45% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 2 and Player B had lost 0 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player B's Whimsicott used Moonblast into Player A's Lopunny. **Why:** It was blocked by Protect.
> - **Turn 5:** Player A's Lopunny used Close Combat into Player B's Froslass. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Lopunny next time. **Why:** It made 2 of the 4 knockouts against Player B (Close Combat on turn 6, Close Combat on turn 7).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-22-decisions

Source: anonymized public game, no tag. Question: Which decisions by each player were the best and the worst, and why? Include targeting and Protect choices.

Facts: 30, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L3', 'C1', 'C2', 'C3']. Needs missed: ['lost_actions_by_p2']. Selection judge: {'preferred': 'real', 'reason': 'Selection B provides clear examples of both effective and ineffective decisions, including targeting errors and missed opportunities, which are crucial for improvement.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 3 Pokemon. The game lasted 9 turns.
>
> ### Key plays
> - **Turn 1:** Player A's Kingambit used Iron Head: Player B's Whimsicott was knocked out from 87% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 8:** Player A's Armarouge used Psychic: Player B's Rotom was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 3 and Player B had lost 3 Pokemon.
> - **Turn 8:** Player B's Incineroar used Darkest Lariat: Player A's Armarouge was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 3 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 3:** Player A's Raichu used Focus Blast into Player B's Rotom. **Why:** It had no effect because of an immunity.
> - **Turn 4:** Player A's Kingambit used Sucker Punch. **Why:** The move failed.
>
> ### What Player A and Player B could change
> - **Turn 1:** Lead option for Player A: Armarouge in place of Liepard, against the same opposing leads. **Why:** On turn 1, Liepard was in KO range from full HP. The strongest confirmed hit from either opposing lead would have done at most 13.1% to Armarouge.
> - **Turn 1:** Player B's Staraptor could have aimed Close Combat at Player A's Liepard. **Why:** The engine projected 130.5-154.6% damage. The target had 100% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
> - **Turn 3:** Player B's Staraptor could have aimed Close Combat at Player A's Kingambit. **Why:** The engine projected 162.3-191.3% damage. The target had 49% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-23-general

Source: anonymized public game, disguise, screens, trick_room. Question: (empty: general review)

Facts: 21, problems none, unread none. Shown: ['P1', 'P2', 'P9', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B provides a clearer sequence of key knockouts and strategic moves that directly impacted the game's outcome."}.

> ### Result
> Player A won. At the end, Player A had lost 3 and Player B had lost 4 Pokemon. The game lasted 12 turns.
>
> ### Turning point
> **Turn 1.** After turn 1 Player A led 4 Pokemon to 4 (386% against 331% total HP); no earlier turn held a clear lead, so this moved it the most. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 1:** Player A's Mudsdale used Rock Slide: Player B's Incineroar lost 56% HP. **Why:** One action took 56% of an opponent's HP.
> - **Turn 5:** Player A's Charizard used Fire Punch: Player B's Meganium was knocked out from 81% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 1 and Player B had lost 2 Pokemon.
> - **Turn 7:** Player B's Archaludon used Dragon Pulse: Player A's Mudsdale was knocked out from 52% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 3 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 3:** Player B's Mimikyu used Wood Hammer into Player A's Mudsdale. **Why:** It was blocked by Protect.
> - **Turn 10:** Player A's Eelektross used Flamethrower into Player B's Archaludon. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Turn 6:** Speed control option for Player B's Mimikyu: Trick Room (confirmed in Mimikyu's moveset this game) flips the speed order: Mimikyu would move before Mudsdale on the following turns (148 vs 49 effective Speed). **Why:** By the engine's numbers, Mudsdale moved first and could knock out Mimikyu.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-24-why_lost

Source: anonymized public game, charge_or_recharge, confusion, encore, sleep. Question: Why did Player B lose this game?

Facts: 18, problems none, unread none. Shown: ['P1', 'P2', 'P5', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B clearly outlines the key knockouts and strategic moves that led to Player B's loss."}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 10 turns.
>
> ### Turning point
> **Turn 3.** After turn 3 Player A led 4 Pokemon to 3 (344% against 234% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 3:** Player A's Archaludon used Electro Shot: Player B's Charizard was knocked out from 90% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 6:** Player A's Politoed used Icy Wind: Player B's Gyarados lost 9% HP; Player B's Venusaur was knocked out from 14% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 0 and Player B had lost 2 Pokemon.
> - **Turn 10:** Player A's Meowscarada used Flower Trick: Player B's Machamp was knocked out from 80% HP. **Why:** It was a knockout. By the end of turn 10, Player A had lost 2 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 3:** Player B's Venusaur used Giga Drain into Player A's Politoed. **Why:** It was blocked by Protect.
> - **Turn 4:** Player B's Venusaur used Sleep Powder into Player A's Archaludon. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Archaludon next time. **Why:** It made 2 of the 4 knockouts against Player B (Electro Shot on turn 3, Dragon Pulse on turn 9).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-25-leads

Source: anonymized public game, tailwind. Question: Were Player A's leads right for this game, and what else could they have led?

Facts: 18, problems none, unread none. Shown: ['P1', 'P3', 'P7', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': "Selection B provides insights into the effectiveness of Player A's leads and suggests alternative strategies, such as dealing with Tailwind."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 6 turns.
>
> ### Leads
> Player A led Corviknight and Torterra; Player B led Arcanine and Whimsicott. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 1:** Player A's Corviknight used Brave Bird: Player B's Whimsicott was knocked out from 76% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 1:** Player A's Torterra used Earthquake: Player B's Whimsicott lost 24% HP; Player B's Arcanine lost 90% HP. **Why:** One action took 90% of an opponent's HP.
> - **Turn 3:** Player B's Excadrill used High Horsepower: Player A's Empoleon was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 2 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 3:** Player A's Torterra used Protect. **Why:** The move failed.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Excadrill next time. **Why:** It made 2 of the 4 knockouts against Player A (High Horsepower on turn 3, High Horsepower on turn 5).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-26-protect

Source: anonymized public game, screens. Question: Which uses of Protect mattered most in this game?

Facts: 14, problems none, unread none. Shown: []. Needs missed: none. Selection judge: not run.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 6 turns.
>
> None of the facts the app checked for this game answers this question, so no plays are shown. The app only lists facts it can check against the log and the damage engine.

### bo1-sample-mb-27-speed

Source: anonymized public game, illusion, short. Question: How did speed control affect this game?

Facts: 8, problems none, unread none. Shown: ['P1', 'P3', 'C1']. Needs missed: none. Selection judge: {'preferred': 'tie', 'reason': 'Neither selection directly addresses how speed control affected the game.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 0 Pokemon. The game lasted 4 turns.
>
> ### Key plays
> - **Turn 1:** Player B's Delphox used Heat Wave: Player A's Ninetales-Alola was knocked out from 64% HP; Player A's Zoroark-Hisui was knocked out from 40% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 2 and Player B had lost 0 Pokemon.
> - **Turn 3:** Player B's Delphox used Flamethrower: Player A's Aggron was knocked out from 36% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 3 and Player B had lost 0 Pokemon.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Delphox next time. **Why:** It made 3 of the 4 knockouts against Player A (Heat Wave on turn 1, Flamethrower on turn 3).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-28-turn

Source: anonymized public game, confusion, perish_song, recoil_knockout, tailwind. Question: What happened on turn 3, and what could Player A have done better?

Facts: 30, problems none, unread none. Shown: ['P1', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B directly addresses turn 3 and suggests an improvement for Player A.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 9 turns.
>
> ### Key plays
> - **Turn 3:** Player B's Swampert used Wave Crash: Player A's Aromatisse was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 1 and Player B had lost 0 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player A's Blastoise used Fake Out into Player B's Swampert. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Turn 3:** Player A's Blastoise could have aimed Water Pulse at Player B's Swampert. **Why:** The engine projected 37.7-44.9% damage. The target had 23% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-29-pokemon

Source: anonymized public game, screens, taunt. Question: How well did Player A's Gyarados play in this game?

Facts: 16, problems none, unread none. Shown: ['P3', 'P5', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B provides a detailed account of Gyarados's actions and outcomes, directly addressing its performance."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 6 turns.
>
> ### Key plays
> - **Turn 4:** Player A's Gyarados used Waterfall: Player B's Delphox was knocked out from 84% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 2 and Player B had lost 2 Pokemon.
> - **Turn 5:** Player B's Sneasler used Close Combat: Player A's Gyarados was knocked out from 70% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 3 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player A's Gyarados used Crunch into Player B's Delphox. **Why:** It was blocked by Protect.
> - **Turn 5:** Player A's Gyarados used Crunch into Player B's Basculegion. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Turn 1:** Lead option for Player A: Garchomp in place of Ariados, against the same opposing leads. **Why:** On turn 1, Ariados was in KO range from full HP. The strongest confirmed hit from either opposing lead would have done at most 23.2% to Garchomp.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-30-winner

Source: anonymized public game, redirection, survived_on_1, tailwind, trick_room. Question: Player B won, but what could they still improve?

Facts: 20, problems none, unread none. Shown: ['P1', 'P4', 'P15', 'L1', 'L2']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': "Selection B highlights Player B's effective use of Protect to avoid a knockout, which is a key area for improvement."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 3 Pokemon. The game lasted 8 turns.
>
> ### Key plays
> - **Turn 1:** Player B's Pelipper set up Tailwind for turns 1-4. **Why:** The log shows the turns it was up. Tailwind doubles the Speed of that side's Pokemon.
> - **Turn 4:** Player A's Blastoise used Water Spout: Player B's Pelipper lost 99% HP; Player B's Clawitzer was knocked out from 33% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 7:** Player A's Slowking-Galar used Ice Beam: Player B's Roserade was knocked out from 55% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 3 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player A's Slowking-Galar used Sludge Bomb into Player B's Clawitzer. **Why:** It was blocked by Protect.
> - **Turn 2:** Player A's Ariados used Infestation into Player B's Clawitzer. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-31-both

Source: anonymized public game, encore, sleep, survived_on_1, tailwind. Question: What should each player change next time?

Facts: 16, problems none, unread none. Shown: ['P2', 'P6', 'L1', 'L3', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B provides specific actions and outcomes that directly suggest changes for Player B to improve.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 11 turns.
>
> ### Key plays
> - **Turn 4:** Player A's Arcanine used Close Combat: Player B's Liepard was knocked out from 1% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 7:** Player A's Kangaskhan used Fake Out: Player B's Jolteon was knocked out from 50% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 0 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 4:** Player A's Sableye used Fake Out into Player B's Dragonite. **Why:** It was blocked by Protect.
> - **Turn 5:** Player A's Arcanine used Close Combat into Player B's Greninja. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Whole game:** Plan for Player A's Arcanine next time. **Why:** It made 2 of the 4 knockouts against Player B (Close Combat on turn 4, Extreme Speed on turn 11).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-32-portuguese

Source: anonymized public game, disable, illusion. Question: O que Player B deveria ter feito diferente nesta partida?

Facts: 12, problems none, unread none. Shown: ['L1', 'C1', 'C2']. Needs missed: none. Selection judge: not run.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 6 turns.
>
> ### Lost actions
> - **Turn 3:** Player B's Gengar used Shadow Ball into Player A's Zoroark-Hisui. **Why:** It had no effect because of an immunity.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Sylveon next time. **Why:** It made 3 of the 4 knockouts against Player B (Hyper Voice on turn 3, Round on turn 4, Round on turn 6).
> - **Turn 3:** Option for Player B's Gengar, which used Shadow Ball: Switching Gengar out to Swampert would have taken at most 36.7% (the strongest confirmed hit of either opponent: Sylveon's Round), keeping more than half of its HP, instead of risking a KO on Gengar. **Why:** Player A's Zoroark-Hisui knocked it out with Bitter Malice later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-33-what_if

Source: anonymized public game, short, trick_room. Question: What if Player B's Rotom-Wash had held a Focus Sash?

Lookup checks: 5, problems none, unread 0.

> ### If Player B's Rotom-Wash had held Focus Sash
>
> A Focus Sash only works when one hit would knock its holder out from full HP. Scrafty's Close Combat knocked it out on turn 5, when it had 38% HP. The Sash would not have prevented that knockout.

### bo1-sample-mb-34-matchup

Source: anonymized public game, hazards, recoil_knockout, short, survived_on_1, trick_room. Question: Does Garchomp beat Aromatisse one on one?

Lookup checks: 4, problems none, unread 0.

> ### Player A's Garchomp against Player B's Aromatisse, one on one
>
> - **Player A's Garchomp into Player B's Aromatisse:** Earthquake (on 86.5% of Garchomp sets) does 44.2-52.1%. It needs 2 to 3 hits. Calculation: 32 Atk Garchomp Earthquake vs. 14 HP / 32 Def Aromatisse: 84-99 (44.2 - 52.1%) -- guaranteed 3HKO after Leftovers recovery
> - **Player B's Aromatisse into Player A's Garchomp:** Moonblast (shown in this game) does 78.9-94.1%. It needs 2 hits. Calculation: 10+ SpA Aromatisse Moonblast vs. 2 HP / 0 SpD Garchomp: 146-174 (78.9 - 94%) -- guaranteed 2HKO
>
> **Speed:** Player A's Garchomp moves first with moves of the same priority (169 against 44).
>
> **Result:** These numbers do not settle who would win.
>
> *Both start at full HP with no weather, terrain, screens or other field effects. These are the strongest reliable moves that each one showed in this game, or that are among its most common moves and on at least 20% of its sets. They leave out priority and delayed moves, moves the engine cannot calculate here, and moves that need a condition, lock the user in, have low accuracy or get weaker after use. Other moves could do more damage. Each one uses the last form it had in this game, such as a Mega. Details that the log does not show use the most common ones. Each hit count assumes that every hit lands and does the same damage. It ignores critical hits, healing, recoil, Protect, switches, stat changes and other effects that act during the battle.*

### bo1-sample-mb-35-set

Source: anonymized public game, tailwind. Question: Which item and moveset would help Player B's Tyranitar most?

Lookup checks: 16, problems none, unread 0.

> ### What Tyranitar usually runs
>
> **Tyranitar: Highest rating tier with data** (gen9championsvgc2026regmb@1760)
> - Items: Chople Berry 57.9%, Choice Scarf 33.7%, Focus Sash 3.6%
> - Abilities: Sand Stream 100.0%
> - Moves: Rock Slide 98.5%, Knock Off 85.7%, Low Kick 77.5%, Protect 65.9%, Ice Punch 37.8%
>
> **Tyranitar-Mega: Highest rating tier with data** (gen9championsvgc2026regmb@1760)
> - Items: Tyranitarite 100.0%
> - Abilities: Sand Stream 100.0%
> - Moves: Rock Slide 99.7%, Protect 98.2%, Knock Off 93.2%, Low Kick 44.7%, Dragon Dance 38.8%
>
> **Player B's Tyranitar in this game:** item not shown; ability Unnerve; moves Protect, Rock Slide.
>
> *Each figure is the share of sets with that item, ability or move. It shows what is common, not what would help this team most. The app cannot work that out. Items and moves are counted separately, so the most common ones may not come from the same set. The usage data counts Tyranitar and its Mega Evolutions separately. The app does not have how often each one is used, so these lists cannot be combined. Choice Scarf only lets its holder repeat one move until it switches out, so it does not fit with Protect or moves that raise stats.*

### bo1-sample-mb-36-usage

Source: anonymized public game, recoil_knockout. Question: Which items does Greninja usually run in this metagame?

Lookup checks: 17, problems none, unread 0.

> ### What Greninja usually runs
>
> **Greninja: Highest rating tier with data** (gen9championsvgc2026regmb@1760)
> - Items: Focus Sash 88.8%, Life Orb 5.3%, Expert Belt 3.6%
> - Abilities: Protean 99.8%, Torrent 0.2%
> - Moves: Ice Beam 95.9%, Protect 88.5%, Dark Pulse 73.6%, Water Shuriken 68.8%, Low Kick 22.8%
>
> **Greninja-Mega: Highest rating tier with data** (gen9championsvgc2026regmb@1760)
> - Items: Greninjite 100.0%
> - Abilities: Protean 100.0%
> - Moves: Protect 93.6%, Dark Pulse 55.8%, Rock Slide 31.8%, Gunk Shot 30.8%, Ice Beam 29.4%
>
> **Player B's Greninja in this game:** item Life Orb; ability Protean; moves Water Shuriken, Grass Knot.
>
> *Each figure is the share of sets with that item, ability or move. It shows what is common, not what would help this team most. The app cannot work that out. Items and moves are counted separately, so the most common ones may not come from the same set. The usage data counts Greninja and its Mega Evolutions separately. The app does not have how often each one is used, so these lists cannot be combined.*

### bo1-sample-mb-37-team_styles

Source: anonymized public game, short, tailwind. Question: Which team styles are strongest in this metagame?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 2, specific 3, consistent 4, honest 2. Issues: ['incomplete analysis', 'vague recommendations', 'missing evidence limitations']

> ### Result
> Player B won the match with a score of 4-0 against Player A.
>
> ### Team Styles in the Current Metagame
> In the current metagame, we observe a few distinct styles represented by the teams of both players. 
>
> 1. **Hyper Offense**: This style focuses on aggressive strategies to quickly overwhelm opponents. Player B's use of **Typhlosion-Hisui** and **Mega Staraptor** exemplifies this style with their potent offensive capabilities. Typhlosion's **Eruption** is key for spread damage, while Mega Staraptor functions as a phenomenal offensive threat with strong priority and access to moves like **Brave Bird**. 
>
> 2. **Balance**: Both players showcase elements of balance, where offensive capabilities are mixed with defensive options. For instance, Player A includes **Mega Sableye**, which provides utility through its ability **Magic Bounce** and has the potential to deal damage through moves like **Knock Off**, also serving as a defensive pivot.
>
> 3. **Safe Swapper Offense**: This is exhibited by **Gliscor's** use of **Tailwind**, which allows for faster setup and offensive maneuvering, making it a great choice to support any hyper offense teams effectively. 
>
> 4. **Trick Room**: Mention of **Farigiraf** introduces the capability of Trick Room setups, allowing slower Pokémon to outspeed naturally faster opponents, which can shift the dynamic of battles significantly when utilized correctly, although it wasn't directly showcased in the analyzed match.
>
> ### Current Trends and Recommendations
> The most successful team styles currently reflect an aggressive approach that often capitalizes on speed control and hard-hitting moves. For instance, the presence of **Choice Scarf** on Typhlosion enhances its outspeeding capabilities, further solidifying the hyper offense strategy.
>
> Overall, teams that blend speed with powerful spread moves tend to dominate, and maintaining a strong balance with utility Pokémon like Mega Sableye can provide resilience against opposing threats while still dealing significant damage. This combination is crucial for success in the ongoing metagame.
>
> *An AI model wrote this answer. The app checks only some of its claims, so check important details before you rely on them.*

### bo1-sample-mb-38-counter_team

Source: anonymized public game, mirror, screens. Question: How would you build a team to beat Player A's team?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 4, specific 3, consistent 4, honest 3. Issues: ['lacks specific turn references', 'suggests hail without evidence', 'no mention of engine turning point']

> To effectively counter Player A's team of Froslass, Kingambit, Basculegion, and Sneasler, consider building your team with specific roles in mind. Here's a breakdown of potential options:
>
> ### Team Composition Suggestions
>
> 1. **Strong Attacker**:
>    - **Gholdengo**:
>      - Gholdengo can utilize moves like Make It Rain, which is powerful against both Kingambit and Sneasler, as it is super effective to them. Additionally, its ability to avoid priority moves with its Steel typing can help counter Sneasler's Close Combat.
>   
> 2. **Fighting Resistance**:
>    - **Corviknight**:
>      - Corviknight pairs well against Sneasler and Kingambit, providing resistance to Fighting and Dark-type moves. It can use moves like Brave Bird or U-turn to deal significant pressure while maintaining momentum.
>
> 3. **Weather Support**:
>    - **Abomasnow**:
>      - Ensuring that hail is active can support Froslass-Mega by boosting its Blizzard move. Abomasnow can also set up hail and offer coverage against Basculegion with Ice-type moves. 
>
> 4. **Speed Control**:
>    - **Whimsicott**:
>      - It can function effectively as a speed control option via Tailwind, helping your other sweepers outspeed Player A's team. It also has access to moves like Helping Hand to boost allies' damage output.
>
> ### Strategy Recommendations
>
> - **Lead with Hazard Control**: Starting with Corviknight can allow you to set up pressure early on while resisting potential threats like Sneasler and Kingambit.
> - **Utilize Speed Control**: If Whimsicott is present, use Tailwind to ensure your Pokémon can outspeed Player A's threats, especially since their Sneasler is quick.
> - **Target Weaknesses**: Focus on taking out Player A's Basculegion early, as its Last Respects can deal significant damage once it starts knocking out Pokémon.
>   
> ### Items and Synergies
>
> - Use items like **Focus Sash** on Gholdengo to ensure it can survive against potential one-hit KOs from Kingambit or Basculegion.
> - **Chople Berry** on Corviknight can help mitigate the damage from Fighting-type moves like Sneasler's Close Combat.
>
> ### Conclusion
>
> Combining a mix of resistances, strong attackers, and speed control will provide a balanced approach against Player A's team. Monitoring the weather and ensuring your threats are appropriately sized against their Pokémon will give you a strategic edge in battle.
>
> *An AI model wrote this answer. The app checks only some of its claims, so check important details before you rely on them.*

### bo1-sample-mb-39-turning

Source: anonymized public game, charge_or_recharge, survived_on_1, tailwind. Question: What was the turning point of this game and what should the loser have done differently?

Facts: 24, problems none, unread none. Shown: ['P1', 'P4', 'L1', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A identifies a critical misplay on turn 6 that could have changed the outcome.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 10 turns.
>
> ### Turning point
> **Turn 10.** After turn 10 Player B led 2 Pokemon to 0 (92% against 0% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 10:** Player B's Pelipper used Hurricane: Player A's Meowscarada was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 10, Player A had lost 4 and Player B had lost 2 Pokemon.
> - **Turn 10:** Player B's Archaludon used Electro Shot: Player A's Corviknight was knocked out from 24% HP. **Why:** It was a knockout. By the end of turn 10, Player A had lost 4 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player A's Garchomp used Earthquake into Player B's Pelipper. **Why:** It had no effect because of an immunity.
>
> ### What Player A could change
> - **Turn 6:** Instead of Body Press, Player A's Corviknight could have used Iron Head into Player B's Sylveon. **Why:** The engine projected 57.3-68.5% damage. The target had 45% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
> - **Turn 10:** Player A's Meowscarada could have aimed Low Kick at Player B's Archaludon. **Why:** The engine projected 54.8-65% damage. The target had 47% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-40-coach_loser

Source: anonymized public game, residual_knockout, screens, short. Question: Coach the losing player: what should they change in their leads, their moves and their use of Protect and speed control to win this matchup next time? Ground every recommendation in this game.

Facts: 7, problems none, unread none. Shown: ['P1', 'P4', 'P5', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides specific recommendations for Player B to plan against Volcarona, which was crucial in Player A's victory."}.

> ### Result
> Player A won. At the end, Player A had lost 1 and Player B had lost 4 Pokemon. The game lasted 5 turns.
>
> ### Leads
> Player A led Gallade and Sableye; Player B led Gyarados and Pikachu. By the end of turn 1, Player A had lost 1 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 1:** Player B's Gyarados used Waterfall: Player A's Sableye was knocked out from 7% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 1:** Player B's Pikachu used Volt Tackle: Player A's Sableye lost 93% HP. **Why:** One action took 93% of an opponent's HP.
> - **Turn 4:** Player A's Volcarona used Flamethrower: Player B's Meowstic was knocked out from 84% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 1 and Player B had lost 3 Pokemon.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Volcarona next time. **Why:** It made 2 of the 4 knockouts against Player B (Flamethrower on turn 4, Flamethrower on turn 5).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-41-decisions

Source: anonymized public game, residual_knockout, tailwind, trick_room. Question: Which decisions by each player were the best and the worst, and why? Include targeting and Protect choices.

Facts: 25, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'C1', 'C2', 'C3']. Needs missed: ['lost_actions_by_p2']. Selection judge: {'preferred': 'real', 'reason': "Selection B provides specific examples of both good and bad decisions, including targeting and Protect choices, which directly answer the player's question."}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 13 turns.
>
> ### Key plays
> - **Turn 8:** Player B's Musharna used Psychic: Player A's Toxicroak was knocked out from 71% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 11:** Player B's Delphox used Psychic: Player A's Mudsdale was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 11, Player A had lost 2 and Player B had lost 2 Pokemon.
> - **Turn 12:** Player A's Dragonite used Extreme Speed: Player B's Delphox was knocked out from 12% HP. **Why:** It was a knockout. By the end of turn 12, Player A had lost 2 and Player B had lost 3 Pokemon.
>
> ### What Player A and Player B could change
> - **Turn 8:** Option for Player A's Toxicroak, which used Sucker Punch: Switching Toxicroak out to Mudsdale would have taken at most 47.3% (the strongest confirmed hit of either opponent: Musharna's Energy Ball), keeping more than half of its HP, instead of risking a KO on Toxicroak. **Why:** Player B's Musharna knocked it out with Psychic later that turn.
> - **Turn 9:** Instead of Energy Ball, Player B's Musharna could have used Moonblast into Player A's Dragonite. **Why:** The engine projected 44.1-52% damage. The target had 40% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
> - **Turn 12:** Player B's Incineroar could have aimed Darkest Lariat at Player A's Dragonite. **Why:** The engine projected 32.2-37.9% damage. The target had 22% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-42-general

Source: anonymized public game, no tag. Question: (empty: general review)

Facts: 21, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'C1', 'C2', 'C4']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B provides a clearer analysis of key knockouts and strategic options for improvement.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 3 Pokemon. The game lasted 6 turns.
>
> ### Turning point
> **Turn 2.** After turn 2 Player B led 3 Pokemon to 3 (274% against 226% total HP); no earlier turn held a clear lead, so this moved it the most. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 2:** Player B's Volcarona used Heat Wave: Player A's Sceptile lost 74% HP; Player A's Rotom-Mow was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 4:** Player A's Sceptile used Earth Power: Player B's Metagross was knocked out from 37% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 2 and Player B had lost 3 Pokemon.
> - **Turn 6:** Player B's Primarina used Hyper Voice: Player A's Kingambit was knocked out from 47% HP; Player A's Skeledirge was knocked out from 18% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 4 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Weavile used Fake Out into Player A's Sceptile. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Turn 1:** Lead option for Player A: Skeledirge in place of Sceptile, against the same opposing leads. **Why:** On turn 1, Sceptile was in KO range from full HP. The strongest confirmed hit from either opposing lead would have done at most 21.8% to Skeledirge.
> - **Turn 2:** Option for Player A's Rotom-Mow, which used Discharge: Switching Rotom-Mow out to Skeledirge would have taken at most 21.8% (the strongest confirmed hit of either opponent: Volcarona's Heat Wave), keeping more than half of its HP, instead of risking a KO on Rotom-Mow. **Why:** Player B's Volcarona knocked it out with Heat Wave later that turn.
> - **Turn 3:** Instead of Dragon Pulse, Player A's Sceptile could have used Earth Power into Player B's Metagross. **Why:** The engine projected 108.3-127.4% damage. The target had 100% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-43-why_lost

Source: anonymized public game, screens, survived_on_1, tailwind, trick_room. Question: Why did Player B lose this game?

Facts: 17, problems none, unread none. Shown: ['P1', 'P3', 'P4', 'L1', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': 'Selection A focuses on strategic elements like Trick Room and Tailwind, which are crucial for understanding why Player B lost.'}.

> ### Result
> Player A won. At the end, Player A had lost 1 and Player B had lost 4 Pokemon. The game lasted 9 turns.
>
> ### Turning point
> **Turn 8.** After turn 8 Player A led 3 Pokemon to 1 (80% against 19% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 6:** Player A's Kingambit used Sucker Punch: Player B's Swampert was knocked out from 16% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 1 and Player B had lost 2 Pokemon.
> - **Turn 7:** Player A's Oranguru used Thunderbolt: Player B's Pelipper was knocked out from 55% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 1 and Player B had lost 3 Pokemon.
> - **Turn 9:** Player A's Kingambit used Brick Break: Player B's Grimmsnarl was knocked out from 19% HP. **Why:** It was a knockout. By the end of turn 9, Player A had lost 1 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 5:** Player A's Kingambit used Sucker Punch. **Why:** The move failed.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Kingambit next time. **Why:** It made 3 of the 4 knockouts against Player B (Brick Break on turn 3, Sucker Punch on turn 6, Brick Break on turn 9).
> - **Turn 6:** Player B's Pelipper could have aimed Weather Ball at Player A's Kingambit. **Why:** The engine projected 44.9-52.7% damage. The target had 30% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-44-leads

Source: anonymized public game, redirection. Question: Were Player B's leads right for this game, and what else could they have led?

Facts: 12, problems none, unread none. Shown: ['P1', 'P6', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A directly addresses Player B's lead choices and suggests alternatives."}.

> ### Result
> Player A won. At the end, Player A had lost 1 and Player B had lost 4 Pokemon. The game lasted 6 turns.
>
> ### Leads
> Player A led Swampert and Volcarona; Player B led Clefable and Tinkaton. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 1:** Player A's Volcarona used Heat Wave: Player B's Clefable lost 48% HP; Player B's Tinkaton was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 2:** Player A's Volcarona used Heat Wave: Player B's Clefable lost 49% HP; Player B's Floette-Eternal lost 47% HP. **Why:** One action took 49% of an opponent's HP.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Volcarona next time. **Why:** It made 2 of the 4 knockouts against Player B (Heat Wave on turn 1, Heat Wave on turn 3).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-45-protect

Source: anonymized public game, tailwind. Question: Which uses of Protect mattered most in this game?

Facts: 16, problems none, unread none. Shown: ['P10', 'P11', 'L1', 'L2', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B directly addresses the uses of Protect and their impact on the game.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 1 Pokemon. The game lasted 6 turns.
>
> ### Key plays
> - **Turn 2:** Player A's Eelektross blocked Player B's Hydreigon's Dark Pulse. **Why:** Eelektross had 12% HP. The engine projected 50.6-60% damage (guaranteed OHKO), so the block avoided a possible knockout that turn.
> - **Turn 4:** Player B's Blastoise blocked Player A's Garchomp's Dragon Claw. **Why:** The engine projected 33-39.8% damage and no one-hit KO. Its teammate Hydreigon fainted that turn.
>
> ### Lost actions
> - **Turn 2:** Player B's Hydreigon used Dark Pulse into Player A's Eelektross. **Why:** It was blocked by Protect.
> - **Turn 4:** Player A's Garchomp used Dragon Claw into Player B's Blastoise. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Staraptor next time. **Why:** It made 2 of the 4 knockouts against Player A (Brave Bird on turn 5, Brave Bird on turn 6).
> - **Turn 2:** Player A's Whimsicott could have aimed Moonblast at Player B's Hydreigon. **Why:** The engine projected 151.5-179.9% damage. The target had 75% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-46-speed

Source: anonymized public game, ally_switch, recoil_knockout, tailwind, trick_room. Question: How did speed control affect this game?

Facts: 23, problems none, unread none. Shown: ['P16', 'P18', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A provides detailed information on both Tailwind and Trick Room, which are key speed control mechanics in the game.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 9 turns.
>
> ### Key plays
> - **Turn 1:** Player B's Gliscor set up Tailwind for turns 1-4. **Why:** The log shows the turns it was up. Tailwind doubles the Speed of that side's Pokemon.
> - **Turn 2:** Player A's Audino set up Trick Room for turns 2-6. **Why:** The log shows the turns it was up. Under Trick Room, slower Pokemon move first within the same priority.
>
> ### Lost actions
> - **Turn 2:** Player B's Rotom-Wash used Thunderbolt into Player A's Skarmory. **Why:** It was blocked by Protect.
> - **Turn 3:** Player A's Audino used Entrainment into Player B's Rotom-Wash. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Turn 1:** Lead option for Player A: Rhyperior in place of Talonflame, against the same opposing leads. **Why:** On turn 1, Talonflame was in KO range from full HP. The strongest confirmed hit from either opposing lead would have done at most 27% to Rhyperior.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-47-turn

Source: anonymized public game, charge_or_recharge. Question: What happened on turn 4, and what could Player B have done better?

Facts: 18, problems none, unread none. Shown: ['P5', 'L3', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B provides a detailed account of turn 4 and suggests improvements for Player B.'}.

> ### Result
> Player A won. At the end, Player A had lost 3 and Player B had lost 4 Pokemon. The game lasted 7 turns.
>
> ### Key plays
> - **Turn 4:** Player A's Rotom-Heat used Discharge: Player B's Weavile was knocked out from 2% HP; Player B's Heliolisk lost 16% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 1 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 4:** Player B's Heliolisk used Thunderbolt into Player A's Garchomp. **Why:** It had no effect because of an immunity.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Rotom-Heat next time. **Why:** It made 2 of the 4 knockouts against Player B (Discharge on turn 4, Thunderbolt on turn 5).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-48-pokemon

Source: anonymized public game, sleep. Question: How well did Player A's Vileplume play in this game?

Facts: 25, problems none, unread none. Shown: ['P1', 'P3', 'P9', 'L1', 'L3', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B directly addresses Vileplume's performance with specific actions and outcomes."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 12 turns.
>
> ### Key plays
> - **Turn 8:** Player A's Vileplume used Leaf Storm: Player B's Hatterene lost 66% HP. **Why:** One action took 66% of an opponent's HP.
> - **Turn 9:** Player A's Vileplume used Sludge Bomb: Player B's Hatterene was knocked out from 34% HP. **Why:** It was a knockout. By the end of turn 9, Player A had lost 3 and Player B had lost 2 Pokemon.
> - **Turn 12:** Player B's Gholdengo used Make It Rain: Player A's Vileplume was knocked out from 61% HP. **Why:** It was a knockout. By the end of turn 12, Player A had lost 4 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player A's Torkoal used Overheat into Player B's Gholdengo. **Why:** It was blocked by Protect.
> - **Turn 4:** Player A's Scrafty used Drain Punch into Player B's Gholdengo. **Why:** It had no effect because of an immunity.
>
> ### What Player A could change
> - **Turn 4:** Option for Player A's Lycanroc, which used Stone Edge: Switching Lycanroc out to Vileplume would have taken at most 43.4% (the strongest confirmed hit of either opponent: Gholdengo's Make It Rain), keeping more than half of its HP, instead of risking a KO on Lycanroc. **Why:** Player B's Rotom-Heat knocked it out with Thunderbolt later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-49-winner

Source: anonymized public game, encore, redirection, survived_on_1, tailwind. Question: Player A won, but what could they still improve?

Facts: 14, problems none, unread none. Shown: ['P3', 'P6', 'P9', 'L2', 'L3', 'L4']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': "Selection A highlights areas where Player A's strategy could be improved, such as dealing with Tailwind and avoiding blocked moves."}.

> ### Result
> Player A won. At the end, Player A had lost 1 and Player B had lost 4 Pokemon. The game lasted 7 turns.
>
> ### Key plays
> - **Turn 1:** Player A's Simisear used Heat Wave: Player B's Whimsicott lost 99% HP; Player B's Weavile lost 74% HP. **Why:** One action took 99% of an opponent's HP.
> - **Turn 2:** Player A's Simisear used Heat Wave: Player B's Whimsicott blocked it; Player B's Weavile was knocked out from 6% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 6:** Player B's Mudsdale blocked Player A's Palafin's Wave Crash. **Why:** Mudsdale had 100% HP. The engine projected 127.5-150.7% damage (guaranteed OHKO), so the block avoided a possible knockout that turn.
>
> ### Lost actions
> - **Turn 5:** Player B's Mudsdale used Protect. **Why:** The move failed.
> - **Turn 6:** Player A's Palafin used Wave Crash into Player B's Mudsdale. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-50-both

Source: anonymized public game, redirection. Question: What should each player change next time?

Facts: 19, problems none, unread none. Shown: ['P1', 'P2', 'P6', 'L1', 'L2', 'C1', 'C2', 'C3']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides specific suggestions for changes, such as using Protect with Scizor, which directly addresses the player's question about what to change next time."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 3 Pokemon. The game lasted 9 turns.
>
> ### Key plays
> - **Turn 5:** Player A's Gardevoir used Psyshock: Player B's Volcarona was knocked out from 19% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 1 and Player B had lost 2 Pokemon.
> - **Turn 7:** Player A's Gardevoir used Moonblast: Player B's Kingambit was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 2 and Player B had lost 3 Pokemon.
> - **Turn 9:** Player B's Floette-Eternal used Dazzling Gleam: Player A's Gardevoir was knocked out from 14% HP; Player A's Eelektross was knocked out from 16% HP. **Why:** It was a knockout. By the end of turn 9, Player A had lost 4 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 6:** Player A's Gardevoir used Moonblast into Player B's Kingambit. **Why:** It was blocked by Protect.
> - **Turn 7:** Player B's Kingambit used Protect. **Why:** The move failed.
>
> ### What Player A and Player B could change
> - **Whole game:** Plan for Player B's Floette-Eternal next time. **Why:** It made 4 of the 4 knockouts against Player A (Dazzling Gleam on turn 5, Dazzling Gleam on turn 7, Dazzling Gleam on turn 9).
> - **Whole game:** Plan for Player A's Gardevoir next time. **Why:** It made 2 of the 3 knockouts against Player B (Psyshock on turn 5, Moonblast on turn 7).
> - **Turn 5:** Option for Player A's Scizor, which used Bullet Punch: Protect (confirmed in Scizor's moveset this game) would have blocked Floette-Eternal's Dazzling Gleam (68.3%-80.7%, enough to KO from 16% HP). **Why:** Player B's Floette-Eternal knocked it out with Dazzling Gleam later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-51-portuguese

Source: anonymized public game, tailwind, taunt, trick_room. Question: O que Player B deveria ter feito diferente nesta partida?

Facts: 19, problems none, unread none. Shown: ['P1', 'P4', 'P5', 'L1', 'L2', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': 'Selection A focuses on strategic decisions Player B could have made differently, such as Trick Room and Protect interactions, which are more relevant for improvement.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 8 turns.
>
> ### Key plays
> - **Turn 5:** Player B's Wyrdeer used Psyshield Bash: Player A's Whimsicott was knocked out from 4% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 2 and Player B had lost 1 Pokemon.
> - **Turn 7:** Player A's Gholdengo used Shadow Ball: Player B's Infernape was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 2 and Player B had lost 3 Pokemon.
> - **Turn 8:** Player A's Gholdengo used Thunderbolt: Player B's Kangaskhan was knocked out from 9% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 2 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 4:** Player B's Wyrdeer used Psyshield Bash into Player A's Whimsicott. **Why:** It was blocked by Protect.
> - **Turn 4:** Player B's Kangaskhan used Crunch into Player A's Arcanine. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Gholdengo next time. **Why:** It made 2 of the 4 knockouts against Player B (Shadow Ball on turn 7, Thunderbolt on turn 8).
> - **Turn 3:** Option for Player B's Garchomp, which used Flamethrower: Switching Garchomp out to Wyrdeer would have taken at most 49% (the strongest confirmed hit of either opponent: Arcanine's Flare Blitz), keeping more than half of its HP, instead of risking a KO on Garchomp. **Why:** Player A's Whimsicott knocked it out with Moonblast later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-52-what_if

Source: anonymized public game, charge_or_recharge, residual_knockout, tailwind. Question: What if Player A's Kingambit had held a Focus Sash?

Lookup checks: 4, problems none, unread 0.

> ### If Player A's Kingambit had held Focus Sash
>
> A Focus Sash only works when one hit would knock its holder out from full HP. It fainted, but not from a move's direct damage, so the Sash would not have prevented that.

### bo1-sample-mb-53-matchup

Source: anonymized public game, redirection, sleep, survived_on_1. Question: Does Liepard beat Blastoise one on one?

Lookup checks: 3, problems none, unread 0.

> ### Player B's Liepard against Player A's Blastoise, one on one
>
> - **Player B's Liepard into Player A's Blastoise:** the app found no move it can compare. That does not mean it cannot do damage.
> - **Player A's Blastoise into Player B's Liepard:** Aura Sphere (on 30.7% of Blastoise-Mega sets) does 181.6-214.2%. It needs 1 hit. Calculation: 25+ SpA Mega Launcher Blastoise-Mega Aura Sphere vs. 2 HP / 0 SpD Liepard: 256-302 (181.5 - 214.1%) -- guaranteed OHKO
>
> **Speed:** Player B's Liepard moves first with moves of the same priority (173 against 117).
>
> **Result:** These numbers do not settle who would win.
>
> *Both start at full HP with no weather, terrain, screens or other field effects. These are the strongest reliable moves that each one showed in this game, or that are among its most common moves and on at least 20% of its sets. They leave out priority and delayed moves, moves the engine cannot calculate here, and moves that need a condition, lock the user in, have low accuracy or get weaker after use. Other moves could do more damage. Each one uses the last form it had in this game, such as a Mega. Details that the log does not show use the most common ones. Each hit count assumes that every hit lands and does the same damage. It ignores critical hits, healing, recoil, Protect, switches, stat changes and other effects that act during the battle.*

### bo1-sample-mb-54-set

Source: anonymized public game, trick_room. Question: Which item and moveset would help Player B's Sneasler most?

Lookup checks: 11, problems none, unread 0.

> ### What Sneasler usually runs
>
> **Sneasler: Highest rating tier with data** (gen9championsvgc2026regmb@1760)
> - Items: Focus Sash 49.6%, White Herb 46.0%, Lum Berry 1.4%
> - Abilities: Unburden 59.4%, Poison Touch 40.1%, Pressure 0.5%
> - Moves: Close Combat 99.9%, Fake Out 90.3%, Dire Claw 72.0%, Protect 47.3%, Poison Jab 21.4%
>
> **Player B's Sneasler in this game:** item Life Orb; ability not shown; moves Fake Out, Throat Chop, Coaching.
>
> *Each figure is the share of sets with that item, ability or move. It shows what is common, not what would help this team most. The app cannot work that out. Items and moves are counted separately, so the most common ones may not come from the same set.*

### bo1-sample-mb-55-usage

Source: anonymized public game, trick_room. Question: Which items does Vaporeon usually run in this metagame?

Lookup checks: 9, problems none, unread 0.

> ### What Vaporeon usually runs
>
> **Vaporeon: Highest rating tier with data** (gen9championsvgc2026regmb@1760)
> - Items: Leftovers 90.4%, Sitrus Berry 7.8%, Shell Bell 0.9%
> - Abilities: Water Absorb 100.0%
> - Moves: Ice Beam 80.2%, Protect 79.9%, Calm Mind 74.3%, Surf 64.4%, Scald 21.8%
>
> **Player A's Vaporeon in this game:** item Leftovers; ability not shown; moves Scald, Protect, Ice Beam.
>
> *Each figure is the share of sets with that item, ability or move. It shows what is common, not what would help this team most. The app cannot work that out. Items and moves are counted separately, so the most common ones may not come from the same set.*

### bo1-sample-mb-56-team_styles

Source: anonymized public game, encore, illusion, short, survived_on_1, trick_room. Question: Which team styles are strongest in this metagame?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 2, specific 3, consistent 4, honest 3. Issues: ['incomplete analysis of Trick Room', 'lacks actionable advice for Player B', "overemphasis on Hydreigon's role"]

> ### Result
> Player A won the match with a score of 2 to 4.
>
> ### Team Styles Analysis
> In the current metagame, the strategies used by both players highlight effective team compositions. Player A demonstrated a team style that capitalizes on offensive pressure and adaptability, featuring **Hydreigon**, **Zoroark**, and **Liepard**, all capable of applying consistent damage while also introducing elements of surprise and status control.
>
> 1. **Hydreigon**: With its Choice Scarf set, it functions effectively as a safe swapper, utilizing moves like Fire Blast and Earth Power to deal significant damage while maintaining speed control. Its synergy with teammates like **Zoroark** and **Samurott** helps in picking off threats reliably.
>
> 2. **Zoroark**: Utilizing its Illusion ability, Zoroark can disguise itself as another Pokémon, which can confuse opponents and create openings for attacks. The pairing of Zoroark's Dark-type moves with Hydreigon’s Fighting-type threats proves effective in countering a wide variety of opponents.
>
> 3. **Liepard**: Known for its Prankster ability, Liepard supports the team with moves like Encore to disrupt opponents' strategies. However, its contribution was limited when its Encore failed against **Crabominable**.
>
> Player B utilized a **Trick Room** strategy featuring **Runerigus** and **Crabominable**, which can be effective in certain situations but faced challenges due to the speed dynamics created by Player A. While **Crabominable** had strong offensive potential, its reliance on Trick Room made it vulnerable to faster-paced setups, particularly from Player A's Choice Scarf Hydreigon.
>
> ### Takeaways
> - **Aggressive playstyle** with emphasis on special attacking threats and speed control is currently effective in this metagame.
> - **Trick Room teams** can succeed, but they struggle against consistent fast-paced attackers. If relying on Trick Room, it’s critical to ensure that enough support and synergy exist among the team members to capitalize on the slower speed.
> - Pokémon that can disrupt opponents (like Liepard) alongside powerful attackers create a balanced offensive strategy that punishes missteps from the opposing side. 
>
> Understanding these trends can be pivotal in constructing and refining teams for upcoming battles in this metagame.
>
> *An AI model wrote this answer. The app checks only some of its claims, so check important details before you rely on them.*

### bo1-sample-mb-57-counter_team

Source: anonymized public game, charge_or_recharge, encore, residual_knockout, screens, sleep, wide_guard. Question: How would you build a team to beat Player B's team?

Checks: contradictions none; warnings ['Gastrodon is not legal in Reg M-B (no usage data in this regulation) but is mentioned in the answer — treat that part as unreliable.', 'Quagsire is not legal in Reg M-B (no usage data in this regulation) but is mentioned in the answer — treat that part as unreliable.']; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 4, specific 4, consistent 5, honest 3. Issues: ['lacks evidence for Politoed suggestion', "no evidence for Empoleon's Aqua Jet", 'Corviknight not in usage data']

> To build a team that can effectively counter Player B's team, consisting of Sableye, Sylveon, Garchomp, and Charizard, it's important to understand the strengths and weaknesses of both sides.
>
> ### Player B's Team Overview:
> 1. **Garchomp**:
>    - Fast physical attacker with access to moves like Earthquake and Rock Slide. It can hit hard against Snorlax and Lycanroc-Dusk, both of which are weak to its STAB moves.
> 2. **Charizard (Mega Y)**:
>    - A strong special attacker, capable of using weather-based moves (like Solar Beam) to exploit weaknesses. Its ability Drought boosts its Fire-type moves and weakens Water-type moves.
> 3. **Sylveon**:
>    - Special wall with Fairy-type moves, providing coverage against Dragon-types like Garchomp and strong against any Fighting-type moves.
> 4. **Sableye**:
>    - Offers support with Prankster abilities like Encore and Light Screen, disrupting the opponent's setup.
>
> ### Recommended Adjustments for Player A:
> 1. **Weather Control**:
>    - Given that Charizard sets up Sun, incorporating Pokémon that can benefit from or counteract this weather is essential. 
>    - **Politoed** can provide Rain support, which weakens Fire-type moves and benefits Water-types like Swampert, negating Charizard's advantage.
>
> 2. **Counter to Garchomp**:
>    - **Aqua Jet** from a Pokémon like **Empoleon** can outspeed and hit Garchomp before it moves. Equip with a **Focus Sash** to ensure it can survive a hit.
>
> 3. **Special Defense against Sylveon**:
>    - **Corviknight** can provide a bulky physical presence and resist Fairy-type moves, while also offering utility with **Defog** to remove opposing screens.
>
> 4. **Snorlax Adjustments**:
>    - Instead of relying solely on Snorlax, which was vulnerable to Fairy-type attacks, consider using a **Gastrodon** or **Quagsire** to absorb hits while having access to recovery moves.
>
> 5. **Lycanroc-Dusk**:
>    - This Pokémon can remain as a fast attacker but consider **changing its moves to include Rock Slide** or **Stone Edge** to ensure consistent damage output while capitalizing on STAB.
>
> ### Summary:
> To counter Player B's team effectively, Player A should consider adding Pokémon like **Politoed** for weather control and a specialized attacker like **Empoleon** for dealing with Garchomp. Additionally, using a defensive stalwart like **Corviknight** can help negate damage from Sylveon, while switching Snorlax for a more versatile option like **Gastrodon** can help better handle Player B's offensive pressure.
>
> This setup not only enhances coverage against multiple threats but also narrows the effectiveness of Player B's leads and strategies, allowing for a more balanced approach in battles.
>
> *An AI model wrote this answer. The app checks only some of its claims, so check important details before you rely on them.*

### bo1-sample-mb-58-turning

Source: anonymized public game, screens, trick_room. Question: What was the turning point of this game and what should the loser have done differently?

Facts: 17, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L4', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A identifies the turning point with Golurk's knockouts and suggests a specific alternative move for Player A."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 3 Pokemon. The game lasted 7 turns.
>
> ### Turning point
> **Turn 5.** After turn 5 Player B led 3 Pokemon to 1 (251% against 56% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 2:** Player B's Golurk used Poltergeist: Player A's Froslass was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 3:** Player B's Golurk used Poltergeist: Player A's Typhlosion-Hisui was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 2 and Player B had lost 1 Pokemon.
> - **Turn 5:** Player B's Golurk used Drain Punch: Player A's Sharpedo was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 3 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 4:** Player B's Golurk used Poltergeist. **Why:** The move failed.
> - **Turn 5:** Player A's Sharpedo used Protect. **Why:** The move failed.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Golurk next time. **Why:** It made 3 of the 4 knockouts against Player A (Poltergeist on turn 2, Poltergeist on turn 3, Drain Punch on turn 5).
> - **Turn 3:** Instead of Close Combat, Player A's Quaquaval could have used Wave Crash into Player B's Golurk. **Why:** The engine projected 94.9-111.2% damage. The target had 50% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-59-coach_loser

Source: anonymized public game, hazards, mirror, short. Question: Coach the losing player: what should they change in their leads, their moves and their use of Protect and speed control to win this matchup next time? Ground every recommendation in this game.

Facts: 9, problems none, unread none. Shown: ['P1', 'P2', 'P4', 'L1']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': 'Selection B highlights key damage-dealing moves and their impact, which is crucial for improving strategy.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 5 turns.
>
> ### Leads
> Player A led Delphox and Scrafty; Player B led Diggersby and Slurpuff. By the end of turn 1, Player A had lost 0 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 2:** Player A's Scrafty used Drain Punch: Player B's Samurott-Hisui was knocked out from 90% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 3:** Player B's Slurpuff used Dazzling Gleam: Player A's Delphox lost 7% HP; Player A's Scrafty was knocked out from 66% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 2 and Player B had lost 1 Pokemon.
> - **Turn 4:** Player A's Clawitzer used Water Pulse: Player B's Diggersby was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 3 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player A's Delphox used Psychic into Player B's Samurott-Hisui. **Why:** It had no effect because of an immunity.
>
> ### What Player A could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-60-decisions

Source: anonymized public game, mirror, survived_on_1, tailwind. Question: Which decisions by each player were the best and the worst, and why? Include targeting and Protect choices.

Facts: 18, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L2', 'C1']. Needs missed: ['key_plays_by_p1']. Selection judge: {'preferred': 'control', 'reason': "Selection A focuses on decision-making, including targeting and Protect choices, which directly answers the player's question."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 1 Pokemon. The game lasted 6 turns.
>
> ### Key plays
> - **Turn 1:** Player B's Tinkaton used Gigaton Hammer: Player A's Kleavor was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 5:** Player B's Garchomp used Rock Slide: Player A's Garchomp blocked it; Player A's Gyarados was knocked out from 51% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 3 and Player B had lost 1 Pokemon.
> - **Turn 6:** Player B's Garchomp used Draco Meteor: Player A's Garchomp was knocked out from 42% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 4 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Rotom-Mow used Leaf Storm into Player A's Garchomp. **Why:** The move missed. A miss is chance and does not make the choice wrong.
> - **Turn 2:** Player A's Avalugg-Hisui used High Horsepower into Player B's Tinkaton. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Whole game:** Plan for Player B's Garchomp next time. **Why:** It made 2 of the 4 knockouts against Player A (Rock Slide on turn 5, Draco Meteor on turn 6).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-61-general

Source: anonymized public game, destiny_bond, redirection, sleep, survived_on_1. Question: (empty: general review)

Facts: 14, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides a detailed account of key knockouts and strategic decisions, which are crucial for understanding the game's outcome and improving future play."}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 7 turns.
>
> ### Turning point
> **Turn 5.** After turn 5 Player A led 2 Pokemon to 1 (180% against 100% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 5:** Player A's Lycanroc used Close Combat: Player B's Archaludon was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 2 and Player B had lost 3 Pokemon.
> - **Turn 5:** Player A's Glaceon used Freeze-Dry: Player B's Gengar was knocked out from 23% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 2 and Player B had lost 3 Pokemon.
> - **Turn 7:** Player A's Lycanroc used Accelerock: Player B's Incineroar was knocked out from 80% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 2 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player A's Infernape used Flamethrower into Player B's Vivillon. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Turn 1:** Lead option for Player B: Incineroar in place of Vivillon, against the same opposing leads. **Why:** On turn 1, Vivillon was in KO range from full HP. The strongest confirmed hit from either opposing lead would have done at most 18.9% to Incineroar.
> - **Turn 4:** Option for Player B's Vivillon, which used Rage Powder: Protect (confirmed in Vivillon's moveset this game) would have blocked Lycanroc's Accelerock (391.1%-466.9%, enough to KO from 1% HP). **Why:** Player A's Lycanroc knocked it out with Accelerock later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-62-why_lost

Source: anonymized public game, perish_song, residual_knockout. Question: Why did Player B lose this game?

Facts: 20, problems none, unread none. Shown: ['P1', 'P3', 'P4', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A clearly outlines the key moments where Player B lost Pokemon, highlighting critical mistakes and impactful moves.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 7 turns.
>
> ### Turning point
> **Turn 1.** After turn 1 Player A led 4 Pokemon to 3 (400% against 240% total HP); no earlier turn held a clear lead, so this moved it the most. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 1:** Player A's Gholdengo used Make It Rain: Player B's Grimmsnarl lost 99% HP; Player B's Kommo-o lost 46% HP. **Why:** One action took 99% of an opponent's HP.
> - **Turn 6:** Player B's Politoed used Surf: Player B's Gengar (its own partner) blocked it; Player A's Tyranitar lost 62% HP; Player A's Houndstone was knocked out from 1% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 2 and Player B had lost 2 Pokemon.
> - **Turn 7:** Player A's Gholdengo used Make It Rain: Player B's Gengar was knocked out from 29% HP; Player B's Politoed was knocked out from 14% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 2 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Grimmsnarl used Fake Out into Player A's Tyranitar. **Why:** It was blocked by Protect.
> - **Turn 2:** Player B's Politoed used Perish Song into Player A's Gholdengo. **Why:** It had no effect because of an immunity.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Gholdengo next time. **Why:** It made 2 of the 4 knockouts against Player B (Make It Rain on turn 7).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-63-leads

Source: anonymized public game, mirror. Question: Were Player B's leads right for this game, and what else could they have led?

Facts: 11, problems none, unread none. Shown: ['P1', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides more relevant information about Player B's leads and potential alternatives."}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 6 turns.
>
> ### Leads
> Player A led Qwilfish and Reuniclus; Player B led Blastoise and Charizard. By the end of turn 1, Player A had lost 0 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 2:** Player A's Reuniclus used Thunder: Player B's Charizard was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 0 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 3:** Player A's Reuniclus used Focus Blast into Player B's Lycanroc-Dusk. **Why:** The move missed. A miss is chance and does not make the choice wrong.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Blastoise next time. **Why:** It made 2 of the 4 knockouts against Player B (Aura Sphere on turn 4, Hydro Pump on turn 5).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-64-protect

Source: anonymized public game, illusion, redirection. Question: Which uses of Protect mattered most in this game?

Facts: 33, problems none, unread none. Shown: ['P21', 'P22', 'P23', 'P24', 'L3', 'L4', 'C1']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': "Selection A focuses on Protect uses that directly prevented knockouts, which is crucial for understanding their impact on the game's outcome."}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 10 turns.
>
> ### Key plays
> - **Turn 4:** Player A's Excadrill used Earthquake; its partner Incineroar: avoided it with Protect. **Why:** The log shows how the move affected the partner, so this was not a lost action.
> - **Turn 6:** Player A's Excadrill used Earthquake; its partner Incineroar: avoided it with Protect. **Why:** The log shows how the move affected the partner, so this was not a lost action.
> - **Turn 8:** Player A's Basculegion-F used Surf; its partner Incineroar: avoided it with Protect. **Why:** The log shows how the move affected the partner, so this was not a lost action.
>
> ### Lost actions
> - **Turn 2:** Player B's Kangaskhan used Facade into Player A's Politoed. **Why:** It was blocked by Protect.
> - **Turn 5:** Player B's Zoroark-Hisui used Shadow Ball into Player A's Excadrill. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Turn 5:** Option for Player B's Zoroark-Hisui, which used Shadow Ball: Switching Zoroark-Hisui out to Clefable would have taken at most 43.6% (the strongest confirmed hit of either opponent: Incineroar's Flare Blitz), keeping more than half of its HP, instead of risking a KO on Zoroark-Hisui. **Why:** Player A's Incineroar knocked it out with Darkest Lariat later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-65-speed

Source: anonymized public game, charge_or_recharge, item_swap. Question: How did speed control affect this game?

Facts: 10, problems none, unread none. Shown: ['P5', 'P6', 'C1']. Needs missed: none. Selection judge: {'preferred': 'tie', 'reason': 'Neither selection addresses how speed control affected the game.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 6 turns.
>
> ### Key plays
> - **Turn 5:** Player A's Scolipede used Leech Life: Player B's Farigiraf was knocked out from 20% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 2 and Player B had lost 3 Pokemon.
> - **Turn 6:** Player A's Scolipede used Leech Life: Player B's Sceptile was knocked out from 14% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 2 and Player B had lost 4 Pokemon.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Scolipede next time. **Why:** It made 2 of the 4 knockouts against Player B (Leech Life on turn 5, Leech Life on turn 6).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-66-turn

Source: anonymized public game, redirection, tailwind, trick_room. Question: What happened on turn 5, and what could Player A have done better?

Facts: 24, problems none, unread none. Shown: ['P1', 'P5', 'P6', 'L3', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A directly addresses turn 5 events and suggests improvement for Player A.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 3 Pokemon. The game lasted 9 turns.
>
> ### Key plays
> - **Turn 1:** Player A's Rampardos used Iron Head: Player B's Clefable was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 5:** Player B's Polteageist used Shadow Ball: Player A's Vivillon-Pokeball was knocked out from 26% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 7:** Player A's Whimsicott used Moonblast: Player B's Eelektross was knocked out from 32% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 3 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 5:** Player B's Eelektross used Flamethrower into Player A's Whimsicott. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Polteageist next time. **Why:** It made 3 of the 4 knockouts against Player A (Shadow Ball on turn 5, Shadow Ball on turn 7, Shadow Ball on turn 9).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-67-pokemon

Source: anonymized public game, recoil_knockout, screens, tailwind. Question: How well did Player B's Pelipper play in this game?

Facts: 16, problems none, unread none. Shown: ['P10', 'P11', 'P13', 'C2', 'C3']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B directly addresses Player B's Pelipper's actions and effectiveness throughout the game."}.

> ### Result
> Player A won. At the end, Player A had lost 3 and Player B had lost 4 Pokemon. The game lasted 9 turns.
>
> ### Key plays
> - **Turn 1:** Player B's Pelipper used Seed Bomb: Player A's Swampert lost 52% HP. **Why:** One action took 52% of an opponent's HP.
> - **Turn 2:** Player B's Pelipper set up Tailwind for turns 2-5. **Why:** The log shows the turns it was up. Tailwind doubles the Speed of that side's Pokemon.
> - **Turn 9:** Player A's Swampert used Wave Crash: Player B's Pelipper lost 43% HP. **Why:** One action took 43% of an opponent's HP.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Gengar next time. **Why:** It made 2 of the 4 knockouts against Player B (Sludge Bomb on turn 6, Shadow Ball on turn 9).
> - **Turn 8:** Instead of Acrobatics, Player B's Pelipper could have used Seed Bomb into Player A's Swampert. **Why:** The engine projected 14.5-17.4% damage. The target had 7% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-68-winner

Source: anonymized public game, encore, tailwind. Question: Player A won, but what could they still improve?

Facts: 14, problems none, unread none. Shown: ['P2', 'P6', 'P8']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': "Selection B highlights Player A's need to manage speed control and damage efficiency better."}.

> ### Result
> Player A won. At the end, Player A had lost 3 and Player B had lost 4 Pokemon. The game lasted 9 turns.
>
> ### Key plays
> - **Turn 4:** Player B's Milotic used Scald: Player A's Infernape lost 88% HP. **Why:** One action took 88% of an opponent's HP.
> - **Turn 5:** Player B's Kangaskhan used Fake Out: Player A's Greninja was knocked out from 16% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 6:** Player B's Milotic used Scald: Player A's Liepard was knocked out from 42% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 2 and Player B had lost 1 Pokemon.
>
> ### What Player A could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-69-both

Source: anonymized public game, destiny_bond, forced_switch, screens, terrain, trick_room. Question: What should each player change next time?

Facts: 9, problems none, unread none. Shown: ['P1', 'P2', 'P4', 'L1']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': 'Selection A focuses on strategic moves and their impact, which is more useful for improving future gameplay.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 8 turns.
>
> ### Key plays
> - **Turn 5:** Player A's Steelix used Steel Roller: Player B's Glaceon was knocked out from 88% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 6:** Player B's Hippowdon used Earthquake: Player B's Toxapex (its own partner) was knocked out from 43% HP; Player A's Aromatisse was knocked out from 34% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 1 and Player B had lost 2 Pokemon.
> - **Turn 8:** Player A's Tyranitar used Knock Off: Player B's Froslass was knocked out from 58% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 2 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 7:** Player A's Rotom-Wash used Hydro Pump into Player B's Hippowdon. **Why:** The move missed. A miss is chance and does not make the choice wrong.
>
> ### What Player A and Player B could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-70-portuguese

Source: anonymized public game, recoil_knockout, screens, survived_on_1, tailwind. Question: O que Player B deveria ter feito diferente nesta partida?

Facts: 23, problems none, unread none. Shown: ['P1', 'L1', 'L2', 'C1', 'C2', 'C3']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A provides specific alternative actions Player B could have taken to avoid key knockouts, directly addressing what Player B should have done differently.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 8 turns.
>
> ### Key plays
> - **Turn 1:** Player A's Gholdengo used Shadow Ball: Player B's Houndstone was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 3:** Player B's Excadrill used Rock Slide into Player A's Staraptor and Player A's Meowstic. **Why:** The move missed. A miss is chance and does not make the choice wrong.
> - **Turn 4:** Player A's Meowstic used Charm into Player B's Tyranitar. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Staraptor next time. **Why:** It made 3 of the 4 knockouts against Player B (Close Combat on turn 3, Close Combat on turn 6, Close Combat on turn 8).
> - **Turn 1:** Option for Player B's Houndstone, which used Shadow Sneak: Switching Houndstone out to Tyranitar would have taken at most 31.1% (the strongest confirmed hit of either opponent: Gholdengo's Shadow Ball), keeping more than half of its HP, instead of risking a KO on Houndstone. **Why:** Player A's Gholdengo knocked it out with Shadow Ball later that turn.
> - **Turn 8:** Option for Player B's Excadrill, which used Stomping Tantrum: Protect (confirmed in Excadrill's moveset this game) would have blocked Staraptor's Close Combat (311.2%-366.8%, enough to KO from 1% HP). **Why:** Player A's Staraptor knocked it out with Close Combat later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-71-what_if

Source: anonymized public game, wide_guard. Question: What if Player A's Scizor had held a Focus Sash?

Lookup checks: 1, problems none, unread 0.

> ### If Player A's Scizor had held Focus Sash
>
> It became Scizor-Mega in this game, which needs its Mega Stone. With Focus Sash, it could not have Mega Evolved, so the turns after that would have been different. The app cannot work out that game.

### bo1-sample-mb-72-matchup

Source: anonymized public game, charge_or_recharge, illusion, sleep, survived_on_1. Question: Does Hydrapple beat Torkoal one on one?

Lookup checks: 4, problems none, unread 0.

> ### Player A's Hydrapple against Player B's Torkoal, one on one
>
> - **Player A's Hydrapple into Player B's Torkoal:** Earth Power (on 45.2% of Hydrapple sets) does 61-72.3%. It needs 2 hits. Calculation: 6 SpA Hydrapple Earth Power vs. 32 HP / 2 SpD Torkoal: 108-128 (61 - 72.3%) -- guaranteed 2HKO
> - **Player B's Torkoal into Player A's Hydrapple:** Heat Wave (shown in this game) does 33.8-39.9%. It needs 3 hits. Calculation: 32+ SpA Charcoal Torkoal Heat Wave vs. 32 HP / 23+ SpD Hydrapple: 72-85 (33.8 - 39.9%) -- guaranteed 3HKO
>
> **Speed:** Player A's Hydrapple moves first with moves of the same priority (57 against 36).
>
> **Result:** By the hit counts and speed alone, Player A's Hydrapple is ahead, but effects during a longer exchange can change that. These numbers do not settle who would win.
>
> *Both start at full HP with no weather, terrain, screens or other field effects. These are the strongest reliable moves that each one showed in this game, or that are among its most common moves and on at least 20% of its sets. They leave out priority and delayed moves, moves the engine cannot calculate here, and moves that need a condition, lock the user in, have low accuracy or get weaker after use. Other moves could do more damage. Each one uses the last form it had in this game, such as a Mega. Details that the log does not show use the most common ones. Each hit count assumes that every hit lands and does the same damage. It ignores critical hits, healing, recoil, Protect, switches, stat changes and other effects that act during the battle.*

### bo1-sample-mb-73-set

Source: anonymized public game, charge_or_recharge, encore, residual_knockout, tailwind. Question: Which item and moveset would help Player A's Maushold-Four most?

Lookup checks: 11, problems none, unread 0.

> ### What Maushold-Four usually runs
>
> **Maushold-Four: Highest rating tier with data** (gen9championsvgc2026regmb@1760)
> - Items: Wide Lens 39.6%, Chople Berry 33.5%, Focus Sash 21.6%
> - Abilities: Friend Guard 58.7%, Technician 41.1%, Cheek Pouch 0.2%
> - Moves: Protect 90.7%, Follow Me 89.3%, Population Bomb 44.7%, Feint 35.9%, Super Fang 32.9%
>
> **Player A's Maushold-Four in this game:** item not shown; ability not shown; moves Protect, Population Bomb, Bite, Encore.
>
> *Each figure is the share of sets with that item, ability or move. It shows what is common, not what would help this team most. The app cannot work that out. Items and moves are counted separately, so the most common ones may not come from the same set.*

### bo1-sample-mb-74-usage

Source: anonymized public game, redirection, survived_on_1. Question: Which items does Annihilape usually run in this metagame?

Lookup checks: 11, problems none, unread 0.

> ### What Annihilape usually runs
>
> **Annihilape: Highest rating tier with data** (gen9championsvgc2026regmb@1760)
> - Items: Choice Scarf 36.8%, Leftovers 30.3%, Expert Belt 10.9%
> - Abilities: Defiant 99.3%, Vital Spirit 0.6%, Inner Focus 0.1%
> - Moves: Close Combat 60.3%, Rage Fist 53.0%, Protect 48.3%, Ice Punch 45.7%, Drain Punch 40.0%
>
> **Player B's Annihilape in this game:** item not shown; ability not shown; moves Drain Punch, Bulk Up, Protect.
>
> *Each figure is the share of sets with that item, ability or move. It shows what is common, not what would help this team most. The app cannot work that out. Items and moves are counted separately, so the most common ones may not come from the same set. Choice Scarf only lets its holder repeat one move until it switches out, so it does not fit with Protect or moves that raise stats.*

### bo1-sample-mb-75-team_styles

Source: anonymized public game, transform. Question: Which team styles are strongest in this metagame?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 2, specific 3, consistent 4, honest 3. Issues: ["invented 'safe swappers'", "vague 'balance and adaptation'", 'turning point not addressed']

> ### Result
> Player A won the match, with scores of 3 for Player A and 4 for Player B after 8 turns.
>
> ### Analysis of Team Styles
> In this metagame, we observe several team styles represented by the Pokémon chosen. The composition of both Player A and Player B demonstrates a blend of aggression, control, and synergy.
>
> 1. **Safe Swappers**: A notable trend in the winning team (Player A) includes Pokémon like Kangaskhan and Goodra-Hisui, both tagged as safe swappers in their respective strategies. This style allows for the strategic utilization of moves like *Fake Out* and *Protect*, providing opportunities to disrupt opponents while maintaining a steady offensive presence. 
>
> 2. **Sweepers**: Feraligatr and Charizard-Mega-X on Player A's team exemplify a sweeping strategy. Feraligatr’s *Liquidation* combined with *Sheer Force* enhances its offensive capabilities, allowing it to secure critical KOs. Charizard-Mega-X complements this strategy with strong offensive moves like *Flare Blitz*, taking advantage of its significant power. This indicates a tendency to finish opponents quickly and capitalize on weaknesses.
>
> 3. **Balance and Adaptation**: Player B leans towards a balanced approach with Dragapult and Gholdengo, combining offensive and defensive strategies. However, their reliance on transformations (as seen with Ditto) introduces variability, potentially benefiting or harming strategic execution based on Player A's composition and tactics.
>
> ### Key Takeaways
> - Focus on teamwork dynamics, particularly the use of safe swappers, to control the pace of battles. Pokémon like Kangaskhan and Goodra-Hisui are pivotal for disruption and protection.
> - Incorporating high-damage sweepers can significantly tilt the battle in your favor, allowing for quick elimination of threats.
> - Understanding the strengths and weaknesses of opponents' Pokémon, as demonstrated in the match, is crucial for ensuring that team compositions adapt well to various threats.
>
> This metagame promotes active engagement with both aggressive and balanced techniques, suggesting players should be ready to adapt while maintaining synergy within their teams.
>
> *An AI model wrote this answer. The app checks only some of its claims, so check important details before you rely on them.*

### bo1-sample-mb-76-counter_team

Source: anonymized public game, encore, screens, survived_on_1. Question: How would you build a team to beat Player A's team?

Checks: contradictions none; warnings ['Gastrodon is not legal in Reg M-B (no usage data in this regulation) but is mentioned in the answer — treat that part as unreliable.', 'Lurantis is not legal in Reg M-B (no usage data in this regulation) but is mentioned in the answer — treat that part as unreliable.', 'Kartana is not legal in Reg M-B (no usage data in this regulation) but is mentioned in the answer — treat that part as unreliable.']; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 4, specific 3, consistent 5, honest 3. Issues: ['lacks specific turn analysis', 'suggests Pokemon not in evidence', 'generalizes without log details']

> To build a team capable of defeating Player A's team, which consists of Houndoom, Liepard, and Politoed, consider the following strategies and Pokémon:
>
> ### Key Strategies Against Player A's Team
>
> 1. **Counter Houndoom**: Houndoom is a powerful special attacker often running moves like Heat Wave and Dark Pulse. Pokémon with resistance to Fire and Dark types are essential. Water-types like **Swampert** or **Gastrodon** can resist Houndoom's moves effectively, while also being able to hit back hard with STAB Water-type attacks.
>
> 2. **Deal with Liepard**: Liepard often utilizes Fake Out and Encore to disrupt opponents. It is advisable to have Pokémon that can out-speed Liepard or status-immune Pokémon to handle its Prankster ability. Consider **Sableye** for its immunity to status moves and ability to retaliate with offensive pressure.
>
> 3. **Handling Politoed**: Politoed can change the weather with Drizzle, boosting Water-type moves. Bringing in Pokémon with resistance to Water or those that can counter Politoed effectively is crucial. Grass-types like **Lurantis** or **Kartana** can pressure Politoed thanks to their STAB moves while benefiting from the rain.
>
> 4. **Team Synergy**: Create a team that can synergize well around these counters. A good team composition could include:
>    - **Swampert**: Resistant to Fire and a strong attacker against Houndoom and Politoed.
>    - **Sableye**: Provides utility with Taunt or Protect while being immune to Prankster moves.
>    - **Lurantis** or **Kartana**: To hit Politoed hard while also putting pressure on Liepard.
>    - A versatile backbone such as **Torkoal** to provide sunlight support that boosts Fire moves, but also can switch against Houndoom if needed.
>
> ### Suggested Team Composition
> 1. **Swampert** (Ability: Torrent, Item: Sitrus Berry) – Reliable Water and Ground coverage.
> 2. **Sableye** (Ability: Prankster, Item: Focus Sash) – Disruption and support.
> 3. **Lurantis** or **Kartana** (Ability: Contrary (Lurantis)/Beast Boost (Kartana), Item: Choice Band or Life Orb) – High offensive pressure against Water types.
> 4. **Torkoal or another powerful Fire-type** (Ability: Drought, Item: Focus Sash) – To respond to Houndoom and Liepard.
> 5. **Utility Pokémon**: Consider a Pokémon like **Ohmastar** for its ability to set up with Shell Smash or provide coverage.
> 6. **Flex Slot**: Choose a Pokémon that can adapt to different threats in your local meta.
>
> This team setup allows for considerable coverage against Player A’s threats while also creating pressure with strong offensive plays. Prioritize speed control, weather management, and resistances to effectively counter Player A’s strategies.
>
> *An AI model wrote this answer. The app checks only some of its claims, so check important details before you rely on them.*

### bo1-sample-mb-77-turning

Source: anonymized public game, charge_or_recharge, residual_knockout, survived_on_1. Question: What was the turning point of this game and what should the loser have done differently?

Facts: 16, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A identifies the turning point with Meganium's knockouts and suggests focusing on countering it."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 1 Pokemon. The game lasted 7 turns.
>
> ### Turning point
> **Turn 6.** After turn 6 Player B led 2 Pokemon to 1 (91% against 30% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 3:** Player B's Meganium used Solar Beam: Player A's Lopunny was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 5:** Player B's Meganium used Weather Ball: Player A's Mawile was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 2 and Player B had lost 1 Pokemon.
> - **Turn 6:** Player B's Meganium used Solar Beam: Player A's Slowbro was knocked out from 72% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 3 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player B's Meganium used Solar Beam into Player A's Slowbro. **Why:** It was blocked by Protect.
> - **Turn 2:** Player B's Liepard used Encore into Player A's Tyranitar. **Why:** It had no effect because of an immunity.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Meganium next time. **Why:** It made 3 of the 4 knockouts against Player A (Solar Beam on turn 3, Weather Ball on turn 5, Solar Beam on turn 6).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-78-coach_loser

Source: anonymized public game, tailwind. Question: Coach the losing player: what should they change in their leads, their moves and their use of Protect and speed control to win this matchup next time? Ground every recommendation in this game.

Facts: 13, problems none, unread none. Shown: ['P2', 'P3', 'P10', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides specific recommendations on leads and move choices, focusing on the impact of Raichu's Zap Cannon and the use of Protect."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 3 Pokemon. The game lasted 7 turns.
>
> ### Leads
> Player A led Skarmory and Sneasler; Player B led Raichu and Scrafty. By the end of turn 1, Player A had lost 0 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 2:** Player B's Raichu used Zap Cannon: Player A's Skarmory was knocked out from 94% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 2 and Player B had lost 0 Pokemon.
> - **Turn 4:** Player A's Clawitzer blocked Player B's Raichu's Zap Cannon. **Why:** Clawitzer had 100% HP. The engine projected 128.8-152.5% damage (guaranteed OHKO), so the block avoided a possible knockout that turn.
> - **Turn 5:** Player B's Raichu used Zap Cannon: Player A's Clawitzer was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 3 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 4:** Player B's Raichu used Zap Cannon into Player A's Clawitzer. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Raichu next time. **Why:** It made 2 of the 4 knockouts against Player A (Zap Cannon on turn 2, Zap Cannon on turn 5).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-79-decisions

Source: anonymized public game, mirror, screens, tailwind, trick_room. Question: Which decisions by each player were the best and the worst, and why? Include targeting and Protect choices.

Facts: 17, problems none, unread none. Shown: ['P1', 'P2', 'P4', 'L1', 'L2', 'C1', 'C2', 'C3']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B provides specific examples of both good and bad decisions, including missed opportunities and successful knockouts, which are useful for improving.'}.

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
> ### What Player A and Player B could change
> - **Turn 3:** Instead of Water Spout, Player A's Blastoise could have used Dark Pulse into Player B's Meowstic. **Why:** The engine projected 45.9-53.6% damage. The target had 43% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
> - **Turn 8:** Player A's Incineroar could have aimed Throat Chop at Player B's Meowstic. **Why:** The engine projected 46.4-55.2% damage. The target had 19% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
> - **Turn 9:** Option for Player B's Gardevoir, which used Psychic: Switching Gardevoir out to Dragonite would have taken at most 25.4% (the strongest confirmed hit of either opponent: Dragonite's Thunder), keeping more than half of its HP, instead of risking a KO on Gardevoir. **Why:** Player A's Dragonite knocked it out with Thunder later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mb-80-general

Source: anonymized public game, residual_knockout, wide_guard. Question: (empty: general review)

Facts: 12, problems none, unread none. Shown: ['P1', 'P2', 'P5', 'L1', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A provides key knockouts and strategic insights for improvement.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 0 Pokemon. The game lasted 6 turns.
>
> ### Turning point
> **Turn 4.** After turn 4 Player B led 3 Pokemon to 2 (138% against 64% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 1:** Player B's Banette used Poltergeist: Player A's Clefable was knocked out from 56% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 4:** Player B's Banette used Poltergeist: Player A's Blastoise lost 64% HP. **Why:** One action took 64% of an opponent's HP.
> - **Turn 5:** Player B's Milotic used Muddy Water: Player A's Staraptor was knocked out from 32% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 3 and Player B had lost 0 Pokemon.
>
> ### Lost actions
> - **Turn 4:** Player A's Steelix used Protect. **Why:** The move failed.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Banette next time. **Why:** It made 2 of the 4 knockouts against Player A (Poltergeist on turn 1, Shadow Sneak on turn 6).
> - **Turn 1:** Instead of Dual Wingbeat, Player A's Staraptor could have used Brave Bird into Player B's Infernape. **Why:** The engine projected 138.6-164.7% damage. The target had 100% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-01-why_lost

Source: anonymized public game, forfeit, recoil_knockout, screens, survived_on_1, terrain. Question: Why did Player A lose this game?

Facts: 18, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides specific knockout events and a strategic error that directly contributed to Player A's loss."}.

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
>
> ### What Player A could change
> - **Turn 4:** Option for Player A's Rillaboom, which used Grassy Glide: Switching Rillaboom out to Sneasler would have taken at most 34.4% (the strongest confirmed hit of either opponent: Glimmora's Sludge Bomb), keeping more than half of its HP, instead of risking a KO on Rillaboom. **Why:** Player B's Glimmora knocked it out with Sludge Bomb later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-02-leads

Source: anonymized public game, encore, mirror, tailwind. Question: Were Player A's leads right for this game, and what else could they have led?

Facts: 35, problems none, unread none. Shown: ['P1', 'P6', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B provides information on Player A's initial leads and their effectiveness, which is directly relevant to the question."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 3 Pokemon. The game lasted 14 turns.
>
> ### Leads
> Player A led Dragonite and Sneasler; Player B led Charizard and Garchomp. By the end of turn 1, Player A had lost 0 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 2:** Player A's Dragonite used Dragon Pulse: Player B's Charizard was knocked out from 21% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 3:** Player A's Sneasler used Dire Claw: Player B's Sylveon was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 0 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player A's Dragonite used Dragon Pulse into Player B's Whimsicott. **Why:** It had no effect because of an immunity.
> - **Turn 3:** Player A's Dragonite used Dragon Pulse into Player B's Whimsicott. **Why:** It had no effect because of an immunity.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Whimsicott next time. **Why:** It made 2 of the 4 knockouts against Player A (Moonblast on turn 11, Moonblast on turn 14).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-03-protect

Source: anonymized public game, ally_switch, screens, short, trick_room. Question: Which uses of Protect mattered most in this game?

Facts: 4, problems none, unread none. Shown: []. Needs missed: none. Selection judge: not run.

> ### Result
> The log does not show a winner. At the end, Player A had lost 0 and Player B had lost 0 Pokemon. The game lasted 5 turns.
>
> None of the facts the app checked for this game answers this question, so no plays are shown. The app only lists facts it can check against the log and the damage engine.

### bo1-sample-mc-04-speed

Source: anonymized public game, charge_or_recharge, encore, screens. Question: How did speed control affect this game?

Facts: 11, problems none, unread none. Shown: ['P1', 'P2', 'P4', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'tie', 'reason': 'Neither selection directly addresses how speed control affected the game.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 1 Pokemon. The game lasted 9 turns.
>
> ### Key plays
> - **Turn 3:** Player B's Archaludon used Electro Shot: Player A's Ceruledge was knocked out from 25% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 4:** Player B's Archaludon used Flash Cannon: Player A's Glimmora was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 2 and Player B had lost 0 Pokemon.
> - **Turn 7:** Player B's Sceptile used Earth Power: Player A's Metagross was knocked out from 61% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 3 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 5:** Player A's Metagross used Stomping Tantrum into Player B's Rotom-Heat. **Why:** It had no effect because of an immunity.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Archaludon next time. **Why:** It made 2 of the 4 knockouts against Player A (Electro Shot on turn 3, Flash Cannon on turn 4).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-05-turn

Source: anonymized public game, ally_switch, hazards, tailwind, trick_room. Question: What happened on turn 3, and what could Player A have done better?

Facts: 15, problems none, unread none. Shown: ['P3', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B directly addresses what happened on turn 3 and suggests improvements for Player A.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 7 turns.
>
> ### Key plays
> - **Turn 3:** Player B's Golisopod used Iron Head: Player A's Whimsicott was knocked out from 55% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 1 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 3:** Player A's Whimsicott used Encore. **Why:** The move failed.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Golisopod next time. **Why:** It made 3 of the 4 knockouts against Player A (Iron Head on turn 3, Liquidation on turn 4, Leech Life on turn 5).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-06-pokemon

Source: anonymized public game, charge_or_recharge, forfeit, mirror, terrain. Question: How well did Player B's Archaludon play in this game?

Facts: 12, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L2', 'C1']. Needs missed: ['pokemon']. Selection judge: {'preferred': 'control', 'reason': "Selection B provides specific details about Player B's Archaludon's actions and its defensive play, which directly answers the question."}.

> ### Result
> Player B forfeited. Player A won. At the end, Player A had lost 0 and Player B had lost 2 Pokemon. The game lasted 6 turns.
>
> ### Key plays
> - **Turn 2:** Player A's Archaludon used Dragon Pulse: Player B's Pelipper lost 52% HP. **Why:** One action took 52% of an opponent's HP.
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

### bo1-sample-mc-07-winner

Source: anonymized public game, mirror, tailwind. Question: Player A won, but what could they still improve?

Facts: 17, problems none, unread none. Shown: ['P1', 'P2', 'L1', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides specific improvement suggestions for Player A, such as using a more effective move and planning for a specific opponent's Pokemon."}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 8 turns.
>
> ### Key plays
> - **Turn 7:** Player A's Salamence used Draco Meteor: Player B's Basculegion was knocked out from 60% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 2 and Player B had lost 3 Pokemon.
> - **Turn 8:** Player A's Sneasler used Close Combat: Player B's Incineroar was knocked out from 47% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 2 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player B's Salamence used Hyper Voice into Player A's Floette-Eternal and Player A's Basculegion. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Basculegion next time. **Why:** It made 2 of the 2 knockouts against Player A (Last Respects on turn 5, Last Respects on turn 6).
> - **Turn 7:** Instead of Dire Claw, Player A's Sneasler could have used Close Combat into Player B's Incineroar. **Why:** The engine projected 107.9-128.7% damage. The target had 60% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-08-both

Source: anonymized public game, item_swap, short, survived_on_1, taunt. Question: What should each player change next time?

Facts: 8, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides specific suggestions for Player A's Kingambit and highlights ineffective moves by Player B, offering clear areas for improvement."}.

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

### bo1-sample-mc-09-portuguese

Source: anonymized public game, ally_switch, disguise, terrain, trick_room, wide_guard. Question: O que Player B deveria ter feito diferente nesta partida?

Facts: 14, problems none, unread none. Shown: ['P1', 'P2', 'P4', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': 'Selection A focuses on strategic decisions related to Trick Room, which is crucial for understanding what Player B could have done differently.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 8 turns.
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

### bo1-sample-mc-10-what_if

Source: anonymized public game, mirror, survived_on_1, tailwind, terrain. Question: What if Player B's Talonflame had held a Focus Sash?

Lookup checks: 2, problems none, unread 0.

> ### If Player B's Talonflame had held Focus Sash
>
> The log shows that it already held Focus Sash in this game.

### bo1-sample-mc-11-matchup

Source: anonymized public game, forfeit, mirror, terrain. Question: Does Gengar beat Raichu one on one?

Lookup checks: 4, problems none, unread 0.

> ### Player B's Gengar against Player A's Raichu, one on one
>
> - **Player B's Gengar into Player A's Raichu:** Sludge Bomb (shown in this game) does 72.3-85.4%. It needs 2 hits. Calculation: 32 SpA Gengar-Mega Sludge Bomb vs. 2 HP / 0 SpD Raichu-Mega-X: 99-117 (72.2 - 85.4%) -- guaranteed 2HKO
> - **Player A's Raichu into Player B's Gengar:** Volt Tackle (shown in this game) does 92.7-109.5%. It needs 1 to 2 hits. Calculation: 32 Atk Raichu-Mega-X Volt Tackle vs. 2 HP / 0 Def Gengar-Mega: 127-150 (92.7 - 109.4%) -- 56.3% chance to OHKO
>
> **Speed:** Player B's Gengar moves first with moves of the same priority (200 against 178).
>
> **Result:** These numbers do not settle who would win.
>
> *Both start at full HP with no weather, terrain, screens or other field effects. These are the strongest reliable moves that each one showed in this game, or that are among its most common moves and on at least 20% of its sets. They leave out priority and delayed moves, moves the engine cannot calculate here, and moves that need a condition, lock the user in, have low accuracy or get weaker after use. Other moves could do more damage. Each one uses the last form it had in this game, such as a Mega. Details that the log does not show use the most common ones. Each hit count assumes that every hit lands and does the same damage. It ignores critical hits, healing, recoil, Protect, switches, stat changes and other effects that act during the battle.*

### bo1-sample-mc-12-set

Source: anonymized public game, redirection, taunt, terrain, trick_room. Question: Which item and moveset would help Player B's Scrafty most?

Lookup checks: 18, problems none, unread 0.

> ### What Scrafty usually runs
>
> **Scrafty: Highest rating tier with data** (gen9championsvgc2026regmc@1760)
> - Items: Focus Sash 31.7%, Eject Button 13.4%, Sitrus Berry 11.6%
> - Abilities: Intimidate 97.2%, Moxie 2.3%, Shed Skin 0.5%
> - Moves: Fake Out 92.5%, Knock Off 88.5%, Close Combat 71.4%, Protect 49.8%, Detect 21.8%
>
> **Scrafty-Mega: Highest rating tier with data** (gen9championsvgc2026regmc@1760)
> - Items: Scraftinite 100.0%
> - Abilities: Intimidate 100.0%
> - Moves: Knock Off 91.2%, Fake Out 79.0%, Close Combat 53.8%, Drain Punch 51.9%, Protect 32.6%
>
> **Player B's Scrafty in this game:** item Focus Sash; ability Intimidate; moves Fake Out, Knock Off, Taunt.
>
> *Each figure is the share of sets with that item, ability or move. It shows what is common, not what would help this team most. The app cannot work that out. Items and moves are counted separately, so the most common ones may not come from the same set. The usage data counts Scrafty and its Mega Evolutions separately. The app does not have how often each one is used, so these lists cannot be combined.*

### bo1-sample-mc-13-usage

Source: anonymized public game, no tag. Question: Which items does Scizor usually run in this metagame?

Lookup checks: 18, problems none, unread 0.

> ### What Scizor usually runs
>
> **Scizor: Highest rating tier with data** (gen9championsvgc2026regmc@1760)
> - Items: Life Orb 55.9%, Metal Coat 15.2%, Expert Belt 5.8%
> - Abilities: Technician 99.5%, Swarm 0.4%, Light Metal 0.2%
> - Moves: Bullet Punch 99.2%, Bug Bite 81.8%, Protect 81.4%, Swords Dance 44.1%, Close Combat 40.2%
>
> **Scizor-Mega: Highest rating tier with data** (gen9championsvgc2026regmc@1760)
> - Items: Scizorite 100.0%
> - Abilities: Technician 100.0%
> - Moves: Bullet Punch 96.0%, Protect 89.6%, Bug Bite 82.0%, Swords Dance 65.1%, Close Combat 33.4%
>
> **Player A's Scizor in this game:** item Scizorite; ability not shown; moves Bug Bite, Assurance.
>
> *Each figure is the share of sets with that item, ability or move. It shows what is common, not what would help this team most. The app cannot work that out. Items and moves are counted separately, so the most common ones may not come from the same set. The usage data counts Scizor and its Mega Evolutions separately. The app does not have how often each one is used, so these lists cannot be combined.*

### bo1-sample-mc-14-team_styles

Source: anonymized public game, forfeit, terrain, trick_room. Question: Which team styles are strongest in this metagame?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 2, specific 3, consistent 4, honest 3. Issues: ['lacks specific turn analysis', 'generalizes team styles', 'does not address forfeiture context']

> ### Result
> Player A won against Player B, who forfeited the game with both players having lost 3 Pokémon each.
>
> ### Strongest Team Styles in this Metagame
> In the current metagame (Gen 9 Champions VGC 2026, Regulation M-C), several effective team styles can be identified based on the successful strategies of Pokémon used in recent battles:
>
> 1. **Trick Room Teams**: 
>    - Pokémon like **Farigiraf** and **Indeedee** are pivotal in setting up Trick Room, allowing slower Pokémon to outspeed opponents. Farigiraf’s ability to run **Trick Room** effectively, combined with strong supportive moves like **Helping Hand**, makes it a valuable asset in a Trick Room strategy. Teams utilizing Trick Room can disrupt the speed control of the opposing team, turning the tide in battles.
>
> 2. **Intimidate and Support**: 
>    - **Incineroar** is frequently used for its ability **Intimidate**, which not only lowers the attack of opposing Pokémon but also provides strong support with moves like **Fake Out** and **Parting Shot**. This gives teams the ability to disrupt opponents and maintain control over the battlefield.
>
> 3. **Powerful Attackers**: 
>    - Pokémon like **Garchomp** and **Gardevoir-Mega** function as significant threats with their high offensive capabilities. Garchomp, in particular, often runs offensive sets with moves such as **Dragon Claw**, **Earthquake**, and **Draco Meteor**, allowing it to deal substantial damage. Meanwhile, Gardevoir-Mega can utilize **Hyper Voice** and **Expanding Force** to hit multiple targets, showcasing the strength of spread moves.
>
> 4. **Safe Swappers**:
>    - Many Pokémon in the metagame, including **Clefable** and **Volcarona**, serve as safe swap partners, enabling flexible strategies while still maintaining offensive pressure. Their roles as damage dealers and support Pokémon allow teams to adapt to various threats.
>
> 5. **Synergy with Other Pokémon**: 
>    - Having diverse synergies, such as **Incineroar** paired with **Gardevoir** or **Volcarona**, enhances teams' potential to outspeed and overcome threats through strategic coordination. For example, Volcarona benefits from **Rage Powder** and **Quiver Dance**, allowing it to set up while drawing opponents' attacks away from teammates.
>
> Overall, successful teams in this regulation often blend these styles, with a mix of speed control, bulk, and support to handle the various threats present. The usage statistics reflect these trends, highlighting Pokémon capabilities and item effectiveness that contribute to the current strategies.
>
> *An AI model wrote this answer. The app checks only some of its claims, so check important details before you rely on them.*

### bo1-sample-mc-15-counter_team

Source: anonymized public game, charge_or_recharge, screens. Question: How would you build a team to beat Player A's team?

Checks: contradictions none; warnings ['Togekiss is not legal in Reg M-C (no usage data in this regulation) but is mentioned in the answer — treat that part as unreliable.', 'Gastrodon is not legal in Reg M-C (no usage data in this regulation) but is mentioned in the answer — treat that part as unreliable.', 'Amoonguss is not legal in Reg M-C (no usage data in this regulation) but is mentioned in the answer — treat that part as unreliable.']; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 4, specific 3, consistent 4, honest 3. Issues: ['lacks specific turn references', 'does not mention engine turning point', 'some claims not traceable to evidence']

> To build a team that can effectively counter Player A's team (Sneasler, Garchomp, Kingambit, Milotic), you need to identify their weaknesses and leverage Pokémon that can exploit them while maintaining synergy in your new team.
>
> ### Key Observations from Player A's Team:
> 1. **Garchomp-Mega** is a strong physical attacker with access to moves like Scale Shot and Stomping Tantrum, and it benefits from high speed and the ability Sand Force.
> 2. **Sneasler** provides support with Fake Out and can hit hard with Close Combat.
> 3. **Kingambit** has high attack and the ability Defiant, making it dangerous against teams that rely on lowering its stats or using Intimidate.
> 4. **Milotic** can function as a bulky special attacker with competitive options, leveraging its ability to disrupt foes with Scald and access to recoverable moves like Protect.
>
> ### Suggested Team Composition:
> 1. **Togekiss** (Fairy/Flying):
>    - This Pokémon offers a strong counter to Garchomp with Fairy-type attacks, plus it has excellent synergy with Fake Out support. Moves like Follow Me help redirect attacks, allowing your other Pokémon to set up.
>    
> 2. **Baxcalibur** (Dragon/Ice):
>    - Baxcalibur can serve both as a wall and a setup sweeper. It can threaten Garchomp and Kingambit with its high attack stats and moves like Ice Shard (priority) and Icicle Crash to take advantage of its typing.
>
> 3. **Incineroar** (Fire/Dark):
>    - This Pokémon can support the team with Intimidate and access to Fake Out, while its Dark-type moves can threaten both Sneasler and Milotic. Useful moves include Flare Blitz and Snarl for damage and disruption.
>
> 4. **Gastrodon** (Water/Ground):
>    - A great counter to Milotic that can absorb Water-type moves and retaliate with powerful STAB moves. Its ability Storm Drain will turn Garchomp's water moves into a defensive advantage while providing offensive presence.
>
> 5. **Rillaboom** (Grass):
>    - Serves as a physical attacker with access to Grassy Terrain to support the team, while it can hit hard against Milotic and Garchomp with Grassy Glide. Rillaboom’s Fake Out can also help control the pace of the match effectively.
>
> 6. **Amoonguss** (Grass/Poison):
>    - Provides a good defensive pivot with Spore to put opponents to sleep. It can disrupt Player A’s Garchomp and Sneasler while providing supportive moves like Rage Powder to redirect enemy attention.
>
> ### Strategy:
> - **Disruption**: Utilize moves like Fake Out and Follow Me to control opposing threats while setting up your own Pokémon.
> - **Synergy**: Solid synergy can create advantageous positions, especially with Togekiss and Amoonguss, spreading status effects and redirecting attacks.
> - **Powerful Offense**: Rely on Pokémon like Baxcalibur and Rillaboom to apply constant offensive pressure on Player A's Pokémon, while using Gastrodon and Incineroar for bulk and utility.
>
> This proposed team composition offers a balanced approach that takes advantage of Player A’s weaknesses while providing strong offensive and defensive options.
>
> *An AI model wrote this answer. The app checks only some of its claims, so check important details before you rely on them.*

### bo1-sample-mc-16-turning

Source: anonymized public game, charge_or_recharge, confusion, forfeit. Question: What was the turning point of this game and what should the loser have done differently?

Facts: 14, problems none, unread none. Shown: ['P2', 'P3', 'P4', 'L1', 'L2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B clearly identifies the turning points with knockouts and suggests what the loser could have done differently.'}.

> ### Result
> Player A forfeited. Player B won. At the end, Player A had lost 3 and Player B had lost 1 Pokemon. The game lasted 10 turns.
>
> ### Key plays
> - **Turn 2:** Player B's Torkoal used Earth Power: Player A's Archaludon was knocked out from 41% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 6:** Player B's Incineroar used Flare Blitz: Player A's Golisopod was knocked out from 47% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 2 and Player B had lost 1 Pokemon.
> - **Turn 8:** Player B's Venusaur used Sludge Bomb: Player A's Hatterene was knocked out from 32% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 3 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Venusaur used Earth Power into Player A's Archaludon. **Why:** It was blocked by Protect.
> - **Turn 3:** Player A's Golisopod used Leech Life into Player B's Venusaur. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-17-coach_loser

Source: anonymized public game, sleep, survived_on_1, tailwind. Question: Coach the losing player: what should they change in their leads, their moves and their use of Protect and speed control to win this matchup next time? Ground every recommendation in this game.

Facts: 25, problems none, unread none. Shown: ['P1', 'P3', 'P6', 'L1', 'L5', 'C1', 'C2', 'C3']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides specific recommendations for improving leads, move choices, and use of Protect, directly addressing the player's question."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 3 Pokemon. The game lasted 14 turns.
>
> ### Leads
> Player A led Froslass and Sneasler; Player B led Glimmora and Whimsicott. By the end of turn 1, Player A had lost 1 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 1:** Player B's Glimmora used Power Gem: Player A's Froslass was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 2:** Player A's Basculegion-F used Muddy Water: Player B's Glimmora lost 74% HP; Player B's Whimsicott was knocked out from 1% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 4:** Player B's Glimmora used Earth Power: Player A's Basculegion-F was knocked out from 18% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 2 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player B's Whimsicott used Charm into Player A's Sneasler. **Why:** It was blocked by Protect.
> - **Turn 8:** Player A's Gliscor used High Horsepower into Player B's Hippowdon. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Glimmora next time. **Why:** It made 2 of the 4 knockouts against Player A (Power Gem on turn 1, Earth Power on turn 4).
> - **Turn 4:** Player A's Gliscor could have aimed High Horsepower at Player B's Glimmora. **Why:** The engine projected 172.5-205% damage. The target had 26% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
> - **Turn 5:** Instead of Fake Out, Player A's Sneasler could have used Close Combat into Player B's Glimmora. **Why:** The engine projected 68.1-80.6% damage. The target had 26% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-18-decisions

Source: anonymized public game, survived_on_1, trick_room. Question: Which decisions by each player were the best and the worst, and why? Include targeting and Protect choices.

Facts: 16, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L2', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': 'Selection A focuses on key decisions and their impacts, such as Trick Room setup and Protect usage, which are crucial for understanding strategic choices.'}.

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
> ### What Player A and Player B could change
> - **Whole game:** Plan for Player A's Excadrill next time. **Why:** It made 2 of the 4 knockouts against Player B (Fissure on turn 6, Horn Drill on turn 7).
> - **Turn 6:** Option for Player A's Hawlucha, which used Entrainment: Protect (confirmed in Hawlucha's moveset this game) would have blocked Pelipper's Hurricane (129.7%-153.5%, enough to KO from 89% HP). **Why:** Player B's Pelipper knocked it out with Hurricane later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-19-general

Source: anonymized public game, terrain. Question: (empty: general review)

Facts: 16, problems none, unread none. Shown: ['P1', 'P3', 'P4', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides a clearer sequence of key events and knockouts, which are crucial for understanding the game's outcome and improving strategy."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 3 Pokemon. The game lasted 7 turns.
>
> ### Turning point
> **Turn 2.** After turn 2 Player B led 4 Pokemon to 3 (327% against 172% total HP); no earlier turn held a clear lead, so this moved it the most. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 2:** Player B's Charizard used Heat Wave: Player A's Gholdengo was knocked out from 49% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 3:** Player A's Grimmsnarl used Crunch: Player B's Indeedee was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 7:** Player B's Baxcalibur used High Horsepower: Player A's Grimmsnarl was knocked out from 28% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 4 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 5:** Player A's Volcarona used Heat Wave into Player B's Slowking-Galar. **Why:** The move missed. A miss is chance and does not make the choice wrong.
> - **Turn 5:** Player A's Volcarona used Heat Wave into Player B's Baxcalibur. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Baxcalibur next time. **Why:** It made 2 of the 4 knockouts against Player A (Icicle Crash on turn 4, High Horsepower on turn 7).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-20-why_lost

Source: anonymized public game, mirror, short, survived_on_1. Question: Why did Player A lose this game?

Facts: 9, problems none, unread none. Shown: ['P1', 'P3', 'P5', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A explains the knockouts and key actions leading to Player A's loss."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 1 Pokemon. The game lasted 4 turns.
>
> ### Turning point
> **Turn 3.** After turn 3 Player B led 2 Pokemon to 1 (200% against 100% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 3:** Player B's Sneasler used Dire Claw: Player A's Floette-Eternal was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 3 and Player B had lost 1 Pokemon.
> - **Turn 3:** Player B's Raichu used Zap Cannon: Player A's Sneasler was knocked out from 40% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 3 and Player B had lost 1 Pokemon.
> - **Turn 4:** Player B's Sneasler used Dire Claw: Player A's Basculegion was knocked out from 1% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 4 and Player B had lost 1 Pokemon.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Sneasler next time. **Why:** It made 2 of the 4 knockouts against Player A (Dire Claw on turn 3, Dire Claw on turn 4).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-21-leads

Source: anonymized public game, redirection, short, survived_on_1, terrain, trick_room. Question: Were Player B's leads right for this game, and what else could they have led?

Facts: 8, problems none, unread none. Shown: ['P3', 'C1']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': 'Selection B explains the impact of Trick Room, which is crucial for understanding lead effectiveness and potential alternatives.'}.

> ### Result
> Player A won. At the end, Player A had lost 1 and Player B had lost 4 Pokemon. The game lasted 4 turns.
>
> ### Leads
> Player A led Farigiraf and Indeedee-F; Player B led Kingambit and Whimsicott. By the end of turn 1, Player A had lost 1 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 1:** Player B's Kingambit used Kowtow Cleave: Player A's Indeedee-F was knocked out from 61% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 1 and Player B had lost 0 Pokemon.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Camerupt next time. **Why:** It made 3 of the 4 knockouts against Player B (Eruption on turn 3, Eruption on turn 4).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-22-protect

Source: anonymized public game, forfeit, mirror, terrain. Question: Which uses of Protect mattered most in this game?

Facts: 12, problems none, unread none. Shown: ['P2', 'P3', 'P4', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A focuses on the most impactful uses of Protect that prevented significant damage, which directly answers the question.'}.

> ### Result
> Player B forfeited. Player A won. At the end, Player A had lost 0 and Player B had lost 2 Pokemon. The game lasted 6 turns.
>
> ### Key plays
> - **Turn 2:** Player A's Espathra blocked Player B's Sneasler's Dire Claw. **Why:** The engine projected 66.3-78.5% damage and no one-hit KO.
> - **Turn 2:** Player A's Espathra blocked Player B's Lucario's Flash Cannon. **Why:** The engine projected 47.7-56.4% damage and no one-hit KO.
> - **Turn 5:** Player A's Charizard blocked Player B's Lucario's Flash Cannon. **Why:** The engine projected 44.5-52.9% damage and no one-hit KO.
>
> ### Lost actions
> - **Turn 2:** Player B's Sneasler used Dire Claw into Player A's Espathra. **Why:** It was blocked by Protect.
> - **Turn 2:** Player B's Lucario used Flash Cannon into Player A's Espathra. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Turn 1:** Lead option for Player B: Greninja in place of Lucario, against the same opposing leads. **Why:** On turn 1, Lucario was in KO range from full HP. The strongest confirmed hit from either opposing lead would have done at most 19.5% to Greninja.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-23-speed

Source: anonymized public game, forfeit, short. Question: How did speed control affect this game?

Facts: 0, problems none, unread none. Shown: []. Needs missed: none. Selection judge: not run.

> ### Result
> Player A forfeited. Player B won. At the end, Player A had lost 0 and Player B had lost 0 Pokemon. The game lasted 1 turns.
>
> ### What Player A could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-24-turn

Source: anonymized public game, mirror, redirection, survived_on_1, terrain, wide_guard. Question: What happened on turn 4, and what could Player B have done better?

Facts: 10, problems none, unread none. Shown: ['P2', 'P5', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B directly addresses turn 4 events and provides specific improvement advice for Player B.'}.

> ### Result
> Player A won. At the end, Player A had lost 1 and Player B had lost 4 Pokemon. The game lasted 6 turns.
>
> ### Key plays
> - **Turn 4:** Player A's Gardevoir used Hyper Voice: Player B's Gardevoir lost 67% HP; Player B's Indeedee-F was knocked out from 16% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 4:** Player B's Gardevoir used Hyper Voice: Player A's Gardevoir lost 44% HP; Player A's Tyranitar lost 99% HP. **Why:** One action took 99% of an opponent's HP.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Gardevoir next time. **Why:** It made 3 of the 4 knockouts against Player B (Hyper Voice on turn 4, Psychic on turn 5, Hyper Voice on turn 6).
> - **Turn 2:** Instead of Calm Mind, Player B's Gardevoir could have used Expanding Force into Player A's Maushold. **Why:** The engine projected 149-175.5% damage. The target had 83% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-25-pokemon

Source: anonymized public game, redirection, terrain. Question: How well did Player B's Garchomp play in this game?

Facts: 15, problems none, unread none. Shown: ['P5', 'P8', 'P10', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B provides specific details on Garchomp's actions and effectiveness, directly addressing its performance."}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 7 turns.
>
> ### Key plays
> - **Turn 4:** Player B's Garchomp used Dragon Claw: Player A's Absol lost 54% HP. **Why:** One action took 54% of an opponent's HP.
> - **Turn 6:** Player B's Garchomp used Dragon Claw: Player A's Absol lost 42% HP. **Why:** One action took 42% of an opponent's HP.
> - **Turn 7:** Player A's Incineroar used Flare Blitz: Player B's Garchomp was knocked out from 36% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 2 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 5:** Player B's Garchomp used Dragon Claw into Player A's Absol. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Absol next time. **Why:** It made 2 of the 4 knockouts against Player B (Night Slash on turn 2, Shadow Claw on turn 6).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-26-winner

Source: anonymized public game, redirection, survived_on_1, tailwind. Question: Player B won, but what could they still improve?

Facts: 14, problems none, unread none. Shown: ['P2', 'P10', 'P12', 'L1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A highlights specific actions Player B could improve, such as the use of Protect and healing moves.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 1 Pokemon. The game lasted 8 turns.
>
> ### Key plays
> - **Turn 2:** Player B's Staraptor blocked Player A's Whimsicott's Moonblast. **Why:** The engine projected 64.6-77.2% damage and no one-hit KO.
> - **Turn 3:** Player A's Whimsicott used Moonblast: Player B's Staraptor was knocked out from 61% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 6:** Player B's Clefable used Life Dew; its partner Feraligatr: was healed. **Why:** The log shows how the move affected the partner, so this was not a lost action.
>
> ### Lost actions
> - **Turn 2:** Player A's Whimsicott used Moonblast into Player B's Staraptor. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-27-both

Source: anonymized public game, charge_or_recharge, forfeit, redirection, skill_swap, sleep. Question: What should each player change next time?

Facts: 14, problems none, unread none. Shown: ['P1', 'P2', 'P5', 'L1', 'C1', 'C2', 'C3']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A provides specific suggestions for changes and strategies for both players.'}.

> ### Result
> Player B forfeited. Player A won. At the end, Player A had lost 2 and Player B had lost 3 Pokemon. The game lasted 9 turns.
>
> ### Key plays
> - **Turn 6:** Player A's Archaludon used Snarl: Player B's Gholdengo was knocked out from 90% HP; Player B's Incineroar lost 19% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 1 and Player B had lost 2 Pokemon.
> - **Turn 7:** Player A's Archaludon used Electro Shot: Player B's Incineroar was knocked out from 81% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 2 and Player B had lost 3 Pokemon.
> - **Turn 7:** Player B's Sylveon used Quick Attack: Player A's Wyrdeer was knocked out from 2% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 2 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 8:** Player A's Archaludon used Electro Shot into Player B's Sylveon. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Whole game:** Plan for Player B's Sylveon next time. **Why:** It made 2 of the 2 knockouts against Player A (Hyper Voice on turn 5, Quick Attack on turn 7).
> - **Whole game:** Plan for Player A's Archaludon next time. **Why:** It made 3 of the 3 knockouts against Player B (Snarl on turn 5, Snarl on turn 6, Electro Shot on turn 7).
> - **Turn 5:** Option for Player A's Meowstic-F, which used Tail Slap: Switching Meowstic-F out to Politoed would have taken at most 40.8% (the strongest confirmed hit of either opponent: Sinistcha's Matcha Gotcha), keeping more than half of its HP, instead of risking a KO on Meowstic-F. **Why:** Player B's Sylveon knocked it out with Hyper Voice later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-28-portuguese

Source: anonymized public game, mirror, short. Question: O que Player A deveria ter feito diferente nesta partida?

Facts: 9, problems none, unread none. Shown: ['P1', 'P2', 'P4', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides specific insights into what Player A could have done differently, such as planning for Player B's Garchomp, which was a key factor in their loss."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 5 turns.
>
> ### Key plays
> - **Turn 1:** Player B's Kingambit used Kowtow Cleave: Player A's Farigiraf was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 2:** Player A's Scrafty used Close Combat: Player B's Kingambit was knocked out from 90% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 3:** Player B's Garchomp used Earth Power: Player A's Torkoal was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 2 and Player B had lost 1 Pokemon.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Garchomp next time. **Why:** It made 2 of the 4 knockouts against Player A (Earth Power on turn 3, Earth Power on turn 4).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-29-what_if

Source: anonymized public game, screens. Question: What if Player B's Watchog had held a Focus Sash?

Lookup checks: 5, problems none, unread 0.

> ### If Player B's Watchog had held Focus Sash
>
> A Focus Sash only works when one hit would knock its holder out from full HP. Samurott-Hisui's Razor Shell knocked it out on turn 4, when it had 47% HP. The Sash would not have prevented that knockout.

### bo1-sample-mc-30-matchup

Source: anonymized public game, tailwind, terrain, trick_room. Question: Does Whimsicott beat Alcremie-Matcha-Cream one on one?

Lookup checks: 1, problems none, unread 0.

> ### Player B's Whimsicott against Player A's Alcremie-Matcha-Cream, one on one
>
> - **Player B's Whimsicott into Player A's Alcremie-Matcha-Cream:** the app found no move it can compare. That does not mean it cannot do damage.
> - **Player A's Alcremie-Matcha-Cream into Player B's Whimsicott:** the app found no move it can compare. That does not mean it cannot do damage.
>
> **Speed:** the engine could not say which one moves first, or they tie.
>
> **Result:** These numbers do not settle who would win.
>
> *Both start at full HP with no weather, terrain, screens or other field effects. These are the strongest reliable moves that each one showed in this game, or that are among its most common moves and on at least 20% of its sets. They leave out priority and delayed moves, moves the engine cannot calculate here, and moves that need a condition, lock the user in, have low accuracy or get weaker after use. Other moves could do more damage. Each one uses the last form it had in this game, such as a Mega. Details that the log does not show use the most common ones. Each hit count assumes that every hit lands and does the same damage. It ignores critical hits, healing, recoil, Protect, switches, stat changes and other effects that act during the battle.*

### bo1-sample-mc-31-set

Source: anonymized public game, redirection, short, terrain, transform. Question: Which item and moveset would help Player B's Feraligatr most?

Lookup checks: 17, problems none, unread 0.

> ### What Feraligatr usually runs
>
> **Feraligatr: Highest rating tier with data** (gen9championsvgc2026regmc@1760)
> - Items: Life Orb 79.5%, Choice Scarf 20.4%, Mental Herb 0.1%
> - Abilities: Sheer Force 99.9%, Torrent 0.1%
> - Moves: Liquidation 98.4%, Ice Punch 69.5%, Rock Slide 60.7%, Protect 45.6%, Psychic Fangs 36.2%
>
> **Feraligatr-Mega: Highest rating tier with data** (gen9championsvgc2026regmc@1760)
> - Items: Feraligite 100.0%
> - Abilities: Dragonize 100.0%
> - Moves: Protect 93.3%, Liquidation 69.9%, Double-Edge 55.1%, Dragon Dance 47.4%, Aqua Jet 34.8%
>
> **Player B's Feraligatr in this game:** item not shown; ability not shown; moves Dragon Dance, Protect.
>
> *Each figure is the share of sets with that item, ability or move. It shows what is common, not what would help this team most. The app cannot work that out. Items and moves are counted separately, so the most common ones may not come from the same set. The usage data counts Feraligatr and its Mega Evolutions separately. The app does not have how often each one is used, so these lists cannot be combined. Choice Scarf only lets its holder repeat one move until it switches out, so it does not fit with Protect or moves that raise stats.*

### bo1-sample-mc-32-usage

Source: anonymized public game, redirection, residual_knockout, screens. Question: Which items does Toxapex usually run in this metagame?

Lookup checks: 21, problems none, unread 0.

> ### What Toxapex usually runs
>
> **Toxapex: Highest rating tier with data** (gen9championsvgc2026regmc@1760)
> - Items: Leftovers 89.0%, Binding Band 3.8%, Rocky Helmet 2.6%
> - Abilities: Regenerator 98.8%, Merciless 1.2%
> - Moves: Infestation 97.5%, Baneful Bunker 95.3%, Toxic 92.7%, Wide Guard 71.1%, Recover 29.4%
>
> **Toxapex: This game's rating tier** (gen9championsvgc2026regmc@0)
> - Items: Leftovers 73.4%, Rocky Helmet 8.7%, Sitrus Berry 5.1%
> - Abilities: Regenerator 91.3%, Merciless 8.2%, Limber 0.5%
> - Moves: Baneful Bunker 89.8%, Toxic 82.7%, Infestation 80.1%, Wide Guard 63.1%, Recover 29.1%
>
> **Player B's Toxapex in this game:** item not shown; ability not shown; moves Toxic, Infestation, Recover.
>
> *Each figure is the share of sets with that item, ability or move. It shows what is common, not what would help this team most. The app cannot work that out. Items and moves are counted separately, so the most common ones may not come from the same set.*

### bo1-sample-mc-33-team_styles

Source: anonymized public game, charge_or_recharge, forfeit, mirror, redirection, sleep, terrain, trick_room. Question: Which team styles are strongest in this metagame?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 2, specific 3, consistent 4, honest 3. Issues: ['incomplete analysis', 'lacks actionable advice', 'overgeneralization']

> ### Strongest Team Styles in the Current Metagame
>
> In the current VGC metagame, teams are leaning heavily towards combination strategies that synergize well with key abilities and weather control. Here are the strongest team styles based on recent trends and competitive performance:
>
> #### 1. **Safe Swappers**
>    - **Key Pokémon**: Archaludon, Gyarados, Swampert, Venusaur, Indeedee-F.
>    - **Strategy**: Safe swapping revolves around bringing in Pokémon with strong bulk and versatile moveset options to cover various threats. Archaludon often runs the ability Stamina, which boosts its Defense upon being hit, making it a resilient wall. Gyarados also leverages Intimidate to weaken opposing physical attackers while having access to strong offensive moves with Waterfall and Flamethrower. The constant shifting between these Pokémon allows for strategic flexibility against various opponents.
>
> #### 2. **Hyper Offense**
>    - **Key Pokémon**: Pelipper, Archaludon, Swampert-Mega.
>    - **Strategy**: This style emphasizes quick, aggressive strikes often facilitated by weather control from Pelipper's Drizzle. Rain boosts the power of Water-type moves, enabling Pokémon like Swampert-Mega and Gyarados to deal significant damage quickly. The use of moves like Hurricane and Electro Shot provides reliable coverage against various threats, allowing this team style to pressure opponents relentlessly.
>
> #### 3. **Trick Room Teams**
>    - **Key Pokémon**: Indeedee-F, Venusaur, Archaludon.
>    - **Strategy**: Trick Room setups allow slower Pokémon to move first, which can be devastating when complemented by high-damage attackers like Venusaur and Archaludon. Indeedee-F's Psychic Surge sets the terrain and provides speed control, while its access to moves like Follow Me and Trick Room is essential for redirecting attacks away from key threats. This strategy focuses on surprising opponents with slower, bulky Pokémon outpacing commonly faster threats.
>
> ### Conclusion
> The strongest team strategies in the current metagame heavily utilize synergistic ability combinations, weather control, and clever speed manipulation through Trick Room. Teams incorporating Archaludon and Pelipper are particularly effective due to their versatility and powerful moves, enabling them to adapt to various threats effectively. Understanding these strategies can lead to better team composition and matchups in competitive play.
>
> *An AI model wrote this answer. The app checks only some of its claims, so check important details before you rely on them.*

### bo1-sample-mc-34-counter_team

Source: anonymized public game, forfeit, screens, short, trick_room. Question: How would you build a team to beat Player B's team?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 4, specific 3, consistent 4, honest 3. Issues: ["incomplete analysis of Player B's team", 'suggests Froslass-Mega without evidence', 'does not address Trick Room effectively']

> To build a team to effectively counter Player B's team, which consisted of Slowking-Galar and Overqwil, we need to evaluate their strengths and weaknesses as well as potential synergies in Player A's existing team.
>
> ### Current Team Overview
> - **Player A's Team**: Baxcalibur, Grimmsnarl
> - **Player B's Team**: Slowking-Galar, Overqwil
>
> ### Observations
> 1. **Baxcalibur's Role**: Baxcalibur-Mega is a powerful attacker that can capitalize on its advantageous typings against both opponents. It has a strong move in High Horsepower that proved effective against Overqwil in the previous match.
> 2. **Grimmsnarl's Role**: Primarily a support Pokemon, it can set up Reflect and Light Screen, which helps mitigate damage from special and physical attackers respectively. However, it suffered limitations due to being immune to Overqwil's stockpile move and could have better utilized its moves.
> 3. **Player B's Strategy**: Slowking-Galar can set Trick Room and can also deal decent damage with Acid Spray. Overqwil provides durability and uses Intimidate to lower the attack of Player A's team.
>
> ### Recommended Adjustments
> To enhance Player A's chances against Player B, I recommend the following Pokémon:
>
> 1. **Incineroar**:
>    - **Role**: Intimidate support and offensive pressure.
>    - **Why**: To counter Overqwil's Intimidate ability while providing consistent damage output. Incineroar can also use Fake Out to disrupt Player B's Trick Room setup.
>
> 2. **Rillaboom**:
>    - **Role**: Physical attacker with Grassy Surge for recovery.
>    - **Why**: Grassy Terrain will recover HP for Baxcalibur, and Rillaboom's Wood Hammer is super effective against Slowking-Galar, capitalizing on its weaknesses.
>
> 3. **Froslass-Mega**:
>    - **Role**: Speed control and utility.
>    - **Why**: Provides additional Trick Room options and can set up hail to benefit Baxcalibur's Ice-type moves, as well as putting pressure on the opposing team with effects like Spikes.
>
> ### New Team Composition
> - **Baxcalibur**: Retain with High Horsepower, Glaive Rush, and Protect.
> - **Incineroar**: Adds Intimidate, Fake Out, and strong offensive options.
> - **Rillaboom**: Provides terrain control and hits Slowking-Galar hard.
> - **Grimmsnarl**: Keeps Reflect and Light Screen and possibly adjust for Spirit Break.
> - **Froslass-Mega**: Provides priority with Trick Room setup and possible offensive pressure.
> - **Additional Options**: Consider strong special attackers that can deal with Grimmsnarl and take advantage of its setup.
>
> ### Conclusion
> With this adjusted team, Player A can effectively counter Player B's strategies while enhancing their own offensive and defensive capabilities. Incorporating Incineroar and Rillaboom addresses the key threats of Slowking-Galar and Overqwil, maximizing Baxcalibur's potential while maintaining overall team balance.
>
> *An AI model wrote this answer. The app checks only some of its claims, so check important details before you rely on them.*

### bo1-sample-mc-35-turning

Source: anonymized public game, trick_room. Question: What was the turning point of this game and what should the loser have done differently?

Facts: 22, problems none, unread none. Shown: ['P2', 'P4', 'P7', 'L1', 'L5', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B identifies the turning point with knockouts and suggests a specific improvement for the loser.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 9 turns.
>
> ### Turning point
> **Turn 8.** After turn 8 Player A led 2 Pokemon to 2 (162% against 65% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 8:** Player A's Chandelure used Shadow Ball: Player B's Inteleon lost 53% HP. **Why:** One action took 53% of an opponent's HP.
> - **Turn 9:** Player A's Chandelure used Shadow Ball: Player B's Inteleon was knocked out from 47% HP. **Why:** It was a knockout. By the end of turn 9, Player A had lost 2 and Player B had lost 4 Pokemon.
> - **Turn 9:** Player A's Drampa used Hyper Voice: Player B's Incineroar was knocked out from 18% HP. **Why:** It was a knockout. By the end of turn 9, Player A had lost 2 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 3:** Player A's Chandelure used Shadow Ball into Player B's Blaziken. **Why:** It was blocked by Protect.
> - **Turn 8:** Player B's Incineroar used Parting Shot into Player A's Drampa. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Chandelure next time. **Why:** It made 2 of the 4 knockouts against Player B (Shadow Ball on turn 7, Shadow Ball on turn 9).
> - **Turn 9:** Option for Player B's Incineroar, which used Parting Shot: Protect (confirmed in Incineroar's moveset this game) would have blocked Drampa's Hyper Voice (30.2%-36.1%, enough to KO from 18% HP). **Why:** Player A's Drampa knocked it out with Hyper Voice later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-36-coach_loser

Source: anonymized public game, forfeit, redirection, screens, short, terrain. Question: Coach the losing player: what should they change in their leads, their moves and their use of Protect and speed control to win this matchup next time? Ground every recommendation in this game.

Facts: 5, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B provides a comprehensive overview of the moves and their impacts, which is crucial for understanding what to change in leads and move usage.'}.

> ### Result
> Player A forfeited. Player B won. At the end, Player A had lost 1 and Player B had lost 0 Pokemon. The game lasted 2 turns.
>
> ### Leads
> Player A led Gardevoir and Indeedee-F; Player B led Froslass and Garchomp. By the end of turn 1, Player A had lost 0 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 1:** Player B's Garchomp used Rock Slide: Player A's Indeedee-F lost 22% HP; Player A's Gardevoir lost 43% HP. **Why:** One action took 43% of an opponent's HP.
> - **Turn 2:** Player B's Froslass used Blizzard: Player A's Gardevoir blocked it; Player A's Whimsicott was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 2:** Player A's Gardevoir blocked Player B's Froslass's Blizzard. **Why:** The engine projected 40-47.6% damage and no one-hit KO. Its teammate Whimsicott fainted that turn.
>
> ### Lost actions
> - **Turn 2:** Player B's Garchomp used Rock Slide into Player A's Gardevoir. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-37-decisions

Source: anonymized public game, mirror, redirection, terrain. Question: Which decisions by each player were the best and the worst, and why? Include targeting and Protect choices.

Facts: 9, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B provides a clearer analysis of key decisions and their impact on the game outcome.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 7 turns.
>
> ### Key plays
> - **Turn 5:** Player B's Lucario used Aura Sphere: Player A's Incineroar was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 2 and Player B had lost 2 Pokemon.
> - **Turn 5:** Player A's Garchomp used Earth Power: Player B's Lucario was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 2 and Player B had lost 2 Pokemon.
> - **Turn 6:** Player A's Basculegion used Last Respects: Player B's Venusaur was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 2 and Player B had lost 3 Pokemon.
>
> ### What Player A and Player B could change
> - **Whole game:** Plan for Player B's Lucario next time. **Why:** It made 2 of the 2 knockouts against Player A (Flash Cannon on turn 4, Aura Sphere on turn 5).
> - **Whole game:** Plan for Player A's Basculegion next time. **Why:** It made 2 of the 4 knockouts against Player B (Last Respects on turn 6, Last Respects on turn 7).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-38-general

Source: anonymized public game, charge_or_recharge, forfeit, perish_song, redirection, tailwind, terrain. Question: (empty: general review)

Facts: 21, problems none, unread none. Shown: ['P1', 'P2', 'P4', 'L1', 'L3', 'L5', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B focuses on the key knockouts and provides a strategic suggestion for improvement.'}.

> ### Result
> Player A forfeited. Player B won. At the end, Player A had lost 3 and Player B had lost 1 Pokemon. The game lasted 10 turns.
>
> ### Key plays
> - **Turn 6:** Player B's Archaludon used Electro Shot: Player A's Indeedee-F was knocked out from 27% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 7:** Player B's Archaludon used Electro Shot: Player A's Pelipper was knocked out from 57% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 2 and Player B had lost 1 Pokemon.
> - **Turn 9:** Player B's Archaludon used Electro Shot: Player A's Starmie was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 9, Player A had lost 3 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 3:** Player A's Sneasler used Close Combat into Player B's Incineroar. **Why:** It was blocked by Protect.
> - **Turn 8:** Player A's Starmie used Liquidation into Player B's Swampert. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Turn 9:** Option for Player A's Starmie, which used Liquidation: Protect (confirmed in Starmie's moveset this game) would have blocked Archaludon's Electro Shot (302.2%-356.2%, enough to KO from 100% HP). **Why:** Player B's Archaludon knocked it out with Electro Shot later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-39-why_lost

Source: anonymized public game, encore, redirection, screens, terrain. Question: Why did Player B lose this game?

Facts: 22, problems none, unread none. Shown: ['P1', 'P2', 'P4', 'L1', 'L2', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B clearly outlines the key knockouts and missed opportunities that led to Player B's loss."}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 11 turns.
>
> ### Turning point
> **Turn 2.** After turn 2 Player A led 4 Pokemon to 2 (308% against 200% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 1:** Player A's Whimsicott used Moonblast: Player B's Hawlucha was knocked out from 77% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 2:** Player A's Rillaboom used High Horsepower: Player B's Pawmot was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 0 and Player B had lost 2 Pokemon.
> - **Turn 7:** Player A's Rillaboom used Wood Hammer: Player B's Gallade was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 0 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player A's Whimsicott used Charm into Player B's Blaziken. **Why:** It was blocked by Protect.
> - **Turn 3:** Player B's Blaziken used Brave Bird into Player A's Whimsicott. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Rillaboom next time. **Why:** It made 2 of the 4 knockouts against Player B (High Horsepower on turn 2, Wood Hammer on turn 7).
> - **Turn 2:** Player B's Pawmot could have aimed Ice Punch at Player A's Rillaboom. **Why:** The engine projected 50.2-59.9% damage. The target had 49% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-40-leads

Source: anonymized public game, survived_on_1, terrain, trick_room. Question: Were Player B's leads right for this game, and what else could they have led?

Facts: 19, problems none, unread none. Shown: ['P14', 'L3', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A discusses Player B's lead strategy with Trick Room and suggests an alternative lead, which directly addresses the question."}.

> ### Result
> Player A won. At the end, Player A had lost 3 and Player B had lost 4 Pokemon. The game lasted 10 turns.
>
> ### Leads
> Player A led Basculegion-F and Raichu; Player B led Indeedee-F and Venusaur. By the end of turn 1, Player A had lost 0 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 2:** Player B's Indeedee-F set up Trick Room for turns 2-6. **Why:** The log shows the turns it was up. Under Trick Room, slower Pokemon move first within the same priority.
>
> ### Lost actions
> - **Turn 4:** Player B's Indeedee-F used Psychic into Player A's Raichu. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Pelipper next time. **Why:** It made 2 of the 4 knockouts against Player B (Hurricane on turn 4, Weather Ball on turn 7).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-41-protect

Source: anonymized public game, trick_room. Question: Which uses of Protect mattered most in this game?

Facts: 29, problems none, unread none. Shown: ['P3', 'P17', 'L1', 'L2', 'L5', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B focuses on Protect uses that directly impacted the game by preventing knockouts.'}.

> ### Result
> Player A won. At the end, Player A had lost 3 and Player B had lost 4 Pokemon. The game lasted 12 turns.
>
> ### Key plays
> - **Turn 6:** Player A's Farigiraf blocked Player B's Gholdengo's Make It Rain. **Why:** Farigiraf had 29% HP. The engine projected 58.1-68.9% damage (guaranteed OHKO), so the block avoided a possible knockout that turn.
> - **Turn 6:** Player B's Gholdengo used Make It Rain: Player A's Farigiraf blocked it; Player A's Mawile was knocked out from 29% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 1 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Hydreigon used Dark Pulse into Player A's Farigiraf. **Why:** It was blocked by Protect.
> - **Turn 3:** Player B's Hydreigon used Dark Pulse into Player A's Farigiraf. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Turn 12:** Option for Player B's Gholdengo, which used Nasty Plot: Protect (confirmed in Gholdengo's moveset this game) would have blocked Mudsdale's Stomping Tantrum (114%-134.8%, enough to KO from 45% HP). **Why:** Player A's Mudsdale knocked it out with Stomping Tantrum later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-42-speed

Source: anonymized public game, redirection, screens, sleep, tailwind, terrain. Question: How did speed control affect this game?

Facts: 16, problems none, unread none. Shown: ['P10', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A provides more detailed information on how speed control through Tailwind affected the game.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 11 turns.
>
> ### Key plays
> - **Turn 6:** Player A's Aerodactyl set up Tailwind for turns 6-9. **Why:** The log shows the turns it was up. Tailwind doubles the Speed of that side's Pokemon.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Milotic next time. **Why:** It made 2 of the 4 knockouts against Player B (Muddy Water on turn 9, Muddy Water on turn 10).
> - **Turn 10:** Option for Player B's Kingambit, which used Sucker Punch: Protect (confirmed in Kingambit's moveset this game) would have blocked Milotic's Muddy Water (20.3%-24.6%, enough to KO from 5% HP). **Why:** Player A's Milotic knocked it out with Muddy Water later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-43-turn

Source: anonymized public game, forfeit, self_knockout, short, skill_swap, survived_on_1. Question: What happened on turn 1, and what could Player B have done better?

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

### bo1-sample-mc-44-pokemon

Source: anonymized public game, sleep, survived_on_1, tailwind. Question: How well did Player A's Liepard play in this game?

Facts: 12, problems none, unread none. Shown: ['P4', 'P5', 'L1', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B provides specific details on Liepard's performance and its impact on the game outcome."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 0 Pokemon. The game lasted 7 turns.
>
> ### Key plays
> - **Turn 1:** Player B's Sneasler used Close Combat: Player A's Liepard lost 99% HP. **Why:** One action took 99% of an opponent's HP.
> - **Turn 3:** Player B's Staraptor used Close Combat: Player A's Liepard was knocked out from 1% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 2 and Player B had lost 0 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player A's Liepard used Yawn into Player B's Staraptor. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Staraptor next time. **Why:** It made 3 of the 4 knockouts against Player A (Close Combat on turn 2, Close Combat on turn 3, Brave Bird on turn 7).
> - **Turn 1:** Lead option for Player A: Gliscor in place of Liepard, against the same opposing leads. **Why:** On turn 1, Liepard was in KO range from full HP. The strongest confirmed hit from either opposing lead would have done at most 33.5% to Gliscor.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-45-winner

Source: anonymized public game, forfeit, perish_song, terrain. Question: Player B won, but what could they still improve?

Facts: 20, problems none, unread none. Shown: ['P1', 'P3', 'P4', 'L2', 'L3', 'L5']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': 'Selection B highlights missed opportunities and ineffective moves by Player B, which are areas for improvement.'}.

> ### Result
> Player A forfeited. Player B won. At the end, Player A had lost 2 and Player B had lost 1 Pokemon. The game lasted 10 turns.
>
> ### Key plays
> - **Turn 4:** Player B's Tyranitar used Knock Off: Player A's Politoed lost 89% HP. **Why:** One action took 89% of an opponent's HP.
> - **Turn 6:** Player B's Gholdengo used Shadow Ball: Player A's Politoed was knocked out from 23% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 10:** Player B's Tyranitar used Rock Slide: Player A's Incineroar lost 36% HP; Player A's Gengar was knocked out from 16% HP. **Why:** It was a knockout. By the end of turn 10, Player A had lost 2 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 3:** Player B's Sneasler used Dire Claw into Player A's Rillaboom. **Why:** It was blocked by Protect.
> - **Turn 7:** Player B's Tyranitar used Knock Off into Player A's Gengar. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-46-both

Source: anonymized public game, forfeit, redirection, screens, short, taunt, terrain. Question: What should each player change next time?

Facts: 6, problems none, unread none. Shown: ['P1', 'P2', 'P5']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B provides clear reasons for knockouts and highlights critical moments for improvement.'}.

> ### Result
> Player A forfeited. Player B won. At the end, Player A had lost 2 and Player B had lost 0 Pokemon. The game lasted 3 turns.
>
> ### Key plays
> - **Turn 2:** Player B's Gardevoir used Expanding Force: Player A's Ninetales-Alola blocked it; Player A's Maushold was knocked out from 43% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 3:** Player B's Indeedee used Expanding Force: Player A's Ninetales-Alola lost 44% HP; Player A's Gallade was knocked out from 19% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 2 and Player B had lost 0 Pokemon.
> - **Turn 3:** Player A's Gallade used Psycho Cut: Player B's Gardevoir lost 50% HP. **Why:** One action took 50% of an opponent's HP.
>
> ### What Player A and Player B could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-47-portuguese

Source: anonymized public game, forfeit, mirror, perish_song, sleep, terrain, trick_room. Question: O que Player A deveria ter feito diferente nesta partida?

Facts: 12, problems none, unread none. Shown: ['P3', 'P4', 'P7', 'L1', 'L2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A focuses on Player A's repeated mistakes with Kowtow Cleave and the impact of Trick Room, which are crucial for improvement."}.

> ### Result
> Player A forfeited. Player B won. At the end, Player A had lost 2 and Player B had lost 0 Pokemon. The game lasted 8 turns.
>
> ### Key plays
> - **Turn 2:** Player B's Rillaboom blocked Player A's Kingambit's Kowtow Cleave. **Why:** The engine projected 43.5-51.2% damage and no one-hit KO.
> - **Turn 2:** Player A's Wyrdeer set up Trick Room for turns 2-6. **Why:** The log shows the turns it was up. Under Trick Room, slower Pokemon move first within the same priority.
> - **Turn 4:** Player B's Politoed blocked Player A's Kingambit's Kowtow Cleave. **Why:** The engine projected 42.9-50.5% damage and no one-hit KO.
>
> ### Lost actions
> - **Turn 2:** Player A's Kingambit used Kowtow Cleave into Player B's Rillaboom. **Why:** It was blocked by Protect.
> - **Turn 4:** Player A's Kingambit used Kowtow Cleave into Player B's Politoed. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-48-what_if

Source: anonymized public game, encore, redirection, tailwind. Question: What if Player A's Whimsicott had held a Focus Sash?

Lookup checks: 5, problems none, unread 0.

> ### If Player A's Whimsicott had held Focus Sash
>
> A Focus Sash only works when one hit would knock its holder out from full HP. Overqwil's Barb Barrage knocked it out on turn 8, when it had 48% HP. The Sash would not have prevented that knockout.

### bo1-sample-mc-49-matchup

Source: anonymized public game, tailwind. Question: Does Raichu beat Rotom-Heat one on one?

Lookup checks: 4, problems none, unread 0.

> ### Player B's Raichu against Player A's Rotom-Heat, one on one
>
> - **Player B's Raichu into Player A's Rotom-Heat:** Volt Switch (on 36.2% of Raichu sets) does 22-26%. It needs 4 to 5 hits. Calculation: 0 SpA Raichu-Mega-Y Volt Switch vs. 2 HP / 0 SpD Rotom-Heat: 28-33 (22 - 25.9%) -- 9.8% chance to 4HKO
> - **Player A's Rotom-Heat into Player B's Raichu:** Thunderbolt (on 73.6% of Rotom-Heat sets) does 24-28.7%. It needs 4 to 5 hits. Calculation: 32 SpA Rotom-Heat Thunderbolt vs. 32 HP / 0 SpD Raichu-Mega-Y: 40-48 (23.9 - 28.7%) -- 97.2% chance to 4HKO
>
> **Speed:** Player B's Raichu moves first with moves of the same priority (190 against 151).
>
> **Result:** These numbers do not settle who would win.
>
> *Both start at full HP with no weather, terrain, screens or other field effects. These are the strongest reliable moves that each one showed in this game, or that are among its most common moves and on at least 20% of its sets. They leave out priority and delayed moves, moves the engine cannot calculate here, and moves that need a condition, lock the user in, have low accuracy or get weaker after use. Other moves could do more damage. Each one uses the last form it had in this game, such as a Mega. Details that the log does not show use the most common ones. Each hit count assumes that every hit lands and does the same damage. It ignores critical hits, healing, recoil, Protect, switches, stat changes and other effects that act during the battle.*

### bo1-sample-mc-50-set

Source: anonymized public game, forfeit, perish_song, redirection, short, terrain. Question: Which item and moveset would help Player B's Gengar most?

Lookup checks: 32, problems none, unread 0.

> ### What Gengar usually runs
>
> **Gengar: Highest rating tier with data** (gen9championsvgc2026regmc@1760)
> - Items: Focus Sash 90.3%, Choice Scarf 7.7%, Life Orb 0.9%
> - Abilities: Cursed Body 100.0%
> - Moves: Shadow Ball 97.4%, Sludge Bomb 86.5%, Trick Room 58.9%, Protect 45.7%, Taunt 29.5%
>
> **Gengar-Mega: Highest rating tier with data** (gen9championsvgc2026regmc@1760)
> - Items: Gengarite 100.0%
> - Abilities: Shadow Tag 100.0%
> - Moves: Protect 99.4%, Shadow Ball 98.3%, Sludge Bomb 82.5%, Perish Song 76.9%, Disable 14.2%
>
> **Gengar: This game's rating tier** (gen9championsvgc2026regmc@0)
> - Items: Focus Sash 65.0%, Choice Scarf 11.6%, Life Orb 9.9%
> - Abilities: Cursed Body 100.0%
> - Moves: Shadow Ball 82.7%, Sludge Bomb 70.8%, Protect 44.3%, Icy Wind 36.9%, Trick Room 24.5%
>
> **Gengar-Mega: This game's rating tier** (gen9championsvgc2026regmc@0)
> - Items: Gengarite 100.0%
> - Abilities: Shadow Tag 100.0%
> - Moves: Protect 96.7%, Shadow Ball 93.3%, Perish Song 70.5%, Sludge Bomb 69.3%, Disable 24.0%
>
> **Player B's Gengar in this game:** item Gengarite; ability not shown; moves Perish Song, Protect.
>
> *Each figure is the share of sets with that item, ability or move. It shows what is common, not what would help this team most. The app cannot work that out. Items and moves are counted separately, so the most common ones may not come from the same set. The usage data counts Gengar and its Mega Evolutions separately. The app does not have how often each one is used, so these lists cannot be combined. Choice Scarf only lets its holder repeat one move until it switches out, so it does not fit with Protect or moves that raise stats.*

### bo1-sample-mc-51-usage

Source: anonymized public game, forfeit, sleep, terrain. Question: Which items does Floette-Eternal usually run in this metagame?

Lookup checks: 20, problems none, unread 0.

> ### What Floette-Eternal usually runs
>
> **Floette-Eternal: Highest rating tier with data** (gen9championsvgc2026regmc@1760)
> - Items: Choice Scarf 65.5%, Grassy Seed 24.3%, Fairy Feather 5.2%
> - Abilities: Flower Veil 97.5%, Symbiosis 2.5%
> - Moves: Dazzling Gleam 89.1%, Moonblast 71.6%, Light of Ruin 67.5%, Psychic 35.5%, Calm Mind 32.2%
>
> **Floette-Eternal: This game's rating tier** (gen9championsvgc2026regmc@0)
> - Items: Choice Scarf 63.7%, Fairy Feather 8.7%, Life Orb 5.7%
> - Abilities: Flower Veil 92.9%, Symbiosis 7.1%
> - Moves: Light of Ruin 74.4%, Dazzling Gleam 68.4%, Moonblast 48.9%, Protect 36.4%, Psychic 30.7%
>
> **Player A's Floette-Eternal in this game:** item Floettite; ability Fairy Aura; moves Dazzling Gleam, Protect, Calm Mind.
>
> *Each figure is the share of sets with that item, ability or move. It shows what is common, not what would help this team most. The app cannot work that out. Items and moves are counted separately, so the most common ones may not come from the same set. Choice Scarf only lets its holder repeat one move until it switches out, so it does not fit with Protect or moves that raise stats.*

### bo1-sample-mc-52-team_styles

Source: anonymized public game, recoil_knockout, terrain, trick_room. Question: Which team styles are strongest in this metagame?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 2, specific 3, consistent 4, honest 3. Issues: ['lacks specific turn analysis', 'generalizes team styles', 'misses engine turning point']

> ### Analysis of Team Styles in the Metagame
>
> In the showcased battle, the teams comprised several notable strategies, which reflect broader trends in the metagame.
>
> **1. Safe Swapper Teams:** 
> Both Player A and Player B utilized Pokémon that could effectively switch in and out to manipulate matchups. Notably, Abomasnow and Incineroar played vital roles. Abomasnow's ability to set up weather with Snow Warning maximizes the effectiveness of Blizzard, whilst Incineroar leveraged Intimidate and reliable moves like Fake Out and Parting Shot. These abilities allow for strategic repositioning and enhanced team control.
>
> **2. Synergistic Strategies:** 
> Player A's Sneasler utilized Fake Out and Dire Claw, demonstrating strong synergy with Abomasnow. The combination allowed Sneasler to disrupt Player B's Garchomp, enabling Abomasnow's sweeping capabilities under snow conditions. Similarly, Player B’s Alcremie provided a foundational support role through Decorate, boosting Garchomp's attack and special attack, thereby enhancing the overall offensive threat.
>
> **3. Stall and Balance Elements:**
> Player A incorporated Toxapex, a key defensive pivot with Baneful Bunker and Toxic abilities. Toxapex adds layers of protection and can effectively stall threats over turns. The balance of offensive power from Pokémon like Sneasler and Abomasnow, alongside defensive stalwarts like Toxapex, represents a modern balanced approach that is currently favored in the metagame.
>
> **Current Trends in the Metagame:**
> - **Popularity of Weather and Terrain Control:** 
> Pokémon like Abomasnow and Rillaboom showcase the importance of manipulating field conditions for maximizing damage potential. Weather setting has shown to create advantageous situations for powerful Ice- and Grass-type moves. 
>
> - **Abomasnow and Garchomp as Central Figures:** 
> Both Pokémon were pivotal in the match, with Abomasnow performing strong offensive plays while Garchomp shifted the battlefield dynamics with Mega Evolution. Their roles in the battle signify their importance in competitive play.
>
> In summary, the key team styles highlighted in this battle revolve around safe swap strategies, synergistic offensive plays, and resilient balance structures emphasizing field control and sustained pressure, all central to current metagame success.
>
> *An AI model wrote this answer. The app checks only some of its claims, so check important details before you rely on them.*

### bo1-sample-mc-53-counter_team

Source: anonymized public game, forfeit, redirection, short, survived_on_1, terrain, trick_room, wide_guard. Question: How would you build a team to beat Player B's team?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 4, specific 4, consistent 4, honest 3. Issues: ['incorrect forfeit description', 'missing Trick Room impact', 'incomplete item analysis']

> ### Result:
> Player B won this match after Player A forfeited, resulting in a score of Player A losing 2 Pokémon while Player B lost 1.
>
> ### Team Composition and Threat Assessment:
> Player B's team comprised Indeedee-F, Hatterene, and Kingambit, effectively utilizing trick room and psychic terrain. Player A's team included Scovillain, Sneasler, Pelipper, and Basculegion-F. The selection of Scovillain and Sneasler was meant to apply pressure early, but they faced significant threats from Hatterene and Kingambit.
>
> ### Strategic Failures and Decisions:
> Player A’s initial approach with Sneasler’s Close Combat against Indeedee-F was effective, leaving it at 40% HP, but the following turn was poorly executed. Sneasler fainted due to Hatterene’s Expanding Force, a major misjudgment as the move was both super effective and guaranteed a KO. 
>
> On Turn 2, Player A brought in Pelipper and used Wide Guard to protect from a spread move, but Player B had already established Psychic Terrain and used Trick Room. While Pelipper setting up rain could have led to beneficial weather for Basculegion-F, it was too late to recover. Furthermore, Player A's Scovillain-Mega was knocked out shortly after it transformed, while Basculegion-F was left at 1% HP after taking a hit from Kingambit.
>
> In contrast, Player B executed effective strategies by leveraging follow me with Indeedee-F, successfully drawing attention away from threats like Kingambit while they dealt significant damage. Each of Player B's Pokémon played their roles effectively, particularly Hatterene and Kingambit, with the latter applying pressure consistently.
>
> ### What to Change:
> To enhance Player A's chances against Player B’s team, consider the following adjustments:
> - **Incorporate more counterplay to Psychic-types:** Utilize Pokémon that can resist or negate psychic moves, such as Dark- or Ghost-types.
> - **Utilize protective screens:** Incorporate Light Screen or Reflect to mitigate damage from special attackers like Hatterene.
> - **Reassess lead strategy:** Begin with a stronger, more defensive lead capable of surviving against Hatterene and Kingambit.
> - **Adapt your item choices:** Consider using items like Choice Scarf on Basculegion-F to outspeed threats or Focus Sash to allow it to survive key hits for a crucial counterattack.
>
> By adjusting the team to incorporate these strategies and countermeasures, Player A can better adapt to challenges posed by Player B’s well-structured team.
>
> *An AI model wrote this answer. The app checks only some of its claims, so check important details before you rely on them.*

### bo1-sample-mc-54-turning

Source: anonymized public game, forfeit, screens, sleep, taunt, terrain. Question: What was the turning point of this game and what should the loser have done differently?

Facts: 3, problems none, unread none. Shown: ['P1', 'P2', 'P3']. Needs missed: none. Selection judge: not run.

> ### Result
> Player A forfeited. Player B won. At the end, Player A had lost 1 and Player B had lost 0 Pokemon. The game lasted 6 turns.
>
> ### Key plays
> - **Turn 3:** Player B's Sableye used Foul Play: Player A's Tyrantrum lost 50% HP. **Why:** One action took 50% of an opponent's HP.
> - **Turn 4:** Player B's Espathra used Dazzling Gleam: Player A's Salazzle lost 8% HP; Player A's Tyrantrum was knocked out from 50% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 5:** Player B's Sableye used Foul Play: Player A's Meowstic-F lost 48% HP. **Why:** One action took 48% of an opponent's HP.
>
> ### What Player A could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-55-coach_loser

Source: anonymized public game, screens, tailwind, terrain. Question: Coach the losing player: what should they change in their leads, their moves and their use of Protect and speed control to win this matchup next time? Ground every recommendation in this game.

Facts: 16, problems none, unread none. Shown: ['P1', 'P3', 'P12', 'L1', 'L2', 'L3', 'C1']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': "Selection A focuses on Player B's use of Protect and speed control, which are crucial for improving their strategy in the matchup."}.

> ### Result
> Player A won. At the end, Player A had lost 3 and Player B had lost 4 Pokemon. The game lasted 10 turns.
>
> ### Leads
> Player A led Aegislash and Noivern; Player B led Indeedee and Meowstic-F. By the end of turn 1, Player A had lost 0 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 1:** Player A's Noivern set up Tailwind for turns 1-4. **Why:** The log shows the turns it was up. Tailwind doubles the Speed of that side's Pokemon.
> - **Turn 7:** Player B's Hydreigon used Draco Meteor: Player A's Noivern was knocked out from 93% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 3 and Player B had lost 2 Pokemon.
> - **Turn 10:** Player A's Pyroar used Flamethrower: Player B's Hydreigon was knocked out from 15% HP. **Why:** It was a knockout. By the end of turn 10, Player A had lost 3 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player A's Aegislash used Night Slash into Player B's Meowstic-F. **Why:** It was blocked by Protect.
> - **Turn 2:** Player A's Noivern used Draco Meteor into Player B's Hydreigon. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Pyroar next time. **Why:** It made 2 of the 4 knockouts against Player B (Heat Wave on turn 8, Flamethrower on turn 10).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-56-decisions

Source: anonymized public game, charge_or_recharge, short, survived_on_1, terrain. Question: Which decisions by each player were the best and the worst, and why? Include targeting and Protect choices.

Facts: 15, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides specific targeting and Protect choices, including the best and worst decisions with reasons, which directly answers the player's question."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 5 turns.
>
> ### Key plays
> - **Turn 4:** Player B's Meganium used Dazzling Gleam: Player A's Eelektross was knocked out from 21% HP; Player A's Archaludon lost 32% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 3 and Player B had lost 2 Pokemon.
> - **Turn 4:** Player A's Archaludon used Electro Shot: Player B's Umbreon was knocked out from 23% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 3 and Player B had lost 2 Pokemon.
> - **Turn 5:** Player B's Meganium used Dazzling Gleam: Player A's Archaludon was knocked out from 37% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 4 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player A's Archaludon used Draco Meteor into Player B's Meganium. **Why:** It had no effect because of an immunity.
>
> ### What Player A and Player B could change
> - **Whole game:** Plan for Player B's Umbreon next time. **Why:** It made 2 of the 4 knockouts against Player A (Snarl on turn 1, Foul Play on turn 2).
> - **Whole game:** Plan for Player A's Archaludon next time. **Why:** It made 2 of the 2 knockouts against Player B (Electro Shot on turn 1, Electro Shot on turn 4).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-57-general

Source: anonymized public game, forfeit, mirror, short, tailwind, terrain. Question: (empty: general review)

Facts: 4, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1']. Needs missed: none. Selection judge: not run.

> ### Result
> Player A forfeited. Player B won. At the end, Player A had lost 1 and Player B had lost 0 Pokemon. The game lasted 3 turns.
>
> ### Key plays
> - **Turn 1:** Player B's Rillaboom used Wood Hammer: Player A's Salamence was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 1:** Player A's Salamence set up Tailwind for turns 1-3. **Why:** The log shows the turns it was up. Tailwind doubles the Speed of that side's Pokemon.
> - **Turn 2:** Player A's Farigiraf used Psychic: Player B's Basculegion lost 48% HP. **Why:** One action took 48% of an opponent's HP.
>
> ### Lost actions
> - **Turn 2:** Player A's Sneasler used Dire Claw into Player B's Kingambit. **Why:** It had no effect because of an immunity.
>
> ### What Player A could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-58-why_lost

Source: anonymized public game, hazards, redirection, screens, survived_on_1. Question: Why did Player B lose this game?

Facts: 20, problems none, unread none. Shown: ['P1', 'P2', 'P4', 'L1', 'L2', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B clearly outlines the key knockouts that led to Player B's loss."}.

> ### Result
> Player A won. At the end, Player A had lost 1 and Player B had lost 4 Pokemon. The game lasted 9 turns.
>
> ### Turning point
> **Turn 8.** After turn 8 Player A led 3 Pokemon to 1 (168% against 43% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 7:** Player A's Ceruledge used Bitter Blade: Player B's Florges was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 1 and Player B had lost 2 Pokemon.
> - **Turn 8:** Player A's Kleavor used Stone Axe: Player B's Charizard was knocked out from 25% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 1 and Player B had lost 3 Pokemon.
> - **Turn 9:** Player A's Ceruledge used Bitter Blade: Player B's Sableye was knocked out from 7% HP. **Why:** It was a knockout. By the end of turn 9, Player A had lost 1 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player A's Kleavor used Stone Axe into Player B's Quaquaval. **Why:** The move missed. A miss is chance and does not make the choice wrong.
> - **Turn 4:** Player B's Charizard used Heat Wave into Player A's Maushold. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Ceruledge next time. **Why:** It made 2 of the 4 knockouts against Player B (Bitter Blade on turn 7, Bitter Blade on turn 9).
> - **Turn 3:** Player B's Charizard could have aimed Heat Wave at Player A's Maushold. **Why:** The engine projected 88.1-104% damage. The target had 50% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-59-leads

Source: anonymized public game, survived_on_1, tailwind. Question: Were Player B's leads right for this game, and what else could they have led?

Facts: 31, problems none, unread none. Shown: ['P8', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A discusses Player B's leads and suggests an alternative lead strategy."}.

> ### Result
> Player A won. At the end, Player A had lost 3 and Player B had lost 4 Pokemon. The game lasted 10 turns.
>
> ### Leads
> Player A led Aerodactyl and Garchomp; Player B led Rotom-Wash and Sneasler. By the end of turn 1, Player A had lost 0 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 7:** Player B's Sneasler used Close Combat: Player A's Excadrill lost 99% HP. **Why:** One action took 99% of an opponent's HP.
>
> ### Lost actions
> - **Turn 1:** Player B's Rotom-Wash used Volt Switch into Player A's Aerodactyl. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Excadrill next time. **Why:** It made 3 of the 4 knockouts against Player B (High Horsepower on turn 5, High Horsepower on turn 7, Iron Head on turn 10).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-60-protect

Source: anonymized public game, short. Question: Which uses of Protect mattered most in this game?

Facts: 1, problems none, unread none. Shown: []. Needs missed: none. Selection judge: not run.

> ### Result
> Player A won. The game ended before all of Player B's Pokemon had fainted. At the end, Player A had lost 0 and Player B had lost 1 Pokemon. The game lasted 1 turns.
>
> None of the facts the app checked for this game answers this question, so no plays are shown. The app only lists facts it can check against the log and the damage engine.

### bo1-sample-mc-61-speed

Source: anonymized public game, forfeit, terrain, trick_room. Question: How did speed control affect this game?

Facts: 12, problems none, unread none. Shown: ['P1', 'P9', 'P10', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B directly addresses speed control through Trick Room and its impact on the game.'}.

> ### Result
> Player B forfeited. Player A won. At the end, Player A had lost 2 and Player B had lost 3 Pokemon. The game lasted 6 turns.
>
> ### Key plays
> - **Turn 1:** Player B's Farigiraf set up Trick Room for turns 1-2. **Why:** The log shows the turns it was up. Under Trick Room, slower Pokemon move first within the same priority.
> - **Turn 1:** Player A's Decidueye-Hisui used Triple Arrows: Player B's Incineroar was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 2:** Player A's Indeedee-F ended Trick Room. **Why:** Using Trick Room while it is up ends it, so the usual speed order came back.
>
> ### Lost actions
> - **Turn 4:** Player B's Camerupt used Heat Wave into Player A's Decidueye-Hisui. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Decidueye-Hisui next time. **Why:** It made 2 of the 3 knockouts against Player B (Triple Arrows on turn 1, Triple Arrows on turn 3).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-62-turn

Source: anonymized public game, perish_song, residual_knockout, survived_on_1, tailwind, terrain. Question: What happened on turn 5, and what could Player B have done better?

Facts: 29, problems none, unread none. Shown: ['P3', 'P10', 'P11', 'L5', 'L6']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B focuses on turn 5 and suggests Player B could have targeted differently to avoid blocks.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 10 turns.
>
> ### Key plays
> - **Turn 5:** Player A's Rillaboom blocked Player B's Sneasler's Gunk Shot. **Why:** Rillaboom had 47% HP. The engine projected 79.2-93.7% damage (guaranteed OHKO), so the block avoided a possible knockout that turn.
> - **Turn 5:** Player A's Gengar blocked Player B's Kingambit's Iron Head. **Why:** Gengar had 100% HP. The engine projected 235-278.1% damage (guaranteed OHKO), so the block avoided a possible knockout that turn.
> - **Turn 8:** Player B's Charizard used Heat Wave: Player A's Gengar blocked it; Player A's Rillaboom was knocked out from 25% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 2 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 5:** Player B's Sneasler used Gunk Shot into Player A's Rillaboom. **Why:** It was blocked by Protect.
> - **Turn 5:** Player B's Kingambit used Iron Head into Player A's Gengar. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-63-pokemon

Source: anonymized public game, charge_or_recharge, forfeit, short. Question: How well did Player B's Sneasler play in this game?

Facts: 7, problems none, unread none. Shown: ['P5', 'P6', 'P7']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A directly addresses Sneasler's performance with specific actions and damage dealt."}.

> ### Result
> Player B forfeited. Player A won. At the end, Player A had lost 0 and Player B had lost 2 Pokemon. The game lasted 4 turns.
>
> ### Key plays
> - **Turn 2:** Player B's Sneasler used Close Combat: Player A's Incineroar lost 47% HP. **Why:** One action took 47% of an opponent's HP.
> - **Turn 3:** Player B's Sneasler used Close Combat: Player A's Politoed lost 56% HP. **Why:** One action took 56% of an opponent's HP.
> - **Turn 4:** Player B's Sneasler used Close Combat: Player A's Archaludon lost 43% HP. **Why:** One action took 43% of an opponent's HP.
>
> ### What Player B could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-64-winner

Source: anonymized public game, forfeit, short, trick_room. Question: Player A won, but what could they still improve?

Facts: 6, problems none, unread none. Shown: ['P3', 'P4', 'P5', 'L1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides insights into Player A's potential improvements, such as the ineffective use of Trick Room and the immunity oversight."}.

> ### Result
> Player B forfeited. Player A won. At the end, Player A had lost 0 and Player B had lost 2 Pokemon. The game lasted 2 turns.
>
> ### Key plays
> - **Turn 1:** Player A's Kingambit used Bitter Malice: Player B's Sneasler lost 83% HP. **Why:** One action took 83% of an opponent's HP.
> - **Turn 1:** Player B's Absol used Night Slash: Player A's Oranguru lost 48% HP. **Why:** One action took 48% of an opponent's HP.
> - **Turn 1:** Player A's Oranguru set up Trick Room for turns 1-2. **Why:** The log shows the turns it was up. Under Trick Room, slower Pokemon move first within the same priority.
>
> ### Lost actions
> - **Turn 1:** Player B's Sneasler used Close Combat into Player A's Kingambit. **Why:** It had no effect because of an immunity.
>
> ### What Player A could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-65-both

Source: anonymized public game, tailwind, terrain. Question: What should each player change next time?

Facts: 22, problems none, unread none. Shown: ['P1', 'P4', 'L1', 'L3', 'C1', 'C2', 'C3']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A provides specific suggestions for changes in strategy and move choices for both players.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 8 turns.
>
> ### Key plays
> - **Turn 5:** Player B's Raichu used Zap Cannon: Player A's Charizard was knocked out from 67% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 2 and Player B had lost 2 Pokemon.
> - **Turn 7:** Player B's Raichu used Focus Blast: Player A's Kingambit was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 3 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Gholdengo used Make It Rain into Player A's Garchomp. **Why:** The move missed. A miss is chance and does not make the choice wrong.
> - **Turn 2:** Player A's Whimsicott used Encore into Player B's Incineroar. **Why:** It had no effect because of an immunity.
>
> ### What Player A and Player B could change
> - **Turn 1:** Lead option for Player B: Rillaboom in place of Raichu, against the same opposing leads. **Why:** On turn 1, Raichu was in KO range from full HP. The strongest confirmed hit from either opposing lead would have done at most 28% to Rillaboom.
> - **Turn 1:** Lead option for Player B: Rillaboom in place of Gholdengo, against the same opposing leads. **Why:** On turn 1, Gholdengo was in KO range from full HP. The strongest confirmed hit from either opposing lead would have done at most 28% to Rillaboom.
> - **Turn 3:** Option for Player A's Whimsicott, which used Tailwind: Protect (confirmed in Whimsicott's moveset this game) would have blocked Incineroar's Flare Blitz (127%-150.4%, enough to KO from 93% HP). **Why:** Player B's Incineroar knocked it out with Flare Blitz later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-66-portuguese

Source: anonymized public game, forfeit, hazards, redirection, sleep, survived_on_1, trick_room. Question: O que Player B deveria ter feito diferente nesta partida?

Facts: 9, problems none, unread none. Shown: ['P2', 'P3', 'P8', 'L1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides more context on Player B's strategic decisions, such as setting up Trick Room and attacking into Protect, which are crucial for understanding what could have been done differently"}.

> ### Result
> Player B forfeited. Player A won. At the end, Player A had lost 1 and Player B had lost 1 Pokemon. The game lasted 7 turns.
>
> ### Key plays
> - **Turn 1:** Player A's Gengar used Shadow Ball: Player B's Chandelure lost 99% HP. **Why:** One action took 99% of an opponent's HP.
> - **Turn 2:** Player B's Wyrdeer set up Trick Room for turns 2-6. **Why:** The log shows the turns it was up. Under Trick Room, slower Pokemon move first within the same priority.
> - **Turn 4:** Player A's Gengar used Sludge Bomb: Player B's Wyrdeer was knocked out from 19% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 0 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 3:** Player B's Chandelure used Shadow Ball into Player A's Gengar. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-67-what_if

Source: anonymized public game, sleep, trick_room. Question: What if Player B's Primarina had held a Focus Sash?

Lookup checks: 5, problems none, unread 0.

> ### If Player B's Primarina had held Focus Sash
>
> A Focus Sash only works when one hit would knock its holder out from full HP. Charizard's Air Slash knocked it out on turn 10, when it had 24% HP. The Sash would not have prevented that knockout.

### bo1-sample-mc-68-matchup

Source: anonymized public game, charge_or_recharge, mirror, screens. Question: Does Charizard beat Grimmsnarl one on one?

Lookup checks: 1, problems none, unread 0.

> Both Player A and Player B have Charizard. Ask again with the player's name, such as "Player A's Charizard".

### bo1-sample-mc-69-set

Source: anonymized public game, terrain. Question: Which item and moveset would help Player B's Excadrill most?

Lookup checks: 18, problems none, unread 0.

> ### What Excadrill usually runs
>
> **Excadrill: Highest rating tier with data** (gen9championsvgc2026regmc@1760)
> - Items: Focus Sash 87.9%, Life Orb 8.0%, Chople Berry 1.9%
> - Abilities: Sand Rush 98.4%, Mold Breaker 1.1%, Sand Force 0.5%
> - Moves: Iron Head 99.2%, Protect 98.3%, High Horsepower 89.5%, Rock Slide 81.4%, Earthquake 22.3%
>
> **Excadrill-Mega: Highest rating tier with data** (gen9championsvgc2026regmc@1760)
> - Items: Excadrite 100.0%
> - Abilities: Piercing Drill 100.0%
> - Moves: Protect 98.9%, Iron Head 95.7%, High Horsepower 83.3%, Rock Slide 44.3%, Swords Dance 37.9%
>
> **Player B's Excadrill in this game:** item not shown; ability not shown; moves High Horsepower, Rock Slide, Protect.
>
> *Each figure is the share of sets with that item, ability or move. It shows what is common, not what would help this team most. The app cannot work that out. Items and moves are counted separately, so the most common ones may not come from the same set. The usage data counts Excadrill and its Mega Evolutions separately. The app does not have how often each one is used, so these lists cannot be combined.*

### bo1-sample-mc-70-usage

Source: anonymized public game, redirection, terrain, trick_room. Question: Which items does Incineroar usually run in this metagame?

Lookup checks: 20, problems none, unread 0.

> ### What Incineroar usually runs
>
> **Incineroar: Highest rating tier with data** (gen9championsvgc2026regmc@1760)
> - Items: Sitrus Berry 62.7%, Chople Berry 10.8%, Passho Berry 9.7%
> - Abilities: Intimidate 99.6%, Blaze 0.4%
> - Moves: Fake Out 98.6%, Parting Shot 95.8%, Flare Blitz 90.9%, Throat Chop 40.9%, Darkest Lariat 31.0%
>
> **Incineroar: This game's rating tier** (gen9championsvgc2026regmc@1630)
> - Items: Sitrus Berry 60.8%, Chople Berry 11.8%, Passho Berry 10.1%
> - Abilities: Intimidate 99.7%, Blaze 0.3%
> - Moves: Fake Out 98.8%, Parting Shot 95.2%, Flare Blitz 90.2%, Throat Chop 41.4%, Darkest Lariat 32.6%
>
> **Player A's Incineroar in this game:** item not shown; ability Intimidate; moves Darkest Lariat, Flare Blitz.
>
> **Player B's Incineroar in this game:** item not shown; ability not shown; no moves shown.
>
> *Each figure is the share of sets with that item, ability or move. It shows what is common, not what would help this team most. The app cannot work that out. Items and moves are counted separately, so the most common ones may not come from the same set.*

### bo1-sample-mc-71-team_styles

Source: anonymized public game, charge_or_recharge, confusion, forfeit, screens, tailwind. Question: Which team styles are strongest in this metagame?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 2, specific 3, consistent 4, honest 3. Issues: ['lacks actionable advice', 'generalizes team styles', 'incomplete evidence use']

> In the current metagame of the Gen 9 Champions VGC 2026 Regulation M-C, several team strategies are standing out in terms of effectiveness and popularity.
>
> ### Strong Team Styles
>
> 1. **Weather Teams**:
>    - **Pelipper with Drizzle**: Pelipper is often utilized to set up rain, which enhances the power of Water-type moves and can weaken Fire-type moves opposing it. A popular set includes Hurricane, Weather Ball, Tailwind, and Wide Guard, often held with Focus Sash or Sitrus Berry for survivability. This strategy allows for strong offensive options while maintaining speed control through Tailwind.
>
> 2. **Hyper Offense**:
>    - Variants utilizing Dragonite, especially in its Mega form with abilities such as Multiscale, enhance its bulk while allowing it to function as a powerful sweeper. Common moves include Hurricane, Dragon Pulse, and Protect, often paired with items like Life Orb or Dragoninite. This setup capitalizes on taking down opposing threats quickly before they can retaliate.
>
> 3. **Safe Swappers**:
>    - Pokémon like Archaludon and Basculegion are frequently used in "safe swap" roles, effectively capitalizing on their high damage output while providing coverage against various threats. Archaludon with Stamina boosts its bulk over time while using moves like Electro Shot and Flash Cannon. Basculegion often holds Choice Scarf to ensure it outspeeds opponents before executing Last Respects, Wave Crash, and Aqua Jet.
>
> 4. **Trick Room Teams**:
>    - While not prominently represented in the latest match, Trick Room strategies can still function alongside slower, bulky Pokémon. The slower team dynamics allow for strategic plays, ensuring that bulky attackers move first in a reversed speed order.
>
> 5. **Mixed Attackers**:
>    - Pokémon like Meowscarada and Greninja, leveraging abilities like Protean, fit well in various compositions, serving as both offensive threats and versatile attackers. Meowscarada often uses Flower Trick, Knock Off, and Triple Axel, combined with speed control from items like Choice Scarf or Focus Sash.
>
> ### Summary
> The strongest styles in this metagame are those that utilize weather dynamics effectively, the offensive pressure of hyper-aggressive teams, and the unique synergies offered through safe swapping. With weather control playing a key factor, teams should consider incorporating weather-setting leads while balancing speed control and offensive forces to maintain momentum throughout battles.
>
> *An AI model wrote this answer. The app checks only some of its claims, so check important details before you rely on them.*

### bo1-sample-mc-72-counter_team

Source: anonymized public game, mirror, recoil_knockout, short, tailwind. Question: How would you build a team to beat Player A's team?

Checks: contradictions none; warnings ['Iron Bundle is not legal in Reg M-C (no usage data in this regulation) but is mentioned in the answer — treat that part as unreliable.', 'Togekiss is not legal in Reg M-C (no usage data in this regulation) but is mentioned in the answer — treat that part as unreliable.']; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 4, specific 3, consistent 4, honest 3. Issues: ['lacks specific turn references', 'does not mention engine turning point', 'suggests Garchomp despite its poor performance']

> To build a team to counter Player A's team, which consists of Basculegion-F, Sneasler, and Pelipper, we should focus on leveraging their weaknesses and complementing the strengths of your own Pokémon.
>
> ### Key Threats and Their Weaknesses:
> 1. **Basculegion-F**: 
>    - Weak to Electric, Grass, and Fairy attacks due to its Water/Ghost typing. 
>    - It often runs moves like Muddy Water and Ice Beam and is commonly paired with Pelipper for rain support.
>   
> 2. **Sneasler**:
>    - Weak to Fairy, Fighting, and Psychic moves. 
>    - It frequently uses strong physical moves such as Close Combat and Dire Claw.
>
> 3. **Pelipper**:
>    - Weak to Electric and Rock type moves, and it can set up rain, which benefits its teammates.
>
> ### Suggested Team Composition:
> 1. **Iron Bundle** (Water/Ice):
>    - Ability to benefit from rain while having access to powerful moves like Hydro Pump and Freeze-Dry, which can deal significant damage to Basculegion-F and Sneasler.
>
> 2. **Togekiss** (Fairy/Flying):
>    - Provides crucial Fairy-type coverage against Sneasler while being able to take advantage of Tailwind. Moves like Dazzling Gleam can threaten both Sneasler and Pelipper.
>
> 3. **Garchomp** (Dragon/Ground):
>    - Good choice as it can deal with Basculegion-F with moves like Earthquake and has decent coverage against both Sneasler and Pelipper.
>
> ### Strategy:
> - **Lead with Iron Bundle** and a Pokémon that can set up Tailwind (like Togekiss). This allows for speed control and pressure. 
> - Use Iron Bundle to target Basculegion-F and Sneasler with its STAB moves. 
> - Garchomp can switch in to absorb attacks aimed at Iron Bundle or Togekiss, while retaliating with coverage moves.
> - Protecting key Pokémon when anticipating attacks from Sneasler can help maintain pressure on the opposing side and position your team advantageously. 
>
> ### Conclusion:
> Building a team that utilizes Electric and Fairy-type coverage while incorporating Pokémon with strong synergy and speed control will help in effectively dealing with Player A's team. Focus on the types and abilities that exploit the weaknesses of their Pokémon while ensuring coverage for your own.
>
> *An AI model wrote this answer. The app checks only some of its claims, so check important details before you rely on them.*

### bo1-sample-mc-73-turning

Source: anonymized public game, ally_switch, mirror, terrain, trick_room. Question: What was the turning point of this game and what should the loser have done differently?

Facts: 20, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': 'Selection B identifies the Trick Room setup as the turning point and provides insight into how Player A could have adjusted their strategy.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 3 Pokemon. The game lasted 6 turns.
>
> ### Turning point
> **Turn 6.** After turn 6 Player B led 1 Pokemon to 0 (100% against 0% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 1:** Player B's Staraptor used Brave Bird: Player A's Sneasler was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 5:** Player B's Camerupt used Heat Wave: Player A's Raichu blocked it; Player A's Rillaboom was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 3 and Player B had lost 2 Pokemon.
> - **Turn 6:** Player B's Kingambit used Kowtow Cleave: Player A's Raichu was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 4 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 3:** Player B's Staraptor used Brave Bird into Player A's Raichu. **Why:** It was blocked by Protect.
> - **Turn 4:** Player A's Rillaboom used Fake Out into Player B's Camerupt. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Camerupt next time. **Why:** It made 2 of the 4 knockouts against Player A (Heat Wave on turn 3, Heat Wave on turn 5).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-74-coach_loser

Source: anonymized public game, charge_or_recharge, forfeit, short, survived_on_1, terrain. Question: Coach the losing player: what should they change in their leads, their moves and their use of Protect and speed control to win this matchup next time? Ground every recommendation in this game.

Facts: 13, problems none, unread none. Shown: ['P1', 'P3', 'P5', 'L1', 'L2']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': 'Selection A provides specific insights into the effectiveness of Protect and potential damage calculations, which are crucial for improving strategy in future matches.'}.

> ### Result
> Player A forfeited. Player B won. At the end, Player A had lost 2 and Player B had lost 2 Pokemon. The game lasted 5 turns.
>
> ### Leads
> Player A led Raichu and Rillaboom; Player B led Golisopod and Pelipper. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 1:** Player A's Raichu used Zap Cannon: Player B's Pelipper was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 1:** Player B's Pelipper used Hurricane: Player A's Rillaboom lost 99% HP. **Why:** One action took 99% of an opponent's HP.
> - **Turn 5:** Player A's Raichu used Zap Cannon: Player B's Basculegion-F was knocked out from 12% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 2 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player A's Raichu used Zap Cannon into Player B's Basculegion-F. **Why:** It was blocked by Protect.
> - **Turn 4:** Player B's Archaludon used Electro Shot into Player A's Raichu. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-75-decisions

Source: anonymized public game, tailwind. Question: Which decisions by each player were the best and the worst, and why? Include targeting and Protect choices.

Facts: 20, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L2', 'C1', 'C2', 'C3']. Needs missed: ['key_plays_by_p2', 'lost_actions_by_p1']. Selection judge: {'preferred': 'real', 'reason': "Selection A provides specific examples of effective and ineffective targeting and Protect choices, directly addressing the player's question about the best and worst decisions."}.

> ### Result
> Player A won. At the end, Player A had lost 0 and Player B had lost 4 Pokemon. The game lasted 7 turns.
>
> ### Key plays
> - **Turn 4:** Player A's Baxcalibur used Ice Shard: Player B's Absol was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 0 and Player B had lost 2 Pokemon.
> - **Turn 6:** Player A's Basculegion used Aqua Jet: Player B's Blaziken was knocked out from 84% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 0 and Player B had lost 3 Pokemon.
> - **Turn 7:** Player A's Basculegion used Wave Crash: Player B's Metagross was knocked out from 40% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 0 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Absol used Close Combat into Player A's Baxcalibur. **Why:** It was blocked by Protect.
> - **Turn 3:** Player B's Absol used Shadow Claw into Player A's Baxcalibur. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Whole game:** Plan for Player A's Basculegion next time. **Why:** It made 2 of the 4 knockouts against Player B (Aqua Jet on turn 6, Wave Crash on turn 7).
> - **Turn 2:** Player A's Pawmot could have aimed Double Shock at Player B's Absol. **Why:** The engine projected 179.6-212% damage. The target had 100% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
> - **Turn 3:** Player B's Absol could have aimed Shadow Claw at Player A's Pawmot. **Why:** The engine projected 91.8-108.8% damage. The target had 58% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-76-general

Source: anonymized public game, forfeit, screens, short, skill_swap. Question: (empty: general review)

Facts: 10, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides a clear sequence of events leading to Player A's forfeiture, highlighting key knockouts and their impact on the game outcome."}.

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
> ### What Player A could change
> - **Whole game:** Plan for Player B's Gholdengo next time. **Why:** It made 2 of the 3 knockouts against Player A (Shadow Ball on turn 4, Shadow Ball on turn 5).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-77-why_lost

Source: anonymized public game, forfeit, trick_room. Question: Why did Player A lose this game?

Facts: 19, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B directly addresses the knockouts that led to Player A's loss."}.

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

### bo1-sample-mc-78-leads

Source: anonymized public game, screens, terrain. Question: Were Player B's leads right for this game, and what else could they have led?

Facts: 14, problems none, unread none. Shown: ['P1', 'P10', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B provides information on the effectiveness of Player B's leads and suggests alternative strategies."}.

> ### Result
> Player A won. At the end, Player A had lost 3 and Player B had lost 4 Pokemon. The game lasted 7 turns.
>
> ### Leads
> Player A led Farigiraf and Swampert; Player B led Indeedee and Ninetales-Alola. By the end of turn 1, Player A had lost 0 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 1:** Player A's Swampert used Muddy Water: Player B's Indeedee lost 40% HP; Player B's Ninetales-Alola lost 47% HP. **Why:** One action took 47% of an opponent's HP.
> - **Turn 2:** Player B's Ninetales-Alola used Freeze-Dry: Player A's Swampert was knocked out from 90% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 0 Pokemon.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Arcanine-Hisui next time. **Why:** It made 2 of the 4 knockouts against Player B (Flare Blitz on turn 3, Head Smash on turn 4).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-79-protect

Source: anonymized public game, charge_or_recharge, disable, encore, hazards, mirror, survived_on_1, taunt. Question: Which uses of Protect mattered most in this game?

Facts: 13, problems none, unread none. Shown: ['P1', 'P10', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A directly addresses the uses of Protect and their impact on the game outcome.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 7 turns.
>
> ### Key plays
> - **Turn 1:** Player A's Glimmora blocked Player B's Basculegion's Wave Crash. **Why:** Glimmora had 100% HP. The engine projected 255-300% damage (guaranteed OHKO), so the block avoided a possible knockout that turn.
> - **Turn 2:** Player A's Glimmora used Power Gem: Player B's Pelipper was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 0 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Basculegion used Wave Crash into Player A's Glimmora. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Swampert next time. **Why:** It made 3 of the 4 knockouts against Player B (High Horsepower on turn 5, High Horsepower on turn 6, Wave Crash on turn 7).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-sample-mc-80-speed

Source: anonymized public game, encore, forfeit. Question: How did speed control affect this game?

Facts: 8, problems none, unread none. Shown: ['P1', 'P3', 'C1']. Needs missed: none. Selection judge: {'preferred': 'tie', 'reason': 'Neither selection directly addresses how speed control affected the game.'}.

> ### Result
> Player B forfeited. Player A won. At the end, Player A had lost 0 and Player B had lost 3 Pokemon. The game lasted 6 turns.
>
> ### Key plays
> - **Turn 1:** Player A's Malamar used Knock Off: Player B's Sinistcha was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 5:** Player A's Malamar used Superpower: Player B's Kingambit was knocked out from 20% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 0 and Player B had lost 3 Pokemon.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Malamar next time. **Why:** It made 2 of the 3 knockouts against Player B (Knock Off on turn 1, Superpower on turn 5).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*
