"""What a question about a recorded game asks for: its topics, and whether it wants facts or a judgement (ADR-146).

Every question the exact patterns did not know became a review of the whole game, so different questions got the same
answer. A topic's answer lists everything the log has on it, so a keyword is enough here: extra words only narrow it down.
"""

from __future__ import annotations

import re

from src.domain.lookups import GameTopic

_TOPICS: dict[GameTopic, re.Pattern[str]] = {topic: re.compile(pattern, re.I) for topic, pattern in {
    GameTopic.RESULT: (
        r"^(?:so )?who(?: actually)? (?:won|lost)\b(?! (?:a|an|the first|the most|more|most)\b)|\b(?:which|what) (?:player|side|team) (?:won|lost)\b|\bhow did (?:the|this) (?:game|match|battle) (?:end|finish)|^did (?!.*\b(?:because|due|at|on|from|to)\b).{1,40} (?:win|lose)\b(?! (?:a|my|his|her|their|any)\b)|\bwho(?:['’]s| is| was) the (?:winner|loser)\b|\b(?:final|end) (?:score|result)\b"
        r"|\bwhat was the (?:score|result|outcome)\b|\bhow long\b.*\b(?:game|match|battle)\b|\bhow many turns\b(?:.*\b(?:game|match|battle)\b| (?:were|was|did (?:it|this|we|they))\b)"
        r"|\bhow many\b.*\b(?:left|alive|remain\w*|standing|survive\w*)\b|\bpok[eé]mon\b.*\b(?:were|was|still) (?:left|alive|standing)\b"
        r"|\bwho (?:was left\b(?! (?:on|in|at)\b)|survived\b)|\bforfeit|\bconced|\bsurrender|\bclose (?:game|match|battle)\b|\bwas it (?:a )?close\b|\bhow close\b|\bat the (?:very )?end\b"),
    GameTopic.KNOCKOUTS: (
        r"\b(?:first|last|final|next) (?:kos?|knockouts?|faint|pok[eé]mon to (?:go|faint|die|fall|be|get))\b|\bfirst blood\b"
        r"|\b(?:knocked out|ko\w*|fainted|died|lost)\b.*\bfirst\b|\border\b.*\b(?:faint|die|go down|ko|knock|fell|fall)|\b(?:list|all|every|each|show)\b.*\b(?:kos|knockouts|faints)\b"
        r"|\b(?:who|which|what) (?:pok[eé]mon )?(?:fainted|died|went down|was ko\w*|got ko\w*|were (?:ko\w*|knocked out))\b"
        r"|\b(?:who|which|what)\b.*\b(?:faint|die|go down)\w* (?:first|last)\b|\b(?:take|took|taking|get|got) the lead\b"
        r"|\bhow many (?:pok[eé]mon )?(?:did|have) .{1,40} (?:lose|lost)\b|\bhow many (?:kos|knockouts)\b"
        r"|\bwhen (?:did|was|were) (?:each|every|all|the|my|their)\b.*\b(?:faint|die|go down|ko\w*|knocked out)\b"),
    GameTopic.LEADS: (
        r"(?<!the )\bleads?\b(?! to\b)|\bthe leads\b|\bthe lead\b(?=.*\b(?:good|bad|matchup|pair|wrong|right)\b)|\b(?:at|on|in) the lead\b$"
        r"|\b(?:led|leading)\b|\bstart(?:ed)? (?:with|the game with)\b|\bopening\b|\bopened with\b|\bstart(?:ed|ing|s)? (?:the |this )?(?:game|battle|match|pok[eé]mon|pair)\b|\bsen[dt] out first\b|\bfirst two\b|\blead ?offs?\b"),
    GameTopic.BROUGHT: r"\b(?:bring|brought|bringing)\b|\bbench(?:ed)?\b|\bin (?:the )?back\b|\bback (?:two|2)\b|\b(?:left|leave|leaving) (?:out|behind|at home)\b|\bbackline\b|\bteam preview\b|\b(?:right|wrong|which|what|my|the|these|best) (?:four|4)\b|\b(?:pick(?:ed|s)?|select\w*|chose|choose)\b.*\b(?:four|4|pok[eé]mon|team)\b",
    GameTopic.SPEED: r"\btail ?wind|\btrick ?room\b|\bspeed control\b|\bcontrol\w* (?:the )?speed\b",
    GameTopic.WEATHER: r"\bweather\b|\bsun(?:ny|light)?\b|\brain(?:y|ing)?\b|\bsand(?:storm)?\b|\bsnow(?:ing)?\b|\bhail\b",
    GameTopic.TERRAIN: r"\bterrains?\b",
    GameTopic.SCREENS: r"\bscreens?\b|\breflect\b|\baurora veil\b",
    GameTopic.MEGA: r"\bmega\b|\bmegas\b|\bmega[- ]?evol",
    GameTopic.PROTECT: r"\bprotect(?:s|ed|ing|ion)?\b|\bdetect\b|\bblock(?:s|ed|ing)?\b|\b(?:wide|quick) guard\b|\bspiky shield\b|\bking['’]?s shield\b",
    GameTopic.SWITCHES: r"\bswitch(?:es|ed|ing)?\b|\bpivot(?:s|ed|ing)?\b|\bswap(?:s|ped|ping)?\b|\b(?:pull|call)(?:ed)? (?:it )?back\b",
    GameTopic.STATUS: r"\bstatus\b(?! moves?\b)|\bburn(?:ed|t|s)?\b|\bparaly[sz]\w*|\bpoison(?:ed|s)?\b|\basleep\b|\bfell asleep\b|\bput to sleep\b|\bfrozen\b|\bfroze\b",
    GameTopic.SETS: (
        r"\b(?:information|info)\b.*\breveal\w*|\breveal\w*\b.*\b(?:information|info)\b|\b(?:items?|abilit(?:y|ies)|moves|sets?)\b.*\b(?:opponent\w*|enem\w+|rival\w*|they|each|every|all|both|everyone|teams?)\b"
        r"|\b(?:opponent\w*|enemy\w*|rival\w*|they|their|each|every|all|both|everyone)\b.*\b(?:items?|abilit(?:y|ies)|moves|sets)\b"),
    GameTopic.LUCK: (
        r"\b(?:un)?luck(?:y|ily|ier)?\b|\brng\b|\bhax\b|\bcrits?\b|\bcritical(?:ly)? hits?\b|\bcritical\b$|\bcrit\w+\b"
        r"|\bmiss(?:ed|es)?\b.{0,20}\b(?:attacks?|moves?|hits?)\b|\b(?:attacks?|moves?|hits?)\b.{0,20}\bmiss(?:ed|es)?\b|\bmisses\b|\ba miss\b"),
    GameTopic.TOTALS: (
        r"\bmvp\b|\bcarried\b|\brank\w*\b.*\bpok[eé]mon\b|\bby damage\b|\b(?:most|least|more|highest|biggest) (?:useful|valuable|impactful|damage|kos|knockouts|work)\b"
        r"|\b(?:did|do|dealt|contributed) (?:the )?(?:most|least)\b|\bdead weight\b|\bmost (?:trouble|problems)\b|\b(?:did|do|does|contributed) (?:very |so )?(?:little|nothing)\b|\b(?:which|what|who)\b.*\buseless\b|\b(?:best|worst|strongest|weakest) (?:performer|performing|pok[eé]mon)\b"
        r"|\b(?:each|every|all(?: of)?(?: the| my)?) pok[eé]mon (?:do|did|contribute)\b|\bdamage\b.*\bby (?:each|every|all)\b|\bdamage (?:totals?|breakdown|chart|table)\b"),
}.items()}
# These list everything on their topic and say themselves that they do not judge it, so "useful" or "bad luck" is no judgement.
_SELF_CONTAINED = frozenset({GameTopic.LUCK, GameTopic.STATUS, GameTopic.TOTALS, GameTopic.KNOCKOUTS})
_ADVICE = re.compile(r"\b(?:should(?:n['’]t)?|could(?:n['’]t)?|would(?:n['’]t)?|why|how come|mistake|instead|better|wrong|mess(?:ed)? up|any way|blunder\w*|misplay\w*|avoid\w*|prevent\w*|too (?:early|late|soon|risky|greedy)|give up|gave up|sacrific\w*|(?:right|bad|good|correct) call|winnable|anticipat\w*|predict\w*|change my|play (?:them|this|him|her) again|play(?:ed)? around)\b", re.I)
_VERDICT = re.compile(
    r"\b(?:good|bad|badly|poorly|best|worst|worth|right|correct|matter(?:ed)?|too (?:much|many|early|late|soon|often|passive|aggressive)|enough|well|smart|"
    r"optimal|useful|effective(?:ly)?|useless|wasted?|risky|impact|affect(?:ed)?|decid\w+|cost|help(?:ed)?|deserved?|because|reason|important|"
    r"necessary|need(?:ed)? to|great|terrible|ok|okay|lose|lost|win|won|beat|beats|against|improve|advice|tips?|explain why|think)\b", re.I)
_REVIEW = re.compile(
    r"\b(?:los[et]|losing|loss|loser|w[io]n|winning|winner|play(?:s|ed|ing)?|misplays?|mistakes?|errors?|decisions?|choices?|chose|options?|review|"
    r"analy[sz]\w*|analysis|coach\w*|summar\w+|overview|recap|breakdown|explain|describe|walk me|turning point|key|moments?|important|"
    r"improve\w*|learn\w*|lessons?|advice|tips?|feedback|suggest\w*|thoughts?|opinion|rate|rating|grade|differently|different|adapt\w*|strategy|plan|"
    r"gameplan|happened|went|wrong|right|better|best|worst|worse|good|bad|well|should|could|critical|swing|throw|threw|comeback|badly|downhill|decisive|takeaways?|work on|why)\b", re.I)
_WHOLE = re.compile(
    r"\bcoach\w*|\b(?:los[et]|losing|won|win|winning)\b(?! (?:at|on|in) the lead)|\b(?:overall|summar\w+|overview|recap|review|differently|decisions|mistakes|"
    r"adapt\w*|plays|strategy|game ?plan)\b|\b(?:whole|entire|rest of the) (?:game|match|battle)\b", re.I)
_SUBJECT = re.compile(
    r"\b(?:games?|match|battle|replay|series|turns?|opponent|enemy|rival|pok[eé]mon|mons?|team\w*|moves?|attack\w*|damage|ko\w*|knock\w*|faint\w*|"
    r"abilit\w+|items?|hp|health|speed|vgc|showdown|meta\w*|regulation|format|tier|sets?|sweep\w*|setup|set up|position\w*|endgame|win condition\w*|"
    r"target\w*|double[- ]?(?:target\w*|up)|used?|using|hit|hits|kill\w*|died?|dead|threat\w*|counter\w*|status|burn\w*|sleep|paraly\w+|poison\w*|"
    r"flinch\w*|practi[cs]e|predict\w*|resist\w*|immun\w+|stat\w*|heal\w*|types?|priority|logs?|boost\w*|intimidat\w+|redirect\w*|forfeit\w*|time[rd]?)\b", re.I)

_RULE = re.compile(r"^\W*(?:what|how) (?:does|do|did) [\w' -]{2,40}? (?:do|work|mean)$", re.I)  # an ability or item by name
_GREETING = re.compile(r"\bgood (?:morning|afternoon|evening|night|day)\b", re.I)

HELP = """### The app did not recognize this question

This does not look like a question about this game or about Pokemon, so there is no analysis here. The app can answer questions such as:

- **The whole game:** "Why did I lose?", "What was the turning point?"
- **One moment:** "What happened on turn 2?", "Was turn 3 a mistake?"
- **One Pokemon:** "Why did it faint?", "What did it do?", "What item did it have?" (write the Pokemon's name)
- **Facts from the log:** "What were the leads?", "Who had Tailwind up?", "Was there any luck?"
- **Beyond this game:** "What counters this Pokemon?", "What does this Pokemon usually run?", "Which Pokemon should I replace?\""""


CERTAINTY = """### How sure this is

- **Certain:** everything taken from the battle log, such as the moves, the turns, the HP shown, the knockouts and the winner. You can check it in the replay.
- **Calculated:** damage and speed come from the damage calculator. The log does not show the EVs or nature of a Pokemon, and not always its item, so the app uses common sets for what is missing. A real set can differ.
- **Usage data:** what a Pokemon usually runs and what beats it are averages over many players, not facts about this game.
- **Not known:** what a player was thinking, and what would have happened after a different play.

Name the turn or the Pokemon you doubt, such as "What happened on turn 2?", and the app shows what the log has on it."""
_DOUBT = re.compile(
    r"^\W*(?:(?:and|but|ok|so)[, ]+)?(?:are you (?:really |absolutely )?(?:sure|certain)|is (?:that|this|it) (?:really )?(?:true|right|correct|accurate)"
    r"|how (?:do you know|sure are you|accurate (?:is|are))|(?:can|should) i trust)\b(?!.*\b(?:plays?|moves?|switch|leads?|call|choice)\b)", re.I)


def doubts_the_answer(question: str) -> bool:
    """Whether the user asks if an answer can be trusted."""
    return bool(_DOUBT.search(question))


def game_topics(question: str) -> tuple[GameTopic, ...]:
    """The topics a question names, at most three, in the order it names them."""
    found = [(match.start(), topic) for topic, pattern in _TOPICS.items() if (match := pattern.search(question))]
    return tuple(topic for _, topic in sorted(found, key=lambda entry: entry[0])[:3])


def asks_judgement(question: str, topics: tuple[GameTopic, ...] = ()) -> bool:
    """Whether the answer needs a view of the plays, which a list of facts does not give."""
    if _ADVICE.search(question):
        return True
    if topics and all(topic in _SELF_CONTAINED for topic in topics):
        return False
    text = _TOPICS[GameTopic.RESULT].sub(" ", question) if GameTopic.RESULT in topics else question
    return bool(_VERDICT.search(text))


def asks_shown_sets(question: str) -> bool:
    """What a whole team showed, not what it should or usually runs."""
    return bool(_TOPICS[GameTopic.SETS].search(question)) and not _ADVICE.search(question) and not _VERDICT.search(question) \
        and not re.search(r"\b(?:if|can|usual\w*|common\w*|popular|most|run|meta\w*|format|teammates?)\b", question, re.I)


def asks_review(question: str) -> bool:
    """Whether the words themselves ask how the game went or was played; an empty question asks for the review."""
    return not question.strip() or bool(_REVIEW.search(question))


def asks_whole_game(question: str) -> bool:
    """A topic or Pokemon named inside a question about the whole game does not narrow it."""
    return bool(_WHOLE.search(question))


def is_off_topic(question: str) -> bool:
    """No word about a game, a play or Pokemon. The caller checks the names of Pokemon, moves and players."""
    question = _GREETING.sub(" ", question)
    return not (_REVIEW.search(question) or _SUBJECT.search(question) or _RULE.search(question) or game_topics(question))
