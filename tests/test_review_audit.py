"""The review audit reads the log by itself and catches each kind of wrong fact (ADR-102)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from scripts.battle_log import read_battle
from scripts.review_audit import audit_review

_LOG = "\n".join([
    "|player|p1|Player A||", "|player|p2|Player B||", "|start",
    "|switch|p1a: Garchomp|Garchomp, L50|100/100", "|switch|p1b: Sableye|Sableye, L50|100/100",
    "|switch|p2a: Pelipper|Pelipper, L50|100/100", "|switch|p2b: Torkoal|Torkoal, L50|100/100",
    "|turn|1",
    "|move|p1a: Garchomp|Earthquake|p2b: Torkoal|[spread] p1b,p2b", "|-damage|p1b: Sableye|70/100", "|-damage|p2b: Torkoal|20/100",
    "|move|p2a: Pelipper|Hurricane|p1a: Garchomp|[miss]", "|-miss|p2a: Pelipper|p1a: Garchomp",
    "|move|p2b: Torkoal|Heat Wave|p1a: Garchomp", "|-damage|p1a: Garchomp|60/100",
    "|turn|2",
    "|move|p2a: Pelipper|Protect|p2a: Pelipper", "|-singleturn|p2a: Pelipper|Protect",
    "|move|p1b: Sableye|Foul Play|p2a: Pelipper", "|-activate|p2a: Pelipper|move: Protect",
    "|move|p1a: Garchomp|Dragon Claw|p2b: Torkoal", "|-damage|p2b: Torkoal|5/100",
    "|move|p2b: Torkoal|Heat Wave|p1b: Sableye", "|-damage|p1b: Sableye|0 fnt", "|faint|p1b: Sableye",
    "|-damage|p1a: Garchomp|50/100|[from] item: Life Orb", "|upkeep",
    "|switch|p1b: Rotom|Rotom-Wash, L50|100/100",
    "|turn|3",
    "|move|p2b: Torkoal|Heat Wave|p1a: Garchomp|[spread] p1a,p1b", "|-damage|p1a: Garchomp|0 fnt", "|-damage|p1b: Rotom|60/100",
    "|faint|p1a: Garchomp",
    "|turn|4",
    "|move|p2b: Torkoal|Heat Wave|p1b: Rotom", "|-damage|p1b: Rotom|0 fnt", "|faint|p1b: Rotom", "|win|Player B"])
_RESULT = ("Player B won. At the end, Player A had lost 3 and Player B had lost 0 Pokemon. The game lasted 4 turns.")


def _audit(*facts: tuple[str, ...], **printed: str) -> Any:
    """Facts are (section, turn, text, reason) with an optional effect (ADR-136)."""
    catalog: dict[str, Any] = {"result": _RESULT, "turning_point": "", "lead_note": "", **printed, "facts": [
        {"section": section, "turn": turn, "text": text, "reason": reason, "effect": effect[0] if effect else ""}
        for section, turn, text, reason, *effect in facts]}
    return audit_review(_LOG, catalog)


_FACTS: dict[str, tuple[Any, ...]] = {
    "hit": ("key_plays", 1, "Player A's Garchomp used Earthquake: Player A's Sableye (its own partner) lost 30% HP; "
            "Player B's Torkoal lost 80% HP.", "One action took 80% of an opponent's HP."),
    "knockout": ("key_plays", 2, "Player B's Torkoal used Heat Wave: Player A's Sableye was knocked out from 70% HP.",
                 "The engine projected 80-95% against 70% HP: every roll knocks it out. "
                 "It put Player B ahead on knockouts, 1-0."),
    "block": ("key_plays", 2, "Player B's Pelipper blocked Player A's Sableye's Foul Play.",
              "The engine projected 20-30% damage and no one-hit KO. Its teammate Torkoal fainted that turn."),
    "saved": ("key_plays", 2, "Player B's Pelipper blocked Player A's Sableye's Foul Play.",
              "Pelipper had 100% HP. The engine projected 98-120% damage (90% chance to OHKO), "
              "so the block avoided a possible knockout that turn."),
    "miss": ("lost_actions", 1, "Player B's Pelipper used Hurricane into Player A's Garchomp.",
             "The move missed. A miss is chance and does not make the choice wrong."),
    "blocked": ("lost_actions", 2, "Player A's Sableye used Foul Play into Player B's Pelipper.", "It was blocked by Protect."),
    "better": ("changes", 2, "Instead of Dragon Claw, Player A's Garchomp could have used Earthquake into Player B's Torkoal.",
               "The engine projected 60-72% damage. The target had 20% HP. With the set it assumed, every damage roll was a "
               "knockout if the move hit. The move used knocked out no opponent.",
               "It would have knocked out Player B's Torkoal this turn, if the move hit."),
    "plan": ("changes", 0, "Plan for Player B's Torkoal next time.",
             "It made 3 of the 3 knockouts against Player A (Heat Wave on turn 2, Heat Wave on turn 3, Heat Wave on turn 4). One on one, by the engine, "
             "Garchomp and Kingambit (left out this game) beat it. Keep away from it: Sableye. These one-on-ones named the right side of 70% of 575 "
             "knockouts in stored games."),
    "option": ("changes", 2, "Option for Player A's Sableye, which used Foul Play: Protect (confirmed in Sableye's moveset "
               "this game) would have blocked Torkoal's Heat Wave (70%-90%, enough to KO from 70% HP).",
               "Player B's Torkoal knocked it out with Heat Wave later that turn.",
               "It would have avoided this knockout this turn, but Player A's Sableye would not have used Foul Play."),
    "threat": ("changes", 0, "Plan for Player B's Torkoal next time.",
               "It made 3 of the 3 knockouts against Player A (Heat Wave on turn 2, Heat Wave on turn 3, Heat Wave on turn 4)."),
}


@pytest.mark.parametrize("name", ["hit", "knockout", "saved", "miss", "blocked", "better", "threat", "plan"])
def test_a_true_fact_passes_and_is_really_checked(name: str) -> None:
    audit = _audit(_FACTS[name])
    assert audit.problems == [] and audit.unread == []
    assert sum(audit.checked.values()) > sum(_audit().checked.values())


@pytest.mark.parametrize(("name", "old", "new", "kind"), [
    ("hit", "Player A's Garchomp used", "Player B's Pelipper used", "play move"),
    ("hit", "Earthquake", "Rock Slide", "play move"),
    ("hit", "lost 80% HP", "lost 45% HP", "play damage"),
    ("hit", " (its own partner)", "", "play partner"),
    ("hit", "took 80%", "took 81%", "play reason share"),
    ("knockout", "from 70% HP", "from 100% HP", "play knockout"),
    ("knockout", "Sableye was", "Garchomp was", "play knockout"),
    ("knockout", "80-95% against", "40-60% against", "play knockout roll"),
    ("knockout", "against 70% HP", "against 30% HP", "play knockout hp"),
    ("knockout", "ahead on knockouts, 1-0", "ahead on knockouts, 2-0", "play lead"),
    ("block", "Player A's Sableye's Foul Play", "Player A's Garchomp's Dragon Claw", "read block"),
    ("block", "Its teammate", "Its teammate", "read teammate"),  # Torkoal did not faint
    ("saved", "Pelipper had 100% HP. ", "", None),  # 120% can knock out from full HP, so no HP is needed
    ("saved", "Pelipper had 100% HP. The engine projected 98-120%", "The engine projected 40-99%", "read states the HP"),
    ("saved", "98-120%", "40-60%", "read knockout range"),
    ("saved", "98-120% damage (90% chance to OHKO)", "90-120% damage (guaranteed OHKO)", "read sure knockout"),
    ("miss", "The move missed. A miss is chance and does not make the choice wrong.", "The move failed.", "lost reason"),
    ("miss", "Player A's Garchomp.", "Player B's Torkoal.", "lost target side"),
    ("blocked", "blocked by Protect", "blocked by Wide Guard", "lost reason"),
    ("better", "Dragon Claw", "Rock Slide", "advice replaced move"),
    ("better", "could have used Earthquake", "could have used Outrage", "advice move shown"),
    ("better", "Player B's Torkoal", "Player A's Sableye", "advice target side"),
    ("better", "20% HP", "90% HP", "advice target HP"),
    ("better", "60-72%", "15-19%", "advice sure knockout"),
    ("option", "Protect", "Protect", "option move shown"),  # Sableye never showed Protect
    ("option", "from 70% HP", "from 100% HP", "option HP"),
    ("option", "Torkoal knocked it out", "Pelipper knocked it out", "option knockout"),
    ("better", "this turn, if the move hit", "and win the game", "advice effect"),  # ADR-136: never a win claim
    ("option", "later that turn.", "later that turn. It had not shown Heat Wave before that turn, so this is clear only in hindsight.", "option hindsight"),
    ("option", "would not have used Foul Play", "would still have used Foul Play", "advice effect"),
    ("plan", "Kingambit (left out this game)", "Kingambit", "threat plan brought"),
    ("plan", "Garchomp and", "Garchomp (left out this game) and", "threat plan brought"),
    ("plan", "away from it: Sableye", "away from it: Garchomp", "threat plan lists"),
    ("better", "if the move hit.", "if the move hit and it held no Focus Sash.", "advice Focus Sash caveat"),  # it had 20% HP
    ("threat", "It made 3 of", "It made 2 of", "threat knockouts"),
    ("threat", "of the 3", "of the 4", "threat total"),
    ("threat", "Heat Wave on turn 3", "Heat Wave on turn 1", "threat moves"),
])
def test_each_kind_of_wrong_fact_is_caught(name: str, old: str, new: str, kind: str | None) -> None:
    section, turn, text, reason, *effect = _FACTS[name]
    assert old in text or old in reason or old in "".join(effect)
    audit = _audit((section, turn, text.replace(old, new), reason.replace(old, new),
                    *(part.replace(old, new) for part in effect)))
    if kind is None:
        assert audit.problems == []
    else:
        assert kind in {problem.split(":")[0] for problem in audit.problems}, audit.problems


@pytest.mark.parametrize(("section", "text", "reason"), [
    ("key_plays", "Player A's Garchomp looked strong.", ""),
    ("changes", "Player A should play around Torkoal.", ""),
    ("lost_actions", "Player B's Pelipper used Hurricane into Player A's Garchomp.", "It was unlucky."),
])
def test_a_new_kind_of_text_is_reported_as_unread(section: str, text: str, reason: str) -> None:
    assert len(_audit((section, 1, text, reason)).unread) == 1


@pytest.mark.parametrize(("old", "new", "kind"), [
    ("Player B won", "Player A won", "result winner"), ("lost 3", "lost 2", "loss count"),
    ("4 turns", "5 turns", "result turns"), ("Player B won", "Player A forfeited. Player B won", "result forfeit"),
])
def test_a_wrong_result_is_caught(old: str, new: str, kind: str) -> None:
    assert _audit().problems == []
    assert kind in {problem.split(":")[0] for problem in _audit(result=_RESULT.replace(old, new)).problems}


def test_leads_and_the_turning_point_are_recomputed_from_the_log() -> None:
    leads = ("Player A led Garchomp and Sableye; Player B led Pelipper and Torkoal. By the end of turn 1, "
             "Player A had lost 0 and Player B had lost 0 Pokemon.")
    assert _audit(lead_note=leads).problems == []
    assert _audit(lead_note=leads.replace("and Sableye", "and Rotom-Wash")).problems
    note = " It does not prove why the game was won, and the play to review can be on another turn."
    # The Life Orb damage after turn 2's last hit counts: 50 + 0 + 100 for A; 100 + 5 for B.
    point = "**Turn 3.** After turn 3 Player B led 2 Pokemon to 1 (105% against 60% total HP)" + note
    assert {p.split(":")[0] for p in _audit(turning_point=point).problems} == {"turning point turn"}
    right = "**Turn 4.** After turn 4 Player B led 2 Pokemon to 0 (105% against 0% total HP) The game was still open going into its last turn." + note
    assert _audit(turning_point=right).problems == []
    assert {p.split(":")[0] for p in _audit(turning_point=right.replace(" The game was still open going into its last turn.", "")).problems} == {"turning point on the last turn"}
    wrong_total = _audit(turning_point=right.replace("105%", "120%")).problems
    assert {p.split(":")[0] for p in wrong_total} == {"turning point total HP"}
    wrong_note = _audit(turning_point=right.replace("does not prove", "proves")).problems
    assert {p.split(":")[0] for p in wrong_note} == {"turning point limits"}


def test_hp_includes_damage_after_the_last_hit_and_illusions_are_resolved() -> None:
    battle = read_battle(_LOG)
    garchomp = next(mon for mon in battle.mons if mon.name == "Garchomp")
    assert battle.end_hp[2][garchomp] == 50.0
    revealed = read_battle("\n".join([
        "|player|p1|Player A||", "|switch|p1a: Incineroar|Incineroar, L50|100/100", "|turn|1",
        "|move|p1a: Incineroar|Night Daze|p2a: Pelipper", "|replace|p1a: Zoroark|Zoroark, L50", "|win|Player A"]))
    assert [(action.mon.name, action.move) for action in revealed.actions] == [("Zoroark", "Night Daze")]
    same_twice = read_battle("\n".join([
        "|player|p1|Player A||", "|poke|p1|Incineroar, L50|", "|poke|p1|Zoroark, L50|",
        "|switch|p1a: Incineroar|Incineroar, L50|100/100", "|switch|p1b: Incineroar|Incineroar, L50|100/100", "|turn|1",
        "|move|p1b: Incineroar|Night Daze|p2a: Pelipper", "|win|Player A"]))
    assert [action.mon.name for action in same_twice.actions] == ["Zoroark"]


def test_the_audit_never_imports_the_product() -> None:
    scripts = Path(__file__).resolve().parents[1] / "scripts"
    for name in ("battle_log.py", "review_audit.py", "review_selection.py", "lookup_audit.py"):
        source = (scripts / name).read_text(encoding="utf-8")
        assert "from src" not in source and "import src" not in source


def test_a_critical_hit_must_be_in_the_log_and_must_be_told() -> None:
    """ADR-147: damage above the projection was blamed on the assumed set when the log showed a critical hit."""
    text = "Player A's Garchomp used Earthquake: Player B's Torkoal lost 80% HP."
    above = "The engine projected 40-50% for Torkoal: 80% is more than projected for the assumed sets."
    told = f"{above} The hit on Player B's Torkoal was critical, which the projection leaves out."
    hit = "|-damage|p2b: Torkoal|20/100"
    assert hit in _LOG
    for log, reason, right in ((_LOG, above, True), (_LOG, told, False),
                               (_LOG.replace(hit, f"|-crit|p2b: Torkoal\n{hit}", 1), told, True),
                               (_LOG.replace(hit, f"|-crit|p2b: Torkoal\n{hit}", 1), above, False)):
        audit = audit_review(log, {"result": _RESULT, "turning_point": "", "lead_note": "", "facts": [
            {"section": "key_plays", "turn": 1, "text": text, "reason": reason, "effect": ""}]})
        assert (audit.problems == []) is right and audit.unread == [], (reason, audit.problems)
