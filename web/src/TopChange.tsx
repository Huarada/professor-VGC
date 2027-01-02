import { Answer } from './Answer'
import type { TopChange as Change, TurnFocus } from './types'

/** The one change to look at first, with its evidence and its turn. A plan for the whole game has turn 0. */
export function TopChange({ change, game, turns, onTurn }: {
  change: Change; game: number; turns: number[]; onTurn: (focus: TurnFocus) => void
}) {
  const title = change.turn ? `Decision to review, turn ${change.turn}` : 'Plan for the next game'
  const evidence = `**Why:** ${change.reason}${change.effect ? `\n\n**What it changes:** ${change.effect}` : ''}`
  return <section className="card top-change" aria-label={title}>
    <p className="eyebrow">Review this first</p>
    <h2>{title}</h2>
    <p className="top-change-text">{change.text}</p>
    <Answer text={evidence} turns={{ [game]: turns }} game={game} onTurn={onTurn}/>
    {turns.includes(change.turn) && change.turn > 0 && <button type="button" className="secondary-button"
      onClick={event => onTurn({ game, turn: change.turn, source: event.currentTarget })}>Check turn {change.turn} in the replay</button>}
  </section>
}
