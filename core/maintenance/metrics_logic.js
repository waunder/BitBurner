/**
 * Pure helpers for metrics_logger.js: build one metrics sample from raw
 * readings, and decide when the bounded log needs trimming.
 */

export const STALE_MS = 10 * 60_000
export const SKILLS = ["hacking", "strength", "defense", "dexterity", "agility", "charisma"]
export const EXP = ["hacking", "strength", "defense", "dexterity", "agility"]
// Earning and spending categories of ns.getMoneySources().sinceInstall (bitburner-src
// src/utils/MoneySourceTracker.ts). Spending is negative: servers (home RAM, cloud), sleeves
// (sleeve augs, Covenant sleeves, memory), gang_expenses (gang gear and augs), other (TOR,
// programs, donations), class, hospitalization, augmentations (the batch). tools/metrics.py spend reads them.
export const INCOME = ["hacking", "servers", "augmentations", "darknet", "codingcontract", "total",
  "sleeves", "gang_expenses", "other", "class", "hospitalization", "gang", "work", "crime", "stock", "hacknet", "hacknet_expenses"]

const num = (v) => (Number.isFinite(Number(v)) ? Number(v) : null)
const opt = (v) => (v === null || v === undefined ? null : num(v))
const pick = (obj, keys) => Object.fromEntries(keys.map((k) => [k, num(obj?.[k])]))

/** Age in seconds of a status file, or null when it has no usable ts. */
function ageS(now, file) {
  const ts = Number(file?.ts)
  return Number.isFinite(ts) && ts > 0 ? Math.round((now - ts) / 1000) : null
}

/** A status file is fresh when it exists and its ts is within STALE_MS. */
export function fresh(now, file, staleMs = STALE_MS) {
  const age = ageS(now, file)
  return age !== null && age * 1000 <= staleMs
}

/** Faction/company name from a getCurrentWork-shaped record. */
export function workSummary(work) {
  if (!work || !work.type) return null
  return {
    type: work.type,
    faction: work.factionName ?? null,
    company: work.companyName ?? null,
    detail: work.factionWorkType ?? work.classType ?? work.crimeType ?? null,
  }
}

/** Bladeburner fields from a fresh bladeburner_status.json (bladeburner.js), or null. */
export function bladeburnerSummary(status) {
  if (!status || status.ok === false) return null
  const sleeves = status.sleeveContracts?.sleeves || []
  return {
    rank: num(status.rank),
    stamina: Array.isArray(status.stamina) ? status.stamina.map(num) : null,
    action: status.current ? `${status.current.type}/${status.current.name}` : null,
    chance: Array.isArray(status.currentChance) ? status.currentChance.map(num) : null,
    city: status.city ?? null,
    chaos: num(status.cityChaos),
    skillPoints: num(status.skillPoints),
    minCount: num(status.sleeveContracts?.minCount),
    // Each sleeve's best contract odds (low end of the estimate).
    sleeveBest: sleeves.map((r) => num(Math.max(0, ...Object.values(r.contracts || {}).map((c) => Number(c.chance?.[0]) || 0)))),
  }
}

/** Sleeve tasks from a fresh sleeve_status.json (sleeve_controller.js), or null. */
export function sleeveSummary(status) {
  if (!status || !Array.isArray(status.sleeves) || !status.sleeves.length) return null
  return status.sleeves.map((r) => ({ task: r.current ?? null, shock: num(r.shock), sync: num(r.sync), error: r.error ? String(r.error).slice(0, 60) : null }))
}

/** Gang fields from a fresh gang_status.json (gang-controller.js), or null. */
export function gangSummary(status) {
  const g = status?.gang
  if (!g) return null
  const last = status.lastAscension
  return {
    faction: g.faction ?? null,
    mode: status.mode ?? null,
    cleanup: Boolean(status.cleanupMode),
    members: num(status.members),
    respect: num(g.respect),
    respectGainRate: num(g.respectGainRate),
    wanted: num(g.wantedLevel),
    wantedGainRate: num(g.wantedLevelGainRate),
    penalty: num(g.wantedPenalty),
    territory: num(g.territory),
    power: num(g.power),
    factionRep: num(status.factionRep),
    factionRepRate: num(status.observedFactionRepRate),
    lastAscension: last ? { ts: num(last.ts), name: last.name ?? null, mult: num(last.mult) } : null,
    equipmentBought: status.equipment?.bought ?? null,
  }
}

/**
 * One sample. Stale or missing sources leave their fields null and are listed
 * in `stale` with their age in seconds (null age = missing), never copied.
 */
export function buildSample({ now, resetAt, money, sources, player, sharePower, readiness, activity, mcp, gang = null, bladeburner = null, sleeves = null, sleeveBuyer = null, moneyPanel = null, ram, homeRam = null, staleMs = STALE_MS }) {
  const stale = {}
  const readyOk = fresh(now, readiness, staleMs)
  const actOk = fresh(now, activity, staleMs)
  const mcpOk = fresh(now, mcp, staleMs)
  if (!readyOk) stale.readiness = ageS(now, readiness)
  if (!actOk) stale.activity = ageS(now, activity)
  if (!mcpOk) stale.mcp = ageS(now, mcp)
  // No gang status is normal before a gang exists: listed as stale only when the file is there but old.
  const gangOk = fresh(now, gang, staleMs)
  if (gang && !gangOk) stale.gang = ageS(now, gang)
  const bbOk = fresh(now, bladeburner, staleMs)
  if (bladeburner && !bbOk) stale.bladeburner = ageS(now, bladeburner)
  const sleevesOk = fresh(now, sleeves, staleMs)
  if (sleeves && !sleevesOk) stale.sleeves = ageS(now, sleeves)
  const favor = readyOk
    ? Object.fromEntries(Object.entries(readiness.favor || {}).map(([f, v]) => [f, num(typeof v === "object" ? v?.favor : v)]))
    : null
  return {
    ts: now,
    resetAt: num(resetAt) ?? (readyOk ? num(readiness.resetAt) : null),
    money: num(money),
    income: pick(sources, INCOME),
    skills: pick(player?.skills, SKILLS),
    exp: pick(player?.exp, EXP),
    karma: num(player?.karma),
    city: player?.city ?? null,
    sharePower: num(sharePower),
    work: actOk ? workSummary(activity.currentWork) : null,
    reason: actOk ? activity.decision?.reason ?? null : null,
    factionRep: readyOk ? pick(readiness.factionRep, Object.keys(readiness.factionRep || {})) : null,
    favor,
    installedCount: readyOk ? num(readiness.installedCount) : null,
    queuedCount: readyOk ? num(readiness.queuedCount) : null,
    verdict: readyOk ? readiness.advice?.verdict ?? null : null,
    // Cash plus spendable shares (the advisor's money; BN8 holds most of it in shares), and the end-game
    // gates with their hours left (endgame_logic.js), for the check-in's pace line.
    netWorth: readyOk ? num(readiness.money) : null,
    endgame: readyOk && readiness.advice?.endgame ? {
      phase: readiness.advice.endgame.phase ?? null, hold: readiness.advice.endgame.hold ?? null,
      holdHours: opt(readiness.advice.endgame.holdHours), installHours: opt(readiness.advice.endgame.installHours),
      hackHours: opt(readiness.advice.endgame.gates?.hacking?.hoursLeft), cashHours: opt(readiness.advice.endgame.gates?.cash?.hoursLeft),
      mult: opt(readiness.advice.endgame.mult), expPerHour: opt(readiness.advice.endgame.expPerHour),
      cashGrowthMeasured: opt(readiness.advice.endgame.cashGrowthMeasured),
    } : null,
    // The advisor's batch value and its per-cycle-hour average (allocator baseline B3).
    batchValue: readyOk ? num(readiness.advice?.batchValue) : null,
    batchAverage: readyOk ? num(readiness.advice?.average) : null,
    mcpRate: mcpOk ? num(mcp.rate) : null,
    mcpAvgRate: mcpOk ? num(mcp.avgRate) : null,
    gang: gangOk ? gangSummary(gang) : null,
    bladeburner: bbOk ? bladeburnerSummary(bladeburner) : null,
    sleeves: sleevesOk ? sleeveSummary(sleeves) : null,
    // What every rep-ready player augmentation (price escalation included) and every sleeve augmentation would cost.
    augReady: fresh(now, moneyPanel, staleMs) && moneyPanel.augs ? { count: num(moneyPanel.augs.ready), cost: num(moneyPanel.augs.readyCost) } : null,
    sleeveAugs: fresh(now, sleeveBuyer, staleMs) && sleeveBuyer.augTotals ? sleeveBuyer.augTotals : null,
    ramMax: num(ram?.max),
    ramUsed: num(ram?.used),
    // Home RAM separates home upgrades from cloud in the `servers` spending category.
    homeRam: homeRam === null || homeRam === undefined ? null : num(homeRam),
    stale,
  }
}

/**
 * Trimmed log text keeping the last `keep` lines, or null when the log is
 * within keep + slack lines (no rewrite needed). Slack avoids a rewrite on
 * every append.
 */
export function trimLog(text, keep, slack = 0) {
  const lines = String(text || "").split("\n").filter(Boolean)
  if (lines.length <= keep + slack) return null
  return lines.slice(-keep).join("\n") + "\n"
}

/** Milliseconds until the next multiple of intervalMs on the wall clock. */
export function msToNextTick(now, intervalMs) {
  const rem = now % intervalMs
  return rem === 0 ? intervalMs : intervalMs - rem
}
