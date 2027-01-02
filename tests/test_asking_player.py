"""The advice is for the player the user says they are (ADR-167)."""

from __future__ import annotations

import pytest

from src.adapters.parsers.showdown_parser import ShowdownReplayParser
from src.domain.exceptions import LogParsingError
from src.domain.models import AnalysisRequest, GameState
from src.domain.series import Bo3AnalysisRequest
from src.services.asked_facts import named_pokemon
from src.services.battle_context import outcome_summary
from src.services.follow_ups import completed_question
from src.services.ground_truth import parse_replay
from src.services.lookup_questions import _team_change_player, parse_lookup
from src.services.review_facts import advised_players
from src.services.series_analysis import prepare_series
from src.services.side_labels import side_names

_LOG = "\n".join([
    "|player|p1|Ana|", "|player|p2|Bob|", "|teamsize|p1|2", "|teamsize|p2|2", "|tier|[Gen 9 Champions] VGC 2026 Reg M-C", "|poke|p1|Garchomp, L50|", "|poke|p2|Incineroar, L50|",
    "|start", "|switch|p1a: Garchomp|Garchomp, L50|100/100", "|switch|p2a: Incineroar|Incineroar, L50|100/100", "|turn|1",
    "|move|p2a: Incineroar|Flare Blitz|p1a: Garchomp", "|-damage|p1a: Garchomp|0 fnt", "|faint|p1a: Garchomp", "|win|Bob"])


def _state(player: str = "", log: str = _LOG) -> GameState:
    return parse_replay(ShowdownReplayParser(), AnalysisRequest(session_id="s", replay_raw_text=log, player=player))


@pytest.mark.parametrize(("player", "question", "advised"), [
    ("", "Was my lead good?", ("p1",)),  # nobody chosen: the loser, as before
    ("Bob", "Was my lead good?", ("p2",)), ("Bob", "", ("p2",)), ("Ana", "Was my lead good?", ("p1",)),
    (" bob ", "Was my lead good?", ("p2",)),
    ("Bob", "What could Ana have done better?", ("p1",)),  # a name in the question decides
    ("Bob", "What could both players have done better?", ("p1", "p2")),
    ("Bob", "What should the loser have done?", ("p1",)), ("Ana", "What should my opponent have done?", ("p2",)),
    ("Bob", "Was my opponent's lead good?", ("p1",)),
    ("Bob", "How did my opponent almost beat me?", ("p2",)),  # about the user's game, not advice for the opponent
])
def test_who_gets_the_advice(player: str, question: str, advised: tuple[str, ...]) -> None:
    assert advised_players(question, _state(player)) == advised


def test_without_a_winner_the_chosen_player_gets_the_advice() -> None:
    unfinished = _LOG.replace("\n|win|Bob", "")
    assert advised_players("Was my lead good?", _state("", unfinished)) == ("p1", "p2")
    assert advised_players("Was my lead good?", _state("Bob", unfinished)) == ("p2",)


@pytest.mark.parametrize(("player", "question", "changes"), [
    ("", "Which Pokemon should I replace?", "p1"), ("Bob", "Which Pokemon should I replace?", "p2"),
    ("Ana", "Which Pokemon should I replace so I would have won?", "p1"), ("Ana", "Which Pokemon should the winner replace?", "p2"),
    ("Bob", "Which Pokemon should the loser replace?", "p1"), ("Bob", "Which Pokemon should Ana replace?", "p1"),
])
def test_whose_team_changes(player: str, question: str, changes: str) -> None:
    state = _state(player)
    assert _team_change_player(question, state, side_names(state)) == changes


def test_a_player_of_another_replay_is_refused() -> None:
    with pytest.raises(LogParsingError, match="Carol is not a player in this replay"):
        _state("Carol")


def test_free_text_knows_who_the_user_is() -> None:
    assert 'The user played as Bob: "I" and "my" mean Bob, and the advice is for Bob.' in outcome_summary(_state("Bob"), named_sides=True)
    assert "The user played" not in outcome_summary(_state(), named_sides=True)


def test_a_series_follows_the_player_when_the_sides_swap() -> None:
    swapped = _LOG.replace("p1", "p0").replace("p2", "p1").replace("p0", "p2")
    request = Bo3AnalysisRequest(session_id="s", games=[_LOG, swapped], player="Bob")
    _, states = prepare_series(ShowdownReplayParser(), request)
    assert [advised_players("Was my lead good?", state) for state in states] == [("p2",), ("p1",)]


_MIRROR = _LOG.replace("|poke|p2|Incineroar, L50|", "|poke|p2|Garchomp, L50|\n|poke|p2|Incineroar, L50|").replace(
    "|win|Bob", "|switch|p1a: Dragonite|Dragonite, L50|100/100\n|turn|2\n|switch|p2a: Garchomp|Garchomp, L50|100/100\n|turn|3\n"
    "|move|p1a: Dragonite|Outrage|p2a: Garchomp\n|-damage|p2a: Garchomp|0 fnt\n|faint|p2a: Garchomp\n|win|Bob").replace(
    "|poke|p1|Garchomp, L50|", "|poke|p1|Garchomp, L50|\n|poke|p1|Dragonite, L50|")


@pytest.mark.parametrize(("player", "question", "owner"), [
    ("Bob", "What did my Garchomp do?", "p2"), ("Ana", "What did my Garchomp do?", "p1"), ("Bob", "What did their Garchomp do?", "p1"),
    ("Bob", "Why did my opponent's Garchomp faint?", "p1"), ("Bob", "How did I lose Garchomp?", "p2"), ("Bob", "How did they lose Garchomp?", "p1"),
    ("Bob", "What item did our Garchomp have?", "p2"), ("Bob", "What did Ana's Garchomp do?", "p1"),
    ("", "What did my Garchomp do?", ""), ("Bob", "What did Garchomp do?", ""),  # nobody said whose: the app asks
    ("Bob", "What did my Dragonite do?", ""),  # only Ana has one, so the word adds nothing
])
def test_whose_pokemon_when_both_teams_have_it(player: str, question: str, owner: str) -> None:
    state = _state(player, _MIRROR)
    found = parse_lookup(question, state, (), ())
    assert found is not None and found.pokemon[0][0] == owner


def test_a_mirror_matchup_and_a_judgement_know_both_owners() -> None:
    state = _state("Bob", _MIRROR)
    found = parse_lookup("Does my Garchomp beat their Garchomp?", state, (), ())
    assert found is not None and found.pokemon == (("p2", "Garchomp"), ("p1", "Garchomp"))
    assert named_pokemon("Did I lose my Garchomp too early?", state) == [("p2", "Garchomp")]
    assert named_pokemon("Was their Garchomp a threat?", state) == [("p1", "Garchomp")]
    assert len(named_pokemon("Was Garchomp useful?", state)) == 2
    assert len(named_pokemon("Was my Garchomp useful?", _state("", _MIRROR))) == 2


@pytest.mark.parametrize(("last", "question", "owner"), [
    ("What did my Garchomp do?", "When did it faint?", "p2"), ("What did their Garchomp do?", "When did it faint?", "p1"),
    ("What did my Garchomp do?", "And their Garchomp?", "p1"),
])
def test_a_follow_up_keeps_the_owner(last: str, question: str, owner: str) -> None:
    state = _state("Bob", _MIRROR)
    found = parse_lookup(completed_question(question, [last], state), state, (), ())
    assert found is not None and found.pokemon[0][0] == owner
