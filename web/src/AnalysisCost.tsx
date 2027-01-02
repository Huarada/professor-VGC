import { useEffect, useState } from 'react'
import { getQuota } from './api'
import { modelNames } from './types'
import type { Mode, Provider, Quota } from './types'

/** The daily count starts again at 00:00 UTC; the visitor reads it in their own time. */
function resetTime(): string {
  const now = new Date()
  return new Date(Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), now.getUTCDate() + 1)).toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit' })
}

/** What one analysis is, and how many are left when there is a daily limit. Read again after each submission. */
export function AnalysisCost({ mode, provider, jobId }: { mode: Mode; provider: Provider; jobId: string }) {
  const [read, setRead] = useState<{ provider: Provider; quota: Quota } | null>(null)
  useEffect(() => {
    let cancelled = false
    void (async () => {
      try {
        const quota = await getQuota(provider)
        if (!cancelled) setRead(quota && { provider, quota })
      } catch { if (!cancelled) setRead(null) } // the explanation is enough without the count
    })()
    return () => { cancelled = true }
  }, [provider, jobId])
  const { limit = null, left = null } = read?.provider === provider ? read.quota : {}
  return <p className="hint" aria-label="What an analysis costs">
    One analysis answers one question about {mode === 'bo1' ? 'this battle' : 'the whole series'}; another question is another analysis.
    {limit !== null && left !== null && <>{' '}<strong>{left > 0 ? `You have ${left} of ${limit} ${modelNames[provider]} analyses left today` : `There are no ${modelNames[provider]} analyses left today`}</strong>; the count starts again at {resetTime()} your time.</>}
    {' '}Damage estimates depend on the moves, items and stats revealed.
  </p>
}
