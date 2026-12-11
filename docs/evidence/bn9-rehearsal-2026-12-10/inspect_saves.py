"""Read-only: show the save fields the BN9 rehearsal will doctor (augmentations, exp, World Daemon server)."""
import gzip, json, sys
from pathlib import Path

SAVES = Path('/Volumes/ExternalData/observatory-repos/BitBurner/saves')
for name in ('rehearsal-bn8-tactics-20261210.json.gz', 'rehearsal-bn8-from-bn3-20261208-1503.json.gz'):
    save = json.loads(gzip.open(SAVES / name).read())
    D = save['data']
    P = json.loads(D['PlayerSave'])['data']
    print('==', name, 'node', P.get('bitNodeN'), 'money', P.get('money'))
    print(' augs[0:2]', P.get('augmentations', [])[:2], 'n', len(P.get('augmentations', [])))
    print(' exp.hacking', P['exp'].get('hacking'), 'skills.hacking', P['skills'].get('hacking'), 'mults.hacking', P['mults'].get('hacking'))
    print(' sourceFiles', P.get('sourceFiles'))
    servers = json.loads(D['AllServersSave'])
    w = servers.get('w0r1d_d43m0n')
    if w:
        d = w['data']
        print(' wd ctor', w.get('ctor'), {k: d.get(k) for k in ('requiredHackingSkill', 'serversOnNetwork', 'hasAdminRights', 'numOpenPortsRequired')})
        for nb in d.get('serversOnNetwork', []):
            print('  neighbour', nb, 'links back', 'w0r1d_d43m0n' in servers[nb]['data'].get('serversOnNetwork', []), 'in bn8 save?')
    print(' keys', sorted(D.keys()))
