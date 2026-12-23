# Opportunities and flaws

Running list kept by Claude on its own initiative (Ken, 2026-11-16: "exercise initiative in searching
for flaws and opportunities"). Newest first. Each entry: finding, evidence, expected gain, status.
The 2-hourly check reviews this once per cycle (first run after an install).


## 2026-12-23 05:12 check-in: tactics review after the BN13 install (auto, 04:13; the fifth auto install since 12-20)

- Is the tactic working by the numbers? The install path works: verdict 04:13:45, backup ok, confirmed 04:14:53, count 73 -> 76 (readiness 04:43). The wait was shorter than the 03:12 review expected (computed about 06:20; the verdict came at 04:13), so the gang-minimum estimate is not reliable and the next estimate should be read from the advisor each time, not extrapolated.
- Per-install gain: not measured. The multiplier went from 99.7 (03:12) to 131 (04:44). That is a rise across one install, but the game was not answering after 04:45, so there is no post-install reading past 04:44 to compare. The +11.7 per install from pace.py is computed, not measured.
- Net worth $217t (03:12) vs $36.9t (04:44) is the largest unexplained number this cycle. Not a tactic result until it is explained.
- What else could be tried: none to decide until the game answers. Candidates, unchanged: a shorter gang-minimum wait only if the advisor's own verdict logic allows it (not changed here); a per-install cash reading taken at a fixed time after each reset, so the gain per install is measured the same way each cycle.
- What will be measured to decide: after the game is back, (1) the multiplier and cash at the first read after the next install, against the 04:44 values; (2) the time from each `resetAt` to the next verdict, to check the wait estimate.
- Blocked: the disconnect (code 1001 at 04:45) means no live reading since 04:44. Ken has been alerted (05:13).

## 2026-12-23 03:12 check-in: tactics review after the BN13 install (auto, 02:21; the fourth auto install since 12-20)

- Is the tactic working by the numbers? Yes for the path: the verdict came at 02:20:55 after a confirm that had been waiting since 01:42, the backup `saves/pre-install-auto-20261223-0220.json.gz` was ok, the command exited 0 at 02:21:04 and INSTALLED was confirmed at 02:22:04 (resetAt 1798004757400 -> 1798017656378). The graft that held the cycle (BitRunners Neurolink, 01:07) ended at 02:20:06, 49 s before the verdict, so it did not delay the install this time (contrast 12-22 13:11). The cycle ran 22:47 to 02:21 (3.6h, computed), against 4.7h before.
- The gang minimum still sets the wait: at 03:11 the advisor reads "3.2h more before an install (min 4h)", so the next verdict is about 06:20 (computed). The advisor's next candidate, SPTN-97 Gene Modification, is the graft now running (started 02:30:57, $14.6B). Its batch value reads 0 at 03:11.
- Per-install gain: not measured. The pace gate's +9.78 per install (x1.48) is computed, not measured. The multiplier reading before this install is 71.3 (01:12); the first reading after the reset is 99.7 (03:12). No reading was taken at the 02:20 verdict, so the install's share is not separated.
- Counts: readiness `installedCount` 71 (01:11) to 73 (03:11); the log shows one install in that window. The one install may account for the +2 (not verified). Hacking reads 15169 at 03:12, about 50 min after the reset; that is faster than the previous cycle's regrowth (7364 at 23:12 to 11368 at 01:12). Not explained; flagged, not assumed.
- Cash: the advisor's money reads $366T and `cash` $393T at 03:11; pace net worth $217T. Still moving by orders of magnitude between reads (last review: 19:12 and 23:12). Cash is not used as a gate.
- What else could be tried? (1) Graft timing: a graft that ends just before a verdict is the shape to keep; log each cycle's graft end against its verdict to see whether it recurs. (2) Resolve the install count: `runtime/aug_install_status.json` is missing (ctl-get: File does not exist), so the bought set and count of each install cannot be checked; a status file written by `aug_install.js` would close the gap. (3) Measure the wait: log the advisor's batch value and remaining floor at each WAIT line, so a long floor with zero value shows up in the numbers.
- What will be measured to decide: the multiplier and hacking just before the next verdict (about 06:20, computed) against the 03:12 values, and the installedCount rise against the log at that install; the graft end against the verdict at that install.

## 2026-12-22 23:12 check-in: tactics review after the BN13 install (auto, 22:47; the third auto install since 12-20)

- Is the tactic working by the numbers? Yes for the path: the verdict came at 22:45:56 (the 22:08 WAIT had been the confirm), the backup `saves/pre-install-auto-20261222-2245.json.gz` was ok, the command exited 0 at 22:46:05 and INSTALLED was confirmed at 22:47:05 (resetAt 1797987803088 -> 1798004757400). The cycle ran 18:04 to 22:47 (4.7h, computed), against 4.5h for the cycle before. The verdict came 40 minutes after the 22:05 estimate from 19:12 (computed; the advisor's 4h floor was the reason it was late, not measured further).
- The gang minimum still sets the wait. At 23:11 the advisor reads "waiting for Daedalus favor 55 of 150, 5.8h left", with the next candidate SPTN-97 Gene Modification (rep gap 1.24M, 14.7h, computed).
- Gain per install: the readiness file reads installedCount 69 at 23:11, but `autoinstall_mac.log` records only one install since 18:04 (22:47). The count rose 65 (21:12) to 69 (23:11), so either three installs happened outside the log or the count source differs. Not resolved; flagged, not assumed.
- Cash: the advisor's money was $781T at 21:12 and the QLink graft started with `cashBefore` $658T; the OmniTek InfoLoad graft (started 22:54:58, $8.6B, cashBefore $13.3T at 23:11) reads cash $37.4T at 23:11. Net worth $45.3T (pace). The 19:12 swing is still unexplained and this range again moves by 10x between reads, so cash is still not a usable gate.
- What else could be tried? (1) Resolve the installedCount gap: compare `augmentation_readiness.json` `installedCount` with `aug_install_status.json` after each install. (2) Keep the wait decision measurable: log the advisor's reason at each WAIT line. (3) The graft (QLink at 20:59, OmniTek at 22:55) is now holding the cycle's installs on several occasions; a measure of how many minutes graft holds cost each cycle would say whether to reorder.
- What will be measured to decide: the multiplier read just before the next install (about 05:00, computed from the advisor's 5.8h at 23:11) and just after; the installedCount vs the log at each install; the graft start and finish times against the verdicts.

## 2026-12-22 19:12 check-in: tactics review after the BN13 install (auto, 18:03; the second auto install since 12-20)

- Is the tactic working by the numbers? Yes for the path: the auto install went through with no home-RAM refusal (the last refusal was 01:00 on 12-22). Verdict install 17:57:34, confirmed 18:03:21 after the 300 s hold, backup ok, command exit 0 at 18:03:31, INSTALLED 18:04:31; count 55 -> 64. No graft held it this time (the last graft ended 13:31). The cycle ran 13:33 to 18:03 (4.5h, computed), against 6.33h for the cycle before.
- The gang minimum now sets the wait. The advisor at 19:11 says "2.9h more before an install (min 4h); waiting to join Daedalus", so the next verdict is about 22:05 (computed). The 17:12 estimate (about 17:33, from the same 4h floor) was 24 minutes early: the verdict came 17:57. The reason for that gap is not read yet.
- Per-install gain: not separated. Pace multiplier 10.9 (17:12) to 16.6 (19:11) spans this install, but no reading was taken between 17:12 and 18:03, so the install's share cannot be split out. The pace gate's +1.82 per install (x1.31) is computed, not measured.
- Cash does not move with the cycle. The pace history (`runtime/pace_history.jsonl`) reads $59.2B (13:13), $4.0B (15:12), $2.2T (17:12) and $41.7B (19:11); the advisor's money reads $2.35T at 17:11 and $491B at 19:11. Neither the install cost (plan $208.8B at 17:11) nor a known spend accounts for that. Cause not checked. Until it is, cash cannot serve as an install gate or a pace gate.
- What else could be tried? (1) Read the 17:33 to 17:57 gap in `autoinstall_mac.log` and the advisor's own reason, before trusting the 4h estimate again. (2) Measure the 4h floor's cost: the advisor's next candidate (BitRunners Neurolink, 6.5h at its rate, computed) and batchValue 0 at 19:11 say waiting may add little; compare the value of an earlier install with the value of the floor at the next verdict. Not computed yet. (3) Find where the cash went between the reads (capital_manager, stanek, ipvgo spends), since a swing this size is a bug or a leak until shown otherwise.
- What will be measured to decide: the multiplier read just before the next install (about 22:00) and just after it; minutes from each verdict to its install, split into graft hold, confirm and RAM refusal; the cash path between installs at a fixed cadence (pace history, every check-in).

## 2026-12-22 13:40 check-in: tactics review after the BN13 install (auto, the first since 12-20)

- Is the tactic working by the numbers? Yes for the install itself: the auto path installed at 13:32:45 with no home-RAM refusal (five refusals since 12-20 19:28), so no hand install was needed. The cost was the wait for the graft: the Gen V graft (12:20 to 13:31, $6.75B) held the verdict from 13:11 to 13:31, about 20 minutes of this cycle's +12.7%/h (computed). The cycle ran 07:12 to 13:33 (6.33h, computed; the last cycle was 6.0h). Eight augmentations were bought (plan about $29.0B, the sum of the plan's costs) against seven last cycle.
- Per-install gain: not yet measured. Pace before the reset: hacking multiplier 6.26 (exp 8.28, 13:13). The reset puts hacking at 2, so the post-install multiplier is only readable once hacking has regrown. The pace gate says +0.716 per install (x1.21) over six installs at 11.0h each (computed by pace.py, not measured).
- What else could be tried? (1) Graft timing: a graft that starts shortly before an install verdict delays the install by its own remaining time. Compare the graft's value (the advisor's graft row here: +1.0%/h) with the delay it causes to the install, cycle by cycle. Candidate: skip a graft that would finish after the install verdict is expected (the graft controller decides this; no change made). (2) The home-RAM blocker (request `IT/runner/requests/2026-12-21-bitburner-install-ram-blocker.sh`, no review yet): the refusal did not recur this cycle, so its cause is still unknown; keep it open, do not refile.
- What will be measured to decide: (a) the hacking multiplier read at the next install, against 6.26 here (the gate's +0.716 is computed, not seen); (b) minutes from each install verdict to its install, split into graft hold, confirm and RAM refusals (the `autoinstall:` log has the timestamps); (c) whether any RAM refusal recurs with the charger running.

## 2026-12-22 07:13 check-in: tactics review after the BN13 install (by hand, fifth time)

- Is the tactic working by the numbers? The hand install is the only path that has worked since 12-20: the auto command was refused on home RAM at 01:00 and 05:42 (five refusals since 12-20 19:28). The 05:41 verdict waited about 90 minutes for the auto hold to lapse and a person to act (verdict 05:41:59, hand install 07:12:52; computed). The 01:00 verdict waited 13 minutes (01:00:37 to 01:12). The install cadence is set by the RAM blocker and the hold, not by the gate.
- Cycle: 01:12 to 07:12 (6.0h, computed; the advisor's `cycleHours` 5.97). Gate by pace: hacking 468 of 2500 at 07:12; no multiplier read (no autosave of this cycle), so the per-install gain is not measured for this cycle. Seven augmentations were bought (the last install bought four); their effect is not in any number yet.
- What else could be tried? (1) The fix in `IT/runner/requests/2026-12-21-bitburner-install-ram-blocker.sh` (free the RAM in the install path, or stop the charger inside the install window). Still unreviewed; not refiled. (2) Let the auto path retry after a RAM refusal instead of holding 2h: a RAM refusal is not a stuck install. This needs a change to `tools/auto_install_mac.py`, so it is for a build session. (3) Keep the hand procedure: backup, approval, one reset per install; it has held each time.
- What will be measured to decide? The count after this install (38 to 45 expected; confirm from the readiness file or the save, not the status file alone); minutes from each `install` verdict to the reset; RAM refusals per cycle. If a RAM refusal recurs in the next cycle, the build request becomes the priority for Ken's review.
- Caveat: the install is read from `aug_install_status.json`. The readiness file had not refreshed at 07:13:22, so this review is provisional until the next check-in confirms the count.

## 2026-12-22 01:14 check-in: tactics review after the BN13 install (by hand, fourth time)

- Is the tactic working by the numbers? The install itself worked by hand: `aug_install_status` says installed true, four bought, no failures, after the charger was stopped (home free 163.9GB against 54.65GB needed). The automatic path did not: its 01:00 command was refused on RAM, the fourth such failure since 12-20 (19:28, 12-21 01:37, 07:43, 12-22 01:00). Each failure holds the auto path 2h and then a person (the agent) does the stop-and-install by hand. Pace before the install: hacking 400 at 4.54 (+0.41 since 11:12, through the outage), +0.645 per install at 11.0h each (computed). So the install cadence is set by the RAM blocker, not by the gate.
- What else could be tried? (1) The fix in the build request `IT/runner/requests/2026-12-21-bitburner-install-ram-blocker.sh`: stop `stanek_charge` inside the install window and let the manager relaunch it. It is waiting for Ken's go/no-go; nothing else is changed. (2) Lower the charger's home share (`chargeShare` 0.25 in `profiles/bn13/config/stanek_config.json`) so the install always has room: a live-profile change, so a build item, not a check-in change. (3) Keep the charger off while the verdict is `install`: the same as (1) with a longer window.
- What will be measured to decide? Whether the next automatic install after a charger stop succeeds (one `autoinstall:` line with no RAM refusal); the installed count re-read after this install (expected 38; still unverified); and the per-install hacking gain from pace.py (x1.23 estimated, not measured yet for BN13).
- Not changed in this check-in: the charger, the auto path, and the profile.

## 2026-12-21 09:12 check-in: tactics review after the BN13 install (by hand, third time)

Finding: the cycle ran 03:13 to 09:12, about 6.0h (computed). It bought three augmentations for $286.7M (the plan; cash about $508M before the call), so 30 -> 33. The auto path failed on home RAM for the fifth time since 12-20 10:01 (07:43 command, 07:53 FAILED, hold to 09:53). The install waited from the first `install` verdict (07:38 WAIT, 07:43 install) to the hand install at 09:12, about 1.5h (computed). The three augmentations are small value (the verdict said NEMEAN +0.0%/h as the "best next"), so the wait cost little here, but the pattern is the same.

Judgement: the hand path still works and the save confirms it (33 installed after the reset). The block is the charger holding home RAM. The RAM blocker build request (`IT/runner/requests/2026-12-21-bitburner-install-ram-blocker.sh`) has no review yet, so nothing has changed in code.

What else could be tried: unchanged from the 03:13 review (free home RAM in the install path, or cap the charger during an install window). Measure: count of `autoinstall: FAILED` lines (target zero) and minutes from the first `install` verdict to a confirmed install (target under 10). The pace.py gate per install is not yet measured for this install (readiness file not refreshed at 09:14).

## 2026-12-21 03:13 check-in: tactics review after the BN13 install (by hand, second time)

Finding: the cycle ran 21:13 to 03:13, about 6.0h (readiness `cycleHours` 5.99, computed). The install bought six augmentations for $1.6705B (plan cost), from cash about $1.685B. The auto path failed twice today on home RAM (01:37 needed 54.65GB; 01:47 FAILED), so the install waited 1h42m from its first `install` verdict at 01:31 to the hand install at 03:13 (computed). The pace.py gate reads +0.571 per install (x1.23) over three installs, down from +0.727 at 21:16. That is a cost to watch, not a verdict: the gate's inputs changed with the cycle mix (computed).

Judgement: the manual install path works (21:13 and 03:13, both confirmed by `resetAt`), but it costs a check-in's attention and up to 1.5h of cycle each time the auto path fails. The auto path has now failed on home RAM four times since 12-20 10:01 (12-20 10:01, 12:17, 19:28; 12-21 01:37, then FAILED at 01:47).

What else could be tried: (a) free home RAM in the install path (stop the charger just before `aug_install.js --install`; the manager respawns it after the reset, seen at 21:13 and 03:13); (b) cap the charger during an install window; (c) move the charger to another host (not available here). (a) is the smallest change and is in the live install path, so it needs a staged test first (`tools/stage.py bn13`, node --test), not a change at a check-in.

Measure next cycle: the count of `autoinstall: FAILED` lines (target zero); the time from the first `install` verdict to a confirmed `resetAt` move (target under 10 min); the pace.py gate per install (+0.571 now, +0.727 before; the difference may come from the cycle mix, not the tactic). Next install no earlier than about 07:13 (computed, gang minimum 4.0h).

## 2026-12-20 21:16 check-in: tactics review after the BN13 install (by hand)

Finding: the install took the BN13 installed count 8 -> 24 at 21:13 (run page, readiness file). It spent about $41.35B of $41.96B on the 15-name plan (readiness `installPlan` cost; computed). The cycle before it ran 00:40 to 21:13, about 20.5h (readiness `cycleHours`, computed). Three installs in this cycle failed on home RAM (10:01, 12:17, 19:28); each cost a 2h hold, and the 19:28 one left a cycle of advisor `install` verdicts waiting unused for about 2h.

Opportunity: the next auto install will hit the same RAM block while the Stanek charger holds home RAM. The fix is to free that RAM in the install path (or cap the charger during an install window). Gain: no 2h holds after an `install` verdict (about 2h of cycle per failure, measured as the FAILED lines in `runtime/autoinstall_mac.log`). Not built yet: it touches the live install path, so it needs a stage test and a dated note before any change.

Measure next cycle: the hacking multiplier gain per install at the next `install` verdict (pace.py gate, currently +0.727 per install over two installs); the count of `autoinstall: FAILED` lines (target zero); and whether the install path's RAM fix is needed at all, by logging `free` before each install.

## 2026-12-20 01:12 check-in: tactics review after the BN13 install

Finding: the 00:40 auto install took the BN13 installed count 2 -> 5 and the hacking multiplier 1.9 -> 2.07 (pace.py, computed); cash fell to about $2.4M from $42.2M (run page), the price of the three augmentations.

Opportunity: none new this check-in. Hacking (skill 48 of the 2500 target) is the stat that the BN13 target will be judged on; the gain per install is still one measurement. Measure next cycle: multiplier and cash after the next `install` verdict; set a target in `profiles/bn13/pace.json` once two installs are measured. Status: open.

## 2026-12-16 05:12 check-in: hacking-rate correction, BN9 run 1 cycle 15

Finding: the 03:12 rate (421/h) was a window that started at the post-install catch-up (01:10), so it overstated the steady rate. Measured from `runtime/metrics_log.txt`: about 150/h (02:50-03:10), 84/h (03:10-04:10), 79/h (04:10-05:10), all computed. The rate is falling as the level cost rises, so hacking is now the long pole for the World Daemon (the only open gate; Red Pill owned). The "about 08:10" ETA from 03:12 is withdrawn. At 79/h the 1943 levels still needed are about 25h (about 12-17 05:45 if the rate held; later as it falls).

Opportunity: the held study branch (`bn9-study-hashes`, 2.4x exp on the copy measurement; decision and build request at 03:12) is the lever that matters most at this rate. No change here; its rehearsal is the next step. Also unchanged: the player is on the university hacking course (since about 01:20), and no other hacking-exp source was compared this check-in.

Measure at the next check-in: levels per hour from `metrics_log` against 79/h. If the rate keeps falling, record it and check the study branch's timing against it. Status: open.

## 2026-12-16 03:12 check-in: study-branch decision, BN9 run 1 cycle 15

Decision on the held study branch `bn9-study-hashes` (the 01:12 review's open item). Both of its conditions hold (gang exists; hacking is the only open gate). Decided yes in principle: the 2.4x exp rate it gave on the copy measurement is the only lever on the last gate that is not an install. Not merged here: the branch changes `core/capital/hacknet_manager.js` and `hacknet_logic.js` (every node runs them), and its rehearsal on a disposable copy is longer than a check-in. Build request filed: `IT/runner/requests/2026-12-16-bitburner-bn9-study-hashes.sh` (merge with the flag off, after a rehearsal). The live switch waits for that.

Measured this check-in: hacking 3051 (01:10) to 3894 (03:10) with no install, about 421/h (computed): the post-install dip did not repeat, so the 01:12 question is closed. Next install's multiplier is still the check on the per-install model.

## 2026-12-16 build: study-hashes branch merged to main, flag OFF (rehearsal passed)

Requested by the 01:12 check-in. `bn9-study-hashes` merged cleanly (no conflicts); staged bn9 copy, 775 of 775 tests pass.
Rehearsal on three disposable copies (own ports, never the live game's; start save `saves/study-bn9-20261213.json.gz`, 30 min
each, rates over the last ~0.4 h after a 5 min settle; data in `docs/evidence/bn9-study-rehearsal-2026-12-16/`):

| copy | setup | hacking exp/h | study level | hash spend |
|---|---|---|---|---|
| c | default config (flag absent), player on crime | 8.1k | 0 | none |
| d | flag on, player not studying | 8.9k | 0 | none (reserve 0, status `buy:false`) |
| b | flag on, player studying (ZB Algorithms) | 221k (x27 vs c; 2026-12-13 copy measured x29) | 3 -> 9 (+3 cache) | bounded: hashes peaked 420 under capacity 512, reserve = next level's cost |

So: off by default (c); on only while the player studies (d vs b); spend bounded by `studyMaxLevel` and the reserve rule; the exp rise
matches the earlier measurement. Not measured: the copy's cash cost (b money 104m -> 61m over the run; c/d rose), the hacknet_manager RAM
(the final `mem` call timed out as on 2026-12-13), and any effect after an install.

**Left to the check-in (not done here):** the live switch. To use it: player_activity_config override `algorithms` at ZB Institute of
Technology (Volhaven) and `hacknet_config.json` `{"studyHashes": true, "studyMaxLevel": 20}`, pushed to the live game, then restart
hacknet_manager (no hot reload). Expect hash sales (about $1.4b/h in BN9) to stop while it runs; money matters little for the last gate
but the gang/install cash does. Nothing was installed, finished, switched or pushed to the live game.

## 2026-12-16 01:12 check-in: tactics review, BN9 run 1 cycle 15 (first check-in after the 00:58 install)

**Is the tactic working?** The install at 00:58:50 took 78 -> 79: The Red Pill alone (advisor: "nothing else of value in reach"). Backup ok; confirmed 00:59:59. The pill is now owned, so the World Daemon's only open gate is hacking 6000. The install's gain was small: the multiplier went 21.4 (23:12) -> 22.5 (01:10), x1.05, against the x1.23 the pace tool gives a batch install. The pace model's per-install gain holds for batches, not for a pill-only install. The advisor's choice was right on the numbers (no batch was waiting), so this is not a tactic failure. Gang: respect 38.0M -> 60.2M in 2h (in-cycle, computed); karma -349k, gate passed.

The open number is hacking after the reset: 3798 at 00:55, 1054 at 01:00, 3051 at 01:10 (metrics_log). The level came back about 2,000 in 10 min, faster than any rate in this run, so the dip is most likely a reading or reset artifact, not a loss. Not established. Do not use post-install levels as a rate until a second cycle shows the same.

**What else could be tried:** (1) The study branch `bn9-study-hashes` (one commit above main, 2026-12-13; hashes into Improve Studying; off by default; staged bn9 775 pass; not merged). The 2026-12-13 study put ZB plus 20 study levels at about 17% less multiplier than Rothman for the final hacking gate (computed from the study, not run live). Its own note says to turn it on once the gang exists and hacking is the open gate. Both now hold: the gang has 12 members, and hacking is the only gate left. This check-in did not turn it on: it changes the live profile, and it needs a staged-copy run and a check of the hash spend first. Next check-in: decide; if yes, rehearse on a disposable copy before the live change. (2) Buy augmentations with the cash the pill did not need: the advisor's candidate (Magnetism Amplifier, The Dark Army rep 8.1k of 15k) is not cash-ready; no change.

**What will be measured to decide:** the hacking level at the next read with no install (does it hold near 3050, or does it fall again, which would be a real loss); the hacking rate over 2h at multiplier 22.5 (not measured yet this cycle); the study branch's decision at the next check-in by its hash spend against its study gain (metrics `hashes` and `studying` in the run page). The next install's multiplier gain (batch, expected x1.2) is the check on the per-install model.

## 2026-12-15 21:12 check-in: tactics review, BN9 run 1, the cycle after the 20:49 install (first check-in after it)

**Is the tactic working?** The install at 20:49:04 took 71 -> 78 (seven augmentations; backup `saves/pre-install-auto-20261215-2047.json.gz` 23.7 MB, confirmed 20:49:04). The hacking multiplier read 17.3 at 19:12 and 21.4 at 21:12 (pace tool, from the save): x1.24, which matches the advisor's x1.23 per install assumption. Hacking 3014 (19:12 save) to 3087 (21:12 run page): +73 in 2h, about 36/h (computed), against 21/h in the 19:12 window. The install's multiplier effect is the likely cause of the rise; one window, not a rate to plan on. The advisor's wait for QLink ended in an install: its verdict was `install` ("nothing left worth waiting for") at 20:47, so the gang minimum was not the binding gate any more.

**What else could be tried:** (1) Daedalus join: the cash gate is open again. Cash was $953b at 19:12 and $265m at 21:12; the install batch's purchases took it (inferred from the install plan's cost, not split per purchase). Daedalus is not in the joined-factions list (9 factions; sleeves are off Daedalus). The route's Daedalus line still reads `done: true` with the money metric at $265m against $100b, so the route's done flag does not re-check cash; that is a route-code note, not changed here. (2) Idle sleeve on hacking training: six of eight sleeves are on Heist (money) and one on Tian Di Hui security work; the 19:12 question is still open. (3) Measure the hacking rate at the next check-in against 36/h.

**What will be measured to decide:** cash from $265m toward $100b at the in-cycle rate (computed later from two reads, not a planning rate); the hacking rate over the next two hours against 36/h; the sleeve question by reading the sleeve tasks and hacking exp per hour before and after one sleeve moves to hacking training; the next install's multiplier against x1.23. Review again at the first check-in after the next install.

## 2026-12-15 09:12 check-in: tactics review, BN9 run 1 cycle 14 (first check-in after the 07:29 install)

**Is the tactic working?** The install at 07:29:27 took 64 -> 71 (seven augmentations; backup ok, confirmed 07:30:35). The verdict read `install` from 07:02; the SPTN-97 graft held it to 07:28:30, so the hold cost about 27 minutes for +2.6%/h (computed). That is much cheaper than the hour the 02:11 graft hold cost for +0.2%/h, so the graft guard proposed on 03:12 would have saved little here. The save shows the multiplier going 12.2 (07:12 read) to 17.3 (09:12), a x1.42 jump from one batch, more than the advisor's x1.23 per install. Hacking after the reset: 8 at 07:30, about 1,200/h at 07:40, 2255 at 08:00, 2503 at 09:10, so about 210/h over 08:00-09:10 (computed). The early rate fell and the cause is not known. Cash: $0 at the reset, $22.2b at 09:12, and hacking income about $90b/h over 09:00-09:10 (computed). The Daedalus cash gate is the binding one now, and the advisor's wait is for the 4h gang minimum (2.3h more), not for cash.

**What else could be tried:** (1) Measure the gang-minimum wait against the value it buys: the batch value is 0.076 now against a 0.046 average (advisor, 09:08). If the join takes the cash first, the next install may come before the 4h minimum with no cost; decide at the next install, not before. (2) Find out which targets the hacking income comes from as the level rises (the income ramp is likely richer servers, not verified). (3) Keep the cash-limited augmentations (Unstable Circadian Modulator, Graphene Bionic Arms Upgrade, BitRunners Neurolink) in view for the batch after the join.

**What will be measured to decide:** the time cash reaches $100b and the join (about 10:10 at the in-cycle rate, computed; not a plan); the hacking rate over the next two hours against 210/h; the multiplier after the next install (the x1.23 assumption against the measured 17.3 jump); and the advisor's batch value at the next install. Review again at the first check-in after the next install.

## 2026-12-15 03:12 check-in: tactics review, BN9 run 1 cycle 13 (first check-in after the 02:11 install)

**Is the tactic working?** The install ran at 02:11:26 (58 -> 63, backup ok, confirmed 02:12:26). The verdict came at 01:11, so the install waited about an hour. The SmartJaw graft (about $8.25b, 1.35h) held it to 02:10, and the 300 s confirmation ran after that. The verdict's named gain was tiny (Graphene Bionic Arms +0.2%/h), so the hour bought little. This is the second graft hold this week with a small gain (the Black Hand graft held 06:49 to 07:57 on 14 Dec, +0.6%/h). Cycle 12 lasted 5h03m (21:08 to 02:11, computed). The gang floor was not the binding gate this time. Cash: $12.7b/h in-cycle over 23:11 to 01:11 (computed; includes the graft's $8.25b), then the install took it to $0.9b.

The hacking side is the open number. The level was 1139 at 23:11 and 1264 at 01:11 (about 62/h, computed), then 1216 (save) / 1221 (run page) after the install. A fall of about 45 across an install was not expected and is not explained. Until it is, do not read the post-install level as a rate.

**What else could be tried:** (1) Graft guard against small-gain installs: a graft in progress delayed the install by about an hour for a +0.2%/h candidate. Test: log, per install, the graft hold minutes and the verdict's candidate gain; if the gain stays under about 0.5%/h while the hold runs past 30 min, the guard could skip the wait. This is an auto_install rule change, so it is a proposal for Ken, not a change made here. (2) Hacking work versus BitRunners work between installs (open since the 14 Dec review; no measured test yet). (3) Cash for Daedalus is binding ($100b at $0.9b now), but hacking is still far from 2500 (1221), so no hold is due.

**Measured to decide:** (a) cycle 13's level rate: reads at 03:12, 05:12 and 07:12 (the first read is inside the post-reset burst; compare the rate from the second read on); (b) the level drop across the install (save before and after, next install); (c) the cash rate at the next two check-ins against $12.7b/h; (d) the gang respect field (run page 44.9M, readiness file separate); (e) for the graft guard, the hold minutes and the candidate gain at each install.

## 2026-12-14 21:12 check-in: tactics review, BN9 run 1 cycle 12 (first check-in after the 21:07 install)

**Is the tactic working?** The install came when the verdict allowed it: the hold from 18:50 (lost to the game close at 18:51) ended at 21:01, the verdict `install` returned, and the 300 s confirmation ended at 21:07:34 to 21:08:44 (installed 52 -> 58, backup ok). The gang minimum (4h) set the length of the cycle, not the rep gate: the floor passed at about 18:05 but the install was held by the lost attempt. Cycle 11 lasted 7h02m (14:06 to 21:08), so the lost attempt cost about an hour of cycle time (computed). Cash was about $9.4b/h over 20:45 to 21:05 (computed, metrics log), the best cash rate so far (cycle 10 about $7b/h). The install took the cash to $3.1m.

The hacking side: the level rate was 83/h between 17:11 and 19:12 and rising (62/h before that), but there is no read between 19:12 and the reset, so the pre-install level rate of this cycle is not measured. After the reset the level is 125 at 21:12 (the save reads a post-reset burst again; no rate yet). The multiplier moved 6.42 -> 8.57 at this install (x1.19 per install, pace).

**What else could be tried:** (1) Daedalus cash hold, still deferred. Its trigger (start the hold when hacking is within about 300 levels of 2500) is not met: 125 of 2500 after the reset, so the hold is not worth its delay. (2) BitRunners work versus hacking work between installs: not tested this cycle (the player was on Grafting, then Heist); the test is still open for the next cycle. (3) Gang respect: the run page reads 29.95m now and 46.4m at 19:12 (about -36%, computed). Not explained; resolve before any tactic that uses respect. (4) Auto install's hold on a lost attempt: the 18:50 install was lost to a game close, so the next hold rule should be read as a cost of about one hour when the game closes during an install; this is a finding, not a fix.

**Measured to decide:** (a) cycle 12's hacking level rate at 01:12 and 03:12 (the post-reset burst will flatter the first read; compare the rate at 03:12 with the 83/h pre-reset rate, not with the first read); (b) the cycle 12 install time against the 4h gang floor (about 01:08, computed) and whether the rep gate or the floor binds; (c) the cash rate at each check-in, against $9.4b/h, to see whether the best cycle's cash rate holds; (d) the gang respect field against the readiness file, still open.

## 2026-12-14 15:12 check-in: tactics review, BN9 run 1 cycle 11 (first check-in after the 14:05 install)

**Is the tactic working?** The install ran when the advisor allowed it: the verdict turned `install` at 14:00:03 (the 13:12 read gave 48m to Neural Accelerator, computed 14:00), the 300 s hold ended at 14:05:48, and installed went 44 -> 51 (backup ok, confirmed 14:06:57). Cycle 10 lasted 6h07m (07:58 to 14:05), against 5h10m for cycle 9. The rep gate set the length, not the 4h floor: the floor had passed by 11:12 and the wait after it was Neural Accelerator's rep gap (34.7k at 43k/h at 13:10). Cash: about $7.0b/h over 11:00 to 14:00 (computed, metrics log), the best measured cash rate so far (cycle 7 about $4b/h; cycle 6 about $0.6-1.4b/h). The install spent all of it ($30.35b at 14:00 to $7m at 14:30), so each install restarts the cash gate for Daedalus.

The hacking side is the weak number. The level rate in cycle 10 was about 22/h (616 at 11:00 to 683 at 14:00, computed), against about 70/h in cycle 9's hacking-only window (07:12 to 09:12). The player was on BitRunners rep work (hacking work for Neurolink's rep) for most of the cycle. After the reset the level read 494 at 14:30 and 624 at 15:10; that 40-minute rate is a post-reset burst, not a rate.

**What else could be tried:** (1) Cash hold for Daedalus, deferred with a trigger. At about $7b/h, $100b takes about 14h of income with no install, so a hold is only worth its cost when hacking is close to 2500: 627 of 2500 at 22/h is about 85h away (computed). A hold now only delays the multiplier (+0.47 per install). Trigger: start the hold once hacking is within about 300 levels of 2500 (about 14h at 22/h, computed). (2) BitRunners work versus hacking work between installs. The rep work buys Neurolink (advisor value 0.19; rep gap 843k at 72k/h, about 11.7h, computed) and costs most of the level rate (22/h against about 70/h). Test: at 17:12 and 19:12 read the level rate and the rep gap; if the rep gate is still far at the 4h floor (18:05), try hacking work for the last hour before the install and compare the install time and the level gain. This is a trade, not yet measured. (3) Gang respect: the run page reads 36.8m and the readiness file 2.06m; the install gate reads the readiness file. Resolve before any tactic that uses respect.

**Measured to decide:** (a) the hacking level rate on BitRunners work at 17:12 and 19:12 (22/h now); (b) cycle 11's install time against 18:05 (the 4h floor) and whether the rep gap or the floor binds; (c) cash at each check-in, to see whether the cycle's rate holds near $7b/h and when the Daedalus hold trigger (about 2200 hacking) is reached; (d) the two money fields at 15:11 ($144.7m run page, $163.0m readiness) and the two gang respect fields, both still open.

## 2026-12-14 09:12 check-in: tactics review, BN9 run 1 cycle 10 (first check-in after the 07:58 install)

**Is the tactic working?** The install ran at 07:58:34 (37 -> 44, +7; backup ok). Cycle 9 lasted 5h09m (02:49 to 07:58), against 4h06m for cycle 8. Most of the extra time was the graft guard: The Black Hand graft ran from 06:36 (price $1.65b), the advisor's `install` verdict at 06:49 waited for it, and the install ran at 07:57:25 when the graft finished (about 68 min, computed from `runtime/graft_status.json`). The graft added the one valued augmentation the install carried (advisor: +0.6%/h, under the cycle's +17.7%/h), so its timing cost about an hour of install clock for a small gain. The hacking side is the good news: hacking 363 at 07:12 to 503 at 09:12, about 70 levels/h (computed), against 17/h during the graft window and 97/h at 03:12 to 05:12. The 03:12 question (does the player's time, not cash, set hacking?) is answered in part: hacking climbs fast when the player is not grafting.

**The cash side, measured:** the cash before the install ($13.52b at 07:11) went to queued augmentations and the graft, and the reset left about $0. `runtime/metrics_log.txt` reads $12.6m at 08:40 and $92.9m at 09:10 (about $161m/h over 30 min, computed; the first half hour after a reset is not a rate). The run page read $83.1m at 09:11:45 and the advisor read $36m at 09:10:35: the readings disagree within minutes, not resolved.

**What else could be tried:** (1) Cash is now the binding Daedalus gate, not hacking. Daedalus needs $100b; cash is about $0.1b. At the pre-install rate (about $4-5b/h, 05:11 to 07:11) that is roughly 20-25 h; at $161m/h it is about 26 days. Test: whether cycle 10 climbs back toward the pre-install rate. If not, a cash hold (the BN8 `endgame` logic, staged first) is the next thing to test. (2) The graft guard: a graft bought while an install verdict is `wait` delays the next install by its full length. Test: when a graft is due, buy it right after an install rather than in the middle of a cycle, and measure the install clock. (3) The advisor's next install is now faction-limited: the verdict reads `wait`, 2.7h for the gang minimum and "waiting to join Daedalus"; the next candidate is Magnetism Amplifier (The Black Hand, $250m, rep 988 of 15,000 needed). Test: rep per hour on The Black Hand work at the next check-in, which decides whether the next install is the gang clock or the rep clock.

**Measured to decide:** (a) cash at 11:12 and 13:12 from `runtime/metrics_log.txt`: does the cycle's rate rise past $1b/h? (b) the advisor's verdict at 11:12 (the 4h gang minimum should pass about 11:54, computed from its 2.7h): install, or still waiting on The Black Hand rep? (c) hacking 503 toward the Daedalus 2500 gate at about 70 levels/h (about 28 h, computed, not a forecast). (d) the gang respect fields still disagree (run page 12.66m, readiness file 1.89m); resolve before any tactic that depends on respect.

## 2026-12-14 03:12 check-in: tactics review, BN9 run 1 cycle 8 (first check-in after the 02:48 install)

**Is the tactic working?** The install timing: cycle 7 lasted 4h05m (22:43 to 02:48), the 4h gang minimum (earliest 02:43), against 4h09m for cycle 6. The rep gate was already met at 01:11 (gang respect 1.80m against 1.75m needed), so the 4h floor was the only thing holding the install for about 1.5h of waiting (computed). The cash side is working better: cash before the install was $7.49b at 02:40, against $2.57b at 22:30 before cycle 6's install (about 2.9 times, from `runtime/metrics_log.txt`). The late-cycle rate rose from about $1.2b/h (21:35 to 22:30, cycle 6) to about $4.1b/h (02:10 to 02:40, cycle 7), computed; the cause is not split yet (darknet, gang and crime are all candidates). The World Daemon side moved: the multiplier is 3.17 (hacking_exp 3.62) after five installs, up from 2.77. Hacking ran from base (27 at 22:55) to 301 before the reset, and from base again to 135 at 03:11. The Gate line gives 22 installs (114h) compounding, 129 installs (669h) linear (computed).

**The open gap, and the one that matters most now:** the Gate line covers World Daemon hacking 6000 only. The Red Pill path has two more gates, both unmet: Daedalus needs hacking 2500 (135 now) and $100b in cash ($5.8m now; route rows in the run page). BN9 has no endgame block (`profiles/bn9/config` has none; metrics `endgame` is null), so every install spends the cash the cycle has earned: cycle 7's $7.49b went to $5.4m by 03:10. This is the failure that stalled BN8 ("stuck, not slow", 2026-12-10): the cash gate cannot be reached while each install spends it. The advisor's reason also reads "waiting to join Daedalus". Not changed in this check-in.

**What else could be tried:** (1) Hold for cash: from 30 installed, hold installs while the $100b gate finishes no later than after an install. The BN8 logic exists in core (`core/player/endgame_logic.js`, bn8 config `endgame`). Switching it on for bn9 is a live-profile config change, so it needs a staged test first (`node --test` in build/bn9). The next install cannot come before 06:48, so the decision and the test fit the next check-in. Each hold delays multiplier growth, so measure both sides. (2) The 4h gang minimum now sets the cycle length (4h05m), not the rep. A shorter floor trades installs per hour against hacking level per cycle; measure the hacking peak before each install before changing it. (3) Respect at ascensions: the 19:12 hypothesis ("respect falls at each ascension") does not hold as written. Respect fell at the ascensions of 01:35, 02:05, 02:30, 02:50 and 02:55 (0.9 to 2.7m each) and rose at those of 00:50, 01:20, 01:55 and 03:10 (computed from the metrics log). The sign varies; the cause is open.

**Measured to decide:** (a) cash at each check-in until $100b, and the rate of the next finished cycle (is $4b/h a spike or the new level?); (b) hacking from base each cycle toward the Daedalus 2500 gate (135 at 03:11; the level rate at the next check-in); (c) the install time against the 06:48 floor, and whether the advisor's reason still cites Daedalus; (d) respect and the ascension times in the metrics log, to test (3) on the next cycle's ascensions.

## 2026-12-13 23:12 check-in: tactics review, BN9 run 1 cycle 7 (first check-in after the 22:43 install)

**Is the tactic working?** The install side: cycle 6 lasted 4h09m (18:34 to 22:43), against 4h31m for cycle 5 and 5.9h in the Gate estimate; installed 28 -> 32 by the auto install (backup ok, confirmed 22:43:23). Cash in cycle 6 measured from `runtime/metrics_log.txt`: $1.9m at 18:45 to $2.16b at 22:15, about $0.6b/h over 3.5h (computed; the samples are five-minute reads, not a finished income total). Cycle 5 gave about $0.55b/h on the same method (computed), so the cash engine is steady, not improving. The karma gate passed (-74.8k vs -54k). The World Daemon side: the multiplier is 2.77 (hacking_exp 2.96) after the install, up from 2.54; hacking restarted from base at 22:43 and read 98 at 23:11. That is far from 6000; the Gate line gives 24 installs and about 129h compounding, 145 installs and 778h linear (computed). The one unexplained reading now: cash fell from $4.1m (22:59) to $3.5m (23:10) with no augmentation queued, so it is spending, not income; the source is not read yet (gym or gang gear are the likely ones, not measured).

**What else could be tried:** (1) The gang minimum is the install's clock: the advisor says `wait` for 3.5h more (min 4h, earliest about 02:43, computed). Reading the 4h minimum against the measured gang respect would tell whether it is the constraint or a habit. Respect read 7.96m now against 3.40m at 21:11, so the gang's rep is not short of time. (2) Cash spending right after the reset: find which controller spends the $0.6m in 11 minutes (the spend ledger, `runtime/spend_history.jsonl`, rather than the run page) before a cycle starts with less cash than it earns.

**Measured to decide:** (a) the cash trend from 23:10 to the next check-in (falling again means a spending leak, not income); (b) the advisor's reason at 01:12 and 03:12 (the 4h gang minimum should pass at about 02:43); (c) hacking at base level after this reset: 98 at 28 min, to read at the next check-in for a rate (no earlier cycle-start reading to compare). The respect-per-ascension question from 19:12 is still open and unchanged.

## 2026-12-13 19:12 check-in: tactics review, BN9 run 1 cycle 6 (first check-in after the 18:34 install)

**Is the tactic working?** The cash side is: the first full cycle measured from `runtime/metrics_log.txt` gives about $1.4b/h in the last 1.4h before the install (money $0.53b at 17:00, $2.48b at 18:25), compounding from $4m at 14:20 (computed). That is far above cycle 4's 15-minute reading, so the cash engine works. The install side: cycle 5 lasted 4h31m (14:03 to 18:34), shorter than cycle 4's 5.3h and the Gate's 5.9h estimate, and took installed 24 -> 28. The World Daemon side: the multiplier rose 2.14 -> 2.54 with the install, but the reset put hacking back to base (226 at 18:25, 27 at 18:50, 149 at 19:11), so the level target of 6000 is still far off. The karma gate passed (-68.0k against -54k). The weak part is gang respect, which gates the advisor's `wait` (below).

**What else could be tried:** (1) Ascension cadence. The metrics log shows respect falling at each gang ascension (1.30m -> 0.92m -> 0.66m -> 0.34m across four ascensions, 15:34 to 15:52; 1.27m -> 0.52m across 18:42 to 18:54). If each ascension costs respect, our own ascensions are slowing the gang rep that the advisor waits for. Test: one cycle with ascensions paused while the gang nears the next augmentation's rep requirement, then compare respect gain rate (`respectGainRate` in metrics, 99/h now) and the install time. That is a change to the live gang controller, so stage and test it first. (2) Confirm the mechanic with one direct game read of gang respect before and after one ascension (game_terminal, gang page). (3) The 4h gang minimum is a floor on the install time, not rep; the rep gate is the one to shorten.

**Measured to decide:** (a) the cycle-6 cash rate over the full cycle (the first sample of this cycle should land near 22:30); (b) respect against the ascension count at each check-in: if the drop recurs with no ascension, the ascension reading is wrong; (c) hacking from base after the reset: 27 at 18:50 to 149 at 19:11 is about 6 levels a minute, far above the 8 to 26 levels/h of earlier cycles. Check whether that holds or is a post-install burst before using it as a rate.

## 2026-12-13 15:12 check-in: tactics review, BN9 run 1 cycle 5 (first check-in after the 14:03 install)

**Is the tactic working?** The install side is: installed 16 -> 24 at 14:03 (auto install, backup ok), cycle 4 lasted 5.3h (08:46 to 14:03), against 6.1h for cycle 3 and 5.9h for the Gate estimate. Gang-first's karma gate is still passed (-61.8k vs -54k). The World Daemon is not closer by much: hacking 163 at 15:11 (176 at 13:12, before the 14:03 reset) against 6000; the multiplier is 2.14, up from 1.98 at 11:11. Cash is the weak number. The run page's cash after the install is $13.8m (15:11:45), and the readiness file reads $23.5m at 15:11:53; the metrics log shows $14.3m (14:55), $17.9m (15:00), $20.2m (15:05) and $15.3m (15:10). Those samples move with purchases, so the net rate this cycle is not measured yet. The 13:12 entry's "about $1b/h" came from the run page's 3.45b-at-13:05 read and was not confirmed by the metrics log; treat it as unconfirmed. Most of the cash drop from $3.61b (13:11) to ~$14m is the augmentation batch bought before the 14:03 install (the run's augmentation spend rose to $12.27b).

**What else could be tried:** (1) Log the cash rate from `runtime/metrics_log.txt` over the whole cycle (income total minus spend lines), not from two run-page samples. (2) The advisor's next candidate is Bionic Arms (value 0.026, repGap 62k at 546 rep/h, ~114 h, computed), and the readiness verdict is `wait` for 2.8h more; the rep path, not cash, is the limit for the next install. (3) The 14:01 install was taken at `install now: best next Bionic Arms adds +0.0%/h` (verdict install). The batch was already bought, so the install followed the purchases; that is not a new tactic, but the rule should be checked at the next install.

**Measured to decide:** (a) the cycle-5 cash rate from the metrics log at the next check-in; (b) the gang respect, which read 1.81m on the run page now against 72.4k at 13:12 and 22.3k at 11:11 (the field has changed meaning or the gang is growing very fast; unresolved); (c) hacking per hour at base level, compared with cycle 4 (about 62 levels/h at 09:12 to 11:11, which will fall as the exp per level rises).

## 2026-12-13 09:12 check-in: tactics review, BN9 run 1 cycle 4 (first check-in after the 08:45 install)

**Is the tactic working?** The karma leg is: the gang passed -54k (-54.9k at 09:10), so gang-first has finished its first gate. Cash is not yet measurable: the reset took money to $0.85m at 08:55, and the rebuild to $2.11m at 09:10 is about $5m/h over 15 minutes, too short to compare with cycle 3's $0.9b/h. The World Daemon is no closer: hacking restarted at 22 after the reset, of 6000 needed, so cycle 4 starts from the same place as cycle 2 did. One thing does not fit: gang respect fell from 10.07k (07:10) to 6.41k (09:10) with one more member, which the gang's own growth should not do. It may be a reading (the run page's field) or a real loss; treat it as unexplained until the next check.

**What else could be tried:** (1) Read the gang's respect and income from the game directly (game_terminal, gang page) to settle whether the 36% drop is real. (2) Check whether the cash drop was the pre-install augmentation purchases: compare the spend log with the augmentation queue at 07:10 (the spend log records no augmentation purchases, so this needs the game's own record). (3) The advisor's next install is 3.6h away (gang cycle minimum), so the cash rebuild is the next thing to measure, not a new tactic.

**Measured to decide:** (a) the gang's respect at the next check-in (a drop again means a fault, not a reading); (b) the cash rate over this cycle, measured at each check-in from the metrics log (the first cycle-4 rate); (c) hacking per hour at base level, compared with cycle 3's 8 levels/h, when it has two samples.

## 2026-12-13 03:12 check-in: tactics review, BN9 run 1 cycle 2 (first check-in after the 00:50 install)

**Is the tactic working?** On the measured gates, yes; the World Daemon, no, and it is not close. The 00:50 install took installed 7 -> 10 (three augmentations, about $0.1b). Karma went -16.6k (23:12) -> -46.2k (03:10): -7.5k/h measured, which sits between the study test's gang-first rate (-8.5k/h) and the study rates (-5.5k/h), so gang-first is running as tested. The Slum Snakes gate (-54k) is about 1h away (computed). Net worth $17.2m -> $35.1m in 4h, in-cycle (no finished cycle, no rate to compare yet). Hacking went 59 -> 86 (about 6.8 levels/h, computed); at that rate hacking 6000 is hundreds of hours away, which agrees with the 01:20 study: the World Daemon depends on augmentations and NeuroFlux, which the gang funds.

**What else could be tried:** (1) nothing new until the gang exists: its income per hour is the first measure of BN9 money that we do not yet have. (2) The hashes-to-study branch (`bn9-study-hashes`) stays off; it is an endgame lever for the final hacking gate only. (3) Installs: the advisor's next batch is Cranial Signal Processors - Gen I (70m, value 0.05); cash, not the tactic, sets when it comes (computed 65.6h at the advisor's rate).

**Measured to decide:** (a) the karma crossing of -54k and the gang's first income per hour (next check-in); (b) the hacking multiplier, which the run page or pace cannot read in BN9 yet (the pace ALERT is that gap), so the World Daemon's distance stays a level-rate estimate; (c) net worth ln rate once a cycle finishes (next install).

## 2026-12-13 01:20 build session: BN9, study vs gang-first (Ken's question); decision: keep gang-first

**Question (Ken, 2026-12-13):** hacking went 1 -> 76 in 7h with the player on Homicide; BN9 cuts script hack exp to
x0.05 but not class exp. Is hacking faster with (a) the player studying, (b) studying plus hashes on Improve Studying,
than (c) gang-first, and which reaches the World Daemon (hacking 6000) sooner?

**Measured** (three disposable copies of the 00:13 live save running side by side, 0.73h each; docs/evidence/bn9-study-2026-12-13/):

| plan | hack exp/h | karma/h | cash/h |
|---|---|---|---|
| c gang-first (as live) | 8.7k | -8,537 | +$1,020m |
| a ZB Institute Algorithms | 104k | -5,469 | +$987m |
| b ZB + study hashes (level 12, x3.4 after 50 min) | 255k | -5,641 | -$37m (hash sales nearly all to study) |

**Modelled** (computed, model.py): from karma -30.7k, the gang (-54k) comes in 2.7h (c), 4.3h (a) or 4.1h (b), so
study delays it about 1.5h. Hacking after 8 more hours: c 128, a 187, b 209, all of which is wiped at the next install. Hacking 6000 needs a
hacking multiplier of about 29-35 (today 1.56) whatever the exp source; below about 25 it takes thousands of hours. The
World Daemon is therefore decided by augmentations and NeuroFlux, i.e. money and reputation, which in BN9 come mainly from the gang.
Hash sales are about $1.4b/h, crime is cut, and hacking money is about 1/1000; BN10 run 3's gang made $5-10b/h a few cycles in.

**Decision:** neither study plan is faster to the World Daemon (the bar was at least 15% shorter). Both are slower by
the gang delay, and (b) also gives up about $1.1b of hash sales per 50 min. Nothing changed live.

**For later (the endgame lever):** in the final hacking-gate cycle, ZB plus 20 study levels needs about 17% less
multiplier than Rothman, the profile's study venue (M28.8 vs M34.5 for hacking 6000 in 24h; about 18 NeuroFlux levels), and Rothman gives about
1/6 the exp per hour. The hash-to-study code is built and tested on branch `bn9-study-hashes` (hacknet_config `studyHashes`,
default off). **Measure to decide:** once the gang exists and the open gate is hacking (Daedalus 2500, then 6000), turn it
on with player_activity_config `university` "ZB Institute of Technology" / `universityCity` "Volhaven" and compare
exp/h against faction work.

## 2026-12-12 21:18 check-in: tactics review, BN9 run 1 cycle 1 (first after the 21:14:58 install)

**Is the tactic working?** Too early to judge by the numbers: one reading after the reset (7 augmentations; cash -$162k at 21:16 and falling; no net-worth rate yet). What is measured: the install itself bought six augmentations for about $4.9b, and the advisor's next verdict is not re-read since the reset. The earlier problem was a refusal from a stale stock file, not the tactic.

**The open problem:** the gym run (defense 3 -> 30 for the Slum Snakes route) is the likely cash drain (`class` spend +$250k in 5 min). Income now comes from crime and hacking, which the controller has paused for the gym. Whether the gym pays for itself is not measured.

**What else could be tried:** (1) hold the gym until cash is positive, then train; (2) do the Slum Snakes defense training at a cheaper gym or on crime while it earns. Decide by measurement: cash trend and net-worth rate over the next two check-ins (21:18 to about 23:30). If cash stays negative after the gym's target is reached, the gym rule is the cause. Not built here: the gym rule lives in the live profile (profiles/bn9), which a check-in does not change.

## 2026-12-12 13:12 check-in: tactics review, cycle 16 (first after the 12-11 12:41 install)

**Is the tactic working?** The gates for count (37/30) and hacking (4238/2500) are met; the open gate is cash (net worth $2.26b of $100b). The endgame tactic (hold installs, pill, then finish) is in place, but the finish is blocked by SQLInject.exe (the only missing port program). Measured: net worth ln 0.9/h in this cycle since the install (pace, computed, in-cycle, not a finished cycle). At 0.9/h the target is about 4h away; at the configured 0.3 it is about 12.8h away. Config `cashGrowthPerHour` 0.3 unchanged: the rule compares finished cycles only.

**What else could be tried:** buy SQLInject.exe outright at $250m once cash allows (capital_manager already buys TOR and the five openers after the pill; the createProgram route in player_activity_controller is the one running now). Creating it is the slower path; both are already in the build, so no new change now.

**Measured to decide:** (1) when SQLInject.exe lands on home (game_terminal `ls -g exe`), whether the preflight passes and the finish runs; (2) at the next install, the finished-cycle cash rate against 0.3 (adjust the config if they differ by more than 0.05).

## 2026-12-10 21:15 check-in: tactics review, cycle 12 (first after the 17:45 install)

**Is the tactic working?** Too early for the new one: it merged at 20:00, after the 17:45 install. The cycle that ended
at 17:45 (7.7h) grew cash at ln 0.29/h; this one reads 0.29/h at 21:11 (advisor's `cashGrowthMeasured`, includes the
18:56-20:01 closure). Config `cashGrowthPerHour` 0.3 matches, unchanged. Count went 23 -> 26.

**Flaw found:** `countGateInstall` would have installed as soon as net worth reached $1.2b (observed in the live
logic on the live offers; $665m at 21:11): four value-0 fillers, count 30, hacking multiplier unchanged at 5.88.
BitRunners Neurolink and ENM Core V2 would then need another whole cycle. Computed at ln 0.34/h: fillers first,
~1.7h + ~11.4h to afford both after the reset = ~13h; one batch (both + 2 fillers, $12.5b) = ~8.6h. About 4h saved.

**Choice:** `countGateInstall` false (bn8 config, live 21:12). The normal advice installs; aug_install.js still adds
fillers to the same batch. **Risk:** the advisor may install Neurolink without V2; then V2 costs a further cycle.

**Measured to decide:** at the next install, that it holds Neurolink (and V2), the count after it, the hacking
multiplier (target ~7.3), and hours from 17:45 on 12-10.

## 2026-12-10 build session: BN8 end game, tactics review and phase switch

**Is the tactic working?** No. 10 installs in 46h, one every ~4h, each resetting cash to $250m and exp to 0; the
Daedalus join needs 30 installed, $100b CASH and hacking 2500 in one cycle, so it could never happen. The 23
"healthy" check-ins checked plumbing, not progress.

**Measured (observed: runtime/run_page_samples.jsonl, metrics_log.txt; cycles of 3h+):** cash at the end of each cycle
(after the pre-install sale) over the $250m start, as ln growth per hour: 0.29 (3.6h, $714m), 0.385 (12.4h, $29.8b),
0.23 (8.3h, $1.63b), 0.58 (4.3h, $3.06b), 0.58 (4.1h, $2.70b), 0.29 (7.7h, $2.36b); median 0.34. Correction: chat's
"$1.9b in the 12h cycle" read cash alone; net worth was ~$30b (the trader keeps ~90% in one or two stocks). No sign
of flattening up to $30b; above that unmeasured. Hacking exp per hour (all scripts plus faction work): ~9.5m/h at
multiplier 4.52 (cycle 23, steady 1-7.7h); 7.4m/h in the first hour at 5.88 (cycle 26). Hacking level multiplier
(from level and exp): 1.45, 1.54, 1.80, 2.03, 2.13, 2.37, 2.40, 3.98, 4.10, 4.14, 4.52, 5.88 by install.

**Model (computed; core/player/endgame_logic.js, level = m x (32 ln(exp + 534.6) - 200)):**
- Hacking 2500 needs exp e^((2500/m + 200)/32): 3.0e8 at m 5.88 (~32h at 9.5m/h), 2.3e7 at m 7.3 (~2h).
- The next batch, BitRunners Neurolink (hacking x1.15, exp x1.2) + ENM Core V2 (x1.08, x1.15) + fillers to 30
  (game bundle), takes m from 5.88 to ~7.3 and the exp rate x1.38. So after that install, cash is the long gate:
  $250m -> $100b is ln 400 = 6.0, about 18h at 0.34/h (10h-26h over the measured range).
- Hacking 3000 for the World Daemon at m 7.3: ~2.0e8 exp, ~16h at ~12m/h, in the cycle after The Red Pill.
- The Red Pill: 2.5m rep, by donation $2.5t / faction_rep mult; aug_install's donation share is 0.25 of cash, so net
  worth must reach ~4x that (~$5t-$7t, ~13h more at 0.3/h). Untested; see "next" below.
- Rough path from the next install: ~18-20h to join, ~13h to the pill, ~16h to hacking 3000: World Daemon in ~2 days
  (computed, wide error), against never under the old tactic.

**Choice (made, live after the merge):** the phase switch in endgame_logic.js. Installs go on below 30; from 30, hold
while both gates finish no later this cycle than after an install (+0.5h slack); in Daedalus, hold until The Red Pill;
sell shares at the gate (net worth >= $102b and hacking >= 2500). 4S moved from $75b to $125b net worth so its $25b
does not land just below the cash gate. Cash growth in the rule is a config value (0.30, under the median) that the
check-ins compare with `cashGrowthMeasured`.

**What else could be tried, and what will decide it:**
- Red Pill donation share: let the pill's donation use most of the cash (an install resets it anyway); would save
  ~ln 4 / 0.3 = 4.6h. Decide after measuring faction_rep mult and Daedalus rep/h from work once joined.
- 4S data at $125b: does it raise ln growth/h above ~0.35? Measure net worth per hour before and after the buy.
- Trader concentration: it holds 1-2 stocks; at $100b+ price impact may flatten growth. Measure ln growth per hour by
  net worth band in metrics_log (`netWorth`, every 5 min, new).
- MCP RAM only earns exp in BN8 (script money 0): a weaken-only exp mode (entry below) matters less once m is 7.3.
- Sleeves (tested and enabled, docs/evidence/bn8-tactics-2026-12-10/): all 8 sat idle all node. In a copy, one
  sleeve per faction on hacking work gave ~190-210k rep/h each (BitRunners 522k/h with player + sleeve, against
  ~278k/h for the player alone), ~5% more player hacking exp, no cash. Now profiles/bn8/sleeve_faction_work.js.
  Measure live: BitRunners rep/h this cycle against 278k/h, and Daedalus rep/h once joined (it cuts the pill's
  donation).

## 2026-12-10 BN8: hacking 2500 is likely the slow gate; MCP RAM earns only exp

- Finding: script hack money is x0 in BN8, so MCP's hack/grow work is worth only its exp. At 15:11 hacking was 1659 on about 50m exp this cycle (multiplier about 4.5); at that multiplier level 2500 needs about 1.7e10 exp, against 17m/h measured (computed from the level formula; installs add multipliers, which shortens this a lot).
- Evidence: mcp_status targets about 2.2TB; xp_filler 156 threads on joesguns; `expPerSec` is all scripts together, so MCP's exp per GB against the filler's is not measured.
- Expected gain: unknown until compared; a weaken-only exp mode is likely well above MCP's mix per GB (inferred).
- Status: open. Next: after the 30-augmentation install, compare hackExpPerHour over an hour with MCP as now and with its RAM given to xp work; also check which multiplier augmentations (NeuroFlux by donation) cash can buy.

## 2026-12-08 05:18 check (BN3 run 1, cycle 16)

- **A stack reset costs about three weaken times.** Evidence: stack_status_clarkinc.json reset 05:03:35 (money 47% of max, floor 50%,
  hackFraction 0.4), income back between 05:14 and 05:16; 2 resets since 03:49. Possible fix: lower hackFraction or a lower
  health floor; cause of the overshoot not established. Gain unmeasured. Status: open.
- Cloud spending and Daedalus: this cycle cash reached $15.6t by 05:05 (server buying ended about 04:45), so the $100b gate was
  met without the valuation switch.

## 2026-12-07 23:1x check (BN3 run 1, cycle 15)

- **Daedalus join gate ignores money and hacking.** Evidence: `augmentation_readiness.json` floor 'waiting to join Daedalus' at 31
  augmentations, hacking 823 of 2500 (`favorInput.eligible` = augmentation count only), so the 4h gang minimum cannot lapse.
  Fix if worth it: eligible also needs hacking near 2500. Gain unmeasured (batch is cash-limited, so waiting may pay). Status: open;
  compare this cycle's batch value at 1.7h (0.16) with its value at install.

## BN3 cloud payback (2026-12-06, number review row 9)

Cycle 6, 13:50 to 23:15: the allocator (shadow) refused 24 cloud upgrades, $23.1b (11 at $515m, 13 at $1.34b); the batch it projects costs $15.5b. Refused buys cost 0.02-0.13 v of batch value each (not additive; batch total 0.26 v). Estimate: at MCP's $1.7m/s on 100TB, a $1.34b upgrade (+2TB) takes about 11h to pay back, longer than the cycle had left.
Change that would do it, no code: game file `valuation_flags.json` = {"run": 1796530352341, "kinds": {"cloud_ram": "valued"}}; undo with "own". Not made: the check-in's push was denied by the permission check (Ken's call).
Not measured: the hacking exp lost with less RAM late in a cycle. Revert if cash/h falls more than 10% early in a cycle (allocator-design.md, C5).
Also seen: gang reputation about 100/h (observedFactionRepRate 0.029/s) against 5.625m needed, so gang augmentations are out of reach at this rate; mode wanted-recovery, 4 cleaners. Not diagnosed.
Update 2026-12-07 01:12: gang on Terrorism (8) and Mug People (4); Slum Snakes reputation +1.56k in 60s (about 94k/h, one sample), so about 59h to 5.625m at that rate (rate should change with respect).

Update 2026-12-08 03:12: cycle 2026-12-07 21:31 to 12-08 01:44 (4.2h, run page samples) spent $304b on servers while hacking earned $233b; cash peaked at $20.2b. Daedalus needs $100b held (and hacking 2500; 1045 now), so this spending can delay the join once hacking is close. Whether the valued flag alone would leave $100b is not established.

## 2026-12-05 BN14 grafting vs Daedalus favor

Finding: the graft controller starts the next graft as soon as one ends, so the player never works for Daedalus. The advisor's "555h" for favor 150 is the rate with no faction work, not a forecast.
Evidence: graft_log: Cranial Signal Processors Gen V 1.184h vs 1.189h predicted, ENM Core V2 1.367h vs 1.366h. graft_logic compares a graft's value per hour with the next augmentation's (alternativeRate 0.238/h); the Daedalus favor gate is not in that comparison, and the next graft starts in the same tick the last finishes. Daedalus rep rose 174 to 4558 from 05:00 to 07:10 (about 2k/h, no faction work); NiteSec faction work this cycle gave about 30-40k/h at hacking ~1900. Favor 150 needs about 462k rep in all (estimate), so roughly 8-12h of player work (inferred). Grafts also raise the hacking multiplier toward 15000, so which should go first is not established.
Expected gain: unknown until the order is compared. Status: 2026-12-05 09:13 grafting disabled for this run (disabledInRun), on the judgement that grafts can be taken after The Red Pill is bought while favor gates it now; the graft hours were not added up. Check Daedalus rep per hour once the player works, and remove disabledInRun afterwards if grafts help toward 15000.

## 2026-12-04 Stacks earn about 45% of their estimate (BN14)

Finding: phantasy $116m/s measured vs $336m/s estimated, max-hardware $59m/s vs $140m/s; batches launch at 1.0-1.2/s against 2/s intended (500ms spacing). Allowing for the first weaken wait, phantasy is still near 43%.
Evidence: stack_status_phantasy/max-hardware.json at 13:11 Mac. Cause not established (timer delay, skipped launches and resets are guesses).
Expected gain: up to about 2x stack income if launch rate is the limit (unverified). Status: open; next step is to log launch intervals and skip reasons in stack_batch.js.

## 2026-12-03 13:15 check (BN7 run 1, cycle 11)

- **BN7 Daedalus gate.** Evidence: `augmentation_readiness.json` floor reads "waiting to join Daedalus"
  (`favorGate`: favorTarget set, not joined, augs eligible), and any gate stops `floorState` lapsing, so the 4h
  gang cycle minimum can never end early. BN7 finishes by black operations, not The Red Pill. Fix: no favor
  target (or no gate) in bn7. Gain unmeasured: early cycles are also held by gang rep (289k of 1.75m at 13:12),
  so only cycles whose batch settles before 4h would shorten. Status: not changed; first check which other code
  reads the favor target, and how a shorter cycle affects Bladeburner rank rate.

## 2026-11-22 13:15 check (BN12 run 2, cycle 2)

- **The karma wait was slower than it needed to be, twice over.** Evidence: sleeves at strength 7 committed Homicide at
  4.2% odds, and the player's crime ran unfocused at 80% karma. Gain (model from the installed bundle's formulas):
  gang in ~4.7h from 13:15 in place of ~6.7h; from a fresh node 9.2 -> 6.9h. Status: both shipped 13:15-13:19
  (`sleeveKarmaTrainTo` 50 in bn12, crime in `shouldFocus`); compare the gang's actual time with ~18:00.

## 2026-11-22 10:30 (Ken session, BN12 run 2; found with the run page's cycle view)

- **The 4h gang cycle minimum cost run 1 about 4 of its 20.6 hours.** Evidence (`metrics_log`, run 1): cycle 5 (03:37)
  had batch value 0.768 of its final 0.772 at h0.13, Daedalus favor 173 (donations open) and $775t, then waited to h4.04.
  Cycle 4 (23:29) had 3.36 of 3.43 at h0.59; the real gate was Daedalus favor (~493k rep at ~261k/h from h1.26, so ~h3.2),
  installed at h4.09. Cycles 2 and 3 were rep-limited (batch arrived h3.5-4.9): little or nothing lost. The minimum
  (`GANG_MIN_CYCLE_HOURS`, install_advisor_logic.js) came from a ~3.8h BN10 rebuild; here rebuild takes ~0.5h.
  Gain (estimate, not replayed): ~3h from cycle 5, ~0.9h from cycle 4. Fix: let the minimum lapse once the batch has
  stopped growing, but wait for a favor gate (Daedalus) before installing; removing the minimum alone would have
  installed cycle 4 before the favor and cost a cycle. Auto install's own 1h floor stays. Replay run 1's samples first.
  Status: shipped 10:40 (Ken: "Yes, replace it"; `gangCycleSettles`, bn12). Replay: 3.85h saved, cycles 1-3 unchanged;
  docs/evidence/install-floor-2026-11-22/. Measure run 2's cycle lengths against run 1's on the run page.

## 2026-11-20 18:17 (Ken session, BN10 run 4, after The Red Pill; saving $100q for the 8th sleeve)

- **The stack fleet was idle because high hacking shortened every stack below the 20-batch floor.** Evidence: `stack_manager_status.json` plan empty, no `stack_batch.js` in `ps`, HUD cloud 7680TB idle; megacorp estimate 52GB/batch, 321GB needed (6.2 batches). Shipped: floor applies only to partial budgets; HACK_FRACTION 0.4 (kept under isHealthy's 50% money floor), spacing 1000ms; 670/670 tests. Result 18:18: 9 stacks $1.34t/s measured, 0 resets (before: ~$0.27t/s total income). Status: done; measure again over an hour.
- **Stack spacing 1000 -> 500ms, gap 200 -> 100ms doubled stack income (one-time task `bitburner-stack-spacing-test`, Ken approved 18:20).** Hour check 19:26 (Mac): 9 stacks stacking, 0 resets, lifetime perSec $1.38t/s against $1.66t/s estimated for the 8 targets that have an estimate (83%; blade has none). The stacks were bound by RAM budget (megacorp 1032 of 1086GB in flight), and the budget scales with batches in flight. Baseline, measured as the change in `stolen` over 19:26-19:31: 4sigma 128.0, megacorp 280.7, clarkinc 143.9, nwo 229.5, ecorp 249.4, kuai-gong 155.2, b-and-a 87.1, omnitek 99.7, blade 166.1 = **$1.540t/s**; cash $23.45q rising $1.36t/s. Shipped 19:31: 670/670 tests; all 9 stacks restarted at 500/100 with doubled budgets (~16.4TB in all); manager estimate $3.31t/s for the 8. Measured 19:34-19:50: 4sigma 273.7, megacorp 587.6, clarkinc 319.7, nwo 488.2, ecorp 511.8, kuai-gong 356.6, b-and-a 323.3, omnitek 234.0, blade 371.2 = **$3.466t/s (+125%)**, 0 resets; cash $27.29q at 19:50, rising $3.48t/s. Kept (bar was +20% with no resets). $100q is then about 5.8h away: **around 2026-11-21 01:40** (before: ~15.7h). On restart, a second `stack_manager.js` (PID 1393131) appeared between the kill and the run, probably relaunched by startup.js or capital_manager; I killed it and left one manager (PID 1393846). Status: done; watch resets at the next check.
- **Old stacks vanished without a trace.** `stack_batch.js` never exits by itself, yet none were running on the Mini; most likely they were not running in the 11-19 23:59 cloud save the Mini loaded, or were lost at that load. With the floor fixed the manager restarts them. Status: noted; watch for it after any reload.
- **Company work is not a cash lever.** Blade Industries by `formulas.work.companyGains`: CEO $173k/s, Head of Security 35.6k rep/s. Status: closed.

## 2026-11-19 13:15 check (BN10 run 4, cycle 10 at 2h, after auto installs 8 and 9)

- **Result of the 04:14 stack change: cash/h rose about 100x.** Cash/h was 9.55t at 04:14; this cycle measured 943t/h (24 samples, 11:15-13:10). Nine stacks (ecorp, megacorp, blade, kuai-gong, nwo, clarkinc, 4sigma, b-and-a, omnitek) earn ~$265b/s of ~$279b/s; each measured within 2-15% of its estimate (ecorp the lowest, ~87%). Installs 8 and 9 add to it. Status: done.
- **Stacks are the size limit, not RAM.** Evidence: the nine stacks hold ~51TB; fleet RAM used 4.27PB of 9.96PB; MCP's leftover earns $0.12b/s per TB vs $4-13b/s per TB for stacks (audit `$` line). Each stack steals 10% per batch every 2s. Shipped: `HACK_FRACTION` 0.1 -> 0.25 in stack_manager.js (664/664 tests). Takes effect for stacks started after the next install (~15:13 auto install). Expected: ~2.5x stack income (~$650b/s) for ~2.7x the RAM (~140TB). Next run: compare per-stack $/s with the figures above; if healthy and over 2x, step to 0.5 (6.6x grow threads, still under 0.5PB); revert if stacks leave `isHealthy`. Number review row 3 `again`.
- **For Ken: the World Daemon will come before the 8th sleeve.** At ~1q/h (perhaps ~2.4q/h with the change above) the $100q sleeve needs 40+ hours of one cycle's cash, and each install resets cash. The next auto install's plan (QLink, BitRunners Neurolink, Daedalus donation $1.31t) can reach The Red Pill's Daedalus rep. The daemon would then be ready a few hours later (hacking 4044 at 13:10, +444/h), and the check notifies Ken per the end rule. Going for the 8th sleeve instead would mean holding The Red Pill out of the plan and installing for income for perhaps another day. That is Ken's call; no change made.
- **Coding contracts earned $0 for hours.** `cct_watcher.js` failed 30 times in a row: the LZ compression solver threw on any run of 10+ characters with no backreference, because it never emitted zero-length chunks. Fixed (a789e2a, game examples as tests); restarted 13:23; all 12 waiting contracts claimed (rep for 10 factions, $125m). Status: done.

## 2026-11-19 04:14 check (BN10 run 4, cycle review after install 7)

- **Running stacks are never replaced, so the cycle's first picks hold the stack slots all cycle.** Evidence: at 04:14 the five stacks (johnson-ortho, the-hub, computek, alpha-ent, rothman-uni; 121TB) were chosen at low hacking just after install 7; alpha-ent measured $711m/s on 41.7TB ($17m/s per TB). With hacking 1354, megacorp was estimated at $56.8b/s on 112TB ($516m/s per TB; maxMoney $1.48t), 4sigma $19.6b/s, nwo $40.1b/s, but `planStacks` stops at `maxStacks` 5. The 0.9 fleet share was 6.37PB, so RAM was not the limit. MCP harvested megacorp with 2.2TB (projected $0.9b/s). Shipped: `MAX_STACKS` 5 -> 10 (stack_manager.js); 662/662 tests; restarted 04:15; megacorp, 4sigma, nwo, blade and omnitek stacks started (prep first). Expected gain: if they earn even a third of the estimate, hacking income rises severalfold from $13.3t/h. Next: measure next run; then retire a running stack whose perTB is far below the best (code in `planStacks`), so early picks give way within a cycle.
- **The 8th sleeve is out of reach at current income.** $100q at $13t/h is about 7,700 hours; run 3 ended near $1.5q. Sleeve memory is already 100 on all seven. Unless income grows by orders of magnitude (the stack change above is the first test), the run's real end is Daedalus -> The Red Pill -> World Daemon (Daedalus favor 55 + 87 pending; donations at 150 after about one more cycle). For Ken: confirm the end route when the daemon is near.

## 2026-11-19 01:14 check (BN10 run 4, install 7)

- **The tail of each install batch costs most of it.** Evidence: install 7's 12 augs cost $4.646t on the x1.9 ladder (the plan's own model, checked to the dollar); the last four (DataJack, Neural-Retention, BrachiBlades, Artificial Synaptic Potentiation, base $8.3b together) cost $2.90t, 62% of the batch. `selectByValue` keeps adding any positive-value aug while cash fits, with no floor against the other lasting use of that cash (home RAM and cores, also kept across installs; the $1.7t left took home 4TB -> 16TB). Gain: unknown until per-aug value per $ is set beside home RAM's value per $; a floor could also lift NeuroFlux levels. Status: open; next step is to log each plan aug's value and marginal ladder cost in `aug_install_status.json`.
- **Sleeves read pre-install readiness for one tick after an install.** Evidence: 01:16 `sleeve_status.json` ok:false, sleeves 0-2 idle, desired faction work for Speakers, BitRunners, Daedalus (memberships the install had just reset; readiness 112s old); next tick ok, all seven on Heist. Same pattern at install 4 (sleeves 0 and 1 idle at 09:18). Gain: about a minute per install; not worth code beyond ignoring readiness older than `lastAugReset`. Status: noted.

## 2026-11-18 22:14 check (BN10 run 4, cycle review after install 6)

- **All game scripts died at once, 21:00:55, and nothing noticed for 75 minutes.** Evidence: `getRecentScripts` showed every host's scripts killed in one second; `lastAugReset` unchanged, renderer up since 2026-11-15, PIDs continuous, no session running, nothing in the Windows log. Likely cause (2026-11-19, game source read): the red **Kill All Scripts** button on the Active Scripts page (`ActiveScriptsRoot.tsx` -> `killAllScripts()`): one click, no confirmation, no reload, kills every script on every server with the plain message "Script killed." — the exact pattern seen. Nothing else in the game matches (terminal `killall` is one host; scripts killing scripts log "killed by script X"; installs/soft reset/menu "Reload & Kill" change `lastAugReset` or reload). Ken asked whether he did it; he may have clicked it by accident. Gain of a watchdog: an outage costs ~1t/h of hacking now, and the 3-hourly check leaves up to 3h blind. Idea: the Remote API daemon (outside the game) already pulls status files every few seconds; when every resident status is older than ~10 min and home RAM use is ~0, run `home; run startup.js` once and log it. Status: **built 2026-11-19** (Ken confirmed the accidental click and approved the watchdog): `tools/outage_watchdog.py` in the supervisor; see docs/processes.md.
- **Sleeve augs for money-crime sleeves earn nothing measurable.** Evidence: cycle 7 sleeve_buyer $502b in 1.7h (44% of gross; allocator granted all as "costs the batch nothing"), 5 of 7 sleeves on crime for money (no faction target), sleeve crime ~$0-1b/h vs hacking ~1t/h, karma -160k (gang needs -54k). Gain: ~$0.5t per cycle kept for NeuroFlux and home RAM at the install, or grafts. Fix idea (lesson 6's "buy by role"): buy augs only for sleeves on faction work, or value a sleeve's augs by its task's measured output. Status: open; next build for the sleeve layer.
- **graft_controller.js was not in startup.** Every restart (installs, this outage) left grafting off until a check noticed. Status: fixed (bn10 startup list).

## 2026-11-18 19:15 check (BN10 run 4, install 6)

- **Install timing is set by the check-in schedule, not the advisor.** Evidence (`metrics_log` batchValue / cycle hours, cycle 6): 0.57 v/h at 3.1h, 0.49 at 4.1h when the verdict turned "install", 0.375 at 5.98h when this check installed (no check ran between 15:15 and 19:14; cron `7 1-22/3`). Batch value rose only 2.01 -> 2.24 over those 2h. Cycles 4-5 were still rising at 3.6h, so the 4h gang minimum was not binding there. Gain: about 25% more value per hour in a cycle like this one. Options (Ken): run the check at the expected install time, or let a script install when the verdict says install (Ken's 2026-11-05 rule keeps installs a judgement, so that is his call). Status: **resolved 2026-11-19** (Ken: "let the install verdict also be the trigger"; `tools/auto_install.py`).
- **Allocator cash rate, new reading.** At 19:14 gang `observedCashRate` gave 405b/h, capital_manager's average 492b/h, measured 485b/h (25 samples). The 15:15 overstatement was a short-window spike; capital's average tracked better this time. Status: open; candidate fix stays "use capital's average or the metrics slope".
- **Grafting G8 shipped** (allocator logs and judges grafts in shadow). Status: done; see docs/grafting-plan.md.

## 2026-11-18 15:15 check (BN10 run 4, cycle review after install 5)

- **Allocator install horizon followed a slow aug (fixed).** Evidence: `spend_grants.json` 15:15 `expectedInstallHours` 7.03 (BrachiBlades 0.016 v/h vs cycle average 0.30), projected $1.26t, ~$35b of cloud granted 14:50-15:07 as "free cash"; installs this run all came at the 4h minimum. Gain: late wiped spend measured against the real ~2h horizon; more cash for the batch (each ~$35b is roughly one more aug on the ladder). Status: shipped 15:18 (`expectedInstallHours`), horizon 1.97h observed.
- **Allocator cash rate is a short-window spike.** Evidence: `observedCashRate` 62m/s (224b/h) vs measured gross ~95b/h (hacking 73b + gang 20b + darknet 1b, hour 1-2). Projected cash at install is ~2x too high, so the reserve batch is too large and "free cash" too loose. Fix idea: allocator takes the 1h `income.total` slope from metrics (or capital_manager's average), not gang-controller's window. Gain: honest reserve. Status: open, next allocator step.
- **Cloud doubling cascade.** Evidence: 15 workers went 2TB->4TB->8TB within 8 minutes (14:59, 15:07); the allocator now reads MCP jobs at 10% of 95TB. capital_manager's demand reading lagged each doubling. Gain: avoid buying RAM that MCP cannot fill at hacking 226. Status: watch; check whether capital's `readUtilization` counts share threads as demand.
- **Sleeve augs $15.3b in the early phase.** Evidence: `metrics.py spend` cycle 6 sleeves $14b early (cycle 5: none listed; cycle 4 $0.88b). Wiped at install. Payback unmeasured (4 sleeves on faction rep, 3 Homicide). Status: measure rep/h and karma/h per sleeve before and after the batches next cycle.

## 2026-11-18 11:15 check (BN10 run 4, cycle review after install 4)

- **Graft Bionic Arms instead of grinding Tetrads rep.** Evidence: `graft_status.json` 11:14 decision Bionic Arms, $825m, 1.08h, net value 0.111 (0.103 v/h vs alternative 0.053); the player has spent cycles 3-5 on Tetrads work and is still 89k rep (3.9h) short; cash $7.96b vs plan $5.45b. Gain: the aug about 3h sooner, the player freed for the next goal, no 1.9x ladder step. Status: resolved 2026-11-18 12:24 (Ken approved live grafting on the agent's judgement; Bionic Arms grafted 11:15-12:20).
- **Gang reaches 3.5m sooner each cycle.** Evidence: cycle 5 3.68m at 1.9h (2.09m/h, 23 samples) vs cycle 4 about 2.25h. Gain: longer money phase per cycle. Status: watch; the 4h minimum now sets the install, not rep.

## 2026-11-18 09:15 check (BN10 run 4, install 4)

- **Gang money mode is now the main income.** Evidence: cash/h 15.2b (24 samples, 07:15-09:10) vs 144m in the reputation-mode part of cycle 4; $0.33b -> $29.5b in 2h, which paid for a 7-aug batch (value 0.89). The 21:15 note "gang money mode not worth it" was right at 25k rep/h and 9 members, not at 12 members with ascensions. Gain: the rep-to-3.5m stretch now decides the cycle length. Status: open. The rep target is close to what the next batch needs (Graphene Bionic Spine 3.25m rep, value 0.75; Bone Lacings 2.25m), so no change now; next cycle measure hours to 3.5m and money-mode $/h.
- **Gang grant read built (allocator R2 for gang).** Status: shipped 09:18 (`grantFilter`; `gang_status.json` `grantRefused`), flag still shadow. Next: flip `gang_gear` to "valued" in the game-only `valuation_flags.json` (stamped with `lastNodeReset`) after cycle 5's shadow agreement holds.
- **First live graft is near.** Money mode gives $1b+ spare above the install plan late in the cycle (cycle 4: $29.5b vs $27.4b plan, only $2b spare and late). Gain: SPTN-97 ($14.6b, +75% combat) toward the Covenant's 850. Status: open; the G7 rule ($1b+ spare, `allow` one name) applies; SPTN-97 needs a bigger margin or a smaller batch.

## 2026-11-18 07:15 check (BN10 run 4, cycle review after install 3)

- **Allocator logged sleeve crime income as spending.** Evidence: `allocator_shadow_log.txt` cycle 4: 80 `counter`/`sleeves` rows, $45.0b "unattributed", each ~$825m and falling ~$1.8m a pass. The sleeves money counter is net (crime income minus augs); when income lowered it, `unattributed` took the drop for an install reset and logged the whole counter. Gain: a shadow log fit to judge "valued" moves (S1-S5). Status: shipped 07:17 (a drop counts as a reset only if the counter fell by over half; test assert added, 659/659); clean over two passes.
- **Gang gear agreement, cycle 4 so far.** 103 grant ($175m), 4 sweep ($17m): 96% (cycle 3 window 89%). But `gang-controller.js` does not read `valuation_flags.json` or `spend_grants.json`, so "valued" needs code there first. Status: open; build the gang read of its grant, then flip the flag at cycle end if agreement holds.
- **Cycle 4 early phase worked as designed.** Sleeve augs $1.0b in 29 batches (12-86 min after install; the `augHold` fix), cloud $1.0b+, rebuild 1.82h (cycle 3 4.31h). Status: done.
- **Covenant hacking is the long pole.** `covenantHackingFactor24h` 3.9: hacking mult must rise ~x3.9 to reach 850 in a 24h cycle; combat 850 at x0.4 is also far (151 now). The 20-aug count (3 more) is the easy gate. Gain: weight hacking-mult augs in `run_target.json` value weights for the next batches. Status: open; check the weights next run.

## 2026-11-18 05:15 check (BN10 run 4, install 3)

- **Gang gear vs the allocator, first window with a live reserve.** Evidence: `allocator_shadow_log.txt` gang_gear rows 03:17-05:15: 257 grant ($2.10b), 23 sweep ($0.27b); `metrics.py spend` gang_expenses $4.32b in cycle 3 ($2.37b after the 03:17 fix). The allocator would have kept $0.27b (11%) for the batch. Gain if "valued": about $0.1b/h late in a cycle. Status: open; one 2h window is thin. Judge over cycle 4 (install 3 at 05:15), then move gang_gear to "valued" if agreement stays high and sweeps are batch-relevant.
- **Covenant gate is now the 20-aug count as much as the stats.** Evidence: 17 installed after install 3; The Covenant needs 20 installed, hacking and combat 850 and $75b (FactionInfo.tsx). Gain: plan the next batch for count as well as value (cheap augs such as SmartSonar $375m and Combat Rib II add count); grafts also count. Status: open; weigh in the next install choice.
- **Grafting live path built (G7 code).** Status: shipped dry about 05:18 (grafting-plan.md G7 section); the first live graft waits on $1b+ spare above the batch and a line to Ken.

## 2026-11-18 03:15 check (BN10 run 4)

- **By-value install plan was always empty.** Evidence: `installPlan` [] at $1.95b with Neurotrainer III ($0.65b, 0.128), Combat Rib I and others rep-ready; readiness called `planPurchases(..., { byValue })` before `advise()` set `value` on the candidates, and `selectByValue` skips offers without one. Knock-on: gang `reserveInstallPlan` reserved $0, so gang gear took $1.95b of this cycle's late earnings (B1 49%); advisor saw batchValue 0. Gain: the batch keeps its cash (~$1-2b per cycle), aug_install's `planByValue` path buys a real batch, and the advisor judges a real batch. Status: shipped 03:17 (`augValuer` in augmentation_readiness.js); live plan 5 augs $1.73b, value 0.27; gang cashBudget $19.6m. Closes "Gang reserve reads an empty plan" below.
- **Advisor ignores cash-limited gains.** Evidence: it says install at 0.27 because the next rep-gated aug (Bionic Arms) is slow, but Bionic Legs (0.188, $1.875b) is rep-ready and only cash-gated; ~2h of cash lifts the batch to ~0.45. Gain: better install timing in cash-limited cycles. Status: open; judged by hand each run; a fix would add "value per hour of waiting for cash" from cash/h and the by-value plan at projected cash.

## 2026-11-18 01:15 check (BN10 run 4, cycle review after install 2)

- **No sleeve augmentation bought in cycle 3.** Evidence: `sleeve_buyer_status.json` last purchase ~19:02 (cycle 2); in cycle 3's early phase (23:16-00:46) capital_manager made 50 buys for $338m (48 cloud upgrades, ~$7m each), so cash never reached a sleeve batch (a non-fresh sleeve needs its 3 cheapest, ~$25m, at batch share 0.5 = ~$50m). Cycle 2 bought 21 augs for $148m. Gain: every sleeve's stat multipliers for the whole cycle (5 sleeves on Mug for money, 2 on faction rep) for ~$150m that would otherwise be ~20 cloud upgrades. Status: shipped 01:40 (`sleeveAugHold` in sleeve_buyer_logic.js, published as `augHold`; `sleeveAugHoldFrom`/`holdsCloudFor` in capital_logic.js; capital_manager saves on cloud buys under the hold; cap `sleeveAugHoldMax` $150m, 0 off; 2 tests, 656/656). Live: both restarted, late phase so hold 0. Check after install 3: sleeve purchases in the first 1.5h.
- **Gang reserve reads an empty plan.** Evidence: with `planByValue`, `installPlan` is empty at $450m (nothing affordable yet), so the gang's `reserveInstallPlan` reserves $0; the allocator meanwhile projects a $15.3b batch (ABN + INFRARET) at ~9.9h. Gang gear spent $79m in 48 buys this cycle, so small so far. Gain: keeps the batch cash if gear prices climb. Status: closed 2026-11-18 03:17: cause was the empty by-value plan (values set after planning); fixed.
- **Cycle comparison.** Cycle 3 at 1.9h: Slum Snakes rep 589k (300k/h measured, favor 127 banked at install 2) vs 284k in all of cycle 2 (5.6h). Cash/h 120m measured (MCP rebuilding, hacking 125). Rep is far ahead of cash; Slum Snakes augs are cash-gated.

## 2026-11-17 23:15 check (BN10 run 4, install 2)

- **Install plan chosen by value (open item "Interim install plan is dearest-first").** Evidence at 23:14: `installPlan` ADR-V2 + SmartSonar, value 0.14 for $3.46b, while Bionic Spine, Nanofiber Weave, Neurotrainer II and NutriGen were rep-ready for 0.54 at $2.71b (installed by hand via `priorityAugs`). The gang reserves `installPlan.cost`, so it also guarded the wrong batch. Change: `selectByValue` + `planPurchases(..., { byValue })` in aug_install_logic.js (greedy on value added per extra ladder cost, prerequisites kept, value 0 never added); readiness uses it when `planByValue` is true (bn10 config); aug_install.js buys the readiness plan when `priorityAugs` is empty, falling back to the plain plan if that is empty. Replayed on the 23:14 offers: $0.9b 0.37 (was 0.20), $2b 0.49 (0.07), $3.48b 0.53 (0.14), $8b 0.68 (0.14). Status: shipped 23:25, 654/654; not yet seen choosing a live batch (cash $3m after the install). Revert: `planByValue` false.
- **Gang absorbs all cash above the plan.** Net cash/h fell to 31.9m in the last hour while income was 478m/h: gang gear spent $5.53b this cycle (B1 60%). With the plan now chosen by value it may be smaller, which lets the gang spend more. Question for next cycles: is that gear worth it against a larger batch? Watch `metrics.py spend` B1 and gang rep/h; status open.

## 2026-11-17 21:15 check (BN10 run 4, cycle 2 at 3.5h)

- **Home RAM refused while a resident waited (Spending review item b).** The necessity rule saw demand only; a waiting resident that does not fit in free home RAM (after MCP's and the advisor's holds) can leave demand under the 0.5 floor. Gain: no resident left down for want of a home step the late cap allows. Status: shipped 21:17 (`blockedResidents` in capital_logic.js; capital_manager publishes `homeBlocked` and treats it as need, still under the late-cycle limit; allocator verdicts and grants treat it as necessity; 2 tests; 651/651). Live: `homeBlocked` [] (nothing waiting), demand 0.57. Home RAM stays `own` in valuation_flags until a blocked case shows up in the shadow log.
- **Gang money mode is not worth it now.** Evidence: `gang_status.json` 21:15 `projectedMoneyRate` 592 (at most ~$2-11m/h however the unit reads) against cash/h 1.4b (measured, 24 samples); gang rep 25.7k/h. Gain of switching: under 1% of cash. Status: closed; the gang stays on reputation (auto) toward Slum Snakes augs.
- **Gang gear attribution confirmed.** `allocator_shadow_log.txt` has `source: gang` rows (gang_gear: grant/sweep with cost and free cash) since 19:18. Gang gear now buys only above the install plan (cash $2.62b vs plan $2.61b). Next allocator step: move gang gear to "valued" after a cycle of rows.

## 2026-11-17 19:15 check (BN10 run 4, cycle review after install 1)

- **Gang rep is no longer the limit; cash is.** Evidence: Slum Snakes rep 18.2k/h (`metrics.py summary --window 90`, 18 samples) and 29.2k earned in the first 1.5h of cycle 2, against 849 in the whole 19.9h cycle 1 (`metrics.py cycles`); 11 members on Terrorism. Cash/h 19.1m (same window; MCP rebuilding after the install), cycle 1 averaged 241m/h. Slum Snakes augs start at $1.25b each (x5 BN10, x1.9 ladder). Gang objective `auto` stays on reputation until rep covers all 3.5m, about 7 days at this rate. Gain: switching the gang to money once rep covers the next affordable batch could add a large share of cash/h (the gang's money rate is unmeasured in BN10 so far). Status: open; next check compare `projectedMoneyRate` with cash/h once MCP has rebuilt, then consider a rep-vs-cash balance rule in place of the 3.5m bar.
- **Gang purchases were invisible to the allocator between its passes.** Evidence: `newPurchases` read only `equipment.boughtItems` from the latest gang update; the gang updates every ~2 s, the allocator far less often, so most gear buys showed up as "unattributed" ($2.79b of gang spend in cycle 1, `metrics.py spend`). Gain: gang spend judged per purchase, the step before moving gang gear to "valued". Status: shipped 19:18 (`purchases` log of the latest 100 in `gang_status.json`; `newPurchases` reads it; test added; gang-controller.js and allocator.js restarted). Next: confirm attributed gang rows in `allocator_shadow_log.txt`.
- **Six sleeves on Shoplift after the install.** Evidence: `sleeve_status.json` 19:16, sleeves 1-6 "crime for money: no unclaimed faction rep target"; sleeve stats reset at the install, so Mug's odds fell below Shoplift's money/s. Gain: small (sleeve crime money is minor). Status: watch; expect Mug as stats return. The sleeve buyer did buy 21 augs ($148m) in the early phase.
- **aug_install.js paid 2.4GB for a variable named `share`.** Status: shipped (renamed `cashShare`; 52.65GB -> 50.25GB).

## 2026-11-17 13:15 check (BN10 run 4, hour 15.5)

- **Grafting is cash-gated, not code-gated, for now.** Evidence: `graft_catalog.json` 13:17, 98 rows; the best no-prereq combat grafts cost $9.75b-$14.6b (SPTN-97 $14.6b, 0.58 net/h) against $2.54b cash and 378m/h (24 samples). Gain: SPTN-97 is +75% to every combat stat toward the Covenant's 850, so worth the first graft once cash allows after the batch. Status: G3 done; G5 dry run next, so the controller's verdicts are reviewed before cash is there.
- **Recruit hold confirmed.** Evidence: 9 members at 13:18; hold released (next recruit 78k), ascension resumed. Status: done.

## 2026-11-17 11:15 check (BN10 run 4, hour 13.5)

- **Gang ascensions eat the respect that recruits need.** Evidence: respect 7.05k (09:15) -> 7.30k (11:14), net ~+125/h, while gross gain is 0.208/cycle (~3.75k/h); 4 ascensions in that window (16 -> 20), each deducting ~1.7k. The 9th recruit needs 15.6k (thresholds 5^(members-2): 10th 78k, 11th 391k), so with an ascension at x1.25 about every 30 min the gang stayed at 8 members. Gain: 9th member about 13:30 instead of never (+1/8 respect and money throughput until install); ascensions resume once the next recruit is over 3h away (10th at 78k is ~19h). Status: shipped 11:18 (`recruitHoldHours` 3 in bn10 gang policy, `recruitHoldsAscension` in gang_logic.js, test added, 645/645 pass); `gang_status.json` 11:18 `recruitHold` true. Measure next run: members 9, respect/h, ascensions resumed. The Train Combat A/B (07:15 entry) stays open behind this.
- **First-cycle sleeve augs: decided not to open the window this cycle.** Evidence: sleeve shock 0 at 11:14 (all 7); `sleeve_buyer_status.json` wants 70 augs, $1.27b; cash $1.74b at 318m/h (24 samples); the first install is cash-limited (advisor: 8 augs ready by rep, ~$4.25b at 09:15; verdict wait, HemoRecirculator in 47m). BN10 installs wipe sleeve augs; 5 sleeves run Mug for money (odds already 1.0), 2 run faction rep. Gain of buying: unmeasured sleeve rep/money uplift for one cycle. Cost: ~4h of cash, so the install (which resets the price ladder and banks favor) slides by about 4h. Status: declined this cycle; buy by the early-cycle rule right after the first install. Revisit if the first install is still >10h away at 15:15.

## 2026-11-17 07:15 check (BN10 run 4, hour 9.5)

- **Gang faction rep is ~44/h against 3.5m needed.** Evidence: `gang_status.json` 07:16 respect 3.3k, gain 0.149/cycle, faction rep 56 (rep = respect/75), 7 of 8 members on Mug People at combat ~38, 11 ascensions at x1.25. Gain: the gang faction sells most augs; at this rate it never gets there without member growth. Status: open; 09:15 reading respect 7.05k (~1.9k/h), faction rep 158 (~58/h). Next: compare respect/h over the next two checks; if it stays under ~10k/h, A/B more members on Train Combat (stats feed every later respect task) before respect tasks.
- **MCP home-reserve fix confirmed.** Evidence: MCP 3x60m 764>9.22k>105k/s, 57k/s now (24 samples). Status: done.

## 2026-11-17 05:15 check (BN10 run 4, hour 7.5)

- **MCP's cloud path reserved a fixed 512GB of home, so a 512GB home gave it nothing.** Evidence: `mcp_status.json` 05:18 `capacity-wait`, rate 0, home 232GB free but `availableRam` 4.5GB on every waiting target; MCP 3x60m trend 10.3k>6.19k>764/s; `HOME_WORKER_RESERVE_GB=512` in `mcp_cloud.js` (set for BN15's PB home). Gain: about 100-200GB more batch RAM on home (MCP's main pool in early BN10, no cloud servers), and home RAM buys now feed MCP. Status: shipped 05:20 (`homeWorkerReserve`: quarter of home, 64GB floor, 512GB cap; test added). After restart, 104GB of jobs on home, phase harvest. Measure MCP rate next run.
- **gang_create.js durable start** (from 03:15) is still open; the gang now exists, so it matters again only in the next node.

## 2026-11-17 03:15 check (BN10 run 4, hour 5.5)

- **gang_create.js is not started on a fresh-node bootstrap.** Evidence: game `ps` 03:15 had every resident but gang_create.js; it is only in `startup.js`'s list, and capital_manager starts MANAGERS plus the profile startup list. Karma -35k, gang due ~05:25. Gain: gang created on time instead of whenever a session notices. Status: started by hand 03:16. Durable fix (open): have capital_manager launch gang_create.js while karma > -54k and no gang (it exits by itself once the controller runs, so a plain MANAGERS entry would relaunch it every pass), or add it to the bn10 profile startup list with a guard.

## 2026-11-17 01:15 check (BN10 run 4, hour 3.5)

- **First cycle of a node is already "late", so sleeve augs would wait for the first install.** Evidence: `capital_status.json` and `sleeve_buyer_status.json` `cyclePhase` late at hour 3.4 with 0 installed (`earlyCycleHours` 1.5 counts from node entry); sleeve buyer `limits.wiped` 0. Sleeve shock 18.3, falling ~1.9/h, so sleeves can buy augs in ~9-10h, likely before the first install (advisor: nothing until Wired Reflexes in 7.5h, gang at ~06:00). Gain: lesson 6 says sleeve augs early pay well (BN6: 7 sleeves x 6 augs for $0.71b, odds held); sleeve Homicide odds are 0.25 now. Status: open; check before shock hits 0 (~10:00) and, if no install is near, let the first cycle count as early until the first install or until the batch exists.
- **Karma rate measured.** Evidence: karma/h -7.67k (23 samples, 120 min) with `karmaFirst`; karma -1.8k -> -17.1k in 2h. Gain: gang at about 06:00 PC clock. Status: shipped last run, working.

## 2026-11-16 23:15 check (BN10 run 4, hour 1.5)

- **Player did rep work while gang karma waited.** Evidence: player on Slum Snakes field work for Wired Reflexes ($12.5m, value 0.04) at karma -1.8k; karma crime is the last fallback in `choosePlayerActivity`; player Homicide odds 0.52 (~1.85k karma/h, ~$21m/h). Gain: roughly +30-40% karma rate toward -54k, so the gang (main money and rep loop) arrives hours sooner. Status: shipped (`karmaFirst` config flag, BN10 only; test added). Measure karma/h next run.
- **game_terminal.py returns no output once the terminal hits its line cap.** Evidence: `ok:true, output:[]` for every command; `audit.py` reported "terminal unreachable"; `clear` fixed it. Gain: checks stop misreading the game as down. Status: open; small fix is to diff by last line, or clear when the line count does not grow.
- **sleeve_buyer and sleeve_controller do not fit on 128GB.** Evidence: 9.5GB free; sleeves have no augs in their cheap early window (lesson 6). Gain: sleeve Homicide odds ~0.2 rise with combat augs. Status: waits on home 256GB ($151m, capital_manager saving).

## 2026-11-16 17:15 check

- **Black-op bar too timid once rank is no longer the limit.** Evidence: rank 468k vs Centurion's 300k; low-end odds 0.41-0.48 under the 0.6 bar, so the controller farmed Assassination for ~45 min instead. Gain: the remaining black ops (Centurion, Vindictus) clear in about 20 min each instead of waiting on skill points. Status: shipped (game-only `blackOpMinChance` 0.35); check the event log for SUCCESS/failed and HP.
- **Bladeburner success augs for the final op.** Evidence: Daedalus odds 0.36-0.42; Bladeburners rep 2.6m opens every Bladeburner aug, cash $12.7b. Gain: higher Daedalus odds if Ken wants them before ending. Status: for Ken at the end call (install costs ~2h of stats).

## 2026-11-16 15:15 check

- **More infiltrators while counts are low.** Evidence: counts 8-20, start bar 20; 3 of 7 sleeves on Homicide for money, 1 on Speakers rep for a value-0 aug. Gain: ~1.4x count refill (sqrt law), more sleeve contracts and player ops. Status: shipped (game-only `maxInfiltrators` 4), measure rank/h and counts next run. Next idea: let sleeve 0 drop value-0 faction targets.
- **Cash near the node end.** Evidence: capital manager buys cloud at ~$16b/h late in the cycle (B1 82.8%); no further install planned before Daedalus (~4h). Gain: if Daedalus odds are low at rank 400k, a last install of Bladeburner augs (BLADE-51b, ORION-MKIV, GOLEM Serum, Vangelis, Hyperion, EsperTech; Bladeburners rep 922k covers all) needs ~$30b+ with price escalation. Status: open; Ken's end-of-node call. Consider pausing cloud buys once rank passes ~350k.
- **Advisor blind to the node end.** Evidence: verdict install with 3 augs while Daedalus is ~4h away. Gain: avoids a reset that costs ~2h of stats near the finish. Status: open (judgement covers it this time).

## Sequence (2026-11-16 08:30)

One build at a time; each lands, gets measured, then the next starts. Quick fixes found on the way go in
at once. Measurement-only items run in parallel because they need no code.

1. **Sleeves as a team** (now): more infiltrators to refill contract counts, so all seven sleeves can work
   contracts; joint assignment. Biggest immediate rank gain: ~3 idle-for-rank sleeves.
2. **Gang gear matched to combat** (small, next): stop buying rootkits for Slum Snakes.
3. **Daedalus route model** on the run page: black-op gates, rank curve, finish date.
4. **Optimizer**: expected rank/s with failure costs; replace the remaining fixed bars.
5. **Experiments** that run themselves (stamina band first).
6. **One currency**: rank-hours to Daedalus for money, sleeve time, installs.

Measuring alongside (no code): city-hop and black-op effect on rank/h; the next install's dip and recovery;
first sleeve augmentation batches; gang power after gear.

## Bigger ideas (2026-11-16, Ken: "I want to see your imagination at work")

- **Optimize, don't threshold.** Replace bladeburner.js's fixed bars (0.8 odds, rest at 55% stamina) with
  expected rank per second: chance x rank gain / time, minus what a failure costs (stamina, HP, chaos).
  The controller already measures every input. Let the data pick the bar.
- **One currency for the whole run.** Value money, sleeve time, stamina and skill points in "rank-hours
  to Daedalus". Then sleeves on money crime vs contracts, sleeve augs vs RAM, and install timing are all
  the same question. Builds on the BN10 shadow allocator (docs/allocator-design.md).
- **Sleeves as a portfolio.** Assign all seven together (best total), not one at a time: e.g. one sleeve
  on Diplomacy keeps chaos down so the others' odds rise; one infiltrates to refill counts the rest use.
- **Run experiments, not guesses.** Alternate a policy by the hour (stamina band A, then B) and let
  metrics decide. docs/experiments.md exists; automate the switching and the verdict.
- **Self-calibration.** Log estimated odds vs actual successes per action; if the game's estimate is
  biased, correct for it.
- **Plan backwards from Daedalus.** The black op chain has fixed rank gates; model the route (skills such
  as Overclock that shorten action time, city population, count refills) and show the ETA as a curve,
  not one number.
- **A run page for Ken.** A live chart of rank, odds and cycles he can glance at instead of the HUD.

## Open

- **Darknet push (Ken, 2026-11-17: "see how far you can push darknet's contribution").** Live on the PC since 13:35. Stage 1:
  gateway recrawls spread one level (3 managers). Stage 2 (14:13): spread levels (`MAX_SPREAD_LEVEL` 2), manager cap 16 after
  16 ran under a cap of 8 with the renderer at <=19% of one core. Fixes on the way: one root and one manager per host (the
  capital_manager restart raced hand restarts), recrawls pass the generation, the registry counts every heartbeating manager
  (15 at 15:10). Darknet $/h: ~35m before; ~350m over 14:05-15:05 (hacking 393m); 500m/h peak. CPU log runtime/cpu_watch.csv.
  **Next stage (for the 2-hourly check):** after one steady hour at 16, raise `MAX_SPREAD_LEVEL` to 3 to reach deeper,
  higher-RAM, better-paying hosts; then the cap to 24. Each stage: compare darknet $/h over an hour and the renderer peak;
  step back if the renderer passes ~60% of a core or the Remote API slows past 3 s.

- **Darknet review (Ken, 2026-11-17: "always an earnings disappointment").** Source (v3.0.1 `src/DarkNet/effects/phishing.ts`,
  `cacheFiles.ts`, `labyrinth.ts`, `BitNode.tsx`): money = direct phishing hits (x threads, x (0.1 + 0.05 x depth), x charisma,
  x BitNode `DarknetMoneyMultiplier`) plus money caches (global 3-min cooldown, ~1 in 4-5 caches is money). Node multiplier:
  1.0 in BN1/2/6/7/11/14/15, 0.7 BN5, **0.4 BN10**/BN3/BN4, 0.1 BN13, 0.05 BN9, 0 BN8. SF15.2: auth 20% faster, charisma boosts
  salary/rep; SF15.3: cache money x1.5. No node or SF makes it a main engine. **Our structural miss:** the only live manager is on
  `darkweb` (depth 0: payout factor 0.1 vs up to 2.1 at depth 40; 8.5GB free = 2 phish threads), so `MAX_PHISH_THREADS` 2 is not
  the binding cap; deep, high-RAM hosts (RAM 16 x 2^floor(difficulty/6) GB) earn nothing. **Labyrinth blocked on charisma**: found
  at depth 6 (`dnet_lab_status.json`: needs 300, player 144). Labs give The W1ngs of Icarus, Boots, Hammer, Staff, Law, Sword
  (charisma, darknet money up to ~2x combined); cha gates 300/600/1500/2500/3000/3500; the Red Pill from a later lab.
  Decision 2026-11-17: **not now in BN10** (0.4x money; Leadership would pull the player off install rep; `charismaTarget` stays 0).
  Revisit (a) after the Covenant gate, with `charismaTarget` 300 for the first lab, and (b) in a 1.0x node: a supervised
  experiment placing one manager on the deepest high-RAM host with RAM-sized phish threads (the freeze-sensitive dial is manager
  count and fan-out, not threads). Status: parked with a plan.

- **Spending review (Ken, 2026-11-17: "different bitnodes, different spend").** Income vs spend per cycle ($b):
  BN6 c2 hacking 43.9 / servers 46.9; c3 9.2 / 11.7; c4 130.7 / 90.1 (+ gang 62.1); c5 210.8 / **317.2**. Cloud RAM lost money
  in BN6 (hacking x0.35, server money x0.2): ~$466b of servers for ~$395b of hacking. BN10 run 3 servers $7.5t returned
  $1.5q+ of hacking. The shadow allocator judged both right: BN6 c5 it refused $276b of cloud RAM ("returns 0.000 v"),
  BN10 run 3 it granted all $41.7t. **Done 2026-11-17:** cloud RAM obeys the allocator (R2 wired into capital_manager via
  `grantFor`; game-only `valuation_flags.json` cloud_ram "valued"; set "own" to undo). Still open in the allocator:
  (a) gang spending is "unattributed" (98 passes, $12.7b in BN6 c5): gang-controller's purchases are not recorded where
  the allocator reads them, so gang spend is never judged; (b) home RAM refused as "zero-value" ($477m) while residents
  waited for RAM: the necessity rule misses unstarted scripts (fixed 2026-11-17 21:17: `homeBlocked`). (a) fixed 19:18 (`purchases` log). Next kinds to move to "valued": gang gear, then home RAM.

- **Move the agent into WSL2 for a real sandbox** (Ken, 2026-11-19: "could be a worthwhile step"). On native
  Windows Claude Code runs commands unsandboxed (docs: sandbox is macOS, Linux and WSL2 only; it silently falls back
  unless `sandbox.failIfUnavailable`). Today's guards: auto mode, git, save backups; Google Drive, Hugging Face and
  Microsoft Learn connectors turned off. In WSL2 the sandbox would confine commands to approved folders and network
  hosts. What would need rework: Windows-side work (GPU event logs, scheduled tasks, the supervisor task, `nvidia-smi`),
  reaching the Steam game's DevTools port 9222 and the daemon from WSL2 (localhost forwarding or mirrored networking),
  the `.venv` (Windows Python) and path handling in tools/. Steps when picked up: check `wsl -l -v` (WSL2, not 1);
  trial a read-only session in WSL2 against the repo; list which tools break; decide what stays a Windows-side helper
  the sandboxed agent calls. State 2026-11-19: WSL 2.4.12 with kernel 5.15 (dated: `wsl --update` first), one distro
  Ubuntu 24.04.4 LTS (default, WSL2), user `kth`, Linuxbrew installed, 64G of 1T used. Ken: wants a refresh and a proper
  sysadmin setup first (updates, packages, user/shell setup, backups of the distro) before the agent moves in. Status: todo, not started; good fit for a quiet stretch or a new project started there.
- **Gang territory from the start of the next run** (Ken, 2026-11-19: "next run (not next cycle) we get into
  the game earlier and more productively"). Territory and power survive installs, and Human Trafficking's money and
  respect scale with territory^1.5 (about 6.5x at 50% vs our 14%; wanted gain falls). So land taken early pays in
  every later cycle of the run. Early trial reading: 4 members took power 1 -> 1,036 in ~25 min vs the rival's +96
  (docs/gang-territory-trial.md). Plan for the next BitNode with a gang: once the roster is full, keep a Territory
  Warfare cohort from the first cycle; clash when the odds gates pass; size the cohort from this trial's
  respect-given-up numbers. Status: for the next run's startup plan; confirm with the trial result first.
- **Early-crime chooser for fresh BitNodes** (Ken, 2026-11-16). player_activity_controller.js (36.8GB) cannot fit on a
  32GB fresh home, so BN10 run 4 sat ~50 min on Shoplift (str/def 1; Shoplift trains only dex/agi; karma 0.05/s).
  Build a ~12-16GB one-shot loop (getCrimeChance 5GB, commitCrime 5GB, sleeve setToCommitCrime 4GB) that steps player
  and sleeves Shoplift -> Mug -> Homicide by money and karma per second, and exits when the controllers fit.
  Gain: karma (the gang gate) an hour or so sooner per fresh BitNode. Status: **built 2026-11-21** (`core/player/early_crime.js` + `early_crime_logic.js`, ~11.25GB by hand count; startup.js runs it after capital_bootstrap.js): money mode until home 64GB, then karma; ranks crimes by the game's chance formula (player stats; sleeves at fresh stats); hands each side to its controller and exits when both run. Verified live only on the exit path (BN12, controllers already up); first real run is the next fresh BitNode. BN12 day one (2026-11-21) numbers: sleeves start at stats 1 and shock 98 whatever their memory, so their only output is karma and Homicide gives 2.3x Shoplift's; the player at dex/agi 82, str/def 1 earns 3x Shoplift's karma on Homicide. The controllers fit only at 256GB (crime) and above (sleeves, 30.4GB), about an hour in. Stand-ins used: crime_now.js and core/dev/sleeves_crime_now.js with Homicide.

- **Install 4 cost no rank/h; installs are cheap in BN6** (2026-11-16 13:15, cycle review). Rank (metrics log):
  41.7k at 10:50, 48.8k at 11:20, 69.6k at 12:20, 103.7k at 13:15. Rank/h was ~8.8k/h over 08:20-10:50 and is
  36k/h now (bladeburner_status, 1h window). Strength fell 492 -> 259 at the install and was back to 444 in two
  hours; Assassination stayed at 0.98-1.00 odds. Rank/h rises with rank itself (skill points: Blade's Intuition
  95, Cloak 91; ops and black ops unlocking), so the dip the 09:15 plan feared did not show. Expected gain:
  shorter cycles once a worthwhile batch is affordable, so combat and Bladeburner augs compound sooner.
  Status: weigh at each install decision; no code.
- **Interim install plan is dearest-first, not by value** (2026-11-16 13:15; shipped 2026-11-17 23:25 as `planByValue`, see that check). With $0.94b and empty
  `priorityAugs`, `installPlan` is FocusWire ($900m, value 0.06) + Neural Wit Amplifier (value 0), while Bionic
  Spine ($125m, 0.56), Combat Rib I ($24m, 0.19), Augmented Targeting II, Neurotrainer II/III, Bionic Legs
  ($375m, 0.47) are rep-ready. The gang's gear cap reserves `installPlan.cost`, so it guards the wrong batch.
  A long `priorityAugs` list is not a fix: `planPurchases` picks nothing when the whole list cannot be reserved,
  which empties the plan and lifts the gang cap. Fix: order picks by value per cost (or value, then price),
  keeping the 1.9 step and prerequisites, with tests. Expected gain: a better interim batch and a correct gang
  reserve. Status: open; needs a tested change to `aug_install_logic.js` (it also drives real installs).
- **Checked and rejected: late-cycle cloud RAM loses money** (2026-11-16 13:15). Cycle 3 spent $90.1b on cloud
  and earned $127.5b hacking; buying stopped at 07:50 at 52k GB. Net positive, so `lateCloudDemandFloor` stays 0.5.

- **Leftover sleeves on money crime** (2026-11-16 11:15). With 3 contract types (one sleeve each) and at most 2
  infiltrators, 2-3 sleeves fall to Mug; at 11:15 Tracking (13 < 20) idled a third. Options: a third infiltrator
  (refill grows as sqrt(n): +22%, and op counts feed the player's Assassination), Diplomacy when city chaos rises,
  or sleeve Training for black-op odds. Evidence needed: Mug $/h per sleeve vs value of counts. Status: open;
  measure after the post-install cycle review.
- **Sleeve buyer logs `name` as missing for aug purchases** (11:04-11:11 entries show no name). Minor, logging only.
  Status: to fix when next in sleeve_buyer.

- **Sleeves idle ~90 s after an install**: the controller assigned faction work from the pre-install readiness file
  (factions not yet rejoined) and the game threw. Self-heals when readiness refreshes; a membership guard would
  close it. Minor. Status: to fix when next in sleeve code.

- **Gang gear choice for a combat gang.** Since equipment buying came on (2026-11-16 08:10) the controller also
  buys rootkits (hacking gear) for Slum Snakes, whose members do combat tasks. Cheap (1% cap) but likely
  wasted; weight gear by the stats the members' tasks use. Status: to fix.
- **Territory.** Gang power 1 vs strongest rival 1874; territory flat at 14%. Once gear lifts power, turn on
  territory clashes (policy `territoryEnabled`) when win chance is high. Status: watch power.
- **Gang spending vs the install batch** (2026-11-16 09:15). Gang expenses $26b in the hour after equipment buying
  came on (respect 48k -> 579k, Slum Snakes rep/h 35.7k). Cash $11.2b vs a $13.5b batch plan. Gang augs persist
  through installs, so not wasted, but they now set the batch size. Decide before the install whether to pause
  gang buying for the last hour of a cycle. Status: to weigh at the install.
- **Cash sets the size of each install batch** (corrected 2026-11-16, Ken). The next augmentation waits on rep,
  but the batch is cash-limited: at 09:00 the install plan cost $13.5b (4 augs) against $9.9b cash, and all
  22 offered would cost ~$96t because each purchase raises later prices. The money panel's "spare" is only
  cash left after the rep-ready augs. So every outlet (gang gear 1%/item, sleeve augs ~$0.7b/cycle, servers)
  competes with batch size; servers roughly pay for themselves. Status: weigh in the one-currency model.
- **Sleeves idle on contracts for lack of counts.** (2026-11-16 09:17: a near-empty contract no longer holds a sleeve idle; leftover spare sleeves infiltrate, up to 2. Measure Retirement/Bounty Hunter counts and rank/h over the next hours.) By 08:00 every sleeve had 92%+ contract odds, but only
  one sleeve may run each contract and Tracking was down to 1 count, so three sleeves did faction work and
  one crime. More infiltrators would refill counts for more contract sleeves. Part of "sleeves as a team".
- **Install cadence in BN6.** Installs keep Bladeburner rank and skills, so the usual cost of an install
  is lower here; more frequent installs may compound stat multipliers faster. Evidence needed: rank/h
  before and after each install (`metrics.py cycles` once rank is logged). Status: to measure.
- **Bladeburner skill value model.** Points went to Reaper, Evasive System and Cyber's Edge as well as the
  weighted skills; check the value-per-point weights against measured success-chance gains. Status: to review.
- **Stamina rest thresholds (0.55 / 0.95).** Unmeasured share of time spent in the regeneration chamber;
  a narrower band or Training while low might earn more. Status: to measure.

## Done

- 2026-11-16 **Gang spent $59b in cycle 18, 6x the install batch, for zero territory power.** Gear does not raise
  power (only Territory Warfare does). Gang gear now spends only cash above the install plan (`reserveInstallPlan`),
  gang augs 5% of cash, a combat gang buys rootkits only on respect gain (ed99b83).

- 2026-11-16 **Gang bought no equipment all run.** BN6 had no gang_capital_policy.json, so the core default
  (BN2-era "stop gang equipment purchases") applied. Added a BN6 policy; buying started at once.
- 2026-11-16 **Half the player's Bladeburner time on Diplomacy.** Assassination pushed chaos past 50; now moves
  to a calm city instead (f1bb959). **Black ops stalled** under a 0.9 bar: lowered to 0.6; Typhoon and Zero
  succeeded at 0.68 and 0.72 within minutes.
- 2026-11-16 **Sleeve augmentations never bought in BN6** (Ken's question). sleeve_buyer.js exited outside
  BN10. Fixed f4d8ecd; then per-sleeve batches, combat list, contract-odds priority (cbb0d37). Measure
  sleeve odds and rank/h next cycle against this one (baseline: no sleeve augs).
- 2026-11-16 **Bladeburner rank and sleeve tasks now in metrics_logger** (8a1aba9); the run page charts them.
- 2026-11-16 **Nothing read script status files.** tools/audit.py added (b916843) and put in the 2-hourly check.
- 2026-11-16 **Two crawler.js copies running.** crawler.js now replaces older copies (5b226f2).

## Install verdict flicker (2026-11-26, number review row 10)

BN11 run 2 cycle 3: the advisor's batch average peaked 0.073/h at 3.8h, but the install came at 5.6h (0.038/h). The verdict turned install at 15:37 (4.1h)
and 17:10, and flipped back to wait inside auto install's 5-minute confirm both times, while batchValue swung 0.293 <-> 0.212. Likely cause (unverified):
cloud purchases dip cash so one aug drops out of the affordable batch for a pass. Ideas: record `cashLimited` and batchValue per pass in the advisor status,
then either value the batch against cash plus the capital reserve, or let auto install accept install in 4 of 5 passes. Gain: ~1.5h per affected cycle.
Needs a replay over metrics_log.txt before any change to live install timing.

## BN11 gang floor (2026-11-26, number review row 17)

BN11 run 2: the advisor holds every cycle to the gang faction's 4h minimum. `gangCycleSettles` is on in bn11, but its lapse needs gang rep to cover the gang's augs
(`gangRepNeeded` 1.875m) and Slum Snakes earns ~50-60 rep/h (8 members on Mug People, respect 2.5k -> 7.5k over 21:12-23:12). So the floor waits for rep that cannot
arrive inside a cycle; cycle 4 installed at 4.1h, minutes after the floor. Idea: let the floor lapse when gang rep/h x the cap hours cannot buy the cheapest gang aug
not owned (here 1.9k rep needs ~30h). Gain unknown: depends on whether the batch average peaks before 4h; replay cycles 2-5 in metrics_log.txt first. Live install
timing, so not changed in a check-in.

## BN11 stack floor (2026-11-27, number review row 1)

BN11 run 2: stack_manager has started no stack this run. `planStacks` (core/mcp/stack_logic.js) lets the first stack start short of its full need only with a
budget of 20 batches (`minBudgetBatches`). At hacking 389 and hackFraction 0.4 one batch is 2.8-4.5TB (omega-net 3.24TB), so the floor is 57-90TB, while the fleet's
stack capacity is 19.35TB (0.9 of 25 servers, 21.5TB) and installs reset the fleet each cycle. Formula estimates at 01:12: omega-net $15.6k/s per TB, the-hub $9.9k/s,
against MCP's target yield $7.4k/s per TB. A full-fleet omega-net stack would be ~$0.30m/s by estimate vs all hacking now $0.12m/s (1h rate), out of ~$1.85m/s income
(darknet $1.73m/s), so the gain is ~+10% of income at best, before prep time. Ideas: a lower first-stack floor (e.g. 5 batches), or a smaller hackFraction in bn11 so
batches are smaller. Doubts: with 5 batches in flight the prep cost and any reset weigh more; stacks would take the RAM MCP and xp_filler use for hacking exp toward the
4500 World Daemon gate. Needs a measured trial (one stack, one cycle) rather than a check-in change; the floor will matter less as hacking rises.

## BN7 stack income filter (2026-12-02)

`planStacks` (core/mcp/stack_logic.js) drops targets under 15% of the best target's full income, even when the fleet is too small to run that best one. Live on 24TB: no stack; harakiri-sushi partial would estimate ~$2.8m/s (formula, unmeasured) against ~$0.5m/s hacking now (cycle average). Idea: take the 15% bar only from targets that could start in the available room. Needs a unit test and a measured before/after; check `BN11 stack floor` alongside.

## BN7 cloud payback (2026-12-02, number review row 8)

Per cycle (metrics_log `income`, cycles 2-6): servers -$23b to -$58b, hacking +$8b to +$30b, darknet +$18b to +$47b. Capital manager buys RAM with no payback test (cloudDemandFloor 0 early in a cycle). Candidate: skip an upgrade whose price exceeds what that RAM is expected to earn before the next install. Check first what cash gang equipment and sleeve augs would use, and whether hacking exp matters. Applies to later low-money nodes (BN14 script money x0.3). Not tested.

Row 9 (2026-12-03): the existing switch would do it without code: `cloud_ram` "valued" in the game-only `valuation_flags.json` (run stamp 1796163155535). Shadow this run refused 49 upgrades, $59.5b, granted 382, $64.9b. Not flipped: the lost hacking money and exp are not measured against the batch gain.

## BN7 IPvGO (2026-12-03, number review row 22)

`ipvgo_player.js` is delivered but not running; home has spare RAM (512 of 1,024GB used). Playing Tetrads would add combat levels. Not started: black ops currently wait on Bladeburner rank, and the win rate and freeze risk of a new opponent are unmeasured. Revisit if a black op is held by success chance instead of rank (and for BN14).

## Stale stack budgets idle the fleet (2026-12-05, BN14)

`stack_manager.js` fixes a stack's `ramBudget` when it starts, and `xp_filler.js` keeps clear the sum of budgets. As hacking rises, batch times shorten and the RAM needed falls (omega-net 2.0PB budget vs 0.76PB needed; the-hub 2.9PB vs 1.2PB). Idea: the filler reserves min(budget, current `ramNeeded`). Before changing: sample in-flight RAM over several drains, and measure the filler's exp per PB. Risk: a reset or re-prep may need more than `ramNeeded`.
