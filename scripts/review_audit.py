"""Check every sentence a code-written BO1 review can print against an independent reading of the log (ADR-102).

Nothing here imports ``src``. Each fact must match a known text format. A fact with an unknown format is reported as
``unread``, so a new or reworded fact cannot pass without being checked. Figures from the damage engine cannot be read
from a log. They are only checked for consistency: for example, a guaranteed knockout needs a minimum roll of at least
the target's HP.
"""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from typing import Any

from scripts.battle_log import Action, Battle, Mon, read_battle

_HP_TOLERANCE = 1.0  # Showdown shows whole percents
_SASH = " and it held no Focus Sash."
_OWNED = r"(Player [AB])'s (.+?)"
_RANGE = r"(\d+(?:\.\d+)?)%?-(\d+(?:\.\d+)?)%"
_MARKS = {
    "It had no effect because of an immunity.": r"\|-immune\||\|-activate\||\|-block\||\[from\] ability",
    "The move failed.": r"\|-fail\||\|-notarget|\[notarget\]|\[still\]",
    "The move missed. A miss is chance and does not make the choice wrong.": r"\|-miss\||\[miss\]",
}


def _speed_windows(log: str, last_turn: int) -> dict[str, list[tuple[int, int]]]:
    """Tailwind turns per side ("p1", "p2") and Trick Room turns ("room"). One still up when the log ends ends on its
    last turn."""
    windows: dict[str, list[tuple[int, int]]] = {}
    opened: dict[str, int] = {}
    turn = 0
    for line in log.splitlines():
        parts = line.split("|")
        tag = parts[1] if len(parts) > 2 else ""
        if tag == "turn":
            turn = int(parts[2])
            continue
        if tag in ("-sidestart", "-sideend") and len(parts) > 3 and "Tailwind" in parts[3]:
            key = parts[2].split(":")[0].strip()
        elif tag in ("-fieldstart", "-fieldend") and "Trick Room" in parts[2]:
            key = "room"
        else:
            continue
        if tag.endswith("start"):
            opened.setdefault(key, turn)
        elif key in opened:
            windows.setdefault(key, []).append((opened.pop(key), turn))
    for key, start in opened.items():
        windows.setdefault(key, []).append((start, last_turn))
    return windows


@dataclass
class Audit:
    checked: Counter[str] = field(default_factory=Counter)
    problems: list[str] = field(default_factory=list)
    unread: list[str] = field(default_factory=list)


class _Auditor:
    def __init__(self, battle: Battle, log: str) -> None:
        self.battle = battle
        self.windows = _speed_windows(log, battle.turns)
        self.sides = {name: side for side, name in battle.names.items()}
        self.out = Audit()
        self.fact = ""
        self.sash_caveat = False

    # -- helpers --------------------------------------------------------------------- #

    def expect(self, kind: str, ok: bool, detail: str = "") -> bool:
        self.out.checked[kind] += 1
        if not ok:
            self.out.problems.append(f"{kind}: {self.fact}{f' [{detail}]' if detail else ''}")
        return ok

    def mon(self, owner: str, name: str) -> Mon | None:
        found = [mon for mon in self.battle.mons if mon.player == self.sides.get(owner) and mon.called(name)]
        exact = [mon for mon in found if name in mon.names]
        return next(iter(exact or found), None)

    def actions(self, turn: int, owner: str, name: str, move: str) -> list[Action]:
        mon = self.mon(owner, name)
        return [a for a in self.battle.actions if a.turn == turn and a.mon is mon and a.move == move]

    def losses(self, text: str, turn: int | None = None) -> None:
        for owner, count in re.findall(r"(Player [AB]) had lost (\d+)", text):
            actual = self.battle.lost(self.sides[owner], turn)
            self.expect("loss count", actual == int(count), f"the log shows {actual}")

    @staticmethod
    def near(a: float, b: float) -> bool:
        return abs(a - b) <= _HP_TOLERANCE

    # -- facts ------------------------------------------------------------------------- #

    def audit_fact(self, fact: dict[str, Any]) -> None:
        text, reason, turn, effect = fact["text"], fact["reason"], fact["turn"], fact.get("effect", "")
        self.fact = f"T{turn} {text} | {reason} | {effect}"
        self.sash_caveat = effect.endswith(_SASH)
        for pattern, check in self._formats(fact["section"]):
            if match := re.fullmatch(pattern, text):
                check(match, reason, turn)
                self.expect("advice effect", effect.replace(_SASH, ".") == self._effect(match, check), effect)
                return
        self.out.unread.append(self.fact)

    def _effect(self, match: re.Match[str], check: Callable[[re.Match[str], str, int], None]) -> str:
        """What an advice fact must say it would change on its turn, rebuilt from the text (ADR-136)."""
        if check == self._better_move:
            return f"It would have knocked out {match[5]}'s {match[6]} this turn, if the move hit."
        if check == self._better_target:
            return f"It would have knocked out {match[4]}'s {match[5]} this turn, if the move hit."
        if check == self._option:
            return (f"It would have avoided this knockout this turn, but {match[1]}'s {match[2]} would not have used "
                    f"{match[3]}.")
        if check == self._speed:
            rival = next(name for name in self.sides if name != match[1])
            return (f"Not evaluated for this turn: the new order applies from the next turn, and {rival}'s {match[4]} "
                    f"could still knock out {match[1]}'s {match[2]} first.")
        if check == self._lead:
            return (f"{match[1]}'s {match[3]} would have stayed out of turn 1's KO range, but the opposing leads could "
                    "have chosen other moves.")
        return ""

    def _formats(self, section: str) -> Iterable[tuple[str, Callable[[re.Match[str], str, int], None]]]:
        if section == "lost_actions":
            return [(rf"{_OWNED} used (.+?)(?: into (.+))?\.", self._lost_action)]
        if section == "changes":
            return [
                (rf"Instead of (.+?), {_OWNED} could have used (.+) into {_OWNED}\.", self._better_move),
                (rf"{_OWNED} could have aimed (.+) at {_OWNED}\.", self._better_target),
                (rf"Option for {_OWNED}, which used (.+?): (.+)", self._option),
                (rf"Speed control option for {_OWNED}: (.+) \(confirmed in .+? moveset this game\) flips the speed "
                 r"order: .+ would move before (.+) on the following turns \((\d+) vs (\d+) effective Speed\)\.",
                 self._speed),
                (r"Lead option for (Player [AB]): (.+) in place of (.+), against the same opposing leads\.", self._lead),
                (rf"Plan for {_OWNED} next time\.", self._threat),
            ]
        return [
            (rf"{_OWNED} used (.+?); its partner (.+?): (.+)\.", self._synergy),
            (rf"{_OWNED} used (.+?): (Player [AB]'s .+)\.", self._play),
            (rf"{_OWNED} blocked {_OWNED}'s (.+)\.", self._protect_read),
            (rf"{_OWNED} set up (Tailwind|Trick Room) for turns? (\d+)(?:-(\d+))?\.", self._speed_setup),
            (rf"{_OWNED} ended Trick Room\.", self._room_ended),
        ]

    def _speed_setup(self, match: re.Match[str], reason: str, turn: int) -> None:
        owner, name, move, start, end = match.groups()
        end = end or start
        self.expect("speed control turn", int(start) == turn)
        started = "-sidestart" if move == "Tailwind" else "-fieldstart"
        used = self.actions(turn, owner, name, move)
        self.expect("speed control setter", any(started in line and move in line for a in used for line in a.lines))
        windows = self.windows.get(self.sides[owner] if move == "Tailwind" else "room", [])
        self.expect("speed control turns", (int(start), int(end)) in windows, f"the log shows {windows}")

    def _room_ended(self, match: re.Match[str], reason: str, turn: int) -> None:
        owner, name = match.groups()
        used = self.actions(turn, owner, name, "Trick Room")
        self.expect("speed control ended", any("-fieldend" in line for a in used for line in a.lines))
        self.expect("speed control end turn", any(end == turn for _, end in self.windows.get("room", [])))

    def _play(self, match: re.Match[str], reason: str, turn: int) -> None:
        owner, name, move, told = match.groups()
        used = self.actions(turn, owner, name, move)
        if not self.expect("play move", bool(used)):
            return
        biggest = 0.0
        knocked: dict[str, float] = {}  # opponents knocked out -> HP before the hit, from the log
        hit_hp: dict[str, float] = {}  # opponents hit -> damage the log shows
        for part in told.split("; "):
            hit = re.fullmatch(rf"{_OWNED}( \(its own partner\))? "
                               r"(?:was knocked out(?: from ([\d.]+)% HP)?|lost ([\d.]+)% HP|(blocked it))", part)
            if hit is None:
                self.out.unread.append(f"{self.fact} [{part}]")
                continue
            target_owner, target, partner, before, lost, blocked = hit.groups()
            mon = self.mon(target_owner, target)
            self.expect("play partner", bool(partner) == (target_owner == owner))
            seen = [a.hits[mon] for a in used if mon in a.hits] if mon else []
            if blocked:
                self.expect("play block", any(self._blocked(a, mon) for a in used))
            elif lost:
                damage = [round(start - end, 1) for start, end in seen]
                self.expect("play damage", any(self.near(d, float(lost)) for d in damage), f"the log shows {damage}")
                biggest = max(biggest, 0.0 if partner else float(lost))
                if not partner:
                    hit_hp[target] = float(lost)
            else:
                ok = any(end == 0 and (before is None or self.near(start, float(before))) for start, end in seen)
                self.expect("play knockout", ok, f"the log shows {seen}")
                if not partner:
                    knocked[target] = next((start for start, end in seen if end == 0), -1.0)
        crits = {name for a in used for mon in a.hits if mon.player != self.sides[owner]
                 for name in (*knocked, *hit_hp) if mon.called(name) and any(re.match(rf"\|-crit\|{mon.player}[a-d]: ", line) for line in a.lines)}
        self._play_reason(reason, turn, owner, knocked, hit_hp, biggest, crits)

    def _play_reason(self, reason: str, turn: int, owner: str, knocked: dict[str, float], hit_hp: dict[str, float],
                     biggest: float, crits: set[str]) -> None:
        """ADR-132: a knockout says how sure the engine was and what it changed; a big hit, whether it matched the
        engine. Engine ranges are only checked for consistency with the log's HP."""
        side = self.sides[owner]
        rival = next(s for s in self.battle.names if s != side)
        rival_name = self.battle.names[rival]
        for sentence in re.split(r"(?<=\.) (?=The engine|The hit on|It |Player [AB] had|One action)", reason):  # not "Mr. Rime"
            ko = re.fullmatch(rf"The engine projected {_RANGE}(?: on (.+?))? against ([\d.]+)% HP: "
                              r"(every roll knocks it out|only some rolls knock it out|"
                              r"it took more damage than projected for the assumed sets)\.", sentence)
            if ko and knocked:
                low, high, name, hp, verdict = float(ko[1]), float(ko[2]), ko[3], float(ko[4]), ko[5]
                start = knocked.get(name) if name else next(iter(knocked.values()))
                self.expect("play knockout hp", start is not None and self.near(start, hp), f"the log shows {start}")
                fits = {"every roll knocks it out": low >= hp,
                        "only some rolls knock it out": low < hp <= high}.get(verdict, high < hp)
                self.expect("play knockout roll", fits, f"{low}-{high} vs {hp}")
                continue
            critical = re.fullmatch(rf"The hit on {_OWNED} was critical, which the projection leaves out\.", sentence)
            if critical:
                self.expect("play critical hit", critical[1] == rival_name and critical[2] in crits, f"the log shows {crits}")
                continue
            if "more " in sentence and "than projected" in sentence and crits and len(knocked or hit_hp) == 1:
                self.expect("play critical hit told", "was critical" in reason, f"the log shows {crits}")
            if knocked and re.fullmatch(r"The engine had no projection for the knockout(?: on .+?)?\.", sentence):
                continue
            ahead = re.fullmatch(r"It put (Player [AB]) ahead on knockouts, (\d+)-(\d+)\.", sentence)
            if ahead and knocked:
                theirs, mine = self.battle.lost(rival, turn), self.battle.lost(side, turn)
                was = self.battle.lost(rival, turn - 1) - self.battle.lost(side, turn - 1)
                self.expect("play lead", ahead[1] == owner and (int(ahead[2]), int(ahead[3])) == (theirs, mine)
                            and theirs > mine and was <= 0, f"the log shows {theirs}-{mine}, before {was:+d}")
                continue
            even = re.fullmatch(r"It evened the knockouts at (\d+)-(\d+)\.", sentence)
            if even and knocked:
                theirs, mine = self.battle.lost(rival, turn), self.battle.lost(side, turn)
                was = self.battle.lost(rival, turn - 1) - self.battle.lost(side, turn - 1)
                self.expect("play tie", (int(even[1]), int(even[2])) == (theirs, mine) and theirs == mine and was < 0)
                continue
            last = re.fullmatch(r"(Player [AB]) had one Pokemon left\.", sentence)
            if last and knocked:
                brought = sum(mon.player == rival for mon in self.battle.mons) + self.battle.unseen(rival)
                self.expect("play last pokemon", last[1] == rival_name and brought - self.battle.lost(rival, turn) == 1,
                            f"brought {brought}, lost {self.battle.lost(rival, turn)}")
                continue
            roll = re.fullmatch(rf"The engine projected {_RANGE} for (.+?): ([\d.]+)% is "
                                r"(more than projected for the assumed sets|less than projected for the assumed sets|"
                                r"within the projection)\.", sentence)
            if roll and not knocked:
                low, high, name, dealt, verdict = float(roll[1]), float(roll[2]), roll[3], float(roll[4]), roll[5]
                self.expect("play hit damage", name in hit_hp and self.near(hit_hp[name], dealt), f"{hit_hp}")
                fits = {"more than projected for the assumed sets": dealt > high + _HP_TOLERANCE,
                        "less than projected for the assumed sets": dealt < low - _HP_TOLERANCE}.get(
                    verdict, low - _HP_TOLERANCE <= dealt <= high + _HP_TOLERANCE)
                self.expect("play hit roll", fits, f"{dealt} vs {low}-{high}")
                continue
            share = re.fullmatch(r"One action took ([\d.]+)% of an opponent's HP\.", sentence)
            if share and not knocked:
                self.expect("play reason share", float(share[1]) == biggest)
                continue
            self.out.unread.append(f"{self.fact} [{sentence}]")

    @staticmethod
    def _blocked(action: Action, mon: Mon | None) -> bool:
        return mon is not None and any(
            re.match(rf"\|-(?:activate|block|immune)\|{mon.player}[a-d]: ", line) for line in action.lines)

    def _protect_read(self, match: re.Match[str], reason: str, turn: int) -> None:
        owner, name, rival, attacker, move = match.groups()
        blocker = self.mon(owner, name)
        used = [a for a in self.actions(turn, rival, attacker, move) if self._blocked(a, blocker)]
        if not self.expect("read block", bool(used) and owner != rival) or blocker is None:
            return
        hp = used[0].hp.get(blocker, 100.0)
        roll = re.search(rf"projected {_RANGE} damage", reason)
        # "after sandstorm damage": the engine also counts residual damage, which is not part of the roll
        if roll and "possible knockout" in reason and " after " not in reason:
            self.expect("read knockout range", float(roll[2]) >= hp - _HP_TOLERANCE, f"HP {hp}")
            if "guaranteed OHKO" in reason:
                self.expect("read sure knockout", float(roll[1]) >= hp - _HP_TOLERANCE, f"HP {hp}")
        if roll and "possible knockout" in reason and float(roll[2]) < 100:
            # below 100%, the knockout only makes sense with the HP the blocker had
            stated = re.search(r"had ([\d.]+)% HP", reason)
            self.expect("read states the HP", stated is not None and self.near(float(stated[1]), hp), f"HP {hp}")
        if mate := re.search(r"Its teammate (.+?) fainted that turn", reason):
            fallen = self.mon(owner, mate[1])
            self.expect("read teammate", any(when == turn and mon is fallen for when, mon in self.battle.faints))

    def _synergy(self, match: re.Match[str], _reason: str, turn: int) -> None:
        owner, name, move, ally, result = match.groups()
        used, mate = self.actions(turn, owner, name, move), self.mon(owner, ally)
        if not self.expect("synergy move", bool(used)):
            return
        self.expect("synergy partner on the field", any(mate in a.active and mate is not a.mon for a in used))
        if "took no damage" in result or "avoided it" in result:
            self.expect("synergy partner unhurt", any(mate not in a.hits for a in used))

    def _lost_action(self, match: re.Match[str], reason: str, turn: int) -> None:
        owner, name, move, targets = match.groups()
        used = self.actions(turn, owner, name, move)
        if not self.expect("lost move", bool(used)):
            return
        for rival, target in re.findall(r"(Player [AB])'s (.+?)(?= and Player [AB]'s |$)", targets or ""):
            self.expect("lost target side", rival != owner)
            mon = self.mon(rival, target)
            self.expect("lost target unhurt", any(mon not in a.hits for a in used))
        blocked = re.fullmatch(r"It was blocked(?: by (.+))?\.", reason)
        pattern = re.escape(blocked[1] or "") if blocked else _MARKS.get(reason)
        if pattern is None:
            self.out.unread.append(self.fact)
            return
        self.expect("lost reason", any(re.search(pattern, line) for a in used for line in a.lines))

    # -- advice ------------------------------------------------------------------------ #

    def _shown(self, mon: Mon, move: str) -> bool:
        compact = re.sub(r"[^a-z0-9]", "", move.lower())
        sheet = re.sub(r"[^a-z0-9|,\]]", "", self.battle.sheets.get(mon.player, "").lower())
        return move in mon.moves or compact in re.split(r"[|,\]]", sheet)

    def _target(self, used: list[Action], owner: str, rival: str, target: str, move: str, reason: str) -> None:
        actor, mon = used[0].mon, self.mon(rival, target)
        self.expect("advice move shown", self._shown(actor, move))
        self.expect("advice target side", owner != rival)
        if not self.expect("advice target on the field", any(mon in a.active for a in used)) or mon is None:
            return
        hp = used[0].hp[mon]
        stated = re.search(r"The target had ([\d.]+)% HP", reason)
        self.expect("advice target HP", stated is not None and any(
            self.near(a.hp.get(mon, -9.0), float(stated[1])) for a in used), f"the log shows {hp}")
        roll = re.search(rf"projected {_RANGE} damage", reason)
        self.expect("advice sure knockout", roll is not None and float(roll[1]) >= hp - _HP_TOLERANCE, f"HP {hp}")
        item = self.battle.first_items.get(mon)
        self.expect("advice Focus Sash caveat", not (self.sash_caveat and hp < 100) and (self.sash_caveat or hp < 100 or bool(self.battle.items.get(mon)) or item is not None
                                                                                         or mon.player in self.battle.sheets), f"HP {hp}")
        turn = used[0].turn
        self.expect("advice target lived", not any(when == turn and fallen is mon for when, fallen in self.battle.faints))
        self.expect("advice gives up no knockout", not any(
            end == 0 and hit.player != actor.player for a in used for hit, (_, end) in a.hits.items()))

    def _better_move(self, match: re.Match[str], reason: str, turn: int) -> None:
        move, owner, name, better, rival, target = match.groups()
        used = self.actions(turn, owner, name, move)
        if self.expect("advice replaced move", bool(used)):
            self._target(used, owner, rival, target, better, reason)

    def _better_target(self, match: re.Match[str], reason: str, turn: int) -> None:
        owner, name, move, rival, target = match.groups()
        used = self.actions(turn, owner, name, move)
        if self.expect("advice replaced move", bool(used)):
            self._target(used, owner, rival, target, move, reason)

    def _option(self, match: re.Match[str], reason: str, turn: int) -> None:
        owner, name, move, summary = match.groups()
        used, actor = self.actions(turn, owner, name, move), self.mon(owner, name)
        if not self.expect("option move", bool(used)) or actor is None:
            return
        self.expect("option saves enough HP", used[0].hp[actor] > 25, f"HP {used[0].hp[actor]}")
        killer = re.fullmatch(rf"{_OWNED} knocked it out with (.+?) later that turn\."
                              r"( It had not shown \3 before that turn, so this is clear only in hindsight\.)?", reason)
        later = self.battle.actions[self.battle.actions.index(used[0]) + 1:]
        self.expect("option knockout", killer is not None and any(
            a.turn == turn and a.mon is self.mon(killer[1], killer[2]) and a.move == killer[3]
            and a.hits.get(actor, (0.0, 1.0))[1] == 0 for a in later))
        if killer is not None:
            before = any(a.turn < turn for a in self.battle.actions if a.mon is self.mon(killer[1], killer[2]) and a.move == killer[3])
            self.expect("option hindsight", before == (killer[4] is None))
        if protect := re.fullmatch(rf"(.+) \(confirmed in .+? moveset this game\) would have blocked .+ \({_RANGE}, "
                                   r"enough to KO(?: from ([\d.]+)% HP)?\)\.", summary):
            self.expect("option move shown", self._shown(actor, protect[1]))
            seen = {mon for mon in self.battle.mons if mon.player == actor.player}
            self.expect("option not the last Pokemon", len(seen) - self.battle.lost(actor.player, turn - 1) > 1)
            hp = used[0].hp[actor]
            self.expect("option HP", protect[4] is None or self.near(float(protect[4]), hp), f"the log shows {hp}")
            self.expect("option knockout range", float(protect[3]) >= hp - _HP_TOLERANCE, f"HP {hp}")
        elif switch := re.fullmatch(r"Switching .+? out to (.+?) would have taken at most ([\d.]+)% .*", summary):
            self._bench(used[0], self.mon(owner, switch[1]), float(switch[2]))
        else:
            self.out.unread.append(self.fact)

    def _bench(self, action: Action, mon: Mon | None, taken: float) -> None:
        if self.expect("switch target brought", mon is not None) and mon is not None:
            hp = action.hp.get(mon, 100.0)
            self.expect("switch target on the bench", mon not in action.active and hp > 0, f"HP {hp}")
            self.expect("switch keeps half its HP", taken <= hp / 2 + _HP_TOLERANCE, f"HP {hp}")

    def _speed(self, match: re.Match[str], _reason: str, turn: int) -> None:
        owner, name, move, _rival, faster, slower = match.groups()
        actor = self.mon(owner, name)
        self.expect("speed move shown", actor is not None and self._shown(actor, move))
        self.expect("speed has a later turn", turn < self.battle.turns)
        self.expect("speed user lived", not any(when == turn and mon is actor for when, mon in self.battle.faints))
        if move != "Trick Room":  # under Trick Room the slower Pokemon moves first
            self.expect("speed order", int(faster) >= int(slower))

    def _lead(self, match: re.Match[str], reason: str, turn: int) -> None:
        owner, replacement, lead = match.groups()
        leads = self.battle.leads[self.sides[owner]]
        old, new = self.mon(owner, lead), self.mon(owner, replacement)
        self.expect("lead replaced", turn == 1 and old in leads)
        self.expect("lead replacement", new is not None and new not in leads)
        self.expect("lead reason", f"{lead} was in KO range from full HP" in reason)

    def _threat(self, match: re.Match[str], reason: str, _turn: int) -> None:
        rival = self.mon(*match.groups())
        stated = re.fullmatch(r"It made (\d+) of the (\d+) knockouts against (Player [AB]) \((.+?)\)\.(?: (.+))?", reason)
        if not self.expect("threat reason", stated is not None and rival is not None) or stated is None:
            return
        victim = self.sides[stated[3]]
        made = [a for a in self.battle.actions if a.mon is rival
                for mon, (_, end) in a.hits.items() if end == 0 and mon.player == victim]
        self.expect("threat knockouts", len(made) == int(stated[1]), f"the log shows {len(made)}")
        self.expect("threat total", self.battle.lost(victim) == int(stated[2]))
        self.expect("threat moves", set(stated[4].split(", ")) == {f"{a.move} on turn {a.turn}" for a in made})
        if stated[5]:
            self._threat_plan(stated[5], victim)

    def _threat_plan(self, text: str, victim: str) -> None:
        """The one-on-ones are the engine's; the log only tells who was brought and that no Pokemon is on both lists."""
        plan = re.fullmatch(r"(?:One on one, by the engine, (.+?) beats? it\.|None of the six surely beats it one on one, by the engine, so plan to have two "
                            r"Pokemon attack it on the same turn\.)(?: Keep away from it: (.+?)\.)? These one-on-ones named the right side of 70% of 575 "
                            r"knockouts in stored games\.", text)
        if plan is None:
            self.out.unread.append(self.fact)
            return
        good, bad = (re.split(r", | and ", found or "") if found else [] for found in plan.groups())
        owner = self.battle.names[victim]
        for name in good:
            left_out = name.endswith(" (left out this game)")
            self.expect("threat plan brought", (self.mon(owner, name.removesuffix(" (left out this game)")) is None) == left_out, name)
        self.expect("threat plan lists", not {name.split(" (")[0] for name in good} & set(bad) and len(good) + len(bad) <= 6)

    # -- what is always printed -------------------------------------------------------- #

    def audit_result(self, text: str) -> None:
        self.fact = text
        winner = re.search(r"(Player [AB]) won\.", text)
        self.expect("result winner", (self.sides[winner[1]] if winner else "") == self.battle.winner)
        forfeit = re.search(r"(Player [AB]) forfeited\.", text)
        self.expect("result forfeit", (self.sides[forfeit[1]] if forfeit else "") == self.battle.forfeited)
        turns = re.search(r"The game lasted (\d+) turns\.", text)
        self.expect("result turns", turns is not None and int(turns[1]) == self.battle.turns,
                    f"the log shows {self.battle.turns}")
        self.losses(text)

    def audit_leads(self, text: str) -> None:
        self.fact = text
        for owner, leads in re.findall(r"(Player [AB]) led (.+?)(?=; Player|\. By the end)", text):
            names = leads.split(" and ")
            actual = self.battle.leads[self.sides[owner]]
            self.expect("leads", {self.mon(owner, name) for name in names} == actual and len(names) == len(actual))
        self.losses(text, 1)

    def audit_turning_point(self, text: str) -> None:
        self.fact = text
        stated = re.search(r"After turn (\d+) (Player [AB]) led (\d+) Pokemon to (\d+) "
                           r"\(([\d.]+)% against ([\d.]+)% total HP\)", text)
        if stated is None:
            self.out.unread.append(text)
            return
        turn, side = int(stated[1]), self.sides[stated[2]]
        for player, alive, total in ((side, stated[3], stated[5]), (self._rival(side), stated[4], stated[6])):
            values = self._team_hp(player, turn)
            left, amount = sum(value > 0 for value in values), sum(values)
            self.expect("turning point Pokemon left", left == int(alive), f"the log shows {left}")
            self.expect("turning point total HP", self.near(amount, float(total)), f"the log shows {amount:g}")
        self.expect("turning point limits", text.endswith("It does not prove why the game was won, and the play to review can be on another turn."))
        decided = self._turning_turn()
        self.expect("turning point turn", turn == decided, f"the log gives turn {decided}")
        self.expect("turning point on the last turn", ("still open going into its last turn" in text) == (turn == self.battle.turns), f"{self.battle.turns} turns")

    @staticmethod
    def _rival(player: str) -> str:
        return "p2" if player == "p1" else "p1"

    def _team_hp(self, player: str, turn: int) -> list[float]:
        """HP of every Pokemon the log shows for this player; one that had not entered yet, or never did, counts as full."""
        hp = self.battle.end_hp.get(turn, {})
        return [*(hp.get(mon, 100.0) for mon in self.battle.mons if mon.player == player), *[100.0] * self.battle.unseen(player)]

    def _turning_turn(self) -> int:
        """ADR-079's rule, recomputed: the first turn after which the winner stayed at least 50% HP ahead until the
        end; else the turn that moved the lead the most."""
        winner = self.battle.winner
        turns = [turn for turn in range(1, self.battle.turns + 1) if turn in self.battle.end_hp]
        leads = [round((sum(self._team_hp(winner, t)) - sum(self._team_hp(self._rival(winner), t))) / 100, 2)
                 for t in turns]
        held = len(turns)
        while held > 0 and leads[held - 1] >= 0.5:
            held -= 1
        if held < len(turns):
            return turns[held]
        swings = [round(lead - before, 2) for lead, before in zip(leads, [0.0, *leads], strict=False)]
        return turns[swings.index(max(swings))]


def audit_review(log: str, catalog: dict[str, Any]) -> Audit:
    """``catalog`` is a ``ReviewCatalog`` as JSON; ``log`` must name the players "Player A" and "Player B"."""
    auditor = _Auditor(read_battle(log), log)
    auditor.audit_result(catalog["result"])
    if catalog["turning_point"]:
        auditor.audit_turning_point(catalog["turning_point"])
    if " led " in catalog["lead_note"]:
        auditor.audit_leads(catalog["lead_note"])
    for fact in catalog["facts"]:
        auditor.audit_fact(fact)
    return auditor.out
