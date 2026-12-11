/** rehearsal probe: which ns calls throw on a Hacknet server (BN9, Bitburner 3.0.2). @param {NS} ns */
export async function main(ns) {
  const h = "hacknet-server-0"
  const out = {}
  const t = (name, f) => { try { const v = f(); out[name] = { ok: true, v: typeof v === "object" ? Object.keys(v ?? {}).length : v } } catch (e) { out[name] = { ok: false, e: String(e).split("\n").find(l => l.includes("Cannot")) || String(e).slice(0, 120) } } }
  t("getServerRequiredHackingLevel", () => ns.getServerRequiredHackingLevel(h))
  t("getServerMaxMoney", () => ns.getServerMaxMoney(h))
  t("getServerMoneyAvailable", () => ns.getServerMoneyAvailable(h))
  t("getServerSecurityLevel", () => ns.getServerSecurityLevel(h))
  t("getServerMinSecurityLevel", () => ns.getServerMinSecurityLevel(h))
  t("getServerBaseSecurityLevel", () => ns.getServerBaseSecurityLevel(h))
  t("getServerGrowth", () => ns.getServerGrowth(h))
  t("getServerNumPortsRequired", () => ns.getServerNumPortsRequired(h))
  t("getHackTime", () => ns.getHackTime(h))
  t("getGrowTime", () => ns.getGrowTime(h))
  t("getWeakenTime", () => ns.getWeakenTime(h))
  t("hackAnalyze", () => ns.hackAnalyze(h))
  t("hackAnalyzeChance", () => ns.hackAnalyzeChance(h))
  t("growthAnalyze", () => ns.growthAnalyze(h, 2))
  t("getServer", () => ns.getServer(h))
  t("hasRootAccess", () => ns.hasRootAccess(h))
  t("getServerMaxRam", () => ns.getServerMaxRam(h))
  t("getServerUsedRam", () => ns.getServerUsedRam(h))
  t("ps", () => ns.ps(h))
  t("scan", () => ns.scan(h))
  ns.write("hn_probe.json", JSON.stringify(out, null, 1), "w")
}
