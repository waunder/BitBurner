"""Push files from the clone into the running rehearsal COPY (ctl 13029, CDP 9636 only) and read their RAM.
Usage: probe.py <game name>=<clone path> ..."""
import json, socket, subprocess, sys, time
from pathlib import Path
SRC = Path('/Volumes/ExternalData/observatory-repos/BitBurner/build/bn13-work')
CTL, CDP = 13029, 9636
def ctl(req):
    with socket.create_connection(('127.0.0.1', CTL), timeout=10) as s:
        s.sendall((json.dumps(req) + '\n').encode()); buf = b''
        while not buf.endswith(b'\n'):
            c = s.recv(1 << 16)
            if not c: break
            buf += c
    return json.loads(buf)
names = []
for a in sys.argv[1:]:
    name, path = a.split('=', 1)
    print(name, ctl({'cmd': 'push', 'file': '/' + name, 'content': (SRC / path).read_text()}).get('ok'))
    names.append(name)
d = subprocess.run([sys.executable, str(SRC / 'tools/game_terminal.py'), 'home; run ram_probe.js ' + ' '.join(names), '--port', str(CDP), '--settle', '3'], capture_output=True, text=True)
print(d.stdout[-600:])
time.sleep(4)
print(ctl({'cmd': 'get', 'file': '/ram_probe.json'}).get('result'))
