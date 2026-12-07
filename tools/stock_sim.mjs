// Simulated stock market for BN8 rules before 4S data. Measurement only: nothing here reaches the game.
// Run: node tools/stock_sim.mjs [seeds] [updates]
// Market model copied from bitburner-src "stable" (StockMarket/StockMarket.ts, Stock.ts, data/InitStockMetadata.ts),
// read 2026-12-07. Left out: the player's own trades moving the forecast, the price cap, darknet volatility.
import { recordPrices, estimate } from "../core/capital/stock_estimate_logic.js"
import { decide, COMMISSION } from "../core/capital/stock_engine_logic.js"

// [priceMin, priceMax, mvMin, mvMax, spreadMin, spreadMax, otlkMag, marketCap(e9), b]; mv /100, spread /10 (percent)
const META = [
  [17, 28, 40, 50, 1, 5, 19, 2400], [24, 34, 40, 50, 1, 5, 19, 2400], [12, 25, 70, 80, 1, 6, 13, 1600],
  [10, 25, 65, 75, 1, 5, 12, 1500], [32, 43, 60, 70, 1, 6, 12, 1800], [50, 80, 100, 110, 1, 10, 17, 2000],
  [16, 28, 75, 85, 1, 7, 10, 1900], [29, 36, 120, 130, 1, 10, 16, 2000], [20, 25, 80, 90, 2, 10, 7, 1200],
  [6, 19, 60, 70, 2, 10, 10, 900], [10, 18, 55, 65, 2, 10, 9, 825], [8, 14, 70, 80, 2, 10, 7, 1000],
  [12, 24, 60, 70, 3, 10, 7.5, 800], [16, 29, 50, 60, 2, 10, 10, 900], [8, 17, 55, 65, 3, 10, 6, 640],
  [6, 15, 65, 75, 4, 11, 4.5, 600], [14, 28, 70, 80, 4, 12, 8.5, 705], [12, 30, 55, 65, 4, 10, 10.5, 695],
  [15, 27, 70, 80, 4, 11, 5, 600], [4, 8.5, 240, 260, 5, 12, 1.5, 450], [4.5, 8, 115, 135, 5, 12, 6, 300],
  [2, 7, 50, 70, 3, 10, 1, 180], [4, 8.5, 175, 205, 5, 16, 10, 240], [3, 8, 150, 170, 5, 12, 3, 200],
  [1, 6, 80, 100, 4, 12, 4, 185], [1, 5, 200, 400, 5, 20, 1, 58], [1, 8, 90, 110, 4, 13, 0.5, 60],
  [0.5, 4.5, 70, 80, 6, 10, 1, 45, false], [1.5, 3.5, 100, 275, 6, 14, 0, 30], [0.25, 1.5, 200, 350, 6, 14, 1, 42],
  [0.25, 1.5, 120, 175, 5, 14, 13.5, 100], [15, 30, 70, 80, 3, 10, 8, 360], [12, 24, 50, 70, 2, 10, 11, 420],
]

export function rng(seed) {
  let a = seed >>> 0
  return () => {
    a = (a + 0x6d2b79f5) >>> 0
    let t = Math.imul(a ^ (a >>> 15), 1 | a)
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}

export function createMarket(random) {
  const between = (lo, hi) => lo + Math.floor(random() * (hi - lo + 1))
  const stocks = META.map(([p0, p1, m0, m1, s0, s1, mag, cap, b = true], i) => {
    const price = between(p0 * 1000, p1 * 1000)
    return {
      sym: `S${i}`, price, mv: between(m0, m1) / 100, spread: between(s0, s1) / 10, mag, b,
      magForecast: b ? 50 + mag : 50 - mag,
      maxShares: Math.round((cap * 1e9) / price * 0.2 / 1e5) * 1e5,
    }
  })
  return { stocks, ticks: 75, random }
}

export const trueForecast = (s) => (s.b ? 50 + s.mag : 50 - s.mag) / 100

export function step(market) {
  const { random } = market
  if (--market.ticks <= 0) {
    market.ticks = 75
    for (const s of market.stocks) if (random() < 0.45) { s.b = !s.b; s.magForecast = 100 - s.magForecast }
  }
  const v = random()
  for (const s of market.stocks) {
    const av = (v * s.mv) / 100
    s.price = random() < trueForecast(s) ? s.price * (1 + av) : s.price / (1 + av)
    let change = s.mag * av
    if (s.mag < 5) change = s.mag <= 1 ? 1 : change * 10
    const diff = s.magForecast - trueForecast(s) * 100
    const up = random() < (50 + Math.min(Math.max(diff, -45), 45)) / 100
    s.mag += up === s.b ? change : -change
    if (s.mag < 0) { s.mag = -s.mag; s.b = !s.b }
    s.mag = Math.min(s.mag, 50)
    s.magForecast = Math.min(100, Math.max(0, s.magForecast + (random() < 0.5 ? change / 2 : -change / 2)))
  }
}

const ask = (s) => s.price * (1 + s.spread / 100)
const bid = (s) => s.price * (1 - s.spread / 100)

/**
 * One account trading for `updates` market updates. Returns final net worth if sold at the end.
 * source: "estimate" (price history) or "true" (what 4S would show). shorts: also open short positions.
 */
export function trade({ seed, updates, cash = 250e6, source = "estimate", shorts = false, window = 40, buyAbove = 0.575, sellBelow = 0.5, minOrder, investFraction }) {
  const market = createMarket(rng(seed))
  for (let i = 0; i < 500; i++) step(market) // away from the fresh-market starting forecasts
  const estimateConfig = { window, minMoves: Math.min(20, window) }
  const config = { buyAbove, sellBelow, ...(minOrder && { minOrder }), ...(investFraction && { investFraction }) }
  const positions = new Map() // sym -> {shares, short, entry}
  let history = {}
  const worthOf = (s, p) => (p.short ? p.shares * (2 * p.entry - ask(s)) : p.shares * bid(s)) - COMMISSION
  for (let t = 0; t < updates; t++) {
    history = recordPrices(history, Object.fromEntries(market.stocks.map((s) => [s.sym, s.price])), estimateConfig)
    const seen = []
    for (const s of market.stocks) {
      const e = source === "true" ? { forecast: trueForecast(s), volatility: s.mv / 100 } : estimate(history[s.sym], estimateConfig)
      if (e) seen.push({ s, ...e })
    }
    if (!shorts) {
      const view = seen.map(({ s, forecast, volatility }) => ({ sym: s.sym, forecast, volatility, ask: ask(s), bid: bid(s), maxShares: s.maxShares, shares: positions.get(s.sym)?.shares || 0 }))
      const orders = decide({ stocks: view, cash, config })
      const bySym = new Map(market.stocks.map((s) => [s.sym, s]))
      for (const o of orders.sells) { cash += worthOf(bySym.get(o.sym), positions.get(o.sym)); positions.delete(o.sym) }
      for (const o of orders.buys) {
        const held = positions.get(o.sym)
        cash -= o.cost
        positions.set(o.sym, { shares: (held?.shares || 0) + o.shares, short: false, entry: 0 })
      }
    } else {
      for (const { s, forecast } of seen) {
        const p = positions.get(s.sym)
        if (p && (p.short ? 1 - forecast : forecast) < sellBelow) { cash += worthOf(s, p); positions.delete(s.sym) }
      }
      const ranked = seen.map((x) => ({ ...x, short: x.forecast < 0.5, edge: Math.abs(x.forecast - 0.5) }))
        .filter((x) => 0.5 + x.edge >= buyAbove && !positions.has(x.s.sym))
        .sort((a, b) => b.volatility * b.edge - a.volatility * a.edge)
      let budget = cash * 0.9
      for (const x of ranked) {
        if (budget < 100e6) break
        const price = x.short ? bid(x.s) : ask(x.s)
        const shares = Math.min(x.s.maxShares, Math.floor((budget - COMMISSION) / price))
        const cost = shares * price + COMMISSION
        if (shares <= 0 || cost < 100e6) continue
        positions.set(x.s.sym, { shares, short: x.short, entry: price })
        cash -= cost
        budget -= cost
      }
    }
    step(market)
  }
  for (const s of market.stocks) { const p = positions.get(s.sym); if (p) cash += worthOf(s, p) }
  return cash
}

export function summarize(options, seeds) {
  const results = Array.from({ length: seeds }, (_, i) => trade({ ...options, seed: i + 1 })).sort((a, b) => a - b)
  const at = (q) => results[Math.min(seeds - 1, Math.floor(q * seeds))] / (options.cash ?? 250e6)
  return { p10: at(0.1), median: at(0.5), p90: at(0.9), lost: results.filter((r) => r < (options.cash ?? 250e6)).length / seeds }
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const seeds = Number(process.argv[2]) || 40
  const updates = Number(process.argv[3]) || 600 // 600 updates = 1h at 6s each
  console.log(`start $250m, ${updates} updates, ${seeds} seeds; multiples of start money`)
  const rows = []
  for (const shorts of [false, true]) {
    rows.push({ name: `true forecast${shorts ? " + shorts" : ""}`, options: { source: "true", shorts } })
    for (const window of [20, 40, 70]) {
      for (const [buyAbove, sellBelow] of [[0.575, 0.5], [0.6, 0.5], [0.65, 0.5], [0.6, 0.45]]) {
        rows.push({ name: `window ${window} buy ${buyAbove} sell ${sellBelow}${shorts ? " + shorts" : ""}`, options: { window, buyAbove, sellBelow, shorts } })
      }
    }
  }
  for (const { name, options } of rows) {
    const r = summarize({ ...options, updates }, seeds)
    console.log(`${name.padEnd(48)} p10 ${r.p10.toFixed(2)}  median ${r.median.toFixed(2)}  p90 ${r.p90.toFixed(2)}  lost ${(100 * r.lost).toFixed(0)}%`)
  }
}
