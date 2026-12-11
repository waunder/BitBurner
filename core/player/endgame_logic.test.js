import { test } from "node:test"
import assert from "node:assert/strict"
import { applyEndgame, cashHours, endgamePlan, expForLevel, hackHours, impliedMult } from "./endgame_logic.js"

// Live BN8 numbers 2026-12-10 18:50 (metrics_log): level 1792 at 7.14e6 exp, multiplier about 5.88.
test("skill formula round trip and the live multiplier", () => {
  const m = impliedMult(1792, 7.14e6)
  assert.ok(Math.abs(m - 5.88) < 0.01)
  assert.ok(Math.abs(impliedMult(2500, expForLevel(2500, m)) - m) < 1e-9)
  assert.equal(hackHours({ target: 1000, mult: m, exp: 7.14e6, rate: 1 }), 0)
  assert.equal(hackHours({ target: 2500, mult: m, exp: 0, rate: 0 }), Infinity)
  assert.ok(Math.abs(cashHours({ from: 250e6, to: 100e9, growth: Math.log(400) / 20 }) - 20) < 1e-9)
})

const base = { installed: 30, need: 30, level: 1792, exp: 7.14e6, cycleHours: 1, netWorth: 431e6 }

test("count not reached: installs continue, never hold", () => {
  const p = endgamePlan({ ...base, installed: 26 })
  assert.equal(p.phase, "build")
  assert.equal(p.hold, false)
})

test("a batch that lifts hacking a lot beats holding at a low multiplier", () => {
  // At m 5.88 and ~7m exp/h hacking 2500 needs ~40h; +25% hacking makes it a few hours and cash (~20h) rules.
  const p = endgamePlan({ ...base, batchStats: [{ hacking: 1.25, hacking_exp: 1.1 }] })
  assert.equal(p.phase, "gate")
  assert.equal(p.hold, false, p.reason)
  assert.ok(p.installHours < p.holdHours)
})

test("an empty batch never beats holding", () => {
  const p = endgamePlan({ ...base, batchStats: [] })
  assert.equal(p.hold, true, p.reason)
})

test("progress made this cycle favours holding", () => {
  // Late in a cycle at m 7.3: hacking near, net worth $20b; an install would restart cash from $250m.
  const exp = expForLevel(2400, 7.3)
  const p = endgamePlan({ ...base, level: 2400, exp, cycleHours: 14, netWorth: 20e9, batchStats: [{ hacking: 1.05 }] })
  assert.equal(p.hold, true, p.reason)
  assert.equal(p.liquidate, false)
})

test("at both gates the trader is asked to sell; joined holds until the pill", () => {
  const exp = expForLevel(2550, 7.3)
  const p = endgamePlan({ ...base, level: 2550, exp, cycleHours: 18, netWorth: 103e9, cash: 1e9 })
  assert.equal(p.hold, true)
  assert.equal(p.liquidate, true)
  const j = endgamePlan({ ...base, joined: true })
  assert.equal(j.phase, "joined")
  assert.equal(j.hold, true)
  assert.equal(j.liquidate, false)
  const pill = endgamePlan({ ...base, joined: true, pillHeld: true })
  assert.equal(pill.hold, false)
})

test("no hold before an hour of exp is measured", () => {
  const p = endgamePlan({ ...base, cycleHours: 0.5 })
  assert.equal(p.hold, false)
  assert.match(p.reason, /measuring/)
})

test("applyEndgame replaces the verdict only on hold", () => {
  const advice = { verdict: "install", reason: "install now: x" }
  assert.equal(applyEndgame(advice, null), advice)
  assert.equal(applyEndgame(advice, { hold: false }).verdict, "install")
  const held = applyEndgame(advice, { hold: true, reason: "hold installs" })
  assert.equal(held.verdict, "hold")
  assert.match(held.reason, /advisor said install/)
})
