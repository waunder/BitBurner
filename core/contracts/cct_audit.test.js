import test from "node:test"
import assert from "node:assert/strict"
import { main } from "./cct_audit.js"

test("audit lists contracts on servers without root", async () => {
  let report
  await main({
    disableLog() {}, args: [], tprint() {},
    scan: (host) => (host === "home" ? ["locked"] : []),
    hasRootAccess: () => false,
    ls: (host) => (host === "locked" ? ["a.cct"] : []),
    write: (_file, text) => { report = JSON.parse(text) },
    codingcontract: { getContractType: () => "X", getData: () => 1, getDescription: () => "d", getNumTriesRemaining: () => 5 },
  }, true)
  assert.deepEqual(report.contracts.map((c) => c.host), ["locked"])
})
