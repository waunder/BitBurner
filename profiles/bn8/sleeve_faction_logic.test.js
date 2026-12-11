import { test } from "node:test"
import assert from "node:assert/strict"
import { changes, sleevePlan } from "./sleeve_faction_logic.js"

const factions = ["BitRunners", "The Black Hand", "NiteSec", "Tian Di Hui", "CyberSec"]

test("player's faction first, then by rep still needed; one sleeve each", () => {
  const offers = [
    { name: "A", faction: "NiteSec", rep: 10, repRequired: 500 },
    { name: "B", faction: "CyberSec", rep: 10, repRequired: 100 },
    { name: "C", faction: "Tian Di Hui", rep: 10, repRequired: 9000 },
  ]
  const plan = sleevePlan({ factions, playerFaction: "BitRunners", offers, owned: ["C"] })
  assert.deepEqual(plan.map((p) => p.faction), ["BitRunners", "NiteSec", "CyberSec", "The Black Hand", "Tian Di Hui"])
  assert.deepEqual(plan.map((p) => p.sleeve), [0, 1, 2, 3, 4])
})

test("Daedalus leads once joined; gang faction skipped; capped at the sleeve count", () => {
  const plan = sleevePlan({ sleeves: 3, factions: [...factions, "Daedalus", "Slum Snakes"], playerFaction: "BitRunners", gangFaction: "Slum Snakes" })
  assert.deepEqual(plan.map((p) => p.faction), ["Daedalus", "BitRunners", "CyberSec"])
})

test("only sleeves not already on the planned hacking work change", () => {
  const plan = [{ sleeve: 0, faction: "BitRunners" }, { sleeve: 1, faction: "NiteSec" }]
  const tasks = [{ type: "FACTION", factionName: "BitRunners", factionWorkType: "hacking" }, null]
  assert.deepEqual(changes(plan, tasks), [{ sleeve: 1, faction: "NiteSec" }])
})
