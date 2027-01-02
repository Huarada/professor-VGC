# ProfessorVGC

**Lost a Pokémon VGC battle? See which turn to review first, and why.** Paste a Pokémon Showdown replay. ProfessorVGC checks your other options with a damage calculator and shows what to try next time.

### [▶ Open the demo](https://huarada.github.io/professor-VGC/)

Nothing to install, no account.

[![A recorded review. Turn 8: Dragonite could have aimed Draco Meteor at Meowscarada, with the projected damage and what the move would have changed.](docs/images/demo-review.png)](https://huarada.github.io/professor-VGC/)

> **The demo only shows four recorded reviews of real battles.** To review your own replay, [run ProfessorVGC on your computer](#run-locally). The online version is not open yet.

[Guia em português](docs/guia-jogadores.md) · [Engineering case study](docs/engineering-case-study.md) · [Run locally](#run-locally)

## What can I ask?

| Pick a goal | Start with a question | What to look for |
|---|---|---|
| Review a battle | “When should I have protected?” | A hit you could have blocked and what your partner did that turn. |
| Improve my team | “Which four should I have brought?” | A different opening pair or a reserve that covers a threat. |
| Improve my team | “Which Pokémon should I replace?” | Options against the Pokémon that gave you trouble and how they fit your other teammates. |
| Compare a series | “How did the leads change across the series?” | How the opening pairs changed after game one. |
| Compare a series | “What can the damage tell us about hidden stat points?” | Which hits narrow a stat range and which stats remain uncertain. |

## Your first review

1. Choose a goal. Paste one **Pokémon Champions VGC** replay for a battle or team review. For a series, paste the room or replay links and select **Import BO3**. Two games are enough for a 2–0.
2. Choose a suggested question or edit it in English. Under **Which player are you?**, pick your name so the advice is for your side. The explanation uses OpenAI. Open **Settings** to choose Gemini.
3. Select **Analyze**. Start with **Review this first**, which opens the replay just before the turn the coach points out. What would you do with the information you had then?
4. Testing for us? Below the result, give a score and select **Copy my feedback**, then paste the text in a message to the person who invited you.

<details>
<summary>See how Protect could have saved Toxicroak on turn 14</summary>

Hippowdon took all four knockouts. Toxicroak had already shown Protect, so it could have blocked High Horsepower on turn 14. Surviving that hit still leaves a question for the player. How would you beat Hippowdon on the following turn?

![Battle viewer and the calculation for Toxicroak on turn 14](docs/images/bo1-review.png)

</details>

<details>
<summary>See how a series can reveal hidden stats</summary>

![Stat-point ranges and the hits that narrowed them](docs/images/bo3-spreads.png)

</details>

## How it works

[![CI](https://github.com/Huarada/professor-VGC/actions/workflows/ci.yml/badge.svg)](https://github.com/Huarada/professor-VGC/actions/workflows/ci.yml)

A replay tells us who moved and how much HP changed. The damage engine tests alternatives. Smogon usage data helps estimate unrevealed sets. For structured reviews, a model selects evidence and code writes the explanation. Direct lookups can skip the model. Free-text answers receive partial checks and carry a notice.

```mermaid
flowchart LR
    UI[React] --> API[FastAPI]
    API --> Jobs[Analysis jobs]
    Jobs --> Parser[Replay parser]
    Parser --> Evidence[Battle evidence]
    Calc[Node.js damage engine] --> Evidence
    Chaos[Smogon usage data] --> Evidence
    Evidence --> Direct[Direct answers]
    Evidence --> Select[Model selects facts]
    Select --> Review[Structured review]
    Evidence --> Text[Free text with partial checks]
```

| Engineering choice | What it makes possible |
|---|---|
| React, TypeScript and FastAPI | Step through a replay while reading the review. |
| Python domain services and a Node.js calculator | Check a proposed move against the board on that turn. |
| BO3 constraint solver | Combine hits across games to narrow possible stat points. |
| Gemini or OpenAI via ADK, LangChain or native orchestration | Compare model choices against the same evidence. |
| Independent replay audits | Check claims against the raw log without relying on the product parser. |

## AI reliability and evaluation

These are historical results on specific datasets. They measure factual consistency and inference, not how often advice wins a rematch.

| Check | Recorded result |
|---|---|
| Matched damage claims on 40 games, December 2026 | 135/135 consistent for structured answers versus 221/370 for the raw-log baseline. [Method and limitations](docs/engineering-case-study.md) |
| Known stat points in simulated series | 19,440/19,440 inside the reported ranges. [Inference checks](docs/bo3-inference/validation/README.md) |
| 38 frozen reference cases | 6,805 checks found one error. A regression check verified the fix. [Original result](ADR.md#decision-119) |

## Performance and cost

In a [local benchmark](docs/validation/web-jobs/README.md) on 2026-12-02 with two workers, local usage data and gpt-4o-mini, a single-game review or lookup took about 2–3 seconds, free text about 13 seconds and a series about 37 seconds. These timings exclude the cloud queue. Model and hosting costs depend on the deployment. [Model change](ADR.md#decision-157)

## Run locally

[Getting started](docs/getting-started.md) covers Windows, macOS and Linux. Analyzing your own replays needs Python, Node and an API key for OpenAI or Gemini, which may charge you. The app downloads the usage data it needs.

## Tests

After [setup](docs/getting-started.md#checks), run `python -m pytest -q`, `python -m mypy src`, `npm --prefix node_calc test`, `npm --prefix web test` and `npm --prefix web run build` in the activated environment. [Contributing](CONTRIBUTING.md) explains the review process.

## Limitations

Questions currently work in English. The calculator targets Champions rules with Mega Evolution. Unseen items, moves and stats can change a projection. A damage range describes possibilities under the assumptions shown. A replay cannot tell us how the opponent would have reacted to another choice.

## Documentation

- **Players** · [Examples](docs/demo.md) · [Series import](docs/bo3-import.md) · [Troubleshooting](docs/troubleshooting.md) · [Privacy](SECURITY.md)
- **Engineering** · [Architecture](docs/architecture.md) · [Decisions](ADR.md) · [BO3 inference](docs/bo3-inference/README.md) · [Data](DATA.md)
- **Evaluation** · [Benchmark history](docs/validation-evidence.md) · [Reference cases](tests/fixtures/reference/README.md) · [Player review](docs/validation/player-review/README.md)
- **Operations** · [Web deployment](docs/web-deployment.md) · [Security reporting](SECURITY.md#reporting-a-vulnerability)

## License and acknowledgments

[Apache License 2.0](LICENSE) covers the project code. Thanks to Pokémon Showdown for replay data and to Smogon for the calculator, analyses and usage statistics. ProfessorVGC is an unofficial fan project.
