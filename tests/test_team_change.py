"""Code-written answers to "which Pokemon should this player change?" (ADR-133), without a model or the network."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from scripts.battle_log import read_battle
from scripts.lookup_audit import audit_team_change
from scripts.testbench_corpus import load_cases
from src.adapters.chaos.chaos_adapter import ChaosAdapter
from src.adapters.parsers.showdown_parser import ShowdownReplayParser
from src.domain.exceptions import CalcEngineError, StrategyKnowledgeError
from src.domain.lookups import LookupKind
from src.domain.models import AnalysisRequest, CalcRequest, CounterStat, DamageResult, MetaContext, MoveInfo, PokemonMetaSummary, SelectionPlan, SpeedComparison
from src.services.damage_wording import logged_percent
from src.services.lookup_answers import LookupAnswers
from src.services.lookup_questions import parse_lookup
from src.services.review_facts import reviews_this_game
from src.services.side_labels import side_names
from src.services.team_change import TeamChangeAnswer, pick_options, smogon_excerpts
from tests.conftest import FakeCalcEngine, FakeDex, build_evidence

_GAMES = [case for case in load_cases() if case["group"] != "series" and "refused" not in case["situations"]]
_QUESTION = "which pokemon the loser team should change beforehand, to increase their chances of winning in the match?"


def _state(index: int = 0) -> Any:
    return ShowdownReplayParser().parse(_GAMES[index]["games"][0])


@pytest.mark.parametrize("question", [
    _QUESTION, "Which Pokemon should I bring instead of Chimecho?", "Should the loser replace Aurorus?",
    "Who should I swap out of my team?", "Quais pokemon o perdedor deveria trocar no time?"])
def test_a_team_change_question_is_answered_by_code_for_the_loser(question: str) -> None:
    state = _state()
    lookup = parse_lookup(question, state, [], [])
    assert not reviews_this_game(question)
    assert lookup is not None and lookup.kind is LookupKind.TEAM_CHANGE
    loser = next(player for player in side_names(state) if player != state.outcome.winner_player)
    assert lookup.pokemon == ((loser, ""),)


def test_the_winner_or_a_named_player_can_be_asked_about() -> None:
    state = _state()
    names = side_names(state)
    winner = state.outcome.winner_player
    assert parse_lookup("Which Pokemon should the winner replace?", state, [], []).pokemon == ((winner, ""),)
    other = next(player for player in names if player != winner)
    assert parse_lookup(f"Which Pokemon should {names[winner]} replace?", state, [], []).pokemon == ((winner, ""),)
    assert parse_lookup(f"Which Pokemon should {names[other]} replace?", state, [], []).pokemon == ((other, ""),)


def test_coaching_questions_still_get_the_review() -> None:
    for question in ("What should the loser change?", "What should the loser have done differently?",
                     "Coach the losing player: what should they change in their leads and moves?"):
        assert reviews_this_game(question), question


def test_options_are_reliable_legal_new_and_ranked_like_smogon() -> None:
    def counter(name: str, n: float, p: float, d: float) -> CounterStat:
        return CounterStat(species=name, encounters=n, win_share=p, deviation=d)

    counters = [counter("Sneasler", 1278, 0.56, 0.015), counter("Medicham-Mega", 25, 0.59, 0.098),  # 59% ± 9.8%: could be chance (ADR-156)
                counter("Hippowdon", 12, 0.90, 0.05),  # too few encounters
                counter("Incineroar", 300, 0.39, 0.03),  # loses more than it wins
                counter("Kingambit", 700, 0.5004, 0.019),  # shown as 50.0%: not above half
                counter("Floette-Mega", 300, 0.55, 0.03),  # the team already has Floette-Eternal
                counter("Charizard-Mega-Y", 400, 0.55, 0.02),  # the team already has Charizard
                counter("Ogerpon", 400, 0.58, 0.02),  # not legal here
                counter("Rillaboom", 1500, 0.53, 0.013)]
    picked = pick_options(counters, "Archaludon", ["Floette-Eternal", "Charizard", "Chimecho"],
                          lambda name: name != "Ogerpon")
    assert [option.species for option in picked] == ["Sneasler", "Rillaboom"]  # rank by p - 4d


class _Analyses:
    def __init__(self, by_format: dict[tuple[str, str], list[dict[str, Any]]]) -> None:
        self.by_format = by_format
        self.calls: list[tuple[str, str | None]] = []

    def get_analyses_raw(self, species: str, *, metagame: str | None = None) -> list[dict[str, Any]]:
        self.calls.append((species, metagame))
        if species == "Broken":
            raise StrategyKnowledgeError("unavailable")
        return self.by_format.get((species, metagame or ""), [])


def test_smogon_is_quoted_as_written_only_when_it_names_the_other_pokemon() -> None:
    source = _Analyses({
        ("Sneasler", "old-b"): [{"overview": "<p>Sneasler threatens Pokemon such as <b>Incineroar</b> and Archaludon, "
                                             "Pokemon that Rillaboom struggles to break through.</p>"}],
        ("Sneasler", "old-a"): [{"overview": "<p>Sneasler is fast and hits hard.</p>"}],
        ("Archaludon", "old-a"): [{"sets": [{"description": "Archaludon fears nothing at all in this format."}]}]})
    found = smogon_excerpts(source, ["old-a", "old-b"], [("Sneasler", "Archaludon"), ("Archaludon", "Sneasler"),
                                                        ("Broken", "Archaludon")])
    assert found == {("Sneasler", "Archaludon"): (
        "old-b", "Sneasler threatens Pokemon such as Incineroar and Archaludon, Pokemon that Rillaboom struggles to "
                 "break through.")}
    assert smogon_excerpts(None, ["old-a"], [("Sneasler", "Archaludon")]) == {}


def test_hp_with_a_colour_letter_is_still_a_percent() -> None:
    """ADR-133: "50/100g" was read as no HP, so hits at the 50% and 20% boundaries were left out of every count."""
    assert (logged_percent("50/100g"), logged_percent("20/100y"), logged_percent("77/100"), logged_percent("150/300")) == (
        50.0, 20.0, 77.0, None)


def test_counters_come_from_the_highest_tier_that_has_them(tmp_path: Path) -> None:
    """The top tier of a regulation usually has no Checks and Counters table; a lower tier of the same format does."""
    def tier(cutoff: int, counters: dict[str, Any]) -> None:
        mon = {"Abilities": {"Stamina": 10.0}, "Items": {"Leftovers": 10.0}, "Moves": {"Flash Cannon": 10.0},
               "Checks and Counters": counters}
        (tmp_path / f"gen9championsvgc2026regmc-{cutoff}.json").write_text(json.dumps(
            {"info": {"metagame": "gen9championsvgc2026regmc", "cutoff": cutoff}, "data": {"Archaludon": mon}}),
            encoding="utf-8")

    tier(1760, {})
    tier(1500, {"Sneasler": {"n": 97.2, "p": 0.56, "d": 0.05}, "Bad": "not a counter"})
    counters, source = ChaosAdapter(tmp_path).get_counters("Archaludon", metagame="gen9championsvgc2026regmc")
    assert [(c.species, c.encounters, c.win_share) for c in counters] == [("Sneasler", 97.2, 0.56)]
    assert source.startswith("gen9championsvgc2026regmc@1500")


@pytest.mark.parametrize("case", _GAMES, ids=lambda case: case["id"])
def test_every_stored_game_gets_a_team_change_answer_the_log_confirms(case: dict[str, Any], sample_chaos_path: Path) -> None:
    (game,) = case["games"]
    request = AnalysisRequest(session_id=case["id"], replay_json=game, question=_QUESTION)
    assembler = build_evidence(sample_chaos_path, dex=FakeDex())
    state = assembler.prepare(ShowdownReplayParser(), request)
    evidence = assembler.assemble(request=request, game_state=state, selection=SelectionPlan(), history=[])
    if state.outcome is None or not state.outcome.winner_player:
        assert evidence.lookup_answer is None  # no loser to plan for
        return
    assert evidence.lookup_answer is not None and evidence.lookup_answer.startswith("### Which Pokemon")
    audit = audit_team_change(read_battle(str(game["log"])), evidence.lookup_answer, sample_chaos_path.parent)
    assert audit.unread == [] and audit.problems == [] and sum(audit.checked.values()) > 0


def _answer_with_options(tmp_path: Path, sample_chaos_path: Path) -> tuple[Any, str]:
    """A stored game's answer plus an options block as the app prints it, and a usage file that backs its figures."""
    case = next(case for case in _GAMES if "Status moves" in _render(case, sample_chaos_path) and
                "Lose one on one" in _render(case, sample_chaos_path))
    battle = read_battle(str(case["games"][0]["log"]))
    answer = _render(case, sample_chaos_path)
    threat = answer.split("one on one with ")[1].split(")")[0]
    winner = next(side for side, name in battle.names.items() if name == answer.split("**What decided the game:** ")[1][:8])
    others = [mon.name for mon in battle.mons if mon.player == winner and not mon.called(threat)]
    (tmp_path / "gen9championsvgc2026regmb-1760.json").write_text(json.dumps({"data": {threat: {
        "Checks and Counters": {"Sneasler": {"n": 97.2, "p": 0.56, "d": 0.05}}}}}), encoding="utf-8")
    options = (f"**Pokemon that beat {threat}, those most often on teams like this one first** (Checks and Counters: gen9championsvgc2026regmb@1760; legal "
               "here and not on this team). Beating one Pokemon is not a guarantee that the team does better: each option "
               f"is also compared, one on one, with the other Pokemon Player B brought:\n"
               f"- **Sneasler**: beat {threat} in 56.0% of about 97 weighted encounters (± 5.0%). Engine, one on one with "
               f"common sets: none.\n  - Against the others (engine, one on one): beats {', '.join(others[:1])}"
               + (f"; loses to {', '.join(others[1:])}" if others[1:] else "") + ".")
    return battle, answer.replace("\n\n*Checks and Counters", f"\n\n{options}\n\n*Checks and Counters")


def _render(case: dict[str, Any], sample_chaos_path: Path) -> str:
    (game,) = case["games"]
    request = AnalysisRequest(session_id=case["id"], replay_json=game, question=_QUESTION)
    assembler = build_evidence(sample_chaos_path, dex=FakeDex())
    state = assembler.prepare(ShowdownReplayParser(), request)
    evidence = assembler.assemble(request=request, game_state=state, selection=SelectionPlan(), history=[])
    return evidence.lookup_answer or ""


def test_support_roles_and_the_rest_of_the_team_are_shown_and_wrong_versions_caught(
        tmp_path: Path, sample_chaos_path: Path) -> None:
    """ADR-138: status moves from the log, no verdict on a Pokemon's worth from damage, each option compared with the
    other Pokemon the opponent brought, and one on one never presented as a sure team improvement."""
    battle, answer = _answer_with_options(tmp_path, sample_chaos_path)
    assert "Losing one on one does not make a Pokemon the one to replace" in answer
    right = audit_team_change(battle, answer, tmp_path)
    assert right.problems == [] and right.unread == [] and right.checked["team option others"] == 1
    row = next(line for line in answer.splitlines() if line.startswith("| ") and "| none |" in line)
    others = answer.split("Against the others (engine, one on one): ")[1].split(".")[0]
    wrong = {
        "team support moves used": answer.replace(row, row.replace("| none |", "| Trick Room |", 1)),
        "team no worth verdict": answer.replace("Losing one on one does not", "Its damage shows it is useless; losing does not"),
        "team option not a guarantee": answer.replace("is not a guarantee that the team does better", "will improve the team"),
        "team option others": answer.replace(others, others.split("; ")[0]) if "; " in others
        else answer.replace(others, f"{others}, Pikachu"),
    }
    for kind, text in wrong.items():
        assert any(problem.startswith(kind) for problem in audit_team_change(battle, text, tmp_path).problems), kind


class _WeatherBall(FakeCalcEngine):
    """Weather Ball knocks out in one hit in rain and does little without it, as the real engine says."""

    def calculate(self, request: CalcRequest) -> DamageResult:
        low = 110.0 if request.attacker.species == "Pelipper" and request.field.weather == "Rain" else 12.0
        return super().calculate(request).model_copy(update={"min_percent": low, "max_percent": low + 5})


def test_the_plan_and_the_replacements_count_the_weather_a_pokemon_brings() -> None:
    log = "\n".join(["|gametype|doubles", "|player|p1|Ana|", "|player|p2|Bob|", "|start", "|switch|p1a: Pelipper|Pelipper, L50|100/100",
                     "|-weather|RainDance|[from] ability: Drizzle|[of] p1a: Pelipper", "|switch|p2a: Incineroar|Incineroar, L50|100/100",
                     "|turn|1", "|move|p1a: Pelipper|Weather Ball|p2a: Incineroar", "|-damage|p2a: Incineroar|50/100",
                     "|move|p2a: Incineroar|Flare Blitz|p1a: Pelipper", "|-damage|p1a: Pelipper|60/100", "|win|Ana"])
    state = ShowdownReplayParser().parse({"formatid": "gen9championsvgc2026regmb", "log": log})
    change = TeamChangeAnswer(LookupAnswers(_WeatherBall(), FakeDex(), 0), lambda _: 0)
    assert change.compare(("p1", "Pelipper"), ("p2", "Incineroar"), state, MetaContext()) == 1
    sand = MetaContext(pokemon_stats={"Incineroar": PokemonMetaSummary(top_abilities={"sandstream": 0.9})})
    assert change.compare(("p1", "Pelipper"), ("p2", "Incineroar"), state, sand) == 1  # the log shows rain with both on the field
    assert "ahead of it: Pelipper" in change.counters(("p2", "Incineroar"), state, sand, [], "")
    assert "no field effects except the weather" in change.counters(("p2", "Incineroar"), state, MetaContext(), [], "")


class _NoSuchMove(FakeCalcEngine):
    """The engine refuses a move of another format, as it does Bleakwind Storm."""

    def move_info(self, gen: int, move: str) -> MoveInfo:
        if move == "Bleakwind Storm":
            raise CalcEngineError(f"Not supported by the Pokemon Champions engine: {move}")
        return super().move_info(gen, move)


def test_a_move_the_engine_does_not_know_does_not_cost_the_whole_answer() -> None:
    log = "\n".join(["|gametype|doubles", "|player|p1|Ana|", "|player|p2|Bob|", "|start", "|switch|p1a: Pelipper|Pelipper, L50|100/100",
                     "|switch|p2a: Incineroar|Incineroar, L50|100/100", "|turn|1", "|move|p1a: Pelipper|Bleakwind Storm|p2a: Incineroar",
                     "|-damage|p2a: Incineroar|50/100", "|turn|2", "|move|p1a: Pelipper|Tailwind|p1a: Pelipper", "|win|Bob"])
    state = ShowdownReplayParser().parse({"formatid": "gen9championsvgc2026regmb", "log": log})
    assert TeamChangeAnswer(LookupAnswers(_NoSuchMove(), FakeDex(), 0), lambda _: 0)._support(state, "p1", "Pelipper", 0) == ("Tailwind",)


class _Froslass(FakeCalcEngine):
    """Aerodactyl moves first and needs two hits; Froslass knocks it out in one."""

    def calculate(self, request: CalcRequest) -> DamageResult:
        low = 130.0 if request.attacker.species == "Froslass" else 70.0
        return super().calculate(request).model_copy(update={"min_percent": low, "max_percent": low + 10})

    def compare_speed(self, request: CalcRequest) -> SpeedComparison:
        return super().compare_speed(request).model_copy(update={"attacker_first": request.attacker.species == "Aerodactyl"})


def test_a_replacement_counts_what_a_draining_move_heals() -> None:
    """Sinistcha needs as many hits as Excadrill and is slower, but Matcha Gotcha heals it (ADR-156)."""
    class Tea(FakeCalcEngine):
        def calculate(self, request: CalcRequest) -> DamageResult:
            return super().calculate(request).model_copy(update={"min_percent": 52.0, "max_percent": 55.0, "description": "x: 104-110 (52 - 55%)"})

        def compare_speed(self, request: CalcRequest) -> SpeedComparison:
            return super().compare_speed(request).model_copy(update={"attacker_first": request.attacker.species == "Excadrill"})

    log = "\n".join(["|gametype|doubles", "|player|p1|Ana|", "|player|p2|Bob|", "|start", "|switch|p1a: Sinistcha|Sinistcha, L50|100/100",
                     "|switch|p2a: Excadrill|Excadrill, L50|100/100", "|turn|1", "|move|p2a: Excadrill|Iron Head|p1a: Sinistcha", "|-damage|p1a: Sinistcha|60/100",
                     "|move|p1a: Sinistcha|Matcha Gotcha|p2a: Excadrill", "|-damage|p2a: Excadrill|60/100", "|win|Ana"])
    state = ShowdownReplayParser().parse({"formatid": "gen9championsvgc2026regmb", "log": log})
    change = TeamChangeAnswer(LookupAnswers(Tea(), FakeDex(), 0), lambda _: 0)
    assert change.compare(("p1", "Sinistcha"), ("p2", "Excadrill"), state, MetaContext()) == 1


def test_a_focus_sash_can_turn_a_one_on_one() -> None:
    """The app had Aerodactyl losing to Mega Froslass, although its Focus Sash leaves it time for two Rock Slides (ADR-151)."""
    log = "\n".join(["|gametype|doubles", "|player|p1|Ana|", "|player|p2|Bob|", "|start", "|switch|p1a: Aerodactyl|Aerodactyl, L50|100/100",
                     "|switch|p2a: Froslass|Froslass, L50|100/100", "|turn|1", "|move|p1a: Aerodactyl|Rock Slide|p2a: Froslass",
                     "|-damage|p2a: Froslass|30/100", "|move|p2a: Froslass|Ice Beam|p1a: Aerodactyl", "|-damage|p1a: Aerodactyl|60/100", "|win|Ana"])
    parse = ShowdownReplayParser().parse
    state = parse({"formatid": "gen9championsvgc2026regmb", "log": log})
    shown = parse({"formatid": "gen9championsvgc2026regmb", "log": log.replace("|win|", "|-enditem|p1a: Aerodactyl|Focus Sash\n|win|")})
    change = TeamChangeAnswer(LookupAnswers(_Froslass(), FakeDex(), 0), lambda _: 0)
    aerodactyl, froslass = ("p1", "Aerodactyl"), ("p2", "Froslass")
    sash = MetaContext(pokemon_stats={"Aerodactyl": PokemonMetaSummary(top_items={"focussash": 0.9})})
    assert change.compare(aerodactyl, froslass, state, MetaContext()) == -1
    assert change.compare(aerodactyl, froslass, shown, MetaContext()) == 1
    assert change.compare(froslass, aerodactyl, shown, MetaContext()) == -1
    assert change.compare(aerodactyl, froslass, state, sash) == 0  # only the usual item: it could go either way
    options = [CounterStat(species="Aerodactyl", encounters=100, win_share=0.6, deviation=0.01)]
    assert "These figures have" not in change.counters(froslass, state, sash, options, "")
    plain = MetaContext(pokemon_stats={"Aerodactyl": PokemonMetaSummary(top_moves={"rockslide": 0.9})})
    unarmed = change.counters(froslass, state, plain, options, "")  # beats it in play, loses by the engine
    assert "These figures have Aerodactyl losing one on one, so the usage data and the engine disagree." in unarmed
    assert "Froslass's Ice Beam 130-140% (1-2 hits with a likely Focus Sash) into Aerodactyl" in change.counters(froslass, state, sash, options, "")
