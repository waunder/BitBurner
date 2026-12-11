/**
 * BN8 sleeves on faction hacking work (pure, tested). Measured 2026-12-10 in a copy of the live save: each sleeve
 * on hacking work gave its faction ~170-180k rep/h (factions at favor 150-243), BitRunners went from ~278k/h (player
 * alone) to ~490k/h with one sleeve beside the player, and each working sleeve shares ~1e5 hacking exp/h with the
 * player (sync 100). Faction work costs no cash. The game allows one sleeve per faction; the player may share one.
 *
 * Order: the end-game faction (Daedalus) when joined, then the player's faction, then the rest by the rep their
 * dearest unowned offer still needs (augmentation_readiness.json offers), then by name. A gang faction is skipped.
 * Sleeves beyond the factions are left as they are.
 */
export function sleevePlan({ sleeves = 8, factions = [], playerFaction = null, endgameFaction = "Daedalus", gangFaction = null, offers = [], owned = [] }) {
  const held = new Set(owned)
  const need = new Map()
  for (const o of offers) {
    if (held.has(o.name)) continue
    need.set(o.faction, Math.max(need.get(o.faction) || 0, Number(o.repRequired) - Number(o.rep) || 0))
  }
  const pool = factions.filter((f) => f !== gangFaction)
  const rank = (f) => (f === endgameFaction ? 0 : f === playerFaction ? 1 : 2)
  const order = [...pool].sort((a, b) => rank(a) - rank(b) || (need.get(b) || 0) - (need.get(a) || 0) || a.localeCompare(b))
  return order.slice(0, sleeves).map((faction, i) => ({ sleeve: i, faction }))
}

/** Assignments that differ from what each sleeve is doing now (`tasks[i]` as ns.sleeve.getTask returns). */
export function changes(plan, tasks) {
  return plan.filter(({ sleeve, faction }) => {
    const t = tasks[sleeve]
    return !(t && t.type === "FACTION" && t.factionName === faction && t.factionWorkType === "hacking")
  })
}
