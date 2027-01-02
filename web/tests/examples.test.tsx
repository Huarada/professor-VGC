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
  window.location.hash = ''
  Element.prototype.scrollIntoView = (() => Promise.resolve()) as never // as current browsers do
  fetched.mockResolvedValue({ ok: true, json: () => Promise.resolve(saved) })
  vi.stubGlobal('fetch', fetched)
})
afterEach(() => { cleanup(); vi.unstubAllGlobals(); vi.unstubAllEnvs(); vi.resetAllMocks() })

const choose = () => fireEvent.click(within(screen.getByRole('region', { name: 'Ready-made examples' })).getByRole('button', { name: new RegExp(examples[0].question.replace('?', '\\?')) }))
const goTo = async (tab: string) => {
  fireEvent.click(screen.getByRole('link', { name: tab }))
  await waitFor(() => expect(screen.getByRole('link', { name: tab }).getAttribute('aria-current')).toBe('page'))
}
const openExamples = async () => { render(<App/>); await goTo('Examples') }

test('the examples have their own tab, and the first one has only the form', async () => {
  render(<App/>)
  expect(screen.queryByRole('region', { name: 'Ready-made examples' })).toBeNull()
  expect(screen.getByRole('button', { name: 'Analyze one game' })).toBeTruthy()
  await goTo('Examples')
  expect(screen.getByRole('region', { name: 'Ready-made examples' })).toBeTruthy()
  expect(screen.queryByRole('button', { name: 'Analyze one game' })).toBeNull()
})

test('a link to the examples opens that tab', () => {
  window.location.hash = '#examples'
  render(<App/>)
  expect(screen.getByRole('region', { name: 'Ready-made examples' })).toBeTruthy()
})

test('an example opens its recorded result without starting an analysis', async () => {
  await openExamples()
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
  await openExamples()
  choose()
  await screen.findByLabelText('Battle replay')
  fetched.mockResolvedValue({ ok: true, json: () => Promise.resolve({ ...saved, question: 'Was my lead good?' }) })
  fireEvent.click(screen.getByRole('button', { name: /Was my lead good\?.*opening/ }))
  expect(await screen.findByRole('heading', { name: 'Player B asked “Was my lead good?”' })).toBeTruthy()
})

test('an example that cannot be loaded says so', async () => {
  fetched.mockResolvedValue({ ok: false, json: () => Promise.resolve({}) })
  await openExamples()
  choose()
  expect((await screen.findByRole('alert')).textContent).toContain('Could not open the example')
})

test('a typed replay and its own result stay apart from the example', async () => {
  sessionStorage.setItem('pvgc_job_id', 'job')
  vi.mocked(api.getPlayers).mockResolvedValue({ players: [], winner: null })
  vi.mocked(api.getStatus).mockResolvedValue({ schema_version: 1, id: 'job', state: 'complete', stage: 'complete', detail: 'Done', revision: 1, preview_ready: false, result_ready: true, error: null })
  const own = { ...saved.result, game: { ...saved.result.game, answer: 'My own review.' } }
  vi.mocked(api.getResult).mockResolvedValue(own as never)
  render(<App/>)
  await screen.findByText('My own review.')
  fireEvent.change(screen.getByPlaceholderText(/replay\.pokemonshowdown/), { target: { value: 'my log' } })
  await goTo('Examples')
  expect(screen.queryByText('My own review.')).toBeNull()
  choose()
  await screen.findByText(/decided it/)
  expect(screen.queryByLabelText('Feedback on this answer')).toBeNull()
  await goTo('Your replay')
  expect(screen.getByText('My own review.')).toBeTruthy()
  expect(screen.queryByText(/decided it/)).toBeNull()
  expect(screen.getByDisplayValue('my log')).toBeTruthy()
})

test('the demo site has the examples and no form that needs a server', async () => {
  vi.stubEnv('MODE', 'demo')
  render(<App/>)
  expect(screen.queryByRole('button', { name: /Analyze/ })).toBeNull()
  expect(screen.queryByText('Privacy')).toBeNull()
  expect(screen.queryByText(/Paste a Pokémon Showdown replay/)).toBeNull()
  expect(screen.queryByRole('navigation')).toBeNull()
  const note = screen.getByRole('note', { name: 'About this demo' })
  expect(note.textContent).toContain('cannot review your own replay')
  expect(within(note).getByRole('link').getAttribute('href')).toContain('docs/getting-started.md')
  expect(note.compareDocumentPosition(screen.getByRole('region', { name: 'Ready-made examples' })) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy()
  choose()
  expect(await screen.findByLabelText('Battle replay')).toBeTruthy()
})
