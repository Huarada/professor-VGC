"""The claim reader must settle true and false claims from the raw log, and leave the rest open (ADR-162)."""

import pytest

from scripts.battle_log import read_battle
from scripts.claim_accuracy import OPEN, RIGHT, WRONG, check, judged

LOG = """|player|p1|Player A
|player|p2|Player B
|switch|p1a: One|Garchomp, L50|100/100
|switch|p1b: Two|Incineroar, L50|100/100
|switch|p2a: Three|Sneasler, L50|100/100
|switch|p2b: Four|Gholdengo, L50|100/100
|turn|1
|move|p2a: Three|Fake Out|p1a: One
|-damage|p1a: One|90/100
|move|p1b: Two|Flare Blitz|p2b: Four
|-damage|p2b: Four|0 fnt
|faint|p2b: Four
|switch|p2b: Five|Dragonite, L50|100/100
|turn|2
|move|p1a: One|Rock Slide|p2a: Three|[spread] p2a,p2b
|-damage|p2a: Three|60/100
|-damage|p2b: Five|30/100
|win|Player A"""
A, B = {"player": "Player A"}, {"player": "Player B"}


@pytest.mark.parametrize(("claim", "verdict"), [
    ({**B, "kind": "used", "pokemon": "Sneasler", "move": "Fake Out", "target": "Garchomp", "turn": 1}, RIGHT),
    ({**B, "kind": "used", "pokemon": "Sneasler", "move": "Fake Out", "turn": 2}, WRONG),
    ({**A, "kind": "used", "pokemon": "Sneasler", "move": "Fake Out", "turn": 1}, WRONG),  # wrong side
    ({**B, "kind": "order", "pokemon": "Sneasler", "target": "Incineroar", "turn": 1}, RIGHT),
    ({**A, "kind": "order", "pokemon": "Incineroar", "target": "Sneasler", "turn": 1}, WRONG),
    ({**B, "kind": "order", "pokemon": "Gholdengo", "target": "Incineroar", "turn": 1}, WRONG),  # fainted before it could act
    ({**B, "kind": "fainted", "pokemon": "Gholdengo", "turn": 1}, RIGHT),
    ({**B, "kind": "fainted", "pokemon": "Dragonite", "turn": None}, WRONG),
    ({**A, "kind": "knockout", "pokemon": "Incineroar", "move": "Flare Blitz", "target": "Gholdengo", "turn": 1}, RIGHT),
    ({**A, "kind": "knockout", "pokemon": "Garchomp", "target": "Gholdengo", "turn": 1}, WRONG),
    ({**A, "kind": "damage", "pokemon": "Garchomp", "move": "Rock Slide", "target": "Dragonite", "turn": 2, "percent": 70}, RIGHT),
    ({**A, "kind": "damage", "pokemon": "Garchomp", "move": "Rock Slide", "target": "Sneasler", "turn": 2, "percent": 70}, WRONG),
    ({**A, "kind": "hp", "pokemon": "Garchomp", "turn": 1, "percent": 90}, RIGHT),
    ({**A, "kind": "hp", "pokemon": "Garchomp", "turn": 1, "percent": 55}, WRONG),
    ({**A, "kind": "result"}, RIGHT),
    ({**B, "kind": "result"}, WRONG),
    ({**B, "kind": "advice", "pokemon": "Gholdengo", "move": "Protect", "turn": 2}, WRONG),  # had fainted
    ({**B, "kind": "advice", "pokemon": "Sneasler", "switch_to": "Gholdengo", "turn": 2}, WRONG),
    ({**A, "kind": "advice", "pokemon": "Garchomp", "move": "Protect", "turn": 2}, WRONG),  # never shown
    ({**A, "kind": "advice", "pokemon": "Garchomp", "move": "Rock Slide", "turn": 1}, RIGHT),
    ({**A, "kind": "other", "pokemon": "Garchomp"}, OPEN),
])
def test_reader_settles_a_claim_from_the_log(claim: dict, verdict: str) -> None:
    assert check(claim, read_battle(LOG), [])[0] == verdict


def test_projection_must_be_a_figure_the_engine_gave() -> None:
    checks = [{"turn": 2, "description": "Rock Slide 36.1-43.0%"}]
    claim = {**A, "kind": "projected", "pokemon": "Garchomp", "move": "Rock Slide", "turn": 2, "low": 36, "high": 43}
    assert check(claim, read_battle(LOG), checks)[0] == RIGHT
    assert check(claim | {"low": 80, "high": 95}, read_battle(LOG), checks)[0] == WRONG


def test_a_quote_the_answer_does_not_have_settles_nothing() -> None:
    claim = {**B, "kind": "result", "quote": "Player B won"}
    assert judged([claim], read_battle(LOG), "**Player A** won.", [])[0]["verdict"] == OPEN
    assert judged([claim], read_battle(LOG), "So **Player B won**.", [])[0]["verdict"] == WRONG
