"""Facts a BO1 review may print: code writes every fact and reason, the model only selects ids (ADR-097)."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, model_validator

WHOLE_GAME = 0  # the turn of a fact about the whole game
BEFORE_GAME = -1  # the turn of series advice for a game, built only from the games before it (ADR-137)

FactSection = Literal["key_plays", "lost_actions", "changes"]


class ReviewFact(BaseModel):
    """One verified statement about a moment of the game, and the computed reason it matters."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str
    section: FactSection
    player: str
    """Side that made the play, or that the advice is for ("p1" | "p2"); in a series summary, the player's name."""
    turn: int
    text: str
    reason: str
    game: int = 0
    """In a series summary, the game the fact comes from; 0 for a single game or the whole series (ADR-114)."""
    effect: str = ""
    """For advice on one action: what it would have changed on that turn, or why the app cannot tell (ADR-136)."""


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
    about: str = ""
    """What the question names, such as "turn 2", when ``facts`` only holds the facts on that (ADR-146)."""
    answered: bool = False
    """A short answer is printed first, so an empty catalog no longer says that the app gives no verdict (ADR-148)."""
    first: Literal["", "turning_point", "changes"] = ""
    """The section the question asks for, printed before the others (ADR-148)."""
    series: bool = False
    """A BO3 series summary: facts carry their game, and a fact about every game is labelled "Whole series"."""

    @model_validator(mode="after")
    def unique_ids(self) -> "ReviewCatalog":
        if len({fact.id for fact in self.facts}) != len(self.facts):
            raise ValueError("Review fact ids must be unique")
        return self
