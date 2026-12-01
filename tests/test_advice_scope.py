"""Advice with the other side's Pokemon, or with a move the Pokemon never used, is flagged (ADR-096)."""

from __future__ import annotations

from src.adapters.parsers.showdown_parser import ShowdownReplayParser
from src.domain.models import GameState
from src.services.advice_scope import own_side_advice_issues, unshown_move_issues


def _game(*turn_lines: str, mirror: bool = False) -> GameState:
    lines = ["|player|p1|Ana|1|1", "|player|p2|Bob|2|1", "|poke|p1|Farigiraf, L50|", "|poke|p1|Mudsdale, L50|",
             f"|poke|p2|{'Farigiraf' if mirror else 'Hydreigon'}, L50|", "|poke|p2|Pelipper, L50|", "|start",
             "|switch|p1a: Farigiraf|Farigiraf, L50|100/100", "|switch|p1b: Mudsdale|Mudsdale, L50|100/100",
             f"|switch|p2a: X|{'Farigiraf' if mirror else 'Hydreigon'}, L50|100/100",
             "|switch|p2b: Pelipper|Pelipper, L50|100/100", "|turn|1", *turn_lines, "|win|Ana"]
    return ShowdownReplayParser().parse({"formatid": "gen9championsvgc2026regmb", "log": "\n".join(lines)})


_STATE = _game("|move|p2b: Pelipper|Protect|p2b: Pelipper", "|-singleturn|p2b: Pelipper|Protect",
               "|move|p1a: Farigiraf|Trick Room|p1a: Farigiraf", "|turn|2")


def test_a_player_told_to_switch_out_or_protect_the_other_sides_pokemon_is_flagged() -> None:
    for text in ("Bob had the option to switch out Farigiraf to Mudsdale.",
                 "Bob should have switched out Ana's Farigiraf on turns 2 and 8.",
                 "Bob could have switched Farigiraf out to avoid Dark Pulse.",
                 "Bob should have used Protect with Farigiraf on turn 2.",
                 "**What to change:** Bob should have:\n- Considered switching Farigiraf out on Turn 3."):
        issues = own_side_advice_issues(text, _STATE)
        assert issues and "belongs to Ana, so Bob cannot" in issues[0], text


def test_own_pokemon_narration_other_subjects_and_mirrors_are_left_alone() -> None:
    for text in ("Ana should have switched Farigiraf out to Mudsdale.",
                 "Bob switched out Pelipper on turn 2.",  # Bob's own
                 "Bob could have pressured Ana into switching out Farigiraf.",  # Ana switches her own
                 "Bob should have targeted Farigiraf.",
                 "**What to change:** Bob should have:\n- Attacked more.\n\nAna switched Farigiraf out on Turn 3."):
        assert own_side_advice_issues(text, _STATE) == [], text
    assert own_side_advice_issues("Bob should have switched Farigiraf out.", _game(mirror=True)) == []


def test_advice_to_use_a_move_the_pokemon_never_used_is_flagged() -> None:
    for text in ("On Turn 5, **Pelipper** had the option to set up Trick Room.",
                 "Using **Protect** on **Farigiraf** might have avoided damage.",
                 "Mudsdale could have benefited from using Protect."):
        issues = unshown_move_issues(text, _STATE)
        assert issues and "never used" in issues[0], text


def test_shown_moves_unknown_moves_and_other_subjects_are_left_alone() -> None:
    for text in ("Farigiraf should have used Trick Room earlier.",  # it did use it
                 "Pelipper could have used Protect again.",
                 "Mudsdale could have used Earthquake.",  # no one used Earthquake: not a move this check knows
                 "Pelipper was hit by Farigiraf, whereas it could have used Trick Room.",  # "it" is not Pelipper
                 "Ana's Mudsdale, which took damage, could have used Trick Room.",
                 "Bob should have attacked instead of using Protect on Mudsdale.",
                 "Mudsdale used Protect on turn 1."):  # narration (and not true, but not advice)
        assert unshown_move_issues(text, _STATE) == [], text
