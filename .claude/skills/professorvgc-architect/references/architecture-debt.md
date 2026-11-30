# Architecture debt — known gaps and the intended fix

Last reviewed 2026-11-30 (after ADR-089). Verify each item still exists
(`grep`) before acting — some may already be fixed. These are
**refactoring targets**, not tasks to do unprompted: fix one when the user
asks for cleanup, or when you are already changing that code and the fix is
small and safe. Every refactor must keep `pytest -q` and `mypy src` green
and keep all three orchestrators behaviorally identical.

Priority: **P1** = structural, causes divergence bugs; **P2** = rule
violation, low risk to fix; **P3** = hygiene.

---

Paid down in ADR-030 (2026-10-02): the triplicated evidence stage
(`GroundTruthAssembler`), the duplicated agent tools (`EvidenceTools`),
services→adapters imports (`PromptRepository`, injected tools), the
misplaced `SmogonSuggestionSource` port, provider-resolution repetition
(`Container._resolve_provider`), `_noop()`, mutable value objects,
`BattleEvent.kind` as a plain `str`, and the monolithic `ui/app.py`.

### P2 — `src/api/app.py` builds adapters (ADR-076)
It imports and creates `FirestoreConversationMemory` and `SqliteConversationMemory`.
Move their construction to `Container`. `JobStore` is a Protocol in `src/api/jobs.py`;
move it to the domain only if a service needs it.

### P2 — Cycle in the BO1 answer checks
`side_attribution.narration_issues` imports four checks inside the function because some
of them import `side_attribution`. Move `narration_issues` and `correction_note` to their
own module.

### P2 — Duplicated Protect rule and a shared private helper
`_SELF_PROTECT` is in both `turn_simulator.py` and `advice_claims.py`; keep one definition.
The separate list in `scripts/coaching_checkup.py` is intentional: it is the independent
reading. `_forme_bases` (`faint_timing.py`) is private but imported by two modules.

### P2 — Growing set of text rules
Prefer evidence to new regexes (ADR-010). Open cases, including regression 3.7, are in
ADR-089.

### P3 — Stringly-typed player ids
`player`/`actor_player` fields are plain `str` ("p1"/"p2"); a `Literal` would
make invalid states unrepresentable. Tighten incrementally (many call sites
and fixtures build these from parsed text).

### P3 — `ChaosRepositoryLike` lives in an adapter module
Fine while only adapters use it (it is an adapter-internal port). Move it to
`domain/interfaces.py` if a service ever needs it.

### P3 — Long modules that are still cohesive
`domain/models.py` (~870 lines), `services/container.py` and `ground_truth.py` (~500 each),
`ui/battle_panel.py` (~480) and `turn_simulator.py` (~440). The log reader was split into
the `showdown_log` package in ADR-032. Split further only along a real seam
(e.g. the field/status/item ledger into its own class) — not by line count.

---

## Refactoring protocol

1. Characterize first: make sure existing tests cover the behavior you will
   move; add a parity test (same fake inputs → equal `AnalysisResult`
   across native/LangChain/ADK with fakes) before a P1 refactor.
2. Move in small, behavior-preserving steps; run tests after each.
3. No behavior change mixed into a refactor.
4. Record structural decisions as a new ADR in `ADR.md`; update `CLAUDE.md`
   §3/§4/§9 if layering or extension points change.
5. Remove the item from this file once done.
