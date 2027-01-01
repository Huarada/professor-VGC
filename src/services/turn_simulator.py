"""Turn-by-turn deterministic verification (the per-turn feedback loop).

For every move used, re-consult the engine under the battle state at that
move (``MoveMoment``): projected vs. actual damage, better confirmed moves
into every target, speed order, incoming KO threats and Protect / switch /
speed-control options. One ``TurnCheck`` per action.
"""

from __future__ import annotations

from collections.abc import Iterator

from src.domain.exceptions import CalcEngineError
from src.domain.interfaces import CalcEngineAdapter
from src.domain.models import (
    BattleEvent,
    CalcRequest,
    DamageResult,
    GameState,
    MetaContext,
    MoveInfo,
    OptimalMoveOption,
    ProtectRead,
    SpeedComparison,
    TurnCheck,
    TurnDamageCheck,
)
from src.domain.names import to_id
from src.domain.regulation import calc_generation
from src.services.battle_moment import RANDOM_TARGET, BoostLedger, Combatant, MoveMoment, protected_by_turn
from src.services.decision_review import DecisionReviewer, TurnDanger
from src.services.game_log_answers import team_species
from src.services.matchup_evaluator import MatchupEvaluator

_BEST_ALTERNATIVES_KEPT = 4


def _parse_percent(text: str) -> float | None:
    """Parse a "43%" (or bare "43") string into 43.0; None if unparseable —
    never lets a malformed log fragment crash the per-turn walk."""
    try:
        return float(text.rstrip("%"))
    except ValueError:
        return None


class _MemoizedCalc:
    """Caches engine answers for one simulation (each call is a Node IPC trip)."""

    def __init__(self, engine: CalcEngineAdapter) -> None:
        self._engine = engine
        self._damage: dict[str, DamageResult | CalcEngineError] = {}
        self._speed: dict[str, SpeedComparison | CalcEngineError] = {}
        self._moves: dict[tuple[int, str], MoveInfo] = {}
        self._formes: dict[tuple[int, str], bool] = {}
        self._abilities: dict[tuple[int, str], str] = {}

    def calculate(self, request: CalcRequest) -> DamageResult:
        key = request.model_dump_json()
        if key not in self._damage:
            try:
                self._damage[key] = self._engine.calculate(request)
            except CalcEngineError as exc:
                self._damage[key] = exc
        cached = self._damage[key]
        if isinstance(cached, CalcEngineError):
            raise cached
        return cached

    def compare_speed(self, request: CalcRequest) -> SpeedComparison:
        key = request.model_dump_json()
        if key not in self._speed:
            try:
                self._speed[key] = self._engine.compare_speed(request)
            except CalcEngineError as exc:
                self._speed[key] = exc
        cached = self._speed[key]
        if isinstance(cached, CalcEngineError):
            raise cached
        return cached

    def move_info(self, gen: int, move: str) -> MoveInfo:
        key = (gen, move)
        if key not in self._moves:
            self._moves[key] = self._engine.move_info(gen, move)
        return self._moves[key]

    def forme_resolves(self, gen: int, species: str) -> bool:
        key = (gen, species)
        if key not in self._formes:
            self._formes[key] = self._engine.forme_resolves(gen, species)
        return self._formes[key]

    def forme_ability(self, gen: int, species: str) -> str:
        key = (gen, species)
        if key not in self._abilities:
            self._abilities[key] = self._engine.forme_ability(gen, species)
        return self._abilities[key]

    def close(self) -> None:
        self._engine.close()


def _items_eaten_per_move(events: list[BattleEvent]) -> dict[int, dict[Combatant, set[str]]]:
    """move event index -> items (ids) each Pokemon lost before the next move."""
    eaten: dict[int, dict[Combatant, set[str]]] = {}
    current: int | None = None
    for index, event in enumerate(events):
        if event.kind == "move":
            current = index
        elif current is not None and event.kind == "item" and event.effects[1:2] == ["lost"]:
            who = (event.actor_player, event.actor)
            eaten.setdefault(current, {}).setdefault(who, set()).add(to_id(event.effects[0]))
    return eaten


def _berry_contradicted(
    moment: MoveMoment,
    target: Combatant,
    request: CalcRequest,
    dmg: DamageResult,
    eaten: dict[Combatant, set[str]],
) -> bool:
    """A back-filled berry the calc applied (a resist berry halving this hit)
    that the log shows was NOT eaten: the target never held it."""
    item = to_id(request.defender.item)
    return (
        item.endswith("berry")
        and not moment.item_known(target)
        and item in to_id(dmg.description)
        and item not in eaten.get(target, set())
    )


class TurnReplaySimulator:
    """Re-runs the deterministic engine for each action in the battle timeline."""

    def __init__(self, calc_engine: CalcEngineAdapter, default_gen: int = 9) -> None:
        self._engine = calc_engine
        self._gen = default_gen

    def simulate(self, game_state: GameState, meta: MetaContext) -> list[TurnCheck]:
        """Return one TurnCheck per move actually used (skips switches/faints)."""
        if game_state.outcome is None:
            return []
        calc = _MemoizedCalc(self._engine)
        gen = calc_generation(game_state.format_id, self._gen)  # Champions has its own rules
        evaluator = MatchupEvaluator(calc, gen)
        reviewer = DecisionReviewer(calc, gen)
        eaten = _items_eaten_per_move(game_state.outcome.events)
        protected = protected_by_turn(game_state.outcome.events)
        return [self._check(moment, calc, evaluator, reviewer, eaten.get(index, {}), protected.get(moment.turn, set()))
                for index, moment in self._indexed_moments(game_state, meta, evaluator, gen)]

    def moments(self, game_state: GameState, meta: MetaContext) -> Iterator[MoveMoment]:
        """The battle at each move used. Read each one before asking for the next: the stat stages are shared."""
        gen = calc_generation(game_state.format_id, self._gen)
        for _, moment in self._indexed_moments(game_state, meta, MatchupEvaluator(self._engine, gen), gen):
            yield moment

    def danger(self, game_state: GameState, meta: MetaContext, who: Combatant, turn: int) -> TurnDanger | None:
        """What ``who`` faced when the turn was chosen, with only the moves shown before it; None when it was not there."""
        gen = calc_generation(game_state.format_id, self._gen)
        evaluator = MatchupEvaluator(self._engine, gen)
        shown: dict[Combatant, set[str]] = {}
        for _, moment in self._indexed_moments(game_state, meta, evaluator, gen):
            if moment.turn == turn:
                known = {mon: found.model_copy(update={"moves": [move for move in found.moves if to_id(move) in shown.get(mon, ())]})
                         for mon, found in evaluator.index_sets(game_state).items()}
                start = moment.seen_by(who, known)
                return DecisionReviewer(self._engine, gen).danger(start) if start is not None else None
            shown.setdefault((moment.actor[0], team_species(game_state, *moment.actor)), set()).add(to_id(moment.event.move))
        return None

    def _indexed_moments(
        self, game_state: GameState, meta: MetaContext, evaluator: MatchupEvaluator, gen: int,
    ) -> Iterator[tuple[int, MoveMoment]]:
        sets = evaluator.index_sets(game_state)
        # Stat stages per (player, species), replayed in event order: a switch
        # resets them, boosts accumulate, each move reads the current value.
        boosts: BoostLedger = {}
        for index, event in enumerate(game_state.outcome.events if game_state.outcome else []):
            if event.kind == "switch":
                boosts[(event.actor_player, event.actor)] = {}
            elif event.kind == "boost":
                self._apply_boost_event(boosts, event)
            elif event.kind == "move" and event.move:
                yield index, MoveMoment(
                    game_state=game_state, event=event, meta=meta, sets=sets,
                    evaluator=evaluator, boosts=boosts, gen=gen,
                )

    def _check(
        self,
        moment: MoveMoment,
        calc: _MemoizedCalc,
        evaluator: MatchupEvaluator,
        reviewer: DecisionReviewer,
        eaten: dict[Combatant, set[str]],
        protected: set[Combatant],
    ) -> TurnCheck:
        event = moment.event
        damaging = evaluator.is_damaging(event.move)
        targets = moment.targets()
        threats = reviewer.threats(moment, exclude=protected | set(moment.arrivals()))
        acted = moment.already_acted()
        # The speed line compares against an opponent: a spread move may list the partner first (ADR-083).
        first_target = next((t for t in targets if t[0] != moment.actor[0]), None)
        return TurnCheck(
            turn=event.turn,
            actor=event.actor,
            actor_player=event.actor_player,
            actor_hp_percent=moment.hp(moment.actor),
            move=event.move,
            effects=list(event.effects),
            conditions=moment.conditions(),
            damage_checks=self._damage_checks(moment, calc, targets, eaten) if damaging else [],
            best_alternatives=self._best_alternatives(moment, calc, evaluator, protected),
            incoming_threats=[t for t in threats if (t.attacker_player, t.attacker) not in acted],
            decision_options=reviewer.options(moment, threats, acted),
            speed=self._speed_for(moment, calc, first_target),
            note="" if damaging else self._non_damaging_note(event.move),
            choice_note=moment.choice_note(),
            stat_caveat=evaluator.forme_caveat(
                moment.attacker,
                moment.combatant(first_target) if first_target else None,
            ),
        )

    @staticmethod
    def _apply_boost_event(ledger: BoostLedger, event: BattleEvent) -> None:
        """Apply one boost event (effects = [stat, signed delta]) to the ledger,
        clamped to -6..+6; a stage back at 0 is removed.
        """
        if len(event.effects) != 2:
            return
        stat, delta_str = event.effects
        try:
            delta = int(delta_str)
        except ValueError:
            return
        stage = ledger.setdefault((event.actor_player, event.actor), {})
        new_value = max(-6, min(6, stage.get(stat, 0) + delta))
        if new_value:
            stage[stat] = new_value
        else:
            stage.pop(stat, None)

    # -- per-move checks ----------------------------------------------------- #

    def _damage_checks(
        self,
        moment: MoveMoment,
        calc: _MemoizedCalc,
        targets: list[Combatant],
        eaten: dict[Combatant, set[str]],
    ) -> list[TurnDamageCheck]:
        # Also Pokemon that protected: what a wrong read would have cost.
        actual = self._actual_results(moment.event)
        checks: list[TurnDamageCheck] = []
        for target in targets:
            request = moment.request(moment.actor, target, moment.event.move)
            try:
                dmg = calc.calculate(request)
                if _berry_contradicted(moment, target, request, dmg, eaten):
                    no_berry = request.defender.model_copy(update={"item": None})
                    dmg = calc.calculate(request.model_copy(update={"defender": no_berry}))
            except CalcEngineError:
                continue
            if dmg.max_percent == 0 and moment.log_shows_damage(target):
                continue  # an effect the engine does not know: the log proves the immunity wrong (ADR-161)
            actual_text, actual_remaining = actual.get(target) or actual.get(
                ("", target[1]), ("", None)
            )
            before = moment.hp(target)
            checks.append(
                TurnDamageCheck(
                    target=target[1],
                    target_player=target[0],
                    target_hp_before_percent=before,
                    actual_damage_percent=(round(before - actual_remaining, 1)
                                           if before is not None and actual_remaining is not None else None),
                    projected_min_percent=dmg.min_percent,
                    projected_max_percent=dmg.max_percent,
                    projected_ko_text=dmg.ko_chance_text,
                    actual_result=actual_text,
                    actual_hp_remaining_percent=actual_remaining,
                    description=dmg.description,
                )
            )
        return checks

    def _best_alternatives(
        self, moment: MoveMoment, calc: _MemoizedCalc, evaluator: MatchupEvaluator, protected: set[Combatant],
    ) -> list[OptimalMoveOption]:
        """Every confirmed damaging move into every opposing active Pokemon that was not behind Protect or new that turn, so a
        better move and a better target both surface (a move into a Protect would have done nothing).
        """
        candidates: list[OptimalMoveOption] = []
        if moment.held_by_encore():
            return candidates
        unseen = protected | set(moment.arrivals())
        opponents = [target for target in moment.opponents() if target not in unseen]
        for move in dict.fromkeys(moment.attacker.moves):
            if not evaluator.is_damaging(move) or (move != moment.event.move and moment.needs_charge(moment.actor, move)):
                continue
            if to_id(move) in RANDOM_TARGET and len(moment.opponents()) > 1:
                continue
            for target in opponents:
                try:
                    dmg = calc.calculate(moment.request(moment.actor, target, move))
                except CalcEngineError:
                    continue
                if dmg.max_percent == 0 and move == moment.event.move and moment.log_shows_damage(target):
                    continue
                candidates.append(
                    OptimalMoveOption(
                        move=move,
                        target=target[1],
                        target_player=target[0],
                        min_percent=dmg.min_percent,
                        max_percent=dmg.max_percent,
                        ko_chance_text=dmg.ko_chance_text,
                        is_ko_guaranteed=dmg.is_ko_guaranteed,
                        description=dmg.description,
                    )
                )
        candidates.sort(key=lambda c: (c.is_ko_guaranteed, c.max_percent), reverse=True)
        return candidates[:_BEST_ALTERNATIVES_KEPT]

    @staticmethod
    def _speed_for(
        moment: MoveMoment, calc: _MemoizedCalc, target: Combatant | None
    ) -> SpeedComparison | None:
        if target is None:
            return None
        try:
            speed = calc.compare_speed(moment.request(moment.actor, target, "Tackle"))
        except CalcEngineError:
            return None
        speed = speed.owned_by(moment.actor[0], target[0])
        logged = moment.acted_before(target)
        if speed.attacker_first is False and logged is None:  # the target never moved, so nobody may read it as the first
            return speed.model_copy(update={"conditions": [
                *speed.conditions, f"Speed alone; in the log {target[1]} did not act this turn"]})
        if speed.attacker_first is None or logged in (None, speed.attacker_first):
            return speed
        first, second = (moment.actor[1], target[1]) if logged else (target[1], moment.actor[1])
        return speed.model_copy(update={"conditions": [
            *speed.conditions, f"Speed alone; in the log {first} moved before {second} this turn "
                               "(Protect, move priority or another unseen effect)"]})

    @staticmethod
    def _actual_results(event: BattleEvent) -> dict[Combatant, tuple[str, float | None]]:
        """target -> (actual_result text, HP left as a number; None if protected),
        from one source so they cannot drift (ADR-029).
        """
        mapping: dict[Combatant, tuple[str, float | None]] = {}
        if event.hits:
            for hit in event.hits:
                key = (hit.player, hit.species)
                if hit.blocked_by:
                    mapping[key] = (f"blocked ({hit.blocked_by})", None)
                elif hit.hp_after == 0.0:
                    mapping[key] = ("fainted (KO)", 0.0)
                elif hit.hp_after is not None:
                    mapping[key] = (f"ended at {hit.hp_after:g}% HP", hit.hp_after)
            return mapping
        for result in event.results:
            if " blocked (" in result:
                name, tail = result.split(" blocked (", 1)
                mapping[("", name.strip())] = (f"blocked ({tail}", None)
            elif "->" in result:
                name, pct = result.split("->", 1)
                pct = pct.strip()
                mapping[("", name.strip())] = (f"ended at {pct} HP", _parse_percent(pct))
            elif result.endswith("fainted"):
                mapping[("", result.replace("fainted", "").strip())] = ("fainted (KO)", 0.0)
        return mapping

    @staticmethod
    def _non_damaging_note(move: str) -> str:
        return f"'{move}' is non-damaging (status/setup); no damage projected."

    # -- Protect reads ------------------------------------------------------- #

    def build_protect_reads(
        self, checks: list[TurnCheck], game_state: GameState
    ) -> list[ProtectRead]:
        """Classify every Protect-family block in ``checks``.

        Runs after :meth:`simulate` (a teammate's same-turn faint lives in another
        TurnCheck); derived data only, no engine calls.
        """
        side_of = game_state.side_of()
        brought_by_player = {
            side.player: set(side.brought() or [mon.species for mon in side.team])
            for side in game_state.sides
        }
        reads: list[ProtectRead] = []
        for check in checks:
            for dmg in check.damage_checks:
                # A Protect against the partner's own spread move is team coordination, not a read (ADR-083).
                if not dmg.actual_result.startswith("blocked (") or dmg.target_player == check.actor_player:
                    continue
                other_targets_hit = [
                    d for d in check.damage_checks
                    if d is not dmg and not d.actual_result.startswith("blocked (")
                    and (not d.target_player or d.target_player != check.actor_player)
                ]
                is_spread_move = "spread" in check.effects
                was_immediate_ko_threat = "OHKO" in dmg.projected_ko_text
                blocker_player = dmg.target_player or self._resolve_blocker_player(
                    dmg.target, check.actor_player, brought_by_player, side_of
                )
                teammate_fainted = self._teammate_fainted_this_turn(
                    checks, side_of, check.turn, dmg.target, blocker_player
                )
                reads.append(
                    ProtectRead(
                        turn=check.turn,
                        blocker=dmg.target,
                        blocker_player=blocker_player,
                        attacker=check.actor,
                        attacker_player=check.actor_player,
                        move=check.move,
                        is_spread_move=is_spread_move,
                        value_denied=dmg,
                        other_targets_hit=other_targets_hit,
                        is_genuine_read=not is_spread_move,
                        was_immediate_ko_threat=was_immediate_ko_threat,
                        misallocated=not was_immediate_ko_threat and bool(teammate_fainted),
                        teammate_fainted=teammate_fainted,
                    )
                )
        return reads

    @staticmethod
    def _resolve_blocker_player(
        blocker: str,
        attacker_player: str,
        brought_by_player: dict[str, set[str]],
        side_of: dict[str, str],
    ) -> str:
        """Player who brought ``blocker``; in a mirror, the side opposite the attacker."""
        for player, names in brought_by_player.items():
            if player != attacker_player and blocker in names:
                return player
        return side_of.get(blocker, "")

    @staticmethod
    def _teammate_fainted_this_turn(
        checks: list[TurnCheck], side_of: dict[str, str], turn: int, blocker: str,
        blocker_player: str,
    ) -> str:
        """Species that fainted THIS turn on the blocker's own side, if any."""
        for check in checks:
            if check.turn != turn:
                continue
            for dmg in check.damage_checks:
                owner = dmg.target_player or side_of.get(dmg.target)
                if (
                    (dmg.target, owner) != (blocker, blocker_player)
                    and owner == blocker_player
                    and "fainted" in dmg.actual_result
                ):
                    return dmg.target
        return ""
