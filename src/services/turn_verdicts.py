"""Whether one Pokemon should have protected or switched out on one turn (ADR-153).

The verdict separates what was known when the turn was chosen from what the log shows afterwards. In 160 stored games, a
Pokemon that an already shown attack surely knocked out fell to an attack that turn 409 times out of 840, others 355 out
of 2,787. An attack that only might knock out did no better than any other, so it does not count as a known danger.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from typing import TYPE_CHECKING

from src.domain.models import BattleEvent, TargetHit
from src.domain.names import to_id
from src.services.asked_facts import named_pokemon, named_turns
from src.services.battle_moment import SIDE_GUARDS, STALLING
from src.services.damage_wording import logged_percent
from src.services.game_log_answers import team_species
from src.services.review_facts import BYPASS_PROTECT, WORTH_SAVING, advised_players

if TYPE_CHECKING:
    from src.services.decision_review import TurnDanger
    from src.services.direct_answers import Combatant, Material

_PROTECT = re.compile(r"\bprotect(?:ed|ing)?\b", re.I)
_SWITCH = re.compile(r"\bswitch(?:ed|ing)?\b|\bswap(?:ped|ping)?\b|\bpivot(?:ed|ing)?\b|\bretreat(?:ed|ing)?\b|\bstay(?:ed|ing)? in\b|\b(?:leav(?:e|ing)|left|ke(?:ep|eping|pt))\b[^,?]*\bin\b(?=\s*(?:on|at|during|[?,.]|$))|\b(?:pull|br[io]ng|brought|take|taken)\w*\b.*\bout\b", re.I)
_JUDGED = re.compile(r"\b(?:should\w*|right|correct|mistakes?|misplay|wrong|good|bad|better|best|worth|smart|necessary|need(?:ed)? to|have to|had to)\b", re.I)
_OTHER = r"\b(?:from|against|into|to|for|by|because of|versus|vs\.?|when) (?:[\w ]{{1,20}}['’]s |my |the |their )?{}(?![\w-])"
_SAFE_SHARE = 0.5
_TRUST = ("*How far to trust this: what happened is from the log; the danger is the engine's, with common sets for what the log does not show, and only counts attacks the "
          "opponent had already used. In 160 stored games, a Pokemon that such an attack surely knocked out fell to an attack that turn in 49% of 840 cases, others in 13% of "
          "2,787. The opponent can also attack the partner or change its play.*")


def turn_verdict(question: str, material: Material) -> str:
    """The verdict for each named Pokemon, or for the player's two on the field; "" when it asks for neither play."""
    state = material.state
    plays: list[Callable[[Material, Combatant, int, str], str]] = [
        play for asked, play in ((_PROTECT, _protect), (_SWITCH, _switch)) if asked.search(question)]
    turns = named_turns(question, state)
    if not plays or not turns or not _JUDGED.search(question):
        return ""
    advised = advised_players(question, state)
    subject = question
    for side in state.sides:
        for mon in side.team:
            subject = re.sub(_OTHER.format(re.escape(mon.species)), " ", subject, flags=re.I)
    asked_about = named_pokemon(subject, state)
    if len({species for _, species in asked_about}) < len(asked_about) and re.search(r"\b(?:i|my|we|our)\b", question, re.I):
        asked_about = [who for who in asked_about if who[0] in advised] or asked_about
    blocks = []
    for turn in turns:
        active = [(player, species) for player in advised[:1] for species in _on_field(material, player, turn)]
        for who in (asked_about or active)[:2]:
            blocks += [_block(material, who, turn, _settled(material, who, turn) or play(material, who, turn, question)) for play in plays]
    return "\n\n".join([*dict.fromkeys(blocks), _TRUST]) if blocks else ""


def _block(material: Material, who: Combatant, turn: int, said: str) -> str:
    verdict, _, why = said.partition("\n")
    return f"**Turn {turn}, {material.label(who)}: {verdict}.**" + (f"\n\n{why}" if why else "")


def _said(verdict: str, *why: str) -> str:
    """The verdict stands alone, with no yes or no: "should it have stayed in?" and "should it have left?" get the same one (ADR-155)."""
    return "\n".join([verdict, *(f"- {line}" for line in why if line)])


# -- what the log shows about that Pokemon on that turn --------------------------- #


def _events(material: Material, turn: int) -> list[BattleEvent]:
    return [event for event in (material.state.outcome.events if material.state.outcome else []) if event.turn == turn]


def _is(material: Material, event: BattleEvent, who: Combatant) -> bool:
    return event.actor_player == who[0] and team_species(material.state, who[0], event.actor) == who[1]


def _fell(material: Material, who: Combatant) -> list[int]:
    return [ko.turn for ko in (material.state.outcome.kos if material.state.outcome else [])
            if ko.player == who[0] and team_species(material.state, who[0], ko.fainted) == who[1]]


def _on_field(material: Material, player: str, turn: int) -> list[str]:
    """The Pokemon the player had on the field when the turn was chosen."""
    slots: dict[str, tuple[str, int]] = {}
    for event in material.state.outcome.events if material.state.outcome else []:
        if event.turn < turn and event.kind == "switch" and event.actor_player == player:
            slots[event.slot] = team_species(material.state, player, event.actor), event.turn
    return [species for species, since in slots.values() if not any(since <= fell < turn for fell in _fell(material, (player, species)))]


def _settled(material: Material, who: Combatant, turn: int) -> str:
    """The answer when the Pokemon had no such choice on that turn."""
    if who[1] in _on_field(material, who[0], turn):
        return ""
    fell = [when for when in _fell(material, who) if when < turn]
    if any(_is(material, event, who) and event.kind == "switch" for event in _events(material, turn)):
        return _said("no choice to make, it only came in on that turn")
    return _said(f"it had already fainted, on turn {fell[-1]}" if fell else "no choice to make, it was not on the field")


def _left(material: Material, who: Combatant, turn: int) -> str:
    """The Pokemon that replaced it before it used a move, or ""."""
    slot = next((event.slot for event in reversed(material.state.outcome.events if material.state.outcome else [])
                 if event.turn < turn and event.kind == "switch" and _is(material, event, who)), "")
    for event in _events(material, turn):
        if event.kind == "move" and _is(material, event, who):
            return ""
        if event.kind == "switch" and event.actor_player == who[0] and event.slot == slot:
            return "" if turn in _fell(material, who) else team_species(material.state, who[0], event.actor)
    return ""


def _lost_hp(hit: TargetHit) -> bool:
    before = logged_percent(hit.hp_before_raw)
    return hit.hp_after is not None and (before is None or hit.hp_after < before)


class _Turn:
    """What was done to and by one Pokemon on one turn."""

    def __init__(self, material: Material, who: Combatant, turn: int) -> None:
        self.material, self.who, self.turn = material, who, turn
        self.events = _events(material, turn)
        self.danger: TurnDanger | None = material.danger(who, turn)
        self.hp = self.danger.hp if self.danger else 100.0
        self.known = [threat for threat in (self.danger.threats if self.danger else ()) if threat.min_percent >= self.hp]
        self.hits = [(event, hit) for event in self.events if event.kind == "move" and not _is(material, event, who) for hit in event.hits
                     if hit.player == who[0] and team_species(material.state, hit.player, hit.species) == who[1] and _lost_hp(hit)]
        self.final = next((event for event, hit in self.hits if hit.hp_after == 0.0), None)
        self.fell = turn in _fell(material, who)

    def _attacker(self, event: BattleEvent) -> Combatant:
        return event.actor_player, team_species(self.material.state, event.actor_player, event.actor)

    def shown_on(self, event: BattleEvent) -> int:
        """The earlier turn on which the attacker first used that move; 0 when it had not."""
        assert self.material.state.outcome is not None
        return next((past.turn for past in self.material.state.outcome.events if 0 < past.turn < self.turn and past.kind == "move"
                     and to_id(past.move) == to_id(event.move) and _is(self.material, past, self._attacker(event))), 0)

    def traded(self) -> str:
        """The opponent it knocked out on that turn, with its move."""
        for event in self.events:
            if event.kind == "move" and _is(self.material, event, self.who):
                for hit in event.hits:
                    if hit.player != self.who[0] and hit.hp_after == 0.0:
                        return f"{self.material.names[hit.player]}'s {team_species(self.material.state, hit.player, hit.species)} with {event.move}"
        return ""

    def fall(self) -> str:
        """How it was knocked out, and whether the attack was already known."""
        assert self.final is not None
        attacker, shown = self._attacker(self.final), self.shown_on(self.final)
        return (f"{self.material.label(attacker)} knocked it out from {self.hp:g}% HP with {self.final.move}, "
                + (f"which it had already shown on turn {shown}." if shown else f"but it had not shown {self.final.move} before that turn."))

    def expected(self) -> bool:
        """The danger could be seen: a sure knockout by a shown attack, or the very attack that knocked it out."""
        return bool(self.known) or (self.final is not None and self.shown_on(self.final) > 0 and self.final.actor_player != self.who[0])

    def risk(self) -> str:
        return " ".join(f"{self.material.names[threat.attacker_player]}'s {threat.attacker} had already shown {threat.move}, which does "
                        f"{threat.min_percent:g}-{threat.max_percent:g}% by the engine: a sure knockout." for threat in self.known[:1])

    def damage(self) -> str:
        lost = [f"{self.material.label(self._attacker(event))}'s {event.move} left it at {hit.hp_after:g}% HP" for event, hit in self.hits]
        return f"{'; '.join(lost)}." if lost else ""


# -- the two plays ------------------------------------------------------------------ #


def _protect(material: Material, who: Combatant, turn: int, question: str) -> str:
    now = _Turn(material, who, turn)
    if replaced := _left(material, who, turn):
        return _said(f"it switched out for {replaced} instead")
    used = next((event for event in now.events if event.kind == "move" and _is(material, event, who) and to_id(event.move) in STALLING), None)
    if used is not None:
        blocked = [f"{material.names[event.actor_player]}'s {event.actor}'s {event.move}" for event in now.events
                   if event.kind == "move" and any(hit.blocked_by and hit.player == who[0] and team_species(material.state, who[0], hit.species) == who[1] for hit in event.hits)]
        return _said(f"it did use {used.move}", f"It blocked {' and '.join(blocked)}." if blocked else "It blocked no attack.", now.risk())
    if not now.hits and not now.fell:
        return _said("Protect was not needed, nothing attacked it", now.risk() and f"{now.risk()} The opponents did something else, so Protect would only have been safe, not needed.")
    if any(event.kind == "move" and _is(material, event, who) and to_id(event.move) in STALLING and "failed" not in event.effects for event in _events(material, turn - 1)):
        return _said("it had just used Protect", "A second Protect in a row works only one time in three.", now.fall() if now.final else now.damage())
    if not now.fell:
        return _said("Protect was not needed, it survived", now.damage(), now.risk())
    if now.final is None or to_id(now.final.move) in BYPASS_PROTECT:
        return _said("Protect would not have stopped what knocked it out" if not now.hits or now.final else "Protect might have helped",
                     now.fall() if now.final else "It did not fall to the direct damage of an attack: recoil, a status, the weather or another effect took its last HP.",
                     f"Protect would have stopped the attacks before that: {now.damage()}" if now.hits and not now.final else "")
    has = protect_known(material, who)
    if has is None:
        return _said("it did not have Protect", "It showed four other moves in this game.", now.fall())
    if not has:
        verdict, *why = _judged(now, "Protect").split("\n- ")
        return _said("the app cannot tell that it had Protect", "It never showed Protect, and Protect is on less than half of its usual sets.",
                     f"If it had Protect: {verdict}.", *why)
    return _judged(now, "Protect", f"It {has}.")


def _switch(material: Material, who: Combatant, turn: int, question: str) -> str:
    now = _Turn(material, who, turn)
    if replaced := _left(material, who, turn):
        taken = [f"{event.move} left {replaced} at {hit.hp_after:g}% HP" for event in now.events if event.kind == "move" for hit in event.hits
                 if hit.player == who[0] and team_species(material.state, who[0], hit.species) == replaced and _lost_hp(hit)]
        return _said(f"it did switch out, for {replaced}", now.risk() or "No attack the opponents had already shown was a sure knockout on it.",
                     f"After the switch, {'; '.join(taken)}." if taken else f"No attack hurt {replaced} on that turn.")
    if not now.fell and not now.known:
        return _said("there was no clear reason to switch", "No attack the opponents had already shown was a sure knockout on it, and it survived the turn.", now.damage())
    bench = sorted(now.danger.bench, key=lambda option: option.taken / option.hp) if now.danger else []
    safe = [option for option in bench if option.taken < option.hp * _SAFE_SHARE]
    fall = now.fall() if now.final else ""
    if now.danger is not None and not bench and now.known:
        return _said("there was nobody left to switch in", fall or now.risk())
    if now.danger is not None and now.danger.trapped_by:
        return _said(f"the app cannot tell: Shadow Tag of {material.names[material.rival(who[0])]}'s {now.danger.trapped_by} stops most Pokemon from switching out", fall or now.risk())
    asked = [option for option in bench if re.search(rf"\b(?:into|to|for) (?:my )?{re.escape(option.species)}(?![\w-])", question, re.I)]
    named = [f"{option.species} was not a safe one: it could have taken up to {option.taken:g}%, with {option.hp:g}% HP left." for option in asked if option not in safe]
    come = [f"{option.species} could have come in: it would have taken at most {option.taken:g}%, with {option.hp:g}% HP left, from the strongest attacks both opponents had shown."
            for option in (*(o for o in asked if o in safe), *(o for o in safe if o not in asked))][:1]
    if now.expected() and not safe:
        least = f"The least hurt would have been {bench[0].species}, which could have taken up to {bench[0].taken:g}%, with {bench[0].hp:g}% HP left." if bench and not named else ""
        return _said("there was no safe switch", fall or now.risk(), *named, least)
    if not now.fell:
        return _said("a switch was an option, but it survived without one", now.risk(), *named, *come, now.damage())
    if now.final is None:
        return _said("a switch was not the better play, by what was known then", "It did not fall to the direct damage of an attack: recoil, a status, the weather or another effect took its last HP.", *named)
    return _judged(now, "a switch", *named, *(come if now.expected() else ()))


def _judged(now: _Turn, play: str, *why: str) -> str:
    """The verdict on a Pokemon that an attack knocked out."""
    if traded := now.traded():
        return _said(f"{play} was a close call", now.fall(), f"But it knocked out {traded} first, which it would have given up.", *why)
    if not now.expected():
        return _said(f"{play} was better only in hindsight", now.fall(), *why)
    if now.hp <= WORTH_SAVING:
        return _said(f"{play} was probably not worth it", now.fall(), f"With {now.hp:g}% HP left, saving it gains a turn and rarely the Pokemon.", *why)
    if not now.known:
        return _said(f"{play} was a fair option, not a must", now.fall(), "By the engine, no shown attack was a sure knockout when the turn was chosen.", *why)
    return _said(f"{play} was the better play, by what was known then", now.fall(), now.risk(), *why)


def protect_known(material: Material, who: Combatant) -> str | None:
    """Why it likely had Protect, "" when that is not known, None when its four moves are known and none is Protect."""
    shown = {to_id(event.move) for event in (material.state.outcome.events if material.state.outcome else [])
             if event.kind == "move" and _is(material, event, who)} - {"struggle"}
    if shown & (STALLING - SIDE_GUARDS):
        return "showed Protect in this game"
    moves = next((mon.moves for side in material.state.sides if side.player == who[0] for mon in side.team if mon.species == who[1]), [])
    if len({to_id(move) for move in moves}) >= 4:
        return None
    usage = material.usage([who[1]]).get(who[1])
    share = next((share for move, share in (usage.top_moves if usage else {}).items() if to_id(move) == "protect"), 0.0)
    return f"runs Protect on {share * 100:.0f}% of its sets, though this one did not show it" if share >= 0.5 else ""
