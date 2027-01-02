"""The recorded examples on the web page match the stored games and the current answers' format (ADR-169)."""

import json
import re
from typing import Any

import pytest

from scripts.build_examples import EXAMPLES, OUT, ROOT, game_texts
from src.adapters.parsers.showdown_parser import parse_replay_for_viewer


def _saved(name: str) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    saved = json.loads((OUT / f"{name}.json").read_text(encoding="utf-8"))
    return saved, saved["result"].get("games") or [saved["result"]["game"]]


@pytest.mark.parametrize("name", EXAMPLES)
def test_an_example_shows_its_game_as_the_app_would_now(name: str) -> None:
    saved, games = _saved(name)
    assert (saved["question"], saved["player"]) == (EXAMPLES[name].question, EXAMPLES[name].player)
    views = [parse_replay_for_viewer(text).model_dump(mode="json") for text in game_texts(EXAMPLES[name].source)]
    assert [game["replay"] for game in games] == views, "record it again: python -m scripts.build_examples"


@pytest.mark.parametrize("name", EXAMPLES)
def test_an_example_is_small_anonymous_and_in_the_current_format(name: str) -> None:
    saved, games = _saved(name)
    text = (OUT / f"{name}.json").read_text(encoding="utf-8")
    assert len(text) < 500_000 and "### Turning point" not in text
    assert not re.search(r"replay\.pokemonshowdown|bo3-\d{6,}|regm[bc]-\d{6,}", text)
    assert all(set(game["replay"]["player_names"].values()) == {"Player A", "Player B"} for game in games)
    for game in games:
        assert game["top_change"] is None or game["top_change"]["text"] in game["answer"]


def test_the_page_lists_exactly_the_recorded_examples() -> None:
    page = (ROOT / "web" / "src" / "examples.ts").read_text(encoding="utf-8")
    listed = re.findall(r"id: '(\w+)', question: '([^']+)'", page)
    assert listed == [(name, example.question) for name, example in EXAMPLES.items()]
    assert {path.stem for path in OUT.glob("*.json")} == set(EXAMPLES)
