"""BN9 study measurement (2026-12-13 build session): is hacking climbing faster with the player studying?

One disposable copy per mode, all started from saves/study-bn9-20261213.json.gz (a read-only DevTools export of the live
BN9 run 1 save at 00:13, hacking 77, karma -23.8k, 7 installed). Adapted from docs/evidence/bn8-tactics-2026-12-10.

  c  control: the profile as live (player on Homicide for karma, karmaFirst)
  a  player studies: player_activity_config override "algorithms" at ZB Institute of Technology (Volhaven)
  b  as a, plus hacknet_config studyHashes (hashes on "Improve Studying" up to level 20, cache bought past capacity)

Locks: a cloned tree per mode (every write lands there); its own daemon, DevTools, web and Remote API ports; headless
Chrome with every other name unresolvable; the real game's 9222/12525/12526/12527 are never addressed. Refuses to start
if any port is in use. No auto installer runs in a copy.

Every POLL seconds a probe writes the player's hacking level/exp, karma, money, hashes, study level and work; rows go
to series-<mode>.jsonl. Usage: rehearse.py <c|a|b> [minutes]
"""
import functools, gzip, json, os, shutil, socket, subprocess, sys, threading, time, urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

MAIN = Path('/Volumes/ExternalData/observatory-repos/BitBurner')
SRC = MAIN / 'build/bn9-study-work'
S = Path(__file__).resolve().parent
MODE = sys.argv[1]
MINUTES = float(sys.argv[2]) if len(sys.argv) > 2 else 45
T = S / f'tree-{MODE}'
PY = str(MAIN / '.venv/bin/python3')
PORTS = {'c': (9101, 9641, 12941, 12942), 'a': (9102, 9642, 12943, 12944), 'b': (9103, 9643, 12945, 12946), 'd': (9104, 9644, 12947, 12948)}
WEB, CDP, GAMEPORT, CTL = PORTS[MODE]
ORIGIN = f'http://127.0.0.1:{WEB}'
APP = MAIN / 'build/bn8-rehearsal/app'
EXPORT = MAIN / 'saves/study-bn9-20261213.json.gz'
POLL = 60
for port in (WEB, CDP, GAMEPORT, CTL):
    with socket.socket() as k:
        assert k.connect_ex(('127.0.0.1', port)) != 0, f'port {port} is in use; refusing to start'
assert {WEB, CDP, GAMEPORT, CTL}.isdisjoint({9222, 12525, 12526, 12527})
SERIES = S / f'series-{MODE}.jsonl'
def say(*a): print(time.strftime('%H:%M:%S'), MODE, *a, flush=True)

if T.exists(): shutil.rmtree(T)
files = subprocess.run(['git', 'ls-files', '-co', '--exclude-standard'], cwd=SRC, capture_output=True, text=True).stdout.split('\n')
for f in filter(None, files):
    src = SRC / f
    if src.is_file() and not str(f).startswith('docs/evidence/'):
        (T / f).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(src, T / f)
for d in ('saves', 'runtime'): (T / d).mkdir(exist_ok=True)
MAN = json.loads((T / 'sync_manifest.json').read_text())
assert MAN.get('profile') == 'bn9', 'tree manifest is not bn9'
cfg_rel = next(v for k, v in MAN['files'].items() if k.endswith('player_activity_config.json')) if isinstance(MAN.get('files'), dict) else None
cfg_path = T / (cfg_rel or 'profiles/bn3/config/player_activity_config.json')
if MODE in ('a', 'b'):
    cfg = json.loads(cfg_path.read_text())
    cfg.update(override='algorithms', university='ZB Institute of Technology', universityCity='Volhaven')
    cfg_path.write_text(json.dumps(cfg, indent=2))
say('player config', cfg_path.relative_to(T), json.loads(cfg_path.read_text()).get('override'))
sys.path.insert(0, str(T / 'tools'))
import websocket, game_terminal as gt  # from the tree
assert Path(gt.__file__).resolve().is_relative_to(T)

def prepare(src):
    save = json.loads(gzip.open(src).read()); D = save['data']
    c = json.loads(D['SettingsSave'])
    c.update(RemoteFileApiAddress='127.0.0.1', RemoteFileApiPort=GAMEPORT, RemoteFileApiReconnectionDelay=2, AutosaveInterval=60)
    D['SettingsSave'] = json.dumps(c)
    P = json.loads(D['PlayerSave']); now = int(time.time() * 1000)
    P['data'].update(lastUpdate=now, lastSave=now); D['PlayerSave'] = json.dumps(P)
    servers = json.loads(D['AllServersSave'])
    for v in servers.values():
        if isinstance(v.get('data'), dict) and 'runningScripts' in v['data']: v['data']['runningScripts'] = []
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
                             '--log-file', str(T / 'runtime/daemon.log'), 'daemon'], cwd=T, stdout=open(S / f'daemon-{MODE}.out', 'a'), stderr=subprocess.STDOUT)
daemon = start_daemon()
prof = S / f'chrome-{MODE}-{int(time.time())}'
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

def ctl(req, timeout=30):
    with socket.create_connection(('127.0.0.1', CTL), timeout=5) as s:
        s.settimeout(timeout); s.sendall((json.dumps(req) + '\n').encode()); buf = b''
        while not buf.endswith(b'\n'):
            c = s.recv(1 << 16)
            if not c: break
            buf += c
    return json.loads(buf)

def connected(secs=150):
    global daemon
    end = time.time() + secs; kicked = False
    while time.time() < end:
        if not kicked and time.time() > end - secs + 40:
            say('restarting the clone daemon'); daemon.terminate(); daemon.wait(10); time.sleep(2); daemon = start_daemon(); kicked = True
        try:
            if ctl({'cmd': 'status'}).get('result', {}).get('connected') and ctl({'cmd': 'get', 'file': '/startup.js'}, 20).get('ok'): return True
        except OSError: pass
        time.sleep(2)
    raise RuntimeError('copy never connected to the clone daemon')

def load(bytes_):
    page("(() => { setTimeout(() => location.href='/exit.html', 100); return 'leaving' })()"); time.sleep(4)
    blob['bytes'] = bytes_
    page(f"""(async () => {{ const b = new Uint8Array(await (await fetch('/__save?{time.time()}')).arrayBuffer());
      await new Promise((ok, bad) => {{ const o = indexedDB.open('bitburnerSave');
        o.onupgradeneeded = () => {{ if (!o.result.objectStoreNames.contains('savestring')) o.result.createObjectStore('savestring') }}; o.onerror = () => bad(o.error);
        o.onsuccess = () => {{ const tx = o.result.transaction('savestring', 'readwrite'); tx.objectStore('savestring').put(b, 'save');
          tx.oncomplete = () => {{ o.result.close(); ok() }}; tx.onerror = () => bad(tx.error) }} }});
      setTimeout(() => location.href='/index.html', 100); return 'saved' }})()""")
    time.sleep(25); connected()

def term(cmd, settle=4):
    env = dict(os.environ, BB_CDP_PORT=str(CDP))
    d = subprocess.run([PY, str(T / 'tools/game_terminal.py'), cmd, '--port', str(CDP), '--settle', str(settle)], capture_output=True, text=True, timeout=120, env=env)
    return d.returncode == 0, (d.stdout + d.stderr).strip()[-600:]

def gamefile(name):
    r = ctl({'cmd': 'get', 'file': '/' + name}, 30)
    if not r.get('ok'): return None
    try: return json.loads(r['result'])
    except (TypeError, ValueError): return r['result']

def push(name, content):
    return ctl({'cmd': 'push', 'file': '/' + name, 'content': content}).get('ok')

PROBE = """/** study measurement probe (copy only). @param {NS} ns */
export async function main(ns) {
  const p = ns.getPlayer()
  const out = { ts: Date.now(), hacking: p.skills.hacking, hackExp: p.exp.hacking, karma: p.karma, money: p.money, city: p.city,
    hackExpMult: p.mults.hacking_exp, hackMult: p.mults.hacking, int: p.skills.intelligence,
    hashes: ns.hacknet.numHashes(), capacity: ns.hacknet.hashCapacity(), studyLevel: ns.hacknet.getHashUpgradeLevel("Improve Studying"),
    studyMult: ns.hacknet.getStudyMult(), sources: ns.getMoneySources().sinceInstall }
  ns.write("study_probe.json", JSON.stringify(out), "w")
}"""

def row():
    term('home; run study_probe.js', 2)
    pr = gamefile('study_probe.json') or {}
    act = gamefile('player_activity_status.json') or {}
    hn = gamefile('hacknet_status.json') or {}
    out = {'t': time.time(), 'clock': time.strftime('%H:%M:%S'), 'mode': MODE, 'probe': pr,
           'work': act.get('currentWork'), 'decision': (act.get('decision') or {}).get('action'), 'reason': (act.get('decision') or {}).get('reason'),
           'hacknet': {k: hn.get(k) for k in ('ts', 'hashesPerSec', 'soldDollars', 'study', 'servers')}}
    with SERIES.open('a') as f: f.write(json.dumps(out, default=str) + '\n')
    say('H', pr.get('hacking'), 'exp', round(pr.get('hackExp') or 0), 'karma', round(pr.get('karma') or 0), 'money', round((pr.get('money') or 0) / 1e6, 1),
        'study', pr.get('studyLevel'), pr.get('studyMult'), '|', out['decision'], (out['work'] or {}).get('type') if isinstance(out['work'], dict) else out['work'])
    return out

def main():
    ok, out = term('home; run startup.js', 6); say('startup', ok, out[-200:])
    push('study_probe.js', PROBE)
    if MODE in ('b', 'd'):
        say('hacknet_config', push('hacknet_config.json', json.dumps({'studyHashes': True, 'studyMaxLevel': 20})))
    t0 = time.time()
    while time.time() - t0 < MINUTES * 60 + 300:
        try: row()
        except Exception as e: say('poll failed', repr(e)[:300])
        time.sleep(POLL)
    term('clear', 1); say('MEM hacknet_manager', term('mem hacknet_manager.js', 3)[1][-200:])

try:
    time.sleep(6)
    load(prepare(EXPORT)); say('loaded', EXPORT.name)
    main()
except Exception:
    import traceback; say('ERROR', traceback.format_exc())
finally:
    chrome.terminate(); daemon.terminate(); web.shutdown()
    say('DONE')
