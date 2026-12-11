/**
 * BN8: keep sleeves on faction hacking work (sleeve_faction_logic.js). Free: no cash is spent. Every 5 minutes
 * reads augmentation_readiness.json (offers, owned, gang) and the player's work, and moves only sleeves whose task
 * differs. Writes sleeve_faction_status.json. Start: run sleeve_faction_work.js (in profiles/bn8 startup).
 * Busy assignments that fail (one sleeve per faction) are recorded and retried next pass.
 * @param {NS} ns
 */
import { changes, sleevePlan } from "./sleeve_faction_logic.js"

const STATUS = "sleeve_faction_status.json"
const PERIOD_MS = 300_000

function readJson(ns, file) {
  try { return JSON.parse(ns.read(file) || "null") } catch { return null }
}

export async function main(ns) {
  ns.disableLog("ALL")
  for (const proc of ns.ps("home")) {
    if (proc.pid !== ns.pid && proc.filename.replace(/^\//, "") === "sleeve_faction_work.js") ns.kill(proc.pid)
  }
  while (true) {
    const status = { ts: Date.now(), assigned: [], failed: [], plan: [] }
    try {
      const count = ns.sleeve.getNumSleeves()
      const readiness = readJson(ns, "augmentation_readiness.json") || {}
      const player = ns.getPlayer()
      const work = ns.singularity.getCurrentWork()
      const plan = sleevePlan({
        sleeves: count, factions: player.factions, playerFaction: work?.type === "FACTION" ? work.factionName : null,
        gangFaction: readiness.gangFaction || null, offers: readiness.offers || [], owned: readiness.owned || [],
      })
      status.plan = plan
      const tasks = Array.from({ length: count }, (_, i) => ns.sleeve.getTask(i))
      // Free a faction before giving it to another sleeve: idle any sleeve whose faction moves to another sleeve.
      const todo = changes(plan, tasks)
      for (const { sleeve, faction } of todo) {
        const holder = tasks.findIndex((t, i) => i !== sleeve && t?.type === "FACTION" && t.factionName === faction)
        if (holder >= 0) ns.sleeve.setToIdle(holder)
      }
      for (const { sleeve, faction } of todo) {
        try {
          if (ns.sleeve.setToFactionWork(sleeve, faction, "hacking")) status.assigned.push([sleeve, faction])
          else status.failed.push([sleeve, faction, "refused"])
        } catch (e) { status.failed.push([sleeve, faction, String(e).slice(0, 160)]) }
      }
    } catch (e) {
      status.error = String(e).slice(0, 300)
    }
    ns.write(STATUS, JSON.stringify(status), "w")
    await ns.sleep(PERIOD_MS)
  }
}
