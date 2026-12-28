// What a Please Go On link holds, and the game's engine, to play the case again from it.
// The please-go-on repo's tools/report.py writes the same letters and says what each bit is. The engine is that of its tools/engine.py.
import ONE from "./edition-1.js";
const EDITIONS = { 1: ONE };
const SAFE = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_";
const SHORT = "WHAT ABOUT THE TELL ME YOU I WHO WHERE WAS IS AND THAT KNOW SAID WHY".split(" ");
const CHECK = 0xA5, TOP = 7, SENTENCE = 0, TRUST = 1, TOGETHER = 2, RULE = 3;
const clamp = (t) => Math.max(0, Math.min(TOP, t));

// ---------------------------------------------------------------- the engine
const start = (b) => ({ held: new Set(b.start), flags: new Set(), trust: b.witnesses.map((w) => w.trust), act: 1, ending: null });
function meets(need, st, trust) {
  return (need || []).every((c) => {
    const m = /^(trust|act)(>=|<=|<|>|=)(\d+)$/.exec(c);
    if (!m) return c[0] === "!" ? !st.flags.has(c.slice(1)) : st.flags.has(c);
    const v = m[1] === "trust" ? trust : st.act, n = +m[3];
    return { ">=": v >= n, "<=": v <= n, "<": v < n, ">": v > n, "=": v === n }[m[2]];
  });
}
function match(pattern, words) {            // the words in each gap, or null. A gap takes as few as it can, from the left
  const el = pattern.split(" ");
  const go = (i, j, caps) => {
    if (i === el.length) return j === words.length ? caps : null;
    if (el[i] !== "*" && el[i] !== "+") return j < words.length && el[i].replace(/[()]/g, "").split("|").includes(words[j]) ? go(i + 1, j + 1, caps) : null;
    for (let k = j + (el[i] === "+" ? 1 : 0); k <= words.length; k++) { const r = go(i + 1, k, [...caps, words.slice(j, k)]); if (r) return r; }
    return null;
  };
  return go(0, 0, []);
}
function mood(w, words, trust) {            // trust after the words alone
  const down = trust < w.guard && words.some((x) => w.hard.includes(x)) ? 1 : 0, up = words.some((x) => w.calm.includes(x)) ? 1 : 0;
  return clamp(trust + up - down);
}
function choose(w, words, st, trust) {
  const rank = (k) => w.rules.find((r) => r.key.includes(k)).rank || 0;
  const keys = [...new Set(words)].filter((x) => w.rules.some((r) => r.key.includes(x))).map((k, i) => [k, rank(k), i]).sort((a, b) => b[1] - a[1] || a[2] - b[2]);
  for (const [k] of keys) for (const r of w.rules) if (r.key.includes(k) && meets(r.need, st, trust)) {
    const caps = r.all ? (r.all.every((s) => s.some((x) => words.includes(x))) ? [] : null) : match(r.match, words);
    if (caps) return { rule: r, caps };
  }
  return null;
}
function fill(b, say, caps) {
  if (!/\{\d\}/.test(say)) return say;
  return say.replace(/\{(\d)\}/g, (_, n) => (caps[n - 1] || []).map((x) => b.reflect[x] || x).join(" ")).replace(/ +/g, " ").trim().replace(/(\w) ([?.,!])/g, "$1$2");
}
// One turning point, said to the game. Changes the state and gives what came of it, or null if the game would not have it so.
function say(b, st, t) {
  if (st.ending) return null;
  const w = b.witnesses[t.w], was = st.trust[t.w];
  if (t.kind === TOGETHER) { st.trust[t.w] = t.trust; return { ...t, was, now: t.trust, taught: [], found: [] }; }
  if (t.kind === TRUST) {
    if (!st.held.has(t.word)) return null;
    st.trust[t.w] = mood(w, [t.word], was);
    return { ...t, was, now: st.trust[t.w], taught: [], found: [] };
  }
  let got, trust = was;
  if (t.kind === SENTENCE) {
    if (!t.words.every((x) => st.held.has(x))) return null;
    trust = mood(w, t.words, was);
    got = choose(w, t.words, st, trust);
  } else {
    const r = w.rules[t.rule];
    if (r && meets(r.need, st, trust) && r.key.some((k) => st.held.has(k))) got = { rule: r, caps: [] };
  }
  if (!got) return { ...t, was, now: st.trust[t.w] = trust, taught: [], found: [], reply: "" };
  const r = got.rule, taught = (r.teach || []).filter((x) => !st.held.has(x)), found = (r.set || []).filter((x) => !st.flags.has(x)), act = r.act && r.act !== st.act ? r.act : 0;
  st.trust[t.w] = "to" in r ? r.to : clamp(trust + (r.trust || 0));
  taught.forEach((x) => st.held.add(x));
  found.forEach((x) => st.flags.add(x));
  (r.clear || []).forEach((x) => st.flags.delete(x));
  if (r.act) st.act = r.act;
  if (r.ending) st.ending = r.ending;
  return { ...t, was, now: st.trust[t.w], taught, found, act, rule: r, ending: r.ending || null, reply: fill(b, r.say[t.turn % r.say.length], got.caps), whole: t.turn < r.say.length };
}
function play(b, turns) {
  const st = start(b), steps = [];
  for (const t of turns) { const got = say(b, st, t); if (!got) return null; steps.push({ ...got, all: [...st.trust] }); }
  return { ...st, steps };
}

// The questions the case could not have closed without: take out each turning point the same ending can do without, from the last back, until none can go.
function needed(b, turns, ending) {
  let keep = turns.map((_, i) => i), went = true;
  while (went) {
    went = false;
    for (let k = keep.length - 2; k >= 0; k--) {
      const less = keep.filter((_, i) => i !== k), r = play(b, less.map((i) => turns[i]));
      if (r && r.ending === ending) { keep = less; went = true; }
    }
  }
  return new Set(keep);
}

// ---------------------------------------------------------------- the letters
export function parse(link) {               // the report, or null if it is not a whole one
  if (!/^D[\w-]{12,130}$/.test(link)) return null;
  const all = [...link.slice(1)].map((c) => SAFE.indexOf(c).toString(2).padStart(6, "0")).join(""), size = all.length >> 3, bytes = Array.from({ length: size }, (_, i) => parseInt(all.slice(i * 8, i * 8 + 8), 2));
  if (all.length - size * 8 > 5 || +all.slice(size * 8) || (CHECK + bytes.slice(0, -1).reduce((a, v) => a + v, 0) & 255) !== bytes[size - 1]) return null;
  const bits = all.slice(0, size * 8 - 8), books = EDITIONS[bytes[0]];
  let at = 8, over = false;
  const take = (n) => { if (at + n > bits.length) over = true; at += n; return parseInt(bits.slice(at - n, at), 2) || 0; };
  const b = books && books[take(2)];
  if (!b) return null;
  const signs = !!Object.keys(b.signs).length, short = SHORT.filter((x) => b.words.includes(x)).slice(0, 16), wide = (b.words.length - 1).toString(2).length;
  const word = () => (signs ? b.words[take(4)] : take(1) ? b.words[take(wide)] : short[take(4)]);
  const gaps = !!take(1), many = take(6), asked = b.witnesses.map(() => take(8)), turns = [];
  for (let i = 0; i < many && !over; i++) {
    const t = { gap: 0 };
    if (gaps) { let g; do { g = take(3); t.gap += g; } while (g === 7 && !over); }
    t.kind = take(2);
    t.w = take(2);
    if (t.kind === SENTENCE) { t.words = Array.from({ length: take(3) + 1 }, word); t.turn = take(2); }
    else if (t.kind === TRUST) t.word = word();
    else if (t.kind === TOGETHER) t.trust = take(3);
    else { t.rule = take(6); t.turn = take(2); }
    if (t.words && t.words.some((x) => !x) || t.kind === TRUST && !t.word || !b.witnesses[t.w]) return null;
    turns.push(t);
  }
  if (over || bits.length - at > 7 || +bits.slice(at)) return null;
  const r = play(b, turns), total = asked.reduce((a, v) => a + v, 0);
  if (!r || !r.ending) return null;
  // Every turning point changed something, and the questions add up. A misread letter seldom gets past both.
  if (r.steps.some((v, i) => (v.kind === TRUST || v.kind === TOGETHER ? v.kind === TRUST && v.was === v.now : !v.reply || !v.whole || !v.taught.length && !v.found.length && !v.act && !v.ending && v.was === v.now) || turns.slice(0, i + 1).filter((t) => t.w === v.w).length > asked[v.w])) return null;
  if (gaps && !asked.includes(255) && turns.reduce((a, t) => a + t.gap + 1, 0) !== total) return null;
  let n = 0;
  const keys = needed(b, turns, r.ending);
  r.steps.forEach((v, i) => { n += gaps ? v.gap + 1 : 1; v.at = n; v.key = keys.has(i); });
  return { code: link, edition: bytes[0], book: b, signs, gaps, asked, total: Math.max(total, n), more: asked.includes(255), ...r, end: b.endings[r.ending], fewest: b.endings[r.ending].fewest };
}
export const key = (r) => r.code;
export { SENTENCE, TRUST, TOGETHER, RULE };
