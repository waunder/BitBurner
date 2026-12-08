/**
 * Estimate-only stock earner for BN8's 32GB start. 2026-12-07.
 * stock_pre4s.js without any 4S call (read, forecast, volatility or purchase), so it is smaller. It never
 * buys 4S: that stays with stock_pre4s.js. Once home has handoverHomeRam GB (config, default 128) and room, this
 * script replaces itself with it (ns.spawn, so the two never run together; about 2.2GB of this script's RAM).
 * Run one stock script, never two.
 * Same config, status and liquidate files as the others. Long only. Needs WSE and TIX API access (free in BN8).
 * Not in startup and not yet run against the game.
 * @param {NS} ns
 */
import { decide, shouldLiquidate, holdingsValue, DEFAULT_STOCK_CONFIG, COMMISSION } from "./stock_engine_logic.js"
import { marketView } from "./stock_pre4s_logic.js"

const CONFIG = "stock_config.json"
const STATUS = "stock_engine_status.json"
const REQUEST = "stock_liquidate.txt"
const READINESS = "augmentation_readiness.json"
const SELF = "stock_early.js"
const NEXT = "stock_pre4s.js"

function readJson(ns, file) {
  try { return JSON.parse(ns.read(file)) } catch { return null }
}

// True when home is large enough and stock_pre4s.js fits once this script is gone.
function handoverDue(ns, config) {
  const max = ns.getServerMaxRam("home")
  if (max < (config.handoverHomeRam ?? 128)) return false
  const need = ns.getScriptRam(NEXT, "home")
  return need > 0 && max - ns.getServerUsedRam("home") + ns.getScriptRam(SELF, "home") >= need
}

function readRaw(ns) {
  return ns.stock.getSymbols().map((sym) => {
    const [shares, avg] = ns.stock.getPosition(sym)
    return {
      sym, shares, avg, price: ns.stock.getPrice(sym),
      ask: ns.stock.getAskPrice(sym), bid: ns.stock.getBidPrice(sym), maxShares: ns.stock.getMaxShares(sym),
    }
  })
}

export async function main(ns) {
  ns.disableLog("ALL")
  const realized = { gain: 0, trades: 0, since: Date.now() }
  let history = {}
  while (true) {
    const config = { ...DEFAULT_STOCK_CONFIG, ...(readJson(ns, CONFIG) || {}) }
    const status = { ts: Date.now(), enabled: config.enabled, trade: config.trade, mode: "off", source: "estimate", realized }
    // Held shares stay; stock_pre4s.js rebuilds price history and does not sell on a missing estimate.
    if (config.enabled && handoverDue(ns, config)) {
      ns.spawn(NEXT, { threads: 1, spawnDelay: 500 })
      return
    }
    if (config.enabled && ns.stock.hasTixApiAccess()) {
      try {
        const verdict = readJson(ns, READINESS)?.advice?.verdict
        const requestTs = Number(ns.read(REQUEST)) || 0
        const liq = shouldLiquidate({ verdict, requestTs, now: Date.now(), resetAt: ns.getResetInfo().lastAugReset })
        const view = marketView({ raw: readRaw(ns), history, has4S: false, config: config.estimate })
        history = view.history
        const orders = decide({ stocks: view.stocks, cash: ns.getServerMoneyAvailable("home"), config, liquidate: liq.liquidate })
        status.ready = `${view.ready}/${view.stocks.length}`
        status.mode = liq.liquidate ? `liquidating: ${liq.why}` : view.ready ? "trading" : "collecting price history"
        status.orders = { sells: orders.sells.length, buys: orders.buys.length }
        if (config.trade) {
          for (const o of orders.sells) {
            const s = view.stocks.find((x) => x.sym === o.sym)
            const price = ns.stock.sellStock(o.sym, o.shares)
            if (price > 0) {
              realized.gain += o.shares * (price - s.avg) - 2 * COMMISSION
              realized.trades += 1
            }
          }
          for (const o of orders.buys) ns.stock.buyStock(o.sym, o.shares)
        }
        const after = view.stocks.map((s) => {
          const [shares, avg] = ns.stock.getPosition(s.sym)
          return { ...s, shares, avg }
        })
        status.holdings = after.filter((s) => s.shares > 0)
          .map((s) => ({ sym: s.sym, shares: s.shares, avg: s.avg, bid: s.bid, forecast: Number(s.forecast.toFixed(3)) }))
        status.holdingsValue = holdingsValue(after)
      } catch (error) {
        status.mode = `market read failed: ${String(error).slice(0, 200)}`
      }
    } else if (config.enabled) {
      status.mode = "no market access"
    }
    status.cash = ns.getServerMoneyAvailable("home")
    status.holdingsValue = status.holdingsValue || 0
    status.netWorth = status.cash + status.holdingsValue
    ns.write(STATUS, JSON.stringify(status), "w")
    if (ns.stock.hasTixApiAccess()) await ns.stock.nextUpdate()
    else await ns.sleep(10000)
  }
}
