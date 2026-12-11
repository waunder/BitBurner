/**
 * Host kinds shared by every worker-host picker. Pure: no ns calls, so importing it costs no script RAM.
 * 2026-12-10 (BN9 build). Hostname form read from the game's own bundle (Bitburner 3.0.2, main.bundle.js):
 * a Hacknet server is created as `hacknet-server-${n}` (BitNode 9 or Source-File 9; otherwise the name is
 * `hacknet-node-${n}`, and a plain node is not a server), and the game refuses both prefixes for any other
 * server ("is a reserved hostname"), so the prefix alone identifies one.
 * Workers must stay off Hacknet servers: a server's hash rate is multiplied by (1 - ramUsed / maxRam).
 */
export const HACKNET_PREFIXES = ["hacknet-server-", "hacknet-node-"]

export function isHacknetServer(host) {
  const name = String(host ?? "")
  return HACKNET_PREFIXES.some(prefix => name.startsWith(prefix))
}
