# Coaching testbench: openai / gpt-4o-mini

- date: 2026-12-02
- commit: 9d6cbfd
- orchestrator: adk
- grader (judge and claim extractor): gpt-4o
- cases: 38

Deterministic columns come first; the judge scores are subjective (one grader-model call per answer).

## REFERENCE-REVIEW summary

30 answers, 0 errors, 4.0 s on average

Code-written reviews: 30. Answers in the wrong mode: 0.

- **Facts:** 596 facts, 3083 checks against the log, 0 problems, 0 facts the audit could not read. It audits every fact in the catalog, shown or not.
- **Model replies:** 30/30 valid on the first call, 0 fallbacks, 0 answers where the model said no fact fits, 0 unknown ids, 10 over a section limit.
- **Needs met:** 76/82 by the model's choice, 76/82 in the answer. Missed in the answer: {'key_plays': 4, 'lost_actions': 2}.
- **No fact in the catalog for a need** (no selection can meet it): {'lost_actions': 7, 'turning_turn': 1}.
- **Advice for the right player:** 20/20.
- **Judge, real selection against a worse control:** preferred the real one in 22/30, the control in 8, and neither in 0. This tests the judge, not the advice.
- **Selection quality, model against no model (ADR-118):** of 30 reviews, the model's selection was better in 2, worse in 0, equal in 0, identical in 4, and 24 changed with the order.

| question | answers | needs met in the answer | facts shown (mean) |
|---|---|---|---|
| coach_loser | 10 | 20/20 | 5.6 |
| decisions | 10 | 27/33 | 6.8 |
| turning | 10 | 29/29 | 6.2 |

## REFERENCE-TEXT summary

| answers | errors | mean s | contradictions | damage claims correct | unsupported figures | warnings |
|---|---|---|---|---|---|---|
| 8 | 0 | 19.8 | 0 answers | 0/0 | 0 answers | 0 |

| case | s | sections | turning point | contradictions | claims | figures outside evidence | rejections | judge |
|---|---|---|---|---|---|---|---|---|
| ref-bo3-01-coach_series | 37.5 | - | - | 0 | 0/0 | 0 | 0 | - |
| ref-bo3-02-coach_series | 10.8 | - | - | 0 | 0/0 | 0 | 0 | - |
| ref-bo3-03-coach_series | 13.0 | - | - | 0 | 0/0 | 0 | 0 | - |
| ref-bo3-04-coach_series | 24.8 | - | - | 0 | 0/0 | 0 | 0 | - |
| ref-bo3-20-coach_series | 6.1 | - | - | 0 | 0/0 | 0 | 0 | - |
| ref-bo3-21-coach_series | 19.9 | - | - | 0 | 0/0 | 0 | 0 | - |
| ref-bo3-22-coach_series | 30.4 | - | - | 0 | 0/0 | 0 | 0 | - |
| ref-bo3-23-coach_series | 15.5 | - | - | 0 | 0/0 | 0 | 0 | - |

## Answers

### ref-bo3-01-coach_series

Source: frozen reference case. Question: Coach both players after this series: what should each change in their leads, bring-four choices and move choices next time? Ground every recommendation in the games and say what the replays do not show.

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

> ### Result
> Player A won the series (Player A vs Player B: 2-0).
> - **Game 1:** Player A won. Leads: Player A Tyranitar and Excadrill; Player B Gallade and Tinkaton. Brought: Player A Tyranitar, Excadrill, Floette-Eternal, Basculegion; Player B Gallade, Tinkaton, Gengar, Umbreon.
> - **Game 2:** Player A won. Leads: Player A Talonflame and Floette-Eternal; Player B Gallade and Staraptor. Brought: Player A Talonflame, Floette-Eternal, Basculegion, Meowscarada; Player B Gallade, Staraptor, Tinkaton, Umbreon.
>
> ### Key plays
> - **Game 1, turn 1:** Player A's Excadrill used Earthquake: Player A's Tyranitar (its own partner) blocked it; Player B's Gallade lost 89% HP; Player B's Tinkaton was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Game 1, turn 3:** Player A's Basculegion used Wave Crash: Player B's Umbreon was knocked out from 16% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 1 and Player B had lost 4 Pokemon.
> - **Game 2, turn 2:** Player B's Staraptor used Brave Bird: Player A's Talonflame was knocked out from 70% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Game 1, turn 1:** Player B's Tinkaton used Fake Out into Player A's Tyranitar. **Why:** It was blocked by Protect.
> - **Game 1, turn 2:** Player B's Gallade used Sacred Sword into Player A's Basculegion. **Why:** It had no effect because of an immunity.
>
> ### What Player A and Player B could change
> - **Whole series:** Plan for Player A's Floette-Eternal next time. **Why:** Across the series it made 2 of the 8 knockouts against Player B (game 2: Dazzling Gleam on turn 1, game 2: Moonblast on turn 3).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*
>
> **Verified teamsheet and spread findings**
>
> - **Floette-Eternal (Player A)**: Floette-Mega ability: Fairy Aura; SPA compatible native points: 20-32 (initial 0-32; 60.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 16: Psychic by Floette-Eternal into Gengar, 100% -> 5%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Talonflame (Player A)**: ATK compatible native points: 10-32 (initial 0-32; 30.3% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 16: Flare Blitz by Talonflame into Tinkaton, 100% -> 13%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Tyranitar (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Excadrill (Player A)**: ATK compatible native points: 7-32 (initial 0-32; 21.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 7: Earthquake by Excadrill into Gallade, 100% -> 11%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Basculegion (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Meowscarada (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Gengar (Player B)**: Gengar-Mega ability: Shadow Tag; HP compatible native points: 0-9 (initial 0-32; 69.7% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 16: Psychic by Floette-Eternal into Gengar, 100% -> 5%; SPD compatible native points: 0-8 (initial 0-32; 72.7% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 16: Psychic by Floette-Eternal into Gengar, 100% -> 5%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Gallade (Player B)**: HP compatible native points: 0-21 (initial 0-32; 33.3% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 7: Earthquake by Excadrill into Gallade, 100% -> 11%; DEF compatible native points: 0-13 (initial 0-32; 57.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 7: Earthquake by Excadrill into Gallade, 100% -> 11%; SPD compatible native points: 0-31 (initial 0-32; 3.0% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 10: Dazzling Gleam by Floette-Eternal into Gallade, 100% -> 0%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Staraptor (Player B)**: Staraptor-Mega ability: Contrary; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Volcarona (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Umbreon (Player B)**: HP compatible native points: 2-32 (initial 0-32; 6.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 20: Moonblast by Floette-Eternal into Umbreon, 100% -> 16%; game 2 event 28: Wave Crash by Basculegion into Umbreon, 100% -> 12%; SPD compatible native points: 0-26 (initial 0-32; 18.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 20: Moonblast by Floette-Eternal into Umbreon, 100% -> 16%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Tinkaton (Player B)**: HP compatible native points: 0-28 (initial 0-32; 12.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 16: Flare Blitz by Talonflame into Tinkaton, 100% -> 13%; DEF compatible native points: 0-19 (initial 0-32; 39.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 16: Flare Blitz by Talonflame into Tinkaton, 100% -> 13%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> IVs are fixed at 31. Bounds describe native Champions stat points, not legacy EVs.
>
> Independent attribute endpoints do not form one complete legal spread.
>
> This checkpoint has 14 eligible damage observations; 1 observations carry modeling limitations.
>
> The joint search remains incomplete; compatible bounds do not prove a unique original spread.

### ref-bo3-02-coach_series

Source: frozen reference case. Question: Coach both players after this series: what should each change in their leads, bring-four choices and move choices next time? Ground every recommendation in the games and say what the replays do not show.

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

> ### Result
> Player A won the series (Player A vs Player B: 2-0).
> - **Game 1:** Player A won. Leads: Player A Basculegion and Raichu; Player B Rotom-Wash and Oranguru. Brought: Player A Basculegion, Raichu, Whimsicott, Archaludon; Player B Rotom-Wash, Oranguru, Tyranitar, Mawile.
> - **Game 2:** Player A won. Leads: Player A Raichu and Basculegion; Player B Rotom-Wash and Oranguru. Brought: Player A Raichu, Basculegion, Archaludon, Whimsicott; Player B Rotom-Wash, Oranguru, Mawile, Tyranitar.
>
> ### Key plays
> - **Game 1, turn 2:** Player A's Raichu used Thunderbolt: Player B's Rotom-Wash was knocked out from 51% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Game 1, turn 4:** Player A's Raichu used Focus Blast: Player B's Tyranitar was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 0 and Player B had lost 2 Pokemon.
> - **Game 1, turn 9:** Player A's Basculegion used Wave Crash: Player B's Oranguru was knocked out from 42% HP. **Why:** It was a knockout. By the end of turn 9, Player A had lost 0 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Game 2, turn 2:** Player A's Raichu used Thunderbolt into Player B's Mawile. **Why:** It was blocked by Protect.
> - **Game 2, turn 4:** Player B's Oranguru used Instruct. **Why:** The move failed.
>
> ### What Player A and Player B could change
> - **Whole series:** Plan for Player A's Raichu next time. **Why:** Across the series it made 4 of the 8 knockouts against Player B (game 1: Thunderbolt on turn 2, game 1: Focus Blast on turn 4, game 2: Thunderbolt on turn 3, game 2: Focus Blast on turn 4).
> - **Game 2, turn 4:** Option for Player A's Basculegion, which used Aqua Jet: Switching Basculegion out to Whimsicott would have taken at most 41.6% (the strongest confirmed hit of either opponent: Tyranitar's Knock Off), keeping more than half of its HP, instead of risking a KO on Basculegion. **Why:** Player B's Tyranitar knocked it out with Knock Off later that turn.
> - **Game 2, turn 8:** Speed control option for Player B's Oranguru: Trick Room (confirmed in Oranguru's moveset this game) flips the speed order: Oranguru would move before Whimsicott on the following turns (80 vs 184 effective Speed). **Why:** By the engine's numbers, Whimsicott moved first and could knock out Oranguru.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*
>
> **Verified teamsheet and spread findings**
>
> - **Whimsicott (Player A)**: SPA compatible native points: 26-32 (initial 0-32; 78.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 31: Moonblast by Whimsicott into Mawile, 100% -> 58%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Archaludon (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Basculegion (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Raichu (Player A)**: DEF compatible native points: 0-19 (initial 0-32; 39.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 27: High Horsepower by Tyranitar into Raichu, 94% -> 25%; SPA compatible native points: 16-32 (initial 0-32; 48.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 5: Thunderbolt by Raichu into Rotom-Wash, 100% -> 51%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Staraptor (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Charizard (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Oranguru (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Mawile (Player B)**: Mawile-Mega ability: Huge Power; HP compatible native points: 0-0 (initial 0-32; 97.0% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 31: Moonblast by Whimsicott into Mawile, 100% -> 58%; game 2 event 9: Thunderbolt by Raichu into Mawile, 100% -> 20%; SPD compatible native points: 0-4 (initial 0-32; 84.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 31: Moonblast by Whimsicott into Mawile, 100% -> 58%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Sinistcha (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Tyranitar (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Skeledirge (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Rotom-Wash (Player B)**: HP compatible native points: 0-18 (initial 0-32; 42.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 5: Thunderbolt by Raichu into Rotom-Wash, 100% -> 51%; SPD compatible native points: 0-17 (initial 0-32; 45.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 5: Thunderbolt by Raichu into Rotom-Wash, 100% -> 51%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> IVs are fixed at 31. Bounds describe native Champions stat points, not legacy EVs.
>
> Independent attribute endpoints do not form one complete legal spread.
>
> This checkpoint has 7 eligible damage observations; 27 observations carry modeling limitations.
>
> The joint search remains incomplete; compatible bounds do not prove a unique original spread.

### ref-bo3-03-coach_series

Source: frozen reference case. Question: Coach both players after this series: what should each change in their leads, bring-four choices and move choices next time? Ground every recommendation in the games and say what the replays do not show.

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

> ### Result
> Player A won the series (Player A vs Player B: 2-1).
> - **Game 1:** Player B won. Leads: Player A Klefki and Gliscor; Player B Sableye and Aerodactyl. Brought: Player A Klefki, Gliscor, Ditto, Clefable; Player B Sableye, Aerodactyl, Tauros-Paldea-Blaze, Garchomp.
> - **Game 2:** Player A won. Leads: Player A Gliscor and Klefki; Player B Sableye and Tauros-Paldea-Blaze. Brought: Player A Gliscor, Klefki, Kingambit, Clefable; Player B Sableye, Tauros-Paldea-Blaze, Abomasnow, Aerodactyl.
> - **Game 3:** Player A won. Leads: Player A Gliscor and Klefki; Player B Aerodactyl and Garchomp. Brought: Player A Gliscor, Klefki, Clefable, Kingambit; Player B Aerodactyl, Garchomp, Garbodor, Tauros-Paldea-Blaze.
>
> ### Key plays
> - **Game 1, turn 5:** Player B's Tauros-Paldea-Blaze used Flare Blitz: Player A's Gliscor was knocked out from 51% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 2 and Player B had lost 1 Pokemon.
> - **Game 2, turn 1:** Player B's Tauros-Paldea-Blaze used Flare Blitz: Player A's Klefki lost 99% HP. **Why:** One action took 99% of an opponent's HP.
> - **Game 3, turn 6:** Player A's Gliscor used High Horsepower: Player B's Tauros-Paldea-Blaze was knocked out from 55% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 2 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Game 1, turn 4:** Player A's Ditto used Dual Wingbeat into Player B's Sableye. **Why:** The move missed. A miss is chance and does not make the choice wrong.
> - **Game 1, turn 7:** Player B's Garchomp used Liquidation into Player A's Ditto. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Whole series:** Plan for Player B's Tauros-Paldea-Blaze next time. **Why:** Across the series it made 2 of the 8 knockouts against Player A (game 1: Flare Blitz on turn 5, game 1: Flare Blitz on turn 6).
> - **Whole series:** Plan for Player A's Gliscor next time. **Why:** Across the series it made 6 of the 11 knockouts against Player B (game 1: Rock Slide on turn 4, game 2: High Horsepower on turn 1, game 3: Rock Slide on turn 4, game 3: Rock Slide on turn 5, game 3: High Horsepower on turn 6, game 3: Ice Fang on turn 7).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*
>
> **Verified teamsheet and spread findings**
>
> - **Clefable (Player A)**: DEF compatible native points: 0-30 (initial 0-32; 6.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 14: Fire Fang by Aerodactyl into Clefable, 100% -> 78%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Gliscor (Player A)**: ATK compatible native points: 3-32 (initial 0-32; 9.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 18: Foul Play by Sableye into Gliscor, 100% -> 51%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Klefki (Player A)**: HP compatible native points: 20-32 (initial 0-32; 60.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 7: Stomping Tantrum by Garchomp into Klefki, 100% -> 51%; game 3 event 8: Fire Fang by Aerodactyl into Klefki, 51% -> 34%; ATK compatible native points: 0-27 (initial 0-32; 15.2% fewer possibilities); DEF compatible native points: 19-32 (initial 0-32; 57.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 9: Fire Fang by Aerodactyl into Klefki, 100% -> 35%; SPA compatible native points: 0-27 (initial 0-32; 15.2% fewer possibilities); SPD compatible native points: 0-27 (initial 0-32; 15.2% fewer possibilities); SPE compatible native points: 0-27 (initial 0-32; 15.2% fewer possibilities); some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Kingambit (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Torterra (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Ditto (Player A)**: Aerodactyl-Mega ability: Tough Claws; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Tauros-Paldea-Blaze (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Sableye (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Aerodactyl (Player B)**: Aerodactyl-Mega ability: Tough Claws; ATK compatible native points: 0-17 (initial 0-32; 45.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 9: Fire Fang by Aerodactyl into Klefki, 100% -> 35%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Garbodor (Player B)**: DEF compatible native points: 0-25 (initial 0-32; 21.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 15: Ice Fang by Gliscor into Garbodor, 100% -> 77%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Abomasnow (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Garchomp (Player B)**: HP compatible native points: 2-29 (initial 0-32; 15.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 9: Ice Fang by Gliscor into Garchomp, 100% -> 37%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> IVs are fixed at 31. Bounds describe native Champions stat points, not legacy EVs.
>
> Independent attribute endpoints do not form one complete legal spread.
>
> This checkpoint has 14 eligible damage observations; 38 observations carry modeling limitations.
>
> The joint search remains incomplete; compatible bounds do not prove a unique original spread.

### ref-bo3-04-coach_series

Source: frozen reference case. Question: Coach both players after this series: what should each change in their leads, bring-four choices and move choices next time? Ground every recommendation in the games and say what the replays do not show.

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

> ### Result
> Player B won the series (Player A vs Player B: 1-2).
> - **Game 1:** Player A won. Leads: Player A Staraptor and Whimsicott; Player B Swampert and Pelipper. Brought: Player A Staraptor, Whimsicott, Sylveon; Player B Swampert, Pelipper, Sinistcha-Masterpiece, Archaludon.
> - **Game 2:** Player B won. Leads: Player A Staraptor and Whimsicott; Player B Swampert and Pelipper. Brought: Player A Staraptor, Whimsicott, Kingambit, Sylveon; Player B Swampert, Pelipper, Sinistcha-Masterpiece, Archaludon.
> - **Game 3:** Player B won. Leads: Player A Basculegion and Sylveon; Player B Swampert and Pelipper. Brought: Player A Basculegion, Sylveon, Whimsicott, Staraptor; Player B Swampert, Pelipper, Archaludon.
>
> ### Key plays
> - **Game 1, turn 3:** Player A's Sylveon used Hyper Beam: Player B's Pelipper was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Game 1, turn 9:** Player A's Sylveon used Hyper Beam: Player B's Sinistcha-Masterpiece was knocked out from 62% HP. **Why:** It was a knockout. By the end of turn 9, Player A had lost 1 and Player B had lost 4 Pokemon.
> - **Game 2, turn 6:** Player B's Archaludon used Electro Shot: Player A's Kingambit was knocked out from 58% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 2 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Game 1, turn 1:** Player B's Swampert used Liquidation into Player A's Staraptor. **Why:** It was blocked by Protect.
> - **Game 2, turn 5:** Player A's Kingambit used Kowtow Cleave into Player B's Swampert. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Whole series:** Plan for Player B's Archaludon next time. **Why:** Across the series it made 4 of the 9 knockouts against Player A (game 2: Electro Shot on turn 6, game 2: Flash Cannon on turn 8, game 3: Electro Shot on turn 3, game 3: Electro Shot on turn 4).
> - **Whole series:** Plan for Player A's Sylveon next time. **Why:** Across the series it made 4 of the 6 knockouts against Player B (game 1: Hyper Beam on turn 3, game 1: Hyper Beam on turn 6, game 1: Hyper Beam on turn 9, game 2: Hyper Voice on turn 5).
> - **Game 1, turn 5:** Player B's Archaludon could have aimed Flash Cannon at Player A's Whimsicott. **Why:** The engine projected 102.2-122.6% damage. The target had 100% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*
>
> **Verified teamsheet and spread findings**
>
> - **Staraptor (Player A)**: Staraptor-Mega ability: Contrary; HP compatible native points: 0-6 (initial 0-32; 78.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 23: Liquidation by Swampert into Staraptor, 100% -> 66%; ATK compatible native points: 16-32 (initial 0-32; 48.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 20: Close Combat by Staraptor into Swampert, 100% -> 6%; DEF compatible native points: 0-5 (initial 0-32; 81.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 23: Liquidation by Swampert into Staraptor, 100% -> 66%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Steelix (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Sylveon (Player A)**: ATK compatible native points: 0-16 (initial 0-32; 48.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 59: Quick Attack by Sylveon into Sinistcha-Masterpiece, 100% -> 89%; SPA compatible native points: 10-32 (initial 0-32; 30.3% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 52: Hyper Voice by Sylveon into Archaludon, 100% -> 28%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Basculegion (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Kingambit (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Whimsicott (Player A)**: HP compatible native points: 0-19 (initial 0-32; 39.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 13: Ice Punch by Swampert into Whimsicott, 100% -> 37%; DEF compatible native points: 0-17 (initial 0-32; 45.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 13: Ice Punch by Swampert into Whimsicott, 100% -> 37%; SPA compatible native points: 17-32 (initial 0-32; 51.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 39: Moonblast by Whimsicott into Archaludon, 100% -> 47%; SPD compatible native points: 0-29 (initial 0-32; 9.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 44: Matcha Gotcha by Sinistcha-Masterpiece into Whimsicott, 100% -> 68%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Swampert (Player B)**: Swampert-Mega ability: Swift Swim; HP compatible native points: 0-15 (initial 0-32; 51.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 20: Close Combat by Staraptor into Swampert, 100% -> 6%; ATK compatible native points: 24-32 (initial 0-32; 72.7% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 23: Liquidation by Swampert into Staraptor, 100% -> 66%; DEF compatible native points: 0-12 (initial 0-32; 60.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 20: Close Combat by Staraptor into Swampert, 100% -> 6%; SPD compatible native points: 0-24 (initial 0-32; 24.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 52: Hyper Voice by Sylveon into Swampert, 64% -> 20%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Pelipper (Player B)**: HP compatible native points: 15-32 (initial 0-32; 45.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 20: Close Combat by Staraptor into Swampert, 100% -> 6%; game 2 event 33: Kowtow Cleave by Kingambit into Pelipper, 100% -> 44%; game 3 event 33: Close Combat by Staraptor into Pelipper, 100% -> 64%; DEF compatible native points: 14-32 (initial 0-32; 42.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 20: Close Combat by Staraptor into Swampert, 100% -> 6%; game 3 event 33: Close Combat by Staraptor into Pelipper, 100% -> 64%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Sinistcha-Masterpiece (Player B)**: HP compatible native points: 1-32 (initial 0-32; 3.0% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 27: Moonblast by Whimsicott into Sinistcha-Masterpiece, 100% -> 57%; game 1 event 45: Moonblast by Whimsicott into Sinistcha-Masterpiece, 80% -> 38%; game 2 event 59: Quick Attack by Sylveon into Sinistcha-Masterpiece, 100% -> 89%; DEF compatible native points: 6-32 (initial 0-32; 18.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 59: Quick Attack by Sylveon into Sinistcha-Masterpiece, 100% -> 89%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Archaludon (Player B)**: HP compatible native points: 0-21 (initial 0-32; 33.3% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 39: Moonblast by Whimsicott into Archaludon, 100% -> 47%; game 2 event 52: Hyper Voice by Sylveon into Archaludon, 100% -> 28%; SPD compatible native points: 0-11 (initial 0-32; 63.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 39: Moonblast by Whimsicott into Archaludon, 100% -> 47%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Maushold-Four (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Mawile (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> IVs are fixed at 31. Bounds describe native Champions stat points, not legacy EVs.
>
> Independent attribute endpoints do not form one complete legal spread.
>
> This checkpoint has 35 eligible damage observations; 3 observations carry modeling limitations.
>
> The joint search remains incomplete; compatible bounds do not prove a unique original spread.

### ref-bo1-05-turning

Source: frozen reference case. Question: What was the turning point of this game and what should the loser have done differently?

Facts: 15, problems none, unread none. Shown: ['P1', 'P2', 'P5', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A identifies the turning point and suggests what the loser could have done differently.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 3 Pokemon. The game lasted 6 turns.
>
> ### Turning point
> **Turn 1.** After turn 1 Player B led 4 Pokemon to 4 (364% against 236% total HP); no earlier turn held a clear lead, so this moved it the most. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 1:** Player B's Typhlosion-Hisui used Eruption: Player A's Kangaskhan lost 65% HP; Player A's Kleavor lost 99% HP. **Why:** One action took 99% of an opponent's HP.
> - **Turn 2:** Player B's Typhlosion-Hisui used Eruption: Player A's Kangaskhan was knocked out from 35% HP; Player A's Kleavor was knocked out from 1% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 2 and Player B had lost 0 Pokemon.
> - **Turn 4:** Player A's Garchomp used Earthquake: Player B's Typhlosion-Hisui was knocked out from 100% HP; Player B's Farigiraf was knocked out from 64% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 3 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player B's Farigiraf used Hyper Voice. **Why:** The move failed.
> - **Turn 5:** Player B's Kangaskhan used Fake Out into Player A's Garchomp. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Typhlosion-Hisui next time. **Why:** It made 3 of the 4 knockouts against Player A (Eruption on turn 2, Eruption on turn 4).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### ref-bo1-06-coach_loser

Source: frozen reference case. Question: Coach the losing player: what should they change in their leads, their moves and their use of Protect and speed control to win this matchup next time? Ground every recommendation in this game.

Facts: 14, problems none, unread none. Shown: ['P1', 'P2', 'P6', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': 'Selection A provides specific insights into the use of Protect and move effectiveness, which are crucial for improving strategy.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 3 Pokemon. The game lasted 7 turns.
>
> ### Leads
> Player A led Heliolisk and Ninetales-Alola; Player B led Klefki and Meowscarada. By the end of turn 1, Player A had lost 1 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 2:** Player A's Ninetales-Alola used Ice Beam: Player B's Meowscarada lost 99% HP. **Why:** One action took 99% of an opponent's HP.
> - **Turn 5:** Player A's Garchomp used Outrage: Player B's Garchomp was knocked out from 88% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 2 and Player B had lost 2 Pokemon.
> - **Turn 7:** Player A's Garchomp used Outrage: Player B's Charizard was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 4 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player A's Garchomp used Stomping Tantrum into Player B's Klefki. **Why:** It had no effect because of an immunity.
> - **Turn 6:** Player A's Garchomp used Outrage into Player B's Charizard. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Klefki next time. **Why:** It made 3 of the 4 knockouts against Player A (Dazzling Gleam on turn 4, Dazzling Gleam on turn 6, Dazzling Gleam on turn 7).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### ref-bo1-07-decisions

Source: frozen reference case. Question: Which decisions by each player were the best and the worst, and why? Include targeting and Protect choices.

Facts: 25, problems none, unread none. Shown: ['P1', 'P2', 'P4', 'L1', 'L2', 'C1', 'C2', 'C3']. Needs missed: ['key_plays_by_p1']. Selection judge: {'preferred': 'real', 'reason': "Selection A provides specific examples of both good and bad decisions, including missed opportunities and successful knockouts, which are directly relevant to the player's question about the best and "}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 10 turns.
>
> ### Key plays
> - **Turn 3:** Player B's Snorlax used Heavy Slam: Player A's Sylveon was knocked out from 71% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 5:** Player B's Kingambit used Low Kick: Player A's Kingambit was knocked out from 38% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 2 and Player B had lost 1 Pokemon.
> - **Turn 10:** Player B's Kingambit used Sucker Punch: Player A's Scovillain was knocked out from 15% HP. **Why:** It was a knockout. By the end of turn 10, Player A had lost 4 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Snorlax used Heavy Slam into Player A's Sylveon. **Why:** It was blocked by Protect.
> - **Turn 6:** Player A's Scovillain used Seed Bomb into Player B's Camerupt. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Turn 2:** Speed control option for Player B's Farigiraf: Trick Room (confirmed in Farigiraf's moveset this game) flips the speed order: Farigiraf would move before Kingambit on the following turns (80 vs 71 effective Speed). **Why:** By the engine's numbers, Kingambit moved first and could knock out Farigiraf.
> - **Turn 3:** Option for Player A's Sylveon, which used Quick Attack: Protect (confirmed in Sylveon's moveset this game) would have blocked Snorlax's Heavy Slam (82%-96.6%, enough to KO from 71% HP). **Why:** Player B's Snorlax knocked it out with Heavy Slam later that turn.
> - **Turn 3:** Player A's Kingambit could have aimed Low Kick at Player B's Snorlax. **Why:** The engine projected 71.2-83.9% damage. The target had 6% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### ref-bo1-08-turning

Source: frozen reference case. Question: What was the turning point of this game and what should the loser have done differently?

Facts: 15, problems none, unread none. Shown: ['P1', 'P10', 'L1', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B identifies the turning point and suggests a specific alternative action for the loser.'}.

> ### Result
> Player A won. At the end, Player A had lost 3 and Player B had lost 4 Pokemon. The game lasted 8 turns.
>
> ### Turning point
> **Turn 5.** After turn 5 Player A led 3 Pokemon to 1 (171% against 90% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 5:** Player A's Vanilluxe used Blizzard: Player B's Sableye was knocked out from 40% HP; Player B's Diggersby was knocked out from 58% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 1 and Player B had lost 3 Pokemon.
> - **Turn 5:** Player B's Diggersby used Earthquake: Player B's Sableye (its own partner) lost 60% HP; Player A's Blastoise lost 15% HP; Player A's Vanilluxe lost 44% HP. **Why:** One action took 44% of an opponent's HP.
>
> ### Lost actions
> - **Turn 2:** Player A's Sableye used Encore into Player B's Sableye. **Why:** It had no effect because of an immunity.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Blastoise next time. **Why:** It made 2 of the 4 knockouts against Player B (Aqua Jet on turn 4, Aqua Jet on turn 8).
> - **Turn 5:** Option for Player B's Diggersby, which used Earthquake: Switching Diggersby out to Meowstic-F would have taken at most 44.8% (the strongest confirmed hit of either opponent: Vanilluxe's Blizzard), keeping more than half of its HP, instead of risking a KO on Diggersby. **Why:** Player A's Vanilluxe knocked it out with Blizzard later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### ref-bo1-09-coach_loser

Source: frozen reference case. Question: Coach the losing player: what should they change in their leads, their moves and their use of Protect and speed control to win this matchup next time? Ground every recommendation in this game.

Facts: 25, problems none, unread none. Shown: ['P1', 'L2', 'L3', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B provides specific recommendations for Player A's use of Protect and highlights key moments where Player A's moves were blocked, offering actionable insights for improvement."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 13 turns.
>
> ### Leads
> Player A led Klefki and Swampert; Player B led Annihilape and Klefki. By the end of turn 1, Player A had lost 0 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 3:** Player A's Archaludon used Draco Meteor: Player B's Annihilape was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 0 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 5:** Player A's Swampert used Ice Punch into Player B's Dragonite. **Why:** It was blocked by Protect.
> - **Turn 8:** Player A's Swampert used Ice Punch into Player B's Dragonite. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Klefki next time. **Why:** It made 2 of the 4 knockouts against Player A (Foul Play on turn 8, Foul Play on turn 12).
> - **Turn 8:** Option for Player A's Swampert, which used Ice Punch: Protect (confirmed in Swampert's moveset this game) would have blocked Klefki's Foul Play (17.9%-20.8%, enough to KO from 17% HP). **Why:** Player B's Klefki knocked it out with Foul Play later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### ref-bo1-10-decisions

Source: frozen reference case. Question: Which decisions by each player were the best and the worst, and why? Include targeting and Protect choices.

Facts: 15, problems none, unread none. Shown: ['P2', 'P3', 'P4', 'L1', 'L2', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B provides a clearer analysis of the best and worst decisions, including targeting and Protect choices, with specific outcomes and reasoning.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 7 turns.
>
> ### Key plays
> - **Turn 2:** Player A's Gardevoir used Dazzling Gleam: Player B's Floette-Eternal lost 35% HP; Player B's Aerodactyl was knocked out from 31% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 3:** Player B's Floette-Eternal used Dazzling Gleam: Player A's Aerodactyl was knocked out from 34% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 2 and Player B had lost 1 Pokemon.
> - **Turn 7:** Player B's Floette-Eternal used Moonblast: Player A's Incineroar was knocked out from 14% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 4 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player B's Aerodactyl used Dual Wingbeat into Player A's Gardevoir. **Why:** The move missed. A miss is chance and does not make the choice wrong.
> - **Turn 6:** Player B's Annihilape used Drain Punch into Player A's Incineroar. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Whole game:** Plan for Player B's Floette-Eternal next time. **Why:** It made 2 of the 4 knockouts against Player A (Dazzling Gleam on turn 3, Moonblast on turn 7).
> - **Turn 1:** Instead of Dazzling Gleam, Player B's Floette-Eternal could have used Moonblast into Player A's Aerodactyl. **Why:** The engine projected 107.6-128% damage. The target had 100% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### ref-bo1-11-turning

Source: frozen reference case. Question: What was the turning point of this game and what should the loser have done differently?

Facts: 14, problems none, unread none. Shown: ['P4', 'P8', 'L2', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B identifies the turning point and suggests a specific alternative action for the loser.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 3 Pokemon. The game lasted 7 turns.
>
> ### Turning point
> **Turn 5.** After turn 5 Player B led 2 Pokemon to 1 (156% against 100% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 5:** Player B's Talonflame used Flare Blitz: Player A's Froslass was knocked out from 72% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 3 and Player B had lost 2 Pokemon.
> - **Turn 5:** Player B's Froslass blocked Player A's Kingambit's Kowtow Cleave. **Why:** Froslass had 100% HP. The engine projected 85.9-102.4% damage (12.5% chance to OHKO), so the block avoided a possible knockout that turn.
>
> ### Lost actions
> - **Turn 5:** Player A's Kingambit used Kowtow Cleave into Player B's Froslass. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Talonflame next time. **Why:** It made 2 of the 4 knockouts against Player A (Flare Blitz on turn 5, Flare Blitz on turn 7).
> - **Turn 5:** Player A's Kingambit could have aimed Kowtow Cleave at Player B's Talonflame. **Why:** The engine projected 70.3-83.2% damage. The target had 56% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### ref-bo1-12-coach_loser

Source: frozen reference case. Question: Coach the losing player: what should they change in their leads, their moves and their use of Protect and speed control to win this matchup next time? Ground every recommendation in this game.

Facts: 20, problems none, unread none. Shown: ['P1', 'P17', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides specific recommendations on leads, moves, and speed control relevant to the player's question."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 3 Pokemon. The game lasted 10 turns.
>
> ### Leads
> Player A led Dragonite and Typhlosion-Hisui; Player B led Farigiraf and Garchomp. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 1:** Player A's Dragonite used Ice Spinner: Player B's Garchomp was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 1:** Player B's Farigiraf set up Trick Room for turns 1-5. **Why:** The log shows the turns it was up. Under Trick Room, slower Pokemon move first within the same priority.
>
> ### Lost actions
> - **Turn 7:** Player A's Milotic used Scald into Player B's Torkoal. **Why:** It was blocked by Protect.
> - **Turn 9:** Player A's Milotic used Hypnosis into Player B's Venusaur. **Why:** The move missed. A miss is chance and does not make the choice wrong.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Farigiraf next time. **Why:** It made 2 of the 4 knockouts against Player A (High Horsepower on turn 2, Psychic on turn 4).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### ref-bo1-13-decisions

Source: frozen reference case. Question: Which decisions by each player were the best and the worst, and why? Include targeting and Protect choices.

Facts: 10, problems none, unread none. Shown: ['P1', 'P2', 'P6', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': 'Selection B provides more context on strategic decisions like Tailwind setup and effective use of Protect, which are crucial for understanding the best and worst decisions.'}.

> ### Result
> Player A won. At the end, Player A had lost 1 and Player B had lost 4 Pokemon. The game lasted 9 turns.
>
> ### Key plays
> - **Turn 5:** Player A's Archaludon used Electro Shot: Player B's Toxapex was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 6:** Player B's Charizard used Heat Wave: Player A's Sableye lost 53% HP; Player A's Archaludon lost 44% HP. **Why:** One action took 53% of an opponent's HP.
> - **Turn 8:** Player A's Archaludon used Draco Meteor: Player B's Charizard was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 1 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 4:** Player A's Archaludon used Electro Shot into Player B's Toxapex. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Whole game:** Plan for Player A's Archaludon next time. **Why:** It made 3 of the 4 knockouts against Player B (Electro Shot on turn 5, Electro Shot on turn 7, Draco Meteor on turn 8).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### ref-bo1-14-turning

Source: frozen reference case. Question: What was the turning point of this game and what should the loser have done differently?

Facts: 25, problems none, unread none. Shown: ['P1', 'P2', 'P4', 'L1', 'L2', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B identifies the turning point and suggests a specific alternative action for the loser.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 3 Pokemon. The game lasted 10 turns.
>
> ### Turning point
> **Turn 10.** After turn 10 Player B led 1 Pokemon to 0 (22% against 0% total HP); no earlier turn held a clear lead, so this moved it the most. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 6:** Player A's Feraligatr used Ice Punch: Player B's Noivern was knocked out from 55% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 1 and Player B had lost 2 Pokemon.
> - **Turn 9:** Player B's Blastoise used Dragon Pulse: Player A's Venusaur was knocked out from 35% HP. **Why:** It was a knockout. By the end of turn 9, Player A had lost 3 and Player B had lost 3 Pokemon.
> - **Turn 10:** Player B's Blastoise used Dragon Pulse: Player A's Charizard was knocked out from 53% HP. **Why:** It was a knockout. By the end of turn 10, Player A had lost 4 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player A's Kangaskhan used Fake Out into Player B's Blastoise. **Why:** It was blocked by Protect.
> - **Turn 3:** Player B's Blaziken used Brave Bird into Player A's Venusaur. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Blastoise next time. **Why:** It made 3 of the 4 knockouts against Player A (Dragon Pulse on turn 8, Dragon Pulse on turn 9, Dragon Pulse on turn 10).
> - **Turn 1:** Instead of Fake Out, Player A's Kangaskhan could have used Double-Edge into Player B's Raichu. **Why:** The engine projected 105.8-125.5% damage. The target had 100% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### ref-bo1-15-coach_loser

Source: frozen reference case. Question: Coach the losing player: what should they change in their leads, their moves and their use of Protect and speed control to win this matchup next time? Ground every recommendation in this game.

Facts: 23, problems none, unread none. Shown: ['P1', 'L1', 'L3', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides specific recommendations for Player B's use of Trick Room and highlights the impact of Player A's Torkoal, which are crucial for improving strategy."}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 9 turns.
>
> ### Leads
> Player A led Mawile and Milotic; Player B led Diggersby and Spiritomb. By the end of turn 1, Player A had lost 0 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 6:** Player B's Diggersby used Earthquake: Player B's Chimecho (its own partner) blocked it; Player A's Torkoal blocked it; Player A's Mawile was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 2 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Spiritomb used Will-O-Wisp into Player A's Mawile. **Why:** The move missed. A miss is chance and does not make the choice wrong.
> - **Turn 7:** Player A's Vileplume used Weather Ball into Player B's Diggersby. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Torkoal next time. **Why:** It made 2 of the 4 knockouts against Player B (Heat Wave on turn 7, Earth Power on turn 8).
> - **Turn 8:** Speed control option for Player B's Chimecho: Trick Room (confirmed in Chimecho's moveset this game) flips the speed order: Chimecho would move before Torkoal on the following turns (76 vs 36 effective Speed). **Why:** By the engine's numbers, Torkoal moved first and could knock out Chimecho.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### ref-bo1-16-decisions

Source: frozen reference case. Question: Which decisions by each player were the best and the worst, and why? Include targeting and Protect choices.

Facts: 21, problems none, unread none. Shown: ['P1', 'P2', 'P5', 'L1', 'L3', 'C1']. Needs missed: ['key_plays_by_p1']. Selection judge: {'preferred': 'real', 'reason': "Selection A provides specific examples of both effective and ineffective decisions, including targeting and Protect choices, which directly address the player's question."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 8 turns.
>
> ### Key plays
> - **Turn 1:** Player B's Tinkaton used Gigaton Hammer: Player A's Mamoswine was knocked out from 47% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 5:** Player B's Stunfisk used Discharge: Player A's Meowstic was knocked out from 22% HP; Player A's Noivern lost 30% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 2 and Player B had lost 1 Pokemon.
> - **Turn 8:** Player B's Palafin used Wave Crash: Player A's Scizor was knocked out from 71% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 4 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player A's Scizor used Bullet Punch into Player B's Tinkaton. **Why:** It was blocked by Protect.
> - **Turn 6:** Player A's Noivern used Draco Meteor into Player B's Stunfisk. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Turn 6:** Instead of Rock Slide, Player B's Hippowdon could have used Stone Edge into Player A's Noivern. **Why:** The engine projected 84-100% damage. The target had 37% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### ref-bo1-17-turning

Source: frozen reference case. Question: What was the turning point of this game and what should the loser have done differently?

Facts: 19, problems none, unread none. Shown: ['P3', 'P4', 'P5', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': 'Selection B identifies the Trick Room setup as a turning point and suggests strategic adjustments.'}.

> ### Result
> Player A won. At the end, Player A had lost 3 and Player B had lost 4 Pokemon. The game lasted 13 turns.
>
> ### Turning point
> **Turn 13.** After turn 13 Player A led 1 Pokemon to 0 (58% against 0% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 4:** Player A's Glimmora used Energy Ball: Player B's Greninja was knocked out from 53% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 1 and Player B had lost 2 Pokemon.
> - **Turn 9:** Player B's Hatterene used Psychic: Player A's Primarina was knocked out from 43% HP. **Why:** It was a knockout. By the end of turn 9, Player A had lost 3 and Player B had lost 2 Pokemon.
> - **Turn 13:** Player A's Scrafty used Iron Head: Player B's Hatterene was knocked out from 34% HP. **Why:** It was a knockout. By the end of turn 13, Player A had lost 3 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 5:** Player A's Primarina used Life Dew. **Why:** The move failed.
> - **Turn 6:** Player B's Aromatisse used Moonblast into Player A's Scrafty. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Scrafty next time. **Why:** It made 2 of the 4 knockouts against Player B (Iron Head on turn 10, Iron Head on turn 13).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### ref-bo1-18-coach_loser

Source: frozen reference case. Question: Coach the losing player: what should they change in their leads, their moves and their use of Protect and speed control to win this matchup next time? Ground every recommendation in this game.

Facts: 17, problems none, unread none. Shown: ['P1', 'L1', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B provides specific insights into the effectiveness of Player A's leads and moves, highlighting key knockouts and the impact of Protect, which are crucial for Player B to adjust their strate"}.

> ### Result
> Player A won. At the end, Player A had lost 1 and Player B had lost 4 Pokemon. The game lasted 7 turns.
>
> ### Leads
> Player A led Arcanine-Hisui and Whimsicott; Player B led Oranguru and Primarina. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 1:** Player A's Arcanine-Hisui used Head Smash: Player B's Primarina was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player A's Whimsicott used Moonblast into Player B's Crabominable. **Why:** It was blocked by Protect.
> - **Turn 2:** Player B's Oranguru used Psychic into Player A's Arcanine-Hisui. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Arcanine-Hisui next time. **Why:** It made 2 of the 4 knockouts against Player B (Head Smash on turn 1, Flare Blitz on turn 4).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### ref-bo1-19-decisions

Source: frozen reference case. Question: Which decisions by each player were the best and the worst, and why? Include targeting and Protect choices.

Facts: 20, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L2', 'C1', 'C2', 'C3']. Needs missed: ['key_plays_by_p1']. Selection judge: {'preferred': 'real', 'reason': 'Selection A provides specific decisions and their impacts, including missed opportunities and alternative strategies, which are useful for improving.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 1 Pokemon. The game lasted 6 turns.
>
> ### Key plays
> - **Turn 3:** Player B's Kangaskhan used Double-Edge: Player A's Talonflame was knocked out from 77% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 2 and Player B had lost 1 Pokemon.
> - **Turn 3:** Player B's Wyrdeer used Psyshield Bash: Player A's Venusaur was knocked out from 9% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 2 and Player B had lost 1 Pokemon.
> - **Turn 5:** Player B's Swampert used Waterfall: Player A's Excadrill was knocked out from 90% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 3 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player B's Kangaskhan used Double-Edge into Player A's Venusaur. **Why:** It was blocked by Protect.
> - **Turn 3:** Player A's Venusaur used Protect. **Why:** The move failed.
>
> ### What Player A and Player B could change
> - **Turn 1:** Lead option for Player A: Tyranitar in place of Talonflame, against the same opposing leads. **Why:** On turn 1, Talonflame was in KO range from full HP. The strongest confirmed hit from either opposing lead would have done at most 33.9% to Tyranitar.
> - **Turn 3:** Option for Player A's Venusaur, which used Protect: Switching Venusaur out to Tyranitar would have taken at most 33.9% (the strongest confirmed hit of either opponent: Kangaskhan's Double-Edge), keeping more than half of its HP, instead of risking a KO on Venusaur. **Why:** Player B's Wyrdeer knocked it out with Psyshield Bash later that turn.
> - **Turn 3:** Option for Player A's Talonflame, which used Brave Bird: Switching Talonflame out to Tyranitar would have taken at most 33.9% (the strongest confirmed hit of either opponent: Kangaskhan's Double-Edge), keeping more than half of its HP, instead of risking a KO on Talonflame. **Why:** Player B's Kangaskhan knocked it out with Double-Edge later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### ref-bo3-20-coach_series

Source: frozen reference case. Question: Coach both players after this series: what should each change in their leads, bring-four choices and move choices next time? Ground every recommendation in the games and say what the replays do not show.

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

> ### Result
> Player B won the series (Player A vs Player B: 0-2).
> - **Game 1:** Player B won. Leads: Player A Sneasler and Whimsicott; Player B Salamence and Sneasler. Brought: Player A Sneasler, Whimsicott, Basculegion, Salamence; Player B Salamence, Sneasler, Basculegion.
> - **Game 2:** Player B won. Leads: Player A Sneasler and Whimsicott; Player B Salamence and Sneasler. Brought: Player A Sneasler, Whimsicott, Basculegion, Floette-Eternal; Player B Salamence, Sneasler, Basculegion, Rillaboom.
>
> ### Key plays
> - **Game 1, turn 1:** Player B's Salamence used Hyper Voice: Player A's Whimsicott blocked it; Player A's Sneasler was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Game 1, turn 2:** Player A's Basculegion used Last Respects: Player B's Sneasler was knocked out from 85% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Game 1, turn 6:** Player B's Salamence used Draco Meteor: Player A's Salamence was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 4 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Game 1, turn 1:** Player B's Sneasler used Fake Out into Player A's Whimsicott. **Why:** It was blocked by Protect.
> - **Game 1, turn 3:** Player B's Basculegion used Aqua Jet into Player A's Whimsicott. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Whole series:** Plan for Player A's Basculegion next time. **Why:** Across the series it made 2 of the 3 knockouts against Player B (game 1: Last Respects on turn 2, game 2: Wave Crash on turn 2).
> - **Game 1, turn 1:** Speed control option for Player A's Whimsicott: Tailwind (confirmed in Whimsicott's moveset this game) flips the speed order: Whimsicott would move before Salamence on the following turns (368 vs 189 effective Speed). **Why:** By the engine's numbers, Salamence moved first and could knock out Whimsicott.
> - **Game 1, turn 4:** Player A's Basculegion could have aimed Last Respects at Player B's Basculegion. **Why:** The engine projected 221.3-261.9% damage. The target had 1% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*
>
> **Verified teamsheet and spread findings**
>
> - **Floette-Eternal (Player A)**: Floette-Mega ability: Fairy Aura; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Salamence (Player A)**: Salamence-Mega ability: Aerilate; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Whimsicott (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Kingambit (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Basculegion (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Sneasler (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Salamence (Player B)**: Salamence-Mega ability: Aerilate; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Incineroar (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Rillaboom (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Basculegion (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Sneasler (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Floette-Eternal (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> IVs are fixed at 31. Bounds describe native Champions stat points, not legacy EVs.
>
> Independent attribute endpoints do not form one complete legal spread.
>
> This checkpoint has 0 eligible damage observations; 24 observations carry modeling limitations.
>
> The joint search remains incomplete; compatible bounds do not prove a unique original spread.

### ref-bo3-21-coach_series

Source: frozen reference case. Question: Coach both players after this series: what should each change in their leads, bring-four choices and move choices next time? Ground every recommendation in the games and say what the replays do not show.

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

> ### Result
> Player A won the series (Player A vs Player B: 2-0).
> - **Game 1:** Player A won. Leads: Player A Delphox and Sinistcha; Player B Raichu and Gholdengo. Brought: Player A Delphox, Sinistcha, Incineroar, Sneasler; Player B Raichu, Gholdengo, Arcanine-Hisui, Empoleon.
> - **Game 2:** Player A won. Leads: Player A Delphox and Sneasler; Player B Altaria and Rillaboom. Brought: Player A Delphox, Sneasler, Sinistcha, Incineroar; Player B Altaria, Rillaboom, Arcanine-Hisui, Empoleon.
>
> ### Key plays
> - **Game 1, turn 8:** Player A's Delphox used Psychic: Player B's Raichu was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Game 1, turn 9:** Player A's Sneasler used Close Combat: Player B's Empoleon was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 9, Player A had lost 1 and Player B had lost 2 Pokemon.
> - **Game 2, turn 10:** Player A's Delphox used Heat Wave: Player B's Rillaboom was knocked out from 100% HP; Player B's Empoleon was knocked out from 46% HP. **Why:** It was a knockout. By the end of turn 10, Player A had lost 3 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Game 1, turn 4:** Player B's Raichu used Zap Cannon into Player A's Delphox. **Why:** It was blocked by Protect.
> - **Game 1, turn 5:** Player A's Incineroar used Fake Out into Player B's Raichu. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Whole series:** Plan for Player B's Arcanine-Hisui next time. **Why:** Across the series it made 2 of the 5 knockouts against Player A (game 1: Head Smash on turn 8, game 2: Flare Blitz on turn 6).
> - **Whole series:** Plan for Player A's Delphox next time. **Why:** Across the series it made 5 of the 8 knockouts against Player B (game 1: Psychic on turn 8, game 2: Psychic on turn 6, game 2: Heat Wave on turn 8, game 2: Heat Wave on turn 10).
> - **Game 1, turn 3:** Speed control option for Player B's Raichu: Zap Cannon (confirmed in Raichu's moveset this game) flips the speed order: Raichu would move before Delphox on the following turns (190 vs 102 effective Speed). **Why:** By the engine's numbers, Delphox moved first and could knock out Raichu.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*
>
> **Verified teamsheet and spread findings**
>
> - **Delphox (Player A)**: Delphox-Mega ability: Levitate; HP compatible native points: 0-23 (initial 0-32; 27.3% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 35: Hyper Voice by Altaria into Delphox, 100% -> 80%; game 2 event 56: Draco Meteor by Altaria into Delphox, 100% -> 39%; SPD compatible native points: 0-24 (initial 0-32; 24.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 35: Hyper Voice by Altaria into Delphox, 100% -> 80%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Incineroar (Player A)**: HP compatible native points: 3-32 (initial 0-32; 9.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 17: High Horsepower by Rillaboom into Incineroar, 100% -> 71%; ATK compatible native points: 0-31 (initial 0-32; 3.0% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 25: Flare Blitz by Incineroar into Arcanine-Hisui, 100% -> 85%; game 2 event 34: Fake Out by Sneasler into Arcanine-Hisui, 97% -> 82%; DEF compatible native points: 10-32 (initial 0-32; 30.3% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 28: Flare Blitz by Arcanine-Hisui into Incineroar, 100% -> 87%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Sneasler (Player A)**: HP compatible native points: 0-16 (initial 0-32; 48.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 29: Flare Blitz by Arcanine-Hisui into Sneasler, 100% -> 1%; ATK compatible native points: 21-32 (initial 0-32; 63.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 34: Fake Out by Sneasler into Arcanine-Hisui, 97% -> 82%; DEF compatible native points: 0-8 (initial 0-32; 72.7% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 29: Flare Blitz by Arcanine-Hisui into Sneasler, 100% -> 1%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Sinistcha (Player A)**: HP compatible native points: 6-32 (initial 0-32; 18.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 40: Flare Blitz by Arcanine-Hisui into Sinistcha, 65% -> 13%; game 2 event 18: Hyper Voice by Altaria into Sinistcha, 100% -> 54%; game 2 event 29: Flare Blitz by Arcanine-Hisui into Sneasler, 100% -> 1%; DEF compatible native points: 10-32 (initial 0-32; 30.3% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 40: Flare Blitz by Arcanine-Hisui into Sinistcha, 65% -> 13%; game 2 event 29: Flare Blitz by Arcanine-Hisui into Sneasler, 100% -> 1%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Kingambit (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Floette-Eternal (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Empoleon (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Gholdengo (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Rillaboom (Player B)**: ATK compatible native points: 0-28 (initial 0-32; 12.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 17: High Horsepower by Rillaboom into Incineroar, 100% -> 71%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Raichu (Player B)**: Raichu-Mega-Y ability: No Guard; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Altaria (Player B)**: Altaria-Mega ability: Pixilate; SPA compatible native points: 10-32 (initial 0-32; 30.3% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 35: Hyper Voice by Altaria into Delphox, 100% -> 80%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Arcanine-Hisui (Player B)**: HP compatible native points: 0-6 (initial 0-32; 78.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 34: Fake Out by Sneasler into Arcanine-Hisui, 97% -> 82%; ATK compatible native points: 17-32 (initial 0-32; 51.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 29: Flare Blitz by Arcanine-Hisui into Sneasler, 100% -> 1%; DEF compatible native points: 0-6 (initial 0-32; 78.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 34: Fake Out by Sneasler into Arcanine-Hisui, 97% -> 82%; SPD compatible native points: 0-25 (initial 0-32; 21.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 21: Heat Wave by Delphox into Arcanine-Hisui, 100% -> 76%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> IVs are fixed at 31. Bounds describe native Champions stat points, not legacy EVs.
>
> Independent attribute endpoints do not form one complete legal spread.
>
> This checkpoint has 31 eligible damage observations; 0 observations carry modeling limitations.
>
> The joint search remains incomplete; compatible bounds do not prove a unique original spread.

### ref-bo3-22-coach_series

Source: frozen reference case. Question: Coach both players after this series: what should each change in their leads, bring-four choices and move choices next time? Ground every recommendation in the games and say what the replays do not show.

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

> ### Result
> Player A won the series (Player A vs Player B: 2-1).
> - **Game 1:** Player A won. Leads: Player A Raichu and Basculegion-F; Player B Charizard and Garchomp. Brought: Player A Raichu, Basculegion-F, Pelipper, Sneasler; Player B Charizard, Garchomp, Sylveon, Venusaur.
> - **Game 2:** Player B won. Leads: Player A Raichu and Basculegion-F; Player B Farigiraf and Incineroar. Brought: Player A Raichu, Basculegion-F, Pelipper, Sneasler; Player B Farigiraf, Incineroar, Sylveon, Charizard.
> - **Game 3:** Player A won. Leads: Player A Golisopod and Basculegion-F; Player B Farigiraf and Incineroar. Brought: Player A Golisopod, Basculegion-F, Pelipper, Archaludon; Player B Farigiraf, Incineroar, Sylveon, Garchomp.
>
> ### Key plays
> - **Game 1, turn 1:** Player A's Basculegion-F used Ice Beam: Player B's Garchomp was knocked out from 81% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Game 2, turn 4:** Player B's Farigiraf used Thunderbolt: Player A's Pelipper was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 3 and Player B had lost 0 Pokemon.
> - **Game 3, turn 5:** Player A's Archaludon used Draco Meteor: Player B's Garchomp was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 1 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Game 1, turn 4:** Player A's Sneasler used Poison Jab into Player B's Sylveon. **Why:** It was blocked by Protect.
> - **Game 1, turn 5:** Player B's Venusaur used Sleep Powder into Player A's Pelipper. **Why:** The move missed. A miss is chance and does not make the choice wrong.
>
> ### What Player A and Player B could change
> - **Whole series:** Plan for Player B's Sylveon next time. **Why:** Across the series it made 3 of the 6 knockouts against Player A (game 1: Hyper Voice on turn 3, game 2: Moonblast on turn 4, game 3: Moonblast on turn 3).
> - **Whole series:** Plan for Player A's Sneasler next time. **Why:** Across the series it made 4 of the 10 knockouts against Player B (game 1: Poison Jab on turn 6, game 1: Poison Jab on turn 7, game 2: Poison Jab on turn 6, game 2: Poison Jab on turn 8).
> - **Game 3, turn 1:** Lead option for Player A: Archaludon in place of Golisopod, against the same opposing leads. **Why:** On turn 1, Golisopod was in KO range from full HP. The strongest confirmed hit from either opposing lead would have done at most 43.7% to Archaludon.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*
>
> **Verified teamsheet and spread findings**
>
> - **Raichu (Player A)**: Raichu-Mega-X ability: Electric Surge; DEF compatible native points: 0-30 (initial 0-32; 6.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 17: Darkest Lariat by Incineroar into Raichu, 100% -> 25%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Archaludon (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Pelipper (Player A)**: SPA compatible native points: 0-31 (initial 0-32; 3.0% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 29: Weather Ball by Pelipper into Farigiraf, 32% -> 3%; SPD compatible native points: 6-32 (initial 0-32; 18.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 40: Hyper Voice by Sylveon into Pelipper, 88% -> 39%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Basculegion-F (Player A)**: DEF compatible native points: 0-25 (initial 0-32; 21.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 10: Darkest Lariat by Incineroar into Basculegion-F, 100% -> 1%; SPA compatible native points: 5-32 (initial 0-32; 15.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 10: Muddy Water by Basculegion-F into Incineroar, 100% -> 34%; SPD compatible native points: 0-25 (initial 0-32; 21.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 18: Weather Ball by Charizard into Basculegion-F, 67% -> 33%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Sneasler (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Golisopod (Player A)**: Golisopod-Mega ability: Tough Claws; HP compatible native points: 7-32 (initial 0-32; 21.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 17: Flare Blitz by Incineroar into Golisopod, 100% -> 31%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Venusaur (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Charizard (Player B)**: Charizard-Mega-Y ability: Drought; HP compatible native points: 3-31 (initial 0-32; 12.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 17: Muddy Water by Basculegion-F into Charizard, 100% -> 23%; game 2 event 66: Poison Jab by Sneasler into Charizard, 100% -> 82%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Sylveon (Player B)**: ATK compatible native points: 0-24 (initial 0-32; 24.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 16: Quick Attack by Sylveon into Pelipper, 100% -> 88%; DEF compatible native points: 12-32 (initial 0-32; 36.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 30: Volt Tackle by Raichu into Sylveon, 100% -> 30%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Farigiraf (Player B)**: SPD compatible native points: 6-32 (initial 0-32; 18.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 29: Weather Ball by Pelipper into Farigiraf, 32% -> 3%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Incineroar (Player B)**: HP compatible native points: 4-32 (initial 0-32; 12.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 9: Muddy Water by Basculegion-F into Incineroar, 100% -> 3%; game 3 event 10: Muddy Water by Basculegion-F into Incineroar, 100% -> 34%; SPD compatible native points: 0-24 (initial 0-32; 24.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 10: Muddy Water by Basculegion-F into Incineroar, 100% -> 34%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Garchomp (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> IVs are fixed at 31. Bounds describe native Champions stat points, not legacy EVs.
>
> Independent attribute endpoints do not form one complete legal spread.
>
> This checkpoint has 42 eligible damage observations; 0 observations carry modeling limitations.
>
> The joint search remains incomplete; compatible bounds do not prove a unique original spread.

### ref-bo3-23-coach_series

Source: frozen reference case. Question: Coach both players after this series: what should each change in their leads, bring-four choices and move choices next time? Ground every recommendation in the games and say what the replays do not show.

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

> ### Result
> Player B won the series (Player A vs Player B: 1-2).
> - **Game 1:** Player B won. Leads: Player A Excadrill and Salamence; Player B Meowscarada and Staraptor. Brought: Player A Excadrill, Salamence, Annihilape, Tyranitar; Player B Meowscarada, Staraptor, Garchomp, Scizor.
> - **Game 2:** Player A won. Leads: Player A Salamence and Excadrill; Player B Blaziken and Garchomp. Brought: Player A Salamence, Excadrill, Sylveon, Tyranitar; Player B Blaziken, Garchomp, Staraptor, Meowscarada.
> - **Game 3:** Player B won. Leads: Player A Tyranitar and Excadrill; Player B Meowscarada and Staraptor. Brought: Player A Tyranitar, Excadrill, Salamence, Sylveon; Player B Meowscarada, Staraptor, Scizor, Garchomp.
>
> ### Lost actions
> - **Game 2, turn 1:** Player A's Excadrill used High Horsepower into Player B's Staraptor. **Why:** It had no effect because of an immunity.
> - **Game 2, turn 4:** Player B's Staraptor used Close Combat into Player A's Sylveon. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Whole series:** Plan for Player B's Staraptor next time. **Why:** Across the series it made 4 of the 9 knockouts against Player A (game 1: Close Combat on turn 4, game 2: Close Combat on turn 5, game 3: Close Combat on turn 7, game 3: Brave Bird on turn 8).
> - **Whole series:** Plan for Player A's Salamence next time. **Why:** Across the series it made 2 of the 7 knockouts against Player B (game 1: Hyper Voice on turn 6, game 3: Hyper Voice on turn 6).
> - **Game 1, turn 5:** Player A's Annihilape could have aimed Rage Fist at Player B's Garchomp. **Why:** The engine projected 99.5-117.3% damage. The target had 32% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*
>
> **Verified teamsheet and spread findings**
>
> - **Salamence (Player A)**: Salamence-Mega ability: Aerilate; DEF compatible native points: 0-25 (initial 0-32; 21.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 11: Rock Slide by Garchomp into Salamence, 100% -> 67%; SPA compatible native points: 22-32 (initial 0-32; 66.7% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 19: Hyper Voice by Salamence into Garchomp, 100% -> 54%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Raichu (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Sylveon (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Annihilape (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Tyranitar (Player A)**: HP compatible native points: 0-21 (initial 0-32; 33.3% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 33: Rock Slide by Garchomp into Tyranitar, 86% -> 72%; DEF compatible native points: 0-16 (initial 0-32; 48.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 33: Rock Slide by Garchomp into Tyranitar, 86% -> 72%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Excadrill (Player A)**: DEF compatible native points: 0-27 (initial 0-32; 15.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 11: Rock Slide by Garchomp into Excadrill, 100% -> 95%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Garchomp (Player B)**: HP compatible native points: 0-12 (initial 0-32; 60.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 19: Hyper Voice by Salamence into Garchomp, 100% -> 54%; ATK compatible native points: 13-32 (initial 0-32; 39.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 33: Rock Slide by Garchomp into Tyranitar, 86% -> 72%; SPD compatible native points: 0-6 (initial 0-32; 78.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 19: Hyper Voice by Salamence into Garchomp, 100% -> 54%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Staraptor (Player B)**: Staraptor-Mega ability: Contrary; HP compatible native points: 2-24 (initial 0-32; 30.3% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 19: Hyper Voice by Salamence into Staraptor, 100% -> 7%; SPD compatible native points: 0-15 (initial 0-32; 51.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 19: Hyper Voice by Salamence into Staraptor, 100% -> 7%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Glimmora (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Blaziken (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Meowscarada (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Scizor (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> IVs are fixed at 31. Bounds describe native Champions stat points, not legacy EVs.
>
> Independent attribute endpoints do not form one complete legal spread.
>
> This checkpoint has 12 eligible damage observations; 37 observations carry modeling limitations.
>
> The joint search remains incomplete; compatible bounds do not prove a unique original spread.

### ref-bo1-24-turning

Source: frozen reference case. Question: What was the turning point of this game and what should the loser have done differently?

Facts: 15, problems none, unread none. Shown: ['P3', 'P4', 'L1', 'L2', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B identifies the turning point and suggests a specific alternative action for the loser.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 1 Pokemon. The game lasted 7 turns.
>
> ### Turning point
> **Turn 7.** After turn 7 Player B led 2 Pokemon to 0 (131% against 0% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 7:** Player B's Dragonite used Dragon Pulse: Player A's Blaziken was knocked out from 59% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 4 and Player B had lost 1 Pokemon.
> - **Turn 7:** Player B's Sneasler used Dire Claw: Player A's Primarina was knocked out from 37% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 4 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player A's Blaziken used Heat Wave into Player B's Sneasler and Player B's Dragonite. **Why:** The move missed. A miss is chance and does not make the choice wrong.
> - **Turn 2:** Player B's Dragonite used Dragon Pulse into Player A's Garchomp. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Dragonite next time. **Why:** It made 3 of the 4 knockouts against Player A (Dragon Pulse on turn 3, Heat Wave on turn 5, Dragon Pulse on turn 7).
> - **Turn 6:** Instead of Hyper Voice, Player A's Primarina could have used Ice Beam into Player B's Dragonite. **Why:** The engine projected 109.5-131% damage. The target had 93% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### ref-bo1-25-coach_loser

Source: frozen reference case. Question: Coach the losing player: what should they change in their leads, their moves and their use of Protect and speed control to win this matchup next time? Ground every recommendation in this game.

Facts: 20, problems none, unread none. Shown: ['P1', 'P4', 'L1', 'L2', 'C1', 'C2', 'C3']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection B provides specific recommendations for lead changes and move adjustments based on the game's events."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 3 Pokemon. The game lasted 7 turns.
>
> ### Leads
> Player A led Farigiraf and Sneasler; Player B led Basculegion and Sneasler. By the end of turn 1, Player A had lost 0 and Player B had lost 0 Pokemon.
>
> ### Key plays
> - **Turn 2:** Player B's Basculegion used Zen Headbutt: Player A's Sneasler was knocked out from 1% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 4:** Player B's Charizard used Heat Wave: Player A's Sylveon was knocked out from 36% HP; Player A's Farigiraf was knocked out from 15% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 3 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 5:** Player B's Charizard used Heat Wave into Player A's Torkoal. **Why:** It was blocked by Protect.
> - **Turn 5:** Player B's Floette-Eternal used Dazzling Gleam into Player A's Torkoal. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Charizard next time. **Why:** It made 2 of the 4 knockouts against Player A (Heat Wave on turn 4).
> - **Turn 1:** Lead option for Player A: Sylveon in place of Sneasler, against the same opposing leads. **Why:** On turn 1, Sneasler was in KO range from full HP. The strongest confirmed hit from either opposing lead would have done at most 41.9% to Sylveon.
> - **Turn 2:** Option for Player A's Sneasler, which used Poison Jab: Switching Sneasler out to Sylveon would have taken at most 41.9% (the strongest confirmed hit of either opponent: Sneasler's Close Combat), keeping more than half of its HP, instead of risking a KO on Sneasler. **Why:** Player B's Basculegion knocked it out with Zen Headbutt later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### ref-bo1-26-decisions

Source: frozen reference case. Question: Which decisions by each player were the best and the worst, and why? Include targeting and Protect choices.

Facts: 16, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A provides specific examples of both effective and ineffective targeting decisions, which directly answers the question about the best and worst decisions.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 1 Pokemon. The game lasted 6 turns.
>
> ### Key plays
> - **Turn 1:** Player B's Charizard used Weather Ball: Player A's Farigiraf was knocked out from 57% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Turn 5:** Player A's Charizard used Ancient Power: Player B's Pelipper was knocked out from 62% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 3 and Player B had lost 1 Pokemon.
> - **Turn 6:** Player B's Garchomp used Rock Slide: Player A's Charizard was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 4 and Player B had lost 1 Pokemon.
>
> ### What Player A and Player B could change
> - **Whole game:** Plan for Player B's Garchomp next time. **Why:** It made 2 of the 4 knockouts against Player A (Earthquake on turn 3, Rock Slide on turn 6).
> - **Turn 4:** Instead of Earthquake, Player B's Garchomp could have used Rock Slide into Player A's Charizard. **Why:** The engine projected 131-157.4% damage. The target had 100% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### ref-bo1-27-turning

Source: frozen reference case. Question: What was the turning point of this game and what should the loser have done differently?

Facts: 22, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L2', 'C1']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': 'Selection B identifies a key strategic moment with Trick Room and highlights a critical block that could have changed the outcome.'}.

> ### Result
> Player A won. At the end, Player A had lost 3 and Player B had lost 4 Pokemon. The game lasted 12 turns.
>
> ### Turning point
> **Turn 9.** After turn 9 Player A led 3 Pokemon to 2 (235% against 71% total HP); no earlier turn held a clear lead, so this moved it the most. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 9:** Player A's Sneasler used Close Combat: Player B's Incineroar was knocked out from 69% HP. **Why:** It was a knockout. By the end of turn 9, Player A had lost 1 and Player B had lost 2 Pokemon.
> - **Turn 10:** Player B's Charizard used Heat Wave: Player A's Sneasler was knocked out from 89% HP. **Why:** It was a knockout. By the end of turn 10, Player A had lost 2 and Player B had lost 3 Pokemon.
> - **Turn 12:** Player B's Charizard used Heat Wave: Player A's Incineroar lost 20% HP; Player A's Rillaboom was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 12, Player A had lost 3 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 9:** Player A's Rillaboom used Fake Out into Player B's Charizard. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Sneasler next time. **Why:** It made 2 of the 4 knockouts against Player B (Poison Jab on turn 6, Close Combat on turn 9).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### ref-bo1-28-coach_loser

Source: frozen reference case. Question: Coach the losing player: what should they change in their leads, their moves and their use of Protect and speed control to win this matchup next time? Ground every recommendation in this game.

Facts: 30, problems none, unread none. Shown: ['P1', 'P2', 'L1', 'L2', 'L3', 'L4', 'L7', 'C1']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': "Selection A focuses on specific instances where Player A's use of Protect was effective, providing insights into improving defensive strategies."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 15 turns.
>
> ### Leads
> Player A led Gengar and Tinkaton; Player B led Incineroar and Raichu. By the end of turn 1, Player A had lost 0 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 5:** Player A's Gengar used Shadow Ball: Player B's Volcarona was knocked out from 16% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 8:** Player B's Rillaboom used High Horsepower: Player A's Tinkaton was knocked out from 33% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 1 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Raichu used Zap Cannon into Player A's Gengar. **Why:** It was blocked by Protect.
> - **Turn 1:** Player B's Incineroar used Darkest Lariat into Player A's Gengar. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Incineroar next time. **Why:** It made 2 of the 4 knockouts against Player A (Darkest Lariat on turn 11, Darkest Lariat on turn 13).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### ref-bo1-29-decisions

Source: frozen reference case. Question: Which decisions by each player were the best and the worst, and why? Include targeting and Protect choices.

Facts: 14, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': 'Selection B provides more context on the impact of decisions, such as damage calculations and strategic blocks, which are useful for improving.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 3 Pokemon. The game lasted 6 turns.
>
> ### Key plays
> - **Turn 2:** Player A's Starmie used Liquidation: Player B's Raichu was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 2:** Player B's Kingambit used Kowtow Cleave: Player A's Starmie was knocked out from 83% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 6:** Player A's Sneasler used Close Combat: Player B's Kingambit was knocked out from 83% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 4 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 5:** Player B's Sneasler used Poison Jab into Player A's Pelipper. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Whole game:** Plan for Player B's Kingambit next time. **Why:** It made 2 of the 4 knockouts against Player A (Kowtow Cleave on turn 2, Sucker Punch on turn 6).
> - **Whole game:** Plan for Player A's Sneasler next time. **Why:** It made 2 of the 3 knockouts against Player B (Close Combat on turn 4, Close Combat on turn 6).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### ref-bo1-30-turning

Source: frozen reference case. Question: What was the turning point of this game and what should the loser have done differently?

Facts: 15, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L2', 'L3', 'C1', 'C2', 'C3']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': 'Selection A identifies the turning point with Trick Room and suggests a specific alternative action for Player B.'}.

> ### Result
> Player A won. At the end, Player A had lost 0 and Player B had lost 4 Pokemon. The game lasted 7 turns.
>
> ### Turning point
> **Turn 7.** After turn 7 Player A led 3 Pokemon to 0 (157% against 0% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 4:** Player A's Kingambit used Kowtow Cleave: Player B's Farigiraf was knocked out from 57% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 0 and Player B had lost 2 Pokemon.
> - **Turn 7:** Player A's Kingambit used Sucker Punch: Player B's Garchomp was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 0 and Player B had lost 4 Pokemon.
> - **Turn 7:** Player A's Sneasler used Close Combat: Player B's Kingambit was knocked out from 57% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 0 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 5:** Player A's Kingambit used Sucker Punch. **Why:** The move failed.
> - **Turn 6:** Player B's Garchomp used Protect. **Why:** The move failed.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Kingambit next time. **Why:** It made 2 of the 4 knockouts against Player B (Kowtow Cleave on turn 4, Sucker Punch on turn 7).
> - **Turn 3:** Option for Player B's Alcremie, which used Decorate: Switching Alcremie out to Kingambit would have taken at most 43.5% (the strongest confirmed hit of either opponent: Kingambit's Sucker Punch), keeping more than half of its HP, instead of risking a KO on Alcremie. **Why:** Player A's Dragonite knocked it out with Heat Wave later that turn.
> - **Turn 3:** Speed control option for Player B's Farigiraf: Trick Room (confirmed in Farigiraf's moveset this game) flips the speed order: Farigiraf would move before Kingambit on the following turns (80 vs 70 effective Speed). **Why:** By the engine's numbers, Kingambit moved first and could knock out Farigiraf.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### ref-bo1-31-coach_loser

Source: frozen reference case. Question: Coach the losing player: what should they change in their leads, their moves and their use of Protect and speed control to win this matchup next time? Ground every recommendation in this game.

Facts: 26, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L2', 'L4', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides specific recommendations for Player A's move choices and highlights the impact of Player B's Farigiraf, which is crucial for improving strategy."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 3 Pokemon. The game lasted 8 turns.
>
> ### Leads
> Player A led Glimmora and Rillaboom; Player B led Farigiraf and Rillaboom. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 1:** Player A's Glimmora used Sludge Bomb: Player B's Rillaboom was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 3:** Player A's Rillaboom used Wood Hammer: Player B's Primarina was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 0 and Player B had lost 2 Pokemon.
> - **Turn 5:** Player B's Farigiraf used Psychic: Player A's Sneasler was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 1 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player A's Rillaboom used Wood Hammer into Player B's Primarina. **Why:** It was blocked by Protect.
> - **Turn 7:** Player B's Raichu used Zap Cannon into Player A's Glimmora. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Farigiraf next time. **Why:** It made 3 of the 4 knockouts against Player A (Psychic on turn 5, Thunderbolt on turn 6, Psychic on turn 8).
> - **Turn 5:** Instead of U-turn, Player A's Rillaboom could have used Wood Hammer into Player B's Raichu. **Why:** The engine projected 118.6-140.1% damage. The target had 100% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### ref-bo1-32-decisions

Source: frozen reference case. Question: Which decisions by each player were the best and the worst, and why? Include targeting and Protect choices.

Facts: 39, problems none, unread none. Shown: ['P1', 'P2', 'P3', 'L1', 'L2', 'L4', 'C1', 'C2']. Needs missed: ['lost_actions_by_p2']. Selection judge: {'preferred': 'real', 'reason': 'Selection B highlights key knockout decisions and their impact on the game outcome.'}.

> ### Result
> Player A won. At the end, Player A had lost 3 and Player B had lost 4 Pokemon. The game lasted 20 turns.
>
> ### Key plays
> - **Turn 11:** Player B's Snorlax used Fissure: Player A's Indeedee-F was knocked out from 77% HP. **Why:** It was a knockout. By the end of turn 11, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 12:** Player A's Delphox used Heat Wave: Player B's Snorlax blocked it; Player B's Rillaboom was knocked out from 71% HP. **Why:** It was a knockout. By the end of turn 12, Player A had lost 1 and Player B had lost 2 Pokemon.
> - **Turn 15:** Player B's Snorlax used Fissure: Player A's Sneasler was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 15, Player A had lost 2 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player A's Sneasler used Throat Chop into Player B's Gengar. **Why:** It was blocked by Protect.
> - **Turn 3:** Player A's Sneasler used Dire Claw into Player B's Incineroar. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Whole game:** Plan for Player B's Snorlax next time. **Why:** It made 2 of the 3 knockouts against Player A (Fissure on turn 11, Fissure on turn 15).
> - **Whole game:** Plan for Player A's Delphox next time. **Why:** It made 2 of the 4 knockouts against Player B (Heat Wave on turn 12, Heat Wave on turn 20).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### ref-bo1-33-turning

Source: frozen reference case. Question: What was the turning point of this game and what should the loser have done differently?

Facts: 15, problems none, unread none. Shown: ['P1', 'P5', 'L1', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A identifies the turning point and suggests a strategy for improvement.'}.

> ### Result
> Player A won. At the end, Player A had lost 2 and Player B had lost 4 Pokemon. The game lasted 9 turns.
>
> ### Turning point
> **Turn 6.** After turn 6 Player A led 3 Pokemon to 2 (242% against 153% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 6:** Player A's Ariados used Sucker Punch: Player B's Slowbro was knocked out from 21% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 1 and Player B had lost 2 Pokemon.
> - **Turn 7:** Player A's Ariados used Cross Poison: Player B's Rillaboom was knocked out from 53% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 1 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player B's Rillaboom used Wood Hammer into Player A's Garchomp. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Ariados next time. **Why:** It made 2 of the 4 knockouts against Player B (Sucker Punch on turn 6, Cross Poison on turn 7).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### ref-bo1-34-coach_loser

Source: frozen reference case. Question: Coach the losing player: what should they change in their leads, their moves and their use of Protect and speed control to win this matchup next time? Ground every recommendation in this game.

Facts: 24, problems none, unread none. Shown: ['P3', 'L1', 'L2', 'C1', 'C2']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection A provides specific recommendations on move choices and Protect usage that could have changed the outcome.'}.

> ### Result
> Player A won. At the end, Player A had lost 3 and Player B had lost 4 Pokemon. The game lasted 8 turns.
>
> ### Leads
> Player A led Cofagrigus and Farigiraf; Player B led Chandelure and Glimmora. By the end of turn 1, Player A had lost 0 and Player B had lost 0 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 2:** Player B's Chandelure used Hex: Player A's Cofagrigus was knocked out from 86% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 0 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Chandelure used Hex into Player A's Farigiraf. **Why:** It had no effect because of an immunity.
> - **Turn 2:** Player A's Cofagrigus used Hex into Player B's Glimmora. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Stunfisk next time. **Why:** It made 2 of the 4 knockouts against Player B (Muddy Water on turn 3, Earth Power on turn 8).
> - **Turn 8:** Option for Player B's Chandelure, which used Hex: Protect (confirmed in Chandelure's moveset this game) would have blocked Stunfisk's Earth Power (86.1%-103.6%, enough to KO from 50% HP). **Why:** Player A's Stunfisk knocked it out with Earth Power later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### ref-bo1-35-decisions

Source: frozen reference case. Question: Which decisions by each player were the best and the worst, and why? Include targeting and Protect choices.

Facts: 18, problems none, unread none. Shown: ['P1', 'P3', 'P4', 'L1', 'L3', 'C1', 'C2']. Needs missed: ['key_plays_by_p1', 'lost_actions_by_p2']. Selection judge: {'preferred': 'real', 'reason': "Selection A provides specific examples of both effective and ineffective decisions, including targeting and Protect choices, which directly answer the player's question."}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 6 turns.
>
> ### Key plays
> - **Turn 3:** Player B's Lycanroc-Dusk used Accelerock: Player A's Annihilape was knocked out from 1% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Turn 4:** Player B's Lycanroc-Dusk used Close Combat: Player A's Lucario was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 2 and Player B had lost 2 Pokemon.
> - **Turn 6:** Player B's Sneasler used Close Combat: Player A's Maushold was knocked out from 15% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 4 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player A's Talonflame used Will-O-Wisp into Player B's Scovillain. **Why:** It had no effect because of an immunity.
> - **Turn 5:** Player A's Maushold used Population Bomb into Player B's Lycanroc-Dusk. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Whole game:** Plan for Player B's Lycanroc-Dusk next time. **Why:** It made 3 of the 4 knockouts against Player A (Accelerock on turn 3, Close Combat on turn 4, Accelerock on turn 6).
> - **Turn 2:** Player B's Scovillain could have aimed Overheat at Player A's Talonflame. **Why:** The engine projected 41.9-49.7% damage. The target had 1% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### ref-bo1-36-turning

Source: frozen reference case. Question: What was the turning point of this game and what should the loser have done differently?

Facts: 23, problems none, unread none. Shown: ['P1', 'P3', 'P5', 'L1', 'L2', 'L5', 'C1', 'C2', 'C3']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': 'Selection B identifies the turning point and suggests specific improvements for the loser.'}.

> ### Result
> Player B won. At the end, Player A had lost 4 and Player B had lost 2 Pokemon. The game lasted 12 turns.
>
> ### Turning point
> **Turn 11.** After turn 11 Player B led 2 Pokemon to 1 (126% against 43% total HP) and kept at least half a Pokemon's worth of HP ahead until the end of the game. This compares the HP and Pokemon left on each side. It does not prove why the game was won.
>
> ### Key plays
> - **Turn 8:** Player B's Volcarona used Heat Wave: Player A's Milotic was knocked out from 23% HP; Player A's Meowstic lost 54% HP. **Why:** It was a knockout. By the end of turn 8, Player A had lost 2 and Player B had lost 2 Pokemon.
> - **Turn 9:** Player B's Stunfisk used Earth Power: Player A's Meowstic was knocked out from 9% HP. **Why:** It was a knockout. By the end of turn 9, Player A had lost 3 and Player B had lost 2 Pokemon.
> - **Turn 12:** Player B's Stunfisk used Round: Player A's Altaria was knocked out from 1% HP. **Why:** It was a knockout. By the end of turn 12, Player A had lost 4 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Turn 2:** Player A's Krookodile used Rock Slide into Player B's Scolipede. **Why:** It was blocked by Protect.
> - **Turn 4:** Player A's Milotic used Hypnosis into Player B's Stunfisk. **Why:** It was blocked by Protect.
>
> ### What Player A could change
> - **Whole game:** Plan for Player B's Stunfisk next time. **Why:** It made 3 of the 4 knockouts against Player A (Earth Power on turn 3, Earth Power on turn 9, Round on turn 12).
> - **Turn 3:** Player A's Krookodile could have aimed Rock Slide at Player B's Scolipede. **Why:** The engine projected 39.4-46.7% damage. The target had 24% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
> - **Turn 4:** Instead of Fake Out, Player A's Meowstic could have used Psychic Noise into Player B's Scolipede. **Why:** The engine projected 74.5-87.6% damage. The target had 24% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### ref-bo1-37-coach_loser

Source: frozen reference case. Question: Coach the losing player: what should they change in their leads, their moves and their use of Protect and speed control to win this matchup next time? Ground every recommendation in this game.

Facts: 20, problems none, unread none. Shown: ['P1', 'L1', 'L3', 'C1']. Needs missed: none. Selection judge: {'preferred': 'real', 'reason': "Selection A provides specific recommendations for improving leads and move choices based on the game's events."}.

> ### Result
> Player A won. At the end, Player A had lost 3 and Player B had lost 4 Pokemon. The game lasted 9 turns.
>
> ### Leads
> Player A led Alcremie and Farigiraf; Player B led Indeedee-F and Sneasler. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon. No lead change passed the engine's rules for this game.
>
> ### Key plays
> - **Turn 1:** Player A's Farigiraf used Psychic: Player B's Sneasler was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Turn 1:** Player B's Sneasler used Dire Claw into Player A's Kingambit. **Why:** It had no effect because of an immunity.
> - **Turn 6:** Player A's Kingambit used Kowtow Cleave into Player B's Indeedee-F. **Why:** It was blocked by Protect.
>
> ### What Player B could change
> - **Whole game:** Plan for Player A's Garchomp next time. **Why:** It made 2 of the 4 knockouts against Player B (Earth Power on turn 7, Draco Meteor on turn 9).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*

### ref-bo1-38-decisions

Source: frozen reference case. Question: Which decisions by each player were the best and the worst, and why? Include targeting and Protect choices.

Facts: 21, problems none, unread none. Shown: ['P1', 'P3', 'P5', 'L1', 'L2', 'C1', 'C2', 'C4']. Needs missed: none. Selection judge: {'preferred': 'control', 'reason': "Selection A provides specific examples of both good and bad decisions, including targeting and Protect choices, which directly answer the player's question."}.

> ### Result
> Player A won. At the end, Player A had lost 3 and Player B had lost 4 Pokemon. The game lasted 11 turns.
>
> ### Key plays
> - **Turn 4:** Player A's Rillaboom used Wood Hammer: Player B's Slowbro was knocked out from 84% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Turn 5:** Player B's Staraptor used Close Combat: Player A's Politoed was knocked out from 79% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 1 and Player B had lost 2 Pokemon.
> - **Turn 11:** Player A's Swampert used Ice Punch: Player B's Staraptor was knocked out from 24% HP. **Why:** It was a knockout. By the end of turn 11, Player A had lost 3 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Turn 7:** Player A's Swampert used Liquidation into Player B's Staraptor. **Why:** It was blocked by Protect.
> - **Turn 10:** Player A's Swampert used Liquidation into Player B's Staraptor. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Whole game:** Plan for Player A's Rillaboom next time. **Why:** It made 2 of the 4 knockouts against Player B (Wood Hammer on turn 4, Wood Hammer on turn 5).
> - **Turn 6:** Instead of Ice Punch, Player A's Swampert could have used Liquidation into Player B's Indeedee-F. **Why:** The engine projected 71.2-83.6% damage. The target had 22% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
> - **Turn 7:** Player A's Swampert could have aimed Liquidation at Player B's Indeedee-F. **Why:** The engine projected 71.2-83.6% damage. The target had 22% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*
