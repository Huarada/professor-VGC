"""Re-read the figures of a short answer from the raw battle log (ADR-148). Never imports ``src``."""

from __future__ import annotations

import re

from scripts.battle_log import Battle
from scripts.review_audit import Audit

_NOT_CHECKED = re.compile(r"^(?:One on one|(?:Brought|Left out): |Not counted|Usually carry|None of|It (?:is a support|looks for|could)|The (?:app|log) |"
                          r"Matchup: |Plays: |Protect could|Lead option|Every critical|Instead of)")


def _expect(audit: Audit, kind: str, ok: bool, detail: str = "") -> None:
    audit.checked[kind] += 1
    if not ok:
        audit.problems.append(f"{kind}: {detail}")


_TURN_VERDICT = re.compile(r"^\*\*Turn (\d+), (.+?)'s (.+?): (.+)\.\*\*$", re.M)
_TURN_ENGINE = re.compile(r".+ had already shown .+ by the engine: a sure knockout\.|It (?:runs|showed) |By the engine, |No attack |A second Protect|With |If it had Protect: |It did not fall to|"
                          r".+ (?:was not a safe one: |could have come in: )|The least hurt |It never showed|Protect would have stopped")


def _turn_verdicts(audit: Audit, battle: Battle, body: str, sides: dict[str, str]) -> None:
    """Whether a Pokemon should have protected or switched on one turn (ADR-153)."""
    for block in re.split(r"\n(?=\*\*Turn )", body):
        head = _TURN_VERDICT.search(block)
        if head is None:
            continue
        turn, side, name, verdict = int(head[1]), sides[head[2]], head[3], head[4]
        fell = [when for when, mon in battle.faints if mon.player == side and mon.called(name)]
        acts = [action for action in battle.actions if action.turn == turn]
        own = [action for action in acts if action.mon.player == side and action.mon.called(name)]
        if gone := re.search(r"already fainted, on turn (\d+)", verdict):
            _expect(audit, "had fainted", int(gone[1]) in fell and int(gone[1]) < turn, verdict)
        elif re.search(r"the better play|only in hindsight|a close call|probably not worth|might have helped|a fair option", verdict):
            _expect(audit, "fell on the turn", turn in fell, f"{verdict} {fell}")
        elif "survived" in verdict or "nothing attacked" in verdict:
            _expect(audit, "survived the turn", turn not in fell, verdict)
        if used := re.match(r"it did use (.+)", verdict):
            _expect(audit, "used it", any(action.move == used[1] for action in own), verdict)
        for line in (found[2:] for found in block.split("\n") if found.startswith("- ")):
            ko = re.fullmatch(r"(.+?)'s (.+?) knocked it out from ([\d.]+)% HP with (.+?), (?:which it had already shown on turn (\d+)|but it had not shown (.+) before that turn)\.", line)
            trade = re.match(r"But it knocked out (.+?)'s (.+?) with (.+?) first", line)
            blocked = re.match(r"It blocked (.+)\.$", line)
            left = re.findall(r"(?:^|; )(.+?)'s (.+?)'s (.+?) left it at ([\d.]+)% HP", line.removeprefix("Protect would have stopped the attacks before that: "))
            if ko is not None:
                by = [action for action in battle.actions if action.mon.player == sides[ko[1]] and action.mon.called(ko[2]) and action.move == ko[4]]
                first = min((action.turn for action in by), default=0)
                _expect(audit, "knocked out by", turn in fell and any(action.turn == turn and any(
                    mon.player == side and mon.called(name) and after == 0 for mon, (_, after) in action.hits.items()) for action in by), line)
                _expect(audit, "attack shown before", first == int(ko[5]) < turn if ko[5] else first == turn, f"{line} {first}")
                before = [hp for mon, hp in battle.end_hp.get(turn - 1, {}).items() if mon.player == side and mon.called(name)] or [100.0]
                _expect(audit, "HP before", any(abs(hp - float(ko[3])) <= 1 for hp in before), f"{line} {before}")
            elif trade is not None:
                _expect(audit, "traded", any(action.move == trade[3] and any(
                    mon.player == sides[trade[1]] and mon.called(trade[2]) and after == 0 for mon, (_, after) in action.hits.items()) for action in own), line)
            elif left:
                for owner, attacker, move, hp in left:
                    _expect(audit, "damage taken", any(action.mon.player == sides[owner] and action.mon.called(attacker) and action.move == move and any(
                        mon.player == side and mon.called(name) and abs(after - float(hp)) <= 1 for mon, (_, after) in action.hits.items()) for action in acts), line)
            elif blocked is not None:
                named = blocked[1] != "no attack"
                stopped = any(re.search(r"\|-activate\|.*(?:Protect|Shield|Bunker|Guard|Block|Bulwark|Obstruct)", entry) and any(
                    f"{side}{slot}: " in entry for slot in "ab") for action in acts for entry in action.lines)
                _expect(audit, "blocked", stopped or not named, line)
            elif not _TURN_ENGINE.match(line) and not line.startswith(("After the switch", "It showed four")):
                audit.unread.append(line)


def audit_verdict(battle: Battle, answer: str) -> Audit:
    """Checks the lines whose numbers the log holds; engine and usage lines are recognized, and unknown ones are listed."""
    audit, sides = Audit(), {name: side for side, name in battle.names.items()}
    body = answer.split("*How far to trust this:")[0]
    if re.search(_TURN_VERDICT, body):
        _turn_verdicts(audit, battle, body, sides)
        return audit
    for line in (found[2:] for found in body.split("\n") if found.startswith("- ")):
        opening = re.fullmatch(r"By the end of turn (\d+), (?:(.+?) was ([\d.]+) Pokemon's worth of HP (ahead|behind)|both sides had the same HP left), "
                               r"having lost (\d+) Pokemon to (.+?)'s (\d+)\.", line)
        fell = re.match(r"(.+?)'s (.+?) fainted on turn (\d+) of (\d+), (the first knockout of the game|number (\d+) of the (\d+) Pokemon that)", line)
        shown = re.match(r"Turn (\d+): (.+?) had ([\d.]+)% HP and (.+?)'s (.+?) knocked it out with (.+?), which it had already shown on turn (\d+)\.", line)
        critical = re.match(r"Turn (\d+): (.+?)'s (.+?) knocked out (.+?) with a critical (.+?); ", line)
        missed = re.match(r"Turn (\d+): (.+?)'s (.+?) missed (.+?) with (.+?), which", line)
        led = re.match(r"(.+?) led (.+?)(?: into |, out of )", line)
        dealt = re.match(r"(?:It did|By then it had used) .*", line)
        blocks = re.match(r"(Avoided a possible knockout|Blocked something smaller|Blocked nothing aimed at it): (.+)\.", line)
        luck = re.match(r"Luck: \d+ knockouts? ", line)
        least = re.match(r"### Short answer\n\*\*(.+?)'s (.+?) did the least", answer)
        if line == "It never got to use a move." and least is not None:
            _expect(audit, "no move used", not any(a.mon.player == sides[least[1]] and a.mon.called(least[2]) for a in battle.actions), least[2])
        elif opening is not None:
            turn, rival = int(opening[1]), sides[opening[6]]
            side = next(player for player in battle.names if player != rival)
            left = battle.end_hp.get(turn, {})
            mine, theirs = (sum(left.get(mon, 100.0) for mon in battle.mons if mon.player == player) + 100.0 * battle.unseen(player) for player in (side, rival))
            told = float(opening[3] or 0) * (-1 if opening[4] == "behind" else 1)
            _expect(audit, "opening HP", abs((mine - theirs) / 100 - told) <= 0.11, f"{(mine - theirs) / 100:.2f} vs {told}")
            _expect(audit, "opening losses", (int(opening[5]), int(opening[7])) == (battle.lost(side, turn), battle.lost(rival, turn)), line)
        elif fell is not None:
            found = [(turn, mon) for turn, mon in battle.faints if mon.player == sides[fell[1]] and mon.called(fell[2])]
            mine_lost = [entry for entry in battle.faints if entry[1].player == sides[fell[1]]]
            _expect(audit, "faint turn", any(turn == int(fell[3]) for turn, _ in found) and battle.turns == int(fell[4]), f"{found}")
            ok = battle.faints[0][1].called(fell[2]) if fell[6] is None else int(fell[7]) == len(mine_lost) and mine_lost[int(fell[6]) - 1][1].called(fell[2])
            _expect(audit, "faint order", ok, line)
        elif shown is not None:
            turn, side = int(shown[1]), sides[shown[4]]
            used = [action.turn for action in battle.actions if action.mon.player == side and action.mon.called(shown[5]) and action.move == shown[6]]
            _expect(audit, "move shown before", bool(used) and min(used) == int(shown[7]) < turn in used, f"{used}")
            _expect(audit, "knocked out then", any(when == turn and mon.player != side and mon.called(shown[2]) for when, mon in battle.faints), line)
            before = [hp for mon, hp in battle.end_hp.get(turn - 1, {}).items() if mon.player != side and mon.called(shown[2])]
            _expect(audit, "HP before", any(abs(hp - float(shown[3])) <= 1 for hp in before or [100.0]), f"{before}")
        elif critical is not None or missed is not None:
            told_as = critical or missed
            assert told_as is not None
            tag = "|-crit|" if critical is not None else "|-miss|"
            _expect(audit, "luck in the log", any(
                action.turn == int(told_as[1]) and action.mon.player == sides[told_as[2]] and action.mon.called(told_as[3]) and action.move == told_as[5]
                and any(entry.startswith(tag) for entry in action.lines) for action in battle.actions), line)
        elif led is not None and led[1] in sides:
            names = re.split(r", | and ", led[2])
            _expect(audit, "leads", len(names) == len(battle.leads[sides[led[1]]]) and all(any(mon.called(name) for mon in battle.leads[sides[led[1]]]) for name in names), line)
        elif blocks is not None:
            for name, turn_text in re.findall(r"([^,]+?) on turn (\d+)", blocks[2]):
                _expect(audit, "protect used", any(action.turn == int(turn_text) and action.mon.called(name.strip()) for action in battle.actions), f"{name} {turn_text}")
        elif dealt is None and luck is None and not _NOT_CHECKED.match(line):
            audit.unread.append(line)
    return audit
