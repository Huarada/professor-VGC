"""Domain models: the Pydantic v2 contracts at every pipeline boundary.

    raw replay JSON  ->  GameState       (parser)
    GameState        ->  MetaContext     (Chaos)
    CalcRequest      ->  DamageResult    (calc engine)
    everything       ->  AnalysisResult  (service output / UI DTO)

Validation and light normalization only; rules live in services.
"""

from __future__ import annotations

from enum import Enum
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from src.domain.telemetry import LLMCall
from src.domain.champions import validate_champions_input
from src.domain.narrative_claims import NarrativeClaimPlan
from src.domain.review_facts import ReviewCatalog


class Archetype(str, Enum):
    """What a Pokemon does for its team, read from its common moves and abilities (ADR-158)."""

    SWEEPER = "sweeper"
    PIVOT = "pivot"
    FAKE_OUT = "fake_out"
    REDIRECTION = "redirection"
    SCREENS = "screens"
    SPEED_CONTROL = "speed_control"
    TRICK_ROOM = "trick_room"
    PERISH_TRAP = "perish_trap"


class StatSpread(BaseModel):
    """An EV or IV spread in real in-game values (0-252 for EVs)."""

    model_config = ConfigDict(frozen=True, populate_by_name=True)

    hp: int = 0
    atk: int = 0
    def_: int = Field(default=0, alias="def")
    spa: int = 0
    spd: int = 0
    spe: int = 0

    def as_dict(self) -> dict[str, int]:
        """Return the spread keyed by Showdown short codes."""
        return {
            "hp": self.hp,
            "atk": self.atk,
            "def": self.def_,
            "spa": self.spa,
            "spd": self.spd,
            "spe": self.spe,
        }


class PokemonSet(BaseModel):
    """A (partially) known set; hidden fields are ``None`` and later
    back-filled from the most likely Chaos values."""

    model_config = ConfigDict(frozen=True)

    species: str
    level: int = 50
    ability: str | None = None
    item: str | None = None
    item_is_guess: bool = False
    """The item is the most common one, not one the log shows (ADR-151)."""
    nature: str | None = None
    status: str | None = None  # e.g. "par", "brn", "slp" (affects speed/damage)
    moves: list[str] = Field(default_factory=list)
    evs: StatSpread | None = None
    ivs: StatSpread | None = None
    battle_formes: list[str] = Field(default_factory=list)
    """Formes seen mid-game (e.g. a Mega). Calcs still use ``species``; this
    only lets callers flag that stats may not reflect the change."""
    boosts: dict[str, int] = Field(default_factory=dict)
    """Stat stages (-6..+6) at the moment this copy represents; built fresh
    per turn, reset on switch-out, never mutated on the shared set."""
    types: list[str] = Field(default_factory=list)
    """Changed types at the moment this copy represents (see ``MonState.types``), like ``boosts``."""
    type_ability_used: bool = False
    slow_start: bool = False
    """Slow Start is halving its Attack and Speed at the moment this copy represents."""

    @model_validator(mode="before")
    @classmethod
    def _champions_mechanics(cls, value: Any) -> Any:
        validate_champions_input(value)
        return value

    @field_validator("species")
    @classmethod
    def _species_not_blank(cls, value: str) -> str:
        if not value or not value.strip():
            raise ValueError("species must be a non-empty string")
        return value.strip()


class SideState(BaseModel):
    """One player's side of the battle."""

    player: str
    player_name: str = ""
    team: list[PokemonSet] = Field(default_factory=list)
    active: list[str] = Field(default_factory=list)
    team_size: int = 0
    """How many Pokemon the log says this player brought; 0 when it does not say."""

    def unseen(self) -> int:
        """How many of the Pokemon brought never entered the battle (ADR-162)."""
        return max(0, self.team_size - len(self.active))

    def brought(self) -> list[str]:
        """Species actually brought into the game (seen switching in)."""
        return list(self.active)


class KOEvent(BaseModel):
    """A single faint recorded from the battle log."""

    model_config = ConfigDict(frozen=True)

    turn: int
    fainted: str  # species that fainted
    player: str  # side that lost the Pokemon (e.g. "p1")


class TargetHit(BaseModel):
    """What one move did to one target, side-qualified so a mirror match
    (same species on both sides) is never ambiguous."""

    model_config = ConfigDict(frozen=True)

    player: str
    species: str
    hp_after: float | None = None
    hp_before_raw: str = ""
    hp_after_raw: str = ""
    """Target's HP percent after the hit (0.0 on a faint; None when blocked)."""
    blocked_by: str = ""
    """Protect-family move that blocked this move for this target, if any."""
    critical_hit: bool = False


class MonState(BaseModel):
    """One Pokemon's point-in-time battle state (see :class:`BattleSnapshot`)."""

    model_config = ConfigDict(frozen=True)

    hp_percent: float | None = None
    hp_raw: str = ""
    hits_taken: int | None = Field(default=None, ge=0)
    """Observed direct hits since the latest Champions switch; None = unknown history."""
    ability: str | None = None
    boosts: dict[str, int] = Field(default_factory=dict)
    status: str = ""  # "par" | "brn" | "psn" | "tox" | "slp" | "frz" | "" (healthy)
    item: str | None = None
    """``None`` = not known yet; ``""`` = confirmed no item; else the item held."""
    types: list[str] = Field(default_factory=list)
    """Types while they differ from its own (Protean, Soak...); empty = its own types. ``["unknown"]`` = changed, but
    the log has not shown to what (Reflect Type, until the turn ends). ADR-106."""
    type_ability_used: bool = False
    """Protean or Libero already changed its type since it entered or Mega Evolved, so it gives no more bonus."""
    slow_start: bool = False
    """Slow Start is halving its Attack and Speed: the log shows when it starts and ends."""
    encored: bool = False
    """Encore is holding it to one move."""
    forme: str = ""
    """Appearance right now when it differs from the roster identity (a Mega,
    Mimikyu-Busted, a Transform target); ``""`` = itself. A forme seen LATER
    in the game does not apply yet."""


class BattleSnapshot(BaseModel):
    """The battle state at the exact moment one move was used.

    Stamped on every move event by the parser, so per-move re-checks use the
    field, HP, status and items in effect then — never end-of-game values.
    """

    model_config = ConfigDict(frozen=True)

    weather: str = ""
    inference_exclusions: list[str] = Field(default_factory=list)
    terrain: str = ""
    screens: dict[str, list[str]] = Field(default_factory=dict)
    """player -> Reflect / Light Screen / Aurora Veil currently up on that side."""
    tailwind: list[str] = Field(default_factory=list)
    """Players whose Tailwind is up right now (one set later this turn is not)."""
    trick_room: bool = False
    rooms: list[str] = Field(default_factory=list)
    """Gravity / Magic Room / Wonder Room currently up."""
    active: dict[str, list[str]] = Field(default_factory=dict)
    """player -> species on the field right now."""
    fainted: dict[str, list[str]] = Field(default_factory=dict)
    """player -> species already fainted."""
    mons: dict[str, MonState] = Field(default_factory=dict)
    """``"<player>:<species>"`` -> state, for every Pokemon seen so far."""

    @staticmethod
    def key(player: str, species: str) -> str:
        return f"{player}:{species}"

    def mon(self, player: str, species: str) -> MonState:
        return self.mons.get(self.key(player, species), MonState())


BattleEventKind = Literal[
    "move", "switch", "faint", "ability", "boost", "forme_change",
    "weather", "terrain", "side_start", "side_end", "status", "cure", "item",
]


class AllyEffect(BaseModel):
    """What one move did for or to the user's own partner, as the log recorded it."""

    model_config = ConfigDict(frozen=True)

    species: str
    effect: Literal["immune", "protected", "ability", "boosted", "healed"]
    detail: str = ""


class BattleEvent(BaseModel):
    """One ordered event from the battle log.

    The ordered actions stop the explanation from inventing causality (a
    Pokemon that fainted before acting did not act). State events carry
    ``effects``:

    - ``weather``/``terrain``: ``[name]`` (``""`` when it ended);
    - ``side_start``/``side_end``: ``[condition]`` for ``actor_player``'s side;
    - ``status``/``cure``: ``[status]`` for ``actor``;
    - ``item``: ``[item, change]``, change = ``"revealed"``/``"acquired"``/``"lost"``.
    """

    turn: int
    kind: BattleEventKind
    actor: str = ""  # species that acted / switched in
    actor_player: str = ""  # "p1" | "p2"
    slot: str = ""  # battle position letter ("a"/"b") for switch/move events
    replaced: str = ""
    """The species that held the slot before this switch; "" for a lead."""
    replaced_fainted: bool = False
    """Whether it had already fainted at that moment."""
    move: str = ""
    targets: list[str] = Field(default_factory=list)
    hits: list[TargetHit] = Field(default_factory=list)
    """Side-qualified per-target outcome; empty without a log (then
    ``targets`` + side resolution are used)."""
    state: BattleSnapshot | None = None
    """Battle state at this move (log-parsed move events only)."""
    after_failed_move: bool = False
    """The actor's previous move failed (missed, was blocked or had no effect):
    Stomping Tantrum and Temper Flare then have double power."""
    hit_count: int = 0
    """Observed landed hit count; zero means not published in the log."""
    critical_targets: list[str] = Field(default_factory=list)
    unaffected_targets: list[str] = Field(default_factory=list)
    """``player:species`` of every target the move was immune against or missed."""
    ally_effects: list[AllyEffect] = Field(default_factory=list)
    partner_effects: list[str] = Field(default_factory=list)
    """Effectiveness lines ("immune", "resisted", ...) that named the user's own partner; ``effects`` covers the rest."""
    damage_interleaved: bool = False
    """Healing or residual damage interleaved before the multi-hit count was published."""
    effects: list[str] = Field(default_factory=list)  # spread / super effective / ...
    results: list[str] = Field(default_factory=list)  # e.g. "Torkoal->43%", "Pyroar fainted"
    blocked: list[str] = Field(default_factory=list)
    """Species that blocked this move with a Protect-family move (kept apart
    from ``targets``)."""
    text: str = ""  # deterministic human-readable rendering


class BattleOutcome(BaseModel):
    """Result and ordered timeline from the battle log (log input only)."""

    winner_player: str | None = None  # "p1" | "p2"
    winner_name: str | None = None
    turns: int = 0
    kos: list[KOEvent] = Field(default_factory=list)
    events: list[BattleEvent] = Field(default_factory=list)  # ordered timeline
    highlights: list[str] = Field(default_factory=list)  # human-readable faint list
    hp_by_turn: dict[int, dict[str, float]] = Field(default_factory=dict)
    """HP percent of every Pokemon seen so far once each turn is over, residual damage and healing included
    (turn -> ``BattleSnapshot.key`` -> HP; turn 0 is the leads)."""
    forfeited_player: str | None = None  # "p1" | "p2" — set when THIS player quit early
    forfeited_name: str | None = None
    """Set when the game ended by forfeit, not by a team being defeated — the
    explanation must not narrate fights that never happened."""


class FieldWindow(BaseModel):
    """One field condition and its inclusive turn window. Two windows may
    share a turn (e.g. sun replaced by rain mid-turn)."""

    model_config = ConfigDict(frozen=True)

    name: str
    start_turn: int
    end_turn: int
    open_at_end: bool = False
    """Still up when the log ended: ``end_turn`` is the last turn, not an expiry."""

    def covers(self, turn: int) -> bool:
        return self.start_turn <= turn <= self.end_turn


class FieldConditions(BaseModel):
    """Turn-level field summary (inclusive windows) for timeline notes and the
    battle panel; per-move checks use ``BattleSnapshot`` instead.

    Names are in-game (``Sun``, ``Rain``, ``Electric``, ...), never protocol ids.
    """

    model_config = ConfigDict(frozen=True)

    tailwind: dict[str, list[list[int]]] = Field(default_factory=dict)  # player -> windows
    trick_room: list[list[int]] = Field(default_factory=list)
    weather: list[FieldWindow] = Field(default_factory=list)
    terrain: list[FieldWindow] = Field(default_factory=list)
    screens: dict[str, list[FieldWindow]] = Field(default_factory=dict)
    """player -> Reflect / Light Screen / Aurora Veil windows on that side."""

    @staticmethod
    def _in_windows(windows: list[list[int]], turn: int) -> bool:
        return any(w[0] <= turn <= w[1] for w in windows)

    def tailwind_active(self, player: str, turn: int) -> bool:
        return self._in_windows(self.tailwind.get(player, []), turn)

    def trick_room_active(self, turn: int) -> bool:
        return self._in_windows(self.trick_room, turn)

    def weather_on(self, turn: int) -> list[str]:
        """Every weather active at some point during ``turn``, in order."""
        return [w.name for w in self.weather if w.covers(turn)]

    def terrain_on(self, turn: int) -> list[str]:
        """Every terrain active at some point during ``turn``, in order."""
        return [w.name for w in self.terrain if w.covers(turn)]

    def screens_on(self, player: str, turn: int) -> list[str]:
        """Screens up on ``player``'s side at some point during ``turn``."""
        return [w.name for w in self.screens.get(player, []) if w.covers(turn)]


class GameState(BaseModel):
    """Typed snapshot of a replay: the Pokemon involved and, with a log, the result."""

    format_id: str = "gen9championsvgc"
    started_at: int | None = Field(default=None, ge=0)
    """First protocol battle timestamp, never the replay upload time."""
    replay_id: str | None = None
    inference_exclusions: list[str] = Field(default_factory=list)
    custom_rules: list[str] = Field(default_factory=list)
    """Rules the room changed, as Showdown lists them ("+ past", "Best of = 3"); empty for official rules."""
    turn: int = 0
    rating: int | None = None
    sides: list[SideState] = Field(default_factory=list)
    asker: str = ""
    """The side of the user, when they said which player they are (ADR-167)."""
    outcome: BattleOutcome | None = None
    field: FieldConditions | None = None

    def involved_species(self) -> list[str]:
        """Return the de-duplicated list of every species seen in the battle, battle formes (a Mega) included."""
        seen: dict[str, None] = {}
        for side in self.sides:
            for mon in side.team:
                seen.setdefault(mon.species, None)
                for forme in mon.battle_formes:  # a Mega used in the game is legal in it (ADR-092)
                    seen.setdefault(forme, None)
            for name in side.active:
                seen.setdefault(name, None)
        return list(seen.keys())

    def side_of(self) -> dict[str, str]:
        """Species actually brought -> one owning player. A species on both sides keeps only the first, so use
        player + species wherever a side can be known (ADR-093).

        Team-preview-only Pokemon never played, so they are excluded; a side
        that never switched anyone in falls back to its full team.
        """
        owner: dict[str, str] = {}
        for side in self.sides:
            names = side.brought() or [mon.species for mon in side.team]
            for name in names:
                owner.setdefault(name, side.player)
        return owner

    def brought_by_player(self) -> dict[str, list[str]]:
        """Map each player id to the species it actually brought into the game."""
        return {side.player: side.brought() for side in self.sides}


class PokemonMetaSummary(BaseModel):
    """Top-N metagame statistics for a single species (from Chaos data)."""

    model_config = ConfigDict(frozen=True)

    top_abilities: dict[str, float] = Field(default_factory=dict)
    top_items: dict[str, float] = Field(default_factory=dict)
    top_moves: dict[str, float] = Field(default_factory=dict)
    """Share of this Pokemon's sets with each move (1.0 = all of them), like ``top_items``; each set has up to four."""
    top_spreads: list[str] = Field(default_factory=list)  # human-readable, for the LLM prompt
    top_spread_nature: str | None = None
    top_spread_evs: StatSpread | None = None
    """``top_spreads[0]`` as data, to back-fill unrevealed nature/EVs in calcs."""
    threats_winrate: dict[str, float] = Field(default_factory=dict)
    usage: float | None = None
    """Share of teams with this forme. A Mega and its base are counted apart."""
    source: str = ""  # which reg/rating-tier produced this (may be a fallback)

    def is_empty(self) -> bool:
        return not (self.top_abilities or self.top_items or self.top_moves)


class CounterStat(BaseModel):
    """One "Checks and Counters" entry of the usage data: how often ``species`` beat the Pokemon it was listed under,
    in the encounters where one of them was knocked out or forced out (ADR-133)."""

    model_config = ConfigDict(frozen=True)

    species: str
    encounters: float = Field(ge=0.0)
    """Weighted by the players' ratings, so not a whole number of battles."""
    win_share: float = Field(ge=0.0, le=1.0)
    deviation: float = Field(ge=0.0)

    @property
    def score(self) -> float:
        """Smogon's own ranking for this table: the share minus four deviations, so small samples rank low."""
        return self.win_share - 4 * self.deviation


class TeamFit(BaseModel):
    """How often a Pokemon is on teams with these teammates, against how often it is on any team (ADR-159). A Mega counts with its base."""

    model_config = ConfigDict(frozen=True)

    species: str
    """The forme that most players use."""
    usage: float = Field(ge=0.0)
    """Share of all teams with it."""
    shares: dict[str, float]
    """For each teammate, the share of its teams with this Pokemon."""
    score: float
    """Higher when it is more common next to these teammates than elsewhere. Only the order means something."""


class MetaContext(BaseModel):
    """Metagame context for the prompts: ``pokemon_stats`` = ideal (highest)
    tier, ``current_tier_stats`` = the match's own rating bracket."""

    model_config = ConfigDict(frozen=True)

    metagame: str = "unknown"
    pokemon_stats: dict[str, PokemonMetaSummary] = Field(default_factory=dict)
    current_tier_stats: dict[str, PokemonMetaSummary] = Field(default_factory=dict)
    rating_note: str = ""


class SideField(BaseModel):
    """Side conditions that change damage or speed for one side of a calc."""

    model_config = ConfigDict(frozen=True)

    tailwind: bool = False
    reflect: bool = False
    light_screen: bool = False
    aurora_veil: bool = False
    helping_hand: bool = False
    """The Pokemon on this side was boosted by an ally's Helping Hand this turn."""
    friend_guard: bool = False
    """An ally with Friend Guard is on the field next to this side's Pokemon."""

    def labels(self) -> list[str]:
        names = {
            "tailwind": "Tailwind", "reflect": "Reflect", "light_screen": "Light Screen",
            "aurora_veil": "Aurora Veil", "helping_hand": "Helping Hand",
            "friend_guard": "Friend Guard",
        }
        return [label for key, label in names.items() if getattr(self, key)]


class CalcField(BaseModel):
    """Field state for one calc, in domain vocabulary (the adapter maps it)."""

    model_config = ConfigDict(frozen=True)

    weather: str = ""
    terrain: str = ""
    trick_room: bool = False
    gravity: bool = False
    magic_room: bool = False
    wonder_room: bool = False
    fairy_aura: bool = False
    dark_aura: bool = False
    aura_break: bool = False
    attacker_side: SideField = Field(default_factory=SideField)
    defender_side: SideField = Field(default_factory=SideField)


class MoveInfo(BaseModel):
    """Static move data from the calc engine's dex (never a hand-kept list)."""

    model_config = ConfigDict(frozen=True)

    name: str
    known: bool = False
    category: str = ""  # "Physical" | "Special" | "Status" ("" when unknown)
    is_spread: bool = False
    is_protect: bool = False
    """Protect-family (stalling) move: Protect, Detect, Spiky Shield, ..."""
    speed_control: str = ""
    """"tailwind" | "trick_room" | "speed_drop" | "paralysis" | "" (none)."""
    speed_drop_stages: int = 0
    """Guaranteed Speed stages removed from the target (e.g. 1 for Icy Wind)."""

    @property
    def is_damaging(self) -> bool:
        """Unknown moves count as damaging, so the engine judges them."""
        return self.category != "Status" or not self.known


class CalcRequest(BaseModel):
    """Input contract for a single deterministic damage calculation."""

    model_config = ConfigDict(frozen=True)

    gen: int = 9
    attacker: PokemonSet
    defender: PokemonSet
    move: str
    field: CalcField = Field(default_factory=CalcField)
    defender_hp_percent: float | None = None
    """Defender's current HP percent for KO chances (None = full HP)."""
    attacker_hp_percent: float | None = None
    """Attacker's current HP percent (None = full HP): Eruption / Water Spout /
    Dragon Energy power, Flail / Reversal, pinch abilities such as Blaze."""
    after_failed_move: bool = False
    """The attacker's previous move failed (Stomping Tantrum / Temper Flare)."""
    critical_hit: bool = False
    spread_hit: bool | None = None
    """Whether a spread move hit more than one target (the log's ``[spread]`` tag):
    the 0.75x reduction applies only then. None = the calc's default (it assumes
    two targets)."""
    hits: int | None = None
    """Hits the move landed when known (Triple Axel, Bullet Seed, Population Bomb
    stop on a miss or roll 2-5); None = the calc's own default."""
    attacker_allies_fainted: int = 0
    """Fainted Pokemon on the attacker's side: Last Respects power, Supreme Overlord."""
    attacker_hits_taken: int | None = Field(default=None, ge=0)
    """Observed direct hits since the latest Champions switch; None means unknown."""

    @field_validator("move")
    @classmethod
    def _move_not_blank(cls, value: str) -> str:
        if not value or not value.strip():
            raise ValueError("move must be a non-empty string")
        return value.strip()


class DamageResult(BaseModel):
    """Output contract returned by the Node ``@smogon/calc`` subsystem."""

    model_config = ConfigDict(frozen=True)

    attacker: str
    defender: str
    move: str
    damage_rolls: list[int] = Field(default_factory=list)
    min_percent: float = 0.0
    max_percent: float = 0.0
    ko_chance_text: str = ""
    is_ko_guaranteed: bool = False
    description: str = ""


class SpeedComparison(BaseModel):
    """Who MOVES FIRST under the field (Tailwind, paralysis, Scarf, Trick
    Room); ``conditions`` lists the modifiers applied."""

    model_config = ConfigDict(frozen=True)

    faster: str
    slower: str
    faster_speed: int
    slower_speed: int
    is_tie: bool = False
    trick_room: bool = False
    conditions: list[str] = Field(default_factory=list)
    attacker_first: bool | None = None
    """Whether the request's attacker moves first; None on a tie. Names cannot tell a mirror match apart."""
    faster_player: str = ""
    slower_player: str = ""

    def owned_by(self, attacker_player: str, defender_player: str) -> SpeedComparison:
        """This comparison with the player who owns each Pokemon (a tie lists the attacker first)."""
        if self.attacker_first is None and not self.is_tie:
            return self
        first, second = ((defender_player, attacker_player) if self.attacker_first is False
                         else (attacker_player, defender_player))
        return self.model_copy(update={"faster_player": first, "slower_player": second})


class MatchupVerdict(BaseModel):
    """Deterministic verdict for a single ordered attacker->defender matchup."""

    model_config = ConfigDict(frozen=True)

    attacker: str
    defender: str
    attacker_player: str = ""
    defender_player: str = ""
    best_move: str
    best_damage: DamageResult
    speed: SpeedComparison | None = None
    stat_caveat: str = ""
    """Set when a forme change (e.g. Mega) had no engine stats, so base
    stats were used."""


class SmogonStrategy(BaseModel):
    """Narrative strategy knowledge for a species (from Smogon dex/usage)."""

    model_config = ConfigDict(frozen=True)

    species: str
    overview: str = ""
    common_sets: list[str] = Field(default_factory=list)
    common_teammates: list[str] = Field(default_factory=list)
    archetypes: list[Archetype] = Field(default_factory=list)
    # Where `overview` came from (shown in the UI's debug expander, never
    # sent to the LLM).
    retrieval_note: str = ""


class AnalysisRequest(BaseModel):
    """Everything the UI hands to the orchestrator for one analysis turn."""

    session_id: str
    replay_json: dict[str, Any] | None = None
    replay_raw_text: str | None = None
    question: str = ""
    player: str = ""
    """The name of the player the user says they are; "" when they did not say."""
    provider: str = "openai"
    series_context: dict[str, Any] | None = None
    bo3_claim_plan: NarrativeClaimPlan | None = None
    """Prior-game facts supplied by the BO3 use case; never merged into this game's state."""


class Matchup(BaseModel):
    """An ordered attacker -> defender pair on opposite sides. A team never repeats a species, so player + species
    identifies a Pokemon even when both teams have it (ADR-093)."""

    model_config = ConfigDict(frozen=True)

    attacker_player: str
    attacker: str
    defender_player: str
    defender: str


class SelectionPlan(BaseModel):
    """Output of the 1st AI: which species/matchups matter for the question."""

    model_config = ConfigDict(frozen=True)

    focus_species: list[str] = Field(default_factory=list)
    matchups: list[Matchup] = Field(default_factory=list)
    rationale: str = ""


class TurnDamageCheck(BaseModel):
    """Deterministic re-check of one move's damage against a single target."""

    model_config = ConfigDict(frozen=True)

    target: str
    target_player: str = ""
    target_hp_before_percent: float | None = None
    """Target's HP before the hit; ``projected_ko_text`` uses it (None = full)."""
    projected_min_percent: float = 0.0
    projected_max_percent: float = 0.0
    projected_ko_text: str = ""
    actual_result: str = ""  # what the log recorded, e.g. "->43%" or "fainted"
    actual_hp_remaining_percent: float | None = None
    """HP LEFT after the hit (0.0 on a faint) — not damage dealt, so the model
    never has to derive one from the other (ADR-029). None if it protected."""
    actual_damage_percent: float | None = None
    """Damage the hit really dealt (HP before minus HP left); the model must quote this, never the HP left, as damage."""
    description: str = ""  # e.g. "0 SpA Raichu Zap Cannon vs. 0 HP/0 SpD Basculegion: ..."


class OptimalMoveOption(BaseModel):
    """One candidate move's projected outcome, from moves confirmed this game,
    against that turn's real target and field."""

    model_config = ConfigDict(frozen=True)

    move: str
    target: str
    target_player: str = ""
    min_percent: float = 0.0
    max_percent: float = 0.0
    ko_chance_text: str = ""
    is_ko_guaranteed: bool = False
    description: str = ""  # e.g. "0 SpA Raichu Zap Cannon vs. 0 HP/0 SpD Basculegion: ..."


class ThreatCheck(BaseModel):
    """The strongest confirmed attack one opposing active Pokemon had into the
    actor at the moment the actor moved (at the actor's real HP then)."""

    model_config = ConfigDict(frozen=True)

    attacker: str
    attacker_player: str
    move: str
    min_percent: float = 0.0
    max_percent: float = 0.0
    ko_chance_text: str = ""
    can_ko: bool = False
    """The top roll covers the actor's remaining HP (a same-turn KO is possible)."""
    moves_first: bool | None = None
    """Whether this threat moves before the actor (None = speed unknown)."""


class DecisionKind(str, Enum):
    """Non-attacking plays a VGC player weighs every turn."""

    PROTECT = "protect"
    SWITCH = "switch"
    SPEED_CONTROL = "speed_control"


class DecisionOption(BaseModel):
    """An engine-verified alternative play, built only from confirmed moves
    and brought Pokemon, and only when a threat could KO the actor."""

    model_config = ConfigDict(frozen=True)

    kind: DecisionKind
    summary: str
    move: str = ""  # the Protect / speed-control move this option uses
    switch_to: str = ""
    against: str = ""  # the threat this option answers
    max_percent_taken: float | None = None
    """For a switch: what every opponent's strongest confirmed hit would have done to the switch-in, added up."""


class TurnCheck(BaseModel):
    """Per-move ground-truth verification against the engine, under the
    field state at that move (the turn-by-turn feedback loop).

    ``best_alternatives``: top 4 confirmed damaging moves into every opposing
    active Pokemon (OHKO first, then damage). ``incoming_threats`` and
    ``decision_options``: was the actor in KO range, and would Protect, a
    switch or speed control have answered it.
    """

    model_config = ConfigDict(frozen=True)

    turn: int
    actor: str
    actor_player: str = ""
    actor_hp_percent: float | None = None
    move: str = ""
    effects: list[str] = Field(default_factory=list)
    conditions: list[str] = Field(default_factory=list)  # field active at this move
    damage_checks: list[TurnDamageCheck] = Field(default_factory=list)
    best_alternatives: list[OptimalMoveOption] = Field(default_factory=list)
    incoming_threats: list[ThreatCheck] = Field(default_factory=list)
    decision_options: list[DecisionOption] = Field(default_factory=list)
    speed: "SpeedComparison | None" = None
    note: str = ""
    choice_note: str = ""
    """What its player could not know or choose at that move: a target that came in, a move held by Encore (ADR-162)."""
    stat_caveat: str = ""
    """Set when a forme change (e.g. Mega) had no engine stats, so base
    stats were used."""


class ProtectRead(BaseModel):
    """Deterministic classification of one Protect-family block, so the
    explanation narrates a precomputed judgment instead of deriving it."""

    model_config = ConfigDict(frozen=True)

    turn: int
    blocker: str
    blocker_player: str
    attacker: str
    attacker_player: str
    move: str
    is_spread_move: bool
    """The move also hit another target, so it needed no read."""
    value_denied: TurnDamageCheck
    """The blocked target's damage check — the stake the block avoided."""
    other_targets_hit: list[TurnDamageCheck] = Field(default_factory=list)
    """The same move's checks for targets that were not blocked."""
    is_genuine_read: bool
    """A blocked single-target move: the only case worth calling a "read"."""
    was_immediate_ko_threat: bool
    """``value_denied`` shows a same-turn OHKO chance (not a 2HKO)."""
    misallocated: bool
    """The blocker was safe while a teammate fainted the same turn."""
    teammate_fainted: str = ""
    """Species that fainted this same turn on the blocker's side, if any."""


class AgentToolInvocation(BaseModel):
    """One on-demand deterministic lookup an explanation agent made (agent
    backends only; ADR-028). Same ports as everywhere else, so equally
    trustworthy."""

    model_config = ConfigDict(frozen=True)

    tool: str
    """Tool name: ``damage_calc`` / ``chaos_meta_stats`` / ``smogon_strategy``."""
    arguments: dict[str, Any] = Field(default_factory=dict)
    ok: bool = True
    """Whether the call succeeded (the ``{ok:false,error}`` convention)."""
    summary: str = ""
    """Short, UI-facing preview of the result or error — not the full payload."""


class RegulationInfo(BaseModel):
    """The regulation an analysis was bound to, and what is legal in it."""

    model_config = ConfigDict(frozen=True)

    format_id: str
    label: str
    strict: bool
    """Pinned by the regulation controller: no data from any other regulation."""
    legal_species: list[str] = Field(default_factory=list)
    """Pokemon with usage data in this regulation's own tiers; empty when no
    data is loaded (legality unverified)."""


class TurnMaterial(BaseModel):
    """Both sides' material at the end of one turn, from the logged HP and faints only."""

    model_config = ConfigDict(frozen=True)

    turn: int
    winner_alive: int
    loser_alive: int
    winner_hp: float
    loser_hp: float
    """Sum of the HP percent of every Pokemon the side brought (fainted counts 0)."""
    lead: float
    """(winner_hp - loser_hp) / 100: how many Pokemon's worth of HP the winner is ahead."""
    swing: float
    """Change of ``lead`` during this turn; positive favours the winner."""
    faints: list[str] = Field(default_factory=list)


class TurningPoint(BaseModel):
    """Deterministic answer to "which turn decided the game", computed from the log.

    ``lead_held_to_the_end``: the earliest turn after which the winner stayed at least half a Pokemon's worth
    of HP ahead on every later turn. ``largest_swing``: no such turn exists (a close finish), so this is the
    turn that moved the lead toward the winner the most.
    """

    model_config = ConfigDict(frozen=True)

    rule: Literal["lead_held_to_the_end", "largest_swing"]
    turn: int
    winner_player: str
    winner_name: str = ""
    summary: str
    candidates: list[TurnMaterial] = Field(default_factory=list)
    """The chosen turn first, then the two other turns with the largest swings."""


class WastedAction(BaseModel):
    """A move that achieved nothing, as the log recorded it: the model finds real misplays here instead of guessing them."""

    model_config = ConfigDict(frozen=True)

    turn: int
    actor: str
    actor_player: str
    move: str
    outcome: Literal["immune", "failed", "missed", "blocked"]
    target: str = ""
    target_player: str = ""
    detail: str = ""


class AllySynergy(BaseModel):
    """What a move did for, or safely past, the user's own partner: team coordination, never a lost action."""

    model_config = ConfigDict(frozen=True)

    turn: int
    actor: str
    actor_player: str
    move: str
    ally: str
    result: str


class ExplanationMode(str, Enum):
    """What the explanation model must return (ADR-098). Each mode has its own rules, input and validation."""

    BO1_REVIEW = "bo1_review"
    """A question about a recorded game: the model returns fact ids and code writes the answer."""
    BO1_FREE_TEXT = "bo1_free_text"
    """Any other BO1 question: the model writes the answer, with the agents' tools."""
    BO1_LOOKUP = "bo1_lookup"
    """A BO1 question beyond the game that code answers by itself: the explanation model is not called (ADR-105)."""
    BO3_REVIEW = "bo3_review"
    """One game of a series: the model returns fact ids, code writes the review and the spread findings (ADR-112)."""


REVIEW_MODES = frozenset({ExplanationMode.BO1_REVIEW, ExplanationMode.BO3_REVIEW})
"""Modes where the model only chooses fact ids and code writes the answer (ADR-097, ADR-112)."""


class AnalysisEvidence(BaseModel):
    """The ground-truth bundle every backend hands to its explanation stage,
    built once by ``GroundTruthAssembler`` so backends cannot drift apart."""

    model_config = ConfigDict(frozen=True)

    mode: ExplanationMode
    selection: SelectionPlan
    meta_context: MetaContext
    verdicts: list[MatchupVerdict] = Field(default_factory=list)
    turn_checks: list[TurnCheck] = Field(default_factory=list)
    protect_reads: list[ProtectRead] = Field(default_factory=list)
    strategies: list[SmogonStrategy] = Field(default_factory=list)
    improvement_suggestions: dict[str, Any] = Field(default_factory=dict)
    recurring_concepts: list[dict[str, str]] = Field(default_factory=list)
    battle_result: str = ""
    regulation: RegulationInfo | None = None
    series_context: dict[str, Any] | None = None
    bo3_claim_plan: NarrativeClaimPlan | None = None
    turning_point: TurningPoint | None = None
    """BO1 only: the deterministic decisive turn (the explanation narrates it, never picks it)."""
    wasted_actions: list[WastedAction] = Field(default_factory=list)
    """BO1 only: moves that did nothing against the opponent (immune, failed, missed, blocked by Protect)."""
    ally_synergies: list[AllySynergy] = Field(default_factory=list)
    """BO1 only: what moves did for the user's own partner (ADR-083)."""
    side_names: dict[str, str] = Field(default_factory=dict)
    """BO1 only: player id -> display name; every side field in the explanation context is rendered with these."""
    review_catalog: ReviewCatalog | None = None
    """BO1 reviews and BO3 games: the only facts the answer may print (ADR-097, ADR-112)."""
    short_answer: str = ""
    """BO1 only: the verdict a judgement question asks for, with its reasons; printed first (ADR-148)."""
    review_focus: str = ""
    """What the log shows about the turn or Pokemon a BO1 review question names; printed before the review (ADR-145)."""
    lookup_answer: str | None = None
    """BO1 lookups only: the whole answer (ADR-105)."""

    @model_validator(mode="after")
    def _data_matches_the_mode(self) -> AnalysisEvidence:
        series = self.mode is ExplanationMode.BO3_REVIEW
        if (self.series_context is not None) != series or (self.bo3_claim_plan is not None and not series):
            raise ValueError("Series data belongs only to BO3 reviews")
        if (self.review_catalog is not None) != (self.mode in REVIEW_MODES):
            raise ValueError("A review catalog belongs only to BO1 reviews and BO3 games")
        if (self.lookup_answer is not None) != (self.mode is ExplanationMode.BO1_LOOKUP):
            raise ValueError("A lookup answer belongs only to BO1 lookups")
        return self


class AnalysisResult(BaseModel):
    """Final DTO rendered by the UI."""

    session_id: str
    question: str
    answer: str
    selection: SelectionPlan
    meta_context: MetaContext
    verdicts: list[MatchupVerdict] = Field(default_factory=list)
    turn_checks: list[TurnCheck] = Field(default_factory=list)
    protect_reads: list[ProtectRead] = Field(default_factory=list)
    strategies: list[SmogonStrategy] = Field(default_factory=list)
    agent_tool_calls: list[AgentToolInvocation] = Field(default_factory=list)
    bo3_claim_plan: NarrativeClaimPlan | None = None
    turning_point: TurningPoint | None = None
    battle_result: str = ""
    provider: str = "openai"
    regulation: RegulationInfo | None = None
    regulation_warnings: list[str] = Field(default_factory=list)
    llm_usage: list[LLMCall] = Field(default_factory=list)
    """Model calls of this analysis: stage, tokens, time, attempts; never content (ADR-127)."""
    mode: ExplanationMode | None = None
    """How the answer was written (ADR-098). None in results stored before this field existed."""
    review_catalog: ReviewCatalog | None = None
    """The facts a code-written answer chose from; a BO3 series summary reuses each game's (ADR-114)."""
    """Regulation-guard findings shown to the user (e.g. an illegal Pokemon)."""


class ChatMessage(BaseModel):
    """A single conversational turn stored in memory."""

    model_config = ConfigDict(frozen=True)

    role: str  # "user" | "assistant" | "system"
    content: str
