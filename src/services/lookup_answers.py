"""Answers to lookup questions, written entirely by code (ADR-105).

In free text, the model said a Focus Sash would save a Pokemon that was already hurt, put Protect on a Choice Scarf set
and picked one-on-one winners its own figures did not support. Here, every sentence comes from the log, the damage
engine or the usage data. When those cannot settle the question, the answer says so.
"""

from __future__ import annotations

import math
import re
from collections.abc import Collection, Iterator, Mapping, Sequence
from dataclasses import dataclass
from typing import Literal

from src.domain.exceptions import CalcEngineError
from src.domain.interfaces import CalcEngineAdapter, DexCatalog
from src.domain.lookups import Lookup, LookupKind
from src.domain.models import (
    CalcField,
    CalcRequest,
    DamageResult,
    GameState,
    MetaContext,
    MoveInfo,
    PokemonMetaSummary,
    PokemonSet,
)
from src.domain.names import megas_of, to_id
from src.domain.regulation import calc_generation, item_exists
from src.services.battle_context import told_events
from src.services.battle_moment import RELIABLE_IN, Combatant, MoveMoment
from src.services.game_log_answers import FROM_LOG, actions_answer, faint_answer, luck_answer, team_species, totals_answer, turn_answer
from src.services.matchup_evaluator import MatchupEvaluator, likely_forme, usage_of
from src.services.question_topics import CERTAINTY, HELP
from src.services.review_facts import CONDITIONAL_MOVES, INACCURATE_MOVES, LOCKING_MOVES, PRIORITY_MOVES, UNRELIABLE_MOVES
from src.services.side_labels import label_text, side_names
from src.services.spread_answers import SpreadAsk, SpreadSearch, spread_answer
from src.services.topic_answers import between_answer, move_answer, topics_answer
from src.services.turn_simulator import TurnReplaySimulator

_COMMON_MOVE = 0.2  # share of sets
_MAX_LINES = 8
# These can keep a Pokemon alive or heal it, so a hit count alone does not say when it faints.
_EXTRA_LIFE_ITEMS = frozenset({"focussash", "focusband", "leftovers", "shellbell"})
_EXTRA_LIFE_ABILITIES = frozenset({"sturdy", "disguise", "multiscale", "shadowshield", "iceface"})
# These act as soon as a Pokemon enters, and the engine only applies them when they are set for a calculation.
_ON_ENTRY = frozenset(map(to_id, (
    "Intimidate", "Trace", "Imposter", "Costar", "Slow Start", "Drizzle", "Drought", "Sand Stream", "Snow Warning",
    "Electric Surge", "Grassy Surge", "Misty Surge", "Psychic Surge", "Orichalcum Pulse", "Hadron Engine")))
_WEATHER = {"drizzle": ("Rain", "Drizzle"), "drought": ("Sun", "Drought"), "orichalcumpulse": ("Sun", "Orichalcum Pulse"),
            "sandstream": ("Sand", "Sand Stream"), "snowwarning": ("Snow", "Snow Warning")}
_TERRAIN = {"grassysurge": ("Grassy", "Grassy Surge"), "psychicsurge": ("Psychic", "Psychic Surge"), "electricsurge": ("Electric", "Electric Surge"),
            "hadronengine": ("Electric", "Hadron Engine"), "mistysurge": ("Misty", "Misty Surge")}
_PRIORITY_ABILITIES = frozenset(map(to_id, ("Gale Wings", "Triage", "Prankster")))
_WEAKER_AFTER_USE = frozenset(map(to_id, (
    "Knock Off", "Draco Meteor", "Overheat", "Leaf Storm", "Fleur Cannon", "Make It Rain", "Psycho Boost", "Superpower", "Hyper Beam",
    "Giga Impact", "Eruption", "Water Spout", "Dragon Energy", "Head Smash", "Mind Blown", "Steel Beam", "Double Shock",
    "Burn Up")))
_ONE_USE = (_WEAKER_AFTER_USE - {"eruption", "waterspout", "dragonenergy"}) | LOCKING_MOVES  # still good when one hit is enough
_SEVERAL_HITS = re.compile(r"\(\d+ hits\)")
_LIKELY = "a likely "
_HEALS = {"sitrusberry": ("Sitrus Berry", "heals 25% once at half HP or less"), "leftovers": ("Leftovers", "heals 6.25% after each turn")}
# The hit takes or eats the item before it works, or stops healing (ADR-156).
_NO_HEALING = {"knockoff": ("sitrusberry", "leftovers"), "psychicnoise": ("sitrusberry", "leftovers"), "bugbite": ("sitrusberry",), "pluck": ("sitrusberry",)}
_DRAINS = {"matchagotcha": 0.5, "gigadrain": 0.5, "drainpunch": 0.5, "hornleech": 0.5, "leechlife": 0.5, "bitterblade": 0.5, "paraboliccharge": 0.5,
           "drainingkiss": 0.75, "oblivionwing": 0.75}
_DAMAGE = re.compile(r": (\d+)-(\d+) \(")
_STOPS_BERRIES = frozenset({"unnerve", "asoneglastrier", "asonespectrier"})
_IGNORES_ABILITIES = frozenset({"moldbreaker", "teravolt", "turboblaze"})
_ONCE = ("Berry", "Gem", "Multiscale", "Shadow Shield")  # in a calculation: an effect that only works on the first hit
_REPEATS = ("Each hit count assumes that every hit lands and does the same damage. It counts Sitrus Berry, Leftovers and what a draining move heals, and ignores other healing, critical hits, recoil, "
            "Protect, switches, stat changes and other effects that act during the battle.")


def _used_up(item: str) -> bool:
    return item.endswith((" Berry", " Herb", " Seed", " Gem")) or item in ("Air Balloon", "Eject Button", "Red Card", "Focus Band")


def field_together(game_state: GameState, first: Combatant, second: Combatant) -> tuple[str, ...]:
    """The weather and the terrain at each move used while both were on the field, the last ones first."""
    states = [event.state for event in reversed(game_state.outcome.events if game_state.outcome else []) if event.state]
    return tuple(name for state in states if all(who[1] in state.active.get(who[0], []) for who in (first, second)) for name in (state.weather, state.terrain))


def drained_by(answer: DamageResult | None, hit: DamageResult | None) -> tuple[float, float]:
    """Least and most of its own HP, in percent, that a Pokemon hit by ``hit`` heals each turn with its own move ``answer``."""
    share = _DRAINS.get(to_id(answer.move), 0.0) if answer else 0.0
    if not share or answer is None or hit is None or hit.max_percent <= 0 or to_id(hit.move) == "psychicnoise":
        return 0.0, 0.0
    dealt, taken = _DAMAGE.search(answer.description), _DAMAGE.search(hit.description)
    if dealt is None or taken is None or not int(taken[2]):
        return 0.0, 0.0
    full = int(taken[2]) / hit.max_percent * 100
    return round(int(dealt[1]) * share / full * 100, 1), round(int(dealt[2]) * share / full * 100, 1)


def saved_by(
    result: DamageResult | None, attacker: PokemonSet, defender: PokemonSet, drained: tuple[float, float] = (0.0, 0.0),
) -> str:
    """What makes the defender last longer than the damage alone says: it survives one hit at 1 HP (ADR-151) or heals (ADR-156)."""
    if result is None:
        return ""
    item = to_id(defender.item)
    if item in _HEALS and item not in _NO_HEALING.get(to_id(result.move), ()) and not (item == "sitrusberry" and to_id(attacker.ability) in _STOPS_BERRIES):
        name = _HEALS[item][0]
        if any(_hits_needed(damage, name, each) != _hits_needed(damage, "", each)
               for damage, each in ((result.min_percent, drained[1]), (result.max_percent, drained[0]))):
            return f"{_LIKELY if defender.item_is_guess else ''}{name}"
    if result.max_percent < 100 or _SEVERAL_HITS.search(result.description) or to_id(attacker.ability) == "parentalbond":
        return ""
    if to_id(defender.item) == "focussash":
        return f"{_LIKELY if defender.item_is_guess else ''}Focus Sash"
    return "Sturdy" if to_id(defender.ability) == "sturdy" and to_id(attacker.ability) not in _IGNORES_ABILITIES else ""


def _hits_needed(damage: float, item: str = "", drained: float = 0.0) -> float:
    """Hits of that much damage to knock out from full HP, one each turn, against what ``item`` and a draining move heal."""
    each = drained + (6.25 if item == "Leftovers" else 0.0)
    if damage <= 0 or (damage < 100 and damage <= each):
        return math.inf
    if not each and item != "Sitrus Berry":
        return math.ceil(100 / damage)
    left, hits, berry = 100.0, 0, item == "Sitrus Berry"
    while round(left := left - damage, 6) > 0:
        hits += 1
        if berry and round(left, 6) <= 50:
            left, berry = left + 25, False
        left = min(100.0, left + each)
    return hits + 1


@dataclass(frozen=True)
class OwnField:
    """The weather and the terrain that two Pokemon bring with their abilities, and those abilities."""

    calc: CalcField = CalcField()
    weather_from: str = ""
    terrain_from: str = ""

    def told(self) -> list[str]:
        return [*([f"{self.calc.weather.lower()} from {self.weather_from}"] if self.weather_from else []),
                *([f"{self.calc.terrain} Terrain from {self.terrain_from}"] if self.terrain_from else [])]


def own_field(first: PokemonSet, second: PokemonSet, together: Sequence[str] = ()) -> OwnField:
    """What the two bring. When they bring different ones, ``together`` settles it, or there is none (ADR-150, ADR-159)."""
    abilities = {to_id(mon.ability) for mon in (first, second)}

    def one(table: Mapping[str, tuple[str, str]]) -> tuple[str, str]:
        brought = dict(sorted((table[ability] for ability in abilities & table.keys()), reverse=True))
        name = next(iter(brought)) if len(brought) == 1 else next((name for name in together if name in brought), "")
        return name, brought.get(name, "")

    weather, weather_from = ("", "") if abilities & {"cloudnine", "airlock"} else one(_WEATHER)
    terrain, terrain_from = one(_TERRAIN)
    return OwnField(CalcField(weather=weather, terrain=terrain), weather_from, terrain_from)


def _field_text(field: OwnField, mons: Collection[PokemonSet]) -> str:
    """", in rain from Drizzle that is assumed to stay, with no terrain, screens or other field effects"."""
    told, notes, absent = field.told(), "", list[str]()
    for kind, table, present in (("weather", _WEATHER, field.weather_from), ("terrain", _TERRAIN, field.terrain_from)):
        several = len({table[to_id(mon.ability)][0] for mon in mons if to_id(mon.ability) in table}) > 1
        if present:
            notes += f" (each one brings a different {kind}, and this is the one that was up at the last move with both on the field)" if several else ""
        else:
            absent.append(kind + (" (each one brings a different one, and neither was up at a move with both on the field)" if several else ""))
    stays = f", in {' and '.join(told)} that {'are' if len(told) > 1 else 'is'} assumed to stay{notes}," if told else ""
    return f"{stays} with no {', '.join([*absent, 'screens'])} or other field effects"


def _range(result: DamageResult) -> str:
    return f"{result.min_percent:g}-{result.max_percent:g}%"


class LookupAnswers:
    def __init__(self, calc: CalcEngineAdapter, dex: DexCatalog, default_gen: int) -> None:
        self._calc = calc
        self._dex = dex
        self._default_gen = default_gen

    @property
    def calc(self) -> CalcEngineAdapter:
        return self._calc

    def calc_gen(self, format_id: str) -> int:
        return self._gen(format_id)

    def best_move(
        self, attacker: PokemonSet, defender: PokemonSet, meta: MetaContext, gen: int, together: Sequence[str] = (),
    ) -> tuple[str, DamageResult] | None:
        """The reliable move with the highest minimum damage (see ``_best_move``), for other code-written answers."""
        return self._best_move(attacker, defender, meta, gen, own_field(attacker, defender, together).calc)

    def moves_first(self, first: PokemonSet, second: PokemonSet, gen: int, together: Sequence[str] = ()) -> str:
        """The species that moves first with same-priority moves; "" when the engine cannot say or they tie."""
        found = self._faster(("1", first.species), ("2", second.species), {("1", first.species): first, ("2", second.species): second}, gen,
                             own_field(first, second, together).calc)
        return found[0][1] if found else ""

    @staticmethod
    def hit_count(result: DamageResult | None, saved: str = "", drained: tuple[float, float] = (0.0, 0.0)) -> tuple[float, float]:
        """Fewest and most hits to knock out from full HP (infinite when it cannot, or when it is not known).

        ``saved`` is what ``saved_by`` found, and ``drained`` what ``drained_by`` did. A guessed item only widens the count."""
        if result is None or result.max_percent <= 0:
            return math.inf, math.inf
        name, guess = saved.removeprefix(_LIKELY), saved.startswith(_LIKELY)
        most, fewest = _hits_needed(result.min_percent, name, drained[1]), _hits_needed(result.max_percent, "" if guess else name, drained[0])
        if most != 1 and any(word in result.description.replace("Sitrus Berry", "") for word in _ONCE):
            return 1, math.inf
        lasts = 2 if name in ("Focus Sash", "Sturdy") else 1
        return max(fewest, 1 if guess else lasts), max(most, lasts)

    def known_items(self, format_id: str) -> list[str]:
        """Items this format has, and items from the main games, so a missing one is named instead of ignored."""
        return [*self._dex.dex_names(9, "items"), *self._dex.dex_names(self._gen(format_id), "items")]

    def knows_move(self, format_id: str, move: str) -> bool:
        return self.move_info(self._gen(format_id), move).known

    def move_info(self, gen: int, move: str) -> MoveInfo:
        """A move the engine refuses (another format's) is unknown; it does not cost the whole answer."""
        try:
            return self._calc.move_info(gen, move)
        except CalcEngineError:
            return MoveInfo(name=move)

    def _gen(self, format_id: str) -> int:
        return calc_generation(format_id, self._default_gen)

    def answer(self, lookup: Lookup, game_state: GameState, meta: MetaContext) -> str:
        names = side_names(game_state)
        if lookup.kind is LookupKind.HELP:
            return HELP
        if lookup.kind is LookupKind.CERTAINTY:
            return CERTAINTY
        if lookup.kind is LookupKind.TURN:
            first = turn_answer(lookup.turn, game_state)
            return (first if not lookup.other_turn else
                    first.removesuffix(FROM_LOG) + turn_answer(lookup.other_turn, game_state))
        if lookup.kind is LookupKind.TOPICS:
            return topics_answer(lookup.topics, game_state)
        if lookup.kind is LookupKind.MOVE:
            return f"{move_answer(lookup.move, game_state)}\n\n{FROM_LOG}"
        if lookup.kind is LookupKind.LUCK:
            return luck_answer(game_state)
        if lookup.kind is LookupKind.ACTIONS and not lookup.pokemon:
            return totals_answer(game_state)
        pokemon = []
        for player, species in lookup.pokemon:
            owners = [side.player for side in game_state.sides if any(mon.species == species for mon in side.team)]
            if not player and len(owners) > 1 and lookup.kind is not LookupKind.USAGE:  # usage is the same for both
                both = " and ".join(names[owner] for owner in owners)
                return f"Both {both} have {species}. Ask again with the player's name, such as \"{names[owners[0]]}'s {species}\"."
            if player and player not in owners:
                return f"{names[player]} does not have {species} in this game."
            pokemon.append((player or (owners[0] if len(owners) == 1 else ""), species))
        if lookup.kind is LookupKind.ITEM:
            return self._item(pokemon[0], lookup.item, game_state, meta, names)
        if lookup.kind in (LookupKind.FAINT, LookupKind.ACTIONS, LookupKind.SHOWN):
            who = pokemon[0]
            if not who[0]:
                return f"{who[1]} is not on either team in this game."
            if lookup.kind is LookupKind.SHOWN:
                return self._shown(who, game_state, meta, names)
            return (faint_answer if lookup.kind is LookupKind.FAINT else actions_answer)(who, game_state)
        if lookup.kind is LookupKind.BETWEEN:
            missing = next((species for player, species in pokemon if not player), "")
            return (f"{missing} is not on either team in this game." if missing else
                    f"{between_answer(pokemon[0], pokemon[1], game_state)}\n\n{FROM_LOG}")
        if lookup.kind is LookupKind.SPREAD:
            return self._spread(lookup, pokemon, game_state, meta, names)
        if lookup.kind is LookupKind.MATCHUP:
            return self._matchup(pokemon[0], pokemon[1], game_state, meta, names)
        return self._usage(pokemon[0], game_state, meta, names)

    @staticmethod
    def _label(who: Combatant, names: dict[str, str]) -> str:
        return f"{names[who[0]]}'s {who[1]}" if who[0] in names else who[1]

    def _names(self, gen: int, kind: Literal["items", "abilities"]) -> dict[str, str]:
        return {to_id(name): name for name in self._dex.dex_names(gen, kind)}

    def _move_name(self, gen: int, move: str) -> str:
        return self.move_info(gen, move).name or move

    # -- usage ------------------------------------------------------------------- #

    def _usage(self, who: Combatant, game_state: GameState, meta: MetaContext, names: dict[str, str]) -> str:
        gen, species = self._gen(game_state.format_id), who[1]
        parts = [f"### What {species} usually runs"]
        formes = [species, *sorted(megas_of(species, meta.pokemon_stats))]
        shown_usage: set[tuple[str, str]] = set()
        for title, stats in (("Highest rating tier with data", meta.pokemon_stats),
                             ("This game's rating tier", meta.current_tier_stats)):
            for forme in sorted(formes, key=lambda name: -(stats[name].usage or 0.0) if name in stats else 0.0):
                summary = stats.get(forme)
                if forme != species and summary == stats.get(species):
                    continue  # this tier has no data for the Mega, so the lookup fell back to its base
                if summary is not None and not summary.is_empty() and (forme, summary.source) not in shown_usage:
                    shown_usage.add((forme, summary.source))
                    parts.append(f"**{forme}: {title}** ({summary.source})\n" + self._usage_lines(summary, gen))
        if not shown_usage:
            return f"The app has no usage data for {species} in this regulation, so it cannot say what is common."
        notes = ["Each figure is the share of sets with that item, ability or move. It shows what is common, not what would "
                 "help this team most. The app cannot work that out.",
                 "Items and moves are counted separately, so the most common ones may not come from the same set."]
        if len({forme for forme, _ in shown_usage}) > 1:
            notes.append(f"The usage data counts {species} and its Mega Evolutions separately, so these lists cannot be combined. "
                         "The one on most teams comes first.")
        if any("choicescarf" in map(to_id, stats[species].top_items) for stats in (meta.pokemon_stats, meta.current_tier_stats)
               if species in stats):
            notes.append("Choice Scarf only lets its holder repeat one move until it switches out, so it does not fit with "
                         "Protect or moves that raise stats.")
        for side in game_state.sides:
            for mon in side.team:
                if mon.species == species and who[0] in ("", side.player):
                    known = [f"item {mon.item}" if mon.item else "item not shown",
                             f"ability {mon.ability}" if mon.ability else "ability not shown",
                             "moves " + ", ".join(mon.moves) if mon.moves else "no moves shown"]
                    parts.append(f"**{self._label((side.player, species), names)} in this game:** {'; '.join(known)}.")
        return "\n\n".join([*parts, "*" + " ".join(notes) + "*"])

    def _shown(self, who: Combatant, game_state: GameState, meta: MetaContext, names: dict[str, str]) -> str:
        """What the log shows of one set; the usage data next to it is labelled as what is common, never as this set."""
        gen, label = self._gen(game_state.format_id), self._label(who, names)
        side = next(side for side in game_state.sides if side.player == who[0])
        mon = next(mon for mon in side.team if mon.species == who[1])
        events = [event for event in told_events(game_state.outcome.events if game_state.outcome else [])
                  if event.kind == "item" and event.actor_player == who[0] and team_species(game_state, who[0], event.actor) == who[1]]
        parts = [f"### What the log shows about {label}"]
        if game_state.outcome is not None and who[1] not in side.brought():
            parts.append("It was not brought into this game.")
        parts.append("\n".join([
            f"- Item: {mon.item or 'not shown'}", f"- Ability: {mon.ability or 'not shown'}",
            f"- Moves: {', '.join(mon.moves) or 'none shown'}" + (" (a set has four)" if 0 < len(mon.moves) < 4 else ""),
            f"- Nature and stat points: {f'{mon.nature} nature' if mon.nature else 'not shown'}"
            + ("" if mon.nature else ". A battle log never shows them."),
            *(f"- Turn {event.turn}: {label_text(event.text, names)}" for event in events)]))
        forme = likely_forme(mon, meta)
        summary = meta.pokemon_stats.get(forme)
        if summary is not None and not summary.is_empty():
            parts.append(f"**{forme}: Highest rating tier with data** ({summary.source})\n" + self._usage_lines(summary, gen))
            parts.append("*The second list is what is common on other teams, not what this player had.*")
        return "\n\n".join(parts)

    def _usage_lines(self, summary: PokemonMetaSummary, gen: int) -> str:
        items, abilities = self._names(gen, "items"), self._names(gen, "abilities")
        rows = [("Items", {items.get(to_id(k), k): v for k, v in summary.top_items.items()}),
                ("Abilities", {abilities.get(to_id(k), k): v for k, v in summary.top_abilities.items()}),
                ("Moves", {self._move_name(gen, k): v for k, v in summary.top_moves.items()})]
        spreads = [f"- Most common spreads: {'; '.join(summary.top_spreads)}"] if summary.top_spreads else []
        teams = [f"- On {summary.usage * 100:.2f}% of teams"] if summary.usage is not None else []
        return "\n".join([*teams, *(f"- {title}: " + ", ".join(f"{name} {share * 100:.1f}%" for name, share in values.items() if share >= 0.001)
                         for title, values in rows if values), *spreads])

    # -- one on one ---------------------------------------------------------------- #

    def _matchup(
        self, first: Combatant, second: Combatant, game_state: GameState, meta: MetaContext, names: dict[str, str],
    ) -> str:
        gen = self._gen(game_state.format_id)
        evaluator = MatchupEvaluator(self._calc, gen)
        sets = evaluator.index_sets(game_state)
        full = {who: evaluator.enrich_set(sets.get(who) or PokemonSet(species=who[1]), meta) for who in (first, second)}
        one, two = self._label(first, names), self._label(second, names)
        parts = [f"### {one} against {two}, one on one"]
        own = own_field(full[first], full[second], field_together(game_state, first, second))
        best: dict[Combatant, DamageResult | None] = {}
        counts: dict[Combatant, tuple[float, float]] = {}
        lines = []
        moves = {attacker: self._best_move(full[attacker], full[defender], meta, gen, own.calc) for attacker, defender in ((first, second), (second, first))}
        for attacker, defender in ((first, second), (second, first)):
            found, answer = moves[attacker], moves[defender]
            best[attacker] = found[1] if found else None
            drained = drained_by(answer[1] if answer else None, best[attacker])
            saved = saved_by(best[attacker], full[attacker], full[defender], drained)
            counts[attacker] = self.hit_count(best[attacker], saved, drained)
            label = f"**{self._label(attacker, names)} into {self._label(defender, names)}:**"
            if found is None:
                lines.append(f"- {label} the app found no move it can compare. That does not mean it cannot do damage.")
                continue
            origin, result = found
            lines.append(f"- {label} {self._move_name(gen, result.move)} ({origin}) does {_range(result)}. "
                         f"{self._hits(result, saved, drained, self._move_name(gen, answer[1].move) if answer else '')} Calculation: {result.description}")
        parts.append("\n".join(lines))
        faster = self._faster(first, second, full, gen, own.calc)
        if faster is None:
            parts.append("**Speed:** the engine could not say which one moves first, or they tie.")
        else:
            who, high, low = faster
            parts.append(f"**Speed:** {self._label(who, names)} moves first with moves of the same priority ({high} against {low}).")
        parts.append("**Result:** " + self._verdict(first, second, full, best, counts, faster, meta, names, own.calc))
        parts.append(
            f"*Both start at full HP{_field_text(own, full.values())}. {'The healing of Grassy Terrain is not counted. ' if own.calc.terrain == 'Grassy' else ''}These are the strongest reliable "
            "moves that each one showed in this game, or that are among its most common moves and on at least 20% of its sets. "
            "They leave out priority and delayed moves, moves the engine cannot calculate here, and moves that need a condition, "
            "lock the user in, have low accuracy in this weather or get weaker after use (unless one hit is a sure knockout). Other moves could do more damage. Each one uses the "
            "last form it had in this game, such as a Mega. Details that the log does not show use the most common ones. "
            f"{_REPEATS}*")
        return "\n\n".join(parts)

    def _spread(self, lookup: Lookup, pokemon: Sequence[Combatant], game_state: GameState, meta: MetaContext, names: dict[str, str]) -> str:
        gen = self._gen(game_state.format_id)
        evaluator = MatchupEvaluator(self._calc, gen)
        sets = evaluator.index_sets(game_state)
        full = {who: evaluator.enrich_set(sets.get(who) or PokemonSet(species=who[1]), meta) for who in (
            *pokemon, *((side.player, name) for side in game_state.sides if side.player == pokemon[1][0] for name in side.brought()))}
        who, rival = pokemon[0], pokemon[1]
        full[who] = full[who].model_copy(update={"item": self._names(gen, "items").get(to_id(full[who].item), full[who].item)})
        own = own_field(full[who], full[rival], field_together(game_state, who, rival))
        best = self._best_move(full[rival], full[who], meta, gen, own.calc, one_hit=True)
        move = (self._move_name(gen, lookup.move), "the move you named") if lookup.move else (self._move_name(gen, best[1].move), best[0]) if best else None
        fast = pokemon[-1] if lookup.outspeed and (not lookup.survive or len(pokemon) == 3) else None
        return spread_answer(SpreadSearch(self._calc, gen, full[who], own.calc), SpreadAsk(
            mon=self._label(who, names), attacker=self._label(rival, names), attacker_set=full[rival], move=move, survive=lookup.survive, outspeed=lookup.outspeed,
            faster_than=(self._label(fast, names), full[fast]) if fast else None, field_from=own.told(),
            rivals=[(name, found) for (player, name), found in full.items() if player == rival[0] and (player, name) != who]))

    def _best_move(
        self, attacker: PokemonSet, defender: PokemonSet, meta: MetaContext, gen: int, field: CalcField, *, one_hit: bool = False,
    ) -> tuple[str, DamageResult] | None:
        """The reliable move that surely knocks out in the fewest hits, then with the highest minimum damage, and why it is a candidate.

        ``one_hit`` asks for the most one hit can do instead: low accuracy or a drop after use does not matter then."""
        skipped = CONDITIONAL_MOVES if one_hit else UNRELIABLE_MOVES | _WEAKER_AFTER_USE
        skipped = skipped - RELIABLE_IN.get(field.weather, frozenset()) - ({"headsmash"} if to_id(attacker.ability) == "rockhead" else frozenset())
        if "noguard" in (to_id(attacker.ability), to_id(defender.ability)):
            skipped = skipped - INACCURATE_MOVES
        found: list[tuple[str, DamageResult]] = []
        for move, origin in self._candidates(attacker, meta).items():
            left_out = to_id(move) in skipped
            if left_out and (one_hit or to_id(move) not in _ONE_USE):
                continue
            try:
                if self._calc.move_info(gen, move).is_damaging:
                    result = self._calc.calculate(CalcRequest(
                        gen=gen, attacker=attacker, defender=defender, move=self._move_name(gen, move), spread_hit=False,
                        field=field))
                    if not left_out or result.min_percent >= 100:
                        found.append((origin, result))
            except CalcEngineError:
                continue
        if one_hit:
            return max(found, key=lambda entry: entry[1].max_percent, default=None)

        def order(entry: tuple[str, DamageResult]) -> tuple[float, float]:
            plain = entry[1].model_copy(update={"description": ""})  # an effect on one hit does not make a move worse
            return -self.hit_count(plain, saved_by(entry[1], attacker, defender))[1], entry[1].min_percent

        return max((entry for entry in found if entry[1].max_percent > 0), key=order, default=None)

    @staticmethod
    def _candidates(mon: PokemonSet, meta: MetaContext) -> dict[str, str]:
        """Moves shown in this game and common ones (of those the usage summary keeps), with why each is here."""
        found = {move: "shown in this game" for move in mon.moves}
        seen = {to_id(move) for move in mon.moves}
        name, usage = usage_of(mon, meta)
        for move, share in (usage.top_moves if usage else {}).items():
            if share >= _COMMON_MOVE and to_id(move) not in seen:
                seen.add(to_id(move))
                found[move] = f"on {share * 100:.1f}% of {name} sets"
        return found

    def _hits(self, result: DamageResult, saved: str, drained: tuple[float, float], drain: str) -> str:
        fewest, most = self.hit_count(result, saved, drained)
        if most == math.inf:
            return ("There is no hit count, because the damage can be 0%, the target can heal as much, or something in the calculation "
                    "only affects one hit.")
        heals = next((what for name, what in _HEALS.values() if saved.endswith(name)), "")
        reasons = [f"{saved} {heals or 'stops a knockout from full HP'}"] if saved else []
        if (fewest, most) != self.hit_count(result, saved):
            reasons.append(f"{drain} heals {drained[0]:g}-{drained[1]:g}% each turn")
        why = f", because {' and '.join(reasons)}" if reasons else ""
        if fewest == most:
            return f"It needs {most} {'hit' if most == 1 else 'hits'}{why}."
        return f"It needs {fewest} to {most} hits{why}."

    def _faster(
        self, first: Combatant, second: Combatant, full: dict[Combatant, PokemonSet], gen: int, field: CalcField,
    ) -> tuple[Combatant, int, int] | None:
        try:
            speed = self._calc.compare_speed(CalcRequest(
                gen=gen, attacker=full[first], defender=full[second], move="Tackle",
                field=field))
        except CalcEngineError:
            return None
        if speed.attacker_first is None or speed.is_tie:
            return None
        return (first if speed.attacker_first else second), speed.faster_speed, speed.slower_speed

    def _verdict(
        self, first: Combatant, second: Combatant, full: dict[Combatant, PokemonSet], best: dict[Combatant, DamageResult | None],
        counts: dict[Combatant, tuple[float, float]], faster: tuple[Combatant, int, int] | None, meta: MetaContext, names: dict[str, str], field: CalcField,
    ) -> str:
        """A winner only when the faster one surely knocks out the other before it acts.

        Longer exchanges are never called: stat drops, priority, healing and other effects change later hits."""
        unsettled = "These numbers do not settle who would win."
        applied = (_WEATHER.keys() if field.weather else frozenset[str]()) | (_TERRAIN.keys() if field.terrain else frozenset[str]())
        for who, other in ((first, second), (second, first)):
            acts_first = faster is not None and faster[0] == who
            needs, allowed = counts[who][1], counts[other][0]
            if needs == 1 and acts_first:
                item, ability = to_id(full[other].item), to_id(full[other].ability)
                if (item in _EXTRA_LIFE_ITEMS or item.endswith("berry") or ability in _EXTRA_LIFE_ABILITIES | _PRIORITY_ABILITIES
                        or any(to_id(mon.ability) in _ON_ENTRY - applied for mon in full.values())
                        or any(to_id(move) in PRIORITY_MOVES for move in self._candidates(full[other], meta))):
                    return (f"{self._label(who, names)} moves first, and every damage roll is a knockout, but an item, ability or "
                            f"priority move here can change that. {unsettled}")
                return (f"With these sets, {self._label(who, names)} wins if its first hit lands: it moves first, and every "
                        "damage roll is a knockout. A different set can change this.")
            if best[other] is not None and (needs < allowed or (needs == allowed != math.inf and acts_first)):
                return (f"By the hit counts and speed alone, {self._label(who, names)} is ahead, but effects during a longer "
                        f"exchange can change that. {unsettled}")
        return unsettled

    # -- another item ---------------------------------------------------------------- #

    def _item(
        self, who: Combatant, item: str, game_state: GameState, meta: MetaContext, names: dict[str, str],
    ) -> str:
        gen, label = self._gen(game_state.format_id), self._label(who, names)
        title = f"### If {label} had held {item}"
        if to_id(item) not in self._names(gen, "items") or not item_exists(game_state.format_id, item):
            return f"{title}\n\nThe damage engine's item list for this regulation does not have {item}."
        side = next((side for side in game_state.sides if side.player == who[0]), None)
        mon = next((mon for mon in side.team if mon.species == who[1]), None) if side else None
        if side is None or mon is None or game_state.outcome is None or not game_state.outcome.events:
            return f"{title}\n\n{who[1]} has no recorded battle here, so the app cannot say what the item would have changed."
        if to_id(mon.item) == to_id(item):
            return f"{title}\n\nThe log shows that it already held {item} in this game."
        if who[1] not in side.brought():
            return f"{title}\n\n{label} was not brought into this game, so the item would not have changed it."
        # Its own Mega, not one it copied with Transform: Ditto can become Scrafty-Mega without a stone.
        # A base can be shorter or longer than the name: Floette-Eternal has Floette-Mega, Meowstic has Meowstic-M-Mega.
        bases = {forme: f"{forme.split('-Mega')[0]}-" for forme in mon.battle_formes if "-Mega" in forme}
        mega = next((forme for forme, base in bases.items()
                     if f"{who[1]}-".startswith(base) or base.startswith(f"{who[1]}-")), None)
        if mega is not None:
            return (f"{title}\n\nIt became {mega} in this game, which needs its Mega Stone. With {item}, it could not have Mega "
                    "Evolved, so the turns after that would have been different. The app cannot work out that game.")
        if to_id(item) == "focussash":
            return f"{title}\n\n{self._sash(who, game_state)}"
        if _used_up(item):
            return (f"{title}\n\n{item} can be used up, or it only works at certain moments. The app does not work out when that "
                    "would happen, so it cannot say what would have changed.")
        blocked = self._choice_lock(who, game_state) if to_id(item).startswith("choice") else []
        changes = self._item_changes(who, item, game_state, meta, names, known_item=mon.item is not None)
        parts = [title]
        if blocked:
            parts.append(f"**Moves it could not have chosen:** {item} only lets its holder repeat its first move until it "
                         "switches out.\n" + "\n".join(f"- {line}" for line in blocked))
        if changes:
            more = f"\n- {len(changes) - _MAX_LINES} more changes are not shown." if len(changes) > _MAX_LINES else ""
            parts.append("**What the engine would change, one action at a time:**\n"
                         + "\n".join(f"- {line}" for line in changes[:_MAX_LINES]) + more)
        else:
            parts.append("The engine found no change to the damage or the speed order of the moves in this game.")
        parts.append(
            f"*The first figures use the item {who[1]} had at that moment, or no item if the log does not show it. Other Pokemon use "
            "the item shown or the most common one, but never a Berry that is only assumed. Each line changes only that action. "
            "HP, knockouts and later turns stay as the log shows them, so this does not say who would have won. It covers damage and Speed. It does not cover other "
            "effects, such as healing, recoil, flinching, accuracy, or changes to how long weather or screens last.*")
        return "\n\n".join(parts)

    @staticmethod
    def _sash(who: Combatant, game_state: GameState) -> str:
        """A Focus Sash leaves its holder at 1 HP when one hit would knock it out from full HP."""
        outcome = game_state.outcome
        assert outcome is not None
        works = "A Focus Sash only works when one hit would knock its holder out from full HP."
        for event in outcome.events:
            for hit in event.hits:
                if (hit.player, hit.species) != who or hit.hp_after != 0.0:
                    continue
                before = event.state.mon(*who).hp_percent if event.state is not None else None
                move = f"{event.actor}'s {event.move} knocked it out on turn {event.turn}"
                if before is None:
                    return f"{works} {move}, but the log does not show its HP before that hit, so this cannot be settled."
                if before < 100:
                    return f"{works} {move}, when it had {before:g}% HP. The Sash would not have prevented that knockout."
                if event.hit_count > 1:
                    return (f"{works} {move} from full HP, but that move hit {event.hit_count} times. The Sash can only stop "
                            "the first hit, so it would not have been enough by itself.")
                return (f"{works} {move} from full HP. Unless something had removed or blocked the Sash, it would have left "
                        f"{who[1]} at 1 HP. The app cannot work out the rest of the game after that.")
        if any((ko.player, ko.fainted) == who for ko in outcome.kos):
            return f"{works} It fainted, but not from a move's direct damage, so the Sash would not have prevented that."
        return f"{works} It never fainted in this game, so the Sash would not have prevented a knockout."

    @staticmethod
    def _choice_lock(who: Combatant, game_state: GameState) -> list[str]:
        outcome = game_state.outcome
        assert outcome is not None
        locked, found = "", []
        for event in outcome.events:
            if (event.actor_player, event.actor) != who:
                continue
            if event.kind == "switch":
                locked = ""
            elif event.kind == "move" and event.move:
                locked = locked or event.move
                if to_id(event.move) != to_id(locked):
                    found.append(f"Turn {event.turn}: it used {event.move}, after {locked}.")
        return found

    def _item_changes(
        self, who: Combatant, item: str, game_state: GameState, meta: MetaContext, names: dict[str, str], *, known_item: bool,
    ) -> list[str]:
        """Each action whose damage or speed order changes. An assumed item is never compared with the new one: the
        difference could come from the assumption, such as a Berry that halves a hit."""
        def as_played(moment: MoveMoment, attacker: Combatant, defender: Combatant) -> CalcRequest:
            request = moment.request(attacker, defender, moment.event.move)
            for role, mon in (("attacker", attacker), ("defender", defender)):
                assumed = not moment.item_known(mon) and not (mon == who and known_item)
                if assumed and (mon == who or to_id(getattr(request, role).item).endswith("berry")):
                    request = self._holding(request, None, attacker=role == "attacker")
            return request

        lines: list[str] = []
        order_shown: set[Combatant] = set()
        for moment in TurnReplaySimulator(self._calc, self._default_gen).moments(game_state, meta):
            for attacker, defender in self._involving(who, moment):
                before = as_played(moment, attacker, defender)
                after = self._holding(before, item, attacker=attacker == who)
                label = f"Turn {moment.turn}: {self._label(attacker, names)}'s {moment.event.move} into {self._label(defender, names)}"
                try:
                    if self._calc.move_info(before.gen, moment.event.move).is_damaging:
                        old, new = self._calc.calculate(before), self._calc.calculate(after)
                        if (old.min_percent, old.max_percent) != (new.min_percent, new.max_percent):
                            hp = moment.hp(defender)
                            left = f", with {defender[1]} at {hp:g}% HP" if hp is not None else ""
                            lines.append(f"{label}{left}: {_range(old)} ({old.ko_chance_text or 'no KO'}) would become "
                                         f"{_range(new)} ({new.ko_chance_text or 'no KO'}).")
                except CalcEngineError:
                    continue
            if moment.actor != who:
                continue
            for rival in moment.opponents():
                before = as_played(moment, who, rival)
                try:
                    old_speed = self._calc.compare_speed(before).attacker_first
                    new_speed = self._calc.compare_speed(self._holding(before, item, attacker=True)).attacker_first
                except CalcEngineError:
                    continue
                if old_speed is not new_speed and rival not in order_shown:
                    order_shown.add(rival)
                    order = {True: "before", False: "after", None: "in a speed tie with"}
                    lines.append(f"Turn {moment.turn}: with moves of the same priority, it would go from acting {order[old_speed]} "
                                 f"to acting {order[new_speed]} {self._label(rival, names)}.")
        return lines

    @staticmethod
    def _involving(who: Combatant, moment: MoveMoment) -> Iterator[tuple[Combatant, Combatant]]:
        for target in moment.targets():
            if target[0] != moment.actor[0] and who in (moment.actor, target):
                yield moment.actor, target

    @staticmethod
    def _holding(request: CalcRequest, item: str | None, *, attacker: bool) -> CalcRequest:
        role = "attacker" if attacker else "defender"
        changed = getattr(request, role).model_copy(update={"item": item})
        return request.model_copy(update={role: changed})
