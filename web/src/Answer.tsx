import type { MouseEvent } from 'react'
import Markdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { turnLinks } from './turnLinks'
import type { TurnFocus } from './types'

/** Text from the API, with each turn the replay has as a link. `turns` lists them by game. */
export function Answer({ text, turns, game = null, onTurn }: {
  text: string; turns: Record<number, number[]>; game?: number | null; onTurn: (focus: TurnFocus) => void
}) {
  const open = (event: MouseEvent) => {
    const source = (event.target as Element).closest<HTMLButtonElement>('button.turn-link')
    if (source) onTurn({ game: Number(source.dataset.game), turn: Number(source.dataset.turn), source })
  }
  return <div className="markdown" onClick={open}><Markdown remarkPlugins={[remarkGfm]} rehypePlugins={[[turnLinks, { games: turns, game }]]}>{text}</Markdown></div>
}
