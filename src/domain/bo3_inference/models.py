"""Immutable contracts for declarations, observations and compatible set families."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from src.domain.champions import validate_champions_input
from src.domain.models import CalcRequest

StatName = Literal["hp", "atk", "def", "spa", "spd", "spe"]
STATS: tuple[StatName, ...] = ("hp", "atk", "def", "spa", "spd", "spe")


class Value(BaseModel):
    """Immutable, strict inference boundary; unknown fields cannot hide units."""

    model_config = ConfigDict(frozen=True, extra="forbid")


class FieldSource(Value):
    source: str
    visibility: Literal["public", "owner_private", "analyst_only"]
    available_from_game: int


class DeclaredSet(Value):
    """Only explicitly supplied fields are known; empty item means no item."""

    participant: str = Field(min_length=1)
    slot: int = Field(ge=1, le=6)
    species: str = Field(min_length=1)
    item: str | None = None
    ability: str | None = None
    moves: tuple[str, ...] = ()
    nature: str | None = None
    stat_points: dict[StatName, int] = Field(default_factory=dict)
    ivs: dict[StatName, int] = Field(default_factory=dict)
    visibility: Literal["public", "owner_private", "analyst_only"] = "public"
    available_from_game: int = Field(default=1, ge=1, le=3)
    only_game: int | None = Field(default=None, ge=1, le=3)
    source: str = "user_teamsheet"
    field_sources: dict[str, FieldSource] = Field(default_factory=dict)

    @field_validator("nature")
    @classmethod
    def known_nature(cls, value: str | None) -> str | None:
        names = {name.casefold(): name for name in (
            "Hardy", "Lonely", "Brave", "Adamant", "Naughty", "Bold", "Docile", "Relaxed", "Impish", "Lax",
            "Timid", "Hasty", "Serious", "Jolly", "Naive", "Modest", "Mild", "Quiet", "Bashful", "Rash",
            "Calm", "Gentle", "Sassy", "Careful", "Quirky",
        )}
        if value is not None and value.casefold() not in names:
            raise ValueError("Unrecognized nature.")
        return names[value.casefold()] if value else None

    @model_validator(mode="after")
    def legal_values(self) -> DeclaredSet:
        validate_champions_input(self.model_dump())
        if any(value < 0 or value > 32 for value in self.stat_points.values()):
            raise ValueError("Champions stat points must be integers from 0 to 32.")
        if sum(self.stat_points.values()) > 66:
            raise ValueError("A Champions spread may use at most 66 stat points.")
        if any(value != 31 for value in self.ivs.values()):
            raise ValueError("Champions IVs are fixed at 31; IV inference is not applicable.")
        return self

    @field_validator("stat_points", "ivs", mode="before")
    @classmethod
    def integer_points(cls, value: object) -> object:
        if isinstance(value, dict) and any(type(point) is not int for point in value.values()):
            raise ValueError("Stat points and IVs must be integers, not EV-scale values or fractions.")
        return value


class TeamSheet(Value):
    registered_team: bool = False
    pokemon: tuple[DeclaredSet, ...] = ()

    @model_validator(mode="after")
    def unique_slots(self) -> TeamSheet:
        keys = [(entry.participant.casefold(), entry.slot, entry.visibility, entry.available_from_game,
                 entry.only_game, entry.source)
                for entry in self.pokemon]
        if len(keys) != len(set(keys)):
            raise ValueError("Duplicate teamsheet slot/audience/availability declaration.")
        slots: dict[tuple[str, int], str] = {}
        species: dict[tuple[str, str], int] = {}
        for entry in self.pokemon:
            key = (entry.participant.casefold(), entry.slot)
            mon = (entry.participant.casefold(), entry.species.casefold())
            if key in slots and slots[key] != entry.species.casefold() or mon in species and species[mon] != entry.slot:
                raise ValueError("Teamsheet species and slot mappings are inconsistent.")
            slots[key] = entry.species.casefold()
            species[mon] = entry.slot
        return self


class InferenceOptions(Value):
    enabled: bool = True
    perspective: str = "public"
    hp_mode: Literal["percent", "exact"] = "percent"
    max_assignments: int = Field(default=12000, ge=1, le=100000)
    max_projections: int = Field(default=120000, ge=1, le=200000)
    max_cache_entries: int = Field(default=4096, ge=64, le=20000)
    timeout_seconds: float = Field(default=60, gt=0, le=120)
    # "legacy" keeps the ADR-062 marginal-endpoint search for comparison (ADR-068).
    search: Literal["propagation", "legacy"] = "propagation"


class NatureSpec(Value):
    name: str
    plus: str = ""
    minus: str = ""


class RuleProfile(Value):
    version: str
    engine_version: str
    stat_cap: Literal[32] = 32
    total_budget: Literal[66] = 66
    fixed_iv: Literal[31] = 31
    natures: tuple[NatureSpec, ...]


class HPReading(Value):
    numerator: int = Field(ge=0)
    denominator: int = Field(gt=0)
    mode: Literal["percent", "exact"]
    color: Literal["g", "y", "r"] | None = None

    @model_validator(mode="after")
    def valid_ratio(self) -> HPReading:
        if self.numerator > self.denominator:
            raise ValueError("HP cannot exceed its denominator.")
        if self.color is not None and (self.mode != "percent" or self.denominator != 100
                or (self.numerator, self.color) not in {(20, "y"), (20, "r"), (50, "g"), (50, "y")}):
            raise ValueError("Champions HP colors qualify the 20% and 50% boundaries only.")
        return self


class DamageObservation(Value):
    id: str
    game: int
    event_index: int
    turn: int = 0  # 0 in results saved before ADR-123
    attacker_id: str
    defender_id: str
    category: Literal["Physical", "Special"] = "Physical"
    request: CalcRequest
    before: HPReading
    after: HPReading
    attacker_before: HPReading
    reason: str = ""
    attack_source: Literal["attacker", "defender"] = "attacker"
    attack_stat: StatName | None = None
    defense_stat: StatName | None = None
    uses_attacker_hp: bool = False
    stat_independent: bool = False
    uses_speed: bool = False
    category_from_stats: bool = False


class DamageCitation(Value):
    """Small, event-time hit record for explaining a certified point bound."""

    id: str
    game: int
    event_index: int
    turn: int = 0  # 0 in results saved before ADR-123
    attacker_id: str
    defender_id: str
    attacker_species: str
    defender_species: str
    move: str
    before: HPReading
    after: HPReading
    dependent_axes: dict[str, tuple[StatName, ...]]


class MoveSupport(Value):
    supported: bool
    reason: str = ""
    category: str = ""
    critical_hits: bool = False
    attack_source: Literal["attacker", "defender"] = "attacker"
    attack_stat: StatName | None = None
    defense_stat: StatName | None = None
    uses_attacker_hp: bool = False
    stat_independent: bool = False
    multi_hit: bool = False
    uses_speed: bool = False
    category_from_stats: bool = False
    requires_hit_counter: bool = False


class CandidateProfile(Value):
    """Family of legal completions; unmeasured axes are not assumed to be zero."""

    pokemon_id: str
    species: str
    points: dict[StatName, int]
    natures: tuple[str, ...]


class ProjectionRequest(Value):
    calc: CalcRequest
    attacker_points: dict[StatName, int] = Field(default_factory=dict)
    defender_points: dict[StatName, int] = Field(default_factory=dict)
    attacker_nature: str = "Hardy"
    defender_nature: str = "Hardy"
    before: HPReading
    attacker_before: HPReading


class DamageWitness(Value):
    hp_before: int
    damage: int


class DamageSupport(Value):
    supported: bool
    reason: str = ""
    maximum_hp: int = 0
    witnesses: tuple[DamageWitness, ...] = ()


class TableAxis(Value):
    side: Literal["attacker", "defender"]
    stat: StatName


class TableRequest(Value):
    """One hit evaluated at every 0-32 value of up to three investment axes."""

    base: ProjectionRequest
    axes: tuple[TableAxis, ...] = Field(min_length=1, max_length=3)
    after: HPReading


class TableSupport(Value):
    """Cells in axis order, first axis most significant: 1 agrees, 0 rejected, ? unsupported."""

    cells: str = Field(pattern=r"^[01?]+$")


class PointRange(Value):
    minimum: int
    maximum: int


class RangeReduction(Value):
    baseline: PointRange
    current: PointRange
    removed_integer_values: int = Field(ge=0)
    reduction_percent: float = Field(ge=0, le=100)


class AttributeBoundsRequest(Value):
    species: str = Field(min_length=1)
    level: Literal[50] = 50
    stat_points: dict[StatName, PointRange]
    natures: tuple[str, ...] = Field(min_length=1, max_length=25)

    @model_validator(mode="after")
    def legal_outer_bounds(self) -> AttributeBoundsRequest:
        if set(self.stat_points) != set(STATS):
            raise ValueError("All six native stat-point bounds are required.")
        if any(not 0 <= b.minimum <= b.maximum <= 32 for b in self.stat_points.values()):
            raise ValueError("Native point bounds must be ordered within 0-32.")
        if sum(b.minimum for b in self.stat_points.values()) > 66:
            raise ValueError("Minimum native investment exceeds the 66-point budget.")
        return self


class AttributeEnvelope(Value):
    units: Literal["level_50_attribute_values"] = "level_50_attribute_values"
    species: str
    level: Literal[50] = 50
    basis: Literal["unboosted_outer_bounds"] = "unboosted_outer_bounds"
    supported: bool
    attributes: dict[StatName, PointRange] = Field(default_factory=dict)
    reason: str = ""
    engine_version: str = ""
    forme_ability: str | None = None
    baseline_attributes: dict[StatName, PointRange] = Field(default_factory=dict)

    @model_validator(mode="after")
    def complete_attributes(self) -> AttributeEnvelope:
        if self.supported and (set(self.attributes) != set(STATS) or any(
            not 0 < b.minimum <= b.maximum for b in self.attributes.values()
        )):
            raise ValueError("A supported profile requires six positive, ordered attribute bounds.")
        if not self.supported and self.attributes:
            raise ValueError("Unsupported profiles cannot expose attribute values.")
        if self.baseline_attributes and (set(self.baseline_attributes) != set(STATS) or any(
            not 0 < bound.minimum <= bound.maximum for bound in self.baseline_attributes.values()
        )):
            raise ValueError("A baseline requires six positive, ordered attribute ranges.")
        return self


class CandidateSummary(Value):
    pokemon_id: str
    species: str
    stat_points: dict[StatName, PointRange]
    natures: tuple[str, ...]
    basis: Literal["declarations", "compatible_assignments", "necessary_local_bounds"]
    declared_stat_points: tuple[StatName, ...] = ()
    nature_declared: bool = False
    field_sources: dict[str, FieldSource] = Field(default_factory=dict)
    declared_item: str | None = None
    declared_ability: str | None = None
    declared_moves: tuple[str, ...] = ()
    attributes: tuple[AttributeEnvelope, ...] = ()
    baseline_stat_points: dict[StatName, PointRange] = Field(default_factory=dict)
    baseline_natures: tuple[str, ...] = ()
    # Values inside the outer range that no compatible assignment can take.
    excluded_points: dict[StatName, tuple[int, ...]] = Field(default_factory=dict)
    # Observations whose individual removal loosens this stat's bound (ADR-068).
    single_observation_bounds: dict[StatName, tuple[str, ...]] = Field(default_factory=dict)

    @field_validator("stat_points", "baseline_stat_points")
    @classmethod
    def native_summary_bounds(cls, value: dict[StatName, PointRange]) -> dict[StatName, PointRange]:
        if any(not 0 <= bound.minimum <= bound.maximum <= 32 for bound in value.values()):
            raise ValueError("Champions summary bounds must stay within 0-32 native stat points.")
        # Marginal maxima need not sum to 66: their joint combinations may be impossible.
        return value


class InferenceCheckpoint(Value):
    id: str
    game: int
    phase: Literal["before_game", "after_game"]
    perspective: str
    outcome: Literal["not_informative", "ambiguous", "identified_within_model", "conflict"]
    coverage: Literal["exhaustive", "bounded", "unsupported"]
    evaluated_assignments: int = 0
    compatible_families: int | None = None
    observation_ids: tuple[str, ...] = ()
    unsupported: tuple[str, ...] = ()
    summaries: tuple[CandidateSummary, ...] = ()
    joint_examples: tuple[dict[str, CandidateProfile], ...] = ()
    local_constraints: tuple[str, ...] = ()
    local_evaluated_assignments: int = 0
    search_components: int = Field(default=1, ge=1)
    marginal_bounds_complete: bool = Field(default=False, exclude=True)
    partial_local_constraints: tuple[str, ...] = ()


class EvidenceQuery(Value):
    through_game: int = Field(ge=1, le=3)
    through_event: int | None = Field(default=None, ge=0)
    game: int | None = Field(default=None, ge=1, le=3)
    pokemon_id: str | None = None
    role: Literal["any", "attacker", "defender"] = "any"
    stat: StatName | None = None
    move: str | None = None


class EvidenceRetrieval(Value):
    scope: str
    query: EvidenceQuery
    observation_ids: tuple[str, ...]


class Bo3InferenceEvidence(Value):
    iv_policy: Literal["fixed_at_31_not_inferred"] = "fixed_at_31_not_inferred"
    units: Literal["champions_stat_points"] = "champions_stat_points"
    rule_version: str = ""
    engine_version: str = ""
    perspective: str = "public"
    continuity: Literal["registered_team", "per_game"]
    checkpoints: tuple[InferenceCheckpoint, ...] = ()
    limitations: tuple[str, ...] = ()
    projections: int = 0
    attribute_projections: int = 0
    conditioned_projections: tuple[ConditionedProjection, ...] = ()
    evidence_retrievals: tuple[EvidenceRetrieval, ...] = ()
    damage_citations: tuple[DamageCitation, ...] = ()


class ConditionedProjection(Value):
    """Damage under a historical event's conditions, across compatible families."""

    checkpoint_id: str
    observation_id: str
    minimum_damage: int
    maximum_damage: int
    maximum_hp_range: PointRange
    families_evaluated: int
    coverage: Literal["exhaustive", "sampled"]
