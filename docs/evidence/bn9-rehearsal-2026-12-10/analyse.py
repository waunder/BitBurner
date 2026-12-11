"""Apply rehearse.py's checks b-f to a recorded series (run 7's harness was killed by the 2h task limit at 01:58,
after its last poll at 01:54:48 and before it printed the checks). Same conditions as rehearse.py full()."""
import json, sys
from pathlib import Path

rows = [json.loads(l) for l in Path(sys.argv[1]).read_text().splitlines() if l.strip()]
first, last = rows[0], rows[-1]
hn0, hn1 = first['hacknet'], last['hacknet']
res = []
def check(name, ok, detail):
    res.append((name, bool(ok))); print('PASS' if ok else 'FAIL', name, json.dumps(detail, default=str)[:1500])

check('b: the free Hacknet server exists and the manager sells hashes and buys by itself',
      hn0['servers'] and hn0['servers'][0]['host'] == 'hacknet-server-0' and 'hacknet_manager.js' in last['scripts']
      and (last['hacknetStatus'].get('soldDollars') or 0) > 0 and (last['hacknetStatus'].get('bought') or 0) > 0,
      {'first': hn0['servers'][:1], 'last': hn1['servers'], 'status': last['hacknetStatus']})
on_hacknet = sorted({(r['clock'], x['host'], tuple(x['scripts'])) for r in rows for x in r['hacknet']['servers'] if x['scripts']})
check('c: no script ever ran on a Hacknet server, while workers ran elsewhere', not on_hacknet and any(r['hacknet']['workerHosts'] for r in rows),
      {'onHacknet': on_hacknet[:10], 'workerHostsMax': max(len(r['hacknet']['workerHosts']) for r in rows),
       'hacknetRamMax': max(x['ram'] for r in rows for x in r['hacknet']['servers'])})
kinds = sorted({p[0] for r in rows for p in r['capital']['purchases']})
check('d: residents up with no manual step; capital only on home RAM, programs, TOR (cloud 0)',
      {'capital_manager.js', 'hacknet_manager.js'} <= set(last['scripts']) and all(r['cloud']['count'] == 0 for r in rows) and set(kinds) <= {'home', 'program', 'tor'},
      {'scripts': last['scripts'], 'homeRam': [first['homeRam'], last['homeRam']], 'kinds': kinds})
worked = [r['clock'] for r in rows if r['work'] not in (None, 'Idle') and r['work']]
home_at = {}
for r in rows: home_at.setdefault(r['homeRam'], r['clock'])
check('f: home grows past 64GB, the player activity controller runs and the player works',
      last['homeRam'] > 64 and any('player_activity_controller.js' in r['scripts'] for r in rows) and worked,
      {'homeFirstSeen': home_at, 'pacFrom': next((r['clock'] for r in rows if 'player_activity_controller.js' in r['scripts']), None),
       'workFrom': worked[:1], 'works': sorted({r['work'] for r in rows if r['work']}), 'hacking': [first['hacking'], last['hacking']]})
h0 = sum(x['hashRate'] or 0 for x in hn0['servers']); h1 = sum(x['hashRate'] or 0 for x in hn1['servers'])
check('e: the hash rate grew over the watch (the manager reinvests)', h1 > h0 * 1.2,
      {'hashRate': [round(h0, 3), round(h1, 3)], 'servers': [len(hn0['servers']), len(hn1['servers'])], 'hours': round((last['t'] - first['t']) / 3600, 2),
       'money': [first['money'], last['money']], 'sold': last['hacknetStatus'].get('soldDollars'), 'spentHacknet': last['hacknetStatus'].get('spent'),
       'expHacking': [first['hacknet']['expHacking'], last['hacknet']['expHacking']]})
print('TOTAL', sum(ok for _, ok in res), 'of', len(res), [n for n, ok in res if not ok], 'from', first['clock'], 'to', last['clock'], len(rows), 'polls')
