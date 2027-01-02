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
