"""Per-Pokemon conditions: status, abilities, stat stages and held items."""

from __future__ import annotations

from src.adapters.parsers.showdown_log.handlers.base import Handler, HandlerGroup
from src.adapters.parsers.showdown_log.protocol import (
    CALC_STATS,
    ITEM_GAINED_FROM,
    STATUS_NAMES,
    tag_value,
    to_id,
)
from src.adapters.parsers.showdown_log.roster import Key


class ConditionHandlers(HandlerGroup):
    def routes(self) -> dict[str, Handler]:
        return {
            "-status": self.on_status,
            "-curestatus": self.on_curestatus,
            "-cureteam": self.on_cureteam,
            "-ability": self.on_ability,
            "-boost": self.on_boost,
            "-unboost": self.on_boost,
            "-copyboost": self.on_copyboost,
            "-setboost": self.on_setboost,
            "-swapboost": self.on_swapboost,
            "-invertboost": self.on_reset_stages,
            "-clearboost": self.on_reset_stages,
            "-clearpositiveboost": self.on_reset_stages,
            "-clearnegativeboost": self.on_reset_stages,
            "-clearallboost": self.on_clearallboost,
            "-item": self.on_item,
            "-enditem": self.on_enditem,
            "-mega": self.on_mega,
            "-start": self.on_start,
            "-end": self.on_end,
            "-formechange": self.on_formechange,
        }

    # -- types -------------------------------------------------------------- #

    def on_start(self, parts: list[str]) -> None:
        """``typechange|Water``, ``typechange|???/Fighting`` (Double Shock), ``typechange|[from] move: Reflect Type``
        (the types only appear in a ``[silent]`` line at the end of the turn) and ``typeadd|Ghost``."""
        if len(parts) > 3 and parts[3].strip() == "Encore" and (held := self.state.roster.resolve(parts[2])) is not None:
            self.state.combatants.encored.add(held)
        if len(parts) > 3 and to_id(parts[3].removeprefix("ability:")) == "slowstart" and (slowed := self.state.roster.resolve(parts[2])) is not None:
            self.state.combatants.slow_start.add(slowed)
        if len(parts) <= 4 or parts[3] not in ("typechange", "typeadd"):
            return
        key = self.state.roster.resolve(parts[2])
        if key is None:
            return
        value = parts[4].strip()
        if parts[3] == "typeadd" or not value or value.startswith("["):
            types = ["unknown"]  # a third type, or types not shown yet: the engine cannot calculate with them
        else:
            types = value.split("/")
        source = to_id(tag_value(parts[4:], "from").removeprefix("ability:"))
        self.state.combatants.change_types(key, types, by_ability=source in ("protean", "libero"))

    def on_end(self, parts: list[str]) -> None:
        if len(parts) > 3 and parts[3].strip() == "Encore" and (key := self.state.roster.resolve(parts[2])) is not None:
            self.state.combatants.encored.discard(key)
        if len(parts) > 3 and to_id(parts[3]) == "slowstart" and (freed := self.state.roster.resolve(parts[2])) is not None:
            self.state.combatants.slow_start.discard(freed)

    def on_formechange(self, parts: list[str]) -> None:
        key = self.state.roster.resolve(parts[2]) if len(parts) > 2 else None
        if key is not None:
            self.state.combatants.types.pop(key, None)  # the new forme brings its own types

    # -- status ------------------------------------------------------------- #

    def on_status(self, parts: list[str]) -> None:
        if len(parts) <= 3:
            return
        key = self.state.roster.resolve(parts[2])
        status = parts[3].strip()
        if key is not None and status in STATUS_NAMES:
            self.state.combatants.afflict(key, status)
            source = tag_value(parts[4:], "from")
            if source.lower().startswith("item:"):  # Flame Orb and Toxic Orb show themselves only here
                self.state.combatants.reveal_item(key, source.split(":", 1)[1].strip())

    def on_curestatus(self, parts: list[str]) -> None:
        if len(parts) > 2:
            key = self.state.roster.resolve(parts[2])
            if key is not None:
                self.state.combatants.cure(key)

    def on_cureteam(self, parts: list[str]) -> None:
        if len(parts) > 2:
            self.state.combatants.cure_side(self.state.roster.side_of_ref(parts[2]))

    # -- abilities / stat stages ------------------------------------------- #

    def on_ability(self, parts: list[str]) -> None:
        # A triggered ability (Intimidate, Trace, ...): a timeline event and the
        # confirmed ability for later calcs. First reveal wins (Trace is temporary).
        if len(parts) <= 3:
            return
        key = self.state.roster.resolve(parts[2])
        if key is None:
            return
        ability = parts[3].strip()
        self.state.combatants.abilities[key] = ability
        mon = self.state.roster.register(*key)
        if not mon.ability and key not in self.state.swapped:
            source = tag_value(parts[4:], "from")
            if not source:
                mon.ability = ability
            elif source.lower().startswith("ability:") and to_id(source.split(":", 1)[1]) in {
                "trace", "receiver", "powerofalchemy",
            }:
                mon.ability = source.split(":", 1)[1].strip()
        self.state.timeline.emit(
            "ability", key, f"{key[0]} {key[1]}'s ability {ability} activated.", [ability]
        )

    def on_boost(self, parts: list[str]) -> None:
        # A real stat stage change (Intimidate, Swords Dance, a self-drop, ...)
        # — consumed by TurnReplaySimulator's running stage ledger.
        if len(parts) <= 4 or parts[3].strip() not in CALC_STATS:
            return
        key = self.state.roster.resolve(parts[2])
        if key is None:
            return
        try:
            amount = int(parts[4].strip())
        except ValueError:
            return
        delta = amount if parts[1] == "-boost" else -amount
        self._shift_stage(key, parts[3].strip(), delta)

    def on_copyboost(self, parts: list[str]) -> None:
        # Psych Up: the user takes the target's stat stages (a change per stat, so the
        # simulator's running ledger follows it like any other boost).
        if len(parts) <= 3:
            return
        user, target = self.state.roster.resolve(parts[2]), self.state.roster.resolve(parts[3])
        if user is None or target is None:
            return
        for stat in sorted(CALC_STATS):
            self._set_stage(user, stat, self._stage(target, stat))

    def on_setboost(self, parts: list[str]) -> None:
        # Belly Drum: "|-setboost|p1a: Azumarill|atk|6|..."
        key = self.state.roster.resolve(parts[2]) if len(parts) > 4 else None
        if key is not None and parts[3].strip() in CALC_STATS and parts[4].strip().lstrip("-").isdigit():
            self._set_stage(key, parts[3].strip(), int(parts[4].strip()))

    def on_swapboost(self, parts: list[str]) -> None:
        # Heart Swap has no stat list, so it swaps every stage; Power Swap names "atk, spa".
        if len(parts) <= 3:
            return
        user, target = self.state.roster.resolve(parts[2]), self.state.roster.resolve(parts[3])
        if user is None or target is None:
            return
        listed = parts[4] if len(parts) > 4 and not parts[4].startswith("[") else ""
        stats = {stat.strip() for stat in listed.split(",") if stat.strip()} or CALC_STATS
        for stat in sorted(CALC_STATS & stats):
            mine, theirs = self._stage(user, stat), self._stage(target, stat)
            self._set_stage(user, stat, theirs)
            self._set_stage(target, stat, mine)

    def on_reset_stages(self, parts: list[str]) -> None:
        # White Herb clears only drops; Clear Smog and Curious Medicine clear everything; Topsy-Turvy inverts.
        key = self.state.roster.resolve(parts[2]) if len(parts) > 2 else None
        if key is None:
            return
        for stat in sorted(CALC_STATS):
            stage = self._stage(key, stat)
            self._set_stage(key, stat, {
                "-invertboost": -stage, "-clearboost": 0,
                "-clearpositiveboost": min(stage, 0), "-clearnegativeboost": max(stage, 0)}[parts[1]])

    def on_clearallboost(self, parts: list[str]) -> None:
        # Haze: every Pokemon on the field.
        for key in list(self.state.combatants.on_field.values()):
            for stat in sorted(CALC_STATS):
                self._set_stage(key, stat, 0)

    def _stage(self, key: Key, stat: str) -> int:
        return self.state.combatants.boosts.get(key, {}).get(stat, 0)

    def _set_stage(self, key: Key, stat: str, stage: int) -> None:
        self._shift_stage(key, stat, stage - self._stage(key, stat))

    def _shift_stage(self, key: Key, stat: str, delta: int) -> None:
        if not delta:
            return
        self.state.roster.register(*key)
        self.state.combatants.boost(key, stat, delta)
        stages = abs(delta)
        direction = "rose" if delta > 0 else "fell"
        self.state.timeline.emit(
            "boost", key,
            f"{key[0]} {key[1]}'s {stat} {direction} by {stages} stage{'s' if stages != 1 else ''}.",
            [stat, str(delta)],
        )

    # -- items -------------------------------------------------------------- #

    def on_item(self, parts: list[str]) -> None:
        if len(parts) <= 3:
            return
        key = self.state.roster.resolve(parts[2])
        if key is None:
            return
        item = parts[3].strip()
        source = tag_value(parts[4:], "from")
        if to_id(source.split(":", 1)[-1]) in ITEM_GAINED_FROM:
            self.state.combatants.gain_item(key, item)
        else:
            self.state.combatants.reveal_item(key, item)

    def on_enditem(self, parts: list[str]) -> None:
        if len(parts) <= 3:
            return
        key = self.state.roster.resolve(parts[2])
        if key is not None:
            self.state.combatants.lose_item(key, parts[3].strip())

    def on_mega(self, parts: list[str]) -> None:
        # "|-mega|p1a: Charizard|Charizard|Charizardite Y" reveals the stone.
        if len(parts) > 4 and parts[4].strip():
            key = self.state.roster.resolve(parts[2])
            if key is not None:
                self.state.combatants.reveal_item(key, parts[4].strip())
