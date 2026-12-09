"""Summarise a rehearsal series (series*-full.jsonl): every number below is a value the copy reported at a poll
(observed); ratios and sums are computed from those values."""
import json, sys

rows = [json.loads(l) for l in open(sys.argv[1])]
trade = [r for r in rows if r['tag'] in ('trade', 'entry', 'post-install', 'after-install', 'pre-install')]
def trading(r): return str(r['stock'].get('mode') or '').startswith('trading')
segs, cur = [], None
for p, r in zip(rows, rows[1:]):
    if trading(p) and trading(r) and p['resetAt'] == r['resetAt']:
        cur = [cur[0] if cur else p, r]
    else:
        if cur: segs.append(cur)
        cur = None
if cur: segs.append(cur)
hours = sum((b['t'] - a['t']) for a, b in segs) / 3600
chain = 1.0
print(f"polls {len(rows)}, {rows[0]['clock']} to {rows[-1]['clock']}")
print("trading segments (first and last poll in 'trading' mode within one cycle):")
for a, b in segs:
    x, y = a['stock']['netWorth'], b['stock']['netWorth']; chain *= y / x
    print(f"  {a['clock']}-{b['clock']}  {(b['t']-a['t'])/60:5.1f} min  net ${x/1e6:8.2f}m -> ${y/1e6:8.2f}m  x{y/x:.3f}")
print(f"trading time {hours:.2f}h, chained ratio x{chain:.3f}")
cycles = {}
for r in rows: cycles.setdefault(r['resetAt'], []).append(r)
for k, rs in cycles.items():
    tr = [r for r in rs if r['stock'].get('netWorth')]
    print(f"cycle resetAt {k}: {rs[0]['clock']}-{rs[-1]['clock']}, net ${tr[0]['stock']['netWorth']/1e6:.2f}m -> ${tr[-1]['stock']['netWorth']/1e6:.2f}m" if tr else '',
          f"spent {json.dumps({c: round(v/1e6, 2) for c, v in rs[-1]['spent'].items()})} ($m, since that cycle's install), cloud {rs[-1]['cloud']['count']}, home {rs[-1]['homeRam']}GB, traders seen {sorted({t for r in rs for t in r['traders']})}")
print('capital purchases seen:', sorted({tuple(p[:2]) + (round(p[2]/1e6, 2) if p[2] else None,) for r in rows for p in r['capital']['purchases']}, key=str))
print('max traders at once:', max(len(r['traders']) for r in rows), ' last stock status:', {k: rows[-1]['stock'].get(k) for k in ('mode', 'netWorth', 'realized')})
