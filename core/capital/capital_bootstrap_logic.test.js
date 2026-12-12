import test from "node:test"
import assert from "node:assert/strict"
import { bootstrapPending } from "./capital_bootstrap_logic.js"

test("no bootstrapScripts key or no policy: nothing to start (every node but bn13 unchanged)", () => {
  assert.deepEqual(bootstrapPending(""), [])
  assert.deepEqual(bootstrapPending(JSON.stringify({ firstScripts: ["hacknet_manager.js"] })), [])
  assert.deepEqual(bootstrapPending("{not json"), [])
  assert.deepEqual(bootstrapPending("null"), [])
})

test("lists bootstrapScripts in order, once each, skipping those already started", () => {
  const text = JSON.stringify({ bootstrapScripts: ["crime_start.js", "a.js", "crime_start.js"] })
  assert.deepEqual(bootstrapPending(text), ["crime_start.js", "a.js"])
  assert.deepEqual(bootstrapPending(text, new Set(["crime_start.js"])), ["a.js"])
})
