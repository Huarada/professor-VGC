"""Partners, sets and roles against Smogon's Champions analyses (ADR-158). The sentences follow the shapes Smogon uses."""

import pytest

from scripts.smogon_teams import SetClaim, Share, compare_sets, options_in, partners, role_problems, sets_in, share_above_base, teams_in

_NAMES = ("Garchomp", "Whimsicott", "Charizard", "Kingambit", "Incineroar", "Sylveon", "Sinistcha", "Froslass", "Ninetales-Alola",
          "Torkoal", "Basculegion", "Tyranitar", "Archaludon", "Farigiraf", "Raichu")


def _analyses(species: str, text: str) -> dict:
    empty = {name: {"sets": {}} for name in _NAMES}
    return {**empty, species: {"sets": {"Set": {"description": f"<p>Intro.</p><strong>Good Partners and Synergies</strong>: {text}"}}}}


@pytest.mark.parametrize(("text", "expected"), [
    ("Whimsicott provides Tailwind, allowing Garchomp to outspeed Hydreigon and Incineroar.", {"Whimsicott"}),
    ("Fairy-type Pokemon such as Sylveon and Whimsicott check opposing Kingambit.", {"Sylveon", "Whimsicott"}),
    ("In return, Garchomp hits the Steel-types that threaten it, such as Kingambit.", set()),
    ("It threatens Ghost-types like Sinistcha and Farigiraf.", set()),
    ("Froslass, Sinistcha, and Farigiraf are all threatened by Kingambit's Kowtow Cleave.", set()),
    ("Garchomp pairs nicely with Kingambit, taking out opposing Charizard with ease.", {"Kingambit"}),
    ("Incineroar is another strong partner, using Fake Out to stop opposing Raichu.", {"Incineroar"}),
    ("Mega Charizard Y resists Fairy-type attacks.", {"Charizard"}),
    ("Weather setters like Alolan Ninetales and Torkoal overwrite rain; Tyranitar does too.", {"Ninetales-Alola", "Torkoal"}),
    ("Using Protect against foes like Basculegion-M is safe.", set()),
    ("The partner must stop opposing Sylveon. Basculegion-M appreciates this.", {"Basculegion"})])
def test_a_partner_is_what_the_sentence_is_about_and_not_the_foe_it_beats(text: str, expected: set[str]) -> None:
    assert set(partners("Garchomp", _analyses("Garchomp", text))) == expected


def test_a_partner_keeps_the_sentence_that_names_it() -> None:
    text = "Whimsicott provides Tailwind."
    assert partners("Garchomp", _analyses("Garchomp", text)) == {"Whimsicott": text}


def test_partners_are_read_against_how_often_the_same_partner_is_named_elsewhere() -> None:
    named = {"Garchomp": {"Whimsicott": "", "Incineroar": ""}, "Sylveon": {"Incineroar": ""}, "Torkoal": {}}
    said = {"Garchomp": ["Whimsicott", "Incineroar"], "Sylveon": ["Incineroar"], "Torkoal": ["Whimsicott"]}
    assert share_above_base(said, named) == Share(pairs=4, named=0.75, base=0.375)


_ANSWER = """### What Garchomp usually runs

**Garchomp: Highest rating tier with data** (gen9championsvgc2026regmc@1760)
- Items: Choice Scarf 52.3%, Life Orb 37.7%, Haban Berry 1.8%
- Abilities: Rough Skin 98.9%, Sand Veil 1.1%
- Moves: Dragon Claw 92.1%, Rock Slide 86.1%, Earthquake 83.1%, Swords Dance 73.6%, Protect 45.0%
- Most common spreads: Adamant (2 HP / 32 Atk / 0 Def / 0 SpA / 0 SpD / 32 Spe); Jolly (2 HP / 32 Atk / 0 Def / 0 SpA / 0 SpD / 32 Spe)

**Garchomp-Mega-Z: Highest rating tier with data** (gen9championsvgc2026regmc@1760)
- Items: Garchompite Z 100.0%
- Moves: Protect 99.5%
- Most common spreads: Bold (32 HP / 0 Atk / 32 Def / 0 SpA / 0 SpD / 2 Spe)
"""
_SETS = {"Garchomp": {
    "Scarf": {"moves": ["Earthquake", ["Dragon Claw", "Stomping Tantrum"], "Rock Slide", "Protect"], "item": ["Choice Scarf", "Focus Sash"],
              "nature": ["Adamant", "Jolly"], "evs": [{"hp": 14, "atk": 20, "spe": 32}, {"hp": 32, "atk": 32, "spe": 2}]},
    "Mega": {"moves": ["Draco Meteor"], "item": "Garchompite Z", "nature": "Modest", "evs": {"hp": 2, "spa": 32, "spe": 32}}}}


def test_the_sets_are_read_from_the_answer() -> None:
    base, mega = sets_in(_ANSWER)
    assert (base.species, base.source) == ("Garchomp", "gen9championsvgc2026regmc@1760")
    assert list(base.items) == ["Choice Scarf", "Life Orb", "Haban Berry"] and base.items["Life Orb"] == 37.7
    assert list(base.moves)[:2] == ["Dragon Claw", "Rock Slide"]
    assert base.nature == "Adamant" and base.points == {"hp": 2, "atk": 32, "def": 0, "spa": 0, "spd": 0, "spe": 32}
    assert mega.species == "Garchomp-Mega-Z"


def test_each_part_of_a_set_is_compared_with_the_sets_of_the_same_forme() -> None:
    texts = {"Garchomp": {"sets": {"Scarf": {"description": "Life Orb is an option."}}}}
    base, mega = (compare_sets(claim, _SETS, texts) for claim in sets_in(_ANSWER))
    assert base is not None and mega is not None
    assert base.item == "recommended" and base.nature == "recommended"
    assert base.moves == {"Dragon Claw": "recommended", "Rock Slide": "recommended", "Earthquake": "recommended", "Swords Dance": "not named"}
    assert base.points_apart == 12  # 14/20/32 is 12 points away from 2/32/32, the bulky spread 30
    assert base.missing_items == ("Focus Sash",)  # Smogon recommends it and the answer never shows it
    assert mega.item == "recommended" and mega.nature == "not named" and mega.points_apart == 62


def test_an_option_only_the_text_names_is_told_apart() -> None:
    answer = _ANSWER.replace("Choice Scarf 52.3%, Life Orb 37.7%", "Life Orb 52.3%, Choice Scarf 37.7%")
    texts = {"Garchomp": {"sets": {"Scarf": {"description": "Life Orb is an option."}}}}
    found = compare_sets(sets_in(answer)[0], _SETS, texts)
    assert found is not None and found.item == "named in the text"


def test_a_pokemon_without_an_analysis_is_not_compared() -> None:
    assert compare_sets(sets_in(_ANSWER)[0], {}, {}) is None


@pytest.mark.parametrize(("tags", "moves", "name", "text", "wrong"), [
    (["trick_room"], ["Trick Room"], "Support", "", []), (["trick_room"], ["Moonblast"], "Support", "", ["trick_room"]),
    (["pivot"], ["Parting Shot"], "Support", "", []), (["pivot"], ["Moonblast", "Protect"], "Tailwind Support", "", ["pivot"]),
    (["safe_swapper"], ["Protect", "Earthquake"], "Fast Attacker", "", ["safe_swapper"]),
    (["hyper_offense"], ["Tailwind", "Moonblast"], "Tailwind Support", "", ["hyper_offense"]),
    (["speed_control"], ["Tailwind"], "Tailwind Support", "", []), (["redirection"], ["Rage Powder"], "Redirection Support", "", []),
    (["sweeper"], ["Dragon Dance"], "Attacker", "", []), (["sweeper"], ["Protect"], "Bulky Support", "", ["sweeper"]),
    (["perish_trap"], ["Protect"], "Fast Attacker", "Its ability Shadow Tag traps foes.", []),
    (["speed_control"], ["Protect"], "Attacker", "It can run Icy Wind in place of Protect.", []),
    ([], ["Protect"], "Attacker", "", [])])
def test_a_role_needs_a_move_a_set_name_or_the_text_behind_it(tags, moves, name, text, wrong) -> None:
    sets = {"Garchomp": {name: {"moves": moves, "item": "Leftovers", "nature": "Bold", "evs": {}}}}
    texts = {"Garchomp": {"sets": {name: {"description": text}}}}
    assert role_problems("Garchomp", tags, sets, texts) == wrong


def test_a_mega_without_a_letter_is_not_compared_with_the_set_of_mega_z():
    sets = {"Garchomp": {"Mega": {"moves": ["Draco Meteor"], "item": "Garchompite Z", "nature": "Modest", "evs": {"spa": 32}}}}
    claim = SetClaim("Garchomp-Mega", "x@0", {"Garchompite": 100.0}, {"Earthquake": 90.0}, "Jolly", {"atk": 32})
    assert compare_sets(claim, sets, {}) is None


def test_the_replacements_an_answer_suggests():
    answer = ("**Pokemon that beat Kingambit most reliably in the usage data** (x):\n- **Sneasler**: beat Kingambit in 61.0% of about 90 weighted encounters\n"
              "  - Against the others (engine, one on one): beats Milotic.\n- **Mega Lucario**: fast\n")
    assert options_in(answer) == ["Sneasler"]


def test_each_player_s_team_from_the_log():
    log = "|player|p1|Player A|1|\n|player|p2|Player B|2|\n|poke|p1|Milotic, L50, F|\n|poke|p2|Urshifu-*, L50|\n|poke|p1|Garchomp, L50, M|\n"
    assert teams_in(log) == {"Player A": ["Milotic", "Garchomp"], "Player B": ["Urshifu"]}


def test_partners_without_a_title_are_the_items_after_the_checks() -> None:
    """24 of the 69 analyses list what threatens it first and its partners after, under "Usage Tips"."""
    tips = ("<h4>Usage Tips</h4> <ul> <li> <p>Kingambit takes both of its attacks.</p> </li> <li> <p>Pelipper is a great partner, as it sets rain.</p> </li> "
            "<li> <p>Grimmsnarl increases its bulk with Light Screen.</p> </li> </ul>")
    analyses = {name: {"sets": {"Main Set": {"description": tips if name == "Archaludon" else ""}}} for name in ("Archaludon", "Kingambit", "Pelipper", "Grimmsnarl")}
    assert list(partners("Archaludon", analyses)) == ["Pelipper", "Grimmsnarl"]
