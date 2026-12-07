/**
 * The market as stock_engine_logic.decide() wants it, before 4S data is owned (pure). 2026-12-07, for BN8.
 * With 4S: the game's forecast and volatility pass through. Without: both are estimated from price history.
 * No estimate yet reads as forecast 0.5: nothing is bought, and a held position is not sold on it.
 */
import { estimate, recordPrices } from "./stock_estimate_logic.js"

/** raw: [{sym, price, ask, bid, maxShares, shares, avg, forecast?, volatility?}]. Returns {stocks, history, ready}. */
export function marketView({ raw, history, has4S, config }) {
  const next = recordPrices(history, Object.fromEntries(raw.map((s) => [s.sym, s.price])), config)
  let ready = 0
  const stocks = raw.map((s) => {
    if (has4S) { ready++; return { ...s } }
    const e = estimate(next[s.sym], config)
    if (e) ready++
    return { ...s, forecast: e ? e.forecast : 0.5, volatility: e ? e.volatility : 0 }
  })
  return { stocks, history: next, ready }
}
