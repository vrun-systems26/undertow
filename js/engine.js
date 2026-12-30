// Finds the 100 past scam reports most like a conversation so far, and what came next in each. No network, no drawing.
export const ASKS = ['money', 'gift', 'crypto', 'check', 'identity', 'bank', 'code', 'device', 'threat', 'move', 'vanish'], NONE = 11, HOW = [1, 2, 3, 4, 5, 6, 7, 9];
const bits = m => { let c = 0; while (m) { c += m & 1; m >>= 1; } return c; };
export async function unzip(buf) { return new Uint8Array(await new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()); }
export class Engine {
  /** @param model data/model.json  @param raw unzipped data/reports.bin  @param upto only learn from reports before this one (they are in date order) */
  constructor(model, raw, upto = Infinity, { pow = 1, same = .03 } = {}) {
    this.same = same;
    this.model = model; this.stop = new Set(model.stop); this.vocab = new Map(model.words.split(' ').map((w, i) => [w, i])); this.rx = ASKS.map(a => new RegExp(model.asks[a], 'i'));
    const R = this.reports = []; let p = 0; const u16 = () => { p += 2; return raw[p - 2] | raw[p - 1] << 8; };
    while (p < raw.length) { const n = raw[p++], type = raw[p++], steps = []; for (let k = 0; k < n; k++) { const c = raw[p++], ask = u16(), seen = u16(), ids = []; let id = 0; for (let i = 0; i < c; i++) { const d = raw[p++]; id += d === 255 ? u16() : d; ids.push(id); } steps.push({ ask, seen, ids }); } R.push({ type, steps }); }
    // one row per point in a report where something could still follow
    const rows = this.rows = [], V = this.vocab.size, df = new Float64Array(V), N = Math.min(upto, R.length);
    for (let r = 0; r < N; r++) { const seen = new Set(); R[r].steps.forEach(s => s.ids.forEach(i => seen.add(i))); seen.forEach(i => df[i]++); }
    this.idf = Float32Array.from(df, d => d ? (Math.log((N + 1) / (d + 1)) + 1) ** pow : 0); const post = Array.from({ length: V }, () => []);
    for (let r = 0; r < N; r++) for (const row of this.points(r)) { let s = 0; row.set.forEach(i => s += this.idf[i] ** 2); const id = rows.length; row.set.forEach(i => post[i].push(id)); rows.push({ r, k: row.k, done: row.done, next: row.next, later: row.later, inv: 1 / Math.sqrt(s || 1) }); }
    this.post = post.map(a => Int32Array.from(a)); this.inv = Float32Array.from(rows, r => r.inv); this.score = new Float32Array(rows.length); this.count = N;
  }
  /** every point in report r: words so far, what was already asked, what came next (first new thing), everything new later */
  points(r) {
    const S = this.reports[r].steps, out = [], set = new Set(); let done = 0;
    for (let k = 1; k < S.length; k++) { S[k - 1].ids.forEach(i => set.add(i)); done |= S[k - 1].ask | S[k - 1].seen; const d = done & ~1; let next = NONE, later = 0; for (let j = k; j < S.length; j++) { const m = S[j].ask & ~d; later |= m; if (m && next === NONE) next = Engine.pick(m); } out.push({ k, set: new Set(set), done: d, next, later }); }
    return out;
  }
  // a step can ask for several things. the more specific one names it: "pay with gift cards" is gift cards, not money
  static pick(m) { for (const a of [1, 3, 2, 7, 6, 4, 5, 9, 0, 8, 10]) if (m >> a & 1) return a; return NONE; }
  read(text) { const t = text.toLowerCase().replace(/\u2019/g, "'"), set = new Set(); for (const m of t.matchAll(/[a-z][a-z']+|\$/g)) { const w = m[0].replace(/^'+|'+$/g, ''); if (!this.stop.has(w) && this.vocab.has(w)) set.add(this.vocab.get(w)); } let done = 0; this.rx.forEach((r, i) => { if (i && r.test(text)) done |= 1 << i; }); return { set, done }; }
  /** the nearest n reports, one row each, closest first */
  nearest(set, n = 100, done = 0) {
    const s = this.score.fill(0); let q = 0; for (const i of set) { const w = this.idf[i] ** 2, P = this.post[i]; q += w; for (let j = 0; j < P.length; j++) s[P[j]] += w; }
    if (!q) return []; q = 1 / Math.sqrt(q); const best = new Map(); for (let j = 0; j < s.length; j++) if (s[j]) { const v = s[j] * q * this.inv[j] + (this.same ? this.same * bits(this.rows[j].done & done) - this.same * .5 * bits((this.rows[j].done ^ done) & ~1) : 0), r = this.rows[j].r, b = best.get(r); if (!b || v > b.v) best.set(r, { v, j }); }
    return [...best.values()].sort((a, b) => b.v - a.v || a.j - b.j).slice(0, n).map(b => ({ ...this.rows[b.j], like: b.v }));
  }
  /** what came next in each of the nearest reports, leaving out what this conversation already contains */
  forecast({ set, done }, n = 100) {
    const near = this.nearest(set, n, done), count = new Array(12).fill(0), later = new Array(11).fill(0); for (const e of near) { const m = this.after(e, done); e.goes = m.next; count[m.next]++; ASKS.forEach((_, a) => later[a] += m.later >> a & 1); } return { near, count, later, words: set.size };
  }
  after(e, done) { const S = this.reports[e.r].steps, d = (e.done | done) & ~1; let next = NONE, later = 0; for (let j = e.k; j < S.length; j++) { const m = S[j].ask & ~d; later |= m; if (m && next === NONE) next = Engine.pick(m); } return { next, later }; }
}
