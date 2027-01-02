"""BO1 reviews print only facts and reasons written by code; the model selects ids (ADR-097)."""

from __future__ import annotations

import json
from typing import Any

import pytest

from src.adapters.parsers.showdown_parser import ShowdownReplayParser
from src.domain.models import (
    DecisionKind,
    DecisionOption,
    GameState,
    OptimalMoveOption,
    ProtectRead,
    TurnCheck,
    TurnDamageCheck,
    WastedAction,
)
from src.domain.review_facts import ReviewCatalog, ReviewFact
from src.services.review_answer import NOTHING_FITS, render_review, review_answer
from src.services.review_facts import build_review_catalog, reviews_this_game
from src.services.turning_point import find_turning_point

_LEADS = ["|switch|p1a: Garchomp|Garchomp, L50|100/100", "|switch|p1b: Sableye|Sableye, L50|100/100",
          "|switch|p2a: Pelipper|Pelipper, L50|100/100", "|switch|p2b: Torkoal|Torkoal, L50|100/100"]
_HIT = ["|move|p1a: Garchomp|Dragon Claw|p2a: Pelipper", "|-damage|p2a: Pelipper|60/100"]


def _state(*lines: str, winner: str = "Bob", leads: list[str] = _LEADS) -> GameState:
    log = ["|player|p1|Ana|1|1", "|player|p2|Bob|2|1", "|start", *leads, *lines, f"|win|{winner}"]
    return ShowdownReplayParser().parse({"formatid": "gen9championsvgc2026regmb", "log": "\n".join(log)})


def _catalog(state: GameState, question: str = "Coach the losing player.", *, wasted: tuple[WastedAction, ...] = (),
             **checks: dict[str, Any]) -> ReviewCatalog:
    """The catalog, with the named move's checks ("Dragon_Claw={...}") filled in."""
    assert state.outcome is not None
    moves = [event for event in state.outcome.events if event.kind == "move" and event.move]
    made = [TurnCheck(turn=e.turn, actor=e.actor, actor_player=e.actor_player, move=e.move,
                      **checks.get(e.move.replace(" ", "_").replace("-", "_"), {})) for e in moves]
    catalog = build_review_catalog(question, state, made, turning_point=find_turning_point(state), wasted=wasted,
                                   synergies=(), reads=())
    assert catalog is not None
    return catalog


def _changes(catalog: ReviewCatalog) -> list[str]:
    return [fact.text for fact in catalog.facts if fact.section == "changes"]


def _damage(target: str = "Pelipper", **fields: Any) -> TurnDamageCheck:
    return TurnDamageCheck(target=target, target_player="p2", **{"target_hp_before_percent": 100.0,
                                                                 "actual_damage_percent": 40.0, **fields})


def _sure_ko(move: str = "Rock Slide", target: str = "Torkoal", text: str = "guaranteed OHKO") -> dict[str, Any]:
    return {"damage_checks": [_damage()], "best_alternatives": [OptimalMoveOption(
        move=move, target=target, target_player="p2", min_percent=110, max_percent=130, ko_chance_text=text)]}


def test_a_sure_knockout_the_move_used_did_not_get_is_advice_with_its_reason() -> None:
    catalog = _catalog(_state("|turn|1", *_HIT, "|turn|2"), Dragon_Claw=_sure_ko())
    (fact,) = [fact for fact in catalog.facts if fact.section == "changes"]
    assert fact.text == "Instead of Dragon Claw, Ana's Garchomp could have used Rock Slide into Bob's Torkoal."
    assert "110-130%" in fact.reason and "The target had 100% HP" in fact.reason and "With the set it assumed" in fact.reason


@pytest.mark.parametrize("option", [
    _sure_ko(text="62.5% chance to OHKO"), _sure_ko(text="guaranteed 2HKO"), _sure_ko(text="guaranteed OHKO after sandstorm damage"),
    _sure_ko("Fake Out"), _sure_ko("Solar Beam"), _sure_ko("Focus Punch"), _sure_ko("Zap Cannon"),
    _sure_ko("Earthquake"),  # it would also hit its own partner
    _sure_ko("Dragon Claw", "Pelipper"),  # what it already did
    {**_sure_ko(), "damage_checks": [_damage(projected_ko_text="guaranteed OHKO")]},
])
def test_an_alternative_that_is_not_surely_better_is_not_advice(option: dict[str, Any]) -> None:
    assert _changes(_catalog(_state("|turn|1", *_HIT, "|turn|2"), Dragon_Claw=option)) == []


@pytest.mark.parametrize("turn", [
    ["|switch|p2b: Torkoal|Torkoal, L50|100/100", *_HIT],  # the switch was not known when the turn was chosen
    ["|move|p2a: Pelipper|Follow Me|p2a: Pelipper", *_HIT],
    ["|move|p2a: Pelipper|Wide Guard|p2a: Pelipper", *_HIT],
    ["|move|p2a: Pelipper|Encore|p1a: Garchomp", *_HIT],
    ["|move|p1b: Sableye|Foul Play|p2b: Torkoal", "|-damage|p2b: Torkoal|50/100", *_HIT],  # its HP changed first
    [*_HIT, "|move|p1b: Sableye|Foul Play|p2b: Torkoal", "|-damage|p2b: Torkoal|0 fnt", "|faint|p2b: Torkoal"],
    ["|move|p2b: Torkoal|Substitute|p2b: Torkoal", *_HIT],
    ["|-item|p1a: Garchomp|Choice Scarf|[from] ability: Frisk|[of] p2a: Pelipper", *_HIT],
    ["|move|p1a: Garchomp|Dragon Claw|p2a: Pelipper", "|-damage|p2a: Pelipper|0 fnt", "|faint|p2a: Pelipper"],
    # ADR-119, found by the final measurement: an Instructed repeat of the move made the knockout
    [*_HIT, "|move|p1b: Sableye|Instruct|p1a: Garchomp", "|-singleturn|p1a: Garchomp|move: Instruct|[of] p1b: Sableye",
     "|move|p1a: Garchomp|Dragon Claw|p2a: Pelipper", "|-damage|p2a: Pelipper|0 fnt", "|faint|p2a: Pelipper"],
])
def test_an_alternative_is_left_out_when_the_turn_could_make_it_wrong(turn: list[str]) -> None:
    assert _changes(_catalog(_state("|turn|1", *turn, "|turn|2"), Dragon_Claw=_sure_ko())) == []


def test_replacing_a_move_must_not_change_who_acts_first() -> None:
    later = ["|move|p2b: Torkoal|Heat Wave|p1a: Garchomp", "|-damage|p1a: Garchomp|80/100"]
    for move in ("Protect", "Swords Dance"):  # a status move may have had priority
        option = {move.replace(" ", "_"): {**_sure_ko(), "damage_checks": []}}
        used = f"|move|p1a: Garchomp|{move}|p1a: Garchomp"
        assert _changes(_catalog(_state("|turn|1", used, *later, "|turn|2"), **option)) == []
        assert len(_changes(_catalog(_state("|turn|1", used, "|turn|2"), **option))) == 1  # no opponent acted after it
    first = _state("|turn|1", *later, *_HIT, "|turn|2")
    assert _changes(_catalog(first, Dragon_Claw=_sure_ko("Extreme Speed"))) == []  # it would have moved earlier
    assert len(_changes(_catalog(first, Dragon_Claw=_sure_ko()))) == 1


def test_advice_is_only_for_the_player_the_question_is_about() -> None:
    state = _state("|turn|1", *_HIT, "|turn|2", winner="Ana")  # Garchomp's player won
    assert _catalog(state, Dragon_Claw=_sure_ko()).advised == ("Bob",)
    assert _changes(_catalog(state, Dragon_Claw=_sure_ko())) == []
    for question in ("Coach both players.", "What should Ana change?"):
        assert len(_changes(_catalog(state, question, Dragon_Claw=_sure_ko()))) == 1


_KO = ["|move|p2b: Torkoal|Heat Wave|p1a: Garchomp", "|-damage|p1a: Garchomp|0 fnt", "|faint|p1a: Garchomp"]


def _option(kind: DecisionKind, **fields: Any) -> dict[str, Any]:
    return {"damage_checks": [_damage()], "decision_options": [DecisionOption(kind=kind, against="Torkoal", **fields)]}


_PROTECT = _option(DecisionKind.PROTECT, move="Protect", summary="Protect would have blocked Torkoal's Heat Wave (90%-110%).")
_SWITCH = _option(DecisionKind.SWITCH, switch_to="Rotom-Wash", max_percent_taken=20.0, summary="Switching out was safe.")


def test_a_protect_option_must_answer_the_hit_that_knocked_it_out() -> None:
    catalog = _catalog(_state("|turn|2", *_HIT, *_KO, "|turn|3"), Dragon_Claw=_PROTECT)
    (fact,) = [fact for fact in catalog.facts if fact.section == "changes"]
    assert fact.reason == ("Bob's Torkoal knocked it out with Heat Wave later that turn. It had not shown Heat Wave before that turn, "
                           "so this is clear only in hindsight.")
    shown = ["|turn|1", "|move|p2b: Torkoal|Heat Wave|p1b: Sableye", "|-damage|p1b: Sableye|60/100"]
    (fact,) = [fact for fact in _catalog(_state(*shown, "|turn|2", *_HIT, *_KO, "|turn|3"), Dragon_Claw=_PROTECT).facts if fact.section == "changes"]
    assert fact.reason == "Bob's Torkoal knocked it out with Heat Wave later that turn."
    other = [line.replace("Heat Wave", "Eruption") for line in _KO]
    protected = ["|turn|1", "|move|p1a: Garchomp|Protect|p1a: Garchomp", "|turn|2"]
    for lines in (["|turn|2", *_HIT], ["|turn|2", *_HIT, *other], [*protected, *_HIT, *_KO],
                  ["|turn|2", "|move|p2a: Pelipper|Taunt|p1a: Garchomp", *_HIT, *_KO]):
        assert _changes(_catalog(_state(*lines, "|turn|3"), Dragon_Claw=_PROTECT)) == [], lines


def test_a_switch_option_needs_a_real_threat_and_no_trap() -> None:
    assert len(_changes(_catalog(_state("|turn|2", *_HIT, *_KO, "|turn|3"), Dragon_Claw=_SWITCH))) == 1
    unknown = _option(DecisionKind.SWITCH, switch_to="Rotom-Wash", max_percent_taken=0.0, summary="Safe.")
    assert _changes(_catalog(_state("|turn|2", *_HIT, *_KO, "|turn|3"), Dragon_Claw=unknown)) == []
    trapped = ["|turn|1", "|move|p2b: Torkoal|Fire Spin|p1a: Garchomp", "|turn|2"]
    assert _changes(_catalog(_state(*trapped, *_HIT, *_KO, "|turn|3"), Dragon_Claw=_SWITCH)) == []


def test_speed_control_is_listed_once_and_never_on_the_last_turn() -> None:
    option = _option(DecisionKind.SPEED_CONTROL, move="Tailwind", summary="Tailwind flips the speed order.")
    state = _state("|turn|1", *_HIT, "|turn|2", *_HIT, "|turn|3", *_HIT)
    facts = [fact for fact in _catalog(state, Dragon_Claw=option).facts if fact.section == "changes"]
    assert [fact.turn for fact in facts] == [1]
    assert _changes(_catalog(_state("|turn|1", *_HIT), Dragon_Claw=option)) == []


def test_a_lead_option_needs_both_leads_on_the_field_and_full_hp() -> None:
    question = "Coach the losing player on leads."
    full = {"Dragon_Claw": {**_SWITCH, "actor_hp_percent": 100.0}}
    catalog = _catalog(_state("|turn|1", *_HIT, "|turn|2"), question, **full)
    assert _changes(catalog) == ["Lead option for Ana: Rotom-Wash in place of Garchomp, against the same opposing leads."]
    assert catalog.lead_note.startswith("Ana led Garchomp and Sableye; Bob led Pelipper and Torkoal.")
    for lines, extra in (
            (["|turn|1", *_HIT], {"actor_hp_percent": 50.0}),
            (["|turn|1", *_HIT], {"actor_hp_percent": 100.0, "conditions": ["Rain"]}),
            (["|turn|1", "|switch|p1b: Rotom|Rotom-Heat, L50|100/100", *_HIT], {"actor_hp_percent": 100.0})):
        changed = _catalog(_state(*lines, "|turn|2"), question, Dragon_Claw={**_SWITCH, **extra})
        assert _changes(changed) == [] and "No lead change passed" in changed.lead_note


def test_the_main_threat_needs_two_knockouts() -> None:
    second = [line.replace("p1a: Garchomp", "p1b: Sableye") for line in _KO]
    catalog = _catalog(_state("|turn|1", *_KO, "|turn|2", *second))
    (fact,) = [fact for fact in catalog.facts if fact.section == "changes"]
    assert fact.text == "Plan for Bob's Torkoal next time." and fact.turn == 0
    assert fact.reason == "It made 2 of the 2 knockouts against Ana (Heat Wave on turn 1, Heat Wave on turn 2)."
    assert _changes(_catalog(_state("|turn|1", *_KO))) == []
    assert "- **Whole game:** Plan for Bob's Torkoal" in render_review(catalog, catalog.facts)


_SPEED_LOG = [
    "|player|p1|Player A|1|1", "|player|p2|Player B|2|1", "|start", *_LEADS,
    "|turn|1", "|move|p1b: Sableye|Tailwind|p1b: Sableye", "|-sidestart|p1: Player A|move: Tailwind",
    "|turn|2", "|move|p2b: Torkoal|Trick Room|p2b: Torkoal", "|-fieldstart|move: Trick Room|[of] p2b: Torkoal",
    "|turn|3", "|move|p1b: Sableye|Trick Room|p1b: Sableye", "|-fieldend|move: Trick Room",
    "|turn|4", "|move|p1a: Garchomp|Dragon Claw|p2a: Pelipper", "|-damage|p2a: Pelipper|60/100",
    "|-sideend|p1: Player A|move: Tailwind",
    "|turn|5", "|move|p2b: Torkoal|Trick Room|p2b: Torkoal", "|-fieldstart|move: Trick Room|[of] p2b: Torkoal",
    "|move|p2a: Pelipper|Tailwind|p2a: Pelipper", "|-sidestart|p2: Player B|move: Tailwind", "|win|Player B"]


def test_speed_control_says_who_set_it_up_and_the_turns_it_was_up() -> None:
    """None of 11 catalogs had a fact for speed questions, though 6 of those logs had Tailwind or Trick Room (ADR-110)."""
    from scripts.review_audit import audit_review

    log = "\n".join(_SPEED_LOG)
    catalog = _catalog(ShowdownReplayParser().parse({"formatid": "gen9championsvgc2026regmb", "log": log}))
    speed = [(fact.turn, fact.player, fact.text) for fact in catalog.facts if "Tailwind" in fact.text or "Trick Room" in fact.text]
    assert speed == [
        (1, "p1", "Player A's Sableye set up Tailwind for turns 1-4."),
        (5, "p2", "Player B's Pelipper set up Tailwind for turn 5."),  # still up when the game ended
        (2, "p2", "Player B's Torkoal set up Trick Room for turns 2-3."),
        (3, "p1", "Player A's Sableye ended Trick Room."),
        (5, "p2", "Player B's Torkoal set up Trick Room for turn 5."),
    ]
    audit = audit_review(log, catalog.model_dump(mode="json"))
    assert audit.problems == [] and audit.unread == [] and audit.checked["speed control turns"] == 4
    wrong = catalog.model_dump(mode="json")
    for fact in wrong["facts"]:
        fact["text"] = fact["text"].replace("turns 1-4", "turns 1-3").replace("Sableye ended", "Garchomp ended")
    assert {"speed control turns", "speed control ended"} <= {p.split(":")[0] for p in audit_review(log, wrong).problems}


def test_key_plays_show_every_target_and_what_the_knockout_changed() -> None:
    """ADR-132: "It was a knockout. By the end of turn 1, ..." repeated the fact; the reason now says how sure the
    knockout was and what it changed."""
    hits = {"damage_checks": [
        _damage(actual_result="fainted (KO)", target_hp_before_percent=40.0),
        TurnDamageCheck(target="Sableye", target_player="p1", actual_result="fainted (KO)", target_hp_before_percent=10.0)]}
    state = _state("|turn|1", "|move|p1a: Garchomp|Dragon Claw|p2a: Pelipper", "|-damage|p2a: Pelipper|0 fnt",
                   "|faint|p2a: Pelipper", "|faint|p1b: Sableye", "|turn|2")
    (fact,) = [fact for fact in _catalog(state, Dragon_Claw=hits).facts if fact.section == "key_plays"]
    assert fact.text == ("Ana's Garchomp used Dragon Claw: Bob's Pelipper was knocked out from 40% HP; "
                         "Ana's Sableye (its own partner) was knocked out from 10% HP.")
    assert fact.reason.startswith("The engine had no projection for the knockout.")  # the helper has no range
    assert "By the end of turn" not in fact.reason


def test_a_knockout_reason_says_how_sure_it_was_and_who_it_put_ahead() -> None:
    hits = {"damage_checks": [_damage(actual_result="fainted (KO)", target_hp_before_percent=90.0,
                                      projected_min_percent=70.0, projected_max_percent=95.0)]}
    state = _state("|turn|1", "|move|p1a: Garchomp|Dragon Claw|p2a: Pelipper", "|-damage|p2a: Pelipper|0 fnt",
                   "|faint|p2a: Pelipper", "|turn|2")
    (fact,) = [fact for fact in _catalog(state, Dragon_Claw=hits).facts if fact.section == "key_plays"]
    assert fact.reason.startswith("The engine projected 70-95% against 90% HP: only some rolls knock it out.")
    assert "It put Ana ahead on knockouts, 1-0." in fact.reason or "Bob had one Pokemon left." in fact.reason


def test_a_big_hit_reason_compares_it_with_the_engine() -> None:
    hits = {"damage_checks": [_damage(actual_result="->51%", actual_damage_percent=49.0,
                                      projected_min_percent=40.0, projected_max_percent=48.0)]}
    state = _state("|turn|1", "|move|p1a: Garchomp|Dragon Claw|p2a: Pelipper", "|-damage|p2a: Pelipper|51/100",
                   "|turn|2")
    (fact,) = [fact for fact in _catalog(state, Dragon_Claw=hits).facts if fact.section == "key_plays"]
    assert fact.reason == "The engine projected 40-48% for Pelipper: 49% is within the projection."


@pytest.mark.parametrize(("result", "hp", "low", "critical"), [
    ("->30%", "30/100", 40.0, True), ("fainted (KO)", "0 fnt", 70.0, True), ("fainted (KO)", "0 fnt", 100.0, False)])
def test_a_critical_hit_explains_damage_above_the_projection(result: str, hp: str, low: float, critical: bool) -> None:
    """The engine projects a normal hit, so "more than projected for the assumed sets" alone blamed the set (ADR-147).
    A knockout that every roll makes did not need the critical hit."""
    hits = {"damage_checks": [_damage(actual_result=result, target_hp_before_percent=100.0, actual_damage_percent=70.0,
                                      projected_min_percent=low, projected_max_percent=low + 8)]}
    state = _state("|turn|1", "|move|p1a: Garchomp|Dragon Claw|p2a: Pelipper", "|-crit|p2a: Pelipper", f"|-damage|p2a: Pelipper|{hp}",
                   *(["|faint|p2a: Pelipper"] if "fnt" in hp else []), "|turn|2")
    (fact,) = [fact for fact in _catalog(state, Dragon_Claw=hits).facts if fact.section == "key_plays"]
    assert ("The hit on Bob's Pelipper was critical, which the projection leaves out." in fact.reason) is critical


def test_a_blocked_knockout_says_how_much_hp_the_blocker_had() -> None:
    """"44.1-51.6% damage (guaranteed OHKO)" reads as a mistake without the HP it started from (ADR-101)."""
    state = _state("|turn|1", *_HIT, "|turn|2")
    read = ProtectRead(
        turn=1, blocker="Pelipper", blocker_player="p2", attacker="Garchomp", attacker_player="p1", move="Dragon Claw",
        is_spread_move=False, is_genuine_read=True, was_immediate_ko_threat=True, misallocated=False,
        value_denied=_damage(target_hp_before_percent=40.0, projected_min_percent=44.1, projected_max_percent=51.6,
                             projected_ko_text="guaranteed OHKO"))
    checks = [TurnCheck(turn=1, actor="Garchomp", actor_player="p1", move="Dragon Claw")]
    catalog = build_review_catalog("Coach the losing player.", state, checks, turning_point=None, wasted=(),
                                   synergies=(), reads=(read,))
    (fact,) = [fact for fact in catalog.facts if "blocked" in fact.text]
    assert fact.reason == ("Pelipper had 40% HP. The engine projected 44.1-51.6% damage (guaranteed OHKO), "
                           "so the block avoided a possible knockout that turn.")


def test_one_action_blocked_by_two_targets_is_one_lost_action() -> None:
    blocked = [WastedAction(turn=1, actor="Garchomp", actor_player="p1", move="Rock Slide", outcome="blocked",
                            target=target, target_player="p2", detail="blocked by Wide Guard") for target in ("Pelipper", "Torkoal")]
    (fact,) = [f for f in _catalog(_state("|turn|1", *_HIT), wasted=tuple(blocked)).facts if f.section == "lost_actions"]
    assert fact.text == "Ana's Garchomp used Rock Slide into Bob's Pelipper and Bob's Torkoal."
    assert fact.reason == "It was blocked by Wide Guard."


def test_a_game_that_stopped_early_or_before_the_first_move_says_so() -> None:
    assert "The game ended before all of Ana's Pokemon had fainted." in _catalog(_state("|turn|1", *_HIT)).result
    empty = _catalog(_state("|turn|1", "|-message|Ana forfeited."))
    assert empty.facts == () and empty.result.startswith("Ana forfeited. Bob won.")

    def never(correction: str) -> str:
        raise AssertionError("no facts to choose from: the model must not be called")

    assert "No change passed the engine's rules" in review_answer(never, empty)


@pytest.mark.parametrize("question", [
    "", "q", "What was the turning point of this game and what should the loser have done differently?",
    "Coach the losing player: what should they change in their leads, their moves and their use of Protect?",
    "Which decisions by each player were the best and the worst, and why?", "Was setting up Tailwind on turn 2 good?",
    "Should I have used a different item on the turn I lost?", "How did the players adapt?", "How much did Rock Slide do?",
    "Was Ceruledge's Protect a good read?", "Should Talonflame have protected on turn 3?", "Is Protect good on turn 3?",
    "Should Garchomp use Protect on turn 2?", "How could I have stopped their Tailwind?", "What are the best plays here?",
    "Is there a good play I missed in this game?", "What was the role of Garchomp for Ana's team?",
    "Would Protect have saved Garchomp?", "Compare the leads.", "Describe how Ana lost.", "Tell me about turn 3.", "Compare both players.", "What did Tailwind do on turn 1?", "What does the loser do wrong?", "tell me a joke"])
def test_questions_about_the_game_get_the_code_written_review(question: str) -> None:
    assert reviews_this_game(question)


@pytest.mark.parametrize("question", [
    "What if Garchomp had Life Orb?", "Does my Garchomp OHKO their Sinistcha?", "Which item is most used on Rotom?",
    "Suggest a better moveset", "What is the usage of Kingambit?", "Which sets does Sneasler run?",
    "E se o Garchomp tivesse Life Orb?", "How much damage would Moonblast do to Incineroar?", "What does Tailwind do?",
    "How much does Garchomp do to Pelipper?", "Is Garchomp faster than Pelipper?", "Is Protect good?",
    "What are good partners for my team?", "How do I beat Trick Room teams?", "How to counter Trick Room?",
    "Should I run Focus Sash?", "Explain what Pelipper does for a team and how it is usually built.",
    "What is the role of Garchomp on a team like Ana's?", "Which partner fits best next to Torkoal on a team like Bob's?",
    "Would Garchomp and Pelipper make a good core?", "Compare Garchomp and Torkoal: what job does each one do?",
    "Describe the best way to support Torkoal."])
def test_questions_beyond_the_game_keep_the_free_answer(question: str) -> None:
    assert not reviews_this_game(question, ("Ana", "Bob"))


@pytest.mark.parametrize("question", [
    "I want to start using Garchomp. What should I know?", "My friend says Garchomp is only good as an attacker. Is that true?",
    "I run Garchomp with Sableye, is that a good pair?", "Give me tips for using Garchomp", "I have trouble against Pelipper teams"])
def test_i_or_my_alone_does_not_tie_a_question_about_a_pokemon_to_the_game(question: str) -> None:
    assert reviews_this_game(question) and not reviews_this_game(question, names_pokemon=True)


@pytest.mark.parametrize("question", [
    "Was Pelipper the biggest problem for me?", "My Garchomp did nothing, why?", "Could I have saved Garchomp?", "Could you look at how I used Garchomp?",
    "Explain why Garchomp went down", "Did Garchomp matter in the end?", "Should Garchomp use Protect on turn 2?", "How could Ana use Garchomp better?"])
def test_the_past_a_turn_or_a_player_ties_it_to_the_game(question: str) -> None:
    assert reviews_this_game(question, ("Ana", "Bob"), names_pokemon=True)


def _facts(**counts: int) -> ReviewCatalog:
    facts = [ReviewFact(id=f"{section[0].upper()}{n}", section=section, player="p1", turn=10 - n,  # type: ignore[arg-type]
                        text=f"{section} {n}.", reason=f"reason {n}.")
             for section, count in counts.items() for n in range(1, count + 1)]
    return ReviewCatalog(result="Bob won.", advised=("Ana",), facts=tuple(facts))


def test_only_known_ids_are_printed_and_the_models_text_never_is() -> None:
    catalog = _facts(key_plays=5, changes=2)
    reply = json.dumps({"fact_ids": ["K2", "C2", "X9", "K2"], "analysis": "Ana would surely have won."})
    for text in (reply, f"Sure!\n```json\n{reply}\n```"):
        answer = review_answer(lambda _correction: text, catalog)
        assert "key_plays 2." in answer and "changes 2." in answer and "reason 2." in answer
        assert "surely" not in answer and "X9" not in answer and "key_plays 1." not in answer


def test_an_unusable_reply_gets_one_correction_then_the_top_facts() -> None:
    catalog, notes = _facts(key_plays=5, lost_actions=3, changes=4), []

    def explain(correction: str) -> str:
        notes.append(correction)
        return "Ana should have protected." if len(notes) == 1 else '{"fact_ids": ["X1"]}'

    answer = review_answer(explain, catalog)
    assert len(notes) == 2 and notes[0] == "" and notes[1].startswith("CORRECTION")
    assert answer.count("- **Turn") == 8  # 3 key plays, 2 lost actions and 3 changes
    assert answer.index("key_plays 3.") < answer.index("key_plays 1.")  # in turn order
    assert "protected" not in answer


def test_choosing_no_fact_is_an_answer_not_an_error() -> None:
    """Asked about Protect in a game with no blocks, the model rightly chose nothing. That used to be treated as an
    unusable reply: a second paid call, then plays unrelated to the question (ADR-109)."""
    calls: list[str] = []

    def explain(correction: str) -> str:
        calls.append(correction)
        return '{"fact_ids": []}'

    answer = review_answer(explain, _facts(key_plays=2, changes=1))
    assert calls == [""] and NOTHING_FITS in answer and "- **Turn" not in answer and answer.startswith("### Result")
    for reply in ('{"fact_ids": ["X9"]}', "prose"):  # unknown ids, or no JSON: unusable, so one correction
        calls.clear()
        unusable = review_answer(lambda correction: calls.append(correction) or reply, _facts(key_plays=2, changes=1))
        assert len(calls) == 2 and NOTHING_FITS not in unusable and "- **Turn" in unusable


def test_the_limit_never_hides_every_chosen_play_of_one_player() -> None:
    """Asked about both players, the model chose a play by each. Code kept the first three, all by one player (ADR-110)."""
    plays = tuple(ReviewFact(id=f"P{n}", section="key_plays", player="p1" if n < 5 else "p2", turn=n, text=f"Play {n}.",
                             reason="r") for n in range(1, 6))
    catalog = ReviewCatalog(result="Ana won.", turning_turn=1, advised=("Ana", "Bob"), facts=plays)
    answer = render_review(catalog, plays)
    assert [n for n in range(1, 6) if f"Play {n}." in answer] == [1, 2, 5]  # the turning turn's play stays
    # ADR-135: the model chose only p1's plays, so code adds p2's most important one; asked about one player, it does not
    assert [n for n in range(1, 6) if f"Play {n}." in render_review(catalog, plays[:4])] == [1, 2, 5]
    one = catalog.model_copy(update={"advised": ("Ana",)})
    assert [n for n in range(1, 6) if f"Play {n}." in render_review(one, plays[:4])] == [1, 2, 3]


def test_a_question_about_both_players_covers_each_one_in_every_chosen_section() -> None:
    """Frozen measurement: in 6 of 33 needs of a question about each player's decisions, the model chose key plays or
    lost actions of only one player (ADR-119). A section the model did not choose stays out: nothing is added to fill it."""
    def fact(key: str, section: str, player: str, turn: int) -> ReviewFact:
        return ReviewFact(id=key, section=section, player=player, turn=turn, text=f"{key} text.", reason="r")  # type: ignore[arg-type]

    facts = (fact("P1", "key_plays", "p2", 1), fact("P2", "key_plays", "p2", 2), fact("P3", "key_plays", "p1", 3),
             fact("L1", "lost_actions", "p1", 2), fact("L2", "lost_actions", "p2", 4))
    catalog = ReviewCatalog(result="Bob won.", advised=("Ana", "Bob"), facts=facts)
    answer = render_review(catalog, (facts[0], facts[1]))
    assert "P3 text." in answer and "### Lost actions" not in answer
    answer = render_review(catalog, (facts[0], facts[3]))
    assert all(f"{key} text." in answer for key in ("P1", "P3", "L1", "L2"))
    only_p2 = catalog.model_copy(update={"facts": facts[:2] + facts[4:]})
    assert render_review(only_p2, (facts[0],)).count("- **Turn") == 1  # p1 has no key play: nothing to add


def test_over_the_limit_the_models_order_decides_what_stays() -> None:
    """The model put a speed fact first, but code kept the three plays the catalog ranks higher (paid run, 2026-12-02)."""
    plays = tuple(ReviewFact(id=f"P{n}", section="key_plays", player="p1", turn=n, text=f"Play {n}.", reason="r")
                  for n in range(1, 6))
    catalog = ReviewCatalog(result="Ana won.", advised=("Bob",), facts=plays)
    answer = review_answer(lambda _correction: '{"fact_ids": ["P5", "P1", "P2", "P3"]}', catalog)
    assert [n for n in range(1, 6) if f"Play {n}." in answer] == [1, 2, 5]
    assert answer.index("Play 1.") < answer.index("Play 5.")  # still printed in turn order


def test_the_turning_turns_main_play_is_always_printed() -> None:
    catalog = _facts(key_plays=6).model_copy(update={"turning_point": "**Turn 4.**", "turning_turn": 4})
    answer = review_answer(lambda _correction: '{"fact_ids": ["K1", "K2", "K3"]}', catalog)
    assert "key_plays 6." in answer and answer.count("- **Turn") == 3  # still within the limit


def test_available_advice_is_always_printed() -> None:
    answer = review_answer(lambda _correction: '{"fact_ids": ["K1"]}', _facts(key_plays=1, changes=2))
    assert "### What Ana could change\n- **Turn 9:** changes 1. **Why:** reason 1." in answer
    none = review_answer(lambda _correction: '{"fact_ids": ["K1"]}', _facts(key_plays=1))
    assert "No change passed the engine's rules for this game." in none
