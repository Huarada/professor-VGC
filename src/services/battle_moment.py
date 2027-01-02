"""The battle as it stood when one move was used.

Every per-move re-check reads it through one :class:`MoveMoment`, so they
agree on field, HP, status, item and stat stages at that move (from the
parser's ``BattleSnapshot``). Without a snapshot (structured input, tests)
it falls back to the turn-level ``FieldConditions`` and ``side_of()``.
"""

from __future__ import annotations

from src.domain.models import (
    BattleEvent,
    BattleSnapshot,
    CalcField,
    CalcRequest,
    GameState,
    MetaContext,
    PokemonSet,
    SideField,
)
from src.domain.names import to_id
from src.services.battle_context import forme_bases
from src.services.matchup_evaluator import MatchupEvaluator, SetIndex

SIDE_GUARDS = frozenset(map(to_id, ("Wide Guard", "Quick Guard", "Mat Block", "Crafty Shield")))
STALLING = SIDE_GUARDS | frozenset(map(to_id, (
    "Protect", "Detect", "Endure", "Spiky Shield", "Baneful Bunker", "King's Shield", "Silk Trap", "Burning Bulwark", "Obstruct")))
RELIABLE_IN = {"Rain": frozenset({"hurricane", "thunder", "bleakwindstorm", "wildboltstorm", "sandsearstorm", "electroshot"}),
               "Sun": frozenset({"solarbeam", "solarblade"}), "Snow": frozenset({"blizzard"})}
"""Moves that never miss, or need no charge turn, in that weather (ADR-156)."""
_CHARGED = frozenset(map(to_id, ("Solar Beam", "Solar Blade", "Electro Shot", "Meteor Beam", "Sky Attack", "Skull Bash", "Razor Wind",
                                 "Fly", "Dig", "Dive", "Bounce", "Phantom Force", "Shadow Force")))
RANDOM_TARGET = frozenset(map(to_id, ("Outrage", "Petal Dance", "Thrash", "Raging Fury")))
"""The game picks which opponent these hit, so nobody can aim them at one of two."""

Combatant = tuple[str, str]  # (player, species)
BoostLedger = dict[Combatant, dict[str, int]]


class MoveMoment:
    """Read-only view of the battle at one move event."""

    def __init__(
        self,
        *,
        game_state: GameState,
        event: BattleEvent,
        meta: MetaContext,
        sets: SetIndex,
        evaluator: MatchupEvaluator,
        boosts: BoostLedger,
        gen: int,
    ) -> None:
        self.event = event
        self.turn = event.turn
        self.actor: Combatant = (event.actor_player, event.actor)
        self._game = game_state
        self._state: BattleSnapshot | None = event.state
        self._meta = meta
        self._sets = sets
        self._evaluator = evaluator
        self._boosts = boosts
        self._gen = gen
        self._side_of = game_state.side_of()
        self._enriched: dict[Combatant, PokemonSet] = {}

    def seen_by(self, who: Combatant, sets: SetIndex) -> MoveMoment | None:
        """The same moment for another Pokemon on the field, before it chose a move, with other known sets."""
        if self._state is None or who[1] not in self._state.active.get(who[0], []):
            return None
        event = self.event.model_copy(update={"actor_player": who[0], "actor": who[1], "move": "", "effects": [], "hits": [], "hit_count": 0})
        return MoveMoment(game_state=self._game, event=event, meta=self._meta, sets=sets, evaluator=self._evaluator, boosts=self._boosts, gen=self._gen)

    # -- what the log shows ------------------------------------------------- #

    def log_shows_damage(self, target: Combatant) -> bool:
        before = self.hp(target)
        return before is not None and any(
            hit.hp_after is not None and hit.hp_after < before
            for hit in self.event.hits if (hit.player, hit.species) == target
        )

    def already_acted(self) -> set[Combatant]:
        """Opponents that used their move earlier this turn, so they could not attack again."""
        found: set[Combatant] = set()
        for event in self._game.outcome.events if self._game.outcome else []:
            if event is self.event:
                break
            if event.kind == "move" and event.turn == self.turn and event.actor_player != self.actor[0]:
                found.add((event.actor_player, event.actor))
        return found

    def _past(self) -> list[BattleEvent]:
        """Every event before this move."""
        events = self._game.outcome.events if self._game.outcome else []
        return events[:next((index for index, event in enumerate(events) if event is self.event), len(events))]

    def arrivals(self) -> dict[Combatant, str]:
        """Pokemon that came in earlier this turn -> the one each replaced: none could act, and no move was chosen knowing
        that it would be there."""
        return {(event.actor_player, event.actor): event.replaced for event in self._past()
                if event.kind == "switch" and event.turn == self.turn and self.turn > 0}

    def just_protected(self) -> bool:
        """The actor's Protect worked last turn, so another one would probably fail."""
        return any(event.kind == "move" and event.turn == self.turn - 1 and (event.actor_player, event.actor) == self.actor
                   and to_id(event.move) in STALLING and "failed" not in event.effects for event in self._past())

    def held_by_encore(self) -> bool:
        """Whether an opponent's Encore left the actor only the move it used."""
        return self._state is not None and self._state.mon(*self.actor).encored

    def needs_charge(self, who: Combatant, move: str) -> bool:
        """``move`` would only start charging this turn, so it could not hit yet."""
        key = to_id(move)
        if key not in _CHARGED or key in RELIABLE_IN.get(self._weather(), ()) or to_id(self.combatant(who).item) == "powerherb":
            return False
        if to_id(self.combatant(who).ability) == "megasol" and key.startswith("solar"):
            return False
        return not any(event.kind == "move" and event.turn == self.turn - 1 and (event.actor_player, event.actor) == who
                       and to_id(event.move) == key and not event.hits for event in self._past())

    def choice_note(self) -> str:
        """What the actor's player could not know or choose, for the evidence (ADR-162)."""
        if self.held_by_encore():
            return f"Encore held {self.actor[1]} to {self.event.move} this turn: it could not choose another move."
        arrivals = self.arrivals()
        aimed = {*self.targets(), *((player, species) for entry in self.event.unaffected_targets
                                    for player, _, species in [entry.partition(":")])}
        return " ".join(f"{who[1]} came in this turn{f' for {replaced}' if replaced else ''}: this move was chosen before "
                        f"{who[1]} was on the field." for who, replaced in arrivals.items() if who in aimed and who[0] != self.actor[0])

    def acted_before(self, other: Combatant) -> bool | None:
        """Whether the actor used its first move of the turn before ``other``; None when ``other`` used none."""
        base = forme_bases(self._game)
        who, rival = base.get(self.actor, self.actor[1]), base.get(other, other[1])
        acted = [(event.actor_player, base.get((event.actor_player, event.actor), event.actor))
                 for event in (self._game.outcome.events if self._game.outcome else [])
                 if event.kind == "move" and event.turn == self.turn]
        first, second = (self.actor[0], who), (other[0], rival)
        return acted.index(first) < acted.index(second) if first in acted and second in acted else None

    # -- Pokemon ------------------------------------------------------------ #

    def combatant(self, who: Combatant) -> PokemonSet:
        """The enriched set for ``who`` with its status/item/boosts at this move."""
        cached = self._enriched.get(who)
        if cached is None:
            player, species = who
            base = self._sets.get(who) or PokemonSet(species=species)
            status: str | None = None
            item: str | None = None
            if self._state is not None:
                mon = self._state.mon(player, species)
                status, item = mon.status, mon.item
                # Only the forme it has AT THIS MOVE: not a Mega it evolves into
                # later, not Mimikyu-Busted while the disguise still holds.
                base = base.model_copy(update={
                    "battle_formes": [mon.forme] if mon.forme else [],
                    "types": list(mon.types), "type_ability_used": mon.type_ability_used,
                    "slow_start": mon.slow_start,
                })
                base = self._transformed(base, mon.forme)
            cached = self._evaluator.enrich_set(
                base, self._meta, status=status, item=item, boosts=self._boosts.get(who, {}),
            )
            self._enriched[who] = cached
        return cached

    def _transformed(self, mon: PokemonSet, forme: str) -> PokemonSet:
        """A Transform target's species also brings its ability (Imposter Ditto
        copying Mawile has Huge Power); a forme of the same species keeps its own."""
        if not forme or forme.startswith(f"{mon.species}-"):
            return mon
        target = next(
            (s for (_player, name), s in self._sets.items() if forme in (name, *s.battle_formes)),
            None,
        )
        if target is None:
            return mon
        ability = self._evaluator.enrich_set(target, self._meta).ability
        return mon.model_copy(update={"ability": ability}) if ability else mon

    @property
    def attacker(self) -> PokemonSet:
        return self.combatant(self.actor)

    def item_known(self, who: Combatant) -> bool:
        """Whether the log already showed ``who``'s item (else it is back-filled)."""
        return self._state is not None and self._state.mon(*who).item is not None

    def hp(self, who: Combatant) -> float | None:
        """HP percent of ``who`` right before this move (None = unknown)."""
        if self._state is None:
            return None
        return self._state.mon(*who).hp_percent

    def owner(self, species: str, *, opposing_to: str = "") -> str:
        """Player owning ``species``, preferring the side opposite ``opposing_to``
        (a mirror-match species exists on both sides)."""
        for side in self._game.sides:
            names = side.brought() or [mon.species for mon in side.team]
            if side.player != opposing_to and species in names:
                return side.player
        return self._side_of.get(species, "")

    def targets(self) -> list[Combatant]:
        """Every Pokemon this move hit or was blocked by, side-qualified."""
        if self.event.hits:
            return [(hit.player, hit.species) for hit in self.event.hits]
        names = list(self.event.targets) + [
            b for b in self.event.blocked if b not in self.event.targets
        ]
        return [(self.owner(name, opposing_to=self.actor[0]), name) for name in names]

    def opponents(self) -> list[Combatant]:
        """Opposing Pokemon on the field at this move (falls back to the
        move's own first target when the field isn't known)."""
        if self._state is not None:
            found = [
                (player, species)
                for player, species_list in self._state.active.items()
                if player != self.actor[0]
                for species in species_list
            ]
            if found:
                return found
        targets = [t for t in self.targets() if t[0] != self.actor[0]]
        return targets[:1]

    def ally(self, who: Combatant) -> Combatant | None:
        """The other Pokemon on ``who``'s side of the field, if any."""
        if self._state is None:
            return None
        player, species = who
        others = [s for s in self._state.active.get(player, []) if s != species]
        return (player, others[0]) if others else None

    def bench(self, player: str) -> list[str]:
        """Brought Pokemon of ``player`` that could switch in at this move."""
        if self._state is None:
            return []
        on_field = set(self._state.active.get(player, []))
        fainted = set(self._state.fainted.get(player, []))
        side = next((s for s in self._game.sides if s.player == player), None)
        brought = side.brought() if side is not None else []
        return [name for name in brought if name not in on_field and name not in fainted]

    # -- field -------------------------------------------------------------- #

    def _weather(self) -> str:
        if self._state is not None:
            return self._state.weather
        field = self._game.field
        active = field.weather_on(self.turn) if field else []
        return active[-1] if active else ""

    def _terrain(self) -> str:
        if self._state is not None:
            return self._state.terrain
        field = self._game.field
        active = field.terrain_on(self.turn) if field else []
        return active[-1] if active else ""

    def _screens(self, player: str) -> list[str]:
        if self._state is not None:
            return self._state.screens.get(player, [])
        field = self._game.field
        return field.screens_on(player, self.turn) if field else []

    def _tailwind(self, player: str) -> bool:
        if self._state is not None:
            return player in self._state.tailwind
        field = self._game.field
        return bool(player and field and field.tailwind_active(player, self.turn))

    def trick_room(self) -> bool:
        if self._state is not None:
            return self._state.trick_room
        field = self._game.field
        return bool(field and field.trick_room_active(self.turn))

    def _rooms(self) -> list[str]:
        """Gravity / Magic Room / Wonder Room (only known from a snapshot)."""
        return list(self._state.rooms) if self._state is not None else []

    def _friend_guard(self, defender: Combatant) -> bool:
        ally = self.ally(defender)
        # By id: a Chaos back-filled ability is "friendguard", a revealed one "Friend Guard".
        return ally is not None and to_id(self.combatant(ally).ability) == "friendguard"

    def field(self, attacker: Combatant, defender: Combatant) -> CalcField:
        """Calc field for ``attacker`` hitting ``defender`` at this move."""
        screens = set(self._screens(defender[0]))
        rooms = set(self._rooms())
        return CalcField(
            weather=self._weather(),
            terrain=self._terrain(),
            trick_room=self.trick_room(),
            gravity="Gravity" in rooms,
            magic_room="Magic Room" in rooms,
            wonder_room="Wonder Room" in rooms,
            attacker_side=SideField(
                tailwind=self._tailwind(attacker[0]),
                helping_hand=attacker == self.actor and "helping hand" in self.event.effects,
            ),
            defender_side=SideField(
                tailwind=self._tailwind(defender[0]),
                reflect="Reflect" in screens,
                light_screen="Light Screen" in screens,
                aurora_veil="Aurora Veil" in screens,
                friend_guard=self._friend_guard(defender),
            ),
        )

    def request(self, attacker: Combatant, defender: Combatant, move: str) -> CalcRequest:
        """Damage request for ``attacker``'s ``move`` into ``defender`` right now."""
        used = attacker == self.actor and move == self.event.move
        return CalcRequest(
            gen=self._gen,
            attacker=self.combatant(attacker),
            defender=self.combatant(defender),
            move=move,
            field=self.field(attacker, defender),
            defender_hp_percent=self.hp(defender),
            attacker_hp_percent=self.hp(attacker),
            attacker_allies_fainted=self._fainted_count(attacker[0]),
            attacker_hits_taken=self._state.mon(*attacker).hits_taken
            if self._state is not None and to_id(move) == "ragefist" else None,
            # Only the move actually used has a known hit count / target count.
            hits=self.event.hit_count or None if used else None,
            spread_hit="spread" in self.event.effects if used else None,
            after_failed_move=used and self.event.after_failed_move,
        )

    def _fainted_count(self, player: str) -> int:
        """Pokemon ``player`` has lost so far (only known from a snapshot)."""
        return len(self._state.fainted.get(player, [])) if self._state is not None else 0

    def conditions(self) -> list[str]:
        """Human-readable field conditions active at this move."""
        labels: list[str] = []
        for side in self._game.sides:
            if self._tailwind(side.player):
                labels.append(f"Tailwind {side.player}")
        if self.trick_room():
            labels.append("Trick Room")
        if self._weather():
            labels.append(f"weather {self._weather()}")
        if self._terrain():
            labels.append(f"terrain {self._terrain()}")
        labels.extend(self._rooms())
        for side in self._game.sides:
            labels.extend(f"{screen} {side.player}" for screen in self._screens(side.player))
        if "helping hand" in self.event.effects:
            labels.append(f"Helping Hand ({self.event.actor})")
        return labels


# Moves that shield only their user; Wide Guard / Quick Guard and the like do not stop every move.
_SELF_PROTECT = frozenset({"protect", "detect", "spikyshield", "banefulbunker", "kingsshield", "silktrap",
                           "burningbulwark", "obstruct"})


def protected_by_turn(events: list[BattleEvent]) -> dict[int, set[Combatant]]:
    """turn -> Pokemon behind their own Protect that turn: they could neither be hit nor attack (ADR-086)."""
    found: dict[int, set[Combatant]] = {}
    for event in events:
        if event.kind != "move":
            continue
        if to_id(event.move) in _SELF_PROTECT and "failed" not in event.effects:
            found.setdefault(event.turn, set()).add((event.actor_player, event.actor))
        for hit in event.hits:
            if to_id(hit.blocked_by) in _SELF_PROTECT:
                found.setdefault(event.turn, set()).add((hit.player, hit.species))
    return found
