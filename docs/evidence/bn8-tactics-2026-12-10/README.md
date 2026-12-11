# BN8 tactics build, 2026-12-10: rehearsals on a disposable copy

Copy started from the live game's last autosave (blob written 18:56:08, node 8, 26 installed, hacking 1819, cash $40m);
the live game closed at 18:56:09 (Remote API close code 1001, not by this session), so no DevTools export was possible.
`rehearse.py` (adapted from bn8-rehearsal-2026-12-08/rehearse3.py): cloned tree, own ports (web 9096, DevTools 9634,
Remote API 12928/12929), headless Chrome with every other name unresolvable, no auto installer. `series*.jsonl` hold
every poll (advisor verdict and `endgame`, trader status, sleeve probe).

## Run 1 (`rehearse.py gate`), 19:01-19:43: 5 of 5 PASS (observed)

- a: `advice.endgame` written with no error; phase `build` at 26 installed; verdict `build` (not hold). Hacking 2500
  read 45h away at multiplier 5.88 and the cycle's 6.6m exp/h; cash $100b 18.4h at the configured 0.30.
- b: copy config count 26 (forced gate phase): verdict `hold` ("both gates in 44.4h this cycle vs 45.8h after an
  install"; the batch was empty), `liquidate` false.
- c: copy config hacking 1000 and cash $100m (gate reached): the trader sold everything, mode
  "liquidating: end-game gate: cash for the invite", holdings $0.
- d: config restored: the trader traded again by itself within about 2 minutes.
- e: metrics_log.txt lines carry `netWorth` and the `endgame` summary.
- Seen on the way: when cash was freed, capital_manager bought SQLInject.exe ($250m), the same one-off "other" $250m
  every live cycle shows. Harmless at the $100b gate; noted. `cashGrowthMeasured` inside a cycle is noisy (it read
  -0.33 here after the forced sale and that purchase): use finished cycles to tune the config.

## Sleeve test (in run 1), 19:02-19:43 (observed in the copy)

Sleeves 0-3 on hacking work at The Black Hand, NiteSec, Tian Di Hui, CyberSec; sleeve 4 at BitRunners beside the
player (the game accepted it); 5-7 idle. All 8 at sync 100, shock 0, hacking 90 at the start (the save's own values).

| | rep/h over 0.66h |
|---|---|
| BitRunners (player + sleeve 4) | 522k (player alone: ~278k/h, live advisor 18:51, not simultaneous) |
| The Black Hand / NiteSec / Tian Di Hui / CyberSec (sleeve alone) | 211k / 204k / 200k / 191k |

Exp: every sleeve gained 5.3e5 hacking exp/h (each working sleeve's gain is shared with the other sleeves and the
player at sync 100), so the player gets about 5 x 1.1e5 = 5e5/h from 5 working sleeves, about 5% of its 9m/h. Sleeve
hacking 90 -> 209 in 40 min, so the rep rate rises. Cash spent on sleeves: 0 (faction work).
Verdict: rep is a clear gain (BitRunners' last 700k of rep for Neurolink and ENM Core V2 in ~1.4h instead of ~2.5h,
computed; in Daedalus, rep the donation would otherwise buy), exp a small one, cash cost none. Enabled as
profiles/bn8/sleeve_faction_work.js. Hacking training (university) was not tried: it costs cash, and the shared exp
from faction work already gives the same channel for free.

## Run 2 (`rehearse.py sleeves`): the assigner itself

19:44-19:55, 2 of 2 PASS (run-2.log, series-sleeves.jsonl): s1 sleeve_faction_work.js came up from bn8's startup by
itself (startup.js -> capital_manager) and put sleeves 0-4 on BitRunners, NiteSec, The Black Hand, Tian Di Hui,
CyberSec (5-7 idle: no sixth faction); no error, nothing failed. `mem`: 19.30GB. s2: sleeve income/spend 0 in
metrics_log; the next pass changed nothing.
