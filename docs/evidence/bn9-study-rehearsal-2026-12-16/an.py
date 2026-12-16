import json
from pathlib import Path
S = Path(__file__).resolve().parent
for m in 'cdb':
    rows = [json.loads(l) for l in (S / f'series-{m}.jsonl').read_text().splitlines()]
    rows = [r for r in rows if r['probe']]
    t0 = rows[0]['t'] + 300
    r = [x for x in rows if x['t'] >= t0]
    a, b = r[0], r[-1]
    h = (b['t'] - a['t']) / 3600
    pa, pb = a['probe'], b['probe']
    print(m, 'rows', len(rows), 'hours', round(h, 2), 'hack', pa['hacking'], '->', pb['hacking'],
          'exp/h', round((pb['hackExp'] - pa['hackExp']) / h), 'study', pa['studyLevel'], '->', pb['studyLevel'],
          'cap', pb['capacity'], 'hashes max', max(x['probe']['hashes'] for x in rows), 'min study lvl', min(x['probe']['studyLevel'] for x in rows))
    print('   decisions', sorted({str(x['decision']) for x in rows}), 'study status last', (b['hacknet'] or {}).get('study'))
    print('   money', round(pa['money'] / 1e6), '->', round(pb['money'] / 1e6))
