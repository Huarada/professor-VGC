"""Build the facts and reasons a BO1 review may print (ADR-097).

A fact is something the log shows or the engine computed. An alternative becomes advice only when a rule can say why it
was better and nothing known makes it unplayable or visible only in hindsight. When in doubt, it is left out.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Sequence

from src.domain.models import (
    AllySynergy,
    BattleEvent,
    DecisionKind,
    DecisionOption,
    GameState,
    OptimalMoveOption,
    ProtectRead,
    TurnCheck,
    TurnDamageCheck,
    TurningPoint,
    WastedAction,
)
from src.domain.names import to_id
from src.domain.review_facts import WHOLE_GAME, FactSection, ReviewCatalog, ReviewFact
from src.services.battle_context import forme_bases
from src.services.battle_moment import SIDE_GUARDS, STALLING
from src.services.side_labels import player_meant, side_names
from src.services.turning_point import asks_turning_point

_BIG_HIT_PERCENT = 40.0
_ROLL_TOLERANCE = 1.0  # Showdown shows whole percents
_SPEED_REASONS = {
    "Tailwind": "The log shows the turns it was up. Tailwind doubles the Speed of that side's Pokemon.",
    "Trick Room": "The log shows the turns it was up. Under Trick Room, slower Pokemon move first within the same priority.",
}
_ROOM_ENDED = "Using Trick Room while it is up ends it, so the usual speed order came back."
WORTH_SAVING = 25.0  # below this HP, avoiding one knockout gains a turn and rarely the Pokemon (ADR-148)
_SURE_KO = "guaranteed OHKO"  # exactly: "... after sandstorm damage" needs more than the hit

# Moves that need a condition the log does not prove (first turn out, the target's choice, a charge turn...).
CONDITIONAL_MOVES = frozenset(map(to_id, (
    "Fake Out", "First Impression", "Sucker Punch", "Thunderclap", "Upper Hand", "Last Resort", "Focus Punch", "Belch",
    "Dream Eater", "Steel Roller", "Poltergeist", "Future Sight", "Doom Desire", "Solar Beam", "Solar Blade", "Meteor Beam",
    "Electro Shot", "Sky Attack", "Skull Bash", "Razor Wind", "Geomancy", "Fly", "Dig", "Dive", "Bounce", "Phantom Force",
    "Shadow Force", "Sky Drop", "Counter", "Mirror Coat", "Metal Burst", "Comeuppance", "Explosion", "Self-Destruct",
    "Misty Explosion", "Final Gambit", "Gigaton Hammer", "Blood Moon", "Spit Up", "Natural Gift", "Fling")))
_LOCKING = frozenset(map(to_id, ("Outrage", "Petal Dance", "Thrash", "Raging Fury", "Rollout", "Ice Ball", "Uproar")))
_RESTRICTING = frozenset(map(to_id, (
    "Encore", "Disable", "Taunt", "Torment", "Imprison", "Throat Chop", "Heal Block", "Psychic Noise")))
_RESTRICTION_TURNS = 4
# Another priority would change who acts first, so the board the engine used would no longer apply.
_EARLY = frozenset(map(to_id, (
    "Accelerock", "Aqua Jet", "Bullet Punch", "Extreme Speed", "Fake Out", "Feint", "First Impression", "Grassy Glide",
    "Ice Shard", "Jet Punch", "Mach Punch", "Quick Attack", "Shadow Sneak", "Sucker Punch", "Thunderclap", "Upper Hand",
    "Vacuum Wave", "Water Shuriken")))
_LATE = frozenset(map(to_id, (
    "Avalanche", "Beak Blast", "Circle Throw", "Dragon Tail", "Focus Punch", "Revenge", "Roar", "Shell Trap", "Teleport",
    "Trick Room", "Vital Throw", "Whirlwind")))
_INACCURATE = frozenset(map(to_id, (  # below 80% accuracy without the right weather
    "Blizzard", "Dragon Rush", "Dynamic Punch", "Fissure", "Focus Blast", "Guillotine", "Horn Drill", "Hurricane",
    "Inferno", "Iron Tail", "Magma Storm", "Mega Kick", "Sheer Cold", "Thunder", "Zap Cannon")))
INACCURATE_MOVES = _INACCURATE
LOCKING_MOVES = _LOCKING
PRIORITY_MOVES = _EARLY
UNRELIABLE_MOVES = CONDITIONAL_MOVES | _LOCKING | _EARLY | _LATE | _INACCURATE
"""Moves whose damage or turn order depends on more than the two Pokemon."""
_HITS_PARTNER = frozenset(map(to_id, (
    "Boomburst", "Brutal Swing", "Bulldoze", "Discharge", "Earthquake", "Lava Plume", "Magnitude", "Mind Blown",
    "Parabolic Charge", "Petal Blizzard", "Searing Shot", "Sludge Wave", "Surf", "Synchronoise")))
_REDIRECTION = frozenset(map(to_id, ("Follow Me", "Rage Powder", "Spotlight")))
BYPASS_PROTECT = frozenset(map(to_id, ("Feint", "Phantom Force", "Shadow Force", "Hyperspace Hole", "Hyperspace Fury")))
_TRAPPING_MOVES = frozenset(map(to_id, (
    "Mean Look", "Block", "Spider Web", "Fairy Lock", "Whirlpool", "Infestation", "Fire Spin", "Sand Tomb", "Magma Storm",
    "Bind", "Wrap", "Clamp", "Snap Trap", "Thunder Cage", "Jaw Lock", "Anchor Shot", "Spirit Shackle", "Octolock",
    "Thousand Waves", "No Retreat", "Ingrain")))
_TRAPPING_ABILITIES = frozenset(map(to_id, ("Shadow Tag", "Arena Trap", "Magnet Pull")))
_TRAPPING_FORMES = frozenset({"gengarmega"})

HINDSIGHT = "so this is clear only in hindsight"
"""Ends the reason of advice against a move the opponent had not shown yet (ADR-155)."""
NOT_EVALUATED = "Not evaluated for this turn"
"""Starts the effect of advice the app cannot judge on its own turn (ADR-136)."""

_REVIEWS_GAME = re.compile(
    r"\bcoach|\bdecision|\bmistake|\bmisplay|\bplayed?\b|\bshould\b.{0,40}\bhave\b|\bjogada|\berro|\btreina", re.I)
_BEYOND_GAME = re.compile(
    r"\bwhat if\b|\bhypothetical|\be se\b|\b(?:items?|nature|evs?|ivs?|spreads?|movesets?|teammates?|usage|meta|metagame|"
    r"tiers?|builds?|natureza|equipe)\b|\bsets?\b(?!\s+up)|\b(?:team (?:building|changes?)|improve (?:my|the|this) team)\b"
    r"|^\s*(?:does|do|can|will|would)\b.*\b(?:beat|survive|live|outspeed|outspeeds|[1-4o]hko|ko)\b", re.I)
# Present-tense and "would" questions about the rules, a pair of Pokemon or future games (ADR-143).
_GENERAL = re.compile(
    r"^\s*how (?:much|many)\b.*\b(?:does|would|could|can|will)\b.*\b(?:do|deal|take)\b"
    r"|^\s*(?:is|are|who is|which (?:one )?is)\b.*\b(?:faster|slower)\b|^\s*what (?:does|do)\b.*\b(?:do|mean)\W*$|\bgood partners?\b"
    r"|^\s*(?:is|are)\b.*\b(?:good|bad|viable|worth|strong|weak|legal|banned)\b"
    r"|^\s*how (?:to|(?:do|can|should|would) (?:i|you|we|my team)(?! have\b))\b.*\b(?:beat|counter|handle|stop|play (?:against|around)|deal with)\b"
    r"|^\s*should\b(?!.*\bhave\b).*\b(?:run|use|hold|carry)\b"
    r"|^\s*(?:how|when) (?:do|does|should|can|to)\b(?!.*\b(?:improve|better|avoid|this|that|differently|win|lose)\b)(?!.*\bhave\b)"
    r"|^\s*(?:do|does|can|will)\b.*\b(?:work|affect|activate|trigger|stack|bypass|ignore|block)\b"
    r"|\b(?:on|for|in) an? team\b|\busually (?:built|run|played)\b"
    r"|^\s*how (?:do|does)\b.*\bwork\W*$|^\s*how common\b|\bin (?:this|the) (?:format|regulation)\b"
    r"|^\s*what(?:['’]s| is| are) (?!(?:my|the|your|their|this|that|wrong|going|happening|good|best)\b)[\w'-]+(?: [\w'-]+)?\W*$"
    r"|^\s*explain (?!(?:the|this|that|my|why|how|what|turn|it|me|more|to|your|their|our|in|a|an)\b)[\w'-]+(?: [\w'-]+)?\W*$"
    r"|\b(?:rate|fix|check|analy[sz]e) (?:my|this|the) team\W*$|\bteam weak (?:to|against)\b", re.I)
# Naming a moment of the battle keeps any of those a review: "Is Protect good on turn 3?" asks about the play.
_IN_GAME = re.compile(r"\bturn \d|\b(?:this|that|the|my|last) (?:game|match|battle|turn|play|lead|leads)\b|\bhere\b", re.I)
# Changing the team itself is team building, not a review of the plays (ADR-132); code answers it (ADR-133).
_TEAM_CHANGE = re.compile(
    r"\b(?:replace|swap(?:ped)? out|substitut\w*|beforehand|before the (?:game|match)|trocar no time|mudar o time)\b"
    r"|\b(?:which|what) pok[eé]mon\b.{0,60}\b(?:change|replace|swap|bring)\b|\bbring\b.{0,40}\binstead\b|\bchange\b.{0,20}\b(?:in|on|about|to) (?:my|the|this|their) team\b"
    r"|\b(?:drop|cut|remove|take off|bench)\b.{0,30}\bteam\b|\bweakest (?:link|member)\b|\bteam member\b.*\b(?:weakest|worst)\b|\breplacements?\b|\bfits? better\b.*\bteam\b|\bbetter fit\b", re.I)
# Planning a later game or getting better in general, although the words "play" and "should" also name a review (ADR-146).
_LATER = re.compile(
    r"\bmatchup\b.*\bnext time\b|\bnext time\b.*\bmatchup\b|\bget better at\b|\bpractice\b|\bpairs? (?:up )?(?:well |best )?with\b|\bgo(?:es)? (?:well|best) with\b|\b(?:good|best|strong) (?:[\w-]+ ){0,2}teams?\b(?!.*\bgame\b)|\bwhat (?:are|is) (?:my|the|their) win conditions?\b"
    r"|\bhow (?:do|should|can|would|to) (?:(?:i|you|we) )?play (?:against|around|into)\b", re.I)
# A present-tense question is about the recorded game only when a word ties it to that game; else every rules question
# the patterns above do not know would get a review (ADR-147).
_PRESENT = re.compile(r"^\W*(?:(?:so|and|ok|but)[, ]+)?(?:what|which|who|how|why|when|where|is|are|does|do|can|should|would|compare|describe)(?:['’]s|\b)", re.I)
_TIED_TO_GAME = re.compile(
    r"\b(?:i|my|me|mine|we|our|us|he|she|his|her|they|their|them|opponent\w*|enem\w+|rival\w*|(?:both|each|either|which) players?|(?:did|was|were|had|have|has)(?:n['’]t)?|been|happened|won|lost|went|"
    r"(?<!a )(?<!vgc )(?<!every )(?<!each )(?:game|match|battle)|replay|turns?|here|this|that|mistakes?|misplays?|decisive|turning point|moments?|(?:best|worst|better|key) plays?)\b"
    r"|^\W*(?:who|what|which pok[eé]mon)(?: mega)? (?:\w+ed|got|made|took|gave|hit|led|set|used)\b|\b(?:made (?:a|the|any) difference|mattered)\b|\bthe (?:leads?|score|result|winner|loser|outcome|weather|terrain|luck|knockouts?|kos?|back|bench|mvp|plays?|summary)\b", re.I)
# What ties a question that names a Pokemon to the recorded game. "I", "my" or "that" alone do not (ADR-164).
_STRONG_TIE = re.compile(
    r"\b(?:did|was|were|had|been|happened|won|lost|loss|went|made|threw|gave|felt|got|took|(?:could|would|should|must|might)(?:n['’]t)? (?:\w+ )?have|"
    r"(?<!most )(?<!is )(?<!are )used(?! to)|(?!(?:need|speed|based|used|supposed)\b)[a-z]{2,}ed|(?<!a )(?<!vgc )(?<!every )(?<!each )(?:game|match|battle)|replay|turns?|here|"
    r"decisive|moments?|summary|review|(?:my|our|his|her|their|the|best|worst|better|key) (?:plays?|leads?|decisions?|choices?)|the (?:winner|loser|weather|terrain|bench|mvp))\b", re.I)
_FUTURE_PLAN = re.compile(r"^\W*should (?:i|we)\b(?! (?:have|'ve)\b).*\b(?:if|when(?:ever)?) (?:they|the opponent|my opponent|he|she)\b", re.I)
_HABIT = re.compile(r"\b(?:keep|always|constantly) (?:repeating|making|doing)\b", re.I)
_WAS_BROUGHT = re.compile(r"\bdid\b(?!.*\binstead\b).*\bbring\b", re.I)
_BOTH_PLAYERS = re.compile(r"\bboth\b|\beach player\b|\bambos\b|\bcada jogador", re.I)
_ASKS_LEADS = re.compile(r"\bleads?\b|\bleading\b|\bled\b|\babertura", re.I)


def reviews_this_game(question: str, players: Iterable[str] = (), *, names_pokemon: bool = False) -> bool:
    """False only for a question clearly about something else: a hypothetical, a matchup, sets, the rules or the metagame.

    Naming one of the game's ``players`` ties the question to it, as "I" does (ADR-159). A question that ``names_pokemon``
    needs a stronger tie than "I" (ADR-164)."""
    if _LATER.search(question) and not re.search(r"\bturn \d|\bcoach|\bthis game\b", question, re.I):
        return bool(_HABIT.search(question))
    if asks_future_plan(question):
        return False
    if asks_turning_point(question) or _REVIEWS_GAME.search(question):
        return True
    general = _GENERAL.search(question) and not _IN_GAME.search(question)
    untied = not _STRONG_TIE.search(question) if names_pokemon else _PRESENT.search(question) and not _TIED_TO_GAME.search(question)
    if len(question.split()) > 2 and untied and not any(
            re.search(rf"(?<!\w){re.escape(player)}(?!\w)", question, re.I) for player in players):
        return False
    return not (general or _BEYOND_GAME.search(question) or asks_team_change(question))


def asks_future_plan(question: str) -> bool:
    """What to do against something the opponent may do: a plan, not a play of the recorded game (ADR-152)."""
    return bool(_FUTURE_PLAN.search(question)) and not _IN_GAME.search(question)


def asks_team_change(question: str) -> bool:
    """A question about which Pokemon to put on the team instead (ADR-133)."""
    return bool(_TEAM_CHANGE.search(question)) and not _WAS_BROUGHT.search(question)


def has_recorded_battle(game_state: GameState) -> bool:
    """False for a team without a log: there is no game to review."""
    return game_state.outcome is not None and bool(game_state.outcome.events) and len(game_state.sides) == 2


def game_result(game_state: GameState) -> str:
    """Who won, how it ended, the Pokemon each side lost and the number of turns, for a recorded battle."""
    return _Game(game_state).result()


def build_review_catalog(
    question: str, game_state: GameState, checks: Sequence[TurnCheck], *, turning_point: TurningPoint | None,
    wasted: Sequence[WastedAction], synergies: Sequence[AllySynergy], reads: Sequence[ProtectRead],
) -> ReviewCatalog:
    """The facts for this question about a recorded battle (see ``has_recorded_battle``)."""
    outcome = game_state.outcome
    moves = [(index, event) for index, event in enumerate(outcome.events) if event.kind == "move" and event.move] if outcome else []
    game = _Game(game_state)
    decider = turning_point if asks_turning_point(question) else None
    advised = _advised_players(question, game)
    plays = [play for (_, event), check in zip(moves, checks, strict=True) if (play := game.play(event, check))]
    changes: list[tuple[int, ReviewFact]] = []
    for (index, event), check in zip(moves, checks, strict=True):
        if event.actor_player in advised:
            changes += game.changes(index, event, check)
    plays.sort(key=lambda entry: (-entry[0], entry[1].turn))
    changes = _first_of_each(sorted(changes, key=lambda entry: (-entry[0], entry[1].turn)))
    facts = [fact for _, fact in plays]
    facts += [game.protect_read(read) for read in reads]
    facts += [game.synergy(synergy) for synergy in synergies]
    facts += game.speed_control()
    facts += game.lost_actions(wasted)
    facts += [fact for _, fact in changes]
    facts += [threat for player in advised if (threat := game.main_threat(player)) is not None]
    unique = {(fact.section, fact.player, fact.turn, fact.text): fact for fact in facts}.values()
    prefixes = {"key_plays": "P", "lost_actions": "L", "changes": "C"}
    numbered, counts = [], dict.fromkeys(prefixes, 0)
    for fact in unique:
        counts[fact.section] += 1
        numbered.append(fact.model_copy(update={"id": f"{prefixes[fact.section]}{counts[fact.section]}"}))
    return ReviewCatalog(
        result=game.result(),
        turning_point=game.turning_point(decider) if decider else "",
        turning_turn=decider.turn if decider else 0,
        advised=tuple(game.names[player] for player in advised),
        facts=tuple(numbered),
        lead_note=game.lead_note(any(fact.text.startswith("Lead option") for fact in numbered))
        if _ASKS_LEADS.search(question) else "",
    )


def advised_players(question: str, game_state: GameState) -> tuple[str, ...]:
    """The players a recorded battle's review advises for this question."""
    return _advised_players(question, _Game(game_state))


def _first_of_each(changes: Sequence[tuple[int, ReviewFact]]) -> list[tuple[int, ReviewFact]]:
    """Drop repeats of the same advice on later turns, whatever move it would have replaced."""
    return list({(fact.player, re.sub(r"^Instead of [^,]+, ", "", fact.text)): (priority, fact) for priority, fact in reversed(changes)}.values())[::-1]


def _advised_players(question: str, game: "_Game") -> tuple[str, ...]:
    """The players named in the question; else both if it says so; else the one the user is; else the loser, or both if
    nobody lost."""
    named = tuple(player for player, name in game.names.items()
                  if re.search(rf"(?<!\w){re.escape(name)}(?!\w)", question, re.I))
    if named:
        return named
    loser = tuple(player for player in game.names if game.outcome.winner_player and player != game.outcome.winner_player)
    if _BOTH_PLAYERS.search(question):
        return tuple(game.names)
    return (player,) if (player := player_meant(question, game.state)) else loser or tuple(game.names)


class _Game:
    """One recorded game: names, identities and what each turn already shows."""

    def __init__(self, state: GameState) -> None:
        assert state.outcome is not None
        self.state = state
        self.outcome = state.outcome
        self.names = side_names(state)
        self._bases = forme_bases(state)
        self._fainted = {(ko.turn, *self._key(ko.player, ko.fainted)) for ko in state.outcome.kos}
        self._leads = {player: {event.actor for event in state.outcome.events
                                if event.turn == 0 and event.kind == "switch" and event.actor_player == player}
                       for player in self.names}

    def _key(self, player: str, species: str) -> tuple[str, str]:
        return player, self._bases.get((player, species), species)

    def _label(self, player: str, species: str) -> str:
        return f"{self.names.get(player, player)}'s {species}"

    @staticmethod
    def _fact(section: FactSection, player: str, turn: int, text: str, reason: str, effect: str = "") -> ReviewFact:
        return ReviewFact(id="", section=section, player=player, turn=turn, text=text, reason=reason, effect=effect)

    # -- what happened -------------------------------------------------------- #

    def _losses(self, turn: int | None = None) -> str:
        counts = {player: sum(ko.player == player and (turn is None or ko.turn <= turn) for ko in self.outcome.kos)
                  for player in self.names}
        return " and ".join(f"{self.names[player]} had lost {count}" for player, count in counts.items())

    def result(self) -> str:
        winner = self.outcome.winner_name
        ending = f"{winner} won." if winner else "The log does not show a winner."
        if self.outcome.forfeited_name:
            ending = f"{self.outcome.forfeited_name} forfeited. {ending}"
        loser = next((p for p in self.names if self.outcome.winner_player and p != self.outcome.winner_player), None)
        fainted = sum(ko.player == loser for ko in self.outcome.kos)
        if loser and not self.outcome.forfeited_name and fainted < self._brought(loser):
            ending += f" The game ended before all of {self.names[loser]}'s Pokemon had fainted."
        return f"{ending} At the end, {self._losses()} Pokemon. The game lasted {self.outcome.turns} turns."

    def turning_point(self, point: TurningPoint) -> str:
        last = " The game was still open going into its last turn." if point.turn == self.outcome.turns else ""
        return (f"**Turn {point.turn}.** {point.summary}{last} This compares the HP and Pokemon left on each side. "
                "It does not prove why the game was won, and the play to review can be on another turn.")

    def play(self, event: BattleEvent, check: TurnCheck) -> tuple[float, ReviewFact] | None:
        """A move that knocked out an opponent or took a large share of its HP, with everything else it hit."""
        hits = [damage for damage in check.damage_checks if damage.target_player]
        against = [damage for damage in hits if damage.target_player != event.actor_player]
        kos = [damage for damage in against if damage.actual_result.startswith("fainted")]
        biggest = max((damage.actual_damage_percent or 0.0 for damage in against), default=0.0)
        if not kos and biggest < _BIG_HIT_PERCENT:
            return None
        told = [text for damage in hits if (text := self._hit_text(damage, event.actor_player))]
        text = f"{self._label(event.actor_player, event.actor)} used {event.move}: {'; '.join(told)}."
        if kos:  # what the fact does not already say: how sure the knockout was, and what it changed (ADR-132)
            named = len(kos) > 1
            reason = " ".join(filter(None, [*(self._ko_roll(damage, named) for damage in kos),
                                            *(self._critical(damage, event) for damage in kos),
                                            self._position(event.turn, event.actor_player)]))
        else:
            main = max(against, key=lambda damage: damage.actual_damage_percent or 0.0)
            reason = " ".join(filter(None, [self._hit_roll(main) or f"One action took {biggest:g}% of an opponent's HP.",
                                            self._critical(main, event)]))
        return 1000.0 * len(kos) + biggest, self._fact("key_plays", event.actor_player, event.turn, text, reason)

    def _critical(self, damage: TurnDamageCheck, event: BattleEvent) -> str:
        """The engine projects a normal hit, so a critical one explains damage above its range (ADR-147)."""
        needless = damage.actual_result.startswith("fainted") and damage.projected_min_percent >= (damage.target_hp_before_percent or 100.0)
        if f"{damage.target_player}:{damage.target}" not in event.critical_targets or not damage.projected_max_percent or needless:
            return ""
        return f"The hit on {self._label(damage.target_player, damage.target)} was critical, which the projection leaves out."

    @staticmethod
    def _ko_roll(damage: TurnDamageCheck, named: bool) -> str:
        """How sure the knockout was by the engine: every roll, some rolls, or more damage than projected."""
        low, high, hp = damage.projected_min_percent, damage.projected_max_percent, damage.target_hp_before_percent
        on = f" on {damage.target}" if named else ""
        if not high or hp is None:
            return f"The engine had no projection for the knockout{on}."
        stake = f"The engine projected {low:g}-{high:g}%{on} against {hp:g}% HP:"
        if low >= hp:
            return f"{stake} every roll knocks it out."
        if high >= hp:
            return f"{stake} only some rolls knock it out."
        return f"{stake} it took more damage than projected for the assumed sets."

    @staticmethod
    def _hit_roll(damage: TurnDamageCheck) -> str:
        """Whether a big hit matched the engine's range for the assumed sets."""
        low, high, dealt = damage.projected_min_percent, damage.projected_max_percent, damage.actual_damage_percent
        if not high or dealt is None:
            return ""
        verdict = ("more than projected for the assumed sets" if dealt > high + _ROLL_TOLERANCE
                   else "less than projected for the assumed sets" if dealt < low - _ROLL_TOLERANCE
                   else "within the projection")
        return f"The engine projected {low:g}-{high:g}% for {damage.target}: {dealt:g}% is {verdict}."

    def _brought(self, player: str) -> int:
        return next((len(side.brought()) + side.unseen() for side in self.state.sides if side.player == player), 0)

    def _position(self, turn: int, actor_player: str) -> str:
        """Only what the knockout changed: the lead, a tie, or the last Pokemon left. A count alone says nothing new."""
        opponent = next((player for player in self.names if player != actor_player), None)
        if opponent is None:
            return ""
        def lost(player: str, until: int) -> int:
            return sum(ko.player == player and ko.turn <= until for ko in self.outcome.kos)
        before = lost(opponent, turn - 1) - lost(actor_player, turn - 1)
        mine, theirs = lost(actor_player, turn), lost(opponent, turn)
        left = self._brought(opponent) - theirs
        if left == 1:
            return f"{self.names[opponent]} had one Pokemon left."
        if theirs > mine and before <= 0:
            return f"It put {self.names[actor_player]} ahead on knockouts, {theirs}-{mine}."
        if theirs == mine and before < 0:
            return f"It evened the knockouts at {theirs}-{mine}."
        return ""

    def _hit_text(self, damage: TurnDamageCheck, actor_player: str) -> str:
        target = self._label(damage.target_player, damage.target)
        if damage.target_player == actor_player:
            target += " (its own partner)"
        if damage.actual_result.startswith("fainted"):
            before = damage.target_hp_before_percent
            return f"{target} was knocked out" + (f" from {before:g}% HP" if before is not None else "")
        if damage.actual_damage_percent is not None and damage.actual_damage_percent > 0:
            return f"{target} lost {damage.actual_damage_percent:g}% HP"
        return f"{target} blocked it" if damage.actual_result.startswith("blocked") else ""

    def protect_read(self, read: ProtectRead) -> ReviewFact:
        blocker = self._label(read.blocker_player, read.blocker)
        text = f"{blocker} blocked {self._label(read.attacker_player, read.attacker)}'s {read.move}."
        stake = f"{read.value_denied.projected_min_percent:g}-{read.value_denied.projected_max_percent:g}%"
        if read.was_immediate_ko_threat:
            hp = read.value_denied.target_hp_before_percent
            had = f"{read.blocker} had {hp:g}% HP. " if hp is not None else ""  # a 45% hit only knocks out from low HP
            reason = (f"{had}The engine projected {stake} damage ({read.value_denied.projected_ko_text}), "
                      "so the block avoided a possible knockout that turn.")
        else:
            reason = (f"The engine projected {stake} damage and no one-hit KO."
                      if read.value_denied.projected_max_percent else "The log shows the block.")
            if read.misallocated and read.teammate_fainted:
                reason += f" Its teammate {read.teammate_fainted} fainted that turn."
        return self._fact("key_plays", read.blocker_player, read.turn, text, reason)

    def synergy(self, synergy: AllySynergy) -> ReviewFact:
        text = (f"{self._label(synergy.actor_player, synergy.actor)} used {synergy.move}; "
                f"its partner {synergy.ally}: {synergy.result}.")
        return self._fact("key_plays", synergy.actor_player, synergy.turn, text,
                          "The log shows how the move affected the partner, so this was not a lost action.")

    def speed_control(self) -> list[ReviewFact]:
        """Who set up Tailwind or Trick Room and the turns it was up, and who ended Trick Room (ADR-110).

        A window with no matching move in the log (set by something this code does not read) gets no fact."""
        field = self.state.field
        if field is None:
            return []
        used = {name: [event for event in self.outcome.events if event.kind == "move" and to_id(event.move) == to_id(name)]
                for name in _SPEED_REASONS}
        facts = []
        for player, windows in field.tailwind.items():
            for start, end in windows:
                setter = next((e for e in used["Tailwind"] if e.turn == start and e.actor_player == player), None)
                if setter is not None:
                    facts.append(self._setup(setter, start, end))
        rooms = used["Trick Room"]  # in log order; each window consumes its setter, then the move that ended it
        for start, end in field.trick_room:
            setter = next((event for event in rooms if event.turn == start), None)
            if setter is None:
                continue
            facts.append(self._setup(setter, start, end))
            rooms = rooms[rooms.index(setter) + 1:]
            ender = next((event for event in rooms if event.turn == end), None)
            if ender is not None:
                rooms = rooms[rooms.index(ender) + 1:]
                facts.append(self._fact("key_plays", ender.actor_player, end,
                                        f"{self._label(ender.actor_player, ender.actor)} ended Trick Room.", _ROOM_ENDED))
        return facts

    def _setup(self, event: BattleEvent, start: int, end: int) -> ReviewFact:
        move = "Tailwind" if to_id(event.move) == "tailwind" else "Trick Room"
        turns = f"turn {start}" if start == end else f"turns {start}-{end}"
        return self._fact("key_plays", event.actor_player, start,
                          f"{self._label(event.actor_player, event.actor)} set up {move} for {turns}.", _SPEED_REASONS[move])

    def lost_actions(self, wasted: Sequence[WastedAction]) -> list[ReviewFact]:
        """One fact per action and outcome, with every opponent it failed against."""
        groups: dict[tuple[int, str, str, str, str, str], list[WastedAction]] = {}
        for action in wasted:
            key = (action.turn, action.actor_player, action.actor, action.move, action.outcome, action.detail)
            groups.setdefault(key, []).append(action)
        facts = []
        for (turn, player, actor, move, outcome, detail), actions in groups.items():
            targets = " and ".join(self._label(a.target_player, a.target) for a in actions if a.target and a.target_player)
            reason = {
                "immune": "It had no effect because of an immunity.",
                "failed": "The move failed.",
                "missed": "The move missed. A miss is chance and does not make the choice wrong.",
                "blocked": f"It was {detail or 'blocked'}.",
            }[outcome]
            into = f" into {targets}" if targets else ""
            facts.append(self._fact("lost_actions", player, turn, f"{self._label(player, actor)} used {move}{into}.", reason))
        return facts

    # -- what could change ---------------------------------------------------- #

    def changes(self, index: int, event: BattleEvent, check: TurnCheck) -> list[tuple[int, ReviewFact]]:
        """Advice for one action, with its priority: lived through a KO (3), a sure KO (2), speed control (1)."""
        earlier = [e for e in self.outcome.events[:index] if e.turn == event.turn]
        if any(e.kind == "switch" and e.actor_player != event.actor_player for e in earlier):
            return []  # the opponent's switch was not known when the turn was chosen
        if any(hit.hp_after == 0.0 and hit.player != event.actor_player for hit in event.hits):
            return []  # changing this action would also give up its knockout
        found: list[tuple[int, ReviewFact]] = []
        better = None if self._restricted(index, event) else self._sure_ko(index, event, check, earlier)
        if better is not None:
            found.append((2, self._better_move(event, better)))
        options = [entry for option in check.decision_options
                   if (entry := self._option(index, event, check, option)) is not None]
        return found + sorted(options, key=lambda entry: -entry[0])[:1]  # one defensive option per action

    def _restricted(self, index: int, event: BattleEvent) -> bool:
        """The opponent may have limited this Pokemon's moves, or it was locked into one."""
        recent = [e for e in self.outcome.events[:index] if e.kind == "move" and event.turn - e.turn < _RESTRICTION_TURNS]
        limited = any(e.actor_player != event.actor_player and to_id(e.move) in _RESTRICTING for e in recent)
        return limited or to_id(event.move) in _LOCKING

    def _sure_ko(
        self, index: int, event: BattleEvent, check: TurnCheck, earlier: Sequence[BattleEvent],
    ) -> OptimalMoveOption | None:
        """A guaranteed one-hit KO, when the move used knocked out no opponent and was not a guaranteed KO itself."""
        rivals = [damage for damage in check.damage_checks if damage.target_player != event.actor_player]
        if any(damage.actual_result.startswith("fainted") or damage.projected_ko_text == _SURE_KO for damage in rivals):
            return None
        # A repeat of the move in the same turn (Instruct, Dancer) may have made the knockout (ADR-119).
        if any(e.kind == "move" and e.turn == event.turn and e.actor_player == event.actor_player and e.actor == event.actor
               and any(hit.player != event.actor_player and hit.hp_after == 0 for hit in e.hits)
               for e in self.outcome.events):
            return None
        rivals_act_later = any(e.kind == "move" and e.turn == event.turn and e.actor_player != event.actor_player
                               for e in self.outcome.events[index + 1:])
        if to_id(event.move) in _LATE or (rivals_act_later and (not check.damage_checks or to_id(event.move) in _EARLY)):
            return None  # a status move may have had priority (Prankster), so an attack could come later
        moved_earlier = any(e.kind == "move" for e in earlier)
        has_partner = event.state is None or len(event.state.active.get(event.actor_player, [])) > 1
        turn_moves = {to_id(e.move) for e in self.outcome.events
                      if e.turn == event.turn and e.kind == "move" and e.actor_player != event.actor_player}
        if turn_moves & (_REDIRECTION | SIDE_GUARDS):
            return None
        used = {(to_id(event.move), damage.target_player, damage.target) for damage in rivals}
        item = to_id(event.state.mon(event.actor_player, event.actor).item) if event.state else ""
        hit_before = {self._key(hit.player, hit.species) for e in earlier for hit in e.hits}
        substitutes = {self._key(e.actor_player, e.actor) for e in self.outcome.events
                       if e.kind == "move" and e.turn <= event.turn and to_id(e.move) == "substitute"}
        for option in check.best_alternatives:
            target = self._key(option.target_player, option.target)
            if (option.ko_chance_text == _SURE_KO and to_id(option.move) not in CONDITIONAL_MOVES | _LATE | _INACCURATE
                    and not (moved_earlier and to_id(option.move) in _EARLY)
                    and not (has_partner and to_id(option.move) in _HITS_PARTNER)
                    and (to_id(option.move), option.target_player, option.target) not in used
                    and not (item.startswith("choice") and to_id(option.move) != to_id(event.move))
                    and (event.turn, *target) not in self._fainted and target not in hit_before | substitutes):
                return option
        return None

    def _better_move(self, event: BattleEvent, option: OptimalMoveOption) -> ReviewFact:
        text = (f"Instead of {event.move}, {self._label(event.actor_player, event.actor)} could have used {option.move} "
                f"into {self._label(option.target_player, option.target)}.")
        if to_id(option.move) == to_id(event.move):
            text = (f"{self._label(event.actor_player, event.actor)} could have aimed {option.move} at "
                    f"{self._label(option.target_player, option.target)}.")
        hp = event.state.mon(option.target_player, option.target).hp_percent if event.state else None
        left = f" The target had {hp:g}% HP." if hp is not None else ""
        reason = (f"The engine projected {option.min_percent:g}-{option.max_percent:g}% damage.{left} With the set it assumed, "
                  "every damage roll was a knockout if the move hit. The move used knocked out no opponent.")
        item = event.state.mon(option.target_player, option.target).item if event.state else ""
        saved = " and it held no Focus Sash" if hp == 100.0 and not item else ""  # the log had not shown its item (ADR-148)
        effect = f"It would have knocked out {self._label(option.target_player, option.target)} this turn, if the move hit{saved}."
        return self._fact("changes", event.actor_player, event.turn, text, reason, effect)

    def _option(
        self, index: int, event: BattleEvent, check: TurnCheck, option: DecisionOption,
    ) -> tuple[int, ReviewFact] | None:
        actor = self._label(event.actor_player, event.actor)
        if option.kind == DecisionKind.SPEED_CONTROL:
            if event.turn == self.outcome.turns or (event.turn, *self._key(event.actor_player, event.actor)) in self._fainted or self._restricted(index, event):
                return None
            if to_id(option.move) in _INACCURATE:
                return None  # Zap Cannon hits half the time: no plan for speed control
            rival = next(player for player in self.names if player != event.actor_player)
            return 1, self._fact("changes", event.actor_player, event.turn,
                                 f"Speed control option for {actor}: {option.summary}",
                                 f"By the engine's numbers, {option.against} moved first and could knock out {event.actor}.",
                                 f"{NOT_EVALUATED}: the new order applies from the next turn, and "
                                 f"{self._label(rival, option.against)} could still knock out {actor} first.")
        if option.kind == DecisionKind.SWITCH and (not option.max_percent_taken or self._may_be_trapped(index, event)):
            return None  # 0% only means that no move able to hit the switch-in has been shown
        killer = self._knocked_out_by(index, event)
        if option.kind == DecisionKind.SWITCH and event.turn == 1 and self._both_leads_on_field(event, check):
            return 3 if killer else 2, self._lead_option(event, option)
        if killer is None or (check.actor_hp_percent or 100.0) <= WORTH_SAVING:
            return None
        lost = f"{self._label(killer.actor_player, killer.actor)} knocked it out with {killer.move} later that turn."
        if not any(e.kind == "move" and 0 < e.turn < event.turn and to_id(e.move) == to_id(killer.move)
                   and self._key(e.actor_player, e.actor) == self._key(killer.actor_player, killer.actor) for e in self.outcome.events):
            lost += f" It had not shown {killer.move} before that turn, {HINDSIGHT}."  # ADR-155
        if option.kind == DecisionKind.PROTECT:
            if self._last_standing(event):
                return None  # with no partner and no bench, a block only delays the end (ADR-148)
            # the block must answer the very hit that knocked it out, and not follow another Protect
            if (killer.actor != option.against or f"'s {killer.move} (" not in option.summary
                    or to_id(killer.move) in BYPASS_PROTECT or self._restricted(index, event)
                    or self._just_protected(index, event)):
                return None
        return 3, self._fact("changes", event.actor_player, event.turn,
                             f"Option for {actor}, which used {event.move}: {option.summary}", lost,
                             f"It would have avoided this knockout this turn, but {actor} would not have used {event.move}.")

    def _knocked_out_by(self, index: int, event: BattleEvent) -> BattleEvent | None:
        """The opponent's move that knocked out this Pokemon after it acted, on the same turn."""
        me = self._key(event.actor_player, event.actor)
        for later in self.outcome.events[index + 1:]:
            if later.turn != event.turn:
                return None
            if later.kind == "move" and later.actor_player != event.actor_player and any(
                    hit.hp_after == 0.0 and self._key(hit.player, hit.species) == me for hit in later.hits):
                return later
        return None

    def _last_standing(self, event: BattleEvent) -> bool:
        brought = next(side.brought() for side in self.state.sides if side.player == event.actor_player)
        return len(brought) - sum(ko.player == event.actor_player and ko.turn < event.turn for ko in self.outcome.kos) <= 1

    def _just_protected(self, index: int, event: BattleEvent) -> bool:
        me = self._key(event.actor_player, event.actor)
        return any(e.kind == "move" and e.turn == event.turn - 1 and self._key(e.actor_player, e.actor) == me
                   and to_id(e.move) in STALLING for e in self.outcome.events[:index])

    def _may_be_trapped(self, index: int, event: BattleEvent) -> bool:
        if event.state is None or any(e.kind == "move" and to_id(e.move) in _TRAPPING_MOVES
                                      for e in self.outcome.events[:index]):
            return True
        rivals = [(player, name) for player, names in event.state.active.items() if player != event.actor_player for name in names]
        return any(to_id(mon.ability) in _TRAPPING_ABILITIES or to_id(mon.forme or name) in _TRAPPING_FORMES
                   for player, name in rivals for mon in [event.state.mon(player, name)])

    def main_threat(self, player: str) -> ReviewFact | None:
        """The opposing Pokemon whose moves knocked out the most of this player's Pokemon (at least two)."""
        kos: dict[tuple[str, str], list[BattleEvent]] = {}
        for event in self.outcome.events:
            if event.kind == "move" and event.actor_player != player:
                hits = [hit for hit in event.hits if hit.player == player and hit.hp_after == 0.0]
                kos.setdefault(self._key(event.actor_player, event.actor), []).extend([event] * len(hits))
        (rival, name), found = max(kos.items(), key=lambda entry: len(entry[1]), default=(("", ""), []))
        if len(found) < 2:
            return None
        moves = ", ".join(dict.fromkeys(f"{event.move} on turn {event.turn}" for event in found))
        lost = sum(ko.player == player for ko in self.outcome.kos)
        return self._fact("changes", player, WHOLE_GAME, f"Plan for {self._label(rival, name)} next time.",
                          f"It made {len(found)} of the {lost} knockouts against {self.names[player]} ({moves}).")

    # -- leads ---------------------------------------------------------------- #

    def _both_leads_on_field(self, event: BattleEvent, check: TurnCheck) -> bool:
        return (event.state is not None and not check.conditions and check.actor_hp_percent == 100.0
                and all(set(event.state.active.get(player, [])) == leads for player, leads in self._leads.items()))

    def _lead_option(self, event: BattleEvent, option: DecisionOption) -> ReviewFact:
        player = self.names[event.actor_player]
        text = f"Lead option for {player}: {option.switch_to} in place of {event.actor}, against the same opposing leads."
        taken = f"{option.max_percent_taken or 0:g}%"
        reason = (f"On turn 1, {event.actor} was in KO range from full HP. The strongest confirmed hits of the opposing "
                  f"leads would have done at most {taken} in all to {option.switch_to}.")
        effect = (f"{self._label(event.actor_player, event.actor)} would have stayed out of turn 1's KO range, but the "
                  "opposing leads could have chosen other moves.")
        return self._fact("changes", event.actor_player, event.turn, text, reason, effect)

    def lead_note(self, has_option: bool) -> str:
        shown = "; ".join(f"{self.names[player]} led {' and '.join(sorted(leads))}"
                          for player, leads in self._leads.items() if leads)
        note = f"{shown}. By the end of turn 1, {self._losses(1)} Pokemon." if shown else ""
        return note if has_option else f"{note} No lead change passed the engine's rules for this game.".strip()
