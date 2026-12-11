"""BN9 rehearsal (2026-12-10 build session): finish BN8 into BN9 with the real tools/finish_node.py in a disposable copy,
then watch a fresh BN9 on profile bn9. Adapted from docs/evidence/bn8-rehearsal-2026-12-08/rehearse3.py.

Locks: a cloned tree (every write lands there); its own daemon on 13026/13027; headless Chrome on 9635 serving the game
from 127.0.0.1:9097 with every other name unresolvable; the real game's 9222/12525/12526/12527 are never addressed.
Refuses to start if any of its ports is in use. No auto installer in the copy.

The start save is the BN8 tactics rehearsal's copy of the live autosave (2026-12-10 18:56, node 8, 26 installed), DOCTORED
so its World Daemon is ready: The Red Pill added to the installed augmentations and hacking exp set to 1e12 (level ~4000 of
3000). Live BN8 is not ready; only the entry into BN9 and fresh-BN9 behaviour are under test, and neither reads those values.

    rehearse.py full    finish into BN9, then watch WATCH_HOURS (PASS checks a-e)
"""
import functools, gzip, json, os, shutil, socket, subprocess, sys, threading, time, urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

MODE = sys.argv[1] if len(sys.argv) > 1 else 'full'
WATCH_HOURS = float(os.environ.get('WATCH_HOURS', '2.0'))
MAIN = Path('/Volumes/ExternalData/observatory-repos/BitBurner')
SRC = MAIN / 'build/bn9-work'
S = Path(__file__).resolve().parent
RUN = os.environ.get('RUN', '7')
T = S / f'tree{RUN}'
PY = sys.executable
WEB, CDP, GAMEPORT, CTL = 9097, 9635, 13026, 13027
ORIGIN = f'http://127.0.0.1:{WEB}'
APP = MAIN / 'build/bn8-rehearsal/app'          # the game's own files (3.0.2), unpacked from app.asar on 2026-12-08
EXPORT = MAIN / 'saves/rehearsal-bn8-tactics-20261210.json.gz'
for port in (WEB, CDP, GAMEPORT, CTL):
    with socket.socket() as k:
        assert k.connect_ex(('127.0.0.1', port)) != 0, f'port {port} is in use; refusing to start'
assert {WEB, CDP, GAMEPORT, CTL}.isdisjoint({9222, 12525, 12526, 12527})

SERIES = S / f'series{RUN}-{MODE}.jsonl'
LOGF = S / f'run-{RUN}.log'
def say(*a):
    line = ' '.join(str(x) for x in (time.strftime('%H:%M:%S'),) + a)
    print(line, flush=True)
    with LOGF.open('a') as f: f.write(line + '\n')

# 1. cloned tree, from the work clone (tracked and untracked, not ignored)
if T.exists(): shutil.rmtree(T)
files = subprocess.run(['git', 'ls-files', '-co', '--exclude-standard'], cwd=SRC, capture_output=True, text=True).stdout.split('\n')
for f in filter(None, files):
    src = SRC / f
    if src.is_file():
        (T / f).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(src, T / f)
for d in ('saves', 'runtime'): (T / d).mkdir(exist_ok=True)
(T / 'tools/watchdog.pause').unlink(missing_ok=True)
# rehearsal only: let the copy's preflight see a profile for BitNode 9 (the repo keeps it empty until a PASS)
pj = T / 'profiles/bn9/profile.json'; pd = json.loads(pj.read_text())
if 9 not in pd['bitnodes']: pd['bitnodes'] = [9]; pj.write_text(json.dumps(pd, indent=2) + '\n')
sys.path.insert(0, str(T / 'tools'))
import websocket, game_terminal as gt, run_page_data as rpd, save_export, finish_node as F  # from the clone
assert Path(F.__file__).resolve().is_relative_to(T)

def prepare(src):
    save = json.loads(gzip.open(src).read()); D = save['data']
    c = json.loads(D['SettingsSave'])
    c.update(RemoteFileApiAddress='127.0.0.1', RemoteFileApiPort=GAMEPORT, RemoteFileApiReconnectionDelay=2, AutosaveInterval=15)
    D['SettingsSave'] = json.dumps(c)
    P = json.loads(D['PlayerSave']); now = int(time.time() * 1000); p = P['data']
    p.update(lastUpdate=now, lastSave=now)
    if not any(a['name'] == 'The Red Pill' for a in p['augmentations']):   # DOCTORED: World Daemon ready
        p['augmentations'].append({'name': 'The Red Pill', 'level': 1})
    p['exp']['hacking'] = max(p['exp']['hacking'], 1e12)
    # the stored level is not recomputed on load (run 1): the game's formula, 32 ln(exp + 534.6) - 200, x mult
    import math
    p['skills']['hacking'] = max(p['skills']['hacking'], int(p['mults']['hacking'] * (32 * math.log(p['exp']['hacking'] + 534.6) - 200)))
    D['PlayerSave'] = json.dumps(P)
    servers = json.loads(D['AllServersSave'])
    for v in servers.values():
        if isinstance(v.get('data'), dict) and 'runningScripts' in v['data']: v['data']['runningScripts'] = []
    # the game links w0r1d_d43m0n to The-Cave at the install that brings The Red Pill (bundle, prestigeAugmentation);
    # without that link ns.serverExists says false (run 2). DOCTORED: the same link.
    wd, cave = servers['w0r1d_d43m0n']['data'], servers['The-Cave']['data']
    if 'The-Cave' not in wd['serversOnNetwork']: wd['serversOnNetwork'].append('The-Cave')
    if 'w0r1d_d43m0n' not in cave['serversOnNetwork']: cave['serversOnNetwork'].append('w0r1d_d43m0n')
    progs = servers['home']['data'].setdefault('programs', [])
    for prog in ('NUKE.exe', 'BruteSSH.exe', 'FTPCrack.exe', 'relaySMTP.exe', 'HTTPWorm.exe', 'SQLInject.exe'):
        if prog not in progs: progs.append(prog)
    D['AllServersSave'] = json.dumps(servers)
    return gzip.compress(json.dumps(save).encode())

blob = {'bytes': b''}
class H(SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        if self.path.startswith('/__save'):
            self.send_response(200); self.send_header('Content-Length', str(len(blob['bytes']))); self.end_headers(); self.wfile.write(blob['bytes'])
        else: super().do_GET()
web = ThreadingHTTPServer(('127.0.0.1', WEB), functools.partial(H, directory=str(APP)))
threading.Thread(target=web.serve_forever, daemon=True).start()
def start_daemon():
    return subprocess.Popen([PY, str(T / 'tools/bb_remote.py'), '--port', str(GAMEPORT), '--control-port', str(CTL),
                             '--log-file', str(T / 'runtime/daemon.log'), 'daemon'], cwd=T, stdout=open(S / f'daemon{RUN}.out', 'a'), stderr=subprocess.STDOUT)
daemon = start_daemon()
prof = S / f'chrome-{int(time.time())}'
chrome = subprocess.Popen(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '--headless=new',
    f'--user-data-dir={prof}', f'--remote-debugging-port={CDP}', '--remote-debugging-address=127.0.0.1',
    '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1', '--no-first-run', '--no-default-browser-check',
    '--mute-audio', '--disable-background-timer-throttling', '--disable-renderer-backgrounding',
    '--disable-backgrounding-occluded-windows', f'{ORIGIN}/exit.html'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def page(expr, timeout=120):
    tabs = json.load(urllib.request.urlopen(f'http://127.0.0.1:{CDP}/json', timeout=5))
    url = next(t['webSocketDebuggerUrl'] for t in tabs if t['type'] == 'page' and t['url'].startswith(ORIGIN + '/'))
    ws = websocket.create_connection(url, timeout=timeout, suppress_origin=True)
    try:
        e = f'(async () => {{ if (location.host !== "127.0.0.1:{WEB}") throw new Error("not the copy"); return await ({expr}) }})()'
        ws.send(gt.cdp_message(1, 'Runtime.evaluate', {'expression': e, 'awaitPromise': True, 'returnByValue': True}))
        while True:
            m = json.loads(ws.recv())
            if m.get('id') == 1: break
        if 'error' in m or 'exceptionDetails' in m['result']: raise RuntimeError(json.dumps(m)[:900])
        return m['result']['result'].get('value')
    finally: ws.close()

def load(bytes_):
    page("(() => { setTimeout(() => location.href='/exit.html', 100); return 'leaving' })()"); time.sleep(4)
    blob['bytes'] = bytes_
    page(f"""(async () => {{ const b = new Uint8Array(await (await fetch('/__save?{time.time()}')).arrayBuffer());
      await new Promise((ok, bad) => {{ const o = indexedDB.open('bitburnerSave');
        o.onupgradeneeded = () => {{ if (!o.result.objectStoreNames.contains('savestring')) o.result.createObjectStore('savestring') }}; o.onerror = () => bad(o.error);
        o.onsuccess = () => {{ const tx = o.result.transaction('savestring', 'readwrite'); tx.objectStore('savestring').put(b, 'save');
          tx.oncomplete = () => {{ o.result.close(); ok() }}; tx.onerror = () => bad(tx.error) }} }});
      setTimeout(() => location.href='/index.html', 100); return 'saved' }})()""")
    time.sleep(22); connected()

def ctl(req, timeout=30):
    with socket.create_connection(('127.0.0.1', CTL), timeout=5) as s:
        s.settimeout(timeout); s.sendall((json.dumps(req) + '\n').encode()); buf = b''
        while not buf.endswith(b'\n'):
            c = s.recv(1 << 16)
            if not c: break
            buf += c
    return json.loads(buf)

def connected(secs=120):
    global daemon
    end = time.time() + secs; kicked = False
    while time.time() < end:
        if not kicked and time.time() > end - secs + 30:
            say('restarting the clone daemon'); daemon.terminate(); daemon.wait(10); time.sleep(2); daemon = start_daemon(); kicked = True
        try:
            if ctl({'cmd': 'status'}).get('result', {}).get('connected') and ctl({'cmd': 'get', 'file': '/startup.js'}, 20).get('ok'): return True
        except OSError: pass
        time.sleep(2)
    raise RuntimeError('copy never connected to the clone daemon')

def term(cmd, settle=4):
    d = subprocess.run([PY, str(T / 'tools/game_terminal.py'), cmd, '--port', str(CDP), '--settle', str(settle)], capture_output=True, text=True, timeout=120)
    return d.returncode == 0, (d.stdout + d.stderr).strip()

def gamefile(name):
    r = ctl({'cmd': 'get', 'file': '/' + name}, 30)
    if not r.get('ok'): return None
    try: return json.loads(r['result'])
    except (TypeError, ValueError): return r['result']

def hacknet_from_save(save):
    D = save['data']; p = json.loads(D['PlayerSave'])['data']; servers = json.loads(D['AllServersSave'])
    names = [n for n in servers if n.startswith('hacknet-server-') or n.startswith('hacknet-node-')]
    out = []
    for n in sorted(names, key=lambda x: int(x.rsplit('-', 1)[1])):
        d = servers[n]['data']
        out.append({'host': n, 'level': d.get('level'), 'ram': d.get('maxRam'), 'cores': d.get('cores'), 'cache': d.get('cache'),
                    'hashRate': d.get('hashRate'), 'scripts': [(r.get('data') or {}).get('filename') for r in d.get('runningScripts', [])]})
    hm = p.get('hashManager') or {}
    hm = hm.get('data', hm)
    workers = {}
    for n, v in servers.items():
        d = v.get('data') or {}
        if n == 'home' or n.startswith('hacknet'): continue
        fs = [(r.get('data') or {}).get('filename') for r in d.get('runningScripts', [])]
        if fs: workers[n] = len(fs)
    return {'servers': out, 'hashes': hm.get('hashes'), 'capacity': hm.get('capacity'), 'upgrades': hm.get('upgrades'),
            'expHacking': p['exp'].get('hacking'), 'workerHosts': workers}

def state():
    save = save_export.decode(save_export.read_raw(CDP)); return rpd.state_from_save(save), F.sf_levels(save), save

def snapshot(tag=''):
    s, sf, save = state()
    hn = hacknet_from_save(save)
    st = gamefile('hacknet_status.json') or {}
    cap = gamefile('capital_status.json') or {}
    row = {'t': time.time(), 'clock': time.strftime('%H:%M:%S'), 'tag': tag, 'node': s['node'], 'resetAt': s['resetAt'],
           'money': s['money'], 'homeRam': s['homeRam'], 'ramUsed': s['ramUsed'], 'cloud': s['cloud'],
           'hacking': s['skills'].get('hacking'), 'installed': s['installed'], 'work': s['work'],
           'factions': [f['name'] for f in s['factions']], 'scripts': s['scripts'], 'spent': s['spent'], 'earned': s['earned'],
           'hacknet': hn, 'hacknetStatus': st,
           'capital': {'action': cap.get('action'), 'started': cap.get('started'), 'homeBlocked': cap.get('homeBlocked'),
                       'purchases': [(p.get('kind'), p.get('name') or p.get('ram'), p.get('cost'), p.get('ok')) for p in (cap.get('purchases') or [])]}}
    with SERIES.open('a') as f: f.write(json.dumps(row, default=str) + '\n')
    return row

def driver(*args, timeout=1800):
    env = dict(os.environ, BB_CDP_PORT=str(CDP))
    d = subprocess.run([PY, str(T / 'tools/finish_node.py'), *args, '--copy', '--cdp-port', str(CDP), '--control-port', str(CTL)],
                       cwd=T, capture_output=True, text=True, env=env, timeout=timeout)
    say(f'driver {" ".join(args)} -> exit {d.returncode}\n' + (d.stdout + d.stderr).strip()[-3000:])
    return d.returncode, d.stdout + d.stderr

results = []
def check(name, ok, detail):
    results.append((name, bool(ok))); say('PASS' if ok else 'FAIL', name, json.dumps(detail, default=str)[:2500])

PROBE = """/** rehearsal probe: script RAM by the game's own count. @param {NS} ns */
export async function main(ns) {
  const names = ns.args.map(String)
  ns.write("ram_probe.json", JSON.stringify(Object.fromEntries(names.map(n => [n, ns.getScriptRam(n, "home")]))), "w")
}"""

def full():
    s0, sf0, _ = state(); say('copy loaded', {k: s0[k] for k in ('node', 'nodeResetAt', 'installed', 'redPill', 'money')}, s0['skills'].get('hacking'), s0.get('worldDaemon'), sf0)
    assert s0['node'] == 8 and s0['redPill']
    code, out = driver('--next', '9', '--go')
    s, sf, save = state(); man = json.loads((T / 'sync_manifest.json').read_text())
    check('a: finish enters BN9 on profile bn9', s['node'] == 9 and s['nodeResetAt'] > s0['nodeResetAt'] and sf.get(8, 0) == sf0.get(8, 0) + 1
          and man['profile'] == 'bn9' and code == 0, [s['node'], sf, man['profile'], code])
    if s['node'] != 9: return
    entered = time.time(); rows = []; first = None
    while time.time() - entered < WATCH_HOURS * 3600:
        try:
            row = snapshot('bn9')
        except Exception as e:
            say('poll failed', repr(e)[:300]); time.sleep(60); continue
        rows.append(row); first = first or row
        hn = row['hacknet']
        if len(rows) % 5 == 1:
            say('bn9', 'money', round(row['money']), 'home', row['homeRam'], 'hacking', row['hacking'], 'work', row['work'],
                'hn', [(x['host'], x['level'], x['ram'], x['cores'], round(x['hashRate'] or 0, 3), x['scripts']) for x in hn['servers']],
                'hashes', hn['hashes'], 'status', {k: row['hacknetStatus'].get(k) for k in ('ok', 'soldDollars', 'bought', 'spent', 'hashesPerSec', 'note')},
                'scripts', row['scripts'], 'workers', len(hn['workerHosts']))
        if len(rows) == 3:
            ram_probe()
        time.sleep(60)
    last = rows[-1]
    hn0 = first['hacknet']; hn1 = last['hacknet']
    check('b: the free Hacknet server exists and the manager sells hashes and buys by itself',
          hn0['servers'] and hn0['servers'][0]['host'] == 'hacknet-server-0' and 'hacknet_manager.js' in last['scripts']
          and (last['hacknetStatus'].get('soldDollars') or 0) > 0 and (last['hacknetStatus'].get('bought') or 0) > 0,
          {'first': hn0['servers'][:2], 'last': hn1['servers'], 'status': last['hacknetStatus']})
    on_hacknet = sorted({(r['clock'], x['host'], tuple(x['scripts'])) for r in rows for x in r['hacknet']['servers'] if x['scripts']})
    check('c: no script ever ran on a Hacknet server, while workers ran elsewhere', not on_hacknet and any(r['hacknet']['workerHosts'] for r in rows),
          {'onHacknet': on_hacknet[:10], 'workerHostsMax': max(len(r['hacknet']['workerHosts']) for r in rows)})
    want = {'capital_manager.js', 'hacknet_manager.js'}
    kinds = sorted({p[0] for r in rows for p in r['capital']['purchases']})
    check('d: residents up with no manual step; capital only on home RAM, programs, TOR (cloud 0)',
          want <= set(last['scripts']) and all(r['cloud']['count'] == 0 for r in rows) and set(kinds) <= {'home', 'program', 'tor'},
          {'scripts': last['scripts'], 'homeRam': [first['homeRam'], last['homeRam']], 'kinds': kinds, 'spent': last['spent']})
    # f (added for run 6): rehearsal 5 passed a-e with home stuck at 64GB and the player idle; hacking exp is BN9's long pole
    worked = [r['clock'] for r in rows if r['work'] not in (None, 'Idle') and r['work']]
    check('f: home grows past 64GB, the player activity controller runs and the player works',
          last['homeRam'] > 64 and any('player_activity_controller.js' in r['scripts'] for r in rows) and worked,
          {'homeRam': sorted({r['homeRam'] for r in rows}), 'pacFrom': next((r['clock'] for r in rows if 'player_activity_controller.js' in r['scripts']), None),
           'workFrom': worked[:1], 'work': last['work'], 'hacking': [first['hacking'], last['hacking']], 'heldForHome': last['hacknetStatus'].get('heldForHome')})
    h0 = sum(x['hashRate'] or 0 for x in hn0['servers']); h1 = sum(x['hashRate'] or 0 for x in hn1['servers'])
    check('e: the hash rate grew over the watch (the manager reinvests)', h1 > h0 * 1.2,
          {'hashRate': [h0, h1], 'servers': [len(hn0['servers']), len(hn1['servers'])], 'hours': round((last['t'] - first['t']) / 3600, 2),
           'money': [first['money'], last['money']], 'earned': last['earned'], 'hacking': [first['hacking'], last['hacking']],
           'expHacking': [first['hacknet']['expHacking'], last['hacknet']['expHacking']], 'work': last['work']})

def ram_probe():
    try:
        ctl({'cmd': 'push', 'file': '/ram_probe.js', 'content': PROBE})
        names = ['startup.js', 'capital_bootstrap.js', 'capital_manager.js', 'hacknet_manager.js', 'mcp.js', 'xp_filler.js',
                 'player_activity_controller.js', 'allocator.js', 'graft_controller.js', 'ipvgo_player.js', 'augmentation_readiness.js']
        say('ram probe', term('home; run ram_probe.js ' + ' '.join(names)))
        time.sleep(5)
        r = gamefile('ram_probe.json'); say('RAM', json.dumps(r)); (S / f'ram_probe{RUN}.json').write_text(json.dumps(r, indent=1))
    except Exception as e:
        say('ram probe failed', repr(e)[:300])

try:
    time.sleep(6)
    load(prepare(EXPORT))
    say('export', EXPORT.name, '(doctored: Red Pill, hacking exp 1e12)')
    full()
except Exception:
    import traceback; say('ERROR', traceback.format_exc())
finally:
    chrome.terminate(); daemon.terminate(); web.shutdown()
    say('TOTAL', sum(ok for _, ok in results), 'of', len(results), [n for n, ok in results if not ok])
