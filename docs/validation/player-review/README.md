# Player review of coaching answers (ADR-139)

A blind evaluation of BO1 coaching answers by experienced players. No model score stands in for their judgement of
strategy.

## The set
- `cases.json`: 16 public games (8 Reg M-B, 8 Reg M-C).
  - They are anonymized with the testbench's `private_games`: battle lines only, no names, nicknames, replay numbers,
    links or real times.
  - None of them is in the 1,681 development replays or the frozen reference set, no frozen game's player appears, and
    each player appears once.
  - Each game has one review question: 6 turning, 5 coach_loser and 5 decisions.
- `answers.json`: two answers per case, labelled A and B.
  - One is the product's: the model picks the facts (gpt-4o-mini through ADK).
  - The other is the deterministic reference selection: the catalog's most important facts, with no model.
  - Both are written by the same code and passed the fact audit: 1,615 checks, 0 problems.
  - In 5 cases they are identical; the page shows that answer once.
- The key (which label is the product's) is kept in the git-ignored `data/replays/player-review/key.json` until the
  ratings are in.

## Rating
`page/rating.html` with `page/cases.json` is published as a private claude.ai page.
- Each rater gives each answer a score from 1 to 5 for usefulness, feasibility and justification, adds each serious
  error separately, and states a preference.
- Ratings go to the page's store at `ratings/<rater id>`. Each rater writes only their own document; only the owner and
  editors read them all.
- Raters who cannot write to the store use "Copy all my ratings" and send the text.
- Each case links to its original replay (asked by the user on 2026-12-03). The links are in the git-ignored
  `data/replays/player-review/links.json` and are published only with the private page, because a replay shows the
  players' names. The repository keeps no link or replay number.

## Report
Export the store with `ArtifactData list ratings` (`out_dir`), or save each copied text as a JSON file. Then run:

    python -m scripts.player_review.report RATINGS_DIR

It writes `report.md`, per question type:
- the mean scores of the product, the reference and the identical answers;
- the preferences, with a sign test;
- the best and worst rated answer;
- every serious error, each one on its own line.

## Rebuild
- `python -m scripts.player_review.build`: downloads with a generic user agent.
- `python -m scripts.player_review.answers`: paid, OpenAI only.
- `python -m scripts.player_review.page`

After the ratings are read, this set becomes development data, like reference version 1.
