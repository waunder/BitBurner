import { CONFIG, STATUS, chargeThreads, shouldRelaunch, homeHoldGb } from "./stanek_logic.js"

const SETUP = "stanek_setup.js"
const CHARGER = "stanek_charge.js"
const OUT = "stanek_manager_status.json"

function readJson(ns, file) {
  try { return JSON.parse(ns.read(file) || "null") } catch { return null }
}

/** BN13 (2026-12-12): keeps Stanek's Gift accepted, laid out and charging. Resident, about 5GB.
 * Runs stanek_setup.js (accept, place, report) until the gift is placed, then every `reportMinutes`; keeps one
 * stanek_charge.js on home sized to `chargeShare` of home's max RAM within what is free, relaunched bigger when home
 * grows (threads of one call set the fragment's highest charge). Exits if the gift was refused. @param {NS} ns */
export async function main(ns) {
  ns.disableLog("ALL")
  let lastReport = 0
  for (;;) {
    const config = readJson(ns, CONFIG) || {}
    const share = Number(config.chargeShare) || 0.25
    const minThreads = Number(config.minThreads) || 4
    const reportMs = (Number(config.reportMinutes) || 10) * 60_000
    const now = Date.now()
    let status = readJson(ns, STATUS)
    const nodeResetAt = ns.getResetInfo().lastNodeReset
    const stale = !status || status.nodeResetAt !== nodeResetAt
    const out = { ts: now, ok: true, note: null, charger: null }
    if (stale || !status.accepted || !(status.roots || []).length || now - lastReport > reportMs) {
      const free = ns.getServerMaxRam("home") - ns.getServerUsedRam("home")
      if (free >= ns.getScriptRam(SETUP)) {
        const pid = ns.run(SETUP)
        while (pid && ns.isRunning(pid)) await ns.sleep(200)
        lastReport = now
        status = readJson(ns, STATUS)
      } else out.note = `waiting for ${ns.getScriptRam(SETUP)}GB free on home to run ${SETUP}`
    }
    if (status?.refused && status.nodeResetAt === nodeResetAt) {
      ns.write(OUT, JSON.stringify({ ...out, ok: false, note: status.reason }), "w")
      return
    }
    const roots = status?.accepted && status.nodeResetAt === nodeResetAt ? status.roots || [] : []
    const per = ns.getScriptRam(CHARGER)
    const running = ns.ps("home").filter((p) => p.filename === CHARGER)
    const threads = running.reduce((sum, p) => sum + p.threads, 0)
    out.homeHoldGb = homeHoldGb({ needSetup: !roots.length, setupRam: ns.getScriptRam(SETUP), maxRam: ns.getServerMaxRam("home"),
      share, ramPerThread: per, minThreads, runningThreads: threads })
    if (roots.length) {
      const maxRam = ns.getServerMaxRam("home")
      const freeRam = maxRam - ns.getServerUsedRam("home") + threads * per
      const target = chargeThreads({ maxRam, freeRam, share, ramPerThread: per, minThreads })
      if (shouldRelaunch(threads, target)) {
        for (const p of running) ns.kill(p.pid)
        const pid = ns.exec(CHARGER, "home", target, ...roots)
        out.note = pid ? `charger started with ${target} threads (was ${threads})` : `charger start refused (${target} threads)`
        out.charger = { threads: pid ? target : 0, pid }
      } else out.charger = { threads, target }
    }
    ns.write(OUT, JSON.stringify(out), "w")
    await ns.sleep(60_000)
  }
}
