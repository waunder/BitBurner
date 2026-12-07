import { test } from "node:test"
import assert from "node:assert/strict"
import { recordPrices, estimate, DEFAULT_ESTIMATE_CONFIG } from "./stock_estimate_logic.js"

// seeded generator, so the statistical test cannot fail by chance
function rng(seed) {
  let a = seed >>> 0
  return () => {
    a = (a + 0x6d2b79f5) >>> 0
    let t = Math.imul(a ^ (a >>> 15), 1 | a)
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}

function series(random, upChance, volatility, moves) {
  const prices = [1000]
  for (let i = 0; i < moves; i++) {
    const a = random() * volatility
    const last = prices[prices.length - 1]
    prices.push(random() < upChance ? last * (1 + a) : last / (1 + a))
  }
  return prices
}

test("history keeps one more price than the window", () => {
  let history = {}
  for (let i = 1; i <= 60; i++) history = recordPrices(history, { A: i }, { window: 10 })
  assert.deepEqual(history.A, [50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60])
})

test("no estimate before the minimum number of moves", () => {
  const short = series(rng(1), 0.6, 0.01, DEFAULT_ESTIMATE_CONFIG.minMoves - 1)
  assert.equal(estimate(short), null)
  assert.equal(estimate([]), null)
  assert.equal(estimate(undefined), null)
})

test("a straight rise is a high forecast but never certainty", () => {
  const rising = Array.from({ length: 41 }, (_, i) => 100 * 1.01 ** i)
  const e = estimate(rising)
  assert.equal(e.forecast, 41 / 42)
  assert.ok(Math.abs(e.volatility - 0.01) < 1e-9)
})

test("only the recent window counts, so a flipped stock is noticed", () => {
  const up = Array.from({ length: 41 }, (_, i) => 100 * 1.01 ** i)
  const down = Array.from({ length: 40 }, (_, i) => up[40] / 1.01 ** (i + 1))
  assert.ok(estimate([...up, ...down]).forecast < 0.1)
})

test("over many windows the estimate averages near the true up chance and volatility", () => {
  const random = rng(7)
  let forecast = 0
  let volatility = 0
  const runs = 400
  for (let i = 0; i < runs; i++) {
    const e = estimate(series(random, 0.65, 0.02, 40))
    forecast += e.forecast / runs
    volatility += e.volatility / runs
  }
  assert.ok(Math.abs(forecast - 0.643) < 0.01, `forecast ${forecast}`) // (40 * 0.65 + 1) / 42
  assert.ok(volatility > 0.018 && volatility <= 0.02, `volatility ${volatility}`)
})
