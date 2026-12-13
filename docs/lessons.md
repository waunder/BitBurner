# Lessons by BitNode, and what carries over

Read this on entering any BitNode, after `STATE.md`. Each lesson: what happened, what to do instead,
and where it is already built in. Newest BitNode first. Started 2026-11-16 at the end of BN6 run 1.

## Every BitNode (general lessons)

1. **Audit on entry: does each script apply here, and is it producing results?** BN6 ran a day and a half
   with `sleeve_buyer.js` exiting at start ("not BitNode 10") and the gang buying nothing (no BN6 gang policy,
   so a BN2-era default applied). Nothing failed loudly; results were simply absent.
   *Do:* run `tools/audit.py` in the first hour and after every install; read each status file's reason,
   not just whether the script runs. *Built in:* audit.py, the 2-hourly check step 4.
2. **Fixed bars stall progress; look for what is not happening.** Black ops sat behind a 0.9 odds bar for
   hours (then 0.6, then 0.35 in game; every one at 0.35+ was won). A sleeve with a near-empty contract held
   idle. *Do:* when a gate is not passed for an hour, question the bar; prefer expected value (chance x
   gain / time, minus failure cost) over thresholds (docs/opportunities.md, "Optimize, don't threshold").
3. **Find the compounding loop early.** BN6 rank went 26k to 1.36m in 13 hours once rank fed skills that fed
   rank. Growth was linear until the blockers above cleared. *Do:* on entry, name the node's loop
   (rank -> skills, money -> RAM -> money, rep -> augs) and remove what slows it first.
4. **Every cash outlet competes with the install batch.** The gang spent $59b in one cycle (6x the batch) for
   no territory power. *Do:* spenders keep cash for the install plan (`reserveInstallPlan` in gang policy;
   the allocator's batch reserve, `docs/allocator-design.md`). Keep `allocator.js` running in shadow in
   every node once home RAM allows (about 5.5GB).
5. **Installs are cheap when the main progress measure survives them.** In BN6 rank, skills and sleeve exp
   survive; rank/h rose after install 4 instead of dipping. Small batches still pay: the 1.9x price ladder
   resets and rep turns into favor. *Do:* in such nodes, install whenever the advisor says so.
6. **Sleeve augmentations: buy early in a cycle, buy the set.** All 7 sleeves took 6 augs in 35 minutes
   after install 4 for $0.71b; contract odds stayed 100% despite the exp reset. *Do:* keep the early-cycle
   rule; the "3 augs per wipe" guard protected nothing there. Next: buy by role (faction work, crime).
7. **A ready end-of-node waits on Ken: notify at once, with a phone push.** BN6's Daedalus was unlocked
   ~19:15 and started 21:40. *Do:* the moment `daedalusReady` or the daemon's level is reached, push a
   notification (Remote Control on, or phone push) and back up the save.
8. **Fresh node: get everyone to Homicide fast.** Shoplift trains only dex/agi; Mug trains str/def at the same pay
   and leads to Homicide (karma for the gang). Until the controllers fit, run the early-crime chooser
   (docs/opportunities.md) or step crimes by hand with crime_now.js / sleeve_crime_now.js.
9. **Fresh node: crime and the darknet pay for RAM, RAM pays for hacking** (Ken, 2026-11-17). The darknet farms on
   darknet servers' own RAM; its ~7.5GB root on home is the best early income per GB. BN10 run 4 (0.4x node): ~$350-500m/h
   at 16 managers by hour 17, level with hacking, after running at ~$35m/h under the August freeze caps; the game's thread
   stayed under 20% of a core. `capital_manager.js` now starts `dnet_root.js` first; caps live in profiles/bn15/dnet
   (managers 16, spread 2/pass, spread levels 2, phish threads up to 16). In a 1.0x node expect ~2.5x that.
10. **Restart a tail-window script by running it again, never kill-then-run.** 16 of the 18 scripts that open a tail
   (HUDs, money, run_report, gang-status, dnet_hud...) close the old copy's window and kill it when a new copy starts; a
   kill first leaves an orphan window the API can no longer close (2026-11-17: three stale HUD windows). Exceptions
   without the cleanup: mcp_status.js, tail_mcp.js.
11. **Watch income by source, not just total cash.** After install 1 in BN10 run 4, a charisma worker (`dnet_promote.js`)
   took the darkweb gateway's spare RAM, the 7.3GB crawler could not run, the darknet never rebuilt after the install, and its
   income was exactly $0 for ~19h over four cycles while cash still rose. The promoter is now barred from the gateway, and the
   2-hourly check compares each source's $/h with the previous cycle's.
12. **One-off probes beat guesses.** Small scripts that write one JSON file (bb_probe.js, bn_probe.js,
   sleeve price reads) settled questions in minutes. Delete them after.
13. **`tools/profile.py build <other profile>` pushes to the live game.** It rewrites `sync_manifest.json`, and the
   daemon pushes whatever that file names within seconds. 2026-11-23 ~19:15 a check-in ran `build bn7` to test BN7:
   the daemon pushed 9 bn7 files (bn7's configs over bn11's for ~3 minutes, plus 4 Bladeburner files). Fixed by
   `git checkout sync_manifest.json` and `bb_remote.py ctl-resync`; nothing in the game acted on it.
   *Do:* test a future profile only with `tools/stage.py <profile>` (writes `build/<profile>`), or
   `profile.py build <profile> --out <scratch path>`; never `build` without `--out` for a profile that is not live.

14. **A rehearsal's checks must include the node's long pole, not only "the engine runs".** BN9 copy run 5
   (2026-12-10) passed every check (servers bought, hash rate x2, nothing on Hacknet) while home sat at 64GB and the
   player idled, so hacking exp, BN9's real gate, got nothing. *Do:* add one check per rehearsal on the slowest gate
   (here: home RAM grows and the player works). Also probe the API on the node's new object kinds first: in BN9 the
   game throws on 14 money/level calls for a Hacknet server (docs/processes.md, host pickers).
15. **The finish is a chain: check every link after the last install, not only the gates.** BN8 (2026-12-12) stalled
   twice at the end: a 0.25 cash cap never donated the $0.8t for The Red Pill's rep, and once the pill was installed the
   port programs were gone (SQLInject.exe, $250m, against $250m of post-install cash), so the World Daemon stayed
   unrooted and destroy returned. *Do:* after the pill, buy or write all five openers before finishing. *Built in:*
   pill donation from all cash, auto install of a queued pill, endgame program buying and createProgram, and finish
   refusals on a missing program or rooted:false (docs/processes.md).
16. **A status file proves only the run and the save it was written in.** 2026-12-12: entering BN9, BN8's
   augmentation_readiness.json (Red Pill owned) kept capital_manager saving for SQLInject instead of home RAM for 65 min;
   and a finish preflight read a save from before SQLInject arrived and refused for 70 min. *Do:* check a file's run
   stamp, and read a save written after the decision started. *Built in:* `readinessCurrent` (resetAt/nodeResetAt
   against getResetInfo) and finish_node.py's fresh-save wait (docs/processes.md).

17. **A fresh node with no free income starts with nothing earning.** BN13 (2026-12-12 copies): the five core residents
   filled 23.95 of 32GB, so neither early_crime.js nor mcp.js started; BN9 had hashes and BN3 had early_crime fitting, BN13
   had neither, and the player idled at $200k. *Do:* in each rehearsal, check that money rises in the first 10 minutes.
   Also check that a node's own engine gets RAM once residents start (the Gift setup waited behind them at 64GB).
   *Built in:* capital_policy `bootstrapScripts` and `homeHoldFiles` (docs/processes.md).

## BN6 (Bladeburners), run 1: 2026-11-14 17:15 to 2026-11-16 21:47 (about 52.5 hours)

Code that stays ready: `profiles/bn6/` (bladeburner.js, bladeburner_logic.js, bb_probe.js, gang policy).
BN7 also has Bladeburner and can reuse it.

- **Day one:** 32GB home; Shoplift for player and 7 sleeves; gang karma; join Bladeburner when stats allow.
- **Black ops:** bar 0.35 (`blackOpMinChance` default now 0.35); they gate the chain and pay large rank.
- **Chaos:** hop to a calm city (chaos < 25, enough population) instead of running Diplomacy.
- **Sleeves:** 100% contract odds early; only one sleeve per contract, so the rest infiltrate (up to 4) to
  refill counts. Contract counts, not odds, were the limit.
- **Skills:** Hyperdrive and the success-chance skills compound rank; let the controller spend points.
- **Ending:** Daedalus needs 400k rank and all prior black ops; 7m16s at 100% odds. Enter the next node with
  `ns.singularity.destroyW0r1dD43m0n(N, "startup.js")` after it completes, then `profile.py switch`.
- **Would have been about a day** with these settings from the start.

## Carry to BN10 run 4

Applies directly: lessons 1, 2, 4, 5 (BN10 installs reset more: weigh it), 6, 7. Sleeves are the same
layer; the gang cap is in core gang code (set `reserveInstallPlan` in the BN10 gang policy).
Does not apply: Bladeburner (no SF7).
