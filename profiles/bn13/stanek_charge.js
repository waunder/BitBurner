/** Charges the gift's fragments forever, one root per call, with all of this script's threads (2.0GB a thread).
 * Args: roots as "x,y". Power grows with the threads of one call (log), so stanek_manager.js sizes this script.
 * @param {NS} ns */
export async function main(ns) {
  ns.disableLog("ALL")
  const roots = ns.args.map(String).map((r) => r.split(",").map(Number)).filter((r) => r.length === 2 && r.every(Number.isFinite))
  if (!roots.length) return
  for (;;) for (const [x, y] of roots) await ns.stanek.chargeFragment(x, y)
}
