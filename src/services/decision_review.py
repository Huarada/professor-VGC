"""Deterministic review of the non-attacking side of a decision.

Was the Pokemon in KO range, and would Protect, a switch or speed control
have answered it? Computed with the engine from confirmed facts only:
threats from opposing Pokemon on the field with moves seen this game;
Protect/speed control from the actor's seen moves; switches from brought
Pokemon still able to come in. Options appear only when a KO was possible.
"""

from __future__ import annotations

from collections.abc import Collection, Sequence
from dataclasses import dataclass

from src.domain.exceptions import CalcEngineError
from src.domain.interfaces import CalcEngineAdapter
from src.domain.models import (
    DamageResult,
    DecisionKind,
    DecisionOption,
    MoveInfo,
    SpeedComparison,
    ThreatCheck,
)
from src.domain.names import to_id
from src.services.battle_moment import Combatant, MoveMoment

_MAX_SWITCH_OPTIONS = 2
_CLEAR_SPEED = 1.1  # the EVs are assumed, so 91 against 89 Speed proves no order (ADR-148)
_SAFE_SWITCH_SHARE = 0.5  # a switch-in must keep more than half the HP it came in with (ADR-085)


@dataclass(frozen=True)
class BenchOption:
    """A Pokemon that could come in, and the most both opponents' strongest shown attacks would do to it."""

    species: str
    taken: float
    hp: float


@dataclass(frozen=True)
class TurnDanger:
    """What one Pokemon faced when a turn was chosen, from the attacks shown before that turn (ADR-153)."""

    hp: float
    threats: Sequence[ThreatCheck]
    bench: Sequence[BenchOption]
    trapped_by: str = ""
    """The opposing Pokemon with Shadow Tag, if any."""


def _pct(value: float) -> str:
    return f"{value:g}%"


class DecisionReviewer:
    """Computes ``incoming_threats`` and ``decision_options`` for one move."""

    def __init__(self, calc_engine: CalcEngineAdapter, gen: int = 9) -> None:
        self._calc = calc_engine
        self._gen = gen

    # -- engine helpers ------------------------------------------------------ #

    def _info(self, move: str) -> MoveInfo:
        try:
            return self._calc.move_info(self._gen, move)
        except CalcEngineError:
            return MoveInfo(name=move)

    def _best_hit(
        self, moment: MoveMoment, attacker: Combatant, defender: Combatant
    ) -> tuple[str, DamageResult] | None:
        """``attacker``'s strongest confirmed attack into ``defender`` right now."""
        best: tuple[str, DamageResult] | None = None
        for move in dict.fromkeys(moment.combatant(attacker).moves):
            if not self._info(move).is_damaging or moment.needs_charge(attacker, move):
                continue
            try:
                result = self._calc.calculate(moment.request(attacker, defender, move))
            except CalcEngineError:
                continue
            if best is None or (result.is_ko_guaranteed, result.max_percent) > (
                best[1].is_ko_guaranteed, best[1].max_percent
            ):
                best = (move, result)
        return best

    def _speed(
        self, moment: MoveMoment, threat: Combatant, actor: Combatant, *,
        actor_tailwind: bool = False, flip_trick_room: bool = False,
        threat_speed_drop: int = 0, threat_paralyzed: bool = False,
    ) -> SpeedComparison | None:
        """Speed order of ``threat`` (as attacker) vs ``actor``, optionally
        under a hypothetical speed-control effect."""
        request = moment.request(threat, actor, "Tackle")
        field = request.field
        if actor_tailwind:
            field = field.model_copy(
                update={"defender_side": field.defender_side.model_copy(update={"tailwind": True})}
            )
        if flip_trick_room:
            field = field.model_copy(update={"trick_room": not field.trick_room})
        threat_set = request.attacker
        if threat_speed_drop:
            boosts = dict(threat_set.boosts)
            boosts["spe"] = max(-6, boosts.get("spe", 0) - threat_speed_drop)
            threat_set = threat_set.model_copy(update={"boosts": boosts})
        if threat_paralyzed and not threat_set.status:
            threat_set = threat_set.model_copy(update={"status": "par"})
        try:
            return self._calc.compare_speed(
                request.model_copy(update={"attacker": threat_set, "field": field})
            )
        except CalcEngineError:
            return None

    @staticmethod
    def _threat_moves_first(speed: SpeedComparison | None) -> bool | None:
        """None for a tie; the threat is the attacker of the request, so this also holds in a mirror match."""
        return None if speed is None or speed.is_tie else speed.attacker_first

    # -- public API ---------------------------------------------------------- #

    def threats(self, moment: MoveMoment, exclude: Collection[Combatant] = ()) -> list[ThreatCheck]:
        """The strongest confirmed attack each opposing active had into the actor; an opponent behind its own Protect
        that turn (``exclude``) attacked no one."""
        actor = moment.actor
        actor_hp = moment.hp(actor)
        found: list[ThreatCheck] = []
        for opponent in moment.opponents():
            if opponent in exclude:
                continue
            best = self._best_hit(moment, opponent, actor)
            if best is None:
                continue
            move, result = best
            found.append(
                ThreatCheck(
                    attacker=opponent[1],
                    attacker_player=opponent[0],
                    move=move,
                    min_percent=result.min_percent,
                    max_percent=result.max_percent,
                    ko_chance_text=result.ko_chance_text,
                    can_ko=result.max_percent >= (actor_hp if actor_hp is not None else 100.0),
                    moves_first=self._threat_moves_first(self._speed(moment, opponent, actor)),
                )
            )
        found.sort(key=lambda t: t.max_percent, reverse=True)
        return found

    def danger(self, moment: MoveMoment) -> TurnDanger:
        """The threats to the moment's actor and what each benched Pokemon would take in its place."""
        threats, hp = self.threats(moment), moment.hp(moment.actor)
        trapper = next((mon[1] for mon in moment.opponents() if to_id(moment.combatant(mon).ability) == "shadowtag"), "")
        bench = [BenchOption(species=name, taken=round(sum(result.max_percent for _, result in self._hits_on(moment, threats, name)), 1),
                             hp=100.0 if (left := moment.hp((moment.actor[0], name))) is None else left)
                 for name in moment.bench(moment.actor[0])]
        return TurnDanger(hp=100.0 if hp is None else hp, threats=threats, bench=bench, trapped_by=trapper)

    def _hits_on(self, moment: MoveMoment, threats: Sequence[ThreatCheck], name: str) -> list[tuple[ThreatCheck, DamageResult]]:
        found = ((threat, self._best_hit(moment, (threat.attacker_player, threat.attacker), (moment.actor[0], name))) for threat in threats)
        return [(threat, best[1]) for threat, best in found if best is not None]

    def options(self, moment: MoveMoment, threats: list[ThreatCheck], acted: Collection[Combatant] = ()) -> list[DecisionOption]:
        """Protect / switch / speed-control plays that answer a KO threat. An opponent in ``acted`` is no threat any more,
        but a Pokemon switched in at the start of the turn would still have faced it."""
        lethal = [t for t in threats if t.can_ko and (t.attacker_player, t.attacker) not in acted]
        if not lethal:
            return []
        actor_moves = list(dict.fromkeys(moment.attacker.moves))
        infos = {move: self._info(move) for move in actor_moves}
        options: list[DecisionOption] = []
        options.extend(self._switch_options(moment, threats))
        if moment.held_by_encore():
            return options
        options[:0] = self._protect_options(moment, lethal[0], infos)
        options.extend(self._speed_control_options(moment, lethal, infos))
        return options

    # -- option builders ----------------------------------------------------- #

    def _protect_options(
        self, moment: MoveMoment, threat: ThreatCheck, infos: dict[str, MoveInfo]
    ) -> list[DecisionOption]:
        if infos.get(moment.event.move, self._info(moment.event.move)).is_protect:
            return []  # it already protected
        if moment.just_protected():
            return []  # a second Protect in a row usually fails
        hp = moment.hp(moment.actor)
        hp_text = f" from {_pct(hp)} HP" if hp is not None else ""
        return [
            DecisionOption(
                kind=DecisionKind.PROTECT,
                move=move,
                against=threat.attacker,
                summary=(
                    f"{move} (confirmed in {moment.actor[1]}'s moveset this game) would have "
                    f"blocked {threat.attacker}'s {threat.move} "
                    f"({_pct(threat.min_percent)}-{_pct(threat.max_percent)}, "
                    f"enough to KO{hp_text})."
                ),
            )
            for move, info in infos.items()
            if info.is_protect
        ][:1]

    def _switch_options(
        self, moment: MoveMoment, threats: list[ThreatCheck]
    ) -> list[DecisionOption]:
        """Bench Pokemon that would keep more than half their HP even if BOTH opponents aimed their strongest
        confirmed hit at them that turn (ADR-144)."""
        player = moment.actor[0]
        candidates: list[tuple[float, str, list[tuple[ThreatCheck, str]]]] = []
        for name in moment.bench(player):
            switch_in: Combatant = (player, name)
            taken = 0.0
            hits: list[tuple[ThreatCheck, str]] = []
            for threat in threats:
                best = self._best_hit(moment, (threat.attacker_player, threat.attacker), switch_in)
                if best is None:
                    continue
                taken += best[1].max_percent
                hits.append((threat, best[0]))
            if not hits:
                continue
            hp = moment.hp(switch_in)
            if taken < (hp if hp is not None else 100.0) * _SAFE_SWITCH_SHARE:
                candidates.append((round(taken, 1), name, hits))
        candidates.sort(key=lambda c: c[0])
        def named(hits: list[tuple[ThreatCheck, str]]) -> str:
            return " and ".join(f"{threat.attacker}'s {move}" for threat, move in hits)

        return [
            DecisionOption(
                kind=DecisionKind.SWITCH,
                switch_to=name,
                against=hits[0][0].attacker,
                max_percent_taken=taken,
                summary=(
                    f"Switching {moment.actor[1]} out to {name} would have taken at most "
                    f"{_pct(taken)} from the opponents' strongest confirmed hits "
                    f"({named(hits)}), "
                    f"keeping {name} above half of the HP it came in with, instead of risking a KO on {moment.actor[1]}."
                ),
            )
            for taken, name, hits in candidates[:_MAX_SWITCH_OPTIONS]
        ]

    def _speed_control_options(
        self, moment: MoveMoment, lethal: list[ThreatCheck], infos: dict[str, MoveInfo]
    ) -> list[DecisionOption]:
        outsped = [t for t in lethal if t.moves_first]
        if not outsped:
            return []
        options: list[DecisionOption] = []
        for move, info in infos.items():
            if not info.speed_control or move == moment.event.move:
                continue
            for threat in outsped:
                threat_mon: Combatant = (threat.attacker_player, threat.attacker)
                speed = self._speed(
                    moment, threat_mon, moment.actor,
                    actor_tailwind=info.speed_control == "tailwind",
                    flip_trick_room=info.speed_control == "trick_room",
                    threat_speed_drop=info.speed_drop_stages if info.speed_control == "speed_drop" else 0,
                    threat_paralyzed=info.speed_control == "paralysis",
                )
                if speed is None or self._threat_moves_first(speed) is not False or speed.faster_speed < _CLEAR_SPEED * speed.slower_speed:
                    continue
                options.append(
                    DecisionOption(
                        kind=DecisionKind.SPEED_CONTROL,
                        move=move,
                        against=threat.attacker,
                        summary=(
                            f"{move} (confirmed in {moment.actor[1]}'s moveset this game) "
                            f"flips the speed order: {moment.actor[1]} would move before "
                            f"{threat.attacker} on the following turns "
                            f"({speed.faster_speed} vs {speed.slower_speed} effective Speed)."
                        ),
                    )
                )
        return options
