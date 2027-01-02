import { useEffect, useRef, useState } from 'react'
import { getPlayers, getPreview, getResult, getStatus, importBo3, resetConversation, submit } from './api'
import ReplayViewer from './ReplayViewer'
import { Answer } from './Answer'
import { AnalysisCost } from './AnalysisCost'
import { DamageEstimates } from './DamageEstimates'
import { ExampleNote, Examples } from './ExamplePicker'
import { loadExample } from './examples'
import type { Example } from './examples'
import { Feedback, forgetAsked, rememberAsked } from './Feedback'
import { Privacy } from './Privacy'
import { Segmented } from './Segmented'
import { TopChange } from './TopChange'
import type { AnalysisInput } from './api'
import type { FinalResult, GameResult, ImportResult, JobStatus, Mode, Orchestrator, Players, Preview, Provider, Range, Stat, TurnFocus } from './types'
import { stats } from './types'

const goals = [
  { id: 'battle', title: 'Review a battle', pitch: 'Find the decision to review first and see when Protect could have saved a teammate.' },
  { id: 'team', title: 'Improve my team', pitch: 'See which four to bring and who could replace a Pokémon that struggled in this matchup.' },
  { id: 'series', title: 'Compare a series', pitch: 'Follow each player’s opening pair across games and see what the damage reveals about hidden stats.' },
] as const

type Goal = typeof goals[number]['id']
const questions: Record<Goal, string[]> = {
  battle: [
    'Why did I lose?',
    'Was my lead good?',
    'When should I have protected?',
    'How much did luck matter?',
    'When did the HP advantage shift?',
  ],
  team: [
    'Which four should I have brought?',
    'Which Pokémon should I replace?',
    'Which of my Pokémon did very little?',
    'Was the loss a team issue or did I misplay?',
  ],
  series: [
    'How did the leads change across the series?',
    'Which four Pokémon did each player bring in each game?',
    'When did the HP advantage shift in game 1?',
    'What can the damage tell us about hidden stat points?',
  ],
}
const repository = 'https://github.com/Huarada/professor-VGC'
const initialDrafts = { battle: '', team: questions.team[0], series: '' }

const labels: Record<Stat, string> = { hp: 'HP', atk: 'Atk', def: 'Def', spa: 'SpA', spd: 'SpD', spe: 'Spe' }
const range = (value?: Range) => value ? value.minimum === value.maximum ? `${value.minimum}` : `${value.minimum}–${value.maximum}` : 'Unknown'

/** Who played the pasted replay; null while it is unknown. Half-typed text is not looked up. */
function usePlayers(replay: string): { found: Players | null; problem: string } {
  const [state, setState] = useState<{ replay: string; found: Players | null; problem: string }>({ replay: '', found: null, problem: '' })
  const text = replay.trim()
  const complete = /^https?:\/\/\S*replay\S*\/\S+$/.test(text) || text.includes('|player|')
  useEffect(() => {
    if (!complete) return
    let cancelled = false
    const timer = window.setTimeout(() => {
      getPlayers(text).then(found => { if (!cancelled) setState({ replay: text, found, problem: '' }) })
        .catch(cause => { if (!cancelled) setState({ replay: text, found: null, problem: cause instanceof Error ? cause.message : 'Could not read the replay.' }) })
    }, 400)
    return () => { cancelled = true; window.clearTimeout(timer) }
  }, [text, complete])
  return state.replay === text && complete ? state : { found: null, problem: '' }
}

/** Shown only when a submission is slow: the app may be downloading the data of a regulation it has never seen. */
function SlowStart() {
  const [slow, setSlow] = useState(false)
  useEffect(() => {
    const timer = window.setTimeout(() => setSlow(true), 4000)
    return () => window.clearTimeout(timer)
  }, [])
  return slow ? <p className="hint" role="status">Still starting. The first battle of a new regulation needs its usage data, which can take a minute to download.</p> : null
}

function Pokeball({ size = 28 }: { size?: number }) {
  return <svg width={size} height={size} viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="18" fill="#fff" stroke="#1e2a4a" strokeWidth="3"/><path d="M2 20a18 18 0 0 1 36 0Z" fill="#d83d42"/><path d="M2 20h36" stroke="#1e2a4a" strokeWidth="3"/><circle cx="20" cy="20" r="6" fill="#fff" stroke="#1e2a4a" strokeWidth="3"/></svg>
}

// Seed 1674 fixes which side fires first and the 10 s cycle; the artwork is original pixel SVG.
const designSeed = 1674
const bolt = <svg className="shot" viewBox="0 0 8 10" shapeRendering="crispEdges" aria-hidden="true"><path fill="#ffd23f" d="M4 0h3v1H5v2h2v1H5v2h1v1H4v2H3V7H1V6h2V4H1V3h2V1h1z"/></svg>
const orb = <svg className="shot" viewBox="0 0 8 8" shapeRendering="crispEdges" aria-hidden="true"><path fill="#c58bff" d="M2 0h4v1h1v1h1v4H7v1H6v1H2V7H1V6H0V2h1V1h1z"/><path fill="#f2ddff" d="M2 2h2v1H3v1H2z"/></svg>

function AttackRails() {
  return <div className="attack-rails" aria-hidden="true" data-seed={designSeed}>
    <div className="battle-rail battle-rail-left"><div className="sprite-frame"><img className="sprite-animated" src={`${import.meta.env.BASE_URL}sprites/pikachu.gif`} alt="" /><img className="sprite-still" src={`${import.meta.env.BASE_URL}sprites/pikachu.png`} alt="" /></div>{bolt}</div>
    <div className="battle-rail battle-rail-right"><div className="sprite-frame"><img className="sprite-animated" src={`${import.meta.env.BASE_URL}sprites/mewtwo.gif`} alt="" /><img className="sprite-still" src={`${import.meta.env.BASE_URL}sprites/mewtwo.png`} alt="" /></div>{orb}</div>
  </div>
}

const roster = ['charizard', 'gengar', 'garchomp', 'lucario', 'metagross', 'gyarados', 'tyranitar', 'volcarona', 'hydreigon']

function HeroBall() {
  return <div className="hero-ball" aria-hidden="true">
    <span className="ball-ring ring-a"><i/></span><span className="ball-ring ring-b"><i/></span>
    <img className="ball-core" src={`${import.meta.env.BASE_URL}pokeball-pixel.svg`} alt="" width="132" height="132" />
    <span className="ball-shadow"/>
  </div>
}

function Roster() {
  return <div className="roster" aria-hidden="true"><div className="roster-track">
    {[...roster, ...roster].map((name, index) => <img key={index} src={`${import.meta.env.BASE_URL}sprites/roster-${name}.gif`} alt="" loading="lazy" />)}
  </div></div>
}

function Inference({ preview }: { preview: Preview }) {
  const inference = preview.inference
  if (!inference) return <p className="muted">Stat-point inference was not enabled for this series.</p>
  const checkpoint = inference.checkpoints.at(-1)
  return <section className="card" aria-label="Stat-point inference">
    <div className="section-heading"><div><p className="eyebrow">Verified calculation · BO3</p><h2>Stat-point inference</h2></div><span className="pill">IVs fixed at 31</span></div>
    <p className="muted">Champions uses 0–32 native points per stat, at most 66 total. Ranges are compatible outer bounds, not a recovered complete spread. Calculated level-50 stats exclude battle modifiers.</p>
    {checkpoint && <><div className="metrics"><span>After game {checkpoint.game}</span><span>{checkpoint.eligible_damage_observations} eligible damage observations</span><span>{checkpoint.complete_local_constraints} certified constraints</span><span>{checkpoint.coverage} search</span></div>
      <div className="table-scroll"><table><thead><tr><th>Pokémon</th><th>Nature</th>{stats.map(stat => <th key={stat}>{labels[stat]}</th>)}</tr></thead><tbody>
        {checkpoint.pokemon.map(mon => <tr key={mon.pokemon_id}><th scope="row">{mon.species}<small>{mon.pokemon_id.split(':slot')[0]}</small></th><td>{mon.natures.join(' / ') || 'Unknown'}</td>{stats.map(stat => <td key={stat}>{range(mon.constrained_native_bounds[stat] || mon.declared_native_bounds[stat])}</td>)}</tr>)}
      </tbody></table></div>
      {checkpoint.pokemon.some(mon => Object.values(mon.range_reductions).some(change => change && change.reduction_percent > 0)) && <div className="reductions"><h3>Intervals narrowed from the initial sheet</h3><ul>{checkpoint.pokemon.flatMap(mon => stats.filter(stat => (mon.range_reductions[stat]?.reduction_percent ?? 0) > 0).map(stat => <li key={`${mon.pokemon_id}-${stat}`}><strong>{mon.species} · {labels[stat]}</strong>: {range(mon.range_reductions[stat]?.baseline)} → {range(mon.range_reductions[stat]?.current)} ({mon.range_reductions[stat]?.reduction_percent}% fewer integer possibilities){mon.bound_evidence?.[stat] && <small className="bound-evidence">{mon.bound_evidence[stat]}</small>}</li>))}</ul></div>}
      {checkpoint.pokemon.some(mon => mon.forms.length > 0) && <details><summary>Calculated level-50 attributes</summary><div className="table-scroll"><table><thead><tr><th>Pokémon / form</th>{stats.map(stat => <th key={stat}>{labels[stat]}</th>)}</tr></thead><tbody>{checkpoint.pokemon.flatMap(mon => mon.forms.map(form => <tr key={`${mon.pokemon_id}-${form.form}`}><th scope="row">{form.form}<small>{mon.pokemon_id.split(':slot')[0]}</small></th>{stats.map(stat => <td key={stat}>{range(form.unboosted_attributes[stat])}</td>)}</tr>))}</tbody></table></div></details>}
    </>}
    <details><summary>Logged damage used in the search ({inference.damage_citations.length})</summary><ol className="damage-list">{inference.damage_citations.map((hit, n) => <li key={n}>Game {hit.game}, {hit.turn ? `turn ${hit.turn}` : `event ${hit.event_index}`}: {hit.attacker_species} used {hit.move} into {hit.defender_species} ({hit.before.numerator}/{hit.before.denominator} → {hit.after.numerator}/{hit.after.denominator} HP).</li>)}</ol></details>
    {inference.limitations.length > 0 && <details><summary>Calculation limits</summary><ul>{inference.limitations.map((note, n) => <li key={n}>{note}</li>)}</ul></details>}
  </section>
}

const turnsOf = (games: GameResult[]) =>
  Object.fromEntries(games.map(entry => [entry.number, entry.replay.snapshots.map(snapshot => snapshot.turn)]))

function GameReview({ game, games, focus, onTurn }: {
  game: GameResult; games: GameResult[]; focus: TurnFocus | null; onTurn: (focus: TurnFocus) => void
}) {
  const turns = turnsOf(games)
  return <>{game.top_change && <TopChange change={game.top_change} game={game.number} turns={turns[game.number]} onTurn={onTurn}/>}
    <div className="review-grid"><ReplayViewer key={game.number} replay={game.replay} focus={focus?.game === game.number ? focus : null}/><section className="card answer-card"><p className="eyebrow">Game {game.number} · AI explanation</p>{game.warnings?.map((warning, n) => <p className="alert warning" role="note" key={n}>{warning}</p>)}<Answer text={game.answer} turns={turns} game={game.number} onTurn={onTurn}/><DamageEstimates checks={game.turn_checks}/></section></div></>
}

/** The open tab, kept in the address so the browser's Back button and a shared link work. */
function useExamplesTab(onChange: () => void): boolean {
  const read = () => window.location.hash === '#examples'
  const [open, setOpen] = useState(read)
  const changed = useRef(onChange)
  useEffect(() => { changed.current = onChange })
  useEffect(() => {
    const update = () => { setOpen(read()); changed.current() }
    window.addEventListener('hashchange', update)
    return () => window.removeEventListener('hashchange', update)
  }, [])
  return open
}

export default function App() {
  const demo = import.meta.env.MODE === 'demo' // the static site of `npm run build:demo`, which has no server
  const [goal, setGoal] = useState<Goal>('battle')
  const mode: Mode = goal === 'series' ? 'bo3' : 'bo1'
  const [provider, setProvider] = useState<Provider>('openai')
  const [orchestrator, setOrchestrator] = useState<Orchestrator>('adk')
  const [regulation, setRegulation] = useState('auto')
  const [depth, setDepth] = useState<'low' | 'medium'>('low')
  const [replay, setReplay] = useState('')
  const [importSource, setImportSource] = useState('')
  const [games, setGames] = useState(['', '', ''])
  const [teamsheet, setTeamsheet] = useState('')
  const [drafts, setDrafts] = useState(initialDrafts)
  const question = drafts[goal]
  const { found, problem } = usePlayers(mode === 'bo1' ? replay : games.find(game => game.trim()) || '')
  const [name, setName] = useState('')
  const player = found?.players.includes(name) ? name : '' // kept for the next replay, when the same player is in it
  const won = mode === 'bo1' && Boolean(player) && player === found?.winner
  const setQuestion = (text: string) => setDrafts(previous => ({ ...previous, [goal]: text }))
  const [imported, setImported] = useState<ImportResult | null>(null)
  const [importing, setImporting] = useState(false)
  const [jobId, setJobId] = useState(() => sessionStorage.getItem('pvgc_job_id') || '')
  const [status, setStatus] = useState<JobStatus | null>(null)
  const [preview, setPreview] = useState<Preview | null>(null)
  const [finished, setResult] = useState<FinalResult | null>(null)
  const [example, setExample] = useState<Example | null>(null)
  const [exampleError, setExampleError] = useState('')
  const [selectedGame, setSelectedGame] = useState(0)
  const [focus, setFocus] = useState<TurnFocus | null>(null)
  const examplesTab = useExamplesTab(() => { setSelectedGame(0); setFocus(null) }) || demo
  const result = examplesTab ? example?.result : finished
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')
  const pendingSubmission = useRef<{ fingerprint: string; key: string } | null>(null)

  useEffect(() => {
    if (!jobId) return
    let cancelled = false
    let timer: number
    let fetchedPreview = false
    let fetchedResult = false
    const poll = async () => {
      try {
        const next = await getStatus(jobId)
        if (cancelled) return
        setError('')
        setStatus(next)
        if (next.preview_ready && !fetchedPreview) {
          const verified = await getPreview(jobId)
          if (cancelled) return
          setPreview(verified)
          fetchedPreview = true
        }
        if (next.result_ready && !fetchedResult) {
          const final = await getResult(jobId)
          if (cancelled) return
          setResult(final)
          fetchedResult = true
        }
        if (next.state === 'failed' && next.error) setError(next.error)
        if (next.state === 'queued' || next.state === 'running') timer = window.setTimeout(poll, document.hidden ? 5000 : 1800)
      } catch (cause) { if (!cancelled) { setError(cause instanceof Error ? cause.message : 'Could not load the analysis.'); timer = window.setTimeout(poll, 5000) } }
    }
    void poll()
    return () => { cancelled = true; window.clearTimeout(timer) }
  }, [jobId])

  const runImport = async () => {
    setError(''); setImporting(true)
    try { const response = await importBo3(importSource); setImported(response); setGames([1, 2, 3].map(n => response.games.find(game => game.number === n)?.payload || '')); setTeamsheet(response.teamsheet) }
    catch (cause) { setError(cause instanceof Error ? cause.message : 'Import failed.') }
    finally { setImporting(false) }
  }
  const analyze = async () => {
    setError('')
    if (mode === 'bo3') {
      const count = games.filter(game => game.trim()).length
      if (!count || games.slice(0, count).some(game => !game.trim())) {
        setError('Supply BO3 games in order without empty gaps.'); return
      }
    }
    const body: AnalysisInput = { mode, provider, orchestrator, regulation, question, player,
      replay: mode === 'bo1' ? replay : '', games: mode === 'bo3' ? games.filter(game => game.trim()) : [],
      teamsheet: mode === 'bo3' ? teamsheet || null : null,
      inference: { enabled: true, perspective: 'public', hp_mode: 'percent' }, thinking_level: depth }
    const fingerprint = JSON.stringify(body)
    if (pendingSubmission.current?.fingerprint !== fingerprint) {
      pendingSubmission.current = { fingerprint, key: crypto.randomUUID() }
    }
    setSubmitting(true)
    try { const next = await submit(body, pendingSubmission.current.key); pendingSubmission.current = null; rememberAsked(next.id, body, imported?.games ?? []); setPreview(null); setResult(null); setSelectedGame(0); setFocus(null); setJobId(next.id); sessionStorage.setItem('pvgc_job_id', next.id); setStatus(next) }
    catch (cause) { setError(cause instanceof Error ? cause.message : 'Could not start the analysis.') }
    finally { setSubmitting(false) }
  }
  const reset = async () => {
    try {
      await resetConversation()
      sessionStorage.removeItem('pvgc_job_id'); forgetAsked()
      setJobId(''); setStatus(null); setPreview(null); setResult(null); setError('')
      pendingSubmission.current = null
      setReplay(''); setName(''); setGames(['', '', '']); setTeamsheet(''); setDrafts(initialDrafts); setImported(null)
    } catch (cause) { setError(cause instanceof Error ? cause.message : 'Could not reset the conversation.') }
  }
  const activePreview = (!examplesTab && preview) || (result?.mode === 'bo3' ? result.preview : null)
  const activeGame = result?.mode === 'bo3' ? result.games[selectedGame] : result?.game
  const showExample = (next: Example | null) => { setExample(next); setSelectedGame(0); setFocus(null) }
  const openExample = async (id: string) => {
    setExampleError('')
    try { showExample(await loadExample(id)) }
    catch (cause) { setExampleError(cause instanceof Error ? cause.message : 'Could not open the example.') }
  }
  const openTurn = (next: TurnFocus) => {
    if (result?.mode === 'bo3') setSelectedGame(result.games.findIndex(game => game.number === next.game))
    setFocus(next)
  }

  return <div className="page-shell"><AttackRails/><header className="site-header"><div className="brand"><Pokeball/><span>Professor<span className="brand-accent">VGC</span></span></div>
      {!demo && <nav className="tabs" aria-label="Main"><a href="#" aria-current={examplesTab ? undefined : 'page'}>Your replay</a><a href="#examples" aria-current={examplesTab ? 'page' : undefined}>Examples</a></nav>}</header>
    <main>{(demo || !examplesTab) && <><div className="intro"><div className="intro-copy">
      <h1>What should you change next game?</h1>
      <p>{demo ? 'Open a real battle below.' : 'Paste a Pokémon Showdown replay.'} See which decision to review first, whether a different lead could help, and what to try in the rematch.</p>
      <p className="facts">Pokémon Champions VGC · One battle or a best-of-three series</p>
    </div>
      <HeroBall/></div>
      <Roster/></>}
      {demo && <p className="demo-note" role="note" aria-label="About this demo"><strong>This is a demo with four recorded reviews.</strong> It cannot review your own replay: for that, <a href={`${repository}/blob/master/docs/getting-started.md`}>run ProfessorVGC on your computer</a>. The online version is not open yet.</p>}
      {examplesTab && <Examples heading={demo ? 'h2' : 'h1'} onChoose={id => void openExample(id)}/>}
      {!examplesTab && <section className="workspace" aria-label="Replay coach">
        <div className="workspace-heading"><h2>What do you want to work on?</h2></div>
        <div className="coach-goals" role="group" aria-label="Coaching focus">
          {goals.map(item => <button key={item.id} type="button" aria-pressed={goal === item.id}
            onClick={() => setGoal(item.id)}>
            <strong>{item.title}</strong>
            <span>{item.pitch}</span>
          </button>)}
        </div>
        <details className="settings"><summary>Settings</summary>
          <Segmented label="Explanation model" value={provider} onChange={setProvider} options={[{ value: 'openai', label: 'OpenAI' }, { value: 'gemini', label: 'Gemini' }]}/>
          <div className="settings-grid"><label>Orchestration<select value={orchestrator} onChange={event => setOrchestrator(event.target.value as Orchestrator)}><option value="adk">Google ADK</option><option value="langchain">LangChain</option><option value="native">Native</option></select></label><label>Regulation<input value={regulation} onChange={event => setRegulation(event.target.value)} placeholder="auto, mb, mc"/></label>{mode === 'bo3' && provider === 'gemini' && <Segmented label="Analysis depth" value={depth} onChange={setDepth} options={[{ value: 'low', label: 'Low' }, { value: 'medium', label: 'Medium' }]}/>}</div><button className="secondary-button" type="button" disabled={status?.state === 'running' || status?.state === 'queued'} onClick={() => void reset()}>Reset and delete my data</button></details>
        {mode === 'bo1' ? <label className="field-label">Paste your Pokémon Showdown replay link<textarea value={replay} onChange={event => setReplay(event.target.value)} rows={2} placeholder="https://replay.pokemonshowdown.com/…"/><span className="hint">You can also paste the battle log or replay JSON.</span></label> : <><label className="field-label">Import a BO3 room or replay links<textarea value={importSource} onChange={event => setImportSource(event.target.value)} rows={2} placeholder="Paste the BO3 room URL or up to three replay links"/></label><button className="secondary-button" type="button" onClick={() => void runImport()} disabled={importing || !importSource.trim()}>{importing ? 'Importing…' : 'Import BO3'}</button><p className="hint">Import reads public logs. It does not count as an analysis. A 2–0 series needs only two games.</p>{imported && <div className="import-receipt"><strong>{imported.games.length} game(s) imported</strong>{imported.games.map(game => <a key={game.number} href={game.url} target="_blank" rel="noreferrer">Game {game.number} replay ↗</a>)}{imported.warnings.map((warning, n) => <p key={n}>{warning}</p>)}</div>}
          <details className="game-inputs" open={!imported}><summary>Review or paste individual games</summary>{games.map((game, index) => <label className="field-label" key={index}>Game {index + 1}<textarea value={game} onChange={event => setGames(previous => previous.map((entry, n) => n === index ? event.target.value : entry))} rows={2} placeholder={`Game ${index + 1} replay URL, JSON or log`}/></label>)}</details>
          <details className="game-inputs"><summary>Teamsheet and stat-point inference</summary><p className="hint">IVs are fixed at 31. Hidden stat points remain unknown unless battle evidence narrows them.</p><label className="field-label">Teamsheet JSON (optional)<textarea value={teamsheet} onChange={event => setTeamsheet(event.target.value)} rows={4}/></label></details></>}
        {found && found.players.length === 2 && <div className="player-choice">
          <Segmented label="Which player are you?" value={player} onChange={setName} options={[
            ...found.players.map(entry => ({ value: entry, label: mode === 'bo1' && entry === found.winner ? `${entry} (won)` : entry })),
            { value: '', label: 'Neither' }]}/>
          <p className="hint">{player ? `The advice will be for ${player}, unless your question names the other player.` : 'The advice will be for the player who lost.'}</p>
        </div>}
        {problem && <p className="hint" role="status">{problem}</p>}
        <label className="field-label" htmlFor="coach-question">What would you like to know?</label>
        <p className="hint" id="question-help">Pick a question or write your own in English. Leave it blank for a general review.
        </p>
        <div className="question-options" role="group" aria-label="Suggested questions">
          {questions[goal].filter(text => !won || !/\b(?:lose|loss)\b/.test(text)).map(text => <button key={text} type="button"
            aria-pressed={question === text} onClick={() => setQuestion(text)}>{text}</button>)}
        </div>
        <div className="field-label question-editor">
          <textarea id="coach-question" rows={2} aria-describedby="question-help" value={question}
            onChange={event => setQuestion(event.target.value)} placeholder="Ask about your replay…"/>
        </div>
        <AnalysisCost mode={mode} provider={provider} jobId={jobId}/>
        <button className="primary-button" type="button" onClick={() => void analyze()} disabled={submitting || status?.state === 'running' || status?.state === 'queued' || (mode === 'bo1' ? !replay.trim() : !games.some(Boolean))}>{submitting ? 'Starting…' : `Analyze ${mode === 'bo1' ? 'one game' : 'the series'}`}</button>
        {submitting && <SlowStart/>}
      </section>}
      {(examplesTab ? exampleError : error) && <div className="alert error" role="alert">{examplesTab ? exampleError : error}</div>}
      {status && (!examplesTab || status.state === 'queued' || status.state === 'running') && <section className="card status-card" aria-live="polite"><div className="status-icon"><Pokeball size={24}/></div><div><p className="eyebrow">{status.state === 'complete' ? 'Complete' : status.state === 'failed' ? 'Analysis stopped' : 'Analysis in progress'}</p><strong>{status.detail}</strong>{status.state === 'running' && <div className="progress-line"/>}</div></section>}
      {examplesTab && example && <ExampleNote example={example} onClose={() => showExample(null)}/>}
      {activePreview && <><section className="card"><div className="section-heading"><div><p className="eyebrow">Verified series evidence</p><h2>Series score</h2></div><span className="pill">{activePreview.evidence.complete ? 'Complete series' : 'Incomplete series'}</span></div><div className="score-row">{Object.entries(activePreview.evidence.score).map(([player, score]) => <div key={player}><strong>{score}</strong><span>{player}</span></div>)}</div>{activePreview.evidence.limitations.map((note, n) => <p className="muted" key={n}>{note}</p>)}</section><Inference preview={activePreview}/></>}
      {result && <>{result.mode === 'bo3' && <><section className="card answer-card"><p className="eyebrow">Series explanation</p><Answer text={result.answer} turns={turnsOf(result.games)} onTurn={openTurn}/></section><div className="game-tabs" role="tablist" aria-label="Review game">{result.games.map((game, index) => <button type="button" role="tab" aria-selected={selectedGame === index} className={selectedGame === index ? 'active' : ''} key={game.number} onClick={() => { setSelectedGame(index); setFocus(null) }}>Game {game.number}</button>)}</div></>}{activeGame && <GameReview game={activeGame} games={result.mode === 'bo3' ? result.games : [activeGame]} focus={focus} onTurn={openTurn}/>}</>}
      {finished && !examplesTab && <Feedback key={jobId} jobId={jobId} result={finished}/>}
    </main><footer>ProfessorVGC · Unofficial fan tool · Not affiliated with Nintendo, Game Freak or The Pokémon Company.{demo ? <p>This demo stores nothing about you. Pokémon images load from Pokémon Showdown and fonts from Google Fonts.</p> : <Privacy/>}</footer></div>
}
