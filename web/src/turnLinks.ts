/** Turns each "turn N" of an answer into a button that opens the replay there. */

type Node = { type: string; tagName?: string; value?: string; properties?: Record<string, unknown>; children?: Node[] }
type Games = Record<number, number[]> // game number -> the turns its replay has
type Piece = { node: Node; parent: Node; start: number }

const TURNS = /\bturns? (\d+)(?:[-–]\d+)?\b/gi
const MORE = /^(?:, (?:and )?| and | or )(\d+)\b(?!\s*%)/
const GAME = /(before |after )?\bgame (\d+)\b/gi
const BLOCKS = new Set(['p', 'li', 'ul', 'ol', 'blockquote', 'table', 'thead', 'tbody', 'tr', 'td', 'th', 'pre'])

/** ``game`` is the one the whole text is about; null when it is about a series, where a turn needs a named game. */
export function turnLinks({ games, game }: { games: Games; game: number | null }) {
  return (tree: Node) => {
    let heading = { level: 0, game }
    const visit = (block: Node, inherited: number | null) => {
      const pieces: Piece[] = []
      const nested: Node[] = []
      let text = ''
      const collect = (parent: Node) => parent.children?.forEach(node => {
        if (node.type === 'text') { pieces.push({ node, parent, start: text.length }); text += node.value || '' }
        else if (BLOCKS.has(node.tagName || '')) nested.push(node)
        else if (node.tagName !== 'a' && node.tagName !== 'code') collect(node)
      })
      collect(block)
      const own = linkPieces(text, pieces, games, inherited)
      nested.forEach(node => visit(node, own))
    }
    tree.children?.forEach(node => {
      const level = Number(/^h([1-6])$/.exec(node.tagName || '')?.[1] || 0)
      if (level) {
        const named = onlyGame(textOf(node))
        if (named !== null || /\bgames\b/i.test(textOf(node)) || level <= heading.level) heading = { level, game: named ?? game }
      }
      visit(node, heading.game)
    })
  }
}

const textOf = (node: Node): string => node.value || node.children?.map(textOf).join('') || ''

function onlyGame(text: string): number | null {
  const named = new Set([...text.matchAll(GAME)].filter(match => !match[1]).map(match => Number(match[2])))
  return named.size === 1 ? [...named][0] : null
}

/** Links one block's turns and returns the game its nested blocks inherit. */
function linkPieces(text: string, pieces: Piece[], games: Games, inherited: number | null): number | null {
  const mentions = [...text.matchAll(GAME)]
  const gameAt = (start: number, end: number): number | null => {
    const after = /^,? (?:of|in) game (\d+)/i.exec(text.slice(end))
    if (after) return Number(after[1])
    const before = mentions.filter(match => match.index < start).at(-1)
    if (!before) return inherited
    return before[1] ? null : Number(before[2]) // "before game 2" does not say which game the turn is in
  }
  const found: { start: number; end: number; turn: number }[] = []
  for (const match of text.matchAll(TURNS)) {
    let end = match.index + match[0].length
    found.push({ start: match.index, end, turn: Number(match[1]) })
    if (!/^turns/i.test(match[0])) continue
    for (let more = MORE.exec(text.slice(end)); more; more = MORE.exec(text.slice(end))) {
      end += more[0].length
      found.push({ start: end - more[1].length, end, turn: Number(more[1]) })
    }
  }
  for (const { node, parent, start } of pieces) {
    const value = node.value || ''
    const parts: Node[] = []
    let done = 0
    for (const link of found) {
      const from = link.start - start
      const to = link.end - start
      const target = gameAt(link.start, link.end)
      if (from < done || to > value.length || target === null || link.turn < 1 || !games[target]?.includes(link.turn)) continue
      const label = value.slice(from, to)
      parts.push({ type: 'text', value: value.slice(done, from) }, {
        type: 'element', tagName: 'button', children: [{ type: 'text', value: label }],
        properties: { type: 'button', className: ['turn-link'], dataGame: target, dataTurn: link.turn, title: 'See the board before this turn' },
      })
      done = to
    }
    if (done) parent.children!.splice(parent.children!.indexOf(node), 1, ...parts, { type: 'text', value: value.slice(done) })
  }
  return onlyGame(text) ?? inherited
}
