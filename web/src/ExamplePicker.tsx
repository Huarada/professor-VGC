import { useEffect, useRef } from 'react'
import { examples } from './examples'
import type { Example } from './examples'

export function Examples({ heading: Heading, onChoose }: { heading: 'h1' | 'h2'; onChoose: (id: string) => void }) {
  return <section className="examples" aria-label="Ready-made examples">
    <Heading>See an example first</Heading>
    <p className="muted">Real battles, already analyzed. They open at once and use no analysis.</p>
    <div className="example-list">{examples.map(item => <button key={item.id} type="button" onClick={() => onChoose(item.id)}>
      <strong>{item.question}</strong><span>{item.pitch}</span></button>)}</div>
  </section>
}

/** What the recorded result below is, so nobody takes it for their own game. */
export function ExampleNote({ example, onClose }: { example: Example; onClose: () => void }) {
  const note = useRef<HTMLElement>(null)
  useEffect(() => { note.current?.scrollIntoView({ block: 'start' }) }, [example]) // browsers return a promise here
  const recorded = new Date(example.recorded).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' })
  return <section className="card example-note" aria-label="About this example" ref={note}>
    <div><p className="eyebrow">Ready-made example</p>
      <h2>{example.player} asked “{example.question}”</h2>
      <p className="muted">This is the app’s own answer, recorded on {recorded}. The battle is public, without the players’ names. We picked it because the app had something to say about it.</p></div>
    <button type="button" className="secondary-button" onClick={onClose}>Close example</button>
  </section>
}
