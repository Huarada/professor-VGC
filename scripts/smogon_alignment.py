"""Compare advice in an answer with Smogon's Champions VGC analyses (ADR-149). Never imports ``src``."""

from __future__ import annotations

import hashlib
import html
import re
from collections import defaultdict
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from enum import Enum
from itertools import takewhile
from typing import Any

_CHECKS, _PARTNERS = "Checks and Weaknesses", "Good Partners"
_REGIONS = {"Hisui": "Hisuian", "Alola": "Alolan", "Galar": "Galarian", "Paldea": "Paldean"}
_ONE_ENTRY = ("Floette", "Maushold", "Vivillon")  # Smogon writes the plain name for every forme of these
_CONDITIONS = {name: re.compile(pattern) for name, pattern in {
    "rain": r"(?<!Make It )(?<!Make it )\b[Rr]ain\b|\bDrizzle\b", "sun": r"\bsun\b|\bDrought\b", "sand": r"\b[Ss]and\b(?! Force)", "snow": r"\bsnow\b", "Trick Room": r"\bTrick Room\b",
    "Tailwind": r"\bTailwind\b", "Choice Scarf": r"\bChoice Scarf\b", "Fake Out": r"\bFake Out\b", "Intimidate": r"\bIntimidate\b",
    "redirection": r"\b(?:Rage Powder|Follow Me|redirect\w*)\b", "Encore": r"\bEncore\b", "Wide Guard": r"\bWide Guard\b"}.items()}
# What stands before the name: the target hits that Pokemon, or it is somebody's ally.
_ATTACKED = r"\b(?:can|could|will|always) (?:outspeed and )?(?:hit|break|OHKO|2HKO|KO)\b(?:(?! it\b| with\b| from\b)[^,;])*|\b(?:attacking|pressuring|targets like|targets such as)\b[^,;]*"
_ANSWERS_BACK = r"\bwhile (?:these|they|both)\b[^.]*\bthreaten"
# How the first item about partners opens in an analysis that has no title over its checks (ADR-159).
_PARTNER = re.compile(r"(?<!its )(?<!their )(?<!its common )(?<!'s )\b(?:[Pp]artners?|[Tt]eammates?|Allies)\b|\b[Pp]air(?:s|ing)?\b|\bsynergy with\b|\bappreciates?\b|\bbenefits? from\b|\bsupports\b"
                      r"|\bincredible with\b|\bworks well\b|\bcrucial to\b|\bgreat utility for\b|\bvaluable to\b|\bfor them\b|\bactivates\b|\bforms? an? [^,;]*\bcore\b")
_ALLY = r"\b(?:ally|allies|partners?|teammates?)\b(?: (?:like|such as))?[^,;.]*|\byour own "


@dataclass(frozen=True)
class Threat:
    """One sentence in which the target's own analysis names a Pokemon as a problem."""

    sentence: str
    mega: bool
    """Whether it names the Mega of the threat."""
    target_mega: bool
    """Whether that set's analysis is about the target's own Mega."""
    conditions: tuple[str, ...]
    letters: tuple[str, str] = ("", "")
    """The X, Y or Z of the target's Mega and of the threat's, when the text gives one."""


def _entry(species: str) -> str:
    """The species an analysis is filed under, for formes that share one."""
    base, _, forme = species.partition("-")
    return base if base in _ONE_ENTRY and forme != "Eternal" else species


def _name(species: str) -> str:
    """The name Smogon's text uses for a team preview name, as a pattern."""
    base, _, forme = species.partition("-")
    if forme in _REGIONS:
        return rf"\b{_REGIONS[forme]} {re.escape(base)}(?![\w])"
    plain = base if base in _ONE_ENTRY or forme == "M" else species
    return rf"(?<!Hisuian )(?<!Alolan )(?<!Galarian )(?<!Paldean )(?<![\w-]){re.escape(plain)}(?!\w)(?!-(?!M\b))"


def _plain(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html.unescape(text))).strip(" :")


def untitled(description: str) -> tuple[str, str]:
    """What threatens it, then its partners, in an analysis with no title over the two: the first item about partners starts the second.
    Neither is given when no item is about partners: a partner read as a threat is worse than a threat not read."""
    tips = description.partition("<h4>Usage Tips</h4>")[2] or description.partition("<h4>Teambuilding</h4>")[2]
    items = [_plain(item) for item in re.findall(r"<li>(.*?)</li>", tips, re.S)]
    checks = list(takewhile(lambda item: not _PARTNER.search(re.split(r"(?<=[.!?])\s", item)[0]), items))
    return (" ".join(checks), " ".join(items[len(checks):])) if len(checks) < len(items) else ("", "")


def _checks(description: str) -> str:
    _, start, rest = description.partition(_CHECKS)
    return _plain(rest.partition(_PARTNERS)[0]) if start else untitled(description)[0]


def unread(analyses: dict[str, Any]) -> list[str]:
    """The analyses in which no text about threats was found: their silence says nothing."""
    return [name for name in analyses if not _sentences(name, analyses)]


def _sentences(target: str, analyses: dict[str, Any]) -> dict[str, tuple[bool, str]]:
    """Every sentence under the target's checks, whether that set is the target's Mega, and its X, Y or Z."""
    found: dict[str, tuple[bool, str]] = {}
    for entry in analyses.get(_entry(target), {"sets": {}})["sets"].values():
        if text := _checks(entry["description"]):
            base = target.partition("-")[0]
            mega = 2 * text.count(f"Mega {base}") > text.count(base)  # a plain set can still name the Mega as a threat
            letters = re.findall(rf"Mega {base} ([XYZ])\b", text)
            letter = max(letters, key=letters.count) if mega and letters else ""
            found |= {sentence: (mega, letter) for sentence in re.split(r"(?<=[.!?])\s+(?=[A-Z])", text)}
    return found


def threats(target: str, by: str, analyses: dict[str, Any]) -> tuple[Threat, ...]:
    """The sentences under the target's checks that name ``by`` as a problem for it; none for a mirror match."""
    if target.partition("-Mega")[0] == by.partition("-Mega")[0]:
        return ()
    name, own, found = _name(by), re.compile(rf"\bit\b|{_name(target)}"), []
    for sentence, (target_mega, letter) in _sentences(target, analyses).items():
        named = re.search(name, sentence)
        if named is None or re.search(rf"(?:{_ATTACKED}){name}", sentence) and not re.search(_ANSWERS_BACK, sentence[named.end():]):
            continue
        if re.search(rf"(?:{_ALLY}){name}", sentence) and not own.search(sentence[named.end():]):
            continue
        mega, other = sentence[:named.start()].endswith("Mega "), re.match(r" ([XYZ])\b", sentence[named.end():])
        found.append(Threat(sentence, mega, target_mega, tuple(kind for kind, pattern in _CONDITIONS.items() if pattern.search(sentence)),
                            (letter, other[1] if mega and other else "")))
    return tuple(found)


class Verdict(Enum):
    ALIGNED = "aligned"
    CONTRADICTS = "contradicts"
    SILENT = "Smogon does not say"


@dataclass(frozen=True)
class Claim:
    """What an answer says about two Pokemon one on one: the first "beats", "loses" to or is "even" with the second."""

    first: str
    result: str
    second: str


@dataclass(frozen=True)
class Finding:
    claim: Claim
    verdict: Verdict
    evidence: tuple[Threat, ...]


_NAMES = r"[A-Z][^;:*]*?"  # "Whimsicott, Staraptor and Mr. Rime"
_WORDS = {"beats": "beats", "loses to": "loses", "is even with": "even", "neither surely against": "even"}
_LINE = re.compile(r"- (?:Brought|Left out): (.+?) ((?:beats|loses to|is even with) .+)\.$", re.M)
_PLAN = re.compile(r"Plan for .+?'s (.+?) next time\.(.*)")
_LOSING = re.compile(rf"\*\*Lose one on one to (.+?):\*\* ({_NAMES})\. ")
_OPTION = re.compile(r"- \*\*(.+?)\*\*: beats? (.+?) (?:in [\d.]+%|by the engine's hit counts)")
_OTHERS = re.compile(r"- Against the others \(engine, one on one\): (.+)\.$")
_BROUGHT = re.compile(r"### Pokemon that beat (.+)")
_ASKED = re.compile(r"### (?:Player [AB]'s )?(.+?) against (?:Player [AB]'s )?(.+?), one on one$", re.M)
_AHEAD = re.compile(r"\*\*Result:\*\* (?:With these sets|By the hit counts and speed alone), (?:Player [AB]'s )?(.+?) (?:wins if|is ahead,)")


def _split(names: str) -> list[str]:
    return [name.removesuffix(" (left out this game)") for name in re.split(r", | and ", names)]


def _verdicts(first: str, text: str) -> list[Claim]:
    """"beats A and B; loses to C" as claims."""
    return [Claim(first, _WORDS[word], name) for part in text.split("; ") for word in _WORDS if part.startswith(f"{word} ")
            for name in _split(part.removeprefix(f"{word} "))]


def claims_in(answer: str) -> tuple[Claim, ...]:
    """Every one-on-one an answer states, in the formats the app prints."""
    found = [claim for first, text in _LINE.findall(answer) for claim in _verdicts(first, text)]
    for threat, text in _PLAN.findall(answer):
        good, bad = re.search(rf"by the engine, ({_NAMES}) beats? it\.", text), re.search(rf"Keep away from it: ({_NAMES})\. These", text)
        found += [Claim(name, result, threat) for match, result in ((good, "beats"), (bad, "loses")) if match for name in _split(match[1])]
    found += [Claim(name, "loses", threat) for threat, names in _LOSING.findall(answer) for name in _split(names)]
    option = ""
    for line in answer.split("\n"):
        if stated := _OPTION.match(line):
            option = stated[1]
            found.append(Claim(option, "beats", stated[2]))
        elif option and (others := _OTHERS.search(line)):
            found += _verdicts(option, others[1])
    if asked := _BROUGHT.search(answer):
        for words, result in (("ahead of it", "beats"), ("behind it", "loses"), ("neither", "even")):
            if group := re.search(rf"[:;] {words}: ({_NAMES})(?:;|\.$)", answer, re.M):
                found += [Claim(name, result, asked[1].strip()) for name in _split(group[1])]
    if pair := _ASKED.search(answer):
        ahead = _AHEAD.search(answer)
        found.append(Claim(pair[1], "even" if ahead is None else "beats" if ahead[1] == pair[1] else "loses", pair[2]))
    return tuple(dict.fromkeys(found))


def disputed(answer: str) -> frozenset[Claim]:
    """The claims about an option on which the answer itself says that the usage data and the engine disagree."""
    return frozenset(Claim(stated[1], "beats", stated[2]) for line in answer.split("\n") if "the usage data and the engine disagree" in line and (stated := _OPTION.match(line)))


def opposites(told: Iterable[tuple[str, Claim]], shared: frozenset[str] = frozenset()) -> dict[tuple[str, str], tuple[set[str], set[str]]]:
    """The pairs, in order of name, for which some answers name the first as the winner and others the second, with those answers.

    A pair of ``shared`` species is left out: with both on both teams, it is two one-on-ones."""
    winners: dict[tuple[str, str], tuple[set[str], set[str]]] = defaultdict(lambda: (set(), set()))
    for answer, claim in told:
        if claim.result != "even" and not {claim.first, claim.second} <= shared:
            one, two = sorted((claim.first, claim.second))
            winner = claim.first if claim.result == "beats" else claim.second
            winners[one, two][winner != one].add(answer)
    return {pair: sides for pair, sides in winners.items() if all(sides)}


def _is_forme(species: str, mega: bool, letter: str, megas: frozenset[str]) -> bool:
    """Whether the text is about the forme the game had: the base one, its Mega, or that one of its two Megas."""
    other = letter and any(f"{species} {each}" in megas for each in "XYZ") and f"{species} {letter}" not in megas
    return mega == (species in megas) and not other


def _said(target: str, by: str, analyses: dict[str, Any], megas: frozenset[str]) -> tuple[Threat, ...]:
    """The threats that are about the formes seen in the game."""
    return tuple(threat for threat in threats(target, by, analyses)
                 if _is_forme(by, threat.mega, threat.letters[1], megas) and _is_forme(target, threat.target_mega, threat.letters[0], megas))


def judge(claim: Claim, analyses: dict[str, Any], megas: frozenset[str] = frozenset()) -> Finding:
    """``megas`` are the Pokemon that Mega Evolved in the game: a sentence about a Mega says nothing about the base forme."""
    against, in_favour = _said(claim.first, claim.second, analyses, megas), _said(claim.second, claim.first, analyses, megas)
    if claim.result == "even" or bool(against) == bool(in_favour):
        return Finding(claim, Verdict.SILENT, against + in_favour)
    agrees = bool(in_favour) == (claim.result == "beats")
    return Finding(claim, Verdict.ALIGNED if agrees else Verdict.CONTRADICTS, against + in_favour)


@dataclass(frozen=True)
class Rates:
    """How often the app says a Pokemon beats the ones that name it a threat, and the ones that do not."""

    pairs: int
    agrees: float
    disagrees: float
    base_agrees: float
    base_disagrees: float


def rates(told: Iterable[tuple[Claim, frozenset[str]]], analyses: dict[str, Any]) -> Rates:
    """The base is the same Pokemon against analysed targets that do not name it, or a strong one would look like agreement.
    Each pair counts once, however many games it was in."""
    seen: dict[tuple[str, str, bool], list[int]] = defaultdict(list)
    silent = set(unread(analyses))
    for claim, megas in told:
        score = {"beats": 1, "loses": -1, "even": 0}[claim.result]
        for target, by, result in ((claim.first, claim.second, -score), (claim.second, claim.first, score)):
            if _entry(target) in analyses and _entry(target) not in silent and not _said(by, target, analyses, megas):
                seen[target, by, bool(_said(target, by, analyses, megas))].append(result)
    named: dict[str, list[tuple[float, float]]] = defaultdict(list)
    base: dict[str, list[tuple[float, float]]] = defaultdict(list)
    for (_, by, is_named), results in seen.items():
        (named if is_named else base)[by].append((results.count(1) / len(results), results.count(-1) / len(results)))
    both = [by for by in named if by in base]
    pairs = sum(len(named[by]) for by in both)
    if not pairs:
        return Rates(0, 0.0, 0.0, 0.0, 0.0)

    def share(rows: dict[str, list[tuple[float, float]]], side: int) -> float:
        """Each threat weighs as many pairs as name it, in both groups."""
        return sum(len(named[by]) * sum(row[side] for row in rows[by]) / len(rows[by]) for by in both) / pairs

    return Rates(pairs, share(named, 0), share(named, 1), share(base, 0), share(base, 1))


_NOISE = 0.02  # the games are fixed, but new usage data moves a few pairs
DECISIONS = {
    "app_wrong": "the app is wrong and not fixed yet", "app_fixed": "the app was wrong and is fixed: it must not come back",
    "effect": "Smogon means an effect that damage one on one leaves out, such as Fake Out, Encore or redirection", "condition": "true only under weather, speed control or an item",
    "misread": "the sentence does not call it a threat"}


@dataclass(frozen=True)
class Review:
    """A person's decision on one contradiction. It holds only while Smogon's sentences stay the same."""

    winner: str
    loser: str
    sentences: str
    decision: str
    note: str

    def __post_init__(self) -> None:
        if self.decision not in DECISIONS:
            raise ValueError(f"Unknown decision {self.decision!r}; use one of {', '.join(DECISIONS)}")

    @classmethod
    def of(cls, finding: Finding, decision: str, note: str) -> Review:
        return cls(*_key(finding), decision, note)


def _key(finding: Finding) -> tuple[str, str, str]:
    """Who the app says wins, who loses, and a digest of the sentences against it."""
    claim = finding.claim
    winner, loser = (claim.first, claim.second) if claim.result == "beats" else (claim.second, claim.first)
    return winner, loser, hashlib.sha1("".join(sorted(threat.sentence for threat in finding.evidence)).encode()).hexdigest()[:12]


def _contradictions(findings: Sequence[Finding]) -> dict[tuple[str, str, str], Finding]:
    """Each contradiction once, in the order found."""
    found: dict[tuple[str, str, str], Finding] = {}
    for finding in findings:
        if finding.verdict is Verdict.CONTRADICTS:
            found.setdefault(_key(finding), finding)
    return found


def open_contradictions(findings: Sequence[Finding], reviews: Sequence[Review]) -> tuple[Finding, ...]:
    """The contradictions nobody has decided on, each once."""
    decided = {(review.winner, review.loser, review.sentences) for review in reviews}
    return tuple(finding for key, finding in _contradictions(findings).items() if key not in decided)


def returned_errors(findings: Sequence[Finding], reviews: Sequence[Review]) -> tuple[Finding, ...]:
    """Errors of the app that were fixed and are back, whatever Smogon's sentences are now, unless another decision covers these sentences."""
    fixed = {(review.winner, review.loser) for review in reviews if review.decision == "app_fixed"}
    other = {(review.winner, review.loser, review.sentences) for review in reviews if review.decision != "app_fixed"}
    return tuple(finding for key, finding in _contradictions(findings).items() if key[:2] in fixed and key not in other)


def megas_in(log: str) -> frozenset[str]:
    """The Pokemon that Mega Evolved, by their team preview name, and again with the letter of the stone: "Raichu", "Raichu Y"."""
    found = re.findall(r"^\|-mega\|[^|]+\|([^|\n]+)\|(?:[^|\n]+ ([XYZ])$)?", log, re.M)
    return frozenset(name for species, letter in found for name in (species, f"{species} {letter}" if letter else species))


def both_teams(log: str) -> frozenset[str]:
    """The species that each team has."""
    one, two = (set(re.findall(rf"^\|poke\|{side}\|([^,|\n]+)", log, re.M)) for side in ("p1", "p2"))
    return frozenset(one & two)


def two_formes(log: str) -> frozenset[str]:
    """The species on both teams that did not end in the same forme: an answer names only the species, so its text cannot be chosen."""
    stones = {side: dict(re.findall(rf"^\|-mega\|{side}[^|]*\|([^|\n]+)\|([^|\n]+)", log, re.M)) for side in ("p1", "p2")}
    return frozenset(name for name in both_teams(log) if stones["p1"].get(name) != stones["p2"].get(name))


def worse(now: Rates, before: Rates) -> str:
    """Why the advice moved away from Smogon since the stored run, or ""."""
    lift, was = now.agrees - now.base_agrees, before.agrees - before.base_agrees
    if now.pairs < before.pairs * 0.9:
        return f"only {now.pairs} pairs were compared, against {before.pairs}"
    return f"agreement above the base rate fell from {was:.1%} to {lift:.1%}" if lift < was - _NOISE else ""
