"""Read one file from the disposable copy's game through ITS daemon (control port 13027 only; never the real 12527)."""
import json, socket, sys

CTL = 13027
assert CTL not in (12525, 12526, 12527)
for name in sys.argv[1:]:
    with socket.create_connection(('127.0.0.1', CTL), timeout=5) as s:
        s.settimeout(30); s.sendall((json.dumps({'cmd': 'get', 'file': '/' + name}) + '\n').encode()); buf = b''
        while not buf.endswith(b'\n'):
            c = s.recv(1 << 16)
            if not c: break
            buf += c
    r = json.loads(buf)
    print('==', name, r.get('ok'), str(r.get('result') if r.get('ok') else r)[:3000])
