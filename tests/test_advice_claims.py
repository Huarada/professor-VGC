"""KO claims and switch advice are checked against the engine's evidence; a Protect target is no alternative (ADR-086)."""

from __future__ import annotations

from src.adapters.parsers.showdown_parser import ShowdownReplayParser
from src.domain.models import (
    DecisionKind,
    DecisionOption,
    GameState,
    MetaContext,
    OptimalMoveOption,
    TurnCheck,
)
from src.services.advice_claims import ko_claim_issues, presence_issues, switch_advice_issues
from src.services.battle_context import outcome_summary
from src.services.turn_simulator import TurnReplaySimulator
from tests.conftest import FakeCalcEngine


def _game(*turn_lines: str) -> GameState:
    lines = ["|player|p1|Ana|1|1", "|player|p2|Bob|2|1", "|poke|p1|Swampert, L50|", "|poke|p1|Venusaur, L50|",
             "|poke|p1|Grimmsnarl, L50|", "|poke|p2|Samurott-Hisui, L50|", "|poke|p2|Pelipper, L50|", "|start",
             "|switch|p1a: Swampert|Swampert, L50|100/100", "|switch|p1b: Grimmsnarl|Grimmsnarl, L50|100/100",
             "|switch|p2a: Samurott|Samurott-Hisui, L50|100/100", "|switch|p2b: Pelipper|Pelipper, L50|100/100",
             "|turn|1", *turn_lines, "|win|Bob"]
    return ShowdownReplayParser().parse({"formatid": "gen9championsvgc2026regmb", "log": "\n".join(lines)})


_STATE = _game("|move|p1a: Swampert|Ice Punch|p2b: Pelipper", "|-damage|p2b: Pelipper|70/100", "|turn|2")
_CHECKS = [
    TurnCheck(turn=1, actor="Swampert", actor_player="p1", move="Ice Punch", best_alternatives=[
        OptimalMoveOption(move="Wave Crash", target="Samurott-Hisui", target_player="p2", ko_chance_text="guaranteed 2HKO")]),
    TurnCheck(turn=2, actor="Swampert", actor_player="p1", move="Ice Punch", best_alternatives=[
        OptimalMoveOption(move="Wave Crash", target="Samurott-Hisui", target_player="p2", ko_chance_text="guaranteed OHKO")],
        decision_options=[DecisionOption(kind=DecisionKind.SWITCH, summary="", switch_to="Venusaur")]),
]


def test_a_guaranteed_ohko_the_engine_computed_as_a_2hko_on_that_turn_is_flagged() -> None:
    wrong = "On turn 1, using Wave Crash against Samurott-Hisui would have secured a KO due to its guaranteed OHKO."
    issues = ko_claim_issues(wrong, _STATE, _CHECKS)
    assert len(issues) == 1 and "guaranteed 2HKO" in issues[0] and "turn 1" in issues[0]
    assert ko_claim_issues(wrong.replace("turn 1", "turn 2"), _STATE, _CHECKS) == []  # it was an OHKO by then
    # the turn comes from the previous sentence of the same bullet
    two = "- On turn 1, Swampert should have attacked. Wave Crash into Samurott-Hisui was a guaranteed OHKO."
    assert ko_claim_issues(two, _STATE, _CHECKS)


def test_hedged_or_probability_ko_wording_and_unknown_pairs_are_left_alone() -> None:
    for text in ("On turn 1, Wave Crash into Samurott-Hisui risked a potential OHKO.",
                 "On turn 1, Wave Crash into Samurott-Hisui had a 31.3% chance to OHKO.",
                 "On turn 1, Wave Crash into Samurott-Hisui was a guaranteed 2HKO.",
                 "On turn 1, Ice Punch into Pelipper was a guaranteed OHKO."):  # no engine KO text for that pair
        assert ko_claim_issues(text, _STATE, _CHECKS) == [], text


def test_the_attacker_named_with_a_possessive_is_not_taken_as_the_target() -> None:
    text = "On turn 1, Samurott-Hisui's Wave Crash would be a guaranteed OHKO."
    assert ko_claim_issues(text, _STATE, _CHECKS) == []  # no target named: Samurott-Hisui is the attacker


def test_only_switches_the_engine_lists_may_be_advised() -> None:
    assert switch_advice_issues("On turn 2, switching Swampert out to Venusaur would have been safer.", _STATE, _CHECKS) == []
    assert switch_advice_issues("On turn 1, switching Swampert out to Venusaur would have been safer.", _STATE, _CHECKS)
    assert switch_advice_issues("Player A should consider switching to Grimmsnarl more often.", _STATE, _CHECKS)
    assert switch_advice_issues("On turn 1, Ana switched Swampert out for Venusaur.", _STATE, _CHECKS) == []  # narration


def test_no_alternative_or_threat_points_at_a_pokemon_behind_protect() -> None:
    state = _game("|move|p2a: Samurott|Protect|p2a: Samurott", "|-singleturn|p2a: Samurott|Protect",
                  "|move|p1a: Swampert|Ice Punch|p2b: Pelipper", "|-damage|p2b: Pelipper|70/100",
                  "|move|p2b: Pelipper|Hurricane|p1a: Swampert", "|-damage|p1a: Swampert|80/100", "|turn|2",
                  "|move|p1a: Swampert|Wave Crash|p2a: Samurott", "|-damage|p2a: Samurott|50/100")
    state.sides[0].team[0].moves.append("Wave Crash")
    checks = TurnReplaySimulator(FakeCalcEngine()).simulate(state, MetaContext())
    turn1 = next(c for c in checks if c.turn == 1 and c.actor == "Swampert")
    assert all(a.target != "Samurott-Hisui" for a in turn1.best_alternatives)
    assert all(t.attacker != "Samurott-Hisui" for t in turn1.incoming_threats)
    turn2 = next(c for c in checks if c.turn == 2)
    assert any(a.target == "Samurott-Hisui" for a in turn2.best_alternatives)  # not protected on turn 2


def test_the_named_timeline_states_the_loser() -> None:
    assert "Loser: Ana. Coaching 'the losing player' means coaching Ana." in outcome_summary(_STATE, named_sides=True)


def test_the_target_is_the_pokemon_named_closest_before_the_claim() -> None:
    text = ("On turn 1, Swampert used Wave Crash against Pelipper, but it would have been better to target Samurott-Hisui, "
            "which would have taken a guaranteed OHKO.")
    issues = ko_claim_issues(text, _STATE, _CHECKS)
    assert len(issues) == 1 and "Samurott-Hisui" in issues[0]


def test_presence_advice_names_only_pokemon_that_could_follow_it() -> None:
    state = _game("|move|p2a: Samurott|Protect|p2a: Samurott", "|-singleturn|p2a: Samurott|Protect",
                  "|move|p1a: Swampert|Ice Punch|p2b: Pelipper", "|-damage|p2b: Pelipper|70/100", "|turn|2")
    flagged = [
        "On turn 1, Bob's Samurott-Hisui could have used Protect to stop Ice Punch.",  # it did Protect
        "On turn 1, Swampert should have attacked Samurott-Hisui instead.",  # it was behind Protect
        "On turn 1, Venusaur should have used Protect.",  # not on the field
    ]
    for text in flagged:
        assert presence_issues(text, state), text
    fine = [
        "On turn 1, Swampert could have switched to Venusaur.",  # a switch-in is off the field by definition
        "On turn 1, instead of using Protect with Samurott-Hisui, Bob could have attacked.",  # narration of what it did
        "On turn 1, consider replacing **Protect** on Samurott-Hisui with an attack.",  # its own Protect, not a target
        "Lead with Venusaur on turn 1 next time.",
        "On turn 1, Bob's Samurott-Hisui used Protect while it could have used Ceaseless Edge.",  # narrated, not advised
        "On turn 1, Ana should have seen Swampert use Protect against Samurott-Hisui.",  # Swampert's Protect, no attack
    ]
    for text in fine:
        assert presence_issues(text, state) == [], text


def test_a_claim_about_an_uncomputed_move_does_not_fall_back_to_an_earlier_move() -> None:
    state = _game("|move|p1a: Swampert|Ice Punch|p2b: Pelipper", "|-damage|p2b: Pelipper|70/100", "|turn|2")
    state.sides[0].team[0].moves.append("Earthquake")
    text = "On turn 1, Wave Crash into Samurott-Hisui was fine, but Earthquake would have been a guaranteed OHKO."
    assert ko_claim_issues(text, state, _CHECKS) == []
    assert ko_claim_issues("On turn 1, Wave Crash into Samurott-Hisui was a guaranteed OHKO.", state, _CHECKS)


def test_a_switch_the_log_shows_on_that_turn_is_narration() -> None:
    state = _game("|switch|p1a: Venusaur|Venusaur, L50|100/100", "|turn|2")
    assert switch_advice_issues("**Turn 1: Switching to Venusaur** was fine, instead of attacking.", state, _CHECKS) == []
    assert switch_advice_issues("On turn 1, switching to Venusaur would have been strategic.", _STATE, _CHECKS)


def test_a_lead_pair_is_not_a_presence_claim() -> None:
    assert presence_issues("On turn 1 you should lead with Swampert and Venusaur.", _STATE) == []


def test_protect_advice_is_read_in_both_word_orders() -> None:
    state = _game("|move|p2a: Samurott|Protect|p2a: Samurott", "|-singleturn|p2a: Samurott|Protect",
                  "|move|p1a: Swampert|Ice Punch|p2b: Pelipper", "|-damage|p2b: Pelipper|70/100", "|turn|2")
    for text in ("On turn 1, Protect could have saved Samurott-Hisui from Ice Punch.",
                 "In Turn 1, using **Protect** would have kept Bob's **Samurott-Hisui** healthy.",
                 "Protect on turn 1 might have protected Samurott-Hisui.",
                 "Bob should have used Protect on Samurott-Hisui (Turn 1) against Ice Punch."):
        assert any("did use Protect" in issue for issue in presence_issues(text, state)), text
    for text in ("On turn 1, Protect could have saved Pelipper.",  # it did not use Protect
                 "On turn 1, Protect from Pelipper could have stalled Samurott-Hisui.",  # Pelipper's Protect
                 "On turn 1, attacking instead of using Protect would have saved Samurott-Hisui.",  # advises the attack
                 "On turn 1, attacking rather than **Protect** would have saved Samurott-Hisui.",
                 "On turn 1, Bob should have attacked instead of using Protect on Samurott-Hisui.",
                 "On turn 1, Protect saved Samurott-Hisui and Bob could have attacked with Pelipper."):  # narration
        assert presence_issues(text, state) == [], text


def _mirror(*turn_lines: str) -> GameState:
    lines = ["|player|p1|Ana|1|1", "|player|p2|Bob|2|1", "|poke|p1|Kingambit, L50|", "|poke|p1|Swampert, L50|",
             "|poke|p1|Venusaur, L50|", "|poke|p2|Kingambit, L50|", "|poke|p2|Pelipper, L50|", "|poke|p2|Venusaur, L50|",
             "|start", "|switch|p1a: Kingambit|Kingambit, L50|100/100", "|switch|p1b: Swampert|Swampert, L50|100/100",
             "|switch|p2a: Kingambit|Kingambit, L50|100/100", "|switch|p2b: Pelipper|Pelipper, L50|100/100",
             "|turn|1", *turn_lines, "|win|Bob"]
    return ShowdownReplayParser().parse({"formatid": "gen9championsvgc2026regmb", "log": "\n".join(lines)})


def test_in_a_mirror_presence_is_read_for_the_named_side() -> None:
    state = _mirror("|switch|p2b: Venusaur|Venusaur, L50|100/100", "|move|p2a: Kingambit|Protect|p2a: Kingambit",
                    "|-singleturn|p2a: Kingambit|Protect", "|move|p1a: Kingambit|Iron Head|p2b: Venusaur",
                    "|-damage|p2b: Venusaur|70/100", "|turn|2")
    assert presence_issues("On turn 1, Bob's Kingambit should have used Protect.", state)
    assert presence_issues("On turn 1, Ana's Kingambit should have used Protect.", state) == []  # hers did not
    assert presence_issues("On turn 1, Kingambit should have used Protect.", state) == []  # whose is unknown
    assert presence_issues("Bob's choices were slow. On turn 1, Kingambit should have used Protect.", state)  # Bob's line
    assert presence_issues("Ana's choices were slow. On turn 1, Kingambit should have used Protect.", state) == []
    assert presence_issues("Ana and Bob were slow. On turn 1, Kingambit should have used Protect.", state) == []
    # the line's player is the attacker here, so the target may be either Kingambit
    assert presence_issues("Bob was slow. On turn 1, Pelipper should have attacked Kingambit.", state) == []
    assert presence_issues("On turn 1, Ana's Venusaur should have used Sludge Bomb.", state)  # only Bob's was on the field
    assert presence_issues("On turn 1, Venusaur should have used Sludge Bomb.", state) == []


def test_a_pokemon_switched_out_on_a_turn_was_on_the_field_for_its_choices() -> None:
    state = _mirror("|switch|p2b: Venusaur|Venusaur, L50|100/100", "|move|p1a: Kingambit|Iron Head|p2b: Venusaur",
                    "|-damage|p2b: Venusaur|70/100", "|turn|2", "|move|p1a: Kingambit|Iron Head|p2b: Venusaur",
                    "|-damage|p2b: Venusaur|40/100", "|turn|3")
    assert presence_issues("On turn 1, Pelipper should have used Hurricane.", state) == []
    assert presence_issues("On turn 2, Pelipper should have used Hurricane.", state)


def test_in_a_mirror_one_sides_switch_does_not_hide_advice_to_the_other() -> None:
    state = _mirror("|switch|p2b: Venusaur|Venusaur, L50|100/100", "|turn|2")
    assert switch_advice_issues("On turn 1, Ana should have considered switching to Venusaur.", state, [])
    assert switch_advice_issues("On turn 1, instead of switching to Bob's Venusaur, attacking was better.", state, []) == []
    assert switch_advice_issues("Turn 1: Switching to Venusaur was fine, instead of attacking.", state, []) == []
    bobs = [TurnCheck(turn=1, actor="Pelipper", actor_player="p2", move="Hurricane", decision_options=[
        DecisionOption(kind=DecisionKind.SWITCH, summary="", switch_to="Venusaur")])]
    quiet = _mirror("|move|p1a: Kingambit|Iron Head|p2b: Pelipper", "|-damage|p2b: Pelipper|70/100", "|turn|2")
    assert switch_advice_issues("On turn 1, Bob should have considered switching to Venusaur.", quiet, bobs) == []
    assert switch_advice_issues("On turn 1, Ana should have considered switching to Venusaur.", quiet, bobs)


def test_switch_in_suggestions_and_pokemon_kept_for_later_are_not_presence_claims() -> None:
    """ADR-117: three false positives of the ADR-092 holdout check, in the shape of their real sentences."""
    for text in ("On turn 1, switching Swampert for either Grimmsnarl or Venusaur would have preserved their health.",
                 "On turn 1, you could have **switched** Swampert out for a more offensive pivot like **Venusaur**.",
                 "On turn 1, a more offensive pivot like Venusaur could have pressured Pelipper.",
                 "On turn 1, Ana could have reset the weather while also countering Ana's **Venusaur** in later turns.",
                 "On turn 1, Ana could keep Venusaur in the back."):
        assert presence_issues(text, _STATE) == [], text
    for text in ("On turn 1, Venusaur should have used Protect.",  # still a real presence error
                 "On turn 1, Ana should have switched Swampert out, and Venusaur should have used Sludge Bomb."):
        assert presence_issues(text, _STATE), text


def test_a_guaranteed_ko_that_the_damage_range_proves_is_supported() -> None:
    """ADR-117: 60.9-72.1% always KOs in two hits, although the engine's text said only "18.8% chance to OHKO"."""
    from src.domain.models import TurnDamageCheck

    checks = [TurnCheck(turn=1, actor="Swampert", actor_player="p1", move="Ice Punch", damage_checks=[
        TurnDamageCheck(target="Pelipper", target_player="p2", projected_min_percent=60.9, projected_max_percent=72.1,
                        projected_ko_text="18.8% chance to OHKO")])]
    assert ko_claim_issues("On turn 1, Ice Punch into Pelipper was a guaranteed 2HKO.", _STATE, checks) == []
    assert ko_claim_issues("On turn 1, Ice Punch into Pelipper was a guaranteed OHKO.", _STATE, checks)
    half = [TurnCheck(turn=1, actor="Swampert", actor_player="p1", move="Ice Punch", damage_checks=[
        TurnDamageCheck(target="Pelipper", target_player="p2", target_hp_before_percent=40.0, projected_min_percent=20.0,
                        projected_max_percent=24.0, projected_ko_text="guaranteed 2HKO")])]
    assert ko_claim_issues("On turn 1, Ice Punch into Pelipper was a guaranteed 2HKO.", _STATE, half) == []
    assert ko_claim_issues("On turn 1, Ice Punch into Pelipper was a guaranteed OHKO.", _STATE, half)
