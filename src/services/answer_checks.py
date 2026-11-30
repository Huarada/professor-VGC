"""Entry points of the BO1 answer checks: what contradicts the log, and the note sent with the one correction."""

from __future__ import annotations

from src.domain.models import GameState
from src.services.action_claims import action_claim_issues
from src.services.damage_wording import remaining_hp_as_damage_issues
from src.services.faint_timing import faint_timing_issues
from src.services.side_attribution import side_attribution_issues
from src.services.turning_claim import turning_point_issues


def narration_issues(answer: str, game_state: GameState, *, turning_point: bool = True) -> list[str]:
    """Everything in a BO1 answer that contradicts the log: wrong side, a faint or a move on the wrong turn, another turn called decisive."""
    issues = (side_attribution_issues(answer, game_state) + faint_timing_issues(answer, game_state)
              + action_claim_issues(answer, game_state) + remaining_hp_as_damage_issues(answer, game_state))
    return issues + turning_point_issues(answer, game_state) if turning_point else issues


def correction_note(issues: list[str]) -> str:
    lines = "\n".join(f"- {issue}" for issue in issues)
    return ("CORRECTION: your previous answer contradicts the battle log:\n" + lines +
            "\nThe 'Pokemon <player> brought' lines, the ordered timeline (every Pokemon is written with its owner), "
            "turn_by_turn_checks (their KO texts and decision_options), wasted_actions and turning_point (any turning "
            "point you name is turning_point.turn) are the "
            "only authority on sides, on which move each Pokemon used on which turn and on which turn each Pokemon "
            "fainted. Rewrite the full answer so every Pokemon is attributed to its own side, advice names only Pokemon "
            "from the advised player's roster, every move and faint is placed on the turn the log shows, KO claims match "
            "the engine's KO text for that move, target and turn, and every switch you advise is a listed switch option.")
