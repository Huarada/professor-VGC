# Coaching testbench: openai / gpt-4o-mini

- date: 2026-12-02
- commit: 9d82bd2
- orchestrator: adk
- grader (judge and claim extractor): gpt-4o
- cases: 18

Deterministic columns come first; the judge scores are subjective (one grader-model call per answer).

## SERIES-TEXT summary

| answers | errors | mean s | contradictions | damage claims correct | unsupported figures | warnings |
|---|---|---|---|---|---|---|
| 18 | 0 | 19.7 | 0 answers | 0/0 | 0 answers | 0 |

| case | s | sections | turning point | contradictions | claims | figures outside evidence | rejections | judge |
|---|---|---|---|---|---|---|---|---|
| bo3-series-mb-01-coach_series | 64.3 | - | - | 0 | 0/0 | 0 | 0 | - |
| bo3-series-mb-02-spread | 26.7 | - | - | 0 | 0/0 | 0 | 0 | - |
| bo3-series-mb-03-coach_series | 12.8 | - | - | 0 | 0/0 | 0 | 0 | - |
| bo3-series-mb-04-spread | 28.2 | - | - | 0 | 0/0 | 0 | 0 | - |
| bo3-series-mb-05-coach_series | 15.8 | - | - | 0 | 0/0 | 0 | 0 | - |
| bo3-series-mb-06-spread | 26.3 | - | - | 0 | 0/0 | 0 | 0 | - |
| bo3-series-mb-07-coach_series | 17.3 | - | - | 0 | 0/0 | 0 | 0 | - |
| bo3-series-mb-08-spread | 10.7 | - | - | 0 | 0/0 | 0 | 0 | - |
| bo3-series-mb-09-coach_series | 10.0 | - | - | 0 | 0/0 | 0 | 0 | - |
| bo3-series-mb-10-spread | 13.8 | - | - | 0 | 0/0 | 0 | 0 | - |
| bo3-series-mb-11-coach_series | 12.0 | - | - | 0 | 0/0 | 0 | 0 | - |
| bo3-series-mb-12-spread | 13.7 | - | - | 0 | 0/0 | 0 | 0 | - |
| bo3-series-mb-13-coach_series | 20.5 | - | - | 0 | 0/0 | 0 | 0 | - |
| bo3-series-mb-14-spread | 17.2 | - | - | 0 | 0/0 | 0 | 0 | - |
| bo3-series-mb-15-coach_series | 8.1 | - | - | 0 | 0/0 | 0 | 0 | - |
| bo3-series-mc-01-spread | 11.7 | - | - | 0 | 0/0 | 0 | 0 | - |
| bo3-series-mc-02-coach_series | 31.0 | - | - | 0 | 0/0 | 0 | 0 | - |
| bo3-series-mc-03-spread | 14.3 | - | - | 0 | 0/0 | 0 | 0 | - |

## Answers

### bo3-series-mb-01-coach_series

Source: anonymized public series, charge_or_recharge, short, survived_on_1, trick_room. Question: Coach both players after this series: what should each change in their leads, bring-four choices and move choices next time? Ground every recommendation in the games and say what the replays do not show.

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

> ### Result
> Player B won the series (Player A vs Player B: 1-2).
> - **Game 1:** Player A won. Leads: Player A Feraligatr and Arcanine-Hisui; Player B Raichu-Alola and Decidueye-Hisui. Brought: Player A Feraligatr, Arcanine-Hisui, Oranguru, Mudsdale; Player B Raichu-Alola, Decidueye-Hisui, Camerupt, Dragonite.
> - **Game 2:** Player B won. Leads: Player A Arcanine-Hisui and Feraligatr; Player B Raichu-Alola and Ninetales. Brought: Player A Arcanine-Hisui, Feraligatr, Oranguru, Ampharos; Player B Raichu-Alola, Ninetales, Dragonite, Floette-Eternal.
> - **Game 3:** Player B won. Leads: Player A Arcanine-Hisui and Mudsdale; Player B Raichu-Alola and Dragonite. Brought: Player A Arcanine-Hisui, Mudsdale, Feraligatr, Ninetales-Alola; Player B Raichu-Alola, Dragonite, Floette-Eternal, Ninetales.
>
> ### Key plays
> - **Game 1, turn 1:** Player B's Decidueye-Hisui used Close Combat: Player A's Arcanine-Hisui was knocked out from 68% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Game 1, turn 3:** Player B's Dragonite used Dragon Claw: Player A's Feraligatr was knocked out from 79% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 2 and Player B had lost 0 Pokemon.
> - **Game 2, turn 3:** Player B's Dragonite used Earthquake: Player A's Oranguru blocked it; Player B's Raichu-Alola (its own partner) was knocked out from 48% HP; Player A's Arcanine-Hisui was knocked out from 78% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 2 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Game 1, turn 3:** Player B's Camerupt used Earth Power into Player A's Oranguru. **Why:** It was blocked by Protect.
> - **Game 1, turn 6:** Player B's Dragonite used Dragon Claw into Player A's Oranguru. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Whole series:** Plan for Player B's Dragonite next time. **Why:** Across the series it made 4 of the 10 knockouts against Player A (game 1: Dragon Claw on turn 3, game 2: Dragon Claw on turn 2, game 2: Earthquake on turn 3, game 3: Iron Head on turn 4).
> - **Whole series:** Plan for Player A's Mudsdale next time. **Why:** Across the series it made 4 of the 8 knockouts against Player B (game 1: High Horsepower on turn 4, game 1: High Horsepower on turn 5, game 1: Facade on turn 6, game 3: Iron Head on turn 4).
> - **Game 1, turn 1:** Lead option for Player B: Dragonite in place of Raichu-Alola, against the same opposing leads. **Why:** On turn 1, Raichu-Alola was in KO range from full HP. The strongest confirmed hit from either opposing lead would have done at most 36.7% to Dragonite.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*
>
> **Verified teamsheet and spread findings**
>
> - **Feraligatr (Player A)**: Feraligatr-Mega ability: Dragonize; HP compatible native points: 0-6 (initial 0-32; 78.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 21: Extreme Speed by Dragonite into Feraligatr, 100% -> 78%; DEF compatible native points: 0-4 (initial 0-32; 84.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 21: Extreme Speed by Dragonite into Feraligatr, 100% -> 78%; SPD compatible native points: 0-18 (initial 0-32; 42.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 8: Electroweb by Raichu-Alola into Feraligatr, 100% -> 79%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Mudsdale (Player A)**: HP compatible native points: 8-32 (initial 0-32; 24.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 36: Iron Head by Dragonite into Mudsdale, 73% -> 54%; DEF compatible native points: 13-32 (initial 0-32; 39.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 36: Iron Head by Dragonite into Mudsdale, 73% -> 54%; SPD compatible native points: 0-23 (initial 0-32; 27.3% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 36: Iron Head by Dragonite into Mudsdale, 73% -> 54%; game 3 event 26: Dazzling Gleam by Floette-Eternal into Mudsdale, 100% -> 52%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Oranguru (Player A)**: HP compatible native points: 3-15 (initial 0-32; 60.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 26: Heat Wave by Ninetales into Oranguru, 100% -> 50%; DEF compatible native points: 0-26 (initial 0-32; 18.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 28: Dragon Claw by Dragonite into Oranguru, 50% -> 1%; SPD compatible native points: 0-6 (initial 0-32; 78.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 26: Heat Wave by Ninetales into Oranguru, 100% -> 50%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Ampharos (Player A)**: SPD compatible native points: 10-32 (initial 0-32; 30.3% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 26: Heat Wave by Ninetales into Ampharos, 100% -> 64%; game 2 event 26: Heat Wave by Ninetales into Oranguru, 100% -> 50%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Arcanine-Hisui (Player A)**: HP compatible native points: 0-4 (initial 0-32; 84.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 21: Earthquake by Dragonite into Arcanine-Hisui, 78% -> 0%; ATK compatible native points: 0-18 (initial 0-32; 42.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 31: Foul Play by Oranguru into Dragonite, 83% -> 39%; game 2 event 12: Rock Slide by Arcanine-Hisui into Dragonite, 100% -> 76%; DEF compatible native points: 0-3 (initial 0-32; 87.9% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 21: Earthquake by Dragonite into Arcanine-Hisui, 78% -> 0%; SPD compatible native points: 0-11 (initial 0-32; 63.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 12: Thunderbolt by Raichu-Alola into Arcanine-Hisui, 56% -> 8%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Ninetales-Alola (Player A)**: HP compatible native points: 0-14 (initial 0-32; 54.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 26: Dazzling Gleam by Floette-Eternal into Ninetales-Alola, 100% -> 43%; SPA compatible native points: 14-32 (initial 0-32; 42.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 27: Blizzard by Ninetales-Alola into Floette-Eternal, 71% -> 45%; SPD compatible native points: 0-12 (initial 0-32; 60.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 26: Dazzling Gleam by Floette-Eternal into Ninetales-Alola, 100% -> 43%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Raichu-Alola (Player B)**: HP compatible native points: 0-25 (initial 0-32; 21.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 31: Foul Play by Oranguru into Dragonite, 83% -> 39%; game 2 event 12: Rock Slide by Arcanine-Hisui into Dragonite, 100% -> 76%; game 2 event 17: Rock Slide by Arcanine-Hisui into Raichu-Alola, 100% -> 48%; ATK compatible native points: 0-23 (initial 0-32; 27.3% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 35: Fake Out by Raichu-Alola into Oranguru, 100% -> 91%; DEF compatible native points: 0-15 (initial 0-32; 51.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 31: Foul Play by Oranguru into Dragonite, 83% -> 39%; game 2 event 12: Rock Slide by Arcanine-Hisui into Dragonite, 100% -> 76%; game 2 event 17: Rock Slide by Arcanine-Hisui into Raichu-Alola, 100% -> 48%; SPA compatible native points: 17-32 (initial 0-32; 51.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 12: Thunderbolt by Raichu-Alola into Arcanine-Hisui, 56% -> 8%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Ninetales (Player B)**: SPA compatible native points: 26-32 (initial 0-32; 78.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 26: Heat Wave by Ninetales into Oranguru, 100% -> 50%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Decidueye-Hisui (Player B)**: HP compatible native points: 1-32 (initial 0-32; 3.0% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 11: Fire Blast by Arcanine-Hisui into Decidueye-Hisui, 100% -> 18%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Dragonite (Player B)**: HP compatible native points: 0-4 (initial 0-32; 84.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 31: Foul Play by Oranguru into Dragonite, 83% -> 39%; game 2 event 12: Rock Slide by Arcanine-Hisui into Dragonite, 100% -> 76%; game 3 event 13: Rock Slide by Arcanine-Hisui into Dragonite, 100% -> 74%; ATK compatible native points: 26-32 (initial 0-32; 78.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 21: Earthquake by Dragonite into Arcanine-Hisui, 78% -> 0%; DEF compatible native points: 0-6 (initial 0-32; 78.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 31: Foul Play by Oranguru into Dragonite, 83% -> 39%; SPD compatible native points: 0-29 (initial 0-32; 9.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 27: Blizzard by Ninetales-Alola into Dragonite, 74% -> 12%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Camerupt (Player B)**: Camerupt-Mega ability: Sheer Force; DEF compatible native points: 0-26 (initial 0-32; 18.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 22: Crunch by Feraligatr into Camerupt, 100% -> 54%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Floette-Eternal (Player B)**: Floette-Mega ability: Fairy Aura; HP compatible native points: 0-28 (initial 0-32; 12.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 27: Blizzard by Ninetales-Alola into Floette-Eternal, 71% -> 45%; DEF compatible native points: 0-27 (initial 0-32; 15.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 31: Foul Play by Oranguru into Dragonite, 83% -> 39%; game 2 event 12: Rock Slide by Arcanine-Hisui into Dragonite, 100% -> 76%; game 3 event 20: Extreme Speed by Arcanine-Hisui into Floette-Eternal, 100% -> 71%; SPA compatible native points: 13-32 (initial 0-32; 39.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 26: Dazzling Gleam by Floette-Eternal into Ninetales-Alola, 100% -> 43%; SPD compatible native points: 0-27 (initial 0-32; 15.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 27: Blizzard by Ninetales-Alola into Floette-Eternal, 71% -> 45%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> IVs are fixed at 31. Bounds describe native Champions stat points, not legacy EVs.
>
> Independent attribute endpoints do not form one complete legal spread.
>
> This checkpoint has 51 eligible damage observations; 0 observations carry modeling limitations.
>
> The joint search remains incomplete; compatible bounds do not prove a unique original spread.

### bo3-series-mb-02-spread

Source: anonymized public series, recoil_knockout, residual_knockout, screens, short. Question: Analyze the original Champions stat-point spreads for both players across this BO3. Use only the public teamsheets, recorded battle events and verified damage calculations. For each Pokemon report the compatible native stat-point interval for HP, Atk, Def, SpA, SpD and Spe, and distinguish narrowed intervals from unresolved ones. State clearly when the replay does not contain enough information.

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

> ### Result
> Player B won the series (Player A vs Player B: 1-2).
> - **Game 1:** Player B won. Leads: Player A Mamoswine and Incineroar; Player B Swampert and Venusaur. Brought: Player A Mamoswine, Incineroar, Rotom-Fan, Sneasler; Player B Swampert, Venusaur, Tyranitar, Ceruledge.
> - **Game 2:** Player A won. Leads: Player A Abomasnow and Incineroar; Player B Venusaur and Swampert. Brought: Player A Abomasnow, Incineroar, Froslass; Player B Venusaur, Swampert, Ceruledge, Tyranitar.
> - **Game 3:** Player B won. Leads: Player A Rotom-Fan and Mamoswine; Player B Gyarados and Venusaur. Brought: Player A Rotom-Fan, Mamoswine, Incineroar, Sneasler; Player B Gyarados, Venusaur, Tyranitar, Vanilluxe.
>
> None of the facts the app checked for this game answers this question, so no plays are shown. The app only lists facts it can check against the log and the damage engine.
>
> **Verified teamsheet and spread findings**
>
> - **Froslass (Player A)**: declared nature: Modest; declared/verified item: Froslassite; declared/verified moves: DrainingKiss, Blizzard, Thunderbolt, ShadowBall; Froslass-Mega ability: Snow Warning; HP compatible native points: 0-31 (initial 0-32; 3.0% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 31: Earthquake by Tyranitar into Froslass, 100% -> 65%; DEF compatible native points: 0-19 (initial 0-32; 39.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 31: Earthquake by Tyranitar into Froslass, 100% -> 65%; SPA compatible native points: 7-32 (initial 0-32; 21.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 20: Blizzard by Froslass into Swampert, 100% -> 41%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Abomasnow (Player A)**: declared nature: Lax; declared/verified item: LightClay; declared/verified moves: AuroraVeil, Avalanche, WoodHammer, BrickBreak; HP compatible native points: 14-32 (initial 0-32; 42.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 31: Earthquake by Tyranitar into Abomasnow, 75% -> 67%; game 3 event 41: Crunch by Tyranitar into Rotom-Fan, 100% -> 20%; DEF compatible native points: 15-32 (initial 0-32; 45.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 31: Earthquake by Tyranitar into Abomasnow, 75% -> 67%; game 3 event 41: Crunch by Tyranitar into Rotom-Fan, 100% -> 20%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Mamoswine (Player A)**: declared nature: Naughty; declared/verified item: ChoiceScarf; declared/verified moves: Earthquake, HeavySlam, KnockOff, SmackDown; ATK compatible native points: 5-32 (initial 0-32; 15.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 9: Heavy Slam by Mamoswine into Swampert, 100% -> 84%; DEF compatible native points: 0-29 (initial 0-32; 9.1% fewer possibilities); related certified hits; they may constrain the interval jointly: game 3 event 11: Crunch by Gyarados into Mamoswine, 100% -> 72%; game 3 event 22: Aqua Tail by Gyarados into Mamoswine, 72% -> 11%; game 3 event 29: Aqua Tail by Gyarados into Mamoswine, 11% -> 0%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Sneasler (Player A)**: declared nature: Lonely; declared/verified item: LifeOrb; declared/verified moves: BrickBreak, GunkShot, FirePunch, ShadowClaw; ATK compatible native points: 7-32 (initial 0-32; 21.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 23: Shadow Claw by Sneasler into Venusaur, 32% -> 0%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Incineroar (Player A)**: declared nature: Brave; declared/verified item: ExpertBelt; declared/verified moves: CloseCombat, FlareBlitz, ThunderPunch, DarkestLariat; HP compatible native points: 1-32 (initial 0-32; 3.0% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 10: Earth Power by Venusaur into Incineroar, 100% -> 53%; ATK compatible native points: 24-32 (initial 0-32; 72.7% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 24: Flare Blitz by Incineroar into Venusaur, 82% -> 3%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Rotom-Fan (Player A)**: declared nature: Timid; declared/verified item: SitrusBerry; declared/verified moves: Protect, ShadowBall, VoltSwitch, Thunder; HP compatible native points: 0-5 (initial 0-32; 81.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 41: Crunch by Tyranitar into Rotom-Fan, 100% -> 20%; DEF compatible native points: 0-6 (initial 0-32; 78.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 41: Crunch by Tyranitar into Rotom-Fan, 100% -> 20%; SPA compatible native points: 16-32 (initial 0-32; 48.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 15: Shadow Ball by Rotom-Fan into Swampert, 82% -> 52%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Ceruledge (Player B)**: declared nature: Adamant; declared/verified item: Charcoal; declared/verified moves: Protect, ShadowSneak, BulkUp, SwordsDance; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Vanilluxe (Player B)**: declared nature: Hasty; declared/verified item: ExpertBelt; declared/verified moves: AcidArmor, Blizzard, Snowscape, AuroraVeil; SPD compatible native points: 5-32 (initial 0-32; 15.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 15: Shadow Ball by Rotom-Fan into Swampert, 82% -> 52%; game 3 event 39: Thunder by Rotom-Fan into Vanilluxe, 100% -> 58%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Tyranitar (Player B)**: declared nature: Hasty; declared/verified item: LifeOrb; declared/verified moves: Earthquake, StealthRock, DragonDance, Crunch; HP compatible native points: 1-30 (initial 0-32; 9.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 30: Brick Break by Abomasnow into Tyranitar, 100% -> 27%; ATK compatible native points: 23-32 (initial 0-32; 69.7% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 41: Crunch by Tyranitar into Rotom-Fan, 100% -> 20%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Venusaur (Player B)**: declared nature: Naive; declared/verified item: Venusaurite; declared/verified moves: Protect, SludgeBomb, GigaDrain, EarthPower; Venusaur-Mega ability: Thick Fat; HP compatible native points: 0-1 (initial 0-32; 93.9% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 15: Flare Blitz by Incineroar into Venusaur, 78% -> 2%; game 3 event 24: Flare Blitz by Incineroar into Venusaur, 82% -> 3%; DEF compatible native points: 0-7 (initial 0-32; 75.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 24: Flare Blitz by Incineroar into Venusaur, 82% -> 3%; SPD compatible native points: 0-18 (initial 0-32; 42.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 13: Volt Switch by Rotom-Fan into Venusaur, 100% -> 82%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Swampert (Player B)**: declared nature: Naive; declared/verified item: Leftovers; declared/verified moves: Protect, WaveCrash, Earthquake, Yawn; HP compatible native points: 0-20 (initial 0-32; 36.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 15: Shadow Ball by Rotom-Fan into Swampert, 82% -> 52%; game 2 event 20: Blizzard by Froslass into Swampert, 100% -> 41%; DEF compatible native points: 0-25 (initial 0-32; 21.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 9: Heavy Slam by Mamoswine into Swampert, 100% -> 84%; SPD compatible native points: 0-13 (initial 0-32; 57.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 15: Shadow Ball by Rotom-Fan into Swampert, 82% -> 52%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Gyarados (Player B)**: declared nature: Jolly; declared/verified item: BabiriBerry; declared/verified moves: AquaTail, Protect, Waterfall, Crunch; HP compatible native points: 0-19 (initial 0-32; 39.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 18: Heavy Slam by Mamoswine into Gyarados, 94% -> 87%; game 3 event 21: Heavy Slam by Mamoswine into Gyarados, 87% -> 80%; DEF compatible native points: 0-18 (initial 0-32; 42.4% fewer possibilities); related certified hits; they may constrain the interval jointly: game 3 event 10: Heavy Slam by Mamoswine into Gyarados, 100% -> 94%; game 3 event 18: Heavy Slam by Mamoswine into Gyarados, 94% -> 87%; game 3 event 21: Heavy Slam by Mamoswine into Gyarados, 87% -> 80%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> IVs are fixed at 31. Bounds describe native Champions stat points, not legacy EVs.
>
> Independent attribute endpoints do not form one complete legal spread.
>
> This checkpoint has 45 eligible damage observations; 9 observations carry modeling limitations.
>
> The joint search remains incomplete; compatible bounds do not prove a unique original spread.

### bo3-series-mb-03-coach_series

Source: anonymized public series, hazards, short, survived_on_1, tailwind. Question: Coach both players after this series: what should each change in their leads, bring-four choices and move choices next time? Ground every recommendation in the games and say what the replays do not show.

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

> ### Result
> Player B won the series (Player A vs Player B: 0-2).
> - **Game 1:** Player B won. Leads: Player A Whimsicott and Scrafty; Player B Infernape and Kingambit. Brought: Player A Whimsicott, Scrafty, Glimmora, Metagross; Player B Infernape, Kingambit, Tsareena.
> - **Game 2:** Player B won. Leads: Player A Whimsicott and Metagross; Player B Infernape and Tsareena. Brought: Player A Whimsicott, Metagross, Scrafty, Glimmora; Player B Infernape, Tsareena, Kingambit, Starmie.
>
> ### Key plays
> - **Game 1, turn 1:** Player A's Whimsicott set up Tailwind for turns 1-4. **Why:** The log shows the turns it was up. Tailwind doubles the Speed of that side's Pokemon.
> - **Game 2, turn 1:** Player A's Whimsicott blocked Player B's Infernape's Fake Out. **Why:** The engine projected 16.8-20.4% damage and no one-hit KO.
> - **Game 2, turn 1:** Player A's Whimsicott blocked Player B's Tsareena's Triple Axel. **Why:** Whimsicott had 100% HP. The engine projected 110.9-132.8% damage (guaranteed OHKO), so the block avoided a possible knockout that turn.
>
> ### Lost actions
> - **Game 1, turn 2:** Player A's Scrafty used Knock Off into Player B's Kingambit. **Why:** It was blocked by Protect.
> - **Game 2, turn 1:** Player B's Infernape used Fake Out into Player A's Whimsicott. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Whole series:** Plan for Player B's Starmie next time. **Why:** Across the series it made 3 of the 8 knockouts against Player A (game 2: Scald on turn 6, game 2: Scald on turn 7, game 2: Psychic on turn 9).
> - **Whole series:** Plan for Player A's Metagross next time. **Why:** Across the series it made 3 of the 3 knockouts against Player B (game 1: Hammer Arm on turn 4, game 2: Psychic Fangs on turn 3, game 2: Psychic Fangs on turn 5).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*
>
> **Verified teamsheet and spread findings**
>
> - **Metagross (Player A)**: Metagross-Mega ability: Tough Claws; HP compatible native points: 0-13 (initial 0-32; 57.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 21: Drain Punch by Infernape into Metagross, 100% -> 67%; game 2 event 35: Sucker Punch by Kingambit into Metagross, 100% -> 45%; game 2 event 43: Scald by Starmie into Metagross, 45% -> 0%; SPD compatible native points: 0-12 (initial 0-32; 60.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 43: Scald by Starmie into Metagross, 45% -> 0%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Scrafty (Player A)**: HP compatible native points: 6-32 (initial 0-32; 18.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 17: Drain Punch by Infernape into Scrafty, 88% -> 23%; game 2 event 22: Play Rough by Tsareena into Scrafty, 100% -> 23%; ATK compatible native points: 21-32 (initial 0-32; 63.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 20: Knock Off by Scrafty into Tsareena, 100% -> 44%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Whimsicott (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Glimmora (Player A)**: HP compatible native points: 0-26 (initial 0-32; 18.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 48: Sucker Punch by Kingambit into Glimmora, 100% -> 55%; DEF compatible native points: 0-17 (initial 0-32; 45.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 48: Sucker Punch by Kingambit into Glimmora, 100% -> 55%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Ceruledge (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Swampert (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Golurk (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Infernape (Player B)**: ATK compatible native points: 1-32 (initial 0-32; 3.0% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 21: Drain Punch by Infernape into Metagross, 100% -> 67%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Kingambit (Player B)**: ATK compatible native points: 6-32 (initial 0-32; 18.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 48: Sucker Punch by Kingambit into Glimmora, 100% -> 55%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Tsareena (Player B)**: HP compatible native points: 0-11 (initial 0-32; 63.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 20: Knock Off by Scrafty into Tsareena, 100% -> 44%; DEF compatible native points: 0-10 (initial 0-32; 66.7% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 20: Knock Off by Scrafty into Tsareena, 100% -> 44%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Starmie (Player B)**: Starmie-Mega ability: Huge Power; SPA compatible native points: 17-32 (initial 0-32; 51.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 43: Scald by Starmie into Metagross, 45% -> 0%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Corviknight (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> IVs are fixed at 31. Bounds describe native Champions stat points, not legacy EVs.
>
> Independent attribute endpoints do not form one complete legal spread.
>
> This checkpoint has 15 eligible damage observations; 5 observations carry modeling limitations.
>
> The joint search remains incomplete; compatible bounds do not prove a unique original spread.

### bo3-series-mb-04-spread

Source: anonymized public series, screens, self_knockout, short, survived_on_1. Question: Analyze the original Champions stat-point spreads for both players across this BO3. Use only the public teamsheets, recorded battle events and verified damage calculations. For each Pokemon report the compatible native stat-point interval for HP, Atk, Def, SpA, SpD and Spe, and distinguish narrowed intervals from unresolved ones. State clearly when the replay does not contain enough information.

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

> ### Result
> Player A won the series (Player A vs Player B: 2-1).
> - **Game 1:** Player B won. Leads: Player A Alcremie-Rainbow-Swirl and Lycanroc-Dusk; Player B Lucario and Gliscor. Brought: Player A Alcremie-Rainbow-Swirl, Lycanroc-Dusk, Sneasler, Delphox; Player B Lucario, Gliscor, Floette-Eternal, Basculegion.
> - **Game 2:** Player A won. Leads: Player A Glalie and Sneasler; Player B Lucario and Abomasnow. Brought: Player A Glalie, Sneasler, Alcremie-Rainbow-Swirl, Lycanroc-Dusk; Player B Lucario, Abomasnow, Basculegion, Floette-Eternal.
> - **Game 3:** Player A won. Leads: Player A Alcremie-Rainbow-Swirl and Lycanroc-Dusk; Player B Lucario and Gliscor. Brought: Player A Alcremie-Rainbow-Swirl, Lycanroc-Dusk, Glalie, Sneasler; Player B Lucario, Gliscor, Floette-Eternal, Basculegion.
>
> None of the facts the app checked for this game answers this question, so no plays are shown. The app only lists facts it can check against the log and the damage engine.
>
> **Verified teamsheet and spread findings**
>
> - **Delphox (Player A)**: declared nature: Timid; declared/verified item: Delphoxite; declared/verified moves: HeatWave, HyperVoice, HelpingHand, Reflect; Delphox-Mega ability: Levitate; HP compatible native points: 0-9 (initial 0-32; 69.7% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 37: Rock Slide by Gliscor into Delphox, 100% -> 62%; DEF compatible native points: 0-6 (initial 0-32; 78.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 37: Rock Slide by Gliscor into Delphox, 100% -> 62%; SPA compatible native points: 8-32 (initial 0-32; 24.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 39: Heat Wave by Delphox into Basculegion, 100% -> 75%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Sneasler (Player A)**: declared nature: Jolly; declared/verified item: FocusSash; declared/verified moves: FakeOut, CloseCombat, DireClaw, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Alcremie-Rainbow-Swirl (Player A)**: declared nature: Calm; declared/verified item: Leftovers; declared/verified moves: Decorate, HelpingHand, LightScreen, AlluringVoice; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Glalie (Player A)**: declared nature: Jolly; declared/verified item: Glalitite; declared/verified moves: Explosion, Earthquake, Disable, IceShard; Glalie-Mega ability: Refrigerate; HP compatible native points: 0-12 (initial 0-32; 60.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 27: Last Respects by Basculegion into Glalie, 100% -> 43%; game 3 event 6: Rock Slide by Gliscor into Glalie, 100% -> 50%; ATK compatible native points: 15-32 (initial 0-32; 45.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 33: Earthquake by Glalie into Floette-Eternal, 100% -> 34%; DEF compatible native points: 0-8 (initial 0-32; 72.7% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 6: Rock Slide by Gliscor into Glalie, 100% -> 50%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Krookodile (Player A)**: declared nature: Jolly; declared/verified item: ExpertBelt; declared/verified moves: Earthquake, Crunch, CloseCombat, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Lycanroc-Dusk (Player A)**: declared nature: Jolly; declared/verified item: LifeOrb; declared/verified moves: Accelerock, IronHead, Crunch, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Floette-Eternal (Player B)**: declared nature: Modest; declared/verified item: Floettite; declared/verified moves: DazzlingGleam, CalmMind, Moonblast, Protect; Floette-Mega ability: Fairy Aura; HP compatible native points: 0-15 (initial 0-32; 51.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 33: Earthquake by Glalie into Floette-Eternal, 100% -> 34%; DEF compatible native points: 0-12 (initial 0-32; 60.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 33: Earthquake by Glalie into Floette-Eternal, 100% -> 34%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Lucario (Player B)**: declared nature: Impish; declared/verified item: KingsRock; declared/verified moves: HighJumpKick, BulletPunch, Protect, SwordsDance; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Basculegion (Player B)**: declared nature: Jolly; declared/verified item: ExpertBelt; declared/verified moves: FlipTurn, LastRespects, Protect, PhantomForce; HP compatible native points: 0-21 (initial 0-32; 33.3% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 39: Heat Wave by Delphox into Basculegion, 100% -> 75%; ATK compatible native points: 12-32 (initial 0-32; 36.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 27: Last Respects by Basculegion into Glalie, 100% -> 43%; DEF compatible native points: 0-20 (initial 0-32; 36.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 27: Crunch by Lycanroc-Dusk into Basculegion, 100% -> 0%; SPD compatible native points: 0-12 (initial 0-32; 60.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 39: Heat Wave by Delphox into Basculegion, 100% -> 75%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Abomasnow (Player B)**: declared nature: Bold; declared/verified item: FocusSash; declared/verified moves: Blizzard, GrassKnot, Substitute, LeechSeed; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Gliscor (Player B)**: declared nature: Adamant; declared/verified item: ScopeLens; declared/verified moves: RockSlide, Earthquake, Protect, DualWingbeat; ATK compatible native points: 23-32 (initial 0-32; 69.7% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 37: Rock Slide by Gliscor into Delphox, 100% -> 62%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Glimmora (Player B)**: declared nature: Timid; declared/verified item: Leftovers; declared/verified moves: Protect, PowerGem, SludgeBomb, EarthPower; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> IVs are fixed at 31. Bounds describe native Champions stat points, not legacy EVs.
>
> Independent attribute endpoints do not form one complete legal spread.
>
> This checkpoint has 37 eligible damage observations; 5 observations carry modeling limitations.
>
> The joint search remains incomplete; compatible bounds do not prove a unique original spread.

### bo3-series-mb-05-coach_series

Source: anonymized public series, charge_or_recharge, redirection, tailwind. Question: Coach both players after this series: what should each change in their leads, bring-four choices and move choices next time? Ground every recommendation in the games and say what the replays do not show.

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

> ### Result
> Player B won the series (Player A vs Player B: 1-2).
> - **Game 1:** Player A won. Leads: Player A Annihilape and Whimsicott; Player B Gliscor and Primarina. Brought: Player A Annihilape, Whimsicott, Vaporeon; Player B Gliscor, Primarina, Kangaskhan, Hydreigon.
> - **Game 2:** Player B won. Leads: Player A Delphox and Wyrdeer; Player B Ariados and Primarina. Brought: Player A Delphox, Wyrdeer, Whimsicott, Lycanroc-Dusk; Player B Ariados, Primarina, Kangaskhan.
> - **Game 3:** Player B won. Leads: Player A Whimsicott and Vaporeon; Player B Ariados and Hydreigon. Brought: Player A Whimsicott, Vaporeon, Annihilape, Lycanroc-Dusk; Player B Ariados, Hydreigon, Kangaskhan, Primarina.
>
> ### Key plays
> - **Game 1, turn 3:** Player B's Primarina used Moonblast: Player A's Vaporeon was knocked out from 19% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Game 1, turn 6:** Player A's Annihilape used Drain Punch: Player B's Hydreigon was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 1 and Player B had lost 3 Pokemon.
> - **Game 1, turn 7:** Player A's Annihilape used Drain Punch: Player B's Kangaskhan was knocked out from 66% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 1 and Player B had lost 4 Pokemon.
>
> ### Lost actions
> - **Game 1, turn 1:** Player A's Whimsicott used Energy Ball into Player B's Primarina. **Why:** It was blocked by Protect.
> - **Game 3, turn 3:** Player B's Kangaskhan used Fake Out into Player A's Whimsicott. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Whole series:** Plan for Player B's Primarina next time. **Why:** Across the series it made 4 of the 9 knockouts against Player A (game 1: Moonblast on turn 3, game 2: Moonblast on turn 5, game 2: Hyper Voice on turn 8, game 3: Moonblast on turn 6).
> - **Whole series:** Plan for Player A's Annihilape next time. **Why:** Across the series it made 3 of the 7 knockouts against Player B (game 1: Ice Punch on turn 5, game 1: Drain Punch on turn 6, game 1: Drain Punch on turn 7).
> - **Game 2, turn 1:** Lead option for Player B: Kangaskhan in place of Ariados, against the same opposing leads. **Why:** On turn 1, Ariados was in KO range from full HP. The strongest confirmed hit from either opposing lead would have done at most 47.6% to Kangaskhan.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*
>
> **Verified teamsheet and spread findings**
>
> - **Lycanroc-Dusk (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Whimsicott (Player A)**: SPA compatible native points: 3-32 (initial 0-32; 9.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 16: Energy Ball by Whimsicott into Primarina, 100% -> 34%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Annihilape (Player A)**: HP compatible native points: 0-12 (initial 0-32; 60.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 13: Foul Play by Ariados into Annihilape, 78% -> 0%; ATK compatible native points: 22-32 (initial 0-32; 66.7% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 13: Foul Play by Ariados into Annihilape, 78% -> 0%; DEF compatible native points: 0-6 (initial 0-32; 78.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 13: Foul Play by Ariados into Annihilape, 78% -> 0%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Vaporeon (Player A)**: SPA compatible native points: 10-32 (initial 0-32; 30.3% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 6: Muddy Water by Vaporeon into Hydreigon, 100% -> 80%; SPD compatible native points: 0-23 (initial 0-32; 27.3% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 13: Moonblast by Primarina into Vaporeon, 100% -> 55%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Delphox (Player A)**: Delphox-Mega ability: Levitate; HP compatible native points: 6-32 (initial 0-32; 18.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 16: Hyper Voice by Primarina into Delphox, 100% -> 73%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Wyrdeer (Player A)**: SPD compatible native points: 5-32 (initial 0-32; 15.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 13: Moonblast by Primarina into Vaporeon, 100% -> 55%; game 2 event 16: Hyper Voice by Primarina into Wyrdeer, 100% -> 87%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Kangaskhan (Player B)**: Kangaskhan-Mega ability: Parental Bond; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Hydreigon (Player B)**: HP compatible native points: 0-22 (initial 0-32; 30.3% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 6: Muddy Water by Vaporeon into Hydreigon, 100% -> 80%; SPD compatible native points: 0-18 (initial 0-32; 42.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 6: Muddy Water by Vaporeon into Hydreigon, 100% -> 80%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Gliscor (Player B)**: HP compatible native points: 2-31 (initial 0-32; 9.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 20: Ice Beam by Vaporeon into Gliscor, 100% -> 2%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Primarina (Player B)**: SPA compatible native points: 3-32 (initial 0-32; 9.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 13: Moonblast by Primarina into Vaporeon, 100% -> 55%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Aegislash (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Ariados (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> IVs are fixed at 31. Bounds describe native Champions stat points, not legacy EVs.
>
> Independent attribute endpoints do not form one complete legal spread.
>
> This checkpoint has 16 eligible damage observations; 27 observations carry modeling limitations.
>
> The joint search remains incomplete; compatible bounds do not prove a unique original spread.

### bo3-series-mb-06-spread

Source: anonymized public series, charge_or_recharge, sleep, survived_on_1, tailwind. Question: Analyze the original Champions stat-point spreads for both players across this BO3. Use only the public teamsheets, recorded battle events and verified damage calculations. For each Pokemon report the compatible native stat-point interval for HP, Atk, Def, SpA, SpD and Spe, and distinguish narrowed intervals from unresolved ones. State clearly when the replay does not contain enough information.

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

> ### Result
> Player B won the series (Player A vs Player B: 1-2).
> - **Game 1:** Player A won. Leads: Player A Sneasler and Gholdengo; Player B Garchomp and Aerodactyl. Brought: Player A Sneasler, Gholdengo, Pelipper, Swampert; Player B Garchomp, Aerodactyl, Charizard, Venusaur.
> - **Game 2:** Player B won. Leads: Player A Gholdengo and Sneasler; Player B Garchomp and Aerodactyl. Brought: Player A Gholdengo, Sneasler, Pelipper, Swampert; Player B Garchomp, Aerodactyl, Charizard, Venusaur.
> - **Game 3:** Player B won. Leads: Player A Pelipper and Swampert; Player B Aerodactyl and Garchomp. Brought: Player A Pelipper, Swampert, Gholdengo, Sneasler; Player B Aerodactyl, Garchomp, Charizard, Venusaur.
>
> None of the facts the app checked for this game answers this question, so no plays are shown. The app only lists facts it can check against the log and the damage engine.
>
> **Verified teamsheet and spread findings**
>
> - **Swampert (Player A)**: declared nature: Adamant; declared/verified item: Swampertite; declared/verified moves: WaveCrash, IcePunch, Earthquake, Protect; Swampert-Mega ability: Swift Swim; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Pelipper (Player A)**: declared nature: Bold; declared/verified item: FocusSash; declared/verified moves: Tailwind, Hurricane, WeatherBall, Protect; SPD compatible native points: 0-27 (initial 0-32; 15.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 22: Heat Wave by Charizard into Pelipper, 100% -> 51%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Sneasler (Player A)**: declared nature: Jolly; declared/verified item: WhiteHerb; declared/verified moves: DireClaw, FakeOut, CloseCombat, Protect; HP compatible native points: 1-19 (initial 0-32; 42.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 42: Heat Wave by Charizard into Sneasler, 100% -> 13%; ATK compatible native points: 6-32 (initial 0-32; 18.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 27: Fake Out by Sneasler into Charizard, 100% -> 80%; DEF compatible native points: 0-14 (initial 0-32; 54.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 19: Rock Slide by Aerodactyl into Sneasler, 87% -> 66%; SPD compatible native points: 0-13 (initial 0-32; 57.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 42: Heat Wave by Charizard into Sneasler, 100% -> 13%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Gholdengo (Player A)**: declared nature: Timid; declared/verified item: LifeOrb; declared/verified moves: MakeItRain, NastyPlot, ShadowBall, Protect; HP compatible native points: 0-23 (initial 0-32; 27.3% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 18: Rock Slide by Aerodactyl into Gholdengo, 100% -> 85%; DEF compatible native points: 0-17 (initial 0-32; 45.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 18: Rock Slide by Aerodactyl into Gholdengo, 100% -> 85%; SPA compatible native points: 28-32 (initial 0-32; 84.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 8: Make It Rain by Gholdengo into Garchomp, 86% -> 12%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Orthworm (Player A)**: declared nature: Impish; declared/verified item: SitrusBerry; declared/verified moves: ShedTail, BodyPress, HeavySlam, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Maushold-Four (Player A)**: declared nature: Jolly; declared/verified item: ChopleBerry; declared/verified moves: SuperFang, FollowMe, HelpingHand, Feint; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Garchomp (Player B)**: declared nature: Jolly; declared/verified item: YacheBerry; declared/verified moves: Earthquake, RockSlide, DragonClaw, Protect; HP compatible native points: 0-5 (initial 0-32; 81.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 8: Make It Rain by Gholdengo into Garchomp, 86% -> 12%; DEF compatible native points: 0-30 (initial 0-32; 6.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 5: Fake Out by Sneasler into Garchomp, 100% -> 86%; SPD compatible native points: 0-2 (initial 0-32; 90.9% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 8: Make It Rain by Gholdengo into Garchomp, 86% -> 12%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Aerodactyl (Player B)**: declared nature: Jolly; declared/verified item: FocusSash; declared/verified moves: Tailwind, RockSlide, WideGuard, Taunt; ATK compatible native points: 11-32 (initial 0-32; 33.3% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 18: Rock Slide by Aerodactyl into Gholdengo, 100% -> 85%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Charizard (Player B)**: declared nature: Timid; declared/verified item: CharizarditeY; declared/verified moves: HeatWave, Overheat, SolarBeam, Protect; Charizard-Mega-Y ability: Drought; HP compatible native points: 0-25 (initial 0-32; 21.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 27: Fake Out by Sneasler into Charizard, 100% -> 80%; game 3 event 34: Make It Rain by Gholdengo into Charizard, 100% -> 84%; DEF compatible native points: 0-16 (initial 0-32; 48.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 27: Fake Out by Sneasler into Charizard, 100% -> 80%; SPA compatible native points: 8-32 (initial 0-32; 24.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 42: Heat Wave by Charizard into Sneasler, 100% -> 13%; SPD compatible native points: 0-26 (initial 0-32; 18.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 34: Make It Rain by Gholdengo into Charizard, 100% -> 84%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Venusaur (Player B)**: declared nature: Modest; declared/verified item: SitrusBerry; declared/verified moves: GigaDrain, EarthPower, SleepPowder, Protect; HP compatible native points: 5-32 (initial 0-32; 15.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 34: Hurricane by Pelipper into Venusaur, 100% -> 31%; game 2 event 36: Ice Punch by Swampert into Venusaur, 100% -> 33%; game 3 event 34: Make It Rain by Gholdengo into Venusaur, 66% -> 36%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Empoleon (Player B)**: declared nature: Calm; declared/verified item: Leftovers; declared/verified moves: FlashCannon, IceBeam, IcyWind, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Mawile (Player B)**: declared nature: Adamant; declared/verified item: LifeOrb; declared/verified moves: PlayRough, SuckerPunch, KnockOff, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> IVs are fixed at 31. Bounds describe native Champions stat points, not legacy EVs.
>
> Independent attribute endpoints do not form one complete legal spread.
>
> This checkpoint has 49 eligible damage observations; 0 observations carry modeling limitations.
>
> The joint search remains incomplete; compatible bounds do not prove a unique original spread.

### bo3-series-mb-07-coach_series

Source: anonymized public series, charge_or_recharge, hazards, survived_on_1, tailwind. Question: Coach both players after this series: what should each change in their leads, bring-four choices and move choices next time? Ground every recommendation in the games and say what the replays do not show.

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

> ### Result
> Player A won the series (Player A vs Player B: 2-1).
> - **Game 1:** Player B won. Leads: Player A Rotom-Wash and Beedrill; Player B Aerodactyl and Kleavor. Brought: Player A Rotom-Wash, Beedrill, Sylveon, Dragapult; Player B Aerodactyl, Kleavor, Victreebel, Primarina.
> - **Game 2:** Player A won. Leads: Player A Rotom-Wash and Pinsir; Player B Aerodactyl and Primarina. Brought: Player A Rotom-Wash, Pinsir, Sylveon, Dragapult; Player B Aerodactyl, Primarina, Kleavor, Victreebel.
> - **Game 3:** Player A won. Leads: Player A Rotom-Wash and Pinsir; Player B Goodra and Kleavor. Brought: Player A Rotom-Wash, Pinsir, Sylveon, Dragapult; Player B Goodra, Kleavor, Aerodactyl, Primarina.
>
> ### Key plays
> - **Game 1, turn 2:** Player B's Aerodactyl used Rock Slide: Player A's Rotom-Wash lost 25% HP; Player A's Beedrill was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 0 Pokemon.
> - **Game 1, turn 7:** Player B's Primarina used Moonblast: Player A's Dragapult was knocked out from 62% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 3 and Player B had lost 3 Pokemon.
> - **Game 1, turn 7:** Player A's Sylveon used Hyper Beam: Player B's Primarina was knocked out from 34% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 3 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Game 1, turn 1:** Player B's Kleavor used Stone Axe into Player A's Beedrill. **Why:** It was blocked by Protect.
> - **Game 3, turn 5:** Player A's Sylveon used Hyper Voice into Player B's Primarina. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Whole series:** Plan for Player B's Kleavor next time. **Why:** Across the series it made 3 of the 7 knockouts against Player A (game 1: Stone Axe on turn 4, game 1: Stone Axe on turn 8, game 2: Stone Axe on turn 7).
> - **Game 1, turn 1:** Lead option for Player B: Primarina in place of Aerodactyl, against the same opposing leads. **Why:** On turn 1, Aerodactyl was in KO range from full HP. The strongest confirmed hit from either opposing lead would have done at most 20.9% to Primarina.
> - **Game 2, turn 1:** Lead option for Player B: Victreebel in place of Aerodactyl, against the same opposing leads. **Why:** On turn 1, Aerodactyl was in KO range from full HP. The strongest confirmed hit from either opposing lead would have done at most 35.9% to Victreebel.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*
>
> **Verified teamsheet and spread findings**
>
> - **Beedrill (Player A)**: Beedrill-Mega ability: Adaptability; DEF compatible native points: 0-24 (initial 0-32; 24.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 13: Rock Slide by Aerodactyl into Beedrill, 100% -> 0%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Sylveon (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Rotom-Wash (Player A)**: HP compatible native points: 0-4 (initial 0-32; 84.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 13: Rock Slide by Aerodactyl into Rotom-Wash, 100% -> 75%; game 1 event 14: Stone Axe by Kleavor into Rotom-Wash, 75% -> 28%; game 3 event 10: Dragon Pulse by Goodra into Rotom-Wash, 100% -> 37%; DEF compatible native points: 7-32 (initial 0-32; 21.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 14: Stone Axe by Kleavor into Rotom-Wash, 75% -> 28%; game 2 event 30: Stone Axe by Kleavor into Dragapult, 100% -> 30%; game 3 event 10: Dragon Pulse by Goodra into Rotom-Wash, 100% -> 37%; SPA compatible native points: 17-32 (initial 0-32; 51.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 18: Volt Switch by Rotom-Wash into Aerodactyl, 100% -> 8%; SPD compatible native points: 0-6 (initial 0-32; 78.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 10: Dragon Pulse by Goodra into Rotom-Wash, 100% -> 37%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Dragapult (Player A)**: HP compatible native points: 0-23 (initial 0-32; 27.3% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 30: Stone Axe by Kleavor into Dragapult, 100% -> 30%; DEF compatible native points: 0-12 (initial 0-32; 60.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 30: Stone Axe by Kleavor into Dragapult, 100% -> 30%; SPA compatible native points: 12-32 (initial 0-32; 36.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 29: Flamethrower by Dragapult into Victreebel, 100% -> 22%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Absol (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Pinsir (Player A)**: Pinsir-Mega ability: Aerilate; HP compatible native points: 0-20 (initial 0-32; 36.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 11: Moonblast by Primarina into Pinsir, 100% -> 28%; ATK compatible native points: 28-32 (initial 0-32; 84.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 14: Rock Slide by Pinsir into Kleavor, 100% -> 38%; SPD compatible native points: 0-15 (initial 0-32; 51.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 11: Moonblast by Primarina into Pinsir, 100% -> 28%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Aerodactyl (Player B)**: HP compatible native points: 2-16 (initial 0-32; 54.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 10: Rock Slide by Pinsir into Aerodactyl, 100% -> 35%; game 3 event 18: Volt Switch by Rotom-Wash into Aerodactyl, 100% -> 8%; DEF compatible native points: 0-18 (initial 0-32; 42.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 10: Rock Slide by Pinsir into Aerodactyl, 100% -> 35%; game 3 event 18: Volt Switch by Rotom-Wash into Aerodactyl, 100% -> 8%; SPD compatible native points: 0-10 (initial 0-32; 66.7% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 18: Volt Switch by Rotom-Wash into Aerodactyl, 100% -> 8%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Primarina (Player B)**: HP compatible native points: 1-32 (initial 0-32; 3.0% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 19: Volt Switch by Rotom-Wash into Primarina, 74% -> 20%; game 3 event 24: Hyper Voice by Sylveon into Primarina, 100% -> 46%; game 3 event 28: Hyper Voice by Sylveon into Primarina, 46% -> 7%; SPA compatible native points: 18-32 (initial 0-32; 54.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 18: Moonblast by Primarina into Rotom-Wash, 76% -> 3%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Kleavor (Player B)**: HP compatible native points: 1-5 (initial 0-32; 84.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 14: Rock Slide by Pinsir into Kleavor, 100% -> 38%; ATK compatible native points: 10-32 (initial 0-32; 30.3% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 30: Stone Axe by Kleavor into Dragapult, 100% -> 30%; DEF compatible native points: 0-2 (initial 0-32; 90.9% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 14: Rock Slide by Pinsir into Kleavor, 100% -> 38%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Goodra (Player B)**: DEF compatible native points: 0-23 (initial 0-32; 27.3% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 8: Rock Slide by Pinsir into Goodra, 100% -> 68%; SPA compatible native points: 25-32 (initial 0-32; 75.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 10: Dragon Pulse by Goodra into Rotom-Wash, 100% -> 37%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Starmie (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Victreebel (Player B)**: HP compatible native points: 0-21 (initial 0-32; 33.3% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 29: Flamethrower by Dragapult into Victreebel, 100% -> 22%; SPD compatible native points: 0-13 (initial 0-32; 57.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 29: Flamethrower by Dragapult into Victreebel, 100% -> 22%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> IVs are fixed at 31. Bounds describe native Champions stat points, not legacy EVs.
>
> Independent attribute endpoints do not form one complete legal spread.
>
> This checkpoint has 26 eligible damage observations; 19 observations carry modeling limitations.
>
> The joint search remains incomplete; compatible bounds do not prove a unique original spread.

### bo3-series-mb-08-spread

Source: anonymized public series, charge_or_recharge, disguise, short, survived_on_1, tailwind. Question: Analyze the original Champions stat-point spreads for both players across this BO3. Use only the public teamsheets, recorded battle events and verified damage calculations. For each Pokemon report the compatible native stat-point interval for HP, Atk, Def, SpA, SpD and Spe, and distinguish narrowed intervals from unresolved ones. State clearly when the replay does not contain enough information.

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

> ### Result
> Player B won the series (Player A vs Player B: 0-2).
> - **Game 1:** Player B won. Leads: Player A Floette-Eternal and Whimsicott; Player B Blastoise and Garchomp. Brought: Player A Floette-Eternal, Whimsicott, Ninetales, Arcanine-Hisui; Player B Blastoise, Garchomp, Mimikyu, Basculegion.
> - **Game 2:** Player B won. Leads: Player A Floette-Eternal and Farigiraf; Player B Greninja and Garchomp. Brought: Player A Floette-Eternal, Farigiraf, Ninetales, Arcanine-Hisui; Player B Greninja, Garchomp, Raichu.
>
> None of the facts the app checked for this game answers this question, so no plays are shown. The app only lists facts it can check against the log and the damage engine.
>
> **Verified teamsheet and spread findings**
>
> - **Floette-Eternal (Player A)**: declared nature: Modest; declared/verified item: Floettite; declared/verified moves: DazzlingGleam, Moonblast, LightofRuin, Protect; Floette-Mega ability: Fairy Aura; HP compatible native points: 0-3 (initial 0-32; 87.9% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 11: Water Pulse by Blastoise into Floette-Eternal, 100% -> 44%; SPA compatible native points: 32-32 (initial 0-32; 97.0% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 10: Dazzling Gleam by Floette-Eternal into Garchomp, 90% -> 9%; SPD compatible native points: 0-5 (initial 0-32; 81.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 11: Water Pulse by Blastoise into Floette-Eternal, 100% -> 44%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Whimsicott (Player A)**: declared nature: Timid; declared/verified item: FocusSash; declared/verified moves: Moonblast, Tailwind, Encore, Protect; DEF compatible native points: 0-25 (initial 0-32; 21.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 7: Iron Head by Garchomp into Whimsicott, 100% -> 1%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Grimmsnarl (Player A)**: declared nature: Impish; declared/verified item: LightClay; declared/verified moves: Reflect, LightScreen, SpiritBreak, PartingShot; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Farigiraf (Player A)**: declared nature: Bold; declared/verified item: SitrusBerry; declared/verified moves: Protect, Thunderbolt, TrickRoom, Psychic; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Arcanine-Hisui (Player A)**: declared nature: Jolly; declared/verified item: ChoiceScarf; declared/verified moves: FlareBlitz, HeadSmash, ExtremeSpeed, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Ninetales (Player A)**: declared nature: Calm; declared/verified item: Leftovers; declared/verified moves: SunnyDay, WeatherBall, SolarBeam, FakeTears; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Blastoise (Player B)**: declared nature: Modest; declared/verified item: Blastoisinite; declared/verified moves: WaterPulse, ShellSmash, WaterSpout, TerrainPulse; Blastoise-Mega ability: Mega Launcher; SPA compatible native points: 26-32 (initial 0-32; 78.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 11: Water Pulse by Blastoise into Floette-Eternal, 100% -> 44%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Garchomp (Player B)**: declared nature: Jolly; declared/verified item: LifeOrb; declared/verified moves: Earthquake, Outrage, RockSlide, IronHead; HP compatible native points: 1-3 (initial 0-32; 90.9% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 10: Dazzling Gleam by Floette-Eternal into Garchomp, 90% -> 9%; SPD compatible native points: 0-0 (initial 0-32; 97.0% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 10: Dazzling Gleam by Floette-Eternal into Garchomp, 90% -> 9%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Raichu (Player B)**: declared nature: Timid; declared/verified item: FocusSash; declared/verified moves: FakeOut, VoltSwitch, DazzlingGleam, Nuzzle; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Basculegion (Player B)**: declared nature: Adamant; declared/verified item: MysticWater; declared/verified moves: WaveCrash, LastRespects, AquaJet, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Greninja (Player B)**: declared nature: Timid; declared/verified item: Greninjite; declared/verified moves: DarkPulse, IceBeam, Extrasensory, HydroPump; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Mimikyu (Player B)**: declared nature: Adamant; declared/verified item: ExpertBelt; declared/verified moves: PlayRough, ShadowSneak, BurningJealousy, WoodHammer; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> IVs are fixed at 31. Bounds describe native Champions stat points, not legacy EVs.
>
> Independent attribute endpoints do not form one complete legal spread.
>
> This checkpoint has 7 eligible damage observations; 18 observations carry modeling limitations.
>
> The joint search remains incomplete; compatible bounds do not prove a unique original spread.

### bo3-series-mb-09-coach_series

Source: anonymized public series, charge_or_recharge, confusion, recoil_knockout, residual_knockout, taunt, trick_room. Question: Coach both players after this series: what should each change in their leads, bring-four choices and move choices next time? Ground every recommendation in the games and say what the replays do not show.

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

> ### Result
> Player A won the series (Player A vs Player B: 2-0).
> - **Game 1:** Player A won. Leads: Player A Charizard and Tyranitar; Player B Farigiraf and Milotic. Brought: Player A Charizard, Tyranitar, Venusaur, Dragapult; Player B Farigiraf, Milotic, Garchomp, Mawile.
> - **Game 2:** Player A won. Leads: Player A Charizard and Quaquaval; Player B Garchomp and Farigiraf. Brought: Player A Charizard, Quaquaval, Venusaur, Tyranitar; Player B Garchomp, Farigiraf, Milotic, Mawile.
>
> ### Key plays
> - **Game 1, turn 4:** Player A's Venusaur used Solar Beam: Player B's Milotic was knocked out from 75% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 0 and Player B had lost 2 Pokemon.
> - **Game 1, turn 6:** Player A's Charizard used Heat Wave: Player B's Farigiraf lost 46% HP; Player B's Mawile was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 1 and Player B had lost 3 Pokemon.
> - **Game 2, turn 5:** Player B's Mawile used Play Rough: Player A's Tyranitar was knocked out from 90% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 3 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Game 1, turn 1:** Player A's Tyranitar used Crunch into Player B's Farigiraf. **Why:** It was blocked by Protect.
> - **Game 1, turn 7:** Player B's Farigiraf used Psyshock into Player A's Dragapult. **Why:** The move missed. A miss is chance and does not make the choice wrong.
>
> ### What Player A and Player B could change
> - **Game 1, turn 5:** Player B's Farigiraf could have aimed Psyshock at Player A's Dragapult. **Why:** The engine projected 37.3-44.4% damage. The target had 21% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
> - **Game 1, turn 7:** Option for Player B's Farigiraf, which used Psyshock: Protect (confirmed in Farigiraf's moveset this game) would have blocked Charizard's Heat Wave (41.5%-48.7%, enough to KO from 3% HP). **Why:** Player A's Charizard knocked it out with Heat Wave later that turn.
> - **Game 2, turn 5:** Player A's Charizard could have aimed Heat Wave at Player B's Mawile. **Why:** The engine projected 122.3-145.2% damage. The target had 100% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*
>
> **Verified teamsheet and spread findings**
>
> - **Charizard (Player A)**: Charizard-Mega-Y ability: Drought; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Venusaur (Player A)**: HP compatible native points: 2-31 (initial 0-32; 9.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 38: Psyshock by Farigiraf into Venusaur, 79% -> 3%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Dragapult (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Tyranitar (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Quaquaval (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Camerupt (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Mawile (Player B)**: Mawile-Mega ability: Huge Power; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Farigiraf (Player B)**: SPD compatible native points: 3-32 (initial 0-32; 9.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 44: Heat Wave by Charizard into Farigiraf, 49% -> 3%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Garchomp (Player B)**: HP compatible native points: 5-31 (initial 0-32; 18.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 14: Crunch by Tyranitar into Garchomp, 100% -> 50%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Kangaskhan (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Milotic (Player B)**: HP compatible native points: 1-32 (initial 0-32; 3.0% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 13: Air Slash by Charizard into Milotic, 100% -> 63%; SPD compatible native points: 0-29 (initial 0-32; 9.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 13: Air Slash by Charizard into Milotic, 100% -> 63%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Lucario (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> IVs are fixed at 31. Bounds describe native Champions stat points, not legacy EVs.
>
> Independent attribute endpoints do not form one complete legal spread.
>
> This checkpoint has 11 eligible damage observations; 18 observations carry modeling limitations.
>
> The joint search remains incomplete; compatible bounds do not prove a unique original spread.

### bo3-series-mb-10-spread

Source: anonymized public series, encore, screens, survived_on_1, tailwind, taunt, wide_guard. Question: Analyze the original Champions stat-point spreads for both players across this BO3. Use only the public teamsheets, recorded battle events and verified damage calculations. For each Pokemon report the compatible native stat-point interval for HP, Atk, Def, SpA, SpD and Spe, and distinguish narrowed intervals from unresolved ones. State clearly when the replay does not contain enough information.

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

> ### Result
> Player A won the series (Player A vs Player B: 2-1).
> - **Game 1:** Player B won. Leads: Player A Pikachu and Primarina; Player B Whimsicott and Gliscor. Brought: Player A Pikachu, Primarina, Charizard, Venusaur; Player B Whimsicott, Gliscor, Scizor.
> - **Game 2:** Player A won. Leads: Player A Mr. Rime and Aerodactyl; Player B Whimsicott and Gliscor. Brought: Player A Mr. Rime, Aerodactyl, Primarina, Charizard; Player B Whimsicott, Gliscor, Scizor, Pyroar.
> - **Game 3:** Player A won. Leads: Player A Primarina and Pikachu; Player B Whimsicott and Scizor. Brought: Player A Primarina, Pikachu, Aerodactyl, Charizard; Player B Whimsicott, Scizor, Samurott-Hisui, Gliscor.
>
> None of the facts the app checked for this game answers this question, so no plays are shown. The app only lists facts it can check against the log and the damage engine.
>
> **Verified teamsheet and spread findings**
>
> - **Pikachu (Player A)**: declared nature: Timid; declared/verified item: LightBall; declared/verified moves: Electroweb, HelpingHand, FakeOut, Nuzzle; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Charizard (Player A)**: declared nature: Timid; declared/verified item: CharizarditeY; declared/verified moves: Overheat, HeatWave, ScorchingSands, Protect; Charizard-Mega-Y ability: Drought; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Aerodactyl (Player A)**: declared nature: Jolly; declared/verified item: FocusSash; declared/verified moves: Tailwind, RockSlide, WideGuard, Taunt; DEF compatible native points: 0-22 (initial 0-32; 30.3% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 12: Bullet Punch by Scizor into Aerodactyl, 100% -> 1%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Venusaur (Player A)**: declared nature: Timid; declared/verified item: SitrusBerry; declared/verified moves: SleepPowder, GigaDrain, HelpingHand, SunnyDay; DEF compatible native points: 0-31 (initial 0-32; 3.0% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 30: Bug Bite by Scizor into Venusaur, 77% -> 18%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Primarina (Player A)**: declared nature: Timid; declared/verified item: ChoiceScarf; declared/verified moves: HyperVoice, Moonblast, WeatherBall, FlipTurn; HP compatible native points: 0-5 (initial 0-32; 81.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 9: Bullet Punch by Scizor into Primarina, 100% -> 18%; DEF compatible native points: 0-3 (initial 0-32; 87.9% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 9: Bullet Punch by Scizor into Primarina, 100% -> 18%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Mr. Rime (Player A)**: declared nature: Timid; declared/verified item: ChartiBerry; declared/verified moves: Taunt, FakeOut, Haze, Psychic; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Glimmora (Player B)**: declared nature: Calm; declared/verified item: ShucaBerry; declared/verified moves: PowerGem, EarthPower, SpikyShield, SludgeBomb; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Whimsicott (Player B)**: declared nature: Modest; declared/verified item: FocusSash; declared/verified moves: Encore, Moonblast, LightScreen, Tailwind; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Scizor (Player B)**: declared nature: Adamant; declared/verified item: SitrusBerry; declared/verified moves: BulletPunch, BugBite, CloseCombat, Protect; ATK compatible native points: 26-32 (initial 0-32; 78.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 9: Bullet Punch by Scizor into Primarina, 100% -> 18%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Pyroar (Player B)**: declared nature: Modest; declared/verified item: Pyroarite; declared/verified moves: HeatWave, Overheat, SolarBeam, Protect; Pyroar-Mega ability: Fire Mane; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Gliscor (Player B)**: declared nature: Adamant; declared/verified item: HardStone; declared/verified moves: RockSlide, PsychicFangs, Protect, HighHorsepower; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Samurott-Hisui (Player B)**: declared nature: Jolly; declared/verified item: RindoBerry; declared/verified moves: CeaselessEdge, AquaCutter, SuckerPunch, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> IVs are fixed at 31. Bounds describe native Champions stat points, not legacy EVs.
>
> Independent attribute endpoints do not form one complete legal spread.
>
> This checkpoint has 16 eligible damage observations; 26 observations carry modeling limitations.
>
> The joint search remains incomplete; compatible bounds do not prove a unique original spread.

### bo3-series-mb-11-coach_series

Source: anonymized public series, disable, encore, sleep, survived_on_1, tailwind. Question: Coach both players after this series: what should each change in their leads, bring-four choices and move choices next time? Ground every recommendation in the games and say what the replays do not show.

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

> ### Result
> Player B won the series (Player A vs Player B: 1-2).
> - **Game 1:** Player A won. Leads: Player A Vileplume and Banette; Player B Umbreon and Swampert. Brought: Player A Vileplume, Banette, Farigiraf, Infernape; Player B Umbreon, Swampert, Pelipper, Clawitzer.
> - **Game 2:** Player B won. Leads: Player A Vileplume and Banette; Player B Pelipper and Umbreon. Brought: Player A Vileplume, Banette, Infernape, Primarina; Player B Pelipper, Umbreon, Clawitzer, Swampert.
> - **Game 3:** Player B won. Leads: Player A Vileplume and Banette; Player B Umbreon and Pelipper. Brought: Player A Vileplume, Banette, Farigiraf, Archaludon; Player B Umbreon, Pelipper, Clawitzer, Swampert.
>
> ### Key plays
> - **Game 1, turn 7:** Player A's Vileplume used Giga Drain: Player B's Swampert was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 7, Player A had lost 1 and Player B had lost 3 Pokemon.
> - **Game 2, turn 6:** Player B's Swampert used Earthquake: Player A's Vileplume was knocked out from 63% HP; Player A's Primarina was knocked out from 44% HP. **Why:** It was a knockout. By the end of turn 6, Player A had lost 3 and Player B had lost 1 Pokemon.
> - **Game 3, turn 10:** Player B's Swampert used Earthquake: Player B's Umbreon (its own partner) lost 33% HP; Player A's Archaludon was knocked out from 29% HP; Player A's Vileplume was knocked out from 51% HP. **Why:** It was a knockout. By the end of turn 10, Player A had lost 3 and Player B had lost 2 Pokemon.
>
> ### Lost actions
> - **Game 1, turn 3:** Player A's Banette used Disable. **Why:** The move failed.
> - **Game 2, turn 7:** Player A's Infernape used Fake Out into Player B's Pelipper. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Whole series:** Plan for Player B's Swampert next time. **Why:** Across the series it made 6 of the 9 knockouts against Player A (game 2: Earthquake on turn 6, game 2: Earthquake on turn 9, game 3: Earthquake on turn 8, game 3: Earthquake on turn 10).
> - **Whole series:** Plan for Player A's Vileplume next time. **Why:** Across the series it made 6 of the 7 knockouts against Player B (game 1: Sludge Bomb on turn 3, game 1: Giga Drain on turn 6, game 1: Giga Drain on turn 7, game 1: Giga Drain on turn 8, game 2: Giga Drain on turn 4, game 3: Giga Drain on turn 4).
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*
>
> **Verified teamsheet and spread findings**
>
> - **Farigiraf (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Archaludon (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Banette (Player A)**: Banette-Mega ability: Prankster; HP compatible native points: 6-32 (initial 0-32; 18.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 17: Snarl by Umbreon into Banette, 100% -> 82%; game 1 event 22: Snarl by Umbreon into Banette, 82% -> 64%; SPD compatible native points: 16-32 (initial 0-32; 48.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 17: Snarl by Umbreon into Banette, 100% -> 82%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Vileplume (Player A)**: SPA compatible native points: 12-32 (initial 0-32; 36.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 15: Giga Drain by Vileplume into Pelipper, 100% -> 40%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Primarina (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Infernape (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Swampert (Player B)**: Swampert-Mega ability: Swift Swim; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Floette-Eternal (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Umbreon (Player B)**: SPA compatible native points: 0-11 (initial 0-32; 63.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 17: Snarl by Umbreon into Banette, 100% -> 82%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Clawitzer (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Pelipper (Player B)**: HP compatible native points: 0-19 (initial 0-32; 39.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 15: Giga Drain by Vileplume into Pelipper, 100% -> 40%; SPD compatible native points: 0-12 (initial 0-32; 60.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 15: Giga Drain by Vileplume into Pelipper, 100% -> 40%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Jolteon (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> IVs are fixed at 31. Bounds describe native Champions stat points, not legacy EVs.
>
> Independent attribute endpoints do not form one complete legal spread.
>
> This checkpoint has 9 eligible damage observations; 39 observations carry modeling limitations.
>
> The joint search remains incomplete; compatible bounds do not prove a unique original spread.

### bo3-series-mb-12-spread

Source: anonymized public series, recoil_knockout, short, substitute, tailwind. Question: Analyze the original Champions stat-point spreads for both players across this BO3. Use only the public teamsheets, recorded battle events and verified damage calculations. For each Pokemon report the compatible native stat-point interval for HP, Atk, Def, SpA, SpD and Spe, and distinguish narrowed intervals from unresolved ones. State clearly when the replay does not contain enough information.

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

> ### Result
> Player B won the series (Player A vs Player B: 0-2).
> - **Game 1:** Player B won. Leads: Player A Incineroar and Meowscarada; Player B Politoed and Orthworm. Brought: Player A Incineroar, Meowscarada, Ninetales, Pyroar; Player B Politoed, Orthworm, Dragonite, Garchomp.
> - **Game 2:** Player B won. Leads: Player A Incineroar and Pyroar; Player B Politoed and Dragonite. Brought: Player A Incineroar, Pyroar, Meowscarada, Ninetales; Player B Politoed, Dragonite, Garchomp, Orthworm.
>
> None of the facts the app checked for this game answers this question, so no plays are shown. The app only lists facts it can check against the log and the damage engine.
>
> **Verified teamsheet and spread findings**
>
> - **Sneasler (Player A)**: declared nature: Adamant; declared/verified item: WhiteHerb; declared/verified moves: CloseCombat, FakeOut, DireClaw, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Incineroar (Player A)**: declared nature: Adamant; declared/verified item: SitrusBerry; declared/verified moves: FakeOut, PartingShot, CloseCombat, DarkestLariat; HP compatible native points: 0-27 (initial 0-32; 15.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 17: Earthquake by Garchomp into Incineroar, 100% -> 15%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Ninetales (Player A)**: declared nature: Bold; declared/verified item: HeatRock; declared/verified moves: Protect, Flamethrower, HelpingHand, Encore; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Pyroar (Player A)**: declared nature: Modest; declared/verified item: Pyroarite; declared/verified moves: HyperVoice, Flamethrower, SolarBeam, Protect; Pyroar-Mega ability: Fire Mane; SPA compatible native points: 29-32 (initial 0-32; 87.9% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 15: Hyper Voice by Pyroar into Dragonite, 94% -> 57%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Meowscarada (Player A)**: declared nature: Adamant; declared/verified item: LifeOrb; declared/verified moves: FlowerTrick, KnockOff, Uturn, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Lycanroc-Dusk (Player A)**: declared nature: Adamant; declared/verified item: FocusSash; declared/verified moves: Accelerock, RockSlide, StompingTantrum, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Dragonite (Player B)**: declared nature: Modest; declared/verified item: Dragoninite; declared/verified moves: Protect, DragonPulse, HeatWave, Tailwind; Dragonite-Mega ability: Multiscale; HP compatible native points: 0-7 (initial 0-32; 75.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 15: Hyper Voice by Pyroar into Dragonite, 94% -> 57%; SPD compatible native points: 0-3 (initial 0-32; 87.9% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 15: Hyper Voice by Pyroar into Dragonite, 94% -> 57%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Garchomp (Player B)**: declared nature: Jolly; declared/verified item: LifeOrb; declared/verified moves: DragonClaw, Protect, Earthquake, RockSlide; HP compatible native points: 0-29 (initial 0-32; 9.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 15: Hyper Voice by Pyroar into Garchomp, 100% -> 58%; SPD compatible native points: 0-14 (initial 0-32; 54.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 15: Hyper Voice by Pyroar into Garchomp, 100% -> 58%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Basculegion (Player B)**: declared nature: Adamant; declared/verified item: ChoiceScarf; declared/verified moves: LastRespects, AquaJet, WaveCrash, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Orthworm (Player B)**: declared nature: Impish; declared/verified item: SitrusBerry; declared/verified moves: ShedTail, BodyPress, HeavySlam, IronDefense; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Tinkaton (Player B)**: declared nature: Jolly; declared/verified item: ShucaBerry; declared/verified moves: GigatonHammer, FakeOut, Protect, PlayRough; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Politoed (Player B)**: declared nature: Calm; declared/verified item: Leftovers; declared/verified moves: Protect, WeatherBall, PerishSong, Encore; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> IVs are fixed at 31. Bounds describe native Champions stat points, not legacy EVs.
>
> Independent attribute endpoints do not form one complete legal spread.
>
> This checkpoint has 8 eligible damage observations; 22 observations carry modeling limitations.
>
> The joint search remains incomplete; compatible bounds do not prove a unique original spread.

### bo3-series-mb-13-coach_series

Source: anonymized public series, redirection, residual_knockout, short, survived_on_1, tailwind. Question: Coach both players after this series: what should each change in their leads, bring-four choices and move choices next time? Ground every recommendation in the games and say what the replays do not show.

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

> ### Result
> Player B won the series (Player A vs Player B: 1-2).
> - **Game 1:** Player B won. Leads: Player A Toxicroak and Skeledirge; Player B Whimsicott and Eelektross. Brought: Player A Toxicroak, Skeledirge, Pelipper, Starmie; Player B Whimsicott, Eelektross, Tauros-Paldea-Blaze, Volcarona.
> - **Game 2:** Player A won. Leads: Player A Toxicroak and Pelipper; Player B Whimsicott and Eelektross. Brought: Player A Toxicroak, Pelipper, Starmie; Player B Whimsicott, Eelektross, Tauros-Paldea-Blaze, Volcarona.
> - **Game 3:** Player B won. Leads: Player A Toxicroak and Pelipper; Player B Eelektross and Whimsicott. Brought: Player A Toxicroak, Pelipper, Maushold, Starmie; Player B Eelektross, Whimsicott, Volcarona, Tauros-Paldea-Blaze.
>
> ### Lost actions
> - **Game 3, turn 2:** Player A's Maushold used Population Bomb into Player B's Eelektross. **Why:** The move missed. A miss is chance and does not make the choice wrong.
>
> ### What Player A and Player B could change
> - **Whole series:** Plan for Player B's Eelektross next time. **Why:** Across the series it made 3 of the 9 knockouts against Player A (game 1: Muddy Water on turn 4, game 1: Volt Switch on turn 6, game 3: Discharge on turn 2).
> - **Whole series:** Plan for Player A's Pelipper next time. **Why:** Across the series it made 3 of the 8 knockouts against Player B (game 1: Surf on turn 3, game 2: Hurricane on turn 2, game 2: Surf on turn 3).
> - **Game 1, turn 3:** Option for Player B's Tauros-Paldea-Blaze, which used Rock Slide: Switching Tauros-Paldea-Blaze out to Whimsicott would have taken at most 29.9% (the strongest confirmed hit of either opponent: Pelipper's Surf), keeping more than half of its HP, instead of risking a KO on Tauros-Paldea-Blaze. **Why:** Player A's Pelipper knocked it out with Surf later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*
>
> **Verified teamsheet and spread findings**
>
> - **Absol (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Starmie (Player A)**: Starmie-Mega ability: Huge Power; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Pelipper (Player A)**: HP compatible native points: 4-32 (initial 0-32; 12.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 24: Rock Slide by Tauros-Paldea-Blaze into Pelipper, 100% -> 53%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Maushold (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Skeledirge (Player A)**: DEF compatible native points: 6-32 (initial 0-32; 18.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 19: Earthquake by Tauros-Paldea-Blaze into Skeledirge, 100% -> 54%; game 2 event 25: Rock Slide by Tauros-Paldea-Blaze into Toxicroak, 100% -> 69%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Toxicroak (Player A)**: HP compatible native points: 0-10 (initial 0-32; 66.7% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 12: Volt Switch by Eelektross into Toxicroak, 90% -> 25%; game 2 event 25: Rock Slide by Tauros-Paldea-Blaze into Toxicroak, 100% -> 69%; DEF compatible native points: 0-6 (initial 0-32; 78.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 25: Rock Slide by Tauros-Paldea-Blaze into Toxicroak, 100% -> 69%; SPD compatible native points: 0-10 (initial 0-32; 66.7% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 12: Volt Switch by Eelektross into Toxicroak, 90% -> 25%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Whimsicott (Player B)**: HP compatible native points: 4-32 (initial 0-32; 12.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 8: Fake Out by Toxicroak into Whimsicott, 100% -> 79%; SPD compatible native points: 0-27 (initial 0-32; 15.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 8: Fake Out by Toxicroak into Whimsicott, 100% -> 79%; game 3 event 8: Discharge by Eelektross into Whimsicott, 100% -> 75%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Spiritomb (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Eelektross (Player B)**: Eelektross-Mega ability: Eelevate; HP compatible native points: 4-31 (initial 0-32; 15.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 21: Shadow Ball by Skeledirge into Eelektross, 100% -> 50%; game 1 event 35: Fake Out by Toxicroak into Eelektross, 50% -> 36%; game 2 event 14: Close Combat by Toxicroak into Eelektross, 100% -> 30%; SPA compatible native points: 12-32 (initial 0-32; 36.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 12: Volt Switch by Eelektross into Toxicroak, 90% -> 25%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Tauros-Paldea-Blaze (Player B)**: ATK compatible native points: 20-32 (initial 0-32; 60.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 25: Rock Slide by Tauros-Paldea-Blaze into Toxicroak, 100% -> 69%; SPD compatible native points: 0-28 (initial 0-32; 12.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 14: Torch Song by Skeledirge into Tauros-Paldea-Blaze, 88% -> 63%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Falinks (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Volcarona (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> IVs are fixed at 31. Bounds describe native Champions stat points, not legacy EVs.
>
> Independent attribute endpoints do not form one complete legal spread.
>
> This checkpoint has 31 eligible damage observations; 13 observations carry modeling limitations.
>
> The joint search remains incomplete; compatible bounds do not prove a unique original spread.

### bo3-series-mb-14-spread

Source: anonymized public series, charge_or_recharge, short, survived_on_1, tailwind. Question: Analyze the original Champions stat-point spreads for both players across this BO3. Use only the public teamsheets, recorded battle events and verified damage calculations. For each Pokemon report the compatible native stat-point interval for HP, Atk, Def, SpA, SpD and Spe, and distinguish narrowed intervals from unresolved ones. State clearly when the replay does not contain enough information.

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

> ### Result
> Player A won the series (Player A vs Player B: 2-0).
> - **Game 1:** Player A won. Leads: Player A Staraptor and Arcanine-Hisui; Player B Garchomp and Samurott-Hisui. Brought: Player A Staraptor, Arcanine-Hisui, Sylveon, Raichu; Player B Garchomp, Samurott-Hisui, Pelipper, Eelektross.
> - **Game 2:** Player A won. Leads: Player A Staraptor and Arcanine-Hisui; Player B Pelipper and Eelektross. Brought: Player A Staraptor, Arcanine-Hisui, Raichu, Sylveon; Player B Pelipper, Eelektross, Garchomp, Metagross.
>
> None of the facts the app checked for this game answers this question, so no plays are shown. The app only lists facts it can check against the log and the damage engine.
>
> **Verified teamsheet and spread findings**
>
> - **Farigiraf (Player A)**: declared nature: Calm; declared/verified item: SitrusBerry; declared/verified moves: Psychic, HelpingHand, TrickRoom, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Arcanine-Hisui (Player A)**: declared nature: Jolly; declared/verified item: FocusSash; declared/verified moves: FlareBlitz, ExtremeSpeed, HeadSmash, Protect; ATK compatible native points: 22-32 (initial 0-32; 66.7% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 14: Head Smash by Arcanine-Hisui into Samurott-Hisui, 100% -> 4%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Sylveon (Player A)**: declared nature: Modest; declared/verified item: FairyFeather; declared/verified moves: HyperVoice, HyperBeam, QuickAttack, Protect; HP compatible native points: 2-26 (initial 0-32; 24.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 33: Discharge by Eelektross into Sylveon, 100% -> 71%; game 2 event 36: Iron Head by Metagross into Sylveon, 100% -> 2%; SPA compatible native points: 12-32 (initial 0-32; 36.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 35: Hyper Voice by Sylveon into Metagross, 70% -> 40%; SPD compatible native points: 0-21 (initial 0-32; 33.3% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 33: Discharge by Eelektross into Sylveon, 100% -> 71%; game 2 event 36: Iron Head by Metagross into Sylveon, 100% -> 2%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Staraptor (Player A)**: declared nature: Jolly; declared/verified item: Staraptite; declared/verified moves: DualWingbeat, CloseCombat, Tailwind, Protect; HP compatible native points: 0-30 (initial 0-32; 6.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 8: Aqua Cutter by Samurott-Hisui into Staraptor, 100% -> 55%; game 1 event 9: Rock Slide by Garchomp into Staraptor, 55% -> 12%; game 2 event 25: Rock Slide by Garchomp into Staraptor, 69% -> 28%; DEF compatible native points: 0-16 (initial 0-32; 48.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 8: Aqua Cutter by Samurott-Hisui into Staraptor, 100% -> 55%; SPD compatible native points: 0-25 (initial 0-32; 21.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 22: Giga Drain by Eelektross into Staraptor, 100% -> 69%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Raichu (Player A)**: declared nature: Timid; declared/verified item: RaichuniteY; declared/verified moves: FakeOut, ZapCannon, FocusBlast, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Kingambit (Player A)**: declared nature: Adamant; declared/verified item: LifeOrb; declared/verified moves: KowtowCleave, SwordsDance, SuckerPunch, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Eelektross (Player B)**: declared nature: Modest; declared/verified item: Eelektrossite; declared/verified moves: Protect, Discharge, Thunder, GigaDrain; Eelektross-Mega ability: Eelevate; HP compatible native points: 0-11 (initial 0-32; 63.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 21: Head Smash by Arcanine-Hisui into Eelektross, 100% -> 1%; DEF compatible native points: 0-7 (initial 0-32; 75.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 21: Head Smash by Arcanine-Hisui into Eelektross, 100% -> 1%; SPA compatible native points: 8-32 (initial 0-32; 24.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 33: Discharge by Eelektross into Sylveon, 100% -> 71%; game 2 event 36: Iron Head by Metagross into Sylveon, 100% -> 2%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Pelipper (Player B)**: declared nature: Timid; declared/verified item: SitrusBerry; declared/verified moves: Hurricane, Protect, Tailwind, Soak; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Garchomp (Player B)**: declared nature: Jolly; declared/verified item: LifeOrb; declared/verified moves: Protect, Earthquake, DragonClaw, RockSlide; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Metagross (Player B)**: declared nature: Adamant; declared/verified item: Metagrossite; declared/verified moves: Protect, IcePunch, PsychicFangs, IronHead; HP compatible native points: 0-22 (initial 0-32; 30.3% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 35: Hyper Voice by Sylveon into Metagross, 70% -> 40%; SPD compatible native points: 0-15 (initial 0-32; 51.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 35: Hyper Voice by Sylveon into Metagross, 70% -> 40%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Tsareena (Player B)**: declared nature: Adamant; declared/verified item: WideLens; declared/verified moves: Protect, PowerWhip, TripleAxel, HighJumpKick; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Samurott-Hisui (Player B)**: declared nature: Jolly; declared/verified item: ChoiceScarf; declared/verified moves: NightSlash, AquaJet, AquaCutter, SacredSword; HP compatible native points: 0-11 (initial 0-32; 63.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 14: Head Smash by Arcanine-Hisui into Samurott-Hisui, 100% -> 4%; ATK compatible native points: 7-32 (initial 0-32; 21.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 8: Aqua Cutter by Samurott-Hisui into Staraptor, 100% -> 55%; DEF compatible native points: 0-7 (initial 0-32; 75.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 14: Head Smash by Arcanine-Hisui into Samurott-Hisui, 100% -> 4%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> IVs are fixed at 31. Bounds describe native Champions stat points, not legacy EVs.
>
> Independent attribute endpoints do not form one complete legal spread.
>
> This checkpoint has 24 eligible damage observations; 0 observations carry modeling limitations.
>
> The joint search remains incomplete; compatible bounds do not prove a unique original spread.

### bo3-series-mb-15-coach_series

Source: anonymized public series, screens. Question: Coach both players after this series: what should each change in their leads, bring-four choices and move choices next time? Ground every recommendation in the games and say what the replays do not show.

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

> ### Result
> Player A won the series (Player A vs Player B: 2-0).
> - **Game 1:** Player A won. Leads: Player A Hawlucha and Snorlax; Player B Forretress and Scizor. Brought: Player A Hawlucha, Snorlax, Abomasnow; Player B Forretress, Scizor, Volcarona, Araquanid.
> - **Game 2:** Player A won. Leads: Player A Arcanine and Hawlucha; Player B Scizor and Beedrill. Brought: Player A Arcanine, Hawlucha, Snorlax, Abomasnow; Player B Scizor, Beedrill, Heracross, Forretress.
>
> ### Key plays
> - **Game 1, turn 1:** Player A's Snorlax used Fissure: Player B's Scizor was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 1, Player A had lost 0 and Player B had lost 1 Pokemon.
> - **Game 1, turn 2:** Player A's Snorlax used Fissure: Player B's Volcarona was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 0 and Player B had lost 2 Pokemon.
> - **Game 2, turn 5:** Player B's Forretress used Double-Edge: Player A's Arcanine was knocked out from 18% HP. **Why:** It was a knockout. By the end of turn 5, Player A had lost 1 and Player B had lost 3 Pokemon.
>
> ### Lost actions
> - **Game 1, turn 3:** Player B's Araquanid used Hydro Pump into Player A's Snorlax. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Whole series:** Plan for Player B's Forretress next time. **Why:** Across the series it made 2 of the 2 knockouts against Player A (game 1: Iron Head on turn 5, game 2: Double-Edge on turn 5).
> - **Whole series:** Plan for Player A's Snorlax next time. **Why:** Across the series it made 4 of the 8 knockouts against Player B (game 1: Fissure on turn 1, game 1: Fissure on turn 2, game 1: Fissure on turn 4, game 2: Fissure on turn 5).
> - **Game 2, turn 3:** Player A's Hawlucha could have aimed Flying Press at Player B's Heracross. **Why:** The engine projected 118.5-141.4% damage. The target had 94% HP. With the set it assumed, every damage roll was a knockout if the move hit. The move used knocked out no opponent.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*
>
> **Verified teamsheet and spread findings**
>
> - **Hawlucha (Player A)**: Hawlucha-Mega ability: Limber; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Snorlax (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Clefable (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Arcanine (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Gliscor (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Abomasnow (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Scizor (Player B)**: Scizor-Mega ability: Technician; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Araquanid (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Volcarona (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Heracross (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Beedrill (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Forretress (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> IVs are fixed at 31. Bounds describe native Champions stat points, not legacy EVs.
>
> Independent attribute endpoints do not form one complete legal spread.
>
> This checkpoint has 2 eligible damage observations; 36 observations carry modeling limitations.
>
> The joint search remains incomplete; compatible bounds do not prove a unique original spread.

### bo3-series-mc-01-spread

Source: anonymized public series, charge_or_recharge, confusion, recoil_knockout, short, terrain, wide_guard. Question: Analyze the original Champions stat-point spreads for both players across this BO3. Use only the public teamsheets, recorded battle events and verified damage calculations. For each Pokemon report the compatible native stat-point interval for HP, Atk, Def, SpA, SpD and Spe, and distinguish narrowed intervals from unresolved ones. State clearly when the replay does not contain enough information.

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

> ### Result
> Player B won the series (Player A vs Player B: 0-2).
> - **Game 1:** Player B won. Leads: Player A Raichu and Basculegion-F; Player B Rillaboom and Floette-Eternal. Brought: Player A Raichu, Basculegion-F, Golisopod, Pelipper; Player B Rillaboom, Floette-Eternal, Sneasler.
> - **Game 2:** Player B won. Leads: Player A Golisopod and Pelipper; Player B Rillaboom and Floette-Eternal. Brought: Player A Golisopod, Pelipper, Basculegion-F, Archaludon; Player B Rillaboom, Floette-Eternal, Sneasler, Basculegion.
>
> None of the facts the app checked for this game answers this question, so no plays are shown. The app only lists facts it can check against the log and the damage engine.
>
> **Verified teamsheet and spread findings**
>
> - **Archaludon (Player A)**: declared nature: Calm; declared/verified item: Leftovers; declared/verified moves: Protect, ElectroShot, Snarl, DragonPulse; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Golisopod (Player A)**: declared nature: Adamant; declared/verified item: Golisopite; declared/verified moves: Protect, IronHead, SuckerPunch, LeechLife; Golisopod-Mega ability: Tough Claws; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Raichu (Player A)**: declared nature: Jolly; declared/verified item: RaichuniteX; declared/verified moves: VoltTackle, VoltSwitch, FakeOut, Protect; Raichu-Mega-X ability: Electric Surge; HP compatible native points: 1-32 (initial 0-32; 3.0% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 12: Dazzling Gleam by Floette-Eternal into Raichu, 100% -> 49%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Pelipper (Player A)**: declared nature: Bold; declared/verified item: DampRock; declared/verified moves: WideGuard, WeatherBall, HelpingHand, Hurricane; HP compatible native points: 1-32 (initial 0-32; 3.0% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 26: Dazzling Gleam by Floette-Eternal into Pelipper, 100% -> 38%; game 2 event 13: Dazzling Gleam by Floette-Eternal into Pelipper, 100% -> 44%; SPD compatible native points: 10-32 (initial 0-32; 30.3% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 12: Dazzling Gleam by Floette-Eternal into Basculegion-F, 100% -> 40%; game 2 event 13: Dazzling Gleam by Floette-Eternal into Pelipper, 100% -> 44%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Basculegion-F (Player A)**: declared nature: Modest; declared/verified item: FocusSash; declared/verified moves: Protect, MuddyWater, IceBeam, ShadowBall; HP compatible native points: 0-20 (initial 0-32; 36.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 12: Dazzling Gleam by Floette-Eternal into Basculegion-F, 100% -> 40%; SPD compatible native points: 0-8 (initial 0-32; 72.7% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 12: Dazzling Gleam by Floette-Eternal into Basculegion-F, 100% -> 40%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Sneasler (Player A)**: declared nature: Adamant; declared/verified item: ElectricSeed; declared/verified moves: Protect, CloseCombat, PoisonJab, SwordsDance; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Floette-Eternal (Player B)**: declared nature: Modest; declared/verified item: Floettite; declared/verified moves: DrainingKiss, DazzlingGleam, CalmMind, Protect; Floette-Mega ability: Fairy Aura; SPA compatible native points: 15-32 (initial 0-32; 45.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 12: Dazzling Gleam by Floette-Eternal into Basculegion-F, 100% -> 40%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Salamence (Player B)**: declared nature: Modest; declared/verified item: Salamencite; declared/verified moves: HyperVoice, DracoMeteor, Tailwind, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Incineroar (Player B)**: declared nature: Careful; declared/verified item: SitrusBerry; declared/verified moves: FakeOut, FlareBlitz, Taunt, PartingShot; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Sneasler (Player B)**: declared nature: Jolly; declared/verified item: WhiteHerb; declared/verified moves: FakeOut, CloseCombat, DireClaw, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Rillaboom (Player B)**: declared nature: Adamant; declared/verified item: LifeOrb; declared/verified moves: FakeOut, WoodHammer, GrassyGlide, HighHorsepower; HP compatible native points: 1-31 (initial 0-32; 6.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 14: Hurricane by Pelipper into Rillaboom, 100% -> 11%; SPD compatible native points: 0-26 (initial 0-32; 18.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 13: Ice Beam by Basculegion-F into Rillaboom, 87% -> 20%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Basculegion (Player B)**: declared nature: Adamant; declared/verified item: FocusSash; declared/verified moves: Liquidation, LastRespects, AquaJet, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> IVs are fixed at 31. Bounds describe native Champions stat points, not legacy EVs.
>
> Independent attribute endpoints do not form one complete legal spread.
>
> This checkpoint has 15 eligible damage observations; 18 observations carry modeling limitations.
>
> The joint search remains incomplete; compatible bounds do not prove a unique original spread.

### bo3-series-mc-02-coach_series

Source: anonymized public series, redirection, residual_knockout, survived_on_1, tailwind, terrain. Question: Coach both players after this series: what should each change in their leads, bring-four choices and move choices next time? Ground every recommendation in the games and say what the replays do not show.

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

> ### Result
> Player A won the series (Player A vs Player B: 2-1).
> - **Game 1:** Player B won. Leads: Player A Floette-Eternal and Rillaboom; Player B Excadrill and Sinistcha. Brought: Player A Floette-Eternal, Rillaboom, Kingambit, Arcanine-Hisui; Player B Excadrill, Sinistcha, Tyranitar, Staraptor.
> - **Game 2:** Player A won. Leads: Player A Kingambit and Rillaboom; Player B Excadrill and Sinistcha. Brought: Player A Kingambit, Rillaboom, Salamence, Arcanine-Hisui; Player B Excadrill, Sinistcha, Staraptor, Tyranitar.
> - **Game 3:** Player A won. Leads: Player A Rillaboom and Kingambit; Player B Excadrill and Milotic. Brought: Player A Rillaboom, Kingambit, Salamence, Arcanine-Hisui; Player B Excadrill, Milotic, Staraptor, Tyranitar.
>
> ### Key plays
> - **Game 1, turn 2:** Player A's Floette-Eternal used Dazzling Gleam: Player B's Excadrill was knocked out from 28% HP; Player B's Tyranitar lost 73% HP. **Why:** It was a knockout. By the end of turn 2, Player A had lost 1 and Player B had lost 1 Pokemon.
> - **Game 1, turn 3:** Player B's Staraptor used Brave Bird: Player A's Rillaboom was knocked out from 79% HP. **Why:** It was a knockout. By the end of turn 3, Player A had lost 2 and Player B had lost 1 Pokemon.
> - **Game 1, turn 4:** Player B's Tyranitar used Low Kick: Player A's Kingambit was knocked out from 100% HP. **Why:** It was a knockout. By the end of turn 4, Player A had lost 3 and Player B had lost 1 Pokemon.
>
> ### Lost actions
> - **Game 1, turn 1:** Player A's Rillaboom used Fake Out into Player B's Excadrill. **Why:** It was blocked by Protect.
> - **Game 3, turn 3:** Player B's Tyranitar used Low Kick into Player A's Kingambit. **Why:** It was blocked by Protect.
>
> ### What Player A and Player B could change
> - **Whole series:** Plan for Player B's Tyranitar next time. **Why:** Across the series it made 3 of the 8 knockouts against Player A (game 1: Low Kick on turn 4, game 1: Low Kick on turn 6, game 2: Rock Slide on turn 5).
> - **Whole series:** Plan for Player A's Arcanine-Hisui next time. **Why:** Across the series it made 4 of the 11 knockouts against Player B (game 1: Extreme Speed on turn 6, game 2: Head Smash on turn 4, game 3: Head Smash on turn 9, game 3: Head Smash on turn 10).
> - **Game 1, turn 3:** Option for Player A's Rillaboom, which used Grassy Glide: Switching Rillaboom out to Arcanine-Hisui would have taken at most 37.8% (the strongest confirmed hit of either opponent: Staraptor's Brave Bird), keeping more than half of its HP, instead of risking a KO on Rillaboom. **Why:** Player B's Staraptor knocked it out with Brave Bird later that turn.
>
> *Projections use the sets the log reveals and the most common set for the rest. Each option changes one action: it does not predict what the opponent would have done next.*
>
> **Verified teamsheet and spread findings**
>
> - **Salamence (Player A)**: Salamence-Mega ability: Aerilate; SPA compatible native points: 0-31 (initial 0-32; 3.0% fewer possibilities); related certified hits; they may constrain the interval jointly: game 2 event 32: Hyper Voice by Salamence into Excadrill, 6% -> 0%; game 2 event 32: Hyper Voice by Salamence into Tyranitar, 100% -> 89%; game 3 event 53: Dragon Pulse by Salamence into Milotic, 62% -> 41%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Arcanine-Hisui (Player A)**: HP compatible native points: 0-29 (initial 0-32; 9.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 42: Rock Slide by Tyranitar into Arcanine-Hisui, 100% -> 35%; game 3 event 54: Knock Off by Tyranitar into Arcanine-Hisui, 100% -> 41%; DEF compatible native points: 0-20 (initial 0-32; 36.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 42: Low Kick by Tyranitar into Arcanine-Hisui, 83% -> 1%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Floette-Eternal (Player A)**: Floette-Mega ability: Fairy Aura; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Rillaboom (Player A)**: ATK compatible native points: 16-32 (initial 0-32; 48.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 53: Grassy Glide by Rillaboom into Tyranitar, 100% -> 1%; SPD compatible native points: 1-32 (initial 0-32; 3.0% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 7: Matcha Gotcha by Sinistcha into Rillaboom, 100% -> 84%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Kingambit (Player A)**: DEF compatible native points: 0-28 (initial 0-32; 12.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 11: High Horsepower by Excadrill into Kingambit, 91% -> 1%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Glimmora (Player A)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Tyranitar (Player B)**: HP compatible native points: 1-18 (initial 0-32; 45.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 53: Grassy Glide by Rillaboom into Tyranitar, 100% -> 1%; ATK compatible native points: 1-32 (initial 0-32; 3.0% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 42: Low Kick by Tyranitar into Arcanine-Hisui, 83% -> 1%; DEF compatible native points: 0-12 (initial 0-32; 60.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 53: Grassy Glide by Rillaboom into Tyranitar, 100% -> 1%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Excadrill (Player B)**: HP compatible native points: 0-20 (initial 0-32; 36.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 16: Grassy Glide by Rillaboom into Excadrill, 100% -> 49%; ATK compatible native points: 1-32 (initial 0-32; 3.0% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 11: High Horsepower by Excadrill into Kingambit, 91% -> 1%; DEF compatible native points: 0-8 (initial 0-32; 72.7% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 16: Grassy Glide by Rillaboom into Excadrill, 100% -> 49%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Milotic (Player B)**: DEF compatible native points: 2-32 (initial 0-32; 6.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 53: Grassy Glide by Rillaboom into Tyranitar, 100% -> 1%; game 3 event 42: Fake Out by Rillaboom into Milotic, 80% -> 63%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Sinistcha (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Staraptor (Player B)**: Staraptor-Mega ability: Contrary; HP compatible native points: 6-29 (initial 0-32; 27.3% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 39: Hyper Voice by Salamence into Staraptor, 100% -> 38%; game 3 event 36: Hyper Voice by Salamence into Staraptor, 57% -> 14%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Gholdengo (Player B)**: no original stat-point interval narrowed here; the full spread remains unresolved.
>
> IVs are fixed at 31. Bounds describe native Champions stat points, not legacy EVs.
>
> Independent attribute endpoints do not form one complete legal spread.
>
> This checkpoint has 47 eligible damage observations; 0 observations carry modeling limitations.
>
> The joint search remains incomplete; compatible bounds do not prove a unique original spread.

### bo3-series-mc-03-spread

Source: anonymized public series, mirror, redirection, short, survived_on_1, terrain. Question: Analyze the original Champions stat-point spreads for both players across this BO3. Use only the public teamsheets, recorded battle events and verified damage calculations. For each Pokemon report the compatible native stat-point interval for HP, Atk, Def, SpA, SpD and Spe, and distinguish narrowed intervals from unresolved ones. State clearly when the replay does not contain enough information.

Checks: contradictions none; warnings none; narrative-validation rejections 0; figures outside evidence none; fallback notice False.

> ### Result
> Player B won the series (Player A vs Player B: 1-2).
> - **Game 1:** Player A won. Leads: Player A Salamence and Sneasler; Player B Armarouge and Raichu. Brought: Player A Salamence, Sneasler, Rillaboom, Basculegion; Player B Armarouge, Raichu, Indeedee-F, Basculegion.
> - **Game 2:** Player B won. Leads: Player A Floette-Eternal and Sneasler; Player B Kingambit and Armarouge. Brought: Player A Floette-Eternal, Sneasler, Rillaboom, Basculegion; Player B Kingambit, Armarouge, Indeedee-F, Raichu.
> - **Game 3:** Player B won. Leads: Player A Floette-Eternal and Incineroar; Player B Kingambit and Raichu. Brought: Player A Floette-Eternal, Incineroar, Rillaboom, Basculegion; Player B Kingambit, Raichu, Armarouge, Indeedee-F.
>
> None of the facts the app checked for this game answers this question, so no plays are shown. The app only lists facts it can check against the log and the damage engine.
>
> **Verified teamsheet and spread findings**
>
> - **Floette-Eternal (Player A)**: declared nature: Modest; declared/verified item: Floettite; declared/verified moves: Moonblast, DrainingKiss, CalmMind, Protect; Floette-Mega ability: Fairy Aura; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Rillaboom (Player A)**: declared nature: Adamant; declared/verified item: LifeOrb; declared/verified moves: WoodHammer, GrassyGlide, FakeOut, HighHorsepower; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Salamence (Player A)**: declared nature: Timid; declared/verified item: Salamencite; declared/verified moves: DracoMeteor, Tailwind, Protect, HyperVoice; Salamence-Mega ability: Aerilate; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Basculegion (Player A)**: declared nature: Jolly; declared/verified item: FocusSash; declared/verified moves: Liquidation, LastRespects, AquaJet, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Sneasler (Player A)**: declared nature: Jolly; declared/verified item: WhiteHerb; declared/verified moves: CloseCombat, DireClaw, Protect, FakeOut; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Incineroar (Player A)**: declared nature: Sassy; declared/verified item: ChopleBerry; declared/verified moves: Protect, HelpingHand, FlareBlitz, FakeOut; SPD compatible native points: 1-32 (initial 0-32; 3.0% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 14: Zap Cannon by Raichu into Incineroar, 100% -> 50%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Indeedee-F (Player B)**: declared nature: Bold; declared/verified item: PsychicSeed; declared/verified moves: Psychic, FollowMe, HelpingHand, TrickRoom; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Armarouge (Player B)**: declared nature: Modest; declared/verified item: LifeOrb; declared/verified moves: ArmorCannon, ExpandingForce, WideGuard, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Basculegion (Player B)**: declared nature: Adamant; declared/verified item: SitrusBerry; declared/verified moves: AquaJet, WaveCrash, LastRespects, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Raichu (Player B)**: declared nature: Timid; declared/verified item: RaichuniteY; declared/verified moves: ZapCannon, FocusBlast, Encore, Protect; Raichu-Mega-Y ability: No Guard; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Kingambit (Player B)**: declared nature: Adamant; declared/verified item: BlackGlasses; declared/verified moves: SuckerPunch, KowtowCleave, IronHead, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Staraptor (Player B)**: declared nature: Jolly; declared/verified item: Staraptite; declared/verified moves: CloseCombat, Tailwind, BraveBird, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> IVs are fixed at 31. Bounds describe native Champions stat points, not legacy EVs.
>
> Independent attribute endpoints do not form one complete legal spread.
>
> This checkpoint has 8 eligible damage observations; 30 observations carry modeling limitations.
>
> The joint search remains incomplete; compatible bounds do not prove a unique original spread.
