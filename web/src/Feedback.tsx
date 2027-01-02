import { useRef, useState } from 'react'
import { Segmented } from './Segmented'
import { modelNames } from './types'
import type { AnalysisInput } from './api'
import type { FinalResult, ImportedGame, Provider } from './types'

/** What the visitor asked, kept in this browser tab so a reload does not lose it. */
type Asked = { id: string; question: string; player: string; provider: Provider; links: string[] }
const storageKey = 'pvgc_asked'
const answerLimit = 3000

/** Keeps links only: a pasted log is long and the tester did not choose to share it. */
export function rememberAsked(id: string, { question, player, provider, replay, games }: AnalysisInput, imported: ImportedGame[]) {
  const links = [replay, ...games].map(text => imported.find(game => game.payload === text)?.url ?? text.trim())
    .filter(text => /^https?:\/\/\S+$/.test(text))
  const asked: Asked = { id, question, player, provider, links }
  sessionStorage.setItem(storageKey, JSON.stringify(asked))
}
export const forgetAsked = () => sessionStorage.removeItem(storageKey)

function readAsked(id: string): Asked | null {
  const asked = JSON.parse(sessionStorage.getItem(storageKey) ?? 'null') as Asked | null
  return asked?.id === id ? asked : null
}

const oneLine = (text: string) => text.replace(/\s+/g, ' ').trim()

/** The answer that was rated, short enough for one chat message. A series is its own explanation, not each game's review. */
function answerText(result: FinalResult): string {
  const change = result.mode === 'bo1' ? result.game.top_change : null
  const text = result.mode === 'bo1' ? result.game.answer : result.answer
  const first = change ? `Review this first${change.turn ? ` (turn ${change.turn})` : ''}: ${change.text}\n\n` : ''
  return first + (text.length > answerLimit ? `${text.slice(0, answerLimit)}\n[Cut here: the whole answer has ${text.length} characters]` : text)
}

function feedbackText(useful: string, comment: string, asked: Asked | null, result: FinalResult): string {
  const lines = ['ProfessorVGC feedback', `Useful: ${useful}/5`]
  if (oneLine(comment)) lines.push(`Comment: ${oneLine(comment)}`)
  if (asked) {
    lines.push(`Question: ${oneLine(asked.question) || 'none, a general review'}`)
    if (asked.player) lines.push(`Player: ${asked.player}`)
    lines.push(`Model: ${modelNames[asked.provider]}`)
    if (asked.links.length) lines.push(`Replay: ${asked.links.join(' ')}`)
  }
  return `${lines.join('\n')}\n\n${answerText(result)}`
}

/** A score and an optional comment, copied as text for the person who invited the tester. Nothing is sent. */
export function Feedback({ jobId, result }: { jobId: string; result: FinalResult }) {
  const [useful, setUseful] = useState('')
  const [comment, setComment] = useState('')
  const [status, setStatus] = useState('')
  const [open, setOpen] = useState(false)
  const shown = useRef<HTMLTextAreaElement>(null)
  const text = feedbackText(useful || '-', comment, readAsked(jobId), result)
  const copy = async () => {
    try {
      await navigator.clipboard.writeText(text)
      setStatus('Copied. Now paste it in a message to the person who invited you.')
    } catch {
      setOpen(true)
      setStatus('Select the text below and copy it.')
      window.setTimeout(() => shown.current?.select())
    }
  }
  return <section className="card feedback" aria-label="Feedback on this answer">
    <h2>Did this answer help you?</h2>
    <Segmented label="1 = useless, 5 = very useful" value={useful} onChange={value => { setUseful(value); setStatus('') }}
      options={['1', '2', '3', '4', '5'].map(value => ({ value, label: value }))}/>
    <label className="field-label">Is anything wrong, impossible or badly explained? (optional)
      <textarea rows={2} maxLength={1000} value={comment} onChange={event => { setComment(event.target.value); setStatus('') }}
        placeholder="For example: turn 3, that move would have failed"/></label>
    <p className="hint">The copied text has your score, your question, the answer (only the start of a long one) and the replay link if you pasted one. It can show player names. This page does not send it.</p>
    <button type="button" className="secondary-button" disabled={!useful} onClick={() => void copy()}>Copy my feedback</button>
    <p className="hint" role="status">{status}</p>
    <details open={open} onToggle={event => setOpen(event.currentTarget.open)}><summary>See the text</summary>
      <label className="field-label">Text to send<textarea ref={shown} readOnly rows={10} value={text}/></label></details>
  </section>
}
