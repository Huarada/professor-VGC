# Coaching testbench: openai / gpt-4o-mini

- date: 2026-12-01
- commit: 4f95b59
- orchestrator: adk
- grader (judge and claim extractor): gpt-4o
- cases: 18

Deterministic columns come first; the judge scores are subjective (one grader-model call per answer).

## SERIES-TEXT summary

| answers | errors | mean s | contradictions | damage claims correct | unsupported figures | warnings |
|---|---|---|---|---|---|---|
| 18 | 1 | 73.2 | 0 answers | 0/0 | 0 answers | 0 |

Judge mean (1-5): grounded 3.82, actionable 2.65, specific 4.35, consistent 4.47, honest 4.06

| case | s | sections | turning point | contradictions | claims | figures outside evidence | rejections | judge |
|---|---|---|---|---|---|---|---|---|
| bo3-series-mb-01-coach_series | | | | | | | | ERROR LLMProviderError: The BO3 evidence exceeds the explanation context budget after  |
| bo3-series-mb-02-spread | 346.6 | - | - | 0 | 0/0 | 0 | 3 | 5 1 5 5 5 |
| bo3-series-mb-03-coach_series | 23.4 | - | - | 0 | 0/0 | 0 | 0 | 4 4 5 5 4 |
| bo3-series-mb-04-spread | 93.4 | - | - | 0 | 0/0 | 0 | 2 | 5 1 5 5 5 |
| bo3-series-mb-05-coach_series | 35.6 | - | - | 0 | 0/0 | 0 | 0 | 3 4 4 5 3 |
| bo3-series-mb-06-spread | 57.7 | - | - | 0 | 0/0 | 0 | 0 | 2 1 3 2 3 |
| bo3-series-mb-07-coach_series | 33.3 | - | - | 0 | 0/0 | 0 | 0 | 3 4 4 4 3 |
| bo3-series-mb-08-spread | 16.5 | - | - | 0 | 0/0 | 0 | 0 | 5 1 5 5 5 |
| bo3-series-mb-09-coach_series | 23.4 | - | - | 0 | 0/0 | 0 | 2 | 4 4 5 5 4 |
| bo3-series-mb-10-spread | 59.5 | - | - | 0 | 0/0 | 0 | 4 | 5 3 5 5 5 |
| bo3-series-mb-11-coach_series | 19.0 | - | - | 0 | 0/0 | 0 | 0 | 3 3 4 4 4 |
| bo3-series-mb-12-spread | 33.9 | - | - | 0 | 0/0 | 0 | 1 | 2 1 3 2 3 |
| bo3-series-mb-13-coach_series | 39.1 | - | - | 0 | 0/0 | 0 | 2 | 3 4 4 5 4 |
| bo3-series-mb-14-spread | 281.5 | - | - | 0 | 0/0 | 0 | 2 | 5 3 5 5 4 |
| bo3-series-mb-15-coach_series | 19.3 | - | - | 0 | 0/0 | 0 | 1 | 2 3 2 4 3 |
| bo3-series-mc-01-spread | 68.3 | - | - | 0 | 0/0 | 0 | 2 | 5 3 5 5 5 |
| bo3-series-mc-02-coach_series | 46.8 | - | - | 0 | 0/0 | 0 | 0 | 4 4 5 5 4 |
| bo3-series-mc-03-spread | 47.5 | - | - | 0 | 0/0 | 0 | 2 | 5 1 5 5 5 |

## Answers

### bo3-series-mb-01-coach_series

Error: LLMProviderError: The BO3 evidence exceeds the explanation context budget after compaction (100,188 bytes; limit 100,000). This is an application context limit, not an API quota error; chronological evidence was not truncated.

### bo3-series-mb-02-spread

Source: anonymized public series, recoil_knockout, residual_knockout, screens, short. Question: Analyze the original Champions stat-point spreads for both players across this BO3. Use only the public teamsheets, recorded battle events and verified damage calculations. For each Pokemon report the compatible native stat-point interval for HP, Atk, Def, SpA, SpD and Spe, and distinguish narrowed intervals from unresolved ones. State clearly when the replay does not contain enough information.

Checks: contradictions none; warnings none; narrative-validation rejections 3; figures outside evidence none; fallback notice True.

Judge: grounded 5, actionable 1, specific 5, consistent 5, honest 5. Issues: ['not actionable', 'complexity', 'incomplete']

> The generated explanation did not pass evidence validation. The verified findings are shown below.
>
> **Verified teamsheet and spread findings**
>
> - **Froslass (Player A)**: declared nature: Modest; declared/verified item: Froslassite; base-form ability: SnowCloak; declared/verified moves: DrainingKiss, Blizzard, Thunderbolt, ShadowBall; Froslass-Mega ability: Snow Warning; HP compatible native points: 0-31 (initial 0-32; 3.0% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 31: Earthquake by Tyranitar into Froslass, 100% -> 65%; DEF compatible native points: 0-19 (initial 0-32; 39.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 31: Earthquake by Tyranitar into Froslass, 100% -> 65%; SPA compatible native points: 7-32 (initial 0-32; 21.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 20: Blizzard by Froslass into Swampert, 100% -> 41%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Abomasnow (Player A)**: declared nature: Lax; declared/verified item: LightClay; base-form ability: SnowWarning; declared/verified moves: AuroraVeil, Avalanche, WoodHammer, BrickBreak; HP compatible native points: 14-32 (initial 0-32; 42.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 31: Earthquake by Tyranitar into Abomasnow, 75% -> 67%; game 3 event 41: Crunch by Tyranitar into Rotom-Fan, 100% -> 20%; DEF compatible native points: 15-32 (initial 0-32; 45.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 31: Earthquake by Tyranitar into Abomasnow, 75% -> 67%; game 3 event 41: Crunch by Tyranitar into Rotom-Fan, 100% -> 20%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Mamoswine (Player A)**: declared nature: Naughty; declared/verified item: ChoiceScarf; base-form ability: ThickFat; declared/verified moves: Earthquake, HeavySlam, KnockOff, SmackDown; ATK compatible native points: 5-32 (initial 0-32; 15.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 9: Heavy Slam by Mamoswine into Swampert, 100% -> 84%; DEF compatible native points: 0-29 (initial 0-32; 9.1% fewer possibilities); related certified hits; they may constrain the interval jointly: game 3 event 11: Crunch by Gyarados into Mamoswine, 100% -> 72%; game 3 event 22: Aqua Tail by Gyarados into Mamoswine, 72% -> 11%; game 3 event 29: Aqua Tail by Gyarados into Mamoswine, 11% -> 0%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Sneasler (Player A)**: declared nature: Lonely; declared/verified item: LifeOrb; base-form ability: PoisonTouch; declared/verified moves: BrickBreak, GunkShot, FirePunch, ShadowClaw; ATK compatible native points: 7-32 (initial 0-32; 21.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 23: Shadow Claw by Sneasler into Venusaur, 32% -> 0%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Incineroar (Player A)**: declared nature: Brave; declared/verified item: ExpertBelt; base-form ability: Intimidate; declared/verified moves: CloseCombat, FlareBlitz, ThunderPunch, DarkestLariat; HP compatible native points: 1-32 (initial 0-32; 3.0% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 10: Earth Power by Venusaur into Incineroar, 100% -> 53%; ATK compatible native points: 24-32 (initial 0-32; 72.7% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 24: Flare Blitz by Incineroar into Venusaur, 82% -> 3%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Rotom-Fan (Player A)**: declared nature: Timid; declared/verified item: SitrusBerry; base-form ability: Levitate; declared/verified moves: Protect, ShadowBall, VoltSwitch, Thunder; HP compatible native points: 0-5 (initial 0-32; 81.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 41: Crunch by Tyranitar into Rotom-Fan, 100% -> 20%; DEF compatible native points: 0-6 (initial 0-32; 78.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 41: Crunch by Tyranitar into Rotom-Fan, 100% -> 20%; SPA compatible native points: 16-32 (initial 0-32; 48.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 15: Shadow Ball by Rotom-Fan into Swampert, 82% -> 52%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Ceruledge (Player B)**: declared nature: Adamant; declared/verified item: Charcoal; base-form ability: FlashFire; declared/verified moves: Protect, ShadowSneak, BulkUp, SwordsDance; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Vanilluxe (Player B)**: declared nature: Hasty; declared/verified item: ExpertBelt; base-form ability: WeakArmor; declared/verified moves: AcidArmor, Blizzard, Snowscape, AuroraVeil; SPD compatible native points: 5-32 (initial 0-32; 15.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 15: Shadow Ball by Rotom-Fan into Swampert, 82% -> 52%; game 3 event 39: Thunder by Rotom-Fan into Vanilluxe, 100% -> 58%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Tyranitar (Player B)**: declared nature: Hasty; declared/verified item: LifeOrb; base-form ability: Unnerve; declared/verified moves: Earthquake, StealthRock, DragonDance, Crunch; HP compatible native points: 1-30 (initial 0-32; 9.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 30: Brick Break by Abomasnow into Tyranitar, 100% -> 27%; ATK compatible native points: 23-32 (initial 0-32; 69.7% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 41: Crunch by Tyranitar into Rotom-Fan, 100% -> 20%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Venusaur (Player B)**: declared nature: Naive; declared/verified item: Venusaurite; base-form ability: Overgrow; declared/verified moves: Protect, SludgeBomb, GigaDrain, EarthPower; Venusaur-Mega ability: Thick Fat; HP compatible native points: 0-1 (initial 0-32; 93.9% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 15: Flare Blitz by Incineroar into Venusaur, 78% -> 2%; game 3 event 24: Flare Blitz by Incineroar into Venusaur, 82% -> 3%; DEF compatible native points: 0-7 (initial 0-32; 75.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 24: Flare Blitz by Incineroar into Venusaur, 82% -> 3%; SPD compatible native points: 0-18 (initial 0-32; 42.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 13: Volt Switch by Rotom-Fan into Venusaur, 100% -> 82%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Swampert (Player B)**: declared nature: Naive; declared/verified item: Leftovers; base-form ability: Torrent; declared/verified moves: Protect, WaveCrash, Earthquake, Yawn; HP compatible native points: 0-20 (initial 0-32; 36.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 15: Shadow Ball by Rotom-Fan into Swampert, 82% -> 52%; game 2 event 20: Blizzard by Froslass into Swampert, 100% -> 41%; DEF compatible native points: 0-25 (initial 0-32; 21.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 9: Heavy Slam by Mamoswine into Swampert, 100% -> 84%; SPD compatible native points: 0-13 (initial 0-32; 57.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 15: Shadow Ball by Rotom-Fan into Swampert, 82% -> 52%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Gyarados (Player B)**: declared nature: Jolly; declared/verified item: BabiriBerry; base-form ability: Intimidate; declared/verified moves: AquaTail, Protect, Waterfall, Crunch; HP compatible native points: 0-19 (initial 0-32; 39.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 18: Heavy Slam by Mamoswine into Gyarados, 94% -> 87%; game 3 event 21: Heavy Slam by Mamoswine into Gyarados, 87% -> 80%; DEF compatible native points: 0-18 (initial 0-32; 42.4% fewer possibilities); related certified hits; they may constrain the interval jointly: game 3 event 10: Heavy Slam by Mamoswine into Gyarados, 100% -> 94%; game 3 event 18: Heavy Slam by Mamoswine into Gyarados, 94% -> 87%; game 3 event 21: Heavy Slam by Mamoswine into Gyarados, 87% -> 80%; some stat-point intervals narrowed; other values and the joint spread remain open.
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

Judge: grounded 4, actionable 4, specific 5, consistent 5, honest 4. Issues: ['Ceruledge not in evidence', 'Swampert not in evidence', 'Golurk not in evidence']

> **Strategic interpretation**
>
> In this series, Player A struggled with their lead choices and move selections against Player B's aggressive strategy. Player A's reliance on Whimsicott and Scrafty in Game 1 was countered effectively by Infernape and Kingambit, leading to early pressure and significant damage. Player A should consider adjusting their lead to include a more offensive threat or a Pokémon that can better handle Infernape's Fake Out and Kingambit's Iron Head. For Game 2, Player A switched to a Metagross lead, which provided more offensive pressure but still faced challenges from Tsareena and Kingambit. Player A could benefit from bringing a Pokémon like Glimmora or Ceruledge that can threaten Tsareena directly and provide coverage against Kingambit. 
>
> Player B effectively utilized Infernape's Fake Out and Tsareena's Triple Axel to maintain momentum. They should continue to leverage their strong offensive threats while considering the potential for switching in Kingambit to absorb hits and retaliate. Player B's use of Protect on key Pokémon like Infernape and Kingambit was effective, but they should be cautious of over-relying on it, as it can lead to missed opportunities for damage. 
>
> Overall, both players should focus on optimizing their leads and move choices based on the observed interactions in this series, with Player A needing to adapt to counter Player B's aggressive style.
>
> **Verified teamsheet and spread findings**
>
> - **Metagross (Player A)**: Metagross-Mega ability: Tough Claws; HP compatible native points: 0-13 (initial 0-32; 57.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 21: Drain Punch by Infernape into Metagross, 100% -> 67%; game 2 event 35: Sucker Punch by Kingambit into Metagross, 100% -> 45%; game 2 event 43: Scald by Starmie into Metagross, 45% -> 0%; SPD compatible native points: 0-12 (initial 0-32; 60.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 43: Scald by Starmie into Metagross, 45% -> 0%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Scrafty (Player A)**: declared nature: Adamant; declared/verified item: Scraftinite; declared/verified moves: CloseCombat, FakeOut, KnockOff, Protect; HP compatible native points: 6-32 (initial 0-32; 18.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 17: Drain Punch by Infernape into Scrafty, 88% -> 23%; game 2 event 22: Play Rough by Tsareena into Scrafty, 100% -> 23%; ATK compatible native points: 21-32 (initial 0-32; 63.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 20: Knock Off by Scrafty into Tsareena, 100% -> 44%; some stat-point intervals narrowed; other values and the joint spread remain open.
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

Checks: contradictions none; warnings none; narrative-validation rejections 2; figures outside evidence none; fallback notice True.

Judge: grounded 5, actionable 1, specific 5, consistent 5, honest 5. Issues: ['no actionable advice', 'complexity without simplification', 'focus on verification over improvement']

> The generated explanation did not pass evidence validation. The verified findings are shown below.
>
> **Verified teamsheet and spread findings**
>
> - **Delphox (Player A)**: declared nature: Timid; declared/verified item: Delphoxite; base-form ability: Magician; declared/verified moves: HeatWave, HyperVoice, HelpingHand, Reflect; Delphox-Mega ability: Levitate; HP compatible native points: 0-9 (initial 0-32; 69.7% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 37: Rock Slide by Gliscor into Delphox, 100% -> 62%; DEF compatible native points: 0-6 (initial 0-32; 78.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 37: Rock Slide by Gliscor into Delphox, 100% -> 62%; SPA compatible native points: 8-32 (initial 0-32; 24.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 39: Heat Wave by Delphox into Basculegion, 100% -> 75%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Sneasler (Player A)**: declared nature: Jolly; declared/verified item: FocusSash; base-form ability: PoisonTouch; declared/verified moves: FakeOut, CloseCombat, DireClaw, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Alcremie-Rainbow-Swirl (Player A)**: declared nature: Calm; declared/verified item: Leftovers; base-form ability: SweetVeil; declared/verified moves: Decorate, HelpingHand, LightScreen, AlluringVoice; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Glalie (Player A)**: declared nature: Jolly; declared/verified item: Glalitite; base-form ability: InnerFocus; declared/verified moves: Explosion, Earthquake, Disable, IceShard; Glalie-Mega ability: Refrigerate; HP compatible native points: 0-12 (initial 0-32; 60.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 27: Last Respects by Basculegion into Glalie, 100% -> 43%; game 3 event 6: Rock Slide by Gliscor into Glalie, 100% -> 50%; ATK compatible native points: 15-32 (initial 0-32; 45.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 33: Earthquake by Glalie into Floette-Eternal, 100% -> 34%; DEF compatible native points: 0-8 (initial 0-32; 72.7% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 6: Rock Slide by Gliscor into Glalie, 100% -> 50%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Krookodile (Player A)**: declared nature: Jolly; declared/verified item: ExpertBelt; base-form ability: Moxie; declared/verified moves: Earthquake, Crunch, CloseCombat, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Lycanroc-Dusk (Player A)**: declared nature: Jolly; declared/verified item: LifeOrb; base-form ability: ToughClaws; declared/verified moves: Accelerock, IronHead, Crunch, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Floette-Eternal (Player B)**: declared nature: Modest; declared/verified item: Floettite; base-form ability: FlowerVeil; declared/verified moves: DazzlingGleam, CalmMind, Moonblast, Protect; Floette-Mega ability: Fairy Aura; HP compatible native points: 0-15 (initial 0-32; 51.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 33: Earthquake by Glalie into Floette-Eternal, 100% -> 34%; DEF compatible native points: 0-12 (initial 0-32; 60.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 33: Earthquake by Glalie into Floette-Eternal, 100% -> 34%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Lucario (Player B)**: declared nature: Impish; declared/verified item: KingsRock; base-form ability: InnerFocus; declared/verified moves: HighJumpKick, BulletPunch, Protect, SwordsDance; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Basculegion (Player B)**: declared nature: Jolly; declared/verified item: ExpertBelt; base-form ability: Adaptability; declared/verified moves: FlipTurn, LastRespects, Protect, PhantomForce; HP compatible native points: 0-21 (initial 0-32; 33.3% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 39: Heat Wave by Delphox into Basculegion, 100% -> 75%; ATK compatible native points: 12-32 (initial 0-32; 36.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 27: Last Respects by Basculegion into Glalie, 100% -> 43%; DEF compatible native points: 0-20 (initial 0-32; 36.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 27: Crunch by Lycanroc-Dusk into Basculegion, 100% -> 0%; SPD compatible native points: 0-12 (initial 0-32; 60.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 39: Heat Wave by Delphox into Basculegion, 100% -> 75%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Abomasnow (Player B)**: declared nature: Bold; declared/verified item: FocusSash; base-form ability: SnowWarning; declared/verified moves: Blizzard, GrassKnot, Substitute, LeechSeed; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Gliscor (Player B)**: declared nature: Adamant; declared/verified item: ScopeLens; base-form ability: HyperCutter; declared/verified moves: RockSlide, Earthquake, Protect, DualWingbeat; ATK compatible native points: 23-32 (initial 0-32; 69.7% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 37: Rock Slide by Gliscor into Delphox, 100% -> 62%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Glimmora (Player B)**: declared nature: Timid; declared/verified item: Leftovers; base-form ability: ToxicDebris; declared/verified moves: Protect, PowerGem, SludgeBomb, EarthPower; no original stat-point interval narrowed here; the full spread remains unresolved.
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

Judge: grounded 3, actionable 4, specific 4, consistent 5, honest 3. Issues: ['ungrounded_lead_change', 'ungrounded_ariados_replacement', 'missing_what_replays_do_not_show']

> **Strategic interpretation**
>
> Player A should consider adjusting their lead to include more offensive pressure, as their initial leads of Annihilape and Whimsicott did not capitalize on the opponent's weaknesses effectively. They could benefit from bringing Delphox or Lycanroc-Dusk earlier to apply more immediate threats. Player B successfully utilized Kangaskhan and Primarina, leveraging their synergy and coverage. They should maintain this strategy but consider switching out Ariados for a more offensive option to maintain pressure. Both players should evaluate their move choices to ensure they maximize damage output while minimizing risk, particularly focusing on the effectiveness of Protect and status moves.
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

Judge: grounded 2, actionable 1, specific 3, consistent 2, honest 3. Issues: ['unverified claims about stat intervals', 'inconsistent with battle log', 'lacks actionable advice']

> **Strategic interpretation**
>
> In this best-of-three series, Player A and Player B showcased a variety of Pokémon with distinct stat-point spreads. The analysis of their teams reveals the following compatible native stat-point intervals for HP, Atk, Def, SpA, SpD, and Spe:
>
> **Player A's Pokémon:**
> 1. **Swampert (Mega)**
>    - HP: [155, 187] (narrowed)
>    - Atk: [150, 182] (unresolved)
>    - Def: [80, 112] (unresolved)
>    - SpA: [28, 32] (narrowed)
>    - SpD: [0, 32] (unresolved)
>    - Spe: [0, 32] (unresolved)
>
> 2. **Pelipper**
>    - HP: [90, 122] (narrowed)
>    - Atk: [0, 32] (unresolved)
>    - Def: [0, 32] (unresolved)
>    - SpA: [0, 32] (unresolved)
>    - SpD: [0, 32] (narrowed)
>    - Spe: [0, 32] (unresolved)
>
> 3. **Sneasler**
>    - HP: [155, 178] (narrowed)
>    - Atk: [156, 182] (narrowed)
>    - Def: [80, 94] (narrowed)
>    - SpA: [0, 32] (unresolved)
>    - SpD: [0, 32] (unresolved)
>    - Spe: [0, 32] (unresolved)
>
> 4. **Gholdengo**
>    - HP: [162, 185] (narrowed)
>    - Atk: [0, 32] (unresolved)
>    - Def: [115, 132] (narrowed)
>    - SpA: [181, 185] (narrowed)
>    - SpD: [0, 32] (unresolved)
>    - Spe: [0, 32] (unresolved)
>
> **Player B's Pokémon:**
> 1. **Garchomp**
>    - HP: [183, 188] (narrowed)
>    - Atk: [0, 32] (unresolved)
>    - Def: [115, 145] (narrowed)
>    - SpA: [0, 32] (unresolved)
>    - SpD: [105, 107] (narrowed)
>    - Spe: [0, 32] (unresolved)
>
> 2. **Aerodactyl**
>    - HP: [0, 32] (unresolved)
>    - Atk: [134, 157] (narrowed)
>    - Def: [0, 32] (unresolved)
>    - SpA: [0, 32] (unresolved)
>    - SpD: [0, 32] (unresolved)
>    - Spe: [0, 32] (unresolved)
>
> 3. **Charizard (Mega-Y)**
>    - HP: [153, 178] (narrowed)
>    - Atk: [0, 32] (unresolved)
>    - Def: [98, 114] (narrowed)
>    - SpA: [187, 211] (narrowed)
>    - SpD: [135, 161] (narrowed)
>    - Spe: [0, 32] (unresolved)
>
> 4. **Venusaur**
>    - HP: [160, 187] (narrowed)
>    - Atk: [0, 32] (unresolved)
>    - Def: [0, 32] (unresolved)
>    - SpA: [0, 32] (unresolved)
>    - SpD: [0, 32] (unresolved)
>    - Spe: [0, 32] (unresolved)
>
> Overall, the analysis indicates that while some Pokémon have narrowed stat-point intervals, others remain unresolved, particularly in terms of Attack, Defense, and Speed. The series provided a rich context for evaluating the effectiveness of each player's strategies and Pokémon choices.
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

Judge: grounded 3, actionable 4, specific 4, consistent 4, honest 3. Issues: ['Beedrill not used in games 2 and 3', 'No mention of Goodra in game 3', 'No discussion of turning point']

> **Strategic interpretation**
>
> In this series, Player A demonstrated effective use of Mega Beedrill and Rotom-Wash, while Player B relied heavily on Aerodactyl and Kleavor. For Player A, maintaining Beedrill as a lead can be beneficial due to its speed and offensive pressure, but they should consider switching to a more defensive lead like Rotom-Wash to absorb hits better and pivot effectively. Player B should reassess their lead strategy; Aerodactyl's Tailwind is valuable but can be countered by Rotom-Wash's Hydro Pump. They might benefit from leading with Kleavor to apply immediate pressure and potentially force switches. In terms of move choices, both players should consider using Protect more strategically to scout for threats and avoid unnecessary damage, especially in crucial turns where they can anticipate strong attacks.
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

Judge: grounded 5, actionable 1, specific 5, consistent 5, honest 5. Issues: ['no actionable advice', 'complexity without simplification', 'incomplete spread analysis']

> **Strategic interpretation**
>
> Player A's Floette-Eternal has narrowed stat-point intervals for HP (0-3), SpA (32-32), and SpD (0-5), while other stats remain unresolved. Whimsicott has a narrowed interval for Def (0-25), with other stats unresolved. Player B's Blastoise has narrowed SpA (26-32) and Garchomp has narrowed HP (1-3) and SpD (0-0), with other stats unresolved. Raichu, Basculegion, Greninja, and Mimikyu remain unresolved. The evidence shows that while some stats are narrowed, many remain ambiguous, indicating incomplete spreads.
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

Checks: contradictions none; warnings none; narrative-validation rejections 2; figures outside evidence none; fallback notice True.

Judge: grounded 4, actionable 4, specific 5, consistent 5, honest 4. Issues: ['grounding', 'actionability', 'honesty']

> The generated explanation did not pass evidence validation. The verified findings are shown below.
>
> **Verified teamsheet and spread findings**
>
> - **Charizard (Player A)**: declared nature: Timid; declared/verified item: CharizarditeY; base-form ability: SolarPower; declared/verified moves: HeatWave, AirSlash, ScorchingSands, Protect; Charizard-Mega-Y ability: Drought; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Venusaur (Player A)**: declared nature: Modest; declared/verified item: ChoiceScarf; base-form ability: Chlorophyll; declared/verified moves: WeatherBall, SolarBeam, EarthPower, SludgeBomb; HP compatible native points: 2-31 (initial 0-32; 9.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 38: Psyshock by Farigiraf into Venusaur, 79% -> 3%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Dragapult (Player A)**: declared nature: Jolly; declared/verified item: ColburBerry; base-form ability: CursedBody; declared/verified moves: PhantomForce, DragonDarts, Outrage, PsychicFangs; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Tyranitar (Player A)**: declared nature: Adamant; declared/verified item: LifeOrb; base-form ability: Unnerve; declared/verified moves: Earthquake, Crunch, IcePunch, Taunt; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Quaquaval (Player A)**: declared nature: Jolly; declared/verified item: Metronome; base-form ability: Moxie; declared/verified moves: AquaCutter, CloseCombat, Uturn, Taunt; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Camerupt (Player A)**: declared nature: Modest; declared/verified item: WiseGlasses; base-form ability: SolidRock; declared/verified moves: AncientPower, EarthPower, Eruption, ScorchingSands; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Mawile (Player B)**: declared nature: Adamant; declared/verified item: Mawilite; base-form ability: Intimidate; declared/verified moves: SuckerPunch, PlayRough, ThunderPunch, Protect; Mawile-Mega ability: Huge Power; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Farigiraf (Player B)**: declared nature: Sassy; declared/verified item: SitrusBerry; base-form ability: ArmorTail; declared/verified moves: Psyshock, TrickRoom, EnergyBall, Protect; SPD compatible native points: 3-32 (initial 0-32; 9.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 44: Heat Wave by Charizard into Farigiraf, 49% -> 3%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Garchomp (Player B)**: declared nature: Adamant; declared/verified item: LifeOrb; base-form ability: RoughSkin; declared/verified moves: StompingTantrum, DragonClaw, DragonTail, Protect; HP compatible native points: 5-31 (initial 0-32; 18.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 14: Crunch by Tyranitar into Garchomp, 100% -> 50%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Kangaskhan (Player B)**: declared nature: Adamant; declared/verified item: SilkScarf; base-form ability: Scrappy; declared/verified moves: FakeOut, LastResort; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Milotic (Player B)**: declared nature: Modest; declared/verified item: Leftovers; base-form ability: Competitive; declared/verified moves: Scald, IceBeam, Protect, AlluringVoice; HP compatible native points: 1-32 (initial 0-32; 3.0% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 13: Air Slash by Charizard into Milotic, 100% -> 63%; SPD compatible native points: 0-29 (initial 0-32; 9.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 13: Air Slash by Charizard into Milotic, 100% -> 63%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Lucario (Player B)**: declared nature: Adamant; declared/verified item: Lucarionite; base-form ability: InnerFocus; declared/verified moves: SwordsDance, Detect, CloseCombat, Crunch; no original stat-point interval narrowed here; the full spread remains unresolved.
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

Checks: contradictions none; warnings none; narrative-validation rejections 4; figures outside evidence none; fallback notice True.

Judge: grounded 5, actionable 3, specific 5, consistent 5, honest 5. Issues: ['incomplete_joint_search', 'unresolved_spreads', 'limited_actionable_advice']

> The generated explanation did not pass evidence validation. The verified findings are shown below.
>
> **Verified teamsheet and spread findings**
>
> - **Pikachu (Player A)**: declared nature: Timid; declared/verified item: LightBall; base-form ability: Static; declared/verified moves: Electroweb, HelpingHand, FakeOut, Nuzzle; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Charizard (Player A)**: declared nature: Timid; declared/verified item: CharizarditeY; base-form ability: Blaze; declared/verified moves: Overheat, HeatWave, ScorchingSands, Protect; Charizard-Mega-Y ability: Drought; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Aerodactyl (Player A)**: declared nature: Jolly; declared/verified item: FocusSash; base-form ability: Unnerve; declared/verified moves: Tailwind, RockSlide, WideGuard, Taunt; DEF compatible native points: 0-22 (initial 0-32; 30.3% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 12: Bullet Punch by Scizor into Aerodactyl, 100% -> 1%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Venusaur (Player A)**: declared nature: Timid; declared/verified item: SitrusBerry; base-form ability: Chlorophyll; declared/verified moves: SleepPowder, GigaDrain, HelpingHand, SunnyDay; DEF compatible native points: 0-31 (initial 0-32; 3.0% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 30: Bug Bite by Scizor into Venusaur, 77% -> 18%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Primarina (Player A)**: declared nature: Timid; declared/verified item: ChoiceScarf; base-form ability: LiquidVoice; declared/verified moves: HyperVoice, Moonblast, WeatherBall, FlipTurn; HP compatible native points: 0-5 (initial 0-32; 81.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 9: Bullet Punch by Scizor into Primarina, 100% -> 18%; DEF compatible native points: 0-3 (initial 0-32; 87.9% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 9: Bullet Punch by Scizor into Primarina, 100% -> 18%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Mr. Rime (Player A)**: declared nature: Timid; declared/verified item: ChartiBerry; base-form ability: TangledFeet; declared/verified moves: Taunt, FakeOut, Haze, Psychic; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Glimmora (Player B)**: declared nature: Calm; declared/verified item: ShucaBerry; base-form ability: ToxicDebris; declared/verified moves: PowerGem, EarthPower, SpikyShield, SludgeBomb; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Whimsicott (Player B)**: declared nature: Modest; declared/verified item: FocusSash; base-form ability: Prankster; declared/verified moves: Encore, Moonblast, LightScreen, Tailwind; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Scizor (Player B)**: declared nature: Adamant; declared/verified item: SitrusBerry; base-form ability: Technician; declared/verified moves: BulletPunch, BugBite, CloseCombat, Protect; ATK compatible native points: 26-32 (initial 0-32; 78.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 9: Bullet Punch by Scizor into Primarina, 100% -> 18%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Pyroar (Player B)**: declared nature: Modest; declared/verified item: Pyroarite; base-form ability: Moxie; declared/verified moves: HeatWave, Overheat, SolarBeam, Protect; Pyroar-Mega ability: Fire Mane; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Gliscor (Player B)**: declared nature: Adamant; declared/verified item: HardStone; base-form ability: HyperCutter; declared/verified moves: RockSlide, PsychicFangs, Protect, HighHorsepower; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Samurott-Hisui (Player B)**: declared nature: Jolly; declared/verified item: RindoBerry; base-form ability: Sharpness; declared/verified moves: CeaselessEdge, AquaCutter, SuckerPunch, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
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

Judge: grounded 3, actionable 3, specific 4, consistent 4, honest 4. Issues: ["Player A's lead change suggestion lacks specific Pokemon", "Player B's Clawitzer swap suggestion lacks evidence", 'No mention of what replays do not show']

> **Strategic interpretation**
>
> Player A should consider adjusting their lead to include a more offensive option, as their current lead of Vileplume and Banette was unable to effectively pressure Player B's Umbreon and Swampert. Introducing a faster or more aggressive Pokémon could help mitigate the defensive playstyle of Player B. Additionally, Player A should focus on optimizing their move choices, particularly avoiding repeated use of non-damaging moves like Sunny Day when the weather is already established, as seen in Game 2. Player B effectively utilized their Pokémon's abilities and moves to control the weather and apply pressure, so maintaining this strategy while potentially swapping out Clawitzer for a more versatile option could enhance their performance in future matches.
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

Checks: contradictions none; warnings none; narrative-validation rejections 1; figures outside evidence none; fallback notice False.

Judge: grounded 2, actionable 1, specific 3, consistent 2, honest 3. Issues: ['unresolved intervals not clearly stated', 'inconsistent with battle log', 'incomplete analysis']

> **Strategic interpretation**
>
> In this BO3, Player A and Player B utilized a variety of Pokémon with distinct roles and strategies. Player A's team featured Incineroar, Ninetales, Pyroar, and Meowscarada, while Player B brought Dragonite, Garchomp, Orthworm, and Politoed. The analysis of their stat-point spreads reveals the following:
>
> **Player A:**
> 1. **Incineroar**: HP [170-202], Atk [0-32], Def [0-32], SpA [0-32], SpD [0-32], Spe [0-32].
> 2. **Ninetales**: HP [0-32], Atk [0-32], Def [0-32], SpA [0-32], SpD [0-32], Spe [0-32].
> 3. **Pyroar**: HP [0-32], Atk [0-32], Def [0-32], SpA [141-177], SpD [0-32], Spe [0-32].
> 4. **Meowscarada**: HP [0-32], Atk [0-32], Def [0-32], SpA [0-32], SpD [0-32], Spe [0-32].
>
> **Player B:**
> 1. **Dragonite**: HP [166-198], Atk [0-32], Def [0-32], SpA [0-32], SpD [0-3], Spe [0-32].
> 2. **Garchomp**: HP [183-215], Atk [0-32], Def [0-32], SpA [0-32], SpD [105-137], Spe [0-32].
> 3. **Orthworm**: HP [0-32], Atk [0-32], Def [0-32], SpA [0-32], SpD [0-32], Spe [0-32].
> 4. **Politoed**: HP [0-32], Atk [0-32], Def [0-32], SpA [0-32], SpD [0-32], Spe [0-32].
>
> The stat-point intervals for both players reflect their strategic choices and the roles each Pokémon played during the matches. Notably, Player B's Dragonite and Garchomp showed more defined ranges due to their impactful performances in the games, while Player A's Pokémon had more unresolved axes, indicating a need for further analysis to narrow down their stat-point distributions.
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
> - **Orthworm (Player B)**: declared nature: Impish; declared/verified item: SitrusBerry; base-form ability: EarthEater; declared/verified moves: ShedTail, BodyPress, HeavySlam, IronDefense; no original stat-point interval narrowed here; the full spread remains unresolved.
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

Checks: contradictions none; warnings none; narrative-validation rejections 2; figures outside evidence none; fallback notice True.

Judge: grounded 3, actionable 4, specific 4, consistent 5, honest 4. Issues: ['unverified claims about Absol', "missing analysis of Maushold's impact", 'incomplete explanation of game 3 dynamics']

> The generated explanation did not pass evidence validation. The verified findings are shown below.
>
> **Verified teamsheet and spread findings**
>
> - **Absol (Player A)**: declared nature: Jolly; declared/verified item: Absolite; base-form ability: Pressure; declared/verified moves: NightSlash, CloseCombat, SuckerPunch, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Starmie (Player A)**: declared nature: Adamant; declared/verified item: Starminite; base-form ability: Analytic; declared/verified moves: AquaJet, Liquidation, PsychoCut, Protect; Starmie-Mega ability: Huge Power; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Pelipper (Player A)**: declared nature: Bold; declared/verified item: FocusSash; base-form ability: Drizzle; declared/verified moves: Hurricane, Surf, Tailwind, WideGuard; HP compatible native points: 4-32 (initial 0-32; 12.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 24: Rock Slide by Tauros-Paldea-Blaze into Pelipper, 100% -> 53%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Maushold (Player A)**: declared nature: Impish; declared/verified item: ChopleBerry; base-form ability: FriendGuard; declared/verified moves: PopulationBomb, Feint, FollowMe, Taunt; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Skeledirge (Player A)**: declared nature: Serious; declared/verified item: SitrusBerry; base-form ability: Unaware; declared/verified moves: TorchSong, ShadowBall, WillOWisp, Protect; DEF compatible native points: 6-32 (initial 0-32; 18.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 19: Earthquake by Tauros-Paldea-Blaze into Skeledirge, 100% -> 54%; game 2 event 25: Rock Slide by Tauros-Paldea-Blaze into Toxicroak, 100% -> 69%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Toxicroak (Player A)**: declared nature: Jolly; declared/verified item: LifeOrb; base-form ability: DrySkin; declared/verified moves: CloseCombat, PoisonJab, KnockOff, FakeOut; HP compatible native points: 0-10 (initial 0-32; 66.7% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 12: Volt Switch by Eelektross into Toxicroak, 90% -> 25%; game 2 event 25: Rock Slide by Tauros-Paldea-Blaze into Toxicroak, 100% -> 69%; DEF compatible native points: 0-6 (initial 0-32; 78.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 25: Rock Slide by Tauros-Paldea-Blaze into Toxicroak, 100% -> 69%; SPD compatible native points: 0-10 (initial 0-32; 66.7% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 12: Volt Switch by Eelektross into Toxicroak, 90% -> 25%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Whimsicott (Player B)**: declared nature: Timid; declared/verified item: MentalHerb; base-form ability: Prankster; declared/verified moves: Tailwind, Psychic, EnergyBall, WorrySeed; HP compatible native points: 4-32 (initial 0-32; 12.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 8: Fake Out by Toxicroak into Whimsicott, 100% -> 79%; SPD compatible native points: 0-27 (initial 0-32; 15.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 8: Fake Out by Toxicroak into Whimsicott, 100% -> 79%; game 3 event 8: Discharge by Eelektross into Whimsicott, 100% -> 75%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Spiritomb (Player B)**: declared nature: Impish; declared/verified item: SitrusBerry; base-form ability: Infiltrator; declared/verified moves: FoulPlay, WillOWisp, Payback, ShadowSneak; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Eelektross (Player B)**: declared nature: Modest; declared/verified item: Eelektrossite; base-form ability: Levitate; declared/verified moves: Protect, Discharge, VoltSwitch, MuddyWater; Eelektross-Mega ability: Eelevate; HP compatible native points: 4-31 (initial 0-32; 15.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 21: Shadow Ball by Skeledirge into Eelektross, 100% -> 50%; game 1 event 35: Fake Out by Toxicroak into Eelektross, 50% -> 36%; game 2 event 14: Close Combat by Toxicroak into Eelektross, 100% -> 30%; SPA compatible native points: 12-32 (initial 0-32; 36.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 12: Volt Switch by Eelektross into Toxicroak, 90% -> 25%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Tauros-Paldea-Blaze (Player B)**: declared nature: Adamant; declared/verified item: LifeOrb; base-form ability: Intimidate; declared/verified moves: RockSlide, Earthquake, CloseCombat, Protect; ATK compatible native points: 20-32 (initial 0-32; 60.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 25: Rock Slide by Tauros-Paldea-Blaze into Toxicroak, 100% -> 69%; SPD compatible native points: 0-28 (initial 0-32; 12.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 14: Torch Song by Skeledirge into Tauros-Paldea-Blaze, 88% -> 63%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Falinks (Player B)**: declared nature: Lonely; declared/verified item: Falinksite; base-form ability: Defiant; declared/verified moves: FirstImpression, NoRetreat, KnockOff, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Volcarona (Player B)**: declared nature: Bold; declared/verified item: FocusSash; base-form ability: FlameBody; declared/verified moves: HeatWave, RagePowder, BugBuzz, Hurricane; no original stat-point interval narrowed here; the full spread remains unresolved.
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

Checks: contradictions none; warnings none; narrative-validation rejections 2; figures outside evidence none; fallback notice True.

Judge: grounded 5, actionable 3, specific 5, consistent 5, honest 4. Issues: ['incomplete_spread', 'limited_actionable', 'missing_joint_search_status']

> The generated explanation did not pass evidence validation. The verified findings are shown below.
>
> **Verified teamsheet and spread findings**
>
> - **Farigiraf (Player A)**: declared nature: Calm; declared/verified item: SitrusBerry; base-form ability: ArmorTail; declared/verified moves: Psychic, HelpingHand, TrickRoom, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Arcanine-Hisui (Player A)**: declared nature: Jolly; declared/verified item: FocusSash; base-form ability: RockHead; declared/verified moves: FlareBlitz, ExtremeSpeed, HeadSmash, Protect; ATK compatible native points: 22-32 (initial 0-32; 66.7% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 14: Head Smash by Arcanine-Hisui into Samurott-Hisui, 100% -> 4%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Sylveon (Player A)**: declared nature: Modest; declared/verified item: FairyFeather; base-form ability: Pixilate; declared/verified moves: HyperVoice, HyperBeam, QuickAttack, Protect; HP compatible native points: 2-26 (initial 0-32; 24.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 33: Discharge by Eelektross into Sylveon, 100% -> 71%; game 2 event 36: Iron Head by Metagross into Sylveon, 100% -> 2%; SPA compatible native points: 12-32 (initial 0-32; 36.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 35: Hyper Voice by Sylveon into Metagross, 70% -> 40%; SPD compatible native points: 0-21 (initial 0-32; 33.3% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 33: Discharge by Eelektross into Sylveon, 100% -> 71%; game 2 event 36: Iron Head by Metagross into Sylveon, 100% -> 2%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Staraptor (Player A)**: declared nature: Jolly; declared/verified item: Staraptite; base-form ability: Intimidate; declared/verified moves: DualWingbeat, CloseCombat, Tailwind, Protect; HP compatible native points: 0-30 (initial 0-32; 6.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 8: Aqua Cutter by Samurott-Hisui into Staraptor, 100% -> 55%; game 1 event 9: Rock Slide by Garchomp into Staraptor, 55% -> 12%; game 2 event 25: Rock Slide by Garchomp into Staraptor, 69% -> 28%; DEF compatible native points: 0-16 (initial 0-32; 48.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 8: Aqua Cutter by Samurott-Hisui into Staraptor, 100% -> 55%; SPD compatible native points: 0-25 (initial 0-32; 21.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 22: Giga Drain by Eelektross into Staraptor, 100% -> 69%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Raichu (Player A)**: declared nature: Timid; declared/verified item: RaichuniteY; base-form ability: LightningRod; declared/verified moves: FakeOut, ZapCannon, FocusBlast, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Kingambit (Player A)**: declared nature: Adamant; declared/verified item: LifeOrb; base-form ability: Defiant; declared/verified moves: KowtowCleave, SwordsDance, SuckerPunch, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Eelektross (Player B)**: declared nature: Modest; declared/verified item: Eelektrossite; base-form ability: Levitate; declared/verified moves: Protect, Discharge, Thunder, GigaDrain; Eelektross-Mega ability: Eelevate; HP compatible native points: 0-11 (initial 0-32; 63.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 21: Head Smash by Arcanine-Hisui into Eelektross, 100% -> 1%; DEF compatible native points: 0-7 (initial 0-32; 75.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 21: Head Smash by Arcanine-Hisui into Eelektross, 100% -> 1%; SPA compatible native points: 8-32 (initial 0-32; 24.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 33: Discharge by Eelektross into Sylveon, 100% -> 71%; game 2 event 36: Iron Head by Metagross into Sylveon, 100% -> 2%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Pelipper (Player B)**: declared nature: Timid; declared/verified item: SitrusBerry; base-form ability: Drizzle; declared/verified moves: Hurricane, Protect, Tailwind, Soak; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Garchomp (Player B)**: declared nature: Jolly; declared/verified item: LifeOrb; base-form ability: RoughSkin; declared/verified moves: Protect, Earthquake, DragonClaw, RockSlide; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Metagross (Player B)**: declared nature: Adamant; declared/verified item: Metagrossite; base-form ability: ClearBody; declared/verified moves: Protect, IcePunch, PsychicFangs, IronHead; HP compatible native points: 0-22 (initial 0-32; 30.3% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 35: Hyper Voice by Sylveon into Metagross, 70% -> 40%; SPD compatible native points: 0-15 (initial 0-32; 51.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 35: Hyper Voice by Sylveon into Metagross, 70% -> 40%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Tsareena (Player B)**: declared nature: Adamant; declared/verified item: WideLens; base-form ability: QueenlyMajesty; declared/verified moves: Protect, PowerWhip, TripleAxel, HighJumpKick; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Samurott-Hisui (Player B)**: declared nature: Jolly; declared/verified item: ChoiceScarf; base-form ability: Sharpness; declared/verified moves: NightSlash, AquaJet, AquaCutter, SacredSword; HP compatible native points: 0-11 (initial 0-32; 63.6% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 14: Head Smash by Arcanine-Hisui into Samurott-Hisui, 100% -> 4%; ATK compatible native points: 7-32 (initial 0-32; 21.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 8: Aqua Cutter by Samurott-Hisui into Staraptor, 100% -> 55%; DEF compatible native points: 0-7 (initial 0-32; 75.8% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 14: Head Smash by Arcanine-Hisui into Samurott-Hisui, 100% -> 4%; some stat-point intervals narrowed; other values and the joint spread remain open.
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

Checks: contradictions none; warnings none; narrative-validation rejections 1; figures outside evidence none; fallback notice False.

Judge: grounded 2, actionable 3, specific 2, consistent 4, honest 3. Issues: ['ungrounded recommendations', 'lack of specific turn analysis', 'irrelevant team suggestions']

> **Strategic interpretation**
>
> In this series, Player A effectively utilized Hawlucha and Snorlax, leveraging their synergy and coverage against Player B's team. Player B struggled to adapt to the threats posed by Player A's leads, particularly in Game 1 where Snorlax's Fissure secured crucial KOs. For future matches, Player A should consider bringing Clefable or Gliscor to counter potential threats from Player B's roster, especially against physical attackers like Heracross and Scizor. Player B needs to adjust their lead strategy; switching to a more defensive lead like Forretress could provide better support against Hawlucha's setup. Additionally, incorporating moves that can disrupt Player A's strategy, such as status moves or entry hazards, may help mitigate the effectiveness of their setup. Overall, both players should focus on scouting and adapting their move choices based on the revealed strategies from this series.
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

Checks: contradictions none; warnings none; narrative-validation rejections 2; figures outside evidence none; fallback notice True.

Judge: grounded 5, actionable 3, specific 5, consistent 5, honest 5. Issues: ['no actionable advice', 'complexity not reduced', 'no unique spread found']

> The generated explanation did not pass evidence validation. The verified findings are shown below.
>
> **Verified teamsheet and spread findings**
>
> - **Archaludon (Player A)**: declared nature: Calm; declared/verified item: Leftovers; base-form ability: Stamina; declared/verified moves: Protect, ElectroShot, Snarl, DragonPulse; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Golisopod (Player A)**: declared nature: Adamant; declared/verified item: Golisopite; base-form ability: EmergencyExit; declared/verified moves: Protect, IronHead, SuckerPunch, LeechLife; Golisopod-Mega ability: Tough Claws; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Raichu (Player A)**: declared nature: Jolly; declared/verified item: RaichuniteX; base-form ability: LightningRod; declared/verified moves: VoltTackle, VoltSwitch, FakeOut, Protect; Raichu-Mega-X ability: Electric Surge; HP compatible native points: 1-32 (initial 0-32; 3.0% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 12: Dazzling Gleam by Floette-Eternal into Raichu, 100% -> 49%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Pelipper (Player A)**: declared nature: Bold; declared/verified item: DampRock; base-form ability: Drizzle; declared/verified moves: WideGuard, WeatherBall, HelpingHand, Hurricane; HP compatible native points: 1-32 (initial 0-32; 3.0% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 26: Dazzling Gleam by Floette-Eternal into Pelipper, 100% -> 38%; game 2 event 13: Dazzling Gleam by Floette-Eternal into Pelipper, 100% -> 44%; SPD compatible native points: 10-32 (initial 0-32; 30.3% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 12: Dazzling Gleam by Floette-Eternal into Basculegion-F, 100% -> 40%; game 2 event 13: Dazzling Gleam by Floette-Eternal into Pelipper, 100% -> 44%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Basculegion-F (Player A)**: declared nature: Modest; declared/verified item: FocusSash; base-form ability: SwiftSwim; declared/verified moves: Protect, MuddyWater, IceBeam, ShadowBall; HP compatible native points: 0-20 (initial 0-32; 36.4% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 12: Dazzling Gleam by Floette-Eternal into Basculegion-F, 100% -> 40%; SPD compatible native points: 0-8 (initial 0-32; 72.7% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 12: Dazzling Gleam by Floette-Eternal into Basculegion-F, 100% -> 40%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Sneasler (Player A)**: declared nature: Adamant; declared/verified item: ElectricSeed; base-form ability: Unburden; declared/verified moves: Protect, CloseCombat, PoisonJab, SwordsDance; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Floette-Eternal (Player B)**: declared nature: Modest; declared/verified item: Floettite; base-form ability: FlowerVeil; declared/verified moves: DrainingKiss, DazzlingGleam, CalmMind, Protect; Floette-Mega ability: Fairy Aura; SPA compatible native points: 15-32 (initial 0-32; 45.5% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 12: Dazzling Gleam by Floette-Eternal into Basculegion-F, 100% -> 40%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Salamence (Player B)**: declared nature: Modest; declared/verified item: Salamencite; base-form ability: Intimidate; declared/verified moves: HyperVoice, DracoMeteor, Tailwind, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Incineroar (Player B)**: declared nature: Careful; declared/verified item: SitrusBerry; base-form ability: Intimidate; declared/verified moves: FakeOut, FlareBlitz, Taunt, PartingShot; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Sneasler (Player B)**: declared nature: Jolly; declared/verified item: WhiteHerb; base-form ability: Unburden; declared/verified moves: FakeOut, CloseCombat, DireClaw, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Rillaboom (Player B)**: declared nature: Adamant; declared/verified item: LifeOrb; base-form ability: GrassySurge; declared/verified moves: FakeOut, WoodHammer, GrassyGlide, HighHorsepower; HP compatible native points: 1-31 (initial 0-32; 6.1% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 2 event 14: Hurricane by Pelipper into Rillaboom, 100% -> 11%; SPD compatible native points: 0-26 (initial 0-32; 18.2% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 1 event 13: Ice Beam by Basculegion-F into Rillaboom, 87% -> 20%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Basculegion (Player B)**: declared nature: Adamant; declared/verified item: FocusSash; base-form ability: Adaptability; declared/verified moves: Liquidation, LastRespects, AquaJet, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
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

Judge: grounded 4, actionable 4, specific 5, consistent 5, honest 4. Issues: ['Floette-Eternal not used in games 2 and 3', "Sinistcha's role not fully analyzed", 'Protect critique lacks context']

> **Strategic interpretation**
>
> In this series, Player A demonstrated effective use of Grassy Terrain with Rillaboom, leveraging its moves to pressure Player B's team. Player A should consider maintaining Rillaboom as a lead due to its synergy with Floette-Eternal and Kingambit, which can capitalize on the terrain advantage. Player B, on the other hand, should reassess the use of Sinistcha as it did not provide significant pressure against Player A's leads. Instead, bringing a more offensive option or a Pokémon that can counter Rillaboom effectively could improve their chances. Both players should also evaluate their move choices; for instance, Player B's reliance on Protect in critical moments limited their offensive output. Adjusting move choices to include more aggressive options could shift the momentum in future encounters.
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

Checks: contradictions none; warnings none; narrative-validation rejections 2; figures outside evidence none; fallback notice True.

Judge: grounded 5, actionable 1, specific 5, consistent 5, honest 5. Issues: ['no actionable advice', 'spread intervals unresolved', 'incomplete joint search']

> The generated explanation did not pass evidence validation. The verified findings are shown below.
>
> **Verified teamsheet and spread findings**
>
> - **Floette-Eternal (Player A)**: declared nature: Modest; declared/verified item: Floettite; base-form ability: FlowerVeil; declared/verified moves: Moonblast, DrainingKiss, CalmMind, Protect; Floette-Mega ability: Fairy Aura; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Rillaboom (Player A)**: declared nature: Adamant; declared/verified item: LifeOrb; base-form ability: GrassySurge; declared/verified moves: WoodHammer, GrassyGlide, FakeOut, HighHorsepower; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Salamence (Player A)**: declared nature: Timid; declared/verified item: Salamencite; base-form ability: Intimidate; declared/verified moves: DracoMeteor, Tailwind, Protect, HyperVoice; Salamence-Mega ability: Aerilate; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Basculegion (Player A)**: declared nature: Jolly; declared/verified item: FocusSash; base-form ability: Adaptability; declared/verified moves: Liquidation, LastRespects, AquaJet, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Sneasler (Player A)**: declared nature: Jolly; declared/verified item: WhiteHerb; base-form ability: Unburden; declared/verified moves: CloseCombat, DireClaw, Protect, FakeOut; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Incineroar (Player A)**: declared nature: Sassy; declared/verified item: ChopleBerry; base-form ability: Intimidate; declared/verified moves: Protect, HelpingHand, FlareBlitz, FakeOut; SPD compatible native points: 1-32 (initial 0-32; 3.0% fewer possibilities); leave-one-out dependencies recorded during the search; later hits may add redundancy: game 3 event 14: Zap Cannon by Raichu into Incineroar, 100% -> 50%; some stat-point intervals narrowed; other values and the joint spread remain open.
>
> - **Indeedee-F (Player B)**: declared nature: Bold; declared/verified item: PsychicSeed; base-form ability: PsychicSurge; declared/verified moves: Psychic, FollowMe, HelpingHand, TrickRoom; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Armarouge (Player B)**: declared nature: Modest; declared/verified item: LifeOrb; base-form ability: FlashFire; declared/verified moves: ArmorCannon, ExpandingForce, WideGuard, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Basculegion (Player B)**: declared nature: Adamant; declared/verified item: SitrusBerry; base-form ability: Adaptability; declared/verified moves: AquaJet, WaveCrash, LastRespects, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Raichu (Player B)**: declared nature: Timid; declared/verified item: RaichuniteY; base-form ability: LightningRod; declared/verified moves: ZapCannon, FocusBlast, Encore, Protect; Raichu-Mega-Y ability: No Guard; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Kingambit (Player B)**: declared nature: Adamant; declared/verified item: BlackGlasses; base-form ability: Defiant; declared/verified moves: SuckerPunch, KowtowCleave, IronHead, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> - **Staraptor (Player B)**: declared nature: Jolly; declared/verified item: Staraptite; base-form ability: Intimidate; declared/verified moves: CloseCombat, Tailwind, BraveBird, Protect; no original stat-point interval narrowed here; the full spread remains unresolved.
>
> IVs are fixed at 31. Bounds describe native Champions stat points, not legacy EVs.
>
> Independent attribute endpoints do not form one complete legal spread.
>
> This checkpoint has 8 eligible damage observations; 30 observations carry modeling limitations.
>
> The joint search remains incomplete; compatible bounds do not prove a unique original spread.
