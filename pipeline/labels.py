"""Reads PreScam and names what each step asks for. Labels come from plain word rules on the step summaries."""
import json, re, numpy as np
ASK = {
 'money':    r"\$ ?\d|more money|\bmoney\b|payment|\bfees?\b|\btax(es)?\b|down payment|\bpay\b|zelle|cash ?app|venmo|paypal|wire|western union|moneygram|bank transfer",
 'gift':     r"gift ?cards?|prepaid card|steam card|apple cards?|razer gold|vanilla card",
 'crypto':   r"crypto|bitcoin|\bbtc\b|usdt|ethereum|\beth\b|coinbase|wallet address",
 'check':    r"(cash|deposit|mobile deposit|print)\w* (the |a |this |that )?(fake |fraudulent |e-?)?che(ck|que)s?|che(ck|que)s? .{0,30}(deposit|print)|sent .{0,30}\bche(ck|que)s?\b",
 'identity': r"social security|\bssn\b|driver.?s licen|\bid card|passport|date of birth|personal (information|details|info)|birth ?date|photo of .{0,20}id\b",
 'bank':     r"bank(ing)? (account|information|info|details|login)|account number|routing number|(credit|debit) card (number|info|details)|card (number|details|information)|online banking",
 'code':     r"verification code|(security|access|passcode|six|6).{0,10}\bcode\b|\botp\b|one-time (code|pass)|\bpin\b",
 'device':   r"remote (access|control|desktop)|anydesk|teamviewer|screen ?shar|(download|install)\w* .{0,40}(app|software|program)|access to .{0,25}(computer|phone|device)",
 'threat':   r"threat|arrest|lawsuit|legal action|\bsue\b|warrant|police|jail|court",
 'move':     r"whats ?app|telegram|\bsignal\b|google chat|hangouts|microsoft teams|\bteams\b|\bwire app\b|different (platform|app)|move .{0,30}(chat|conversation)",
 'vanish':   r"(stopp?ed|ceased|quit) (respond|answer|reply|communicat|all c)|disappear|vanish|went silent|blocked the victim|became unresponsive|cut off (all )?(contact|communication)|never (responded|replied|answered)|ghosted|disconnected"}
RX = {k: re.compile(v, re.I) for k, v in ASK.items()}; A = list(ASK)
VERB = re.compile(r"request|ask|demand|instruct|requir|direct|told|tell|want|need|insist|pressur|urg|convinc|offer|suggest|sent|send|provid|claim|charg|threat|guid|inform|had the victim|attempt|tried|persuad", re.I)
FREE = {'threat', 'vanish'}
def load(path):
    P = json.load(open(path, encoding='utf8')); P = [p for p in P if re.search(r'\d', p['scam_id'])]; P.sort(key=lambda p: int(re.sub(r'\D', '', p['scam_id']))); return P
fix = lambda s: (s or '').replace('\ufffd', "'")
def words(t): return ' '.join(fix(x) for x in (t['scammer_action_verbatim'], t['victim_action_verbatim']) if x)
def asks(t):
    s = fix(t['scammer_action']); v = bool(VERB.search(s)); return np.array([bool(RX[a].search(s)) and (v or a in FREE) for a in A])
def prefixes(P):
    """One row per (report, steps seen): text so far, last step, what comes later, what was already asked, the very next step."""
    R = []
    for i, p in enumerate(P):
        E = p['engagement']; S = np.array([asks(t) for t in E]); done = np.zeros(len(A), bool)
        for k in range(1, len(E)):
            w = words(E[k-1]); done = done | S[k-1] | np.array([bool(RX[a].search(w)) for a in A]); d = done.copy(); d[0] = False   # money can always be asked for again
            R.append((i, k, fix(p['initial_contact']) + ' ' + ' '.join(words(t) for t in E[:k]), w, S[k:].any(0) & ~d, d, S[k] & ~d))
    return R
