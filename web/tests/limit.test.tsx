import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, beforeEach, expect, test, vi } from 'vitest'
import * as api from '../src/api'
import App from '../src/App'

vi.mock('../src/api')

beforeEach(() => sessionStorage.clear())
afterEach(() => { cleanup(); vi.resetAllMocks() })

const cost = () => screen.getByLabelText('What an analysis costs').textContent ?? ''

test('without a limit, it says what one analysis is', async () => {
  vi.mocked(api.getQuota).mockResolvedValue({ limit: null, left: null })
  await act(async () => { render(<App/>) })
  expect(cost()).toMatch(/^One analysis answers one question about this battle/)
  expect(cost()).not.toMatch(/slot|left/)
  fireEvent.click(screen.getByRole('button', { name: /Compare a series/ }))
  expect(cost()).toMatch(/^One analysis answers one question about the whole series/)
})

test('with a limit, it says how many are left for the chosen model and when they come back', async () => {
  vi.mocked(api.getQuota).mockImplementation(async provider => provider === 'openai' ? { limit: 5, left: 4 } : { limit: 3, left: 0 })
  await act(async () => { render(<App/>) })
  expect(cost()).toMatch(/You have 4 of 5 OpenAI analyses left today; the count starts again at \d+:\d\d [AP]M your time\./)
  await act(async () => { fireEvent.click(screen.getByRole('button', { name: 'Gemini' })) })
  expect(cost()).toMatch(/There are no Gemini analyses left today; the count starts again at/)
})

test('the count is read again after a submission', async () => {
  vi.mocked(api.getQuota).mockResolvedValueOnce({ limit: 5, left: 1 }).mockResolvedValue({ limit: 5, left: 0 })
  vi.mocked(api.submit).mockResolvedValue({ schema_version: 1, id: 'job', state: 'failed', stage: 'failed', detail: 'Stopped', revision: 1,
    preview_ready: false, result_ready: false, error: null })
  await act(async () => { render(<App/>) })
  expect(cost()).toContain('You have 1 of 5')
  fireEvent.change(screen.getByLabelText(/Paste your Pokémon Showdown replay link/), { target: { value: 'a log' } })
  await act(async () => { fireEvent.click(screen.getByRole('button', { name: 'Analyze one game' })) })
  expect(cost()).toContain('no OpenAI analyses left')
})

test('when the count cannot be read, the explanation stays', async () => {
  vi.mocked(api.getQuota).mockRejectedValue(new Error('down'))
  await act(async () => { render(<App/>) })
  expect(cost()).toMatch(/^One analysis answers one question/)
  expect(screen.queryByRole('alert')).toBeNull()
})
