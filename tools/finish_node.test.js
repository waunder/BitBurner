// finish_node.js with a mock ns: the port-program and rooted:false refusals (BN8, 2026-12-12).
// Run: node --test tools/finish_node.test.js (tools/tests/test_finish_node.py runs it too).
import { test } from "node:test"
import assert from "node:assert/strict"
import { PORT_PROGRAMS, main } from "./finish_node.js"

function mockNs({ programs = ["NUKE.exe", ...PORT_PROGRAMS], rootsOnNuke = true } = {}) {
  const calls = []
  let rooted = false
  let written = null
  const ns = {
    args: [9, "none", 1000, "worldDaemon"],
    write: (_file, text) => { written = JSON.parse(text) },
    getResetInfo: () => ({ currentNode: 8, lastNodeReset: 1000 }),
    getHackingLevel: () => 3600,
    serverExists: () => true,
    getServerRequiredHackingLevel: () => 3000,
    fileExists: (name, host) => host === "home" && programs.includes(name),
    hasRootAccess: () => rooted,
    nuke: () => { calls.push("nuke"); if (rootsOnNuke) rooted = true },
    singularity: {
      getOwnedAugmentations: () => ["The Red Pill"],
      getCurrentWork: () => null,
      destroyW0r1dD43m0n: () => { calls.push("destroy") },
    },
  }
  for (const opener of ["brutessh", "ftpcrack", "relaysmtp", "httpworm", "sqlinject"]) ns[opener] = () => { calls.push(opener) }
  return { ns, calls, out: () => written }
}

test("a missing port program is refused by name before any rooting or destroy", async () => {
  const m = mockNs({ programs: ["NUKE.exe", ...PORT_PROGRAMS.filter((name) => name !== "SQLInject.exe")] })
  await main(m.ns)
  assert.equal(m.out().step, "refused")
  assert.equal(m.out().why, "port programs missing on home: SQLInject.exe")
  assert.deepEqual(m.out().missingPrograms, ["SQLInject.exe"])
  assert.deepEqual(m.calls, [])
})

test("rooted:false after the openers and nuke is its own refusal; destroy is never called", async () => {
  const m = mockNs({ rootsOnNuke: false })
  await main(m.ns)
  assert.equal(m.out().step, "refused")
  assert.equal(m.out().rooted, false)
  assert.match(m.out().why, /^rooted:false/)
  assert.ok(!m.calls.includes("destroy"))
})

test("all five programs and root: destroy is called", async () => {
  const m = mockNs()
  await main(m.ns)
  assert.ok(m.calls.includes("destroy"))
  assert.equal(m.out().rooted, true)
  assert.equal(m.out().step, "destroy returned")
})
