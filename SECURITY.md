# Security Policy

## Before you share a replay

Your replay can include both player names. A question and battle data may be sent to the provider selected in **Settings**. Keep passwords, API keys and personal contact details out of the question and teamsheet.

Use **Settings → Reset and delete my data** to remove the stored analyses and conversation associated with this browser. This does not remove the original Showdown replay or recall data already sent to a provider. See [cloud retention and storage](docs/web-deployment.md) for the intended deployment.

If you accidentally share a key, revoke it at the provider, replace it in your environment and review usage. Use a redacted example when contacting maintainers.

## Reporting a vulnerability

Please **do not open a public issue** for security problems. Use GitHub's
private reporting instead: **Security → Report a vulnerability** on this
repository. Include steps to reproduce and the affected version/commit. You
should get a first response within a few days.

## Supported versions

Only the latest `master` is supported; fixes are not backported.

## How the project handles secrets

- **Local setup.** Put provider credentials in environment variables or a git-ignored `.env` file. In a hosted deployment the operator configures provider keys. Visitors should never paste them into the app.
- **Firestore credentials** are read from Application Default Credentials or
  `PROFESSORVGC_FIRESTORE_CREDENTIALS_PATH`, which must point outside the
  repository; common service-account file names are git-ignored and
  docker-ignored as a safety net.
- **Secret scanning with push protection** is enabled on this repository.
- The [web image](Dockerfile.web) runs as a non-root user and includes the compiled frontend, API and Node calculator. Keep local credentials outside the build context.

## Untrusted input

Replay text, replay URLs and questions are untrusted user input:

- Replay URLs are only fetched when they match Showdown's own replay hosts
  (`src/adapters/replay_url_fetcher.py`), with a timeout.
- Battle logs are parsed as data; nothing from a log is executed.
- The LLM only receives read-only tools over the deterministic ports; it
  cannot write data or call arbitrary URLs.
