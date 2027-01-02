import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, beforeEach, expect, test, vi } from 'vitest'
import * as api from '../src/api'
import App from '../src/App'
import { examples } from '../src/examples'

vi.mock('../src/api')

const replay = {
  player_names: { p1: 'Player A', p2: 'Player B' }, team: { p1: ['Toxicroak'], p2: ['Hippowdon'] }, winner_player: 'p1',
  snapshots: [0, 1].map(turn => ({ turn, active: { p1: ['Toxicroak'], p2: ['Hippowdon'] }, pokemon: {}, log: [], conditions: [] })),
}
const saved = { recorded: '2027-01-02', question: 'Why did I lose?', player: 'Player B', result: { schema_version: 1, mode: 'bo1', answer: '',
  game: { number: 1, answer: 'Turn 1 decided it.', battle_result: '', regulation: null, replay, verdicts: [], turn_checks: [], protect_reads: [] } } }
const fetched = vi.fn()

beforeEach(() => {
  sessionStorage.clear()
  Element.prototype.scrollIntoView = (() => Promise.resolve()) as never // as current browsers do
  fetched.mockResolvedValue({ ok: true, json: () => Promise.resolve(saved) })
  vi.stubGlobal('fetch', fetched)
})
afterEach(() => { cleanup(); vi.unstubAllGlobals(); vi.unstubAllEnvs(); vi.resetAllMocks() })

const choose = () => fireEvent.click(within(screen.getByRole('region', { name: 'Ready-made examples' })).getByRole('button', { name: new RegExp(examples[0].question.replace('?', '\\?')) }))

test('an example opens its recorded result without starting an analysis', async () => {
  render(<App/>)
  choose()
  expect(await screen.findByLabelText('Battle replay')).toBeTruthy()
  const note = screen.getByRole('region', { name: 'About this example' })
  expect(note.textContent).toContain('Player B asked “Why did I lose?”')
  expect(note.textContent).toContain('recorded on 2 January 2027')
  expect(fetched).toHaveBeenCalledWith(`/examples/${examples[0].id}.json`)
  expect(api.submit).not.toHaveBeenCalled()
  fireEvent.click(within(note).getByRole('button', { name: 'Close example' }))
  expect(screen.queryByLabelText('Battle replay')).toBeNull()
})

test('another example can be opened after the first', async () => {
  render(<App/>)
  choose()
  await screen.findByLabelText('Battle replay')
  fetched.mockResolvedValue({ ok: true, json: () => Promise.resolve({ ...saved, question: 'Was my lead good?' }) })
  fireEvent.click(screen.getByRole('button', { name: /Was my lead good\?.*opening/ }))
  expect(await screen.findByRole('heading', { name: 'Player B asked “Was my lead good?”' })).toBeTruthy()
})

test('an example that cannot be loaded says so', async () => {
  fetched.mockResolvedValue({ ok: false, json: () => Promise.resolve({}) })
  render(<App/>)
  choose()
  expect((await screen.findByRole('alert')).textContent).toContain('Could not open the example')
})

test('submitting a replay closes the example', async () => {
  vi.mocked(api.getPlayers).mockResolvedValue({ players: [], winner: null })
  vi.mocked(api.submit).mockResolvedValue({ schema_version: 1, id: 'job', state: 'queued', stage: 'queued', detail: 'Waiting', revision: 1, preview_ready: false, result_ready: false, error: null })
  vi.mocked(api.getStatus).mockReturnValue(new Promise(() => {}))
  render(<App/>)
  choose()
  await screen.findByLabelText('Battle replay')
  fireEvent.change(screen.getByPlaceholderText(/replay\.pokemonshowdown/), { target: { value: 'https://replay.pokemonshowdown.com/x-1' } })
  fireEvent.click(screen.getByRole('button', { name: 'Analyze one game' }))
  await waitFor(() => expect(screen.queryByLabelText('Battle replay')).toBeNull())
})

test('the demo site has the examples and no form that needs a server', async () => {
  vi.stubEnv('MODE', 'demo')
  render(<App/>)
  expect(screen.queryByRole('button', { name: /Analyze/ })).toBeNull()
  expect(screen.queryByText('Privacy')).toBeNull()
  expect(screen.queryByText(/Paste a Pokémon Showdown replay/)).toBeNull()
  choose()
  expect(await screen.findByLabelText('Battle replay')).toBeTruthy()
})
