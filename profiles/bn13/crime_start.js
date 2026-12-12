import { pickEarlyCrime } from "./early_crime_logic.js"

const STATUS = "crime_start_status.json"

/** BN13 (2026-12-12 build): earns the first home upgrade on a fresh 32GB home, where early_crime.js (~11GB) and mcp.js
 * (~17GB) do not fit beside the five core residents (23.95GB used, 8.05GB free, observed in a fresh-BN13 copy) and there
 * are no Hacknet hashes to sell, so nothing earned and the player stayed idle at $200k. capital_bootstrap.js runs it
 * (capital_policy `bootstrapScripts`). Player only, goal money; keeps the chosen crime unless a better one pays 1/0.9 more.
 * Exits once capital_manager.js or player_activity_controller.js runs (the crime keeps repeating until they change it).
 * Args: --poll-ms N (default 30000). @param {NS} ns */
export async function main(ns) {
  ns.disableLog("ALL")
  const flags = ns.flags([["poll-ms", 30000]])
  let current = null
  for (;;) {
    if (ns.isRunning("capital_manager.js", "home") || ns.isRunning("player_activity_controller.js", "home")) {
      ns.write(STATUS, JSON.stringify({ ts: Date.now(), action: "exit", crime: current, reason: "capital_manager or player controller running" }), "w")
      return
    }
    const p = ns.getPlayer()
    const pick = pickEarlyCrime({ skills: p.skills, goal: "money", successMult: p.mults?.crime_success ?? 1, current })
    if (pick && pick.crime !== current && ns.singularity.commitCrime(pick.crime, false)) current = pick.crime
    ns.write(STATUS, JSON.stringify({ ts: Date.now(), action: "crime", crime: current, chance: pick?.chance ?? null }), "w")
    await ns.sleep(flags["poll-ms"])
  }
}
