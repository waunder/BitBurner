# BitBurner — Working Guide

This is a one-person hobby farm. Keep this file to live, non-negotiable
operating facts; detailed design, incidents, and history belong in `docs/`.
Git history preserves the previous long-form guide (retired 2026-09-20).

## Authority and cadence

Everything is Codex's call unless it installs an augmentation, resets the
game, or permanently forfeits progress. Stop for Ken's explicit approval for
that one category only.

Handover for this game (Ken, 2026-11-22): "I have almost completely following your guidance for our
path through the bitnodes. I am content to hand that to you completely. For completion of this game,
its in your hands", and "our targetting is scripted asap and that you run the game hands on, therefore,
only so long as necessary".
- The route is the agent's: `docs/route.md`. Tell Ken of changes, with the reason.
- Completing this game is the agent's: installs, finishing a BitNode, choosing, entering and starting
  the next. A real finish waits until `docs/finish-procedure.md` says READY and then follows it.
  Scheduled check-ins finish a ready BitNode themselves (Ken, 2026-11-23: "Yes, automate it"), into the
  node named by `docs/route.md` "Next finish", by `docs/mac-bn10-checkin-task.md`; Ken is told before and after.
- Look ahead (Ken, 2026-12-08: "go"): check-ins look at the next two route BitNodes. When this guide's rules
  block a change one of them needs (core or live-profile code, a long rehearsal), a check-in files ONE build
  request per blocker in `/Volumes/ExternalData/observatory-repos/IT/runner/requests/` (format in its README.md)
  instead of only notifying Ken; details in `docs/mac-bn10-checkin-task.md` step 3b. No other rule changes.
  (BN8 stalled 2026-12-07/08 because check-ins only notified.)
- Wonder, don't just watch (Ken, 2026-12-10: "your tactics may continue to evolve only if you've ongoing reviews of
  your current tactics. What I do not expect is that you will watch and yet fail to wonder." and "Make your own
  choices; measure the results and adjust accordingly."). "Healthy" may no longer stand alone (BN8: 23 check-ins in a
  row said healthy while the node could not finish). Every check-in entry carries a pace line
  (`tools/pace.py --record`: each gate's now, target, rate, ETA and change since the last check-in) and sends Ken the
  `ALERT:` lines it prints (an ETA later at three check-ins in a row, or a gate with no progress for 6h). Once per
  cycle, a short tactics review goes at the top of `docs/opportunities.md`: is the current tactic working by the
  numbers, what else could be tried, and what will be measured to decide. Details: `docs/mac-bn10-checkin-task.md`.
- Not covered: starting a new game over this save, deleting or overwriting it, permanently deleting
  game files, and everything outside the game (`docs/governance.md`). Those still go to Ken.
Where the older per-run paragraphs below disagree, this one holds.

Standing exception (Ken, 2026-11-03, BN15): installs are approved up to
readiness to complete this BitNode. Back up the save before each one. Still
stop before destroying `w0r1d_daemon`, entering or choosing a BitNode, or any
other reset; tell Ken about new problems or discoveries.

At the World Daemon (Ken, 2026-11-03): send Ken a notification and wait. He reviews the
BN10 startup steps (`docs/bn10-plan.md`, `docs/architecture-profiles.md`) with the agent,
then hands the cutover to the agent. From that handover, BN10 runs under the same guidance
as BN15: installs approved up to readiness to complete BN10, with a save backup before
each, and a stop again at its World Daemon or any other reset.

BN10 run 2 (Ken, 2026-11-08): Ken entered BN10 again himself and confirmed the same terms:
installs approved up to readiness to complete it, a save backup before each, and a stop at
its World Daemon or any other reset.

BN12 run 1 (Ken, 2026-11-21): same terms. Installs approved up to readiness to complete
BN12, a validated save backup before each, the install advisor's verdict as the trigger,
and a stop at its World Daemon or any other reset. Ken prefers "I'll proceed unless you
say otherwise" over asking for in-scope work.

BN12 run 2 (Ken, 2026-11-22, "Approve installs"): same terms, for this run. Installs
approved up to readiness to complete it, a validated save backup before each, the advisor's
verdict as the trigger, and a stop at its World Daemon (`w0r1d_d43m0n`) or any other reset.
A later run needs Ken's approval again: auto install holds in any run not listed in
`tools/install_approvals.json` (add one only on Ken's own word). Do not install by hand in one either.

Gang minimum (Ken, 2026-11-22, "Yes, replace it"): in BN12 the advisor may say `install` before
its 4h gang minimum once the batch has settled (`gangCycleSettles`; docs/processes.md, Install advisor).
It may also say `install` when The Red Pill is the only valued augmentation in the batch
(Ken, 2026-11-22, "Yes, allow it"; `installRedPillAlone`). Auto install's own guards are unchanged.

Outage watchdog on the Mac (Ken, 2026-11-22, "Yes, install it"): `tools/watchdog_mac.py` runs
`startup.js` when no resident script runs. Create `tools/watchdog.pause` before stopping scripts on purpose.

Auto-relaunch (Ken, review card 2026-12-10): "Auto-relaunch": when the game closes, it is restarted through Steam
within a few minutes. This replaces the rule that check-ins never launch the game. The watchdog does it
(`tools/game_relaunch.py`): at most once per 30 minutes and three times a day, then it is Ken's; never during
`tools/watchdog.pause`, a finish, an install or a rehearsal; never a copy. Sessions still do not launch it by hand.
(The game closed unexplained on Dec 5, 7, 8 and 10 and each time waited for Ken.)

Install trigger (Ken, 2026-11-19): the install advisor's verdict is the trigger.
`tools/auto_install.py` (in the supervisor) backs up the save and installs when the
verdict reads `install` for 5 minutes; checks no longer time installs, they review
the `autoinstall:` log lines and the advisor. It installs a bought (queued) Red Pill like any
batch, with the same backup (build session 2026-12-12, under the 2026-11-22 handover: BN8 stalled
when it held the pill for a person); once the pill is installed it holds, and the next step is the
finish. To stop it, create `tools/autoinstall.pause`.

For everything else, proceed without asking: deploy capital (including stock
capital), change automation, commit/push, restart scripts, and use reversible
feature flags when their risk and ROI justify it. Complete authorized
investigations, controlled trials, implementation, deployment, and verification
autonomously;
Ken need not be present for intermediate decisions. Record decision inputs and
observed results. Keep working while useful work remains, report material
progress periodically, and say plainly when there is nothing left to do.

## Governance

Ken does not read code or administer the PC; the agent is his technical manager.
`docs/governance.md` lists what may be done alone, what always goes to Ken first (anything
real outside the game, changes to the PC, trust and permissions, doubt), and an inventory
of everything that runs outside the game. Keep it current, and put questions and doubts
at the top of replies.

## Current authority

`STATE.md` is the compact, dated handoff (about a page); refresh it when the objective or
verified live state changes. Detailed check and session entries go at the top of
`docs/check-log.md`, not into `STATE.md`. `docs/Codex-todo.md` is the current implementation
ledger. `docs/processes.md` describes current script behavior. Historical audit
reports, archived checkpoints, `docs/claude-todo.md`, and migration reports are
evidence/history, not current authority. `CLAUDE.md` is only a pointer back to
this file. If notes conflict, use this hierarchy and refresh the stale note;
do not blend incompatible snapshots.

At the start of BitBurner work, read this file and `STATE.md`. For code changes,
read `docs/Codex-todo.md` and the relevant section of `docs/processes.md`.
For live work, refresh Steam and Remote API state before relying on prior
snapshots. Mark every live observation with its timestamp and source.

Keep `docs/processes.md` current when a script gains an argument, an input or
output file, or a failure mode. Add an item to `docs/kensTodo.md` only when a
real in-game/manual action requires Ken; check it off after confirmation.

## Operating facts worth keeping in working memory

- Shared words with Ken (use them exactly): a **run** is one whole BitNode playthrough (e.g. BN10 run 2);
  a **cycle** is install to install. "Next install" ends the cycle; "next run" means a new BitNode.
  Experiments compare cycles within one run unless stated.
- The Steam save is the live environment; use the disposable browser save for
  new or destructive-path testing whenever practical.
- Netscript does not hot-reload. Source changes require the relevant restart
  before claiming live behaviour.
- A killed script leaves its tail window behind. New self-superseding scripts
  must close their prior tail with `ns.ui.closeTail(pid)`.
- `ns.write` accepts only `.txt`, `.json`, `.css`, or script extensions.
- Generated game telemetry is not source. Never broadly download game files
  over local source; the exact safe pull sets live in `tools/bb_remote.py`
  (`PULL_FILES`), and they are written to the gitignored `runtime/<game path>`,
  never beside the scripts. Read status files from `runtime/`.
- Remote API access is agent-operated and previously verified end to end.
  Always begin with the status/recovery workflow in
  `docs/remote-api-keepalive.md`; if Steam is disconnected, reconnect through
  the Steam game's Options → Remote API UI, then verify connection and sync.
  Do not ask Ken to perform the routine connect/sync steps when UI automation
  and the local daemon are available. A reconnect resync must be verified
  before relying on it.
- To run a terminal command in the Steam game, use `tools/game_terminal.py`. If it returns
  `"output": []` for a command that prints, the terminal scrollback is at its line cap (the
  tool counts new lines): run `clear` first, then repeat the command.
  Never send DevTools `Input.*` commands to it: a malformed one crashed the
  whole game on 2026-11-03 (see `docs/processes.md`, CDP section).
- On the Windows PC, run repo tools with `.venv/Scripts/python.exe` (system Python lacks
  `websockets`), and set `PYTHONIOENCODING=utf-8` for CDP output. `tools/remote_api_monitor.py`
  fails there (`fcntl`); use `tools/bb_remote.py ctl-status`. `gh` is not installed: read
  bitburner-src with `curl` from `raw.githubusercontent.com/bitburner-official/bitburner-src/dev/src/...`.
- `sync_manifest.json` is the single source of truth for scripts delivered to
  the game, but it is generated: it maps game path to repo path for the active
  profile (`tools/profile.py build <profile>`). Add a new live script to
  `core/manifest.json` (every BitNode) or `profiles/<name>/profile.json` (one
  BitNode), rebuild the manifest and commit both in the same commit. Game paths
  stay flat; the repo is a tree (`core/`, `profiles/`, `tools/`, `docs/`; see
  `docs/architecture-profiles.md`). Tests sit beside their file and run in the
  staged copy: `python tools/stage.py bn15`, then `node --test` in `build/bn15`.
- Tail windows are finite DOM views, not durable logs. Durable state/events
  are the evidence source; logs should record decision inputs as well as
  outcomes.

## Project shape and current direction

`mcp.js` (`core/mcp/`) is the money/XP scheduler. `hacking/crawler.js` →
`hacking/worm.js` (`core/hacking/`) grows its worker pool. `restart_mcp.js` is the routine
restart entry point; the HUDs are projections, not separate truth.

Current priority is `STATE.md`'s named work. Capital purchases must show
their expected payoff, cost, opportunity cost, and actual outcome. Darknet,
stock, sharing, cloud capacity, IPvGO, and every persistent automation need a
measurable ROI case beside their health data. Darknet is additive to MCP, not
a substitute unless evidence says otherwise.

The rewrite's technical requirements live in `docs/rewrite-direction.md`;
the current implementation plan lives in `docs/rewrite-plan-consolidated.md`.
Read those only when doing rewrite work. Do not recreate retired governance
gates or a parallel approval process.

## Communication and git

Ken directs from the counter. Lead with the recommendation and outcome,
avoid tool narration, and put durable detail in the project docs/dashboard.
For a task that needs his physical action, make only the initial request and
the final result visible in chat.

Commit and push non-force changes at Codex's discretion. Preserve unrelated
dirty-worktree changes. Never use destructive git commands without explicit
direction. `mcp_config.json` is committed source; generated status/event
files are gitignored.

## Read on demand

- System map and arguments/files/failures: `docs/processes.md`
- Repo tree, profiles and the BitNode cutover: `docs/architecture-profiles.md`
- Remote API operations, recovery and sync verification: `docs/remote-api-keepalive.md`
- Original Remote API design and incident history: `docs/remote-api-migration.md`
- Darknet tactics and prior incidents: `docs/darknet-strategy.md`
- Plain-language BN15 route and stat priorities: `docs/bn15-route-refresher.md`
- Scheduler rationale and evidence: `docs/scheduler-review-2026-09-12.md`
- Working-method background: `docs/agent-working-agreement.md`
- Retired long-form AGENTS context: Git revision immediately before this
  reduction, plus the dated audit and strategy documents above.


## Session continuity cleanup

Keep one short current handoff in `STATE.md`; archive completed/stale
checkpoint streams rather than appending repeated snapshots indefinitely.
Never delete evidence during cleanup: copy it to a dated archive first.
Revalidate old unchecked to-dos before carrying them forward. Do not treat
historical saved chats or generated automation notes as a substitute for the
project's current source of truth.

## Model ladder (Ken, 2026-12-11)
Ken: push BitBurner down a model; "If the bb scripts it writes don't get the job done, then climb the ladder." Card answer: "Haiku checks, Sonnet builds". Check-ins run on Haiku. Build sessions start on Sonnet (runner jobs use `--model sonnet`). A build that fails its rehearsal or leaves its goal undone is retried once on Opus, and the check-in or build report says which model did the work. A check-in that meets something it cannot fix files a build request; it does not climb the ladder itself.
