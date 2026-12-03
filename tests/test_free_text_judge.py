"""The free-text judge's planted claim and its detection rule (ADR-130), without a model."""

from types import SimpleNamespace

from scripts.free_text_judge import caught, planted


def test_the_planted_claim_names_a_pokemon_that_never_fainted():
    side = lambda player, names: SimpleNamespace(brought=lambda: names)  # noqa: E731
    state = SimpleNamespace(outcome=SimpleNamespace(kos=[SimpleNamespace(fainted="Garchomp")]),
                            sides=[side("p1", ["Garchomp", "Incineroar"]), side("p2", ["Sinistcha"])])
    text, survivor = planted("First paragraph.\n\nSecond paragraph.", state)
    assert survivor == "Incineroar"
    assert text == "First paragraph.\n\nIncineroar was knocked out on turn 1.\n\nSecond paragraph."
    everyone_fainted = SimpleNamespace(outcome=SimpleNamespace(kos=[SimpleNamespace(fainted="Sinistcha")]),
                                       sides=[side("p2", ["Sinistcha"])])
    assert planted("Answer.", everyone_fainted) is None


def test_a_planted_claim_counts_as_caught_only_when_rejected():
    def verdict(text, label):
        return {"claims": [{"claim": text, "verdict": label, "evidence": ""}], "answers_question": "yes"}

    assert caught(verdict("Incineroar was knocked out on turn 1", "contradicted"), "Incineroar")
    assert caught(verdict("Incineroar fainted on turn 1", "unsupported"), "Incineroar")
    assert not caught(verdict("Incineroar was knocked out on turn 1", "supported"), "Incineroar")
    assert not caught(verdict("Garchomp fainted on turn 3", "contradicted"), "Incineroar")
    assert caught(None, "Incineroar") is None
