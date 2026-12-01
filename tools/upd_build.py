# Build Korean update NCCH (0004000E0010E200 v2.3.0) from the decrypted update NCCH
import sys, os, re, json, struct, shutil
sys.path.insert(0, 'tools')
from msg import parse, build as mbuild
from pack import none_wrap
from codeblz import decompress
from build import build as rbuild
import bcfnt
from lay import txts, JP

def unesc(s): return re.sub(r'\{([0-9A-F]{2})\}', lambda m: chr(int(m.group(1), 16)), s)

RAW = 'upd/u0/romfs'
repl = {}
def put(n, data): repl[n] = none_wrap(open(os.path.join(RAW, n), 'rb').read(8), data)

# ---- messages
N = '3985733386'
jb = open('jp/dec/' + N, 'rb').read(); kb = open('ko/dec/' + N, 'rb').read(); ub = open('upd/udec/' + N, 'rb').read()
j, _ = parse(jb); k, _ = parse(kb); u, uo = parse(ub)
jt = {}
for (h, a), (h2, b) in zip(j, k): jt.setdefault(a, b)
add = {int(x, 16): unesc(v) for x, v in json.load(open('upd_ko.json', encoding='utf-8')).items()}
ne = []; used = set(); miss = []
for h, s in u:
    if h in add: t = add[h]
    elif s in jt: t = jt[s]
    else: miss.append(s); t = s
    used.update(t); ne.append((h, t))
assert not miss, miss
for h in add: assert h in dict(u), hex(h)
# control-code check for new entries
for h, s in u:
    if h in add:
        cc = lambda x: sorted(c for c in x if ord(c) < 0x20)
        assert cc(s) == cc(add[h]), hex(h)
put(N, mbuild(ne) + ub[uo:])

# ---- glyph check against Korean fonts (main from Korean base ROM, sub font reused)
for fn in ('2620443203', '0520038286'):
    p = 'ko/dec/' + fn
    if not os.path.exists(p):
        raise SystemExit('missing ' + p)
    cm = bcfnt.read(open(p, 'rb').read())['cmap']
    lack = sorted(c for c in set(''.join(add.values())) if ord(c) >= 0x20 and ord(c) not in cm)
    print('font', fn, 'missing', ''.join(lack))
put('0520038286', open('ko/dec/0520038286', 'rb').read())

# ---- layout darc: apply Korean texts from base KO layout
L = '1532953324'
jl = txts(open('jp/dec/' + L, 'rb').read()); kl = txts(open('ko/dec/' + L, 'rb').read())
mp = {(a[0], a[1], a[5]): b[5] for a, b in zip(jl, kl) if JP.search(a[5])}
b = bytearray(open('upd/udec/' + L, 'rb').read()); nl = 0
for name, pane, o, to, ln, t in txts(b):
    if not JP.search(t): continue
    nt = mp[(name, pane, t)]
    enc = nt.encode('utf-16le') + b'\0\0'
    assert len(enc) <= ln
    b[o + to:o + to + ln] = enc + b'\0' * (ln - len(enc)); struct.pack_into('<H', b, o + 0x4c, len(enc)); nl += 1
put(L, bytes(b)); print('layout', nl)

# ---- code.bin greeting
code = bytearray(decompress(open('upd/u0/exefs/.code', 'rb').read()))
g = 'よろしくおねがいします'.encode('utf-16le') + b'\0\0'
i = code.find(g); print('greeting at', hex(i))
ng = '잘 부탁합니다'.encode('utf-16le') + b'\0\0'
code[i:i + len(g)] = ng + b'\0' * (len(g) - len(ng))

# ---- wrap NCCH in a fake NCSD to reuse build()
nc = open('dec/bin/upd.0.ncch', 'rb').read()
hdr = bytearray(0x4000); hdr[0x100:0x104] = b'NCSD'
struct.pack_into('<II', hdr, 0x120, 0x4000 // 0x200, len(nc) // 0x200)
open('upd/fake.3ds', 'wb').write(bytes(hdr) + nc)
rbuild('upd/fake.3ds', 'upd/fake_ko.3ds', repl, newcode=bytes(code))
o = open('upd/fake_ko.3ds', 'rb').read()
sz = struct.unpack_from('<I', o, 0x124)[0] * 0x200
open('upd/upd_ko.0.ncch', 'wb').write(o[0x4000:0x4000 + sz])
os.remove('upd/fake.3ds'); os.remove('upd/fake_ko.3ds')
print('ncch', sz)
