"""BN9 study decision: measured rates from series-<mode>.jsonl, and a model of the time to the World Daemon gates.

Measured (observed in the copies): hacking exp/h, karma/h, cash/h and income by source over the window after a 5-minute
settle. Modelled (computed, assumptions printed): hacking level within this cycle, time to the gang (karma -54k), and
the final-cycle exp time for hacking 2500 (Daedalus) and 6000 (World Daemon) at a range of final multipliers.

Level formula (game 3.0.2): level = floor(mult x BN9 0.5 x (32 ln(exp + 534.6) - 200)).
"""
import json, math, sys
from pathlib import Path

S = Path(__file__).resolve().parent
SETTLE = 300
BN_LEVEL = 0.5
KARMA_GATE = -54000


def rows(mode):
    p = S / f'series-{mode}.jsonl'
    out = [json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.exists() else []
    return [r for r in out if (r.get('probe') or {}).get('ts')]


def rates(mode):
    rs = rows(mode)
    if len(rs) < 3: return None
    t0 = rs[0]['probe']['ts'] / 1000
    win = [r for r in rs if r['probe']['ts'] / 1000 >= t0 + SETTLE] or rs
    a, b = win[0]['probe'], win[-1]['probe']
    h = (b['ts'] - a['ts']) / 3.6e6
    if h <= 0: return None
    src = {k: (b['sources'].get(k, 0) - a['sources'].get(k, 0)) / h for k in b.get('sources', {}) if isinstance(b['sources'].get(k), (int, float))}
    return {'mode': mode, 'hours': h, 'from': win[0]['clock'], 'to': win[-1]['clock'],
            'expPerH': (b['hackExp'] - a['hackExp']) / h, 'karmaPerH': (b['karma'] - a['karma']) / h,
            'levelFrom': a['hacking'], 'levelTo': b['hacking'], 'karmaNow': b['karma'], 'expNow': b['hackExp'],
            'studyLevel': b.get('studyLevel'), 'studyMult': b.get('studyMult'), 'capacity': b.get('capacity'),
            'hackMult': b['hackMult'], 'expMult': b['hackExpMult'], 'cashPerH': (b['money'] - a['money']) / h,
            'incomePerH': {k: round(v) for k, v in src.items() if abs(v) > 1}}


def level(exp, mult): return math.floor(mult * BN_LEVEL * (32 * math.log(exp + 534.6) - 200))
def exp_for(lvl, mult): return math.exp((lvl / (mult * BN_LEVEL) + 200) / 32) - 534.6


def main():
    R = {m: rates(m) for m in 'cab'}
    for m, r in R.items():
        if not r: print(m, 'no data'); continue
        print(f"{m}: {r['hours']:.2f}h {r['from']}-{r['to']}  exp/h {r['expPerH']:,.0f}  karma/h {r['karmaPerH']:,.0f}  "
              f"H {r['levelFrom']}->{r['levelTo']}  study L{r['studyLevel']} x{r['studyMult']}  cash/h {r['cashPerH']/1e6:,.1f}m")
        print('   income/h', {k: f'{v/1e6:,.1f}m' for k, v in r['incomePerH'].items()})
    c = R['c']
    if not c: return
    print('\nTime to the gang (karma -54k) from', round(c['karmaNow']))
    for m, r in R.items():
        if r and r['karmaPerH'] < 0:
            print(f"  {m}: {(KARMA_GATE - r['karmaNow']) / r['karmaPerH']:.1f}h at {r['karmaPerH']:,.0f}/h (rate held flat; live sleeves are still speeding up)")
    print('\nHacking level within this cycle if the plan is held (mult', round(c['hackMult'], 3), ', exp now', round(c['expNow']), ')')
    for m, r in R.items():
        if not r: continue
        print('  ', m, ' '.join(f"{t}h:{level(r['expNow'] + r['expPerH'] * t, r['hackMult'])}" for t in (1, 2, 4, 8)))
    # Final cycle: exp to the gate, per exp source, scaled from what was measured at today's exp mult.
    base = R['a'] or R['b']
    if not base: return
    per_mult_zb = base['expPerH'] / base['expMult'] / (base['studyMult'] or 1)  # ZB Algorithms, study mult 1, per unit exp mult
    print('\nZB Algorithms, per unit hacking_exp mult, no hashes:', f'{per_mult_zb:,.0f}/h (measured, copy a/b)')
    # Game base rates per second: faction hacking work 2, Algorithms 4 x university expMult (Rothman 2, ZB 4).
    sources = {'faction hacking work': per_mult_zb * 2 / 16,
               'Rothman Algorithms (profile default)': per_mult_zb * 2 / 4,
               'ZB Algorithms': per_mult_zb,
               'ZB + 10 study levels (x3)': per_mult_zb * 3,
               'ZB + 20 study levels (x5)': per_mult_zb * 5}
    print('Multiplier M (hacking = hacking_exp, both 1.56 now) needed to reach the gate within a final cycle of H hours,'
          ' and the NeuroFlux levels (x1.01 each) that M difference is worth against Rothman:')
    for gate in (2500, 6000):
        for hours in (8, 24):
            ms = {}
            for k, v in sources.items():
                lo, hi = 1.0, 200.0
                for _ in range(60):
                    mid = (lo + hi) / 2
                    if level(v * mid * hours, mid) >= gate: hi = mid
                    else: lo = mid
                ms[k] = hi
            ref = ms['Rothman Algorithms (profile default)']
            print(f"  H{gate} in {hours}h: " + '  '.join(f"{k.split(' (')[0]}: M{m:.1f} ({math.log(ref / m) / math.log(1.01):+.0f} NFG)" for k, m in ms.items()))
    print('Final-cycle hours to a gate at M:')
    for gate in (2500, 6000):
        for M in (15, 20, 25, 30, 40):
            need = exp_for(gate, M)
            cells = '  '.join(f"{k.split(' (')[0]}: {need / (v * M):,.1f}h" for k, v in sources.items())
            print(f"  H{gate} M{M}: exp {need:.3g}  {cells}")


if __name__ == '__main__':
    main()
