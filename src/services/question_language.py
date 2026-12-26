"""Refuse a question that is not in English, before it costs anything (ADR-143).

The rules that choose a question's answer read English, so in another language a question could get the wrong kind of
answer without a warning. Only common words count: names of Pokemon, items and players are the same in every language.
"""

from __future__ import annotations

import re

from src.domain.exceptions import UnsupportedLanguageError

_ENGLISH = frozenset("""coach item lead leads move moves point turning a an and are at be beat been best better but by can could did does explain for from game had has have
he her his how i if in is it its lose loser lost match me my of on or our player play players replay review she should so team
than that the their them there these they this those to turn use was we were what when where which who why will win winner
with won would you your""".split())
# Words that are not also English words, Pokemon names or common game terms.
_OTHER = frozenset("""ao aos com como contra cual cuál cuáles da das dei deveria devo dos ela ele em esse esta este eu foi
fui ganha ganhar ganhou isso jogada jogador jogo melhor meu meus minha muito nao não o onde os para pela pelo perdeu perdi
por porque porquê quais qual quando que quem se seu sua tivesse trocar um uma vencer você
al cómo con debería del donde dónde el ella es fue gana ganar hizo jugada jugador la las los mejor mi partida perdió pero
porqué qué quién si su una y yo
au aurait avec ce ces cette comment dans du elle est et gagner il je joueur le les ma meilleur mes notre où perdu pour
pourquoi quand que quel quelle quels sont sur un une
aber auf besser das dem den der ein eine gegen gewinnen hat hätte ich ist kann mein meine mit nicht spiel und verloren
warum wenn wer wie
che chi della di ho il migliore nella non partita perché perso quale sono vincere""".split())
_WORD = re.compile(r"[^\W\d_]+")
_LATIN_END = "\u024f"  # the last letter of Latin Extended-B


def is_english(question: str) -> bool:
    """False only when other languages' common words outnumber English ones, or most letters are not Latin."""
    words = _WORD.findall(question.casefold())
    letters = "".join(words)
    if sum(letter > _LATIN_END for letter in letters) * 2 > len(letters):
        return False
    return sum(word in _OTHER for word in words) <= sum(word in _ENGLISH for word in words)


def require_english(question: str) -> None:
    if not is_english(question):
        raise UnsupportedLanguageError(
            "ProfessorVGC only understands questions in English for now. Ask again in English, or leave the question "
            "empty for a general review. This did not use one of your daily analyses.")
