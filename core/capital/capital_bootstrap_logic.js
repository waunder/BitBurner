/** capital_bootstrap.js rules (pure). */

/** capital_policy `bootstrapScripts` not yet started, in order. Bad or missing policy: none. */
export function bootstrapPending(policyText, started = new Set()) {
  let policy = {}
  try { policy = JSON.parse(policyText || "{}") || {} } catch { return [] }
  const list = Array.isArray(policy.bootstrapScripts) ? policy.bootstrapScripts.map(String).filter(Boolean) : []
  return [...new Set(list)].filter((f) => !started.has(f))
}
