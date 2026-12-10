import test from "node:test"
import assert from "node:assert/strict"
import { chooseBuy, freshRate, paybackHours, sellCount, upgradeGain, DEFAULT_HACKNET_CONFIG } from "./hacknet_logic.js"
import { main } from "./hacknet_manager.js"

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
