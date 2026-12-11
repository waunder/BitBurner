/**
 * End-game phase switch for nodes where an install resets cash (BN8): Daedalus invites at N installed
 * augmentations, `cashTarget` of CASH and hacking `hackTarget`, all in one cycle, and The Red Pill must be
 * bought in that same cycle (an install drops faction membership). Installs raise the hacking multiplier;
 * they also restart both the cash and the exp from zero.
 *
 * Rule (build session 2026-12-10, Ken: "Make your own choices; measure the results and adjust accordingly."):
 * once the count is installed, HOLD installs while finishing both gates in this cycle is no slower than
 * installing the batch now and starting both over (`marginHours` slack in favour of holding). In Daedalus
 * without The Red Pill, always hold. With The Red Pill in the batch, hand back to the normal advice.
 * Near the gate, ask the trader to sell so cash (not shares) meets the invite.
 *
 * Inputs are measured in the cycle (exp per hour, multiplier inferred from level and exp) except the
 * cash growth rate, a config value the check-in reviews against `cashGrowthMeasured`.
 */

export const DEFAULTS = {
  faction: "Daedalus", pill: "The Red Pill", hackTarget: 2500, cashTarget: 100e9, startCash: 250e6,
  cashGrowthPerHour: 0.3, marginHours: 0.5, liquidateAt: 1.02, minCycleHours: 1,
}

/** Hacking level multiplier implied by a level and its exp (the game's skill formula). */
export function impliedMult(level, exp) {
  const base = 32 * Math.log(Number(exp) + 534.6) - 200
  return base > 0 && level > 0 ? Number(level) / base : null
}

/** Exp a level needs at a multiplier. */
export function expForLevel(level, mult) {
  return Math.max(0, Math.exp((level / mult + 200) / 32) - 534.6)
}

/** Hours to `target` level from `exp` at `rate` exp/h; 0 if reached, Infinity without a rate. */
export function hackHours({ target, mult, exp = 0, rate }) {
  const need = expForLevel(target, mult) - exp
  if (need <= 0) return 0
  return rate > 0 ? need / rate : Infinity
}

/** Hours for compounding at `growth` (ln per hour) to take `from` to `to`. */
export function cashHours({ from, to, growth }) {
  if (from >= to) return 0
  return growth > 0 && from > 0 ? Math.log(to / from) / growth : Infinity
}

const round = (x) => (Number.isFinite(x) ? Math.round(x * 100) / 100 : null)

/**
 * @param {object} p
 * @param {object} p.config      merged over DEFAULTS
 * @param {number} p.installed   installed augmentation count
 * @param {number} p.need        count Daedalus needs (rules.daedalusAugs)
 * @param {boolean} p.joined     member of the end-game faction
 * @param {boolean} p.pillHeld   The Red Pill owned, queued, or in the install plan
 * @param {number} p.level, p.exp hacking level and exp this cycle
 * @param {number} p.cycleHours  hours since the last install
 * @param {number} p.netWorth    cash plus spendable shares
 * @param {number} p.cash        cash alone
 * @param {{hacking?:number, hacking_exp?:number}[]} p.batchStats stats of what an install now would add
 */
export function endgamePlan({ config = {}, installed, need = 30, joined = false, pillHeld = false, level, exp, cycleHours, netWorth, cash = netWorth, batchStats = [] }) {
  const c = { ...DEFAULTS, ...config }
  const mult = impliedMult(level, exp)
  const rate = cycleHours >= c.minCycleHours && exp > 0 ? exp / cycleHours : null
  const growthMeasured = cycleHours >= c.minCycleHours && netWorth > 0 ? Math.log(netWorth / c.startCash) / cycleHours : null
  const g = c.cashGrowthPerHour
  const batchHack = batchStats.reduce((m, s) => m * (Number(s?.hacking) || 1), 1)
  const batchExp = batchStats.reduce((m, s) => m * (Number(s?.hacking_exp) || 1), 1)
  const out = {
    phase: "build", hold: false, liquidate: false, mult: round(mult), expPerHour: rate && Math.round(rate),
    cashGrowthUsed: g, cashGrowthMeasured: round(growthMeasured), batchHackMult: round(batchHack), batchExpMult: round(batchExp),
    gates: {
      count: { now: installed, target: need },
      hacking: { now: level, target: c.hackTarget, hoursLeft: null },
      cash: { now: Math.round(cash), netWorth: Math.round(netWorth), target: c.cashTarget, hoursLeft: null },
    },
    holdHours: null, installHours: null, reason: "",
  }
  const hackLeft = mult ? hackHours({ target: c.hackTarget, mult, exp, rate }) : null
  const cashLeft = cashHours({ from: netWorth, to: c.cashTarget, growth: g })
  out.gates.hacking.hoursLeft = round(hackLeft)
  out.gates.cash.hoursLeft = round(cashLeft)
  if (pillHeld) return { ...out, phase: "pill", reason: `${c.pill} is held or planned: normal install advice` }
  if (joined) return { ...out, phase: "joined", hold: true, reason: `in ${c.faction}: hold until ${c.pill} is bought (an install drops the membership)` }
  if (installed < need) return { ...out, reason: `${installed} of ${need} augmentations installed: installs continue` }
  if (!mult || !rate) return { ...out, phase: "gate", reason: "measuring: exp rate needs an hour of this cycle; no hold yet" }
  const holdHours = Math.max(hackLeft, cashLeft)
  const fresh = Math.max(
    hackHours({ target: c.hackTarget, mult: mult * batchHack, exp: 0, rate: rate * batchExp }),
    cashHours({ from: c.startCash, to: c.cashTarget, growth: g }))
  out.holdHours = round(holdHours)
  out.installHours = round(fresh)
  const atGate = level >= c.hackTarget && netWorth >= c.cashTarget * c.liquidateAt
  const hold = holdHours <= fresh + c.marginHours
  return {
    ...out, phase: "gate", hold, liquidate: atGate,
    reason: (hold
      ? `hold installs: both gates in ${out.holdHours}h this cycle vs ${out.installHours}h after an install`
      : `install allowed: ${out.installHours}h after an install beats ${out.holdHours}h holding`) +
      (atGate ? `; at the gate: sell shares so cash meets ${c.faction}'s invite` : ""),
  }
}

/** The advisor's verdict after the end-game rule: hold replaces install, wait and build. */
export function applyEndgame(advice, plan) {
  if (!plan) return advice
  if (!plan.hold) return { ...advice, endgame: plan }
  return { ...advice, verdict: "hold", reason: `${plan.reason} (advisor said ${advice.verdict}: ${advice.reason})`, endgame: plan }
}
