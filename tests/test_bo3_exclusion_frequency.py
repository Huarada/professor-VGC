"""The exclusion-frequency report groups reasons without reading any truth file (ADR-120)."""

from scripts.bo3_exclusion_frequency import count, reasons


def test_reasons_are_grouped_and_runtime_exclusions_split():
    assert reasons("g1:e4:p2:Incineroar: Unmodeled turn effect: move: Roost; Unmodeled runtime state: Baton Pass") == [
        "Unmodeled turn effect: move: Roost", "Unmodeled runtime state: Baton Pass"]
    assert reasons("g2:e9:p1:Gengar: Active ability requires additional runtime/stat modeling: A (Flash Fire), B (Disguise)") == [
        "Active ability: Disguise", "Active ability: Flash Fire"]
    one = "A global/ally effect holder fainted during a multi-target move; per-target effect timing is unresolved"
    assert reasons(f"g1:e1:p1:Mon: {one}") == [one]


def test_alone_counts_only_hits_with_one_reason():
    summary = count([{"file": "a", "eligible": 3, "excluded": [["x"], ["x", "y"]]}, {"file": "b", "error": "boom"}])
    assert (summary["hits"], summary["eligible"], summary["excluded"]) == (5, 3, 2)
    assert summary["reasons"][0] == {"reason": "x", "hits": 2, "alone": 1, "series": 1}
    assert summary["errors"] == ["b: boom"]
