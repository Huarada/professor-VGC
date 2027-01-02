# Player review of coaching answers (ADR-139)

A blind evaluation of BO1 coaching answers by experienced players. No model score stands in for their judgement of
strategy.

## The set
- `cases.json`: 16 public games (8 Reg M-B, 8 Reg M-C).
  - They are anonymized with the testbench's `private_games`: battle lines only, no names, nicknames, replay numbers,
    links or real times.
  - None of them is in the 1,681 development replays or the frozen reference set, no frozen game's player appears, and
    each player appears once.
  - The player who lost asks one question, in the words the app suggests (ADR-171): 6 "When did the HP advantage shift?",
    5 "Why did I lose?" and 5 "Was the loss a team issue or did I misplay?".
- `answers.json`: two answers per case, labelled A and B.
  - One is the product's: the model picks the facts (gpt-6-luna through ADK, recorded on 2027-01-02).
  - The other is the deterministic reference selection: the catalog's most important facts, with no model.
  - Both are written by the same code and passed the audits: 1,698 checks, 0 problems.
  - Each starts with its "Review this first" card, when the app shows one.
  - No pair is identical. If one were, the page would show that answer once.
- The key (which label is the product's) is kept in the git-ignored `data/replays/player-review/key.json` until the
  ratings are in. Keep a copy: the order is drawn without a seed.

## Rating
`page/rating.html` with `page/cases.json` is published as a private claude.ai page.
- Each rater gets three random games, one per question, and can ask for three more.
- What both answers say is shown once (about 80% of the text), then what only A and only B add.
  In 6 of the 16 games only one version adds something: the page then asks if the answer is better with that part or without it.
- Two choices per game: a score from 1 to 5 for the advice, and the better version. A problem and a final comment are optional.
- Ratings go to the page's store at `ratings/<rater id>`. Each rater writes only their own document; only the owner and
  editors read them all.
- Raters who cannot write to the store press "Copy my feedback" and send the text. A person can read it as it is, and so can
  `report.py`.
- Each case links to its original replay (asked by the user on 2026-12-03). The links are in the git-ignored
  `data/replays/player-review/links.json` and are published only with the private page, because a replay shows the
  players' names. The repository keeps no link or replay number.

## Report
Export the store with `ArtifactData list ratings` (`out_dir`), or save each text you received as a `.txt` file. Then run:

    python -m scripts.player_review.report RATINGS_DIR

It writes `report.md`:
- the mean score and the preferences per question, with a sign test;
- every problem and every comment, each one on its own line.

## Rebuild
- `python -m scripts.player_review.build`: downloads with a generic user agent.
- `python -m scripts.player_review.answers`: paid, OpenAI only.
- `python -m scripts.player_review.page`

After the ratings are read, this set becomes development data, like reference version 1.
