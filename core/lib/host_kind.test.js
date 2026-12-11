import test from "node:test"
import assert from "node:assert/strict"
import { isHacknetServer } from "./host_kind.js"

test("hacknet servers are recognised by the game's reserved prefixes", () => {
  assert.equal(isHacknetServer("hacknet-server-0"), true)
  assert.equal(isHacknetServer("hacknet-server-19"), true)
  assert.equal(isHacknetServer("hacknet-node-3"), true)
})

test("every other host is not a hacknet server", () => {
  for (const host of ["home", "n00dles", "darkweb", "mcp-worker-4", "omega-net", "w0r1d_d43m0n", "hacknet", "my-hacknet-server-1", "", null, undefined]) {
    assert.equal(isHacknetServer(host), false, String(host))
  }
})
