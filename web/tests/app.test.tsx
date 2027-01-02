import { act, cleanup, fireEvent, render, screen, within } from '@testing-library/react'
import { afterEach, beforeEach, expect, test, vi } from 'vitest'
import * as api from '../src/api'
import App from '../src/App'
import type { BattleReplay, FinalResult, GameResult, JobStatus } from '../src/types'

vi.mock('../src/api')

const mon = (species: string, hp: number) => ({ species, forme: '', hp_percent: hp, fainted: hp === 0, status: '', boosts: {} })
const frame = (turn: number, hp: number, log: string[]) => ({
  turn, active: { p1: ['Toxicroak'], p2: ['Hippowdon'] },
  pokemon: { p1: { Toxicroak: mon('Toxicroak', hp) }, p2: { Hippowdon: mon('Hippowdon', 80) } }, log, conditions: [],
})
const replay: BattleReplay = {
  player_names: { p1: 'Ana', p2: 'Bob' }, team: { p1: ['Toxicroak'], p2: ['Hippowdon'] }, winner_player: 'p2',
  snapshots: [frame(0, 100, []), frame(1, 45, ['p2 Hippowdon used Crunch — Toxicroak 45%']),
    frame(2, 0, ['p2 Hippowdon used High Horsepower — Toxicroak fainted'])],
}
const game = (number: number, answer: string): GameResult => ({
  number, answer, battle_result: '', regulation: null, replay, verdicts: [], turn_checks: [], protect_reads: [],
})
const status = (state: JobStatus['state']): JobStatus => ({
  schema_version: 1, id: 'job', state, stage: state, detail: state, revision: 1, preview_ready: false,
  result_ready: state === 'complete', error: null,
})
const bo1: FinalResult = { schema_version: 1, mode: 'bo1', answer: '', game: game(1, 'On turn 2, Protect would have blocked it.') }
const bo3: FinalResult = {
  schema_version: 1, mode: 'bo3', answer: 'The series turned on turn 2 of game 2.',
  preview: { schema_version: 1, mode: 'bo3', inference: null, evidence: { players: [], score: {}, complete: true, limitations: [] } },
  games: [game(1, 'First game.'), game(2, 'Second game.')],
}
const scrolled = vi.fn()

beforeEach(() => {
  sessionStorage.clear()
  Element.prototype.scrollIntoView = function (this: Element) { scrolled(this) }
})
afterEach(() => { cleanup(); vi.resetAllMocks() })

async function open(result: FinalResult) {
  sessionStorage.setItem('pvgc_job_id', 'job')
  vi.mocked(api.getStatus).mockResolvedValue(status('complete'))
  vi.mocked(api.getResult).mockResolvedValue(result)
  render(<App/>)
  return within(await screen.findByLabelText('Battle replay'))
}

test('a turn in the review opens the board from before that turn', async () => {
  const viewer = await open(bo1)
  fireEvent.click(screen.getByRole('button', { name: 'turn 2' }))
  expect(viewer.getByRole('heading').textContent).toBe('Before turn 2')
  expect(viewer.getByText('45%')).toBeTruthy()
  expect(viewer.queryByText(/used Crunch|used High Horsepower/)).toBeNull()
  expect(scrolled).toHaveBeenCalledWith(screen.getByLabelText('Battle replay'))

  fireEvent.click(viewer.getByRole('button', { name: 'Show what happened' }))
  expect(viewer.getByRole('heading').textContent).toBe('Turn 2')
  expect(viewer.getByText(/used High Horsepower —/)).toBeTruthy()
})

test('the player can go back to the sentence they came from', async () => {
  const viewer = await open(bo1)
  expect(viewer.queryByRole('button', { name: 'Back to the text' })).toBeNull()
  const link = screen.getByRole('button', { name: 'turn 2' })
  fireEvent.click(link)
  fireEvent.click(viewer.getByRole('button', { name: 'Back to the text' }))
  expect(scrolled).toHaveBeenLastCalledWith(link)
  expect(document.activeElement).toBe(link)
})

test('the same turn can be opened again after moving the timeline', async () => {
  const viewer = await open(bo1)
  const link = screen.getByRole('button', { name: 'turn 2' })
  fireEvent.click(link)
  fireEvent.click(viewer.getByRole('button', { name: 'Previous turn' }))
  expect(viewer.getByRole('heading').textContent).toBe('Turn 1')
  fireEvent.click(link)
  expect(viewer.getByRole('heading').textContent).toBe('Before turn 2')
})

test('the next-turn button plays the turn shown from before', async () => {
  const viewer = await open(bo1)
  fireEvent.click(screen.getByRole('button', { name: 'turn 2' }))
  fireEvent.click(viewer.getByRole('button', { name: 'Next turn' }))
  expect(viewer.getByRole('heading').textContent).toBe('Turn 2')
})

test('a turn in the series text opens its game; choosing a game by hand starts at the leads', async () => {
  await open(bo3)
  fireEvent.click(screen.getByRole('button', { name: 'turn 2' }))
  expect(screen.getByRole('tab', { name: 'Game 2' }).getAttribute('aria-selected')).toBe('true')
  expect(screen.getByText('Second game.')).toBeTruthy()
  const title = () => within(screen.getByLabelText('Battle replay')).getByRole('heading').textContent
  expect(title()).toBe('Before turn 2')
  fireEvent.click(screen.getByRole('tab', { name: 'Game 1' }))
  expect(title()).toBe('Opening leads')
  fireEvent.click(screen.getByRole('tab', { name: 'Game 2' }))
  expect(title()).toBe('Opening leads')
})

test('the analyze button reacts at once and is free again after an error', async () => {
  let fail = (_: Error) => {}
  vi.mocked(api.submit).mockReturnValue(new Promise((_, reject) => { fail = reject }))
  render(<App/>)
  fireEvent.change(screen.getByPlaceholderText('https://replay.pokemonshowdown.com/…'), { target: { value: 'log' } })
  fireEvent.click(screen.getByRole('button', { name: 'Analyze one game' }))
  const button = screen.getByRole('button', { name: 'Starting…' }) as HTMLButtonElement
  expect(button.disabled).toBe(true)
  await act(async () => fail(new Error('Daily limit reached')))
  expect(screen.getByRole('alert').textContent).toBe('Daily limit reached')
  expect((screen.getByRole('button', { name: 'Analyze one game' }) as HTMLButtonElement).disabled).toBe(false)
})

const link = 'https://replay.pokemonshowdown.com/gen9championsvgc2026regmc-1'
const paste = (value: string) => fireEvent.change(screen.getByPlaceholderText('https://replay.pokemonshowdown.com/…'), { target: { value } })
const pressed = (name: string) => screen.getByRole('button', { name }).getAttribute('aria-pressed')
const sent = () => vi.mocked(api.submit).mock.calls.at(-1)![0].player

test('the player says who they are, and the analysis gets that name', async () => {
  vi.mocked(api.getPlayers).mockResolvedValue({ players: ['Ana', 'Bob'], winner: 'Bob' })
  vi.mocked(api.submit).mockRejectedValue(new Error('stop'))
  render(<App/>)
  expect(screen.queryByText('Which player are you?')).toBeNull()
  paste(link)
  expect(await screen.findByText('Which player are you?')).toBeTruthy()
  expect(pressed('Neither')).toBe('true')

  fireEvent.click(screen.getByRole('button', { name: 'Analyze one game' }))
  await screen.findByText('stop')
  expect(sent()).toBe('')

  fireEvent.click(screen.getByRole('button', { name: 'Bob (won)' }))
  fireEvent.click(screen.getByRole('button', { name: 'Analyze one game' }))
  await screen.findByRole('button', { name: 'Analyze one game' })
  expect(sent()).toBe('Bob')
})

test('the choice is kept for the next replay only when that player is in it', async () => {
  vi.mocked(api.getPlayers).mockResolvedValueOnce({ players: ['Ana', 'Bob'], winner: 'Bob' })
  vi.mocked(api.submit).mockRejectedValue(new Error('stop'))
  render(<App/>)
  paste(link)
  fireEvent.click(await screen.findByRole('button', { name: 'Bob (won)' }))

  vi.mocked(api.getPlayers).mockResolvedValueOnce({ players: ['Carol', 'Dan'], winner: 'Dan' })
  paste(`${link}2`)
  expect(screen.queryByText('Which player are you?')).toBeNull()
  await screen.findByRole('button', { name: 'Carol' })
  expect(pressed('Neither')).toBe('true')
  fireEvent.click(screen.getByRole('button', { name: 'Analyze one game' }))
  await screen.findByText('stop')
  expect(sent()).toBe('')

  vi.mocked(api.getPlayers).mockResolvedValueOnce({ players: ['Bob', 'Eve'], winner: 'Eve' })
  paste(`${link}3`)
  await screen.findByRole('button', { name: 'Eve (won)' })
  expect(pressed('Bob')).toBe('true')
})

test('the winner is not offered questions about losing', async () => {
  vi.mocked(api.getPlayers).mockResolvedValue({ players: ['Ana', 'Bob'], winner: 'Bob' })
  render(<App/>)
  paste(link)
  await screen.findByText('Which player are you?')
  expect(screen.getByRole('button', { name: 'Why did I lose?' })).toBeTruthy()
  fireEvent.click(screen.getByRole('button', { name: 'Bob (won)' }))
  expect(screen.queryByRole('button', { name: 'Why did I lose?' })).toBeNull()
  fireEvent.click(screen.getByRole('button', { name: 'Ana' }))
  expect(screen.getByRole('button', { name: 'Why did I lose?' })).toBeTruthy()
})

test('a replay that cannot be read says so, and the analysis stays available', async () => {
  vi.mocked(api.getPlayers).mockRejectedValue(new Error('Could not fetch the replay.'))
  render(<App/>)
  paste(link)
  expect(await screen.findByText('Could not fetch the replay.')).toBeTruthy()
  expect((screen.getByRole('button', { name: 'Analyze one game' }) as HTMLButtonElement).disabled).toBe(false)
})

test('half-typed text is not looked up', async () => {
  render(<App/>)
  paste('https://repl')
  paste('my replay')
  await act(() => new Promise(done => setTimeout(done, 700)))
  expect(api.getPlayers).not.toHaveBeenCalled()
})

test('a series asks once, from its first game', async () => {
  vi.mocked(api.getPlayers).mockResolvedValue({ players: ['Ana', 'Bob'], winner: 'Bob' })
  vi.mocked(api.submit).mockRejectedValue(new Error('stop'))
  render(<App/>)
  fireEvent.click(screen.getByRole('button', { name: /Compare a series/ }))
  fireEvent.change(screen.getByPlaceholderText('Game 1 replay URL, JSON or log'), { target: { value: link } })
  fireEvent.click(await screen.findByRole('button', { name: 'Bob' })) // one game's winner did not win the series
  fireEvent.click(screen.getByRole('button', { name: 'Analyze the series' }))
  await screen.findByText('stop')
  expect(sent()).toBe('Bob')
})

test('the change to review comes before the replay and the full answer', async () => {
  const change = { turn: 2, text: 'Toxicroak could have used Protect.', reason: 'It fainted.', effect: '' }
  const viewer = await open({ ...bo1, game: { ...bo1.game, top_change: change } })
  const card = screen.getByRole('region', { name: 'Decision to review, turn 2' })
  expect(card.compareDocumentPosition(screen.getByLabelText('Battle replay')) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy()
  fireEvent.click(within(card).getByRole('button', { name: 'Check turn 2 in the replay' }))
  expect(viewer.getByRole('heading').textContent).toBe('Before turn 2')
})

test('a result without a change to review shows no card', async () => {
  await open({ ...bo1, game: { ...bo1.game, top_change: null } })
  expect(screen.queryByText('Review this first')).toBeNull()
})

test('the page opens on OpenAI and sends it', async () => {
  vi.mocked(api.submit).mockRejectedValue(new Error('stop'))
  render(<App/>)
  expect(screen.getByRole('button', { name: 'OpenAI' }).getAttribute('aria-pressed')).toBe('true')
  fireEvent.change(screen.getByLabelText(/Paste your Pokémon Showdown replay link/), { target: { value: 'a log' } })
  await act(async () => { fireEvent.click(screen.getByRole('button', { name: 'Analyze one game' })) })
  expect(vi.mocked(api.submit).mock.calls[0][0].provider).toBe('openai')
})

test('a submission that takes long says that it may be downloading data', async () => {
  vi.useFakeTimers()
  try {
    vi.mocked(api.submit).mockReturnValue(new Promise(() => {}))
    render(<App/>)
    fireEvent.change(screen.getByPlaceholderText('https://replay.pokemonshowdown.com/…'), { target: { value: 'log' } })
    fireEvent.click(screen.getByRole('button', { name: 'Analyze one game' }))
    expect(screen.queryByText(/new regulation/)).toBeNull()
    await act(async () => { vi.advanceTimersByTime(5000) })
    expect(screen.getByText(/new regulation/).getAttribute('role')).toBe('status')
  } finally { vi.useRealTimers() }
})
