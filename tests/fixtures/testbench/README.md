# Testbench games (ADR-102)

Real public Pokemon Showdown games, used to develop and check coaching. **They are not the frozen reference set**
([../reference](../reference/README.md)). No frozen game is here, and neither is any other game by its players.

| Group | What it has | Use |
|---|---|---|
| `sample` | 160 BO1 games, 80 for each regulation (Reg M-B and Reg M-C), drawn at random from our downloaded games with official rules. Forfeits and short games stay in. Each player appears in only one sample case or series. | Rates |
| `hard` | 42 BO1 games chosen so that each rare situation has up to 5 games, counting the sample. Players can repeat. Some use custom rules, and some use mechanics the product must refuse. | Finding errors, **never rates** |
| `series` | 18 complete BO3 series (47 games) with open team sheets | BO3 checks |

`manifest.json` lists each case's situations, such as Trick Room, Illusion, Ally Switch, Transform or a forfeit. Very rare
ones have fewer than 5 games.

## Privacy

- Players are "Player A" and "Player B", and Pokemon nicknames are replaced by species.
- Only battle lines are kept. Chat, spectators, timers, web page code, avatars and player ratings are removed, and the
  real times are replaced. The game's own rating stays, because the product uses it to choose usage data.
- Replay numbers and room links are removed, because they lead to a public page with the players' names. BO3 series get
  made-up room names, which the product needs to see that the games belong together.
- The list of original replays stays in a git-ignored folder and must never be committed.
- The build stops if it finds an original player or spectator name or id, or a replay number, of at least four
  characters in the stored text. It does not look for Pokemon nicknames. The tests check that Pokemon go by species and
  allow only the expected kinds of line.

These steps remove names and direct links. Someone who already has the public replay could still recognize the battle
from its moves.

## Commands

```
python -m scripts.testbench_corpus --check                       # the games have not changed
python -m scripts.coaching_checkup                               # free: facts of every sample game
python -m scripts.coaching_testbench --corpus sample --limit 34  # paid: model answers, two per question
```

## Limits

- These are recent public uploads, not a random sample of all games. Most downloaded games are from Reg M-B.
- The games are real, but the **questions were written for the testbench**. We have no record of real users' questions.
- The fact audit reads the log. It checks damage engine figures only for consistency, and it cannot tell whether advice
  is good.
- These games are used to improve the product, so results on them do not replace a final measurement on the frozen set.
