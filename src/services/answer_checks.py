"""Entry points of the BO1 answer checks: what contradicts the log, the note sent with the one correction, and the
removal of what still contradicts it after that correction (ADR-095)."""

from __future__ import annotations

import re

from src.domain.models import GameState, TurnCheck
from src.services.action_claims import action_claim_issues
from src.services.advice_claims import ko_claim_issues, presence_issues, switch_advice_issues
from src.services.advice_scope import own_side_advice_issues, unshown_move_issues
from src.services.damage_wording import remaining_hp_as_damage_issues
from src.services.faint_timing import faint_timing_issues
from src.services.order_claims import knockout_credit_issues, move_order_issues, through_protect_issues
from src.services.side_attribution import side_attribution_issues
from src.services.turning_claim import turning_point_issues

_QUOTED = re.compile(r'^"(.+?)"(?: \(|:)')
# shortcut: "Mr. Rime" ends a sentence here, so a removal can stop early; mask species names if that shows up.
_SENTENCE_END = re.compile(r"(?<=[.!?])\s+|\n")
_GAP = "\x00"
_LINE_MARKER = re.compile(r"[ \t]*(?:[-*+]|\d+[.)]|#+)[ \t]+")


def narration_issues(answer: str, game_state: GameState, *, turning_point: bool = True) -> list[str]:
    """Everything in a BO1 answer that contradicts the log: wrong side, a faint or a move on the wrong turn, a wrong move order, a hit
    through a Protect that held, a knockout by the wrong move, another turn called decisive."""
    issues = (side_attribution_issues(answer, game_state) + faint_timing_issues(answer, game_state)
              + action_claim_issues(answer, game_state) + remaining_hp_as_damage_issues(answer, game_state)
              + move_order_issues(answer, game_state) + through_protect_issues(answer, game_state)
              + knockout_credit_issues(answer, game_state))
    return issues + turning_point_issues(answer, game_state) if turning_point else issues


def advice_issues(answer: str, game_state: GameState, checks: list[TurnCheck]) -> list[str]:
    """Advice the evidence contradicts: KO claims, switches, presence, the other side's Pokemon and moves never shown."""
    return (ko_claim_issues(answer, game_state, checks) + switch_advice_issues(answer, game_state, checks)
            + presence_issues(answer, game_state) + own_side_advice_issues(answer, game_state)
            + unshown_move_issues(answer, game_state))


def correction_note(issues: list[str]) -> str:
    lines = "\n".join(f"- {issue}" for issue in issues)
    return ("CORRECTION: your previous answer contradicts the battle log:\n" + lines +
            "\nThe 'Pokemon <player> brought' lines, the ordered timeline (every Pokemon is written with its owner), "
            "turn_by_turn_checks (their KO texts and decision_options), wasted_actions and turning_point (any turning "
            "point you name is turning_point.turn) are the "
            "only authority on sides, on which move each Pokemon used on which turn and on which turn each Pokemon "
            "fainted. Rewrite the full answer so every Pokemon is attributed to its own side, advice names only Pokemon "
            "from the advised player's roster and only moves the log shows that Pokemon using, every move and faint is placed on the turn the log shows, KO claims match "
            "the engine's KO text for that move, target and turn, and every switch you advise is a listed switch option.")


def quoted(issue: str) -> str | None:
    """The answer text an issue quotes, or None for an issue about the whole answer (such as the turning turn)."""
    found = _QUOTED.match(issue)
    return found[1] if found else None


def sentence_span(text: str, start: int, end: int) -> tuple[int, int]:
    """Start and end of the sentence (never more than one line) around ``text[start:end]``."""
    stops = [match.end() for match in _SENTENCE_END.finditer(text, 0, start)]
    following = _SENTENCE_END.search(text, end)
    return (stops[-1] if stops else 0), (following.start() if following else len(text))


def without_flagged(answer: str, issues: list[str]) -> tuple[str, list[str], list[str]]:
    """Remove every sentence an issue quotes. Returns the answer, the issues removed and the issues it could not place.

    A line left with nothing but markdown markers is dropped as well.
    """
    spans: set[tuple[int, int]] = set()
    removed, unplaced = [], []
    for issue in issues:
        text = quoted(issue)
        at = answer.find(text) if text else -1
        if text is None or at < 0:
            unplaced.append(issue)
            continue
        low, high = sentence_span(answer, at, at + len(text))
        marker = _LINE_MARKER.match(answer, low) if low == 0 or answer[low - 1] == "\n" else None
        spans.add((marker.end() if marker and marker.end() <= at else low, high))
        removed.append(issue)
    for low, high in sorted(spans, reverse=True):
        answer = answer[:low] + _GAP + answer[high:]
    lines = []
    for line in answer.split("\n"):
        if _GAP in line:
            line = re.sub(r"(?<=\S) {2,}", " ", line.replace(_GAP, "")).rstrip()
            if not re.search(r"[^\W_]", line):
                continue
        lines.append(line)
    return "\n".join(lines), removed, unplaced
