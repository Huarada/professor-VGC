"""Record the ready-made examples the web page shows without a model call (ADR-169).

    python -m scripts.build_examples            # PAID: one real analysis per example

Needs a provider key and usage data, as the app does. Read each answer before committing it."""

from __future__ import annotations

import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from typing import Any, NamedTuple

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "web" / "public" / "examples"
_GAME = "tests/fixtures/testbench/sample/sample-mb-55.json"  # chosen because the app has something to say to each question
_SERIES = "tests/fixtures/series/bo3-public-2709311277.json"
_UNUSED = ("verdicts", "protect_reads", "regulation")  # the page does not read them


class Example(NamedTuple):
    source: str
    question: str
    player: str


EXAMPLES = {
    "why": Example(_GAME, "Why did I lose?", "Player B"),
    "lead": Example(_GAME, "Was my lead good?", "Player B"),
    "four": Example(_GAME, "Which four should I have brought?", "Player B"),
    "series": Example(_SERIES, "Why did I lose the series?", "Player A"),
}


def game_texts(source: str) -> list[str]:
    """The stored games of an example, as a visitor would paste them."""
    return [game if isinstance(game, str) else json.dumps(game)
            for game in json.loads((ROOT / source).read_text(encoding="utf-8"))["games"]]


def compact(view: dict[str, Any]) -> dict[str, Any]:
    """The API's view without the fields the page does not read."""
    for game in view.get("games") or [view["game"]]:
        for name in _UNUSED:
            game[name] = None if name == "regulation" else []
    return view


def record(name: str, provider: str) -> str:
    """Run one example through the same pipeline and projection as the API."""
    from src.api.projection import bo1_view, bo3_view
    from src.domain.bo3_inference.models import InferenceOptions
    from src.domain.models import AnalysisRequest
    from src.domain.series import Bo3AnalysisRequest
    from src.services.container import Container

    example, texts, container = EXAMPLES[name], game_texts(EXAMPLES[name].source), Container()
    try:
        replays = [container.parse_replay_for_viewer(text) for text in texts]
        if len(texts) == 1:
            view = bo1_view(container.build_pipeline(provider).analyze(AnalysisRequest(
                session_id=f"example-{name}", replay_raw_text=texts[0], question=example.question, player=example.player,
                provider=provider)), replays[0])
        else:
            view = bo3_view(container.build_bo3_pipeline(provider).analyze(Bo3AnalysisRequest(
                session_id=f"example-{name}", games=list(texts), question=example.question, player=example.player, provider=provider,
                inference_options=InferenceOptions(enabled=True, perspective="public", hp_mode="percent"))), replays)
    finally:
        container.shutdown()
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{name}.json"
    path.write_text(json.dumps({"recorded": date.today().isoformat(), "question": example.question, "player": example.player,
                                "result": compact(view)}, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    return f"{name}: {path.stat().st_size // 1024} KB"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("names", nargs="*", help=f"examples to record (default: all of {', '.join(EXAMPLES)})")
    parser.add_argument("--provider", default="openai", choices=("openai", "gemini"))
    args = parser.parse_args()
    names = args.names or list(EXAMPLES)
    with ThreadPoolExecutor(len(names)) as pool:
        for line in pool.map(lambda name: record(name, args.provider), names):
            print(line)


if __name__ == "__main__":
    main()
