import { test } from "node:test"
import assert from "node:assert/strict"
import { GIFT, TYPES, chargeThreads, fragmentPower, giftHoldReason, layoutOrder, positions, readGiftHold, shouldRelaunch, homeHoldGb } from "./stanek_logic.js"

const BN13 = { requireGiftBeforeAugs: true }

test("no stanek config (every node but BN13): never holds", () => {
  assert.equal(giftHoldReason(null, []), null)
  assert.equal(giftHoldReason({}, []), null)
  assert.equal(giftHoldReason({ requireGiftBeforeAugs: false }, ["NeuroFlux Governor"]), null)
})

test("BN13: holds until the gift is owned", () => {
  assert.match(giftHoldReason(BN13, []), /not accepted/)
  assert.match(giftHoldReason(BN13, ["NeuroFlux Governor"]), /not accepted/)
  assert.equal(giftHoldReason(BN13, ["NeuroFlux Governor", GIFT]), null)
})

test("BN13: a refusal in this node lifts the hold; one from another node does not", () => {
  assert.equal(giftHoldReason(BN13, [], { refused: true, nodeResetAt: 5 }, 5), null)
  assert.match(giftHoldReason(BN13, [], { refused: true, nodeResetAt: 4 }, 5), /not accepted/)
  assert.match(giftHoldReason(BN13, [], { accepted: true, nodeResetAt: 5 }, 5), /not accepted/, "status alone is not ownership")
})

test("readGiftHold reads only files (0GB) and tolerates bad JSON", () => {
  const files = { "stanek_config.json": JSON.stringify(BN13), "stanek_status.json": "{bad" }
  const ns = { read: (f) => files[f] ?? "" }
  assert.match(readGiftHold(ns, []), /not accepted/)
  assert.equal(readGiftHold({ read: () => "" }, []), null)
})

test("layoutOrder: priority types first, most power first, limits repeated, boosters left out", () => {
  const defs = [
    { id: 0, type: TYPES.Hacking, power: 1, limit: 1 },
    { id: 1, type: TYPES.Hacking, power: 1, limit: 1 },
    { id: 5, type: TYPES.HackingSpeed, power: 1.3, limit: 1 },
    { id: 6, type: TYPES.HackingMoney, power: 2, limit: 1 },
    { id: 25, type: TYPES.Rep, power: 0.5, limit: 1 },
    { id: 100, type: TYPES.Booster, power: 1.1, limit: 99 },
  ]
  assert.deepEqual(layoutOrder(defs), [0, 1, 25, 5, 6])
  assert.deepEqual(layoutOrder(defs, [TYPES.HackingMoney, TYPES.Booster]), [6])
})

test("positions cover the grid with four rotations", () => {
  const p = positions(6, 5)
  assert.equal(p.length, 6 * 5 * 4)
  assert.deepEqual(p[0], { x: 0, y: 0, rotation: 0 })
})

test("chargeThreads: share of max RAM, capped by free RAM, minimum or nothing", () => {
  assert.equal(chargeThreads({ maxRam: 1024, freeRam: 1024, share: 0.25, ramPerThread: 2 }), 128)
  assert.equal(chargeThreads({ maxRam: 1024, freeRam: 40, share: 0.25, ramPerThread: 2 }), 20)
  assert.equal(chargeThreads({ maxRam: 32, freeRam: 6, share: 0.25, ramPerThread: 2, minThreads: 4 }), 0)
})

test("shouldRelaunch only on a big step", () => {
  assert.equal(shouldRelaunch(0, 10), true)
  assert.equal(shouldRelaunch(10, 14), false)
  assert.equal(shouldRelaunch(10, 15), true)
  assert.equal(shouldRelaunch(10, 0), false)
})

test("fragmentPower follows the game's formula (BN13 x2)", () => {
  assert.equal(fragmentPower({}), 1)
  const p = fragmentPower({ highestCharge: 1000, numCharge: 100, power: 1 })
  assert.ok(p > 1.28 && p < 1.29, String(p))
})

test("homeHoldGb: setup while needed plus the charger's missing share", () => {
  assert.equal(homeHoldGb({ needSetup: true, setupRam: 15.9, maxRam: 64, share: 0.25, ramPerThread: 2, minThreads: 4 }), 15.9 + 16)
  assert.equal(homeHoldGb({ needSetup: false, setupRam: 15.9, maxRam: 128, share: 0.25, ramPerThread: 2, minThreads: 4, runningThreads: 16 }), 0)
  assert.equal(homeHoldGb({ needSetup: false, maxRam: 128, share: 0.25, ramPerThread: 2, minThreads: 4, runningThreads: 8 }), 16)
  assert.equal(homeHoldGb({ needSetup: false, maxRam: 16, share: 0.25, ramPerThread: 2, minThreads: 4 }), 0)
})
