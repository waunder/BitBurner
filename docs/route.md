# Route to completing this game

Chosen by the agent under Ken's handover of 2026-11-22. Completing the game here means every BitNode finished at
least once. Maxing every Source-File would be 28 runs from 2026-11-22 (BN12 excluded) and is not the target.
Owned 2026-11-22: SF 1.2, 2.1, 4.3, 5.3, 6.1, 10.3, 12.1, 15.1. Never finished: 3, 7, 8, 9, 11, 13, 14.

| Order | BitNode | Runs | Why here | Engine we lack |
|---|---|---|---|---|
| 1 | 12 | run 2, then run 3 | preparation, then the hands-off test | none |
| 2 | 11 | 3 | cheaper augmentation batches for everything after; portability exam | economy at 1% server money (profile bn11 built 2026-11-22) |
| 3 | 7 | 1 | Bladeburner engine exists (bn6) | a Bladeburner finish in the finish tool (profile bn7 built 2026-11-22) |
| 4 | 14 | 1 | IPvGO player exists | reputation at 20%; hacking 15000 at level x0.4 (profile bn14 built 2026-11-22) |
| 5 | 3 | 1 | expected to fall to gang and hacking | a profile; corporation only if that proves false |
| 6 | 8 | 1 | stock trading is the only income; donations open at favor 0 | a proven stock engine (mcp_stock_trader.js is a start) |
| 7 | 9 | 1 | no cloud servers, hacking income 10%, exp 5% | Hacknet servers |
| 8 | 13 | 1 | hardest: hacking level 25%, exp 10%, gang softcap 0.3 | Stanek's Gift |

**Next finish: none yet.** BitNode 13 run 1 is live (entered 13:14 MST on 2026-12-19 by `finish_node.py --next 13`, its
only run in the table). The table has no row after 13, so there is no next node: a check-in that reads this line
with no node in it alerts Ken and stops (finish-procedure step 1). Ken to choose the route after BitNode 13.
Check-ins read this line when the World Daemon is ready and update it after each finish.

10 runs from here, counting the current one. Revisit after each; give Ken the reason with any change.

## After it: the full play-through

A new game from BitNode 1, scripted as soon as possible, the agent hands-on only as long as necessary. It runs as a
separate game. It never replaces, deletes or overwrites this save (the handover does not cover that).

## Progress

- 2026-12-22 19:12 (check-in): BN13 run 1 auto install at 18:03 (55 -> 64; no RAM refusal; backup ok). The advisor waits for the 4h gang minimum (next verdict about 22:05, computed). Next finish stays none.
- 2026-12-22 01:13 (check-in): BN13 run 1 relaunched by the watchdog at 00:00 (after midnight); auto install failed on home RAM at 01:00 (charger held it); installed by hand at about 01:12 (4 bought; installed 34 -> 38 expected, not yet re-read). Install RAM blocker still open (request `2026-12-21-bitburner-install-ram-blocker.sh`, no review yet). Next finish stays none.
- 2026-12-21 05:12 (check-in): BN13 run 1 healthy, installed 30 (hand install 03:13). Install RAM blocker (auto path fails while the charger holds home RAM): build request filed `IT/runner/requests/2026-12-21-bitburner-install-ram-blocker.sh`. Next finish stays none (BN13 run 1 is the only row).
- 2026-12-19 13:15 (check-in, finish): BN9 run 1 finished into BitNode 13 (World Daemon; The Red Pill installed, hacking 6107 of 6000 at preflight, graft idle). Source-File 9.1 granted; entered BitNode 13 run 1 at 13:14:57, run stamp 1797711255422. Backup `saves/pre-finish-bn9-20261219-131410.json.gz` (validated) and profile switch backup `saves/pre-switch-bn13-20261219-131459.json.gz`. Install approval for node 13 run 1 added (`tools/install_approvals.json`). Residents running at 13:15:54 (`capital_bootstrap.js`, `crime_start.js`, `hacking/crawler.js`, `mcp_supervisor.js`, `money.js`, `run_report.js`). Next finish: none (see above).
- 2026-12-16 23:12 (check-in): BN9 run 1 still closed (watchdog holds at the relaunch limit since 21:09, left to Ken, alerted 21:12); last save 18:25, hacking 4593 of 6000, installed 79. No install, no finish. Next finish stays BitNode 13.
- 2026-12-16 21:12 (check-in): BN9 run 1 NOT RUNNING: the game closed (last save 18:25, hacking 4592 of 6000, installed 79); watchdog relaunch limit reached, left to Ken (alerted 21:12). No install, no finish. Next finish stays BitNode 13.
- 2026-12-16 05:12 (check-in): BN9 run 1 healthy, installed 79 (no install since 00:58). World Daemon not ready (hacking 4057 of 6000; 163 since 03:12, about 80/h over 2h, computed; the 421/h of the 03:12 line was a post-install catch-up window, corrected). Next finish stays BitNode 13.
- 2026-12-16 03:12 (check-in): BN9 run 1 healthy, installed 79 (no install since 00:58). World Daemon not ready (hacking 3894 of 6000; 3051 at 01:10, so about 421/h over 2h, computed). Study branch `bn9-study-hashes`: decided yes in principle; build request filed (`IT/runner/requests/2026-12-16-bitburner-bn9-study-hashes.sh`): rehearse on a disposable copy, merge with the flag off; live switch later. Next finish stays BitNode 13.
- 2026-12-16 01:12 (check-in): BN9 run 1 healthy, installed 79 (auto install 00:58: The Red Pill, 78 -> 79; backup ok, confirmed 00:59:59). The Red Pill owned, so the World Daemon's only open gate is hacking 6000 (3051 now, about 2949 to go). Next finish stays BitNode 13.
- 2026-12-15 23:12 (check-in): BN9 run 1 healthy, installed 78 (unchanged since 20:49). Daedalus joined (gates met). World Daemon not ready: The Red Pill not owned (Daedalus rep 114k of 2.5M, cash-limited per advisor); hacking 3649 of 6000 (about 277/h since 21:15, computed). Next finish stays BitNode 13.
- 2026-12-15 21:12 (check-in): BN9 run 1 healthy, installed 78 (auto install 20:49, 71 -> 78; backup ok, confirmed 20:49:04). World Daemon not ready (hacking 3087 of 6000, about 36/h over 2h since 19:12, computed). Daedalus NOT joined (not in the joined list): the $100b cash gate is open again (cash $265m; $953b at 19:12 went into the install batch). The route's Daedalus line still shows done; its money metric does not re-check cash. Next finish stays BitNode 13.
- 2026-12-15 19:12 (check-in): BN9 run 1 healthy in the status files, installed 71 (unchanged). World Daemon not ready (hacking 3014 of 6000, +43 over 2h, about 21/h, computed; was 38/h). Advisor wait 1.5h for QLink (no install). Next finish stays BitNode 13.
- 2026-12-15 17:12 (check-in): BN9 run 1 healthy in the status files, installed 71 (unchanged). World Daemon not ready (hacking 2971 of 6000, +76 over 2h, computed). Advisor wait 3.5h for QLink (no install). Next finish stays BitNode 13.
- 2026-12-15 15:12 (check-in): BN9 run 1 healthy in the status files, installed 71 (unchanged). World Daemon not ready (hacking 2895 of 6000, +79 over 2h, computed). Advisor wait 5.7h for QLink (no install). Next finish stays BitNode 13.
- 2026-12-15 11:12 (check-in): BN9 run 1 healthy in the status files, installed 71 (unchanged). World Daemon not ready (hacking 2711 of 6000, +205 over 2h, computed). Daedalus: cash over $100b since about 10:06 ($220b at 11:12), so the cash gate is met; advisor wait for Daedalus favor 111 of 150 (about 1.3h). Next finish stays BitNode 13.
- 2026-12-15 09:12 (check-in): BN9 run 1 healthy, installed 71 (auto install 07:29, 64 -> 71; backup ok, confirmed 07:30:35). World Daemon not ready (hacking 2506 of 6000). Daedalus: hacking 2500 met (about 09:08); cash $22.2b of $100b is the binding gate. Advisor wait 2.3h for the gang minimum. Next finish stays BitNode 13.
- 2026-12-15 05:12 (check-in): BN9 run 1 healthy, installed 63 (no install since 02:11); advisor wait 1.0h for the gang minimum; OmniTek InfoLoad graft running (ends about 05:42, computed). World Daemon not ready (hacking 1471 of 6000, about 125/h over 2h, computed). Daedalus: cash $37.9b of $100b binding. Next finish stays BitNode 13.
- 2026-12-15 01:13 (check-in): BN9 run 1 healthy, installed 58 (no install since 21:08); advisor verdict `install` at 01:11, auto install waits for the SmartJaw graft (about 02:10, computed) and then installs with its backup. World Daemon not ready (hacking 1264 of 6000, about 62/h over 2h). Daedalus: cash $32.4b of $100b is the binding gate. Next finish stays BitNode 13.
- 2026-12-14 23:12 (check-in): BN9 run 1 healthy, installed 58 (no install since 21:08), advisor wait (next candidate Graphene BrachiBlades, about 0.29h of rep). World Daemon not ready (hacking 1139 of 6000, about 500/h over 2h, computed). Daedalus: cash $7.06b of $100b is the binding gate. Next finish stays BitNode 13.
- 2026-12-14 21:12 (check-in): BN9 run 1 healthy, installed 58 (auto install 21:07, 52 -> 58, after the 18:50 attempt was lost to a game close; backup ok, confirmed 21:08:44). World Daemon not ready (hacking 125 of 6000 after the reset). Daedalus: hacking 125 of 2500 is the far gate. Advisor wait 3.9h for the gang minimum. Next finish stays BitNode 13.
- 2026-12-14 19:12 (check-in): BN9 run 1 healthy, installed 52 (the 18:50 install did not complete: game closed 18:51, relaunched 18:53; auto install holds to 21:01). World Daemon not ready (hacking 916 of 6000, about 83/h, computed). Daedalus: hacking 916 of 2500 is the far gate. Next finish stays BitNode 13.
- 2026-12-14 17:12 (check-in): BN9 run 1 healthy, installed 51 (no install since 14:06), advisor wait 58m for the gang minimum. World Daemon not ready (hacking 749 of 6000; about 62/h from 15:10, computed). Daedalus: hacking 748 of 2500 is the far gate. Next finish stays BitNode 13.
- 2026-12-14 15:12 (check-in): BN9 run 1 healthy, installed 51 (auto install 14:05, 44 -> 51; backup ok, confirmed 14:06:57). World Daemon not ready (hacking 624 of 6000; about 22/h at cycle 10's rate). Daedalus: hacking 2500 is the far gate (627); the install spent the cash ($7m after it). Next finish stays BitNode 13.
- 2026-12-14 13:12 (check-in): BN9 run 1 healthy, installed 44 (no install since 07:58), advisor wait 48m for Neural Accelerator. World Daemon not ready (hacking 667 of 6000; 23/h over 2h, down from 58/h). Daedalus: hacking 2500 now binding (667). Next finish stays BitNode 13.
- 2026-12-14 11:12 (check-in): BN9 run 1 healthy, installed 44 (no install since 07:58), advisor wait 47m for the gang minimum. World Daemon not ready (hacking 620 of 6000). Next finish stays BitNode 13.
- 2026-12-14 09:12 (check-in): BN9 run 1 healthy, installed 44 (auto install 07:58, 37 -> 44, after The Black Hand graft). World Daemon not ready (hacking 503 of 6000). Daedalus: cash $100b is now the binding gate, not hacking. Next finish stays BitNode 13.
- 2026-12-14 05:12 (check-in): BN9 run 1 healthy, installed 37 (no install since 02:48), advisor wait 1.6h for the gang minimum. World Daemon not ready (hacking 329 of 6000). Next finish stays BitNode 13.
- 2026-12-14 03:12 (check-in): BN9 run 1 healthy, installed 37 (auto install 02:48, 32 -> 37, confirmed 02:49). World Daemon not ready (hacking 135 of 6000, after the reset). The Red Pill path still has two gates: Daedalus hacking 2500 and $100b cash (no BN9 cash hold yet; tactics review). Next finish stays BitNode 13.
- 2026-12-14 01:12 (check-in): BN9 run 1 healthy, installed 32 (no install since 22:43), advisor wait 1.5h for the gang minimum. World Daemon not ready (hacking 274 of 6000). Next finish stays BitNode 13.
- 2026-12-13 23:12 (check-in): BN9 run 1 healthy, installed 32 (auto install 22:43, 28 -> 32; the 4h gang minimum keeps the next install no earlier than about 02:43). World Daemon not ready (hacking 98 of 6000, after the reset). Next finish stays BitNode 13.
- 2026-12-13 21:12 (check-in): BN9 run 1 healthy, installed 28 (no install since 18:34), advisor wait 1.4h for the gang minimum. World Daemon not ready (hacking 245 of 6000). Next finish stays BitNode 13.
- 2026-12-13 19:12 (check-in): BN9 run 1 healthy, installed 28 (auto install 18:34, +4 from 24), advisor wait 3.4h for the gang minimum. World Daemon not ready (hacking 149 after the reset, of 6000). Gang respect falls at each ascension (measured, not confirmed). Next finish stays BitNode 13.
- 2026-12-13 17:12 (check-in): BN9 run 1 healthy, installed 24 (no install since 14:03), advisor wait 50m for the gang minimum. World Daemon not ready (hacking 216 of 6000). Next finish stays BitNode 13.
- 2026-12-13 15:12 (check-in): BN9 run 1 installed 16 -> 24 by the auto install at 14:01 (backup ok, confirmed 14:03). Healthy, no alarms; advisor wait 2.8h for the gang minimum. World Daemon not ready (hacking 163 of 6000, after the reset). Next finish stays BitNode 13.
- 2026-12-13 13:12 (check-in): BN9 run 1 healthy, installed 16, advisor wait 45m for the gang minimum. World Daemon not ready (hacking 176 of 6000). Next finish stays BitNode 13
- 2026-12-13 09:12 (check-in): BN9 run 1 installed 10 -> 16 by the auto install at 08:44 (backup ok, confirmed 08:46). World Daemon not ready (hacking 22 after the reset). Next finish stays BitNode 13.
- 2026-12-13 07:12 (check-in): BN9 run 1 healthy, installed 10, no install due (advisor wait 1.5h for Power Recirculation Core). World Daemon not ready (hacking 139 of 6000). Next finish stays BitNode 13.
- 2026-12-13 05:12 (check-in): gang created (Slum Snakes, karma -54.3k passed). World Daemon not ready (hacking 123 of 6000). Study branch `bn9-study-hashes` held: the player is on Tetrads rep for Power Recirculation Core. Next finish stays BitNode 13.
- 2026-12-13 03:12 (check-in): BN9 run 1 install 7 -> 10 by the auto install at 00:50 (approval in tools/install_approvals.json; backup pre-install-auto-20261213-0049). World Daemon not ready (hacking 86 of 6000). Next finish stays BitNode 13.

- 2026-12-12 21:26 (build session, Opus): **profiles/bn13 lists bitnode 13.** A fresh-BN13 copy entered with the real
  finish_node.py passed 6 of 6 (runs 5+6 on one game; check b re-judged from the end save after a parser fix;
  docs/evidence/bn13-rehearsal-2026-12-12/): Gift accepted at 153 min with no manual step and nothing bought before it,
  6 fragments charging, hacking-exp mult x1.21 against no Gift. Core (no change without the new policy keys):
  `bootstrapScripts` (bn13 crime_start.js: the 32GB start earned nothing) and `homeHoldFiles` (room for the Gift setup and
  charger). Hold of 16:09 removed. Open in BN13: the player controller had not started by 256GB, so hacking exp comes from
  crime only early; charger share unmeasured; no BN13 install rehearsed.

- 2026-12-12 21:18 (check-in): BN9 run 1 install 1 -> 7 by hand under the approval (reset 21:14:58; backup
  pre-install-bn9-1-20261212-2115). The 19:14 refusal was a stale BN8 `stock_engine_status.json` (6.75M CTYS listed); the
  real 716 shares were sold by a one-off script. Cash went negative after the install (gym training); watched. Next finish stays BitNode 13.

- 2026-12-12 17:12 (check-in): BN9 run 1 live: player_activity_controller and graft_controller running; advisor verdict build (nothing to install; Wired Reflexes next). World Daemon not ready (hacking 30 of 6000). Next finish stays BitNode 13 (no profile).
- 2026-12-12 15:15 (check-in): BN8 run 1 finished into BitNode 9 by tools/finish_node.py at 14:29:50 MST (backup
  pre-finish-bn8-20261212-142936.json.gz; Source-File 8.1; run stamp 1797110977710). Profile bn9 switched in and startup.js run;
  residents seen running at 14:30:57. Installs approved for BN9 run 1 by the tool (install_approvals.json). This check-in
  found the finish done but not recorded (no commit, no alert); recorded now. Ken alerted 15:15. BN9 run 1 is live: next
  finish is BitNode 13 (not ready; needs a bn13 profile, see the build request below).
- 2026-12-12 13:12 (check-in): World Daemon ready, finish REFUSED by preflight: SQLInject.exe missing on home (the five port programs are required). Ken alerted 13:13. Earlier STOPs 10:57, 11:16 and 11:44 showed rooted:false, likely the same cause; the 11:44 one was not alerted before. Next finish stays BitNode 9.
- 2026-12-12 11:16 (check-in): World Daemon finish into BN9 STOPPED: `finish_node.py --next 9 --go` (11:13:25) typed the destroy; after 180 s the save still reads BitNode 8. Backup pre-finish-bn8-20261212-111326.json.gz intact; nothing restored. Ken alerted priority 1. Next finish stays BitNode 9.


- 2026-12-11 03:13 (check-in): BN13 build request filed: IT/runner/requests/2026-12-11-bitburner-bn13-stanek-build.sh
  (awaits the runner's review and Ken's go/no-go). Next finish stays BitNode 9.

- 2026-12-11 02:10 (build session): **profiles/bn9 lists bitnode 9.** Rehearsal 7 of 7 passed 6 of 6 on a fresh-BN9 copy
  entered with the real finish_node.py (docs/evidence/bn9-rehearsal-2026-12-10/): hashes sold from entry, home 256GB in
  88 min, hash rate x3 in 2h, nothing on a Hacknet server, the player working. Core: one Hacknet-server predicate
  (host_kind.js); scans skip Hacknet servers where the game throws. A check-in may finish BN8 into BN9 when ready
  (`finish_node.py --next 9`). Hold of 22:00 removed. BN13 (next after BN9) blockers: docs/bn13-stanek-build-brief.md.

- 2026-12-10 21:15 (check-in): BN8 `countGateInstall` off so Neurolink + ENM Core V2 and the fillers install in one batch.
  BN9 build request already filed (2026-12-10-4-bitburner-bn9-build.sh, go); BN13 (after BN9) has no profile yet.

- 2026-12-10 20:00 (build session): BN8 end game built and merged (1cce487): installs hold from 30 installed while both
  Daedalus gates finish sooner this cycle; trader sells at the gate; sleeves on faction work; check-ins carry a pace line.
  Rehearsed 7 of 7 on a copy. Path (computed): next install (~30 augs, hacking mult ~7.3), then ~18h to $100b, the
  join, The Red Pill by donation, install, hacking 3000. The game was closed from 18:56 (Ken to relaunch).

- 2026-12-10 03:15 (check-in): brief for the BN9 worker conflict written, docs/bn9-hacknet-build-brief.md; no build request
  filed yet (needs a session allowed to write to IT/runner/requests).
- 2026-12-10 01:15 (check-in): BN9 blocker found by reading code: xp_filler.js, mcp.js and mcpMulti.js have no hacknet-server
  exclusion, so their workers would likely cut hash production. Needs a core change (build session). No build request
  filed (task prompt forbids writes outside the repo).
- 2026-12-09 23:15 (check-in): BN9 draft has its own capital_policy.json (home RAM floor 256GB, since home costs x5; computed, not
  measured; staged bn9 tests 726 pass). Left: RAM and 32GB start measured in a copy, MCP with no cloud, hash spending beyond money,
  a fresh-BN9 copy rehearsal. bitnodes stays empty.
- 2026-12-09 21:15 (check-in): BN9 draft now lists hacknet_manager.js + hacknet_logic.js and starts the manager (staged bn9 tests 726
  pass). Not run in the game. Left: RAM and 32GB start measured in a copy, hash spending beyond money, the other bn9 notes items,
  a fresh-BN9 copy rehearsal. bitnodes stays empty.
- 2026-12-09 19:15 (check-in): BN9: core/capital/hacknet_manager.js + hacknet_logic.js sell hashes for money and buy the server or
  upgrade with the soonest payback (formulas from bitburner-src dev; 4h payback limit is unmeasured; 9 unit tests pass with a
  stand-in ns). In no manifest, not run in the game. Left: list it in profiles/bn9 with startup and RAM measured, hash spending
  beyond money, then the other bn9 notes items and a fresh-BN9 copy rehearsal.
  BN13 (Stanek's Gift) still has nothing. No build request filed (task prompt forbids writes outside the repo).
- 2026-12-08 19:27 (build session, after BN8): draft profiles/bn9, bitnodes EMPTY (not enterable): bn3's stack plus a BN9 run_target;
  BN9 multipliers read from the game bundle (no cloud servers, home RAM x5, hack exp x0.05, World Daemon hacking 6000). Staged
  tests 717 pass; not run in the game. Left: a Hacknet server manager (nothing in core uses ns.hacknet), MCP with no cloud,
  capital policy for x5 home RAM, the 32GB start measured in a copy, a fresh-BN9 copy rehearsal (profile notes list them).
  For Ken/chat: the 19:13 check-in could not use the new look-ahead step 3b (one build request per blocker) because the
  scheduled task's own prompt, outside this repo, forbids writes outside the repository; that prompt needs to allow
  /Volumes/ExternalData/observatory-repos/IT/runner/requests/ for 3b to work. Not changed by this session.
- 2026-12-08 19:13 (check-in): finished BN3 run 1 by the World Daemon through tools/finish_node.py (backup
  pre-finish-bn3-20261208-191237.json.gz), ~70h from entry; Source-File 3.1; entered BitNode 8 (run stamp 1796782359599),
  profile bn8 live, residents running 19:14, first stock buy by 19:16.
  Look-ahead: no profile covers BN9 (needs Hacknet servers) or BN13 (needs Stanek's Gift). No build request filed: the
  scheduled task's prompt forbids changes outside the repository, which step 3b would need.
- 2026-12-08 18:48 (build session): profiles/bn8 lists bitnode 8. Rehearsal 3 of 3 passed 5 of 5 on a fresh-BN8 copy from the live
  BN3 save (docs/evidence/bn8-rehearsal-2026-12-08/); preflight `finish_node.py --next 8` passed on the live game at 18:46. The next
  check-in finishes BN3 into BN8. Open in BN8: Daedalus needs $100b of cash while the trader holds ~90% in shares (write
  stock_liquidate.txt near that gate); sleeves idle (no controller in bn8). Hold of 14:51 removed.
- 2026-12-07 23:13 (check-in): BN8: draft profiles/bn8/config/run_target.json (multipliers from bitburner-src dev, weights unmeasured; 577
  staged tests pass; not run in the game). Still needed: startup order on 32GB, player config, a fresh-BN8 copy rehearsal.
- 2026-12-07 21:14 (check-in): BN8: stock_early.js hands over to stock_pre4s.js at 128GB home (577 staged tests pass; not run in the
  game). Still needed: the startup order on 32GB (needs a core startup.js change), then run target, player config and a fresh-BN8
  copy rehearsal.
- 2026-12-07 15:13 (check-in): BN8: stock_pre4s.js cut from about 31.3GB to 27.3GB (computed, not measured). Still too big for a
  32GB start: needs an estimate-only trader (about 19.8GB) started before the core residents. Tests pass; not run in the game.
- 2026-12-07 13:25 (check-in): BN8 spending audit: draft profiles/bn8/config/capital_policy.json (unlisted) stops cloud and large home
  RAM buys from trading capital; list it with a core default of the normal values when enabling bn8. Checked against
  chooseCapitalAction only; not run against the game.
- 2026-12-07 11:13 (check-in): draft profiles/bn8 (core + stock_pre4s.js; bitnodes empty, so a finish into 8 still refuses);
  stock_pre4s.js now buys 4S on net worth. Staged tests 574 pass; not run against the game. Still needed: check which core
  residents spend the trading capital or are useless in BN8, 32GB start, run target and player config, a fresh-BN8 copy
  rehearsal, then list bitnode 8.
- 2026-12-07 09:12 (check-in): core/capital/stock_pre4s.js (+ _logic) trades on estimated forecasts before 4S, then on 4S;
  shares stock_engine.js's config, status and liquidate files (run one of the two). Unit tested with a stand-in ns, in no
  manifest, not run against the game. Still needed: profiles/bn8 (startup stock_pre4s.js; check minOrder and reserve for
  $250m), then a fresh-BN8 copy rehearsal.
- 2026-12-07 07:20 (check-in): tools/stock_sim.mjs (market model from game source, not the game): the stock engine's current
  rules on the price-history estimate gave median 1.57x per 1h, 7.4x per 4h from $250m; shorts add little. Next: let
  stock_engine.js use the estimate when 4S is absent (tested), profiles/bn8, then a fresh-BN8 copy rehearsal.
- 2026-12-07 05:13 (check-in): BN8 gives WSE and TIX API free but not 4S data ($25b), and stock_engine.js trades only with 4S
  (access bought at $75b cash), so "as in bn11" would earn nothing. Built and unit tested (5 pass), in no manifest:
  core/capital/stock_estimate_logic.js (forecast and volatility from price history). Still needed: pre-4S trading rules,
  a simulated-market measurement, shorting, profiles/bn8, and a fresh-BN8 copy rehearsal.
- 2026-12-07 03:12 (check-in): BN8 is next after BN3 and no profile covers it (profiles/ has no bn8), so tools/finish_node.py
  would refuse a finish into 8. Needed: profiles/bn8 with the core stock engine on (as in bn11) as the only income, then a
  fresh-BN8 copy rehearsal. Do not add a partial profile listing BitNode 8: a passing preflight lets a check-in finish into it.
- 2026-12-05 21:12 (check-in): finished BN14 run 1 by the World Daemon through tools/finish_node.py (backup pre-finish-bn14-20261205-211228.json.gz), ~35h from entry; Source-File 14.1; entered BitNode 3 (run stamp 1796530352341), profile bn3 live, residents running 21:13. The 19:13 preflight refusal was a chance test failure; it passed at 21:12.
- 2026-12-04 03:28 (check-in): finished BN7 run 1 by the Bladeburner path (backup pre-finish-bn7-20261204-032804.json.gz), ~60h from entry;
  Source-File 7.1; entered BitNode 14, profile bn14, residents running. Rehearsed on a copy first (one bug found and fixed).
- 2026-12-01 15:12 (check-in): finished BN11 run 3 by the World Daemon through tools/finish_node.py (backup pre-finish-bn11-20261201-151234.json.gz); Source-File 11.3; entered BitNode 7 (run stamp 1796163155535), profile bn7 live, residents running 15:14.
- 2026-11-30 05:12 (check-in): BN7: skill weights need no change at x2 skill cost (the planner ranks by weight per live cost and the
  multiplier is uniform, so the order is BN6's at half the pace). Still needed: core HUD wording when bn7 is next, and a
  disposable-copy rehearsal of a Bladeburner finish.
- 2026-11-28 21:13 (check-in): BN11 run 2 finished by tools/finish_node.py --next 11 (backup saves/pre-finish-bn11-20261128-211237.json.gz),
  ~64h from entry (2026-11-26 05:13), 18 installs; Source-File 11.2. BN11 run 3 entered on profile bn11, residents running, no alarms.
- 2026-11-26 05:13 (check-in): BN11 run 1 finished by tools/finish_node.py --next 11 (backup saves/pre-finish-bn11-20261126-051247.json.gz),
  ~61h from entry (2026-11-23 15:55), 17 installs; Source-File 11.1. BN11 run 2 entered on profile bn11, residents running.
- 2026-11-23 21:12 (check-in): BN7: docs/finish-procedure.md describes the Bladeburner finish path. Still needed: core HUD
  wording when bn7 is next, and a disposable-copy rehearsal of a Bladeburner finish.
- 2026-11-23 19:12 (check-in): BN7: profiles/bn7/config/bladeburner_config.json allows the controller to win Operation Daedalus
  (in Bitburner 3.0.1 that only counts the black op; finish_node.py's bladeburner path ends the node), and the check-in's "ready"
  includes all 21 black ops won. Tested in the staged copy (726 pass). Still needed: core HUD wording when bn7 is next,
  finish-procedure.md wording, and a disposable-copy rehearsal of a Bladeburner finish.
- 2026-11-23 17:30 (check-in): BN7 build-ahead: tools/finish_node.py/finish_node.js gained a Bladeburner finish path
  (all 21 black ops won, no Red Pill or root needed, per the game's destroyW0r1dD43m0n); 3 new unit tests, 130 tool tests
  pass. Still needed for BN7: a way for Operation Daedalus to be won (allowDaedalus is false), the check-in and
  finish-procedure wording for that path, and a disposable-copy rehearsal.
- 2026-11-23 15:55: BN12 run 3 (hands-off test) finished with no intervention, ~13.7h to a ready World Daemon;
  Source-File 12.3. BN11 run 1 entered on profile bn11 (switch by tools/finish_node.py, startup.js run after it).
- 2026-11-23 00:40: BN12 run 2 finished by the agent with tools/finish_node.py (Ken: "Yes, finish it"); Source-File 12.2.
  BN12 run 3, the hands-off test, began on profile bn12 with startup.js as the callback.
- 2026-11-22: profile bn11 built from bn12 (tests 696 pass; finish tool plans BN12 to BN11 as a profile switch).
  Not yet: an earning plan for 1% server money and a rehearsal from a fresh BN11 start in a disposable copy.
- 2026-11-22: stock engine built for BN11 (and BN8): copy rehearsal from $1t +47% in 29 min; installs refuse while
  shares are held and the engine sells within one update. On in bn11, off elsewhere. Not yet: a fresh-BN11 copy run.
- 2026-11-22 (check-in): profile bn7 built from bn12 plus profiles/bn6/bladeburner (unchanged). BN7 numbers from the
  game bundle: as BN6 but augmentations x3, script hack money 0.5, Bladeburner rank x0.6, skill cost x2. Tested: builds,
  staged copy 725 of 725 pass, finish_node preflight plans BN12 -> BN7 as a bn7 switch. Not yet: Operation Daedalus as a
  finish in docs/finish-procedure.md and tools/finish_node.py (World Daemon only today), a fresh-BN7 copy rehearsal,
  and skill weights at x2 skill cost.
- 2026-11-22 21:20 (check-in): profile bn14 built from bn12 plus core ipvgo_player.js at startup. BN14 numbers from the game
  bundle: Go power x4, hacking level x0.4, speed x0.3, script hack money 0.3, crime success x0.4, combat x0.5, augs x1.5, faction
  and company work rep x0.2, World Daemon x5 (hacking 15000). faction_rep aug weight 0.5 -> 0.8. Tested: builds, staged copy
  711 of 711 pass, finish_node preflight plans BN12 -> BN14 as a bn14 switch. Not yet: whether hacking 15000 is reachable in
  reasonable time (likely the long pole; may move BN14 later in the order), karma pace at x0.4 crime success, the IPvGO
  opponent for x4 power, a fresh-BN14 copy rehearsal.
- 2026-11-22 23:15 (check-in): profile bn3 built from bn12 (no corporation). BN3 numbers from the game bundle: server max money
  x0.04, script hack money x0.2, growth x0.2, crime and company money x0.25, darknet money x0.4, home RAM x1.5 and cloud servers x2
  cost, augs x3 money and x3 rep, favor to donate x0.5 (75), gang softcap 0.9, World Daemon x2 (hacking 6000). faction_rep aug weight
  0.5 -> 0.8; Daedalus 30. The donation threshold is read from the game everywhere it gates. Tested: builds, staged copy 712 of 712
  pass, finish_node preflight plans BN12 -> BN3 as a bn3 switch. Not yet: whether hacking carries the early economy at 1/125 of
  BN1 server money or the gang must; whether BN12's approved gangCycleSettles/installRedPillAlone carry over; a fresh-BN3 copy rehearsal.
- 2026-12-04 17:15 (check-in): bn3 staged with the current core (including the 12-04 contract worker and IPvGO fixes): 716 of 716 pass.
  Still not done: the fresh-BN3 copy rehearsal and the open questions above.
