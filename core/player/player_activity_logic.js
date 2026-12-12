/** Pure, testable policy for the one player-controlled activity. */

const PHYSICAL_SKILLS = ["strength", "defense", "dexterity", "agility"]

function number(value) {
  return Number.isFinite(Number(value)) ? Number(value) : 0
}

/**
 * Pick the next player activity from explicit, observable gates only.
 *
 * `physicalTarget` is deliberately a configuration value, rather than a
 * guessed augmentation property: the game does not expose faction-invitation
 * requirements through Singularity. The supplied default is the known 30 in
 * each combat stat Slum Snakes gate. Set it to 0 to leave physical training
 * entirely out of automatic control.
 */
/** Best crime by money rate when cash is short, otherwise by karma rate. The game reports karma lost as positive. */
export function pickCrime(rows, cashShort) {
  let best = null
  for (const { crime, chance, time, karma, money } of rows) {
    if (!(time > 0)) continue
    const candidate = {
      action: "crime", crime, chance,
      expectedKarmaPerSecond: Math.abs(karma) * chance / (time / 1000),
      expectedMoneyPerSecond: money * chance / (time / 1000),
    }
    const key = cashShort ? "expectedMoneyPerSecond" : "expectedKarmaPerSecond"
    if (candidate[key] > 0 && Number.isFinite(candidate[key]) && (!best || candidate[key] > best[key])) best = candidate
  }
  return best
}

// bitburner-src dev, src/Faction/FactionInfo.tsx, TheCovenant inviteReqs:
// [haveAugmentations(20), haveMoney(75e9), haveSkill("hacking", 850), haveCombatSkills(850)]
// haveAugmentations counts installed augmentations only (src/Faction/FactionJoinCondition.ts).
export const COVENANT = { faction: "The Covenant", augs: 20, money: 75e9, hacking: 850, combat: 850 }

// bitburner-src dev, src/PersonObjects/formulas/skill.ts: level = floor(mult * (32 * ln(exp + 534.6) - 200)).
// The effective mult (augmentations x BitNode) is inferred from the current level and exp.
export function expForLevel(level, exp, target) {
  const base = 32 * Math.log(number(exp) + 534.6) - 200
  const mult = base > 0 ? number(level) / base : 0
  if (!(mult > 0)) return null
  return Math.exp((target / mult + 200) / 32) - 534.6
}

/** Gym hours to lift every combat stat to the Covenant gate, or null when exp is not reported. */
export function covenantGymHours(player, expPerSecond) {
  let seconds = 0
  for (const skill of PHYSICAL_SKILLS) {
    const level = number(player.skills?.[skill])
    if (level >= COVENANT.combat) continue
    if (!Number.isFinite(Number(player.exp?.[skill]))) return null
    const need = expForLevel(level, player.exp[skill], COVENANT.combat)
    if (need === null) return null
    seconds += Math.max(0, need - number(player.exp[skill])) / expPerSecond
  }
  return seconds / 3600
}

/**
 * Train toward The Covenant's stat gates once its augmentation and money gates are close.
 * Off unless `covenantTarget` is true, and BN10 only: the faction's sleeve shop works nowhere else.
 */
function covenantTraining({ player, augmentation, config, bitNode }) {
  if (config.covenantTarget !== true || Number(bitNode) !== 10) return null
  if ((player.factions || []).includes(COVENANT.faction)) return null
  const owned = number(augmentation?.installedCount) + number(augmentation?.queuedCount)
  const fraction = Math.min(1, Math.max(0, number(config.covenantCloseFraction ?? 0.5)))
  if (owned < COVENANT.augs || number(player.money) < COVENANT.money * fraction) return null
  // Combat exp per level grows exponentially; at low multipliers 850 is out of reach and gym time is wasted.
  const hours = covenantGymHours(player, Math.max(1, number(config.covenantGymExpPerSec ?? 20)))
  if (hours !== null && hours > number(config.covenantMaxTrainHours ?? 48)) return null
  const weakest = PHYSICAL_SKILLS
    .map((skill) => ({ skill, level: number(player.skills?.[skill]) }))
    .filter((item) => item.level < COVENANT.combat)
    .sort((a, b) => a.level - b.level || PHYSICAL_SKILLS.indexOf(a.skill) - PHYSICAL_SKILLS.indexOf(b.skill))[0]
  if (weakest) {
    return {
      action: "gym", gym: config.gym || "Powerhouse Gym", city: config.gymCity || "Sector-12", stat: weakest.skill,
      target: COVENANT.combat, current: weakest.level,
      reason: `${weakest.skill} ${weakest.level}/${COVENANT.combat}: The Covenant invite needs all combat stats ${COVENANT.combat}`,
      confidence: "HIGH",
    }
  }
  const hacking = number(player.skills?.hacking)
  if (hacking < COVENANT.hacking) {
    return {
      action: "algorithms", university: config.university || "Rothman University", city: config.universityCity || "Sector-12", course: "Algorithms",
      required: COVENANT.hacking, host: COVENANT.faction,
      reason: `H${hacking} → H${COVENANT.hacking} for The Covenant invite`, confidence: "HIGH",
    }
  }
  return null
}

/**
 * Which other controller holds the player's one action slot, or null. A graft in progress
 * (work type GRAFTING) always holds, even without a status file: starting other work cancels it
 * with no refund. Status files count only while fresh (written within freshMs).
 */
export function externalPlayerOwner({ now, currentWork = null, graft = null, blade = null, freshMs = 2 * 60 * 1000 } = {}) {
  if (currentWork?.type === "GRAFTING") return "graft_controller.js (graft in progress)"
  const fresh = (status) => Boolean(status?.ownsPlayer) && Number(now) - Number(status.ts || 0) < freshMs
  if (fresh(graft)) return "graft_controller.js"
  if (fresh(blade)) return "bladeburner.js"
  return null
}

/** Dark web prices of TOR and the five port openers (fixed in the game). */
export const DARKWEB = { tor: 200e3, "BruteSSH.exe": 500e3, "FTPCrack.exe": 1.5e6, "relaySMTP.exe": 5e6, "HTTPWorm.exe": 30e6, "SQLInject.exe": 250e6 }
export const SQLINJECT_HACKING = 750

/**
 * After The Red Pill is installed, the World Daemon needs all five port openers on home, and SQLInject.exe ($250m)
 * is the one cash may not reach: an install resets cash (BN8: to $250m) and TOR and the other four cost $37.2m first
 * (2026-12-12: SQLInject was missing and the finish failed with rooted:false). When the cash still short of the
 * missing ones is more than `incomePerSec` earns in `waitSec`, the player writes SQLInject itself (createProgram);
 * capital_manager.js buys it the moment cash allows. Null when not needed.
 * @param {{pillInstalled:boolean, programs:string[], hasTor:boolean, money:number, hacking:number, incomePerSec?:number, waitSec?:number}} p
 */
export function endgameProgramWork({ pillInstalled = false, programs = [], hasTor = false, money = 0, hacking = 0, incomePerSec = 0, waitSec = 1800 } = {}) {
  const name = "SQLInject.exe"
  if (!pillInstalled || programs.includes(name) || number(hacking) < SQLINJECT_HACKING) return null
  const missing = Object.keys(DARKWEB).filter((key) => key !== "tor" && !programs.includes(key))
  const cost = (hasTor ? 0 : DARKWEB.tor) + missing.reduce((sum, key) => sum + DARKWEB[key], 0)
  const short = cost - number(money)
  if (short <= Math.max(0, number(incomePerSec)) * waitSec) return null
  return {
    action: "createProgram", program: name,
    reason: `create ${name} for the World Daemon: cash $${Math.round(number(money) / 1e6)}m of $${Math.round(cost / 1e6)}m for TOR and the port openers`,
    confidence: "HIGH",
  }
}

export function choosePlayerActivity({ player = {}, nextGate = null, augmentation = null, crimeCandidate = null, config = {}, bitNode = null, externalOwner = null, endgameProgram = null } = {}) {
  const override = String(config.override || "auto").toLowerCase()
  if (config.enabled === false || override === "manual") {
    return { action: "hold", reason: "manual override is active", confidence: "HIGH" }
  }
  // Another controller (bladeburner.js) holds the player's one action slot.
  if (externalOwner) return { action: "hold", reason: `player owned by ${externalOwner}`, confidence: "HIGH" }
  // The run's last gate (the World Daemon) outranks every other use of the player once The Red Pill is installed.
  if (endgameProgram) return endgameProgram

  if (override === "algorithms") {
    return { action: "algorithms", university: config.university || "Rothman University", city: config.universityCity || "Sector-12", course: "Algorithms", reason: "explicit Algorithms override", confidence: "HIGH" }
  }
  if (override === "crime") {
    return crimeCandidate
      ? { ...crimeCandidate, reason: "explicit crime override", confidence: "HIGH" }
      : { action: "hold", reason: "crime override selected, but crime API is unavailable", confidence: "LOW" }
  }

  const target = Math.max(0, number(config.physicalTarget ?? 30))
  if (override === "physical" || (override === "auto" && target > 0)) {
    const weakest = PHYSICAL_SKILLS
      .map((skill) => ({ skill, level: number(player.skills?.[skill]) }))
      .filter((item) => item.level < target)
      .sort((a, b) => a.level - b.level || PHYSICAL_SKILLS.indexOf(a.skill) - PHYSICAL_SKILLS.indexOf(b.skill))[0]
    if (weakest) {
      return {
        action: "gym", gym: config.gym || "Powerhouse Gym", city: config.gymCity || "Sector-12", stat: weakest.skill,
        target, current: weakest.level,
        reason: `${weakest.skill} ${weakest.level}/${target}: physical baseline for Slum Snakes`,
        confidence: "HIGH",
      }
    }
  }

  // Darknet labs gate on charisma, and logins speed up with it. Worth more than
  // Algorithms now xp_filler.js supplies hacking XP. Off when charismaTarget is 0.
  const charismaTarget = Math.max(0, number(config.charismaTarget))
  const charisma = number(player.skills?.charisma)
  // A fresh install has no cash for travel or tuition, and a refused course leaves the player idle.
  const trainingCash = number(config.minTrainingCash ?? 1e7)
  if (override === "auto" && number(player.money) < trainingCash && crimeCandidate) {
    return { ...crimeCandidate, reason: `crime for cash ${number(player.money).toFixed(0)}/${trainingCash} before training`, confidence: "HIGH" }
  }
  if (override === "auto") {
    const covenant = covenantTraining({ player, augmentation, config, bitNode })
    if (covenant) return covenant
  }
  // karmaFirst: the gang's karma gate outranks the small rep targets of a fresh node (BN10 run 4).
  const firstKarma = Number(config.crimeKarmaTarget)
  if (override === "auto" && config.karmaFirst === true && crimeCandidate
    && Number.isFinite(firstKarma) && number(player.karma) > firstKarma) {
    return { ...crimeCandidate, reason: `crime for karma ${number(player.karma).toFixed(0)} → ${firstKarma} (karmaFirst)`, confidence: "HIGH" }
  }
  // Corporate factions invite on company rep alone, and sell the charisma augmentations the later labs need.
  const corp = config.companyTarget
  if (override === "auto" && corp?.company && !(player.factions || []).includes(corp.company)) {
    return { action: "company", company: corp.company, field: corp.field || "Business", reason: `company rep at ${corp.company} until its faction invites`, confidence: "HIGH" }
  }
  // Ken's named picks take faction work ahead of everything else, charisma augmentations included.
  const priorityAug = override === "auto" ? repTarget(player, augmentation, config, new Set(config.priorityAugs || [])) : null
  if (priorityAug) {
    return {
      action: "faction", faction: priorityAug.faction, workType: config.factionWorkType || "hacking",
      augmentation: priorityAug.name, repGap: number(priorityAug.repGap), price: number(priorityAug.price),
      reason: `${priorityAug.faction} needs +${Math.ceil(number(priorityAug.repGap))} rep for ${priorityAug.name} (priority)`,
      confidence: "HIGH",
    }
  }
  // Favor at the donation threshold lets aug_install.js buy rep (and NeuroFlux) with cash, which is in surplus.
  // Favor is banked at each install, so this works the faction until favor + pending gain reaches it.
  const push = override === "auto" ? favorPush(player, augmentation, config) : null
  if (push) return push
  // Level scales with the multiplier but only the log of exp, so charisma augmentations beat Leadership.
  // Later labs need more than charismaTarget, so this does not stop at it.
  const charismaAug = override === "auto" ? repTarget(player, augmentation, config, new Set(config.charismaAugs || [])) : null
  if (charismaAug) {
    return {
      action: "faction", faction: charismaAug.faction, workType: config.factionWorkType || "hacking",
      augmentation: charismaAug.name, repGap: number(charismaAug.repGap), price: number(charismaAug.price),
      reason: `${charismaAug.faction} needs +${Math.ceil(number(charismaAug.repGap))} rep for ${charismaAug.name}`,
      confidence: "HIGH",
    }
  }
  if (override === "auto" && charisma < charismaTarget) {
    return {
      action: "leadership", university: config.charismaUniversity || "ZB Institute of Technology",
      city: config.charismaCity || "Volhaven", course: "Leadership", target: charismaTarget, current: charisma,
      reason: `charisma ${charisma}/${charismaTarget} for darknet labs`, confidence: "HIGH",
    }
  }

  // xp_filler.js supplies hacking XP, so with an install pending rep is the scarce input.
  const hacking = number(player.skills?.hacking)
  if (nextGate && number(nextGate.required) > hacking && !(config.repBeforeGates && override === "auto" && hasRepTarget(player, augmentation, config))) {
    return {
      action: "algorithms", university: config.university || "Rothman University", city: config.universityCity || "Sector-12", course: "Algorithms",
      required: number(nextGate.required), host: nextGate.host,
      reason: `H${hacking} → H${number(nextGate.required)} for ${nextGate.host}`,
      confidence: "HIGH",
    }
  }

  const candidate = repTarget(player, augmentation, config)
  if (candidate) {
    return {
      action: "faction", faction: candidate.faction, workType: config.factionWorkType || "hacking",
      augmentation: candidate.name, repGap: number(candidate.repGap), price: number(candidate.price),
      reason: `${candidate.faction} needs +${Math.ceil(number(candidate.repGap))} rep for ${candidate.name}`
        + (candidate.cashReady ? " (cash ready)" : " (rep ahead of cash within configured range)"),
      confidence: candidate.cashReady ? "HIGH" : "MEDIUM",
    }
  }

  const karmaTarget = Number(config.crimeKarmaTarget)
  if (Number.isFinite(karmaTarget) && number(player.karma) > karmaTarget && crimeCandidate) {
    return { ...crimeCandidate, reason: `crime for karma ${number(player.karma).toFixed(0)} → ${karmaTarget}`, confidence: "HIGH" }
  }

  return { action: "hold", reason: "no actionable Hack gate, reachable faction reputation target, or karma requirement", confidence: "LOW" }
}

/** Unfocused work pays 80% rep, and unfocused crime 80% karma, money and exp (v3.0.1 CrimeWork.commit). Retried hourly, so anyone can leave the work page for a while. */
export function shouldFocus({ config = {}, action, selected, focused, now, lastFocusAt = 0, retryMs = 60 * 60 * 1000 } = {}) {
  return config.focusWork === true && selected === true && focused === false
    && ["company", "faction", "crime"].includes(action) && now - lastFocusAt >= retryMs
}

export function actionKey(decision) {
  if (!decision || decision.action === "hold") return "hold"
  if (decision.action === "gym") return `gym:${decision.gym}:${decision.stat}:${decision.target}`
  if (decision.action === "algorithms") return `algorithms:${decision.university}:${decision.course}`
  if (decision.action === "leadership") return `leadership:${decision.university}:${decision.course}`
  if (decision.action === "faction") return `faction:${decision.faction}:${decision.workType}`
  if (decision.action === "crime") return `crime:${decision.crime}`
  if (decision.action === "company") return `company:${decision.company}`
  if (decision.action === "createProgram") return `createProgram:${decision.program}`
  return String(decision.action)
}

const GYM_STATS = { str: "strength", def: "defense", dex: "dexterity", agi: "agility" }

/**
 * A gym class at or past the target it was started for. The cooldown would only keep it training:
 * after BN12 install 2 (2026-11-21 18:36-19:06) each of the four 30s took 10 minutes, strength to 181.
 * A Covenant pick (target 850) below target keeps the cooldown, or the weakest stat would change every minute.
 */
export function gymFinished({ currentWork = null, player = {}, desired = null, config = {} } = {}) {
  const skill = currentWork?.type === "CLASS" ? GYM_STATS[currentWork.classType] : null
  if (!skill) return false
  const target = desired?.action === "gym" ? number(desired.target) : number(config.physicalTarget ?? 30)
  return number(player.skills?.[skill]) >= target
}

export function shouldSwitch({ now, previous = {}, desired, cooldownMs = 10 * 60 * 1000, finished = false } = {}) {
  if (!desired || desired.action === "hold") return { switch: false, reason: desired?.reason || "hold" }
  const key = actionKey(desired)
  // A prior failed launch must not permanently masquerade as an active
  // activity merely because it recorded the desired key. A finite timestamp
  // is our durable proof that the Singularity call actually accepted it.
  if (previous.actionKey === key && Number.isFinite(previous.lastSwitchAt)) return { switch: false, reason: "already selected" }
  if (finished) return { switch: true, reason: "current training reached its target" }
  if (Number.isFinite(previous.lastSwitchAt) && now - previous.lastSwitchAt < cooldownMs) {
    return { switch: false, reason: `cooldown ${Math.ceil((cooldownMs - (now - previous.lastSwitchAt)) / 1000)}s` }
  }
  return { switch: true, reason: "new evidence-backed activity" }
}

function repTarget(player, augmentation, config, only = null) {
  const targets = augmentation?.ok
    ? (augmentation.workCandidates || [augmentation.workCandidate || augmentation.candidate].filter(Boolean))
    : []
  const repPriceLimit = number(player.money) * Math.max(1, number(config.repInvestmentMaxPriceMultiple ?? 250))
  // An augmentation another faction already sells us needs no more rep anywhere.
  const repReady = new Set(targets.filter((item) => number(item.repGap) <= 0).map((item) => item.name))
  // A faction at the donation threshold sells rep for cash (aug_install.js), so working it, or any
  // other faction selling the same augmentation, for that rep wastes the time. Not at a threshold of 0
  // (BN8): every faction takes donations but cash is the scarce input, so work still earns rep for free.
  const donationsSpareWork = augmentation?.favorToDonate !== 0
  const bought = (item) => donationsSpareWork && item.donatable === true
  const cashBought = new Set(targets.filter(bought).map((item) => item.name))
  // The gang faction sells these; its rep comes from the gang, never from player work. A row stays
  // workable only while its own gap is smaller than the gang's: a new gang (154 rep, 2026-11-12)
  // would otherwise strand the player 2.3k short of CSP Gen I at CyberSec for ~290h of gang rep.
  const gangSells = new Set(augmentation?.gangSells || [])
  const gangCovers = (item) => gangSells.has(item.name)
    && !(number(item.repGap) < number(item.repRequired) - number(augmentation?.gangRep))
  // A name sold by several workable factions keeps a row per faction: the bundle score below
  // credits a faction with every name its rep reaches, so the cheapest route wins on value per rep.
  const eligible = targets
    .filter((item) => (!only || only.has(item.name)) && !repReady.has(item.name) && !cashBought.has(item.name) && !gangCovers(item)
      && item.canWorkForRep !== false && !bought(item) && number(item.repGap) > 0 && item.faction
      && (item.cashReady || number(item.price) <= repPriceLimit))
    // Valued candidates (augmentation_readiness.js, install_advisor_logic.js weights) rank by value per rep,
    // since rep time is the cost; a zero-value one is not worth the time. Named lists (`only`) and
    // unvalued data keep the old order: with cash in hand the smallest gap, otherwise the cheapest.
    .filter((item) => only || !Number.isFinite(item.value) || item.value > 0)
  // Rep at one faction unlocks all its cheaper augmentations too, so a target is worth the distinct
  // valued names that faction's rep reaches by then (Ken: DataJack on The Black Hand on the way).
  const bundle = (target) => {
    const names = new Map()
    for (const item of eligible) {
      if (item.faction === target.faction && number(item.repGap) <= number(target.repGap) && Number.isFinite(item.value)) names.set(item.name, item.value)
    }
    return [...names.values()].reduce((sum, value) => sum + value, 0)
  }
  return eligible
    .sort((a, b) => Number(b.cashReady) - Number(a.cashReady)
      || (!only && Number.isFinite(a.value) && Number.isFinite(b.value)
        ? bundle(b) / number(b.repGap) - bundle(a) / number(a.repGap) : 0)
      || (a.cashReady
        ? number(a.repGap) - number(b.repGap) || number(a.price) - number(b.price)
        : number(a.price) - number(b.price) || number(a.repGap) - number(b.repGap)))[0]
}

export function favorPush(player, augmentation, config) {
  const faction = config.favorTarget
  if (!faction || !(player.factions || []).includes(faction)) return null
  const row = augmentation?.ok ? augmentation.favor?.[faction] : null
  if (!row) return null
  const threshold = number(augmentation.favorToDonate ?? 150)
  const projected = number(row.favor) + number(row.gain)
  if (projected >= threshold) return null
  return {
    action: "faction", faction, workType: config.factionWorkType || "hacking",
    reason: `${faction} favor ${number(row.favor).toFixed(0)} +${number(row.gain).toFixed(1)} pending → ${threshold} for donations`,
    confidence: "HIGH",
  }
}

function hasRepTarget(player, augmentation, config) {
  return Boolean(repTarget(player, augmentation, config))
}
