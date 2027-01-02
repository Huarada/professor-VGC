"""The deterministic evidence stage shared by every backend.

Builds the ground truth once: metagame context for every in-play Pokemon,
field-aware verdicts, per-turn re-checks, Protect reads, Smogon strategy and
(on request) improvement suggestions. Backends own only how they select and
explain. Also the regulation boundary (ADR-035): one regulation per
analysis, data queried with its format only, evidence filtered to its legal
Pokemon, and the answer checked before it is returned.
"""

from __future__ import annotations

import re
from typing import Any, Callable, Sequence

from src.domain.champions import (
    clean_champions_knowledge,
    forbidden_references,
    require_champions_format,
    validate_champions_input,
)
from src.domain.exceptions import CalcEngineError, LogParsingError, UnsupportedRulesError
from src.domain.interfaces import (
    CalcEngineAdapter,
    ConversationMemory,
    CountersSource,
    TeamFitSource,
    DexCatalog,
    LogParser,
    MetaStatsProvider,
    RegulationCatalog,
    SmogonAnalysisSource,
    SmogonSuggestionSource,
    StrategyKnowledgeProvider,
)
from src.domain.lookups import Lookup, LookupKind
from src.domain.models import (
    AgentToolInvocation,
    AnalysisEvidence,
    AnalysisRequest,
    AnalysisResult,
    ChatMessage,
    REVIEW_MODES,
    ExplanationMode,
    GameState,
    MetaContext,
    PokemonMetaSummary,
    PokemonSet,
    ProtectRead,
    RegulationInfo,
    SelectionPlan,
    SmogonStrategy,
    TurnCheck,
    WastedAction,
)
from src.domain.names import megas_of, to_id
from src.domain.regulation import CHAMPIONS_CALC_GEN, RegulationRoster, RegulationScope, custom_rules_notice
from src.domain.review_facts import ReviewCatalog
from src.domain.telemetry import current_calls, llm_stage
from src.services.asked_facts import named_facts, narrowed_catalog, unplayed_note
from src.services.battle_context import (
    candidate_species,
    context_species,
    outcome_summary,
    rosters,
)
from src.services.bo3_claim_plan import render_claim_plan
from src.services.selection_logic import cross_side_matchups
from src.services.bo3_evidence_publication import evidence_ready
from src.services.concept_tracking import recurring_concepts
from src.services.direct_answers import Material, direct_answer, with_threat_plan
from src.services.evidence_prefetch import PrefetchedReviewContext
from src.services.explanation import (
    FREE_TEXT_NOTICE,
    explain_champions_only,
    explanation_mode,
)
from src.services.follow_ups import completed_question
from src.services.lookup_answers import LookupAnswers
from src.services.lookup_questions import parse_lookup
from src.services.matchup_evaluator import MatchupEvaluator, collect_strategies, likely_forme
from src.services.regulation_guard import RegulationGuard
from src.services.answer_checks import advice_issues, correction_note, narration_issues, without_flagged
from src.services.side_labels import side_names
from src.services.team_change import FITS_TRIED, TeamChangeAnswer, TeamFitEvidence, find_threat, partner_quotes, pick_options, pick_replacements, smogon_excerpts
from src.services.judgement_questions import asked_section, asks_directly
from src.services.review_answer import review_answer
from src.services.review_facts import build_review_catalog, has_recorded_battle
from src.services.turning_point import find_turning_point
from src.services.wasted_actions import find_ally_synergies, find_wasted_actions
from src.services.suggestion_service import build_improvement_context, wants_suggestions
from src.services.turn_simulator import TurnReplaySimulator

_MOST_NAMED = 6
"""How many Pokemon named in a question get their own data: one team."""


def calculator_gaps_notice(state: GameState, calc: CalcEngineAdapter, dex: DexCatalog) -> str | None:
    """Which Pokemon, items and abilities of this game the calculator lacks, or None. A new regulation comes out before
    the calculator release that supports it (ADR-175)."""
    names = [name for name in state.involved_species() if not calc.forme_resolves(CHAMPIONS_CALC_GEN, name)]
    sets = [mon for side in state.sides for mon in side.team]
    known = {to_id(name) for name in [*dex.dex_names(CHAMPIONS_CALC_GEN, "items"), *dex.dex_names(CHAMPIONS_CALC_GEN, "abilities")]}
    names += [name for mon in sets for name in (mon.item, mon.ability)
              if name and to_id(name) not in known | {"none", "nothing", "noitem", "noability"}]
    if not names:
        return None
    return ("The damage calculator does not know these yet, so hits that involve them have no estimate: "
            f"{', '.join(dict.fromkeys(names))}.")


class GroundTruthAssembler:
    """Builds the :class:`AnalysisEvidence` bundle for one analysis turn."""

    def __init__(
        self,
        *,
        meta_provider: MetaStatsProvider,
        calc_engine: CalcEngineAdapter,
        strategy_provider: StrategyKnowledgeProvider,
        default_gen: int = 9,
        suggestion_source: SmogonSuggestionSource | None = None,
        scope: RegulationScope | None = None,
        regulation_catalog: RegulationCatalog | None = None,
        guard: RegulationGuard | None = None,
        prefetch_enabled: bool = True,
        dex: DexCatalog | None = None,
        counters_source: CountersSource | None = None,
        fit_source: TeamFitSource | None = None,
        analysis_source: SmogonAnalysisSource | None = None,
        reference_formats: Sequence[str] = (),
    ) -> None:
        self._meta = meta_provider
        self._strategy = strategy_provider
        self._suggestion_source = suggestion_source
        self._evaluator = MatchupEvaluator(calc_engine, default_gen)
        self._simulator = TurnReplaySimulator(calc_engine, default_gen)
        self.scope = scope or RegulationScope()
        self._catalog = regulation_catalog
        self._guard = guard or RegulationGuard(None)
        self.prefetch_enabled = prefetch_enabled
        self._lookups = LookupAnswers(calc_engine, dex, default_gen) if dex is not None else None
        self._calc, self._dex = calc_engine, dex
        self._counters = counters_source
        self._fits = fit_source
        self._analyses = analysis_source
        self._reference_formats = tuple(reference_formats)

    # -- regulation ---------------------------------------------------------- #

    def prepare(self, parser: LogParser, request: AnalysisRequest) -> GameState:
        """Parse the replay and bind its regulation before any LLM call, so a
        mismatching replay costs nothing.

        Raises:
            RegulationMismatchError: Pinned regulation and replay disagree.
        """
        game_state = parse_replay(parser, request)
        require_champions_format(game_state.format_id)
        if forbidden_references(request.question):
            raise UnsupportedRulesError("Only Pokemon Champions coaching with Mega Evolution is supported.")
        has_replay = request.replay_json is not None or request.replay_raw_text is not None
        self.scope.bind(game_state.format_id, has_replay=has_replay)
        return game_state

    def _data_format(self, game_state: GameState) -> str:
        """The one format every data source is queried with: the bound
        regulation's Bo1 format (Bo3 replays share it), else the replay's own."""
        return self.scope.format_id or game_state.format_id

    def _roster(self) -> RegulationRoster:
        if self._catalog is None or self.scope.format_id is None:
            return RegulationRoster()
        return self._catalog.roster(self.scope.format_id)

    def _regulation_info(self, roster: RegulationRoster) -> RegulationInfo | None:
        regulation = self.scope.current
        if regulation is None:
            return None
        return RegulationInfo(
            format_id=regulation.format_id,
            label=regulation.label,
            strict=self.scope.strict,
            legal_species=self._guard.legal_display_names(roster.legal) if not roster.empty else [],
        )

    # -- evidence ------------------------------------------------------------ #

    def prefetch(self, request: AnalysisRequest, game_state: GameState) -> PrefetchedReviewContext:
        """Load selection-independent metagame and strategy context for BO3."""
        data_format = self._data_format(game_state)
        roster = self._roster()
        species = tuple(context_species(game_state))
        return PrefetchedReviewContext(
            data_format=data_format, species=species, roster=roster,
            meta_context=self._load_meta(species, data_format, game_state.rating, roster),
            strategies=tuple(self._load_strategies(species, data_format, request.question, roster)),
        )

    def _load_meta(
        self, species: Sequence[str], data_format: str, rating: int | None, roster: RegulationRoster,
    ) -> MetaContext:
        context = _filter_meta(
            self._meta.build_match_context(list(species), metagame=data_format, rating=rating), roster,
        )
        return MetaContext.model_validate(clean_champions_knowledge(context.model_dump()))

    def _load_strategies(
        self, species: Sequence[str], data_format: str, question: str, roster: RegulationRoster,
    ) -> list[SmogonStrategy]:
        return [SmogonStrategy.model_validate(clean_champions_knowledge(_filter_strategy(entry, roster).model_dump()))
                for entry in collect_strategies(self._strategy, list(species), metagame=data_format, question=question)]

    def assemble(
        self,
        *,
        request: AnalysisRequest,
        game_state: GameState,
        selection: SelectionPlan,
        history: Sequence[ChatMessage],
        prefetched: PrefetchedReviewContext | None = None,
    ) -> AnalysisEvidence:
        # Metagame/Smogon context covers EVERY Pokemon in play (both sides),
        # not just the selection focus, so the AI can reason about the full game.
        lookup = self._lookup(request.question, game_state)
        mode = self._mode(request, game_state, lookup)
        asked = (self._with_megas([name for _, name in lookup.pokemon if name]) if lookup and mode is ExplanationMode.BO1_LOOKUP
                 else self._with_megas(self._named(request.question, game_state)) if mode is ExplanationMode.BO1_FREE_TEXT else [])
        context_mons = context_species(game_state, [*selection.focus_species, *asked])
        use_prefetched = (prefetched is not None and prefetched.species == tuple(context_mons)
                          and prefetched.data_format == self._data_format(game_state))
        data_format = prefetched.data_format if use_prefetched and prefetched else self._data_format(game_state)
        roster = prefetched.roster if use_prefetched and prefetched else self._roster()
        meta_context = (prefetched.meta_context if use_prefetched and prefetched else
                        self._load_meta(context_mons, data_format, game_state.rating, roster))
        turn_checks = self._simulator.simulate(game_state, meta_context)
        single_game = mode is not ExplanationMode.BO3_REVIEW  # sides are named, and the turning point is kept
        protect_reads = self._simulator.build_protect_reads(turn_checks, game_state)
        turning_point = find_turning_point(game_state)
        wasted_actions = find_wasted_actions(game_state)
        ally_synergies = find_ally_synergies(game_state)
        short_answer = ""
        catalog = self._review_catalog(request.question, game_state, mode, build_review_catalog(
            request.question, game_state, turn_checks, turning_point=turning_point, wasted=wasted_actions,
            synergies=ally_synergies, reads=protect_reads,
        )) if mode in REVIEW_MODES else None
        if self._lookups is not None and mode in (ExplanationMode.BO1_REVIEW, ExplanationMode.BO1_LOOKUP):
            short_answer, catalog = self._judge(request.question, game_state, turn_checks, protect_reads, wasted_actions,
                                                catalog, meta_context, data_format, roster)
        evidence = AnalysisEvidence(
            mode=mode,
            selection=selection.model_copy(update={
                "rationale": clean_champions_knowledge(selection.rationale),
            }),
            meta_context=meta_context,
            verdicts=self._evaluator.evaluate(game_state, selection, meta_context),
            turn_checks=turn_checks,
            protect_reads=protect_reads,
            strategies=(list(prefetched.strategies) if use_prefetched and prefetched else
                        self._load_strategies(context_mons, data_format, request.question, roster)),
            improvement_suggestions=clean_champions_knowledge(_filter_improvements(
                self._improvements(request, selection, game_state, data_format), roster
            )),
            recurring_concepts=recurring_concepts(history, request.question),
            battle_result=outcome_summary(game_state, named_sides=single_game),
            regulation=self._regulation_info(roster),
            series_context=clean_champions_knowledge(request.series_context),
            bo3_claim_plan=request.bo3_claim_plan,
            turning_point=turning_point if single_game else None,
            wasted_actions=wasted_actions,
            ally_synergies=ally_synergies,
            side_names=side_names(game_state) if single_game else {},
            review_catalog=catalog,
            short_answer=short_answer,
            review_focus="\n\n".join(filter(None, (unplayed_note(request.question), named_facts(request.question, game_state)))) if mode is ExplanationMode.BO1_REVIEW else "",
            lookup_answer=self._lookup_answer(lookup, game_state, meta_context, turn_checks, wasted_actions,
                                              data_format, roster)
            if self._lookups and lookup and mode is ExplanationMode.BO1_LOOKUP else None,
        )
        evidence_ready(evidence)
        return evidence

    @staticmethod
    def _review_catalog(question: str, game_state: GameState, mode: ExplanationMode, catalog: ReviewCatalog) -> ReviewCatalog:
        """A series review needs every fact; one game's review keeps those on what the question names (ADR-146)."""
        return narrowed_catalog(question, game_state, catalog) if mode is ExplanationMode.BO1_REVIEW else catalog

    def _judge(
        self, question: str, game_state: GameState, checks: Sequence[TurnCheck], reads: Sequence[ProtectRead],
        wasted: Sequence[WastedAction], catalog: ReviewCatalog | None, meta: MetaContext, data_format: str, roster: RegulationRoster,
    ) -> tuple[str, ReviewCatalog | None]:
        """The short answer to a judgement question, and the catalog with a plan for the main threat (ADR-148)."""
        assert self._lookups is not None
        if not has_recorded_battle(game_state) or (catalog is None and asks_directly(question) is None):
            return "", catalog
        team = TeamChangeAnswer(self._lookups, self._lookups.calc_gen)
        known: dict[tuple[tuple[str, str], tuple[str, str]], int] = {}

        def duel(first: tuple[str, str], second: tuple[str, str]) -> int:
            if (first, second) not in known:
                full = self._with_usage([first[1], second[1]], meta, data_format, game_state, roster)
                try:
                    known[first, second] = team.compare(first, second, game_state, full)
                except CalcEngineError:
                    known[first, second] = 0
            return known[first, second]

        everything = build_review_catalog(question, game_state, checks, turning_point=None, wasted=wasted, synergies=(), reads=reads)
        answer = direct_answer(question, Material(
            state=game_state, checks=checks, reads=reads, wasted=wasted, catalog=everything, duel=duel,
            usage=lambda names: self._with_usage(names, meta, data_format, game_state, roster).pokemon_stats,
            danger=lambda who, turn: self._simulator.danger(game_state, meta, who, turn)))
        if catalog is None:
            return answer, None
        return answer, with_threat_plan(catalog, game_state, duel).model_copy(update={"answered": bool(answer), "first": asked_section(question)})

    def selection_without_model(self, request: AnalysisRequest, game_state: GameState) -> SelectionPlan | None:
        """A deterministic matchup plan when the answer cannot use the model's choice, else None.

        Reviews are built from every turn's checks and lookups from the question; the context already covers every
        Pokemon in play, so the model's matchup choice changes neither (checked on 144 corpus answers, ADR-128). Only
        free text, which reads the selected verdicts, still asks the model.
        """
        mode = self._mode(request, game_state, self._lookup(request.question, game_state))
        if mode not in REVIEW_MODES and mode is not ExplanationMode.BO1_LOOKUP:
            return None
        return SelectionPlan(focus_species=candidate_species(game_state), matchups=cross_side_matchups(rosters(game_state)),
                             rationale="Every cross-side matchup: this answer is written by code and does not use a "
                                       "model's matchup choice.")

    def _lookup_answer(
        self, lookup: Lookup, game_state: GameState, meta: MetaContext, checks: Sequence[TurnCheck],
        wasted: Sequence[WastedAction], data_format: str, roster: RegulationRoster,
    ) -> str:
        assert self._lookups is not None
        if lookup.kind is LookupKind.COUNTERS:
            return self._counters_answer(lookup, game_state, meta, data_format, roster)
        if lookup.kind is not LookupKind.TEAM_CHANGE:
            return self._lookups.answer(lookup, game_state, meta)
        player, leaves = lookup.pokemon[0]
        threat = find_threat(game_state, player)
        # The Mega this game shows has its own table; one that did not Mega Evolve is read as its base (ADR-165).
        forme = next((name for side in game_state.sides if threat is not None and side.player == threat.player for mon in side.team
                      if mon.species == threat.species for name in reversed(megas_of(mon.species, mon.battle_formes))), threat.species if threat else "")
        counters, source = (self._counters.get_counters(forme, metagame=data_format)
                            if threat is not None and self._counters is not None else ([], ""))
        team = [mon.species for side in game_state.sides if side.player == player for mon in side.team]
        stay = [name for name in team if name != leaves]
        fits, fit_source = self._fits.get_team_fit(stay, metagame=data_format) if threat is not None and self._fits is not None else ([], "")
        meta = self._with_usage([*(c.species for c in counters if c.win_share > 0.5), *(fit.species for fit in fits[:FITS_TRIED]), *([threat.species] if threat else [])],
                                meta, data_format, game_state, roster)
        writer = TeamChangeAnswer(self._lookups, self._lookups.calc_gen)
        options = pick_replacements(counters, fits, threat.species, team, roster.allows,
                                    lambda name: writer.compare(("", name), (threat.player, threat.species), game_state, meta)) if threat is not None else []
        # Only the option's own analysis: the threat's analysis names other Pokemon mostly as its teammates.
        pairs = [(option.species, threat.species) for option in options] if threat else []
        excerpts = smogon_excerpts(self._analyses, self._reference_formats, pairs)
        partners = partner_quotes(self._analyses, self._reference_formats[:1], [option.species for option in options], stay)
        return writer.render(player, game_state, meta, wasted, threat, options, source, excerpts,
                             TeamFitEvidence(fit_source, leaves, partners), forme)

    def _counters_answer(
        self, lookup: Lookup, game_state: GameState, meta: MetaContext, data_format: str, roster: RegulationRoster,
    ) -> str:
        assert self._lookups is not None
        player, species = lookup.pokemon[0]
        owners = {side.player: mon for side in game_state.sides for mon in side.team if mon.species == species}
        who = (player if player in owners else next(iter(owners)) if len(owners) == 1 else "", species)
        forme = likely_forme(owners.get(who[0]) or PokemonSet(species=species), meta)
        found, source = self._counters.get_counters(
            forme, metagame=data_format, usable=lambda counter: bool(pick_options([counter], forme, [], roster.allows)),
        ) if self._counters is not None else ([], "")
        options = pick_options(found, forme, [], roster.allows)
        meta = self._with_usage([species, *(option.species for option in options)], meta, data_format, game_state, roster)
        return TeamChangeAnswer(self._lookups, self._lookups.calc_gen).counters(who, game_state, meta, options, source, forme)

    def _with_usage(
        self, species: Sequence[str], meta: MetaContext, data_format: str, game_state: GameState, roster: RegulationRoster,
    ) -> MetaContext:
        """``meta`` with the usual sets of Pokemon that are not in this game."""
        extra = [name for name in species if name not in meta.pokemon_stats]
        if not extra:
            return meta
        more = self._load_meta(extra, data_format, game_state.rating, roster)
        return meta.model_copy(update={"pokemon_stats": {**meta.pokemon_stats, **more.pokemon_stats}})

    def _lookup(self, question: str, game_state: GameState) -> Lookup | None:
        """The question as a lookup. None when there is no match, a Pokemon is not legal or the engine is unavailable."""
        if self._lookups is None:
            return None
        roster, in_game = self._roster(), set(game_state.involved_species())
        try:
            mentioned = self._guard.mentioned(question)
            lookup = parse_lookup(question, game_state, mentioned, self._lookups.known_items(game_state.format_id))
        except CalcEngineError:
            return None
        if lookup is not None and lookup.kind is LookupKind.SPREAD and lookup.move and not self._lookups.knows_move(game_state.format_id, lookup.move):
            return None  # the words after the attacker are a condition, not an attack (ADR-155)
        if lookup is None or any(name and name not in in_game and not roster.allows(name) for _, name in lookup.pokemon):
            return None
        return lookup

    def _with_megas(self, species: Sequence[str]) -> list[str]:
        """These species and their legal Megas, which the usage data lists on their own."""
        if not species:
            return []
        legal = self._guard.legal_display_names(self._roster().legal)
        return [*species, *(mega for base in species for mega in megas_of(base, legal))]

    def _named(self, question: str, game_state: GameState) -> list[str]:
        """The legal species a question names, sent out in this game or not (ADR-163)."""
        roster = self._roster()
        return [name for name in self._mentioned(question, game_state) if roster.empty or roster.allows(name)][:_MOST_NAMED]

    def _mentioned(self, question: str, game_state: GameState) -> list[str]:
        """Every species a question names: those of both teams, also by the base name, then any other."""
        team = [mon.species for side in game_state.sides for mon in side.team
                if re.search(rf"(?<![\w-])(?:{re.escape(mon.species)}|{re.escape(mon.species.split('-')[0])})(?![\w-])", question, re.I)]
        try:
            return list(dict.fromkeys([*team, *self._guard.mentioned(question)]))
        except CalcEngineError:
            return list(dict.fromkeys(team))

    def _mode(self, request: AnalysisRequest, game_state: GameState, lookup: Lookup | None) -> ExplanationMode:
        return explanation_mode(request, game_state, lookup, names_pokemon=bool(self._mentioned(request.question, game_state)))

    def _improvements(
        self, request: AnalysisRequest, selection: SelectionPlan, game_state: GameState,
        data_format: str,
    ) -> dict[str, Any]:
        if self._suggestion_source is None or not wants_suggestions(request.question):
            return {}
        species = selection.focus_species or candidate_species(game_state)
        return build_improvement_context(self._suggestion_source, species[:6], data_format)

    # -- explanation guard ---------------------------------------------------- #

    def explain_within_regulation(
        self,
        explain: Callable[[str], str],
        evidence: AnalysisEvidence,
        game_state: GameState,
    ) -> tuple[str, list[str]]:
        """Run ``explain`` with its mode's validation. Returns the answer and any remaining warnings, led by the
        custom-rules notice when the game changed what is legal (ADR-116) and by what the calculator lacks (ADR-175)."""
        notice = (custom_rules_notice(game_state.custom_rules, evidence.regulation.label)
                  if evidence.regulation is not None else None)
        # The model only picks fact ids in a review; elsewhere it writes the answer (ADR-127 stage names).
        with llm_stage("fact_choice" if evidence.review_catalog is not None else "explanation"):
            answer, warnings = self._explain_checked(explain, evidence, game_state)
        gaps = calculator_gaps_notice(game_state, self._calc, self._dex) if self._dex is not None else None
        return answer, [note for note in (notice, gaps) if note] + warnings

    def _explain_checked(
        self, explain: Callable[[str], str], evidence: AnalysisEvidence, game_state: GameState,
    ) -> tuple[str, list[str]]:
        if evidence.review_catalog is not None:  # the model's text is never printed (ADR-097, ADR-112)
            answer = review_answer(explain, evidence.review_catalog, told=bool(evidence.short_answer or evidence.review_focus))
            answer = "\n\n".join(filter(None, (evidence.short_answer, evidence.review_focus, answer)))
            plan = evidence.bo3_claim_plan
            return (answer if plan is None else answer + "\n\n" + render_claim_plan(plan, plan.required_claim_ids)), []
        if evidence.lookup_answer is not None:
            return "\n\n".join(filter(None, (evidence.short_answer, evidence.lookup_answer))), []  # no explanation call (ADR-105)
        return self._checked_free_text(explain, evidence, game_state)

    def _checked_free_text(
        self, explain: Callable[[str], str], evidence: AnalysisEvidence, game_state: GameState,
    ) -> tuple[str, list[str]]:
        """After the regulation check, an answer that contradicts the log (wrong side, faint on the wrong turn) gets one
        more retry; each sentence that still contradicts it is then removed (ADR-095)."""
        def checked_explain(correction: str) -> str:
            return explain_champions_only(explain, correction)

        answer, warnings = self._regulation_pass(checked_explain, evidence, game_state)
        issues = narration_issues(answer, game_state) + advice_issues(answer, game_state, evidence.turn_checks)
        if not issues:
            return answer, warnings
        answer, warnings = self._regulation_pass(
            checked_explain, evidence, game_state, correction_note(issues))
        remaining = narration_issues(answer, game_state) + advice_issues(answer, game_state, evidence.turn_checks)
        answer, removed, unplaced = without_flagged(answer, remaining)
        return answer, warnings + [f"Removed from the answer because it contradicts the log: {issue}" for issue in removed] + [
            f"The answer may contradict the log: {issue}" for issue in unplaced]

    def _regulation_pass(
        self, checked_explain: Callable[[str], str], evidence: AnalysisEvidence, game_state: GameState,
        correction: str = "",
    ) -> tuple[str, list[str]]:
        """One answer; if it names an illegal Pokemon, one retry with a correction note."""
        answer = checked_explain(correction)
        roster = self._roster()
        if evidence.regulation is None:
            return answer, []
        if roster.empty:
            return answer, [
                f"No usage data for {evidence.regulation.label} is loaded, so Pokemon "
                "legality could not be verified for this answer."
            ]
        in_game = game_state.involved_species()
        violations = self._guard.violations(answer, roster, in_game)
        if not violations:
            return answer, []
        answer = checked_explain(self._guard.correction_note(violations, evidence.regulation.label))
        remaining = self._guard.violations(answer, roster, in_game)
        if not remaining:
            return answer, []
        return answer, [
            f"{name} is not legal in {evidence.regulation.label} (no usage data in this "
            "regulation) but is mentioned in the answer — treat that part as unreliable."
            for name in remaining
        ]


def _filter_meta(meta: MetaContext, roster: RegulationRoster) -> MetaContext:
    """Drop threats/counters that are not legal in the regulation."""
    if roster.empty:
        return meta

    def clean(summary: PokemonMetaSummary) -> PokemonMetaSummary:
        threats = {k: v for k, v in summary.threats_winrate.items() if roster.allows(k)}
        return summary.model_copy(update={"threats_winrate": threats})

    return meta.model_copy(update={
        "pokemon_stats": {k: clean(v) for k, v in meta.pokemon_stats.items()},
        "current_tier_stats": {k: clean(v) for k, v in meta.current_tier_stats.items()},
    })


def _filter_strategy(strategy: SmogonStrategy, roster: RegulationRoster) -> SmogonStrategy:
    if roster.empty:
        return strategy
    return strategy.model_copy(update={
        "common_teammates": [t for t in strategy.common_teammates if roster.allows(t)],
    })


def _filter_improvements(improvements: dict[str, Any], roster: RegulationRoster) -> dict[str, Any]:
    if roster.empty:
        return improvements
    cleaned: dict[str, Any] = {}
    for species, entry in improvements.items():
        entry = dict(entry)
        teammates = entry.get("teammates_usage")
        if isinstance(teammates, dict):
            entry["teammates_usage"] = {k: v for k, v in teammates.items() if roster.allows(k)}
        cleaned[species] = entry
    return cleaned


def parse_replay(parser: LogParser, request: AnalysisRequest) -> GameState:
    """Parse the request's replay (JSON wins over raw text); empty state if none.

    Raises:
        LogParsingError: The log cannot be read, or the user says they are a player who is not in it.
    """
    source = request.replay_json if request.replay_json is not None else request.replay_raw_text
    if source is None:
        return GameState()
    validate_champions_input(source)
    game_state, wanted = parser.parse(source), request.player.strip().casefold()
    if not wanted:
        return game_state
    asker = next((player for player, name in side_names(game_state).items() if name.casefold() == wanted), None)
    if asker is None:
        raise LogParsingError(f"{request.player.strip()} is not a player in this replay. Choose one of its two players.")
    return game_state.model_copy(update={"asker": asker})


def in_context(request: AnalysisRequest, history: Sequence[ChatMessage], game_state: GameState) -> AnalysisRequest:
    """The request with a follow-up question completed from the user's earlier ones (ADR-147). A series keeps its own
    question: it has no conversation of its own."""
    if request.series_context is not None:
        return request
    earlier = [message.content for message in history if message.role == "user"]
    question = completed_question(request.question, earlier, game_state)
    return request if question == request.question else request.model_copy(update={"question": question})


def remember_turn(memory: ConversationMemory, request: AnalysisRequest, answer: str) -> None:
    """Append this question/answer pair to the session's conversation memory."""
    memory.append(request.session_id, ChatMessage(role="user", content=request.question))
    memory.append(request.session_id, ChatMessage(role="assistant", content=answer))


def load_champions_history(memory: ConversationMemory, session_id: str) -> list[ChatMessage]:
    """Keep pre-deployment foreign-rule messages out of all three backends."""
    return [message for message in memory.load(session_id) if not forbidden_references(message.content)]


def build_result(
    *,
    request: AnalysisRequest,
    evidence: AnalysisEvidence,
    answer: str,
    provider: str,
    agent_tool_calls: Sequence[AgentToolInvocation] = (),
    regulation_warnings: Sequence[str] = (),
    understood: str = "",
) -> AnalysisResult:
    """The UI DTO for one completed analysis turn. The free-text notice and how a follow-up was ``understood`` are added
    only here, so they never enter memory."""
    if understood and understood != request.question:
        answer = f"*Understood from the conversation as: {understood}*\n\n{answer}"
    if evidence.mode is ExplanationMode.BO1_FREE_TEXT:
        answer += f"\n\n{FREE_TEXT_NOTICE}"
    return AnalysisResult(
        session_id=request.session_id,
        question=request.question,
        answer=answer,
        selection=evidence.selection,
        meta_context=evidence.meta_context,
        verdicts=evidence.verdicts,
        strategies=evidence.strategies,
        turn_checks=evidence.turn_checks,
        protect_reads=evidence.protect_reads,
        agent_tool_calls=list(agent_tool_calls),
        bo3_claim_plan=evidence.bo3_claim_plan,
        turning_point=evidence.turning_point,
        battle_result=evidence.battle_result,
        provider=provider,
        regulation=evidence.regulation,
        regulation_warnings=list(regulation_warnings),
        mode=evidence.mode,
        review_catalog=evidence.review_catalog,
        llm_usage=list(current_calls()),
    )
