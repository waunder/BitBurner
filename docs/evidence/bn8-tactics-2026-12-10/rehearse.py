"""BN8 tactics rehearsal (2026-12-10 build session): the end-game phase switch and a sleeve test, on a disposable copy
started from the live game's last autosave (18:56:08, node 8, 26 installed; the game closed at 18:56:09).
Adapted from docs/evidence/bn8-rehearsal-2026-12-08/rehearse3.py.

Locks: a cloned tree (every write lands there); its own daemon on 12928/12929; headless Chrome on 9634 serving the game
from 127.0.0.1:9096 with every other name unresolvable; the real game's 9222/12526/12527 are never addressed. Refuses to
start if any of its ports is in use. No auto installer runs in the copy.

Checks (observed in the copy):
 a  advisor writes advice.endgame with no error; phase build at 26 installed; verdict not hold
 b  forced gate (copy config: count 26): verdict hold, endgame.hold true, no liquidation
 c  forced gate reached (copy config: hacking 1000, cash $100m): trader sells everything (mode liquidating: end-game gate)
 d  config restored: trader trades again by itself
 e  metrics_log.txt lines carry netWorth and endgame
Sleeves: sleeve 0-3 on hacking faction work at the four factions the player does not work for, sleeve 4 tries BitRunners
(the player's faction), 5-7 idle. Reads each sleeve's sync, shock, hacking level and exp, and faction rep, every poll.
"""
import functools, gzip, json, os, shutil, socket, subprocess, sys, threading, time, urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

MAIN = Path('/Volumes/ExternalData/observatory-repos/BitBurner')
SRC = MAIN / 'build/bn8-tactics'
S = Path(__file__).resolve().parent; T = S / 'tree'
PY = str(MAIN / '.venv/bin/python3')
WEB, CDP, GAMEPORT, CTL = 9096, 9634, 12928, 12929
ORIGIN = f'http://127.0.0.1:{WEB}'
APP = MAIN / 'build/bn8-rehearsal/app'
EXPORT = MAIN / 'saves/rehearsal-bn8-tactics-20261210.json.gz'
SLEEVE_MIN = float(os.environ.get('SLEEVE_MIN', '40'))
for port in (WEB, CDP, GAMEPORT, CTL):
    with socket.socket() as k:
        assert k.connect_ex(('127.0.0.1', port)) != 0, f'port {port} is in use; refusing to start'
assert {WEB, CDP, GAMEPORT, CTL}.isdisjoint({9222, 12525, 12526, 12527})
MODE = sys.argv[1] if len(sys.argv) > 1 else 'gate'   # gate (run 1) | sleeves (run 2)
SERIES = S / ('series-sleeves.jsonl' if MODE == 'sleeves' else 'series.jsonl')
def say(*a): print(time.strftime('%H:%M:%S'), *a, flush=True)

if T.exists(): shutil.rmtree(T)
files = subprocess.run(['git', 'ls-files', '-co', '--exclude-standard'], cwd=SRC, capture_output=True, text=True).stdout.split('\n')
for f in filter(None, files):
    src = SRC / f
    if src.is_file() and not str(f).startswith('docs/evidence/bn8-tactics-2026-12-10'):
        (T / f).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(src, T / f)
for d in ('saves', 'runtime'): (T / d).mkdir(exist_ok=True)
sys.path.insert(0, str(T / 'tools'))
import websocket, game_terminal as gt  # from the tree
assert Path(gt.__file__).resolve().is_relative_to(T)
MAN = json.loads((T / 'sync_manifest.json').read_text())
assert MAN.get('profile') == 'bn8' and 'endgame_logic.js' in json.dumps(MAN), 'tree manifest is not the new bn8 build'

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
                             '--log-file', str(T / 'runtime/daemon.log'), 'daemon'], cwd=T, stdout=open(S / 'daemon.out', 'a'), stderr=subprocess.STDOUT)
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
    time.sleep(22); connected()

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

SLEEVE_PROBE = """/** rehearsal probe (copy only): sleeves. args: assign | read. @param {NS} ns */
export async function main(ns) {
  const mode = String(ns.args[0] || "read")
  const out = { ts: Date.now(), mode, assign: [], sleeves: [], rep: {}, player: {} }
  if (mode === "assign") {
    const plan = [[0, "The Black Hand"], [1, "NiteSec"], [2, "Tian Di Hui"], [3, "CyberSec"], [4, "BitRunners"]]
    for (const [i, f] of plan) {
      try { out.assign.push([i, f, ns.sleeve.setToFactionWork(i, f, "hacking")]) } catch (e) { out.assign.push([i, f, String(e).slice(0, 200)]) }
    }
  }
  for (let i = 0; i < ns.sleeve.getNumSleeves(); i++) {
    const s = ns.sleeve.getSleeve(i)
    out.sleeves.push({ i, sync: s.sync, shock: s.shock, hacking: s.skills.hacking, hackExp: s.exp.hacking, task: ns.sleeve.getTask(i) })
  }
  for (const f of ns.getPlayer().factions) out.rep[f] = ns.singularity.getFactionRep(f)
  const p = ns.getPlayer(); out.player = { hacking: p.skills.hacking, hackExp: p.exp.hacking, money: p.money }
  ns.write("sleeve_probe.json", JSON.stringify(out), "w")
}"""

results = []
def check(name, ok, detail):
    results.append((name, bool(ok))); say('PASS' if ok else 'FAIL', name, json.dumps(detail, default=str)[:1500])

def row(tag):
    r = gamefile('augmentation_readiness.json') or {}
    st = gamefile('stock_engine_status.json') or {}
    term('home; run sleeve_probe.js read', 2)
    sp = gamefile('sleeve_probe.json') or {}
    adv = r.get('advice') or {}
    out = {'t': time.time(), 'clock': time.strftime('%H:%M:%S'), 'tag': tag, 'readyTs': r.get('ts'), 'installed': r.get('installedCount'),
           'verdict': adv.get('verdict'), 'reason': adv.get('reason'), 'endgame': adv.get('endgame'), 'money': r.get('money'),
           'stock': {k: st.get(k) for k in ('ts', 'mode', 'cash', 'holdingsValue', 'netWorth')}, 'sleeves': sp}
    with SERIES.open('a') as f: f.write(json.dumps(out, default=str) + '\n')
    eg = adv.get('endgame') or {}
    say(tag, out['verdict'], '|', eg.get('phase'), 'hold', eg.get('hold'), 'liq', eg.get('liquidate'), 'holdH', eg.get('holdHours'), 'instH', eg.get('installHours'),
        'mult', eg.get('mult'), 'exp/h', eg.get('expPerHour'), '| stock', out['stock']['mode'], out['stock']['holdingsValue'])
    return out

def wait_rows(tag, minutes, until=None):
    end = time.time() + minutes * 60; last = None
    while time.time() < end:
        time.sleep(45)
        try: last = row(tag)
        except Exception as e: say('poll failed', repr(e)[:300]); continue
        if until and until(last): return last
    return last

def fresh(r, after): return (r.get('readyTs') or 0) > after * 1000

def main():
    cfg_path = T / 'profiles/bn8/config/player_activity_config.json'
    base_cfg = json.loads(cfg_path.read_text())
    ok, out = term('home; run startup.js', 6); say('startup', ok, out[-200:])
    push('sleeve_probe.js', SLEEVE_PROBE)
    time.sleep(20)
    say('assign sleeves', term('home; run sleeve_probe.js assign', 4))
    time.sleep(5); say('assign result', json.dumps((gamefile('sleeve_probe.json') or {}).get('assign')))
    # a: natural state
    t0 = time.time()
    a = wait_rows('natural', 12, until=lambda r: fresh(r, t0 + 60) and r.get('endgame'))
    eg = (a or {}).get('endgame') or {}
    check('a: advice.endgame written, phase build at 26, no error, verdict not hold', eg.get('phase') == 'build' and 'error' not in eg and a.get('verdict') != 'hold',
          {'verdict': a and a.get('verdict'), 'endgame': eg})
    wait_rows('trade', 8, until=lambda r: str(r['stock'].get('mode') or '').startswith('trading') and (r['stock'].get('holdingsValue') or 0) > 0)
    # b: forced gate phase
    cfg = dict(base_cfg, countFillersTo=26); t1 = time.time()
    say('push config count 26', push('player_activity_config.json', json.dumps(cfg, indent=2)))
    b = wait_rows('gate', 8, until=lambda r: fresh(r, t1 + 5) and (r.get('endgame') or {}).get('phase') == 'gate')
    egb = (b or {}).get('endgame') or {}
    check('b: forced gate: verdict hold, no liquidation', b and b.get('verdict') == 'hold' and egb.get('hold') is True and egb.get('liquidate') is False,
          {'verdict': b and b.get('verdict'), 'reason': b and b.get('reason'), 'endgame': egb})
    # c: forced gate reached
    cfg2 = dict(cfg, endgame=dict(base_cfg['endgame'], hackTarget=1000, cashTarget=100e6)); t2 = time.time()
    say('push config gate reached', push('player_activity_config.json', json.dumps(cfg2, indent=2)))
    c = wait_rows('liquidate', 10, until=lambda r: fresh(r, t2 + 5) and str(r['stock'].get('mode') or '').startswith('liquidating') and not (r['stock'].get('holdingsValue') or 0))
    check('c: gate reached: trader sells everything for the invite', c and str(c['stock'].get('mode') or '').startswith('liquidating: end-game') and not (c['stock'].get('holdingsValue') or 0),
          {'stock': c and c['stock'], 'endgame': c and c.get('endgame')})
    # d: restore
    t3 = time.time()
    say('push config restored', push('player_activity_config.json', (T / 'profiles/bn8/config/player_activity_config.json').read_text()))
    d = wait_rows('restored', 12, until=lambda r: fresh(r, t3 + 5) and str(r['stock'].get('mode') or '').startswith('trading'))
    check('d: config restored: trader trades again by itself', d and str(d['stock'].get('mode') or '').startswith('trading'), {'stock': d and d['stock'], 'verdict': d and d.get('verdict')})
    # sleeves keep working; let them run to SLEEVE_MIN from assignment
    left = SLEEVE_MIN * 60 - (time.time() - t0)
    if left > 0: wait_rows('sleeves', left / 60)
    log = gamefile('metrics_log.txt') or ''
    lines = [json.loads(l) for l in str(log).splitlines()[-8:] if l.strip().startswith('{')]
    recent = [l for l in lines if l.get('ts', 0) > t0 * 1000]
    check('e: metrics lines carry netWorth and endgame', recent and all(l.get('netWorth') and l.get('endgame') for l in recent),
          [{k: l.get(k) for k in ('ts', 'money', 'netWorth', 'endgame')} for l in recent[-3:]])

def sleeves_main():
    """Run 2: the profile's sleeve_faction_work.js starts by itself and assigns; nothing spends cash on sleeves."""
    ok, out = term('home; run startup.js', 6); say('startup', ok, out[-200:])
    t0 = time.time(); st = None
    while time.time() - t0 < 900:
        time.sleep(45)
        st = gamefile('sleeve_faction_status.json')
        say('sleeve status', json.dumps(st)[:600])
        if isinstance(st, dict) and st.get('ts', 0) > t0 * 1000 and (st.get('assigned') or st.get('plan')): break
    push('sleeve_probe.js', SLEEVE_PROBE); term('home; run sleeve_probe.js read', 3); time.sleep(4)
    sp = gamefile('sleeve_probe.json') or {}
    tasks = [(s['i'], (s.get('task') or {}).get('factionName')) for s in sp.get('sleeves', [])]
    working = [t for t in tasks if t[1]]
    check('s1: sleeve_faction_work.js started by itself and put one sleeve on each joined faction, no error',
          isinstance(st, dict) and not st.get('error') and not st.get('failed') and len(working) == len(sp.get('rep', {})),
          {'status': st, 'tasks': tasks})
    term('clear', 1); say('MEM', term('mem sleeve_faction_work.js', 3))
    time.sleep(330)
    log = str(gamefile('metrics_log.txt') or '')
    last = json.loads([l for l in log.splitlines() if l.startswith('{')][-1])
    st2 = gamefile('sleeve_faction_status.json') or {}
    check('s2: no cash to sleeves; second pass changes nothing', (last.get('income') or {}).get('sleeves', 0) == 0 and not st2.get('assigned') and not st2.get('failed'),
          {'income.sleeves': (last.get('income') or {}).get('sleeves'), 'status2': st2})

try:
    time.sleep(6)
    load(prepare(EXPORT)); say('loaded', EXPORT.name)
    sleeves_main() if MODE == 'sleeves' else main()
except Exception:
    import traceback; say('ERROR', traceback.format_exc())
finally:
    chrome.terminate(); daemon.terminate(); web.shutdown()
    say('TOTAL', sum(ok for _, ok in results), 'of', len(results), [n for n, ok in results if not ok])
