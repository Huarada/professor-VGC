"""A code-written answer to "which Pokemon should this player change?" (ADR-133).

Free text answered this with picks its own reasoning did not support (a fast Pokemon "while still supporting Trick Room").
Here every figure comes from the log, the damage engine or the usage data:

- what decided the game: the opposing Pokemon that made the most knockouts against the player;
- what each of the player's Pokemon did, from the log, and how it fared against that Pokemon, from the engine;
- the Pokemon that beat it, by the usage data's "Checks and Counters" table or by the engine (legal here, not already on
  the team), those most often on teams like this one first (ADR-159);
- Smogon's written analyses, quoted verbatim and labelled with their format. They are context, never a basis for a number
  or for the order, so the testbench can still use them to check the order.

The app does not judge what the replaced Pokemon did for the team, and the answer says so.
"""

from __future__ import annotations

import html
import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field

from src.domain.exceptions import StrategyKnowledgeError
from src.domain.interfaces import SmogonAnalysisSource
from src.domain.models import (
    CounterStat,
    DamageResult,
    GameState,
    MetaContext,
    PokemonSet,
    TeamFit,
    WastedAction,
)
from src.services.damage_wording import logged_percent
from src.services.game_log_answers import dealt_by, team_species
from src.services.lookup_answers import LookupAnswers, drained_by, field_together, saved_by
from src.services.matchup_evaluator import MatchupEvaluator
from src.services.side_labels import side_names

_MIN_ENCOUNTERS = 20  # fewer encounters say little, whatever the share
_SURE = 1  # deviations above half: 52.4% ± 3.8% is no counter (ADR-156)
_OPTIONS = 3
_QUOTE_CHARS = 320
FITS_TRIED = 12  # how many of the best fits are tried against the threat
_CHAMPIONS = "champions"
_FOE = re.compile(r"\b(?:opposing|against|threat\w*|(?:O|[2-4])HKO\w*|beats?|hits?|stops?|foes?)\b", re.I)
_REGIONS = {"Hisui": "Hisuian", "Alola": "Alolan", "Galar": "Galarian", "Paldea": "Paldean"}


@dataclass(frozen=True)
class Threat:
    player: str
    species: str
    knockouts: tuple[tuple[int, str], ...]  # (turn, move) of each knockout against the player
    damage: float  # damage it dealt to the player's Pokemon, in percent points


def opponent_of(game_state: GameState, player: str) -> str | None:
    return next((side.player for side in game_state.sides if side.player != player), None)


def find_threat(game_state: GameState, player: str) -> Threat | None:
    """The opposing Pokemon with the most knockouts against ``player``, then the most damage; None if none hit them."""
    outcome, rival = game_state.outcome, opponent_of(game_state, player)
    if outcome is None or rival is None:
        return None
    kos: dict[str, list[tuple[int, str]]] = {}
    damage: dict[str, float] = {}
    for event in outcome.events:
        if event.kind == "move" and event.actor_player == rival:
            name = team_species(game_state, rival, event.actor)
            for hit in event.hits:
                before = logged_percent(hit.hp_before_raw)
                if hit.player != player or before is None or hit.hp_after is None:
                    continue
                damage[name] = damage.get(name, 0.0) + max(before - hit.hp_after, 0.0)
                if hit.hp_after == 0.0:
                    kos.setdefault(name, []).append((event.turn, event.move))
    if not kos and not damage:
        return None
    species = max(sorted(damage.keys() | kos.keys()), key=lambda name: (len(kos.get(name, [])), damage.get(name, 0.0)))
    return Threat(player=rival, species=species, knockouts=tuple(kos.get(species, [])), damage=round(damage.get(species, 0.0), 1))


def pick_options(
    counters: Sequence[CounterStat], threat: str, team: Sequence[str], allowed: Callable[[str], bool],
) -> list[CounterStat]:
    """The counters Smogon's score ranks highest, with enough encounters, legal here, and not on the team already."""
    usable = [counter for counter in counters
              if counter.encounters >= _MIN_ENCOUNTERS and counter.win_share - _SURE * counter.deviation > 0.5
              and counter.species != threat and allowed(counter.species)
              and not any(_same(counter.species, name) for name in team)]
    return sorted(usable, key=lambda counter: (-counter.score, counter.species))[:_OPTIONS]


def _same(one: str, other: str) -> bool:
    """Floette-Mega is Floette-Eternal's Mega, Charizard-Mega-Y is Charizard's."""
    base, name = one.split("-Mega")[0], other.split("-Mega")[0]
    return name == base or name.startswith(f"{base}-") or base.startswith(f"{name}-")


def _counted_together(one: str, other: str) -> bool:
    """One entry in the fit figures: a Mega with its base, but not Basculegion with Basculegion-F."""
    return one == other or ("-Mega" in f"{one}{other}" and _same(one, other))


@dataclass(frozen=True)
class Replacement:
    """A Pokemon that beats the threat by the usage data (``counter``), or by the engine when that is None."""

    species: str
    counter: CounterStat | None
    fit: TeamFit | None


def pick_replacements(
    counters: Sequence[CounterStat], fits: Sequence[TeamFit], threat: str, team: Sequence[str], allowed: Callable[[str], bool],
    duel: Callable[[str], int],
) -> list[Replacement]:
    """The Pokemon that beat the threat, those most typical of teams like this one first (ADR-159).

    ``duel`` is the engine's one-on-one with the threat: 1 surely wins, -1 surely loses. A Pokemon that the usage data does not settle
    has to win it. One that the usage data favours and the engine has losing comes last."""
    sure = [counter for counter in counters if pick_options([counter], threat, team, allowed)]
    losing = [counter.species for counter in counters if counter.encounters >= _MIN_ENCOUNTERS and counter.win_share + _SURE * counter.deviation < 0.5]
    found: list[Replacement] = []
    agreed = [counter for counter in sure if duel(counter.species) >= 0]
    for fit in fits[:FITS_TRIED]:
        if len(found) == _OPTIONS:
            break
        if any(_same(fit.species, option.species) for option in found):
            continue
        counter = next((counter for counter in agreed if _counted_together(counter.species, fit.species)), None)
        if counter is not None:
            found.append(Replacement(counter.species, counter, fit))
        elif allowed(fit.species) and not any(_same(fit.species, name) for name in (threat, *team)) and not any(_counted_together(fit.species, name) for name in losing) and duel(fit.species) == 1:
            found.append(Replacement(fit.species, None, fit))
    for counter in sorted(sure, key=lambda counter: (counter not in agreed, -counter.score, counter.species)):
        if not any(_same(counter.species, option.species) for option in found):
            found.append(Replacement(counter.species, counter, next((fit for fit in fits if _counted_together(fit.species, counter.species)), None)))
    return found[:_OPTIONS]


def _written(species: str) -> str:
    """The name in Smogon's text: "Hisuian Arcanine", "Basculegion-M"."""
    base, _, forme = species.split("-Mega")[0].partition("-")
    return rf"{_REGIONS[forme]} {re.escape(base)}(?!\w)" if forme in _REGIONS else rf"{re.escape(f'{base}-{forme}' if forme and forme != 'Eternal' else base)}(?:-M)?(?![\w-])"


def partner_quotes(
    source: SmogonAnalysisSource | None, formats: Sequence[str], options: Sequence[str], team: Sequence[str],
) -> dict[str, tuple[str, str, str]]:
    """For each option, the first sentence under "Good Partners" about it and a teammate: whose analysis, format, sentence.

    Only a sentence that starts with the partner counts: later names are often the foes it helps against."""
    found: dict[str, tuple[str, str, str]] = {}
    if source is None:
        return found
    sections: dict[tuple[str, str], list[str]] = {}
    for option in options:
        for analysed, partner in [pair for mate in team for pair in ((option, mate), (mate, option))]:
            starts = re.compile(rf"((?:[A-Z][\w ,'-]{{0,40}} )??)(?:Mega )?{_written(partner)}")
            for fmt in formats:
                if (analysed, fmt) not in sections:
                    sections[analysed, fmt] = _partner_sentences(source, analysed.split("-Mega")[0], fmt)
                sentence = next((text for text in sections[analysed, fmt] if (start := starts.match(text)) and not _FOE.search(start[1])), None)
                if sentence is not None:
                    found.setdefault(option, (analysed.split("-Mega")[0], fmt, sentence))
    return found


def _partner_sentences(source: SmogonAnalysisSource, species: str, fmt: str) -> list[str]:
    try:
        analyses = source.get_analyses_raw(species, metagame=fmt)
    except StrategyKnowledgeError:
        return []
    parts = [str(entry.get("description") or "").partition("Good Partners")[2] for analysis in analyses for entry in analysis.get("sets") or []]
    parts = [re.sub(r"^\s*(?:and Synergies)?\s*(?:</[^>]+>\s*)*:?", "", re.split("Checks and Weaknesses|How to Overcome", part)[0]) for part in parts]
    return _sentences([{"sets": [{"description": part}]} for part in parts if part])


@dataclass(frozen=True)
class TeamFitEvidence:
    source: str = ""
    leaves: str = ""
    """The Pokemon the question wants to replace, "" when it names none."""
    partners: Mapping[str, tuple[str, str, str]] = field(default_factory=dict)


def smogon_excerpts(
    source: SmogonAnalysisSource | None, formats: Sequence[str], pairs: Sequence[tuple[str, str]],
) -> dict[tuple[str, str], tuple[str, str]]:
    """For each (analysed Pokemon, Pokemon it should name): the first sentence of Smogon's analysis that names it, and
    the format, from the first format in ``formats`` that has one. Nothing is paraphrased."""
    found: dict[tuple[str, str], tuple[str, str]] = {}
    if source is None:
        return found
    texts: dict[tuple[str, str], list[str]] = {}
    for analysed, named in pairs:
        for fmt in formats:
            if (analysed, fmt) not in texts:
                try:
                    texts[(analysed, fmt)] = _sentences(source.get_analyses_raw(analysed, metagame=fmt))
                except StrategyKnowledgeError:
                    texts[(analysed, fmt)] = []
            pattern = re.compile(rf"(?<![\w-]){re.escape(named.split('-Mega')[0])}(?![\w])", re.I)
            sentence = next((text for text in texts[(analysed, fmt)] if pattern.search(text)), None)
            if sentence is not None:
                found[(analysed, named)] = (fmt, sentence)
                break
    return found


def _sentences(analyses: Sequence[dict[str, object]]) -> list[str]:
    """Every sentence of the analyses' prose (overview, comments, set descriptions), HTML removed."""
    parts: list[str] = []
    for analysis in analyses:
        sets = analysis.get("sets")
        blocks = [analysis.get("overview"), analysis.get("comments"),
                  *(entry.get("description") for entry in (sets if isinstance(sets, list) else []) if isinstance(entry, dict))]
        for block in blocks:
            if isinstance(block, str) and block.strip():
                text = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", block)).split())
                parts += [sentence for sentence in re.split(r"(?<=[.!?])\s+", text) if 20 <= len(sentence) <= _QUOTE_CHARS]
    return parts


@dataclass(frozen=True)
class _Duel:
    into: DamageResult | None  # the Pokemon's best hit into the threat
    back: DamageResult | None  # the threat's best hit into it
    faster: str  # species that moves first with same-priority moves, "" when unknown or tied
    mine: str  # the species compared with the threat
    into_saved: str  # what makes the target last longer, "" when nothing does (ADR-151, ADR-156)
    back_saved: str
    into_drained: tuple[float, float]  # what the target heals each turn with its own move
    back_drained: tuple[float, float]


class TeamChangeAnswer:
    def __init__(self, answers: LookupAnswers, calc_gen: Callable[[str], int]) -> None:
        self._answers = answers
        self._gen = calc_gen  # the format's damage-engine generation

    def render(
        self, player: str, game_state: GameState, meta: MetaContext,
        wasted: Sequence[WastedAction], threat: Threat | None, options: Sequence[Replacement], source: str,
        excerpts: dict[tuple[str, str], tuple[str, str]], fit: TeamFitEvidence = TeamFitEvidence(), forme: str = "",
    ) -> str:
        """``forme`` is the usage entry the counters come from, when it is not the threat's own name (ADR-165)."""
        names = side_names(game_state)
        title = f"### Which Pokemon {names[player]} could change"
        if threat is None:
            return f"{title}\n\nThe log shows no opposing move that hit {names[player]}'s Pokemon, so there is nothing to plan against."
        gen = self._gen(game_state.format_id)
        evaluator = MatchupEvaluator(self._answers.calc, gen)
        sets = evaluator.index_sets(game_state)
        threat_set = evaluator.enrich_set(sets.get((threat.player, threat.species)) or PokemonSet(species=threat.species), meta)
        rival = f"{names[threat.player]}'s {threat.species}"
        lost = sum(ko.player == player for ko in game_state.outcome.kos) if game_state.outcome else 0
        if threat.knockouts:
            moves = ", ".join(f"{move} on turn {turn}" for turn, move in threat.knockouts)
            decided = f"**What decided the game:** {rival} made {len(threat.knockouts)} of the {lost} knockouts against {names[player]} ({moves})."
        else:
            decided = f"**What decided the game:** no opposing Pokemon knocked out {names[player]}'s Pokemon; {rival} hit them the most."
        brought = game_state.brought_by_player().get(player, [])
        rows, duels = [], {}
        for species in brought:
            mine = evaluator.enrich_set(sets.get((player, species)) or PokemonSet(species=species), meta)
            duels[species] = duel = self._duel(
                mine, threat_set, meta, gen, field_together(game_state, (player, species), (threat.player, threat.species)))
            dealt, kos, used = dealt_by(game_state, player, species)
            no_effect = sum(action.actor_player == player and team_species(game_state, player, action.actor) == species
                            for action in wasted)
            rows.append(_Row(species, used, dealt, kos, no_effect, self._support(game_state, player, species, gen)))
        table = [f"**What each of {names[player]}'s Pokemon did** (moves used, damage dealt, knockouts, moves with no effect "
                 "and status moves are from the log; the best hits and speed are the damage engine, one on one with "
                 f"{threat.species})", "",
                 f"| Pokemon | Moves | Damage | KOs | No effect | Status moves | Its best hit | {threat.species}'s best hit "
                 "| Faster |",
                 "|---|---|---|---|---|---|---|---|---|"]
        for row in rows:
            duel = duels[row.species]
            table.append(f"| {row.species} | {row.used} | {row.dealt:g}% | {row.kos} | {row.no_effect} | "
                         f"{', '.join(row.support) or 'none'} | {self._hit(duel.into, duel.into_saved, duel.into_drained)} | "
                         f"{self._hit(duel.back, duel.back_saved, duel.back_drained)} | "
                         f"{duel.faster or 'unknown'} |")
        team = [mon.species for side in game_state.sides if side.player == player for mon in side.team]
        benched = [name for name in team if name not in brought]
        parts = [title, decided, "\n".join(table)]
        if benched:
            parts.append(f"Not brought: {', '.join(benched)}. The log shows nothing about them.")
        losing = [row for row in rows if _loses(duels[row.species])]
        if losing:
            supports = [f"{row.species} used {', '.join(row.support)}" for row in losing if row.support]
            parts.append(f"**Lose one on one to {threat.species}:** {', '.join(row.species for row in losing)}. "
                         f"{threat.species} needs fewer hits to knock each of them out than they need against it (or as many, "
                         "and it moves first). Losing one on one does not make a Pokemon the one to replace"
                         + (f": {'; '.join(supports)}, moves whose value damage does not measure." if supports else ".")
                         + " The app does not judge which Pokemon did least for the team.")
        else:
            parts.append(f"**Against {threat.species}:** by the engine's hit counts, none of these Pokemon loses one on one."
                         + (" Its knockouts came from the rest of the game (other targets, damage already taken, two "
                            "attackers)." if threat.knockouts else ""))
        others = [(name, evaluator.enrich_set(sets.get((threat.player, name)) or PokemonSet(species=name), meta))
                  for name in game_state.brought_by_player().get(threat.player, []) if name != threat.species]
        parts.append(self._options(threat, threat_set, options, source, meta, gen, excerpts, names[threat.player], others, fit, forme or threat.species))
        parts.append(
            "*Checks and Counters counts the encounters where one of the two was knocked out or forced to switch; it "
            "ignores the rest of each team. Engine figures use the sets the log reveals and the most common set for the "
            "rest, at full HP with no field effects except the weather and terrain that one of the two brings with its ability (when "
            "they bring different ones, the one that was up at the last move with both on the field, or none). How often Pokemon share a team "
            "shows what players pair, not why. A replacement also gives up what the replaced Pokemon did for the "
            "team, which the app does not judge. Smogon quotes are context, quoted as written and not checked"
            + ("; those labelled with an older format come from Scarlet/Violet, a different game with other rules and Pokemon"
               if any(_CHAMPIONS not in fmt for fmt, _ in excerpts.values()) else "") + ".*")
        return "\n\n".join(parts)

    def compare(self, first: tuple[str, str], second: tuple[str, str], game_state: GameState, meta: MetaContext) -> int:
        """1 when the first surely wins one on one, -1 when it surely loses, 0 when neither is sure (ADR-148)."""
        gen = self._gen(game_state.format_id)
        evaluator = MatchupEvaluator(self._answers.calc, gen)
        sets = evaluator.index_sets(game_state)
        mine, theirs = (evaluator.enrich_set(sets.get(who) or PokemonSet(species=who[1]), meta) for who in (first, second))
        duel = self._duel(mine, theirs, meta, gen, field_together(game_state, first, second))
        return 1 if _beats(duel) else -1 if _loses(duel) else 0

    def counters(
        self, who: tuple[str, str], game_state: GameState, meta: MetaContext, options: Sequence[CounterStat], source: str,
        forme: str = "",
    ) -> str:
        """The Pokemon that beat ``who`` most reliably in the usage data, each with an engine one-on-one (ADR-145).

        ``forme`` is the usage entry the figures come from, the Mega when players use that one (ADR-165)."""
        names, species = side_names(game_state), who[1]
        forme = forme or species
        title = f"### Pokemon that beat {forme}"
        gen = self._gen(game_state.format_id)
        evaluator = MatchupEvaluator(self._answers.calc, gen)
        known_set = evaluator.index_sets(game_state).get(who) or PokemonSet(species=species)
        if forme != species and forme not in known_set.battle_formes:
            known_set = known_set.model_copy(update={"battle_formes": [forme]})
        target = evaluator.enrich_set(known_set, meta)
        lines = [f"The usage data has no Checks and Counters entry for {forme} that is legal here, seen in enough "
                 "encounters and clearly above half, so the app names no counter." if not options else
                 f"**Most reliable in the usage data** ({source}). Beating one Pokemon is not a guarantee that a team does better:"]
        if forme != species:
            lines.insert(0, f"The usage data counts {species} and its Mega Evolutions apart. These figures are for {forme}.\n")
        for counter in options:
            duel = self._duel(evaluator.enrich_set(PokemonSet(species=counter.species), meta), target, meta, gen)
            lines.append(f"- **{counter.species}**: beat {forme} in {counter.win_share * 100:.1f}% of about "
                         f"{counter.encounters:.0f} weighted encounters (± {counter.deviation * 100:.1f}%). Engine, one on one: "
                         f"{self._duel_text(counter.species, forme, duel)}")
        rival = opponent_of(game_state, who[0]) if who[0] in names else None
        mine = [evaluator.enrich_set(evaluator.index_sets(game_state).get((rival, name)) or PokemonSet(species=name), meta)
                for name in game_state.brought_by_player().get(rival, [])] if rival else []
        if rival and mine:
            found: dict[str, list[str]] = {"ahead of it": [], "behind it": [], "neither": []}
            for mon in mine:
                duel = self._duel(mon, target, meta, gen, field_together(game_state, (rival, mon.species), who))
                found["behind it" if _loses(duel) else "ahead of it" if _beats(duel) else "neither"].append(mon.species)
            said = "; ".join(f"{verdict}: {', '.join(group)}" for verdict, group in found.items() if group)
            lines.append(f"\n**What {names[rival]} brought, one on one with it** (engine, by hits needed and speed): {said}.")
        known = f"{names[who[0]]}'s {species} uses the set the log shows" if who[0] in names else f"{species} uses its most common set"
        return "\n\n".join([title, "\n".join(lines), (
            "*Checks and Counters counts the encounters where one of the two was knocked out or forced to switch; it ignores "
            f"the rest of each team. In the engine figures, {known}, with the most common choices for the rest, at full HP with "
            "no field effects except the weather and terrain that one of the two brings with its ability (when they bring different ones, "
            "the one that was up at the last move with both on the field, or none).*")])

    def _options(
        self, threat: Threat, threat_set: PokemonSet, options: Sequence[Replacement], source: str, meta: MetaContext,
        gen: int, excerpts: dict[tuple[str, str], tuple[str, str]], rival: str, others: Sequence[tuple[str, PokemonSet]], fit: TeamFitEvidence,
        forme: str,
    ) -> str:
        if not options:
            return (f"**Options:** the app found no Pokemon that is legal here, not on this team and beats {threat.species}, either clearly in "
                    "the usage data's Checks and Counters or by the engine with teammates like these, so it suggests no replacement.")
        data = f"Checks and Counters: {source}; " if any(option.counter for option in options) else ""
        teammates = f"Teammates: {fit.source}; " if fit.source else ""
        lines = [f"**Pokemon that beat {threat.species}, those most often on teams like this one first** ({data}{teammates}legal here and not on "
                 "this team). Beating one Pokemon is not a guarantee that the team does better: each option is also "
                 f"compared, one on one, with the other Pokemon {rival} brought"
                 + (f", and the fit leaves out {fit.leaves}, which it would replace" if fit.leaves else "") + ":"]
        evaluator = MatchupEvaluator(self._answers.calc, gen)
        for option in options:
            species, counter = option.species, option.counter
            duel = self._duel(evaluator.enrich_set(PokemonSet(species=species), meta), threat_set, meta, gen)
            says = (f"beat {forme} in {counter.win_share * 100:.1f}% of about {counter.encounters:.0f} weighted encounters "
                    f"(± {counter.deviation * 100:.1f}%)." if counter is not None else
                    f"beats {threat.species} by the engine's hit counts; the usage data does not settle it.")
            line = f"- **{species}**: {says} Engine, one on one with common sets: {self._duel_text(species, threat.species, duel)}"
            if option.fit is not None:
                line += f"\n  - {_fit_text(option.fit)}"
            elif fit.source:
                line += "\n  - Fit with the team: too rare in the usage data to say."
            if others:
                line += f"\n  - {self._against_others(evaluator.enrich_set(PokemonSet(species=species), meta), others, meta, gen)}"
            quotes = [(species, *excerpts[species, threat.species])] if (species, threat.species) in excerpts else []
            quotes += [fit.partners[species]] if species in fit.partners else []
            line += "".join(f"\n  - Smogon's {analysed} analysis ({fmt}): \"{sentence}\"" for analysed, fmt, sentence in dict.fromkeys(quotes))
            lines.append(line)
        return "\n".join(lines)

    def _against_others(self, mine: PokemonSet, others: Sequence[tuple[str, PokemonSet]], meta: MetaContext, gen: int) -> str:
        """Engine, one on one with each other opposing Pokemon: which it beats, which beat it, which neither surely."""
        found: dict[str, list[str]] = {"beats": [], "loses to": [], "neither surely against": []}
        for name, other in others:
            duel = self._duel(mine, other, meta, gen)
            found["loses to" if _loses(duel) else "beats" if _beats(duel) else "neither surely against"].append(name)
        said = "; ".join(f"{verdict} {', '.join(names)}" for verdict, names in found.items() if names)
        return f"Against the others (engine, one on one): {said}."

    def _support(self, game_state: GameState, player: str, species: str, gen: int) -> tuple[str, ...]:
        """Status moves (Protect-family left out) and speed control this Pokemon used, from the log (ADR-138)."""
        used = dict.fromkeys(event.move for event in (game_state.outcome.events if game_state.outcome else [])
                             if event.kind == "move" and event.move and event.actor_player == player
                             and team_species(game_state, player, event.actor) == species)
        infos = {move: self._answers.move_info(gen, move) for move in used}
        return tuple(move for move, info in infos.items()
                     if (info.category == "Status" and not info.is_protect) or info.speed_control)

    def _duel(
        self, mine: PokemonSet, threat: PokemonSet, meta: MetaContext, gen: int, together: Sequence[str] = (),
    ) -> _Duel:
        into = self._answers.best_move(mine, threat, meta, gen, together)
        back = self._answers.best_move(threat, mine, meta, gen, together)
        faster = self._answers.moves_first(mine, threat, gen, together)
        hit, answer = into[1] if into else None, back[1] if back else None
        into_drained, back_drained = drained_by(answer, hit), drained_by(hit, answer)
        return _Duel(into=hit, back=answer, faster=faster, mine=mine.species, into_drained=into_drained, back_drained=back_drained,
                     into_saved=saved_by(hit, mine, threat, into_drained), back_saved=saved_by(answer, threat, mine, back_drained))

    def _duel_text(self, species: str, threat: str, duel: _Duel) -> str:
        into = f"{species}'s {self._hit(duel.into, duel.into_saved, duel.into_drained)} into {threat}" if duel.into else f"{species} has no move to compare"
        back = f"{threat}'s {self._hit(duel.back, duel.back_saved, duel.back_drained)} into {species}" if duel.back else f"{threat} has no move to compare"
        first = f"{duel.faster} moves first." if duel.faster else "Speed order unknown or tied."
        lost = (f" These figures have {species} losing one on one, so the usage data and the engine disagree." if _loses(duel) else "")
        return f"{into}; {back}. {first}{lost}"

    def _hit(self, result: DamageResult | None, saved: str, drained: tuple[float, float]) -> str:
        if result is None:
            return "none found"
        fewest, most = LookupAnswers.hit_count(result, saved, drained)
        why = " and ".join(filter(None, [saved, "a draining move" if (fewest, most) != LookupAnswers.hit_count(result, saved) else ""]))
        count = ("no hit count" if most == float("inf") else f"{most} {'hit' if most == 1 else 'hits'}" if fewest == most
                 else f"{fewest}-{most} hits")
        return f"{result.move} {result.min_percent:g}-{result.max_percent:g}% ({count}{f' with {why}' if why else ''})"


def _fit_text(fit: TeamFit) -> str:
    near = sorted(((share, name) for name, share in fit.shares.items() if share > fit.usage), key=lambda row: (-row[0], row[1]))[:3]
    if not near:
        return f"Fit with the team: on {fit.usage * 100:.1f}% of all teams, and not more often on teams like this one."
    return f"Fit with the team: on {fit.usage * 100:.1f}% of all teams, but on " + ", ".join(f"{share * 100:.1f}% of those with {name}" for share, name in near) + "."


@dataclass(frozen=True)
class _Row:
    species: str
    used: int  # moves it used
    dealt: float
    kos: int
    no_effect: int
    support: tuple[str, ...]  # status and speed control moves it used (ADR-138)


def _beats(duel: _Duel) -> bool:
    """It surely needs fewer hits than the other, or as many while moving first."""
    if duel.into is None or duel.back is None:
        return False
    mine_most = LookupAnswers.hit_count(duel.into, duel.into_saved, duel.into_drained)[1]
    theirs_fewest = LookupAnswers.hit_count(duel.back, duel.back_saved, duel.back_drained)[0]
    if mine_most == float("inf"):
        return False
    return mine_most < theirs_fewest or (mine_most == theirs_fewest and duel.faster == duel.mine)


def _loses(duel: _Duel) -> bool:
    """The threat surely needs fewer hits, or as many while moving first. Unknown damage either way is not a loss."""
    if duel.into is None or duel.back is None:
        return False
    mine_fewest = LookupAnswers.hit_count(duel.into, duel.into_saved, duel.into_drained)[0]
    theirs_most = LookupAnswers.hit_count(duel.back, duel.back_saved, duel.back_drained)[1]
    if theirs_most == float("inf"):
        return False
    return theirs_most < mine_fewest or (theirs_most == mine_fewest and duel.faster not in ("", duel.mine))
