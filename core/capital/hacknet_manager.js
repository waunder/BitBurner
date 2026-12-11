/**
 * Hacknet server manager for BitNode 9. 2026-12-09.
 * Each poll: sells every 4 hashes for $1m, then buys the server or level/RAM/core upgrade that pays back soonest,
 * while payback is within maxPaybackHours. Never buys cache (selling needs only 4 hashes) and spends no hashes on
 * boosts yet. Config hacknet_config.json (optional, see DEFAULT_HACKNET_CONFIG); status hacknet_status.json.
 * `--dry` reports the choice and spends nothing. Exits if hacknet servers are not available (hash capacity 0
 * while owning a node).
 * In no manifest, and not yet run against the game.
 * @param {NS} ns
 */
import { chooseBuyHolding, homeSaveReserve, sellCount, SELL_UPGRADE, DEFAULT_HACKNET_CONFIG } from "./hacknet_logic.js"

const CONFIG = "hacknet_config.json"
const STATUS = "hacknet_status.json"

function readConfig(ns) {
  try { return { ...DEFAULT_HACKNET_CONFIG, ...JSON.parse(ns.read(CONFIG)) } } catch { return { ...DEFAULT_HACKNET_CONFIG } }
}

function readServers(ns) {
  const list = []
  for (let i = 0; i < ns.hacknet.numNodes(); i++) {
    const stats = ns.hacknet.getNodeStats(i)
    list.push({
      level: stats.level, ram: stats.ram, cores: stats.cores, ramUsed: stats.ramUsed ?? 0, production: stats.production,
      costs: {
        level: ns.hacknet.getLevelUpgradeCost(i, 1),
        ram: ns.hacknet.getRamUpgradeCost(i, 1),
        core: ns.hacknet.getCoreUpgradeCost(i, 1),
      },
    })
  }
  return list
}

function newServerCost(ns) {
  return ns.hacknet.numNodes() < ns.hacknet.maxNumNodes() ? ns.hacknet.getPurchaseNodeCost() : Infinity
}

function apply(ns, pick) {
  if (pick.kind === "server") return ns.hacknet.purchaseNode() >= 0
  if (pick.kind === "level") return ns.hacknet.upgradeLevel(pick.index, 1)
  if (pick.kind === "ram") return ns.hacknet.upgradeRam(pick.index, 1)
  return ns.hacknet.upgradeCore(pick.index, 1)
}

export async function main(ns) {
  ns.disableLog("ALL")
  const dry = ns.args.includes("--dry")
  let sold = 0
  let bought = 0
  let spent = 0
  while (true) {
    const config = readConfig(ns)
    // Plain Hacknet Nodes (no BN9 / SF9) have no hashes; this manager does not run them.
    if (ns.hacknet.numNodes() > 0 && ns.hacknet.hashCapacity() === 0) {
      ns.write(STATUS, JSON.stringify({ ts: Date.now(), ok: false, note: "no hacknet servers in this BitNode" }), "w")
      return
    }
    const count = sellCount(ns.hacknet.numHashes())
    if (!dry && count > 0 && ns.hacknet.spendHashes(SELL_UPGRADE, "", count)) sold += count
    let next = null
    let capital = null
    try { capital = JSON.parse(ns.read("capital_status.json") || "null") } catch { capital = null }
    const held = homeSaveReserve(capital, Date.now(), config)
    for (let i = 0; i < config.maxBuysPerPoll; i++) {
      const cost = newServerCost(ns)
      next = chooseBuyHolding({ servers: readServers(ns), newServerCost: cost, money: ns.getServerMoneyAvailable("home"), held }, config)
      if (!next || dry || !apply(ns, next)) break
      bought += 1
      spent += next.cost
    }
    const servers = readServers(ns)
    ns.write(STATUS, JSON.stringify({
      ts: Date.now(), ok: true, mode: dry ? "dry" : "live", servers: servers.length,
      hashesPerSec: servers.reduce((sum, s) => sum + s.production, 0),
      soldDollars: sold * 1e6, bought, spent, next, heldForHome: held,
    }), "w")
    await ns.sleep(config.pollMs)
  }
}
