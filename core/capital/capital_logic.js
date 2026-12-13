/** Pure spending decisions for capital_manager.js. No ns calls, no side effects. */
export const PROGRAMS = ["BruteSSH.exe", "FTPCrack.exe", "relaySMTP.exe", "DarkscapeNavigator.exe", "HTTPWorm.exe", "SQLInject.exe", "Formulas.exe"]
/** Port openers by the port count they complete when bought in order. */
export const PORT_OPENERS = { "BruteSSH.exe": 1, "FTPCrack.exe": 2, "relaySMTP.exe": 3, "HTTPWorm.exe": 4, "SQLInject.exe": 5 }

/** Most ports any not-yet-rooted server needs whose hacking requirement is within reach
 * (required <= hacking * 1.25 + 10). Rooting by the crawler waits for the level anyway, so an
 * opener beyond this count opens nothing yet, and an install deletes it (BN10 run 3, 2026-11-11:
 * $30m HTTPWorm saved for at hacking 64, when no 4-port server was near). */
export function portsUseful(servers = [], hacking = 0) {
  const reach = hacking * 1.25 + 10
  return servers.filter(s => !s.rooted && s.required <= reach).reduce((most, s) => Math.max(most, s.ports), 0)
}

/**
 * Choose the next purchase, or null to wait. Affordable programs and home RAM come
 * first because they unlock rooted hosts and managers; cloud RAM takes the rest. Home RAM
 * needs demand (homeDemand >= homeDemandFloor) as cloud RAM does (ramUtilization).
 * Input costs of null mean unavailable; `spendable` is cash above the reserve.
 */
/** Cloud demand floor for this point in the cycle (install to install). An install deletes cloud
 * servers, so late in a cycle spare cloud RAM earns nothing that lasts: MCP's income stops growing
 * with RAM well before then (BN10 run 2 cycle 7: flat from about 1.3h while RAM tripled), and the
 * extra only feeds xp_filler's hacking exp, which the install wipes. Early in a cycle that exp speeds
 * the hacking rebuild. So: policy.cloudDemandFloor (default 0.5) for the first earlyCycleHours, then
 * lateCloudDemandFloor. Without lateCloudDemandFloor in the policy the old single floor applies.
 * Returns { floor, phase }. */
export function cloudDemandFloorFor(policy = {}, hoursSinceInstall = 0) {
  const early = Number(policy.cloudDemandFloor ?? 0.5)
  const late = policy.lateCloudDemandFloor
  if (late === undefined || late === null || !Number.isFinite(Number(late))) return { floor: early, phase: "fixed" }
  const cutoff = Number(policy.earlyCycleHours ?? 1.5)
  return hoursSinceInstall < cutoff ? { floor: early, phase: "early" } : { floor: Number(late), phase: "late" }
}

/** Most a single purchase may cost at this point in the cycle (install to install). Late in a cycle
 * cash belongs to the next augmentation batch, which is cash-limited (each aug costs 1.9x the one
 * before): a purchase an install wipes (sleeve augmentations, cloud RAM) gets nothing, and one that
 * lasts (home RAM, sleeve memory, sleeves) at most lateSpendFraction (default 1%) of cash. In the
 * first earlyCycleHours (default 1.5) there is no extra limit: cash is small and rebuild speed counts.
 * Every spender uses this so none can take the batch's cash (2026-11-10: $4.74t of idle home RAM).
 * Returns { phase, limit }. */
export function lateCycleLimit({ policy = {}, hoursSinceInstall = 0, cash = 0, lostAtInstall = false } = {}) {
  const cutoff = Number(policy.earlyCycleHours ?? 1.5)
  if (hoursSinceInstall < cutoff) return { phase: "early", limit: Infinity }
  if (lostAtInstall) return { phase: "late", limit: 0 }
  return { phase: "late", limit: Math.max(0, cash) * Number(policy.lateSpendFraction ?? 0.01) }
}

/** Cash sleeve_buyer.js asks to be held for its next augmentation batch (`augHold` in its status), or 0
 * when the status is missing, older than `maxAgeMs`, or not in the early phase. Only cloud buys respect
 * it (holdsCloudFor); TOR, port openers and home RAM still come first. */
export function sleeveAugHoldFrom(status, now, maxAgeMs = 120_000) {
  if (!status || status.cyclePhase !== "early" || !(now - Number(status.ts) < maxAgeMs)) return 0
  return Math.max(0, Number(status.augHold) || 0)
}

/** GB of home RAM that residents must leave free for the files named in capital_policy `homeHoldFiles` (BN13,
 * 2026-12-12: stanek_manager.js publishes `homeHoldGb` for its 15.9GB setup and the charger's share; in a fresh-BN13 copy
 * the setup waited at 64GB because residents had filled home). `statuses` maps file name to its parsed JSON; a status
 * older than maxAgeMs holds nothing. No key: 0. */
export function homeHoldFrom(policy, statuses, now, maxAgeMs = 180_000) {
  const files = Array.isArray(policy?.homeHoldFiles) ? policy.homeHoldFiles : []
  let hold = 0
  for (const file of files) {
    const s = statuses?.[file]
    if (s && now - Number(s.ts) < maxAgeMs) hold += Math.max(0, Number(s.homeHoldGb) || 0)
  }
  return hold
}

/** True when a cloud server or upgrade would leave cash under `hold` (sleeveAugHoldFrom). */
export function holdsCloudFor(action, spendable, hold) {
  if (!(hold > 0) || !action || (action.kind !== "cloud" && action.kind !== "upgrade")) return false
  return spendable - (Number(action.cost) || 0) < hold
}

/**
 * True when augmentation_readiness.json was written in this run and cycle: its `resetAt` equals
 * `reset.lastAugReset` and its `nodeResetAt` (when written) equals `reset.lastNodeReset`. A file from an earlier
 * run or cycle proves nothing (2026-12-12: entering BN9 the file was still BN8's, The Red Pill read as installed,
 * and capital_manager saved for SQLInject ahead of home RAM for 65 minutes). No reset info: not current.
 * @param {object|null} readiness augmentation_readiness.json
 * @param {{lastAugReset?:number, lastNodeReset?:number}|null} reset ns.getResetInfo()
 */
export function readinessCurrent(readiness, reset) {
  if (!readiness || !reset) return false
  const aug = Number(reset.lastAugReset)
  if (!Number.isFinite(aug) || Number(readiness.resetAt) !== aug) return false
  if (readiness.nodeResetAt != null && Number(readiness.nodeResetAt) !== Number(reset.lastNodeReset)) return false
  return true
}

/** True when The Red Pill is installed (owned and not merely queued) per augmentation_readiness.json written in
 * this run (readinessCurrent; a stale file counts as not installed). */
export function redPillInstalled(readiness, reset) {
  const pill = "The Red Pill"
  return Boolean(readinessCurrent(readiness, reset) && readiness.ok !== false && (readiness.owned || []).includes(pill) && !(readiness.queued || []).includes(pill))
}

/**
 * Once The Red Pill is installed the next step is rooting the World Daemon, which needs all five port openers
 * (2026-12-12, BN8: the pill install reset them, SQLInject.exe was missing and the finish failed with
 * rooted:false). TOR, then each missing opener in order, ahead of everything else; short of cash, save for it.
 * Null once all five are on home.
 */
export function endgameProgramAction({ spendable, hasTor, torCost = 200e3, programs = [] }) {
  if (!hasTor) return spendable >= torCost ? { kind: "tor", cost: torCost, reason: "World Daemon" } : { kind: "save", reason: "TOR for the World Daemon's port programs", cost: torCost }
  const missing = programs.find(p => !p.owned && p.name in PORT_OPENERS && Number.isFinite(p.cost) && p.cost > 0)
  if (!missing) return null
  return missing.cost <= spendable ? { kind: "program", name: missing.name, cost: missing.cost, reason: "World Daemon" }
    : { kind: "save", reason: `${missing.name} for the World Daemon`, cost: missing.cost }
}

export function chooseCapitalAction({ spendable, hasTor, torCost = 200e3, programs = [], homeRam, homeRamTarget, homeRamCost,
  cloud = [], cloudLimit = 0, cloudQuotes = [], upgradeQuotes = [], cloudFraction = 0.5, incomePerSec = 0, saveWindowSec = 300, homeRamFloor = 128, ramUtilization = 1, cloudDemandFloor = 0.5,
  homeDemand = 1, homeDemandFloor = 0.5, homeSpendLimit = Infinity, mcpBlocked = false, mcpStarvedRam = 0, portsNeeded = Infinity, homeBlocked = false, endgame = false }) {
  if (endgame) {
    const first = endgameProgramAction({ spendable, hasTor, torCost, programs })
    if (first) return first
  }
  if (!hasTor) return spendable >= torCost ? { kind: "tor", cost: torCost } : { kind: "save", reason: "TOR", cost: torCost }
  const missing = programs.find(p => !p.owned && Number.isFinite(p.cost) && p.cost > 0 && !((PORT_OPENERS[p.name] ?? 0) > portsNeeded))
  if (missing && missing.cost <= spendable) return { kind: "program", name: missing.name, cost: missing.cost }
  // Home RAM is bought only when something would use it: below the floor the managers cannot run;
  // above it, the scripts that need home (managers, MCP, stacks, waiting managers; not xp_filler's
  // leftovers) must fill homeDemandFloor of it. BN10 run 2, 2026-11-10 14:53: with only a size target,
  // $4.74t doubled home to 131TB while 0.23% of it was in use, taking that cash from the aug batch.
  // mcpBlocked: mcp.js is down and does not fit in free home RAM. That outranks everything like the
  // floor does (BN10 run 3, 2026-11-11: at node start "hours since install" was already past 1.5h, so
  // the 1% late cap held home at 128GB and MCP stayed down about 3h).
  const urgent = homeRam < homeRamFloor || mcpBlocked
  // homeBlocked: a resident is waiting and does not fit in free home RAM. Demand can sit under the
  // floor while that happens (2026-11-17 BN10 run 4: $477m of home RAM refused as zero-value while
  // residents waited), so a blocked resident is need enough; the late-cycle limit still applies.
  const homeNeeded = urgent || homeDemand >= homeDemandFloor || homeBlocked
  // Late in a cycle home RAM is also held to lateCycleLimit, except when urgent.
  const withinLimit = urgent || homeRamCost <= homeSpendLimit
  const wantsHome = homeRam < homeRamTarget && Number.isFinite(homeRamCost) && homeNeeded && withinLimit
  if (wantsHome && homeRamCost <= spendable) return { kind: "home", cost: homeRamCost }
  // Below this floor (or with MCP unable to start) nothing outranks home RAM.
  if (wantsHome && urgent) return { kind: "save", reason: mcpBlocked ? "home RAM for MCP" : "home RAM floor", cost: homeRamCost }
  // mcpStarvedRam: mcp.js runs but no worker has room for its smallest batch (this many GB). After an
  // install the cloud servers are gone and residents fill home, so MCP earns nothing (BN10 run 3,
  // 2026-11-11 17:17: capacity-wait with 1.5GB free per host). The cheapest cloud server that holds
  // one batch outranks saving and the cycle-phase demand floor, in any phase: it is small and MCP is
  // the income. Only while a cloud slot is free; otherwise upgrades follow the usual rules.
  if (mcpStarvedRam > 0 && cloud.length < cloudLimit) {
    const fit = cloudQuotes.filter(q => q.ram >= mcpStarvedRam).sort((a, b) => a.cost - b.cost)[0]
    if (fit) return fit.cost <= spendable ? { kind: "cloud", ram: fit.ram, cost: fit.cost, reason: "MCP starved" }
      : { kind: "save", reason: "cloud RAM for MCP", cost: fit.cost }
  }
  // Hold cloud buying when income can reach the next priority soon, but never
  // wait on a distant $250m program: the cloud RAM is what earns it.
  const next = Math.min(missing?.cost ?? Infinity, wantsHome ? homeRamCost : Infinity)
  if (Number.isFinite(next) && next - spendable <= incomePerSec * saveWindowSec) return { kind: "save", reason: "next priority", cost: next }
  // MCP is not filling what it has, so more cloud RAM would earn nothing.
  if (ramUtilization < cloudDemandFloor) return null
  const budget = spendable * cloudFraction
  if (cloud.length < cloudLimit) {
    const best = cloudQuotes.filter(q => q.cost <= budget).sort((a, b) => b.ram - a.ram)[0]
    return best ? { kind: "cloud", ram: best.ram, cost: best.cost } : null
  }
  const upgrades = upgradeQuotes.filter(q => q.cost > 0 && q.cost <= budget).sort((a, b) => a.fromRam - b.fromRam || a.cost - b.cost)
  return upgrades[0] ? { kind: "upgrade", ...upgrades[0] } : null
}

/** Residents not running whose RAM exceeds free home RAM (they wait on a home upgrade). */
export function blockedResidents(scripts, freeRam) {
  return scripts.filter(s => !s.running && s.ram > 0 && s.ram > freeRam).map(s => s.name)
}

/** mcp.js is normally started by the steward's recovery. When home fits MCP but not MCP plus the steward,
 * the hold for MCP keeps the steward down and nobody starts either (BN12 run 2, 64GB home: 23.05GB free
 * against 16.95 + 7.35). Only then does capital_manager start MCP itself. */
export function mcpNeedsDirectStart({ mcpRunning, stewardRunning, freeRam, mcpRam, stewardRam }) {
  return !mcpRunning && !stewardRunning && mcpRam > 0 && freeRam >= mcpRam && freeRam < mcpRam + stewardRam
}

/** Next script from a priority list that fits in free home RAM. */
export function nextScriptToStart(scripts, freeRam) {
  return scripts.find(s => !s.running && s.ram > 0 && s.ram <= freeRam)?.name ?? null
}
