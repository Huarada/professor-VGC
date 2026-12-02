"""Deterministic checks of BO1 advice against the engine's per-move evidence (ADR-086).

A human review found advice the evidence contradicts: a "guaranteed OHKO" for a move the engine computes as a 2HKO,
and switches into a Pokemon that would have been left at a sliver. These read the answer against ``turn_checks``:
a KO claim about a move and a target must match a KO text the engine computed for that pair (or a one-hit KO the log
shows), and a recommended switch must be one of the engine's ``decision_options``. Anything the evidence cannot
settle (no computed pair, no named Pokemon) is left alone.
"""

from __future__ import annotations

import math
import re

from src.domain.models import DecisionKind, GameState, TurnCheck
from src.services.battle_context import forme_bases
from src.services.battle_moment import protected_by_turn
from src.services.faint_timing import clause_around, sentences, turn_groups
from src.services.side_attribution import MARK, alternation, canonical, owners_by_species

_KO_CLAIM = re.compile(r"(?P<guaranteed>guaranteed\s+(?:an?\s+)?)?(?:(?P<n>[1-4])HKO|(?P<o>OHKO|one[-\s]hit\s+KO))", re.I)
_KO_TEXT = re.compile(r"(?P<guaranteed>guaranteed)?[^,;]*?(?P<n>\d+|O)HKO", re.I)
_CHANCE = re.compile(r"\d+(?:\.\d+)?\s*%\s+chance", re.I)
_HEDGE = re.compile(r"\b(?:potential\w*|possibl\w*|risk\w*|chance|might|may|threat\w*)\b", re.I)
_ADVICE = re.compile(r"\b(?:should|could|would|consider|instead|better|recommend|try|might|ought|needs?\s+to|prefer|"
                     r"option|safer|wiser)\b", re.I)


def _hits(text: str) -> int:
    return 1 if text.upper() == "O" else int(text)


def _range_ko(min_percent: float, hp_percent: float) -> str:
    """The guaranteed KO a damage range proves on its own: every roll times n covers the HP. The engine's text names only
    the likeliest count, so "18.8% chance to OHKO" hides a guaranteed 2HKO (ADR-117). Percentages of maximum HP; a full
    100 is a safe stand-in when the HP before the hit is not known."""
    if min_percent <= 0:
        return ""
    hits = math.ceil(hp_percent / min_percent - 1e-9)
    return f"guaranteed {hits}HKO (from the {min_percent:g}% minimum damage)" if hits <= 4 else ""


def _computed(checks: list[TurnCheck]) -> dict[tuple[str, str], list[tuple[int, str]]]:
    """(move, target) -> (turn, KO text) for every KO text the engine computed for that pair, the guaranteed KO its
    damage range proves, and a one-hit KO the log shows. The turn matters: the same move is a 2HKO into a full-HP
    target and an OHKO later."""
    found: dict[tuple[str, str], list[tuple[int, str]]] = {}
    for check in checks:
        for damage in check.damage_checks:
            key = (check.move.casefold(), damage.target)
            if damage.projected_ko_text:
                found.setdefault(key, []).append((check.turn, damage.projected_ko_text))
            hp = damage.target_hp_before_percent if damage.target_hp_before_percent is not None else 100.0
            if ranged := _range_ko(damage.projected_min_percent, hp):
                found.setdefault(key, []).append((check.turn, ranged))
            before = damage.target_hp_before_percent
            if damage.actual_result.startswith("fainted") and before is not None and before >= 99.5:
                found.setdefault(key, []).append((check.turn, "guaranteed OHKO (it happened)"))
        for option in check.best_alternatives:
            if option.ko_chance_text:
                found.setdefault((option.move.casefold(), option.target), []).append((check.turn, option.ko_chance_text))
            if ranged := _range_ko(option.min_percent, 100.0):  # the target's HP then is not stored: assume full
                found.setdefault((option.move.casefold(), option.target), []).append((check.turn, ranged))
    return found


def _sentences_with_turns(answer: str, species: list[str]) -> list[tuple[str, int | None]]:
    """Each sentence with the one turn it is about: its own, or the previous sentence's of the same line or bullet."""
    found: list[tuple[str, int | None]] = []
    for line in answer.splitlines():
        turn: int | None = None
        for sentence in sentences(line, species):
            named = {number for _, _, group in turn_groups(sentence) for number in group}
            turn = next(iter(named)) if len(named) == 1 else (None if named else turn)
            found.append((sentence, turn))
    return found


def _supported(claim: re.Match[str], texts: list[str]) -> bool:
    wanted = 1 if claim.group("o") else int(claim.group("n"))
    for text in texts:
        computed = _KO_TEXT.search(text)
        if computed is None:
            continue
        if _hits(computed.group("n")) <= wanted and (computed.group("guaranteed") or not claim.group("guaranteed")):
            return True
    return False


def ko_claim_issues(answer: str, game_state: GameState, checks: list[TurnCheck]) -> list[str]:
    """A KO claim ("guaranteed OHKO", "2HKO") about a named move and target that no engine text for that pair supports."""
    owners = owners_by_species(game_state)
    computed = _computed(checks)
    if not owners or not computed:
        return []
    base = {forme: species for (_, forme), species in forme_bases(game_state).items()}
    # Every move of the game, not only computed ones: a claim about an uncomputed move must not fall back to an earlier one.
    events = game_state.outcome.events if game_state.outcome else []
    known = ({move for move, _ in computed} | {event.move.casefold() for event in events if event.move}
             | {move.casefold() for side in game_state.sides for mon in side.team for move in mon.moves})
    move_name = re.compile(rf"(?<![\w-])(?:{alternation(sorted(known))})(?![\w-])", re.I)
    pokemon = re.compile(rf"(?<![\w-])(?:{alternation(list(owners))})(?![\w-])", re.I)
    issues: list[str] = []
    for sentence, turn in _sentences_with_turns(answer, list(owners)):
        for claim in _KO_CLAIM.finditer(sentence):
            clause = clause_around(sentence, claim.start(), claim.end())
            if _CHANCE.search(clause) or (not claim.group("guaranteed") and _HEDGE.search(clause)):
                continue  # "a 31% chance to OHKO" or "risked a potential OHKO" is not a promise the engine can refute
            # The claim is about the last move named before it and the Pokemon named closest before the claim.
            before = sentence[:claim.start()]
            named = list(move_name.finditer(before))
            if not named:
                continue
            after_move = list(pokemon.finditer(before, named[-1].end()))
            target = after_move[-1] if after_move else None
            if target is None:  # "its vulnerability to Basculegion's Wave Crash": the possessive is the attacker
                earlier = [found for found in pokemon.finditer(before, 0, named[-1].start())
                           if not re.match(r"[*_`]*['’]s\b", before[found.end():])]
                target = earlier[-1] if earlier else None
            if target is None:
                continue
            move, mon = named[-1].group(0).casefold(), canonical(target.group(0), owners)
            pairs = computed.get((move, mon)) or computed.get((move, base.get(mon, mon))) or []
            texts = [text for when, text in pairs if turn is None or when == turn]
            if not texts or _supported(claim, texts):
                continue
            where = f" on turn {turn}" if turn is not None else ""
            shown = "; ".join(dict.fromkeys(texts))
            issues.append(f'"{claim.group(0)}" ({move.title()} into {mon}{where}): the engine computed only "{shown}" for '
                          f"that move and target; do not claim a stronger KO.")
    return list(dict.fromkeys(issues))


def _team_names(game_state: GameState) -> dict[str, frozenset[str]]:
    """Every Pokemon on both team sheets (advice may name one that never entered the game) -> whose team has it."""
    names: dict[str, set[str]] = {}
    for side in game_state.sides:
        for mon in side.team:
            for name in [mon.species, *mon.battle_formes]:
                names.setdefault(name, set()).add(side.player)
    return {name: frozenset(players) for name, players in names.items()}


def _players_by_label(game_state: GameState) -> dict[str, str]:
    return {(side.player_name or side.player).casefold(): side.player for side in game_state.sides}


def _meant(named: str | None, mon: str, owners: dict[str, frozenset[str]], who: dict[str, str]) -> frozenset[str]:
    """The players whose ``mon`` the text can mean: the named one if they have it, else everyone who does."""
    players = owners.get(mon, frozenset())
    return (players & {who[named.casefold()]} if named else players) or players


def switch_advice_issues(answer: str, game_state: GameState, checks: list[TurnCheck]) -> list[str]:
    """Advice to switch into a Pokemon that is not one of the engine's switch options (on the named turn, if any)."""
    owners = _team_names(game_state)
    if not owners:
        return []
    listed = [(check.turn, check.actor, option.switch_to, check.actor_player) for check in checks
              for option in check.decision_options if option.kind == DecisionKind.SWITCH]
    events = game_state.outcome.events if game_state.outcome else []
    happened = {(event.turn, event.actor, event.actor_player) for event in events if event.kind == "switch"}
    species = alternation(list(owners))
    who = _players_by_label(game_state)
    labels = alternation(list(who))

    def owner(group: str) -> str:
        return rf"(?:{MARK}(?P<{group}>{labels}){MARK}(?:'s|’s){MARK}\s+)?"

    # "Ana should have considered switching to X": the advised player, when the sentence says who it is
    advised = re.compile(rf"(?<![\w-])({labels}){MARK}\s+(?:should|could|would|might|needs?\s+to|ought\s+to)\b[^,;:.]{{0,40}}$", re.I)
    advice = re.compile(
        rf"\b(?P<verb>switch\w*)\s+(?:out\s+)?{owner('who_out')}{MARK}(?P<out>{species}){MARK}\s+(?:out\s+)?(?:to|into|for|with)\s+"
        rf"{owner('who')}{MARK}(?P<into>{species})(?![\w-])"
        rf"|\b(?P<verb2>switch\w*|bring\w*)\s+(?:in(?:to)?|to)\s+{owner('who2')}"
        rf"{MARK}(?P<only>{species})(?![\w-])", re.I)
    issues: list[str] = []
    for sentence in sentences(answer, list(owners)):
        turns = {turn for _, _, group in turn_groups(sentence) for turn in group}
        for match in advice.finditer(sentence):
            verb = (match.group("verb") or match.group("verb2")).casefold()
            narrated = verb in {"switched", "brought"} and not re.search(rf"\bhave\s+{verb}", sentence, re.I)
            if narrated or not _ADVICE.search(sentence):
                continue  # a switch that happened is narration, not advice
            into = canonical(match.group("into") or match.group("only"), owners)
            out = canonical(match.group("out"), owners) if match.group("out") else None
            subject = advised.search(sentence[:match.start()])
            named = (match.group("who") or match.group("who2") or match.group("who_out")
                     or (subject.group(1) if subject else None))
            players = _meant(named, into, owners, who)
            fits = [entry for entry in listed if entry[2] == into and entry[3] in players
                    and (out is None or entry[1] == out) and (len(turns) != 1 or entry[0] in turns)]
            # "Turn 6: switching to Incineroar ..." reviews a switch the log shows on that turn: narration, not advice
            if fits or (len(turns) == 1 and any((turn, into, player) in happened for turn in turns for player in players)):
                continue
            where = f" on turn {next(iter(turns))}" if len(turns) == 1 else ""
            source = f" from {out}" if out else ""
            issues.append(f'"{match.group(0)}": the engine lists no safe switch{source} into {into}{where} (a listed switch '
                          "keeps more than half its HP against both opponents). Recommend only switches in decision_options.")
    return list(dict.fromkeys(issues))


# Who the advice is NOT about: an attacker ("from Dragalge"), a switch-in, a suggested lead.
# "switching X for either Y or Z", "brought in a more offensive pivot like Z": Z is a suggested switch-in (ADR-117).
_NOT_THE_SUBJECT = re.compile(r"(?:\b(?:from|by|of)\s+(?:\S+\s+)?|\b(?:switch\w*|swap\w*|bring\w*|brought|go(?:ing)?)\s+"
                              r"(?:\S+\s+){0,3}?(?:to|into|for|in|with)\s+(?:[^\s,;]+\s+){0,5}?"
                              r"|\b(?:pivot|switch-in|switch\s+in)s?\s+(?:like|such\s+as)\s+"
                              r"|\blead\w*\s+(?:with\s+)?(?:\S+\s+(?:and|&)\s+)?(?:\S+\s+)?|\bwith\s+)$", re.I)
# "save Hippowdon for later turns", "keep it in the back": about the turns to come, not the field on that turn (ADR-117)
_LATER = re.compile(r"\b(?:for|until)\s+(?:the\s+)?(?:later|late|end)\b|\blater\s+(?:turns?|in\s+the\s+game)\b"
                    r"|\bin\s+the\s+back\b", re.I)
_ADVISED_PROTECT = re.compile(r"\b(?:could|should|would|might|ought\s+to)\s+(?:have\s+)?(?:\w+\s+){0,2}?(?:used\s+|use\s+)?"
                              r"(?:protect|detect)\b|\b(?:protect|detect)\s+(?:\w+\s+){0,3}?(?:should|could|would)\b", re.I)
_NARRATED_PROTECT = re.compile(r"(?<!have\s)\b(?:used|uses|using|chose|clicked)\s+[*_`]*(?:protect|detect)\b", re.I)
# "Protect could have saved X": the Pokemon comes after the advice (ADR-089, 3.7)
_PROTECT_WOULD_SAVE = re.compile(r"\b(?:protect|detect)[*_`]*\s+(?:on\s+turn\s+\d+\s+)?(?:could|should|would|might)\s+(?:have\s+)?"
                                 r"(?:sav|protect|kept|keep|shield|spar|preserv)\w*\s+$", re.I)
# "should have used Protect on X": X is the one that Protects (ADR-096)
_PROTECT_ON = re.compile(r"\b(?:could|should|would|might|ought\s+to|consider\w*|better)\b[^.;]{0,40}?\b(?:use|used|using)\s+"
                         r"[*_`]*(?:protect|detect)[*_`]*\s+(?:on|with)\s+[*_`]*$", re.I)
_INSTEAD_OF = re.compile(r"\b(?:instead\s+of|rather\s+than|not)\s+(?:\w+\s+)?[*_`]*$", re.I)
_ADVISED_TARGET = re.compile(r"\b(?:could|should|would|might|consider\w*|better)\b[^.;]{0,30}\b(?:target\w*|attack\w*|"
                             r"against|into|at|on)\s+(?:\S+\s+)?$", re.I)


def _turn_facts(game_state: GameState) -> tuple[dict[int, set[tuple[str, str]]], dict[int, set[tuple[str, str]]]]:
    """turn -> (player, base species) on the field at some point of it, and turn -> those behind their own Protect."""
    present: dict[int, set[tuple[str, str]]] = {}
    slots: dict[tuple[str, str], tuple[str, str]] = {}
    bases = forme_bases(game_state)

    def key(player: str, name: str) -> tuple[str, str]:
        return player, bases.get((player, name), name)

    outcome = game_state.outcome
    for event in outcome.events if outcome else []:
        if event.kind == "switch":
            place = (event.actor_player, event.slot)
            incoming = key(event.actor_player, event.actor)
            # the Pokemon switched out was still on the field when the turn's choices were made
            present.setdefault(event.turn, set()).update({incoming, slots.get(place, incoming)})
            slots[place] = incoming
        if event.kind != "move":
            continue
        present.setdefault(event.turn, set()).add(key(event.actor_player, event.actor))
        if event.state is not None:
            present[event.turn] |= {key(player, name) for player, names in event.state.active.items() for name in names}
    shielded = {turn: {key(*mon) for mon in guarded}
                for turn, guarded in protected_by_turn(outcome.events if outcome else []).items()}
    return present, shielded


def _sentences_with_line(answer: str, species: list[str]) -> list[tuple[str, str]]:
    """Each sentence with the text before it on the same line or bullet."""
    found: list[tuple[str, str]] = []
    for line in answer.splitlines():
        earlier = ""
        for sentence in sentences(line, species):
            found.append((sentence, earlier))
            earlier += sentence + " "
    return found


def presence_issues(answer: str, game_state: GameState) -> list[str]:
    """Advice about turn N for a Pokemon that could not follow it then: not on the field, told to Protect when it did
    Protect, or told to attack a target that was behind Protect. Only a sentence that names its own turn is read, and a
    switch-in or lead suggestion is never a presence claim (a bench Pokemon is off the field by definition). A species
    on both teams with no owner written is flagged only when the fact holds for both copies; Protect advice without an
    owner is read for the one player named earlier on its line, if any."""
    owners = _team_names(game_state)
    if not owners or game_state.outcome is None:
        return []
    bases = forme_bases(game_state)
    present, shielded = _turn_facts(game_state)
    who = _players_by_label(game_state)
    label = re.compile(rf"(?<![\w-])(?:{alternation(list(who))})(?![\w-])", re.I)
    owner = re.compile(rf"(?<![\w-])({alternation(list(who))}){MARK}(?:'s|’s){MARK}\s+$", re.I)
    pokemon = re.compile(rf"(?<![\w-]){MARK}(?P<mon>{alternation(list(owners))})(?![\w-])", re.I)
    issues: list[str] = []
    for sentence, earlier in _sentences_with_line(answer, list(owners)):
        turns = {turn for _, _, group in turn_groups(sentence) for turn in group}
        if len(turns) != 1 or not _ADVICE.search(sentence):
            continue
        (turn,) = turns
        if turn not in present:
            continue
        for match in pokemon.finditer(sentence):
            clause = clause_around(sentence, match.start(), match.end())
            mon = canonical(match.group("mon"), owners)
            before = sentence[max(0, match.start() - 60):match.start()].lower()
            if (re.match(r"[*_`]*['’]s\b", sentence[match.end():match.end() + 4]) or _NOT_THE_SUBJECT.search(before)
                    or _LATER.search(clause)):
                continue
            left = sentence[:match.start()]
            named = owner.search(left)
            copies = {(player, bases.get((player, mon), mon))
                      for player in _meant(named.group(1) if named else None, mon, owners, who)}
            on_field = copies & present[turn]
            if not on_field:
                if _ADVICE.search(clause):
                    issues.append(f'"{clause.strip()}" (turn {turn}): {mon} was not on the field on turn {turn}, '
                                  "so advice for that turn cannot involve it.")
                continue
            behind = shielded.get(turn, set())
            context = {who[found.group(0).casefold()] for found in label.finditer(earlier + left)}
            told = on_field  # whose Protect is advised; the line's player says nothing about an attack's target
            if named is None and len(context) == 1:
                told = {copy for copy in on_field if copy[0] in context} or on_field
            # The Pokemon is the subject ("X could have used Protect") or the one saved ("Protect could have saved X");
            # a narrated Protect is not advice.
            own = clause[max(0, clause.find(match.group(0))):]
            saved = _PROTECT_WOULD_SAVE.search(left[:named.start()] if named else left)
            protect_on = _PROTECT_ON.search(left[:named.start()] if named else left)
            if protect_on and re.search(r"\b(?:instead\s+of|rather\s+than)\b", protect_on.group(0), re.I):
                protect_on = None
            if told <= behind and (protect_on or (saved and not _INSTEAD_OF.search(left[:saved.start()])) or (
                    _ADVISED_PROTECT.search(own) and not _NARRATED_PROTECT.search(clause)
                    and not re.search(r"\binstead\s+of\b", clause, re.I))):
                issues.append(f'"{clause.strip()}" (turn {turn}): {mon} did use Protect on turn {turn}.')
            elif on_field <= behind and _ADVISED_TARGET.search(before) and not re.search(
                    r"\b(?:protect|detect)[*_`]*\s+(?:on|against|from)\s+(?:\S+\s+)?$", before):
                issues.append(f'"{clause.strip()}" (turn {turn}): {mon} was behind Protect on turn {turn}, so an attack '
                              "into it would have done nothing.")
    return list(dict.fromkeys(issues))
