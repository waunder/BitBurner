# Processes

September 12 finite-worker compatibility: `cct_worker_pool.js` treats action workers whose second argument is `once` as protected processes. Maintenance augmentation assessments and contract work can no longer reclaim their hosts mid-cohort; they may report no safe worker until capacity becomes available. Legacy action loops are reclaimed only when free RAM is insufficient. Running maintenance and contract callers must restart to load this module change.

What each script is, what it reads and writes, and how they fit together —
from rooting a server through to restarting the bot without a keystroke.

`CLAUDE.md` covers the environment constraints and working rules; the audit
reports in this directory cover *why* the current design is what it is. This
file is the map.

Keep it current. If a script gains an argument, a file, or a failure mode,
it changes here in the same commit.

## Current working state — 2026-08-18

The tiered governance apparatus described in this section through
2026-08-16 (directive ledger, promotion-state machine, auditor tool, R8
controller/canary apparatus) is retired — it produced a genuine deadlock,
not just overhead. See `AGENTS.md`'s "Working method" section for why and
what replaced it: `docs/agent-working-agreement.md` for the portable
working method, `STATE.md` for current objective/status, and `AGENTS.md`'s
short stop-list for the few things that still need Ken directly.

- The `startup.js` core MCP baseline is established and runs normally.
- The adaptive stock trader is live with Ken's explicit 2026-08-18 capital
  approval. Faction sharing remains off; see `AGENTS.md`'s stop-list for
  what re-enabling it needs. **This line's "IPvGO... remains off" was stale**
  — `ipvgo_status.json` shows 12,700+ lifetime games under `mcts-ucb1-v2`
  alone, i.e. it has been running live for some time; Darknet was also
  cleared off the stop-list 2026-09-04 (see `AGENTS.md`). See
  `docs/ipvgo-strategy.md`'s 2026-09-05 section for the current algorithm
  generation and the freeze fix shipped that day.
- Formulas R8: the shadow monitor has been live-validated (see
  `docs/evidence/`); the switch-veto integration is implemented and tested
  and is the current active objective — see `STATE.md`.

---

## Repo layout and profiles

The repo and the game are laid out differently. In the game every script stays at its flat
path (`mcp.js`, `dnet_lib.js`, `hacking/crawler.js`), so no import changes. In the repo the
same files live in a tree, and a manifest maps game path to repo path. Design and rationale:
`docs/architecture-profiles.md`.

- `core/` runs in every BitNode (`core/mcp`, `capital`, `player`, `hud`, `contracts`, `gang`,
  `ipvgo`, `lib`, `startup`, `maintenance`, `hacking`, `scripts`, `config`). `core/dev` holds
  unshipped diagnostics. `core/manifest.json` lists the core files and config defaults.
- `profiles/<name>/` adds what one BitNode needs: `bn15` (the `dnet_*` darknet family and the
  BN15-tuned `player_activity_config.json`), `bn10` (`sleeve_*`), `_template`.
  `profile.json` has `files`, `config` (overrides of core config), `startup`, `bitnodes`, `extends`.
- `python tools/profile.py build <profile>` merges core and profile into `sync_manifest.json`
  (generated, committed; its header names the active profile). `plan <profile>` previews a switch
  offline. `switch <profile> --live` and `check` talk to the game: see the profile section of
  `docs/governance.md` and `docs/bn10-plan.md`.
- `python tools/stage.py <profile>` copies the merged set, at game paths, plus each script's
  `*.test.js`, into `build/<profile>/`. **Every `node --test ...` command in this file runs there**
  (`cd build/bn15 && node --test dnet_lib.test.js`), because tests import each other by game path.
- Telemetry the daemon pulls from the game (`mcp_status.json`, `mcp_events.txt`, the `PULL_FILES`
  list in `tools/bb_remote.py`) is written to `runtime/<game path>` and is gitignored. Read
  status files there, not at the repo root. `tools/mcp_status_parser.py` reads `runtime/mcp_status.json`.

## The map

`select_gang_policy.js` is the in-game selector for `gang_capital_policy.json`.
Run `run select_gang_policy.js` on home and choose progression, earning
capacity, augmentation, or cancel. Progression and augmentation disable
equipment purchases; earning capacity enables them subject to the controller's
source master gate and ROI/cash limits. The controller reads the JSON during
its normal loop, so the policy change does not require a restart. The script
is delivered through `sync_manifest.json`.

```mermaid
flowchart TB
    subgraph root["Rooting — grows the worker pool"]
        crawler[crawler.js] -->|per unrooted server| worm[worm.js]
        worm -->|ns.nuke| pool[(rooted hosts)]
    end

    subgraph farm["Farming — earns the money"]
        mcp[mcp.js] -->|scp + exec| actions["scripts/weaken.js<br/>scripts/grow.js<br/>scripts/hack.js"]
        pool -.->|scanned each tick| mcp
        actions -->|act on| target[(target server)]
    end

    subgraph obs["Observation"]
        mcp -->|writes each tick| status[(mcp_status.json)]
        mcp -->|writes on change| logfile[(mcp_status_log.txt)]
        status --> hud[mcp_hud.js]
        status --> xppanel[mcp_xp.js]
        pool -.->|scanned| stats[get_stats.js]
        status -.->|after Remote API pull| parser[mcp_status_parser.py]
        player[(player state)] -.->|ns.getMoneySources| moneypanel[mcp_money.js]
        player -.->|ns.stock.*| stockpanel[mcp_stocks.js]
    end

    subgraph life["Lifecycle"]
        boot["startup.js<br/>(killall, then relaunch)"] -->|ns.run, in order| sup[mcp_supervisor.js]
        boot --> crawler
        boot --> mcp
        boot --> hud[mcp_hud.js]
        boot --> stats
        flag[(mcp_restart.txt)] --> sup
        sup --> restart[restart_mcp.js]
        restart -->|kill + relaunch| mcp
        dumpreq[(mcp_dump_request.txt)] --> sup
        sup -->|renders| dumptail[mcp_dump tail window]
    end

    subgraph direct["Direct Remote API connection — both directions live-confirmed by 2026-08-14"]
        daemon["bb_remote.py daemon<br/>(persistent, local control channel,<br/>full resync/pull on every (re)connect)"]
        daemon -->|pushFile, confirmed by getFile readback| flag
        daemon ==>|getFile, routine pull, full pull on (re)connect + 2s incremental, live-confirmed| status
        daemon ==>|getFile, routine pull — same as above| logfile
        daemon ==>|pushFile, routine manifest sync, live-confirmed| mcp
        daemon ==>|pushFile, routine sync| actions
    end

    subgraph out["Outside the game"]
        cdp["CDP watcher<br/>(scratchpad, session-scoped)"] -.->|reads the DOM| hud
        cdp -.->|reads the DOM| dumptail
    end
```

Three things are worth reading off that diagram:

- **Nothing in `mcp.js` roots servers.** The worker pool only grows while
  `crawler.js` is running and you own the port-opener `.exe`s each server
  needs. If the bot looks starved for RAM, check the crawler first.
- **`mcp_status.json` is the single source of truth for observation.** The HUD
  reads it, the parser reads it, and the out-of-game watcher reads the HUD.
  Nothing downstream re-derives the numbers, so nothing downstream can
  disagree with the orchestrator about what is happening.
- **CDP reads the DOM, not the filesystem.** It can see the HUD's curated
  summary and now a full-file dump once rendered, but it can never call
  `ns.read()` directly — that only works from inside a running script. The
  supervisor's dump feature is the bridge: a local file write in, a rendered
  tail window out.
- **`startup.js` is the only other thing that still needs a human.** Once
  `mcp_supervisor.js` is up, restarts and dumps are remote-triggerable — but
  nothing can remote-*launch* a script that isn't running yet, including the
  supervisor itself. `run startup.js` (it kills everything else itself first)
  is the full recovery procedure after anything that wipes running scripts
  (an augmentation install, primarily).
- **Routine script sync no longer depends on the VS Code extension either
  — the daemon now covers everything the extension did.** As of 2026-08-10,
  `tools/bb_remote.py`'s `daemon` mode pushes every watched live-game
  script/config file (`mcp.js`, `hacking/*`, `scripts/*`, `mcp_config.json`,
  `dnet_*.js`, etc. — see `WATCHED_FILES` in the script, a game path to repo path map read
  from `sync_manifest.json`) directly into the
  game via `pushFile`: a full push of everything on every game connection
  (first connect or any reconnect after a drop, closing the exact
  "doesn't replay on reconnect" gap `CLAUDE.md` documents), plus an
  incremental only-changed-files push every 2s while connected. The
  restart trigger and file dumps work the same way they did before this:
  `mcp_restart.txt` via `pushFile`+`getFile`-readback, dumps via `getFile`
  directly, bypassing `mcp_dump_request.txt`/tail-window/CDP. **Live-confirmed
  2026-08-11:** the real game connected on port 12526 and a full resync
  pushed all 28 watched files with zero failures. See the `tools/bb_remote.py`
  section below for the full design.
  **The other direction (game → disk) is now built too, as of 2026-08-11,
  same session** — the daemon pulls `mcp_status.json`, `mcp_status_log.txt`,
  `mcp_target_state.json`, and `mcp_events.txt` back onto disk the same way
  it pushes: full pull on every (re)connect, incremental pull every 2s
  while connected. **Validated only against `selftest`'s in-process mock
  and a real subprocess daemon on scratch ports (disconnected-state
  behavior) — not yet against the real game actually writing these files
  while the daemon is connected.** A daemon is running live on port 12526
  right now, but it started before this pull code existed, so it doesn't
  have it yet; the next restart of that process (or the next session) picks
  it up. See `docs/claude-todo.md`'s "game → disk direction" item for the
  precise validated/not-validated line and `tools/bb_remote.py`'s section
  below for the design.

---

## Rooting

### `hacking/crawler.js`

Breadth-first walk of the network, forever. For each server that is unrooted,
within your hacking level, and not in `IGNORE`, it runs `worm.js` against it.
Sleeps 2 minutes between sweeps. Since 2026-11-04 it also runs `hacking/backdoor.js` on
any of the four faction servers (`CSEC`, `avmnite-02h`, `I.I.I.I`, `run4theh111z`) that is
rooted, within hacking level and not yet backdoored, so the backdoor no longer depends on
worm.js's fresh nuke (after an install, servers are rooted before hacking catches up).
`IGNORE` holds `darkweb` and, since 2026-11-14, `w0r1d_d43m0n`: rooting the World Daemon is
Ken's call (World Daemon rule), and `worm.js` also refuses it if run on it directly.

- **Start:** `run hacking/crawler.js`
- **Reads/writes:** nothing on disk
- **Stop condition:** none, runs until killed

**Known bug:** `let serv_set = Array(servers)` should be `Array.from(servers)`.
`Array(x)` with a single non-number argument produces `[x]` — a one-element
array containing the seed list — so `serv_set.includes(con)` never matches any
of home's immediate neighbours and they get re-queued on every rediscovery.
Wasteful, not fatal: the `hasRootAccess` check makes the repeat visits no-ops.

### `hacking/worm.js`

Opens as many ports as it has `.exe`s for, then `ns.nuke()`s a single server.

- **Start:** normally by `crawler.js`; manually `run hacking/worm.js <server>`
- **Exits early** if the server needs more ports than it can open
- **`hacking/backdoor.js`** (fixed 2026&#8209;08&#8209;11 — previously
  referenced here but missing from the repo, so this `ns.exec` silently
  returned 0 every time): on success against `CSEC`, `avmnite-02h`,
  `I.I.I.I`, or `run4theh111z` (the four regular-network servers whose
  backdoor unlocks a faction invite — checked against `NetscriptDefinitions.d.ts`
  2026&#8209;08&#8209;11: there's no general benefit to backdooring a
  regular server beyond faction-invite/endgame requirements like this, and
  for **darknet** servers specifically it's actively costly, not just
  neutral — see `docs/darknet-tactics.md`'s §2, backdoors compound
  network-wide authentication instability, budget ~2&ndash;4 total, "do not
  backdoor anything" during exploration), walks the terminal connection
  there from `home` via BFS over `ns.scan` (`ns.singularity.connect` only
  hops to direct neighbours) and calls `ns.singularity.installBackdoor()`,
  then returns the terminal to `home`. **Only fires on a fresh nuke** — if
  any of the four were already rooted before this fix landed, worm.js won't
  re-trigger it (the nuke branch is gated on `!ns.hasRootAccess`).

  **Needs Source-File 4 — confirmed live 2026&#8209;08&#8209;11, before Ken
  had it: every `ns.singularity.*` call throws an uncaught `RUNTIME ERROR`
  modal without SF4**, not just a soft failure. `hasSourceFile4` (checks
  `ns.getResetInfo().ownedSF` — a base-`ns` call, never gated, safe to probe
  with) now guards the whole function and prints one clear `ns.tprint` line
  instead of letting the error modal surface. **Until SF4 exists, the actual
  fix is typing the same steps by hand**: `connect <hop1>`, `connect <hop2>`,
  ... `connect <target>`, `backdoor` — plain terminal commands are never
  Singularity-gated, only the `ns.singularity` API wrapper around them is.
  `hacking/findpath.js <target>` (added alongside this fix, `ns.scan`
  only, never gated either) prints the exact hop sequence to type, plus
  (2026&#8209;09&#8209;04) a single `PASTE:` line chaining every hop with
  `;` — Bitburner's terminal accepts multiple `;`-separated commands in one
  line, so this is one paste instead of typing each hop separately. Also
  found missing from `sync_manifest.json` the same day (this file and
  `hacking/backdoor.js` had been un-synced to any save since they were
  created) — fixed.
  **Confirmed working this way 2026&#8209;08&#8209;11**: typed the real
  connect-chain + `backdoor` into the live terminal via Claude's
  CDP-driven terminal write for `I.I.I.I` — The Black Hand now shows under
  Ken's joined factions. `CSEC`/`avmnite-02h` (CyberSec/NiteSec) were
  already backdoored from earlier play, before this fix existed;
  `run4theh111z` is still unrooted, so untested end-to-end past the
  root-access check.

### `The-Cave.js`

`run The-Cave.js [server-name]` uses BFS over `ns.scan` to route from
the terminal's current server (with Source-File 4) to the requested server;
the default target is `World-Daemon`. If that server is absent or unreachable in this run, it chooses the discovered server
at greatest network distance from the start and reports that endpoint. With
SF4 it calls `ns.singularity.connect` once per hop, stopping and reporting the last reached
server if any hop fails. It never roots, hacks, or backdoors a server. Without
SF4 it avoids every Singularity call and prints a pasteable ordinary-terminal
command chain from `home`; in that case the player must first have the terminal
at home. The script is listed in `sync_manifest.json`.

After an augmentation install your `.exe`s are gone and hacking level resets,
so the pool shrinks to what needs no ports. Rebuilding it means Create Program
(or buying from the darkweb) before the crawler can make progress again.

---

## Farming

### `dnet_lab.js`

Walks a labyrinth by depth-first search, one `dnet.authenticate(lab, "go <dir>")`
per room, using `dnet_lab_logic.js`. `dnet_root.js` keeps one on the stasis-linked
host until a `solved` status newer than the last install; `dnet_crawl.js` launches
one when a lab is a neighbour and charisma fits, using all free RAM on that host.
It waits while no lab is connected, and the game keeps its position per pid, so a
lost link only costs time. On success it connects and runs `dnet_loot.js` on the
lab, which opens the reward cache, then fills the lab with `dnet_promote.js`, keeping 8GB free. A repeat solve is cheap and `promoter` then reads 0 because one is already running; `labRam` shows it. After a solve `dnet_root.js` stops lifting and sends chains out from `darkweb` so they leave charisma workers on new hosts, and `dnet_rider.js` exits (`finished`).

- **Writes:** `dnet_lab_sighting.json` from the crawler; `dnet_lab_status.json`
  (`state`: waiting, walking, solved, charisma, stuck, failing, no-lab) and
  `dnet_lab_search.json` every 5 moves, shipped home. Resume needs the same lab
  and entrance.
- **Failure modes:** 20 consecutive refused moves stops with `failing`.
- **Test:** `node --test dnet_lab_logic.test.js`

### `dnet_scout.js`

Single-chain deep scout. Each copy reads its neighbours, cracks the deepest one it
can with the full `dnet_lib.js` solvers, copies itself there, starts that copy and
exits, backing up along its path at a dead end. `dnet_root.js` starts a new chain on
`darkweb` when `dnet_scout_status.json` is over 5 minutes old, or 1 minute after a
chain finishes, so only one chain runs. New passwords go through the normal
credential shards. On a host deeper than the deepest anchor (or the shallowest, at the limit) with room for
`dnet_anchor.js` (about 14GB), the scout links it, giving up the shallowest link at `getStasisLinkLimit()`, and
`dnet_root.js` starts later chains from the deepest anchor, falling back to `darkweb`. A charisma worker on the host is killed when it alone blocks the link or the hop.
Blocked RAM is cleared only when a hop fails. Beside a lab the scout moves the link
to its own host, even at equal depth. A fresh `dnet_route.json` from `profiles/bn15/tools/dnet_map.py`
ranks route hosts first, forwards only, and a route from `darkweb` overrides the anchor.
`dnet_map.py` leaves focused work ("Do something else simultaneously") to reach the sidebar, opening and
reading the map in one evaluate call; the Dark Net page only shows about 2-3 rows past the deepest admin host.

- **Writes:** `dnet_scout_status.json` at home (`state`: launched, scouting, cracking, anchored, hopped,
  backtracked, lab-found, charisma, dead-end, hop-limit, launch-failed) with the route, depth and
  up to four failed hops; a hop that did not fit records `maxRam`, `usedRam` and `blockedRam`.
Passwords come from `dnet_lib.js` `candidatesFor` where the answer is in the hint, and from `dnet_feedback.js` where a wrong
guess returns a clue: a plain `authenticate` hides the clue, so the scout reads it from the server log with `heartbleed` (peek).
No solver: PHP 5.4 over 5 digits, OpenWebAccessPoint above difficulty 16. A crack gets 180s (`RateMyPix.Auth` 290s, still under the 5-minute stale mark). To drop the shallowest link the scout kills everything on that host, because unlinking costs 14GB; it fetches `dnet_creds.txt` from home first. 6.7GB.

- **Failure modes:** a server that moves mid-hop simply ends the chain; the next
  start retries. A host too small for the scout counts as a failed hop.
- **Test:** `node --test dnet_scout_logic.test.js dnet_feedback.test.js`

### `dnet_lift.js`, `dnet_induce.js`, `dnet_rider.js`

Cross the empty rows. Game source: every 8th row (8, 16, 24) can never hold a host and links join only adjacent rows, so no chain walks past 7.
`induceServerMigration` needs only a direct link. At 100% charge the host moves to a random free slot in rows difficulty-2 to difficulty+4, capped at the lab row minus 1, and scripts on it keep running. A host placed in the row before the lab links to it on arrival.
`dnet_root.js` runs `dnet_lift.js` on every stasis-linked host without an induce running, until a solve since the last install. It picks the hardest neighbour with a known password, a difficulty that can clear the next wall (5 up to row 7, 13 up to row 15, 21 up to row 23) and 13.5GB, starts `dnet_rider.js` there, then fills its own host with `dnet_induce.js`, killing the charisma worker and walker on that host. The rider starts `dnet_scout.js` once the host is deeper than it began, after taking the scout's files from home. The scout then links its own host when that beats the shallowest link.
Charge per call is threads x 0.01 x (charisma + 500) / (200 x difficulty + 1000), at 6s a call, and the call pays charisma exp.

- **Writes:** `dnet_lift_status.json` (lifting, no-target, no-room, refused), `dnet_rider_status.json` (waiting, moved, scouting). Both hold the latest report from any host.
- **Failure modes:** a landing in a shallower row wastes the lift; the rider stays and waits. A host with no links waits for a mutation to add one.
- **Test:** `node --test dnet_scout_logic.test.js`

### `dnet_promote.js`

Charisma worker. Loops `dnet.promoteStock("ECP")`, which pays `charisma_exp x threads x 10 x (200 + charisma) / 200`
per call, every call, in `8s x 600 / (600 + charisma)`: about 4x phishing per thread at charisma 234 (game source). Only runs on a darknet server, 3.6GB a thread.
`dnet_scout.js` leaves one on each host it leaves, in the free RAM beyond its own, so a later chain can still pass; `dnet_root.js` keeps one on the stasis-linked host beside room for a scout. A scout beside a lab kills it first.

- **Failure modes:** a mutation can kill it; the next chain through replaces it.

### `restart_dnet_root.js`

One-shot: restarts `dnet_root.js` with its args, stops riders on linked hosts, and restores work focus.

### `dnet_refresh.js`

One-shot on home: copies the darknet kit (lift, induce, rider, anchor, scout, lab, loot, promote and their libraries) from home to every host in `dnet_creds.txt` that accepts `connectToSession`. Run it after changing any of those files: chains and riders copy files host to host, so old copies otherwise keep travelling. Since 2026-11-03 the scout also pulls its files from home at start, and the rider before each scout it launches. Prints copied and refused counts.

### `dnet_anchor.js`

Applies the stasis link on its own host, or removes it with `--unlink`, then exits.
A linked server cannot move or go offline and accepts remote exec. The limit is 1,
plus one each for The Broken Wings, The Hammer and The Staff. Started by `dnet_scout.js`.

- **Writes:** `dnet_anchor_status.json` at home (host, link, success, code, message).
- **Failure modes:** a link lost mid-move sends the next chain back to `darkweb`.

### `stack_batch.js`

Stacked batches on one target, using `additionalMsec` so hack, weaken, grow and
weaken land in order. MCP skips the target while its status file is under two
minutes old, so a dead runner hands it back. Waits for any MCP cohort to finish, prepares the target, then launches every `spacingMs` up to its RAM budget.
Hack income returns on its port.

- **Args:** `target [hackFraction=0.1] [spacingMs=2000] [gapMs=200] [ramBudgetGB=65536] [port=7]`.
- **Reads:** `stack_budgets.json` each batch; its entry overrides the budget argument.
- **Writes:** `stack_status_<target>.json` (state, ramBudget, batches, resets, lastReset, stolen, perSec), at least every 30s.
- **Failure modes:** money under 50% or security 5 over minimum stops launching, drains
  jobs, re-prepares and counts a reset. A full fleet skips that batch. Reaching the budget also pauses launches, which earns in
  bursts: `omega-net` needs about 59TB for one batch per 2s at weaken 390s, and at 40TB it averaged $38.6m/s against about $57m/s.
- **Stop:** kill it; jobs already launched finish alone.
- **Test:** `node --test stack_logic.test.js`

### `stack_manager.js`

Keeps `stack_batch.js` running on the best targets. Each minute it prices every rooted target
as if prepared with `ns.formulas`, picks by income per TB (up to 5 stacks, skipping targets under
15% of the best income or 25% of the best yield), and gives them up to 90% of cloud RAM (60% and 4 stacks before 2026-11-18). Running
stacks get any budget they lack first and are never stopped. The first stack may start
short of its full need. Started by `startup.js` and `capital_manager.js`.

- **Writes:** `stack_manager_status.json` (plan, started, failed, top estimates), `stack_budgets.json`. Deletes status files of dead stacks each pass.
- **Needs:** `Formulas.exe`, bought by `capital_manager.js` after the other programs; until then it waits.
- **Failure modes:** a target whose estimate falls stays running; an exec that fails for home RAM is retried next pass.
- **Shared reader:** `stack_files.js` `readStacks`, used by MCP (skip list), `xp_filler.js` (reserve), `capital_manager.js` (demand) and `money.js`.
- **Test:** `node --test stack_logic.test.js`

### `xp_filler.js`

Turns cloud and rooted-host RAM MCP leaves idle into hacking XP with one-shot
`scripts/xp_weaken.js` runs on the best XP-per-second rooted host. Uses at most half of home. Keeps the three largest
cloud servers clear for MCP, plus enough whole servers to hold the budgets of running stacks, and 5% free on the others; rooted hosts have no margin. MCP ignores the worker's filename. Started by `startup.js`; kill it to stop.

- **Writes:** `xp_filler_status.json` (target, workers started, threads).
- **Failure modes:** a filled server makes MCP use another; a failed exec is skipped.
- **Test:** `node --test xp_filler_logic.test.js`

### `aug_install.js`

Buys every augmentation current rep and cash allow, dearest first because each
purchase raises later prices, then NeuroFlux Governor levels with what is left.
Rep-ready names in `priorityAugs` (`player_activity_config.json`) always fit: a dearer
augmentation is skipped rather than leave too little cash for them.
With `priorityOnly: true` (same file) only the `priorityAugs` are bought, so no zero-value filler
raises the price of the NeuroFlux levels bought after them (added 2026-11-13, install 10).
With `countFillersTo: N` (same file; bn12 31 since 2026-11-21, Daedalus's count) and owned + plan short of N,
the cheapest rep-ready augmentations outside the plan are added, value 0 included, while the whole ladder
stays within `countFillerShare` (default 0.1) of cash (`countFillers`). Each counts toward Daedalus.
BN8 sets the share to 1 (2026-12-10): an install resets cash, so whatever the plan leaves is otherwise lost.
Donations (`donationPlan`) stay within 0.25 of cash, except The Red Pill's: when it is not owned and its faction
(Daedalus) takes donations, its gift comes first and may use all cash, sized to the pill alone if the faction's whole
target does not fit (2026-12-12: BN8 never donated a $0.8t gap and the advisor held every install for the pill).
`withDonations` in the advisor uses the same plan, so the pill joins the batch and the advice follows.
With `countGateInstall: true` (bn8) the install advisor says `install` (cycle at least 1h) as soon as owned + plan +
affordable fillers reach the count (`countGateInReach`), even with nothing of value in the batch; without it the
verdict stays `build` once only value-0 augmentations are left.
With `planByValue: true` (same file; bn10 since 2026-11-17) the readiness plan is chosen by value per
added ladder cost (`selectByValue`), and with `priorityAugs` empty `aug_install.js` buys that plan.
A donation is made only if the cash left still covers the cheapest augmentation it newly
unlocks (matters when prices are x5, as in BN10; in BN15 cash was never the limit).
Donations are sized with `donationRepGain` (`player_activity_config.json`, default 1; bn12 1/1.02, raise the
power with the BN12 level): the game scales donations by FactionWorkRepGain, and without it each fell ~2% short.
A rep-ready run gate (The Red Pill, value 0) is always kept in the readiness plan (`readyGates`, 2026-11-22).
With `--install` it then spends the rest on home RAM and cores, cheapest first, because
both survive an install (only a BitNode reset clears them), then installs and restarts
through `startup.js`. Back up the save first.
While a fresh `graft_status.json` (under 2 minutes old) says `ownsPlayer`, `--install` still buys but
refuses to install (installing cancels a graft with no refund) and records `installRefused` (grafting G6, 2026-11-17).

- **Args:** `--dry` plans only; `--install` installs after buying.
- **Reads:** `player_activity_config.json` (`priorityAugs`, `priorityOnly`, `planByValue`, `countFillersTo`, `countFillerShare`, `donationRepGain`), `graft_status.json` (install interlock).
- **Writes:** `aug_install_status.json` (plan, bought, failed, money before, final home RAM and cores).
- **Test:** `node --test aug_install_logic.test.js`

### `faction_join.js`

Accepts faction invitations every minute, except the six city factions, which lock
each other out. Until Tian Di Hui is joined it travels to Chongqing once hacking is 50 and
cash $1.5m, because that faction invites only there. The same rule covers Tetrads (Chongqing, combat 75), The Syndicate (Sector-12, hacking and combat 200,
karma -90) and The Dark Army (Chongqing, hacking and combat 300, 5 kills), in that order, once each is ready. An install resets the kill count, so once hacking and combat are 300 and karma
-45, it starts unfocused Homicide each minute (unless the player is already on a crime) until 30 kills, for The Dark
Army (5) and Speakers for the Dead (30); the player controller takes the player back at its next poll. Status
`killing` is true on a minute it started one. The player controller moves the player on for Leadership;
the invite stays. Started by `startup.js`. Writes `faction_join_status.json`. The game's
invitation dialog stays open after a script join (Bachman, 14:03 to 16:00 on 2026-11-02);
scripts and work ran on behind it, and Decide later closes it.

### `company_survey.js`

One-shot. Writes `company_survey.json`: skills, jobs, invitations, queued augmentations, and for each charisma company its rep, favor and every job's modelled focused rep/s. Live unfocused work paid about 0.8x that. Takes no actions; needs Formulas.exe for the rates.

### `charisma_survey.js`

One-shot. Writes `charisma_survey.json`: charisma level, exp, multipliers, and every augmentation that raises
charisma or charisma exp with price, rep and factions. Lists every game faction, joined or not.

### `hacking_survey.js`

One-shot. Writes `hacking_survey.json`: hacking level, exp, multipliers, the BitNode's `HackingLevelMultiplier`,
combat skills, karma, joined factions and invitations, and every augmentation that raises hacking or hacking exp
with price, rep and factions. Lists every game faction, joined or not. Takes no actions.

### Hacknet servers and host pickers (`host_kind.js`, 2026-12-10)

`core/lib/host_kind.js` `isHacknetServer(host)`: true for `hacknet-server-N` / `hacknet-node-N` (the game reserves
both prefixes). Every worker-host picker skips them (xp_filler, mcp, mcpMulti, share_deploy, mcp_watchdog,
cct_worker_pool, fleet_ram), because a Hacknet server's hash rate falls with its used RAM. Every scan that reaches a
money, security, level, ports, time or analysis call skips them too (capital_manager `readPortsNeeded`, mcp and
mcpMulti `scanNetwork`, stack_manager, get_stats, get_target_stats, player_activity_controller and mcp_xp gates):
in BN9 the game throws "The server must not be a hacknet server" on 14 such calls (probed in a copy); `getServer`,
`hasRootAccess`, RAM, `ps` and `scan` are safe. `skim_probe.js` (one-shot diagnostic) was not changed.
`hacknet_manager.js` (profile bn9): sells hashes, buys the server or upgrade with the soonest payback
(`hacknet_config.json`, status `hacknet_status.json`); 8.7GB.

### Stanek's Gift (`stanek_manager.js`, profile bn13, 2026-12-12)

`stanek_manager.js` (resident; capital_policy `firstScripts` in bn13) runs `stanek_setup.js` until the gift is accepted
and laid out, then every `reportMinutes`, and keeps one `stanek_charge.js` on home sized to `chargeShare` of home's max
RAM within what is free (relaunched only when the target grows 1.5x; `minThreads`). Writes `stanek_manager_status.json`;
exits if the gift was refused. `stanek_setup.js` (one shot): `ns.stanek.acceptGift()` (no travel: the game checks only
BN13/SF13 and that no augmentation other than NeuroFlux was bought), places fragments by `priorityTypes` with the game's
own `canPlaceFragment` (top-left first fit, never moving placed ones), writes `stanek_status.json` (accepted/refused,
nodeResetAt, size, fragments with charge, roots). `stanek_charge.js <x,y>...`: charges each root forever with all its
threads (2GB a thread). Config `stanek_config.json` (bn13 only). **Gift gate** (`core/player/stanek_logic.js`
`readGiftHold`, files only, 0GB): where `stanek_config.json` sets `requireGiftBeforeAugs`, `aug_install.js` refuses
(status `installRefused`), the advisor's verdict becomes `hold` (`advice.giftHold`), and `graft_controller.js` holds a
start, until "Stanek's Gift - Genesis" is owned or the setup recorded a refusal in this node. No config file: no change.
**Home hold:** the manager's status carries `homeHoldGb` (`homeHoldGb` in stanek_logic: the setup's RAM while the gift
is not laid out, plus what the charger lacks of its `chargeShare`); capital_policy `homeHoldFiles` (bn13:
`stanek_manager_status.json`) makes `capital_manager.js` subtract it from the RAM residents may take (`homeHoldFrom`,
statuses older than 3 min hold nothing). Without it, at 64GB residents filled home and the setup waited (copy 2026-12-12).

### `capital_manager.js`

After The Red Pill is installed (`augmentation_readiness.json`: owned, not queued, and stamped with this run and cycle:
`readinessCurrent` matches its `resetAt`/`nodeResetAt` to `ns.getResetInfo()`, so a previous BitNode's file counts as
not installed, 2026-12-12 BN9 entry; `player_activity_controller.js` applies the same check; status `endgame`), TOR and the five
port openers come before everything else, whatever `portsNeeded` says and even with the policy disabled; short of
cash it saves for the next one (`endgameProgramAction`, 2026-12-12: the pill install reset them and BN8's finish
failed without SQLInject.exe). These buys skip the allocator grant. `player_activity_controller.js` writes
SQLInject.exe meanwhile when cash cannot reach it soon.

Cloud buying stops while MCP's own jobs in `mcp_status.json` `cloudWorkers` fill under `cloudDemandFloor` of cloud RAM (default 0.5). Set it to 0 in the policy when cash has no better use and the RAM should go to `xp_filler.js` instead. With `lateCloudDemandFloor` set, `cloudDemandFloor` applies only for the first `earlyCycleHours` (default 1.5) after an install and `lateCloudDemandFloor` after that (`cloudDemandFloorFor`; an install deletes cloud servers, and in BN10 run 2 cycle 7 MCP income stopped growing with RAM after about 1.3h). BN10 live policy since 2026-11-10: floor 0, late floor 0.5, 1.5h. `restart_capital.js` restarts the manager and restores work focus.


Spends cash on hacking capacity. `capital_bootstrap.js` needs 6.6GB (game's count, 2026-12-10), so it
fits on a fresh 32GB home: it upgrades home RAM until the 18.95GB manager can run,
then hands over and exits. While it waits it also sells Hacknet hashes for money (4 hashes = $1m; nothing to
sell outside BN9/SF9): a fresh BN9 has a free Hacknet server and $1k cash. While it waits it also starts each script in
capital_policy `bootstrapScripts` once (retried until it starts; no key: nothing). bn13 lists `crime_start.js` (7.2GB, player
crime for money, exits when capital_manager.js or player_activity_controller.js runs, status `crime_start_status.json`):
a fresh BN13 copy (2026-12-12) left 8.05GB free on 32GB beside the five core residents, so early_crime.js and mcp.js never
started, there were no hashes, and the player idled at $200k. Each pass buys the first affordable item: TOR, then
programs, then home RAM up to `homeRamTarget` (only while `homeDemand`, the share of home that scripts other than
xp_filler's workers need, is at least `homeDemandFloor`, default 0.5, or home is under `homeRamFloor`), then cloud RAM up to
`cloudFraction` of spendable cash. Full cloud slots upgrade the smallest server.
Cloud buying pauses when ten-minute average income can reach the next program or home
upgrade within `saveWindowSec` (default 300), and always below `homeRamFloor`
(default 128). It also starts waiting managers once they fit, one per pass in order:
the policy's optional `firstScripts` (bn9: `hacknet_manager.js`, the node's income engine), steward, `money.js`, `stack_manager.js`, `faction_join.js`, HUD, `player_activity_controller.js`,
`dnet_root.js`, the profile's `startup` scripts (bn10: `sleeve_controller.js`), then `xp_filler.js`.
`gang_create.js` (which starts `gang-controller.js`) is left to `startup.js`. It
never touches augmentations. While `mcp.js` is not running on home, it holds back
`mcp.js`'s RAM from that count, so the steward's MCP recovery can still start it
(2026-11-08: on a 128GB home the residents took 127.95GB and MCP stayed down 2.6h).
`mcp.js` itself is not on its list.

- **Reads:** `capital_policy.json` every pass (`enabled`, `reserve`,
  `homeRamTarget` default 512, `cloudFraction` default 0.5, `cloudDemandFloor` default 0.5, optional `lateCloudDemandFloor` and `earlyCycleHours`, `homeDemandFloor` default 0.5, `lateSpendFraction` default 0.01: after `earlyCycleHours` one home RAM step may cost at most that share of cash; `sleeve_buyer.js` uses the same `lateCycleLimit`). Set `enabled` false
  to stop purchases, or raise `reserve` to protect cash for augmentations.
  `mcpStarvedCloud` false (bn8 only, 2026-12-08) turns off the cloud server bought for a starved MCP; that path
  ignores `cloudFraction` and can repeat every 200ms on one stale `mcp_status.json` (a BN8 copy bought ten 64GB
  servers in a minute). The core default `capital_policy.json` (listed since 2026-12-08) holds the values the
  game had then.
  Also reads `sleeve_buyer_status.json` `augHold` (early phase, under 2 min old): a cloud server or upgrade
  that would leave cash under it saves instead (`sleeve aug hold $Nm`), so the sleeve buyer's batch can form
  (2026-11-18; `sleeveAugHoldFrom`/`holdsCloudFor` in capital_logic.js). TOR, programs and home RAM ignore it.
- **Writes:** `capital_status.json` with the last 50 purchases and `cyclePhase` (floor in use; early, late or fixed).
- **Failure modes:** a refused purchase is recorded with `ok: false` and retried
  after 10s. Purchases are lost on augmentation install.
- **Test:** `node --test capital_logic.test.js`

### `allocator.js` and `valuation_logic.js`

Shadow allocator, step R1 of `docs/allocator-design.md` (built 2026-11-10). Every minute it values
every purchase the spenders made, and the one each is about to make, on one scale, and logs the
verdict beside what was actually done. **It buys nothing, and no spender reads its output**: every
purchase kind still runs on its own script's rule.

- **Unit:** batch value (v), the install advisor's `augValue`. A purchase of d costs
  B(C) - B(C - d) in v, where C is cash projected to the expected install (cash plus 75% of the cash
  rate times the hours left; the later of the gang's 4h minimum and the advisor's "wait for X", cap
  12h) and B the value of the batch `planPurchases` buys with C, with gang-faction rep grown at the
  gang's measured rate. Cash the batch cannot use (`freeCash`) costs nothing. The Red Pill counts as
  value 1000 (augValue scores it 0).
- **Verdicts** (`valuePurchase`): TOR, programs, and home RAM below `homeRamFloor` or in demand are
  necessities, granted up to the larger of 2% of cash and $1b. Home RAM nothing would use (demand
  under `homeDemandFloor`) is refused in any phase. In the first `earlyCycleHours` everything else
  is granted. Late in a cycle: granted when it comes out of free cash, or when the cash it returns
  before the install (cloud: MCP rate x hours x added share, only while MCP fills the late cloud
  floor; gang gear: from payback) buys back more v than it costs; otherwise a kind an install wipes
  is refused and a lasting one marked `sweep`. NeuroFlux and donations are `n/a` (planned by
  `aug_install.js`). Prices are charged 10% more (`costMargin`) so small forecast errors do not flip verdicts.
- **Reads:** `capital_status.json`, `sleeve_buyer_status.json`, `gang_status.json`, `mcp_status.json`,
  `augmentation_readiness.json` (`offers`, `owned`, `priority`, `advice`; ignored when over 10 minutes old),
  `capital_policy.json` (shared keys and an optional `valuation` block of `DEFAULTS` overrides),
  `valuation_flags.json` (reported only in R1), cash, `getMoneySources().sinceInstall`.
- **Writes:** `spend_grants.json` each pass: `mode: "shadow"`, phase, projected cash and batch,
  reserve, `freeCash`, marginal aug, per-kind `grants` (published for R2, unused), `pending` and
  `refused` verdicts on what each spender is about to buy, `sweepPlan`, `seen` (last record per
  spender, so a restart neither repeats nor skips), `counters`; `ok: false` with `error` on a
  failed pass. `allocator_shadow_log.txt`: one JSON line per purchase (`ts`, `source`, `kind`,
  `item`, `cost`, `flag`, `phase`, `verdict`, `class`, `costV`, `gainV`, `cashReturn`, `freeCash`,
  `reserve`, `reason`) and one `unattributed` line per money counter (servers, sleeves,
  gang_expenses, other) whose spend this pass no record explains (gang gear bought between the
  allocator's polls, manual purchases). Last 2000 lines kept.
- **Flags:** `valuation_flags.json`, `{"run": <getResetInfo().lastNodeReset>, "kinds": {kind: mode}}`,
  modes own / shadow / valued / sweep / never. `flagFor` treats a missing or unreadable file, a
  missing key, an unknown value, another run's stamp and `sweep` on `cloud_ram`/`sleeve_augs` as
  `own`. Not read by any spender until R2. `grantFor` (R2) falls back on grants over `ttlSec` (300s)
  old or from before the last install.
- **Start:** bn10 profile `startup` (after `sleeve_buyer.js`); `capital_manager.js` restarts it when
  it fits. A new copy kills the old one. Opens no tail window.
- **RAM:** about 4.45GB (base 1.6, `getResetInfo` 1, `getMoneySources` 1, `kill` 0.5, `ps` 0.2,
  cash 0.1, `getServerMaxRam` 0.05); confirm with `mem allocator.js`.
- **Test:** `node --test valuation_logic.test.js` (three incident replays: cycle 7 late cloud,
  2026-11-10 14:53 home step, late Covenant sleeve memory).

### `mcp.js`

The orchestrator, and where nearly all the complexity lives. Home is a worker host (since 2026-11-02), less 512GB kept for the control plane in `cloudAdmissionHosts`. Each tick
(`LOOP_SLEEP_MS`, normally 10s; finite harvest completion wake described below)
it scans the network, decides on a target, decides on a
plan, and allocates worker threads across every rooted normal host plus every
owned cloud server. Cloud servers are worker-only: they never enter target
selection because they have no money; unlike ordinary servers, they are
owned work hosts rather than selected through the normal root-access test.
`mcp_status.json` exposes their raw
name, root status, and RAM separately as `cloudWorkers`, so an unavailable
cloud host cannot be mistaken for a scheduler allocation problem.

**2026-08-14: read `docs/hacking-mechanics.md` and `docs/hacking-strategy.md`
before changing anything below.** The mechanics doc has the actual game
formulas (extracted from the real game source, not guessed); the strategy
doc analyzes this file and `mcp_logic.js` against them. Six of its ranked
fixes are now implemented in this codebase: R2 (the stuck-target detector),
R3 (`hostNeedsRedeploy` allocation-quantity diffing), R1 (sizing hack/grow
from the target's actual balance point instead of a fixed RAM-fraction
bucket table), R5 (per-script rather than per-host redeploy), R7 (a
handful of cheap items — `home` joining the worker pool, a clamped
grow-security reserve, `SECURITY_CAP` tidied to 1), and R4 (target
scoring — see "Target scoring" below). See that doc's §5 for which have
been confirmed live and which are shipped but not yet restarted in-game.

- **Start:** `run mcp.js` — optionally `run mcp.js target=<hostname>`
- **Reads:** `mcp_config.json` every tick (see Tunables), plus
  `mcp_objective_override.txt` every tick (see `OBJECTIVE` below —
  `set_objective.js`'s self-serve lever)
- **Writes:** `mcp_status.json` (every tick, overwritten),
  `mcp_status_log.txt` (appended only when target/plan/weightBucket changes),
  `mcp_events.txt` (one line per transition),
  `mcp_target_state.json` (exclusions, so they survive a restart)
- **Deploys:** `/scripts/weaken.js`, `/scripts/grow.js`, `/scripts/hack.js`

**`mcp_logic.js` holds the pure decision logic** — `evaluateMoneyDegradation`
(the eviction predicate at the center of the `moneyDegraded`/XP-mode bug
fixed in `81814d6`), `evaluateOpportunitySwitch` (the switch comparison),
`evaluateStuckTarget` (the stuck-detector decision — see 2026-08-13 below;
fixed a live bug where a target sitting at its security floor, the normal
outcome of a weaken phase, got evicted as "stuck" once security next rose,
because the old inline version never reset its window on reaching the
floor), `computeWorkWeights` (sizes hack/grow from the target's actual
balance point — see "The work-weight calculation" below and
`docs/hacking-strategy.md` R1; replaced the old fixed RAM-fraction bucket
table entirely on 2026-08-14), `computeTargetScore`/`computeTargetEffectiveScore`
(the achievable-rate target score and its ramp-cost discount — see "Target
scoring" below and `docs/hacking-strategy.md` R4, 2026-08-14; replaced the
old one-hack-thread-at-full-money score and the `READINESS_FLOOR`
multiplier), `computeDesiredAllocation`/`hostNeedsRedeploy`
(the two-pass allocation-diff redeploy — R3; `computeDesiredAllocation` also
takes an optional `growSecurityIncreaseForThreads` injected function as of
R7, so its weaken-phase leftover-grow branch can use the game's own clamped
`ns.growthAnalyzeSecurity` without this file ever calling `ns` directly),
`countRunningByScript` (the running-threads-per-script tally shared between
`hostNeedsRedeploy`'s mismatch check and `allocateThreads`'s per-script
redeploy decision — R5), and `computeTickInvariantChecks`
(the invariant predicates). No `ns` calls,
no side effects — `mcp.js` imports it the same way `dnet_deploy.js` imports
`dnet_lib.js`, and does all the `ns` calls and mutation itself, calling into
this module only for "given these inputs, what's the decision."

Test it with `node --test mcp_logic.test.js` — runs in well under a second,
no game round trip, and covers the exact regression scenario that took three
live restarts and 4-5 minutes each over CDP to diagnose the night `81814d6`
was fixed. `node --check mcp.js mcp_logic.js` is the syntax-only sanity check
for both files (imports aren't resolved outside the game, so this doesn't
catch a bad import path — only parse errors). **Any future change to the
logic in `mcp_logic.js` should get a test added/run before being shipped** —
see `docs/claude-todo.md`'s workflow note.

**Argument:** `target=<hostname>` pins the target, bypassing selection. It is
validated against the scanned network — a name that isn't a hackable server is
rejected at startup rather than silently ignored.

**The tick, in order:**

1. Scan the network; identify rooted hosts with RAM (`workers`).
2. Compute `maxWeaken` — the weaken threads the pool *could* run if the RAM
   currently held by our own action scripts were reclaimed. Counting only free
   RAM here was the bug that pinned `maxWeaken` at 0 for 98.8% of ticks.
3. If a target is held: check whether it is **stuck** (security not falling)
   or **degraded** (money sustainably low *and* declining, or rate dropped).
   Either marks it excluded and clears the target. The money-degraded half of
   this is disabled entirely in XP mode — see `OBJECTIVE` below.
4. Evaluate the **opportunity switch** — see below.
5. If no target, pick one: highest achievable-rate score discounted by ramp
   cost — see "Target scoring" below.
6. Build a **plan**: `weaken` if security exceeds the cap, otherwise `work`
   with a hack/grow weighting sized from the target's actual balance point
   (`computeWorkWeights`, R1) and scaled by how full the target is.
7. Allocate threads per host, redeploying only the script(s) on a host whose
   running thread count no longer matches the plan (R5 — see "Redeploy is
   conditional" below).
8. Write status.

**Worker hosts (`getWorkerHosts`) — `home` excluded since 2026-09-01.** MCP
uses rooted remote servers only. `home` is reserved entirely for the manager,
diagnostics, contract tools, and user work; startup also kills any historical
home `weaken`/`grow`/`hack` workers so the change takes effect cleanly after a
restart. `HOME_RAM_RESERVE` remains a compatibility/diagnostic setting but no
longer allocates worker threads on home.

**Target exclusions are preferences, not bans.** If nothing qualifies,
selection reruns ignoring exclusions. Without that fallback the bot livelocked
after an augmentation: it drained its only reachable target, excluded it, and
then sat idle killing scripts every 60 seconds.

**Continuous single-target workers (September 15).** The normal MCP path launches each action without `once`, so workers loop on their assigned action while `mcp.js` continues reassessing on `home` every tick. This removes the normal completion-and-relaunch gap. A material target or allocation change still uses the established tolerance/age rule, releases all changed action RAM first, then launches weaken/grow/hack replacements in that order. Missing complementary jobs may use currently free RAM without disturbing an in-flight action. The separately controlled cloud multi-target scheduler continues to use finite `once` cohorts. A failed launch is recorded in `workerLaunchFailures` and raises the durable `workerLaunchSucceeded` invariant; it is retried through normal reconciliation. Remote running-script lookups name the worker host explicitly. Status exposes `workerMode: continuous` for the normal path and `finite` for cloud cohorts.

**Full-money handling (September 15).** The normal money and reputation path uses the same balanced hack/grow/maintenance-weaken allocation at full money as it does during restoration. Its network-wide hack budget remains `max(1, floor(0.10 / hackAnalyze(target)))`, approximately 10% of current money per allocation, with a one-thread minimum if one thread already exceeds that fraction. Retained hacks consume that budget before new hacks launch; the remainder of available capacity stays active in grow plus its maintenance weaken rather than sitting idle. XP retains its separate hack/grow weights and recovery grow for experience.

The same hack budget remains active during regrowth, avoiding a cloud-sized hack burst while slower growth is pending. Target scores still assume older balanced-pool behavior and are approximate ranking inputs rather than achieved capped income. Deployment evidence and rollback are in `full-money-harvest.md`; the read-only cloud/multitarget assessment is in `cloud-multitarget-2026-09-12.md`.

#### The work-weight calculation

`fleet_ram.js` measures live weaken, grow and hack RAM from processes, split into
cloud and hacked servers, and counts `xp_filler.js` workers as weaken. Its `Cloud` and
`Hacked` lines appear in the expanded MCP section of `hud_consolidated.js` and as
`CLOUD` and `HACKED` lines in `get_target_stats.js`.

`get_target_stats.js` is an opt-in five-second live panel. It unions the targets
in `mcp_status.json` with every observed `/scripts/{weaken,grow,hack}.js` target,
including jobs missing from the manager snapshot. `WORKER RAM` counts only
MCP-eligible rooted/cloud hosts over 2.5 GB, excluding home. It separates action
RAM, other workloads and free RAM; home reservation/use is shown separately.
`LIVE W/G/H` is measured from actual processes; `BATCH W/G/H` is the original
finite cohort plan from the manager snapshot, never presented as running threads.
The phase column is explicitly `BATCH / LIVE STATE`; a finished fast cohort can
show `harvest / no live jobs` until the next manager tick. Header displays manager
age/mode, with missing or >30-second-old status flagged. Money/security and
`FULL` percentage are direct server readings; fullness is not job readiness.

`HACK INCOME` measures changes in the game's cumulative hacking receipts over
an in-memory rolling window of up to about 60 seconds. It shows the actual
observed interval, payout sum and rate, so completed sub-refresh hack jobs still
have visible results. It covers all hacking income, not just individually
attributed MCP targets, and is independent of spending or cash balance. It
warms up after panel restart and resets if the counter/clock goes backwards.
The latest harvest completion age comes from durable manager event projection.
A total row reports all observed action threads; short jobs can finish between
five-second process snapshots.

It displays 12 targets per page with white headers/totals and green detail rows.
Start with `run get_target_stats.js` (or `gts`); navigate with `gts next`, `gts prev`,
`gts first`, `gts last`, or `gts <page>`. Page commands calculate the same union
of selected/observed targets and update `get_target_stats_page.txt` without
restarting or moving the panel. After source sync, `gts restart` closes the old
tail and restores its saved position. On opening it fits its width/height to the
rendered lines and clamps the position to the screen; subsequent manual resizing
is retained until the next restart. Resize/scroll as needed. The panel remains
read-only with respect to gameplay; income history is not persisted. It does not
replace `get_stats.js`.


**Cloud multi-target batches (`mcp_cloud.js`).** MCP is the sole scheduler. `set_cloud_mode.js on` writes persistent `mcp_cloud_control.json` by default; optional `minutes` creates a lease. Current aggressive policy allows a 25% all-success money floor, restores harvest-ready targets to 95%, defaults preparation to 65% of worker RAM (the 2026-10-24 live control uses 85%), and requests up to 128 target cohorts, bounded by `min(192, max(64, 2 × workerHosts))`. The former 91% floor excluded most of the 63 money servers because one hack thread would cross it; hack thread sizing now admits those servers and caps each planned withdrawal at 75%. Preparation share is configurable with the optional prep-fraction argument (0.05–0.85) or control JSON; harvest cohorts can use the rest. Hack thread sizing uses current money and the floor. Grow sizing includes hack-added security; hack, grow, and weaken workers run with `once`. All grow/weaken RAM is reserved before hack and incomplete placement launches nothing. If a full safe harvest cohort will not pack, hack threads are reduced and grow/weaken are recomputed before trying again. A target with an existing finite cohort is not scheduled again; finite jobs survive an MCP restart and block conflicting admissions. New activation retires and verifies removal of legacy looping actions. On disable/expiry, active cohorts drain without being killed before the legacy planner resumes. If Formulas.exe is missing (e.g. after an augmentation install) while control is still enabled, cloud mode is suspended rather than erroring: it emits one `cloud_suspended` event, drains any finite cohorts, then lets the continuous planner own the pool until Formulas.exe returns. Any other cloud exception publishes `finite-error` and retries without falling through to the continuous planner. Status reports the executed policy version, actual cloud RAM capacity and current max-server quote. Harvest ranks use expected withdrawal per action GB-second; preparation ranks forecast the harvest they unlock and charge security/money preparation GB-seconds, preventing phase priority and scan order from monopolizing residual RAM. `cloud_pool_audit.js` reports every money server and the reason it is or is not schedulable. No purchase/reset/player-activity calls.

It writes both `mcp_status.json` (HUD/maintenance compatibility) and `mcp_cloud_status.json`, recording effective control, target phases/counts/observed balances, process IDs/hosts, waiting demand, launch failures and completed cohorts. Batch start/completion/stop/failure decisions use the existing MCP event stream. Income derives from the game's cumulative hacking money-source delta, including any other hacking scripts; XP rate is currently unavailable in this mode. This is a simultaneous cohort scheduler, not a tightly timed overlapping batch scheduler. Source requires `Formulas.exe`. Ken explicitly requested direct Steam testing rather than the proposed browser/pilot sequence.

`CLOUD_COMPLETION_WAKE_ENABLED` is a numeric, hot-reloaded opt-in flag in
`mcp_config.json` (source fallback 0; production configuration 1 after the
2026-10-19 A/B/A cash comparison measured +11.63%). When positive, finite mode sleeps until
an active harvest cohort's predicted final completion plus 100ms, bounded by
`LOOP_SLEEP_MS`, with a 200ms retry floor. Preparation-only, share, XP drain,
error and continuous-loop paths retain their normal cadence. It does not repeat
hack/grow before the cohort's restoration finishes. Turning the flag to zero
restores fixed cadence without killing workers.

While enabled, admission reserves each active harvest cohort's RAM released by
early-finished jobs until its last job settles; otherwise long preparation work
could take those slots and starve the next harvest. Startup cleanup preserves finite actions and retires only legacy loops.
Manager restart validates and adopts prior finite cohort records from `mcp_cloud_status.json` only when
live host/PID/filename/thread/target/batch identity matches. Unproven orphan jobs
remain protected by normal finite-target exclusion; missing history can prevent
slot reservation. Deadline prediction is advisory: actual `ns.isRunning` checks
still decide completion, and delayed completions cause bounded retries.

Finite status adds `pollPolicy` (`fixed` or `harvest-completion`), `nextPollMs`,
and `reservedRestorationRam`. Target stats displays the latter as `COHORT HELD`
from the manager snapshot, distinct from actual free RAM. It is physically free RAM temporarily held
from admission, rather than extra RAM consumed by jobs. Adoption emits
`cloud_batch_adopt`. Cash impact and dispatch intervals must be measured rather
than inferred from launch-time utilization. See `docs/scheduler-efficiency-2026-10-19.md`
for the controlled trial and measured production decision.

When switching from finite cloud batches to XP, hack/grow restoration cohorts finish
before the continuous XP planner takes ownership. As of 2026-10-19, tracked
security-only preparation cohorts are cancelled on XP selection: they have no
restoration debt and must not block the entire pool behind a few long weaken
calls. Cancellation emits `cloud_batch_cancel` with target, counts and reason.
Untracked finite jobs after a manager restart still drain conservatively. A draining status has no
`workerLaunchFailures` field because it launches no jobs; `mcp.js` treats that
missing field as an empty list. Without this guard, the manager repeatedly
throws while reading `.length`, writes `finite-error`, and XP work never resumes.

If full preparation cannot fit, `fitCloudPreparation` requests the grow/weaken or security-only portion that fits free RAM; it never partially funds a harvest. Events mark `partialPreparation`, and later cohorts remeasure the actual remaining deficit. `set_cloud_mode.js [on|off|status] [minutes=120]` writes durable control, with 50% withdrawal, 32 slots and validated 1–1440 minute expiry. Control changes take effect on the next MCP tick; the game-owned control/status files are ignored by Git and never enter the source sync manifest. The module reports its started source fingerprint alongside MCP's manager version.

As of 2026-10-24, partial preparation also requires a useful minimum chunk:
`minimumPreparationFraction` in `mcp_cloud_control.json` defaults to 0.25 of
the fleet's total preparation RAM allowance (not its currently free remainder).
The requirement is capped at the full plan's RAM, so small complete preparations
remain eligible. Grow chunks must include their compensating weaken threads.
The field is clamped to 0–1; explicit zero restores legacy remainder admission.
Insufficient capacity waits with reason `waiting for useful preparation chunk`,
recording available/minimum/full-plan RAM. Fragmentation can also prevent placement.
Status reports `effectiveMinimumPreparationFraction` and
`effectiveMinimumPreparationRam`. Existing finite cohorts, including small old
preparations, drain normally across restart; harvest RAM reservations are unchanged.
This may deliberately leave a remainder idle until enough preparation RAM returns,
avoiding long one-thread calls that lock targets for negligible progress.

`efficientHarvestAdmission: true` in the same game-owned control file enables
the opt-in affordable-harvest trial (`finite-affordable-harvest-v8`). Each
admission compares fitted, placeable harvest plans, rather than sorting only
their unfunded full-size versions. With completion reservations enabled, its
score charges the whole cohort's RAM until its final action ends; otherwise
it charges action RAM-seconds. A ready harvest precedes new preparation.
When several targets are ready or already harvesting, each new cohort is capped
at fleet RAM divided by the competitor count (up to four shares); one target
alone can use the whole fleet. This prevents one old cohort repeatedly capturing
the entire pool. Existing jobs/reservations remain intact across flag changes.
The opportunity cost is possibly smaller withdrawals and unused shares until
competitors finish; retain the option only on measured income/progression evidence.
Omitting the flag or setting it false restores legacy harvest admission.
Status includes `effectiveHarvestRamCap`/`effectiveHarvestCompetitors`, and
selected batches/start events record `admissionScore`, `chargedRamSeconds`
(on batches), and up to four `admissionAlternatives` with fitted RAM, expected
withdrawal and score. This trial does not change action scripts or the Wanted/gang
controller. The candidate count is refreshed each manager tick; cohorts already
running at older sizes finish normally.

The follow-up opt-in `weightedHarvestShares: true` (requires efficient admission)
uses return-weighted caps instead of equal shares. Placeable candidate plans are
scored against a common reference budget; active cohorts contribute their recorded
expected withdrawal and occupied RAM-time. The four highest positive scores split
the fleet proportionally. `effectiveHarvestRamCaps` records each target's cap;
targets outside those four wait, without cancelling their existing jobs. This
avoids granting low-yield targets an equal claim solely because they are ready.
Caps are advisory admission limits, not additional physical RAM reservations.
Omit/set the weighted flag false to return to equal caps; set efficient admission
false to return to the prior allocator. Fingerprint `finite-weighted-harvest-v9`
includes both trial paths, with both flags off by default.

**2026-08-14 (R1):** `buildPlan` no longer picks a hack/grow split off a
fixed RAM-fraction table keyed by which `moneyPct` tier the target sits in.
It reads the target's actual balance point live (1GB each, no Formulas.exe
needed) — `hackPercentPerThread = ns.hackAnalyze(target)`,
`growLogPerThread = Math.LN2 / ns.growthAnalyze(target, 2)` — and passes
them into `computeWorkWeights` (`mcp_logic.js`) along with
`HACK_BALANCE_SAFETY` and the same `SECURITY_CONSTANTS` bundle
`computeDesiredAllocation` uses. See `docs/hacking-strategy.md` §1/§2.1 for
the full derivation: the real game formulas make the system bistable (money
either pins near max or collapses toward the floor, nothing stable in
between), and the old bucket table's entire non-zero hack range sat 4-8x past
the collapse threshold for every target actually being farmed.

The hack share returned is `balancedHackShare * HACK_BALANCE_SAFETY *
readiness²`, where `readiness = min(1, moneyPct / TARGET_MONEY_GOAL)` — a
continuous ramp instead of discrete tiers, so there is no bucket boundary
left to oscillate across. `plan.weightBucket` is now a 3-value regime tag
(`"xp"` / `"ramp"` / `"harvest"`, the last two only from money mode) kept
purely so a regime change can still be told apart from ordinary weight
drift — it fires a `weight_regime_change` event (the R1 replacement for the
old `bucket_change` event) and is folded into the same-tick redeploy
decision the same way a plain quantity mismatch is, since `hostNeedsRedeploy`
diffs desired-vs-running thread counts (R3) rather than caring about the
bucket identity itself.

`HACK_BALANCE_SAFETY` (default 0.5, see Tunables below) is the fraction of
the balanced share actually deployed — running exactly at balance is a
driftless random walk with no restoring force, so shipping below 1.0 buys a
positive drift that pins money near max at a linear income cost.

#### Target scoring

**2026-08-14 (R4, shipped, not yet confirmed live).** `getTargetScore`
(`mcp.js`) is the "raw potential" of a candidate — an estimate of the $/s it
would actually produce if handed the network's *entire* thread pool and run
at R1's balance point, computed by `computeTargetScore` (`mcp_logic.js`) from
`hackTime`/`hackAnalyze`/`growthAnalyze(target, 2)`/`maxMoney`/
`hackAnalyzeChance` (all 0-1GB, no Formulas.exe) plus a `poolThreads`
estimate. It replaced the old `maxMoney * hackAnalyze * hackAnalyzeChance /
hackTime` score, which never read `serverGrowth` at all and so
systematically favoured low-`requiredHackingSkill`, low-growth targets over
ones with a far higher grow-limited ceiling — see `docs/hacking-strategy.md`
§1.3's misranking table and §2 R4.

`poolThreads` is `maxWeaken` (step 2 of the tick above), reused as-is rather
than a second RAM-basis calculation: it's already computed once per tick, so
passing it through costs nothing even though `getTargetScore` runs once per
*candidate* server in `rankTargets`; and `scripts/grow.js`/`scripts/weaken.js`
cost the identical 1.75GB/thread, so a weaken-RAM-basis thread count is
exactly a grow-RAM-basis one too, not just a convenient stand-in — which is
also why the same value is reused for `growThreadsIfAllGrow` below. One gap
carried over from the doc rather than fixed: the inputs are read at the
candidate's *current* security, not the floor it would be weakened to, which
under-rates a target sitting well above its floor — the doc's optional
arithmetic workaround for this was not implemented.

`getTargetEffectiveScore` discounts that raw potential by an explicit ramp
cost — `computeTargetEffectiveScore`'s `effective = score * horizon /
(horizon + rampSeconds)`, where `rampSeconds` is the modelled wall-clock time
to grow the target up to `TARGET_MONEY_GOAL` if the whole pool ran grow
against it, and `horizon` is the new `SCORE_HORIZON_SECONDS` tunable (default
3600 — the bot runs for hours). This replaced the old `READINESS_FLOOR`/
`max(moneyPct, 0.05)` multiplier, which was dimensionally arbitrary. A
target that would take 20 minutes to ramp is worth less over the next hour
than one already near its goal, but by less and less as the horizon
lengthens — before R4, `MIN_TARGET_COMMIT_MS`'s 600s commit window was
implicitly standing in as that horizon, too short for a target with a longer
but more valuable ramp to ever win.

#### The opportunity switch

Adoption only happens when there is no current target, and both abandonment
paths assume a target eventually runs dry. Once grow keeps pace with hack, a
target can be farmed sustainably forever — it never degrades and never empties
— so without this the bot would farm the smallest server on the network
indefinitely while richer ones sat untouched.

Two regimes, because the fair comparison differs:

| Current target | Compared on | Minimum hold |
| --- | --- | --- |
| producing nothing (`moneyPct < 0.1`) | `getTargetEffectiveScore` (ramp-discounted) | `MIN_TARGET_HOLD_MS` (60s) |
| productive | `getTargetScore` (raw potential) | `MIN_TARGET_COMMIT_MS` (600s) |

It switches when the best alternative beats the current one by more than
`OPPORTUNITY_SWITCH_FACTOR` (1.3×, dropped from 3× on 2026-08-14 alongside
R4's new score and ramp discount — see below) *and* the hold timer has
elapsed.

The predicate is evaluated **every tick** and recorded as `switchEval` in the
status file, even when the hold timer forbids acting on it. That is deliberate:
the two blockers demand different responses. Losing on score means the
factor is what stands between the bot and a richer server. Losing on the hold
timer just means waiting. `blockedBy` names which.

`R8_SWITCH_VETO_ENABLED` defaults to `0`. When set to `1`, the existing
scheduler still chooses the candidate first; R8 can only retain the present
target when the candidate's Formulas minimum-security score is below 80% of
the present target's score.
`formulaSwitchVeto` in status and `r8_switch_veto_eval`/`r8_switch_veto`
events retain the candidate, both scores, ratio, availability, verdict, and
reason. Missing Formulas.exe or invalid formulas data preserves the existing
switch rather than blocking it. A 2026-08-18 bounded live configuration check
confirmed the manager accepts `0 → 1 → 0`; no qualified switch arose during
that window, so the veto outcome itself remains locally tested but not yet
observed live.

**2026-08-14 (R4):** `OPPORTUNITY_SWITCH_FACTOR` dropped from 3 to 1.3 (the
doc's suggested 1.25-1.3 range, safer end) — but *only* together with the
`getTargetScore`/`getTargetEffectiveScore` rewrite above, never before, per
the doc's explicit instruction: a 3× bar was calibrated against a score that
barely varied target-to-target (the old score never read `serverGrowth`), so
it forbade real, large improvements the new score can actually see. The ramp
discount already prices in the cost of switching, so 1.3 only needs to cover
model error, not switching cost too. `MIN_TARGET_COMMIT_MS` is unchanged at
600000 — the doc is explicit this stays as the anti-thrash guard regardless.

#### Tunables — `mcp_config.json`

**Re-read at the top of every tick. No restart needed.** That matters because
a restart wipes `rateSamples`, `moneyPctSamples`, `totalHacked` and
`lastSwitchTime` — automating restarts made the evidence-destruction cycle
faster, not smaller. Editing the config is the only way to change a constant
and still have the history that says whether it helped.

The ones that actually get retuned:

| Key | Default | What it governs |
| --- | --- | --- |
| `SECURITY_CAP` | 1 | Above this, the plan is pure weaken |
| `WORK_SECURITY_MARGIN` | 1.5 | Absolute headroom kept during `work` |
| `TARGET_MONEY_GOAL` | 0.95 | Money fraction `readiness` (see the work-weight calculation above) treats as "full" |
| `GROW_HOLD_MONEY_PCT` | 0.90 | Money fraction at which money-mode stops launching new grow work |
| `GROW_RESUME_MONEY_PCT` | 0.75 | Lower hysteresis bound; grow resumes only after a real withdrawal below it |
| `DEGRADED_MONEY_PCT` | 0.05 | Drain threshold — **must** stay below the idle-regime cutoff of 0.1, and an invariant enforces it |
| `OPPORTUNITY_SWITCH_FACTOR` | 1.3 | Margin required to abandon a working target |
| `R8_SWITCH_VETO_ENABLED` | 0 | Enables the attested formulas veto only after its named canary/production gate; `0` preserves existing switching exactly |
| `LOOP_SLEEP_MS` | 10000 | Tick length |
| `HACK_BALANCE_SAFETY` | 0.5 | Fraction of the balanced hack share actually deployed — see the work-weight calculation above |
| `HOME_RAM_RESERVE` | 32 | GB kept off-limits on `home` before any of it counts as free for worker threads — see "Worker hosts" below |
| `SCORE_HORIZON_SECONDS` | 3600 | Horizon `getTargetEffectiveScore`'s ramp-cost discount is amortised over — see "Target scoring" above |

**2026-08-14 (R7, shipped, not yet confirmed live):** `SECURITY_CAP` default
dropped 6 → 1 — it was a no-op for every target actually worth farming
(their security floors run 7-28), only binding on low-tier servers, where 1
buys ~13-16% on hack time and steal percentage. Cosmetic at current scale,
tidied while touching config for the same change.

Fourteen more numeric keys are configurable; the file in the repo lists all
twenty-three (twenty-two numeric + the `OBJECTIVE` string enum) with their
defaults. Rules for the numeric ones: only numbers are
accepted, unknown keys are rejected and reported, and **corrupt JSON keeps
the current values** rather than reverting to defaults — a half-saved file
should not silently undo a deliberate tune. Every change emits a
`config_change` event with a diff, and the effective config rides in
`mcp_status.json` so an edit can be confirmed to have taken.

#### `OBJECTIVE` — money, XP, or reputation

`"money"` (default), `"xp"`, or `"reputation"`, hot-reloadable like everything else. Reputation reserves a policy-capped share allocation and uses money logic for remaining RAM; Ken authorized the enabled 256GB share policy on September 12. Validated
as a string enum separately from the numeric tunables — an invalid value is
rejected and reported the same way a bad number is, keeping the current
setting rather than falling back to the default mid-run.

**Self-serve lever: `set_objective.js`** (added 2026-08-14). `run
set_objective.js money|xp|reputation|clear` from the in-game terminal, no Claude session
needed — or `run set_objective.js` with no argument to print what's actually
in effect right now (read straight from `mcp_status.json`'s `config.OBJECTIVE`/
`objectiveOverrideActive`, not re-derived, so it can't drift out of sync with
what `mcp.js` itself resolved). Writes `mcp_objective_override.txt` — a separate file from
`mcp_config.json` on purpose. `mcp_config.json` is the git-tracked,
disk-authoritative source pushed one-way disk→game (see "File sync" above);
an in-game script writing straight to it would work until the next disk
resync, then silently revert with no signal — a footgun for a lever meant to
be pulled without Claude watching. The override file is never written from
disk, only read by `mcp.js` (every tick, alongside `mcp_config.json`) and
written in-game by `set_objective.js`, so it survives resyncs of everything
else. When set, it **wins over `mcp_config.json`'s `OBJECTIVE`** — surfaced
as `objectiveOverrideActive` in `mcp_status.json` and an `(override)` suffix
on the tail window's `objective=` line, so it's visible either way. `clear`
empties the file, falling back to `mcp_config.json`'s value. Gitignored (like
`mcp_restart.txt`) — it's a generated in-game trigger, not authored content;
included in `PULL_FILES` purely so its current value is visible on disk
without a special dump.

Money mode is the balance-point calculation described above
("The work-weight calculation"). XP mode does **not** reuse it — deliberately.
`hackExp(server, player)`'s own signature takes no money or percent
argument, confirming hacking XP per completed action is independent of how
much was actually stolen. The entire reason money mode ramps hack down to
near-zero on a drained target is that a near-zero steal isn't worth the
security cost — a reason that simply doesn't exist for XP. So XP mode uses
one fixed split regardless of `moneyPct`: `XP_WEIGHT_HACK` and
`XP_WEIGHT_GROW`, tagged with the `"xp"` regime so switching
`OBJECTIVE` live is still recognized as a regime change (`weight_regime_change`
event) the same way a money-mode ramp/harvest transition is.

Current configured XP split is 0.5/0.5 hack/grow (2026-10-25 trial). An earlier
95/5 assumption favored hack's shorter cycle but allowed the target to drain
near zero, where hack XP falls to one quarter. A short 80/20 trial did not
support retaining that intermediate split. At 50/50, two longer windows kept
XP median near 460/s while foodnstuff money rose from 3.8% to 9.6%. Sampling
covered many weaken ticks and few work ticks, and the 95/5 baseline was not
phase-matched; treat 50/50 as a monitored candidate, not a proven optimum. See
`docs/mcp-xp-yield-2026-10-25.md`. The scheduler ranks XP targets independently
of money using `(3 + 0.3 * baseSecurity) * (0.25 + 0.75 * chance) / hackTime`:
base XP per action, adjusted for a failed hack's quarter-XP award, per
hack-thread second. Grow and weaken grant the same per-thread XP as a successful
hack, but their longer action durations affect total XP per second. This branch
is reachable only while `OBJECTIVE` is `"xp"`; money-mode scoring and
allocation are unchanged.

**Money-based eviction is disabled in XP mode.** The hack-heavy split above
drains each target's money toward zero by design — the `moneyDegraded` check
described under "The opportunity switch"/step 3 above would then read that as
every target "yield degraded" in turn and evict it, chaining from target to
target indefinitely and defeating XP mode's entire point of sitting still to
grind hack XP. Confirmed live 2026-08-09: three evictions in under a minute.
`moneyDegraded` is now unconditionally `false` when `OBJECTIVE === "xp"`;
`rateDropped` (a real stall, not a money read) still applies in both modes,
and the opportunity switch (comparing against a much-better idle target) is
untouched and remains the only way XP mode gives up a target on its own.

#### Telemetry

Three things stamp or check every tick:

- **`runId` + `scriptVersion`.** mcp hashes its own source (djb2 — a retuned
  constant is exactly the same-size edit a length check would miss) and stamps
  it into every status write and every event. `mcp_hud.js` hashes `mcp.js`
  itself and compares, so **version drift shows up as an `OLD CODE` verdict.**
  This exists because the loop now edits code here, lets the sync watcher push
  it, and restarts by writing a token — nobody looks at the game in between,
  so "is the running code the code on disk?" gets asked constantly and was
  previously unanswerable.
- **`formatStatus(status)`** is the single field list. The tail line and the
  log line both derive from it. Add a field to `status`; that function is the
  only place deciding how it renders. Three parallel hand-maintained lists is
  how `lowMoneySeconds` reached `ns.print` only, and `switchEval` the JSON
  only — the same miss, twelve hours apart.
- **Invariants**, which assert on the code's own intentions and never on game
  state. Game state may surprise us; our own bookkeeping may not. A violation
  toasts once per name per run and increments a counter in the status file,
  which the HUD renders and the out-of-game watcher wakes on.

| Invariant | Catches |
| --- | --- |
| `eventLogWrites` | A write to `mcp_events.txt` failing — this is what caught the file's own invalid-extension bug, see below |
| `weakenBudgetNonNegative` | Budget over-allocation, found originally only by an accident of two fields lining up |
| `tickWithinBounds` | The 70–380s ticks that silently multiplied every rate |
| `poolNotIdle` | The network sitting at least 50% idle while the current weaken demand could itself occupy at least half of its capacity; small, legitimate weaken demand does not alarm |
| `threadsFitHost` | The inconsistent-RAM class (`usedRam 3.5, freeRam 16, maxRam 16`) |
| `drainBelowEmptyTier` | A config edit that would strand recovering targets |
| `configParses` | A malformed `mcp_config.json` |

### `mcp_events.txt`

Content is JSON-lines (one JSON object per line), but the extension is
`.txt`, not `.jsonl` — Bitburner's `ns.write` only accepts a path ending in
`.txt`/`.json`/`.css` or a script extension; anything else throws `File path
should be a text file or script`. This is the same bug class as the `.log`
lesson elsewhere in this project, and it hit this file specifically for its
entire first day: every write threw, caught by a try/catch and printed only
to `ns.print`, so the file never actually existed in the game — invisible
because the in-memory ring buffer that feeds `recentEvents` in the status
file kept working regardless of whether the write succeeded, so everything
*looked* fine. Found only by checking why a correctly-set download pattern
still wasn't pulling the file down. Now caught structurally: a write failure
here trips the `eventLogWrites` invariant, so a future extension mistake
toasts instead of vanishing silently.

One line per transition — `startup`, `target_adopt`, `target_drop`,
`degraded_held`, `plan_flip`, `weight_regime_change` (renamed from
`bucket_change` on 2026-08-14 when R1 replaced the bucket table — same "did
the hack/grow regime change" purpose, now over `computeWorkWeights`'s
3-value tag), `stall`, `config_change`, `invariant_violation`. Never per
tick.

The rule that makes it worth having:

> An event records the value of every variable that appeared in the predicate
> that fired it — not the state afterward.

So a `target_drop` for `drained` carries the whole sample array, `declining`,
`rateDropped`, `lastAvgRate`, `heldMs` and every threshold involved. A wrong
theory dies on reading. The same event carrying only `{reason: "drained"}`
costs three restart cycles to disambiguate, because the reader has to infer
backwards from effect to cause — which is exactly where this project
repeatedly lost hours.

Trimmed to the last 300 lines at startup, so it stays bounded inside the save
file while still surviving the restarts that wipe every in-memory sample. The
most recent 20 also ride inline in `mcp_status.json`, so one read gives both
"now" and "how we got here".

### `mcpMulti.js` / `mcpMulti_logic.js`

Experimental multi-target farmer, built 2026-08-29 to test the single- vs.
multi-target question from that session's discussion: `mcp.js`'s
`computeDesiredAllocation` (mcp_logic.js) hands the *entire* worker pool's
RAM to one target's plan every tick, and its scoring assumes `poolThreads`
is the whole network's capacity — a policy choice, not a game constraint.
`mcpMulti.js` is a completely separate script so `mcp.js` stays untouched
and keeps farming live while this is tried out.

**Dry-run by default** — same shape as `mcp_stock_trader.js`'s `trade=1`
gate. Default mode computes a full multi-target plan every tick (which
targets, which hosts, projected $/s per target, and a
`singleTargetBaselineScore` — what `mcp.js`'s own approach would project if
it gave the whole pool to just the best target) and writes it to
`mcp_multi_status.json`, but never calls `ns.exec`/`ns.scp`/`ns.kill`. Only
`run mcpMulti.js live=1` deploys real threads.

- **Start:** `run mcpMulti.js` (dry-run) or `run mcpMulti.js live=1` (deploys
  real threads)
- **Reads:** `mcp_multi_config.json` every tick
- **Writes:** `mcp_multi_status.json` (every tick), `mcp_multi_status_log.txt`
  (on change), `mcp_multi_events.txt`, `mcp_multi_target_state.json`
- **Deploys** (`live=1` only): the same `/scripts/weaken.js`, `/scripts/grow.js`,
  `/scripts/hack.js` `mcp.js` uses
- **Mutual exclusion:** `live=1` refuses to start while `mcp.js` is running on
  `home` — the two would fight over the same rooted hosts' RAM (both
  `ns.exec` the same action scripts, both `ns.kill` mismatched threads). Kill
  `mcp.js` first, or stay in dry-run to run it alongside the live bot.

**The scheduler (`mcpMulti_logic.js`, `node --test mcpMulti_logic.test.js`):**
everything about what a good plan looks like *for one target* — work-weight
sizing, target scoring, stuck detection — is imported unchanged from
`mcp_logic.js`; multi-target only changes how many targets run at once and
how hosts split across them. Two new pure functions:

- `computeTargetPoolNeed` — `computeTargetScore`'s own model has a target's
  money-drained fraction saturate as
  `1 - exp(-growTimeRatio * hackThreads * hackPercentPerThread)`; this solves
  that same formula for "how many pool-thread-slots until this target is
  `SATURATION_FRACTION` (default 0.9) saturated," instead of leaving
  unbounded RAM parked on one target indefinitely.
- `partitionHostsAcrossTargets` — greedily assigns whole hosts (largest
  first, so `home` lands on the best target) to the top-ranked candidate
  until its need is met, then the next, up to `MAX_CONCURRENT_TARGETS`
  (default 3). Leftover RAM once every target's need is met goes back to the
  single best target, never left idle. Whole-host granularity — a host isn't
  split across two targets' plans — so each target's own allocation still
  goes through `computeDesiredAllocation` unmodified, just once per assigned
  host subset.

**v1 scope, narrower than `mcp.js` on purpose:** money objective only (no
XP mode — spreading across targets doesn't share XP mode's "sit still and
grind one target" rationale); no R8/Formulas.exe switch veto; no
money-degradation eviction timer (`mcp.js` needs one because it *commits* to
one target and must decide when to stop re-litigating that commitment;
`mcpMulti.js` recomputes the whole partition from live scores every tick, so
a draining target's declining `moneyPct` already lowers its own next-tick
need/rank — nothing is "committed" for a timer to protect). Stuck-target
detection (`evaluateStuckTarget`) is kept: a target whose security never
converges would otherwise permanently occupy an assignment slot for zero
income.

**Known duplication:** `mcp.js` only exports `main`, so the small `ns`-glue
infrastructure it doesn't share (network scan, RAM accounting, event log,
thread exec, ...) is copied into `mcpMulti.js` rather than imported —
consistent with `mcp_logic.js`'s own "copied verbatim, not rewritten"
extraction, and the alternative (a shared module) would require editing
`mcp.js`.

**`projectedScore`/`singleTargetBaselineScore` are ramp-discounted
(2026-08-29), not the raw steady-state rate.** `skim_probe.js`'s live
analysis (see below) found priming an unweakened, ~2%-money target runs
30 minutes to 50+ hours depending on the server — so a raw score for a
still-priming assignment would overstate near-term reality the same way the
pre-R4 single-target score used to. Both fields now use
`getTargetEffectiveScore` (same ramp-cost-discount function `mcp.js`'s own
`candidateScore` uses), so `upliftRatio` is an apples-to-apples comparison.
Deliberately *not* applied to `computeTargetPoolNeed`/
`partitionHostsAcrossTargets`'s capacity math — how much RAM a target can
usefully absorb doesn't depend on whether it's primed yet, and discounting
it would make the partitioner wrongly reluctant to start priming a good
second target early with surplus RAM that would otherwise sit idle.

### `skim_probe.js`

One-shot, read-only diagnostic (2026-08-29) — dumps every currently-hackable
server's money/security/timing to `skim_probe.json`. Built to test a "skim
the top off each server and move on" hypothesis against `mcp.js`'s steady
balance-point harvest. **Finding:** untouched servers sit at ~2% money and
13-62 security points above floor (not full-money/floor-security as a "skim"
strategy would need), and priming one (weaken-to-floor + grow-to-full) with
the whole worker pool takes 30 minutes to 50+ hours depending on the server.
Comparing real per-server numbers against `mcp_logic.js`'s own scoring
formulas: steady harvest beats a best-case one-shot skim by roughly 3x-75x
on every server on the network — no dedicated skim mode was built as a
result. Directly motivated the `projectedScore`/`singleTargetBaselineScore`
ramp-discount fix in `mcpMulti.js` above, once it was clear priming cost is
large enough to matter for multi-target's own numbers too.

- **Start:** `run skim_probe.js`
- **Writes:** `skim_probe.json` (overwritten each run)
- No `ns.hack`/`ns.grow`/`ns.weaken` calls — unlike `econ_probe.js`, purely
  read-only.

### `scripts/weaken.js`, `scripts/grow.js`, `scripts/hack.js`

Call the action on `ns.args[0]`. Optional second argument `once` makes a worker exit after exactly one completed call; without it, the worker loops. Normal MCP launches looping workers so reassessment does not create a completion/relaunch gap. The cloud multi-target scheduler supplies `once` for its bounded cohorts. A target switch or manager restart can still retire workers immediately. Process arguments expose the worker mode.

`mcp.js` copies these to each worker itself; it does not use the helpers in
`scripts/`.

---

## Observation

### `mcp_hud.js`

The terse panel — "is it healthy?" at a glance, sized to sit under the game's
own Overview.

- **Start:** `run mcp_hud.js` — optional `x= y= w= h=` in pixels
- **Reads:** `mcp_status.json`. It measures nothing itself, so it cannot
  disagree with the orchestrator.
- **Cost:** ~2.35GB (1.6GB baseline plus `ns.ps` + `ns.kill`)
- Re-running supersedes the previous instance instead of opening a second
  window, so repositioning is just a re-run — and now closes that instance's
  window too, not just its process. `ns.kill` alone doesn't close a script's
  tail window; found by observation after two `startup.js` runs left two
  visibly different "mcp" panels open while `ps` showed only one live
  process — the second was a frozen ghost from the instance the previous run
  had already killed. Fixed with `ns.ui.closeTail(pid)`, which exists
  specifically to close a window belonging to a script other than the
  caller. This only prevents *future* ghosts — a window already orphaned by
  an older, now-dead process has no live PID left for `ns.ps` to find, so it
  can't be closed programmatically and needs one manual click.

```
+--------------------------+
|OK              foodnstuff|   verdict + target
|plan                  work|
|money 93%         sec 5.42|
|rate 112k       avg 98.00k|
|wkn 40/210    w40 g300 h12|   needed/available, then live threads
|ram 97%           19 hosts|
|lvl 341     earned 45.20m|   see below
|next phantasy       1.8/3x|   see below
|ver ok               inv 0|   code drift, invariant violations
|tick 10.1s          age 0s|
|x=950                y=190|   see below
+--------------------------+
```

The first word is a verdict, and every line beneath it carries an input to
that verdict, so it never asks you to trust the summary alone. In priority
order:

| Verdict | Meaning |
| --- | --- |
| `NO DATA` | No readable `mcp_status.json` |
| `STALE` | Status older than 90s — mcp is wedged or dead |
| `OLD CODE` | The running mcp does not match `mcp.js` on disk |
| `INVARIANT` | One of mcp's own assertions has failed |
| `WEAKEN` | Needs more weaken threads than the pool can supply |
| `DRAINED` | Average money share below the drain threshold |
| `SLOW` | Tick longer than 30s |
| `OK` | — |

`OLD CODE` outranks every health signal deliberately: if the running code is
not the code on disk, every judgement below that line is about the wrong
program, and the fix is a restart rather than a diagnosis.

`age` matters nearly as much: without it, a dead `mcp.js` would leave the panel
showing frozen-but-plausible numbers indefinitely.

The `ver`/`inv` row is always rendered, including its reassuring zeros, so the
panel's height never changes — `placeTail` sizes once, and a row appearing
later would clip.

The `next` row renders `switchEval` in three states:

| Shown | Meaning |
| --- | --- |
| `= current` | Nothing outranks the current target. Working as intended. |
| `hold 460s` | A better target exists; the commit timer is still running. |
| `1.8/3x` | A better target exists but isn't winning by enough. |

The `lvl`/`earned` row shows `ns.getMoneySources().sinceInstall.hacking +
.crime` — cumulative, only ever added to by the game itself, so spending
(Hacknet, servers, anything) can never move it. This exists because total
player money couldn't answer "is anything actually earning" once heavy
Hacknet spending became routine — see the out-of-game watcher section below.
"Since install," not "since start," so it survives script and game restarts
and only resets on an actual augmentation install.

Tail position is saved independently for each scripted panel in its own
`tail_position_<script>.json` file. A panel reads that saved location as its
default on the next launch; explicit `x=`/`y=` arguments take priority. When
replacing a live copy, the launcher captures its current `tailProperties`
before closing it. This preserves manual moves across reruns without coupling
one panel's location to another. Position files are game-side runtime state
and are excluded from source sync.

### `money.js`

The money panel started by `startup.js` and `capital_manager.js`, replacing
`mcp_money.js`. Shows cash, net $/s, each income stream and each spending
category over 1 and 10 minutes, income per TB of RAM (stacked target against MCP
targets), and whether cash or rep limits the augmentations on offer.

- **Start:** `run money.js` — optional `x= y= w= h=`; polls every 5s and supersedes a prior copy.
- **Reads:** `ns.getMoneySources().sinceInstall`, stack status files, `mcp_status.json`, `player_activity_status.json`.
- **Writes:** `money_status.json` (the panel's full view), `tail_position_money.json`.
- **Limits:** rates show `--` until half their window has run, and reset when the panel restarts.
  The stacked share since install is only as complete as the stack status files: income from a stack run
  that ended before the panel started counts with the rest of hacking. That rest is labelled `MCP` while
  `mcp_status.json` is fresh (otherwise `other hacking`); it is the game total minus the stacks, because
  `mcp_cloud` reports no hacking of its own (its `totalHacked` is the game total, stacks included). Augmentation totals assume dearest
  first at a 1.9 price step and ignore prerequisite order. MCP RAM is the sum of `targets[].ram`.
- **Test:** `node --test money_logic.test.js`

### `mcp_money.js`

A second small panel, independent of the HUD — start/stop/roll-up like any
tail window — answering a different question: not "is the bot healthy" but
"where is money actually coming from and going." Reads
`ns.getMoneySources().sinceInstall` directly (not `mcp_status.json` — this is
whole-player accounting, not specific to the bot's own target, so there's no
orchestrator-disagreement risk to design around).

The game books faction donations as `other` (bitburner-src `donation.ts`), together with TOR,
dark-web programs, the Darkscape Navigator and augmentation starting money. The panel splits that
row (`splitOther`): "donations" is what `aug_install_status.json` recorded, when that run falls after
the last install (readiness `resetAt`), and "programs/TOR" is the rest. A donation made by hand is
not recorded and shows under "programs/TOR". Without `resetAt` the row stays whole. Below the sources, a **donations** section (`donation_view.js`, tested) shows
the factions open to donation (favor 150+), what the next install would donate
(`augmentation_readiness.json` `installPlan.donations`), the closest faction to opening, and what
the last `aug_install.js` run donated, NeuroFlux included (`aug_install_status.json`). Donations only
happen inside `aug_install.js`, so between installs the last-run figures do not change.

- **Start:** `run mcp_money.js` — optional `x= y= w= h=`, same as `mcp_hud.js`,
  same echo-row substitute for the missing position getter
- **Cost:** 3.3GB (1.6GB baseline + `ns.getMoneySources` 1.0GB + `ns.ps`
  0.2GB + `ns.kill` 0.5GB)
- Shows every non-zero category, sorted by signed amount descending (income
  above expenses), plus a `total` line. The game’s `other` category is labeled
  `hacking costs` to distinguish TOR/program spending from `hacking` income.
  Expense categories (`hacknet_expenses`, `gang_expenses`) render as negative
  numbers with no special-casing needed — confirmed against the game's own
  code, not assumed: `loseMoney()` calls
  `recordMoneySource(-1 * amount, category)`, so the sign is already correct
  at the source.

```
+------------------------------+
|since last aug                |
|total                    3.06b|
|hacking                  4.20b|
|hacknet_expenses         -890m|
|crime                     320m|
|hacknet                 15.00m|
|x=1050                   y=430|
+------------------------------+
```

### `gang_create.js`

Creates the gang and hands over to `gang-controller.js`. Started by `startup.js`; by hand:
`run gang_create.js [faction]` (default The Black Hand, a hacking gang, chosen by Ken
2026-11-07). Every 60 seconds: if a gang exists, start `gang-controller.js` unless it is
running, then exit; otherwise, once karma is at or below -54,000 (no karma gate in BN2) and
the player is in the faction, call `ns.gang.createGang`. Pure decision in
`gang_create_logic.js` (tested). Reads karma, factions and BitNode; writes nothing but
terminal lines. Failures: createGang refused or controller launch failing for RAM are
printed and retried next poll. The faction choice is permanent for the BitNode.

### `gang-controller.js` and `gang-status.js`

**Gear (2026-11-07).** Equipment needs `allowEquipmentPurchases` and phase `earning-capacity` in
`gang_capital_policy.json` (bn10 overrides it: on). An item qualifies by money payback (30 min,
1% cash slice) or, since money cannot value respect or rep, by `cheapGearQualifies`
(gang_logic.js): it raises a stat the gang's tasks use (hacking gang: hack, cha) and costs at most
`equipmentCheapFraction` (0.01%) of cash. One item per update, cheapest useful first. BN10 runs
the `reputation` objective (`set_gang_objective.js reputation`).

Gang v2 is the formula-driven gang control loop. It requires `Formulas.exe`,
recruits immediately, scores every valid productive task with
`ns.formulas.gang`, and allocates trained members to the best money task
unless respect growth or wanted recovery is active. Wanted uses hysteresis
derived from respect and the game's wanted floor: enter below 99% of the maximum
attainable wanted multiplier and return to cash above 99.5% of that maximum. This
avoids the previous 99.9% exit threshold, which could not be reached with the
game's wanted floor. Recovery searches cleaner subsets
and chooses the highest-money assignment meeting a 0.1%-per-update wanted
reduction target, with maximum wanted reduction as the fallback. When the
wanted multiplier falls below 5%, a hysteretic severe-cleanup band raises that
target to 4% of current wanted per ten-cycle update (40x); it remains active
until the multiplier reaches 10%, then returns to the normal target. The
planner still chooses the highest-money allocation meeting the selected target,
so the accelerated rate can assign more members to Ethical Hacking/Vigilante
Justice and reduce gang income while active. `gang_status.json` exposes
`wantedCleanup.severeMode` and `wantedCleanup.reductionFractionPerUpdate` for
review. This is a policy target, not a promised observed reduction; if no
allocation meets it, the planner selects the strongest available reduction.
**Recruit hold (2026-11-17):** `recruitHoldHours` in `gang_capital_policy.json` (core default 0 = off;
bn10 3) skips ascensions while fewer than 12 members and the next recruit's respect is within that many
hours of gross respect gain (`recruitHoldsAscension`; status `recruitHold`). Ascension deducts the
member's respect, so near a recruit it pushes the recruit back.
**Reputation-mode band (2026-11-08):** with the `reputation` objective, cleanup instead uses the
absolute wanted penalty: enter below `reputationCleanupEnter`, leave at `reputationCleanupExit` or
above (`gang_capital_policy.json`, defaults 0.90/0.95; `reputationCleanupMode`). Since 2026-11-09 both
thresholds are multiplied by the attainable penalty respect/(respect+1): wanted cannot fall below 1,
so a new gang (respect 1, penalty 0.5) otherwise stayed in cleanup forever and earned nothing. The attainable band
above kept a young 9-member gang (44k respect) on all-Ethical-Hacking over 95% of the time, because
one respect batch added more wanted than nine cleaners removed in a minute: 1.9 respect/s. The
0.90/0.95 band measured about 50 respect/s and 8 Black Hand rep/s over 10 minutes; bn10 then set
0.80/0.90, which measured about 74 respect/s and 12 rep/s over 15 minutes (10 members), since
cleanup at higher wanted removes more per batch and keeps 5 to 6 members on respect work. The band
reads live from the policy file, so it can be tuned without a restart; `gang_status.json` shows it
as `wantedCleanup.reputationBand`. Money is not weighed in reputation mode (gang cash is negligible
next to other income).
Allocator grants (R2, 2026-11-18): when the game-only `valuation_flags.json` (stamped with
`getResetInfo().lastNodeReset`) marks `gang_gear` or `gang_augs` "valued", every buy passes `grantFilter`
(valuation_logic.js) against `spend_grants.json`: a running total per kind within the grant's `max`; a
stale, previous-cycle or missing grant falls back to this script's own rules. Refusals are in
`gang_status.json` `grantRefused`. With no "valued" flag nothing changes.
Territory clash odds require at least a 90% win chance against every rival
with territory and a territory-weighted expected chance of 90%; missing or
invalid odds fail closed. The gang stops fighting at 99% territory. Power is
built only by members assigned to `Territory Warfare`, so
after the roster is full and combat training reaches a 300 floor, a low-cash
opportunity cohort (35%, rounded up) takes that task during ordinary money
mode. Cash earners keep the rest of the roster. Wanted recovery and the
reputation objective suppress this power-building phase. Clashes are enabled
only while the cohort is assigned and both odds gates pass. Members on
`Territory Warfare` can die during a clash even when the gang wins; defense
reduces that chance. After disabling clashes, the game decays its internal
clash chance by 1% per territory/power update over 100 updates. To keep members
out of that residual risk, the controller assigns the warfare task only when
the live `gang.territoryClashChance` is zero, or when already engaged and the
configured odds gates pass. Ascensions are suppressed during wanted cleanup
and territory-power building, and at most one member ascends per controller
evaluation. A candidate is skipped if its projected respect deduction would
put the wanted multiplier below the 99% cleanup-entry floor; the next possible
ascension is reconsidered only after the next loop reads fresh gang state.
Ascensions remain disabled in reputation mode. The observed clash value
appears in `gang_status.json` as `territory.clashChance`; a restart does not
rely on a guessed decay timer.
**Clashes in any mode (2026-11-22, Ken: "Take territory from gangs early, since we can?"):** `shouldFightClashes` (gang_logic.js) engages clashes whenever the odds gates pass and no member is on Territory Warfare, in reputation and cash modes too (a clash kills only Warfare members, so this risks territory alone); with Warfare members it clashes only in territory-power mode, so a trial cohort still builds power with clashes off. Respect from Terrorism scales with (100T)^2, so territory also speeds gang-faction rep. Profiles bn7, 11, 12, 14 set the single-rival bar `territoryMinWin` 0.80 (weighted stays 0.85): one rival at 0.845 had blocked every clash.

All territory work is additionally guarded by the synced
`territoryEnabled` field in `gang_capital_policy.json`. Its checked-in default
is `false`;
when false (including when the file is missing or malformed), the controller
does not assign Train Combat for territory preparation or `Territory Warfare`
for power, and actively turns Territory Warfare off if it is currently on.
This opt-in gate is independent of the money/cash/reputation objective. Change
the field to `true` in-game only after explicit agreement to resume territory
work. The controller reads the shared capital policy each loop, so no restart
is needed for policy changes. Normal source sync restores the checked-in
`false` default if territory work was enabled in-game.

After the gang reaches twelve members, an otherwise low-value bounded cohort
trains combat until every active member reaches a 300 combat floor. This makes
the subsequent power-building cohort less exposed to death risk.
Wanted recovery takes priority over money-mode recruitment respect growth when
a cleaner is available. Recruitment respect growth runs when recruitment is
blocked and wanted recovery is inactive or no cleaner exists. In reputation
objective, reputation planning remains active independently of recruitment.
Territory training only runs while the task planner is otherwise in cash mode
and the independent territory policy is explicitly enabled.
For a cash-first stretch, `run set_gang_objective.js cash` keeps the normal
wanted-recovery and blocked-recruitment respect priorities, while assigning
every other trained member to its best money task. This explicit objective
suppresses both combat training and Territory Warfare power allocation, so it
does not spend member cycles on future territory growth. It does not start or
restart the controller; it applies on its next update. Switch to `reputation`
for faction respect. Switching to `money` does not by itself resume territory
work; that also requires explicitly setting `territoryEnabled` to `true` in
`gang_capital_policy.json`.

Capital policy is shared through `gang_capital_policy.json`, which both the
controller and HUD read. Its current phase is `augmentation`: accumulate cash
for the final augmentation purchase review. The file also names the phase
objective, says whether policy permits equipment purchases, and may set a cash
target; a separate source-level master gate remains off for this run. The
controller evaluates the best unowned equipment candidate even while spending
is disabled, using exact gang formulas to report cost, projected incremental
gang income, projected payback, a rolling observed net player-cash rate, and
estimated cost-recovery time (`phaseDelaySeconds`) in `gang_status.json`.
Money gains there are per second: `moneyPerSecond` multiplies the formulas' per-200ms-cycle value by 5
(2026-11-22; before that they were per cycle, so payback read 5x too long and the 30-minute bar was
really 6 minutes). Respect and wanted stay per cycle. The
cash rate is an observed whole-player net rate over a 60-second window, not a
causal attribution to the gang purchase. Only `earning-capacity` can buy
anything, and then only if the policy and source master gates are enabled,
payback is at most 30 minutes, cost is at most 1% of current cash, and the
configured augmentation cash target remains intact. Progression and
augmentation phases never buy gang equipment. The controller does not infer
when a reset is imminent.

Faction reputation mode is available separately from the capital phase (the
capital phase governs gang gear/cash policy; it does not choose member tasks):
`run set_gang_objective.js reputation` makes trained members work on the
highest projected respect task, which earns reputation with the gang's faction.
During wanted recovery, it searches all cleaner subsets (at most 4096 for a
12-member gang), assigning every non-cleaner to its best respect task and
choosing the highest-respect assignment that meets a wanted-reduction target
of 0.1% of current wanted per normal ten-cycle gang update (reported as a
per-cycle average to match `wantedLevelGainRate`; the game can coalesce longer
batches, so the projection assumes the normal cadence). If no assignment reaches the target,
it maximizes wanted reduction and reports that the target was missed. The
allocation logic lives in `gang_logic.js`; `gang_status.json` records each
member's assigned task/role and the projected respect/wanted rates for
live-versus-projected review. The controller keeps its existing Train Hacking
floor for a hacking gang. It suppresses ascensions in this mode to preserve
the gang's stored respect pool: ascension removes the member's respect earned
since its last ascension from gang respect, but does not claw back faction
reputation already earned. The smaller respect pool can indirectly lower
future task output and faction-rep rate through the wanted penalty. Switch
back with `run set_gang_objective.js money` (cash; territory progression also
requires `territoryEnabled: true` in `gang_capital_policy.json`)
or `run set_gang_objective.js cash` (cash-first, without territory training
or power); no restart is required. The default is
money when no in-game override exists. `run set_gang_objective.js auto` (live
since 2026-11-10) picks each loop: reputation until the gang faction's rep is at
least `gangRepNeeded` in `augmentation_readiness.json` (the most rep any unowned
aug it sells needs, prerequisite-locked ones included), then money. An install
resets that rep to 0, so each cycle starts on reputation; missing or stale (10
min) readiness keeps reputation. `gang_status.json` `objectiveChoice` records the
setting, the resolved objective and the reason. This is independent of the player's
activity and MCP objective. The controller reports current gang-faction
reputation, its observed rate when available, and projected respect per game
cycle in `gang_status.json`; the consolidated HUD and focused gang diagnostic
show the same progress indicators. Reputation-rate sampling requires the
Singularity API; if it is unavailable, respect projections remain visible.
Running `gang-controller.js` again now kills older copies on home before
continuing, preventing duplicate controllers from assigning tasks or
overwriting status.

**End-game phase switch (`endgame_logic.js`, pure, tested; added 2026-12-10 for BN8).** Only where
`player_activity_config.json` has an `endgame` block (bn8). After the install advice, `augmentation_readiness.js` adds
`advice.endgame`: phase `build` (fewer than `rules.daedalusAugs` installed: installs continue), `gate` (count met, not in
Daedalus), `joined` (in Daedalus without The Red Pill: always hold, an install drops the membership) or `pill` (The Red
Pill owned, queued or planned: normal advice). In `gate` it compares `holdHours` (both gates this cycle: hacking exp left
at this cycle's exp/h, multiplier inferred from level and exp; net worth to `cashTarget` at the configured
`cashGrowthPerHour`) with `installHours` (both from zero after installing the batch: multiplier and exp rate times the
batch's `hacking` and `hacking_exp`; cash from `startCash`) and holds while hold <= install + `marginHours`. A hold
sets `verdict` to `hold` (auto install acts only on `install`), keeping the original verdict in the reason. At hacking
`hackTarget` and net worth >= `cashTarget` x `liquidateAt`, `endgame.liquidate` is true and `stock_pre4s.js` sells
everything (`shouldLiquidate`, readiness under 10 min old) so cash meets the invite; joining (faction_join.js) ends it.
No hold in the first hour of a cycle (exp rate not measured). `metrics_log.txt` lines carry `netWorth` and an `endgame`
summary; `tools/pace.py` turns the newest line into the check-in's pace line and alerts.

**Pace without an endgame block (`tools/pace.py`, 2026-12-13).** When the newest metrics line has no `endgame` (BN9,
and any node whose advisor has none), pace reads the player's `mults.hacking` and `mults.hacking_exp` from the newest
autosave (read-only, via `run_page_data.py`; skipped when the save is of another cycle than the metrics line), and
one multiplier per cycle of this run from `saves/pre-install-*.json.gz` (files newer than the run's start with the
same `lastNodeReset`; values cached in `runtime/pace_backup_mults.json`) plus `runtime/pace_history.jsonl` rows
(which now carry `nodeResetAt`, `hackMult`, `hackExpMult`, `multGate`). It prints a second line, `Gate (...): hacking
multiplier now X of ~Y needed (~low with study), +Z per install (xR) over N installs at Hh each; at +Z: n installs,
h hours, ETA; compounding xR: n installs, h hours, ETA (computed)`. Z is (last cycle - first cycle)/installs, R the
per-install ratio, hours per install the mean cycle length since the run began. Y comes from
`profiles/<active profile>/pace.json` `hackingMult` (repo-only; not in profile.json, so never synced); without one
the line says "no target". bn9: needed 34.5 (Rothman, the profile today), low 28.8 (ZB + 20 study levels), from
docs/evidence/bn9-study-2026-12-13/. Alerts: rows from another run (another `nodeResetAt`, or reset before this run
began) are not compared, and "hacking multiplier no higher" needs both multipliers read (it was "None -> None" every
BN9 check-in before). Options: `--save <backup.json.gz>|none`, `--saves`, `--backup-cache`, `--profile`.
Tests: `tools/tests/test_pace.py`.

**BN8 sleeves on faction work (`profiles/bn8/sleeve_faction_work.js` + `sleeve_faction_logic.js`, added 2026-12-10).**
In bn8's startup. Every 5 minutes puts one sleeve on hacking work at each joined faction (the game allows one sleeve
per faction; the player may share one): Daedalus first once joined, then the player's current faction, then the
others by the rep their dearest unowned offer still needs (`augmentation_readiness.json` offers). Moves only sleeves
whose task differs (idles a sleeve first if its faction goes to another). Spends no cash. Writes
`sleeve_faction_status.json` (`plan`, `assigned`, `failed`, `error`). Reason, measured in a copy 2026-12-10:
~170-180k rep/h per sleeve, and ~1e5 hacking exp/h each shared with the player.

**Install advisor (an input to judgement, `install_advisor_logic.js`, pure, tested).** `augmentation_readiness.js` writes
`advice` each run: an install ends a foraging cycle, so it advises waiting while the next augmentation's weighted log
multiplier gain per hour (rep gap / best observed rep rate) beats the cycle's average since `lastAugReset` (rebuild
included), else installing. Weights: `run_target.json` `augWeights`, default hacking 1, each combat stat 0.25, exp
mults 0.1/0.025, faction_rep 0.5 (level mults dominate exp mults). Rates come from the previous status, which the
steward now copies to the worker with `install_advisor_logic.js` and `run_target.json`. Also reports
`covenantHackingFactor24h`, the hacking multiplier factor still needed to reach 850 in a 24h cycle. Shown on the HUD
as Advice. Readiness also tags each candidate with `value`; `player_activity_logic.js` `repTarget` ranks cash-ready
candidates by value per rep and skips zero-value ones (named priority and charisma lists keep the old order). A
target's value is the sum of the distinct valued augmentations its faction's rep reaches by then (its own and every
cheaper one there), so a faction selling several wanted augmentations beats one selling a single one.
`favorTarget` (player_activity_config.json) runs before them: the controller works that faction until favor plus
pending gain (readiness `favor`) reaches `favorToDonate`, after which `aug_install.js` donates for rep and NeuroFlux. No script installs on it: installs stay with the hourly task's judgement (Ken, 2026-11-05), which weighs the
advice as one input and records its decision beside the verdict.
**Settling (2026-11-22, Ken; `gangCycleSettles` in player_activity_config.json, on in bn12 only).** With a gang
the advisor waits 4h. With the flag it may say `install` sooner, once all of these hold: cycle at least 1h; batch
value not up over 2% for 15 min (`advice.settling`, carried between passes); gang-faction rep covers `gangRepNeeded`
(a young gang's batch sits still before its rep takes off); no favor gate at `favorTarget`; The Red Pill not installed.
The gate, until the pill is held: waiting to join once `countFillersTo` augmentations are installed; favor plus pending
under `favorToDonate`; donations open but the pill not yet in the batch. A favor wait that can finish inside the 12h
cap also holds past 4h. `advice.reason` names the condition still open. The ordinary waits (a reachable gang aug, a
better next aug) still apply afterwards. Evidence and replay: `docs/evidence/install-floor-2026-11-22/`.
**The Red Pill alone (2026-11-22, Ken; `installRedPillAlone`, bn12).** The pill scores 0 (no multipliers). With the
flag a batch holding it and nothing of value says `install` from 1h, with no 4h minimum and no rep rate needed,
unless a valued augmentation is reachable inside the 12h cap (then it waits and they install together).
The steward runs readiness on home when no worker fits it, killing monitors and then `xp_filler.js` for the room.

**Per-run numbers (`runRules`, aug_install_logic.js, 2026-11-22).** Readiness and aug_install derive the price step
(SF11), the donation rep gain and Daedalus's augmentation count from `getResetInfo`; readiness publishes them as
`rules` (with `nodeResetAt`) for the allocator, money panel and graft controller. A number in
player_activity_config.json still wins; `countFillersTo: "auto"` takes the derived count. The run number is the
Source-File level + 1. To stop grafting for one run set graft_config.json `disabledInRun` to `nodeResetAt`.

**Donations (2026-11-06, after install 11).** At favor `favorToDonate` (150) rep is bought with cash, so readiness
plans as `aug_install.js` acts: `withDonations` (install_advisor_logic.js) runs the same `donationPlan` (25% of cash)
over the joined non-gang factions at the threshold (readiness `donating`). Candidates a gift covers read as rep-ready
(`repGap` 0, `donation`), join `installPlan` (which now lists `donations` as `[faction, amount]`, with `cost` including
them), and so count in the advisor's batch. Every candidate of a donating faction is marked `donatable`: the advisor
never scores it as a wait-for-rep target (ones cash cannot yet cover are listed in `advice.cashLimited`), `workCandidate`
skips it, and `repTarget` (player_activity_logic.js) never sends the player to work for it, priority names included.
Exception (2026-12-10): at a threshold of 0 (BN8) every faction takes donations but cash is scarce, so `repTarget` does
work for donatable offers. Readiness had read 0 as 150 (`|| 150`) until the same day.
Before this, The Syndicate at favor 152 still read "build, NEMEAN in 2.2h" and the controller ground its rep.
Names the gang faction sells (readiness `gangSells`) are likewise left to the gang, but only while the gang's gap
(`repRequired - gangRep`) is no larger than the player's gap at the workable faction (2026-11-12: a 3h-old gang at
154 rep had moved the player off CyberSec 2.3k short of Cranial Signal Processors - Gen I).

**Run report (`run_report.js`, resident, tail window "Run report").** Shows `run_report.json`
(`{ts, title, lines}`), which the hourly scheduled task writes to `runtime/run_report.json` and pushes with `ctl-push`.
Rereads it every 10 seconds, so a new report needs no restart; shows its age and "overdue" past 2 hours. Closing the window does not stop the script; each new report reopens it, and meanwhile the HUD shows a "Run report: hidden" line. Started by
`startup.js` and kept alive by `capital_manager.js` (MANAGERS). Saves its window position like the HUD.

**Run target (top of `hud_consolidated.js`, always shown).** `run_target_logic.js` (pure, tested) renders
`run_target.json`: a `goal` and ordered `steps`, each with `metric`, `metrics` (all must be met) or neither
(`done: true` finishes it). Kinds: hacking, combat (lowest of str/def/dex/agi), money, karma (met from above),
installed, gate (hacking against `player_activity_status.json` `gate`). A step with `install: true` takes its label
from `augmentation_readiness.json` `installPlan` (count and factions; `waitFor` lists factions still being held for). "Now" is the step after the last met one, so an
install's reset does not move it back. It also shows Next and the controller's `decision.reason` as Work. The file is
profile config (`core/config` default, `profiles/bn10/config` for BN10): edit it as the plan changes, rebuild the manifest,
push it; the HUD rereads it every 5 seconds, so no restart is needed.

`hud_consolidated.js` wraps every line to `HUD_CHARS` (48) at spaces with `wrap_text.js` (pure,
tested), continuation lines indented, and keeps the window at that width, so opening a section
changes only its height (Ken, 2026-11-07).

`hud_consolidated.js` is the default operator view: the Gang summary shows the
current capital phase even when `gang-controller.js` is stopped, and its
expanded section includes the objective, policy state, latest ROI candidate,
report age, and gang income/territory details. `gang-status.js` remains an
optional focused diagnostic and is no longer started automatically, avoiding a
duplicate gang panel. `startup.js` starts the gang controller only when
explicitly configured in its suite; if Formulas.exe is missing, the controller
exits with a terminal message and leaves the gang untouched.

### `mcp_xp.js`

A focused, low-noise XP/progression panel in the same small-tail family as
`mcp_money.js`. It reads `mcp_status.json` for the player skills, MCP objective,
target, and script XP rate, so its ordinary 20-second refresh performs no player
API reads, telemetry writes, or network scan. It performs a read-only server
walk at most once every ten minutes to identify the next discovered hacking
level gate.

- **Start:** `run mcp_xp.js` (optional `x= y= w= h=`). It is started by
  `startup.js` and refreshed after an MCP restart.
- **Shows:** current Hacking and Charisma; reliable total script XP/sec from
  MCP; current objective and target; the next server's required Hack level and
  remaining gap; and an evidence-labelled player action. A discovered normal
  server gate remains the high-confidence default (`BEST NOW Rothman
  Algorithms until H…`). If no gate remains, a fresh Darknet heartbeat is
  shown only as evidence of *passive* Charisma growth—not as a reason to
  interrupt the player for manual Charisma training. It never invents a gym,
  crime, or faction-reputation priority without a live requirement to support
  it. It intentionally does not claim a player XP-per-second delta, because
  that rate is not durably measured across sessions.

### `crime_returns.js`

A manually launched, read-only crime comparison window. It estimates expected
money and Hacking, Strength, Defense, Dexterity, Agility, and Charisma XP per
minute for all crimes, using the current player skills and multipliers. It
includes the game’s quarter-rate XP on failed attempts, sorts by expected
money/minute by default, and refreshes every five seconds. Every displayed
column can be sorted ascending or descending. It excludes the focus bonus;
BitNode-specific modifiers are included when `getBitNodeMultipliers()` is
available and otherwise assumed neutral.

- **Start:** `run crime_returns.js [column] [h|l]` (opens its tail window).
  Columns: `crime`, `chance`, `money`, `hack`, `str`, `def`, `dex`, `agi`,
  or `cha`. `h` sorts high to low and is the default; `l` sorts low to high.
  Examples: `run crime_returns.js str l` or `run crime_returns.js hack`.
  Re-run the command to change sort; the new process replaces the old table
  and carries its tail window position and size forward automatically.
- **Stop:** use the Stop Script button in the tail.
- **Shows:** success chance and expected return/minute for money and the six
  non-Intelligence stats from Hacking through Charisma.

### `augmentation_readiness.js`

A quiet, read-only augmentation runway assessor. Every two minutes it records
the installed and currently purchased-but-uninstalled augmentation counts,
then examines the player's current factions for prerequisite-ready offerings.
For each it reads live faction reputation, required reputation, price, and
prerequisites; it selects the smallest positive reputation gap as a concrete
next faction-work candidate. It neither buys nor installs an augmentation,
and never changes player work.

- **Start:** automatic through the persistent maintenance steward, which runs
  a finite remote assessment every two minutes and copies its result home.
  This deliberately avoids permanently reserving its relatively large
  Singularity API RAM footprint on `home`.
- **Output:** `augmentation_readiness.json`, pulled through the Remote API. Since 2026-11-10 it also
  lists `offers` (every prerequisite-ready offer with rep, price, prerequisites and advisor value),
  `owned` (installed and queued) and `priority`, for `allocator.js`; no extra Singularity calls.
- **HUD use:** Operations and XP panels show a concise runway line. A higher
  discovered Hack gate remains the priority (`Rothman Algorithms`). Once that
  gate is clear, a three-or-more purchased batch reports `Install-ready`; or
  a live, affordable faction-reputation gap names the faction and augmentation
  to work toward. If Singularity is unavailable, it explicitly says so rather
  than guessing.
- **Consolidated HUD:** The Augmentation section reads installed and queued
  counts and the next candidate from this status file, and shows its age. It
  also displays owned Source Files and live karma using the same APIs as the
  `sourceFiles.js` and `karma.js` diagnostic scripts. XP rate remains in the
  XP panel, which owns XP-rate and progression guidance.

### `player_activity_controller.js`

After The Red Pill is installed and while SQLInject.exe is not on home, the player creates it (`createProgram`,
hacking 750+) when the cash still short of TOR and the missing port openers is more than `capital_status.json`
`incomePerSec` earns in `endgameProgramWaitSec` (default 1800). Outranks all other work; a graft or a manual
override still holds (`endgameProgramWork`, 2026-12-12).

`charismaTarget` in `player_activity_config.json` puts Leadership ahead of hacking
gates in auto mode, travelling to `charismaCity` for `charismaUniversity` (default
ZB Institute of Technology, twice Rothman's rate).

The sole persistent controller allowed to change the player's current work.
It evaluates once per minute, records its decision and reason in
`player_activity_status.json`, and changes activity only when the selected
evidence-backed goal changes. A ten-minute hysteresis prevents churn, except
that a gym stat at its target is left at once (`gymFinished`, 2026-11-21).
Faction work uses `factionWorkType` when the faction offers it, else the first of
hacking, field, security that it does (`getFactionWorkTypes`); gangs such as Slum
Snakes offer no hacking work, which the game rejected every pass until 2026-11-03.
The HUD's "Rep target" line shows a fresh failed status as `failing: <error>`;
only a status older than 5 minutes reads "controller status stale".

- **Start:** automatic before MCP via `mcp_launch.js` and `startup.js`.
- **Policy:** after the configured physical baseline, a discovered normal
  server Hack gate selects Rothman Algorithms. Otherwise, the controller
  builds faction reputation toward the nearest prerequisite-ready augmentation
  whose faction accepts work: among cash-ready ones the smallest rep gap (since
  2026-11-04; it was the cheapest, which picked a 66k gap over a 29k one in BN10),
  otherwise the cheapest. It may start rep before cash is ready when its
  price is within `repInvestmentMaxPriceMultiple` of current cash. The gang's
  own faction is excluded because the player cannot perform faction work for
  the gang they lead. If neither applies and karma is above
  `crimeKarmaTarget`, it commits the crime with the highest expected karma
  reduction per second. Under `minTrainingCash` it does crime first, picked by
  expected money per second instead. If no measurable gate applies, it holds the
  current activity instead of inventing a goal.
- **Control:** `repBeforeGates` puts faction rep ahead of hacking gates in auto mode.
  `companyTarget` (`company`, `field`) puts company work ahead of training until that faction has joined, once cash passes `minTrainingCash`, and applies again each pass to take promotions.
  `focusWork` focuses company and faction work and crime (since 2026-11-22; unfocused crime pays 80% karma, money and exp), which pays 25% more than unfocused, retried hourly. The terminal page is hidden while focused: click "Do something else" for an hour of terminal use, or clear the flag. `restart_player.js` restarts the controller and restores focus.
  `priorityAugs` take faction work ahead of everything after the cash and company steps, `charismaAugs` included, and `aug_install.js` keeps cash for them in its plan.
  `charismaAugs` take faction work ahead of every other faction, whatever the charisma; `charismaTarget` only governs Leadership.
  `player_activity_config.json` is committed and synced. Set
  `"override": "manual"` or `"enabled": false` to stop changes at the next
  minute; `"algorithms"`, `"physical"`, and `"crime"` are explicit overrides.
  Set `physicalTarget` to `0` to remove gym training from automatic selection.
  The controller checks the current BitNode and active Source-File 4 level on
  every pass; it does not retain a stale capability failure across resets.
  When the requested activity is already active, it leaves that work in place
  and preserves accumulated progress.
- **Covenant goal (BN10 only):** `covenantTarget: true` (default `false`) trains toward
  The Covenant's invite (`COVENANT` in `player_activity_logic.js`: all combat stats 850, hacking
  850; 20 installed augmentations and $75b are the other gates, from bitburner-src
  `src/Faction/FactionInfo.tsx`). It starts once installed + queued augmentations reach 20 and
  cash reaches `covenantCloseFraction` (default 0.5) of $75b, using the gym action for the weakest
  combat stat (travelling to `gymCity`, default Sector-12, first) and then Algorithms for hacking. It sits after the cash-crime step and ahead of
  company, priority and charisma work, applies only in auto mode and BitNode 10, and stops once
  The Covenant is joined. `faction_join.js` accepts the invite unchanged. It also waits while the
  gym is hopeless: from each combat stat's level and exp it infers the effective multiplier
  (skill formula, bitburner-src `src/PersonObjects/formulas/skill.ts`) and skips the goal when
  lifting all four to 850 would take more than `covenantMaxTrainHours` (default 48) at
  `covenantGymExpPerSec` (default 20, observed at Powerhouse Gym 2026-11-05). In BN10 on
  2026-11-05, strength 92 at 14k exp needed about 1e16 exp, so installs must raise the
  multipliers first.
- **Scope:** selects only player work (gym, Algorithms, faction hacking, or
  crime). It never buys/installs augmentations, trades, allocates share RAM,
  or controls Darknet. The consolidated HUD shows both the capital phase and
  the selected/current player activity.
- **Capability check:** player-work selection requires Source-File 4 outside
  BitNode 4. Without it, the controller records the current node/level and
  leaves the player's current work untouched.


Holds the player (decision `hold`, "player owned by ...") while another controller owns it: `externalPlayerOwner`
in player_activity_logic.js returns graft_controller.js when the work type is GRAFTING or a fresh `graft_status.json` says
`ownsPlayer`, and bladeburner.js for a fresh `bladeburner_status.json` with `ownsPlayer` (fresh = under 2 minutes; grafting G6, 2026-11-17).
### `sleeve_controller.js` and `sleeve_logic.js`

BN10 work package A. Lives in `profiles/sleeves/sleeve/`, the shared sleeves layer, so it ships with every profile that extends it (bn10, bn6)
only (not bn15's) and not run live: the live save is BN15
without SF10, where the Sleeve API throws. Once a minute the controller reads every sleeve,
asks `sleeve_logic.js` for one task per sleeve, and changes a sleeve only when its current
task differs. It never changes the player's work, buys sleeves or installs augmentations.

Priority per sleeve, each rule checked against bitburner-src `dev` (file paths in
`sleeve_logic.js`' header):

1. Shock above `shockRecoverAbove` (40) means shock recovery, kept until below
   `shockResumeBelow` (5). Shock scales sleeve money, exp and rep by (100 - shock)/100, but
   not crime karma or crime success. Any work drains shock 0.0001 per cycle and recovery
   adds 0.0002, so recovery is 3x faster. `karmaWhileShocked: true` lets shocked sleeves
   earn karma anyway (off by default).
2. While player karma is above `crimeKarmaTarget`: synchronize if sync is below `syncBelow`
   (60; kept until 99). Then gym training (2026-11-22): while a sleeve's strength or defense is
   below `karmaTrainTo` (0 = off; bn12 sets 50 as `sleeveKarmaTrainTo` in player_activity_config.json),
   more than `karmaTrainMinLeft` (15,000) karma is left, cash is at least `karmaTrainMinCash` ($1b)
   and the sleeve is in Sector-12, it trains the lower stat at Powerhouse Gym (~$2.4k/s a sleeve; it
   does not travel). Else the crime with the best karma rate. Karma credit is
   crime.karma x sync/100 on success. Rep and money are not scaled by sync, so sync is
   ignored for them.
3. Faction rep from the readiness planner's `workCandidates`. One sleeve per faction (the
   game throws otherwise); factions the player is not working go first; the player's
   faction is used last, since the game does not forbid sharing with the player. The gang's
   faction is excluded (the game stops that work). The player's `workType` is tried first,
   then hacking, field, security; the game returns false for types a faction does not offer.
4. Bladeburner (BN6+, while `bladeburner_status.json` is fresh): spare sleeves take contracts, one
   sleeve per contract; a contract is started only with `contractStartCount` (20) left and kept down
   to 1. While any contract/op count is below `infiltrateBelow` (300), spare sleeves still free
   infiltrate Synthoids, up to `maxInfiltrators` (2; 2026-11-16, so a near-empty Tracking no longer
   holds a sleeve idle).
5. Crime by money rate, else synchronize, else leave the sleeve alone.

Crime success is computed from the sleeve's skills and `crime_success` multiplier (the
`Crime.successRate` formula). The BitNode's own crime multiplier is not visible without SF5
and is assumed to be 1, so chances can be slightly optimistic.

- **Start:** `run sleeve_controller.js` (BN10 or any node with SF10). No arguments. A new
  instance kills the prior one.
- **Reads:** `player_activity_config.json` (`crimeKarmaTarget`), optional
  `sleeve_config.json` (any key of `DEFAULT_SLEEVE_CONFIG`, e.g. `enabled`,
  `shockRecoverAbove`, `karmaWhileShocked`; not committed), `player_activity_status.json`,
  `augmentation_readiness.json` (both ignored when older than 5 minutes).
- **Writes:** `sleeve_status.json`: `ts`, `ok`, `available`, `karma`, `karmaTarget`,
  `playerFaction`, `readinessAgeMs`, and per sleeve `shock`, `sync`, `memory`, `current`,
  `desired`, `reason`, `changed`, `error`. The HUD's Sleeves section (`hl`) shows it, or
  "unavailable" when it is older than 3 minutes or the API is unavailable.
- **RAM:** 34.5GB (`mem`, 2026-11-22): eight `ns.sleeve` functions (getSleeve, getTask, setToShockRecovery,
  setToSynchronize, setToCommitCrime, setToFactionWork, setToGymWorkout, setToBladeburnerAction) at 4GB each,
  plus `ns.heart.break`, the cash read and `ns.ps`. Sleeves are counted by probing `getSleeve` until it throws.
- **Failure modes:** without the Sleeve API it prints one line, writes
  `available: false`, and rechecks every 5 minutes. Any other error is reported in the
  status and retried a minute later. A refused task (for example a faction not yet joined)
  shows as that sleeve's `error` and is retried the next pass. Stale or failed
  readiness data means no rep target, so sleeves fall to money crime.
- **Test:** `node --test sleeve_logic.test.js`.

### `sleeve_buyer.js`

In `profiles/sleeves/sleeve/`, the shared sleeves layer (bn10, bn6). Buys Covenant sleeves, sleeve
augmentations and sleeve memory, in that order, with cash above the `reserve` in `capital_policy.json`.
**Augmentations (2026-11-07; batches 2026-11-16, Ken):** need no Covenant membership, only a sleeve at
shock 0; the list is `getSleevePurchasableAugs`, priced at base cost (no escalation). Every player install
wipes them (bitburner-src `Sleeve.prestige`). **Each purchase zeroes that sleeve's exp**
(`Sleeve.installAugmentation`), but a second purchase on a zeroed sleeve costs nothing more, so
`chooseSleeveAugBatch` buys per sleeve, one batch per reset: every wanted augmentation that
`sleeveAugBatchShare` (policy key, default 0.5) of spendable covers, cheapest first. A fresh sleeve (exp
below 1000, right after an install) takes any amount; a trained one needs at least 3 or its whole
remaining set. Order: fresh sleeves, then best Bladeburner contract odds (`bladeburner_status.json`
`sleeveContracts`), then biggest batch. Only in the early cycle (`earlyCycleHours`, `lateCycleLimit`).
Wanted list: `sleeveAugWanted` (policy key), else in BN6 `BN6_SLEEVE_AUGS` (combat plus Neurotrainer I),
else all. While karma is above `crimeKarmaTarget` (`player_activity_config.json`, default -54000) only
fresh sleeves buy (2026-11-08: thirty one-at-a-time purchases halved sleeve Homicide chance). Karma via
`ns.heart.break()`. Pure rules in
`sleeve_buyer_logic.js`; game rules in `docs/bn10-plan.md` package B. Four `ns.sleeve` calls
(`getSleeveCost`, `getSleeve`, `purchaseSleeve`, `upgradeMemory`, `getSleevePurchasableAugs`,
`purchaseSleeveAug`), about 24GB by the 4GB rule.

- **Start:** `startup.js` (bn10 profile), or `run sleeve_buyer.js`; a rerun replaces the running copy.
  Outside BN10 (since 2026-11-16) it buys augmentations only. Before The Covenant it
  buys augmentations only and reports `covenant` with the reason; sleeves and memory begin on joining.
- **Policy:** a sleeve whenever spendable (cash minus reserve) covers `getSleeveCost()`. Memory only
  after the first Covenant sleeve, on the lowest-memory sleeve, the largest batch of up to 10
  points that spendable covers. Memory cost is computed locally from the game formula.
  Note `capital_manager.js` spends the same cash above the reserve; raise `reserve` to save.
  **Late in a cycle** (`lateCycleLimit` in `capital_logic.js`, from `earlyCycleHours` after the last
  install): no sleeve augmentations (an install wipes them), and memory at most
  `lateSpendFraction` (default 1%) of cash per purchase, so the cash-limited aug batch keeps the rest.
  A Covenant sleeve is exempt (2026-11-20, Ken): it may use all cash above the reserve
  (`sleeveSpendable`), because at 1% a $100q sleeve would wait for $10,000q. Status reason while
  short: `all sleeves at memory cap; saving for sleeve: <cost>`.
- **Payoff model:** a full sleeve earns `sleeveShare` (policy key, default 0.25) of smoothed player
  income, scaled by memory/100 because sync restarts at memory. That share is an assumption, not
  a measurement. `paybackHours` is cost over that rate; null while income is 0.
- **Writes:** `sleeve_buyer_status.json`: `idle` reason, or `income`, `sleeveCost`, `reserve`, `cyclePhase`,
  `limits` (`lasting`, `wiped`: the most one purchase may cost), `augHold` (early phase while saving: cash
  for the cheapest acceptable aug batch over `sleeveAugBatchShare`, 0 above policy `sleeveAugHoldMax`,
  default $150m, 0 turns it off; capital_manager keeps it from cloud buys), last
  `action` and `outcome`, and `purchases` (last 50) each with cost, payoff model and outcome
  (`ok`, game message, cash before and after).
- **Failure modes:** a refused purchase is recorded with `ok: false` and retried after 30s.
  `purchaseSleeve` and `upgradeMemory` throw outside BN10. After five sleeves it only buys memory.
- **Test:** `node --test sleeve_buyer_logic.test.js`

### `dnet_scorecard.js`

A compact Dark Net panel in the same visual family as `mcp_money.js`. It
reads the durable home-side crawler and loot shards directly, rather than
depending on manually refreshed `dnet_status.json`, and combines them with
the credential ledger, current player charisma, and the game's since-install
Dark Net money category.

- **Start:** `run dnet_scorecard.js`; optional `x= y= w= h=` use the same
  positioning convention and echo row as the other panels. A remote start is
  available through `restart_mcp.js --dnet-scorecard`.
- **Refresh:** every 30 seconds. A crawler shard is considered fresh for 120
  seconds, making churn visible without declaring a healthy mutation pause
  dead immediately.
- **Shows:** live/stale state; charisma and gain/rate since the panel opened;
  Dark Net money since the last augmentation install; fresh/known crawler
  count; current-pass sessions, failures, preparation, loot, phishing-thread
  starts and RAM-decision skips; unique credentials/models; cumulative RAM
  reclaimed, caches opened/found and karma; global instability; heartbeat age.
- **Verification:** every render writes `dnet_scorecard_status.json` with the
  exact displayed lines and an `ok` flag, making a successful live panel
  distinguishable from a process that merely launched and then crashed.
- **Durability:** cumulative loot is recomputed from immutable event shards,
  and credentials from the newest record per hostname, so the display does
  not inherit the stale merged-scoreboard problem found on 2026-08-14.
- Opt-in; it is not added to `startup.js`.

### `dnet_roi.js`

One-shot matched-interval measurement for Darknet's marginal value against
MCP. Run `run dnet_roi.js start <label>`, allow a 30–60 minute Darknet-on or
Darknet-off interval with the MCP objective unchanged, then run
`run dnet_roi.js finish <label>`. Labels are required: each stores a separate
`dnet_roi_baseline_<label>.json`, and finish refuses another label's baseline.
It starts or stops nothing. The report records elapsed time, Darknet and
hacking money-source deltas/rates, cash, Charisma and Hacking gains, manager
count/heartbeat ages, root and worker/cloud RAM capacity, and MCP target,
plan, money/security readiness, income and XP state at both endpoints. It
marks results inconclusive when a manager/root heartbeat is stale, the MCP
plan phase changes, or the target changes. It writes a durable, pulled
`dnet_roi_current.json` plus an interval-specific `dnet_roi_*.json`; compare
only matched, conclusive windows before deciding whether Darknet challenges
MCP.

```
+----------------------------------+
|DARK NET                      LIVE|
|charisma                  189  +12|
|charisma / min                26.4|
|darknet $ / install          8.20m|
|crawlers fresh / known      31 / 94|
|credentials / models        592 / 7|
|caches opened / found         2 / 2|
|instability              1.00x / 0%|
+----------------------------------+
```

### `dnet_hud.js`

Low-impact Darknet health panel. Unlike `dnet_scorecard.js`, it never scans
credential, deployer, or loot shards and writes no telemetry of its own. It
reads only `dnet_deployer_home.json` (the root gateway heartbeat) and
`dnet_manager_registry.json` (the compact active-manager registry), then
refreshes every 15 seconds.

- **Start:** `run dnet_hud.js`; optional `x= y= w= h=` position it like the
  other panels. Re-running it replaces the prior panel.
- **Shows:** root heartbeat freshness, active-manager count, known
  credentials, last-pass and lifetime delegation/failure counters,
  instability, and the latest failure stage/host.
- **Interpretation:** `STALE` means the root heartbeat is older than 30
  seconds or unavailable; it does not itself prove the full Darknet is down.
- **Cost profile:** two small `ns.read()` calls and one bounded tail redraw
  per 15-second refresh. It deliberately avoids `ns.ls()` and per-shard JSON
  parsing, which makes it appropriate while investigating renderer freezes.

### `mcp_stocks.js`

Read-only stock market panel — groundwork for trading, not trading itself.
**Never references `buyStock`/`sellStock`/`buyShort`/`sellShort`/
`placeOrder`/`cancelOrder` anywhere in the file, so it cannot move money**
regardless of what runs it or with what args. Answers three questions: do we
have WSE/TIX access, what (if anything) are we holding, and — once 4S Data
is bought — what looks worth buying.

- **Start:** `run mcp_stocks.js` — optional `x= y= w= h=`, same echo-row
  substitute for the missing position getter as every other panel here.
- **Cost:** 11.45GB (1.6GB baseline + `ns.ps` 0.2 + `ns.kill` 0.5,
  self-supersede + `stock.hasWseAccount`/`hasTixApiAccess`/`has4SDataTixApi`
  0.05 each + `stock.getSymbols`/`getPrice`/`getPosition` 2.0 each +
  `stock.getForecast`/`getVolatility` 2.5 each). Not in `startup.js`'s
  `SCRIPTS` list — it's an opt-in panel, not part of
  the always-on suite.
- Without 4S Data **TIX API access specifically** — a separate purchase from
  the UI-only 4S Market Data, `purchase4SMarketDataTixApi` vs
  `purchase4SMarketData` in the game's own function list — `getForecast`/
  `getVolatility` have no real signal, so the panel skips a ~30-row
  undifferentiated symbol dump in favor of one `watchlist locked (buy 4S)`
  line. Buying the TIX API variant needs no script change — the watchlist
  (top 10 symbols by `|forecast - 0.5|`, i.e. strongest directional signal)
  activates on the next poll.
- **First live run (2026-08-09) threw a runtime error**: the original code
  gated the watchlist on `has4SData()` (general 4S UI access), but
  `getForecast`/`getVolatility` actually check `has4SDataTixApi` internally
  (confirmed in source: `if(!r.ai.has4SDataTixApi)throw ...`) — two
  genuinely different flags. Since a runtime error inside `buildLines`
  discards the whole line array via the outer `catch`, the crash also hid
  an already-open position, not just the watchlist. Fixed by gating on
  `has4SDataTixApi()` instead; the error-display path was also widened from
  a single 34-char slice to up to 6 wrapped lines, so a future misdiagnosis
  like this one doesn't require re-deriving the cause from source again.
- **Confirmed against source, not assumed:** the augmentation-install reset
  wipes stock *positions* but not `hasWseAccount`/`hasTixApiAccess` — those
  clear only on a BitNode-prestige reset, a different and much rarer path.
  So this panel can legitimately show live TIX access with 0 positions
  immediately after an install, which is exactly what it showed on
  2026-08-09's install.

```
+----------------------------------+
|wse/tix                   yes/yes|
|4S tix                     locked|
|positions                       0|
|long value                     0 |
|short value                    0 |
|(no positions)                   |
|watchlist          locked (buy 4S)|
|x=1050                      y=640|
+----------------------------------+
```

### `stock_engine.js` (with `stock_engine_logic.js`)

The market earner for BN11 (hacking money x0.01) and BN8 (2026-11-22). Off unless the profile's `stock_config.json`
says `enabled` (bn11 only so far); decides without trading unless `trade`.
- **Each market update:** buy WSE, TIX API and 4S TIX API once cash is 3x their cost; sell longs whose 4S forecast fell
  below 0.5; buy forecasts of 0.575+ by expected return (volatility x (forecast - 0.5)) up to maxShares, keeping
  `investFraction` of net worth invested. Long only.
- **Installs:** an install resets the market (every share lost). The engine sells everything when the advisor's
  verdict is `install` or `stock_liquidate.txt` is newer than the last install; `aug_install.js --install` refuses
  before buying while `stock_engine_status.json` shows shares and writes that request; auto install retries after
  its 10-min hold. The advisor counts fresh holdings as cash (`spendableShares`).
- **Writes:** `stock_engine_status.json` (holdings, holdingsValue, netWorth, mode, realized).
- **Evidence:** docs/evidence/stock-engine-2026-11-22 (copy from $1t: +47% in 29 min; install guard refused and the
  engine sold everything within one update).

### `mcp_stock_trader.js`

**Current state: live since 2026-08-18.** The approved instance runs as
`mcp_stock_trader.js trade=1`; its source and required logic module are in
the Remote API daemon's watched set so reconnects preserve that deployment.

Conservative long-only trader implementing a portfolio-wide adaptive 1%–10%
allocation cap and a 10% net-profit exit target. It requires WSE, TIX API, and 4S Market Data TIX
API; without 4S, forecast-based entries are not available and commission plus
spread make guessing a poor starting metric. It is dry-run by default and
cannot place orders unless started with `trade=1`.

- **Optional:** `interval=<ms>` (default 4000); the current output is the
  script log.
- Buys only when `getForecast(symbol) > 0.5`, and keeps the *combined*
  liquidation value of all positions within its cap of total portfolio equity.
  The cap starts at 10%, falls by one percentage point after each realized
  loss, rises by one after each realized gain, and is clamped to 1%–10%.
- Records actual entry cost in `mcp_stock_trader_state.json` (including
  commission) so profit is not recalculated at the current purchase price.
  Legacy positions fall back to average share price plus one commission.
- Takes profit above 10% net; a losing position is sold only after its
  forecast reverses to 0.5 or below, which is the realized-loss path that
  reduces the cap. It never shorts.
- **Incident evidence:** Ken's supplied process list showed a `trade=1`
  instance before restart. That proves the boundary was crossed, not that an
  order executed or the trader caused the game failure.

### `mcp_formulas_shadow.js`

**Current state: live-validated, shadow-only.** Run 5713 (2026-08-16)
confirmed the tracked-checkout version of this script opens its evidence
tail, samples once, and writes a retrievable `ready:true` snapshot — see
`docs/evidence/`. A further, tested-but-unmerged step exists in an isolated
worktree: a conservative switch-veto that uses this same formulas-based
minimum-security score to veto (never choose) a scheduler target switch.
See `STATE.md` for its status and the next step to land it.

Read-only, opt-in formulas shadow monitor. Reads `mcp_status.json` for the
manager's current target, income, pool capacity, and invariant counters; then
calculates a minimum-security target ranking with Formulas.exe. The tracked
version here never changes target selection, worker allocation, or
configuration — the veto variant in `STATE.md` still never *selects* a
target, only vetoes an already-chosen switch, and is off by default.

- **Interface:** `run mcp_formulas_shadow.js [intervalMs] [samples]` (default 120
  seconds; minimum 60 seconds). Set `samples` to a positive count for a
  bounded run; omit it for continuous monitoring.
- **Stop:** `kill mcp_formulas_shadow.js`.
- **Output:** cumulative JSON-lines snapshots in
  `mcp_formulas_shadow.txt`; each poll appends one complete snapshot and also
  prints that exact snapshot to the script log. Until explicit tail opening is
  implemented, there is no automatically visible tail panel. The file preserves the
  evidence from a bounded run, rather than leaving only its final poll. For
  continuous monitoring, stop and clear/archive the file deliberately if its
  size becomes material.
- **Failure mode:** missing/stale manager status or a formulas exception is
  recorded as a failed snapshot and shown in the tail; no production action is
  taken. Requires Formulas.exe.
- **Status:** audit/shadow tooling only; not part of `startup.js` and not
  integrated into `mcp.js`.

### `ipvgo_hud.js`

Terse status panel for `ipvgo_player.js`, same shape as `mcp_hud.js` — reads
`ipvgo_status.json` rather than measuring anything itself. Stacks below
`mcp_stocks.js` at `y=850`.

Built 2026-08-12 after Ken asked for the dashboard artifact to refresh on a
schedule, which turned out to be the wrong tool for the job: the dashboard
is redeployed by Claude from outside the game, but the live IPvGO numbers
only exist locally (pulled by the daemon into `ipvgo_status.json`,
gitignored, never reaches GitHub) — no cloud-scheduled routine can reach
them, and even a local-bridge routine's 1-hour cron minimum doesn't read as
"regular interval" for a game playing several 7x7 games a minute. A panel
reading the same status file in-game has no refresh problem at all — it's
live for as long as it's open.

```
+----------------------------+
|OK                Netburners|   verdict + opponent
|algo             mcts-ucb1-v1|
|win 86%                  n=7|   recentWinRate / recentGamesCount
|record                    6/7|
|streak 5                best 7|
|last              WIN 26-18.5|
|move ms              341/674|
|bonus                    37%|
|vs opp                219-268|   opponent's lifetime record vs. us
|age 12s                     |
|x=1050                   y=850|
+----------------------------+
```

### `get_stats.js`

The wide view: one line per rooted money server and every purchased worker,
with money, security, RAM and what it is currently running. This makes MCP's
cloud-worker activity visible even though purchased servers have no money.
Available/maximum money use compact decimal units with one decimal place (`K`, `M`, `G`, `T`, `P`), such as `24.8G`; seven-character columns expand rather than truncate larger values.
Auto-sizes its tail window to the text using real font metrics from
`ns.ui.getStyles()`, and parks itself beside the sidebar by default.

- **Start:** `run get_stats.js`, or `run get_stats.js <server> [<server>…]`
  to restrict it — `x=`/`y=`/`w=`/`h=` also accepted, mixed in with server
  names in any order. They're filtered out by pattern (`/^[xywh]=[\d.]+$/`)
  before the remaining args are read as hostnames, so a real server named
  e.g. `xylophone` is never mistaken for a stray `x=` — verified before
  shipping, not just assumed safe.
- **Reads:** the live game. This one *does* measure independently.
- Carries the same `x=`/`y=` echo row as `mcp_hud.js`; the panel now remembers
  its last location across runs and still accepts explicit position args.

### `lsf.js`

`ls` with real glob filters (`*`, `?`), added 2026-08-14 because the
built-in terminal `ls -g/--grep` only does plain substring matching
(confirmed against the game's own source, `Terminal/commands/ls.tsx`:
`parsedPath.includes(filter)`) — `ls *.msg` matches nothing there, since
`*` isn't special to it at all. `lsf.js` translates the pattern to an
anchored regex (`*` → `.*`, `?` → `.`, every other regex-special character
escaped) and filters `ns.ls(host)` client-side. Gained an optional `-l`
long-format on 2026-09-04, prompted by the file count at repo root simply
getting too large to browse with plain `ls`, and a `-d` newest-first sort
the same day (originally `-t` — see below for why that broke). Netscript
has no hook to override or add real terminal commands, so `lsf.js` can't
literally replace `ls`; `alias ls="run lsf.js"` in the terminal is the
closest thing to that.

- **Start:** `run lsf.js [pattern] [-l] [-d] [host]` — e.g. `run lsf.js
  *.msg`, `run lsf.js *.cct -l n00dles`. `pattern` defaults to `*`
  (everything) and `host` defaults to the server the script runs on;
  `-l`/`--long` and `-d`/`--date` may appear anywhere among the args.
  `run lsf.js *` lists everything, same as plain `ls`.
- **`-d` output:** sorts newest-modified-first instead of the default
  alphabetical order, using the same `ns.getFileMetadata(file).mtime` as
  `-l`'s `modified` column — so the same two limits apply: **local host
  only**, and only `.txt`/`.json`/`.css`/`.js`/`.jsx`/`.ts`/`.tsx` have a
  real mtime. `-d` on a remote host prints a note and falls back to
  alphabetical; a file with no mtime available sorts to the end rather than
  being dropped.
- **Why `-d` and not `-t`:** shipped as `-t`/`--time` first, but Ken hit it
  live — `run lsf.js -t *.js` failed with "Invalid number of threads
  specified," because Bitburner's own `run` command reserves `-t` for
  thread count (`run script.js -t <threads>`) and intercepts it before the
  script ever sees `ns.args`. Not a bug in this file; renamed to `-d`/
  `--date`, which isn't a reserved `run` flag. `run`'s other known reserved
  flag is `--tail`.
- **`-l` output:** a `[category] size modified` prefix ahead of each
  filename — `[script]` with `ns.getScriptRam`'s RAM-per-thread for `.js`/
  `.script`/`.ns` (works cross-host); `[text]` with a character count from
  `ns.read().length` for everything else, **but only when listing the host
  the script is actually running on** — `ns.read` has no remote-host
  parameter (this repo's own 2026-08-12 finding, see `claude-todo.md`), so a
  remote host's text files show `n/a (remote)` instead of silently
  misreading or crashing; `[contract]`/`[program]` always show `n/a` (a
  contract's real detail costs RAM per-contract to read — see
  `cct_inventory.js` — and isn't worth paying here). `modified` uses
  `ns.getFileMetadata(file).mtime` (0GB, real function, confirmed in the
  local `NetscriptDefinitions.d.ts`) for `.txt`/`.json`/`.css`/`.js`/`.jsx`/
  `.ts`/`.tsx` on the local host only — same no-remote-host constraint as
  `ns.read` — everything else shows `-`. Every per-file game call is
  try/catch-guarded to `n/a`/`-` rather than aborting the listing.
- **No hyperlinks.** An earlier version claimed clickable connect-links via
  `ns.ui.createConnectLink` — that function doesn't exist anywhere in this
  game's Netscript API (confirmed by grepping the local
  `NetscriptDefinitions.d.ts`'s full `UserInterface` interface: no
  link-creation method of any kind), so the feature silently no-op'd to
  plain text every time and nobody noticed until Ken asked for it directly.
  Removed rather than reshipped broken. Matches this repo's own independent
  2026-08-14 finding: the built-in `ls`'s clickable filenames are privileged
  `Terminal.printRaw` + React + internal router code with no public `ns`
  equivalent. (`ns.tprintRaw` does accept an arbitrary `ReactNode`, and
  `React`/`ReactDOM` are exposed as script globals, so a hand-built
  clickable element is theoretically constructible — but there's no
  confirmed way for its `onClick` to actually do anything useful after this
  one-shot script has already exited, so not attempted.)
- **Reads:** the live game (`ns.ls`, `ns.getScriptRam`, and — local host
  only — `ns.read`, `ns.getFileMetadata`), nothing on disk.

### `sync_from_github.js`

The browser save's answer to what the Remote API does for Steam, built
2026-09-04. The browser can't use the Remote API at all — Chrome's Private
Network Access policy silently blocks a public origin from opening a
WebSocket to `localhost` (root-caused 2026-09-03, see `docs/kensTodo.md`,
confirmed unfixable from our side) — so clipboard-paste into the Script
Editor, file by file, was the only way to get code into a browser save.
`ns.wget(url, target)` is a real, 0GB Netscript function (confirmed in the
local `NetscriptDefinitions.d.ts`, whose own doc example fetches from
`raw.githubusercontent.com`) whose fetch target is a normal public HTTPS
host, not `localhost` — not subject to the same PNA block. The repo
(`github.com/waunder/BitBurner`) was made public 2026-09-04 specifically to
unblock this: `raw.githubusercontent.com` won't serve a private repo without
an auth token, and `ns.wget` has no way to send one.

- **Start:** `run sync_from_github.js [pattern]` — no pattern pulls every
  file `sync_manifest.json` lists; a glob pattern (same `*`/`?` syntax as
  `lsf.js`, matched against the game path) pulls only manifest entries matching it, e.g.
  `run sync_from_github.js dnet_*`.
- **Mechanism:** fetches `sync_manifest.json` fresh from GitHub every run
  (never expects a local copy — the browser save has no other way to get
  one), then `ns.wget`s each listed file from
  `raw.githubusercontent.com/waunder/BitBurner/main/<file>`. This script and
  `startup_browser.js` (below) are the *only* two files that ever need
  pasting into the Script Editor by hand — everything after that, including
  their own future updates, comes through the wget path. Deliberately
  self-contained (no shared `sync_lib.js`-style import) for exactly that
  reason: an `import` resolves before a script's body ever runs, so a script
  pasted in fresh could never wget a missing dependency into existence
  before failing to load. `startup_browser.js` carries its own duplicate
  copy of this same pull loop rather than importing this file.
- **Shared manifest, not a second file list:** `sync_manifest.json` (repo
  root, **generated** by `tools/profile.py build <profile>` from `core/manifest.json` and
  `profiles/<name>/profile.json`, tracked; its value is a map `{game path: repo path}`, and this
  script fetches the repo path and writes the game path) is the single source of truth for "every file that
  loads into the game," consumed by both this script and
  `tools/bb_remote.py`'s `WATCHED_FILES` (which now loads it via `json.load`
  instead of hardcoding its own copy — fixed 2026-09-04 specifically to
  avoid the kind of two-copies-drift this project has already been burned
  by once, `dnet_crawl.js`'s duplicated `MAX_ACTIVE_MANAGERS`, see
  `docs/claude-todo.md`'s 2026-08-30 entries).
- **Output:** `sync_from_github_status.json` — one record per run: counts,
  which files (if any) failed, pattern used if any.
- **Confirmed live 2026-09-04.** First run: `fetching manifest ...` →
  `pulling 80 file(s) from waunder/BitBurner@main ...` → `done — 80/80
  pulled`. No rate-limiting encountered, no failures. Reports a clear
  per-file pass/fail tally regardless and never aborts the whole run over
  one failed file, but that path hasn't actually been exercised yet.

### `startup_browser.js`

The browser save's one-command boot, built 2026-09-04: sync from GitHub
(this script's own duplicated copy of `sync_from_github.js`'s pull loop —
see that section above for why it's a duplicate, not an import), then bring
up the same suite `startup.js` starts on Steam, including `dnet_root.js`.
One thing to remember instead of two: `run sync_from_github.js` followed by
`run startup.js`.

- **Start:** `run startup_browser.js`, no arguments.
- **Sync is best-effort, not blocking:** a failed GitHub fetch is logged
  loudly (`sync FAILED (<reason>) — continuing with whatever's already on
  disk`) but does not stop the rest of boot — a stale-but-working suite
  beats none at all.
- **Launch sequence:** identical to `startup.js` below — close every tail
  window before `ns.killall`, then launch `mcp_supervisor.js`,
  `hacking/crawler.js`, `player_activity_controller.js`, `mcp.js`,
  `dnet_root.js`, `maintenance_steward.js`, `hud_consolidated.js`,
  `mcp_xp.js` in that order, skipping anything `ns.scriptRunning` already
  shows as up.
- **`dnet_root.js` needs no special "is darknet available yet" check
  here** — it already fails cleanly on its own (`ns.tprint` + `return` on a
  failed `authenticate()`/`connectToSession()` call to `darkweb`, confirmed
  in its own source) if darkweb isn't reachable yet, so it's launched the
  same as every other script in the list.
- **Bootstrap:** this file and `sync_from_github.js` are the two files that
  ever need pasting into the Script Editor by hand for a fresh browser save
  — everything else, including future updates to these two, arrives via the
  sync step. See `docs/kensTodo.md` for the one-time paste steps.
- **Confirmed live end-to-end 2026-09-04.** First run: `synced 81/81
  file(s)` → `killed everything else on home` → all 8 suite scripts started,
  0 failed, `dnet_root.js` included — `mcp.js` then immediately picked a
  target and started running.

### `cct_audit.js`

BigInt contract data (Square Root) is stored and fingerprinted as a decimal string (2026-11-22).

Read-only coding-contract inventory. It breadth-first scans rooted servers,
records each `.cct` file's type, input, description, and remaining attempts
in `cct_inventory.json`, and **never** calls `ns.codingcontract.attempt()`.

- **Start:** `run cct_audit.js` on `home`, or use the remote restart request
  flag `--cct-audit` to run it after MCP relaunch.
- **Output:** `cct_inventory.json`, pulled automatically by the Remote API.
- **Purpose:** establish the actual contract mix and test solver inputs before
  any code is allowed to submit an answer.

### `cct_dry_run.js` and `cct_submit.js`

`cct_dry_run.js` computes answers from the latest audit and never submits.
`cct_submit.js` is the sole live-submit path: it accepts one explicit host and
file, re-reads the type and input, and compares their FNV-1a fingerprint with
the audit snapshot before it can call `ns.codingcontract.attempt()`. It also
requires a minimum remaining-attempt count (10 by default). It never scans,
selects, or batches contracts.

When home cannot fit its 23.6GB RAM cost, `restart_mcp.js` briefly reclaims a
cloud worker, or (after an augmentation reset removes cloud servers) a rooted
ordinary host containing only MCP action loops. It never kills an unrelated
process; MCP refills any preempted action RAM on its next tick. This remains
one explicit submission, not a distributed batch.

- **Start:** `run cct_dry_run.js`; guarded submission uses
  `run restart_mcp.js --cct-submit=host|file [--cct-min-tries=10]`.
- **Output:** `cct_dry_run.json` and `cct_submit_status.json`, both pulled by
  the Remote API. The latter holds the exact answer, guard inputs, and reward
  or rejection result for the one requested contract.

### `cct_hud.js`

The ledger goes out to the submit worker with the script (`contractSubmitFiles`, 2026-11-22). Before that each
worker appended to its own copy, which then replaced home's, so older totals in it are not a full history.

Low-refresh, read-only reward ledger panel for completed Coding Contracts.
`cct_submit.js` appends one bounded (latest 100) outcome record after every
attempt; the ledger starts with the verified 12-contract aggregate that
predated it, explicitly excluding the unconfirmed CSEC result. The HUD reads
only that ledger and the latest submit status every 30 seconds—no scans,
submissions, or steady-state writes.

- **Start:** `run cct_hud.js` (optional `x= y= w= h=`), or add `--cct-hud` to
  a `restart_mcp.js` request.
- **Output:** `cct_reward_ledger.json`, automatically pulled by the Remote
  API; the panel shows accepted count, cash, faction-reputation totals, last
  outcome, and whether a failed guard has paused the sequence. After an
  augmentation reset it separates this reset's rewards from the retained
  prior-run/lifetime record using reset state, so historical rewards are never
  presented as current cash or faction reputation.

### `ops_hud.js`

The compact daily operations panel (42 columns, refreshed every 15 seconds).
Pure view logic is in `ops_hud_logic.js` (`ops_hud_logic.test.js`). It reads
status files only: it scans nothing, controls no script, and writes nothing
but `ops_hud_version.txt`. Cash, income streams, RAM yield and augmentation
cost stay in `money.js`; `hud_consolidated.js` is separate.

- **Start:** `run ops_hud.js` (optional `x= y= w= h=`), or add `--ops-hud` to
  a `restart_mcp.js` request. Position is kept by `tail_geometry.js`; a new
  copy closes the old tail before killing it. Times use a fixed UTC-7 offset.
- **Inputs:** `mcp_status.json`, `readStacks` (`stack_status_*.json`),
  `stack_manager_status.json`, `capital_status.json`,
  `player_activity_status.json` (decision, gate, augmentation),
  `aug_install_status.json`, `dnet_deployer_home.json`,
  `dnet_manager_registry.json`, `dnet_scout_status.json`,
  `dnet_lab_status.json`, `automation_review.json`.
- **AUTOMATION:** one row each for MCP, stack manager (live/total stacks, up to
  three stacks with $/s and resets), capital manager (last action), darknet
  heartbeat and managers, scout and lab walker. Each shows its age; a file older
  than its limit (MCP 120s, stacks 120s, stack manager 180s, capital 60s,
  darknet 30s) reads `STALE` and a missing one `MISSING`, in yellow, and is
  listed under ATTENTION. Hacking and charisma show a trailing `?` when the MCP
  record is stale.
- **PLAYER:** the activity controller's decision, its reason, its age, and the
  next Hack gate it found (the panel no longer scans for one).
- **GOAL:** the next Red Pill lab (Normal 300, Cruel 600, Merciless 1,500,
  Uber 2,500, Eternal 3,000 charisma), labs solved out of 5, and what blocks it:
  charisma short by N, or the lab walker state. Labs solved come from the
  `dnet_lab_status.json` record (kept across installs), never below the queued
  lab rewards; with neither it shows `?`. It also shows Red Pill charisma
  (3,000), whether the install is `HELD` (a reward is queued and charisma is
  short of the next lab), queued count and time since the last install.
- **ATTENTION:** up to four items, alerts first (failed capital purchase or stack
  start, stack resets, MCP invariants, lab stuck/failing, API unavailable, failed
  install buys, `automation_review.json` alerts), then stale files.
  Header health is `OK`, `CHECK` (stale only) or `ATTENTION`.
- **Dropped:** gang and capital-phase text, contract ledger/discovery/queue,
  cloud RAM (see `money.js`), the generic guidance text and its network walk.
  `progression_guidance_logic.js` is no longer used by the panel.
- **Version:** `OPS_HUD_VERSION` in `ops_hud.js` is compared by
  `mcp_launch.js` with its own constant; until that constant is updated the
  launcher restarts the panel on each launch (tail position is kept).

### `metrics_logger.js`

Resident time series for measured rates (added 2026-11-05). Every 5 minutes, on
the wall-clock boundary, appends one JSON line to `metrics_log.txt`: `ts`,
`resetAt` (`getResetInfo().lastAugReset`), `money`, `income` (`getMoneySources().sinceInstall`
hacking/servers/augmentations/darknet/codingcontract/total, and since 2026-11-10 the spending categories sleeves/gang_expenses/other/class/hospitalization plus gang/work/crime/stock/hacknet/hacknet_expenses), `homeRam` (home size, to tell home upgrades from cloud in `servers`), `skills`, `exp`
(hacking and combat), `karma`, `city`, `sharePower`, `work` and `reason` (from
`player_activity_status.json`), `factionRep`, `favor`, `installedCount`,
`queuedCount`, `verdict`, `batchValue` and `batchAverage` (the advisor's, from `augmentation_readiness.json`), `mcpRate` and
`mcpAvgRate` (from `mcp_status.json`), and `ramMax`/`ramUsed` over home plus cloud.

- **Stale sources:** a status file older than 10 minutes (or missing) leaves its
  fields null and appears in `stale` as `{source: ageSeconds}`; values are never copied forward.
- **Bounded:** after each append, rewrites the file to the last 1500 lines (about
  5 days) once it passes 1600. About 1.4KB a line, so up to about 2MB inside the save.
- **Lifecycle:** started by `startup.js` and kept alive by `capital_manager.js`
  (`MANAGERS`). A new copy kills any older one. Opens no tail window.
- **Logic:** `metrics_logic.js` (`buildSample`, `trimLog`, `msToNextTick`), tests beside it.
- **Local side:** `tools/bb_remote.py` pulls it to `runtime/metrics_log.txt` (slow pull set,
  after a daemon restart); until then `tools/metrics.py pull` fetches it with `ctl-get`.
  `metrics.py summary [--window MIN]` prints latest values and least-squares rates this cycle
  (with darknet $/h, flagged `NO DARKNET INCOME` after 30+ minutes at $0);
  `cycles` one row per install (length, rebuild hours, rep earned, favor banked, installed delta);
  `rates --from ISO --to ISO [--before MIN]` an experiment window against the one before it;
  `trend [--windows 3] [--window 60]` (also the last line of `summary`) compares consecutive
  windows this cycle for cash/h, MCP rate, hacking exp/h, levels/h (context only), and rep/h of
  the work faction and the best faction: DECELERATING or ACCELERATING when the last two
  window-to-window changes both exceed 10%, SWITCH when the faction changed, n/a when short.
  `spend [--early-hours 1.5]` is the spending ledger (allocator baseline, `docs/allocator-design.md` R0):
  per cycle, money spent by game category (servers split home/cloud by `homeRam`, sleeves,
  gang_expenses, other = TOR/programs/donations, augmentations), early vs late, the largest late
  steps, B1 (late spend outside the batch over late earnings), B3 (advisor batch value per hour),
  and, from `runtime/spend_history.jsonl`, B2 (cash left after the batch at each install) and
  unattributed spending (counter minus the scripts' own purchase records; n/a where the archive
  does not cover the cycle, since those lists keep 50 entries and reset on restart). `pull` also
  fetches `aug_install_status.json`, `capital_status.json` and `sleeve_buyer_status.json` and
  appends new installs and purchases to that history.
  Times are Pacific. Experiments are logged in `docs/experiments.md`.

### `maintenance_steward.js` and `cct_watcher.js`

The persistent maintenance steward starts with `mcp_launch.js` and `startup.js`.
It observes game health every 30 seconds, starts the contract watcher if it is
absent, and writes a bounded status/history record. A stale MCP status must
persist for 60 seconds before it asks the existing supervisor for one normal
restart; further recovery requests are cooled down for 15 minutes. It never
trades, resets/installs, or starts/stops/expands Darknet.

As of 2026-10-19 it also imports `mcp_watchdog.js` and independently inspects
rooted/cloud worker processes every 30 seconds. Home and RAM used by unrelated
processes are excluded. With a fresh money/XP status, at least 32 GB usable
capacity, at least 16 GB spare, and less than 25% action utilization, three
minutes without changes in per-process XP/money, job membership, batch
completions, or target security/money triggers a progress alert. Run/objective/
mode/target changes and sampling gaps over 90 seconds reset the observation.
Player/course XP and lifetime average script rates do not conceal a stall.

Recovery revalidates current manager context and processes. No action jobs plus
a selected target permits the normal supervisor restart. XP `finite-draining`
may cancel jobs only when durable `mcp_events.txt` batch-start records prove
all remaining processes are security-only preparation (matching PID, host,
batch ID, action and zero hack/grow counts). Unknown jobs, harvest restoration,
no-target states, and other active work are alert-only. Missing/truncated batch
evidence therefore prevents cancellation. The shared 15-minute recovery cooldown
also applies after unsuccessful attempts. The monitor does not restart a
healthy, fully occupied long-running weaken just because its counter is flat.

`maintenance_status.json.progress` records observation inputs, grace start,
action/reason and repair result; bounded `maintenance_history.txt` records
health transitions and repair evidence. `automation_review.js` reads the fresh
maintenance assessment and exposes no-progress alerts through the existing HUD.
Inspection errors become alerts rather than disabling the steward. The ongoing
cost is one network/process inspection per 30 seconds within the existing
steward; its payoff is recovered otherwise-idle worker time. Live activation
and healthy/no-repair observations are recorded in the session report.


The cloud-first watcher runs a finite audit every ten minutes and then
processes **at most one** contract. After an accepted submission it immediately
re-audits so an already-known queue advances sequentially; it returns to the
ten-minute cadence when idle or paused. It selects a solver-supported item with
at least one try remaining, reuses `cct_submit.js`'s live fingerprint guard,
and copies the status and bounded reward ledger home. Unsupported items are
held rather than allowed to deadlock later eligible work; when no supported
item remains it pauses with the exact reason in `cct_queue_status.json`.
Rejection or a missing result pauses the queue and does not spend a second
attempt. Ken has explicitly approved fingerprint-matched one-attempt puzzles,
so they proceed under the same solver and live-data checks. This keeps
contract progress sequential and reviewable, not an uncontrolled batch.

When purchased workers do not exist after an augmentation reset, both audit
and submission use the same rooted-normal-host fallback. A host with any
non-MCP process is excluded; only MCP action loops may be briefly preempted.

**Install advisor refresh (`augmentation_readiness.js`, 35.35GB).** Every two
minutes the steward runs it on a remote worker chosen the same way. When no
remote host qualifies (2026-11-11, BN10 run 3 cycle 2: 32GB cloud servers full
of MCP batches, no 64GB server rooted; the advisor went 1.5h stale) it runs it
on home instead, killing monitors (`hud_consolidated.js`, `ops_hud.js`,
`tail_mcp.js`, `run_report.js`, `mcp_xp.js`, `get_target_stats.js`) only if home
lacks the room. `maintenance_status.json` `augmentation.source` is then `home`
(carried between refreshes), and `capital_manager.js` holds that RAM free on
home so it does not relaunch monitors into it. The hold lapses once a remote
host takes the job again. Failure modes: `augmentation.error` ends in
`home lacks <n>GB` when even the monitors' RAM is not enough.

**Solver coverage: 29 of Bitburner's 30 documented contract types
(`NetscriptDefinitions.d.ts`'s `CodingContractName` enum), as of 2026-09-05**
— all in `cct_logic.js`'s `SOLVERS` map, pure functions with no `ns` calls,
`node --test cct_logic.test.js` covers every one. Originally 16 types
(`Find Largest Prime Factor`, `Merge Overlapping Intervals`,
`Generate IP Addresses`, `Encryption I: Caesar Cipher`,
`Unique Paths in a Grid I`, `Subarray with Maximum Sum`,
`Total Ways to Sum`/`II` — the latter as standard unbounded coin-change
combinations, denomination order doesn't create extra ways —
`Algorithmic Stock Trader I`/`II`, `Array Jumping Game`/`II`,
`Compression I: RLE Compression` — literal character runs in chunks of at
most nine — `Spiralize Matrix`, `Encryption II: Vigenère Cipher`, and
`Total Number of Primes`, inclusive prime-range counting). 2026-09-05 added
13 more: `Algorithmic Stock Trader III`/`IV` (2/k-transaction DP),
`Minimum Path Sum in a Triangle`, `Unique Paths in a Grid II` (obstacle DP),
`Shortest Path in a Grid` (BFS, D/U/L/R move string), `Sanitize Parentheses
in Expression` and `Find All Valid Math Expressions` (both classic
backtracking/BFS puzzle types, the latter BigInt-safe for large operands),
`HammingCodes: Integer to Encoded Binary`/`Encoded Binary to Integer`
(extended Hamming code with an overall parity bit — hand-verified this
session, see `cct_logic.js`'s own header comment), `Proper 2-Coloring of a
Graph` (bipartite BFS), `Compression II: LZ Decompression` and
`Compression III: LZ Compression` (a from-scratch LZ scheme matching
Bitburner's own chunk format — decompression by direct simulation,
compression via an optimal dynamic-programming search over chunk
length/distance, tested by round-tripping every compressed output back
through the decompressor). **Largest Rectangle in a Matrix** is implemented
(added 2026-11-01 from the game's own checker, which accepts any obstacle-free
rectangle of maximum area, so ties do not matter). **Square Root** is implemented (BigInt Newton's-method integer
sqrt, rounded to nearest) but flagged lower-confidence than the rest — its
`NetscriptDefinitions.d.ts` tuple entry is malformed compared to every other
type (three elements instead of the usual `[data, answer]` pair), so the
exact data/answer shape is inferred rather than read cleanly off a type
signature; worth a live dry-run check the first time one actually appears
before trusting it in the automatic watcher pathway.

- **Start:** automatic with MCP; `run maintenance_steward.js` after a full
  manual recovery is also sufficient.
- **Output:** `maintenance_status.json`, bounded `maintenance_history.txt`,
  `cct_watch_status.json`, `cct_queue_status.json`, the inventory, submit
  status, and reward ledger — all pulled by the Remote API.

### `purchase_worker_server.js`

For the capped reputation allocation, `run purchase_worker_server.js 256`, then `run restart_mcp.js`: restarting lets sharing choose the newly available larger host; an existing healthy share worker is otherwise retained. The objective override survives restart. September 12 quote: $14.08m for 256GB, 62 share threads at 254.2GB on a one-core cloud server. Larger purchases do not increase reputation under the 256GB cap; surplus RAM can farm money/XP.

One-shot provisioner for a purchased 2^n-GB worker server. It performs no
manual script copying: MCP discovers the new rooted server and deploys its
workers on the next tick. Writes `purchased_worker_status.json` with the cost
and result; the remote restart path accepts `--buy-worker=<GB>`.

### `mcp_status.js`

`cloud_reputation_quote.js` is a one-shot read-only quote helper: `run cloud_reputation_quote.js`. Reads MCP status/player/current share-host cores and cloud cost/Formulas share-power APIs; writes `cloud_reputation_quote.json` and prints quotes for 128–4096GB plus an `uncapped4Tb` hypothetical projection. Requires Formulas.exe. It never purchases capacity. Projected power assumes a one-core cloud host; regular quotes apply the 256GB ceiling, while `uncapped4Tb` assumes that ceiling were raised.

Mirrors `mcp.js`'s tail output into its own window, so the orchestrator's
`ns.print` lines stay visible without hunting for its tail.

- **Start:** `run mcp_status.js [host] [lines]` (defaults `home`, 20)
- `tail_mcp.js` is a near-identical earlier version. Prefer `mcp_status.js`.

### `mcp_status_parser.py` / `mcp_status_parser.js`

Local, out-of-game; they live in `tools/`. Pretty-prints `runtime/mcp_status.json` including
per-host allocations, once that file has been pulled out of the game.
**Since the profile restructure, every pulled file lands in `runtime/<game path>`** (gitignored),
not at the repo root; the remarks below about "the matching local path" mean that folder.

**As of 2026-08-11, `tools/bb_remote.py`'s `daemon` mode now pulls this file
(and `mcp_status_log.txt`/`mcp_target_state.json`/`mcp_events.txt`)
automatically** — full pull on every game (re)connect plus an incremental
pull every 2s while connected, the same shape as the existing push loop
(`PULL_FILES`/`_pull`/`pull_poll_loop` in the script; `ctl-pull` forces an
immediate pass on demand). **Validated against `selftest`'s mock and a real
subprocess daemon's disconnected-state behavior only — not yet confirmed
against the real game actually writing a fresh `mcp_status.json` while
connected**, since the live daemon on port 12526 predates this code and
wasn't restarted to pick it up (see `CLAUDE.md`/this task's constraints on
not touching a live connection). Until that live confirmation happens,
getting a fresh copy onto disk **also** still works via either of the
older paths:

- the VS Code extension's **Download Files Matching Pattern…**, exactly
  `mcp_*.{json,txt}` (never bulk-download — see `CLAUDE.md` for why that
  overwrites local source and pushes the stale copy back), or
- a CDP read via `mcp_dump_request.txt` (see below) — no download needed.

See `docs/claude-todo.md`'s "game → disk direction" item for the exact
validated/not-validated line.

Largely superseded by reading the game directly over CDP, but it still works
and needs nothing running.

---

## Lifecycle

Bitburner does not hot-reload. A running script keeps executing the version it
started with, so every code change needs a kill and relaunch. These two close
that loop.

### `restart_mcp.js`

Kills `mcp.js` on home, waits for it to actually be gone, then always hands
off with `ns.spawn()` to the tiny `mcp_launch.js` helper using whatever args
it was given. This ends the temporary launcher before MCP's allocation is
evaluated, so a launcher-side RAM race cannot leave worker scripts running
without their controller. The helper starts requested HUDs only after MCP.

- **Start:** `run restart_mcp.js [target=<hostname>]`

It polls `ns.scriptRunning` against a 10s deadline rather than sleeping a fixed
interval. A killed script can still finish its in-flight tick, including
writing `mcp_status.json` and `mcp_target_state.json` — starting the
replacement on a timer races those writes, and the new instance can load target
state the old one is about to overwrite.

### `mcp_supervisor.js`

Watches two files for requests from outside the game. Both use token
comparison rather than deleting a flag, to keep RAM down: `ns.read` costs
0GB and returns `""` for a missing file, so neither needs `ns.fileExists`
(0.1GB) or `ns.rm` (1GB). Both seed from whatever is already on disk at
startup, so restarting the supervisor doesn't immediately re-trigger on a
stale token.

- **Start:** `run mcp_supervisor.js` — **this one still needs a human, once**
  (and again after any update to this script — Bitburner doesn't hot-reload,
  and the supervisor can't remote-restart itself; it self-supersedes on
  re-run so a second `run` cleanly replaces the first rather than stacking)
- **Cost:** 3.3GB — 1.6GB baseline + `ns.run` (1.0GB) + `ns.ps` (0.2GB) +
  `ns.kill` (0.5GB, for self-supersede). Every `ns.ui.*` call the dump
  feature uses is 0GB (checked against the game's own cost table, not
  assumed), so rendering itself added nothing to that figure.

**`mcp_restart.txt`** — runs `restart_mcp.js` when its contents change. First
line is a token, any further lines are passed to `mcp.js` as arguments (so
`target=n00dles` can be requested remotely).

**`mcp_dump_request.txt`** — renders a file's full contents into a tail
window titled `mcp_dump`, readable over CDP without a download. This exists
because the CDP connection can only read what's already rendered on
screen — the HUD deliberately shows a curated ~10-line summary, not full file
contents, and nothing outside the game can call `ns.read()` directly, since
that only works from inside a running script. Every deep-log finding this
session (the bucket-hysteresis thrashing, the invalid-extension write
failure) needed the actual file, which until this existed meant a manual
download every time.

- **Protocol:** line 1 a token/nonce (forces change-detection even when
  re-requesting the same file), line 2 the filename, optional line 3 a line
  count for non-JSON files
- `.json` files are pretty-printed whole (with a raw fallback if the content
  doesn't parse); everything else is tailed to the last N lines — default
  150, hard-capped at 500 regardless of what's requested, since
  `mcp_status_log.txt` has no size limit of its own and a request shouldn't
  be able to try rendering an unbounded file into the browser tab
- **Resolved, the hard way:** Bitburner's tail window only keeps in the DOM
  whatever fits its actual configured height — it is not a scrollable div
  with everything present underneath. A 100-line request originally rendered
  only ~45 lines over CDP (always the tail end); a 45-line request rendered
  completely. The window's height was being capped at 700px for assumed
  visual tidiness, silently dropping content CDP could read even though
  `ns.print` genuinely wrote all of it. Fixed by sizing the window tall
  enough to fit whatever was requested, uncapped, since nothing about this
  feature is optimizing for how the window looks.
- **Open, milder variant of the same bug (2026-08-09):** dumping
  `mcp_status.json` over CDP showed only the tail (`recentEvents`, the last
  field in the object) — the `config` block, inserted well before it, never
  appeared, even though the doc above says `.json` renders whole. The window
  resize itself isn't capped anymore, so this is likely the *screen's*
  height clipping DOM content the window is sized taller than, not a
  reintroduction of the 700px cap — unconfirmed. Didn't block anything this
  time (OBJECTIVE's new value was independently confirmed via the terminal's
  `config updated` log line and the HUD's `plan` row), so not chased further
  yet. Worth a real fix if a future dump genuinely needs a large JSON file's
  earlier fields and nothing else confirms them.

### `startup.js`

Brings up the whole suite from a clean slate in **one** command:
`run startup.js`. Closes every open tail window, kills everything else on
the host, then launches, in priority order, `mcp_supervisor.js`,
`hacking/crawler.js`, `mcp.js`, `maintenance_steward.js` (the MCP watchdog),
`mcp_xp.js`, `mcp_money.js` (added 2026-11-01 at Ken's request),
`hud_consolidated.js`, `player_activity_controller.js`, `xp_filler.js`,
`faction_join.js`, `gang_create.js` and, last, `dnet_root.js` (resident, and
the largest of the optional ones because of the darknet library, so on a small
home such as BN10's it cannot take RAM from the others). `dnet_root.js` and
`gang-controller.js` may exit at once (no Darkscape, no gang)
while briefly holding RAM, so any launch that fails is retried once after
3 seconds; a final failure reports the script's RAM need and free home RAM.
It then exits rather than staying resident. `dnet_root.js` exits quietly
when DarkscapeNavigator.exe is not owned (e.g. right after an augmentation
install) instead of raising a runtime-error modal. Outside BN15 the game opens
`ns.dnet` to any SF15 level or to the exe (`hasDarknetAccess()`), so BN10 with
SF15.1 works; the guard is only a conservative wait for the exe. `startup_browser.js` (above)
runs the same sequence for the browser save, plus a GitHub sync step first.

- **Start:** `run startup.js` — the one command besides the supervisor's own
  bootstrap that still needs a human hand
- **Small homes (BN10 audit, `docs/bn10-readiness-audit.md`):** on the 32GB home SF1 grants,
  startup (4.5GB) + supervisor (about 4.5GB) + crawler (about 3.1GB) leave about 20GB, less than
  `mcp.js`'s 23.6GB, so `capital_bootstrap.js` (5.6GB) gets its RAM and raises home RAM. A home of
  8GB cannot hold startup beside the bootstrap: run `run capital_bootstrap.js` by hand first.
  (Static call counts, not measured.)
- **32GB home, measured BN12 run 2:** startup (3.55GB), supervisor (3.65), crawler (7.1),
  `capital_bootstrap.js` (5.6) and `early_crime.js` (11.25) total 31.15GB, so those two come before
  `mcp.js` in the list and nothing else starts. Any growth over 0.85GB in these five drops the chooser.
  (2026-12-08: `early_crime.js` is 11.35GB with `ns.fileExists`, 31.25GB in all. It treats the sleeves as owned
  when the game has no `sleeve_controller.js` (bn8), so it exits once `player_activity_controller.js` runs.)
  At 64GB `capital_manager.js` starts `mcp.js` itself when the steward cannot fit beside it.
- **Cost:** 3.55GB while running (momentary) — 1.6GB baseline + `ns.ps`
  (0.2GB) + `ns.killall` (0.5GB) + `ns.run`
  (1.0GB) + `ns.getScriptRam`/`getServerMaxRam`/`getServerUsedRam` for the
  failure report; check with `mem startup.js`
- **Closes tail windows *before* killing, not after — order was a real bug.**
  `ns.kill`/`ns.killall` never close a script's tail window; it's orphaned,
  frozen on whatever it last rendered. `closeTail` needs a live PID from
  `ns.ps` to target, and `killall` erases that PID the instant it runs. Two
  actual `startup.js` runs each left a fresh ghost behind for `mcp_hud.js`
  and `get_stats.js` despite both scripts' own self-supersede logic already
  calling `closeTail` — their check runs from the *new* instance scanning
  `ns.ps` for a prior copy, and by the time it ran, `startup.js`'s own
  `killall` (which used to run first) had already erased that evidence. Now
  closes every window it can see, then kills.
- **Calls `ns.killall(host)`** — every other script on the host, including
  anything unrelated to the mcp suite, since "clean and fresh" was the
  explicit ask. Safe against killing itself: `safetyGuard` defaults to
  `true`, documented as "skips the script that calls this function" and
  confirmed against the actual implementation in the game's bundle (it
  compares the target PID to the caller's and excludes a match), not just
  the doc text.
- Still checks `ns.ps` for a running copy before each launch even though `killall`
  already cleared the host — cheap, and belt-and-suspenders against an edge
  case rather than the primary duplicate-prevention it was before `killall`
  got folded in. Matched on filename only, regardless of what it was started
  with; a live
  `mcp.js target=n00dles` still correctly reads as running.
- `mcp_supervisor.js` launches first deliberately: once it's up, restarts and
  file dumps are remote-triggerable, so everything after it in the list is in
  principle also recoverable without repeating this script.
- Reports per-script outcome (`started (pid N)` / `already running,
  skipping` / `FAILED — not enough RAM?`) plus a one-line summary count, so a
  partial failure from insufficient home RAM is visible rather than silent.

---

## Outside the game

### The CDP watcher

Not in this repo — it lives in the session scratchpad, because it is
session-scoped by nature.

Bitburner runs under Electron. Launched with `--remote-debugging-port=9222`,
its page is reachable over the Chrome DevTools Protocol, which means the DOM —
including the Overview panel and every open tail window — can be read from
outside. `appSaveFns` is also exposed on the page.

A small Node poller reads that every 60s and prints a line **only when the
health state changes**: a non-`OK` HUD verdict, no money and no XP gain for ten
minutes, or the game becoming unreachable. Attached to a monitor, each printed
line wakes Claude mid-session without anyone typing.

This is why the HUD's verdict word is the first thing on the first line: it is
the machine-readable handle. Anything that lands there becomes something that
can raise an alarm.

**Limits worth stating plainly.** It dies when the session ends — it is not a
daemon. Each event costs a turn, which is why the filter watches transitions
rather than ticks. And it observes; it does not act.

### The status dashboard

`docs/status-dashboard.html` (git-tracked source) is a published Artifact —
the standing "needs your call / in progress / done this session" page built
2026-08-09 after Ken flagged chat as too noisy to actually use. Claude
**redeploys it in place** whenever there's something new for Ken to see or
decide; it is not appended to over chat, and chat goes back to short pings
("dashboard has one thing for you") once it exists.

**Rows are removed only when Ken says he's reviewed them, not on Claude's
own schedule.** Found 2026-08-11: Claude had been auto-pruning "resolved"
rows on its own judgment of what's no longer decision-relevant; Ken wants
that decision to be his. Practical rule: a resolved/flagged/in-progress row
stays on the page until he names it (or says "clear resolved", "clear the
board", etc.) in chat, at which point the next redeploy drops it. Don't
silently age anything out.

**Two separate publishing surfaces exist, and they do not share state —
found the hard way 2026-08-11.** The original was published via claude.ai's
classic Artifact tool at
<https://claude.ai/code/artifact/a48a824c-7762-4b20-9e22-9f1827002e90>, last
redeployed 2026-08-10 13:40 from a session on that surface. **A session
running in Cowork mode cannot reach or update that URL at all** — Cowork has
its own separate artifact system (`mcp__cowork__create_artifact` /
`update_artifact`), which persists to the Cowork sidebar under its own ID,
not a public URL. Editing `docs/status-dashboard.html` alone updates neither
surface by itself; publishing requires calling that surface's own tool.
Ken spent a whole exchange looking at the stale claude.ai-hosted copy while
this session had already rebuilt the file, because nothing had redeployed
to the surface he was actually checking.

**Current state:** a Cowork artifact was created 2026-08-11, id
`bitburner-status-dashboard`, visible in the Cowork sidebar for this
workspace — no external URL. **Whichever surface a session is running on
(Cowork vs. claude.ai chat) is the one it must redeploy to** — check which
one Ken is actually looking at before assuming a file edit was enough.
If future sessions run outside Cowork again, the original claude.ai URL
above may still be the one in front of Ken; don't assume the Cowork
artifact replaced it for him, ask if unsure which he's checking.

### Historical context files

`docs/claude-todo.md` and archived `docs/kensTodo.md` are historical session
records only. They are not current task queues or instructions. Current
session state is in `STATE.md`, current implementation work in
`docs/Codex-todo.md`, and current manual actions (if any) in `docs/kensTodo.md`.
Revalidate any historical item before restoring it to an active list.

### `tools/bb_remote.py` — direct Remote API daemon (live)

The Steam game is the WebSocket client; the local daemon is the listener. The
current routine listener uses `127.0.0.1:12526`, with local control on
`127.0.0.1:12527`. Live end-to-end push/readback was confirmed on 2026-08-10;
the safer recovery, sync, and verification workflow is documented in
`docs/remote-api-keepalive.md`. That guide is current for commands and failure
handling. The migration report below records the original implementation and
historical findings; its prototype-era status statements are not current.

Local files are always UTF-8, and pulled files keep the game's LF, so sync does
not depend on the platform's default encoding. `selftest` skips the cwd-rename
regression on Windows, which refuses to rename a process's working directory.

`tools/daemon_supervisor.py` is the Windows keep-alive; `remote_api_monitor.py`
stays Mac-only. Every 30s it starts the daemon if the control port refuses, and
if the game is disconnected it clicks Options, Remote API, Connect over DevTools
on 127.0.0.1:9222, at most every 5 minutes, then restores focused work. It skips
that if `#terminal-input` holds text. **Writes:** `tools/daemon_supervisor.log`,
`tools/bb_remote_daemon.log`. **Failure modes:** a game not started with
`--remote-debugging-port=9222` is treated as not running. A daemon started from
a Terminal tab's supervisor died when that tab closed (seen 13:44), so run it
through the logon task from `tools/install_supervisor_task.ps1`.

**Outage watchdog** (`tools/outage_watchdog.py`, called by the supervisor every
pass while the game is connected; added 2026-11-19 after the 2026-11-18 21:00:55
outage, Ken's accidental click on the Active Scripts page's Kill All Scripts
button, which went unnoticed for 75 min). When the own `ts` of
`maintenance_status.json`, `player_activity_status.json` and `mcp_status.json`
in `runtime/` are all older than 10 minutes while the daemon's pulls are fresh,
it runs `home; run startup.js` through `tools/game_terminal.py`, at most once per
2 hours; a second outage inside that gap is logged as HOLD and left for a
person. **Pause it** with an empty `tools/watchdog.pause` before stopping scripts
on purpose for more than 10 minutes (World Daemon, entering a BitNode); delete
the file afterwards. **Writes:** `watchdog:` lines in `tools/daemon_supervisor.log`
(checks should grep them), `tools/watchdog_state.json` (last restart time).

**Auto install** (`tools/auto_install.py`, called by the supervisor right after the
watchdog; Ken's decision 2026-11-19: the advisor's verdict is the trigger). When
`advice.verdict` in `runtime/augmentation_readiness.json` has read `install` for
5 minutes in a row, it backs up the save (`save_export.py --out
pre-install-auto-<YYYYMMDD-HHMM>`) and runs `home; run aug_install.js --install`
through `game_terminal.py`. Success is a new `resetAt` within 10 minutes.
**Never installs:** while `tools/autoinstall.pause` exists; once The Red Pill is
installed (the next step is the finish; a bought, queued pill is installed like any batch since 2026-12-12,
reading `queued` in the readiness file); in a cycle under 1 hour old; when the
backup fails; for 2 hours after a failed install. While a fresh
`runtime/graft_status.json` has `ownsPlayer`, it waits without buying (2026-11-21); if
`aug_install.js` still refuses for a graft, it holds 10 minutes and retries. **Writes:**
`autoinstall:` lines in `tools/daemon_supervisor.log`, `tools/autoinstall_state.json`.

`tools/game_terminal.py "<command>"` runs one terminal command over DevTools (port `--port`, else
`$BB_CDP_PORT`, else 9222; since 2026-12-08, so a copy's auto install cannot reach the real game) and
prints the lines it wrote, e.g. `run restart_player.js`. It types the command
and dispatches Enter from page JavaScript (`Runtime.evaluate` only), leaves
focused work through "Do something else simultaneously" when the terminal is
hidden, refuses if `#terminal-input` holds text, and clicks Focus afterwards
unless `--stay`. `--port 9333` points it at a disposable browser game. **Never
send the DevTools `Input` domain to the Steam game**: on 2026-11-03 a keyUp with
`"text": null` failed parameter deserialization, and Electron 41.4.0 turned that
into a fatal browser-process crash (dump decoded with Electron's breakpad
symbols: `Input::DomainDispatcherImpl::dispatchKeyEvent` → `DeserializeField`
→ `node::Assert` → `V8FatalErrorCallback`). Edge answers the same message with
-32602 "Invalid parameters", so treat any malformed CDP message as a crash risk;
the tool's `cdp_message` refuses `None` values and any method but
`Runtime.evaluate`. **Failure modes:** a script that changes page (for example
`setFocus(true)`) returns no output lines, because the terminal leaves the page.

For routine work, use `tools/remote_api_monitor.sh` to inspect/recover the
local daemon, reconnect Steam through Options → Remote API if the game is
disconnected, and run `tools/force_sync.sh` after source changes. Verify
connection status, push counts, and the specific in-game file before claiming
deployment. Restart affected running Netscripts separately; they do not
hot-reload.

**2026-08-10: found and fixed a confirmed connect-then-drop bug, added
logging.** A first live attempt (port 12526) connected then dropped within
seconds with no clue why — `RemoteApiServer`'s connection lifecycle logged
*nothing* on connect/disconnect. Fixed: every connect, disconnect (with
close code/reason/duration), refused second connection, and sent/received/
dropped message now logs to stdout and appends to
`tools/bb_remote_events.log` (gitignored; `--log-file` to override, empty
string to disable). Full trail: `docs/remote-api-diagnosis-log.md`.

While adding that logging, reproduced the actual bug live: `cmd_serve`
read commands from `sys.stdin.readline()`, and on a non-interactive stdin
(no controlling TTY — exactly how a tool-driven launch invokes it),
`readline()` returns `''` immediately, which the old code treated as
`quit` and tore the just-accepted connection down within about a second —
confirmed with a real client against the pre-fix commit (`ping` failed at
t+1.02s with a clean `1000` close). Fixed: `serve` now only reads
interactive commands when stdin is a real TTY; otherwise it holds the
connection open and logs heartbeats instead. Also added a `watch`
subcommand (`python3 tools/bb_remote.py watch --port 12526 --duration
180`) — binds and logs every connect/disconnect for a bounded duration,
no stdin interaction at all, built specifically for an unattended/
tool-driven live test.

**2026-08-10, later: full round trip confirmed against the live game.** A
detached `watch`-style listener caught a real connection (`bitburner/3.0.1`
user agent, not a mock) and a combined script ran `pushFile` → `getFile` →
compare → `getFileNames` in one continuous session: the pushed content
came back byte-identical (`ROUND TRIP MATCH`) and the pushed filename
showed up in `getFileNames`'s listing. This is the bar this doc previously
called "not yet round-tripped" — it's now met, with no VS Code extension
involved at any point. Full trail: `docs/remote-api-diagnosis-log.md`.

One thing to check before building further on this connection: the
`getFileNames` response in that same round trip included entries like
`.venv/lib/python3.9/site-packages/.../entry_points.txt` and
`.claude/settings...` alongside real game scripts — the game's view of
`home`'s filesystem appears to include more of the local repo tree than
intended. Not investigated yet, just flagged.

#### The trigger-file replacement (built 2026-08-10, same session)

`mcp_restart.txt`/`mcp_dump_request.txt` were the only remote-trigger
channel into the game, and both had already failed once each on
2026-08-09 when the extension's sync silently dropped. `tools/bb_remote.py`
now has two layers that replace that dependency for these two specific
actions:

**One-shot commands** (`restart`, `dump`) — same connect/act/disconnect
pattern as `push`/`get`:

- `python3 tools/bb_remote.py restart [--target <hostname>]` — pushes a
  fresh `mcp_restart.txt` (millisecond-timestamp token, optional
  `target=<hostname>` line) via `pushFile`, then reads it back via
  `getFile` to confirm the write actually landed — synchronous and
  confirmable, unlike a local disk write that just hopes the extension
  eventually syncs it. `mcp_supervisor.js`'s poll loop is **unchanged**:
  it still just watches `mcp_restart.txt` for a content change and runs
  `restart_mcp.js`. Only the delivery path changed.
- `python3 tools/bb_remote.py dump <filename> [--lines N]` — fetches a
  file's content directly via `getFile` and prints it (pretty JSON, or
  raw/tailed text). This **bypasses `mcp_dump_request.txt`, the tail-window
  render, and CDP entirely** — that whole path existed only because CDP
  can't call `ns.read()` directly, and this doesn't go through CDP at all.
  `mcp_supervisor.js`'s dump-request handling is left in place as a
  fallback, not removed.

**Daemon + local control channel** (`daemon`, `ctl-status`, `ctl-restart`,
`ctl-dump`) — the recommended path for routine use, added after a design
review flagged that the one-shot commands above re-do the game handshake
on every single call, which is exactly the fragile step this migration
exists to get away from (both prior failures — the extension's dropped
sync, and `tools/bb_remote.py`'s own now-fixed connect-then-drop bug —
were connection-*stability* problems, not request-shape problems). A
one-shot process also exits immediately after, taking any diagnostic
evidence with it.

- `python3 tools/bb_remote.py daemon [--port 12526] [--control-port
  12527]` — a **persistent** process, started once (e.g. `nohup ... &
  disown`, confirmed via `ps -o ppid` reparenting to `launchd`/PID 1 so it
  survives past the session that started it), that holds the game-facing
  `RemoteApiServer` open for its entire lifetime and also serves a
  loopback-only local control socket. Every connect/disconnect still logs
  to `tools/bb_remote_events.log` for the whole time it runs, so a drop is
  visible in one continuous log instead of a fresh unknown per call.
- `python3 tools/bb_remote.py ctl-status|ctl-restart|ctl-dump
  [--control-port 12527]` — cheap local calls (one JSON line in, one JSON
  line out, over `127.0.0.1:<control-port>`) that ask the already-running
  daemon to act, using its already-open game connection. No game handshake
  on this path at all; if the daemon isn't running, these fail fast with a
  clear "could not reach daemon control port" error instead of a 60s
  timeout.

The daemon **cannot** force the game to reconnect after a drop — the
diagnosis log already established the game does not auto-reconnect
regardless of the "Reconnection delay" field, so a fresh drop still needs
one human Connect click regardless of transport. What it removes is the
need to **restart a process** on Claude's side for that reconnect to be
picked up: the daemon just keeps listening.

#### Routine script sync (added 2026-08-10 — the actual VS Code cutover)

Everything above only replaced the restart trigger and file dumps — routine
edits to `mcp.js`/`hacking/*`/`scripts/*`/etc. still reached the game
**only** via the VS Code extension's own file-sync watcher, confirmed by
directly re-reading `tools/bb_remote.py`'s code and its own docstring
("NOT meant to replace the VS Code extension's role for ongoing *source*
file sync ... that stays on the extension/port 12525 for now"). Ken
reconnecting the extension on port 12525 this same session dropped the
daemon's game-side connection on 12526 outright (`close_code=1005`, exact
timestamp match) — confirming directly, not just by protocol reading, that
**the game holds exactly one outbound Remote API connection regardless of
which port is configured**, so the two-port design (12525 for the
extension, 12526 for the daemon) was never actually coexisting; whichever
one the game's Options panel points at wins, full stop.

Fix: `daemon` now also pushes `WATCHED_FILES` — every file that actually
loads into the game (28 as of this writing: `mcp.js`, `mcp_logic.js`,
`mcp_config.json`, everything under `hacking/` and `scripts/`, the
`dnet_*.js` set, `mcp_hud.js`/`mcp_money.js`/`mcp_stocks.js`/
`mcp_status.js`/`mcp_supervisor.js`, `get_stats.js`, `restart_mcp.js`,
`startup.js`, `tail_mcp.js`, `econ_probe.js`, `purchaseServer-8GB.js` —
deliberately excludes generated game-output files, `mcp_logic.test.js`,
the two `mcp_status_parser.*` local tools, and editor-only files like the
`.d.ts`s):

- **Full resync on every game (re)connection** — `RemoteApiServer` gained
  an `on_connect` hook; `TriggerDaemon` registers one that pushes every
  watched file's current on-disk content, unconditionally, the instant the
  game connects (first connect or any reconnect after a drop). This is the
  actual fix for the flaw this whole migration exists to get away from —
  a drop can no longer leave the game silently running stale code, because
  reconnecting always re-pushes everything rather than only resuming
  incremental watching from that point forward.
- **Incremental push every 2s while connected** (`SYNC_POLL_S`, matches
  `mcp_supervisor.js`'s own poll interval) — only files whose content
  differs from what was last successfully pushed, so an idle daemon
  doesn't spam `pushFile`.
- New CLI: `ctl-push <remote> <local>` / `ctl-get <remote>` (the daemon's
  generic push/get control-channel handlers, already present, now exposed
  as commands — for a one-off file outside `WATCHED_FILES`) and
  `ctl-resync` (force an immediate full pass on demand — the same logic
  the connect hook runs automatically). `daemon --no-sync` disables all of
  this and falls back to exactly the restart/dump-only behavior from
  before this feature, for isolating a regression.

**Port decision: daemon stays on 12526; Options gets pointed there once and
left there — it does not take over 12525.** The alternative (daemon binds
12525, the extension's own long-standing port, so Options never needs to
change at all) was considered and rejected: port 12525 is held by the VS
Code extension's own background listener the whole time VS Code is open
with the extension active (confirmed via `lsof` — a `Code Helper` process
holds it), so taking that port over would require Ken to quit or disable
the extension first — a real manual step, and a less familiar one than a
field he's already changed several times today. Pointing Options at 12526
is exactly as durable: the game's Remote API host/port setting persists
across sessions, so this is genuinely one click, not a recurring one — the
same way it would be for 12525. The daemon can't be dropped back onto by
an unrelated "reconnect the extension" action either, since after this
change there is no reason to ever touch the extension again. See
`docs/kensTodo.md` for the exact click.

**Live status as of 2026-08-10, end of this session:** validated at three
levels short of a live-game round trip — (1) `selftest` (`python3
tools/bb_remote.py selftest`) now covers the new sync logic directly:
full resync pushes all present watched files under their leading-slash
remote name, correctly reports a missing file without raising, incremental
resync is a no-op when nothing changed and pushes only the one file that
did change, all passing against an in-process mock game client; (2) a real
`daemon` subprocess (scratch ports, not the live 12526) answered
`ctl-status`/`ctl-resync`/`ctl-push` correctly while disconnected —
`ctl-status` reported `sync_enabled: true`/`watched_files: 28`, a
disconnected `ctl-resync` reported all 28 as failed-not-crashed (each
`pushFile` correctly raised "Not connected to Bitburner" and was caught
per-file), `ctl-push` failed cleanly the same way; (3) that same run
confirmed **all 28 `WATCHED_FILES` paths resolve against the real repo
tree with zero "missing"** — the list is accurate as of this commit. A
fresh daemon (replacing the earlier restart/dump-only one, same port
12526) is running now, `nohup`'d and reparented to launchd (confirmed via
`ps -o ppid`), waiting for a connection. **Not yet confirmed against the
live game** — no live `pushFile`/`getFile` round trip has run against this
session's code; that needs the Connect click in `docs/kensTodo.md`.

#### Game -> disk pull (built 2026-08-11, closes the other half of the gap)

The routine sync above is disk → game only. `mcp_status.json`,
`mcp_status_log.txt`, `mcp_target_state.json`, and `mcp_events.txt`
(`PULL_FILES` in the script — deliberately the same four files
`WATCHED_FILES`'s own comment excludes, for the opposite reason: they flow
game-to-disk) previously had no automated way back onto local disk —
`get`/`dump`/`ctl-get`/`ctl-dump` already called the live `getFile` RPC the
push round trip proved works, but every one of them only printed or
returned the result, never wrote it anywhere. Fixed by mirroring the push
side's own design exactly, just in the opposite direction:

- **Full pull on every game (re)connection** — the same `on_connect` hook
  that runs a full push resync now also fetches every `PULL_FILES` entry
  via `getFile` and writes it to its matching local path, unconditionally.
  A `getFile` on a file the game hasn't created yet raises the same way a
  deleted file does; caught per-file and reported as `missing`, never
  raised — the exact "skipped-and-reported, not raising" contract the
  push side already has for a file missing on local disk.
- **Incremental pull every 2s (`PULL_POLL_S`) while connected** — only
  files whose fetched content differs from what was last written locally
  get rewritten.
- New CLI: `ctl-pull` forces an immediate full pull pass on demand (the
  pull-side analog of `ctl-resync`). `daemon --no-pull` disables this half
  independently of `--no-sync` — push and pull can be toggled separately.

**Validated so far:** `selftest` extended with direct coverage (full pull
writes correct content to the right local path; a missing remote file is
skipped-and-reported without raising; incremental pull no-ops when the
game side hasn't changed the content; incremental pull picks up and writes
only the one file that did change) — all pass against the in-process mock.
A real `daemon` subprocess (scratch ports 31526/31527, not the live
12526/12527) answered `ctl-status`/`ctl-pull` correctly while disconnected:
`ctl-status` reported `pull_enabled: true`/`pull_files: 4`, and a
disconnected `ctl-pull` reported all four files as `missing` (each
`getFile` correctly raised "Not connected to Bitburner", caught per-file,
no crash) — the pull-side equivalent of the push-side disconnected check
above.

**Not yet validated against the live game** — no live `getFile` call
writing a real `mcp_status.json` (etc.) to disk has run against this code
yet. The daemon that's actually connected to the game right now on port
12526 was started before this pull code existed, so it doesn't have it;
this needs that process restarted with the current code and then the next
natural reconnect (or a fresh Connect click), not a new action from Ken
specifically — see `docs/claude-todo.md` for the exact status and what
still needs watching.

**2026-08-11: found and fixed a silent, hours-long sync outage caused by
this repo's own move.** Moving `~/Documents/BitBurner` → `/Users/Shared/BitBurner`
this session (see `docs/kensTodo.md`) did not disrupt the live WebSocket
connection — the OS keeps a running process's cwd valid across a rename,
confirmed via `lsof -a -p <pid> -d cwd` before and after. What it did break:
`REPO_ROOT = Path(__file__).resolve().parent.parent`, computed **once at
import time** and stored as a frozen absolute path. That value still
pointed at the old, now-nonexistent location, so every watched-file read
(`_read_watched`) started raising `FileNotFoundError` — caught, and logged
once per file via `_missing_warned`'s rate limiting, to a gitignored log
file nobody was tailing. Auto-sync (both directions) was fully broken for
roughly two hours before this was noticed, purely by accident, while
pushing an unrelated `mcp_config.json` change via `ctl-push` (which bypasses
the daemon's cached root entirely, since it's a fresh CLI subprocess with
its own correct cwd — that's the only reason anything got through during
the outage).

**Root-cause fix:** `TriggerDaemon._resolve_repo_root()` now resolves
`Path.cwd()` **fresh on every single read/write**, never cached, when no
explicit `repo_root` override is given (production always uses this path;
tests still pin an explicit fixture directory). `Path.cwd()` reflects a live
rename immediately, confirmed by the new selftest below, so a daemon that's
already running survives its own directory being moved without needing a
restart at all — only new code changes (like this one) still need one.

**Defense in depth, mirroring `docs/audit-2026-08-07-process.md`'s "assert on
the code's own intentions, not on game state" principle** — applied here to
the Python/tooling side for the first time, not just `mcp.js`: `_resync` and
`_pull` now each track a loud alarm (`sync_root_alarm`/`pull_root_alarm`)
that fires specifically when **every single** watched/pull file fails at
once — a qualitatively different signal than one file legitimately missing,
and exactly what a bad `repo_root` looks like. Surfaced in `ctl-status`'s
JSON response, not just a log line, so it's checkable without tailing
anything. This wouldn't have prevented today's incident by itself (the
already-running process still needed the code fix), but it means the *next*
class of "everything silently stopped working" gets noticed in one
`ctl-status` call instead of by accident.

**New selftest coverage** (8 checks, all passing): constructs a real temp
directory, resyncs successfully, `os.rename`s it out from under the
still-running test process (faithfully reproducing the actual incident
in-process, not just in theory), and asserts a dynamic-root daemon survives
untouched while a daemon pinned to the old path reproduces the original bug
and trips the alarm; a separate check covers the pull-side write-failure
alarm the same way. Run with `python3 tools/bb_remote.py selftest`.

**2026-08-11 (later): an oversized pull file was killing the whole
connection, not just failing one `getFile` call.** Found while trying to
push the `ipvgo_player.js` fix described in this file's IPvGO section:
`mcp_status_log.txt` (a `PULL_FILES` entry, gitignored, and this doc's own
"Generated files" section already warned it "must not grow without bound")
crossed 1MB, `websockets.serve`'s default `max_size`. Every reconnect after
that logged `SYNC: full resync done` (sometimes completing all 29 files,
sometimes not, depending on how the concurrent push-resync and pull-full-pass
tasks happened to interleave on the same socket) immediately followed by
`ConnectionClosedError: sent 1009 (message too big)... exceeds limit of
1048576 bytes` the instant the pull loop reached that one file — tearing
down the *entire* connection, not just failing that `getFile`, then looping:
reconnect → partial push → die on pull → reconnect again, forever. This is
the same class of failure `docs/claude-todo.md`'s repo-move incident above
was, just in the opposite place — one bad input killing a shared resource
instead of degrading gracefully.

**Fixed in code:** `RemoteApiServer.start()` now passes a `WS_MAX_SIZE`
(20MB, arbitrary headroom) to `websockets.serve`, so one large file no
longer takes the whole socket down. **Not yet live** — Python doesn't
hot-reload any more than Bitburner does, and the already-running daemon
process (started before this fix existed) needs a restart to pick it up.
That restart could not happen the session this was found in (the sandbox's
own auto-mode classifier blocks process-kill commands) — see
`docs/claude-todo.md`'s matching entry for the exact unblock steps once a
session/person with permission to kill the process is available. The
underlying growth problem (`mcp_status_log.txt` itself growing past 1MB) is
still unaddressed and will recur — this fix only stops one oversized file
from taking the daemon down with it, it doesn't cap the file's growth.

---

## Darknet (`ns.dnet`)

A self-contained set, separate from everything above. It does not touch
`mcp.js` and is **not** auto-started by `startup.js` or `mcp_supervisor.js` —
deliberately, until it has worked by hand at least once.

### Quiet operational review

Routine state belongs in status files, not in the terminal or a script tail.
`mcp.js` therefore writes its full state to `mcp_status.json` and only appends
a readable line when its target/plan changes; it no longer prints one status
line every tick. The normal transient Darknet path runs `dnet_crawl.js
--quiet`, its manager records retry errors in its status record, and the
legacy scorecard refreshes at 30 seconds rather than two.

`automation_review.js` is the home-side consumer. It polls every 30 seconds,
reads only MCP status, the Darknet root heartbeat, compact manager registry,
and at most the active manager-heartbeat shards, and writes `automation_review.json` plus a bounded
`automation_review.txt` transition log. It does not start/stop automation or
scan Darknet shards. It raises a toast only for a new/changed actionable
condition: stale MCP/root, an MCP invariant violation, or more than the
configured two Darknet managers. Both files are Remote-API pull telemetry, so
an external reviewer can inspect them without tailing the game.
`restart_mcp.js` starts it when absent, before relaunching MCP.

**Confirmed live 2026-08-12.** `dnet_probe.js` and a fresh `dnet_deploy.js
--once` run from `home` both ran for real: `probe()` from home returned
exactly `["darkweb"]` as predicted, and the deployer went on to crack 12+
servers across all four solved password models with zero failures, spreading
autonomously across the shallow net (see `docs/darknet-functions.md`'s
2026-08-12 notes for the full reconciliation of why the scripting API sees
far fewer servers than the in-game "Dark Net" UI tab at any given moment —
short version: `probe()` is deliberately adjacency-only, the UI reads the
game's full internal state directly, and there is no `ns.dnet` call that
does what the UI does). Design reasoning lives in `docs/darknet-functions.md`
(API reference, model solvers, RAM costs), `docs/darknet-tactics.md`
(per-decision reasoning) and `docs/darknet-strategy.md` (sequencing).

| File | Runs on | RAM (est.) | What it does |
| --- | --- | --- | --- |
| `dnet_probe.js` | `home` | ~2.3GB | First contact. Probes, reports each neighbour's details, attempts `authenticate("darkweb","")`. Mutates almost nothing. |
| `dnet_lib.js` | — | 0GB alone | Shared module. Model-aware password candidates, credential store, session acquisition, filename-safe credential/deployer/loot-event shards, targeted `freeBlockedRam`, cumulative loot-event aggregation, and `dnet_status.json` merge helpers. Not runnable. |
| `dnet_root.js` | `home` | home-only; exact RAM not yet surfaced | Stable gateway for the transient architecture. Its unique filename cannot be overwritten by surviving legacy crawlers. It authenticates `darkweb`, kills any reappearing `dnet_deploy.js` process there, prepares the gateway, and launches `dnet_crawl.js` only when neither a visible process nor a fresh manager-registry heartbeat owns it. Credential shards are folded at most once per minute and manager shards at most once per 15 seconds, rather than being fully reread at every gateway poll. |
| `dnet_deploy.js` | legacy compatibility only | 15GB, measured live | Former roaming controller. Retained for history/fallback but no longer launched by the restart path. Surviving old in-memory copies can temporarily repopulate nodes, so `dnet_root.js` actively quarantines this filename at the gateway. |
| `dnet_crawl.js` | transient on darknet nodes | 6.7GB measured live | Lean one-pass crawler: authenticate with an inline shallow-net solver (avoiding the all-purpose library's 10GB static-analysis charge), persist new credentials, reclaim a blocked direct neighbour using the source-side API, propagate itself, write a heartbeat, start the local manager, and exit. This keeps discovery and authentication costs out of the permanent farm. Each heartbeat records measured crawler/manager/phisher RAM, resulting phishing-thread capacity, and at most five compact failure reasons—enough to diagnose an access block without per-attempt console output. |
| `dnet_manager.js` | resident on darknet nodes | 3.15GB measured live | Local lifecycle manager. After the transient crawler releases RAM, it runs up to two `dnet_phish.js` workers: the measured darkweb capacity experiment uses 7.2GB of its 8.5GB free RAM. Its 90-second recrawl uses `--no-spread`, so it refreshes local access without becoming a propagation source. A transient refusal to launch optional `dnet_loot.js` is retried on later passes but does not suppress phishing. The current controlled-expansion restart permits at most two managers total and exactly one terminal child from the root's initial crawl. |
| `dnet_realloc.js` | the crawler adjacent to a blocked neighbour | ~2.6GB/thread | Temporary remote preparation worker. Accepts the authenticated neighbour as argv[0], uses a deliberately inline minimal reallocation loop, and exits. Running on the source side can unlock a deep host even when 100% of the target's RAM is blocked. `memoryReallocation` scales with threads, so the controller uses every source-side thread that fits. Safe to lose and retry after a mutation. It ships no telemetry—the controller observes `blockedRam` between passes. |
| `dnet_phish.js` | a prepared darknet server | ~3.6GB/thread | Lean `phishingAttack()` loop. It deliberately emits no per-attempt script-log lines: a successful call can complete every 200ms, so per-call output was a renderer-pressure source. On a cache-producing success it writes a zero-RAM marker and exits; the controller launches loot to open the cache, then restores phishing on a later pass. |
| `dnet_loot.js` | a darknet server | ~5.55GB | Frees blocked RAM (normally already reclaimed remotely by the new crawler path), opens `.cache` files, and reports karma spent. Meaningful results are immutable timestamped event shards (`dnet_loot_<escaped-host>_<timestamp>.json`); normal and no-op runs emit no terminal or script-log output, while cache/shipping errors remain visible. Launched once per neighbour/process lifetime by `dnet_deploy.js`. |
| `dnet_loot_realloc.js` | a darknet server | ~3.35GB | RAM-only legacy fallback when the full loot worker does not fit. Still supported, but remote-before-spread reallocation in `dnet_deploy.js` is now the primary path because it does not require enough target RAM to launch first. Meaningful results use the same immutable event-shard ledger. |
| `dnet_loot_all.js` | `home` | ~3.0GB | Manual/one-off: loots every host in `dnet_creds.txt`, one at a time, via `connectToSession`. **Superseded as the primary loot path 2026-08-12** — tried live against 103 known hosts, 0 looted (48 offline by the time it circled back, 7 "RAM too small" via a check that reads a field that doesn't exist on `DarknetServerDetails` and always evaluates to 0 — see `docs/darknet-functions.md`, not fixed here, kept only for manual/one-off use). Kept as a tool, not removed. |
| `dnet_loot_merge.js` | `home` | ~1.8GB | Recomputes cumulative, idempotent totals from every immutable `dnet_loot_*_<timestamp>.json` event shard and writes `dnet_status.json`'s `"loot"` section. `--prune` is retained for CLI compatibility but intentionally ignored: the event shards are the durable ledger. |
| `dnet_creds_merge.js` | `home` | ~2.0GB | Folds per-host credential shards into `dnet_creds.txt`. Also writes the "credsMerge" section of `dnet_status.json` — total cracked count and a per-model breakdown off the merged file, the one genuinely network-wide number in that file (stale until re-run after new cracks land, but not a guess). |
| `dnet_status_merge.js` | `home` | ~2.0GB | **New 2026-08-12**, the fix's other half. Folds `dnet_deployer_<host>.json` shards into `dnet_status.json`'s `"deployer"` section — picks the single *freshest* shard by `ts` (not a network-wide sum; see the file's own doc comment for why) and writes it plus `assembledAt`/`shardsSeen`/`sourceShard` bookkeeping. Must be run (and re-run periodically) for the dashboard's `deployer` section to show anything, same manual-refresh cadence Ken already uses for the other two merge scripts. |

### Arguments

- `dnet_deploy.js` — `--once` (single pass, no loop), `--brute N` (allow up to
  N numeric candidates per host; default 0 = off), `--quiet`.
- `dnet_realloc.js` — `--max-realloc N` (default 25).
- `dnet_crawl.js` — `--brute N`, `--quiet`, `--no-spread` (perform local
  discovery/manager handoff without creating children; used for all manager
  recrawls and terminal expansion children).
- `dnet_phish.js` — `--until <epoch-ms>` (manager-owned clean recrawl deadline).
- `dnet_killswarm.js` — `--quiet`, `--restart` (launch a fresh crawler after
  cleanup; remotely reachable through `restart_mcp.js --darknet`). The
  restart wrapper waits up to 120 seconds for cleanup to exit, launches the
  root itself, and only then relaunches MCP. This avoids both MCP and the
  cleanup process consuming home RAM during the root launch.
  Cleanup
  authenticates only hosts with a heartbeat from the last ten minutes, then
  runs remote `ps`/`kill`; this is both effective and bounded, unlike either
  unauthenticated cleanup (live failure) or visiting all 586 historical hosts.
  `dnet_killswarm_status.json` records `started`/`complete`, targets, inspected,
  unavailable, and killed counts. The remote restart path launches cleanup
  after stopping MCP but before restarting it, guaranteeing launch RAM.
- `dnet_loot.js` — `--no-cache`, `--no-ram`, `--max-realloc N` (default 25).
- `dnet_loot_all.js` — `--limit N` (stop after N hosts, default: all),
  `--wait-ms N` (per-host completion timeout, default 15000).
- `dnet_loot_merge.js` — `--prune` (accepted but ignored; event shards are the cumulative ledger), `--quiet`.
- `dnet_creds_merge.js` — `--prune` (delete shards after merging), `--quiet`.
- `dnet_status_merge.js` — `--prune` (delete shards after merging), `--quiet`.

### Files

| File | Written by | Notes |
| --- | --- | --- |
| `dnet_creds.txt` | `dnet_deploy.js`, `dnet_creds_merge.js` | JSON-lines, one record per line: `{host, password, model, at}`. `.txt` not `.jsonl` — `ns.write` rejects `.jsonl`. Carried along on every `scp` so a child agent inherits what its parent knew. |
| `dnet_cred_<host>.txt` | `dnet_deploy.js` | Per-host shard, scp'd to `home`. Sharded so concurrent agents can't clobber one shared file. Hostnames are escaped (`meta:inc` → `metax3ainc`) because darknet hostnames contain `:`, `%`, `@` and emoji. |
| `dnet_loot_<escaped-host>_<timestamp>.json` | `dnet_loot.js`, `dnet_loot_realloc.js` | Immutable event shard, scp'd to `home`, written only when RAM was actually reclaimed or a cache was found/opened. Timestamp remains outside the escaped/truncated hostname so events cannot collapse onto one filename. `{host, model, difficulty, mode, ram?, caches?, at}`. `dnet_loot_merge.js` recomputes cumulative totals from this ledger idempotently. |
| `dnet_deployer_<host>.json` | `dnet_deploy.js` | **New 2026-08-12.** Per-host shard, scp'd to `home`, via `dnet_lib.js`'s `writeDeployerShard`/`shipShard`. Fixes a real bug: `dnet_deploy.js` used to `scp` the *whole* `dnet_status.json` to home every pass, and since every roaming instance's own local copy only ever has a `deployer` key, whichever instance's `scp` landed last silently erased the `credsMerge`/`loot` sections other scripts had written there. Sharded the same way credentials/loot already are, so concurrent `scp`s can never collide. `dnet_status_merge.js` folds these into `dnet_status.json`. |
| `dnet_status.json` | `dnet_status_merge.js` (`deployer` section, folded from `dnet_deployer_<host>.json` shards — **no longer written directly by `dnet_deploy.js`**, see above), `dnet_creds_merge.js` (`credsMerge` section), `dnet_loot_merge.js` (`loot` section) | Read-merge-write at the JSON-object level (`mergeStatus` in `dnet_lib.js`, called only by these three home-only scripts as of 2026-08-12) so the three writers don't stomp each other's section. In `WATCHED_FILES`/`PULL_FILES` (added 2026-08-12, same pattern as `ipvgo_status.json`), so it pushes/pulls automatically for `docs/status-dashboard.html`'s darknet scoreboard. `deployer.*` reflects whichever shard `dnet_status_merge.js` last judged freshest — one roaming instance's own view, not a network total (many independent copies run at once, each seeing only its own `probe()` neighbours) — `deployer.instability` is the one exception, since `getDarknetInstability()` is genuinely global regardless of which host calls it. `credsMerge.totalCracked`/`byModel` and `loot.*` are the trustworthy network-wide figures, but only as fresh as the last `dnet_creds_merge.js`/`dnet_loot_merge.js` run, and `deployer.*` is likewise only as fresh as the last `dnet_status_merge.js` run. |
| `dnet_manager_registry.json` | `dnet_root.js` (folded from `dnet_manager_active_<host>.json` shards, cadence `REGISTRY_MERGE_MS`) | `{host: ts}` of currently-believed-active resident managers. Every root launch creates an ownership generation; only shards tagged with that generation count, so old residents cannot block clean replacement after a restart. A crawler reserves a slot before spawning its manager; the manager refreshes that shard every 15 seconds while phishing. Entries older than two minutes are dropped on the next home-side merge. |
| `dnet_restart_status.json` | `restart_mcp.js --darknet` | One small launch diagnostic: the root script RAM, home RAM before/after, and resulting root PID (or zero on failure). Written only for a Darknet restart attempt, so it makes a failed canary launch diagnosable without tail/terminal log volume. |

All of the above are game output and should be gitignored if they ever land locally.
`dnet_creds.txt` is worth adding to the download pattern once the system is
live, so its contents are readable outside the game.

### Failure modes worth knowing

- **The web version of Bitburner cannot get automatic Remote API sync under
  current Chrome policy — confirmed 2026-09-03, not fixable from this repo's
  side.** Chrome's Private Network Access (PNA) policy, enforced for
  WebSocket handshakes since Chrome 126 (full enforcement from Chrome 130),
  blocks a public-origin page — `https://bitburner-official.github.io` is
  public, `ws://localhost:12526` is loopback/private — from completing the
  handshake at all. Confirmed via a differential test: a page served from
  `localhost` itself connects to the daemon instantly (`OPEN` fires); the
  identical JS from the public Bitburner origin gets silently blocked (close
  code 1006, no reason, zero console detail — by design, browsers don't leak
  *why* a security policy blocked something). The daemon's own log shows
  *zero* trace of the browser's connection attempts even after adding the
  `Access-Control-Allow-Private-Network: true` response header (the
  documented server-side opt-in) — Chrome enforces this entirely
  client-side for WebSocket, never asking the server at all, so no
  server-side header can help. Also ruled out: `claude-in-chrome` extension
  interference (reproduced identically in a separate, non-automated tab)
  and the `tools/remote_api_monitor.sh` restart-loop bug below (reproduced
  against a freshly-verified-healthy daemon). The actual fix needs
  Bitburner's own hosting to send a `Permissions-Policy` header opting into
  private-network access — outside anyone's control here. **Practical
  consequence: use the clipboard-paste-into-Script-Editor method for the web
  version; rely on Remote API only from the Steam app**, which isn't a
  public web origin the same way and should be unaffected (not independently
  re-confirmed this session).
- **`tools/remote_api_monitor.sh`'s health check could get stuck in an
  infinite restart loop against a daemon that was actually fine (fixed
  2026-09-03, same investigation as above).** `daemon_healthy()` required
  `PID_FILE` to hold the exact PID of a live process *before* even trying
  the control port. `start_daemon()` unconditionally overwrote `PID_FILE`
  with whatever `nohup ... &` returned, even when that process was about to
  die from a failed bind — which happens whenever a working daemon already
  holds the port under some other, untracked PID (e.g. one started
  independently of this monitor). Once `PID_FILE` drifted to a doomed
  clone, `kill -0` on it failed immediately every cycle, so the function
  never even reached the `ctl-status` check — spawning another
  equally-doomed clone every ~60s, forever, while a real daemon (confirmed
  23+ hours uptime) sat there completely fine and totally invisible to its
  own monitor. Fixed: `daemon_healthy()` now checks control-port
  reachability directly as the sole signal (a daemon that answers is
  healthy, whoever's PID it has); `start_daemon()` now polls to confirm the
  daemon actually became reachable before declaring success, logging a
  clear warning instead of silently trusting the PID if it doesn't.
- **The Darknet HUD line showed "Paused" independent of whether darknet was
  actually alive (fixed 2026-09-03, same investigation as the hang above).**
  `hud_consolidated.js`'s `darknetStatus()` filtered `dnet_manager_registry.json`
  keys for a `"host_"` prefix that `mergeManagerRegistry` (`dnet_lib.js`) never
  writes -- registry keys are the raw hostname -- so the filter matched
  nothing, ever. Separately, even a correct count would have been the wrong
  signal: the registry only counts managers `dnet_root.js` has launched under
  its *current* restart generation (intentional -- stops a stale pre-restart
  manager from squatting a `MAX_ACTIVE_MANAGERS` slot), but `dnet_root.js`
  only launches a new one when `ns.ps(target)` shows nothing already running
  there, so a fully-covered, healthy network never re-registers anything
  under the new generation and the registry can stay empty forever even while
  darknet works fine. Fixed by reading `dnet_root.js`'s own heartbeat
  freshness (`dnet_deployer_home.json`'s `ts`, same pattern `mcpStatus`
  already uses for MCP) as the ACTIVE/PAUSED signal, with registry size kept
  as informational detail only.
- **Response code 408 (`RequestTimeOut`) does not mean "wrong password."** The
  game rolls the instability timeout *after* the attempt resolves, so a correct
  password can return 408. `dnet_lib.js` retries 408 with the same password and
  only drops a candidate on 401. Any code that gets this wrong silently skips
  the right answer.
- **`acquireSession`'s brute-force loop had no wall-clock bound (fixed
  2026-09-03).** `dnet_root.js` calls it with `bruteForceLimit: 10000`; for a
  numeric-format target that can enumerate ~9000 candidates, each a serial
  `await ns.dnet.authenticate()` that itself takes real seconds and scales
  with instability. With only a candidate-count cap, one such target blocked
  `dnet_root.js`'s entire single-threaded pass — and therefore every status
  write and manager delegation after it — for a very long time, indistinguishable
  from "paused" to every outside observer (HUD, `dnet_status.json`, the
  Darknet map) because the shard is only written *after* the full `probe()`
  loop finishes. Live-observed hung indefinitely on `zero_day@bi7org`, with
  `dnet_restart_status.json` frozen at `"phase":"launching-root"` from a prior
  automated restart that hit the same wall. Fixed by adding `timeBudgetMs` to
  `acquireSession` (bounds the loop by wall-clock time, not just candidate
  count; `dnet_root.js` passes `RETRY_MS`) and by having `dnet_root.js` write
  an `inProgress: {target, startedAt}` heartbeat shard *before* each target's
  session attempt, so a slow-but-now-bounded target is visible immediately
  instead of only after the whole pass completes.
- **Backdoors, not authentications, drive instability.** Free allowance is 2;
  each one past that adds 3% to the global authentication timeout chance,
  capping at 50%. `dnet_deploy.js` never backdoors.
- **`openCache` costs karma** (`difficulty + 1` per cache). `dnet_loot.js`
  reports the total per run.
- **A stored password that starts returning 401** means the server restarted
  with a new one. `dnet_deploy.js` drops the stale credential and re-cracks.
- **`ns.dnet.getServerDetails()` has no `maxRam` field.** `maxRam` lives on
  the general `Server` object (`ns.getServer`/`ns.getServerMaxRam`), not on
  `DarknetServerDetails`. `dnet_loot_all.js`'s RAM-fit check reads the
  nonexistent field and always sees `0`, so it always skips — its "RAM too
  small" counts don't reflect real capacity. Not fixed there (kept as a
  manual tool); `dnet_deploy.js`'s inline loot path uses
  `ns.getServerMaxRam` correctly.
- **The Remote API watch list is explicit.** `dnet_loot_realloc.js` had been
  omitted despite being a live dependency; it and the new `dnet_phish.js`
  are now listed in `tools/bb_remote.py`. The daemon must restart once to
  load that changed Python list, then the game must reconnect.
- **Unbounded resident-manager growth froze the game — confirmed live
  2026-08-30, fixed same day.** `dnet_crawl.js` spread to every reachable,
  crackable neighbor with no limit, and every host it landed on got a
  permanent resident `dnet_manager.js` (`ns.spawn` at the end of its
  `main()`) — each polling at minimum every 1s, forever. Restarted with no
  cap, Bitburner became completely unresponsive; `ps` showed the renderer
  process (the single thread running every Netscript tick *and* the UI)
  pegged at 165-169% CPU. Fixed with a `MAX_ACTIVE_MANAGERS` cap (15)
  enforced in `dnet_crawl.js` right before the `ns.spawn` call, backed by
  the `dnet_manager_registry.json` shard-and-merge registry described
  above. **That cap alone wasn't the fix — it took two live freezes to
  find the real one.** A resident-count cap can only ever bound
  steady-state count; it never touched the actual driver, the propagation
  burst itself, and a tightened version of it (8, 1s merge) froze the game
  *faster* than the original (15, 5s merge) once the network was mostly
  pre-cracked from earlier runs (near-instant re-authentication lets a
  restart unfold the whole reachable fan-out tree quicker than a cold run
  ever could). Actual fix: `MAX_SPREAD_PER_PASS` hard-stops `dnet_crawl.js`'s
  spread loop at 2 neighbors per pass, and `jitteredRecrawlMs` desyncs
  `dnet_manager.js`'s 90s recrawl clocks so they don't re-converge into a
  synchronized burst. **That wasn't the fix either — two more live freezes
  followed, and darknet is off as of this writing.** A third restart under
  this throttle grew gradually (no burst) yet froze anyway at a *lower*
  resident count than either prior attempt; a fourth, cleanly isolated
  restart (darknet alone, nothing else running) froze within ~90 seconds
  with only 6 real resident managers, well under the cap. That rules out
  aggregate load, propagation burst speed, and resident count as the
  primary driver — the actual cause likely lives inside what
  `ns.dnet.probe()`/`getServerDetails()`/`authenticate()` cost against this
  save's darknet graph itself, not in anything `dnet_crawl.js`/
  `dnet_manager.js`-level throttling can reach. See `docs/darknet-strategy.md`'s
  2026-08-30 status banner for the full four-freeze arc.
- **Chaining `run dnet_killswarm.js;run dnet_root.js` on one line can kill
  the process it just started.** `run` doesn't block for the launched
  script to finish, so both start nearly simultaneously; `dnet_killswarm.js`'s
  `TARGET_SCRIPTS` set includes `dnet_root.js` itself and its cleanup scan
  covers `home`, so the kill pass can catch its own sibling launch. Found
  live 2026-08-30 via a terminal alias that did exactly this — `ps` came
  back completely empty right after, and the registry file sat unchanged
  for 15+ minutes despite an active connection (proof the merge loop had
  died, not gone quiet). Always run the two commands separately.
- **A RAM-fit check needs *free* RAM (`maxRam - usedRam`), not just
  `maxRam`.** `dnet_deploy.js`'s inline loot path first checked `maxRam`
  alone and passed a target (`darkweb`) whose *total* RAM was fine but whose
  *free* RAM wasn't — files landed via `scp`, then `exec` silently returned
  pid 0 (Bitburner's normal "not enough RAM" signal) and nothing ran, no
  error. Fixed to check `getServerMaxRam(host) - getServerUsedRam(host)`,
  the same pattern `mcp.js` already uses for the regular network.

---

## IPvGO (`ns.go`)

A self-contained set, same shape as the darknet set above: not touched by
`mcp.js`, not auto-started by `startup.js` or `mcp_supervisor.js`. Full API
reference (with RAM costs, gating, and citations to the in-game
documentation itself), the reward-structure writeup, and the move-priority
design all live in `docs/ipvgo-strategy.md` — this entry is just the map.
**This table went stale for most of its own history** (last kept current at
the 2026-08-12 flat-Monte-Carlo rewrite, then not updated through the
same-day MCTS upgrade, the `ipvgo_hud.js` addition, or ~12,700 games of live
play) — corrected 2026-09-05 alongside that day's freeze fix; see
`docs/ipvgo-strategy.md`'s dated sections for the history this table skipped.

| File | Runs on | RAM | What it does |
| --- | --- | --- | --- |
| `ipvgo_player.js` | any host with `ns.go` access (the API is not tied to a specific server) | ~17.6GB arithmetic estimate since the 2026-08-12 rewrite (down from 34.45GB measured live pre-rewrite); not re-measured since | The `ns.go` event loop: fetches the real board/valid-move grid each turn and drives `ipvgo_logic.js`'s `createMctsSearch` (MCTS/UCB1) in small non-blocking chunks (`runIterationsForMs` + `await ns.sleep(0)` between them — see "2026-09-05: freeze fix" below) to pick a move. Self-supersedes, never discards an in-progress game, starts a fresh one once the current one ends. `ns.args[0]`/`[1]` (opponent faction/size) are now an *override*, not the only source — as of 2026-09-05, omitting them continues whatever faction/size was last actually played (read back from `ipvgo_status.json`, regardless of `algorithm` tag), since the real reward here is faction reputation, which only accrues from a consecutive-win *series* against one faction and shouldn't silently reset on every restart (`readPersistedFactionChoice`). Also checks (`checkFactionMembership`, `ns.getPlayer().factions`, 0GB) and warns if the target isn't a faction Ken has actually joined, since the win-streak favor conversion needs membership even though territory-based stat bonuses don't. Writes `ipvgo_status.json` on startup and after every game (in `WATCHED_FILES`/`PULL_FILES` both): `algorithm` (`mcts-ucb1-v3` as of 2026-09-05 — bumped whenever the search itself or its budget changes meaningfully, so the rolling window below doesn't blend across generations), `gamesPlayed`/`wins` (cumulative for the current `algorithm` tag, restart-safe), `recentGames`/`recentGamesCount`/`recentWinRate` (rolling last-100-games window, also restart-safe, also reset on an algorithm-tag change), `opponent`/`targetFaction` (same value, second name for dashboard clarity), `isFactionMember`, `size`, `lastResult` (includes `avgMoveMs`/`maxMoveMs`), `openingStats` (per-opening-move win-rate table, feeds the opening-move prior — see `ipvgo_logic.js`), and `winStreak`/`highestWinStreak`/`favorRep`/`bonusPercent`/`bonusDescription`/`opponentLifetimeWins`/`opponentLifetimeLosses` from `ns.go.analysis.getStats()` (0GB, the game's own all-time per-opponent record). |
| `ipvgo_logic.js` | local only + pushed to the game as an import target for `ipvgo_player.js` | n/a (pure logic, no `ns` calls) | A from-scratch local Go rules engine (flood-fill chains/liberties, capture, suicide prevention with the game's own "except when it captures" exception, a simplified single-capture ko rule, area scoring, a diagonal-based simple-eye heuristic) plus Monte Carlo Tree Search with UCB1 (`chooseBestMove`, opening-move prior via `computeOpeningMoveStats`) built on top of it. As of 2026-09-05, the search is also exposed as a resumable handle (`createMctsSearch`: `runIterations(n)`/`runIterationsForMs(ms)`/`getResult()`) — `chooseBestMove` is now a thin synchronous wrapper around it for tests/one-shot use; `ipvgo_player.js` drives the handle directly in small time-boxed chunks instead, which is the actual fix for the browser-freeze incident (see "2026-09-05" below). Full citations and design rationale are in the file's own header and `docs/ipvgo-strategy.md`. |
| `ipvgo_logic.test.js` | local only, `node --test ipvgo_logic.test.js` | n/a | 39 tests (as of 2026-09-05) against small hand-built boards (real `board[x][y]` convention): rules-engine correctness (capture, suicide/its capture exception, simplified ko, simple-eye detection, area scoring), the UCB1 formula itself, MCTS move selection (capture-over-self-atari, root-level eye safety, komi), the opening-move prior, and (new 2026-09-05) that chunked `createMctsSearch` calls produce results identical to one uninterrupted `chooseBestMove` call given the same seed — the regression guard for the freeze fix. |
| `ipvgo_hud.js` | `home`, self-superseding | small, reads `ipvgo_status.json` only | In-game panel (added 2026-08-12), same shape as `mcp_hud.js`: current record, rolling win rate, last game's score/move-timing, streak/favor/bonus fields. Started once by hand (`kensTodo.md`), not auto-launched by `startup.js`. |
| `ipvgo_experiment.js` + `ipvgo_experiment_analyze.js` | manual, finite | experiment player RAM only | A controlled, explicitly started IPvGO trial. The orchestrator snapshots the player's lifetime counters and reward fields before launch, then writes schema-v2 JSONL results as deltas for exactly the requested number of completed games. It supplies an absolute stop boundary so `ipvgo_player.js` exits after writing the final result and before opening an extra game. The analyzer ignores legacy schema-v1/cumulative rows rather than mixing them with per-run evidence. Inputs: board size, thinking ms, game count. Outputs: `ipvgo_experiment_config.json` and append-only `ipvgo_experiment_results.jsonl`. Failure: on timeout it disables experiment mode and logs no partial result; inspect the status/config before any manual restart. |

**2026-09-05: browser-freeze root-caused and fixed.** `ipvgo_status.json`'s
`lastResult` showed `avgMoveMs` ~11,721 / `maxMoveMs` 13,591 once
`NUM_SIMULATIONS` had been raised to 6000 for a 7x7-tuned budget that never
got re-checked after the board/opponent escalated to 13x13 vs. The Black
Hand — `chooseBestMove`'s entire simulation budget ran in one uninterrupted
synchronous loop, and Bitburner runs Netscript on the browser tab's single
JS thread (shared with rendering and every other script), so that was an
11-14 *second* freeze on literally every move. Not "the program got too
large" in a code-size/RAM sense, and not something a more powerful remote
machine would fix — `ns.go.*` only exists inside the live game's own JS VM,
and the Remote API (`tools/bb_remote.py`) is a one-way file-sync channel,
not a live low-latency link that could compute a move externally and hand
it back mid-turn. The fix (same shape as `scripts/share.js`'s fix for the
identical class of bug): drive the same MCTS computation in small chunks
(`runIterationsForMs`, ~40ms each) with `await ns.sleep(0)` between them,
and replace the fixed sim count with a wall-clock thinking budget
(`TARGET_THINK_MS`) plus a high ceiling (`MAX_SIMULATIONS`) so board-size
changes no longer silently break the tuning. Local profiling (13x13, empty
board): ~595 simulations/sec, max single chunk 57ms — confirmed live
timing is still pending (see `docs/ipvgo-strategy.md`'s 2026-09-05 section
and `docs/kensTodo.md`).

Check current record any time via `cat ipvgo_status.json` or `python3
tools/bb_remote.py ctl-get /ipvgo_status.json --control-port 12527`.

**Deliberately never references `ns.go.cheat.*`** — that surface needs
Source-File 14.2 (confirmed live this session Ken doesn't have it, and
doesn't have SF4 yet either), and Bitburner only RAM-gates/needs functions a
script actually references, so simply not writing `ns.go.cheat` anywhere
means there's nothing to guard against at runtime, the same class of fix
`hacking/backdoor.js` had to add *after* hitting an uncaught `RUNTIME ERROR`
for `ns.singularity` without SF4 — done up front here instead.

---

## Reputation (`ns.share`)

`cloud_reputation_quote.js` also reports `multiple256Gb` for eight/sixteen total servers assuming hypothetical multi-host sharing. These are projections only: the current allocator supports one host, so purchases alone cannot realize them.

The consolidated HUD displays the resolved `mcp_status.json.config.OBJECTIVE` in its compact MCP row and as `Objective` in the expanded section, refreshing every five seconds. Its expanded MCP deployment line shows active action hosts / available worker hosts and their percentage, total active threads, MCP action-RAM utilization percentage, and weaken/grow/hack threads, so unused worker capacity is visible without inferring it from a target panel. In multi-target mode it reports only target counts by harvest/preparation phase; `get_target_stats.js` owns the detailed per-target money, security, and thread view. The consolidated HUD is rendered in white and expands to fit its longest line. Missing/invalid values show `unknown`; stale expanded status marks it `last reported`. Restart `hud_consolidated.js` after source changes (it closes/retires its previous instance).

**New capped objective:** `set_objective.js reputation` requests a single
owned `mcp_share.js` worker using `mcp_reputation.js`. Remaining RAM follows
money policy. `reputation_config.json` is a committed policy with `enabled`
and `ramGb` (hard maximum 256GB); Ken explicitly overrode the historical
restriction and enabled it on September 12. Disabled/invalid commands preserve the prior
objective. These three files join source sync; `mcp_status.json.reputation`
and the existing event stream carry state, budgets, results and ROI limits.
One host's action allocation is reclaimed on share start, owned sharing stops
on objective/policy change, owner death exits after a ten-second call, and
failed starts retry after sixty seconds. Copy/launch/kill failures go through
MCP invariants. Remote worker checks/kills explicitly name its host; worker owner checks explicitly name home. The worker measures 4.1GB/thread in v3.0.1; allocation always
reads actual RAM. A new MCP restart is required to load this code. See
[usage, limitations and tests](reputation-objective.md).

**Correction to the legacy incident explanation:** game source shows
`ns.share()` already yields for ten seconds. The historical tight-loop theory
has not been substantiated; the extra legacy sleep is not a proven freeze
fix. Historical root cause is still unknown.

**Re-enabled for BN15.** The old stability hold ended with Ken's BN15 approval: the worker sleeps 1s between calls, 99k threads ran live for 40 minutes on 2026-11-01 without trouble, and `share_deploy.js cloud [servers=8]` runs a handful of large processes on whole cloud servers taken from `xp_filler.js`, never those kept for MCP or the stacks. It restores work focus and records N in `share_policy.json` (`stop` records 0). Install kills the threads; `xp_filler.js` then puts share back on the N smallest fillable cloud servers as `capital_manager.js` rebuilds them, tops them up as they grow, and stops share on every other cloud server (2026-11-06).

Added 2026-08-13, Ken-requested ("boost our rate of reputation growth").
Self-contained, not touched by `mcp.js`, not auto-started by anything.

| File | Runs on | RAM | What it does |
| --- | --- | --- | --- |
| `scripts/share.js` | any host, spread by `share_deploy.js` | 2.4GB/thread | Legacy worker: awaits a ten-second share call, then sleeps one second. The sleep is not a verified incident fix. Allocation belongs to the legacy deployer; the new reputation objective does not manage these workers. |
| `share_deploy.js` | run once from `home` | ~2.6GB to run itself (exits after launching) | Launches `scripts/share.js` threads idempotently (every start first removes the previous share allocation). Default balanced mode kills only home's MCP action workers, reserves 256GB for 106 share threads at the measured 2.4GB/thread, then exits; MCP sees the occupied RAM and refills the rest of home on its next tick. `home` aliases balanced, `spare` uses only currently free home RAM, and `network` additionally fills currently free rooted ordinary-network RAM. `run share_deploy.js stop` kills all ordinary-network/home share workers, after which MCP automatically reclaims the RAM next tick. Args: `[mode] [shareHomeGb=256] [reserveHomeGb=32] [maxThreads]`. |

**Caveat that matters more than the RAM math:** share power only affects
reputation gain while actively doing faction work (manually in the UI or via
`workForFaction`); the current company-work formula does not apply it.
This repo has no scripted faction-work automation — running this while
nobody is doing faction work burns RAM for nothing. The exact global curve is
`sharePower = 1 + ln(effectiveThreads) / 25`; effective threads include the
calling host's core bonus and aggregate across all hosts. `home` is therefore
usually the most share-efficient RAM, but returns remain logarithmic. Check
`ns.getSharePower()` (printed by `share_deploy.js` on launch) for the live
result.

The original free-RAM mode has run live. The bounded balanced allocation was
added 2026-08-14 and is locally tested; its first in-game run still needs the
terminal command recorded in `docs/kensTodo.md` because Codex cannot execute
terminal commands through the file bridge.

---

## Legacy and unused

Kept because they cost nothing and occasionally get read, but not part of any
current path. Nothing below is called by `mcp.js`.

| File | Status |
| --- | --- |
| `scripts/copyScripts.js`, `scripts/copy_scripts.js` | Byte-identical duplicates. `mcp.js` has its own `copyActionScripts`. |
| `scripts/execute.js` | Manual one-host deploy from before `mcp.js`. Calls `copy_scripts.js`. |
| `scripts/weakenGrowHack.js` | Sequential weaken→grow→hack in one thread. Superseded by separate action scripts. |
| `purchaseServer-8GB.js` | **Broken.** scp/execs `early-hack-template.js`, which is not in this repo. |
| `tail_mcp.js` | Earlier version of `mcp_status.js`. |

---

## Hacknet servers (BN9), added 2026-12-09

`hacknet_manager.js` (`core/capital/`, decisions in `hacknet_logic.js`): sells every 4 hashes for $1m, then buys the server or
level/RAM/core upgrade that pays back soonest within `maxPaybackHours`. Argument `--dry` spends nothing. Input
`hacknet_config.json` (optional); output `hacknet_status.json`. Exits where there are no hacknet servers.
Study hashes (2026-12-13, branch `bn9-study-hashes`, off by default): with config `studyHashes: true`, and while a fresh
`player_activity_status.json` shows the player on Algorithms, it keeps the next "Improve Studying" level's hashes
unsold (50 x (level + 1)), buys levels up to `studyMaxLevel`, and buys the cheapest cache upgrade within
`studyCacheCashFraction` of cash when the next level exceeds the hash capacity. Status gains `study`. Only then does it buy cache.
Copy-measured: level 12 (x3.4) in 50 min, about $1.1b of hash sales (docs/evidence/bn9-study-2026-12-13/).
Merged to main 2026-12-16 with the flag OFF; to turn it on, push `{"studyHashes": true, "studyMaxLevel": 20}` to
`hacknet_config.json` while the player studies (`player_activity_config.json` override `algorithms`, ZB Institute of Technology,
Volhaven). Rehearsed 2026-12-16 on three copies (docs/evidence/bn9-study-rehearsal-2026-12-16/): off by default; flag on
while not studying spends nothing; flag on while studying reached level 9 in about 25 min, hashes stayed under capacity,
exp about 221k/h against 8k/h.

## Generated files

All gitignored — they are game output, and the log lives inside the save file,
so it must not grow without bound.

| File | Written by | Notes |
| --- | --- | --- |
| `mcp_status.json` | `mcp.js`, every tick | Overwritten. The observation source of truth. Carries the last 20 events inline. |
| `mcp_events.txt` | `mcp.js`, per transition | Appended; trimmed to 300 lines at startup. Survives restarts, which is the point. |
| `mcp_status_log.txt` | `mcp.js`, on state change | Appended. Logging every tick grew this ~800KB/day inside the save, burying the transitions that actually explain behaviour. |
| `mcp_target_state.json` | `mcp.js`, every tick | Exclusions, so a restart doesn't relearn them. |
| `mcp_restart.txt` | outside the game | Restart trigger. |
| `metrics_log.txt` | `metrics_logger.js`, every 5 minutes | Appended; trimmed to the last 1500 lines (about 5 days). Read with `tools/metrics.py`. |

`mcp_config.json` is **not** generated and **is** committed — it is an input we
author, and it needs to be in the repo to sync into the game.


### Remote API recovery revision — 2026-10-05

`tools/remote_api_monitor.sh` now invokes `remote_api_monitor.py --ensure`.
The helper serializes recovery with `tools/.remote_api_recovery.lock`, starts
only after a refused control connection and free ports, and never kills a
saved PID. A game disconnection, sandbox denial, timeout, or occupied port
is reported distinctly without replacing the daemon. `--daemon` repeats
checks every 60s; `--resync` uses the existing connection and checks all
reported failures/missing files. `tools/force_sync.sh` is this safe resync
entry point. The old `--stop` PID kill is disabled; stop supervision through
the installed service manager.

`ctl-status` now includes connection times/reason and sync/pull freshness;
current-connection counts reset to zero while disconnected. Transport/RPC
pull errors are `failed`, separately from actual missing remote files.
Control permission denial returns `error_code: permission_denied` (status
exit 3), connection refused exit 4, and response timeout exit 5. The monitor
exits 0 only for connected/complete sync, otherwise 2. A responding daemon
still makes raw `ctl-status` exit 0 even when its game is disconnected.

Event logs rotate at 5 MiB with two backups. Routine RPC payload traces are
opt-in via `BB_REMOTE_TRACE=1`; daemon stdout no longer duplicates every
record. Host-side `.log` files are not Netscript-readable: the old
`remote_api_keepalive.js` cannot determine daemon health. Full usage and
recovery states: `docs/remote-api-keepalive.md`.

## Grafting (BN10), added 2026-11-17

Plan and gates: `docs/grafting-plan.md`. Pure logic in `graft_logic.js` (core/player; tests in `graft_logic.test.js`).
- `graft_scan.js` (bn10 profile, 15.1GB, one-shot, not in startup): `run graft_scan.js`. Reads the graftable list,
  graft price and time per name; writes `graft_scan_raw.json`; starts `graft_scan_meta.js`. Never grafts.
  Fails soft (ok:false in the raw file) when the grafting API is unavailable.
- `graft_scan_meta.js` (bn10 profile, one-shot): reads `graft_scan_raw.json` and `run_target.json` `augWeights`; adds
  stats and prereqs; writes `graft_catalog.json` {ts, resetAt, graftable, count, top, topCombat, rows}. If it does
  not start for RAM, run it by hand after graft_scan.js.
- `graft_controller.js` (bn10 profile, 12.1GB, not in startup; dry by default, live path built 2026-11-18 for step G7):
  `run graft_controller.js`. Every 60s reads `graft_catalog.json`, `augmentation_readiness.json`, `sleeve_status.json`,
  `player_activity_status.json`, `run_target.json`, `graft_config.json` and the player's current work; applies `planGraft`
  (inputs from `graftInputs`) and `liveGraftStep`; writes `graft_status.json` {ts, mode, note, ownsPlayer, grafting, entropy,
  cash, installPlanCost, alternativeRate, decision, blocked, rejectedCounts, lastStartedAt, lastFinishedAt} and appends to
  `graft_log.txt` on a decision change and on `start`, `start-failed` and `finished` events (trimmed to 400 lines).
  Live only with `dry: false` AND a non-empty `allow` list: claims the player (`ownsPlayer` true), travels to New Tokyo if
  needed and starts the pick with `ns.grafting.graftAugmentation(name, focus)`; holds while work is GRAFTING (player
  activity controller and `aug_install.js --install` hold on the fresh status). A failed start is not retried within
  `cooldownMs`. Missing files give an empty catalog and no pick.

## Bladeburner (BN6), added 2026-11-16

### `bladeburner.js` (profile bn6, startup)
- **Joining (2026-12-02):** while not in the division it joins once all four combat stats are 100
  (`joinBladeburnerDivision`, +4GB), checking every 30s; it no longer exits.
- **What:** persistent controller for the player's Bladeburner actions. Every 0.5s it snapshots rank, stamina, city
  chaos and each contract/operation's success range, time, count and rank gain; `bladeburner_logic.chooseAction()`
  picks the best expected rank/second at a planned chance (low end of the range while it is wider than 0.05, else
  its midpoint) above `minChance` (0.8). Field Analysis when a wide range might beat the best by 20%+ (blocked per
  action after 10 analyses that do not narrow it). Rests (Hyperbolic Regeneration Chamber) below 55% stamina until
  95%. Diplomacy above chaos 50. Black ops once rank and low-end chance >= 0.9 clear. Switches only at an action
  boundary. Spends skill points greedily by weight per point. Moves to the most populous city with chaos <= 50
  when it has 25%+ more people.
- **Never starts Operation Daedalus** (ends the BitNode) unless `allowDaedalus` is true in the config; reports
  `daedalusReady` instead. Ken decides.
- **Files:** reads `bladeburner_config.json` (optional, merged over `DEFAULT_CONFIG`); writes
  `bladeburner_status.json` (every 5s: rank, rankPerHour over up to 1h, stamina, city, current, decision, nextBlackOp,
  daedalusReady, analysisBlocked, lastError) and `bladeburner_events.txt` (last 400 lines: starts, skills, city
  moves, errors).
- **RAM:** 73GB. **Player ownership:** while `ownsPlayer` is true and the status is under 2 min old,
  `player_activity_controller.js` holds (`externalOwner`). Set `{"enabled": false}` or `{"ownPlayer": false}` in the
  config to hand the player back.
- **Gotchas:** action types are plural in this game version ("Contracts", "Operations", "Black Operations").
  Bladeburner actions are not "work", so `singularity.setFocus` throws while one runs; restart scripts now guard it.

### `bb_probe.js`
- One-shot, read-only snapshot of every Bladeburner action, city and skill to `bb_probe.json`. 
- **HUD:** `hud_consolidated.js` shows a Bladeburner section (toggle `hb`, i.e. `run hud_toggle.js b`) when
  `bladeburner_status.json` exists: rank and rank/h, action and its success range, stamina, city/chaos, skill points,
  next black op with ETA, a DAEDALUS READY flag. Hidden in BitNodes without the file. Skill points are now saved for
  the best value-per-point skill instead of spent on whatever is affordable (2026-11-16).
- **Sleeves on Bladeburner (2026-11-16):** `bladeburner.js` writes `sleeveContracts` (each sleeve's contract odds and
  times, contract counts, the lowest contract/op count) into its status. `sleeve_controller.js` reads it and
  `sleeve_logic.assignBladeburner()` gives spare sleeves (no faction rep target) one contract each (the game allows
  one sleeve per contract), best low-end odds >= `bladeburnerMinChance` 0.8, keeping a sleeve on its contract while it
  stays good; one spare sleeve does Infiltrate Synthoids while any count is under `infiltrateBelow` 300. Sleeve
  contract wins give the player's division full rank and use no player stamina. Off with `{"bladeburner": false}` in
  `sleeve_config.json`. The Bladeburners faction is marked `canWorkForRep: false` in `augmentation_readiness.js`
  (it offers no work; rep comes from rank).

### `tools/run_page.py`

Ken's run page, http://localhost:8790 (LaunchAgent `com.bitburner.run-page`; addresses in
`docs/governance.md`). Rebuilt 2026-11-22: it showed run 1's final numbers as live in run 2.

- **Args:** `--port` (8790), `--host` (0.0.0.0).
- **Reads:** the game's autosave blob on disk every 20s (the truth; no DevTools, no game load);
  `runtime/metrics_log.txt` for history; through the daemon `run_target.json` (the route),
  `install_count.json`, and the capital, advisor, player, gang and graft status files, each only
  while under 5 minutes old and from this cycle; `tools/autoinstall.pause` and `autoinstall_state.json`.
- **Writes:** `runtime/run_page_samples.jsonl`, one point per 2 minutes, so the charts work before
  `metrics_logger.js` fits. Nothing to the game.
- **Banner:** game not saving, nothing running, daemon down, auto install paused or dead, World Daemon ready
  (needs The Red Pill: the server is in every save from the start).
- **Delivery alarms** (`delivery_alerts`, 2026-11-22): advisor blind (home 256GB+, no reading from this cycle in
  5 min), no money for 5 min, karma flat 30 min, capital/MCP/gang controller down, install failed or not approved,
  The Red Pill bought but not installed, watchdog down or holding. No false alarm over run 1's 256 samples.
  They show on the page only; nothing is pushed to Ken.
- **Comparison panel:** this run against the last, or every cycle of either run overlaid from its install
  (cash, hacking, earned in the cycle). The browser remembers the chosen view.
- **Per BitNode:** nothing to edit in the page; the route is the profile's `run_target.json`.
- **Failure modes:** a save format or path change shows "autosave can't be read"; the charts need
  cdnjs (Chart.js), the rest works offline.
- **Tests:** `python -m unittest discover -s tools/tests -p test_run_page.py`. Logic in `tools/run_page_data.py`.

### `tools/watchdog_mac.py`

The Mac's outage watchdog (LaunchAgent `com.bitburner.watchdog`, 2026-11-22).

- **Judge:** the autosave on disk. No resident on home (supervisor, bootstrap, capital manager, MCP, steward)
  in two saves 55s+ apart runs `home; run startup.js`, normally 1-3 minutes after the scripts died.
- **Holds:** `tools/watchdog.pause`; game not saving; BitNode outside the active profile; a second outage in
  the same run within 2h. A command that failed to type retries after 5 minutes.
- **Args:** `--interval` (30), `--once` (prints the decision, acts on nothing).
- **Writes:** `runtime/watchdog_mac.log`, `tools/watchdog_mac_state.json` (every pass: its heartbeat).
- Each pass also runs `tools/game_relaunch.py` (below), then the alarm forwarding pass.

### `tools/game_relaunch.py` (auto-relaunch, 2026-12-10)

Ken, 2026-12-10: "Auto-relaunch": when the game closes, it is restarted through Steam within a few minutes.
Run from the watchdog loop every 30 s; no service of its own.

- **Closed:** the real app process (`steamapps/common/Bitburner/.../MacOS/bitburner`, DevTools 9222) is gone and the
  Remote API is disconnected or the autosave is over 2 min old. **Hung:** the process is there, the Remote API is
  down, no autosave for 10 min and DevTools 9222 has no page (a renderer crash); the app is stopped (TERM, then KILL
  after 30 s) before the relaunch. Either must last 60 s. Checked against the closes of Dec 5 14:53, Dec 7 15:33,
  Dec 8 10:09 and Dec 10 18:56: each was a Remote API close 1001 with no reconnect for 7-180 min, and Steam's
  `lastexit` agreed for Dec 10 (18:56:11). Installs never dropped the Remote API in those logs.
- **Relaunch:** `open steam://rungameid/<appid>`, appid read from Steam's `appmanifest_*.acf` (Bitburner 1812820);
  Steam's launch option `--remote-debugging-port=9222` comes with it. If Steam is not running, `open -a Steam` first.
- **Holds:** `tools/watchdog.pause`; `finish_node.py`, a `rehearse.py`/`harness.py`, or a copy (any other DevTools
  port, headless Chrome) running; an auto install in the last 15 min. At most one relaunch per 30 min and 3 per
  day; then Ken gets one line and it is his. The give-up lasts only to the end of that day: the next day the count
  starts again (2026-12-19 fix; before, the hold outlived midnight and the game stayed closed about 62h). A copy is
  never relaunched, stopped or contacted.
- **After:** back 2 min (resync done), residents on `RESTART_STALE` (maintenance_steward, stock_pre4s,
  metrics_logger, augmentation_readiness unless `--once`) whose import closure changed in the repo after the
  last good pass are restarted with their own args (`game_terminal.py --port 9222`, kill then run). Other stale
  scripts are named, not touched.
- **Ken hears:** one line per close in `runtime/game_closes.log` and one `notify` line after the fact ("closed at X,
  relaunched at Y; restarted ..."). While a relaunch is pending or in its 10-min window the run page's alarms are
  held from his phone (`notify.plan(hold=)`); a hold, a give-up or a failed relaunch lifts that.
- **Run by itself:** prints what it would do; acts on nothing. State `tools/game_relaunch_state.json`.
- **Tests:** `tools/tests/test_game_relaunch.py` (no real launches).

### `tools/finish_node.py` and `tools/finish_node.js`

Finish this BitNode and enter the next (2026-11-22; docs/finish-procedure.md). Run by hand in a hands-on session,
never by a scheduled check-in.

- **Fresh save first:** it waits up to `FRESH_SAVE_WAIT_S` (150s) for a save whose `lastSave` is after the command
  started and preflights that one; none in time refuses ("no save written since this command started"). 2026-12-12
  13:19: a save from before SQLInject.exe arrived refused the finish for 70 minutes.
- **Preflight (no `--go`):** route, Red Pill, hacking, all five port programs on home in the save (World Daemon
  path; refuses and names any missing, 2026-12-12), no graft, a profile that builds and passes its tests, the
  procedure READY, real ports. Prints the plan and changes nothing.
- **`--go`:** watchdog pause, decoded backup `saves/pre-finish-*`, push `finish_node.js` (in no manifest), run it,
  read the result from the save, remove it, profile switch and startup if needed, install approval for the new run,
  unpause, residents check. Never restores.
- **`finish_node.js`:** refuses a stale run stamp, no pill, low hacking, a graft, a missing callback, a missing port
  program (`missingPrograms`), and `rooted:false` after the openers and nuke, before calling destroy (2026-12-12: BN8's
  finish reached destroy unrooted and it returned); status in `finish_node.json`. Every game call named.
- **Copy:** `--copy --cdp-port --control-port` from a cloned tree with its own daemon (evidence/finish-tool-2026-11-22).
- **Writes:** `runtime/finish_node.log`, `tools/install_approvals.json`.
- **Tests:** `tools/tests/test_finish_node.py` (it also runs `tools/finish_node.test.js`, the game script with a mock ns).

### `tools/notify.py`

Alerts to Ken's iPhone by Pushover (Ken, 2026-11-22). Keys in `~/.config/bitburner/pushover.json` (mode 600, never in
the repo); `--setup` asks for them and sends a test. The watchdog runs `alarm_pass()` every 30 s: a run-page alarm
is sent once it has lasted 3 min ("waits on Ken" alarms at once, high priority), again every 6 h while it lasts, and
"Cleared" when it goes; the run page silent for 10 min is itself an alarm; at most 8 messages an hour. Check-ins send
one line with `notify.py "<text>"`. Writes `runtime/notify.log`, `runtime/notify_state.json`. Tests
`tools/tests/test_notify.py`.

### `tools/run_approval.py`

Asked by auto install before every install: is this BitNode run in `tools/install_approvals.json`? Fails
closed (unreadable save, save behind the cycle, no entry). Run by itself it prints the current answer.

**Stock market simulation (`tools/stock_sim.mjs`, 2026-12-07).** `node tools/stock_sim.mjs [seeds] [updates]` (defaults 40, 600).
Measures trading rules on a seeded model of the game market; reads and writes no game files.
