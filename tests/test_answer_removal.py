"""After the one correction, a BO1 sentence that still contradicts the log is removed, not delivered (ADR-095)."""

from src.services.answer_checks import quoted, without_flagged


def test_the_quoted_text_of_an_issue() -> None:
    assert quoted('"Player B\'s Golisopod": Golisopod belongs to Player A (p1), not Player B.') == "Player B's Golisopod"
    assert quoted('"Meowstic" (turn 6): it was not on the field on turn 6.') == "Meowstic"
    assert quoted("The answer calls turn 3 the turning point, but the engine computed turn 5.") is None


def test_only_the_flagged_sentence_goes_and_an_emptied_bullet_goes_with_it() -> None:
    answer = ("### Mistakes\n- Player B's Golisopod used Leech Life. It healed a lot.\n- **Meowstic** should have attacked.\n"
              "\nGood game overall.")
    issues = ['"Player B\'s Golisopod": Golisopod belongs to Player A (p1), not Player B.',
              '"Meowstic" (turn 6): it was not on the field on turn 6.',
              "The answer calls turn 3 the turning point, but the engine computed turn 5."]
    text, removed, unplaced = without_flagged(answer, issues)
    assert text == "### Mistakes\n- It healed a lot.\n\nGood game overall."
    assert removed == issues[:2] and unplaced == issues[2:]


def test_a_quote_not_found_in_the_answer_is_left_as_a_warning() -> None:
    issue = '"switch Rillaboom out to **Feraligatr": the engine lists no safe switch.'
    assert without_flagged("Nothing like it here.", [issue]) == ("Nothing like it here.", [], [issue])


def test_two_issues_in_one_sentence_remove_it_once() -> None:
    answer = "First point. Player B's Golisopod used Leech Life against Basculegion. Last point."
    issues = ['"Player B\'s Golisopod": wrong side.', '"Player B\'s Golisopod used Leech Life against Basculegion" (turn 1): x.']
    assert without_flagged(answer, issues)[0] == "First point. Last point."


def test_the_claim_scorer_counts_a_claim_only_when_its_sentence_is_removed() -> None:
    from scripts.reference_set.score_claims import removed_by

    answer = "Player B's Golisopod used Leech Life. Kleavor used Protect."
    issue = '"Player B\'s Golisopod": wrong side.'
    assert removed_by(answer, "Golisopod used Leech Life", [issue]) == [issue]
    assert removed_by(answer, "Kleavor used Protect", [issue]) == []
