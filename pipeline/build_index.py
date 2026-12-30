"""Turns PreScam (https://huggingface.co/datasets/Sweson/PreScam) into the small file the site searches.
   python pipeline/build_index.py path/to/prescam_full.json
No report text is kept: each step becomes a set of common words plus what was asked for."""
import sys, json, gzip, struct, collections, re, pathlib
from labels import ASK, RX, A, load, fix, words, asks
OUT = pathlib.Path(__file__).parent.parent / 'data'; P = load(sys.argv[1]); TOK = re.compile(r"[a-z][a-z']+|\$")
STOP = set("a an the and or but if of to in on at by for from with as is was were be been being am are it its this that these those there here he she they them his her their him i me my we us our you your yours do does did done have has had having not no nor so than then too very can could will would shall should may might must just also about into over after before again out up down off when where which who whom what why how all any both each few more most other some such only own same s t don't didn't i'm it's that's scammer scammers victim scam said".split())
toks = lambda s: {w.strip("'") for w in TOK.findall(s.lower().replace('\u2019', "'"))} - STOP - {''}
old = int(len(P) * .8); df = collections.Counter()
for p in P[:old]: df.update(toks(fix(p['initial_contact']) + ' ' + ' '.join(words(t) for t in p['engagement'])))
V = [w for w, c in df.most_common() if c >= 6][:6000]; ix = {w: i for i, w in enumerate(V)}; types = sorted({p['scam_type'] for p in P}); b = bytearray()
for p in P:
    E = p['engagement']; b += struct.pack('<BB', len(E), types.index(p['scam_type']))
    for k, t in enumerate(E):
        w = words(t); s = (fix(p['initial_contact']) + ' ' if k == 0 else '') + w; ids = sorted(ix[x] for x in toks(s) if x in ix)[:255]; mask = lambda f: sum(1 << i for i, v in enumerate(f) if v)
        b += struct.pack('<BHH', len(ids), mask(asks(t)), mask([bool(RX[a].search(w)) for a in A])); last = 0
        hi = bytearray()
        for i in ids: d = i - last; last = i; hi += bytes([d]) if d < 255 else bytes([255]) + struct.pack('<H', d)
        b += hi
(OUT / 'reports.bin').write_bytes(gzip.compress(bytes(b), 9, mtime=0))
json.dump(dict(reports=len(P), steps=sum(len(p['engagement']) for p in P), types=types, asks=ASK, stop=sorted(STOP), words=' '.join(V)), open(OUT / 'model.json', 'w'), separators=(',', ':'))
print(len(P), 'reports', len(V), 'words', len(b), 'bytes raw', (OUT / 'reports.bin').stat().st_size, 'packed')
