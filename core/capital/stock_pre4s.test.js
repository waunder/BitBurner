import { test } from "node:test"
import assert from "node:assert/strict"
import { marketView } from "./stock_pre4s_logic.js"
import { main } from "./stock_pre4s.js"
import { main as earlyMain } from "./stock_early.js"
import { readFileSync } from "node:fs"

// The game's RAM count charges 25GB for any identifier "window" or "document" in a script or its imports
// (2026-12-08: stock_pre4s.js measured 52.3GB in a copy, 25GB of it "window (dom)", from a config key).
test("no stock script or import names window or document (25GB each in the game's RAM count)", () => {
  for (const file of ["stock_pre4s.js", "stock_early.js", "stock_pre4s_logic.js", "stock_estimate_logic.js", "stock_engine_logic.js"]) {
    const code = readFileSync(new URL(`./${file}`, import.meta.url), "utf8").replace(/\/\*[\s\S]*?\*\//g, "").replace(/\/\/.*$/gm, "")
    assert.doesNotMatch(code, /\b(window|document)\b/, file)
  }
})

const raw = (price, o) => ({ sym: "A", price, ask: price, bid: price, maxShares: 1e9, shares: 0, avg: 0, ...o })

test("no estimate yet reads as neutral", () => {
  const { stocks, ready } = marketView({ raw: [raw(100)], history: {}, has4S: false })
  assert.equal(ready, 0)
  assert.equal(stocks[0].forecast, 0.5)
  assert.equal(stocks[0].volatility, 0)
})

test("a rising price becomes a high forecast", () => {
  let history = {}
  let view
  for (let i = 0; i < 30; i++) {
    view = marketView({ raw: [raw(100 * 1.01 ** i)], history, has4S: false })
    history = view.history
  }
  assert.equal(view.ready, 1)
  assert.ok(view.stocks[0].forecast > 0.9)
  assert.ok(Math.abs(view.stocks[0].volatility - 0.01) < 1e-9)
})

test("with 4S the game's values pass through", () => {
  const { stocks } = marketView({ raw: [raw(100, { forecast: 0.4, volatility: 0.02 })], history: {}, has4S: true })
  assert.equal(stocks[0].forecast, 0.4)
  assert.equal(stocks[0].volatility, 0.02)
})

// A stand-in for ns: one rising stock, `updates` market updates, then the loop is stopped.
function fakeNs({ updates, files }) {
  const state = { cash: 250e6, shares: 0, avg: 0, price: 100, tick: 0, written: null }
  const never = () => { throw new Error("4S call without 4S") }
  const ns = {
    disableLog() {},
    read: (f) => files[f] || "",
    write: (f, text) => { state.written = JSON.parse(text) },
    getServerMoneyAvailable: () => state.cash,
    getResetInfo: () => ({ lastAugReset: 0 }),
    getServerMaxRam: () => 32, getServerUsedRam: () => 22, getScriptRam: (f) => (f === "stock_pre4s.js" ? 27.3 : 22),
    spawn: (f) => { state.spawned = f },
    stock: {
      hasTixApiAccess: () => true, has4SDataTixApi: () => false, getForecast: never, getVolatility: never,
      getConstants: () => ({ MarketDataTixApi4SCost: 25e9 }),
      getSymbols: () => ["A"], getPosition: () => [state.shares, state.avg], getMaxShares: () => 1e9,
      getPrice: () => state.price, getAskPrice: () => state.price, getBidPrice: () => state.price,
      buyStock: (s, n) => { state.cash -= n * state.price + 100e3; state.shares += n; state.avg = state.price; return state.price },
      sellStock: (s, n) => { state.cash += n * state.price - 100e3; state.shares -= n; return state.price },
      nextUpdate: async () => {
        if (++state.tick >= updates) throw new Error("stop")
        state.price *= 1.01
      },
    },
  }
  return { ns, state }
}

const on = { "stock_config.json": JSON.stringify({ enabled: true, trade: true, minOrder: 10e6 }) }

test("the script collects history, then buys on the estimate without any 4S call", async () => {
  const { ns, state } = fakeNs({ updates: 30, files: on })
  await assert.rejects(main(ns), /stop/)
  assert.equal(state.written.source, "estimate")
  assert.equal(state.written.mode, "trading")
  assert.ok(state.shares > 0)
  assert.ok(state.written.netWorth > 250e6)
})

test("the script sells everything when the advisor says install", async () => {
  const files = { ...on }
  const { ns, state } = fakeNs({ updates: 40, files })
  const next = ns.stock.nextUpdate
  ns.stock.nextUpdate = async () => {
    if (state.tick === 30) files["augmentation_readiness.json"] = JSON.stringify({ advice: { verdict: "install" } })
    await next()
  }
  await assert.rejects(main(ns), /stop/)
  assert.equal(state.shares, 0)
  assert.equal(state.written.holdingsValue, 0)
})

test("4S is bought on net worth by selling positions", async () => {
  const { ns, state } = fakeNs({ updates: 31, files: on })
  let owned = false
  ns.stock.has4SDataTixApi = () => owned
  ns.stock.getForecast = () => 0.7
  ns.stock.getVolatility = () => 0.01
  ns.stock.purchase4SMarketDataTixApi = () => {
    if (state.cash < 25e9) return false
    state.cash -= 25e9
    return (owned = true)
  }
  const next = ns.stock.nextUpdate
  ns.stock.nextUpdate = async () => {
    await next()
    if (state.tick === 30) state.price *= 1000 // the held shares are now worth far more than 3 x $25b
  }
  await assert.rejects(main(ns), /stop/)
  assert.equal(owned, true)
  assert.equal(state.written.source, "4S")
  assert.ok(state.written.realized.trades > 0)
})

test("the estimate-only script buys and sells without touching 4S at all", async () => {
  const files = { ...on }
  const { ns, state } = fakeNs({ updates: 40, files })
  ns.stock.has4SDataTixApi = ns.stock.getConstants = () => { throw new Error("4S touched") }
  const next = ns.stock.nextUpdate
  let held = 0
  ns.stock.nextUpdate = async () => {
    if (state.tick === 30) {
      held = state.shares
      files["augmentation_readiness.json"] = JSON.stringify({ advice: { verdict: "install" } })
    }
    await next()
  }
  await assert.rejects(earlyMain(ns), /stop/)
  assert.ok(held > 0)
  assert.equal(state.shares, 0)
  assert.equal(state.written.source, "estimate")
})

test("the estimate-only script hands over once home is large enough, and stops", async () => {
  const { ns, state } = fakeNs({ updates: 5, files: on })
  ns.getServerMaxRam = () => 128
  await earlyMain(ns)
  assert.equal(state.spawned, "stock_pre4s.js")
  assert.equal(state.tick, 0)
})

test("no handover while home has no room for the larger script", async () => {
  const { ns, state } = fakeNs({ updates: 5, files: on })
  ns.getServerMaxRam = () => 128
  ns.getServerUsedRam = () => 125
  await assert.rejects(earlyMain(ns), /stop/)
  assert.equal(state.spawned, undefined)
})
