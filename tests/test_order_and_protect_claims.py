"""Claims about move order and about hits through Protect, checked against the log (ADR-161)."""

import pytest

from src.adapters.parsers.showdown_parser import ShowdownReplayParser
from src.domain.models import GameState
from src.services.answer_checks import narration_issues, without_flagged


@pytest.fixture(scope="module")
def state() -> GameState:
    return ShowdownReplayParser().parse("\n".join([
        "|player|p1|Player A|", "|player|p2|Player B|", "|tier|[Gen 9 Champions] VGC 2026 Reg M-C",
        "|switch|p1a: Whimsicott|Whimsicott, L50|100/100", "|switch|p1b: Basculegion|Basculegion, L50|100/100",
        "|switch|p2a: Wyrdeer|Wyrdeer, L50|100/100", "|switch|p2b: Delphox|Delphox, L50|100/100", "|turn|1",
        "|move|p2b: Delphox|Protect|p2b: Delphox", "|-singleturn|p2b: Delphox|Protect",
        "|move|p1a: Whimsicott|Tailwind|p1a: Whimsicott", "|move|p2a: Wyrdeer|Psychic|p1a: Whimsicott", "|-damage|p1a: Whimsicott|40/100",
        "|move|p1b: Basculegion|Muddy Water|p2a: Wyrdeer|[spread] p2a,p2b", "|-activate|p2b: Delphox|move: Protect",
        "|-damage|p2a: Wyrdeer|50/100", "|turn|2",
        "|move|p2a: Wyrdeer|Psychic|p1a: Whimsicott", "|-damage|p1a: Whimsicott|10/100",
        "|move|p1a: Whimsicott|Moonblast|p2a: Wyrdeer", "|-damage|p2a: Wyrdeer|20/100", "|win|Player A"]))


@pytest.mark.parametrize("sentence", [
    "On turn 1, both were active, but Wyrdeer still moved before Whimsicott.",
    "Player A's **Whimsicott** moved after Player B's Wyrdeer on turn 1.",
    "Basculegion's spread Muddy Water hit through Delphox's Protect and also damaged Wyrdeer.",
    "On turn 1, Muddy Water went straight through Player B's Delphox's Protect.",
])
def test_a_claim_the_log_contradicts_is_flagged_and_can_be_removed(state: GameState, sentence: str) -> None:
    issues = narration_issues(sentence, state)
    assert len(issues) == 1
    assert without_flagged(sentence, issues)[0].strip() == ""


@pytest.mark.parametrize("sentence", [
    "On turn 2, Wyrdeer moved before Whimsicott.",
    "On turn 1, Whimsicott moved before Wyrdeer, and Wyrdeer moved before Basculegion.",
    "Without Tailwind, Wyrdeer would have moved before Whimsicott on turn 1.",
    "On turns 1 and 2, Wyrdeer moved before Whimsicott.",
    "Wyrdeer never moved before Whimsicott on turn 1.",
    "On turn 1, Muddy Water did not get through Delphox's Protect.",
    "On turn 1, Muddy Water hit Wyrdeer and was blocked by Delphox's Protect.",
    "Nothing in this game could hit through Delphox's Protect.",
    "On turn 2, Delphox moved before Wyrdeer.",
])
def test_a_claim_the_log_allows_is_left_alone(state: GameState, sentence: str) -> None:
    assert narration_issues(sentence, state) == []


def test_damage_taken_on_a_turn_protect_was_used_allows_the_claim() -> None:
    game = ShowdownReplayParser().parse("\n".join([
        "|player|p1|Player A|", "|player|p2|Player B|", "|tier|[Gen 9 Champions] VGC 2026 Reg M-C",
        "|switch|p1a: Basculegion|Basculegion, L50|100/100", "|switch|p2a: Delphox|Delphox, L50|100/100", "|turn|1",
        "|move|p2a: Delphox|Protect|p2a: Delphox", "|-singleturn|p2a: Delphox|Protect", "|move|p1a: Basculegion|Phantom Force|p2a: Delphox",
        "|-damage|p2a: Delphox|30/100", "|win|Player A"]))
    assert narration_issues("Basculegion's Phantom Force hit through Delphox's Protect.", game) == []


_KNOCKOUTS = ["|player|p1|Player A|", "|player|p2|Player B|", "|tier|[Gen 9 Champions] VGC 2026 Reg M-C",
              "|switch|p1a: Swampert|Swampert, L50|100/100", "|switch|p1b: Gengar|Gengar, L50|100/100",
              "|switch|p2a: Pelipper|Pelipper, L50|100/100", "|switch|p2b: Sneasler|Sneasler, L50|100/100", "|turn|1",
              "|move|p2a: Pelipper|Seed Bomb|p1a: Swampert", "|-damage|p1a: Swampert|7/100",
              "|move|p1a: Swampert|High Horsepower|p2b: Sneasler", "|-damage|p2b: Sneasler|0 fnt", "|faint|p2b: Sneasler",
              "|move|p1b: Gengar|Perish Song|p1b: Gengar", "|turn|2",
              "|move|p1a: Swampert|Wave Crash|p2a: Pelipper", "|-damage|p2a: Pelipper|3/100",
              "|-damage|p1a: Swampert|0 fnt|[from] Recoil", "|faint|p1a: Swampert", "|win|Player B"]


@pytest.mark.parametrize("sentence", [
    "High Horsepower did the job, but the next turn Pelipper's Seed Bomb knocked Swampert out.",
    "Player B's **Pelipper**'s Seed Bomb then KO'd Player A's Swampert.",
    "Swampert's Wave Crash finished off Pelipper.",
])
def test_a_knockout_credited_to_a_move_that_did_not_make_it_is_flagged(sentence: str) -> None:
    issues = narration_issues(sentence, ShowdownReplayParser().parse("\n".join(_KNOCKOUTS)))
    assert len(issues) == 1
    assert without_flagged(sentence, issues)[0].strip() == ""


@pytest.mark.parametrize("sentence", [
    "Swampert's High Horsepower knocked out Sneasler.",
    "Swampert's High Horsepower knocked Player B's Sneasler out.",
    "Pelipper's Seed Bomb could have knocked Swampert out.",
    "Pelipper's Seed Bomb never knocked out Swampert.",
    "Swampert's Wave Crash almost knocked out Pelipper.",
    "Gengar's Perish Song knocked out Swampert.",
    "Swampert's Wave Crash removed Pelipper's Focus Sash.",
])
def test_a_knockout_the_log_allows_is_left_alone(sentence: str) -> None:
    assert narration_issues(sentence, ShowdownReplayParser().parse("\n".join(_KNOCKOUTS))) == []
