"""Push one local file into the disposable copy's game through ITS daemon (control port 13027 only).
usage: copypush.py <local file> <game name>"""
import json, socket, sys
from pathlib import Path

CTL = 13027
assert CTL not in (12525, 12526, 12527)
src, name = Path(sys.argv[1]), sys.argv[2]
with socket.create_connection(('127.0.0.1', CTL), timeout=5) as s:
    s.settimeout(30); s.sendall((json.dumps({'cmd': 'push', 'file': '/' + name, 'content': src.read_text()}) + '\n').encode()); buf = b''
    while not buf.endswith(b'\n'):
        c = s.recv(1 << 16)
        if not c: break
        buf += c
print(json.loads(buf))
