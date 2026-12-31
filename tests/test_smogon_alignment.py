"""Advice is compared with what Smogon's analyses say: aligned, contradicts or not mentioned (ADR-149)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from scripts.smogon_alignment import Claim, Rates, Review, Verdict, claims_in, judge, megas_in, open_contradictions, rates, returned_errors, threats, worse


def _analyses(**checks: str) -> dict[str, Any]:
    """Smogon's format, with one set per Pokemon; the partners section follows the threats as in the real file."""
    return {name.replace("_", "-"): {"sets": {"Main Set": {"description": (
        f"<p>{name} is good.</p> <h4>Teambuilding</h4> <ul> <li><p><strong>Checks and Weaknesses</strong>: {text}</p></li> "
        "<li><p><strong>Good Partners and Synergies</strong>: Whimsicott sets Tailwind for it.</p></li> </ul>")}}, "credits": {}}
        for name, text in checks.items()}


# Short quotes from Smogon's Champions VGC analyses (smogon.com, 2026).
_INCINEROAR = "Water-types : Pelipper and Politoed can deal heavy damage to it with Weather Ball. Mega Raichu Y can use Focus Blast to threaten huge damage onto it."


def test_a_pokemon_named_under_checks_is_a_threat_with_its_sentence() -> None:
    found = threats("Incineroar", "Pelipper", _analyses(Incineroar=_INCINEROAR))
    assert [threat.sentence for threat in found] == ["Water-types : Pelipper and Politoed can deal heavy damage to it with Weather Ball."]


def test_a_partner_named_after_the_checks_is_no_threat() -> None:
    assert threats("Incineroar", "Whimsicott", _analyses(Incineroar=_INCINEROAR)) == ()


def test_a_mega_named_as_a_threat_does_not_make_it_the_mega_set() -> None:
    text = "Gholdengo and Mega Venusaur give problems to Venusaur. Sleep Powder misses more often than Venusaur would like."
    assert [threat.target_mega for threat in threats("Venusaur", "Gholdengo", _analyses(Venusaur=text))] == [False]
    text = "Before Venusaur Mega Evolves, Gholdengo is a problem. Mega Venusaur fears Psychic. Mega Venusaur is slow."
    assert [threat.target_mega for threat in threats("Venusaur", "Gholdengo", _analyses(Venusaur=text))] == [True]


def test_a_pokemon_without_an_analysis_has_no_threats() -> None:
    assert threats("Scrafty", "Pelipper", _analyses(Incineroar=_INCINEROAR)) == ()


@pytest.mark.parametrize(("target", "by", "text"), [
    ("Garchomp", "Arcanine", "Hisuian Arcanine can outspeed it."),  # another forme of the same species
    ("Garchomp", "Basculegion-F", "Basculegion-M can OHKO Garchomp."),
    ("Garchomp", "Mew", "Mewtwo can OHKO Garchomp."),
    ("Garchomp", "Garchomp", "Choice Scarf Garchomp outspeeds it."),  # the mirror match judges no pick
    ("Charizard-Mega-X", "Charizard", "Garchomp threatens to OHKO Charizard before it Mega Evolves."),
])
def test_another_pokemon_or_forme_is_not_the_one_asked(target: str, by: str, text: str) -> None:
    assert threats(target, by, _analyses(**{target: text})) == ()


@pytest.mark.parametrize(("by", "text"), [
    ("Arcanine-Hisui", "Hisuian Arcanine can outspeed it."), ("Ninetales-Alola", "Alolan Ninetales OHKOes it with Blizzard."),
    ("Basculegion", "Basculegion-M can OHKO it."), ("Floette-Eternal", "Mega Floette can OHKO it."), ("Maushold-Four", "Maushold is problematic."),
])
def test_team_preview_names_find_the_names_smogon_writes(by: str, text: str) -> None:
    assert len(threats("Garchomp", by, _analyses(Garchomp=text))) == 1


@pytest.mark.parametrize(("target", "by", "text"), [
    ("Whimsicott", "Venusaur", "However, Moonblast can break Venusaur's Focus Sash, so attacking Venusaur can still be worthwhile."),
    ("Grimmsnarl", "Basculegion", "Outside of pressuring a few select targets like Basculegion-M, Grimmsnarl struggles to carry an offensive presence."),
    ("Dragonite", "Ninetales-Alola", "However, Dragonite can hit bulkless variants of Mega Floette and Alolan Ninetales with Fire Punch."),
])
def test_a_pokemon_the_target_attacks_is_no_threat(target: str, by: str, text: str) -> None:
    assert threats(target, by, _analyses(**{target: text})) == ()


@pytest.mark.parametrize(("target", "by", "text"), [
    ("Sneasler", "Kingambit", "Mega Gengar can easily trap and eliminate Sneasler, paving the way for an ally like Kingambit to clean up late-game."),
    ("Aerodactyl", "Garchomp", "Wide Guard from Aegislash is annoying for Aerodactyl's common partners like Heat Wave Mega Charizard Y and Earthquake Garchomp."),
    ("Politoed", "Archaludon", "Opposing weather setters like Torkoal can also remove rain, stopping your own Archaludon from using Electro Shot."),
])
def test_an_ally_that_does_not_act_on_the_target_is_no_threat(target: str, by: str, text: str) -> None:
    assert threats(target, by, _analyses(**{target: text})) == ()


@pytest.mark.parametrize(("target", "by", "text"), [
    ("Froslass", "Venusaur", "Torkoal threatens it with Heat Wave while also enabling partners like Venusaur to outspeed Mega Froslass and put it to sleep with Sleep Powder."),
    ("Basculegion", "Kingambit", "Milotic can chip it down with Muddy Water or allow partners like Kingambit to OHKO it."),
])
def test_an_ally_that_then_attacks_the_target_is_a_threat(target: str, by: str, text: str) -> None:
    assert len(threats(target, by, _analyses(**{target: text}))) == 1


def test_a_mega_is_told_apart_from_the_base_forme() -> None:
    both = _analyses(Incineroar="Mega Raichu Y can use Focus Blast. Raichu can use Fake Out.")
    assert [threat.mega for threat in threats("Incineroar", "Raichu", both)] == [True, False]


@pytest.mark.parametrize(("text", "conditions"), [
    ("Pelipper can OHKO Incineroar when it is in the rain.", ("rain",)),
    ("Choice Scarf Pelipper outspeeds it under Tailwind.", ("Tailwind", "Choice Scarf")),
    ("Fake Out from Pelipper can stop it.", ("Fake Out",)),
    ("Pelipper can OHKO it.", ()),
    ("Pelipper is hit hard by Make it Rain.", ()),  # a move, not the weather
])
def test_what_the_threat_depends_on_is_kept(text: str, conditions: tuple[str, ...]) -> None:
    (threat,) = threats("Incineroar", "Pelipper", _analyses(Incineroar=text))
    assert set(threat.conditions) == set(conditions)


def test_a_forme_without_its_own_analysis_uses_the_species_entry() -> None:
    assert len(threats("Vivillon-Pokeball", "Sneasler", _analyses(Vivillon="Fake Out from Sneasler can stop it."))) == 1


# Lines as the app prints them, copied from answers on the sample games.
_FOUR = """### Short answer
**The app finds no clearly better four for Player A.**

- One on one against the 3 Pokemon Player B brought:
- Brought: Kingambit beats Whimsicott and Rotom; loses to Incineroar; is even with Staraptor.
- Left out: Toxapex loses to Whimsicott, Staraptor and Incineroar.
- Not counted as a weak pick, because one-on-ones do not measure support: Liepard (used Fake Out)."""
_PLAN = """- **Whole game:** Plan for Player B's Staraptor next time. **Why:** It made 2 of the 4 knockouts against Player A (Close Combat on turn 2, \
Close Combat on turn 5). One on one, by the engine, Raichu and Aerodactyl (left out this game) beat it. Keep away from it: Liepard and Toxapex. \
These one-on-ones named the right side of 71% of 577 knockouts in stored games."""
_CHANGE = """**Lose one on one to Staraptor:** Liepard, Kommo-o. Staraptor needs fewer hits to knock each of them out than they need against it.
- **Hippowdon**: beat Staraptor in 78.2% of about 44 weighted encounters (± 6.2%). Engine, one on one with common sets: Hippowdon has no move to compare.
  - Against the others (engine, one on one): beats Incineroar, Rotom; loses to Whimsicott; neither surely against Mr. Rime."""
_COUNTERS = """### Pokemon that beat Staraptor
**What Player A brought, one on one with it** (engine, by hits needed and speed): ahead of it: Raichu; behind it: Liepard; neither: Kingambit, Armarouge."""


def _told(answer: str) -> set[tuple[str, str, str]]:
    return {(claim.first, claim.result, claim.second) for claim in claims_in(answer)}


def test_the_four_are_read_as_one_on_ones() -> None:
    assert _told(_FOUR) == {
        ("Kingambit", "beats", "Whimsicott"), ("Kingambit", "beats", "Rotom"), ("Kingambit", "loses", "Incineroar"), ("Kingambit", "even", "Staraptor"),
        ("Toxapex", "loses", "Whimsicott"), ("Toxapex", "loses", "Staraptor"), ("Toxapex", "loses", "Incineroar")}


def test_the_plan_is_read_with_whom_to_use_and_whom_to_keep_away() -> None:
    assert _told(_PLAN) == {("Raichu", "beats", "Staraptor"), ("Aerodactyl", "beats", "Staraptor"), ("Liepard", "loses", "Staraptor"), ("Toxapex", "loses", "Staraptor")}


def test_a_replacement_is_read_against_the_threat_and_the_others() -> None:
    assert _told(_CHANGE) == {
        ("Liepard", "loses", "Staraptor"), ("Kommo-o", "loses", "Staraptor"), ("Hippowdon", "beats", "Staraptor"), ("Hippowdon", "beats", "Incineroar"),
        ("Hippowdon", "beats", "Rotom"), ("Hippowdon", "loses", "Whimsicott"), ("Hippowdon", "even", "Mr. Rime")}


def test_what_was_brought_against_a_named_threat_is_read() -> None:
    assert _told(_COUNTERS) == {("Raichu", "beats", "Staraptor"), ("Liepard", "loses", "Staraptor"), ("Kingambit", "even", "Staraptor"), ("Armarouge", "even", "Staraptor")}


def test_an_answer_with_no_one_on_one_makes_no_claim() -> None:
    assert claims_in("### Result\nPlayer B won. Player A's Raichu lost 40% HP.") == ()


_GARCHOMP = {"Garchomp": "Whimsicott can threaten it with Moonblast.", "Whimsicott": "Gholdengo threatens Whimsicott with Make It Rain."}


@pytest.mark.parametrize(("claim", "verdict"), [
    (Claim("Garchomp", "loses", "Whimsicott"), Verdict.ALIGNED),
    (Claim("Whimsicott", "beats", "Garchomp"), Verdict.ALIGNED),
    (Claim("Garchomp", "beats", "Whimsicott"), Verdict.CONTRADICTS),
    (Claim("Whimsicott", "loses", "Garchomp"), Verdict.CONTRADICTS),
    (Claim("Garchomp", "even", "Whimsicott"), Verdict.SILENT),  # the app takes no side
    (Claim("Garchomp", "beats", "Gholdengo"), Verdict.SILENT),  # Smogon does not name it here
    (Claim("Scrafty", "beats", "Noivern"), Verdict.SILENT),  # neither has an analysis
])
def test_advice_is_aligned_contradicted_or_not_mentioned(claim: Claim, verdict: Verdict) -> None:
    assert judge(claim, _analyses(**_GARCHOMP)).verdict is verdict


def test_a_finding_keeps_the_sentence_it_rests_on() -> None:
    finding = judge(Claim("Garchomp", "beats", "Whimsicott"), _analyses(**_GARCHOMP))
    assert [threat.sentence for threat in finding.evidence] == ["Whimsicott can threaten it with Moonblast."]


def test_two_pokemon_that_threaten_each_other_settle_nothing() -> None:
    both = _analyses(Garchomp="Whimsicott can threaten it with Moonblast.", Whimsicott="Garchomp can OHKO it with Poison Jab.")
    assert judge(Claim("Garchomp", "beats", "Whimsicott"), both).verdict is Verdict.SILENT


def test_a_mega_is_only_compared_with_a_pokemon_that_mega_evolved() -> None:
    text, claim = _analyses(Incineroar="Mega Raichu Y can use Focus Blast to threaten huge damage onto it."), Claim("Incineroar", "beats", "Raichu")
    assert judge(claim, text).verdict is Verdict.SILENT
    assert judge(claim, text, megas=frozenset({"Raichu"})).verdict is Verdict.CONTRADICTS


def test_one_mega_of_a_pokemon_says_nothing_about_its_other_mega() -> None:
    """Mega Charizard Y threatens Sylveon; the game had Mega Charizard X, which the app rightly has losing to it."""
    x, y = (megas_in(f"|-mega|p1a: Zard|Charizard|Charizardite {letter}\n") for letter in "XY")
    claim, other = Claim("Sylveon", "beats", "Charizard"), Claim("Charizard", "loses", "Garchomp")
    as_threat = _analyses(Sylveon="Mega Charizard Y in particular resists its attacks and threatens it with Weather Ball.")
    as_target = _analyses(Charizard="Mega Charizard Y fears Garchomp.")
    assert [judge(claim, as_threat, megas).verdict for megas in (x, y)] == [Verdict.SILENT, Verdict.CONTRADICTS]
    assert [judge(other, as_target, megas).verdict for megas in (x, y)] == [Verdict.SILENT, Verdict.ALIGNED]


def test_an_analysis_of_the_mega_says_nothing_about_the_base_forme() -> None:
    text, claim = _analyses(Glimmora="The most threatening foe to Mega Glimmora is Garchomp."), Claim("Glimmora", "loses", "Garchomp")
    assert judge(claim, text).verdict is Verdict.SILENT
    assert judge(claim, text, megas=frozenset({"Glimmora"})).verdict is Verdict.ALIGNED


_BASE = _analyses(Garchomp="Whimsicott can threaten it with Moonblast.", Incineroar="Mega Raichu Y threatens it.", Venusaur="Torkoal is a problem.")


def test_agreement_is_compared_with_the_same_threat_against_others() -> None:
    """Whimsicott beats Garchomp, which names it, and 1 of the 2 analysed Pokemon that do not."""
    told = [Claim("Garchomp", "loses", "Whimsicott"), Claim("Incineroar", "beats", "Whimsicott"), Claim("Venusaur", "loses", "Whimsicott"),
            Claim("Toxapex", "loses", "Whimsicott")]  # Toxapex has no analysis, so its silence means nothing
    found = rates([(claim, frozenset()) for claim in told], _BASE)
    assert (found.pairs, found.agrees, found.base_agrees) == (1, 1.0, 0.5)


def test_a_pair_seen_in_many_games_counts_once() -> None:
    told = [Claim("Garchomp", "loses", "Whimsicott")] * 5 + [Claim("Whimsicott", "loses", "Garchomp")] * 5 + [Claim("Incineroar", "beats", "Whimsicott")]
    found = rates([(claim, frozenset()) for claim in told], _BASE)
    assert (found.pairs, found.agrees, found.disagrees, found.base_disagrees) == (1, 0.5, 0.5, 1.0)


def test_a_threat_with_nothing_to_compare_with_is_left_out() -> None:
    assert rates([(Claim("Garchomp", "loses", "Whimsicott"), frozenset())], _BASE).pairs == 0


_WRONG = judge(Claim("Garchomp", "beats", "Whimsicott"), _BASE)


def test_a_contradiction_is_open_until_it_is_reviewed() -> None:
    assert open_contradictions([_WRONG], []) == (_WRONG,)
    assert open_contradictions([_WRONG], [Review.of(_WRONG, "effect", "Encore and Tailwind")]) == ()


def test_the_same_contradiction_said_the_other_way_round_is_reviewed_once() -> None:
    other = judge(Claim("Whimsicott", "loses", "Garchomp"), _BASE)
    assert open_contradictions([_WRONG, other], []) == (_WRONG,)
    assert open_contradictions([other], [Review.of(_WRONG, "effect", "")]) == ()


def test_a_review_no_longer_counts_when_smogon_changes_its_text() -> None:
    changed = judge(_WRONG.claim, _analyses(Garchomp="Whimsicott can lock it into a move with Encore."))
    assert open_contradictions([changed], [Review.of(_WRONG, "effect", "")]) == (changed,)


def test_only_a_contradiction_is_ever_open() -> None:
    assert open_contradictions([judge(Claim("Garchomp", "loses", "Whimsicott"), _BASE), judge(Claim("Garchomp", "beats", "Torkoal"), _BASE)], []) == ()


def test_an_app_error_that_was_fixed_and_comes_back_is_reported() -> None:
    assert returned_errors([_WRONG], [Review.of(_WRONG, "app_fixed", "")]) == (_WRONG,)
    assert returned_errors([_WRONG], [Review.of(_WRONG, "effect", "")]) == ()


def test_a_review_needs_a_known_decision() -> None:
    with pytest.raises(ValueError, match="maybe"):
        Review.of(_WRONG, "maybe", "")


def test_the_pokemon_that_mega_evolved_are_read_from_the_log_by_species() -> None:
    log = ("|poke|p1|Floette-Eternal, L50, F|\n|poke|p1|Raichu, L50|\n|switch|p1a: Flo|Floette-Eternal, L50, F|100/100\n"
           "|detailschange|p1a: Flo|Floette-Mega, L50, F\n|-mega|p1a: Flo|Floette-Eternal|Floettite\n|switch|p1a: Zap|Raichu, L50|100/100")
    assert megas_in(log) == {"Floette-Eternal"}
    assert megas_in("|-mega|p1a: Zap|Raichu|Raichunite Y\n") == {"Raichu", "Raichu Y"}


@pytest.mark.parametrize(("now", "alarm"), [
    (Rates(100, 0.50, 0.29, 0.34, 0.40), False),  # the same
    (Rates(100, 0.60, 0.20, 0.34, 0.40), False),  # better
    (Rates(100, 0.40, 0.39, 0.34, 0.40), True),
    (Rates(100, 0.60, 0.20, 0.55, 0.25), True),  # more agreement, but only because the threats now beat everyone
    (Rates(40, 0.60, 0.20, 0.34, 0.40), True),  # most of the advice is no longer read
])
def test_getting_worse_against_the_base_rate_raises_an_alarm(now: Rates, alarm: bool) -> None:
    assert bool(worse(now, Rates(100, 0.50, 0.29, 0.34, 0.40))) is alarm


def test_the_stored_reviews_and_baseline_can_be_read() -> None:
    """A typo in a decision, or the same contradiction decided twice, would hide a contradiction."""
    folder = Path(__file__).parent / "fixtures" / "smogon_alignment"
    reviews = [Review(**row) for row in json.loads((folder / "reviews.json").read_text(encoding="utf-8"))]
    assert reviews and len({(review.winner, review.loser, review.sentences) for review in reviews}) == len(reviews)
    assert Rates(**json.loads((folder / "baseline.json").read_text(encoding="utf-8"))).pairs > 100


def test_the_comparison_never_imports_the_product() -> None:
    assert "from src" not in Path("scripts/smogon_alignment.py").read_text(encoding="utf-8")
