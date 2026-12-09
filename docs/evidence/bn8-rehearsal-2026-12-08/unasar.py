import json, struct, shutil
from pathlib import Path
res = Path.home()/'Library/Application Support/Steam/steamapps/common/Bitburner/bitburner.app/Contents/Resources'
out = Path(__file__).resolve().parent/'app'
n = 0
with open(res/'app.asar','rb') as f:
    _, hsize, _, jlen = struct.unpack('<4I', f.read(16))
    head = json.loads(f.read(jlen)); base = 8 + hsize
    def walk(node, rel):
        global n
        for name, e in node['files'].items():
            assert name not in ('.', '..') and '/' not in name
            p = rel/name
            if p.parts[0] == 'node_modules' or 'link' in e: continue
            if 'files' in e: walk(e, p); continue
            (out/p).parent.mkdir(parents=True, exist_ok=True)
            if e.get('unpacked'): shutil.copy(res/'app.asar.unpacked'/p, out/p)
            else:
                f.seek(base + int(e['offset'])); (out/p).write_bytes(f.read(e['size']))
            n += 1
    walk(head, Path())
print(n)
