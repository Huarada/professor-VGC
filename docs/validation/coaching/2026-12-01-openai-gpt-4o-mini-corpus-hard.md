# Coaching testbench: openai / gpt-4o-mini

- date: 2026-12-01
- commit: 4f95b59
- orchestrator: adk
- grader (judge and claim extractor): gpt-4o
- cases: 37

Deterministic columns come first; the judge scores are subjective (one grader-model call per answer).

## HARD-REVIEW summary

29 answers, 0 errors, 6.0 s on average

Code-written reviews: 29. Answers in the wrong mode: 0.

- **Facts:** 459 facts, 2388 checks against the log, 0 problems, 0 facts the audit could not read. It audits every fact in the catalog, shown or not.
- **Model replies:** 29/29 valid on the first call, 0 fallbacks, 0 unknown ids, 10 over a section limit.
- **Needs met:** 42/43 by the model's choice, 43/43 in the answer. Missed in the answer: none.
- **No fact in the catalog for a need** (no selection can meet it): {'turning_turn': 1, 'speed': 2, 'changes': 2, 'lost_actions': 2}.
- **Advice for the right player:** 23/23.
- **Judge, real selection against a worse control:** preferred the real one in 24/26, the control in 2, and neither in 0. This tests the judge, not the advice.

| question | answers | needs met in the answer | facts shown (mean) |
|---|---|---|---|
| both | 2 | 2/2 | 8.5 |
| coach_loser | 3 | 6/6 | 5.3 |
| decisions | 2 | 6/6 | 6.5 |
| general | 3 | 9/9 | 6.7 |
| leads | 3 | 0/0 | 2.3 |
| pokemon | 1 | 1/1 | 5 |
| portuguese | 2 | 2/2 | 5.5 |
| protect | 2 | 2/2 | 5 |
| speed | 2 | 0/0 | 6 |
| turn | 1 | 1/1 | 3 |
| turning | 3 | 9/9 | 5.7 |
| why_lost | 3 | 5/5 | 5.7 |
| winner | 2 | 0/0 | 5 |

## HARD-TEXT summary

| answers | errors | mean s | contradictions | damage claims correct | unsupported figures | warnings |
|---|---|---|---|---|---|---|
| 8 | 0 | 10.8 | 0 answers | 1/2 | 0 answers | 0 |

Judge mean (1-5): grounded 2.62, actionable 2.88, specific 3.38, consistent 4.5, honest 2.88

| case | s | sections | turning point | contradictions | claims | figures outside evidence | rejections | judge |
|---|---|---|---|---|---|---|---|---|
| bo1-hard-forced-switch-4-what_if | 8.9 | 3/4 | - | 0 | 0/0 | 0 | 0 | 3 4 4 5 3 |
| bo1-hard-forced-switch-5-matchup | 8.7 | 1/4 | - | 0 | 1/2 | 0 | 0 | 3 2 4 4 3 |
| bo1-hard-freeze-3-set | 10.6 | 1/4 | - | 0 | 0/0 | 0 | 0 | 3 4 4 5 3 |
| bo1-hard-freeze-4-usage | 9.2 | 0/4 | - | 0 | 0/0 | 0 | 0 | 1 1 1 5 2 |
| bo1-hard-self-knockout-4-what_if | 18.6 | 3/4 | - | 0 | 0/0 | 0 | 0 | 3 4 4 5 3 |
| bo1-hard-self-knockout-5-matchup | 12.0 | 1/4 | - | 0 | 0/0 | 0 | 0 | 3 2 4 3 2 |
| bo1-hard-skill-swap-4-set | 11.2 | 1/4 | - | 0 | 0/0 | 0 | 0 | 4 5 5 4 4 |
| bo1-hard-skill-swap-5-usage | 7.1 | 1/4 | - | 0 | 0/0 | 0 | 0 | 1 1 1 5 3 |

## Answers

### bo1-hard-confusion-5-turning

Source: anonymized public game, confusion, wide_guard. Question: What was the turning point of this game and what should the loser have done differently?

Facts: 19, problems none, unread none. Shown: ['P1', 'P3', 'P4', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B identifies a critical mistake and suggests an alternative action that could have changed the outcome.'}.

> ### Result
> Player A won. At the end, Player A had lost 1 and Player B had lost 4 Pokemon. The game lasted 6 turns.
>
> ### Turning point
> **Turn 6.** After turn 6 Player A led 3 Pokemon to 0 (69% against 0% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 3:** Player B's Basculegion used Aqua Jet: Player A's Rotom-Heat was knocked out from 24% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 4:** Player A's Bellibolt used Thunderbolt: Player B's Basculegion was knocked out from 34% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 1 and Player B had lost 2 Pokemon.
> - **Turn 6:** Player A's Pelipper used Hurricane: Player B's Kommo-o was knocked out from 74% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 1 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player B's Kingambit used Sucker Punch. **Why:** The move failed.
> - **Turn 3:** Player B's Kingambit used Sucker Punch. **Why:** The move failed.
>
> ### What Player B could change
> - **Turn 6:** Instead of Aura Sphere, Player B's Kommo-o could have used Clanging Scales into Player A's Pelipper. **Why:** The engine projected 80.3-97.1% damage. The target had 11% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-hard-custom-rules-1-coach_loser

Source: anonymized public game, custom_rules, survived_on_1, terrain. Question: Coach the losing player: what should they change in their leads, their moves and their use of Protect and speed control to win this matchup next time? Ground every recommendation in this game.

Facts: 16, problems none, unread none. Shown: ['P1', 'P5', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides specific recommendations for changes in leads and move usage, grounded in the game's events."}.

> ### Result
> Player A won. At the end, Player A had lost 3 and Player B had lost 4 Pokemon. The game lasted 6 turns.
>
> ### Leads
> Player A led Raichu and Sneasler; Player B led Basculegion and Floette-Eternal. By the end of turn 1, Player A had lost 1 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 1:** Player B's Floette-Eternal used Dazzling Gleam: Player A's Raichu was knocked out from 43% HP; Player A's Sneasler lost 52% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 3:** Player A's Sneasler used Poison Jab: Player B's Floette-Eternal was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 1 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 4:** Player B's Rillaboom used Fake Out into Player A's Sneasler. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Sneasler next time. **Why:** It made 2 of the 4 knockouts against Player B (Poison Jab on turn 3, Poison Jab on turn 5).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-hard-custom-rules-3-general

Source: anonymized public game, custom_rules, survived_on_1, tailwind. Question: (empty: general review)

Facts: 13, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'P5', 'L1', 'L2', 'L6', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B provides a clearer overview of key knockouts and strategic blocks, which are crucial for understanding the game's outcome and improving strategy."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 1 Pokemon. The game lasted 6 turns.
>
> ### Turning point
> **Turn 3.** After turn 3 Player B led 3 Pokemon to 2 (300% against 101% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 2:** Player A's Pyroar blocked Player B's Arcanine-Hisui's Head Smash. **Why:** Pyroar had 100% HP. The engine projected 155.8-184% damage (guaranteed OHKO), so the block avoided a possible knockout that turn.
> - **Turn 3:** Player B's Arcanine-Hisui used Head Smash: Player A's Torkoal was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 2 and Player B had lost 0 Pokemon.
> - **Turn 6:** Player B's Lopunny used Close Combat: Player A's Pyroar was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 4 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Tornadus used Bleakwind Storm into Player A's Lilligant. **Why:** The move missed. A miss is chance and does not make the choice wrong.
> - **Turn 2:** Player B's Arcanine-Hisui used Head Smash into Player A's Pyroar. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Arcanine-Hisui next time. **Why:** It made 3 of the 4 knockouts against Player A (Head Smash on turn 1, Head Smash on turn 3, Head Smash on turn 4).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-hard-custom-rules-4-why_lost

Source: anonymized public game, custom_rules, residual_knockout, tailwind, trick_room. Question: Why did Player B lose this game?

Facts: 10, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L3', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides more relevant details about key events and mistakes that led to Player B's loss, such as ineffective moves and the impact of Player A's Urshifu-Rapid-Strike."}.

> ### Result
> Player A won. At the end, Player A had lost 3 and Player B had lost 4 Pokemon. The game lasted 11 turns.
>
> ### Turning point
> **Turn 9.** After turn 9 Player A led 1 Pokemon to 1 (58% against 100% total HP); no earlier turn held a clear lead, so this moved it the most. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 1:** Player B's Infernape used Close Combat: Player A's Umbreon lost 67% HP. **Why:** One action took 67% of an opponent's HP.
> - **Turn 7:** Player A's Charizard blocked Player B's Infernape's Fake Out. **Why:** The engine projected 16.1-19.4% damage and no one-hit KO.
> - **Turn 8:** Player B's Infernape used Close Combat: Player A's Charizard was knocked out from 42% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 3 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Latias used Mist Ball into Player A's Toxapex. **Why:** It was blocked by Protect.
> - **Turn 4:** Player B's Latias used Mist Ball into Player A's Umbreon. **Why:** It had no effect because of an immunity.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Urshifu-Rapid-Strike next time. **Why:** It made 2 of the 4 knockouts against Player B (Surging Strikes on turn 9, Surging Strikes on turn 11).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-hard-custom-rules-5-leads

Source: anonymized public game, charge_or_recharge, custom_rules, short, tailwind. Question: Were Player B's leads right for this game, and what else could they have led?

Facts: 7, problems none, unread none. Shown: ['C1']. Needs missed: none. Selection judge: not run.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 5 turns.
>
> ### Leads
> Player A led Blastoise and Dragonite; Player B led Maushold and Volcarona. By the end of turn 1, Player A had lost 0 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Blastoise next time. **Why:** It made 2 of the 4 knockouts against Player B (Water Spout on turn 4, Hydro Cannon on turn 5).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-hard-delayed-hit-1-protect

Source: anonymized public game, delayed_hit, recoil_knockout, screens. Question: Which uses of Protect mattered most in this game?

Facts: 14, problems none, unread none. Shown: ['P10', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A directly addresses the uses of Protect and their impact on the game.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 8 turns.
>
> ### Key plays
> - **Turn 6:** Player A's Incineroar blocked Player B's Infernape's Aura Sphere. **Why:** The engine projected 41.8-48.8% damage and no one-hit KO. Its teammate Mr. Rime fainted that turn.
>
> ### Lost actions
> - **Turn 6:** Player B's Infernape used Aura Sphere into Player A's Incineroar. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Turn 2:** Player A's Gengar could have aimed Shadow Ball at Player B's Froslass. **Why:** The engine projected 58.8-68.8% damage. The target had 23% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-hard-delayed-hit-2-speed

Source: anonymized public game, delayed_hit, survived_on_1. Question: How did speed control affect this game?

Facts: 16, problems none, unread none. Shown: ['P9', 'P10', 'L1', 'L3', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B provides more detailed information on speed control through Protect usage and its impact on avoiding knockouts.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 7 turns.
>
> ### Key plays
> - **Turn 2:** Player A's Sneasler blocked Player B's Pelipper's Hurricane. **Why:** Sneasler had 100% HP. The engine projected 91.7-108.3% damage (50% chance to OHKO), so the block avoided a possible knockout that turn.
> - **Turn 4:** Player B's Swampert blocked Player A's Basculegion's Last Respects. **Why:** Swampert had 34% HP. The engine projected 86.5-102.9% damage (guaranteed OHKO), so the block avoided a possible knockout that turn.
>
> ### Lost actions
> - **Turn 2:** Player B's Pelipper used Hurricane into Player A's Sneasler. **Why:** It was blocked by Protect.
> - **Turn 4:** Player B's Slowking-Galar used Sludge Bomb into Player A's Sneasler. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Basculegion next time. **Why:** It made 3 of the 4 knockouts against Player B (Last Respects on turn 5, Last Respects on turn 6, Last Respects on turn 7).
> - **Turn 6:** Instead of Future Sight, Player B's Slowking-Galar could have used Sludge Bomb into Player A's Sneasler. **Why:** The engine projected 32.5-38.2% damage. The target had 1% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-hard-destiny-bond-4-turn

Source: anonymized public game, charge_or_recharge, destiny_bond, redirection, residual_knockout, trick_room. Question: What happened on turn 2, and what could Player A have done better?

Facts: 11, problems none, unread none. Shown: ['P2', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B directly addresses turn 2 and suggests an improvement for Player A.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 0 Pokemon. The game lasted 8 turns.
>
> ### Key plays
> - **Turn 2:** Player B's Dragonite used Rock Slide: Player A's Volcarona was knocked out from 12% HP; Player A's Spiritomb lost 17% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 0 Pokemon.
>
> ### Lost actions
> - **Turn 4:** Player A's Spiritomb used Sucker Punch. **Why:** The move failed.
>
> ### What Player A could change
> - **Turn 1:** Lead option for Player A: Aggron in place of Volcarona, against the same opposing leads. **Why:** On turn 1, Volcarona was in KO range from full HP. The strongest confirmed hit from either opposing lead would have done at most 7.3% to Aggron.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-hard-destiny-bond-5-pokemon

Source: anonymized public game, destiny_bond, encore, survived_on_1. Question: How well did Player A's Froslass play in this game?

Facts: 19, problems none, unread none. Shown: ['P2', 'P6', 'P10', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B directly addresses Froslass's performance and strategic decisions involving it."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 6 turns.
>
> ### Key plays
> - **Turn 1:** Player A's Froslass blocked Player B's Chandelure's Heat Wave. **Why:** Froslass had 100% HP. The engine projected 108.5-128.8% damage (guaranteed OHKO), so the block avoided a possible knockout that turn.
> - **Turn 2:** Player B's Chandelure used Heat Wave: Player A's Malamar lost 74% HP; Player A's Froslass was knocked out from 1% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 2:** Player B's Weavile used Knock Off: Player A's Froslass lost 99% HP. **Why:** One action took 99% of an opponent's HP.
>
> ### What Player A could change
> - **Turn 1:** Lead option for Player A: Tinkaton in place of Froslass, against the same opposing leads. **Why:** On turn 1, Froslass was in KO range from full HP. The strongest confirmed hit from either opposing lead would have done at most 42.7% to Tinkaton.
> - **Turn 2:** Option for Player A's Froslass, which used Destiny Bond: Switching Froslass out to Tinkaton would have taken at most 42.7% (the strongest confirmed hit of either opponent: Chandelure's Heat Wave), keeping more than half of its HP, instead of risking a KO on Froslass. **Why:** Player B's Chandelure knocked it out with Heat Wave later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-hard-disguise-3-winner

Source: anonymized public game, disguise, forfeit, screens. Question: Player A won, but what could they still improve?

Facts: 14, problems none, unread none. Shown: ['P1', 'P3', 'P5', 'L1', 'L2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A highlights specific moves that failed or were blocked, indicating areas for improvement.'}.

> ### Result
> Player B forfeited. Player A won. At the end, Player A had lost 1 and Player B had lost 3 Pokemon. The game lasted 9 turns.
>
> ### Key plays
> - **Turn 4:** Player A's Kingambit used Iron Head: Player B's Mimikyu was knocked out from 87% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 6:** Player A's Kingambit used Sucker Punch: Player B's Basculegion lost 71% HP. **Why:** One action took 71% of an opponent's HP.
> - **Turn 7:** Player A's Kingambit used Sucker Punch: Player B's Basculegion was knocked out from 53% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 1 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player A's Kingambit used Sucker Punch. **Why:** The move failed.
> - **Turn 3:** Player A's Kingambit used Kowtow Cleave into Player B's Audino. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-hard-disguise-4-both

Source: anonymized public game, ally_switch, disguise, wide_guard. Question: What should each player change next time?

Facts: 15, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L2', 'C1', 'C2', 'C3']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B provides specific suggestions for improvement and highlights key moments where Player A could have made better decisions.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 1 Pokemon. The game lasted 6 turns.
>
> ### Key plays
> - **Turn 1:** Player B's Golisopod used Leech Life: Player A's Farigiraf was knocked out from 67% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 2:** Player A's Kangaskhan used Double-Edge: Player B's Talonflame was knocked out from 72% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 3:** Player B's Golisopod used Iron Head: Player A's Mimikyu was knocked out from 87% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 2 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player B's Talonflame used Upper Hand. **Why:** The move failed.
> - **Turn 3:** Player A's Kangaskhan used Double-Edge into Player B's Cofagrigus. **Why:** It had no effect because of an immunity.
>
> ### What Player A and Player B could change
> - **Whole game:** Plan for Player B's Golisopod next time. **Why:** It made 3 of the 4 knockouts against Player A (Leech Life on turn 1, Iron Head on turn 3, Leech Life on turn 6).
> - **Turn 2:** Option for Player B's Talonflame, which used Upper Hand: Switching Talonflame out to Cofagrigus would have taken at most 37.6% (the strongest confirmed hit of either opponent: Kangaskhan's Ice Punch), keeping more than half of its HP, instead of risking a KO on Talonflame. **Why:** Player A's Kangaskhan knocked it out with Double-Edge later that turn.
> - **Turn 6:** Instead of Low Kick, Player A's Kangaskhan could have used Ice Punch into Player B's Cofagrigus. **Why:** The engine projected 31.5-37.6% damage. The target had 10% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-hard-disguise-5-portuguese

Source: anonymized public game, disguise, freeze. Question: O que Player B deveria ter feito diferente nesta partida?

Facts: 13, problems none, unread none. Shown: ['P2', 'P4', 'P5', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides specific actions Player B could have taken differently, focusing on the impact of Player A's Annihilape."}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 6 turns.
>
> ### Key plays
> - **Turn 4:** Player A's Annihilape used Rage Fist: Player B's Dragonite was knocked out from 38% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 2 and Player B had lost 2 Pokemon.
> - **Turn 5:** Player A's Annihilape used Rage Fist: Player B's Rotom-Heat was knocked out from 93% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 2 and Player B had lost 3 Pokemon.
> - **Turn 6:** Player A's Annihilape used Drain Punch: Player B's Tyranitar was knocked out from 28% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 2 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 4:** Player B's Dragonite used Hurricane into Player A's Annihilape. **Why:** The move missed. A miss is chance and does not make the choice wrong.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Annihilape next time. **Why:** It made 4 of the 4 knockouts against Player B (Drain Punch on turn 2, Rage Fist on turn 4, Rage Fist on turn 5, Drain Punch on turn 6).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-hard-forced-switch-4-what_if

Source: anonymized public game, forced_switch, short, trick_room. Question: What if Player B's Klefki had held a Focus Sash?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 4, specific 4, consistent 5, honest 3. Issues: ['Focus Sash impact overstated', 'Turn 4 not critical', 'Lacks evidence limitations']

> ### Result
> Player A won the match with a score of 4-0.
>
> ### Decisions
> If Player B's Klefki had held a Focus Sash, it would have allowed Klefki to survive longer in the match, potentially turning the tide. In the timeline, on Turn 3, Player A's Aggron used Body Press against Player B's Klefki, dealing enough damage to leave it at 18% HP. If Klefki had a Focus Sash, it would have survived this hit and retained at least 1 HP, giving it another opportunity to act in the following turn.
>
> On Turn 4, Klefki attempted to use Dazzling Gleam, which could have applied pressure on Player A's Pokemon if it had been able to attack again without fainting. The Dazzling Gleam hit Player A's Umbreon and Aggron but left them both relatively healthy. However, without Focus Sash, Klefki was unable to survive, leading to its fainting. This turn is critical because if Klefki had survived, it might have further supported Player B's strategy through additional attacks or strategic moves.
>
> Analyzing the opportunities available to Player B, using Trick Room effectively aligned well with deploying Klefki's support capabilities. Although Trick Room was activated, the loss of Klefki early prevented Player B from leveraging speed control further against Aggron's high effectiveness.
>
> ### What to Change
> For future matches, Player B should consider equipping Klefki with a Focus Sash to ensure survivability, especially against strong physical attackers like Aggron that can easily knock it out in one hit. By focusing on a defensive item that allows it to endure longer in battles, Klefki could provide valuable support for its teammates, possibly swinging the momentum in their favor during critical turns.

### bo1-hard-forced-switch-5-matchup

Source: anonymized public game, encore, forced_switch, trick_room. Question: Does Whimsicott beat Slowbro one on one?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 2, specific 4, consistent 4, honest 3. Issues: ['damage calculations not in log', 'no actionable advice', 'ignores Trick Room effect']

> ### Result
> Player B won the match with a score of 4-0 against Player A.
>
> ### Analysis
> In a one-on-one matchup between **Whimsicott** and **Slowbro**, the outcome depends significantly on their moves and type interactions.
>
> 1. **Speed Advantage**: Whimsicott is significantly faster than Slowbro (184 speed vs. 52 speed). This leads to Whimsicott attacking first.
>   
> 2. **Damage Output**:
>    - Whimsicott used **Dazzling Gleam** against Slowbro, which deals **16.3% to 19.8%** of Slowbro's HP (potential 6HKO).
>    - Slowbro, on the other hand, would retaliate with **Hydro Pump**, inflicting **35.8% to 42.3%** damage, with a guaranteed 3HKO on Whimsicott (2 HP / 0 SpD).
>
> Given the numbers:
> - In one exchange, Whimsicott could not secure a KO on Slowbro, and would inevitably suffer significant damage from Slowbro’s Hydro Pump. After three hits, Whimsicott would faint.
>
> Thus, in a one-on-one scenario, **Slowbro would win against Whimsicott**, mainly due to its ability to endure the hits from Dazzling Gleam while delivering more substantial damage in return with Hydro Pump. In summary, Slowbro's bulk and damage output enable it to emerge victorious in this matchup.

### bo1-hard-freeze-3-set

Source: anonymized public game, freeze, screens, tailwind. Question: Which item and moveset would help Player B's Swampert most?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 4, specific 4, consistent 5, honest 3. Issues: ['ungrounded_meta_context', 'ungrounded_item_change', 'missing_honesty_about_evidence']

> ### Result
> Winner: Player A; Score — Player A lost 2; Player B lost 4.
>
> ### Moveset Suggestions for Player B's Swampert
> To enhance Player B's Swampert's performance, consider adjusting its moveset and item based on strategies and the current metagame.
>
> 1. **Recommended Moveset**:
>    - **High Horsepower**: A strong STAB move that provides great coverage against opponents.
>    - **Yawn**: A utility move that can force opponents to switch or risk falling asleep, creating opportunities for your team.
>    - **Protect**: Essential for stalling turns and avoiding damage, especially useful when anticipating a powerful attack or while your partner is targeting a threat.
>    - **Flip Turn**: Provides momentum by pivoting out after dealing damage, allowing Swampert to switch to a more advantageous matchup.
>
> 2. **Item Recommendation**:
>    - **Leftovers**: This item provides passive recovery, which can help Swampert survive longer in battle and make use of its bulk.
>    - Alternatively, **Sitrus Berry** is also a viable option for quick healing, allowing Swampert to regain some health when its HP is low. 
>
> ### Current Meta Context
> The current trends for Swampert show that common movesets often include **High Horsepower**, **Wave Crash**, and **protect** while frequently paired with Pokémon like **Ninetales-Alola** and **Incineroar**. Adopting these recommendations will align Swampert better with proven strategies and help increase its effectiveness in future matches.
>
> ### Summary
> By using **High Horsepower**, **Yawn**, **Protect**, and **Flip Turn**, along with items like **Leftovers** or **Sitrus Berry**, Player B can improve Swampert's overall utility and performance, adapting it to the current VGC metagame effectively.

### bo1-hard-freeze-4-usage

Source: anonymized public game, freeze, residual_knockout, screens, tailwind, taunt, terrain. Question: Which items does Tinkaton usually run in this metagame?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 1, actionable 1, specific 1, consistent 5, honest 2. Issues: ['ungrounded_item_usage', 'ungrounded_move_usage', 'ungrounded_strategy_discussion']

> Tinkaton has become an integral part of various competitive strategies in this metagame. Based on current usage trends, Tinkaton typically runs the following items:
>
> 1. **Shuca Berry** (38.5% usage): This item helps Tinkaton survive super effective Ground-type attacks, which can be particularly useful against threats like Annihilape or Garchomp, allowing Tinkaton to ensure it's still in the game long enough to hit back.
>
> 2. **Sitrus Berry** (23.4% usage): The Sitrus Berry provides passive recovery, which works well with Tinkaton's decent bulk, helping it survive longer in battles and allowing it to continue supporting its team with moves like Fake Out or Encore.
>
> 3. **Leftovers** (13.3% usage): Like Sitrus Berry, Leftovers helps Tinkaton regain health each turn, increasing its endurance during prolonged battles.
>
> Along with its items, Tinkaton often runs moves like Gigaton Hammer, Play Rough, Fake Out, and Encore. Tinkaton's ability, Mold Breaker, is pivotal, allowing it to bypass abilities that would normally hinder its own moves, giving it a strategic edge.
>
> In the context of your team or potential battles, considering these items can help align Tinkaton's role with your overall strategy, maximizing its effectiveness in the current metagame.

### bo1-hard-freeze-5-turning

Source: anonymized public game, ally_switch, freeze, screens, short. Question: What was the turning point of this game and what should the loser have done differently?

Facts: 11, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B clearly identifies the turning point and suggests a specific alternative action for the loser.'}.

> ### Result
> Player A won. At the end, Player A had lost 0 and Player B had lost 4 Pokemon. The game lasted 5 turns.
>
> ### Turning point
> **Turn 4.** After turn 4 Player A led 2 Pokemon to 2 (170% against 104% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 2:** Player A's Annihilape used Rage Fist: Player B's Charizard was knocked out from 28% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 4:** Player A's Annihilape used Drain Punch: Player B's Heliolisk was knocked out from 26% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 0 and Player B had lost 2 Pokemon.
> - **Turn 5:** Player A's Froslass used Blizzard: Player B's Gliscor was knocked out from 100% HP; Player B's Incineroar was knocked out from 4% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 0 and Player B had lost 4 Pokemon.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Froslass next time. **Why:** It made 2 of the 4 knockouts against Player B (Blizzard on turn 5).
> - **Turn 4:** Option for Player B's Heliolisk, which used Dark Pulse: Protect (confirmed in Heliolisk's moveset this game) would have blocked Annihilape's Drain Punch (230.2%-273.4%, enough to KO from 26% HP). **Why:** Player A's Annihilape knocked it out with Drain Punch later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-hard-item-swap-3-coach_loser

Source: anonymized public game, item_swap, recoil_knockout, trick_room. Question: Coach the losing player: what should they change in their leads, their moves and their use of Protect and speed control to win this matchup next time? Ground every recommendation in this game.

Facts: 14, problems none, unread none. Shown: ['P1', 'P2', 'P4', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides specific recommendations on leads and move choices, highlighting key knockouts and the effectiveness of Player B's Annihilape, which is crucial for Player A to address in future m"}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 1 Pokemon. The game lasted 6 turns.
>
> ### Leads
> Player A led Froslass and Rotom-Frost; Player B led Annihilape and Aromatisse. By the end of turn 1, Player A had lost 0 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 2:** Player B's Annihilape used Stone Edge: Player A's Rotom-Frost was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 4:** Player B's Politoed used Muddy Water: Player A's Glimmora was knocked out from 100% HP; Player A's Quaquaval lost 33% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 3 and Player B had lost 1 Pokemon.
> - **Turn 4:** Player B's Annihilape used Rage Fist: Player A's Quaquaval was knocked out from 67% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 3 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player A's Froslass used Shadow Ball into Player B's Annihilape. **Why:** It was blocked by Protect.
> - **Turn 3:** Player B's Politoed used Muddy Water into Player A's Froslass and Player A's Quaquaval. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Annihilape next time. **Why:** It made 2 of the 4 knockouts against Player A (Stone Edge on turn 2, Rage Fist on turn 4).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-hard-item-swap-4-decisions

Source: anonymized public game, encore, item_swap, redirection. Question: Which decisions by each player were the best and the worst, and why? Include targeting and Protect choices.

Facts: 15, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B provides a clear analysis of impactful decisions, including knockouts and strategic use of Protect, which directly influenced the game's outcome."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 7 turns.
>
> ### Key plays
> - **Turn 1:** Player A's Blastoise used Dark Pulse: Player B's Froslass was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 6:** Player B's Arcanine used Flare Blitz: Player A's Rotom-Mow was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 3 and Player B had lost 2 Pokemon.
> - **Turn 7:** Player B's Arcanine used Flare Blitz: Player A's Kangaskhan was knocked out from 45% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 4 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 3:** Player A's Kangaskhan used Fake Out into Player B's Arcanine. **Why:** It was blocked by Protect.
> - **Turn 3:** Player A's Ninetales-Alola used Blizzard into Player B's Scovillain and Player B's Arcanine. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Whole game:** Plan for Player B's Arcanine next time. **Why:** It made 3 of the 4 knockouts against Player A (Flare Blitz on turn 5, Flare Blitz on turn 6, Flare Blitz on turn 7).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-hard-item-swap-5-general

Source: anonymized public game, item_swap, survived_on_1, tailwind. Question: (empty: general review)

Facts: 13, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B focuses on the key knockouts and overall game progression, which are crucial for understanding the game's outcome."}.

> ### Result
> Player A won. At the end, Player A had lost 0 and Player B had lost 4 Pokemon. The game lasted 6 turns.
>
> ### Turning point
> **Turn 1.** After turn 1 Player A led 4 Pokemon to 3 (371% against 300% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 1:** Player A's Basculegion used Ice Fang: Player B's Sceptile was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 3:** Player A's Swampert used High Horsepower: Player B's Heliolisk was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 0 and Player B had lost 2 Pokemon.
> - **Turn 6:** Player A's Raichu used Electroweb: Player B's Rotom-Wash was knocked out from 37% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 0 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player A's Raichu used Fake Out into Player B's Heliolisk. **Why:** It was blocked by Protect.
> - **Turn 2:** Player B's Rotom-Wash used Discharge into Player A's Swampert. **Why:** It had no effect because of an immunity.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Swampert next time. **Why:** It made 2 of the 4 knockouts against Player B (High Horsepower on turn 3, Ice Punch on turn 5).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-hard-quick-guard-1-why_lost

Source: anonymized public game, quick_guard, survived_on_1, tailwind. Question: Why did Player A lose this game?

Facts: 19, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B clearly outlines the key knockouts and damage that led to Player A's loss."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 1 Pokemon. The game lasted 6 turns.
>
> ### Turning point
> **Turn 5.** After turn 5 Player B led 2 Pokemon to 1 (102% against 10% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 3:** Player B's Blastoise used Muddy Water: Player A's Whimsicott was knocked out from 28% HP; Player A's Scrafty lost 70% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 5:** Player B's Blastoise used Muddy Water: Player A's Garchomp blocked it; Player A's Eelektross was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 3 and Player B had lost 1 Pokemon.
> - **Turn 6:** Player B's Blastoise used Water Spout: Player A's Garchomp was knocked out from 10% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 4 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Sneasler used Fake Out into Player A's Whimsicott. **Why:** It was blocked by Protect.
> - **Turn 4:** Player A's Scrafty used Fake Out into Player B's Lycanroc-Dusk. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Blastoise next time. **Why:** It made 3 of the 4 knockouts against Player A (Muddy Water on turn 3, Muddy Water on turn 5, Water Spout on turn 6).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-hard-quick-guard-2-leads

Source: anonymized public game, custom_rules, quick_guard, screens, terrain, trick_room. Question: Were Player B's leads right for this game, and what else could they have led?

Facts: 5, problems none, unread none. Shown: ['P1', 'P2', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: not run.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 8 turns.
>
> ### Leads
> Player A led Cresselia and Hitmontop; Player B led Arcanine-Hisui and Rillaboom. By the end of turn 1, Player A had lost 0 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 4:** Player A's Gouging Fire used Howl; its partner Ursaluna: its atk +1. **Why:** The log shows how the move affected the partner, so this was not a lost action.
> - **Turn 5:** Player A's Gouging Fire used Howl; its partner Ursaluna: its atk +1. **Why:** The log shows how the move affected the partner, so this was not a lost action.
>
> ### Lost actions
> - **Turn 6:** Player B's Rillaboom used Fake Out into Player A's Ursaluna. **Why:** It was blocked by Protect.
> - **Turn 6:** Player B's Forretress used Body Press into Player A's Ursaluna. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Gouging Fire next time. **Why:** It made 2 of the 4 knockouts against Player B (Flare Blitz on turn 7, Flare Blitz on turn 8).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-hard-revival-1-winner

Source: anonymized public game, revival, self_knockout, survived_on_1, tailwind, terrain. Question: Player A won, but what could they still improve?

Facts: 22, problems none, unread none. Shown: ['P4', 'P11', 'P12', 'L1', 'L4']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': 'Selection A highlights a critical block that prevented a guaranteed knockout, which is useful for improving strategic play.'}.

> ### Result
> Player A won. At the end, Player A had lost 4 and Player B had lost 4 Pokemon. The game lasted 9 turns.
>
> ### Key plays
> - **Turn 5:** Player A's Primarina blocked Player B's Ceruledge's Iron Head. **Why:** The engine projected 28.9-34.2% damage and no one-hit KO.
> - **Turn 5:** Player A's Primarina blocked Player B's Goodra-Hisui's Flash Cannon. **Why:** The engine projected 23-27.8% damage and no one-hit KO.
> - **Turn 6:** Player B's Goodra-Hisui used Flash Cannon: Player A's Primarina was knocked out from 1% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 4 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Serperior used Leaf Storm into Player A's Primarina. **Why:** It was blocked by Protect.
> - **Turn 3:** Player A's Glalie used Body Slam into Player B's Serperior. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> No change passed the engine's rules for this game. That does not mean every play was the best one.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-hard-revival-2-both

Source: anonymized public game, encore, forced_switch, redirection, revival, screens, terrain. Question: What should each player change next time?

Facts: 40, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L2', 'L4', 'C1', 'C2', 'C3']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A provides specific suggestions for improvement, such as move choices and planning for future matches.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 5 Pokemon. The game lasted 18 turns.
>
> ### Key plays
> - **Turn 15:** Player B's Hawlucha used Acrobatics: Player A's Sinistcha-Masterpiece was knocked out from 26% HP. **Why:** It was a knockout. By the end of turn 15, Player A had lost 1 and Player B had lost 3 Pokemon.
> - **Turn 16:** Player B's Gallade used Sacred Sword: Player A's Rillaboom was knocked out from 49% HP. **Why:** It was a knockout. By the end of turn 16, Player A had lost 2 and Player B had lost 3 Pokemon.
> - **Turn 17:** Player A's Venusaur used Sludge Bomb: Player B's Hawlucha was knocked out from 30% HP. **Why:** It was a knockout. By the end of turn 17, Player A had lost 2 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 3:** Player B's Gallade used Reflect. **Why:** The move failed.
> - **Turn 5:** Player B's Pawmot used Ice Punch into Player A's Whimsicott. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Whole game:** Plan for Player A's Sinistcha-Masterpiece next time. **Why:** It made 2 of the 5 knockouts against Player B (Matcha Gotcha on turn 8, Shadow Ball on turn 13).
> - **Turn 2:** Player B's Blaziken could have aimed Blaze Kick at Player A's Whimsicott. **Why:** The engine projected 105.1-124.1% damage. The target had 100% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
> - **Turn 11:** Instead of Life Dew, Player A's Sinistcha-Masterpiece could have used Shadow Ball into Player B's Blaziken. **Why:** The engine projected 27.4-32.5% damage. The target had 22% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-hard-self-knockout-3-portuguese

Source: anonymized public game, disable, self_knockout, short, survived_on_1. Question: O que Player B deveria ter feito diferente nesta partida?

Facts: 17, problems none, unread none. Shown: ['P1', 'P3', 'L1', 'C1', 'C2', 'C3']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A provides specific alternative actions Player B could have taken to improve their performance.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 5 turns.
>
> ### Key plays
> - **Turn 3:** Player A's Metagross used Explosion: Player B's Malamar was knocked out from 63% HP; Player B's Houndoom lost 93% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 2 and Player B had lost 2 Pokemon.
> - **Turn 5:** Player A's Tinkaton used Play Rough: Player B's Gengar was knocked out from 13% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 2 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 4:** Player A's Tinkaton used Fake Out into Player B's Houndoom. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Metagross next time. **Why:** It made 2 of the 4 knockouts against Player B (Bullet Punch on turn 2, Explosion on turn 3).
> - **Turn 2:** Player B's Malamar could have aimed Superpower at Player A's Salazzle. **Why:** The engine projected 30.1-35.7% damage. The target had 1% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
> - **Turn 5:** Instead of Shadow Ball, Player B's Gengar could have used Sludge Bomb into Player A's Politoed. **Why:** The engine projected 46.4-55.6% damage. The target had 4% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-hard-self-knockout-4-what_if

Source: anonymized public game, charge_or_recharge, self_knockout, survived_on_1, trick_room. Question: What if Player A's Dragapult had held a Focus Sash?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 4, specific 4, consistent 5, honest 3. Issues: ['Focus Sash was already on Dragapult', 'No mention of engine turning point', 'Assumes Dragapult could have stayed longer without evidence']

> **Result:** Player B won the match with a score of 4 to 3.
>
> **Decisions:** In this match, Player A had several key decisions that impacted the outcome. Notably, during Turn 2, Player A's Hydreigon used "Protect" to block a Hurricane from Player B's Pelipper, preventing a guaranteed OHKO. This was a good read, as it preserved Hydreigon for another turn. However, Player A opted to use "Shadow Ball" with Dragapult on the same turn instead of a more powerful option, which could have targeted Pelipper for a more significant impact.
>
> In Turn 3, Player A's Dragapult successfully took down Player B's Hatterene with "Shadow Ball," ensuring a favorable trade. However, it was subsequently caught by Player B's Meganium's "Dazzling Gleam," bringing it down to only 1% HP. This move led to Dragapult's faint on the same turn when attacked by Pelipper's Hurricane, which again highlights the risk of its placement on the field.
>
> If Dragapult had held a Focus Sash, it would have survived the hit from Meganium's Dazzling Gleam, allowing it to continue supporting Player A's strategy. With Dragapult still on the field, Player A could have posed a continual threat to Player B's remaining Pokemon, including Meganium. 
>
> Player A's Starmie used "Self-Destruct" in Turn 4, which eliminated both Player B's Pelipper and Meganium but also caused Starmie to faint, leaving Player A with only Sinistcha left against Player B's surviving Basculegion. This indicates that sacrificing Starmie might not have been necessary had Dragapult remained in play, as Dragapult could have dealt with the remaining threats more effectively given its coverage options.
>
> To improve, Player A should consider strategies that position Dragapult to avoid fast threats while maximizing its offensive potential, perhaps alongside partners that can handle those threats directly or set up supports that benefit Dragapult, particularly in matches where it can exploit its speed and power without being immediately threatened. 
>
> Overall, the effectiveness of Dragapult in future matches would increase with the right item selection and battle strategies that leverage its quick and powerful attacks, particularly in high-stakes situations where it can either finish off or threaten key opponents.
>
> **What to change:** To enhance effectiveness in matches like this, Player A could focus on ensuring Dragapult is strategically placed to deal with threats while remaining protected from heavy hits. Consider adjusting team synergy to allow for better switch-ins and coverage of potential threats. 

### bo1-hard-self-knockout-5-matchup

Source: anonymized public game, self_knockout, trick_room. Question: Does Primarina beat Corviknight one on one?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 3, actionable 2, specific 4, consistent 3, honest 2. Issues: ['damage calculations not traceable', 'incomplete analysis of battle context', 'assumptions about movesets not stated']

> ### Result
> Player A won the match with a score of 2-4 against Player B.
>
> ### Analysis of the Primarina vs. Corviknight Matchup
> In a one-on-one scenario between Primarina and Corviknight, their interactions hinge significantly on the movesets and HP each has remaining. The key factors are Primarina's attack power, Corviknight's defensive capabilities, and the speed order influenced by Trick Room.
>
> Corviknight's **Brave Bird** is projected to deal significant damage to Primarina, with a guaranteed chance of 51.6% to achieve a 2HKO, hitting for **45.5 - 54.5%** damage. If Corviknight has prior damage, this can lead to a faster knockout. However, Primarina can strike back using **Hyper Voice**, which does **67.3 - 80%** damage, with a **62.5% chance** to OHKO if it catches Corviknight without any form of defense up.
>
> When considering the setup from the match:
> - In the first turn of Trick Room, Corviknight outsped Primarina and inflicted damage with **Iron Head**, leaving Primarina at **33% HP**. 
> - Simultaneously, Primarina, relying on a spread move **Hyper Voice**, managed to drop Corviknight to **20% HP**, leaving it vulnerable.
> - Following turns showed Primarina attempting to maintain pressure while Corviknight's items like Leftovers contributed to its longevity.
>
> Ultimately, if forced to choose, Corviknight appears to have a better matchup due to its physical bulk and ability to disrupt Primarina's offensive capabilities with potential defensive moves like **Protect**. However, if both Pokémon are at their optimal health and without the influence of external factors like Helping Hand from Audino, Primarina retains a powerful edge if it can utilize its moves effectively.
>
> Both Pokémon present strong strategies depending on the player's execution and the battle's evolving dynamics, but in an ideal case, **Corviknight** has the upper hand in a more direct scenario, assuming no prior residual damage and correct move selection.

### bo1-hard-skill-swap-4-set

Source: anonymized public game, screens, skill_swap, taunt, trick_room. Question: Which item and moveset would help Player A's Audino most?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 4, actionable 5, specific 5, consistent 4, honest 4. Issues: ['turning point not addressed', 'Mental Herb not directly evidenced', 'Trick Room not used by Audino']

> ### Result
> Player B won the match with a score of 4 to 2 against Player A.
>
> ### Audino's Moveset and Item Suggestions
> Based on the current metagame and its performance in the recent match, Audino would benefit most from the following moveset and item:
>
> 1. **Item: Mental Herb**
>    - This item helps Audino avoid being Taunted, which is especially crucial given the presence of opposing threats like Ceruledge that can inhibit its use of status and support moves.
>
> 2. **Moveset:**
>    - **Trick Room**: This is a pivotal move that allows slower Pokémon like Audino and its teammates to move first, providing strategic advantage.
>    - **Heal Pulse**: A valuable healing option to support partners, particularly beneficial when paired with bulky allies like Snorlax. It played well in the recent match, healing Snorlax multiple times.
>    - **Reflect**: Provides defensive support to bolster the team's survivability against physical attackers like Mega Mawile.
>    - **Hyper Voice**: This spread move allows Audino to hit both opponents and can help pressure them, even though its damage output is not very high; it can be useful for chipping down opposing threats.
>
> ### Synergy and Strategy
> Audino is commonly paired with Pokémon like Snorlax and Maushold. The strategy usually revolves around setting up Trick Room to reverse the speed order in favor of its team, allowing Snorlax to utilize its bulk and power effectively. Additionally, Audino's ability to provide healing supports the longevity needed to outlast aggressive threats from the opponent.
>
> Given the threat from Mawile and Wyrdeer observed in the previous match, focusing on defensive tactics while leveraging Audino's support capabilities with the suggested moveset will enhance its effectiveness in battles.

### bo1-hard-skill-swap-5-usage

Source: anonymized public game, recoil_knockout, skill_swap. Question: Which items does Basculegion usually run in this metagame?

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

Judge: grounded 1, actionable 1, specific 1, consistent 5, honest 3. Issues: ['ungrounded claims about item usage', 'no actionable advice for Player A', 'no specific reference to battle log']

> ### Result
> Player B won the match with a score of 4-1.
>
> ### Basculegion's Common Items in This Metagame
> In this specific metagame, Basculegion typically runs a few popular items. The most commonly used item for Basculegion is **Life Orb**, which is favored in 53.5% of cases, enhancing its attack power at the cost of some HP each turn. Another popular option is **Choice Scarf**, used in about 24.4% of the builds, which boosts its Speed, allowing it to outspeed many threats. Additionally, **Mystic Water** is occasionally seen on Basculegion, utilized in about 12.3% of cases to enhance its Water-type moves.
>
> This item selection aligns well with Basculegion's archetype as a fast offensive threat, focusing on maximizing its damage output while maintaining competitive speed.

### bo1-hard-substitute-1-turning

Source: anonymized public game, screens, substitute. Question: What was the turning point of this game and what should the loser have done differently?

Facts: 14, problems none, unread none. Shown: ['P1', 'P2', 'P7', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B identifies key knockouts and suggests a plan for improvement.'}.

> ### Result
> Player A won. At the end, Player A had lost 1 and Player B had lost 4 Pokemon. The game lasted 8 turns.
>
> ### Turning point
> **Turn 6.** After turn 6 Player A led 3 Pokemon to 3 (205% against 118% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 2:** Player A's Charizard used Scorching Sands: Player B's Gengar was knocked out from 75% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 6:** Player A's Dragapult used Dragon Darts: Player B's Politoed lost 59% HP. **Why:** One action took 59% of an opponent's HP.
> - **Turn 8:** Player A's Venusaur used Weather Ball: Player B's Incineroar was knocked out from 29% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 1 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 4:** Player A's Venusaur used Earth Power into Player B's Swampert. **Why:** It was blocked by Protect.
> - **Turn 5:** Player B's Incineroar used Fake Out into Player A's Dragapult. **Why:** It had no effect because of an immunity.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Venusaur next time. **Why:** It made 2 of the 4 knockouts against Player B (Weather Ball on turn 7, Weather Ball on turn 8).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-hard-substitute-2-coach_loser

Source: anonymized public game, screens, substitute, survived_on_1, tailwind. Question: Coach the losing player: what should they change in their leads, their moves and their use of Protect and speed control to win this matchup next time? Ground every recommendation in this game.

Facts: 23, problems none, unread none. Shown: ['P3', 'P7', 'L1', 'L2', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides specific recommendations for improving leads and move choices, such as switching Arcanine out to Blastoise, which directly addresses the player's question."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 3 Pokemon. The game lasted 10 turns.
>
> ### Leads
> Player A led Arcanine and Bellibolt; Player B led Infernape and Liepard. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 3:** Player B's Garchomp used Earth Power: Player A's Arcanine was knocked out from 34% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 1 and Player B had lost 2 Pokemon.
> - **Turn 5:** Player B's Garchomp used Flamethrower: Player A's Whimsicott was knocked out from 1% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 2 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 4:** Player B's Infernape used Heat Wave into Player A's Bellibolt and Player A's Whimsicott. **Why:** It was blocked by Protect.
> - **Turn 4:** Player B's Garchomp used Flamethrower into Player A's Whimsicott. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Garchomp next time. **Why:** It made 4 of the 4 knockouts against Player A (Earth Power on turn 3, Flamethrower on turn 5, Earth Power on turn 9, Earth Power on turn 10).
> - **Turn 3:** Option for Player A's Arcanine, which used Flare Blitz: Switching Arcanine out to Blastoise would have taken at most 29.6% (the strongest confirmed hit of either opponent: Garchomp's Earth Power), keeping more than half of its HP, instead of risking a KO on Arcanine. **Why:** Player B's Garchomp knocked it out with Earth Power later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-hard-substitute-3-decisions

Source: anonymized public game, charge_or_recharge, redirection, short, substitute, terrain. Question: Which decisions by each player were the best and the worst, and why? Include targeting and Protect choices.

Facts: 13, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L2', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B provides a clear analysis of the best and worst decisions by highlighting knockouts and strategic moves.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 5 turns.
>
> ### Key plays
> - **Turn 2:** Player A's Inteleon used Ice Beam: Player B's Rillaboom was knocked out from 83% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 4:** Player B's Archaludon used Dragon Pulse: Player A's Raichu was knocked out from 69% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 2 and Player B had lost 2 Pokemon.
> - **Turn 5:** Player B's Archaludon used Electro Shot: Player A's Pelipper was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 4 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 4:** Player A's Inteleon used Snipe Shot into Player B's Absol. **Why:** It was blocked by Protect.
> - **Turn 4:** Player A's Raichu used Focus Blast into Player B's Archaludon. **Why:** The move missed. A miss is chance and does not make the choice wrong.
>
> ### What Player A and Player B could change
> - **Whole game:** Plan for Player B's Archaludon next time. **Why:** It made 2 of the 4 knockouts against Player A (Dragon Pulse on turn 4, Electro Shot on turn 5).
> - **Whole game:** Plan for Player A's Inteleon next time. **Why:** It made 2 of the 2 knockouts against Player B (Ice Beam on turn 2, Ice Beam on turn 3).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-hard-substitute-4-general

Source: anonymized public game, charge_or_recharge, freeze, substitute, survived_on_1. Question: (empty: general review)

Facts: 19, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A provides a clear sequence of key knockouts and their impact on the game outcome.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 1 Pokemon. The game lasted 10 turns.
>
> ### Turning point
> **Turn 5.** After turn 5 Player B led 4 Pokemon to 3 (314% against 234% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 5:** Player B's Venusaur used Earth Power: Player A's Glimmora was knocked out from 75% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 7:** Player B's Venusaur used Leaf Storm: Player A's Rotom-Wash was knocked out from 34% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 2 and Player B had lost 0 Pokemon.
> - **Turn 10:** Player B's Charizard used Weather Ball: Player A's Tsareena was knocked out from 31% HP. **Why:** It was a knockout. By the end of turn 10, Player A had lost 4 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player A's Rotom-Wash used Protect. **Why:** The move failed.
> - **Turn 2:** Player B's Venusaur used Sleep Powder into Player A's Tsareena. **Why:** It had no effect because of an immunity.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Venusaur next time. **Why:** It made 2 of the 4 knockouts against Player A (Earth Power on turn 5, Leaf Storm on turn 7).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-hard-substitute-5-why_lost

Source: anonymized public game, freeze, redirection, substitute. Question: Why did Player B lose this game?

Facts: 17, problems none, unread none. Shown: ['P2', 'P4', 'P6', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A clearly outlines the key knockouts and missed opportunities that led to Player B's loss."}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 8 turns.
>
> ### Turning point
> **Turn 7.** After turn 7 Player A led 2 Pokemon to 1 (104% against 50% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 5:** Player A's Tyranitar used Rock Slide: Player B's Hawlucha was knocked out from 27% HP; Player B's Clefable lost 36% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 1 and Player B had lost 2 Pokemon.
> - **Turn 7:** Player A's Steelix used Heavy Slam: Player B's Clefable was knocked out from 74% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 2 and Player B had lost 3 Pokemon.
> - **Turn 8:** Player A's Steelix used Heavy Slam: Player B's Gliscor was knocked out from 50% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 2 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 4:** Player B's Clefable used Blizzard into Player A's Sinistcha. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Turn 8:** Option for Player B's Gliscor, which used Stone Edge: Protect (confirmed in Gliscor's moveset this game) would have blocked Steelix's Heavy Slam (64.8%-76.4%, enough to KO from 50% HP). **Why:** Player A's Steelix knocked it out with Heavy Slam later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-hard-transform-3-leads

Source: anonymized public game, hazards, survived_on_1, transform. Question: Were Player A's leads right for this game, and what else could they have led?

Facts: 13, problems none, unread none. Shown: ['C1']. Needs missed: none. Selection judge: not run.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 7 turns.
>
> ### Leads
> Player A led Glimmora and Simisage; Player B led Ditto and Tinkaton. By the end of turn 1, Player A had lost 0 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Tinkaton next time. **Why:** It made 2 of the 4 knockouts against Player A (Gigaton Hammer on turn 2, Gigaton Hammer on turn 4).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-hard-transform-4-protect

Source: anonymized public game, residual_knockout, tailwind, transform. Question: Which uses of Protect mattered most in this game?

Facts: 18, problems none, unread none. Shown: ['P6', 'P7', 'P8', 'P10', 'L1', 'L4', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B focuses on Protect uses that prevented significant damage or knockouts, directly answering the question.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 15 turns.
>
> ### Key plays
> - **Turn 3:** Player B's Hydreigon blocked Player A's Volcarona's Struggle Bug. **Why:** The engine projected 47.3-56.8% damage and no one-hit KO.
> - **Turn 3:** Player B's Hydreigon blocked Player A's Ditto's Drain Punch. **Why:** The engine projected 61.5-74.6% damage and no one-hit KO.
> - **Turn 14:** Player A's Gallade blocked Player B's Annihilape's Shadow Claw. **Why:** Gallade had 75% HP. The engine projected 132.4-157.2% damage (guaranteed OHKO), so the block avoided a possible knockout that turn.
>
> ### Lost actions
> - **Turn 3:** Player A's Ditto used Drain Punch into Player B's Hydreigon. **Why:** It was blocked by Protect.
> - **Turn 10:** Player A's Volcarona used Giga Drain into Player B's Hydreigon. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Annihilape next time. **Why:** It made 2 of the 4 knockouts against Player A (Rock Slide on turn 11, Shadow Claw on turn 15).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### bo1-hard-transform-5-speed

Source: anonymized public game, survived_on_1, tailwind, transform, trick_room. Question: How did speed control affect this game?

Facts: 19, problems none, unread none. Shown: ['P3', 'P4', 'P13', 'L1', 'L3', 'C1']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': 'Selection A focuses on speed control through blocking and avoiding knockouts, which directly relates to the question.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 7 turns.
>
> ### Key plays
> - **Turn 2:** Player B's Farigiraf used Hyper Voice: Player A's Whimsicott was knocked out from 1% HP; Player A's Garchomp lost 28% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 3:** Player B's Farigiraf blocked Player A's Clawitzer's Dark Pulse. **Why:** The engine projected 79-94.2% damage and no one-hit KO.
> - **Turn 4:** Player A's Garchomp used Dragon Claw: Player B's Snorlax was knocked out from 39% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 1 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 3:** Player A's Clawitzer used Dark Pulse into Player B's Farigiraf. **Why:** It was blocked by Protect.
> - **Turn 5:** Player A's Clawitzer used Dark Pulse into Player B's Farigiraf. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Clawitzer next time. **Why:** It made 2 of the 4 knockouts against Player B (Dark Pulse on turn 6, Dark Pulse on turn 7).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*
