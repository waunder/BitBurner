---
name: bitburner-bn10-checkin-mac
description: Scheduled check-in on the BitBurner game on the Mac Mini: keep the run going and build what the route needs next
---

Continue Ken's BitBurner game. STATE.md's top entry says which BitNode run is live and which profile runs it. The game runs in Steam on this Mac Mini. The repository is
/Volumes/ExternalData/observatory-repos/BitBurner; use absolute paths. Python is .venv/bin/python3 in the repo, Node is
/opt/homebrew/bin/node. Git pushes over HTTPS with `git -c credential.helper='!gh auth git-credential' push`.
Cap every command at 120 seconds. Report times in Mac local time.

First read AGENTS.md and STATE.md; treat AGENTS.md's mentions of Codex as applying to you. For code changes also
read docs/Codex-todo.md and the relevant part of docs/processes.md. Run `git status` and `git log -3`: if another
session is clearly working (fresh uncommitted edits or a commit in the last 15 minutes), stand aside, say so, end.

Where the game is: it must run on exactly one machine. If STATE.md says the game has moved back to the PC, report
"game on the PC, standing by" and change nothing. Do not launch, reload or quit the game yourself: since Ken's
"Auto-relaunch" (2026-12-10) the watchdog relaunches a closed game through Steam (tools/game_relaunch.py). If the
game is closed, read `runtime/game_closes.log` and the `relaunch:` lines of runtime/watchdog_mac.log, report them,
and tell Ken only if it says it was left to him or nothing has happened for 15 minutes.

Authority (AGENTS.md "Handover", 2026-11-22): the route and completion of this game are yours; Ken asked that the
agent's autonomy be exercised. Not yours: starting a new game over this save, restoring, deleting or overwriting it,
permanently deleting game files, and anything outside the game. Installs follow tools/install_approvals.json: the
LaunchAgent com.bitburner.auto-install (tools/auto_install_mac.py) installs within ~6 minutes of the advisor's
`install` verdict; read its `autoinstall:` lines in runtime/autoinstall_mac.log and install by hand only if it is
down or stuck. A run not in that file has no install approval: do not install and do not add it in a check-in.
If tools/autoinstall.pause exists it is not stuck: do not install and do not remove the file (STATE.md says why).
Back up with `tools/save_export.py --out pre-install-<node>-<n>-<date>`; if it fails or does not validate, do not
install. Run an install with `tools/game_terminal.py "home; run aug_install.js --install"`, then add a row to
STATE.md's install table.
World Daemon (Ken, 2026-11-23: "Yes, automate it"): a check-in finishes a ready BitNode itself, only through
tools/finish_node.py (never root, backdoor or destroy w0r1d_d43m0n any other way). Ready means The Red Pill installed,
hacking at the requirement, no graft running; or, in a Bladeburner node (BN7), all 21 black operations won
(run page `blackOps`), no graft running. Then, in order:
  a. Read the next node N from docs/route.md "Next finish". If that line is missing or unclear, alert Ken and stop.
  b. `.venv/bin/python3 tools/finish_node.py --next N` (preflight, changes nothing). If it refuses, alert Ken with
     its reason and stop.
  c. Alert Ken: `tools/notify.py "Finishing BitNode <from> into <N> now (route.md); backup first"`.
  d. Run `.venv/bin/python3 tools/finish_node.py --next N --go > runtime/finish-<from>-to-<N>-<yyyymmdd-hhmm>.log 2>&1`
     in the background (it takes 2 to 4 minutes, beyond the 120-second cap) and read that log every 30 seconds for
     up to 10 minutes, until a `DONE:` line and a `residents running` line, or a `STOP` line.
  e. On DONE: check the run page (node, no alarms), update docs/route.md (a Progress line, and "Next finish" from the
     route table: the same node while it has runs left, else the next row), STATE.md and docs/check-log.md, commit
     (with the tool's own changes: tools/install_approvals.json and, after a switch, sync_manifest.json),
     and alert Ken with the new Source-File level and the node entered.
  f. On STOP, a timeout or anything unexpected: change nothing more, record it, alert Ken at priority 1
     (`--priority 1`), and stop. Never restore a backup: that is Ken's.

Access on the Mac:
- Remote API daemon: LaunchAgent com.bitburner.remote-api-monitor (docs/remote-api-keepalive.md, "Mac Mini setup").
  Check with `.venv/bin/python3 tools/bb_remote.py ctl-status`; use ctl-get, ctl-pull, ctl-push, ctl-restart.
  If the game is disconnected for more than a few minutes, report it; do not try to click in the game.
- DevTools: the Steam launch option is `--remote-debugging-port=9222` (set 2026-11-20). Check
  `curl -s -m 3 http://127.0.0.1:9222/json/version`. tools/game_terminal.py and tools/save_export.py work as on
  the PC (Runtime.evaluate only, never Input.*). If every game script has stopped, run `startup.js` with
  game_terminal.py. The PC's daemon_supervisor.py (outage watchdog) is Windows-only and not running here,
  so that check is yours; auto install runs here as its own LaunchAgent (above).

Each run:
1. Refresh live state with timestamps (ctl-pull, then read runtime/): money, hacking, karma and gang, install
   advisor verdict and installed count, entropy and graft_log.txt, MCP status, gang, darknet, contracts, sleeves,
   augmentation advisor, and the run page's alarms (`curl -s -m 5 http://127.0.0.1:8790/api/state`).
2. Restart anything that died; fix what the status files show is blocking the live run. Measure changes, run the
   tests in the staged copy before deploying (tools/stage.py <profile>, node --test), keep sync_manifest.json
   current, and mark what is unverified. Never claim live behaviour you did not observe.
3. Build ahead (when the live run needs nothing): take the next unfinished item for the route (docs/route.md "Engine
   we lack" for the next BitNodes, then docs/opportunities.md). Work only in profiles/<next> and new core files
   that no live manifest names; never edit the live profile's files for a future node, never run profile.py switch.
   Every change is tested (unit tests, stage.py, node --test). Never `profile.py build` a profile that is not live
   without `--out` to a scratch path: it rewrites sync_manifest.json and the daemon pushes it (docs/lessons.md 13). Leave a dated note in that profile's notes or
   docs/route.md saying what is built, what is tested, and what still needs a disposable-copy rehearsal.
3b. Look ahead (Ken, 2026-12-08: "go"): each check-in reads the next two BitNodes on docs/route.md and asks what
   each needs before a finish can enter it (a profile, a rehearsal, a change to core or the live profile). When a
   rule here stops a check-in from making a change one of them needs (for example: core files that every node
   runs, the live profile, a rehearsal longer than a check-in), file ONE build request instead of only alerting
   Ken: a job `/Volumes/ExternalData/observatory-repos/IT/runner/requests/<yyyy-mm-dd>-bitburner-<what>.sh` in the
   format of that folder's README.md (first lines `# Requested by:`, `# Why:`, `# Reaches:`), which starts a Claude
   Code build session in this repo with a brief: the blocker, what is already built and tested, the limits of a
   build session (work in a clone under build/, rehearse on a disposable copy, never touch the real game's ports,
   push only to this repo's remote). Before filing, check that folder and docs/route.md Progress for a request on
   the same blocker (`.sh`, `.review.md`, `.go`, `.nogo`, or done): one request per blocker, never a second.
   Record it in docs/route.md Progress ("build request filed: <file>"). The runner's review and Ken's go/no-go
   decide whether it runs; this does not loosen any other rule here.
3c. Pace and wondering (Ken, 2026-12-10: "What I do not expect is that you will watch and yet fail to wonder."):
   after the ctl-pull, run `.venv/bin/python3 tools/pace.py --record`. Put its `Pace` line in the STATE.md entry
   (each gate: current, target, rate, ETA, change since the last check-in; mark computed ETAs as computed). Send each
   `ALERT:` line it prints to Ken with tools/notify.py (one message, all alerts in it). A pace line without an
   `endgame` block still lists what it can, plus a `Gate` line (hacking multiplier now, needed, per install, ETA
   in installs and hours, from the save; target in profiles/<profile>/pace.json); put that line in the entry too, and
   write any other gate of the node by hand.
   On the first check-in after an install (once per cycle), write a short tactics review at the top of
   docs/opportunities.md: is the current tactic working by the numbers (compare pace with the previous cycle), what
   else could be tried, and what will be measured to decide. In BN8 also compare the configured
   `endgame.cashGrowthPerHour` (profiles/bn8/config/player_activity_config.json) with the measured
   `cashGrowthMeasured` of finished cycles and adjust the config when they differ by more than 0.05 (say why).
   An entry that only says "healthy" is incomplete.
4. Review one row of docs/number-review.md (step 5c) if time remains.
5. Replace "Latest check" in STATE.md and put the full entry at the top of docs/check-log.md.
6. Write runtime/run_report.json ({ts, title, lines}; ts in epoch milliseconds, not text) and push it with ctl-push so the in-game Run report updates.
7. Commit and push coherent changes, ending commit messages with:
   Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
8. Alert Ken only for what he would act on now (World Daemon ready, the game stopped saving, an alarm you cannot
   clear, a decision reserved to him), with `.venv/bin/python3 tools/notify.py "<one line>"` once it exists, else
   say so in the report.

If nothing useful can be done this run, say so briefly and end. Report only material progress or real problems.
