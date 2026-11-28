# Codex current work ledger

Last reviewed: 2026-10-24. Revalidate old unchecked items against the live game,
repository and Ken's current goal; historical snapshots are not current authority.

The previous backlog is preserved in
`docs/archive/context-cleanup-2026-10-16/Codex-todo-before-cleanup.md` for
revalidation. The current session handoff is `STATE.md`; project rules are in
`AGENTS.md`; script behavior is in `docs/processes.md`.

## Active work

- From the 2026-11-28 15:11 check (BN11 run 2), for BN11 run 3:
  - The Daedalus invite needs $100b cash at once, but nothing holds it: the stock engine keeps ~90% of net worth in
    shares and capital_manager/sleeve_buyer spend the rest. Cycle 12 waited ~3h; cycle 13 joined only after a manual
    `stock_liquidate.txt` (15:14). Add a join hold: while the advisor's floor reason is "waiting to join <faction>",
    the stock engine raises `reserveCash` to the faction's money bar (sell down to it) and capital_manager/sleeve_buyer
    leave it; clear it once joined. Tests in stock_engine_logic.test.js.
- From the 2026-11-22 13:22 check (BN12 run 2):
  - Check the gang arrives near 18:00 (sleeve gym + crime focus). If not, revisit `sleeveKarmaTrainTo` before run 3.
  - No alarm notices a slow karma rate, only a stopped one (hands-off pass mark 2).
  - Darknet manager registry holds 23 fresh entries against `MAX_ACTIVE_MANAGERS` 16 (18 at 05:14): the cap leaks.
  - The in-game Run report stayed on run 1's "ready to finish" into run 2: only check-ins write it.
    Generate it, or clear it on a new node, before the hands-off run.
- From the 2026-11-22 09:15 check (BN12), for the next run:
  - `faction_join.js` `seekKills` skips on any crime, so a Heist (no kills) blocks The Dark Army and Speakers
    for the Dead indefinitely. Skip only for crimes that kill (Homicide, Assassination); add a test.
  - `cct_audit.js` finds hosts with `ns.scan`, so it never sees contracts on darknet servers.
    Have the darknet scripts report them, or accept the gap and say so in the status.
- From the 2026-11-22 07:14 check (BN12):
  - Home holds ~42.9k files, ~42.5k of them darknet shards (cred, loot, deployer, manager) kept since September;
    saves are ~12MB gzipped. Archive outside the game first, then prune. Nothing deleted.
  - 54 game scripts are in no manifest (`profile.py check`), including the spent one-off `enter_bn12.js`
    (destroy call; inert, its hostname is misspelt `w0r1d_daemon`). Archive and remove before the next run.
  - `AGENTS.md` spells the host `w0r1d_daemon`; the game's name is `w0r1d_d43m0n` (installed bundle).
- From the 2026-11-22 05:14 check (BN12):
  - The pull set still fetches `dnet_status.json` and `dnet_roi_current.json`, months stale: drop them or revive their writers.
  - Darknet manager registry: 18 fresh against a cap of 16 (concurrent spawns). Harmless at this size.
- From the 2026-11-22 03:43 check (BN12):
  - Gang: reputation mode sets `fight` false, so territory stops growing until gang rep covers the augs
    even at 40x rival power. Consider clashes there when the odds bars pass and no one is on warfare.
  - `player_activity` reports hold and leaves the player in an Algorithms class when donations remove
    every rep target; give it a deliberate fallback for the next run.
- From the 2026-11-22 01:18 check (BN12):
  - Done 2026-11-22 (Ken: "Yes, allow it"; settling plus `installRedPillAlone`, bn12). Still open beside it:
    if aug_install buys the pill but then refuses or fails to install, auto install holds (the pill reads as owned
    while only queued), so a check must notice. Was: verdict `install` as soon as a run gate (The Red Pill) is rep-ready. Also covers
    verdict `build` forever when the pill is the only thing in the batch (batch value 0).
  - `donationRepGain` is a per-profile constant: set it for any BitNode where FactionWorkRepGain is not 1 (done 2026-11-22: derived by runRules, no constant in bn12).
  - Grafting: an alternative rate that is not ~0 early in a cycle and knows gates (re-enabled for run 2, 2026-11-22; the rate is still open).
- From the 2026-11-21 23:32 check (BN12):
  - `aug_install.js`: when the readiness plan is empty because everything is queued, the plain-plan
    fallback buys value-0 augs (install 3: $99.2t Hacknet Node Cache) before the home upgrades.
  - Grafts lose 20% speed once unfocused and nothing refocuses them (`shouldFocus` is company and
    faction only). Retry focus during a graft as for faction work.
- From the 2026-11-21 19:15 check (BN12):
  - Fresh node only: train strength/defense to ~100 while karma is far from -54000 (modelled ~0.4h
    sooner to the gang than the target of 30; no gain later in a run).
  - `automation_review.js` is not in startup, so its alerts go stale after every install, and its
    darknet manager cap (2) predates the 16-manager push. Start it at startup or retire it.

- Open items from the 2026-11-07/08 Claude session (BN10 run 1 end, run 2 start):
  - Gang, reputation mode: rank gear by respect added per dollar, not money payback
    (ascension removes bought gear, so weigh that too). Ascension allowed 2026-11-09. Retune the
    `reputationCleanupEnter/Exit` band (bn10 0.80/0.90) as members strengthen.
  - `sleeve_controller.js` resumes work at shock 5 (`shockResumeBelow`), but sleeve
    augmentations need shock 0, so `sleeve_buyer.js` waits about 3h more of passive decay.
    Weigh recovering to 0 for sleeves with augmentations still to buy.
  - HUD: the System line shows "API ⚠" while the Remote API is connected; the gang "wanted %"
    label is misleading (it shows the penalty). Neither checked yet.
  - Run 2 start: `sleeve_crime_now.js` and `early_spread.js` (core/dev, pushed by hand) bridge
    the 32GB home. Consider putting sleeves on crime from `startup.js` when
    `sleeve_controller.js` does not fit.

- Validate the severe-wanted cleanup band after deployment. It enters below a
  5% wanted multiplier, targets 4% wanted reduction per ten-cycle update, and
  exits at 10%. Confirm cleanup exits at 99.5% of the respect-dependent maximum
  attainable penalty (with wanted at its floor), then compare observed wanted
  reduction and money rate before, during, and after recovery.

- Gang territory work is now behind a persistent opt-in policy and defaults
  off per Ken's instruction. Resume the territory-power pilot only after Ken
  and Codex explicitly agree to re-enable it by setting
  `territoryEnabled: true` in `gang_capital_policy.json`; then verify the existing 300 combat floor,
  bounded power cohort, odds gates, and cash cost.

- Ongoing scheduler assessment/improvement loop authorized 2026-10-24.
  Assess realized cash and safe restoration, trial bounded changes, retain or
  revert on evidence, commit/push coherent changes. Thread heartbeat
  bitburner-efficiency-assessment is active every 30 minutes. Affordable harvest
  ranking and equal/weighted cohort caps were trialed; both flags are off after
  no measured cash improvement. Measurements and caveats are in
  docs/harvest-efficiency-2026-10-24.md. See
  docs/scheduler-assessment-loop.md. Installation/reset approval still required.

## Completed — 2026-11-01

- Left BN5 for BN15 and added `capital_bootstrap.js`/`capital_manager.js`, so
  idle cash buys capacity automatically. Reasoning:
  `docs/bitnode-choice-2026-11-01.md`.

- Filled all 25 cloud slots (30.72TB) and doubled home RAM; income and hack XP
  rose about 20× and 14×. Evidence: `docs/cloud-capacity-2026-11-01.md`.
  Joined The Black Hand, NiteSec and CyberSec; player moved to Homicide.

- Added the `Largest Rectangle in a Matrix` solver from the game's own checker;
  both live contracts accepted ($16.7m, $50m). Contract work now fits beside
  finite cohorts without killing them. Corrected the stale share test that
  expected finite cohorts to be preempted. 347 tests pass.

## Completed — 2026-10-19

- Diagnosed XP transition blocked by security-only cloud preparation. Cancel
  tracked preparation on XP selection while retaining harvest/grow restoration.
  Updated stale cloud fixtures and added transition regressions; 11 cloud and
  89 scheduler tests pass. Steam deployment and live result recorded in
  `docs/mcp-status-2026-10-19.md`.

- Added and activated the independent MCP progress watchdog in the existing
  maintenance steward; objective-aware alerts feed the Operations HUD. Repairs
  require fresh process/batch evidence and share a 15-minute cooldown. All 122
  focused regression tests pass; live activation/readback verified. Details:
  `docs/mcp-watchdog-2026-10-19.md`.

- Corrected target-stats reporting: eligible worker RAM, actual versus planned
  batch threads, unlisted targets, and rolling realized hacking income. Seven
  focused tests pass; deployed/readback verified and Steam layout checked.
  Evidence: `docs/target-stats-2026-10-19.md`.

- Assessed scheduler churn and ran a fixed/completion-aware/fixed cash trial:
  $2.033m/s / $2.269m/s / $2.033m/s, +11.63% versus mean control. Retained
  completion-aware wake and cohort RAM reservation, preserving finite jobs at
  startup and validating adoption across restart. Final short production check
  ~$2.425m/s; 135 tests pass. Evidence: `docs/scheduler-efficiency-2026-10-19.md`.
  Ken's explicit standing autonomy instruction is recorded in AGENTS.md.

## Completed — 2026-10-20

- Money panel labels `other` as `hacking costs` (distinct from hacking income)
  and sorts signed amounts descending. Syntax/readback verified; Steam panel
  PID 1994 shows the negative cost below all income rows. Focused BitRunners
  work restored after routine Remote API reconnect and panel reload.


## Completed — 2026-10-24

- Concentrated finite preparation into meaningful chunks rather than token
  remainder allocations. Deployed fingerprint finite-preparation-chunks-v7,
  preserved active finite restoration, verified minimum/deferrals and productive
  new cohorts. 128 focused tests pass; functional live check earned $2.02m in
  66.8s with eight completed cohorts and no faults. Sustained cash uplift is not
  claimed. See docs/preparation-chunks-2026-10-24.md.

- Assessed affordable harvest ranking with equal and weighted cohort caps.
  Deployed/tested fingerprint finite-weighted-harvest-v9; both flags default off.
  Equal caps measured $77.4k/s, earlier legacy $79.8k/s, weighted $69.5k/s in
  short evolving-workload windows. Both trial flags reverted without killing
  finite restoration; 134 focused tests pass. Same-run legacy recheck and
  limitations: docs/harvest-efficiency-2026-10-24.md. Ongoing assessment remains
  active, with no augmentation/reset authorization implied.

## Completed — 2026-10-25

- Fixed gang-controller money-mode priority so wanted cleanup runs before
  recruitment-respect growth when a cleaner is available. Deployed through the
  Remote API and restarted the controller. Steam showed 2 of 5 members on
  Ethical Hacking and wanted falling from roughly 85.1k to 58.2k at about
  -55/s; remaining members continued earning money. Regression coverage:
  `node --test gang_logic.test.js` (9/9). Details: `docs/processes.md`.
- Trialed XP work splits while XP was the live MCP objective. 80/20 had a
  307/s median and continued draining foodnstuff. Two longer 50/50 windows had
  medians near 460/s while money rose from 3.8% to 9.6%; because samples were
  mostly weaken-phase and no matched 95/5 window was captured, 50/50 remains a
  monitored candidate rather than a proven optimum. Kept the live setting at
  50/50; details and snapshots: `docs/mcp-xp-yield-2026-10-25.md`.
