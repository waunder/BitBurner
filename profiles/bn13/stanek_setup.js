import { CONFIG, STATUS, layoutOrder, positions, TYPES } from "./stanek_logic.js"

/** One shot (stanek_manager.js runs it): accept Stanek's Gift, place the fragment layout if the gift is empty, and
 * report every fragment's charge to stanek_status.json. Never moves placed fragments (that would drop their charge).
 * acceptGift needs no travel (bundle: only BN13/SF13 and no non-NeuroFlux augmentation). @param {NS} ns */
export async function main(ns) {
  ns.disableLog("ALL")
  let config = {}
  try { config = JSON.parse(ns.read(CONFIG) || "{}") } catch { config = {} }
  const reset = ns.getResetInfo()
  const status = { ts: Date.now(), node: reset.currentNode, nodeResetAt: reset.lastNodeReset, accepted: false, refused: false }
  const accepted = ns.stanek.acceptGift()
  if (!accepted) {
    // The only reasons the game gives: no BN13/SF13, or an augmentation other than NeuroFlux already bought.
    status.refused = true
    status.reason = "acceptGift refused (see this script's log): no BN13/SF13, or another augmentation already bought"
    ns.write(STATUS, JSON.stringify(status), "w")
    ns.tprint(`stanek_setup: ${status.reason}`)
    return
  }
  status.accepted = true
  status.width = ns.stanek.giftWidth()
  status.height = ns.stanek.giftHeight()
  let active = ns.stanek.activeFragments()
  if (!active.length) {
    const defs = ns.stanek.fragmentDefinitions()
    const tried = []
    for (const id of layoutOrder(defs, Array.isArray(config.priorityTypes) ? config.priorityTypes : undefined)) {
      const at = positions(status.width, status.height).find((p) => ns.stanek.canPlaceFragment(p.x, p.y, p.rotation, id))
      if (at && ns.stanek.placeFragment(at.x, at.y, at.rotation, id)) tried.push([id, at.x, at.y, at.rotation])
    }
    status.placedNow = tried
    status.definitions = defs.map((d) => ({ id: d.id, type: d.type, power: d.power, limit: d.limit }))
    active = ns.stanek.activeFragments()
  }
  status.fragments = active.map((f) => ({ id: f.id, x: f.x, y: f.y, rotation: f.rotation, type: f.type, power: f.power,
    highestCharge: f.highestCharge, numCharge: f.numCharge }))
  status.roots = active.filter((f) => f.type !== TYPES.Booster).map((f) => `${f.x},${f.y}`)
  ns.write(STATUS, JSON.stringify(status), "w")
}
