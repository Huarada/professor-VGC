"""Chaos usage-stats adapter (the probabilistic metagame feed).

Builds a ``MetaContext`` from a Chaos repository: the ideal (highest cutoff)
tier for suggestions, the match's own rating bracket, and same-game
regulation fallback for missing species. Chaos stores EVs divided by 8
(``"Bold:32/0/32/2/0/0"``).
"""

from __future__ import annotations

import math
from collections import Counter
from pathlib import Path
from typing import Any, Callable, Sequence

from src.adapters.chaos.chaos_repository import ChaosRepository, ChaosRepositoryLike
from src.adapters.chaos.species_normalize import normalize_species
from src.domain.exceptions import ConfigurationError
from src.domain.models import CounterStat, MetaContext, PokemonMetaSummary, StatSpread, TeamFit
from src.domain.regulation import Regulation, RegulationRoster, with_mega_bases

_EV_MULTIPLIER = 8
_STAT_LABELS = ("HP", "Atk", "Def", "SpA", "SpD", "Spe")
_STAT_FIELDS = ("hp", "atk", "def", "spa", "spd", "spe")
_FIT_USAGE = 0.03  # a rarer Pokemon has too few teams to say what it is played with (ADR-159)
_FIT_TEAMS = 20  # weighted teams a teammate needs before its table is read
_MEGAS = ("-Mega", "-Mega-X", "-Mega-Y", "-M-Mega")
_FIT_READS = 24  # candidates whose own usage is read, one document each in Firestore


class ChaosAdapter:
    """MetaStatsProvider over local Chaos files or any ``ChaosRepositoryLike``
    (e.g. Firestore).
    """

    def __init__(
        self,
        path: str | Path | None = None,
        top_n: int = 3,
        reg_fallback_depth: int = 3,
        *,
        repository: ChaosRepositoryLike | None = None,
    ) -> None:
        self._top_n = max(1, int(top_n))
        if repository is not None:
            self._repo: ChaosRepositoryLike = repository
        elif path is not None:
            self._repo = ChaosRepository(path, reg_fallback_depth=reg_fallback_depth)
        else:
            raise ConfigurationError("ChaosAdapter requires either `path` or `repository`")
        # Back-compat attribute used by some callers/tests.
        self.metagame = self._repo.default_metagame()

    # -- extraction helpers --------------------------------------------- #

    def legal_species(self, format_id: str) -> frozenset[str]:
        """Species with usage data in ``format_id``'s own tiers (never another format's)."""
        return self._repo.legal_species(format_id)

    def roster(self, format_id: str) -> RegulationRoster:
        """Satisfies :class:`~src.domain.interfaces.RegulationCatalog`."""
        regulation = Regulation.from_format(format_id)
        known: set[str] = set()
        if regulation is not None:
            for metagame in self._repo.metagames():
                other = Regulation.from_format(metagame)
                if other is not None and other.family == regulation.family:
                    known.update(self._repo.legal_species(metagame))
        legal = with_mega_bases(self._repo.legal_species(format_id))
        return RegulationRoster(legal=legal, known=frozenset(known))

    @property
    def rejected_tiers(self) -> dict[str, str]:
        """Tiers the repository refused (their data names another format)."""
        return self._repo.rejected_tiers

    @staticmethod
    def _parse_spread(spread_str: str) -> tuple[str, list[int]] | None:
        """``"Bold:32/0/32/2/0/0"`` -> (nature, real 0-252 EVs); None if malformed."""
        try:
            nature, evs = spread_str.split(":")
            values = [int(component) * _EV_MULTIPLIER for component in evs.split("/")]
        except (ValueError, AttributeError):
            return None
        if len(values) != len(_STAT_LABELS):
            return None
        return nature, values

    def _spread_text(self, spread_str: str) -> str:
        """Champions stat points (0-32), as players write them; only the engine's input is in the EV scale (ADR-041)."""
        parsed = self._parse_spread(spread_str)
        if parsed is None:
            return spread_str
        nature, values = parsed
        body = " / ".join(f"{v // _EV_MULTIPLIER} {label}" for v, label in zip(values, _STAT_LABELS))
        return f"{nature} ({body})"

    def _structured_top_spread(
        self, spreads: list[tuple[str, Any]]
    ) -> tuple[str | None, StatSpread | None]:
        """The single most-used spread, machine-readable, for calc back-fill."""
        for spread_str, _weight in spreads:
            parsed = self._parse_spread(spread_str)
            if parsed is None:
                continue
            nature, values = parsed
            return nature, StatSpread(**dict(zip(_STAT_FIELDS, values)))
        return None, None

    @staticmethod
    def _category_weight(mapping: dict[str, Any]) -> float:
        """The weight of every set, from a category with exactly one value per set
        (abilities or items). Never "Raw count", an unrelated, unweighted figure in
        real dumps, and never the moves' own total, which counts each set four times.
        """
        total = sum(
            float(value) for value in mapping.values() if isinstance(value, (int, float))
        )
        return total or 1.0

    @staticmethod
    def _top_items(mapping: dict[str, Any], count: int, weight: float) -> dict[str, float]:
        ordered = sorted(mapping.items(), key=lambda kv: kv[1], reverse=True)[:count]
        return {key: round(float(value) / weight, 3) for key, value in ordered if key}

    def _summarize(
        self, mon_data: dict[str, Any], source: str, count: int
    ) -> PokemonMetaSummary:
        abilities = mon_data.get("Abilities", {})
        items = mon_data.get("Items", {})
        moves_map = mon_data.get("Moves", {})
        moves = sorted(moves_map.items(), key=lambda kv: kv[1], reverse=True)[: count + 2]
        spreads = sorted(
            mon_data.get("Spreads", {}).items(), key=lambda kv: kv[1], reverse=True
        )[:count]
        counters = sorted(
            mon_data.get("Checks and Counters", {}).items(),
            key=lambda kv: kv[1].get("p", 0),
            reverse=True,
        )[:count]
        top_spread_nature, top_spread_evs = self._structured_top_spread(spreads)
        move_weight = self._category_weight(abilities)  # the share of sets with the move (ADR-104)
        return PokemonMetaSummary(
            top_abilities=self._top_items(abilities, count, self._category_weight(abilities)),
            top_items=self._top_items(items, count, self._category_weight(items)),
            top_moves={k: round(float(v) / move_weight, 3) for k, v in moves if k},
            top_spreads=[self._spread_text(sp) for sp, _ in spreads],
            top_spread_nature=top_spread_nature,
            top_spread_evs=top_spread_evs,
            threats_winrate={n: round(float(p.get("p", 0.0)), 2) for n, p in counters},
            usage=round(float(mon_data["usage"]), 4) if mon_data.get("usage") is not None else None,
            source=source,
        )

    # -- public API ------------------------------------------------------ #

    def get_pokemon_summary(
        self, pokemon_name: str, top_n: int | None = None, *, metagame: str | None = None
    ) -> PokemonMetaSummary:
        """Top-N summary from the ideal tier, with regulation fallback."""
        count = self._top_n if top_n is None else max(1, int(top_n))
        meta = self._repo.resolve_metagame(metagame)
        resolved = self._repo.resolve_mon(meta, pokemon_name)
        if resolved is None:
            return PokemonMetaSummary()
        mon_data, source = resolved
        return self._summarize(mon_data, source, count)

    def _summary_from_file(
        self, file: Any, species: str, count: int
    ) -> PokemonMetaSummary | None:
        mon_data = self._repo.mon_data(file, species)
        if not mon_data:
            return None
        return self._summarize(mon_data, f"{file.metagame}@{file.cutoff}", count)

    def get_counters(
        self, species: str, *, metagame: str | None = None, usable: Callable[[CounterStat], bool] | None = None,
    ) -> tuple[list[CounterStat], str]:
        """The "Checks and Counters" table from the highest rating tier of this format that has it (ADR-133).

        The top tier of a regulation often has no table (too few battles per pair), so lower tiers of the same format
        are read; other regulations never are. With ``usable``, a tier counts only if one of its counters is (ADR-165).
        """
        meta = self._repo.resolve_metagame(metagame)
        for file, suffix in self._repo.lookup_chain(meta, other_regulations=False):
            block = self._repo.mon_data(file, species) or {}
            if "-Mega" in species and block == self._repo.mon_data(file, species.partition("-Mega")[0]):
                continue  # this tier has no entry for the Mega, so the lookup fell back to its base (ADR-165)
            table = block.get("Checks and Counters") or {}
            counters = [counter for name, value in table.items() if (counter := self._counter(name, value)) is not None]
            if any(usable is None or usable(counter) for counter in counters):
                return counters, f"{file.metagame}@{file.cutoff}{suffix}"
        return [], ""

    @staticmethod
    def _counter(name: str, value: Any) -> CounterStat | None:
        """One entry, stored as {"n", "p", "d"} or as Smogon's [n, p, d] list; None when malformed."""
        n, p, d = (value.get("n"), value.get("p"), value.get("d")) if isinstance(value, dict) else (
            value if isinstance(value, (list, tuple)) and len(value) == 3 else (None, None, None))
        try:
            return CounterStat(species=name, encounters=float(n), win_share=float(p), deviation=float(d))  # type: ignore[arg-type]
        except (TypeError, ValueError):
            return None

    def get_team_fit(self, team: Sequence[str], *, metagame: str | None = None) -> tuple[list[TeamFit], str]:
        """The Pokemon most typical of teams with these, from the highest rating tier of this format that has the tables.

        The score is the mean log of (share next to a teammate / share of all teams). It put a Pokemon taken out of a real
        team among the first 3 of 21 in 49% of 1,110 tries, against 14% by chance (ADR-159)."""
        for file, suffix in self._repo.lookup_chain(self._repo.resolve_metagame(metagame), other_regulations=False):
            listed = {key for name in team for key in (self._repo.mon_data(file, name) or {}).get("Teammates", {}) if key} | set(team)
            formes: dict[str, set[str]] = {}
            for key in listed:
                formes.setdefault(_base(key, listed), set()).add(key)
            legal = self._repo.legal_species(file.metagame)
            for base, keys in formes.items():  # a Mega that none of these teammate tables names
                keys.update(mega for suffix in _MEGAS if normalize_species(mega := f"{base}{suffix}") in legal)
            shares: dict[str, dict[str, float]] = {}
            known = []
            for name in team:
                own = list(self._blocks(file, formes[_base(name, listed)]).values())
                users = sum(sum(block.get("Abilities", {}).values()) for block in own)
                mates: Counter[str] = Counter()
                for block in own:
                    for key, weight in block.get("Teammates", {}).items():
                        mates[_base(key, listed)] += weight
                if users >= _FIT_TEAMS and mates:
                    known.append(name)
                    for base, weight in mates.items():
                        shares.setdefault(base, {})[name] = weight / users
            taken = {_base(name, listed) for name in team}
            common = sorted((base for base in shares if base and base not in taken), key=lambda base: (-sum(shares[base].values()), base))[:_FIT_READS]
            found = []
            for base in common:
                usage = {forme: float(block.get("usage") or 0.0) for forme, block in self._blocks(file, formes[base]).items()}
                total = sum(usage.values())
                if total >= _FIT_USAGE:
                    near = [shares[base].get(name, 0.0) for name in known]
                    score = sum(math.log((share + 0.2 * total) / (1.2 * total)) for share in near) / len(near)
                    found.append(TeamFit(species=max(usage, key=lambda forme: usage[forme]), usage=round(total, 3),
                                         shares={name: round(share, 3) for name, share in shares[base].items()}, score=score))
            if found:
                return sorted(found, key=lambda fit: (-fit.score, fit.species)), f"{file.metagame}@{file.cutoff}{suffix}"
        return [], ""

    def _blocks(self, file: Any, formes: set[str]) -> dict[str, dict[str, Any]]:
        """Each forme's own usage entry, once: one without an entry falls back to its base's."""
        found: dict[str, dict[str, Any]] = {}
        for forme in sorted(formes):
            block = self._repo.mon_data(file, forme)
            if block and block not in found.values():
                found[forme] = block
        return found

    def build_match_context(
        self,
        species: Sequence[str],
        *,
        metagame: str | None = None,
        rating: int | None = None,
    ) -> MetaContext:
        """Ideal-tier context (with reg fallback) plus the current-tier bracket."""
        meta = self._repo.resolve_metagame(metagame)
        ideal_file = self._repo.ideal_file(meta)
        current_file = self._repo.current_file(meta, rating)

        pokemon_stats = {name: self.get_pokemon_summary(name, metagame=meta) for name in species}

        current_stats: dict[str, PokemonMetaSummary] = {}
        if current_file is not None and (
            ideal_file is None
            # Compare tier coordinates, not a storage handle (Path vs. Firestore doc id).
            or (current_file.metagame, current_file.cutoff)
            != (ideal_file.metagame, ideal_file.cutoff)
        ):
            for name in species:
                summary = self._summary_from_file(current_file, name, self._top_n)
                if summary is not None:
                    current_stats[name] = summary

        note = self._rating_note(ideal_file, current_file, rating)
        return MetaContext(
            metagame=meta,
            pokemon_stats=pokemon_stats,
            current_tier_stats=current_stats,
            rating_note=note,
        )

    @staticmethod
    def _rating_note(
        ideal_file: Any, current_file: Any, rating: int | None
    ) -> str:
        parts: list[str] = []
        if ideal_file is not None:
            parts.append(f"ideal tier: {ideal_file.metagame}@{ideal_file.cutoff}")
        if rating is not None:
            parts.append(f"match rating: {rating}")
        if current_file is not None:
            parts.append(f"current tier: {current_file.metagame}@{current_file.cutoff}")
        return "; ".join(parts)


def _base(name: str, listed: set[str]) -> str:
    """The team preview name of a Mega. "Floette-Mega" is Floette-Eternal's, "Meowstic-M-Mega" is Meowstic's."""
    plain, mega, _ = name.partition("-Mega")
    if not mega:
        return name
    return f"{plain}-Eternal" if f"{plain}-Eternal" in listed else plain.removesuffix("-M")
