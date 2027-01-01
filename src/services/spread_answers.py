"""The fewest stat points a Pokemon needs to survive one attack, to be faster than another, or both (ADR-154)."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field

from src.domain.exceptions import CalcEngineError
from src.domain.interfaces import CalcEngineAdapter
from src.domain.models import CalcField, CalcRequest, DamageResult, PokemonSet, StatSpread

POINTS_IN_ALL = 66
MOST_IN_ONE = 32
_EVS_PER_POINT = 8  # the engine takes EVs and turns every 8 into one Champions stat point
_NAMES = {"hp": "HP", "atk": "Atk", "def": "Def", "spa": "SpA", "spd": "Sp. Def", "spe": "Spe"}


def _points_text(evs: StatSpread | None) -> str:
    found = [f"{round(value / _EVS_PER_POINT)} {_NAMES[stat]}" for stat, value in (evs.as_dict() if evs else {}).items() if value]
    return ", ".join(found) or "no points"


@dataclass(frozen=True)
class SpreadSearch:
    """Searches the spreads of ``mon``, which keeps its usual nature, item and ability."""

    calc: CalcEngineAdapter
    gen: int
    mon: PokemonSet
    conditions: CalcField = CalcField()
    _seen: dict[tuple[str, int, int], DamageResult] = field(default_factory=dict)

    def _with(self, **points: int) -> PokemonSet:
        return self.mon.model_copy(update={"evs": StatSpread.model_validate({stat: value * _EVS_PER_POINT for stat, value in points.items()})})

    def hit(self, attacker: PokemonSet, move: str, defender: PokemonSet) -> DamageResult:
        return self.calc.calculate(CalcRequest(gen=self.gen, attacker=attacker, defender=defender, move=move, spread_hit=False, field=self.conditions))

    def bulk(self, attacker: PokemonSet, move: str) -> tuple[int, int, str, DamageResult] | None:
        """(HP points, defence points, the defence, the hit) of the cheapest spread no roll knocks out; None when none does.

        More HP never needs more of the other stat, so one pass over HP is enough. The stat is the one that lowers this
        move's damage, because a few special moves hit Defense."""
        full = {stat: self.hit(attacker, move, self._with(**{stat: MOST_IN_ONE})).max_percent for stat in ("def", "spd")}
        stat = min(full, key=lambda name: full[name])

        def taken(hp: int, guard: int) -> DamageResult:
            key = (stat, hp, guard)
            if key not in self._seen:
                self._seen[key] = self.hit(attacker, move, self._with(hp=hp, **{stat: guard}))
            return self._seen[key]

        best: tuple[int, int] | None = None
        guard = MOST_IN_ONE
        for hp in range(MOST_IN_ONE + 1):
            if taken(hp, guard).max_percent >= 100:
                continue
            while guard and taken(hp, guard - 1).max_percent < 100:
                guard -= 1
            if best is None or hp + guard <= sum(best):  # HP also helps against every other attack
                best = hp, guard
            if guard == 0:
                break
        return (*best, stat, taken(*best)) if best is not None else None

    def speed(self, rival: PokemonSet) -> tuple[int, int, int] | None:
        """(points, its Speed, the rival's) of the fewest points that move first; None when even all of them do not."""
        def order(points: int) -> tuple[bool, int, int]:
            found = self.calc.compare_speed(CalcRequest(gen=self.gen, attacker=self._with(spe=points), defender=rival, move="Tackle", field=self.conditions))
            return found.attacker_first is True and not found.is_tie, found.faster_speed, found.slower_speed

        if not order(MOST_IN_ONE)[0]:
            return None
        points = _fewest(lambda value: order(value)[0], MOST_IN_ONE)
        return points, *order(points)[1:]


def _fewest(works: Callable[[int], bool], enough: int) -> int:
    """The smallest number that works, given one that does and that every larger one does too."""
    low, high = 0, enough
    while low < high:
        middle = (low + high) // 2
        low, high = (low, middle) if works(middle) else (middle + 1, high)
    return high


def _usual_text(search: SpreadSearch, attacker: PokemonSet, move: str) -> str:
    """Whether the most common spread already survives."""
    if search.mon.evs is None:
        return ""
    try:
        now = search.hit(attacker, move, search.mon)
    except CalcEngineError:
        return ""
    says = "it survives" if now.max_percent < 100 else "it does not survive" if now.min_percent >= 100 else "it survives only some rolls"
    return f"Its usual spread ({_points_text(search.mon.evs)}) takes {now.min_percent:g}-{now.max_percent:g}%: {says}."


@dataclass(frozen=True)
class SpreadAsk:
    """The question, with the sets and labels it needs."""

    mon: str
    attacker: str
    attacker_set: PokemonSet
    move: tuple[str, str] | None
    """The attack and why it was chosen."""
    survive: bool
    outspeed: bool
    faster_than: tuple[str, PokemonSet] | None
    """The Pokemon to outspeed; None when the question only says "something"."""
    field_from: Sequence[str]
    """Each weather or terrain of the calculation and the ability that brings it."""
    rivals: Sequence[tuple[str, PokemonSet]]


def spread_answer(search: SpreadSearch, ask: SpreadAsk) -> str:
    spent, lead, lines, possible = 0, "", list[str](), True
    if ask.survive:
        if ask.move is None:
            return f"The app found no attack of {ask.attacker} that it can compare, so it cannot say what {ask.mon} needs to survive it."
        move, origin = ask.move
        try:
            if search.hit(ask.attacker_set, move, search.mon).max_percent <= 0:
                return f"{move} does no damage to {ask.mon} by the engine, so it needs no points to survive it."
            bulk = search.bulk(ask.attacker_set, move)
        except CalcEngineError:
            return f"The engine cannot calculate {move} from {ask.attacker} into {ask.mon}. Check the name of the move."
        if bulk is None:
            possible, lead = False, f"No spread survives every roll of {move}."
        else:
            hp, guard, stat, hit = bulk
            spent = hp + guard
            points = " and ".join(f"{value} {name}" for value, name in ((hp, "HP"), (guard, _NAMES[stat])) if value)
            lead = (f"{points} points survive every roll of {move}." if spent else
                    f"It survives every roll of {move} with no points in bulk.")
            lines.append(f"{ask.attacker}'s {move} ({origin}) does {hit.min_percent:g}-{hit.max_percent:g}% with that spread. Calculation: {hit.description}")
        lines.append(_usual_text(search, ask.attacker_set, move))
    if ask.faster_than is not None:
        label, rival = ask.faster_than
        try:
            speed = search.speed(rival)
        except CalcEngineError:
            return f"The engine cannot compare the Speed of {ask.mon} and {label}."
        said = (f"Not even {MOST_IN_ONE} Spe points move first against {label}." if speed is None else
                f"{speed[0]} Spe points move first against {label} ({speed[1]} against {speed[2]})." if speed[0] else
                f"It moves first against {label} with no points in Spe ({speed[1]} against {speed[2]}).")
        spent += speed[0] if speed is not None else 0
        possible = possible and speed is not None
        lines += [said] if lead else []
        lead = lead or said
    if spent > POINTS_IN_ALL:
        lines.append(f"Together that is {spent} points, more than the {POINTS_IN_ALL} a Pokemon has, so it cannot do both.")
    elif possible:
        lines.append(f"{POINTS_IN_ALL - spent} of the {POINTS_IN_ALL} points are left, with at most {MOST_IN_ONE} in one stat.")
        if ask.outspeed and ask.faster_than is None:
            lines.append(_outsped(search, min(MOST_IN_ONE, POINTS_IN_ALL - spent), ask.rivals))
    goals = [f"survive {ask.attacker}"] if ask.survive else []
    goals += [f"outspeed {ask.faster_than[0] if ask.faster_than else 'something'}"] if ask.outspeed else []
    kept = [f"{search.mon.nature} nature" if search.mon.nature else "", f"holding {search.mon.item}" if search.mon.item else ""]
    return "\n\n".join(filter(None, [
        f"### What {ask.mon} needs to {' and '.join(goals)}", f"**{lead}**", "\n".join(f"- {line}" for line in lines if line),
        f"*How this is calculated: {', '.join([ask.mon, *filter(None, kept)])}, {'takes one hit from full HP, ' if ask.survive else ''}with "
        f"{' and '.join([*ask.field_from, 'no ' + ', '.join([*([] if search.conditions.weather else ['weather']), *([] if search.conditions.terrain else ['terrain']), 'screens'])])}, stat changes, critical hits, Tailwind or Trick Room. "
        f"{'A spread move counts as hitting one target. ' if ask.survive else ''}What the log does not show uses the most common set, so another set of the opponent can need more points. Champions gives "
        f"each Pokemon {POINTS_IN_ALL} stat points instead of EVs.*"]))


def _outsped(search: SpreadSearch, points: int, rivals: Sequence[tuple[str, PokemonSet]]) -> str:
    """Which of the opponent's Pokemon the points left are enough to move before."""
    found = []
    for name, rival in rivals:
        try:
            needed = search.speed(rival)
        except CalcEngineError:
            continue
        if needed is not None and needed[0] <= points:
            found.append(name)
    listed = f"{', '.join(found[:-1])} and {found[-1]}" if len(found) > 1 else "".join(found)
    return f"With {points} of the points left in Spe it moves first against {listed or 'none of the Pokemon the opponent brought'}."
