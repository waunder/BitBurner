/** Stanek's Gift (BN13 build, 2026-12-12). Pure rules plus one zero-RAM file reader (ns.read).
 *
 * Facts from the game bundle (Bitburner 3.0.2): ns.stanek.acceptGift() needs only BitNode 13 or Source-File 13 and no
 * installed or queued augmentation other than NeuroFlux Governor; it does NOT check the city (the Church page in
 * Chongqing is the manual path). It installs "Stanek's Gift - Genesis" at once (every stat x0.9). A fragment's power is
 * 1 + ln(highestCharge + 1) / 60 * ((numCharge + 1) / 5)^0.07 * power * boosters * StaneksGiftPowerMultiplier (2 in BN13),
 * where highestCharge is the most threads one chargeFragment call ever used on it. So threads matter (log), the count of
 * charges hardly does (^0.07). */

export const GIFT = "Stanek's Gift - Genesis"
export const CHURCH = "Church of the Machine God"
export const CONFIG = "stanek_config.json"
export const STATUS = "stanek_status.json"
/** Fragment types (bundle enum). */
export const TYPES = { HackingSpeed: 3, HackingMoney: 4, HackingGrow: 5, Hacking: 6, Strength: 7, Defense: 8, Dexterity: 9,
  Agility: 10, Charisma: 11, HacknetMoney: 12, HacknetCost: 13, Rep: 14, WorkMoney: 15, Crime: 16, Bladeburner: 17, Booster: 18 }
export const DEFAULT_PRIORITY = [TYPES.Hacking, TYPES.Rep, TYPES.HackingSpeed, TYPES.HackingMoney, TYPES.HackingGrow]

/** Why augmentation buying must wait, or null when it may go ahead.
 * Holds only where the profile's stanek_config.json sets requireGiftBeforeAugs (bn13); everywhere else the file is
 * absent and nothing changes. Lifts once the Gift is owned, or once the setup script found it can no longer be
 * accepted in this node (status.refused for this nodeResetAt): holding then would only stall the run. */
export function giftHoldReason(config, owned, status = null, nodeResetAt = null) {
  if (!config || config.requireGiftBeforeAugs !== true) return null
  if ((owned || []).includes(GIFT)) return null
  if (status?.refused && (nodeResetAt == null || status.nodeResetAt === nodeResetAt)) return null
  return `Stanek's Gift not accepted yet: no augmentation is bought before it (the Church refuses anyone with one)`
}

function readJson(ns, file) {
  try { return JSON.parse(ns.read(file) || "null") } catch { return null }
}

/** giftHoldReason from the game's files (0GB). `owned` is the caller's own owned-and-queued list. */
export function readGiftHold(ns, owned, nodeResetAt = null) {
  return giftHoldReason(readJson(ns, CONFIG), owned, readJson(ns, STATUS), nodeResetAt)
}

/** Fragments to try, in order: every definition of each priority type (most power first), each up to its limit.
 * Boosters are left out (they cannot be charged; placing them next to the Hacking fragment is a later refinement). */
export function layoutOrder(defs, priority = DEFAULT_PRIORITY) {
  const out = []
  for (const type of priority) {
    const ofType = (defs || []).filter((d) => d.type === type && type !== TYPES.Booster)
      .sort((a, b) => (b.power - a.power) || (a.id - b.id))
    for (const d of ofType) for (let n = 0; n < Math.max(1, Number(d.limit) || 1); n++) out.push(d.id)
  }
  return out
}

/** Every (x, y, rotation) on a width x height grid, top-left first. */
export function positions(width, height) {
  const out = []
  for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) for (let rotation = 0; rotation < 4; rotation++) out.push({ x, y, rotation })
  return out
}

/** Charger threads: a share of home's max RAM, within what is free now, at least minThreads or none. */
export function chargeThreads({ maxRam, freeRam, share = 0.25, ramPerThread = 2, minThreads = 1, maxThreads = Infinity }) {
  const want = Math.floor((Number(maxRam) || 0) * share / ramPerThread)
  const fit = Math.floor((Number(freeRam) || 0) / ramPerThread)
  const threads = Math.min(want, fit, maxThreads)
  return threads >= minThreads ? threads : 0
}

/** GB of home RAM stanek_manager.js asks residents to leave free (capital_policy homeHoldFiles): the setup script while
 * the gift still needs it, plus what the charger lacks of its share of home's max RAM. */
export function homeHoldGb({ needSetup = false, setupRam = 0, maxRam = 0, share = 0.25, ramPerThread = 2, minThreads = 1, runningThreads = 0 }) {
  const want = Math.floor((Number(maxRam) || 0) * share / ramPerThread)
  const charger = want >= minThreads ? Math.max(0, want - (Number(runningThreads) || 0)) * ramPerThread : 0
  return (needSetup ? Number(setupRam) || 0 : 0) + charger
}

/** Relaunch the charger when the target has grown by `grow` times what runs (log gain: only big steps are worth a restart). */
export function shouldRelaunch(running, target, grow = 1.5) {
  if (!(target > 0)) return false
  if (!(running > 0)) return true
  return target >= running * grow
}

/** The game's power formula (for status and tests). */
export function fragmentPower({ highestCharge = 0, numCharge = 0, power = 1, boost = 1, nodeMult = 2 }) {
  return 1 + Math.log(highestCharge + 1) / 60 * Math.pow((numCharge + 1) / 5, 0.07) * power * boost * nodeMult
}
