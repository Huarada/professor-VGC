"""The frozen reference set: its cases, independent answer key and labelled claims (ADR-094)."""

from __future__ import annotations

import ast
import json
from collections import Counter
from pathlib import Path
from typing import Any

import pytest

from scripts import coaching_testbench as bench
from scripts.reference_set import build
from scripts.reference_set.claims import BASES, REVIEWERS, TAXONOMY, answer_text, claim_game, load_claims
from scripts.reference_set.log_facts import game_facts
from src.adapters.parsers.showdown_parser import ShowdownReplayParser

_CASES = [entry["id"] for entry in build.load_manifest()["cases"]]
_WEATHER = {"": "", "RainDance": "Rain", "Sandstorm": "Sand", "Snowscape": "Snow", "SunnyDay": "Sun"}
_LOG = "\n".join([
    "|player|p1|Ana|1|1", "|player|p2|Bob|2|1", "|switch|p1a: Chomp|Garchomp, L50|100/100",
    "|switch|p1b: Rotom|Rotom-Wash, L50|100/100", "|switch|p2a: Garchomp|Garchomp, L50|100/100",
    "|switch|p2b: Pelipper|Pelipper, L50|100/100", "|-weather|RainDance|[from] ability: Drizzle|[of] p2b: Pelipper",
    "|turn|1", "|move|p2b: Pelipper|Tailwind|p2b: Pelipper", "|-sidestart|p2: Bob|move: Tailwind",
    "|move|p1a: Chomp|Dragon Claw|p2a: Garchomp", "|-damage|p2a: Garchomp|0 fnt", "|faint|p2a: Garchomp",
    "|move|p1b: Rotom|Trick Room|p1b: Rotom", "|-fieldstart|move: Trick Room|[of] p1b: Rotom",
    "|switch|p2a: Torkoal|Torkoal, L50|100/100", "|turn|2", "|detailschange|p1a: Chomp|Garchomp-Mega, L50",
    "|move|p1a: Chomp|Earthquake|p2a: Torkoal|[spread] p2a", "|-damage|p2a: Torkoal|40/100", "|win|Ana"])


def test_the_reader_names_owners_boards_and_fields_at_each_move() -> None:
    facts = game_facts(_LOG)
    assert (facts["winner"], facts["turns"]) == ("p1", 2)
    assert facts["brought"] == {"p1": ["Garchomp", "Rotom-Wash"], "p2": ["Garchomp", "Pelipper", "Torkoal"]}
    tailwind, claw, _, quake = [event for event in facts["events"] if event["kind"] == "move"]
    assert (tailwind["tailwind"], claw["tailwind"], claw["trick_room"], claw["weather"]) == ([], ["p2"], False, "RainDance")
    assert (claw["player"], claw["pokemon"], claw["target"]) == ("p1", "Garchomp", ["p2", "Garchomp"])
    assert quake["pokemon"] == "Garchomp" and quake["trick_room"] is True  # the Mega keeps its identity
    assert quake["active"] == {"p1": ["Garchomp", "Rotom-Wash"], "p2": ["Pelipper", "Torkoal"]}
    assert [(e["turn"], e["player"], e["pokemon"]) for e in facts["events"] if e["kind"] == "faint"] == [(1, "p2", "Garchomp")]
    assert [(hit["defender"], hit["hp_before"], hit["hp_after"]) for hit in facts["hits"]] == [
        ("Garchomp", 100.0, 0.0), ("Torkoal", 100.0, 40.0)]


def test_the_answer_key_never_imports_the_product() -> None:
    for name in ("reference_set/log_facts.py", "faithfulness_benchmark/observed_damage.py"):
        tree = ast.parse((build.ROOT / "scripts" / name).read_text(encoding="utf-8"))
        modules = [node.module or "" for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)]
        modules += [alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names]
        assert not [module for module in modules if module.split(".")[0] == "src"], name


def test_the_cases_are_still_frozen_and_a_change_is_noticed(monkeypatch: pytest.MonkeyPatch) -> None:
    assert build.problems() == []
    case = build.load_case(_CASES[0])
    case["games"][0]["log"] = case["games"][0]["log"].replace("|turn|2\n", "|turn|3\n", 1)
    real = build.load_case
    monkeypatch.setattr(build, "load_case", lambda case_id: case if case_id == _CASES[0] else real(case_id))
    assert build.problems() == [f"{_CASES[0]}: the case changed", f"{_CASES[0]}: the answer key changed"]


def test_the_frozen_set_has_the_registered_mix() -> None:
    cases = build.load_manifest()["cases"]
    bo1 = Counter((case["format"], case["mirror"]) for case in cases if case["mode"] == "bo1")
    assert bo1 == {(name, mirror): count for name in build.FORMATS
                   for mirror, count in ((True, build.MIRRORS), (False, build.OTHERS))}
    assert Counter(case["format"] for case in cases if case["mode"] == "bo3") == {
        name + "bo3": build.SERIES for name in build.FORMATS}
    assert Counter(case["question"] for case in cases if case["mode"] == "bo1") == dict.fromkeys(build.BO1_QUESTIONS, 10)


@pytest.mark.parametrize("case_id", _CASES)
def test_the_parser_agrees_with_the_independent_answer_key(case_id: str) -> None:
    case = build.load_case(case_id)
    for game, facts in zip(case["games"], build.answer_key(case)):
        state = ShowdownReplayParser().parse(game)
        outcome = state.outcome
        assert outcome is not None
        assert (outcome.winner_player, outcome.turns) == (facts["winner"], facts["turns"])
        assert {side: set(names) for side, names in state.brought_by_player().items()} == {
            side: set(names) for side, names in facts["brought"].items()}
        read = [event for event in facts["events"] if event["kind"] == "move"]
        parsed = [event for event in outcome.events if event.kind == "move"]
        assert [(e.turn, e.actor_player, e.actor, e.move) for e in parsed] == [
            (e["turn"], e["player"], e["pokemon"], e["move"]) for e in read]
        assert sorted((ko.turn, ko.player, ko.fainted) for ko in outcome.kos) == sorted(
            (e["turn"], e["player"], e["pokemon"]) for e in facts["events"] if e["kind"] == "faint")
        for event, expected in zip(parsed, read):
            board = event.state
            assert board is not None
            assert (board.weather, board.terrain, board.trick_room, sorted(board.tailwind)) == (
                _WEATHER[expected["weather"]], expected["terrain"].removesuffix(" Terrain"), expected["trick_room"],
                expected["tailwind"])
            assert {side: sorted(board.active.get(side, [])) for side in ("p1", "p2")} == expected["active"]


def _stored_games() -> list[tuple[str, list[dict[str, Any]]]]:
    frozen = [(case_id, build.load_case(case_id)["games"]) for case_id in _CASES]
    development = [(path.stem, [json.loads(path.read_text(encoding="utf-8"))])
                   for path in sorted((build.REFERENCE / "development").glob("*.json"))]
    return frozen + development


def test_every_stored_game_is_anonymous_and_no_frozen_game_is_a_development_game() -> None:
    for name, games in _stored_games():
        assert all(set(game["players"]) == {"Player A", "Player B"} for game in games), name
        assert bench.anonymous_games(games) == games, name
    frozen = build.frozen_numbers()
    other = " ".join(path.read_text(encoding="utf-8") for folder in ("tests/fixtures", "docs/validation")
                     for path in (build.ROOT / folder).rglob("*.json")
                     if path.parent != build.REFERENCE / "cases" and path != build.MANIFEST)
    assert not [number for number in frozen if number in other]


def test_development_runs_never_pick_a_frozen_game(tmp_path: Path) -> None:
    case = next(build.load_case(case_id) for case_id in _CASES if case_id.startswith("bo1-"))
    (tmp_path / f"{case['games'][0]['id']}.json").write_text(json.dumps(case["games"][0]), encoding="utf-8")
    assert bench.fresh_cases(5, tmp_path) == []
    other = {**case["games"][0], "id": f"{case['format']}-1"}
    (tmp_path / f"{other['id']}.json").write_text(json.dumps(other), encoding="utf-8")
    assert [found.games for found in bench.fresh_cases(5, tmp_path)] == [[other]]


def test_each_claim_quotes_its_answer_and_uses_the_taxonomy() -> None:
    claims = load_claims()
    assert len({claim["id"] for claim in claims}) == len(claims)
    for claim in claims:
        assert claim["quote"] in answer_text(claim), claim["id"]
        assert claim["category"] in TAXONOMY and claim["basis"] in BASES and claim["reviewed_by"] in REVIEWERS, claim["id"]
        assert claim["evidence"] and claim["verdict"] in ("error", "correct"), claim["id"]
        if claim["verdict"] == "error":
            assert claim["subtype"] in TAXONOMY[claim["category"]], claim["id"]
        game = claim_game(claim)
        assert game is None if claim["mode"] == "bo3" and "game" not in claim else game is not None, claim["id"]
    assert {claim["category"] for claim in claims if claim["verdict"] == "error"} == set(TAXONOMY)
    for mode in ("bo1", "bo3"):
        assert {claim["verdict"] for claim in claims if claim["mode"] == mode} == {"error", "correct"}


def _raw(number: int, players: tuple[str, str], *, format_id: str = build.FORMATS[0], extra: str = "", mirror: bool = False,
         winner: int = 0) -> dict[str, Any]:
    other = "Garchomp" if mirror else "Torkoal"
    log = "\n".join([f"|player|p1|{players[0]}|1|", f"|player|p2|{players[1]}|1|", extra, "|switch|p1a: A|Garchomp, L50|100/100",
                     f"|switch|p2a: B|{other}, L50|100/100", *(f"|turn|{turn}" for turn in range(1, 8)),
                     f"|win|{players[winner]}"])
    return {"id": f"{format_id}-{number}", "formatid": format_id, "players": list(players), "log": log}


def test_unusable_games_are_left_out() -> None:
    players = ("Ana", "Bob")
    assert build.usable(_raw(1000001, players))
    for extra in ("|-message|Ana forfeited.", "<summary>2 custom rules:</summary>", "|replace|p1a: Z|Zoroark, L50",
                  "|poke|p1|Zoroark-Hisui, L50|"):
        assert not build.usable(_raw(1000001, players, extra=extra)), extra


def _series(first: int, winners: tuple[int, ...], positions: tuple[int, ...], *, sheet: str = "|showteam|p1|x") -> list[dict[str, Any]]:
    return [_raw(first + i, (f"Ana{first}", f"Bob{first}"), format_id=build.FORMATS[0] + "bo3", winner=winner, extra="\n".join([
        f'|uhtml|bestof|<h2><strong>Game {position}</strong> of <a href="/game-bestof3-room-{first}">x</a></h2>', sheet]))
        for i, (winner, position) in enumerate(zip(winners, positions))]


def test_only_numbered_complete_series_with_open_sheets_are_accepted() -> None:
    good = _series(2000000, (0, 1, 0), (1, 2, 3))
    assert build.complete_series(reversed(good)) == [good]
    for bad in (_series(2000000, (0, 0), (1, 3)), _series(2000000, (0, 1), (1, 2)), _series(2000000, (0, 0), (2, 3)),
                _series(2000000, (0, 0), (1, 2), sheet="")):
        assert build.complete_series(bad) == []


def test_selection_is_repeatable_and_uses_each_player_and_replay_once(monkeypatch: pytest.MonkeyPatch) -> None:
    for name, value in (("FORMATS", build.FORMATS[:1]), ("MIRRORS", 1), ("OTHERS", 1), ("SERIES", 1)):
        monkeypatch.setattr(build, name, value)
    pool = [*_series(2000000, (0, 0), (1, 2)), _raw(1000001, ("Ana", "Bob"), mirror=True),
            _raw(1000002, ("ana", "Cid"), mirror=True), _raw(1000003, ("Ana", "Dan")), _raw(1000004, ("Eva", "Fay")),
            _raw(1000005, ("Gil", "Hal"))]
    chosen = build.select(pool, {"1000005"})
    assert [case["id"] for case in chosen] == [case["id"] for case in build.select(pool[::-1], {"1000005"})]
    assert [case["mode"] for case in chosen] == ["bo3", "bo1", "bo1"] and chosen[2]["id"] == "bo1-1000004"
    with pytest.raises(ValueError, match="needed"):
        build.select(pool, {"1000004", "1000005"})


def test_a_frozen_set_cannot_be_selected_again() -> None:
    with pytest.raises(SystemExit, match="already frozen"):
        build.freeze(Path("unused"))


def test_the_final_measurement_runs_every_frozen_case_with_its_registered_question():
    """ADR-118: no model is called here; this only checks what a final run would ask."""
    from collections import Counter

    from scripts.coaching_testbench import reference_cases

    cases = reference_cases()
    assert Counter((case.mode, case.question) for case in cases) == {
        ("bo1", "turning"): 10, ("bo1", "coach_loser"): 10, ("bo1", "decisions"): 10, ("bo3", "coach_series"): 8}
    assert all(case.asked is not None for case in cases if case.mode == "bo1")
    assert {case.group for case in cases} == {"reference"}
