"""Facts a BO1 review may print: code writes every fact and reason, the model only selects ids (ADR-097)."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, model_validator

WHOLE_GAME = 0  # the turn of a fact about the whole game

FactSection = Literal["key_plays", "lost_actions", "changes"]


class ReviewFact(BaseModel):
    """One verified statement about a moment of the game, and the computed reason it matters."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str
    section: FactSection
    player: str
    """Side that made the play, or that the advice is for ("p1" | "p2")."""
    turn: int
    text: str
    reason: str


class ReviewCatalog(BaseModel):
    """Everything one BO1 answer can say. Facts of a section are ordered from most to least important."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    result: str
    turning_point: str = ""
    """Empty when the question does not ask what decided the game."""
    turning_turn: int = 0
    """The turn of ``turning_point``; the answer always shows its most important play."""
    advised: tuple[str, ...]
    """Names of the players the advice is for."""
    facts: tuple[ReviewFact, ...]
    lead_note: str = ""
    """Printed when the question asks about leads: what the leads were, and whether a change passed the rules."""

    @model_validator(mode="after")
    def unique_ids(self) -> "ReviewCatalog":
        if len({fact.id for fact in self.facts}) != len(self.facts):
            raise ValueError("Review fact ids must be unique")
        return self
