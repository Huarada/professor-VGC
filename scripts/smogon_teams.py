"""Compare partners, sets and roles with Smogon's Champions VGC analyses (ADR-158). Never imports ``src``.

One-on-ones are compared in ``smogon_alignment``. Smogon recommends partners and never lists bad ones, so a partner is
only ever "named" or "not named", and the share is read against how often the same Pokemon is named for others.
"""

from __future__ import annotations

import html
import re
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from scripts.smogon_alignment import _entry, _name, untitled

_SECTION, _NEXT = "Good Partners", re.compile(r"Checks and Weaknesses|How to Overcome")
_STATS = {"HP": "hp", "Atk": "atk", "Def": "def", "SpA": "spa", "SpD": "spd", "Spe": "spe"}
# Before the first name: the sentence is then about the target, or about a foe.
_FOES = re.compile(r"\b(?:it|its|they|foes?|opposing|opponents?|against|threats?|threaten\w*|beats?|handles?|pressures?|hits?|stop(?:s|ping)?|when|if)\b", re.I)
_BEATEN = re.compile(r"[^.;]{0,60}?\b(?:is|are) (?:all |also |both )?(?:threatened|checked|handled|pressured|removed|beaten|hit|stopped)\b")
_PAIRED = re.compile(r"\b(?:pairs?(?: \w+)?|paired|works?(?: \w+)?|synergi[sz]es?(?: \w+)?|fits?(?: \w+)?) (?:with|alongside)\b|\b(?:alongside|next to)\b")
_JOINED = re.compile(r"\s*(?:,\s*(?:and\b|or\b)?|and\b|or\b)\s*(?:Mega )?")
_TEXT_ROLES: dict[str, tuple[str, str, str]] = {  # role: moves that do it, words of a set's name, words of the text
    "trick_room": (r"Trick Room", r"Trick Room", r"sets? (?:up )?Trick Room"),
    "speed_control": (r"Tailwind|Icy Wind|Electroweb|Trick Room|Thunder Wave|Scary Face|Bulldoze|Quash", r"Tailwind", r"speed control|Icy Wind|Tailwind"),
    "redirection": (r"Follow Me|Rage Powder", r"Redirection", r"redirect"),
    "screens": (r"Aurora Veil|Reflect|Light Screen", r"Screens|Veil", r"screens|Aurora Veil"),
    "fake_out": (r"Fake Out", r"Fake Out", r"Fake Out"),
    "pivot": (r"Parting Shot|U-turn|Volt Switch|Flip Turn|Teleport|Chilly Reception|Baton Pass", r"Pivot", r"\bpivot"),
    "safe_swapper": (r"Parting Shot|U-turn|Volt Switch|Flip Turn|Teleport|Chilly Reception|Baton Pass", r"Pivot", r"\bpivot"),
    "sweeper": (r"Dragon Dance|Swords Dance|Nasty Plot|Calm Mind|Shell Smash|Quiver Dance|Bulk Up|Clangorous Soul|Coil|Tail Glow", r"Sweeper|Setup|Bulk Up", r"\bsets? up\b.{0,30}(?:Dance|Plot|Mind|Smash|Up)"),
    "perish_trap": (r"Perish Song", r"Perish", r"Shadow Tag|Arena Trap|Magnet Pull|Perish"),
    "hyper_offense": (r"(?!)", r"Attack|Sweeper|Offen[sc]|Cannon|Killer|Scarf|Sash|Life Orb", r"hyper offen[sc]e"),
}


def _plain(text: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", text))).strip()


def partners(target: str, analyses: Mapping[str, Any]) -> dict[str, str]:
    """The Pokemon that Smogon recommends next to ``target``, each with the first sentence that says so."""
    found: dict[str, str] = {}
    patterns = {name: re.compile(_name(name)) for name in analyses if name.partition("-Mega")[0] != target.partition("-Mega")[0]}
    own = re.compile(_name(target.partition("-Mega")[0]))
    for entry in analyses.get(_entry(target), {"sets": {}})["sets"].values():
        _, start, rest = _plain(entry["description"]).partition(_SECTION)
        if not start:
            rest = untitled(entry["description"])[1]
        section = re.sub(r"^\s*(?:and Synergies)?\s*:?\s*", "", _NEXT.split(rest)[0])
        for sentence in re.split(r"(?<=[.!?])\s+(?=[A-Z])", section):
            for name in _subjects(sentence, patterns, own):
                found.setdefault(name.partition("-Mega")[0], sentence)
    return found


def _subjects(sentence: str, patterns: Mapping[str, re.Pattern[str]], own: re.Pattern[str]) -> list[str]:
    """The first Pokemon named and those joined to it, unless the sentence is about the target or a foe."""
    itself = own.search(sentence)
    paired = _PAIRED.search(sentence)
    start = paired.end() if paired and itself and itself.start() < paired.start() else 0
    marks = sorted((match.start(), match.end(), name) for name, pattern in patterns.items() for match in pattern.finditer(sentence, start))
    if not marks:
        return []
    begin, end, name = marks[0]
    if not start and (_FOES.search(sentence[:begin]) or (itself and itself.start() < begin)):
        return []
    names = [name]
    for later, finish, other in marks[1:]:
        if not _JOINED.fullmatch(sentence[end:later]):
            break
        names, end = [*names, other], finish
    return [] if _BEATEN.match(sentence[end:]) and not start else names


@dataclass(frozen=True)
class Share:
    """How often Smogon names the partners the app gives, and how often it names the same ones for other Pokemon."""

    pairs: int
    named: float
    base: float


def share_above_base(said: Mapping[str, Sequence[str]], named: Mapping[str, Mapping[str, str]]) -> Share:
    rows = [(partner in named[target], [partner in names for other, names in named.items() if other not in (target, partner)])
            for target, given in said.items() if target in named for partner in given]
    if not rows:
        return Share(0, 0.0, 0.0)
    return Share(len(rows), sum(hit for hit, _ in rows) / len(rows), sum(sum(others) / max(1, len(others)) for _, others in rows) / len(rows))


@dataclass(frozen=True)
class SetClaim:
    """What an answer says one Pokemon usually runs, most common first, with the shares in percent."""

    species: str
    source: str
    items: dict[str, float]
    moves: dict[str, float]
    nature: str
    points: dict[str, int]


def sets_in(answer: str) -> tuple[SetClaim, ...]:
    """Every set printed as usage data."""
    found = []
    for species, source, body in re.findall(r"\*\*(\S.*?): [^*]*?tier[^*]*\*\* \((\S+)\)\n((?:- .+\n?)+)", answer):
        lines = dict(re.findall(r"- ([\w ]+): (.+)", body))
        items, moves = ({name: float(share) for name, share in re.findall(r"([^,%]+?) ([\d.]+)%(?:, |$)", lines.get(kind, ""))} for kind in ("Items", "Moves"))
        spread = re.match(r"(\w+) \((.+?)\)", lines.get("Most common spreads", ""))
        points = {_STATS[stat]: int(value) for value, stat in re.findall(r"(\d+) (\w+)", spread[2])} if spread else {}
        found.append(SetClaim(species, source, items, moves, spread[1] if spread else "", points))
    return tuple(found)


@dataclass(frozen=True)
class SetComparison:
    """Each part is "recommended" (in a set), "named in the text" or "not named"."""

    claim: SetClaim
    item: str
    moves: dict[str, str]
    nature: str
    points_apart: int | None
    """Stat points to move to reach the closest recommended spread."""
    missing_items: tuple[str, ...]


def _flat(value: Any) -> list[Any]:
    return [each for part in value for each in _flat(part)] if isinstance(value, list) else [value]


def _is_stone(item: str) -> bool:
    return re.search(r"ite(?: [XYZ])?$", item) is not None and item != "Eviolite"


def _own_sets(claim: SetClaim, sets: Mapping[str, Any]) -> list[dict[str, Any]]:
    """The recommended sets of the same forme: a Mega's hold its stone, with the same X, Y or Z."""
    base, mega, letter = claim.species.partition("-Mega")
    rows = [*sets.get(_entry(base), {}).values(), *(sets.get(claim.species, {}).values() if mega else ())]
    return [row for row in rows if any(_is_stone(item) == bool(mega) and (not mega or (re.search(r"(?: ([XYZ]))?$", item) or [""])[1] == (letter[-1:] or None)) for item in _flat(row["item"]))]


def compare_sets(claim: SetClaim, sets: Mapping[str, Any], analyses: Mapping[str, Any]) -> SetComparison | None:
    """The most common item, four moves, nature and spread against Smogon's sets; None when it has none for this forme."""
    rows = _own_sets(claim, sets)
    if not rows or not claim.items:
        return None
    text = " ".join(_plain(entry["description"]) for entry in analyses.get(_entry(claim.species.partition("-Mega")[0]), {"sets": {}})["sets"].values())

    def verdict(value: str, kind: str) -> str:
        if value in {each for row in rows for each in _flat(row.get(kind, []))}:
            return "recommended"
        return "named in the text" if re.search(rf"\b{re.escape(value)}\b", text) else "not named"

    spreads = [spread for row in rows for spread in _flat(row["evs"])]
    apart = [sum(abs(claim.points.get(stat, 0) - spread.get(stat, 0)) for stat in _STATS.values()) // 2 for spread in spreads]
    recommended = dict.fromkeys(item for row in rows for item in _flat(row["item"]) if _is_stone(item) == ("-Mega" in claim.species))
    return SetComparison(claim, verdict(next(iter(claim.items)), "item"), {move: verdict(move, "moves") for move in list(claim.moves)[:4]},
                         verdict(claim.nature, "nature"), min(apart) if claim.points and apart else None,
                         tuple(item for item in recommended if item not in claim.items))


def role_problems(species: str, tags: Iterable[str], sets: Mapping[str, Any], analyses: Mapping[str, Any]) -> list[str]:
    """The role tags that nothing in Smogon's sets, set names or text supports."""
    entry = _entry(species)
    rows = sets.get(entry, {})
    moves = "|".join(str(move) for row in rows.values() for move in _flat(row["moves"]))
    text = " ".join(_plain(row["description"]).partition("Checks and Weaknesses")[0] for row in analyses.get(entry, {"sets": {}})["sets"].values())
    found = []
    for tag in tags:
        by_move, by_name, by_text = _TEXT_ROLES[tag]
        if not (re.search(by_move, moves) or re.search(by_name, "|".join(rows)) or re.search(by_text, text)):
            found.append(tag)
    return found


def options_in(answer: str) -> list[str]:
    """The replacements that the "which Pokemon should I change" answer suggests."""
    return re.findall(r"^- \*\*(.+?)\*\*: beats? ", answer, re.M)


def teams_in(log: str) -> dict[str, list[str]]:
    """Each player's team preview."""
    players = dict(re.findall(r"^\|player\|(p[12])\|([^|\n]+)", log, re.M))
    teams: dict[str, list[str]] = {name: [] for name in players.values()}
    for side, species in re.findall(r"^\|poke\|(p[12])\|([^,|\n]+)", log, re.M):
        teams[players[side]].append(species.removesuffix("-*"))
    return teams
