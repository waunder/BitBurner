# BN13 rehearsal, 2026-12-12 (build session)

Disposable copies of the game (headless Chrome serving the game's own 3.0.2 files from build/bn8-rehearsal/app, every
other host unresolvable), each with its own clone daemon. Port sets: a = 9098/9636/13028/13029, b = 9099/9637/13030/13031.
The real game's 9222/12525/12526/12527 were never addressed. Start save: the BN9 rehearsal's copy save at BN9 entry,
DOCTORED ready for its World Daemon (The Red Pill, hacking exp, five port programs, home 1024GB, the World Daemon link).
Only the entry into BN13 and fresh-BN13 behaviour are under test. `rehearse.py` (RUN=, WATCH_HOURS=, PORTS=, RESUME=).

| Run | Code | Result |
|---|---|---|
| 1, 2 | 10:30 session (d08dc2e) | 1: finish STOP (home 32GB in the start save; fixed by doctoring). 2: entered BN13; the session stopped after 3 min. |
| 3 | + main merged | a PASS; diagnostic: 23.95GB of 32GB used by core residents, early_crime.js and mcp.js never start, no hashes, player idle at $200k. crime_start.js (7.2GB) started by hand: Shoplift, ~$6m/h. |
| 4 | + `bootstrapScripts`/crime_start.js (8f48004) | 3 of 6. Crime started by capital_bootstrap with no manual step; 64GB at 40 min; at 64GB residents used 61.7GB and stanek_setup.js (15.9GB) waited; never reached 128GB in 1.85h. |
| 5 | + `homeHoldFiles` (a9fa19f) | 3 of 6 at 1.85h (same as 4: still 64GB, hold of 31.9GB published). Its end save feeds run 6. |
| 6 | resume of run 5's game (same nodeResetAt) | **5 of 6, b re-judged PASS → 6 of 6.** |

Run 6 (observed, game time from the BN13 entry in run 5):
- b: the Gift accepted at 153 min with no manual step, from Sector-12 (no travel), nothing but NeuroFlux owned or queued
  before it. The rehearsal's own parser read Church membership as missing (3.0.2 saves faction fields without a `data`
  wrapper; membership is `player.factions`); re-judged from end6.save: factions ['Church of the Machine God'], rep 8458,
  augmentations NeuroFlux + Genesis, nothing queued (run-6-recheck-b.txt). The parser in rehearse.py is fixed.
- c: 6 fragments placed (0, 1 Hacking; 25 Rep; 5 HackingSpeed; 6 HackingMoney; 7 HackingGrow), charger 16 threads at 128GB,
  relaunched at 32 when home reached 256GB; highest charge 16 -> 32, charge count ~406.
- d: hacking-exp multiplier 1.4564 at entry (no Gift) -> 1.5736 with the Gift at charge 16 -> 1.7595 at charge 32
  (x1.208 against no Gift, observed). Hacking exp 1228/h over the last 30 min, ~1016/h without the Gift (computed from the
  multiplier ratio). Formula check: 1.4564 x 0.9 x 1.0956^2 = 1.5735 (computed) vs 1.5736 (observed).
- e: home 32 -> 64 -> 128 -> 256GB, 17 residents, cloud 0, player working (Shoplift) from entry.
- f: the advisor never said install before the Gift; after it, "best next Stanek's Gift - Awakening in 80.1h".

Not shown: player_activity_controller.js (41.95GB) had not started by 256GB, so the player stayed on Shoplift (hacking
21 after ~3.7h) instead of study or faction work; hacking 9000 at level x0.25 is the long pole. The 0.25 charger share
against MCP's use of the same RAM is unmeasured. No install in BN13 was rehearsed.
