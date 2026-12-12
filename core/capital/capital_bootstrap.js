import { bootstrapPending } from "./capital_bootstrap_logic.js"

/**
 * Fits in a fresh node's spare RAM: upgrades home until capital_manager.js can
 * run, hands over, and exits. `run` fails harmlessly until the manager fits.
 * While it waits it sells Hacknet hashes for money (4 hashes = $1m): a fresh BN9 starts with a free
 * Hacknet server making ~0.36 hashes/s (~$320m/h) and $1k cash (observed in a copy, 2026-12-10), and nothing
 * else sells them this early. Where there are no hashes it sells nothing (+1GB for the two hacknet calls).
 * capital_policy `bootstrapScripts` (BN13, 2026-12-12): scripts started once each while it waits, retried until one
 * starts. A fresh BN13 has no hashes and its five core residents leave 8GB of a 32GB home, so neither early_crime.js
 * nor mcp.js fits and nothing earned (copy, 2026-12-12); bn13 lists crime_start.js (7.2GB). No key: no change.
 * Start: startup.js launches it.
 * @param {NS} ns
 */
export async function main(ns) {
  ns.disableLog("ALL")
  const started = new Set()
  while (!ns.run("capital_manager.js")) {
    for (const file of bootstrapPending(ns.read("capital_policy.json"), started)) if (ns.run(file)) started.add(file)
    const lots = Math.floor(ns.hacknet.numHashes() / 4)
    if (lots > 0) ns.hacknet.spendHashes("Sell for Money", "", lots)
    ns.singularity.upgradeHomeRam()
    await ns.sleep(5_000)
  }
}
