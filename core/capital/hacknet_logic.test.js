import test from "node:test"
import assert from "node:assert/strict"
import {
  chooseBuy, chooseBuyHolding, chooseCache, freshRate, homeSaveReserve, paybackHours, playerStudying, sellCount, studyHashPlan,
  studyLevelCost, upgradeGain, DEFAULT_HACKNET_CONFIG,
} from "./hacknet_logic.js"
import { main } from "./hacknet_manager.js"

test("holds capital_manager's home RAM save while it is fresh (BN9 rehearsal 5)", () => {
  const now = 1_000_000
  const saving = { ts: now - 10_000, action: { kind: "save", reason: "home RAM floor", cost: 159e6 } }
  assert.equal(homeSaveReserve(saving, now), 159e6)
  assert.equal(homeSaveReserve({ ...saving, ts: now - 120_000 }, now), 0, "stale status")
  assert.equal(homeSaveReserve({ ...saving, action: { kind: "save", reason: "next program", cost: 5e6 } }, now), 0, "not home")
  assert.equal(homeSaveReserve({ ...saving, action: { kind: "home", cost: 159e6 } }, now), 0, "buying, not saving")
  assert.equal(homeSaveReserve(null, now), 0)
  assert.equal(homeSaveReserve(saving, now, { ...DEFAULT_HACKNET_CONFIG, yieldToHomeSave: false }), 0)
})

test("with the home save held, a purchase that fits only the held cash is not chosen", () => {
  const servers = [{ level: 100, ram: 8, cores: 10, ramUsed: 0, production: 0.44, costs: { level: 100e6, ram: 50e6, core: 80e6 } }]
  const money = 200e6
  assert.ok(chooseBuy({ servers, newServerCost: Infinity, money }, DEFAULT_HACKNET_CONFIG))
  assert.equal(chooseBuy({ servers, newServerCost: Infinity, money: money - 159e6 }, DEFAULT_HACKNET_CONFIG), null)
})

test("while holding the home save, only purchases paying back within paybackWhileHolding use the held cash", () => {
  // server-0 at entry: 0.358 h/s; one RAM step (+7%) for $1m pays back in ~0.16h; a $20m level step in ~2.3h
  const fresh = [{ level: 100, ram: 1, cores: 10, ramUsed: 0, production: 0.358, costs: { level: 20e6, ram: 1e6, core: 50e6 } }]
  const quick = chooseBuyHolding({ servers: fresh, newServerCost: Infinity, money: 30e6, held: 159e6 }, DEFAULT_HACKNET_CONFIG)
  assert.equal(quick.kind, "ram")
  const slow = [{ ...fresh[0], costs: { level: 5e6, ram: 40e6, core: 50e6 } }] // paybacks 1.55h, 1.78h, 2.17h
  assert.equal(chooseBuyHolding({ servers: slow, newServerCost: Infinity, money: 30e6, held: 159e6 }, DEFAULT_HACKNET_CONFIG), null)
  assert.equal(chooseBuyHolding({ servers: slow, newServerCost: Infinity, money: 300e6, held: 0 }, DEFAULT_HACKNET_CONFIG).kind, "level")
})

const server = (over = {}) => ({
  level: 1, ram: 1, cores: 1, ramUsed: 0, production: 0.001,
  costs: { level: 500e3, ram: 200e3, core: 1e6 }, ...over,
})

test("sells whole lots of 4 hashes", () => {
  assert.equal(sellCount(3.9), 0)
  assert.equal(sellCount(17), 4)
  assert.equal(sellCount(NaN), 0)
})

test("upgrade gains follow the hash rate formula", () => {
  const s = server({ level: 10, cores: 3, production: 0.014 })
  assert.ok(Math.abs(upgradeGain(s, "level") - 0.0014) < 1e-12)
  assert.ok(Math.abs(upgradeGain(s, "ram") - 0.014 * 0.07) < 1e-12)
  assert.ok(Math.abs(upgradeGain(s, "core") - 0.002) < 1e-12) // 1.4 -> 1.6 is +1/7
})

test("a fresh server's rate is read off a producing one", () => {
  const s = server({ level: 10, ram: 2, cores: 6, production: 0.0015 * 10 * 1.07 * 2 })
  assert.ok(Math.abs(freshRate([s]) - 0.0015) < 1e-12)
  assert.equal(freshRate([]), 0.001)
})

test("payback in hours", () => {
  // 0.001 hashes/s sells for $250/s; $900k takes one hour.
  assert.ok(Math.abs(paybackHours(900e3, 0.001) - 1) < 1e-9)
  assert.equal(paybackHours(Infinity, 0.001), Infinity)
  assert.equal(paybackHours(100, 0), Infinity)
})

test("buys the first server when affordable, nothing when not", () => {
  assert.equal(chooseBuy({ servers: [], newServerCost: 50e3, money: 200e3 }).kind, "server")
  assert.equal(chooseBuy({ servers: [], newServerCost: 50e3, money: 60e3 }), null)
})

test("picks the soonest payback among upgrades", () => {
  const s = server({ costs: { level: 100e3, ram: 200e3, core: 1e6 } })
  const pick = chooseBuy({ servers: [s], newServerCost: Infinity, money: 1e9 })
  assert.equal(pick.kind, "level")
  assert.equal(pick.index, 0)
})

test("buys nothing past the payback limit or into the reserve", () => {
  const dear = server({ costs: { level: 1e9, ram: 1e9, core: 1e9 } })
  assert.equal(chooseBuy({ servers: [dear], newServerCost: 1e9, money: 1e12 }), null)
  const config = { ...DEFAULT_HACKNET_CONFIG, reserve: 1e9 }
  assert.equal(chooseBuy({ servers: [], newServerCost: 50e3, money: 1e9 }, config), null)
})

// One poll of the script against a stand-in ns; sleep ends the loop.
function standIn(args = []) {
  const calls = { sold: 0, purchased: 0 }
  const owned = []
  let status = null
  const ns = {
    args, disableLog() {}, read: () => "", write: (_f, text) => { status = JSON.parse(text) },
    getServerMoneyAvailable: () => (owned.length ? 0 : 1e6),
    sleep: async () => { throw new Error("stop") },
    hacknet: {
      numNodes: () => owned.length, maxNumNodes: () => 20, hashCapacity: () => 64, numHashes: () => 9,
      getPurchaseNodeCost: () => 50e3,
      purchaseNode: () => { calls.purchased++; owned.push(1); return owned.length - 1 },
      spendHashes: (_n, _t, count) => { calls.sold += count; return true },
      getNodeStats: () => ({ level: 1, ram: 1, cores: 1, ramUsed: 0, production: 0.001 }),
      getLevelUpgradeCost: () => 500e3, getRamUpgradeCost: () => 200e3, getCoreUpgradeCost: () => 1e6,
    },
  }
  return { ns, calls, status: () => status }
}

test("the script sells, buys and reports", async () => {
  const run = standIn()
  await assert.rejects(main(run.ns), /stop/)
  assert.deepEqual(run.calls, { sold: 2, purchased: 1 })
  assert.equal(run.status().servers, 1)
  assert.equal(run.status().soldDollars, 2e6)
})

test("--dry spends nothing", async () => {
  const run = standIn(["--dry"])
  await assert.rejects(main(run.ns), /stop/)
  assert.deepEqual(run.calls, { sold: 0, purchased: 0 })
  assert.equal(run.status().next.kind, "server")
})

test("Improve Studying costs 50 x (level + 1) hashes (game bundle 3.0.2)", () => {
  assert.equal(studyLevelCost(0), 50)
  assert.equal(studyLevelCost(5), 300)
  assert.equal(studyLevelCost(-1), 50)
})

test("sellCount keeps the study reserve unsold", () => {
  assert.equal(sellCount(310, 300), 2)
  assert.equal(sellCount(250, 300), 0)
  assert.equal(sellCount(9), 2)
})

test("playerStudying reads a fresh controller status on Algorithms only", () => {
  const now = 1_000_000
  const status = { ts: now - 5_000, decision: { action: "algorithms" } }
  assert.equal(playerStudying(status, now), true)
  assert.equal(playerStudying({ ...status, ts: now - 600_000 }, now), false, "stale")
  assert.equal(playerStudying({ ...status, decision: { action: "crime" } }, now), false)
  assert.equal(playerStudying(null, now), false)
})

test("studyHashPlan: off by default, saves then buys, asks for cache past capacity, stops at the cap", () => {
  const on = { ...DEFAULT_HACKNET_CONFIG, studyHashes: true, studyMaxLevel: 10 }
  assert.deepEqual(studyHashPlan({ level: 0, hashes: 100, capacity: 320, studying: true }), { reserve: 0, buy: false, needCache: false, cost: 50 })
  assert.deepEqual(studyHashPlan({ level: 2, hashes: 100, capacity: 320, studying: true }, on), { reserve: 150, buy: false, needCache: false, cost: 150 })
  assert.equal(studyHashPlan({ level: 2, hashes: 150, capacity: 320, studying: true }, on).buy, true)
  assert.equal(studyHashPlan({ level: 2, hashes: 150, capacity: 320, studying: false }, on).reserve, 0, "not studying")
  assert.equal(studyHashPlan({ level: 6, hashes: 320, capacity: 320, studying: true }, on).needCache, true)
  assert.equal(studyHashPlan({ level: 10, hashes: 999, capacity: 9999, studying: true }, on).buy, false, "at the cap")
})

test("chooseCache picks the cheapest within the cash share", () => {
  const caches = [{ index: 0, cost: 30e6 }, { index: 1, cost: 10e6 }, { index: 2, cost: Infinity }]
  assert.deepEqual(chooseCache(caches, 100e6), { kind: "cache", index: 1, cost: 10e6 })
  assert.equal(chooseCache(caches, 20e6), null)
})

test("the script buys a study level while the player studies and sells nothing it is saving", async () => {
  const run = standIn()
  let level = 2
  const spends = []
  run.ns.read = (file) => file === "hacknet_config.json" ? JSON.stringify({ studyHashes: true, studyMaxLevel: 10 })
    : file === "player_activity_status.json" ? JSON.stringify({ ts: Date.now(), decision: { action: "algorithms" } }) : ""
  Object.assign(run.ns.hacknet, {
    numHashes: () => (level === 2 ? 200 : 50), hashCapacity: () => 320,
    getHashUpgradeLevel: () => level,
    spendHashes: (name, _t, count) => { spends.push([name, count]); if (name === "Improve Studying") level++; return true },
  })
  await assert.rejects(main(run.ns), /stop/)
  assert.deepEqual(spends, [["Improve Studying", 1]])
  assert.equal(run.status().study.level, 3)
})

test("study hashes off: the script never asks for the study level and sells as before", async () => {
  const run = standIn()
  run.ns.hacknet.getHashUpgradeLevel = () => { throw new Error("must not be called") }
  await assert.rejects(main(run.ns), /stop/)
  assert.deepEqual(run.calls, { sold: 2, purchased: 1 })
})
