"""Tests for the cross-side matchup guardrail in selection logic (mirrors: ADR-093)."""

from __future__ import annotations

from src.adapters.parsers.showdown_parser import ShowdownReplayParser
from src.domain.models import Matchup, MetaContext, SelectionPlan
from src.services.battle_context import candidate_species, rosters
from src.services.matchup_evaluator import MatchupEvaluator
from src.services.selection_logic import cross_side_matchups, parse_selection, sanitize_plan

_ROSTERS = {"p1": ["Torkoal", "Venusaur"], "p2": ["Aerodactyl", "Metagross"]}
_SPECIES = [name for names in _ROSTERS.values() for name in names]
_MIRROR = {"p1": ["Garchomp", "Torkoal"], "p2": ["Garchomp", "Metagross"]}


def _pair(one: str, attacker: str, two: str, defender: str) -> Matchup:
    return Matchup(attacker_player=one, attacker=attacker, defender_player=two, defender=defender)


def _parsed(rosters: dict[str, list[str]], *pairs: list[str]) -> list[Matchup]:
    species = list(dict.fromkeys(name for names in rosters.values() for name in names))
    return parse_selection({"matchups": list(pairs)}, species, rosters).matchups


def test_drops_same_side_matchups():
    out = _parsed(_ROSTERS, ["Torkoal", "Venusaur"], ["Torkoal", "Aerodactyl"], ["p1 Torkoal", "p1 Venusaur"])
    assert out == [_pair("p1", "Torkoal", "p2", "Aerodactyl")]


def test_fills_cross_side_when_empty():
    for matchups in ([], [_pair("p1", "Torkoal", "p1", "Venusaur")], [_pair("p2", "Torkoal", "p1", "Venusaur")]):
        out = sanitize_plan(SelectionPlan(matchups=matchups), _SPECIES, 6, _ROSTERS)
        assert out.matchups and all(m.attacker_player != m.defender_player for m in out.matchups)


def test_cross_side_matchups_helper():
    pairs = cross_side_matchups(_ROSTERS, limit=10)
    assert len(pairs) == 8
    assert all(m.attacker in _ROSTERS[m.attacker_player] and m.defender in _ROSTERS[m.defender_player] for m in pairs)


def test_a_mirror_pair_keeps_the_side_the_model_wrote():
    assert _parsed(_MIRROR, ["p2 Garchomp", "p1 Garchomp"]) == [_pair("p2", "Garchomp", "p1", "Garchomp")]
    assert _parsed(_MIRROR, ["p2 Garchomp", "p1 Torkoal"]) == [_pair("p2", "Garchomp", "p1", "Torkoal")]
    assert _parsed(_MIRROR, ["P2: Garchomp", "p1's Torkoal"]) == [_pair("p2", "Garchomp", "p1", "Torkoal")]
    assert _parsed(_MIRROR, ["p2 Torkoal", "p1 Garchomp"]) == []  # p2 has no Torkoal


def test_a_mirrored_name_without_its_side_is_never_given_to_the_wrong_player():
    # p1 was the only owner of "Garchomp", so p2's Garchomp against Torkoal used to be dropped as same-side
    assert _parsed(_MIRROR, ["Garchomp", "Torkoal"]) == [_pair("p2", "Garchomp", "p1", "Torkoal")]
    assert _parsed(_MIRROR, ["Garchomp", "Metagross"]) == [_pair("p1", "Garchomp", "p2", "Metagross")]
    both = [_pair("p1", "Garchomp", "p2", "Garchomp"), _pair("p2", "Garchomp", "p1", "Garchomp")]
    assert _parsed(_MIRROR, ["Garchomp", "Garchomp"]) == both
    assert set(both) <= set(cross_side_matchups(_MIRROR, limit=20))


def test_swapping_the_sides_swaps_every_matchup():
    swapped = {"p1": _MIRROR["p2"], "p2": _MIRROR["p1"]}
    other = {"p1": "p2", "p2": "p1"}
    for pair in (["Garchomp", "Torkoal"], ["Garchomp", "Garchomp"], ["Metagross", "Garchomp"]):
        expected = {_pair(other[m.attacker_player], m.attacker, other[m.defender_player], m.defender)
                    for m in _parsed(_MIRROR, pair)}
        assert set(_parsed(swapped, pair)) == expected


def test_unusable_output_falls_back_and_focus_names_lose_their_side():
    for raw in ("not json", "[]", {"matchups": 3}):
        assert parse_selection(raw, _SPECIES, _ROSTERS).matchups == cross_side_matchups(_ROSTERS)
    plan = parse_selection({"focus_species": ["p1 Garchomp", "p2 Garchomp", "Torkoal"]}, ["Garchomp", "Torkoal"], _MIRROR)
    assert plan.focus_species == ["Garchomp", "Torkoal"]


def _mirror_state(one: str, two: str):
    """Both sides bring a Garchomp (nicknamed ``one``/``two``) with different moves."""
    return ShowdownReplayParser().parse({"formatid": "gen9championsvgc2026regmb", "log": "\n".join([
        "|player|p1|Ana|1|1", "|player|p2|Bob|2|1", "|poke|p1|Garchomp, L50|", "|poke|p1|Torkoal, L50|",
        "|poke|p2|Garchomp, L50|", "|poke|p2|Metagross, L50|", "|start",
        f"|switch|p1a: {one}|Garchomp, L50|100/100", "|switch|p1b: Torkoal|Torkoal, L50|100/100",
        f"|switch|p2a: {two}|Garchomp, L50|100/100", "|switch|p2b: Metagross|Metagross, L50|100/100", "|turn|1",
        f"|move|p1a: {one}|Dragon Claw|p2a: {two}", f"|-damage|p2a: {two}|50/100",
        f"|move|p2a: {two}|Rock Slide|p1a: {one}", f"|-damage|p1a: {one}|80/100", "|win|Ana"])})


def test_each_mirror_verdict_uses_its_own_copy_and_says_whose_it_is(fake_calc):
    for nicknames in (("Garchomp", "Garchomp"), ("Chompy", "Landsharky")):
        state = _mirror_state(*nicknames)
        sides = rosters(state)
        plan = parse_selection({"matchups": [["Garchomp", "Garchomp"]]}, candidate_species(state), sides)
        verdicts = MatchupEvaluator(fake_calc).evaluate(state, sanitize_plan(plan, candidate_species(state), 6, sides),
                                                        MetaContext())
        assert [(v.attacker_player, v.defender_player, v.best_move) for v in verdicts] == [
            ("p1", "p2", "Dragon Claw"), ("p2", "p1", "Rock Slide")]
        assert all(v.speed is not None and v.speed.faster_player == v.attacker_player for v in verdicts)  # the fake's order
