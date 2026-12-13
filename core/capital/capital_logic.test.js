import { test } from "node:test"
import assert from "node:assert/strict"
import { chooseCapitalAction, endgameProgramAction, readinessCurrent, redPillInstalled, portsUseful, cloudDemandFloorFor, lateCycleLimit, nextScriptToStart, blockedResidents, mcpNeedsDirectStart, holdsCloudFor, sleeveAugHoldFrom, homeHoldFrom } from "./capital_logic.js"

test("cloud buys leave the sleeve buyer's early-phase hold; other kinds and stale holds do not", () => {
  const now = 1_000_000
  assert.equal(sleeveAugHoldFrom({ ts: now - 10_000, cyclePhase: "early", augHold: 50e6 }, now), 50e6)
  assert.equal(sleeveAugHoldFrom({ ts: now - 10_000, cyclePhase: "late", augHold: 50e6 }, now), 0)
  assert.equal(sleeveAugHoldFrom({ ts: now - 300_000, cyclePhase: "early", augHold: 50e6 }, now), 0)
  assert.equal(sleeveAugHoldFrom(null, now), 0)
  assert.equal(holdsCloudFor({ kind: "upgrade", cost: 7e6 }, 40e6, 50e6), true)
  assert.equal(holdsCloudFor({ kind: "cloud", cost: 7e6 }, 60e6, 50e6), false)
  assert.equal(holdsCloudFor({ kind: "program", cost: 7e6 }, 10e6, 50e6), false)
  assert.equal(holdsCloudFor({ kind: "home", cost: 7e6 }, 10e6, 50e6), false)
  assert.equal(holdsCloudFor({ kind: "upgrade", cost: 7e6 }, 10e6, 0), false)
})

const base = { spendable: 0, hasTor: true, homeRam: 512, homeRamTarget: 512, homeRamCost: 1, cloud: [], cloudLimit: 25 }

test("saves for TOR before anything else", () => {
  assert.equal(chooseCapitalAction({ ...base, hasTor: false, spendable: 100 }).kind, "save")
  assert.equal(chooseCapitalAction({ ...base, hasTor: false, spendable: 200e3 }).kind, "tor")
})
test("port openers wait until a server within reach needs that many ports", () => {
  const programs = [{ name: "BruteSSH.exe", owned: true, cost: 0 }, { name: "FTPCrack.exe", owned: true, cost: 0 },
    { name: "relaySMTP.exe", owned: true, cost: 0 }, { name: "DarkscapeNavigator.exe", owned: true, cost: 0 },
    { name: "HTTPWorm.exe", owned: false, cost: 3e7 }, { name: "SQLInject.exe", owned: false, cost: 2.5e8 }, { name: "Formulas.exe", owned: false, cost: 5e9 }]
  assert.equal(chooseCapitalAction({ ...base, programs, spendable: 3e7, portsNeeded: 4 }).name, "HTTPWorm.exe")
  // Three ports cover everything near: HTTPWorm and SQLInject are skipped, Formulas still counts.
  const held = chooseCapitalAction({ ...base, programs, spendable: 3e7, portsNeeded: 3, incomePerSec: 2e7 })
  assert.equal(held.cost, 5e9)
  const servers = [{ rooted: false, required: 70, ports: 3 }, { rooted: false, required: 400, ports: 4 }, { rooted: true, required: 10, ports: 5 }]
  assert.equal(portsUseful(servers, 64), 3)
  assert.equal(portsUseful(servers, 320), 4)
})

test("buys programs strictly in order", () => {
  const programs = [{ name: "a", owned: true, cost: 0 }, { name: "b", owned: false, cost: 50 }, { name: "c", owned: false, cost: 10 }]
  assert.deepEqual(chooseCapitalAction({ ...base, programs, spendable: 50 }), { kind: "program", name: "b", cost: 50 })
  assert.equal(chooseCapitalAction({ ...base, programs, spendable: 49 }), null)
})
test("nothing outranks the home RAM floor", () => {
  const input = { ...base, homeRam: 64, homeRamCost: 1000, cloudQuotes: [{ ram: 8, cost: 1 }], spendable: 100 }
  assert.equal(chooseCapitalAction(input).reason, "home RAM floor")
  assert.equal(chooseCapitalAction({ ...input, homeRam: 128 }).kind, "cloud")
})
test("home RAM precedes cloud RAM until its target", () => {
  const input = { ...base, homeRam: 256, homeRamCost: 100, cloudQuotes: [{ ram: 8, cost: 1 }] }
  assert.equal(chooseCapitalAction({ ...input, spendable: 100 }).kind, "home")
  assert.equal(chooseCapitalAction({ ...input, spendable: 99 }).kind, "cloud")
})
test("holds cloud buying when the next priority is within reach", () => {
  const input = { ...base, homeRam: 256, homeRamCost: 1000, cloudQuotes: [{ ram: 8, cost: 1 }], spendable: 100 }
  assert.equal(chooseCapitalAction({ ...input, incomePerSec: 10 }).kind, "save")
  assert.equal(chooseCapitalAction({ ...input, incomePerSec: 1 }).kind, "cloud")
})
test("cloud buys the largest size within the budget fraction", () => {
  const cloudQuotes = [{ ram: 8, cost: 10 }, { ram: 16, cost: 20 }, { ram: 32, cost: 40 }]
  assert.deepEqual(chooseCapitalAction({ ...base, cloudQuotes, spendable: 50 }), { kind: "cloud", ram: 16, cost: 20 })
  assert.equal(chooseCapitalAction({ ...base, cloudQuotes, spendable: 10 }), null)
})
test("full slots upgrade the smallest affordable server", () => {
  const upgradeQuotes = [{ host: "big", fromRam: 64, toRam: 128, cost: 5 }, { host: "small", fromRam: 8, toRam: 16, cost: 9 }]
  const action = chooseCapitalAction({ ...base, cloud: ["big", "small"], cloudLimit: 2, upgradeQuotes, spendable: 100 })
  assert.equal(action.host, "small")
  assert.equal(chooseCapitalAction({ ...base, cloud: ["big", "small"], cloudLimit: 2, upgradeQuotes, spendable: 1 }), null)
})
test("starts the first waiting script that fits", () => {
  const scripts = [{ name: "done", running: true, ram: 1 }, { name: "large", running: false, ram: 30 }, { name: "small", running: false, ram: 3 }]
  assert.equal(nextScriptToStart(scripts, 5), "small")
  assert.equal(nextScriptToStart(scripts, 2), null)
})

test("MCP is started directly only when the steward cannot fit beside its hold", () => {
  const at = { mcpRunning: false, stewardRunning: false, freeRam: 23.05, mcpRam: 16.95, stewardRam: 7.35 }
  assert.equal(mcpNeedsDirectStart(at), true)
  assert.equal(mcpNeedsDirectStart({ ...at, freeRam: 30 }), false) // the steward fits and does the recovery
  assert.equal(mcpNeedsDirectStart({ ...at, freeRam: 16 }), false)
  assert.equal(mcpNeedsDirectStart({ ...at, stewardRunning: true }), false)
  assert.equal(mcpNeedsDirectStart({ ...at, mcpRunning: true }), false)
})

test("BN10 cloud shape: 15 slots, half max RAM and 5x prices still fill, then upgrade the smallest", () => {
  // Game: price = ram x 55000 x 5 x 1.1^(log2(ram) - 6 if above 64), limit round(25 x 0.6), max RAM 524288.
  const cost = ram => ram * 55000 * 5 * Math.pow(1.1, Math.max(0, Math.log2(ram) - 6))
  const quotes = []
  for (let ram = 8; ram <= 524288; ram *= 2) quotes.push({ ram, cost: cost(ram) })
  const early = chooseCapitalAction({ ...base, homeRam: 512, cloudLimit: 15, cloudQuotes: quotes, spendable: 5e6 })
  assert.deepEqual(early, { kind: "cloud", ram: 8, cost: 8 * 275000 })
  const full = Array.from({ length: 15 }, (_, i) => `w${i}`)
  const upgradeQuotes = [{ host: "w0", fromRam: 8, toRam: 16, cost: cost(16) - cost(8) }, { host: "w1", fromRam: 64, toRam: 128, cost: cost(128) - cost(64) }]
  assert.equal(chooseCapitalAction({ ...base, homeRam: 512, cloud: full, cloudLimit: 15, cloudQuotes: quotes, upgradeQuotes, spendable: 1e9 }).host, "w0")
  assert.equal(chooseCapitalAction({ ...base, homeRam: 512, cloud: full, cloudLimit: 15, cloudQuotes: quotes, upgradeQuotes: [], spendable: 1e9 }), null)
})

test("cloud buying stops while MCP leaves RAM idle", () => {
  const input = { spendable: 1e9, hasTor: true, homeRam: 512, homeRamTarget: 512, cloud: ["a"], cloudLimit: 1, upgradeQuotes: [{ host: "a", fromRam: 8, toRam: 16, cost: 1e3 }] }
  assert.equal(chooseCapitalAction({ ...input, ramUtilization: 0.04 }), null)
  assert.equal(chooseCapitalAction({ ...input, ramUtilization: 0.8 }).kind, "upgrade")
  assert.equal(chooseCapitalAction({ ...input, ramUtilization: 0.04, cloudDemandFloor: 0 }).kind, "upgrade")
})

test("cloudDemandFloorFor: one fixed floor unless the policy sets a late floor", () => {
  assert.deepEqual(cloudDemandFloorFor({}, 5), { floor: 0.5, phase: "fixed" })
  assert.deepEqual(cloudDemandFloorFor({ cloudDemandFloor: 0 }, 5), { floor: 0, phase: "fixed" })
})
test("cloudDemandFloorFor: early floor until earlyCycleHours, then the late floor", () => {
  const policy = { cloudDemandFloor: 0, lateCloudDemandFloor: 0.5, earlyCycleHours: 1.5 }
  assert.deepEqual(cloudDemandFloorFor(policy, 0.2), { floor: 0, phase: "early" })
  assert.deepEqual(cloudDemandFloorFor(policy, 1.49), { floor: 0, phase: "early" })
  assert.deepEqual(cloudDemandFloorFor(policy, 1.5), { floor: 0.5, phase: "late" })
  assert.deepEqual(cloudDemandFloorFor({ cloudDemandFloor: 0, lateCloudDemandFloor: 0.5 }, 2), { floor: 0.5, phase: "late" })
})
test("late floor stops cloud buying when MCP barely uses its RAM", () => {
  const input = { ...base, spendable: 1e12, cloud: ["a"], cloudLimit: 25, cloudQuotes: [{ ram: 8, cost: 1 }], upgradeQuotes: [{ host: "a", fromRam: 8, toRam: 16, cost: 1 }], ramUtilization: 0.002 }
  const late = cloudDemandFloorFor({ cloudDemandFloor: 0, lateCloudDemandFloor: 0.5 }, 3).floor
  assert.equal(chooseCapitalAction({ ...input, cloudDemandFloor: late }), null)
  assert.notEqual(chooseCapitalAction({ ...input, cloudDemandFloor: 0 }), null)
})

test("home RAM needs demand, not just a size target", () => {
  // 2026-11-10: home 65.5TB -> 131TB for $4.74t at 0.23% use. Same input must now buy nothing for home.
  const input = { ...base, homeRam: 65536, homeRamTarget: 262144, homeRamCost: 4.74e12, spendable: 5e12, homeDemand: 0.0023 }
  assert.equal(chooseCapitalAction(input), null)
  assert.equal(chooseCapitalAction({ ...input, homeDemand: 0.6 }).kind, "home")
  assert.equal(chooseCapitalAction({ ...input, homeDemand: 0.3, homeDemandFloor: 0.25 }).kind, "home")
})
test("idle home RAM does not hold cash back from cloud either", () => {
  const input = { ...base, homeRam: 256, homeRamTarget: 1024, homeRamCost: 1000, cloudQuotes: [{ ram: 8, cost: 1 }], spendable: 100, incomePerSec: 10, homeDemand: 0.1 }
  assert.equal(chooseCapitalAction(input).kind, "cloud")
})
test("below the home RAM floor demand is not needed", () => {
  const input = { ...base, homeRam: 64, homeRamTarget: 512, homeRamCost: 50, spendable: 100, homeDemand: 0 }
  assert.equal(chooseCapitalAction(input).kind, "home")
})

test("lateCycleLimit: no extra limit early, 1% of cash late, nothing for what an install wipes", () => {
  assert.deepEqual(lateCycleLimit({ hoursSinceInstall: 1, cash: 5e12 }), { phase: "early", limit: Infinity })
  assert.deepEqual(lateCycleLimit({ hoursSinceInstall: 2, cash: 5e12 }), { phase: "late", limit: 5e10 })
  assert.deepEqual(lateCycleLimit({ hoursSinceInstall: 2, cash: 5e12, lostAtInstall: true }), { phase: "late", limit: 0 })
  assert.equal(lateCycleLimit({ policy: { earlyCycleHours: 3, lateSpendFraction: 0.05 }, hoursSinceInstall: 2, cash: 100 }).phase, "early")
  assert.equal(lateCycleLimit({ policy: { lateSpendFraction: 0.05 }, hoursSinceInstall: 2, cash: 100 }).limit, 5)
})
test("late in a cycle home RAM is held to the spend limit even with demand", () => {
  const input = { ...base, homeRam: 65536, homeRamTarget: 262144, homeRamCost: 4.74e12, spendable: 5e12, homeDemand: 0.9 }
  assert.equal(chooseCapitalAction({ ...input, homeSpendLimit: 5e10 }), null)
  assert.equal(chooseCapitalAction({ ...input, homeSpendLimit: Infinity }).kind, "home")
  assert.equal(chooseCapitalAction({ ...input, homeRam: 64, homeRamCost: 1e3, homeSpendLimit: 0 }).kind, "home")
})
test("a starved MCP gets the cheapest cloud server that holds one batch, in any phase", () => {
  const quotes = [{ ram: 32, cost: 1.8e6 }, { ram: 64, cost: 3.5e6 }, { ram: 128, cost: 7e6 }]
  // Saving for a program within the window and a late-phase floor would both hold cloud buying.
  const input = { ...base, cloud: [], cloudLimit: 15, cloudQuotes: quotes, spendable: 5e6, incomePerSec: 1e5,
    programs: [{ name: "HTTPWorm.exe", owned: false, cost: 3e7 }], ramUtilization: 0, cloudDemandFloor: 0.5,
    homeRam: 256, homeRamTarget: 512, homeRamCost: 1e9, homeDemand: 0.1 }
  assert.notEqual(chooseCapitalAction(input)?.kind, "cloud")
  const buy = chooseCapitalAction({ ...input, mcpStarvedRam: 42 })
  assert.equal(buy.kind, "cloud")
  assert.equal(buy.ram, 64)
  const short = chooseCapitalAction({ ...input, mcpStarvedRam: 42, spendable: 1e6 })
  assert.equal(short.kind, "save")
  assert.equal(short.reason, "cloud RAM for MCP")
  // No free slot: the usual rules apply.
  assert.notEqual(chooseCapitalAction({ ...input, mcpStarvedRam: 42, cloud: Array(15).fill("s"), cloudLimit: 15 })?.reason, "MCP starved")
})

test("home RAM for a blocked MCP ignores the late cap and outranks cloud", () => {
  const input = { ...base, homeRam: 128, homeRamTarget: 262144, homeRamCost: 1.5e8, spendable: 1.57e8, homeDemand: 1.8, homeSpendLimit: 1.5e6 }
  assert.equal(chooseCapitalAction(input), null)
  assert.equal(chooseCapitalAction({ ...input, mcpBlocked: true }).kind, "home")
  const short = chooseCapitalAction({ ...input, mcpBlocked: true, spendable: 1e7 })
  assert.equal(short.kind, "save")
  assert.equal(short.reason, "home RAM for MCP")
})

test("a waiting resident that does not fit makes home RAM needed, within the late limit", () => {
  const scripts = [{ name: "hud.js", running: false, ram: 40 }, { name: "small.js", running: false, ram: 2 }, { name: "big.js", running: true, ram: 90 }]
  assert.deepEqual(blockedResidents(scripts, 10), ["hud.js"])
  assert.deepEqual(blockedResidents(scripts, 50), [])
  const input = { ...base, homeRam: 512, homeRamTarget: 262144, homeRamCost: 4.8e8, spendable: 1e9, homeDemand: 0.3 }
  assert.equal(chooseCapitalAction(input), null)
  assert.equal(chooseCapitalAction({ ...input, homeBlocked: true }).kind, "home")
  assert.equal(chooseCapitalAction({ ...input, homeBlocked: true, homeSpendLimit: 1e7 }), null)
})

test("after The Red Pill: TOR and all five port openers come first, whatever portsNeeded says (BN8, 2026-12-12)", () => {
  const cheapHome = { ...base, homeRam: 64, homeRamTarget: 512, homeRamCost: 1e6, homeRamFloor: 128 }
  // No TOR: TOR outranks the home RAM floor.
  assert.equal(chooseCapitalAction({ ...cheapHome, hasTor: false, spendable: 3e8, endgame: true }).kind, "tor")
  const programs = [
    { name: "BruteSSH.exe", owned: true, cost: 5e5 }, { name: "FTPCrack.exe", owned: true, cost: 1.5e6 },
    { name: "relaySMTP.exe", owned: true, cost: 5e6 }, { name: "DarkscapeNavigator.exe", owned: true, cost: 5e5 },
    { name: "HTTPWorm.exe", owned: true, cost: 3e7 }, { name: "SQLInject.exe", owned: false, cost: 2.5e8 },
  ]
  // portsNeeded 0 would hold SQLInject back in a normal cycle; after the pill it is bought.
  assert.deepEqual(chooseCapitalAction({ ...cheapHome, programs, spendable: 3e8, portsNeeded: 0, endgame: true }),
    { kind: "program", name: "SQLInject.exe", cost: 2.5e8, reason: "World Daemon" })
  // Short of cash: save for it rather than buy home RAM.
  const short = chooseCapitalAction({ ...cheapHome, programs, spendable: 2e8, portsNeeded: 0, endgame: true })
  assert.equal(short.kind, "save")
  assert.match(short.reason, /SQLInject/)
  // Without endgame the same inputs buy home RAM (the floor) as before.
  assert.equal(chooseCapitalAction({ ...cheapHome, programs, spendable: 2e8, portsNeeded: 0 }).kind, "home")
  // All five owned: back to the normal rules (DarkscapeNavigator is not an opener, so its absence does not count).
  const all = programs.map((p) => ({ ...p, owned: p.name !== "DarkscapeNavigator.exe" }))
  assert.equal(endgameProgramAction({ spendable: 1e9, hasTor: true, programs: all }), null)
})

test("The Red Pill counts as installed only when owned and not queued", () => {
  const reset = { lastAugReset: 5000, lastNodeReset: 1000 }
  const run = { resetAt: 5000, nodeResetAt: 1000 }
  assert.equal(redPillInstalled({ ok: true, ...run, owned: ["The Red Pill"], queued: [] }, reset), true)
  assert.equal(redPillInstalled({ ok: true, ...run, owned: ["The Red Pill"], queued: ["The Red Pill"] }, reset), false)
  assert.equal(redPillInstalled({ ok: true, ...run, owned: ["BitWire"], queued: [] }, reset), false)
  assert.equal(redPillInstalled(null, reset), false)
})

test("a readiness file from an earlier run or cycle does not count: BN8's Red Pill read in BN9 (2026-12-12)", () => {
  // BN8's last file: the pill installed; BN9 entered at 14:29 reset both stamps.
  const bn8File = { ok: true, resetAt: 1765544400000, nodeResetAt: 1765400000000, owned: ["The Red Pill", "BitWire"], queued: [] }
  const bn9 = { lastAugReset: 1765549790000, lastNodeReset: 1765549790000 }
  assert.equal(readinessCurrent(bn8File, bn9), false)
  assert.equal(redPillInstalled(bn8File, bn9), false)
  // Same cycle stamp but another node (nodeResetAt differs): stale.
  assert.equal(redPillInstalled({ ...bn8File, resetAt: bn9.lastAugReset }, bn9), false)
  // No stamp, or no reset info: not proven current.
  assert.equal(redPillInstalled({ ...bn8File, resetAt: undefined }, bn9), false)
  assert.equal(redPillInstalled(bn8File, null), false)
  assert.equal(redPillInstalled(bn8File), false)
  // A file without nodeResetAt still counts when its cycle stamp matches.
  assert.equal(redPillInstalled({ ...bn8File, nodeResetAt: undefined }, { lastAugReset: bn8File.resetAt, lastNodeReset: 1 }), true)
  // Written in this run and cycle: counts.
  assert.equal(redPillInstalled(bn8File, { lastAugReset: bn8File.resetAt, lastNodeReset: bn8File.nodeResetAt }), true)
})

test("homeHoldFiles: fresh statuses hold their homeHoldGb; stale, missing or unlisted hold nothing", () => {
  const now = 1_000_000
  const policy = { homeHoldFiles: ["stanek_manager_status.json"] }
  assert.equal(homeHoldFrom(policy, { "stanek_manager_status.json": { ts: now - 1000, homeHoldGb: 47.9 } }, now), 47.9)
  assert.equal(homeHoldFrom(policy, { "stanek_manager_status.json": { ts: now - 600_000, homeHoldGb: 47.9 } }, now), 0)
  assert.equal(homeHoldFrom(policy, { "stanek_manager_status.json": null }, now), 0)
  assert.equal(homeHoldFrom({}, { "stanek_manager_status.json": { ts: now, homeHoldGb: 9 } }, now), 0)
  assert.equal(homeHoldFrom(policy, { "stanek_manager_status.json": { ts: now, homeHoldGb: -3 } }, now), 0)
})
