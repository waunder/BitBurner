"""Print the last rows of a rehearsal series. Usage: rows.py RUN [N] [wait_for_rows]"""
import json, sys, time
from pathlib import Path
run = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 6; want = int(sys.argv[3]) if len(sys.argv) > 3 else 0
f = Path(__file__).parent / f'series{run}.jsonl'
while want and (not f.exists() or len(f.read_text().splitlines()) < want): time.sleep(10)
for l in f.read_text().splitlines()[-n:]:
    r = json.loads(l); st = r['stanek']
    print(r['clock'], round(r['money']), r['homeRam'], r['ramUsed'], r['work'], 'hack', r['hacking'], 'gift' if "Stanek's Gift - Genesis" in st['augs'] else 'nogift',
          'frags', [(f['id'], f.get('highestCharge')) for f in st['fragments']], 'xmult', round(st['multHackingExp'] or 0, 4), r['verdict'][0], r['scripts'])
