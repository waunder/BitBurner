/** rehearsal probe: run capital_manager's main and record the error it dies with. @param {NS} ns */
import { main as cm } from "capital_manager.js"
export async function main(ns) {
  ns.write("cm_probe.txt", "started " + Date.now() + "\n", "w")
  try { await cm(ns) } catch (e) { ns.write("cm_probe.txt", "ERROR " + String(e?.stack || e).slice(0, 3000) + "\n", "a") }
  ns.write("cm_probe.txt", "returned " + Date.now() + "\n", "a")
}
