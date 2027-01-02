import { cleanup, fireEvent, render, screen, within } from '@testing-library/react'
import { afterEach, expect, test, vi } from 'vitest'
import { TopChange } from '../src/TopChange'

afterEach(cleanup)
const change = { turn: 7, text: "Ana's Garchomp could have used Protect.", reason: 'Pelipper knocked it out on turn 7.', effect: 'It would have avoided this knockout.' }

test('the card shows the advice with its evidence and opens its turn', () => {
  const onTurn = vi.fn()
  render(<TopChange change={change} game={2} turns={[0, 7]} onTurn={onTurn}/>)
  const card = within(screen.getByRole('region', { name: 'Decision to review, turn 7' }))
  expect(card.getByText(change.text)).toBeTruthy()
  expect(card.getByText(/Pelipper knocked it out/)).toBeTruthy()
  expect(card.getByText(/would have avoided/)).toBeTruthy()
  const button = card.getByRole('button', { name: 'Check turn 7 in the replay' })
  fireEvent.click(button)
  expect(onTurn).toHaveBeenCalledWith({ game: 2, turn: 7, source: button })
})

test('a plan for the next game links the turns it is based on', () => {
  const onTurn = vi.fn()
  render(<TopChange change={{ turn: 0, text: 'Plan for Pelipper next time.', reason: 'It made 2 knockouts (Hurricane on turn 3).', effect: '' }}
    game={1} turns={[0, 1, 2, 3]} onTurn={onTurn}/>)
  const card = within(screen.getByRole('region', { name: 'Plan for the next game' }))
  expect(card.queryByText(/What it changes/)).toBeNull()
  fireEvent.click(card.getByRole('button', { name: 'turn 3' }))
  expect(onTurn.mock.calls[0][0]).toMatchObject({ game: 1, turn: 3 })
})
