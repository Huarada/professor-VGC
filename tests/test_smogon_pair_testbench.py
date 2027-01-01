"""The pair testbench's own rules (ADR-159)."""

from __future__ import annotations

from scripts.smogon_pair_testbench import WORDINGS, Asked, differing, games_with


def _game(one: str, two: str) -> dict[str, str]:
    return {"log": f"|player|p1|Player A|1|\n|player|p2|Player B|2|\n|poke|p1|{one}, L50|\n|poke|p2|{two}, L50|\n"}


def test_only_games_with_the_pair_on_opposite_sides_are_used() -> None:
    games = [_game("Milotic", "Garchomp"), _game("Garchomp", "Milotic"), _game("Milotic", "Milotic"), _game("Garchomp", "Pelipper")]
    assert games_with(("Milotic", "Garchomp"), games) == [(0, "Player A"), (1, "Player B")]


def test_a_wording_that_gets_another_answer_is_found() -> None:
    rows = [Asked(1, ("A", "B"), "one on one", question, answer) for question, answer in (("q1", "x"), ("q2", "x"), ("q3", "y"))]
    other_game = Asked(2, ("A", "B"), "one on one", "q1", "z")
    assert differing([*rows, other_game]) == [(rows[0], rows[2])]


def test_wordings_of_one_kind_name_the_same_pokemon() -> None:
    """"What should A replace Incineroar with?" says who leaves, so its answer is right to differ from "Which Pokemon should A replace?"."""
    for kind, wordings in WORDINGS.items():
        assert len({("{a}" in wording, "{b}" in wording) for wording in wordings}) == 1, kind
