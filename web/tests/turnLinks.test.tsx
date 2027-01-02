import { cleanup, render } from '@testing-library/react'
import Markdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { afterEach, expect, test } from 'vitest'
import { turnLinks } from '../src/turnLinks'

afterEach(cleanup)

const games = { 1: [0, 1, 2, 3, 14], 2: [0, 1, 2, 5] }

/** Every link the text gets, as "label>game:turn". */
function links(text: string, game: number | null = null): string[] {
  const { container } = render(<Markdown remarkPlugins={[remarkGfm]} rehypePlugins={[[turnLinks, { games, game }]]}>{text}</Markdown>)
  return [...container.querySelectorAll<HTMLButtonElement>('button.turn-link')]
    .map(link => `${link.textContent}>${link.dataset.game}:${link.dataset.turn}`)
}

test('links the turns of a single game and keeps the text', () => {
  expect(links('**Turn 14:** Hippowdon attacked. On turn 2, it used Protect.', 1)).toEqual(['Turn 14>1:14', 'turn 2>1:2'])
  const { container } = render(<Markdown rehypePlugins={[[turnLinks, { games, game: 1 }]]}>On turn 2, it moved.</Markdown>)
  expect(container.textContent).toBe('On turn 2, it moved.')
})

test('links each turn of a list and opens a range at its first turn', () => {
  expect(links('It attacked on turns 1, 2 and 14.', 1)).toEqual(['turns 1>1:1', '2>1:2', '14>1:14'])
  expect(links('Tailwind was up on turns 1-3.', 1)).toEqual(['turns 1-3>1:1'])
})

test('leaves alone a turn the replay does not have, and words that are not a turn', () => {
  expect(links('On turn 9 or turn 0, the next turn, Flip Turn did 40%.', 1)).toEqual([])
})

test('does not link inside code or a link', () => {
  expect(links('`turn 2` and [turn 2](https://example.org)', 1)).toEqual([])
})

test('a series turn belongs to the game named before it, or right after it', () => {
  expect(links('Dragon Claw (game 1: on turn 3, game 2: on turn 5)')).toEqual(['turn 3>1:3', 'turn 5>2:5'])
  expect(links('In game 1 it lost, unlike on turn 5 of game 2.')).toEqual(['turn 5>2:5'])
  expect(links('**Game 2, turn 5:** it fainted.')).toEqual(['turn 5>2:5'])
})

test('a series turn can take its game from the heading or the parent item', () => {
  expect(links('### Game 2: Key plays\n\n- Turn 5: a knockout\n\n#### Later\n\nturn 1\n\n### What to change\n\nturn 1')).toEqual(['Turn 5>2:5', 'turn 1>2:1'])
  expect(links('- **Game 1**\n  - Turn 3: a knockout')).toEqual(['Turn 3>1:3'])
})

test('does not guess the game of a series turn', () => {
  expect(links('The lead changed on turn 1.')).toEqual([])
  expect(links('Before game 2, plan for turn 1.')).toEqual([])
  expect(links('### Games 1 and 2\n\nturn 1')).toEqual([])
})
