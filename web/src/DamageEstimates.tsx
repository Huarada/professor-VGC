import type { TurnCheck } from './types'

export function DamageEstimates({ checks }: { checks: TurnCheck[] }) {
  const rows = checks.flatMap(check => check.damage_checks.filter(hit => hit.projected_max_percent > 0).map(hit => ({ check, hit })))
  if (!rows.length) return null
  return <details><summary>Estimated damage, turn by turn ({rows.length})</summary><div>
    <p className="hint">These ranges are estimates. The log hides stat points, natures and often items, so the app assumes the most common set for what it does not show. The real damage can fall outside the range. When a Pokémon fainted, “Real” is only the HP it had left.</p>
    <div className="table-scroll"><table className="damage-estimates"><thead><tr><th>Turn</th><th>Move</th><th>Estimated</th><th>Real</th></tr></thead><tbody>
      {rows.map(({ check, hit }, n) => <tr key={n}><td>{check.turn}</td><th scope="row">{check.actor}’s {check.move} into {hit.target}</th><td>{hit.projected_min_percent}–{hit.projected_max_percent}%</td><td>{hit.actual_damage_percent === null ? hit.actual_result || 'Not shown' : `${hit.actual_damage_percent}%${hit.actual_hp_remaining_percent === 0 ? ' (fainted)' : ''}`}</td></tr>)}
    </tbody></table></div>
  </div></details>
}
