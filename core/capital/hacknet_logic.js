/**
 * Decisions for the Hacknet SERVER manager (BitNode 9, or Source-File 9). Pure: no ns calls. 2026-12-09.
 * Constants and shapes from bitburner-src dev (Hacknet/formulas/HacknetServers.ts, HashUpgradesMetadata.tsx):
 * hash rate = 0.001 x level x 1.07^log2(maxRam) x (1 + (cores-1)/5) x (1 - ramUsed/maxRam) x multipliers;
 * "Sell for Money" costs a flat 4 hashes and pays $1m. Not checked against the running game.
 */
export const SELL_UPGRADE = "Sell for Money"
export const SELL_HASHES = 4
export const SELL_DOLLARS = 1e6
const BASE_RATE = 0.001
const RAM_STEP = 0.07

export const DEFAULT_HACKNET_CONFIG = {
  maxPaybackHours: 4, // buy only what earns its price back (selling hashes) within this; unmeasured
  cashFraction: 0.5, // most of the spendable cash one purchase may take
  reserve: 0, // dollars never spent
  maxBuysPerPoll: 20,
  pollMs: 10000,
  // 2026-12-10, fresh-BN9 copy (rehearsal 5): the manager spent every dollar it sold while capital_manager saved
  // for the home RAM floor, so home stayed 64GB and 13 residents (the player's work among them) never started.
  // While capital_status.json (fresh) says it is saving for home RAM, keep that cost untouched.
  yieldToHomeSave: true,
  capitalStatusMaxAgeMs: 60000,
  // Rehearsal 6: holding the whole save froze the hash rate (0.358/s) for the ~2h to the 256GB floor, while in
  // rehearsal 5 the short-payback buys doubled it in 30 min. While holding, anything that pays back within this
  // many hours is still bought from all cash: it returns its price before the save is due.
  paybackWhileHolding: 1,
}

/** The purchase to make now, given capital_manager's home save `held` (dollars). */
export function chooseBuyHolding({ servers, newServerCost, money, held }, config = DEFAULT_HACKNET_CONFIG) {
  const normal = chooseBuy({ servers, newServerCost, money: money - held }, config)
  if (normal || !(held > 0)) return normal
  return chooseBuy({ servers, newServerCost, money }, { ...config, maxPaybackHours: Math.min(config.maxPaybackHours, config.paybackWhileHolding) })
}

/** Dollars to leave alone for capital_manager's home RAM save, from its status file; 0 when stale or not saving. */
export function homeSaveReserve(capitalStatus, now, config = DEFAULT_HACKNET_CONFIG) {
  if (!config.yieldToHomeSave || !capitalStatus) return 0
  const age = now - Number(capitalStatus.ts)
  if (!(age >= 0 && age <= config.capitalStatusMaxAgeMs)) return 0
  const action = capitalStatus.action
  if (action?.kind !== "save" || !/home/i.test(String(action.reason ?? ""))) return 0
  const cost = Number(action.cost)
  return Number.isFinite(cost) && cost > 0 ? cost : 0
}

export function sellCount(hashes) {
  return Number.isFinite(hashes) && hashes > 0 ? Math.floor(hashes / SELL_HASHES) : 0
}

function shapeOf(server) {
  const free = 1 - (server.ramUsed ?? 0) / server.ram
  return server.level * Math.pow(1 + RAM_STEP, Math.log2(server.ram)) * (1 + (server.cores - 1) / 5) * free
}

// Hashes per second a fresh server (level 1, 1GB, 1 core) would make, read off a producing one.
export function freshRate(servers) {
  for (const server of servers) {
    const shape = shapeOf(server)
    if (server.production > 0 && shape > 0) return server.production / shape
  }
  return BASE_RATE
}

// Extra hashes per second from one upgrade step. RAM ignores the gain from a lower used share (understates).
export function upgradeGain(server, kind) {
  if (kind === "level") return server.production / server.level
  if (kind === "ram") return server.production * RAM_STEP
  if (kind === "core") return server.production / (server.cores + 4)
  return 0
}

export function paybackHours(cost, gain) {
  if (!(cost > 0) || !Number.isFinite(cost) || !(gain > 0)) return Infinity
  return cost / ((gain / SELL_HASHES) * SELL_DOLLARS) / 3600
}

/**
 * The affordable purchase that pays back soonest, or null.
 * servers: [{level, ram, cores, ramUsed, production, costs: {level, ram, core}}]
 * newServerCost: price of the next server (Infinity at the limit).
 */
export function chooseBuy({ servers, newServerCost, money }, config = DEFAULT_HACKNET_CONFIG) {
  const limit = (money - config.reserve) * config.cashFraction
  const options = [{ kind: "server", index: -1, cost: newServerCost, gain: freshRate(servers) }]
  servers.forEach((server, index) => {
    for (const kind of ["level", "ram", "core"]) {
      options.push({ kind, index, cost: server.costs[kind], gain: upgradeGain(server, kind) })
    }
  })
  let best = null
  for (const option of options) {
    const hours = paybackHours(option.cost, option.gain)
    if (hours > config.maxPaybackHours || option.cost > limit) continue
    if (!best || hours < best.hours) best = { ...option, hours }
  }
  return best
}
