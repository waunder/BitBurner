#!/usr/bin/env python3
"""Pace line for each check-in: every end-game gate's current value, target, rate, ETA, and the change since the
last check-in, from the newest metrics_log.txt line (the advisor's `endgame` block, endgame_logic.js). Also says
when Ken should be told: a gate's ETA later at three check-ins in a row, or a gate with no progress for 6h.
(Ken, 2026-12-10: "What I do not expect is that you will watch and yet fail to wonder.")

    .venv/bin/python3 tools/pace.py            # print the pace line and any alert (changes nothing)
    .venv/bin/python3 tools/pace.py --record   # also append this check-in's row to runtime/pace_history.jsonl

Reads runtime/metrics_log.txt (pulled from the game). Writes runtime/pace_history.jsonl with --record only.
Exit 0 always; an alert is printed as a line starting `ALERT:` for the check-in to send with tools/notify.py.

With no endgame block (BN9 and any node whose advisor has none), the hacking multiplier is read from the game's
autosave instead (read-only, tools/run_page_data.py), and the per-install history from runtime/pace_history.jsonl
plus this run's pre-install backups in saves/ (values cached in runtime/pace_backup_mults.json). A second line
then reports the multiplier gate against profiles/<active profile>/pace.json `hackingMult` (repo-only config).
"""
from __future__ import annotations

import argparse
import gzip
import json
import math
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
METRICS = REPO / "runtime" / "metrics_log.txt"
HISTORY = REPO / "runtime" / "pace_history.jsonl"
BACKUP_CACHE = REPO / "runtime" / "pace_backup_mults.json"
SAVES = REPO / "saves"
MANIFEST = REPO / "sync_manifest.json"
STALL_H = 6.0
WORSEN_RUN = 3        # check-ins in a row with a later ETA, counting this one
WORSEN_SLACK_H = 0.5  # an ETA must move later by more than this to count


def latest_metrics(text: str) -> dict | None:
    for line in reversed(text.splitlines()):
        line = line.strip()
        if line.startswith("{"):
            try:
                return json.loads(line)
            except ValueError:
                continue
    return None


def player_mults(save: dict) -> dict:
    """The hacking multipliers and run/cycle stamps of one save (the game's {ctor, data} object)."""
    import run_page_data as rpd
    p = rpd.unwrap(json.loads(save["data"]["PlayerSave"]))
    m = p.get("mults") or {}
    return {"node": p.get("bitNodeN"), "nodeResetAt": p.get("lastNodeReset"), "resetAt": p.get("lastAugReset"),
            "savedAt": p.get("lastSave"), "hackMult": m.get("hacking"), "hackExpMult": m.get("hacking_exp")}


def read_live_save() -> dict | None:
    """The newest autosave, read-only. None when there is none or it cannot be read (e.g. mid-write)."""
    try:
        import run_page_data as rpd
        found = rpd.newest_blob(rpd.blob_dir())
        return player_mults(rpd.decode_blob(found[1].read_bytes())) if found else None
    except Exception:
        return None


def backup_points(saves: Path, node_reset: int | None, cache_path: Path) -> list[dict]:
    """This run's pre-install backups (one per install): each gives the multiplier of the cycle it ended."""
    if not node_reset or not saves.is_dir():
        return []
    try:
        cache = json.loads(cache_path.read_text())
    except (OSError, ValueError):
        cache = {}
    out, changed = [], False
    for f in sorted(saves.glob("pre-install-*.json.gz")):
        st = f.stat()
        if st.st_mtime * 1000 < node_reset:
            continue  # written before this run began
        key = f"{f.name}:{st.st_size}"
        if key not in cache:
            try:
                cache[key] = player_mults(json.loads(gzip.open(f).read()))
            except Exception:
                cache[key] = None
            changed = True
        pt = cache[key]
        if pt and pt.get("nodeResetAt") == node_reset and pt.get("hackMult") is not None:
            out.append(pt)
    if changed:
        try:
            cache_path.parent.mkdir(parents=True, exist_ok=True)
            cache_path.write_text(json.dumps(cache, indent=1))
        except OSError:
            pass
    return out


def active_profile(manifest: Path = MANIFEST) -> str | None:
    try:
        return json.loads(manifest.read_text()).get("profile")
    except (OSError, ValueError):
        return None


def mult_target(profile: str | None, root: Path = REPO) -> dict | None:
    if not profile:
        return None
    try:
        return json.loads((root / "profiles" / profile / "pace.json").read_text()).get("hackingMult")
    except (OSError, ValueError):
        return None


def pace_row(m: dict, save: dict | None = None) -> dict:
    """One check-in's gates from a metrics line, plus the save's multipliers when the save is of this cycle."""
    eg = m.get("endgame") or {}
    ts = m["ts"]
    def eta(hours):
        return None if hours is None else ts + hours * 3600e3
    exp = (m.get("exp") or {}).get("hacking")
    if save and m.get("resetAt") is not None and save.get("resetAt") != m.get("resetAt"):
        save = None  # the save and the metrics line are from different cycles; do not mix them
    save = save or {}
    return {
        "ts": ts, "resetAt": m.get("resetAt"), "nodeResetAt": save.get("nodeResetAt"),
        "phase": eg.get("phase"), "hold": eg.get("hold"),
        "verdict": m.get("verdict"), "mult": eg.get("mult") if eg.get("mult") is not None else save.get("hackMult"),
        "hackMult": save.get("hackMult"), "hackExpMult": save.get("hackExpMult"),
        "count": {"now": m.get("installedCount"), "target": 30},
        "hacking": {"now": (m.get("skills") or {}).get("hacking"), "target": 2500, "exp": exp,
                    "rate": eg.get("expPerHour"), "hoursLeft": eg.get("hackHours"), "eta": eta(eg.get("hackHours"))},
        "cash": {"now": m.get("netWorth") if m.get("netWorth") is not None else m.get("money"), "target": 100e9,
                 "rate": eg.get("cashGrowthMeasured"), "hoursLeft": eg.get("cashHours"), "eta": eta(eg.get("cashHours"))},
    }


def cycle_mults(row: dict, history: list[dict], backups: list[dict]) -> list[dict]:
    """One point per cycle of this run, oldest first: {resetAt, hackMult}. Later samples of a cycle win."""
    node = row.get("nodeResetAt")
    if node is None:
        return []
    pts = [(b.get("savedAt") or 0, b["resetAt"], b["hackMult"]) for b in backups if b.get("nodeResetAt") == node]
    pts += [(r["ts"], r["resetAt"], r["hackMult"]) for r in history
            if r.get("nodeResetAt") == node and r.get("hackMult") is not None and r.get("resetAt") is not None]
    if row.get("hackMult") is not None:
        pts.append((row["ts"], row["resetAt"], row["hackMult"]))
    by_cycle = {}
    for at, reset, mult in sorted(pts, key=lambda p: p[0]):
        by_cycle[reset] = mult
    return [{"resetAt": r, "hackMult": by_cycle[r]} for r in sorted(by_cycle)]


def mult_gate(row: dict, cycles: list[dict], target: dict | None) -> dict | None:
    """Multiplier gate: now, needed, gain per install (added and compounding), installs and hours left."""
    x = row.get("hackMult")
    if x is None:
        return None
    g = {"now": x, "needed": (target or {}).get("needed"), "low": (target or {}).get("low"),
         "gate": (target or {}).get("gate"), "installs": len(cycles) - 1 if len(cycles) > 1 else 0,
         "perInstall": None, "ratio": None, "hoursPerInstall": None,
         "installsLeft": None, "hoursLeft": None, "installsLeftCompound": None, "hoursLeftCompound": None}
    k = g["installs"]
    if k > 0:
        first, last = cycles[0], cycles[-1]
        g["perInstall"] = (last["hackMult"] - first["hackMult"]) / k
        if first["hackMult"] > 0 and last["hackMult"] > 0:
            g["ratio"] = (last["hackMult"] / first["hackMult"]) ** (1 / k)
        g["hoursPerInstall"] = (last["resetAt"] - first["resetAt"]) / 3600e3 / k
    y = g["needed"]
    if y is not None:
        if x >= y:
            g["installsLeft"] = g["installsLeftCompound"] = 0
            g["hoursLeft"] = g["hoursLeftCompound"] = 0.0
        else:
            if g["perInstall"] and g["perInstall"] > 0:
                g["installsLeft"] = math.ceil((y - x) / g["perInstall"])
            if g["ratio"] and g["ratio"] > 1:
                g["installsLeftCompound"] = math.ceil(math.log(y / x) / math.log(g["ratio"]))
            if g["hoursPerInstall"]:
                for n, h in (("installsLeft", "hoursLeft"), ("installsLeftCompound", "hoursLeftCompound")):
                    if g[n] is not None:
                        g[h] = g[n] * g["hoursPerInstall"]
    return g


def _fmt_money(x):
    if x is None:
        return "?"
    for unit, div in (("t", 1e12), ("b", 1e9), ("m", 1e6)):
        if abs(x) >= div:
            return f"${x / div:.3g}{unit}"
    return f"${x:,.0f}"


def _fmt_h(h):
    return "?" if h is None else f"{h:.1f}h"


def _clock(ms):
    return "?" if ms is None else time.strftime("%m-%d %H:%M", time.localtime(ms / 1000))


def _mult(x):
    return "?" if x is None else f"{x:.3g}"


def line(row: dict, prev: dict | None) -> str:
    def delta(gate, fmt):
        if not prev or prev.get(gate, {}).get("now") is None or row[gate]["now"] is None:
            return ""
        if prev.get("resetAt") != row.get("resetAt") and gate != "count":
            return " (install since)"
        d = row[gate]["now"] - prev[gate]["now"]
        return f" ({'+' if d >= 0 else ''}{fmt(d)})"
    h, c, n = row["hacking"], row["cash"], row["count"]
    parts = [
        f"count {n['now']}/{n['target']}{delta('count', lambda d: f'{d:g}')}",
        f"hacking {h['now']}/{h['target']} at {h['rate'] or '?'} exp/h, mult {_mult(row.get('mult'))}, "
        f"{_fmt_h(h['hoursLeft'])} left, ETA {_clock(h['eta'])}{delta('hacking', lambda d: f'{d:g}')}",
        f"net worth {_fmt_money(c['now'])}/{_fmt_money(c['target'])} at ln {c['rate'] if c['rate'] is not None else '?'}/h measured, "
        f"{_fmt_h(c['hoursLeft'])} left at the configured rate, ETA {_clock(c['eta'])}{delta('cash', _fmt_money)}",
    ]
    return f"Pace ({row.get('phase') or 'no endgame block'}, verdict {row.get('verdict')}): " + "; ".join(parts)


def gate_line(g: dict, row: dict, profile: str | None) -> str:
    """'hacking multiplier now X of ~Y needed, +Z per install, ETA by installs/hours (computed)'."""
    exp = f" (hacking_exp {_mult(row.get('hackExpMult'))})" if row.get("hackExpMult") is not None else ""
    if g["needed"] is None:
        head = f"Gate: hacking multiplier now {_mult(g['now'])}{exp}, no target (profiles/{profile}/pace.json)"
    else:
        low = f" (~{_mult(g['low'])} with study)" if g.get("low") is not None else ""
        head = (f"Gate ({g.get('gate') or 'hacking multiplier'}): hacking multiplier now {_mult(g['now'])}{exp} "
                f"of ~{_mult(g['needed'])} needed{low}")
    if g["perInstall"] is None:
        return head + ", per-install gain unknown (one cycle sampled so far)"
    rate = (f", +{g['perInstall']:.3g} per install (x{g['ratio']:.3g}) over {g['installs']} installs "
            f"at {g['hoursPerInstall']:.1f}h each")
    if g["needed"] is None:
        return head + rate
    if g["now"] >= g["needed"]:
        return head + rate + "; reached"
    def eta(n, h, how):
        if n is None:
            return f"{how}: no ETA (no gain)"
        clock = f", ETA {_clock(row['ts'] + h * 3600e3)}" if h is not None else ""
        return f"{how}: {n} installs, {_fmt_h(h)}{clock}"
    return (head + rate + "; " + eta(g["installsLeft"], g["hoursLeft"], f"at +{g['perInstall']:.3g}") + "; "
            + eta(g["installsLeftCompound"], g["hoursLeftCompound"], f"compounding x{g['ratio']:.3g}" if g["ratio"] else "compounding")
            + " (computed)")


def alerts(history: list[dict], row: dict) -> list[str]:
    """Ken is told when a gate's ETA got later at WORSEN_RUN check-ins in a row (one cycle), or a gate shows no
    progress over STALL_H hours (same cycle; across an install the hacking gate counts a higher multiplier).
    Rows from another run (BitNode) are not compared, and a multiplier that was not read is not a stall."""
    out = []
    rows = history + [row]
    for gate in ("hacking", "cash"):
        tail = rows[-(WORSEN_RUN + 1):]
        if len(tail) == WORSEN_RUN + 1 and len({r.get("resetAt") for r in tail}) == 1:
            etas = [r[gate].get("eta") for r in tail]
            if all(e is not None for e in etas) and all(b - a > WORSEN_SLACK_H * 3600e3 for a, b in zip(etas, etas[1:])):
                out.append(f"{gate} ETA later at {WORSEN_RUN} check-ins in a row: now {_clock(etas[-1])}")
    node = row.get("nodeResetAt")
    def this_run(r):
        # Once this run's start is known, a row is this run's when stamped so, or (older rows) reset after it.
        return node is None or r.get("nodeResetAt") == node or (
            r.get("nodeResetAt") is None and (r.get("resetAt") or 0) >= node)
    old = [r for r in history if row["ts"] - r["ts"] >= STALL_H * 3600e3 and this_run(r)]
    if old:
        then = old[-1]
        same = then.get("resetAt") == row.get("resetAt")
        hn, ht = row["hacking"]["now"], then["hacking"]["now"]
        if same and hn is not None and ht is not None and hn <= ht and hn < row["hacking"]["target"]:
            out.append(f"hacking no progress in {STALL_H:g}h ({ht} -> {hn})")
        mn, mt = row.get("mult"), then.get("mult")
        if not same and mn is not None and mt is not None and mn <= mt and hn is not None and hn < row["hacking"]["target"]:
            out.append(f"hacking multiplier no higher after {STALL_H:g}h ({_mult(mt)} -> {_mult(mn)})")
        cn, ct = row["cash"]["now"], then["cash"]["now"]
        if same and cn is not None and ct is not None and cn <= ct and cn < row["cash"]["target"]:
            out.append(f"net worth no progress in {STALL_H:g}h ({_fmt_money(ct)} -> {_fmt_money(cn)})")
        nn, nt = row["count"]["now"], then["count"]["now"]
        if nn is not None and nt is not None and nn <= nt and nn < row["count"]["target"]:
            out.append(f"augmentation count no progress in {STALL_H:g}h ({nt} -> {nn})")
    return out


def read_history(path: Path) -> list[dict]:
    if not path.exists():
        return []
    rows = []
    for l in path.read_text().splitlines():
        try:
            rows.append(json.loads(l))
        except ValueError:
            pass
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--record", action="store_true")
    ap.add_argument("--metrics", default=str(METRICS))
    ap.add_argument("--history", default=str(HISTORY))
    ap.add_argument("--save", default=None, help="a save backup (.json.gz) to read instead of the live autosave; "
                                                 "'none' to read no save")
    ap.add_argument("--saves", default=str(SAVES), help="folder of pre-install backups")
    ap.add_argument("--backup-cache", default=str(BACKUP_CACHE))
    ap.add_argument("--profile", default=None, help="profile whose pace.json holds the target (default: active)")
    a = ap.parse_args(argv)
    m = latest_metrics(Path(a.metrics).read_text()) if Path(a.metrics).exists() else None
    if not m:
        print("Pace: no metrics line")
        return 0
    history = read_history(Path(a.history))
    endgame = bool(m.get("endgame"))
    save = None
    if not endgame and a.save != "none":
        if a.save:
            try:
                save = player_mults(json.loads(gzip.open(a.save).read()))
            except Exception:
                save = None
        else:
            save = read_live_save()
    row = pace_row(m, save)
    print(line(row, history[-1] if history else None))
    if not endgame:
        if row.get("hackMult") is None:
            print("Gate: hacking multiplier not read (no autosave of this cycle)")
        else:
            profile = a.profile or active_profile()
            backups = backup_points(Path(a.saves), row.get("nodeResetAt"), Path(a.backup_cache))
            g = mult_gate(row, cycle_mults(row, history, backups), mult_target(profile))
            row["multGate"] = g
            print(gate_line(g, row, profile))
    for alert in alerts(history, row):
        print("ALERT: " + alert)
    if a.record:
        with Path(a.history).open("a") as f:
            f.write(json.dumps(row) + "\n")
    return 0


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    raise SystemExit(main())
