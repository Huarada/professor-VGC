"""How much one more hit narrows a spread (ADR-122)."""

from collections import Counter
from types import SimpleNamespace

from scripts.bo3_hit_value import bucket, change, curve, relevant_hits


def test_each_hit_counts_for_the_stats_it_can_bound():
    hits = [SimpleNamespace(attacker_id="A:slot1", defender_id="B:slot1", category="Physical"),
            SimpleNamespace(attacker_id="B:slot1", defender_id="A:slot1", category="Special")]
    found = relevant_hits(hits)
    assert found[("B:slot1", "hp")] == 1 and found[("B:slot1", "def")] == 1 and found[("A:slot1", "atk")] == 1
    assert found[("A:slot1", "spd")] == 1 and found[("B:slot1", "spa")] == 1 and found[("A:slot1", "spe")] == 0
    assert [bucket(n) for n in (0, 1, 2, 4, 8, 9)] == ["0", "1", "2", "3-4", "5-8", "9+"]


def test_curve_and_change_per_new_hit():
    rows = {"s1": [{"pokemon_id": "A:slot1", "stat": "hp", "removed": 4}, {"pokemon_id": "A:slot1", "stat": "spe", "removed": 9}]}
    shown = curve(rows, {"s1": Counter({("A:slot1", "hp"): 2})})
    assert shown == {"2": {"stats": 1, "mean_points_removed": 4, "narrowed_share": 1.0}}  # Speed is never counted
    before = {"s1": [{"removed": 1}], "s2": [{"removed": 5}]}
    after = {"s1": [{"removed": 4}], "s2": [{"removed": 3}]}
    result = change(before, after, {"s1": 10, "s2": 10}, {"s1": 12, "s2": 10})
    assert result["new_hits"] == 2 and result["points_gained"] == 3 and result["points_lost"] == 2
    assert result["points_per_new_hit"] == 1.5 and result["of_them_narrowed_more"] == 1
