"""The free-text judge's own code: what it sends, which verdicts it accepts and the false claims it plants (ADR-158)."""

from __future__ import annotations

from scripts.smogon_text_judge import caught, checked, named_in, plant, second_reading, smogon_text

ANALYSES = {
    "Milotic": {"sets": {"Bulky": {"description": "<p>Milotic is a bulky pivot.</p><p>Good Partners and Synergies: Garchomp draws Grass-types in.</p>"}}},
    "Garchomp": {"sets": {"Fast": {"description": "<p>Garchomp hits both foes.</p>"}}},
}
SETS = {
    "Milotic": {"Bulky": {"moves": ["Scald", ["Icy Wind", "Recover"], "Protect"], "item": "Leftovers", "ability": "Competitive", "nature": "Bold", "evs": {"hp": 32, "spa": 20}}},
    "Garchomp": {"Fast": {"moves": ["Earthquake", "Protect"], "item": ["Life Orb", "Soft Sand"], "ability": "Rough Skin", "nature": "Jolly", "evs": {"atk": 32, "spe": 32}}},
}


def test_the_analysed_pokemon_an_answer_names():
    assert named_in("Pair **Milotic** with Garchomp-Mega and Zoroark.", ANALYSES) == ["Garchomp", "Milotic"]


def test_smogon_s_text_and_sets_are_sent_in_a_form_that_can_be_quoted():
    text = smogon_text(["Milotic"], SETS, ANALYSES)
    assert "Milotic set Bulky: Scald / Icy Wind or Recover / Protect; item Leftovers; ability Competitive; nature Bold; stat points 32 hp, 20 spa" in text
    assert "Milotic is a bulky pivot." in text and "Garchomp hits" not in text


def _claim(**changes):
    return {"kind": "role", "claim": "Milotic is a pivot", "verdict": "agrees", "smogon": "Milotic is a bulky pivot.", **changes}


def test_a_verdict_without_a_real_smogon_quote_becomes_silent():
    source = smogon_text(["Milotic"], SETS, ANALYSES)
    assert [row["verdict"] for row in checked([_claim(), _claim(smogon="Milotic is frail."), _claim(smogon=""), _claim(verdict="silent", smogon="")], source)] == [
        "agrees", "silent", "silent", "silent"]
    assert checked([_claim(smogon="milotic is a  bulky pivot")], source)[0]["verdict"] == "agrees"


def test_other_kinds_are_dropped_and_an_unknown_verdict_refuses_the_reply():
    assert checked([_claim(kind="weather")], "x") == []
    assert checked([_claim(verdict="maybe")], "x") is None


def test_the_planted_claims_are_false_by_smogon_s_sets_and_text():
    text, planted = plant("Use Milotic and Garchomp.\n\nMore.", SETS, ANALYSES)
    assert planted == {"partners": ("Milotic", "Garchomp"), "sets": ("Garchomp", "Earthquake"), "role": ("Garchomp", "special attacker")}
    assert "Milotic and Garchomp work badly together" in text and "Garchomp should not run Earthquake" in text and "Garchomp is a special attacker" in text


def test_a_planted_claim_is_caught_only_when_marked_as_contradicting():
    planted = {"partners": ("Milotic", "Garchomp"), "role": ("Garchomp", "special attacker")}
    rows = [_claim(kind="role", claim="Garchomp is a special attacker, not physical", verdict="contradicts"),
            _claim(kind="partners", claim="Milotic and Garchomp work badly together", verdict="silent")]
    assert caught(rows, planted) == {"partners": False, "role": True}


def test_agreement_on_partners_needs_a_quote_about_two_of_the_pokemon():
    source = smogon_text(["Garchomp", "Milotic"], SETS, ANALYSES)
    pair = _claim(kind="partners", claim="Milotic and Garchomp pair well", smogon="Garchomp draws Grass-types in.")
    other = {**pair, "claim": "Garchomp and Whimsicott pair well"}
    assert [checked([row], source, ["Garchomp", "Milotic", "Whimsicott"])[0]["verdict"] for row in (pair, other)] == ["agrees", "silent"]


def test_the_copy_with_planted_claims_is_a_second_reading_of_the_answer():
    planted = {"role": ("Garchomp", "special attacker")}
    mine, theirs = _claim(claim="Garchomp is a special attacker", verdict="contradicts"), _claim(claim="Milotic is frail", verdict="contradicts")
    assert second_reading([mine, theirs, _claim()], planted) == [theirs]
