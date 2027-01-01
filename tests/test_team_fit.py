"""Replacements are ranked by how well they fit the rest of the team, from Smogon's usage data (ADR-159)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from scripts.lookup_audit import audit_fit
from src.adapters.chaos.chaos_adapter import ChaosAdapter
from src.domain.models import CounterStat, TeamFit
from src.services.team_change import pick_replacements, partner_quotes

_FORMAT = "gen9championsvgc2026regmc"


def _mon(users: float, usage: float, **mates: float) -> dict[str, Any]:
    return {"Abilities": {"x": users}, "usage": usage, "Teammates": {name.replace("_", "-"): weight for name, weight in mates.items()}}


def _adapter(folder: Path, data: dict[str, Any]) -> ChaosAdapter:
    (folder / f"{_FORMAT}-1760.json").write_text(json.dumps({"info": {"metagame": _FORMAT, "cutoff": 1760}, "data": data}), encoding="utf-8")
    return ChaosAdapter(folder)


def test_the_pokemon_more_common_next_to_the_team_than_elsewhere_come_first(tmp_path: Path) -> None:
    adapter = _adapter(tmp_path, {
        "Pelipper": _mon(100, 0.1, Archaludon=80, Incineroar=30, Snorlax=9), "Swampert": _mon(50, 0.05, Archaludon=30, Incineroar=20, Snorlax=5),
        "Archaludon": _mon(200, 0.2), "Incineroar": _mon(500, 0.5), "Snorlax": _mon(10, 0.01)})
    fits, source = adapter.get_team_fit(["Pelipper", "Swampert"], metagame=_FORMAT)
    assert [fit.species for fit in fits] == ["Archaludon", "Incineroar"]  # Snorlax is on 1% of teams: too few to say
    assert fits[0].usage == 0.2 and fits[0].shares == {"Pelipper": 0.8, "Swampert": 0.6}
    assert fits[0].score > 0 > fits[1].score
    assert source == f"{_FORMAT}@1760"


def test_a_mega_counts_together_with_its_base(tmp_path: Path) -> None:
    """The usage data lists them apart: "Charizard" alone is rare although its Mega is common."""
    adapter = _adapter(tmp_path, {
        "Venusaur": _mon(60, 0.06, Charizard=6, Charizard_Mega_Y=30, Venusaur_Mega=0, Floette_Mega=0), "Venusaur-Mega": _mon(40, 0.04, Charizard_Mega_Y=14),
        "Charizard": _mon(20, 0.02), "Charizard-Mega-Y": _mon(180, 0.18), "Floette-Eternal": _mon(1, 0.01), "Floette-Mega": _mon(100, 0.1, Charizard_Mega_Y=20)})
    fits, _ = adapter.get_team_fit(["Venusaur", "Floette-Eternal"], metagame=_FORMAT)
    (charizard,) = [fit for fit in fits if fit.species.startswith("Charizard")]
    assert charizard.species == "Charizard-Mega-Y"  # the forme most players use
    assert charizard.usage == 0.2 and charizard.shares == {"Venusaur": 0.5, "Floette-Eternal": 0.198}


def test_a_mega_that_no_teammate_table_names_still_counts_with_its_base(tmp_path: Path) -> None:
    adapter = _adapter(tmp_path, {
        "Malamar": _mon(60, 0.06, Mawile=30), "Malamar-Mega": _mon(40, 0.04, Mawile=30), "Mawile": _mon(200, 0.2),
        "Meowstic": _mon(60, 0.06, Mawile=30), "Meowstic-M-Mega": _mon(40, 0.04, Mawile=20), "Meowstic-F-Mega": _mon(100, 0.1, Mawile=0)})
    fits, _ = adapter.get_team_fit(["Malamar", "Meowstic"], metagame=_FORMAT)
    assert fits[0].shares == {"Malamar": 0.6, "Meowstic": 0.5}  # the female's Mega is not the male's


def test_a_mega_known_only_from_another_tier_is_not_its_base_counted_twice(tmp_path: Path) -> None:
    _adapter(tmp_path, {"Malamar": _mon(60, 0.06, Mawile=30), "Mawile": _mon(200, 0.2)})
    lower = {"info": {"metagame": _FORMAT, "cutoff": 0}, "data": {"Malamar-Mega": _mon(9, 0.01), "Mawile-Mega": _mon(9, 0.01)}}
    (tmp_path / f"{_FORMAT}-0.json").write_text(json.dumps(lower), encoding="utf-8")
    fits, _ = ChaosAdapter(tmp_path).get_team_fit(["Malamar"], metagame=_FORMAT)
    assert (fits[0].species, fits[0].usage, fits[0].shares) == ("Mawile", 0.2, {"Malamar": 0.5})


def test_a_teammate_seen_on_too_few_teams_says_nothing(tmp_path: Path) -> None:
    adapter = _adapter(tmp_path, {"Pelipper": _mon(100, 0.1, Archaludon=80), "Furfrou": _mon(3, 0.001, Archaludon=3), "Archaludon": _mon(200, 0.2)})
    fits, _ = adapter.get_team_fit(["Pelipper", "Furfrou"], metagame=_FORMAT)
    assert fits[0].shares == {"Pelipper": 0.8}


def test_without_teammate_data_nothing_is_said_about_fit(tmp_path: Path) -> None:
    adapter = _adapter(tmp_path, {"Pelipper": {"Abilities": {"x": 10}}})
    assert adapter.get_team_fit(["Pelipper", "Snorlax"], metagame=_FORMAT) == ([], "")


def _fit(species: str, score: float) -> TeamFit:
    return TeamFit(species=species, usage=0.1, shares={"Pelipper": 0.3}, score=score)


def _counter(species: str, share: float, deviation: float = 0.02, encounters: float = 200) -> CounterStat:
    return CounterStat(species=species, encounters=encounters, win_share=share, deviation=deviation)


def _names(counters: list[CounterStat], fits: list[TeamFit], beats: set[str], team: tuple[str, ...] = ("Pelipper",), loses: frozenset[str] = frozenset()) -> list[str]:
    return [option.species for option in pick_replacements(counters, fits, "Kingambit", team, lambda name: name != "Mew",
                                                                   lambda name: 1 if name in beats else -1 if name in loses else 0)]


def test_the_best_fit_that_beats_the_threat_comes_first() -> None:
    counters = [_counter("Sneasler", 0.60), _counter("Hippowdon", 0.70)]
    fits = [_fit("Archaludon", 0.9), _fit("Basculegion", 0.8), _fit("Sneasler", 0.5), _fit("Hippowdon", -0.4)]
    assert _names(counters, fits, {"Basculegion"}) == ["Basculegion", "Sneasler", "Hippowdon"]  # Archaludon does not beat it


@pytest.mark.parametrize("species", ["Mew", "Kingambit", "Pelipper", "Basculegion"])
def test_what_cannot_replace_is_left_out(species: str) -> None:
    """Not legal, the threat itself, already on the team, or one that the usage data has clearly losing."""
    counters = [_counter("Basculegion", 0.40)]
    assert _names(counters, [_fit(species, 0.9)], {species}) == []


def test_one_that_only_the_engine_favours_must_be_among_the_best_fits() -> None:
    """A Pokemon taken out of a real team was among the first 12 in 81% of tries; the sign of the score drops 59% of them."""
    fits = [_fit(f"Mon{number}", -number / 100) for number in range(13)]
    assert _names([], fits, {"Mon11", "Mon12"}) == ["Mon11"]


def test_one_that_the_engine_has_losing_comes_last() -> None:
    """The usage data and the engine disagree about it, and the answer says so."""
    counters = [_counter("Sneasler", 0.60), _counter("Hippowdon", 0.55)]
    assert _names(counters, [_fit("Sneasler", 0.9), _fit("Basculegion", 0.1)], {"Basculegion"}, loses=frozenset({"Sneasler"})) == ["Basculegion", "Hippowdon", "Sneasler"]


def test_the_figures_of_one_forme_are_not_given_for_another() -> None:
    """Basculegion was shown with the 5.0% usage of Basculegion-F; a Mega does share its base's figures."""
    counters = [_counter("Basculegion", 0.60), _counter("Charizard", 0.58)]
    male, female, mega = _fit("Basculegion", 0.2), _fit("Basculegion-F", 0.9), _fit("Charizard-Mega-Y", 0.1)
    found = pick_replacements(counters, [female, male, mega], "Kingambit", ("Pelipper",), lambda name: True, lambda name: 0)
    assert [(option.species, option.fit) for option in found] == [("Basculegion", male), ("Charizard", mega)]


def test_two_formes_of_one_pokemon_are_not_both_suggested() -> None:
    fits = [_fit("Basculegion-F", 0.9), _fit("Basculegion", 0.2)]
    assert _names([_counter("Basculegion", 0.60)], fits, {"Basculegion-F"}) == ["Basculegion-F"]


def test_smogon_s_sentence_about_the_pair_is_quoted_and_a_foe_s_is_not() -> None:
    class Source:
        def get_analyses_raw(self, species: str, *, metagame: str | None = None) -> list[dict[str, Any]]:
            text = ("<p>Pelipper brings rain.</p><h4>Good Partners and Synergies</h4> Archaludon &amp; friends enjoy the rain that Pelipper brings. "
                    "It helps against opposing Basculegion-M and its Aqua Jet. Garchomp can OHKO Basculegion-M.")
            return [{"sets": [{"description": text}]}] if (species, metagame) == ("Pelipper", "champions") else []

    found = partner_quotes(Source(), ["champions"], ["Archaludon", "Basculegion"], ["Pelipper"])
    assert found == {"Archaludon": ("Pelipper", "champions", "Archaludon & friends enjoy the rain that Pelipper brings.")}
    assert partner_quotes(None, ["champions"], ["Archaludon"], ["Pelipper"]) == {}


_OPTIONS = f"""**Pokemon that beat Kingambit, those most often on teams like this one first** (Teammates: {_FORMAT}@1760; legal here and not on this team). x
- **Charizard-Mega-Y**: beats Kingambit by the engine's hit counts; the usage data does not settle it. Engine, one on one with common sets: x.
  - Fit with the team: on 20.0% of all teams, but on 50.0% of those with Venusaur.
- **Snorlax**: beats Kingambit by the engine's hit counts; the usage data does not settle it. Engine, one on one with common sets: x.
  - Fit with the team: on 20.0% of all teams, and not more often on teams like this one."""


@pytest.mark.parametrize(("change", "problems"), [
    (("x", "x"), 0), (("20.0% of all teams, but", "10.0% of all teams, but"), 1), (("50.0%", "60.0%"), 1), (("with Venusaur", "with Garchomp"), 1),
    (("and not more often on teams like this one", "but on 90.0% of those with Venusaur"), 1)])
def test_the_auditor_reads_the_fit_from_the_usage_file(tmp_path: Path, change: tuple[str, str], problems: int) -> None:
    _adapter(tmp_path, {"Venusaur": _mon(60, 0.06, Charizard=6, Charizard_Mega_Y=30, Venusaur_Mega=0, Snorlax=10), "Venusaur-Mega": _mon(40, 0.04, Charizard_Mega_Y=14),
                        "Charizard": _mon(20, 0.02), "Charizard-Mega-Y": _mon(180, 0.18), "Snorlax": _mon(200, 0.2), "Garchomp": _mon(100, 0.1)})
    assert len(audit_fit(_OPTIONS.replace(*change), tmp_path)) == problems


def test_the_auditor_reads_a_cosmetic_forme_from_its_base_and_keeps_the_sexes_apart(tmp_path: Path) -> None:
    """The usage file lists only Maushold; Meowstic-F has no entry of its own there, only its Mega."""
    data = {"Maushold": _mon(50, 0.05, Snorlax=25), "Snorlax": _mon(200, 0.2), "Meowstic": _mon(60, 0.06, Snorlax=30), "Meowstic-M-Mega": _mon(40, 0.04, Snorlax=30),
            "Meowstic-F-Mega": _mon(40, 0.04, Snorlax=40)}
    adapter, line = _adapter(tmp_path, data), _OPTIONS.splitlines()[0] + "\n- **Snorlax**: beats Kingambit by the engine's hit counts; x\n  - Fit with the team: on 20.0% of all teams, but on "
    for name, share in (("Maushold-Four", 50.0), ("Meowstic", 60.0), ("Meowstic-F", 70.0)):
        assert adapter.get_team_fit([name], metagame=_FORMAT)[0][0].shares == {name: share / 100}
        assert audit_fit(f"{line}{share}% of those with {name}.", tmp_path) == []
        assert len(audit_fit(f"{line}{share - 5}% of those with {name}.", tmp_path)) == 1


def test_the_auditor_counts_a_forme_that_the_file_names_only_as_a_teammate(tmp_path: Path) -> None:
    """Mawile without its Mega stone is on some teams next to Malamar, but has no entry of its own."""
    _adapter(tmp_path, {"Malamar": _mon(100, 0.1, Mawile=1, Mawile_Mega=26), "Mawile-Mega": _mon(200, 0.2)})
    answer = _OPTIONS.splitlines()[0] + "\n- **Mawile-Mega**: beats Kingambit by the engine's hit counts; x\n  - Fit with the team: on 20.0% of all teams, but on 27.0% of those with Malamar."
    assert audit_fit(answer, tmp_path) == []
