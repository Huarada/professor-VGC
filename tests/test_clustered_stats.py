"""Per-game statistics of the A/B benchmark (ADR-124)."""

import pytest

from scripts.faithfulness_benchmark.clustered_stats import Game, analyze, difference, games_from


def _report(*games):
    return {"replays": [{"replay_id": name, "A_grounded": {"damage_claims": {"correct": a, "incorrect": an - a}},
                         "B_naive": {"damage_claims": {"correct": b, "incorrect": bn - b}}} for name, a, an, b, bn in games]}


def test_one_game_with_many_claims_cannot_make_a_difference_significant():
    """Claims pooled as independent look significant; the game-level test does not, because one game drives it."""
    games = games_from([_report(("g1", 40, 40, 0, 40), *[(f"g{i}", 5, 10, 5, 10) for i in range(2, 12)])])
    result = analyze(games, resamples=4000)
    assert result["difference_points"] > 0 and result["games_A_higher"] == 1 and result["games_equal"] == 10
    assert result["permutation_p_two_sided"] > 0.05


def test_a_consistent_difference_across_games_is_significant():
    games = games_from([_report(*[(f"g{i}", 9, 10, 4, 10) for i in range(20)])])
    result = analyze(games, resamples=4000)
    assert result["permutation_p_two_sided"] < 0.001 and result["bootstrap_95ci_points"][0] > 0


def test_swapping_every_game_reverses_the_difference_and_reports_are_not_pooled_twice():
    games = [Game("a", 3, 4, 1, 4), Game("b", 2, 2, 0, 2)]
    assert difference(games, frozenset({0, 1})) == pytest.approx(-difference(games))
    with pytest.raises(ValueError):
        games_from([_report(("g1", 1, 1, 0, 1)), _report(("g1", 1, 1, 0, 1))])
