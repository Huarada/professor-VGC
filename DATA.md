# Where the coach gets its evidence

**Did that Pokémon actually have Protect, or do most players just run it?** A move in the replay is evidence for that battle. Smogon Chaos tells us what players commonly use in a format. A common move can still be absent from this particular team.

| Question | Source |
|---|---|
| What happened on a turn? | [Showdown replay](#3-raw-showdown-replays-batch-dataset) |
| What do similar teams run? | [Usage tiers](#rating-tiers-and-regulation-fallback-important) |
| How do I connect the app? | [Firestore setup](docs/data/firestore-setup.md) |
| How do I refresh the data? | [Manual sync and optional scheduled job](docs/data/data-pipeline.md) |

## 1. Metagame / Chaos usage stats  → `MetaStatsProvider`

This is the "meta context" the AI uses for likely EVs/items, common teammates
and checks-and-counters. **The running app reads this data exclusively from
Google Cloud Firestore — see "Firestore: the app's only Chaos data source"
below.** What follows here is the raw Chaos JSON *shape*, and where a LOCAL
copy of it goes for the OFFLINE tooling that loads Firestore in the first
place (`scripts/migrate_chaos_to_firestore.py`) — the app itself never opens
these files directly.

- **Format:** Smogon *Chaos* JSON schema, i.e. an object shaped like:

  ```json
  {
    "info": { "metagame": "gen9championsvgc2026regmb" },
    "data": {
      "Torkoal": {
        "Raw count": 800,
        "Abilities": { "Drought": 792 },
        "Items": { "Charcoal": 300 },
        "Moves": { "Eruption": 780 },
        "Spreads": { "Quiet:32/0/8/32/0/0": 240 },
        "Teammates": { "Venusaur": 260 },
        "Checks and Counters": { "Aerodactyl": { "p": 0.71 } }
      }
    }
  }
  ```

- **Where to drop the file:** put it under `data/chaos/` (e.g.
  `data/chaos/gen9championsvgc2026regmb.json`) — this directory is read by
  `scripts/migrate_chaos_to_firestore.py`'s `--source` flag (defaults to
  `data/chaos`) to POPULATE Firestore; it is not read by anything else.

- **Where to get a real file:** Smogon publishes monthly stats at
  `https://www.smogon.com/stats/` → open a month → the `chaos/` sub-folder →
  download the JSON for your format. The EV spreads there are divided by 8;
  `ChaosAdapter` converts them back to real 0-252 EVs automatically.

> Species names are matched case/forme-insensitively (e.g. `Typhlosion-Hisui`,
> `Metagross-Mega`), so minor spelling differences between the replay and the
> Chaos file still resolve.


## Rating tiers and regulation fallback (important)

Smogon publishes **one Chaos file per rating cutoff**. Name each file
`<metagame>-<ratingCutoff>.json` and drop them all in `data/chaos/`:

```
data/chaos/
  gen9championsvgc2026regmb-0.json
  gen9championsvgc2026regmb-1500.json
  gen9championsvgc2026regmb-1630.json
  gen9championsvgc2026regmb-1760.json
```

For each analysis the app selects:

- **Ideal tier** — the highest cutoff available (e.g. `-1760`). Best players'
  sets/strategies. This drives the SUGGESTIONS.
- **Current tier** — the bracket the match's rating falls into
  (`cutoff <= rating < next cutoff`). E.g. a 1206-rated game uses `-0`. This is
  surfaced as `current_tier_stats` so the AI can contrast "at your elo" vs "ideal".

The match rating is read from the replay JSON (`rating`) automatically.

### Regulation fallback (new regulations)

**Regulation boundary first (ADR-035).** Every analysis is bound to ONE
regulation: the one `PROFESSORVGC_REGULATION` (or the UI sidebar) pins —
`mb`, `mc`, or a full format id — or, in `auto`, the replay's own (a Bo3
replay uses its Bo1 regulation's data). A requested format is never replaced
by "the newest available": with no data for it, the analysis simply has no
usage data. When pinned, nothing below applies — no fallback to any other
regulation — and a replay from another regulation is refused.

In `auto` mode only, because a brand-new regulation may have little/no data
for a Pokemon, if a species is missing the app walks **older regulations of
the SAME game**, nearest first, up to `PROFESSORVGC_REG_FALLBACK_DEPTH`
(default 3) — never a newer one. It never crosses game families:
Champions falls back only to Champions, base Scarlet/Violet VGC only to base VGC.
Fallback data is tagged in each summary's `source` field (e.g.
`gen9championsvgc2026regma@1760 (fallback)`).

Naming decoded: `gen9` + `champions` (franchise, empty for base VGC) + `vgc` +
`2026` (year) + `reg` + `mb` (regulation) + `-1760` (rating cutoff). Same-game
grouping uses `gen9champions` vs `gen9` (base), so year/regulation can differ but
the game family stays fixed.

### Data integrity: a tier's content must match its name

Each Chaos dump declares its real format in `info.metagame`. A tier whose
declared format differs from its file name / document id is **rejected** by
both repositories (and the Firestore writer refuses to upload it): it would
otherwise serve another format's data — e.g. singles stats — under a VGC
name. **The bundled `data/chaos/gen9championsvgc2026regmb-*.json` files are
exactly that case** (`info.metagame` = `gen9championsbssregmb`, 97,966
battles — Battle Stadium Singles, not VGC). Replace them with the official
VGC dumps (`https://www.smogon.com/stats/<month>/chaos/gen9championsvgc2026regmb-<cutoff>.json`)
or load Firestore straight from Smogon with
`scripts/sync_smogon_chaos_to_firestore.py`.

### Legal species per regulation

The Pokemon a regulation allows are the ones with usage data in that
regulation's own tiers (the writer stores a `species_index` on each Firestore
tier document so this costs one read). A forme that any regulation of the same
game lists on its own (a Mega such as `Garchomp-Mega-Z`, Reg M-C only in the
September 2026 data) must be listed in the analyzed regulation to be allowed.

## Firestore: the app's ONLY Chaos data source

The running app always reads usage data from Firestore. The JSON files above are inputs to offline tools and tests. [Set up the database](docs/data/firestore-setup.md) and [load or refresh the data](docs/data/data-pipeline.md).

## 2. Your own scraper output

If you scrape/aggregate your own JSON, produce the **same Chaos schema** above,
drop it in `data/chaos/`, and run `scripts/migrate_chaos_to_firestore.py`
(optionally `--source your/directory` if it's elsewhere) to load it into
Firestore — nothing else changes.

If your scraper produces a *different* schema, don't reshape the whole app:
write one adapter that implements the `MetaStatsProvider` Protocol
(`src/domain/interfaces.py`) — a single `build_match_context(species)` method
returning a `MetaContext` — and wire it in `src/services/container.py`
(`Container.chaos`). The domain, services and UI stay untouched (Dependency
Inversion).

## 3. Raw Showdown replays (batch dataset)

Single replays are pasted in the UI. If you want to ingest **many** games (a
folder of Showdown replay JSONs) for offline analysis or to build your own
usage stats, drop them under `data/replays/` and iterate:

```python
import json, glob
from src.adapters.parsers.showdown_parser import ShowdownReplayParser

parser = ShowdownReplayParser()
for path in glob.glob("data/replays/*.json"):
    state = parser.parse(json.load(open(path)))
    print(state.format_id, state.outcome.winner_name, state.brought_by_player())
```

`GameState.outcome` gives you the winner, per-turn faints and rosters, which is
the raw material for building your own aggregated Chaos-style stats.

## Summary

| Data | Put it in | Env var / hook |
|------|-----------|----------------|
| Meta / Chaos usage stats | Firestore, loaded from `data/chaos/<format>.json` via `migrate_chaos_to_firestore.py` | `PROFESSORVGC_FIRESTORE_PROJECT_ID` |
| Custom-schema meta | anywhere | implement `MetaStatsProvider`, wire in `Container` |
| Raw replay dataset | `data/replays/*.json` | parse with `ShowdownReplayParser` |

## Official Smogon data via @pkmn/smogon (analyses / sets / stats)

Beyond the Chaos data in Firestore, the app can pull Smogon's OFFICIAL data at runtime
through `@pkmn/smogon` (Node). Enable it with `PROFESSORVGC_USE_SMOGON_DEX=true` and
install the Node deps:

```bash
cd node_calc && npm install   # includes @pkmn/dex @pkmn/data @pkmn/smogon
```

What each is used for (per the ADR):

- **`smogon.analyses`** — official natural-language analyses for the analyzed
  generation. Used to strengthen the LLM explanation with real Smogon strategy
  prose. Strategies become `CompositeStrategyProvider(official -> Chaos fallback)`.
- **`smogon.stats`** — usage statistics. Used when the player asks for
  team-improvement suggestions, to identify synergies (teammates/spreads/items).
- **`smogon.sets`** — official competitive sets. Used together with the Chaos file
  when the player asks to adjust a Pokemon's moveset/item/ability/EVs, citing the
  set + usage % and the synergy within the current team.

These require network access at runtime (Smogon's data host). If it is
unreachable, each call degrades gracefully and the app falls back to the Chaos
data in Firestore — nothing crashes. The `format` passed is the replay's `formatid`
(e.g. `gen9championsvgc2026regmb`); the generation is derived from the config.

### Semantic retrieval over `smogon.analyses` (optional, see ADR-027)

`smogon.analyses` returns EVERY format Smogon has published for a species, each
with its own `overview`/`comments` AND a `description` per named set — real
prose the app previously only read one entry of (`analyses[0]`, "newest/most
relevant format first", ignoring the rest). With
`PROFESSORVGC_USE_SEMANTIC_STRATEGY=true`, `SemanticStrategyRetriever`
(`src/adapters/smogon/semantic_strategy_retriever.py`) chunks all of that text,
embeds it plus the user's question (BYOK, same key as chat), and keeps only the
passages closest to it by cosine similarity — no vector database, just an
in-memory list, since the corpus per species is a handful of short paragraphs,
not a large document store. Falls back to the plain `analyses[0]` behavior
whenever there's no question to rank against, or the embedding call itself
fails for any reason.
