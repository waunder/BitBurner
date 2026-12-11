/**
 * Stock earner that works before 4S data (BN8, where stocks are the only income). 2026-12-07.
 * stock_engine.js trades only with 4S; this trades on forecasts estimated from price history until 4S is owned,
 * then on the real ones. Run one of the two, never both. Same config, status and liquidate files, so the
 * install guard and the advisor read it unchanged. Needs WSE and TIX API access already (free in BN8).
 * Long only. For BN8 only (4S price assumed at base). About 27.3GB by the game's RAM table (computed, not measured).
 * Only in the draft bn8 profile; not yet run against the game.
 * @param {NS} ns
 */
import { decide, accessPurchase, shouldLiquidate, holdingsValue, DEFAULT_STOCK_CONFIG, COMMISSION } from "./stock_engine_logic.js"
import { marketView } from "./stock_pre4s_logic.js"

const CONFIG = "stock_config.json"
const STATUS = "stock_engine_status.json"
const REQUEST = "stock_liquidate.txt"
const READINESS = "augmentation_readiness.json"

function readJson(ns, file) {
  try { return JSON.parse(ns.read(file)) } catch { return null }
}

// BN8 leaves the 4S price at its base; ns.getBitNodeMultipliers would cost 4GB of a 32GB start to learn that.
function cost4S(ns) {
  return ns.stock.getConstants().MarketDataTixApi4SCost
}

function readRaw(ns, has4S) {
  return ns.stock.getSymbols().map((sym) => {
    const [shares, avg] = ns.stock.getPosition(sym)
    const s = {
      sym, shares, avg, price: ns.stock.getPrice(sym),
      ask: ns.stock.getAskPrice(sym), bid: ns.stock.getBidPrice(sym), maxShares: ns.stock.getMaxShares(sym),
    }
    if (has4S) Object.assign(s, { forecast: ns.stock.getForecast(sym), volatility: ns.stock.getVolatility(sym) })
    return s
  })
}

export async function main(ns) {
  ns.disableLog("ALL")
  const realized = { gain: 0, trades: 0, since: Date.now() }
  let history = {}
  const sell = (s, shares) => {
    const price = ns.stock.sellStock(s.sym, shares)
    if (price > 0) {
      realized.gain += shares * (price - s.avg) - 2 * COMMISSION
      realized.trades += 1
    }
  }
  while (true) {
    const config = { ...DEFAULT_STOCK_CONFIG, ...(readJson(ns, CONFIG) || {}) }
    const status = { ts: Date.now(), enabled: config.enabled, trade: config.trade, mode: "off", realized }
    if (config.enabled && ns.stock.hasTixApiAccess()) {
      try {
        const readiness = readJson(ns, READINESS)
        const verdict = readiness?.advice?.verdict
        const requestTs = Number(ns.read(REQUEST)) || 0
        const liq = shouldLiquidate({ verdict, requestTs, now: Date.now(), resetAt: ns.getResetInfo().lastAugReset,
          endgame: readiness?.advice?.endgame, readinessTs: Number(readiness?.ts) || 0 })
        let has4S = ns.stock.has4SDataTixApi()
        // 4S is judged on net worth: positions keep most of it invested, so cash alone would only get there at
        // about ten times as much. When it is worth buying, sell everything and buy in the same update.
        const held = has4S ? [] : readRaw(ns, false)
        const access = accessPurchase({ cash: ns.getServerMoneyAvailable("home") + holdingsValue(held), costs: { api: has4S ? 0 : cost4S(ns) }, config })
        status.access = access.why
        if (access.buy && config.trade && !liq.liquidate) {
          for (const s of held) if (s.shares > 0) sell(s, s.shares)
          has4S = ns.stock.purchase4SMarketDataTixApi()
        }
        const view = marketView({ raw: readRaw(ns, has4S), history, has4S, config: config.estimate })
        history = view.history
        const orders = decide({ stocks: view.stocks, cash: ns.getServerMoneyAvailable("home"), config, liquidate: liq.liquidate })
        status.source = has4S ? "4S" : "estimate"
        status.ready = `${view.ready}/${view.stocks.length}`
        status.mode = liq.liquidate ? `liquidating: ${liq.why}` : view.ready ? "trading" : "collecting price history"
        status.orders = { sells: orders.sells.length, buys: orders.buys.length }
        if (config.trade) {
          for (const o of orders.sells) sell(view.stocks.find((x) => x.sym === o.sym), o.shares)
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
