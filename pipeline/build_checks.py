"""Makes toolset.json for test/grade-rules.mjs from the three public datasets.
python pipeline/build_checks.py FOLDER   (FOLDER holds d1/prescam_full.json, d2/abcd.json.gz, d3/woz.json)"""
import sys, json, gzip, re, os
sys.path.insert(0, os.path.dirname(__file__)); from labels import *
B = sys.argv[1]; P = load(B + '/d1/prescam_full.json'); n = int(len(P) * .8)
Y = re.compile(r'\byou(r)?\b', re.I); T = re.compile(r"\b(scammers?|i|i'm|me|my|he|she|they|them|caller|victim|we were|was told|told|asked|claimed|said)\b", re.I)
f = lambda p: '\n'.join(fix(t['scammer_action_verbatim']) for t in p['engagement'])
def quoted(p): return '\n'.join(dict.fromkeys(fix(t['scammer_action_verbatim']).strip(' "\u201c\u201d') for t in p['engagement'] if Y.search(t['scammer_action_verbatim'] or '') and not T.search(fix(t['scammer_action_verbatim']))))
a = json.load(gzip.open(B + '/d2/abcd.json.gz')); w = json.load(open(B + '/d3/woz.json', encoding='utf8')); long = lambda L: [x for x in L if len(x.split()) >= 10]
json.dump(dict(tune=[f(p) for p in P[:n:4]], scam=[f(p) for p in P[n:]], qtune=long(map(quoted, P[:n])), qtest=long(map(quoted, P[n:])),
  service=['\n'.join(('Me: ' if x == 'customer' else 'Agent: ') + t for x, t in c['original'] if x != 'action') for s in a for c in a[s]],
  booking=['\n'.join(('Me: ' if u['speaker'] == 'USER' else 'Agent: ') + u['text'] for u in c['utterances']) for c in w]), open(B + '/toolset.json', 'w'))
