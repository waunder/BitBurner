/**
 * Forecast and volatility estimated from price history (pure). Started 2026-12-07 for BN8: a run starts with
 * WSE and TIX API access but no 4S data ($25b TIX API), and ns.stock.getForecast / getVolatility throw without it.
 * Game rules read from bitburner-src "stable" (StockMarket/StockMarket.ts), 2026-12-07:
 *  - each update a price is multiplied by (1 + a) with the stock's up probability, else divided by (1 + a);
 *    a = v * volatility, v uniform on 0..1 and shared by all stocks in that update.
 *  - every 75 updates each stock has a 45% chance to flip its direction, so old history goes stale.
 * Not wired into stock_engine.js and in no manifest. Not yet run against the game's market.
 */

export const DEFAULT_ESTIMATE_CONFIG = {
  window: 40,        // price moves used for the estimate (under one 75-update market cycle)
  minMoves: 20,      // no estimate before this many
}

/** history: {sym: [price, ...]} oldest first. Adds one price per symbol and keeps window + 1 of them. */
export function recordPrices(history, prices, config) {
  const { window } = { ...DEFAULT_ESTIMATE_CONFIG, ...(config || {}) }
  const next = {}
  for (const [sym, price] of Object.entries(prices)) {
    next[sym] = [...(history?.[sym] || []), price].slice(-(window + 1))
  }
  return next
}

/**
 * {forecast, volatility, moves} from one symbol's prices, or null with too little history.
 * forecast: share of up moves, pulled toward 0.5 by one up and one down (a short run is not certainty).
 * volatility: largest move seen; it approaches the true value from below.
 */
export function estimate(prices, config) {
  const { window, minMoves } = { ...DEFAULT_ESTIMATE_CONFIG, ...(config || {}) }
  const recent = (prices || []).slice(-(window + 1))
  let ups = 0
  let moves = 0
  let volatility = 0
  for (let i = 1; i < recent.length; i++) {
    const before = recent[i - 1]
    const after = recent[i]
    if (!(before > 0) || !(after > 0) || before === after) continue
    moves++
    if (after > before) ups++
    volatility = Math.max(volatility, Math.max(after / before, before / after) - 1)
  }
  if (moves < minMoves) return null
  return { forecast: (ups + 1) / (moves + 2), volatility, moves }
}
