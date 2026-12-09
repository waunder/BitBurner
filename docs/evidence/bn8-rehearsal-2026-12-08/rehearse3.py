"""BN8 rehearsal 3 (fixes: mcpStarvedCloud off, early_crime exits; auto install runs as in the real game; rehearsal 1 sat liquidated once the advisor said install): finish BN3 into BN8 with the real tools/finish_node.py in a disposable copy, then watch trading.
Adapted from docs/evidence/finish-bladeburner-2026-12-04/rehearse.py (2026-12-08 build session).

Locks: a cloned tree (every write lands there); its own daemon on 12726/12727; headless Chrome on 9433 serving the game
from 127.0.0.1:8895 with every other name unresolvable; the real game's 9222/12526/12527 are never addressed. Refuses to
start if any of its ports is in use.

    rehearse.py probe   load the BN3 export, push the bn8 stock files, measure script RAM; no finish
    rehearse.py full    finish into BN8, watch >= TRADE_HOURS of trading, then one install (PASS checks a-e)
"""
import functools, gzip, json, os, shutil, socket, subprocess, sys, threading, time, urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

MODE = sys.argv[1] if len(sys.argv) > 1 else 'probe'
TRADE_HOURS = float(os.environ.get('TRADE_HOURS', '2.0'))
MAIN = Path('/Volumes/ExternalData/observatory-repos/BitBurner')
SRC = MAIN / 'build/bn8-work'                      # the clone with the BN8 changes
S = Path(__file__).resolve().parent; T = S / 'tree3'
PY = str(MAIN / '.venv/bin/python3')
WEB, CDP, GAMEPORT, CTL = 9095, 9633, 12926, 12927
ORIGIN = f'http://127.0.0.1:{WEB}'
APP = S / 'app'
EXPORT = Path(os.environ.get('EXPORT') or sorted((MAIN / 'saves').glob('rehearsal-bn8-from-bn3-*.json.gz'))[-1])
for port in (WEB, CDP, GAMEPORT, CTL):
    with socket.socket() as k:
        assert k.connect_ex(('127.0.0.1', port)) != 0, f'port {port} is in use; refusing to start'
assert {WEB, CDP, GAMEPORT, CTL}.isdisjoint({9222, 12525, 12526, 12527})

SERIES = S / f'series3-{MODE}.jsonl'
def say(*a): print(time.strftime('%H:%M:%S'), *a, flush=True)

# 1. cloned tree, from the work clone (tracked and untracked, not ignored)
if T.exists(): shutil.rmtree(T)
files = subprocess.run(['git', 'ls-files', '-co', '--exclude-standard'], cwd=SRC, capture_output=True, text=True).stdout.split('\n')
for f in filter(None, files):
    src = SRC / f
    if src.is_file():
        (T / f).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(src, T / f)
for d in ('saves', 'runtime'): (T / d).mkdir(exist_ok=True)
(T / 'tools/watchdog.pause').unlink(missing_ok=True)
# rehearsal only: let the copy's preflight see a profile for BitNode 8 (the repo keeps it empty until a PASS)
pj = T / 'profiles/bn8/profile.json'; pd = json.loads(pj.read_text()); pd['bitnodes'] = [8]; pj.write_text(json.dumps(pd, indent=2) + '\n')
sys.path.insert(0, str(T / 'tools'))
import websocket, game_terminal as gt, run_page_data as rpd, save_export, finish_node as F  # from the clone
assert Path(F.__file__).resolve().is_relative_to(T)

def prepare(src):
    save = json.loads(gzip.open(src).read()); D = save['data']
    c = json.loads(D['SettingsSave'])
    c.update(RemoteFileApiAddress='127.0.0.1', RemoteFileApiPort=GAMEPORT, RemoteFileApiReconnectionDelay=2, AutosaveInterval=15)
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
                             '--log-file', str(T / 'runtime/daemon.log'), 'daemon'], cwd=T, stdout=open(S / 'daemon3.out', 'a'), stderr=subprocess.STDOUT)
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
    end = time.time() + secs
    kicked = False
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

def state():
    save = save_export.decode(save_export.read_raw(CDP)); return rpd.state_from_save(save), F.sf_levels(save), save

TRADERS = {'stock_pre4s.js', 'stock_early.js', 'stock_engine.js', 'mcp_stock_trader.js'}
def snapshot(tag=''):
    s, sf, save = state()
    st = gamefile('stock_engine_status.json') or {}
    cap = gamefile('capital_status.json') or {}
    row = {'t': time.time(), 'clock': time.strftime('%H:%M:%S'), 'tag': tag, 'node': s['node'], 'resetAt': s['resetAt'],
           'money': s['money'], 'homeRam': s['homeRam'], 'ramUsed': s['ramUsed'], 'cloud': s['cloud'],
           'hacking': s['skills'].get('hacking'), 'installed': s['installed'], 'queued': s['queued'], 'work': s['work'],
           'factions': [f['name'] for f in s['factions']],
           'traders': sorted(TRADERS & set(s['scripts'])), 'scripts': s['scripts'], 'spent': s['spent'], 'earned': s['earned'],
           'stock': {k: st.get(k) for k in ('ts', 'mode', 'source', 'ready', 'cash', 'holdingsValue', 'netWorth', 'access', 'realized')},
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
    results.append((name, bool(ok))); say('PASS' if ok else 'FAIL', name, json.dumps(detail, default=str)[:2000])

PROBE = """/** rehearsal probe: script RAM by the game's own count. @param {NS} ns */
export async function main(ns) {
  const names = ns.args.map(String)
  ns.write("ram_probe.json", JSON.stringify(Object.fromEntries(names.map(n => [n, ns.getScriptRam(n, "home")]))), "w")
}"""

def probe():
    stock = ['stock_pre4s.js', 'stock_pre4s_logic.js', 'stock_early.js', 'stock_estimate_logic.js']
    man = json.loads((T / 'sync_manifest.json').read_text())
    for g in stock:
        rp = json.loads((T / 'profiles/bn8/profile.json').read_text())['files'][g]
        say('push', g, ctl({'cmd': 'push', 'file': '/' + g, 'content': (T / rp).read_text()}).get('ok'))
    ctl({'cmd': 'push', 'file': '/ram_probe.js', 'content': PROBE})
    names = ['startup.js', 'mcp_supervisor.js', 'hacking/crawler.js', 'capital_bootstrap.js', 'early_crime.js', 'mcp.js',
             'maintenance_steward.js', 'money.js', 'stack_manager.js', 'hud_consolidated.js', 'run_report.js',
             'player_activity_controller.js', 'xp_filler.js', 'faction_join.js', 'gang_create.js', 'metrics_logger.js',
             'capital_manager.js', 'stock_pre4s.js', 'stock_early.js', 'stock_engine.js', 'augmentation_readiness.js',
             'gang-controller.js', 'aug_install.js']
    say('run probe', term('home; run ram_probe.js ' + ' '.join(names)))
    time.sleep(5)
    r = gamefile('ram_probe.json'); say('RAM', json.dumps(r, indent=1)); (S / 'ram_probe.json').write_text(json.dumps(r, indent=1))
    say('manifest profile', man.get('profile'))
    for n in ('stock_pre4s.js', 'stock_early.js', 'aug_install.js'):
        term('clear', 1); ok, out = term(f'mem {n}', 3); say('MEM', n, out)

installer = None
def start_installer():
    """The copy's own auto installer: the tree's tools/auto_install_mac.py on the copy's control port, with
    BB_CDP_PORT set so its save backup and its terminal command reach the copy (game_terminal.py reads it)."""
    env = dict(os.environ, BB_CDP_PORT=str(CDP))
    t = T / 'tools/game_terminal.py'
    assert 'BB_CDP_PORT' in t.read_text(), 'game_terminal.py in the tree would default to the real game'
    return subprocess.Popen([PY, str(T / 'tools/auto_install_mac.py'), '--control-port', str(CTL), '--interval', '60'],
                            cwd=T, env=env, stdout=open(S / 'autoinstall3.out', 'a'), stderr=subprocess.STDOUT)

def trading(row):
    return str(row['stock'].get('mode') or '').startswith('trading')

def full():
    global installer
    s0, sf0, _ = state(); say('copy loaded', {k: s0[k] for k in ('node', 'nodeResetAt', 'installed', 'redPill', 'money')}, s0['skills'].get('hacking'), sf0)
    assert s0['node'] == 3 and s0['redPill']
    code, out = driver('--next', '8', '--go')
    s, sf, _ = state(); man = json.loads((T / 'sync_manifest.json').read_text())
    check('a: finish enters BN8 on profile bn8', s['node'] == 8 and s['nodeResetAt'] > s0['nodeResetAt'] and sf.get(3, 0) == sf0.get(3, 0) + 1
          and man['profile'] == 'bn8' and code == 0, [s['node'], sf, man['profile'], code])
    if s['node'] != 8: return
    installer = start_installer(); say('copy auto installer started, pid', installer.pid)
    entered = time.time(); ram_at = None; trade_from = None
    while time.time() - entered < 3600:
        row = snapshot('entry'); say('entry', row['homeRam'], row['traders'], row['money'], row['stock'].get('mode'))
        if row['homeRam'] >= 128 and ram_at is None: ram_at = row
        if ram_at and len(row['traders']) == 1 and row['stock'].get('mode') not in (None, 'off') and (row['stock'].get('ts') or 0) > row['resetAt']:
            trade_from = row; break
        time.sleep(30)
    check('b: home >= 128GB and exactly one trader, no manual step', ram_at and trade_from, [ram_at and (ram_at['clock'], ram_at['homeRam']), trade_from and (trade_from['clock'], trade_from['traders'], trade_from['homeRam'])])
    if not trade_from: return
    base = trade_from['stock'].get('netWorth') or trade_from['money']
    say('baseline net worth (just after the RAM purchases)', base)
    rows = [trade_from]; traded_s = 0.0; multi = []; t0 = time.time()
    while (traded_s < TRADE_HOURS * 3600 or not any(r['resetAt'] > trade_from['resetAt'] for r in rows)) and time.time() - t0 < 4.5 * 3600:
        time.sleep(60)
        try:
            row = snapshot('trade')
        except Exception as e:
            say('poll failed', repr(e)[:300]); continue
        prev = rows[-1]; rows.append(row)
        if trading(prev) and trading(row) and row['resetAt'] == prev['resetAt']: traded_s += row['t'] - prev['t']
        if len(row['traders']) > 1: multi.append((row['clock'], row['traders']))
        if row['resetAt'] != prev['resetAt']: say('INSTALL observed', prev['clock'], '->', row['clock'], 'cash', prev['money'], '->', row['money'], 'home', row['homeRam'])
        if int(row['t']) // 300 != int(prev['t']) // 300:
            say('trade', row['stock'].get('mode'), 'net', row['stock'].get('netWorth'), 'cash', row['money'], 'home', row['homeRam'], 'cloud', row['cloud']['count'], f'traded {traded_s/3600:.2f}h', 'installs', sum(r['resetAt'] != rows[i]['resetAt'] for i, r in enumerate(rows[1:])))
    # c: trading segments, each from observed net worth at its first and last trading poll (same cycle)
    segs = []; cur = None
    for prev, row in zip(rows, rows[1:]):
        if trading(prev) and trading(row) and row['resetAt'] == prev['resetAt']:
            if cur is None: cur = [prev, row]
            else: cur[1] = row
        elif cur: segs.append(cur); cur = None
    if cur: segs.append(cur)
    seg = [(a['clock'], b['clock'], a['stock']['netWorth'], b['stock']['netWorth']) for a, b in segs if a['stock'].get('netWorth') and b['stock'].get('netWorth')]
    chain = 1.0
    for _, _, x, y in seg: chain *= y / x
    end = rows[-1]['stock'].get('netWorth') or 0
    check('c: >= 2h of trading, net worth up over the trading itself (chained segments) and at the end', traded_s >= TRADE_HOURS * 3600 and chain > 1 and end > base,
          {'tradedHours': round(traded_s / 3600, 2), 'chainedRatio': round(chain, 3), 'segments': seg, 'base': base, 'end': end, 'multi': multi[:5]})
    kinds = sorted({p[0] for r in rows for p in r['capital']['purchases']})
    check('d: only home RAM and small one-off programs (cloud 0; capital purchases home/program/tor)', all(r['cloud']['count'] == 0 for r in rows) and set(kinds) <= {'home', 'program', 'tor'},
          {'kinds': kinds, 'purchases': sorted({tuple(p) for r in rows for p in r['capital']['purchases']}, key=str), 'spentLastCycle': rows[-1]['spent'], 'spentBeforeFirstInstall': next((p['spent'] for p, r in zip(rows, rows[1:]) if r['resetAt'] != p['resetAt']), None)})
    # e: the first install: shares sold before it, the trader back after it, nothing typed by hand
    first = next(((p, r) for p, r in zip(rows, rows[1:]) if r['resetAt'] != p['resetAt']), None)
    if first:
        before = [r for r in rows if r['resetAt'] == first[0]['resetAt']]
        sold = [r for r in before if str(r['stock'].get('mode', '')).startswith('liquidating') and not (r['stock'].get('holdingsValue') or 0)]
        after = [r for r in rows if r['resetAt'] == first[1]['resetAt']]
        back = next((r for r in after if len(r['traders']) == 1 and (r['stock'].get('ts') or 0) > r['resetAt']), None)
        log = (T / 'runtime/autoinstall_mac.log').read_text() if (T / 'runtime/autoinstall_mac.log').exists() else ''
        check('e: install by the auto installer sells shares first, trader back by itself', sold and back,
              {'soldAt': sold and sold[-1]['clock'], 'installAt': first[1]['clock'], 'backAt': back and (back['clock'], back['traders'], back['stock'].get('mode')),
               'autoinstall': [l for l in log.splitlines() if 'autoinstall:' in l][-8:]})
    else:
        check('e: an install happened', False, 'none in the window')

try:
    time.sleep(6)
    load(prepare(EXPORT))
    say('export', EXPORT.name)
    probe() if MODE == 'probe' else full()
except Exception:
    import traceback; say('ERROR', traceback.format_exc())
finally:
    chrome.terminate(); daemon.terminate(); web.shutdown()
    if installer: installer.terminate()
    say('TOTAL', sum(ok for _, ok in results), 'of', len(results), [n for n, ok in results if not ok])
