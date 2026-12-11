# Build brief: keep workers off Hacknet servers (BN9 blocker)

**Done 2026-12-11 by the BN9 build session**: profiles/bn9 lists bitnode 9 (rehearsal 7 passed 6 of 6,
docs/evidence/bn9-rehearsal-2026-12-10/). The brief below is kept as written; facts found since are under "BN9 facts".
A second blocker the brief did not foresee: the game THROWS on money/level/ports calls for a Hacknet server, which
crashed capital_manager in a copy; every such scan now skips them.

Written 2026-12-10 03:15 Mac by a scheduled check-in. **Not filed** with the runner: the check-in's stored prompt
forbids writes outside this repository, while AGENTS.md "Look ahead" asks for a request in
`IT/runner/requests/`. A session allowed to write there can file it from this brief (one request per blocker).

## Blocker

Read from code, not observed in a game. These pick worker hosts by root access and RAM, with no Hacknet server
exclusion:

- `core/mcp/xp_filler.js` `rootedHosts`
- `core/mcp/mcp.js` worker-host selection (near line 940)
- `core/mcp/mcpMulti.js` `getWorkerHosts` (near line 360)

A Hacknet server's hash rate falls as its used RAM rises (`core/capital/hacknet_logic.js`), so in BN9 workers
there would cut the node's main income. Also check `share_deploy.js`, `fleet_ram.js` and `mcp_watchdog.js`.

## Wanted

One shared predicate for "is a Hacknet server" (confirm the hostname form in the game; do not assume it), used by
every host picker, with tests. No change in behaviour where there are no Hacknet servers.

## Already built

`hacknet_manager.js` and `hacknet_logic.js` (listed in `profiles/bn9`), a BN9 `capital_policy.json`.
Still open for BN9: see the notes in `profiles/bn9/profile.json`; `bitnodes` stays empty until a fresh-BN9 copy
rehearsal passes.

## BN9 facts (build session 2026-12-10)

Read from the game's own bundle (Bitburner 3.0.2, `main.bundle.js` unpacked to build/bn8-rehearsal/app), marked
**bundle**; seen in the fresh-BN9 copies (rehearsals 3 and 4), marked **observed**; derived, marked **computed**.

- Hacknet server hostname: `hacknet-server-${n}` in BN9 or with Source-File 9, else `hacknet-node-${n}`; the game
  refuses both prefixes for any other server (**bundle**). Hence `core/lib/host_kind.js`.
- Entry: the game gives a free Hacknet server, level 100, 10 cores, cache 5 (**bundle**); observed `hacknet-server-0`
  level 100, 1GB, 10 cores, 0.358 hashes/s, capacity 1024 (**observed**). Selling at 4 hashes per $1m that is about
  $322m/h (**computed**), more than every other BN9 income at the start.
- Start money: $1k (+ donations) as in most nodes, not "x0.1": `ServerStartingMoney 0.1` is the servers' money
  (**bundle**; the old draft note was wrong). $1,262 in the copy at entry (**observed**). Home 32GB (**observed**).
- Multipliers (`case 9`, **bundle**): hacking level x0.5, other stats x0.45, server max money x0.01, server starting
  money x0.1, starting security x2.5, home RAM cost x5, cloud server limit 0, crime money x0.5, script hack money x0.1,
  hack exp x0.05, 4S x5/x4, corporation x0.5/0.75/0.8, Bladeburner x0.9 / skill cost x1.2, gang softcap 0.8, gang
  unique augs x0.25, Stanek x0.5 / +2 size, darknet money x0.05, World Daemon x2 (hacking 6000).
  **HacknetNodeMoney is not set, so 1** (uncut); faction work, company work and class/gym exp are uncut.
- Incomes cut: hacking scripts (x0.1 money on x0.01 servers: about 1/1000), crime x0.5, darknet x0.05, no cloud.
  Uncut: Hacknet hashes, faction and company work.
- `HackExpGain 0.05` applies only to exp from hack/grow/weaken scripts (the bundle's exp function multiplies it in;
  class and faction-work exp use their own multipliers, both 1 here). So hacking 6000 comes from study and faction
  work, not from MCP: hashes spent on "Improve Studying" (+20% university exp per level) are the lever to measure.
- Hash upgrades (**bundle**, cost per level): Sell for Money 4 ($1m), Sell for Corporation Funds 100, Reduce Minimum
  Security 50, Increase Maximum Money 50, Improve Studying 50, Improve Gym Training 50, Corporation Research 200,
  Bladeburner Rank 250, Bladeburner SP 250, Generate Coding Contract 25, Company Favor 200. Server boosts are worth
  little at 1/1000 hacking money; money first, then study.
- Script RAM by the game's own count in the copy (**observed**): capital_bootstrap 6.6 (was 5.6), capital_manager
  18.95, hacknet_manager 8.7, mcp 16.95, xp_filler 8.9, player_activity_controller 36.8, allocator 5.45,
  graft_controller 12.1, ipvgo_player 28.95, augmentation_readiness 35.35, startup 3.55.
- Home RAM 32->64GB was bought about 10 minutes after entry from hash sales alone, for about $50-60m (**observed**:
  $33m cash at 22:41, 64GB and $1.3m at 22:46 in rehearsal 5); my earlier $160m estimate was wrong.

## Limits for the build session

Work in a clone under `build/`, rehearse on a disposable copy, never touch the real game's ports, push only to this
repository's remote.
