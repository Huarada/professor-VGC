# Contributing to ProfessorVGC

A player should be able to trace a recommendation back to a turn. Protect that connection when changing the parser, calculator, model or UI. Structured reviews render selected facts in code. Direct lookups can skip the model. Free text is only partially checked.

- [Current architecture](docs/architecture.md) and [evaluation methods](docs/validation-evidence.md).

- Architecture, invariants and extension points: [`.claude/CLAUDE.md`](.claude/CLAUDE.md)
  (written for humans and AI assistants alike).
- Why things are the way they are: [`ADR.md`](ADR.md).
- Data layout and the Chaos/Firestore pipeline: [`DATA.md`](DATA.md).

## Development setup

Follow [Getting started](docs/getting-started.md) for the virtual environment and locked Node installs. [Run the checks](docs/getting-started.md#checks) without provider keys. Full interactive analysis needs the downloaded usage data and the selected provider's API key, not Firestore.

For a coaching change, include the question, an anonymized example and what a player should learn. For a UI change, check narrow screens, keyboard navigation and switching coaching goals without submitting a job. Use development replays for iteration and respect the [reference protocol](tests/fixtures/reference/README.md).

## Workflow

1. Sync first: `git switch master && git pull --ff-only`.
2. Branch from `master` using `<type>/<short-kebab-description>`:

   | type | for |
   |---|---|
   | `feat/` | new behavior (`feat/terrain-aware-speed`) |
   | `fix/` | bug fixes (`fix/weather-id-translation`) |
   | `refactor/` | no behavior change (`refactor/split-showdown-log-reader`) |
   | `test/` | tests only |
   | `docs/` | documentation only |
   | `chore/` | tooling, repo hygiene, dependencies |
   | `ci/` | workflow changes |

3. Commit with [Conventional Commits](https://www.conventionalcommits.org/):
   `type(scope): imperative summary`, e.g. `fix(parser): keep cured status out of later turns`.
4. Before opening the PR, pull again (`git pull --rebase origin master`) and
   run `pytest -q` and `mypy src` locally.
5. Open a PR (the template asks for a summary and a test plan). One concern
   per PR. PRs are squash-merged once CI is green.

## Review checklist

- **Dependency rule:** `domain` imports no other layer; `services`, `ui` and `api`
  never import `adapters` — only `src/services/container.py` does
  (`tests/test_layer_boundaries.py`).
- **Ground truth first:** a new fact the LLM should state is computed in code
  (a typed, frozen Pydantic field) and only *reported* by the prompt.
- **Backend parity:** evidence goes into `GroundTruthAssembler`, never into
  one orchestrator; `tests/test_backend_parity.py` must stay green.
- **Tests with fakes:** every behavior change ships with a pytest test that
  needs no network or keys (Node tests skip gracefully without Node).
- **Never edit `data/chaos/*.json`** — those are raw Smogon dumps; fix the
  code that reads them instead.
- **English** for code, comments, prompts and docs.
- **Lean comments:** state the *why* in ≤2 lines; history belongs in the commit or an ADR. CI's `lint` job (ruff + vulture) rejects unused imports, variables and dead code.
- **Architectural decisions** get an ADR entry in `ADR.md`.

## Security

Never commit secrets (`.env`, service-account JSON, API keys). Report
vulnerabilities privately — see [`SECURITY.md`](SECURITY.md).

## License

By contributing you agree that your contributions are licensed under the
[Apache License 2.0](LICENSE).
