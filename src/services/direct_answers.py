"""The short answer a judgement question starts with: a verdict, what it is based on and how far to trust it (ADR-148).

The review printed the right facts but gave "no verdict" on leads in 149 of 160 games and on the four Pokemon in all of
them. Every rule here was first compared with the results of those games; one that said little is stated as weak or not used.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field

from src.domain.models import GameState, PokemonMetaSummary, ProtectRead, TurnCheck, WastedAction
from src.domain.names import to_id
from src.domain.review_facts import ReviewCatalog
from src.services.asked_facts import named_pokemon, named_turns
from src.services.game_log_answers import dealt_by, team_species
from src.services.judgement_questions import Asks, asks_directly
from src.services.review_facts import BYPASS_PROTECT, SIDE_GUARDS, STALLING, WORTH_SAVING, advised_players
from src.services.side_labels import side_names
from src.services.turning_point import material_by_turn

Combatant = tuple[str, str]
Duel = Callable[[Combatant, Combatant], int]
"""1 when the first surely wins one on one by the engine, -1 when it surely loses, 0 when neither is sure."""

_AHEAD = 0.5  # Pokemon's worth of HP, as in the turning point
_OPENING_TURNS = 3  # the side ahead after turn 1 won 47% of 102 games, after turn 3 68% of 84
_CLEAR_SWAP = 3  # duels against the four Pokemon the opponent brought
_COMMON = 0.5
# Moves whose job damage does not show, so one-on-ones and damage totals undervalue the Pokemon that uses them.
_SUPPORT = frozenset(map(to_id, (
    "Tailwind", "Trick Room", "Follow Me", "Rage Powder", "Fake Out", "Helping Hand", "Will-O-Wisp", "Thunder Wave", "Nuzzle", "Glare", "Taunt",
    "Encore", "Disable", "Reflect", "Light Screen", "Aurora Veil", "Parting Shot", "Snarl", "Icy Wind", "Electroweb", "Wide Guard", "Quick Guard",
    "Spore", "Sleep Powder", "Yawn", "Haze", "Perish Song", "Rain Dance", "Sunny Day", "Life Dew", "Heal Pulse", "Pollen Puff", "Coaching", "Quash",
    "Ally Switch", "Charm", "Eerie Impulse", "Scary Face", "Imprison", "Decorate", "Instruct", "After You", "Safeguard", "Memento")))
_LEAD_MOVES = {"fakeout": "Fake Out", "tailwind": "Tailwind"}
_USUAL_SUPPORT = {**_LEAD_MOVES, "trickroom": "Trick Room", "followme": "Follow Me", "ragepowder": "Rage Powder"}


@dataclass(frozen=True)
class Material:
    """What the answers read: the game, the engine's checks of it, and duels computed only when an answer needs them."""

    state: GameState
    checks: Sequence[TurnCheck]
    reads: Sequence[ProtectRead]
    wasted: Sequence[WastedAction]
    catalog: ReviewCatalog
    duel: Duel
    usage: Callable[[Sequence[str]], Mapping[str, PokemonMetaSummary]]
    names: dict[str, str] = field(default_factory=dict)
    question: str = ""

    def label(self, who: Combatant) -> str:
        return f"{self.names[who[0]]}'s {who[1]}"

    def rival(self, player: str) -> str:
        return next(other for other in self.names if other != player)

    def brought(self, player: str) -> list[str]:
        return next(side.brought() for side in self.state.sides if side.player == player)

    def leads(self, player: str) -> list[str]:
        events = self.state.outcome.events if self.state.outcome else []
        return [team_species(self.state, player, event.actor) for event in events
                if event.turn == 0 and event.kind == "switch" and event.actor_player == player]


def direct_answer(question: str, material: Material) -> str:
    """The short answer, or "" when the question asks for no judgement these rules make, or only about one turn."""
    kind, state = asks_directly(question), material.state
    if kind is None or state.outcome is None or not state.outcome.events or len(state.sides) != 2 or named_turns(question, state):
        return ""
    material = Material(**{**material.__dict__, "names": side_names(state), "question": question})
    players, named = advised_players(question, state), named_pokemon(question, state)
    owners = {player for player, _ in named}
    if kind is Asks.FOUR and not named:  # it may name a Pokemon that was left out
        owners = {player for player in material.names if _asked_from_team(material, player)}
    if len(owners) == 1:
        players = tuple(owners)
    if kind is Asks.EARLY:
        lost = [ko for ko in state.outcome.kos if not named or (ko.player, team_species(state, ko.player, ko.fainted)) in named]
        mine = [ko for ko in lost if ko.player in players] or lost
        said = _early(material, (mine[0].player, team_species(state, mine[0].player, mine[0].fainted)), mine[0].turn) if mine else ""
    elif named and kind in (Asks.LEAST, Asks.LUCK, Asks.CAUSE):
        return ""  # about that Pokemon, not the team
    else:
        rules: dict[Asks, Callable[[Material, str], str]] = {
            Asks.LEAD_GUESS: _lead_guess, Asks.LEAD: _lead, Asks.FOUR: _four, Asks.PROTECT_WHEN: _protect_when,
            Asks.PROTECT: _protect, Asks.CAUSE: _cause, Asks.LUCK: _luck, Asks.LEAST: _least}
        said = "\n\n".join(filter(None, (rules[kind](material, player) for player in
                                         (players if kind not in (Asks.LEAD, Asks.LUCK) else players[:1]))))
    return f"### Short answer\n{said}" if said else ""


def _answer(verdict: str, why: Sequence[str], trust: str) -> str:
    return "\n\n".join([f"**{verdict}**", "\n".join(f"- {line}" for line in why), f"*How far to trust this: {trust}*"])


def _list(names: Sequence[str]) -> str:
    return names[0] if len(names) == 1 else f"{', '.join(names[:-1])} and {names[-1]}"


def _count(number: int, noun: str, plural: str = "") -> str:
    return f"{number} {noun if number == 1 else plural or noun + 's'}"


# -- leads and the four Pokemon ------------------------------------------------ #


def _opening(material: Material) -> tuple[int, float, str]:
    """The turn read, how far ahead the first player was then in Pokemon's worth of HP, and the first player."""
    assert material.state.outcome is not None
    first = next(iter(material.names))
    rows = [row for row in material_by_turn(material.state.outcome, material.state) if row[0] <= _OPENING_TURNS]
    turn, hp, _ = rows[-1] if rows else (0, {}, [])
    return turn, sum(left if player == first else -left for (player, _), left in hp.items()) / 100, first


def _duel_words(material: Material, who: Combatant, rivals: Sequence[Combatant]) -> tuple[int, str]:
    results = {rival[1]: material.duel(who, rival) for rival in rivals}
    groups = [(word, [name for name, result in results.items() if result == sign])
              for word, sign in (("beats", 1), ("loses to", -1), ("is even with", 0))]
    return sum(results.values()), f"{who[1]} {'; '.join(f'{word} {_list(found)}' for word, found in groups if found)}"


def _lead(material: Material, player: str) -> str:
    """Only how the opening went: one-on-ones between the leads matched the result of 35 of 74 games, so they are not used."""
    turn, ahead, first = _opening(material)
    if not turn or not material.leads(player):
        return ""
    rival, who = material.rival(player), material.names[player]
    ahead = ahead if player == first else -ahead
    opened = "went well" if ahead >= _AHEAD else "went badly" if ahead <= -_AHEAD else "was about even"
    lost = {side: sum(ko.player == side and ko.turn <= turn for ko in material.state.outcome.kos) if material.state.outcome else 0 for side in (player, rival)}
    options = [f"{fact.text} {fact.reason}" for fact in material.catalog.facts if fact.player == player and fact.text.startswith("Lead option for ")]
    verdict = f"{who}'s opening {opened}."
    if re.search(r"\b(?:better|best|what|which|should|instead|differen\w*|chang\w*)\b", material.question, re.I):  # asks for another lead
        swap = re.match(r"Lead option for .+?: (.+?) in place of (.+?),", options[0]) if options else None
        verdict = (f"A safer lead on paper: {swap[1]} in place of {swap[2]}." if swap else f"The app found no clearly better lead for {who}.") + f" The opening {opened}."
    why = [f"{who} led {_list(material.leads(player))} into {_list(material.leads(rival))}.",
           (f"By the end of turn {turn}, {who} was {abs(ahead):.1f} Pokemon's worth of HP {'ahead' if ahead > 0 else 'behind'}"
            if round(abs(ahead), 1) else f"By the end of turn {turn}, both sides had the same HP left")
           + f", having lost {_count(lost[player], 'Pokemon', 'Pokemon')} to {material.names[rival]}'s {lost[rival]}.",
           *(options[:1] or ["The app names a better lead only when a lead could be knocked out from full HP on turn 1 and "
                             "another Pokemon that was brought would have taken less than half its HP."])]
    return _answer(verdict, why,
                   "the HP is from the log. In 159 stored games the side ahead after turn 3 won about 2 in 3, while being ahead after turn 1 said "
                   "nothing. This judges how the opening went, not whether the choice was right: nobody knew the other lead when choosing.")


def _support(material: Material, who: Combatant, *, usual_too: bool = False) -> str:
    """The support moves it used or, with ``usual_too``, the one it usually runs; "" for an attacker."""
    assert material.state.outcome is not None
    used = dict.fromkeys(event.move for event in material.state.outcome.events if event.kind == "move" and event.actor_player == who[0]
                         and to_id(event.move) in _SUPPORT and team_species(material.state, who[0], event.actor) == who[1])
    usage = material.usage([who[1]]).get(who[1]) if usual_too else None
    usual = [name for move, share in (usage.top_moves if usage else {}).items() if share >= _COMMON and (name := _USUAL_SUPPORT.get(to_id(move)))]
    return f"used {_list(list(used))}" if used else f"usually runs {usual[0]}" if usual else ""


def _lead_guess(material: Material, player: str) -> str:
    rival = material.rival(player)
    team = [mon.species for side in material.state.sides if side.player == rival for mon in side.team]
    usage, leads = material.usage(team), material.leads(rival)
    if not leads:
        return ""
    likely = {name: tool for name in team for move, share in (usage[name].top_moves if name in usage else {}).items()
              if share >= _COMMON and (tool := _LEAD_MOVES.get(to_id(move)))}
    hits = [name for name in leads if name in likely]
    who = material.names[rival]
    verdict = (f"Only partly: {_list(hits)} was a likely lead, but no preview tells you the pair." if len(hits) == 1 else
               f"Partly: both {_list(hits)} were likely leads." if hits else "Not from team preview alone.")
    why = [f"{who} led {_list(leads)}, out of {_list(team)}.",
           "Usually carry a common lead move: " + ", ".join(f"{name} ({tool})" for name, tool in likely.items()) + "." if likely else
           f"None of {who}'s six usually carries Fake Out or Tailwind, the two moves that pointed to a lead in our games."]
    return _answer(verdict, why, "weak. In 159 stored games, Pokemon that usually run Fake Out or Tailwind led about 42% of the time, "
                                 "against 33% for any Pokemon. The app has no data on how this opponent leads.")


def _asked_from_team(material: Material, player: str) -> list[str]:
    """The player's Pokemon that the question names, left out ones included."""
    team = [mon.species for side in material.state.sides if side.player == player for mon in side.team]
    return [name for name in team if re.search(rf"(?<![\w-])(?:{re.escape(name)}|{re.escape(name.split('-')[0])})(?![\w-])", material.question, re.I)]


def _four(material: Material, player: str) -> str:
    rival = material.rival(player)
    theirs = [(rival, name) for name in material.brought(rival)]
    team = [mon.species for side in material.state.sides if side.player == player for mon in side.team]
    brought = material.brought(player)
    if not theirs or len(brought) < 3:
        return ""
    scores = {name: _duel_words(material, (player, name), theirs) for name in team}
    order = sorted(team, key=lambda name: -scores[name][0])
    left = [name for name in order if name not in brought]
    helpers = {name: moves for name in brought if (moves := _support(material, (player, name), usual_too=True))}
    worst = min((name for name in brought if name not in helpers), key=lambda name: scores[name][0], default="")
    who = material.names[player]
    asked = next(iter(_asked_from_team(material, player)), "")
    rest = [name for name in left if name != asked]
    if asked in helpers:
        verdict = f"The app cannot call {asked} a bad pick: it {helpers[asked]}, which one-on-ones do not measure."
    elif asked in brought and rest:
        verdict = (f"On paper, {rest[0]} was a better pick than {asked}." if scores[rest[0]][0] - scores[asked][0] >= _CLEAR_SWAP else
                   f"The app does not see {asked} as the wrong pick: nobody left out was clearly better.")
    elif asked in left and worst:
        verdict = (f"On paper, {asked} was a better pick than {worst}." if scores[asked][0] - scores[worst][0] >= _CLEAR_SWAP else
                   f"The app does not see {asked} as clearly better than any Pokemon that was brought.")
    elif left and worst and scores[left[0]][0] - scores[worst][0] >= _CLEAR_SWAP:
        verdict = f"On paper, {left[0]} was a better pick than {worst}."
    elif left:
        verdict = f"The app finds no clearly better four for {who}."
    else:
        verdict = f"{who} brought every Pokemon on the team, so there was no other choice."
    if asked:  # about one Pokemon: only it and the ones it could trade places with
        order = [asked, *(name for name in order if (name in brought) != (asked in brought))]
    why = [f"{'Brought' if name in brought else 'Left out'}: {scores[name][1]}." for name in order]
    helpers = {name: moves for name, moves in helpers.items() if name in order}
    if helpers and asked not in helpers:
        why.append(f"Not counted as a weak pick, because one-on-ones do not measure support: {_list([f'{name} ({moves})' for name, moves in helpers.items()])}.")
    return _answer(verdict, [f"One on one against the {len(theirs)} Pokemon {material.names[rival]} brought:", *why],
                   "a hint, not a rule. In 159 stored games these one-on-ones named the right side of 68% of 616 knockouts, and of two Pokemon in "
                   "the same four, the one with better duels did more damage 62% of the time. They ignore partners, speed control and support, and use common sets for what the log does "
                   "not show. The opposing four were not known at team preview.")


# -- single Pokemon ------------------------------------------------------------ #


def _least(material: Material, player: str) -> str:
    rows = sorted((dealt_by(material.state, player, name), name) for name in material.brought(player))
    if len(rows) < 2:
        return ""
    (dealt, kos, used), name = rows[0]
    assert material.state.outcome is not None
    support = _support(material, (player, name))
    others = ", ".join(f"{other} {d:g}%" for (d, _, _), other in reversed(rows[1:]))
    why = [f"It did {dealt:g}% damage in {_count(used, 'move')}, with {_count(kos, 'knockout')} (100% is one full HP bar). The others: {others}.",
           f"It is a support Pokemon: it {support}, which damage does not measure." if support else
           "It never got to use a move." if not used else "The log shows no support move from it that would explain this."]
    return _answer(f"{material.label((player, name))} did the least damage" + (", but it had another job." if support else "."), why,
                   "the numbers are from the log. They do not show what a Pokemon did by drawing attacks or threatening one.")


def _early(material: Material, who: Combatant, turn: int) -> str:
    assert material.state.outcome is not None
    outcome = material.state.outcome
    dealt, kos, used = dealt_by(material.state, *who)
    mine = [team_species(material.state, ko.player, ko.fainted) for ko in outcome.kos if ko.player == who[0]]
    first = bool(outcome.kos) and (outcome.kos[0].player, team_species(material.state, outcome.kos[0].player, outcome.kos[0].fainted)) == who
    helped = _support(material, who)
    cheap = kos == 0 and dealt < 50 and not helped
    early = turn <= outcome.turns / 2
    verdict = ("Probably yes: it fell early and gave little back." if early and cheap else
               "It fell early, but its job was support." if early and helped and dealt < 50 else
               "It fell early, but not for nothing." if early else
               "Not early, but it gave little back." if cheap else "No: it fell late and did its part.")
    why = [f"{material.label(who)} fainted on turn {turn} of {outcome.turns}, "
           + ("the first knockout of the game." if first else f"number {mine.index(who[1]) + 1} of the {len(mine)} Pokemon that {material.names[who[0]]} lost."),
           f"By then it had used {_count(used, 'move')} for {dealt:g}% damage and {_count(kos, 'knockout')}."]
    if helped:
        why.append(f"It is a support Pokemon: it {helped}, which damage does not measure.")
    saved = [fact.text for fact in material.catalog.facts if fact.section == "changes" and fact.turn == turn
             and fact.player == who[0] and re.match(rf"(?:Lead option|Option) for .*{re.escape(who[1])}", fact.text)]
    why += [f"It could have been avoided that turn. {text}" for text in saved[:1]]
    return _answer(verdict, why, "the turns and damage are from the log. The side that lost the first Pokemon lost 67% of 157 stored games, so an "
                                 "early loss matters, but a trade or a free turn for the partner can be worth it, and the app does not measure that.")


# -- Protect, luck and what decided it ------------------------------------------ #


def _protect(material: Material, player: str) -> str:
    assert material.state.outcome is not None
    used = [event for event in material.state.outcome.events if event.kind == "move" and event.actor_player == player and to_id(event.move) in STALLING]
    who = material.names[player]
    if not used:
        return _answer(f"{who} never used Protect or a similar move.", [_when_words(material, player)], "this is from the log.")
    reads: dict[tuple[int, str], list[ProtectRead]] = {}
    for read in material.reads:
        if read.blocker_player == player:
            reads.setdefault((read.turn, read.blocker), []).append(read)
    saved = [key for key, found in reads.items() if any(read.was_immediate_ko_threat for read in found) or sum(  # two attacks on one block
        read.value_denied.projected_max_percent for read in found) >= (found[0].value_denied.target_hp_before_percent or 100.0)]
    other = [key for key in reads if key not in saved]
    idle = [(event.turn, event.actor) for event in used if (event.turn, event.actor) not in reads]

    def told(keys: Sequence[tuple[int, str]]) -> str:
        return ", ".join(f"{name} on turn {turn}" for turn, name in keys)

    verdict = (f"Yes, {_count(len(saved), 'time')} out of {len(used)}: the block avoided a possible knockout." if saved else
               f"The log does not show that {who} needed it: {'its one use' if len(used) == 1 else f'none of its {len(used)} uses'} "
               f"{'did not avoid' if len(used) == 1 else 'avoided'} a knockout by the engine's numbers.")
    why = [f"Avoided a possible knockout: {told(saved)}." if saved else "", f"Blocked something smaller: {told(other)}." if other else "",
           f"Blocked nothing aimed at it: {told(idle)}." if idle else "", _when_words(material, player)]
    return _answer(verdict, [line for line in why if line], "what was blocked is from the log, and whether it would have knocked out is the engine's "
                   "estimate. A Protect that blocks nothing can still be right: it gains a turn of Tailwind, Trick Room or weather, or scouts.")


def _protect_when(material: Material, player: str) -> str:
    found, who = _protect_turns(material, player), material.names[player]
    verdict = (f"{who} could have protected on {_list([f'turn {turn}' for turn, _ in found])}." if found else
               f"The app finds no turn where {who} should clearly have protected.")
    why = [text for _, text in found] or ["It looks for a Pokemon with more than 25% HP that was knocked out by a move the opponent had already shown, "
                                          "when that Pokemon likely had Protect and had not just used it."]
    return _answer(verdict, why, "the knockouts are from the log, and the opponent's move was known by then, so this is not only hindsight. Protecting gives up "
                                 "that turn's move, though, and the opponent can attack the partner instead.")


def _protect_turns(material: Material, player: str) -> list[tuple[int, str]]:
    """Knockouts that Protect would have stopped and the player could expect: the opponent had already shown the move."""
    outcome = material.state.outcome
    assert outcome is not None
    events, found = outcome.events, []
    shown: dict[tuple[Combatant, str], int] = {}
    for event in events:
        if event.kind != "move" or not event.move:
            continue
        attacker = (event.actor_player, team_species(material.state, event.actor_player, event.actor))
        for hit in event.hits:
            who = (hit.player, team_species(material.state, hit.player, hit.species))
            if hit.hp_after != 0.0 or hit.player != player or event.actor_player == player or to_id(event.move) in BYPASS_PROTECT:
                continue
            seen = shown.get((attacker, to_id(event.move)), 0)
            hp = next((left for key, left in outcome.hp_by_turn.get(event.turn - 1, {}).items()
                       if (key.partition(":")[0], team_species(material.state, player, key.partition(":")[2])) == who), 100.0)
            alone = len(material.brought(player)) - sum(ko.player == player and ko.turn < event.turn for ko in outcome.kos) <= 1
            stalled = any(e.kind == "move" and e.actor_player == player and e.turn in (event.turn - 1, event.turn) and to_id(e.move) in STALLING
                          and team_species(material.state, player, e.actor) == who[1] for e in events)
            arrived = any(e.kind == "switch" and e.actor_player == player and e.turn == event.turn and team_species(material.state, player, e.actor) == who[1] for e in events)
            partner = any(e.kind == "move" and e.actor_player == player and e.turn == event.turn and to_id(e.move) in STALLING for e in events)
            has = _has_protect(material, who)
            if seen and seen < event.turn and hp > WORTH_SAVING and has and not (alone or stalled or arrived or partner):
                found.append((event.turn, f"Turn {event.turn}: {who[1]} had {hp:g}% HP and {material.label(attacker)} knocked it out with {event.move}, "
                                          f"which it had already shown on turn {seen}. {who[1]} {has}."))
        shown.setdefault((attacker, to_id(event.move)), event.turn)
    return sorted(dict(reversed(found)).items())


def _has_protect(material: Material, who: Combatant) -> str:
    """Why the app thinks this Pokemon had Protect, or ""."""
    assert material.state.outcome is not None
    if any(e.kind == "move" and e.actor_player == who[0] and to_id(e.move) in STALLING - SIDE_GUARDS and team_species(material.state, who[0], e.actor) == who[1]
           for e in material.state.outcome.events):
        return "showed Protect in this game"
    usage = material.usage([who[1]]).get(who[1])
    share = next((share for move, share in (usage.top_moves if usage else {}).items() if to_id(move) == "protect"), 0.0)
    return f"runs Protect on {share * 100:.0f}% of its sets, though this one did not show it" if share >= _COMMON else ""


def _when_words(material: Material, player: str) -> str:
    turns = [f"turn {turn}" for turn, _ in _protect_turns(material, player)]
    return (f"Protect could have stopped a knockout on {_list(turns)}, by a move the opponent had already shown." if turns else
            "The app finds no turn where a missed Protect clearly cost a Pokemon.")


def luck_knockouts(material: Material) -> list[tuple[str, str]]:
    """(player it helped, what happened) for each knockout that a critical hit made or a miss prevented, by the engine's normal-hit range."""
    assert material.state.outcome is not None
    found = []
    moves = [event for event in material.state.outcome.events if event.kind == "move" and event.move]
    for event, check in zip(moves, material.checks, strict=True):
        for damage in check.damage_checks:
            hp = damage.target_hp_before_percent
            if (damage.actual_result.startswith("fainted") and f"{damage.target_player}:{damage.target}" in event.critical_targets
                    and hp is not None and 0 < damage.projected_max_percent < hp and damage.target_player != event.actor_player):
                found.append((event.actor_player, f"Turn {event.turn}: {material.names[event.actor_player]}'s {event.actor} knocked out {damage.target} with a critical "
                              f"{event.move}; a normal hit would have done at most {damage.projected_max_percent:g}% of the {hp:g}% it had."))
        for option in check.best_alternatives:
            if (to_id(option.move) == to_id(event.move) and option.is_ko_guaranteed and any(
                    miss.turn == event.turn and miss.outcome == "missed" and (miss.actor_player, miss.actor, miss.move) == (event.actor_player, event.actor, event.move)
                    and (miss.target_player, miss.target) == (option.target_player, option.target) for miss in material.wasted)):
                found.append((option.target_player, f"Turn {event.turn}: {material.names[event.actor_player]}'s {event.actor} missed {option.target} with {event.move}, "
                              "which would have knocked it out."))
    return found


def _luck(material: Material, player: str) -> str:
    found = luck_knockouts(material)
    if not found:
        verdict = "Probably not much: no knockout depended on a critical hit or a miss."
    else:
        helped = [f"{sum(who == side for who, _ in found)} in favour of {name}" for side, name in material.names.items()]
        verdict = f"It changed {_count(len(found), 'knockout')} by the engine's numbers: {_list(helped)}."
    why = [text for _, text in found] or ["Every critical hit and miss in the log is listed below; none of them made or prevented a sure knockout."]
    return _answer(verdict, why, "critical hits and misses are from the log; what a normal hit would have done is the engine's estimate with common sets. "
                                 "Damage rolls, flinches, sleep and full paralysis are not counted. One changed knockout does not prove who would have won: in 159 stored games the "
                                 "winner was the luckier side in 22 and the loser in 19.")


def _cause(material: Material, player: str) -> str:
    rival, who = material.rival(player), material.names[player]
    mine, theirs = material.brought(player), material.brought(rival)
    results = [material.duel((player, one), (rival, other)) for one in mine for other in theirs]
    wins, losses = results.count(1), results.count(-1)
    options = {fact.turn for fact in material.catalog.facts if fact.section == "changes" and fact.player == player and fact.turn > 0}
    options |= {turn for turn, _ in _protect_turns(material, player)}
    empty = [action for action in material.wasted if action.actor_player == player and action.outcome in ("immune", "failed")]
    lucky = [helped for helped, _ in luck_knockouts(material)]
    causes = [name for name, points in (("the matchup", losses - wins >= 4), ("the plays", len(options) + len(empty) >= 2)) if points]
    verdict = (f"The evidence points to {_list(causes)}." if causes else f"Nothing the app can check explains the loss alone: neither the matchup nor the plays stand out against {who}.")
    why = [f"Matchup: one on one, {who}'s Pokemon win {wins} and lose {losses} of the {len(results)} pairings with the Pokemon {material.names[rival]} brought.",
           f"Plays: the app found a better option on {_count(len(options), 'turn')} and {_count(len(empty), 'move')} that failed or had no effect."
           + (f" Turns with a better option: {', '.join(map(str, sorted(options)))}." if options else ""),
           f"Luck: {_count(lucky.count(rival), 'knockout')} by a critical hit or a miss went against {who} and {lucky.count(player)} for {who}."]
    return _answer(verdict, why, "low to medium. The matchup counts from 4 more pairings lost than won: 39 losers and 21 winners of 159 stored games had that. Luck is listed but not blamed: the winner was the luckier side in 22 of "
                                 "those games and the loser in 19. The app only sees plays that a damage or "
                                 "log rule can prove, so positioning, prediction and long-term plans are missing from this.")


def with_threat_plan(catalog: ReviewCatalog, game_state: GameState, duel: Duel) -> ReviewCatalog:
    """"Plan for X next time" named the threat but no plan; now it says who of the player's six beats it one on one."""
    names, facts = side_names(game_state), []
    for fact in catalog.facts:
        named = re.fullmatch(r"Plan for .+?'s (.+) next time\.", fact.text)
        if named is not None and fact.player in names:
            rival = next(player for player in names if player != fact.player)
            brought = next(side.brought() for side in game_state.sides if side.player == fact.player)
            team = [mon.species for side in game_state.sides if side.player == fact.player for mon in side.team]
            results = {name: duel((fact.player, name), (rival, named[1])) for name in team}
            good = [f"{name}{'' if name in brought else ' (left out this game)'}" for name in team if results[name] == 1]
            bad = [name for name in team if results[name] == -1]
            plan = (f"One on one, by the engine, {_list(good)} {'beats' if len(good) == 1 else 'beat'} it." if good else
                    "None of the six surely beats it one on one, by the engine, so plan to have two Pokemon attack it on the same turn.")
            if bad and len(bad) < len(team):
                plan += f" Keep away from it: {_list(bad)}."
            fact = fact.model_copy(update={"reason": f"{fact.reason} {plan} These one-on-ones named the right side of 68% of 616 knockouts in stored games."})
        facts.append(fact)
    return catalog.model_copy(update={"facts": tuple(facts)})
