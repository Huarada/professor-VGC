import { act, cleanup, fireEvent, render, screen, within } from '@testing-library/react'
import { afterEach, beforeEach, expect, test, vi } from 'vitest'
import * as api from '../src/api'
import App from '../src/App'
import type { BattleReplay, FinalResult, GameResult, ImportResult, JobStatus } from '../src/types'

vi.mock('../src/api')

const replay: BattleReplay = { player_names: { p1: 'Ana', p2: 'Bob' }, team: { p1: [], p2: [] }, winner_player: 'p2', snapshots: [] }
const game = (number: number, answer: string): GameResult => ({
  number, answer, battle_result: '', regulation: null, replay, verdicts: [], turn_checks: [], protect_reads: [],
})
const done: JobStatus = { schema_version: 1, id: 'job', state: 'complete', stage: 'complete', detail: 'Done', revision: 1,
  preview_ready: false, result_ready: true, error: null }
const bo1: FinalResult = { schema_version: 1, mode: 'bo1', answer: 'Protect on turn 2.', game: {
  ...game(1, 'Protect on turn 2.'), top_change: { turn: 2, text: 'Use Protect.', reason: 'It took the hit.', effect: '' } } }
const bo3: FinalResult = { schema_version: 1, mode: 'bo3', answer: 'The leads changed.',
  preview: { schema_version: 1, mode: 'bo3', inference: null, evidence: { players: [], score: {}, complete: true, limitations: [] } },
  games: [game(1, 'First game.'), game(2, 'Second game.')] }
const link = 'https://replay.pokemonshowdown.com/test-1'
const copied = vi.fn()

beforeEach(() => {
  sessionStorage.clear()
  copied.mockResolvedValue(undefined)
  vi.stubGlobal('navigator', { clipboard: { writeText: copied } })
  vi.mocked(api.submit).mockResolvedValue(done)
  vi.mocked(api.getStatus).mockResolvedValue(done)
  vi.mocked(api.getPlayers).mockResolvedValue({ players: [], winner: null })
})
afterEach(() => { cleanup(); vi.resetAllMocks(); vi.unstubAllGlobals() })

const card = async () => within(await screen.findByLabelText('Feedback on this answer'))
const click = (name: string | RegExp) => act(async () => { fireEvent.click(screen.getByRole('button', { name })) })

async function analyze(pasted: string, question: string) {
  vi.mocked(api.getResult).mockResolvedValue(bo1)
  render(<App/>)
  fireEvent.change(screen.getByLabelText(/Paste your Pokémon Showdown replay link/), { target: { value: pasted } })
  fireEvent.change(screen.getByLabelText('What would you like to know?'), { target: { value: question } })
  await click('Analyze one game')
}

test('a score and a comment are copied with the question, the replay and the answer', async () => {
  await analyze(link, 'Was my lead good?')
  const form = await card()
  const button = form.getByRole('button', { name: 'Copy my feedback' }) as HTMLButtonElement
  expect(button.disabled).toBe(true)
  fireEvent.click(form.getByRole('button', { name: '4' }))
  fireEvent.change(form.getByLabelText(/Is anything wrong/), { target: { value: 'Turn 2:\nit was asleep' } })
  await click('Copy my feedback')
  expect(copied).toHaveBeenCalledWith(['ProfessorVGC feedback', 'Useful: 4/5', 'Comment: Turn 2: it was asleep', 'Question: Was my lead good?',
    'Model: OpenAI', `Replay: ${link}`, '', 'Review this first (turn 2): Use Protect.', '', 'Protect on turn 2.'].join('\n'))
  expect(form.getByRole('status').textContent).toMatch(/^Copied\./)
  fireEvent.click(form.getByRole('button', { name: '2' }))
  expect(form.getByRole('status').textContent).toBe('')
})

test('the feedback keeps the question that was asked, also after a reload', async () => {
  await analyze(link, 'Was my lead good?')
  await card()
  cleanup()
  render(<App/>)
  const form = await card()
  fireEvent.change(screen.getByLabelText('What would you like to know?'), { target: { value: 'Another question' } })
  fireEvent.click(form.getByRole('button', { name: '5' }))
  await click('Copy my feedback')
  expect(copied.mock.calls[0][0]).toContain('Question: Was my lead good?')
  expect(copied.mock.calls[0][0]).toContain(link)
})

test('a long answer is cut so the text fits one message', async () => {
  vi.mocked(api.getResult).mockResolvedValue({ ...bo3, answer: 'a'.repeat(9000) })
  sessionStorage.setItem('pvgc_job_id', 'job')
  render(<App/>)
  const text = ((await card()).getByLabelText('Text to send') as HTMLTextAreaElement).value
  expect(text.length).toBeLessThan(3200)
  expect(text).toMatch(/a{3000}\n\[Cut here: the whole answer has 9000 characters\]$/)
})

test('a pasted log is not copied', async () => {
  await analyze('|player|p1|Ana', '')
  const form = await card()
  fireEvent.click(form.getByRole('button', { name: '3' }))
  await click('Copy my feedback')
  expect(copied.mock.calls[0][0]).toContain('Question: none, a general review')
  expect(copied.mock.calls[0][0]).not.toMatch(/Replay:|\|player\|/)
})

test('a series is rated once, by its own explanation, with the links of an import', async () => {
  vi.mocked(api.getResult).mockResolvedValue(bo3)
  const games = [1, 2].map(number => ({ number, payload: `log ${number}`, url: `${link}${number}`, acquisition: 'public' }))
  vi.mocked(api.importBo3).mockResolvedValue({ schema_version: 1, series_id: null, games, missing_games: [], warnings: [], teamsheet: '' } as ImportResult)
  render(<App/>)
  await click(/Compare a series/)
  fireEvent.change(screen.getByLabelText('Import a BO3 room or replay links'), { target: { value: 'room' } })
  await click('Import BO3')
  await click('Analyze the series')
  const form = await card()
  fireEvent.click(form.getByRole('button', { name: '1' }))
  await click('Copy my feedback')
  const text = copied.mock.calls[0][0]
  expect(text).toContain(`Replay: ${link}1 ${link}2`)
  expect(text).toMatch(/\n\nThe leads changed\.$/)
})

test('when the browser refuses to copy, the text is shown to copy by hand', async () => {
  copied.mockRejectedValue(new Error('denied'))
  await analyze(link, '')
  const form = await card()
  fireEvent.click(form.getByRole('button', { name: '3' }))
  await click('Copy my feedback')
  expect(form.getByRole('status').textContent).toBe('Select the text below and copy it.')
  const text = form.getByLabelText('Text to send') as HTMLTextAreaElement
  expect(text.value).toContain('Useful: 3/5')
  expect(text.closest('details')?.open).toBe(true)
})
