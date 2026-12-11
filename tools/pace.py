#!/usr/bin/env python3
"""Pace line for each check-in: every end-game gate's current value, target, rate, ETA, and the change since the
last check-in, from the newest metrics_log.txt line (the advisor's `endgame` block, endgame_logic.js). Also says
when Ken should be told: a gate's ETA later at three check-ins in a row, or a gate with no progress for 6h.
(Ken, 2026-12-10: "What I do not expect is that you will watch and yet fail to wonder.")

    .venv/bin/python3 tools/pace.py            # print the pace line and any alert (changes nothing)
    .venv/bin/python3 tools/pace.py --record   # also append this check-in's row to runtime/pace_history.jsonl

Reads runtime/metrics_log.txt (pulled from the game). Writes runtime/pace_history.jsonl with --record only.
Exit 0 always; an alert is printed as a line starting `ALERT:` for the check-in to send with tools/notify.py.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
METRICS = REPO / "runtime" / "metrics_log.txt"
HISTORY = REPO / "runtime" / "pace_history.jsonl"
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


def pace_row(m: dict) -> dict:
    """One check-in's gates from a metrics line."""
    eg = m.get("endgame") or {}
    ts = m["ts"]
    def eta(hours):
        return None if hours is None else ts + hours * 3600e3
    exp = (m.get("exp") or {}).get("hacking")
    return {
        "ts": ts, "resetAt": m.get("resetAt"), "phase": eg.get("phase"), "hold": eg.get("hold"),
        "verdict": m.get("verdict"), "mult": eg.get("mult"),
        "count": {"now": m.get("installedCount"), "target": 30},
        "hacking": {"now": (m.get("skills") or {}).get("hacking"), "target": 2500, "exp": exp,
                    "rate": eg.get("expPerHour"), "hoursLeft": eg.get("hackHours"), "eta": eta(eg.get("hackHours"))},
        "cash": {"now": m.get("netWorth") if m.get("netWorth") is not None else m.get("money"), "target": 100e9,
                 "rate": eg.get("cashGrowthMeasured"), "hoursLeft": eg.get("cashHours"), "eta": eta(eg.get("cashHours"))},
    }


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
        f"hacking {h['now']}/{h['target']} at {h['rate'] or '?'} exp/h, mult {row.get('mult') or '?'}, "
        f"{_fmt_h(h['hoursLeft'])} left, ETA {_clock(h['eta'])}{delta('hacking', lambda d: f'{d:g}')}",
        f"net worth {_fmt_money(c['now'])}/{_fmt_money(c['target'])} at ln {c['rate'] if c['rate'] is not None else '?'}/h measured, "
        f"{_fmt_h(c['hoursLeft'])} left at the configured rate, ETA {_clock(c['eta'])}{delta('cash', _fmt_money)}",
    ]
    return f"Pace ({row.get('phase') or 'no endgame block'}, verdict {row.get('verdict')}): " + "; ".join(parts)


def alerts(history: list[dict], row: dict) -> list[str]:
    """Ken is told when a gate's ETA got later at WORSEN_RUN check-ins in a row (one cycle), or a gate shows no
    progress over STALL_H hours (same cycle; across an install the hacking gate counts a higher multiplier)."""
    out = []
    rows = history + [row]
    for gate in ("hacking", "cash"):
        tail = rows[-(WORSEN_RUN + 1):]
        if len(tail) == WORSEN_RUN + 1 and len({r.get("resetAt") for r in tail}) == 1:
            etas = [r[gate].get("eta") for r in tail]
            if all(e is not None for e in etas) and all(b - a > WORSEN_SLACK_H * 3600e3 for a, b in zip(etas, etas[1:])):
                out.append(f"{gate} ETA later at {WORSEN_RUN} check-ins in a row: now {_clock(etas[-1])}")
    old = [r for r in history if row["ts"] - r["ts"] >= STALL_H * 3600e3]
    if old:
        then = old[-1]
        same = then.get("resetAt") == row.get("resetAt")
        hn, ht = row["hacking"]["now"], then["hacking"]["now"]
        if same and hn is not None and ht is not None and hn <= ht and hn < row["hacking"]["target"]:
            out.append(f"hacking no progress in {STALL_H:g}h ({ht} -> {hn})")
        if not same and (row.get("mult") or 0) <= (then.get("mult") or 0) and hn is not None and hn < row["hacking"]["target"]:
            out.append(f"hacking multiplier no higher after {STALL_H:g}h ({then.get('mult')} -> {row.get('mult')})")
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
    a = ap.parse_args(argv)
    m = latest_metrics(Path(a.metrics).read_text()) if Path(a.metrics).exists() else None
    if not m:
        print("Pace: no metrics line")
        return 0
    history = read_history(Path(a.history))
    row = pace_row(m)
    print(line(row, history[-1] if history else None))
    for alert in alerts(history, row):
        print("ALERT: " + alert)
    if a.record:
        with Path(a.history).open("a") as f:
            f.write(json.dumps(row) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
