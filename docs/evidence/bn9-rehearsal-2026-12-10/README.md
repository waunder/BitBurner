# BN9 build, 2026-12-10: fresh-BN9 rehearsals on a disposable copy

`rehearse.py` (adapted from bn8-rehearsal-2026-12-08/rehearse3.py): cloned tree from build/bn9-work, own ports (web
9097, DevTools 9635, Remote API 13026/13027), headless Chrome with every other name unresolvable, no auto installer.
It finishes BN8 into BN9 with the clone's real `tools/finish_node.py --next 9 --go --copy`, then polls the copy's save
and status files every minute (`series*.jsonl`).

**Start save, doctored:** saves/rehearsal-bn8-tactics-20261210.json.gz (the live 18:56 autosave, node 8, 26 installed).
Live BN8 is not ready, so the copy gets The Red Pill, hacking exp 1e12 with the matching level (4020 of 3000), the
five port programs, and the World Daemon <-> The-Cave link the game makes at the install that brings The Red Pill.
Only the entry into BN9 and fresh-BN9 behaviour are under test; none of them read those values.

The copy's own tools were driven through `copyget.py` / `copypush.py` (its daemon, port 13027) and
`tools/game_terminal.py --port 9635`; probes `cm_probe.js` and `hn_probe.js`.

## Runs

| run | what it showed (observed) | change made |
|---|---|---|
| 1 | preflight refused: the save's stored hacking level is not recomputed from exp on load | set the level too |
| 2 | backup, push, `finish_node.js` typed; it refused: `ns.serverExists("w0r1d_d43m0n")` false | add the World Daemon link |
| 3 | **entered BN9** on profile bn9, Source-File 8.1, residents up. Free `hacknet-server-0` level 100, 1GB, 10 cores, 0.358 h/s, capacity 1024; cash $1,262; home 32GB. 6.5 min in: cash $2.4m (Shoplift), 157 hashes unsold, capital_manager not running | bootstrap sells hashes; `firstScripts` |
| 4 | hashes sold from entry ($33m by 5 min); home 64GB at ~10 min; then capital_manager died: "getServerRequiredHackingLevel: Cannot be executed on hacknet-server-0. The server must not be a hacknet server." (`readPortsNeeded`). `hn_probe.js`: 14 server calls throw on a Hacknet server | skip Hacknet servers in every such scan |
| 5 | capital_manager, hacknet_manager, mcp running; no script on any Hacknet server (8GB and 4GB ones idle), workers on 2 ordinary hosts. Hash rate 0.358 -> 0.759/s in 32 min (x2.1); spent $196m of $198m sold; **home stuck at 64GB, player idle, hacking 4**; capital_manager saving $159m for 128GB with 13 residents blocked | hacknet_manager holds the home save |
| 6 | with the hold: Hacknet bought nothing (0.358/s flat) while saving. Home 128GB at ~40 min (23:50; never in run 5); then steward, dnet_root, allocator, cct_watcher started, workers on 10 hosts; the player still idle at 23:57 (player_activity_controller 36.8GB not yet up) | still buy what pays back within 1h |

| 7 | **6 of 6 PASS** (run-7-analysis.txt): entered BN9 23:58; home 64GB at 10 min, 128GB at 42, 256GB at 88; hash rate 0.358 -> 1.093/s in 1.97h (5 servers, $1.254b sold, $604m reinvested); nothing ever on a Hacknet server, workers on up to 30 hosts; 18 residents; player working from 01:30 (gym, crime); cloud 0 | bitnodes [9] |

Run 7's harness was killed by the session's 2h background limit at 01:58, after its last poll; checks b-f were applied
to its recorded series by `analyse.py` (same conditions). Home RAM prices observed: 64->128GB $159.3m, 128->256GB
$503.4m. Hash-rate comparison: run 5 (no hold) 0.759/s at 32 min with home stuck at 64GB (stopped there); run 6 (full hold)
0.41/s at 46 min; run 7 (hold plus 1h-payback buys) 0.758/s at 47 min with home already 128GB.

Checks a-e (rehearse.py) would have passed in run 5 while the node starved its real long pole (hacking exp), so check
f was added: home grows past 64GB, the player activity controller runs and the player works.
