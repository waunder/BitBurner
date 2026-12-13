/**
 * Hacknet server manager for BitNode 9. 2026-12-09.
 * Each poll: sells every 4 hashes for $1m, then buys the server or level/RAM/core upgrade that pays back soonest,
 * while payback is within maxPaybackHours. With config studyHashes (off by default, 2026-12-13) it first saves for and
 * buys "Improve Studying" levels while the player studies, buying cache only when the next level exceeds capacity.
 * Config hacknet_config.json (optional, see DEFAULT_HACKNET_CONFIG); status hacknet_status.json.
 * `--dry` reports the choice and spends nothing. Exits if hacknet servers are not available (hash capacity 0
 * while owning a node).
 * In no manifest, and not yet run against the game.
 * @param {NS} ns
 */
import {
  chooseBuyHolding, chooseCache, homeSaveReserve, playerStudying, sellCount, studyHashPlan,
  SELL_UPGRADE, STUDY_UPGRADE, DEFAULT_HACKNET_CONFIG,
} from "./hacknet_logic.js"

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
  let studyBought = 0
  let cacheBought = 0
  while (true) {
    const config = readConfig(ns)
    // Plain Hacknet Nodes (no BN9 / SF9) have no hashes; this manager does not run them.
    if (ns.hacknet.numNodes() > 0 && ns.hacknet.hashCapacity() === 0) {
      ns.write(STATUS, JSON.stringify({ ts: Date.now(), ok: false, note: "no hacknet servers in this BitNode" }), "w")
      return
    }
    let capital = null
    try { capital = JSON.parse(ns.read("capital_status.json") || "null") } catch { capital = null }
    const held = homeSaveReserve(capital, Date.now(), config)
    let study = { reserve: 0, buy: false, needCache: false, cost: 0 }
    let studyLevel = 0
    if (config.studyHashes) {
      let activity = null
      try { activity = JSON.parse(ns.read("player_activity_status.json") || "null") } catch { activity = null }
      studyLevel = ns.hacknet.getHashUpgradeLevel(STUDY_UPGRADE)
      study = studyHashPlan({
        level: studyLevel, hashes: ns.hacknet.numHashes(), capacity: ns.hacknet.hashCapacity(),
        studying: playerStudying(activity, Date.now(), config),
      }, config)
      if (!dry && study.buy && ns.hacknet.spendHashes(STUDY_UPGRADE, "", 1)) {
        studyBought += 1
        studyLevel += 1
      }
      if (!dry && study.needCache) {
        const caches = []
        for (let i = 0; i < ns.hacknet.numNodes(); i++) caches.push({ index: i, cost: ns.hacknet.getCacheUpgradeCost(i, 1) })
        const pick = chooseCache(caches, ns.getServerMoneyAvailable("home") - held, config)
        if (pick && ns.hacknet.upgradeCache(pick.index, 1)) { cacheBought += 1; spent += pick.cost }
      }
    }
    const count = sellCount(ns.hacknet.numHashes(), study.reserve)
    if (!dry && count > 0 && ns.hacknet.spendHashes(SELL_UPGRADE, "", count)) sold += count
    let next = null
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
      study: { on: Boolean(config.studyHashes), level: studyLevel, bought: studyBought, cacheBought, ...study },
    }), "w")
    await ns.sleep(config.pollMs)
  }
}
