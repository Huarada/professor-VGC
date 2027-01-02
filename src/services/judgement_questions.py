"""Which judgement a question asks for: the lead, the four Pokemon, Protect, luck or what decided the game (ADR-148)."""

from __future__ import annotations

import re
from enum import Enum
from typing import Literal

from src.services.review_facts import asks_future_plan


class Asks(str, Enum):
    LEAD_GUESS = "lead_guess"
    LEAD = "lead"
    FOUR = "four"
    PROTECT_WHEN = "protect_when"
    PROTECT = "protect"
    CAUSE = "cause"
    LUCK = "luck"
    EARLY = "early"
    LEAST = "least"


_LEAD = r"\b(?:leads?|led|leading|start(?:ed|ing)? with|opening|open(?:ed)?(?: with| badly| well| poorly| right| wrong)|openers?|first two|who i led|(?:sen[dt]|sending|came|come)(?: out)? first)\b"
_JUDGED = (r"\b(?:good|bad|badly|better|best|worse|worst|wrong\w*|right|correct\w*|mistakes?|errors?|should\w*|why|instead|chang\w*|differen\w*|ok|okay|fine|poor\w*|well"
           r"|smart|sensible|optimal|solid|reasonable|help\w*|hurt|cost|blame|problem|behind|ahead|worked|how (?:was|were|did)|los[et])\b")
_PICKS = (r"(?<!-)\b(?:four|4|bring|bringing|brought|back (?:two|2)|left (?:out|behind|at home)|leav\w+ .*\b(?:out|behind|home)|bench\w*|back line|picks?|picked|picking|select|selections?|selected|chose|choose"
          r"|at home|team preview|take the)\b")
_TEAM, _PLAY = r"\b(?:team|matchup|teambuild\w*|build|team preview|luck|rng)\b", r"\b(?:i|me|my|mis\w*|plays?|played|playing|mistakes?|decisions?|skill|pilot\w*|outplayed|battle)\b"
_ASKS: dict[Asks, re.Pattern[str]] = {kind: re.compile(pattern, re.I) for kind, pattern in {
    Asks.LEAD_GUESS: rf"(?=.*{_LEAD})(?=.*\b(?:anticipat\w*|predict\w*|expect\w*|foresee\w*|foreseen|guess\w*|known?|see[n]? .*coming|signs?|hints?|surpris\w*|obvious|(?:have|to|i) read|tell)\b)",
    Asks.LEAD: rf"(?=.*{_LEAD})(?=.*(?:{_JUDGED}|\b(?:same|matchup)\b))(?!.*\btook the lead\b)",
    Asks.CAUSE: rf"{_TEAM}.*\b(?:or|vs|versus)\b.*{_PLAY}|{_PLAY}.*\b(?:or|vs|versus)\b.*{_TEAM}"
                r"|\b(?:bad|good|unfavou?rable|losing|unwinnable|winnable|lost|hard|tough) match ?up\b|\bmatch ?up\b.*\b(?:bad|good|terrible|awful|horrible|impossible|unfavou?rable|winnable|unwinnable|lost|hard)\b"
                r"|\b(?:un)?winnable\b|\b(?:my|the) team(?:'s)? (?:fault|issue|problem)\b|\b(?:was|is) (?:it|this|that|the loss) (?:all )?(?:my (?:own )?fault|my team|on me)\b|\boutplay\w*\b|\b(?:because of|due to|was it) (?:my|the) (?:own )?(?:team|plays?|decisions?|mistakes?)\b"
                r"|\b(?:could|can) (?:i|we) (?:\w+ )?(?:have )?(?:won|win) (?:this|that|it|the game)\b|\bnothing (?:i|we) could\b|\b(?:any|a) (?:chance|way) (?:of winning|to win)\b|\b(?:ever|even|really|actually|still) (?:have|had) a chance\b|\bstood? (?:a|no) chance\b",
    Asks.FOUR: rf"(?=.*{_PICKS})(?=.*(?:{_JUDGED}|\bmore\b|\bwould you\b))",
    Asks.PROTECT_WHEN: r"\b(?:when|where|(?:which|what|best|right) (?:\w+ )?(?:turns?|time|moment))\b.*\bprotect\w*|\bshould\b.*\bprotect\w*\b.*\bmore\b|\b(?:miss(?:ed)?|forg[eo]t\w*)\b.*\bprotect"
                       r"|\bprotect\w* (?:enough|more)\b",
    Asks.PROTECT: rf"(?=.*\b(?:did|was|were|have|i|my)\b)(?=.*\bprotect(?:s|ed|ing)?\b)(?=.*(?:{_JUDGED}|\b(?:necessary|need\w*|wast\w*|worth\w*|useful|useless|pointless|too (?:much|often|many)|matter\w*|for no reason|for nothing|over ?us\w*|accomplish\w*"
                  r"|achiev\w*|pay|paid|do anything)\b))",
    Asks.LUCK: r"\b(?:un)?luck\w*\b|\brng\b|\bhax\w*\b"
               r"|(?=.*\b(?:crits?|critical hits?|miss(?:es|ed)?)\b)(?=.*\b(?:matter\w*|decid\w*|cost|without|los[et]|w[io]n|affect\w*|chang\w*|because)\b)",
    Asks.EARLY: r"\btoo (?:early|soon)\b|\bsacrific\w*|\bsack(?:ed|ing)?\b|\bg[ai]ve up\b|\blos\w+\b.*\b(?:so early|for nothing)\b|\bdie\w* for nothing\b|\blet\b.*\b(?:die|faint)\b|\b(?:kept|saved?)\b.*\bfor later\b|\bkept\b.*\balive\b|\bthr[oe]w\w* away\b",
    Asks.LEAST: r"\b(?:did|do|does|doing|done|contribut\w*|added?|offer\w*)\b.*\b(?:little|nothing)\b|\bdead ?weight\b|\buseless\b|\bpull(?:ing|ed)? (?:its|their) weight\b"
                r"|\b(?:least|weakest|worst|smallest|lowest)\b.*\b(?:pok[eé]mon|useful|damage|valuable|impact|contribut\w*|performer|member)\b"
                r"|\b(?:pok[eé]mon|which|who)\b.*\b(?:least|weakest|contributed? (?:the )?(?:least|less))\b|\bunderperform\w*|\blet me down\b|\b(?:did ?n[o\'’]?t|never) (?:contribut|help|do any)\w*|\bwaste of (?:a|the) (?:slot|spot)\b",
}.items()}
_OTHER_GAMES = re.compile(r"\b(?:next (?:time|game)|again|in general|usually|this format|the meta|(?:how|when|what|which) (?:do|does|should) (?:i|you|we) (?!have\b|been\b)|teams?\?*$)|^\W*(?:is|are) (?!my\b|it\b|the\b|this\b|that\b)", re.I)
_THIS_GAME = re.compile(r"\b(?:did|was|were|have|this game|this battle|this team)\b", re.I)


_CHANGES = re.compile(
    r"\b(?:what|how|which|anything|something)\b.*\b(?:chang\w*|differently|improv\w*|fix|work on|learn\w*|practi[cs]e|next time|done better|do better|play(?:ed)? better)\b"
    r"|\b(?:could|should) (?:i|we) (?:have )?(?:done|do|play|played)\b|\b(?:my|biggest|any|main|worst) (?:\w+ )?(?:mis\s?plays?|mistakes?|errors?)\b|\b(?:advice|tips?|takeaways?)\b", re.I)
_DECIDER = re.compile(r"\bturning point\b|\badvantage\b.*\bshift|\bdecisive\b|\b(?:deciding|decided|swung|swing)\b|\b(?:which|what) turn\b|\bwhen (?:did|was)\b.*\b(?:lose|lost|wrong|badly|slip\w*)\b", re.I)


def asked_section(question: str) -> Literal["", "turning_point", "changes"]:
    """The review section the question asks for, so the answer starts with it."""
    return "turning_point" if _DECIDER.search(question) else "changes" if _CHANGES.search(question) else ""


def asks_directly(question: str) -> Asks | None:
    """The one judgement the question asks for that has a rule; the first match wins, so the narrower ones come first."""
    if asks_future_plan(question) or _OTHER_GAMES.search(question) and not _THIS_GAME.search(question):
        return None
    return next((kind for kind, pattern in _ASKS.items() if pattern.search(question)), None)
