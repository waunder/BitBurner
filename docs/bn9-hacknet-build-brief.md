# Build brief: keep workers off Hacknet servers (BN9 blocker)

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

## Limits for the build session

Work in a clone under `build/`, rehearse on a disposable copy, never touch the real game's ports, push only to this
repository's remote.
