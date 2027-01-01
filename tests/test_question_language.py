"""English is the only supported question language for now (ADR-143)."""

from __future__ import annotations

import pytest

from scripts.review_selection import QUESTIONS
from src.config import Settings
from src.domain.exceptions import UnsupportedLanguageError
from src.domain.models import AnalysisRequest
from src.domain.series import Bo3AnalysisRequest
from src.services.container import Container
from src.services.question_language import is_english


@pytest.mark.parametrize("question", [
    "Por que eu perdi?", "Qual foi a virada do jogo?", "Raichu ganha de Delphox?", "E se o Garchomp tivesse Life Orb?",
    "Como jogar contra Trick Room?", "Quais golpes usar no meu time?", "O Garchomp é mais rápido que o Pelipper?",
    "¿Por qué perdí la partida?", "¿Cuál fue la mejor jugada?", "Pourquoi ai-je perdu ce match ?", "Warum habe ich verloren?",
    "Perché ho perso?", "なぜ負けましたか", "Почему я проиграл?"])
def test_other_languages_are_recognized(question: str) -> None:
    assert not is_english(question)


@pytest.mark.parametrize("question", [
    "", "q", "turning point?", "Garchomp Life Orb?", "Coach Los Santos", "Why did El Rey lose?", "Is Flabébé good?",
    "What if Ana's Garchomp held Life Orb?", "Leads?", "Coach me", "Did Não Sei misplay turn 2?", "best move turn 3",
    *(question.text for question in QUESTIONS if question.key != "portuguese")])
def test_english_and_bare_names_are_accepted(question: str) -> None:
    assert is_english(question)


def test_both_formats_refuse_the_question_before_the_quota() -> None:
    container = Container(Settings(_env_file=None))
    log = "|player|p1|Ana|\n|player|p2|Bob|\n|tier|[Gen 9 Champions] VGC 2026 Reg M-C\n|turn|1"
    with pytest.raises(UnsupportedLanguageError, match="in English"):
        container.validate_request(AnalysisRequest(session_id="s", replay_raw_text=log, question="Por que eu perdi?"))
    with pytest.raises(UnsupportedLanguageError):
        container.validate_series(Bo3AnalysisRequest(session_id="s", games=[log], question="Por que eu perdi?"))
