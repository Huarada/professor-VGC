# Import a Showdown BO3 in one action

**Did the same opening work twice?** Compare the leads and the Pokémon each player brought, then revisit the turn that changed the series.

In **Compare a series**, paste any of these into the main import field:

- The Showdown series room URL (`https://play.pokemonshowdown.com/game-bestof3-...`).
- One uploaded game replay from that series, including game 2 or game 3.
- Several replay URLs together, separated by newlines or spaces.

Click **Import BO3**. The application fills the individual game fields using the
official game numbers. Review the imported links, add an optional teamsheet,
then click **Analyze the series**. Importing does not consume an analysis slot
or call a model. BO1 keeps its existing single-replay input.

The individual JSON/log/URL fields remain under **Review or paste individual
games**. Import failures leave those fields unchanged. Successful imports replace
the previous game inputs. Submit the imported series for a new review. Unavailable games leave their
original slot empty; game 2 is never renamed game 1 to hide missing history.

## How discovery works

The public series room contains numbered `game1`, `game2`, `game3` links in the
Showdown room protocol. A short-lived guest WebSocket connection joins only that
room, reads its existing public log, and closes. There is no login, battle action,
chat message or upload. Each child replay is first requested from the replay host.
On HTTP 404 only, the importer may read the explicitly referenced public battle
room. It accepts that log only with a recorded win/tie and complete player metadata;
unfinished games remain missing. It never guesses battle IDs or uploads a replay.

Replay protocol entries also carry `bestof` metadata (series room and game number)
and optional `next` links. If the live room expired, the importer follows available
links and queries the official public replay search for a seed player's games.
Search candidates must have the same players, and are accepted only after their
own protocol metadata confirms the exact same series ID. Player names or nearby
battle IDs alone never establish series membership. Spectator chat cannot supply
these protocol entries. Repeated replay URLs are downloaded once per import.

References: official [BO3 room implementation](https://github.com/smogon/pokemon-showdown/blob/master/server/room-battle-bestof.ts)
and [client server configuration](https://github.com/smogon/pokemon-showdown-client/blob/master/config/config-example.js).

Only official Showdown hosts and Champions battle/BO3 room identifiers are
accepted. Redirects are refused. Discovery has a 60-second request deadline,
8-second per-operation timeout, a 2 MB HTTP/WebSocket response limit, at most 16
replay reads and 12 matching search candidates from the first search page. Search
may miss older or unpublished games; manual URLs remain available. Imported games
without missing slots also pass the existing series validation before being shown.
Every Analyze submission still validates the final edited inputs before quota use.

## Availability limits

- A series room is live server state and can expire. Previously verified public
  links are recovered from the local index and re-fetched. For a room never seen
  on this installation, paste any uploaded replay once to establish the index.
- A room link does not publish battle replays. If a published URL returns 404,
  an available public finished battle log can be recovered read-only. Recovered
  games are labeled with their source and are not saved as public replay index
  entries. Once those rooms expire, an uploaded replay is still needed.
- If the room is unavailable and no local index or seed replay is known, the
  application cannot recover the series from the room URL alone. It preserves the
  original failure and asks for one uploaded game rather than guessing identifiers.
- Manually supplied Champions replays without series metadata keep their supplied
  order and show a warning; they are not automatically grouped by player names.
- Two imported games do not automatically mean a complete series. The existing
  BO3 score validation determines completeness after analysis.

### Two-game recovery verified 2026-10-30

The room `game-bestof3-gen9championsvgc2026regmcbo3-2707033960` exposed games
`2707033961` and `2707034665`. Both published replay endpoints returned HTTP 404,
but the corresponding public finished battle rooms remained readable. Read-only
import recovered both games, public teamsheets and the **0-2** result, with no
missing game 3. Availability is transient; no login, model
request or replay upload was performed.

## User-reported example, verified 2026-10-22

Importing
`https://play.pokemonshowdown.com/game-bestof3-gen9championsvgc2026regmcbo3-2702587956`
recovered these uploaded games in official order:

| Game | Replay |
|---|---|
| 1 | [2702587957](https://replay.pokemonshowdown.com/gen9championsvgc2026regmcbo3-2702587957) |
| 2 | [2702589117](https://replay.pokemonshowdown.com/gen9championsvgc2026regmcbo3-2702589117) |
| 3 | [2702589789](https://replay.pokemonshowdown.com/gen9championsvgc2026regmcbo3-2702589789) |

The original supplied replay links were game 3 followed by game 2. No battle ID
arithmetic is used to recover game 1. Live availability may change; deterministic
tests mock the public protocol, HTTP responses and UI without network/model keys.

```bash
python -m pytest -q tests/test_series_import.py tests/test_ui_smoke.py
```


## Public teamsheets and natures

Import also extracts pre-battle `showteam` protocol exports from the published
replays. These provide only the fields explicitly present: species, item, named
ability, moves and nature. The BO3 form prefills the teamsheet and shows the count
of declared natures. Analysis repeats extraction from raw/JSON replays, so it also
works when the form was not prefilled. A known public nature stays fixed; a blank
nature stays a search dimension. Redacted investment is never interpreted as zero.

For the reported series, all 12 natures are public (Delphox and Dragapult Timid;
Sylveon, Indeedee and Blaziken Modest; Incineroar Careful; the others Adamant).
The shared official BO3 room identifier establishes registered-team continuity.
Species previews or player names alone do not. Private manual investment can be
added without becoming public; conflicting declarations fail before model calls.
Late `showteam` lines are not used to justify earlier moves.

The [public-series regression](bo3-inference/validation/public-teamsheet-regression.json)
records declared natures, eligible damage and narrowed necessary bounds. Full
hidden investment is unknown in these public logs; no hidden-set accuracy is
claimed. A bounded joint search may still retain sound constraints from an
exhaustively checked individual attack.


## Expired-room recovery

After a verified import, the application remembers only references to replays the
server explicitly marks public (`private: 0`, no password). The bounded local index
is `.cache/bo3-series/index.json`, ignored by Git. It retains at most 64 series and
three numbered links per series, with atomic writes. It stores no battle payload,
teamsheet, model answer or private/unclassified replay URL.

When a room cannot be read, indexed links are fetched again and checked against
their actual series ID and game number. Deleted or newly private games remain
unavailable; no cached log resurrects them. Partial results preserve missing slots.
A corrupt/unwritable index does not prevent an import through an uploaded replay.
The file survives local app restarts while the filesystem persists; it is not a
shared cloud database or a guarantee across fresh deployments/other machines.

No known game IDs or test fixtures are hardcoded into this fallback. The reported
series was registered locally by importing the public game-3 replay supplied by
the user, then re-importing the original expired room URL successfully. On a fresh
installation, importing any uploaded replay once can establish the same mapping.
