import type { FinalResult } from './types'

/** Recorded by scripts/build_examples.py into public/examples; a test keeps both lists equal. */
export const examples = [
  { id: 'why', question: 'Why did I lose?', pitch: 'One battle, with a decision to review and its turn on the board.' },
  { id: 'lead', question: 'Was my lead good?', pitch: 'The same battle, judged on how the opening went.' },
  { id: 'four', question: 'Which four should I have brought?', pitch: 'The same battle, with the whole team compared one on one.' },
  { id: 'series', question: 'Why did I lose the series?', pitch: 'A best-of-three, with the hidden stats the damage reveals.' },
] as const

export type Example = { recorded: string; question: string; player: string; result: FinalResult }

export async function loadExample(id: string): Promise<Example> {
  const response = await fetch(`${import.meta.env.BASE_URL}examples/${id}.json`)
  if (!response.ok) throw new Error('Could not open the example. Try again.')
  return response.json() as Promise<Example>
}
