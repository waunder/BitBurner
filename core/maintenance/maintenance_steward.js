/**
 * Low-frequency operations steward. It observes every 30 seconds and only
 * performs bounded stale-status or no-progress recovery. Contract
 * discovery/submission remains in cct_watcher.js on a cloud worker.
 */
import { inspectMcpWorkers, evaluateMcpProgress, repairMcpProgress } from "mcp_watchdog.js"
import { shouldRequestMcpRecovery } from "maintenance_logic.js"
import { prepareContractWorker, selectContractWorker } from "cct_worker_pool.js"

const STATUS = "maintenance_status.json"
const HISTORY = "maintenance_history.txt"
const POLL_MS = 30_000
const HISTORY_LIMIT = 100
const AUGMENTATION_REFRESH_MS = 120_000
const MONITORS = ["hud_consolidated.js", "ops_hud.js", "tail_mcp.js", "run_report.js", "mcp_xp.js", "get_target_stats.js"]
// The leftovers filler gives way after the monitors (BN12 run 2, 256GB home: it held 8.9GB and the install
// advisor, 4.95GB short, was blind from 10:26). capital_manager starts it again when there is room.
const FILLER = "xp_filler.js"

function readJson(ns, file, fallback = null) {
  try { const raw = ns.read(file); return raw ? JSON.parse(raw) : fallback } catch { return fallback }
}
function appendHistory(ns, item) {
  const lines = String(ns.read(HISTORY) || "").split("\n").filter(Boolean)
  lines.push(JSON.stringify(item))
  ns.write(HISTORY, lines.slice(-HISTORY_LIMIT).join("\n") + "\n", "w")
}
function startWatcher(ns) {
  if (!ns.isRunning("cct_watcher.js", "home")) return ns.run("cct_watcher.js", 1)
  return -1
}
/** Free home RAM for the readiness assessment, killing monitors if needed (Ken, 2026-11-11: monitors may
 * always be killed for RAM). capital_manager holds this RAM while `source` is "home", so they stay down. */
function homeRoomFor(ns, ram) {
  const free = () => ns.getServerMaxRam("home") - ns.getServerUsedRam("home")
  for (const names of [MONITORS, [FILLER]]) {
    for (const proc of ns.ps("home")) {
      if (free() >= ram) break
      if (names.includes(proc.filename)) ns.kill(proc.pid)
    }
  }
  return free() >= ram
}

/** Run the assessment on home and wait for it; the result is already where readers look. */
async function readinessOnHome(ns, ram, current, remoteError) {
  if (!homeRoomFor(ns, ram)) return { refreshed: false, error: `${remoteError}; home lacks ${ram}GB`, requiredRam: ram, status: current }
  const pid = ns.exec("augmentation_readiness.js", "home", 1, "--once")
  if (!pid) return { refreshed: false, error: `${remoteError}; could not start on home`, requiredRam: ram, status: current }
  while (ns.isRunning(pid, "home")) await ns.sleep(100)
  const status = readJson(ns, "augmentation_readiness.json", null)
  return { refreshed: Boolean(status), worker: "home", source: "home", requiredRam: ram, status, error: status?.ok ? null : status?.reason || "assessment did not produce status" }
}

async function refreshAugmentationReadiness(ns) {
  const current = readJson(ns, "augmentation_readiness.json", null)
  if (Number.isFinite(current?.ts) && Date.now() - current.ts < AUGMENTATION_REFRESH_MS) return { refreshed: false, status: current }
  try {
    // Singularity's augmentation API has a large static-RAM footprint. Use
    // a briefly-preemptible worker, then copy the compact result home.
    const ram = ns.getScriptRam("augmentation_readiness.js", "home")
    const prepared = await prepareContractWorker(ns, selectContractWorker(ns, ram), ram)
    // Early in a cycle no remote host may hold it (BN10 run 3, 2026-11-11: 32GB cloud servers full of MCP
    // batches, no 64GB server rooted at hacking 81), and the advisor went 1.5h stale. Home is the fallback.
    if (!prepared.ok) return await readinessOnHome(ns, ram, current, prepared.reason)
    // The planner and advisor it imports, the files it reads and its last status (for rates) travel with it.
    // scp fails on a missing file: the stock status exists only where stock_engine.js runs.
    const travel = ["augmentation_readiness.js", "aug_install_logic.js", "install_advisor_logic.js", "stock_engine_logic.js", "endgame_logic.js", "player_activity_config.json", "run_target.json", "augmentation_readiness.json"]
    if (ns.fileExists("stock_engine_status.json", "home")) travel.push("stock_engine_status.json")
    const copied = await ns.scp(travel, prepared.worker, "home")
    const pid = copied ? ns.exec("augmentation_readiness.js", prepared.worker, 1, "--once") : 0
    if (!pid) return { refreshed: false, error: `could not start on ${prepared.worker}`, status: current }
    while (ns.isRunning(pid, prepared.worker)) await ns.sleep(100)
    const pulled = await ns.scp("augmentation_readiness.json", "home", prepared.worker)
    const status = pulled ? readJson(ns, "augmentation_readiness.json", null) : null
    return { refreshed: Boolean(status), worker: prepared.worker, source: prepared.source, status, error: status?.ok ? null : status?.reason || "assessment did not produce status" }
  } catch (error) {
    return { refreshed: false, error: String(error), status: current }
  }
}

/** @param {NS} ns */
export async function main(ns) {
  ns.disableLog("ALL")
  // mcp_launch refreshes the watcher before MCP is allocated. Do not kill it
  // here: that would reintroduce a scheduling race on a RAM-full home.
  let prior = readJson(ns, STATUS, {})
  while (true) {
    const now = Date.now()
    const mcp = readJson(ns, "mcp_status.json")
    const stale = !Number.isFinite(mcp?.ts) || now - mcp.ts > 90_000
    let progress
    try {
      progress = evaluateMcpProgress({ now, mcp, sample: inspectMcpWorkers(ns, mcp),
        previous: prior.progress, lastRecoveryAt: prior.recovery?.lastAt })
    } catch (error) {
      progress = { ts: now, action: "alert", alert: "MCP progress inspection failed", reason: String(error) }
    }
    const augmentation = await refreshAugmentationReadiness(ns)
    // Between refreshes keep where it last ran, so capital_manager's home hold does not lapse.
    if (!augmentation.source && !augmentation.error && prior.augmentation?.source)
      Object.assign(augmentation, { source: prior.augmentation.source, requiredRam: prior.augmentation.requiredRam })
    const state = {
      ts: now, pollMs: POLL_MS, mcp: { stale, ageMs: Number.isFinite(mcp?.ts) ? now - mcp.ts : null },
      contracts: readJson(ns, "cct_queue_status.json", { action: "waiting" }),
      recovery: prior.recovery || { count: 0, lastAt: null },
      watcherPid: startWatcher(ns),
      augmentation, progress,
    }
    if (stale) state.mcpStaleSince = prior.mcpStaleSince || now
    if (shouldRequestMcpRecovery({ now, mcp, previous: { ...prior, mcpStaleSince: state.mcpStaleSince, lastRecoveryAt: state.recovery.lastAt } })) {
      const token = `maintenance-${now}`
      ns.write("mcp_restart.txt", `${token}\n`, "w")
      state.recovery = { count: Number(prior.recovery?.count || 0) + 1, lastAt: now, reason: "MCP status stale for at least 60s" }
      state.recoveryRequested = true
      appendHistory(ns, { ts: now, event: "mcp-recovery-requested", ...state.recovery })
    }
    if (["restart", "cancel-security"].includes(progress.action) && !state.recoveryRequested) {
      let result
      try { result = repairMcpProgress(ns, progress, mcp) }
      catch (error) { result = { ok: false, reason: String(error) } }
      state.progress.repair = result
      // Cool down even failed repairs: repeated unsuccessful kills/restarts
      // should be evidence to inspect, never an uncontrolled recovery loop.
      state.recovery = { count: Number(state.recovery.count || 0) + 1, lastAt: now, reason: progress.reason }
      appendHistory(ns, { ts: now, event: "mcp-progress-repair", assessment: progress, result })
    }
    const progressKey = progress.alert ? `${progress.action}:${progress.reason}` : "healthy"
    if (progressKey !== prior.progressKey) appendHistory(ns, { ts: now, event: "mcp-progress-health", action: progress.action, alert: progress.alert, reason: progress.reason })
    state.progressKey = progressKey
    if (!stale && prior.mcpStaleSince) appendHistory(ns, { ts: now, event: "mcp-status-recovered" })
    ns.write(STATUS, JSON.stringify(state, null, 2), "w")
    prior = state
    await ns.sleep(POLL_MS)
  }
}
