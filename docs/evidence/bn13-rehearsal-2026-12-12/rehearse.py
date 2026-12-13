"""BN13 rehearsal (2026-12-12 build session): finish BN9 into BN13 with the real tools/finish_node.py in a disposable copy,
then watch a fresh BN13 on profile bn13. Adapted from docs/evidence/bn9-rehearsal-2026-12-10/rehearse.py.

Locks: a cloned tree (every write lands there); its own daemon on 13028/13029; headless Chrome on 9636 serving the game
from 127.0.0.1:9098 with every other name unresolvable; the real game's 9222/12525/12526/12527 are never addressed.
Refuses to start if any of its ports is in use. No auto installer in the copy.

Start save: the BN9 rehearsal's copy save made right after it entered BN9 (build/bn9-rehearsal/tree7/saves/
pre-switch-bn9-20261210-235823.json.gz: node 9, SF8.1, NeuroFlux only), DOCTORED so its World Daemon is ready: The Red
Pill, hacking exp 1e200 with the matching level, the port programs, and the World Daemon <-> The-Cave link. Only the entry
into BN13 and fresh-BN13 behaviour are under test.
"""
import functools, gzip, json, math, os, shutil, socket, subprocess, sys, threading, time, urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

_ARGS = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a)   # RUN=3 WATCH_HOURS=0.3 as arguments
WATCH_HOURS = float(_ARGS.get('WATCH_HOURS', os.environ.get('WATCH_HOURS', '1.7')))
MAIN = Path('/Volumes/ExternalData/observatory-repos/BitBurner')
SRC = MAIN / 'build/bn13-work'
S = Path(__file__).resolve().parent
RUN = _ARGS.get('RUN', os.environ.get('RUN', '2'))
T = S / f'tree{RUN}'
PY = sys.executable
WEB, CDP, GAMEPORT, CTL = (9098, 9636, 13028, 13029) if _ARGS.get('PORTS') != 'b' else (9099, 9637, 13030, 13031)
ORIGIN = f'http://127.0.0.1:{WEB}'
APP = MAIN / 'build/bn8-rehearsal/app'          # the game's own files (3.0.2), unpacked from app.asar on 2026-12-08
EXPORT = MAIN / 'build/bn9-rehearsal/tree7/saves/pre-switch-bn9-20261210-235823.json.gz'
GIFT = "Stanek's Gift - Genesis"
for port in (WEB, CDP, GAMEPORT, CTL):
    with socket.socket() as k:
        assert k.connect_ex(('127.0.0.1', port)) != 0, f'port {port} is in use; refusing to start'
assert {WEB, CDP, GAMEPORT, CTL}.isdisjoint({9222, 12525, 12526, 12527})

SERIES = S / f'series{RUN}.jsonl'
LOGF = S / f'run-{RUN}.log'
def say(*a):
    line = ' '.join(str(x) for x in (time.strftime('%H:%M:%S'),) + a)
    print(line, flush=True)
    with LOGF.open('a') as f: f.write(line + '\n')

if _ARGS.get('RESUME'):   # continue the same game: its tree already holds profile bn13's manifest after the switch
    T = S / f'tree{_ARGS["RESUME"]}'
    assert json.loads((T / 'sync_manifest.json').read_text())['profile'] == 'bn13'
elif T.exists(): shutil.rmtree(T)
files = [] if _ARGS.get('RESUME') else subprocess.run(['git', 'ls-files', '-co', '--exclude-standard'], cwd=SRC, capture_output=True, text=True).stdout.split('\n')
for f in filter(None, files):
    src = SRC / f
    if src.is_file():
        (T / f).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(src, T / f)
for d in ('saves', 'runtime'): (T / d).mkdir(exist_ok=True)
(T / 'tools/watchdog.pause').unlink(missing_ok=True)
# rehearsal only: let the copy's preflight see a profile for BitNode 13 (the repo keeps it empty until a PASS)
pj = T / 'profiles/bn13/profile.json'; pd = json.loads(pj.read_text())
if 13 not in pd['bitnodes']: pd['bitnodes'] = [13]; pj.write_text(json.dumps(pd, indent=2) + '\n')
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
    p['exp']['hacking'] = max(p['exp']['hacking'], 1e200)
    # stored level is not recomputed on load; BN9 level multiplier 0.5 (World Daemon needs 6000)
    p['skills']['hacking'] = max(p['skills']['hacking'], int(p['mults']['hacking'] * 0.5 * (32 * math.log(p['exp']['hacking'] + 534.6) - 200)))
    D['PlayerSave'] = json.dumps(P)
    servers = json.loads(D['AllServersSave'])
    for v in servers.values():
        if isinstance(v.get('data'), dict) and 'runningScripts' in v['data']: v['data']['runningScripts'] = []
    wd, cave = servers['w0r1d_d43m0n']['data'], servers['The-Cave']['data']
    if 'The-Cave' not in wd['serversOnNetwork']: wd['serversOnNetwork'].append('The-Cave')
    if 'w0r1d_d43m0n' not in cave['serversOnNetwork']: cave['serversOnNetwork'].append('w0r1d_d43m0n')
    # DOCTORED (run 2): this save is BN9 at entry (home 32GB); finish_node.js never started there (run 1: no status
    # written). A BN9 at its World Daemon has far more; home RAM resets on entering BN13, so nothing under test reads it.
    servers['home']['data']['maxRam'] = max(servers['home']['data']['maxRam'], 1024)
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

def stanek_from_save(save):
    D = save['data']; p = json.loads(D['PlayerSave'])['data']
    g = json.loads(D.get('StaneksGiftSave') or '{}').get('data') or {}
    frags = [(f.get('data') or f) for f in g.get('fragments', [])]
    factions = json.loads(D['FactionsSave'])
    c = factions.get('Church of the Machine God') or {}
    church = dict(c.get('data') or c)   # 3.0.2 saves faction fields without a 'data' wrapper (seen in run 6)
    church['isMember'] = 'Church of the Machine God' in (p.get('factions') or [])
    return {'augs': [a['name'] for a in p['augmentations']], 'queued': [a['name'] for a in p.get('queuedAugmentations', [])],
            'fragments': [{k: f.get(k) for k in ('id', 'x', 'y', 'rotation', 'highestCharge', 'numCharge')} for f in frags],
            'expHacking': p['exp'].get('hacking'), 'multHacking': p['mults'].get('hacking'), 'multHackingExp': p['mults'].get('hacking_exp'),
            'city': p.get('city'), 'churchRep': church.get('playerReputation'), 'churchMember': church.get('isMember')}

def state():
    save = save_export.decode(save_export.read_raw(CDP)); return rpd.state_from_save(save), F.sf_levels(save), save

def snapshot(tag=''):
    s, sf, save = state()
    st = stanek_from_save(save)
    adv = (gamefile('augmentation_readiness.json') or {}).get('advice') or {}
    row = {'t': time.time(), 'clock': time.strftime('%H:%M:%S'), 'tag': tag, 'node': s['node'], 'resetAt': s['resetAt'],
           'money': s['money'], 'homeRam': s['homeRam'], 'ramUsed': s['ramUsed'], 'cloud': s['cloud'],
           'hacking': s['skills'].get('hacking'), 'installed': s['installed'], 'work': s['work'],
           'factions': [f['name'] for f in s['factions']], 'scripts': s['scripts'], 'spent': s['spent'], 'earned': s['earned'],
           'stanek': st, 'stanekStatus': gamefile('stanek_status.json'), 'stanekManager': gamefile('stanek_manager_status.json'),
           'verdict': [adv.get('verdict'), adv.get('reason')]}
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

def ram_probe():
    try:
        ctl({'cmd': 'push', 'file': '/ram_probe.js', 'content': PROBE})
        names = ['stanek_manager.js', 'stanek_setup.js', 'stanek_charge.js', 'aug_install.js', 'augmentation_readiness.js',
                 'graft_controller.js', 'capital_manager.js', 'mcp.js', 'player_activity_controller.js']
        say('ram probe', term('home; run ram_probe.js ' + ' '.join(names)))
        time.sleep(5)
        r = gamefile('ram_probe.json'); say('RAM', json.dumps(r)); (S / f'ram_probe{RUN}.json').write_text(json.dumps(r, indent=1))
    except Exception as e:
        say('ram probe failed', repr(e)[:300])

RESUME = _ARGS.get('RESUME')            # run number whose end save (end<N>.save) and series this run continues
END = S / f'end{RUN}.save'

def prepare_resume(raw):
    """The previous run's own BN13 save, reloaded as the game would after a restart: running scripts kept (the game
    restarts them), clock moved to now so no offline time is credited."""
    save = save_export.decode(raw); D = save['data']
    P = json.loads(D['PlayerSave']); now = int(time.time() * 1000); P['data'].update(lastUpdate=now, lastSave=now)
    D['PlayerSave'] = json.dumps(P)
    return gzip.compress(json.dumps(save).encode())

def full():
    s0, sf0, save0 = state(); say('copy loaded', {k: s0[k] for k in ('node', 'nodeResetAt', 'installed', 'redPill', 'money')}, s0['skills'].get('hacking'), s0.get('worldDaemon'), sf0)
    if RESUME:
        assert s0['node'] == 13
        prev = [json.loads(l) for l in (S / f'series{RESUME}.jsonl').read_text().splitlines()]
        assert prev[0]['resetAt'] == s0['nodeResetAt'], 'not the same BN13 game'
        entry = json.loads((S / f'entry{RESUME}.json').read_text())
        rows = prev; entered = time.time() - (prev[-1]['t'] - prev[0]['t']) - 120   # watch clock continues
        say('resumed run', RESUME, 'rows', len(prev), 'game minutes so far', round((prev[-1]['t'] - prev[0]['t']) / 60))
        check('a: (run %s) finish entered BN13 on profile bn13' % RESUME, 'PASS a:' in (S / f'run-{RESUME}.log').read_text(), 'see run-%s.log' % RESUME)
        stop_at = time.time() + WATCH_HOURS * 3600
    else:
        assert s0['node'] == 9 and s0['redPill']
        code, out = driver('--next', '13', '--go')
        s, sf, save = state(); man = json.loads((T / 'sync_manifest.json').read_text())
        check('a: finish enters BN13 on profile bn13', s['node'] == 13 and s['nodeResetAt'] > s0['nodeResetAt'] and sf.get(9, 0) == sf0.get(9, 0) + 1
              and man['profile'] == 'bn13' and code == 0, [s['node'], sf, man['profile'], code, s['money']])
        if s['node'] != 13: return
        entry = stanek_from_save(save); say('entry', json.dumps(entry, default=str)[:600])
        (S / f'entry{RUN}.json').write_text(json.dumps(entry, default=str))
        entered = time.time(); rows = []; stop_at = entered + WATCH_HOURS * 3600
    while time.time() < stop_at:
        try:
            row = snapshot('bn13')
        except Exception as e:
            say('poll failed', repr(e)[:300]); time.sleep(60); continue
        rows.append(row)
        if len(rows) % 5 == 1:
            st = row['stanek']
            say('bn13', 'money', round(row['money']), 'home', row['homeRam'], 'hacking', row['hacking'], 'work', row['work'],
                'augs', st['augs'], 'mult', [st['multHacking'], st['multHackingExp']], 'frags', st['fragments'],
                'church', st['churchRep'], 'mgr', row['stanekManager'], 'verdict', row['verdict'], 'scripts', row['scripts'])
        if len(rows) == 3: ram_probe()
        if len(rows) in (2, 12):
            say('diag ps', term('home; ps', 3)); say('diag free', term('free', 3))
            say('diag early_crime', json.dumps(gamefile('early_crime_status.json'))[:400],
                'bootstrap/manager', json.dumps(gamefile('capital_manager_status.json'))[:300])
        time.sleep(60)
    first, last = rows[0], rows[-1]
    with_gift = [r for r in rows if GIFT in r['stanek']['augs']]
    t_gift = round((with_gift[0]['t'] - entered) / 60, 1) if with_gift else None
    before = [r for r in rows if GIFT not in r['stanek']['augs']]
    bought_before = sorted({a for r in before for a in r['stanek']['augs'] + r['stanek']['queued'] if a not in ('NeuroFlux Governor',)})
    check('b: the Gift is accepted with no manual step, and nothing else was bought before it',
          with_gift and not bought_before and all(r['stanek']['churchMember'] for r in with_gift[:1]),
          {'minutesFromEntry': t_gift, 'augsAtGift': with_gift[0]['stanek']['augs'] if with_gift else None,
           'boughtBefore': bought_before, 'cityAtGift': with_gift[0]['stanek']['city'] if with_gift else None})
    fr0 = next((r['stanek']['fragments'] for r in rows if r['stanek']['fragments']), [])
    fr1 = last['stanek']['fragments']
    charged = [f for f in fr1 if (f.get('highestCharge') or 0) > 0]
    check('c: fragments placed and charging (highest charge and count grow; charger resident)',
          fr1 and charged and 'stanek_charge.js' in last['scripts'] and 'stanek_manager.js' in last['scripts'],
          {'firstPlaced': fr0, 'last': fr1, 'status': last['stanekStatus'], 'manager': last['stanekManager']})
    m0 = entry['multHackingExp']; mg = with_gift[0]['stanek']['multHackingExp'] if with_gift else None; m1 = last['stanek']['multHackingExp']
    seg = [r for r in rows if r['t'] - last['t'] > -1800]
    hours = (seg[-1]['t'] - seg[0]['t']) / 3600 if len(seg) > 1 else 0
    rate = (seg[-1]['stanek']['expHacking'] - seg[0]['stanek']['expHacking']) / hours if hours else None
    check('d: the charged Gift lifts the hacking exp multiplier above the uncharged Gift (entry x0.9)',
          bool(with_gift) and mg and m1 and m1 > mg * 1.001,
          {'multHackingExpEntryNoGift': m0, 'multHackingExpFirstWithGift': mg, 'multHackingExpLast': m1,
           'withVsWithout': m1 / m0 if m0 else None,
           'expPerHourLast30min': rate, 'expPerHourWithoutGiftComputed': rate * m0 / m1 if (rate and m0) else None,
           'hacking': [first['hacking'], last['hacking']]})
    worked = [r['clock'] for r in rows if r['work'] not in (None, 'Idle') and r['work']]
    check('e: residents up, home grows past 32GB, the player works (the long pole is hacking exp)',
          'capital_manager.js' in last['scripts'] and last['homeRam'] > 32 and worked,
          {'homeRam': sorted({r['homeRam'] for r in rows}), 'workFrom': worked[:1], 'work': last['work'], 'scripts': last['scripts'],
           'money': [first['money'], last['money']], 'cloud': last['cloud'], 'spent': last['spent']})
    holds = sorted({r['clock'] for r in rows if r['verdict'][0] == 'hold' and 'Gift' in str(r['verdict'][1])})
    check('f: the advisor never says install before the Gift; no gift hold once it is owned',
          not any(r['verdict'][0] == 'install' for r in before) and not any(r['verdict'][0] == 'hold' and 'Gift' in str(r['verdict'][1]) for r in with_gift),
          {'giftHolds': holds[:5], 'verdictsBefore': [r['verdict'] for r in before][:5], 'verdictLast': last['verdict']})

try:
    time.sleep(6)
    if RESUME:
        load(prepare_resume((S / f'end{RESUME}.save').read_bytes())); say('loaded', f'end{RESUME}.save', '(the BN13 game of run', RESUME, ')')
    else:
        load(prepare(EXPORT))
        say('export', EXPORT.name, '(doctored: Red Pill, hacking exp 1e200)')
    full()
except Exception:
    import traceback; say('ERROR', traceback.format_exc())
finally:
    try:
        raw = save_export.read_raw(CDP)
        if save_export.decode(raw) and json.loads(save_export.decode(raw)['data']['PlayerSave'])['data'].get('bitNodeN') == 13:
            END.write_bytes(raw); say('saved the copy for a resume:', END.name)
    except Exception as e:
        say('end save failed', repr(e)[:300])
    chrome.terminate(); daemon.terminate(); web.shutdown()
    say('TOTAL', sum(ok for _, ok in results), 'of', len(results), [n for n, ok in results if not ok])
