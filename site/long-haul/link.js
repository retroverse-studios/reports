// What a Long Haul link holds, and the names of the worlds, which its seed gives.
// The long-haul repo's rom/tools/report.py writes the same letters and says what each bit is.
import ONE from "./edition-1.js";
const EDITIONS = { 1: ONE };
const SAFE = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_", CHECK = 0xA5, UNIT = 8, START = 0xACE1;
export const W = 16, GOODS = 5, JOBS = 5, FOUND = 6, FUEL = 7, REPAIR = 8, UPGRADE = 9, PAID = 10;
export const ENDINGS = ["FLYING", "SEALED", "OPENED", "STRANDED", "DESTROYED"], UPS = [["tank", 1], ["hold", 1], ["shield", 2], ["gun", 2], ["drive", 2], ["scanner", 1]];
export const code = ([x, y]) => `${"ABCDEFGHIJKLMNOP"[x]}-${y + 1}`;

// ---------------------------------------------------------------- the galaxy, as model/galaxy.py and model/rng.py make it
const step = (s) => (s >> 1) ^ (s & 1 ? 0xB400 : 0);
function mix(...vals) {
  let s = START;
  for (const v of vals) for (const byte of [v & 255, v >> 8 & 255]) {
    s ^= byte;
    for (let i = 0; i < 8; i++) s = step(s);
    s = s || START;
  }
  return s;
}
function called(E, h) {
  let n = "";
  for (let i = 0; i < 2 + (h & 1); i++) { const syl = E.syllables[h >> (1 + 5 * i) & 31]; if (n.length + syl.length <= 8) n += syl; }
  return n;
}
// Every quadrant, [y][x]: its star, and its worlds' names in the order the cartridge counts them.
export function galaxy(E, seed) {
  let s = seed || START;
  const blind = new Set(E.blind.map(String)), written = new Map(E.written.map((w) => [`${w[0]},${w[1]}`, w])), out = [];
  for (let y = 0; y < W; y++) {
    out.push([]);
    for (let x = 0; x < W; x++) {
      for (let i = 0; i < 8; i++) s = step(s);
      const dark = blind.has(`${x},${y}`), w = written.get(`${x},${y}`), worlds = [];
      if (!dark) for (let i = 0; i < (s >> 2 & 3); i++) worlds.push(called(E, mix(seed, y * W + x, i) >> 3));
      if (w) worlds.unshift(w[2]);
      out[y].push({ star: s & 3, blind: dark, written: !!w, worlds: worlds.slice(0, 3) });
    }
  }
  return out;
}

// ---------------------------------------------------------------- the letters
const unfloat = (v, m) => { const e = v >> m, n = v & (1 << m) - 1; return e ? (n + (1 << m)) * 2 ** (e - 1) : n; };

export function parse(link) {               // the report, or null if it is not a whole one
  if (!/^H[\w-]+$/.test(link)) return null;
  const data = ([...link.slice(1)].map((c) => SAFE.indexOf(c).toString(2).padStart(6, "0")).join("").match(/.{8}/g) || []).map((v) => parseInt(v, 2)), last = data.pop();
  if (data.length < 29 || (CHECK + data.reduce((a, b) => a + b, 0) & 255) !== last) return null;
  const bits = data.map((b) => b.toString(2).padStart(8, "0")).join("");
  let at = 0, short = false;
  const n = (k) => { const t = bits.slice(at, at + k); at += k; if (t.length < k) { short = true; return 0; } return parseInt(t, 2); };
  const edition = n(3), E = EDITIONS[edition];
  if (!E) return null;
  const r = { code: link, edition, E, loaded: !!n(1), left: n(4), ending: ENDINGS[n(3)], number: n(8), seed: n(16), day: n(11), credit: n(16), xp: n(9) };
  r.up = Object.fromEntries(UPS.map(([k, b]) => [k, n(b)]));
  Object.assign(r, { steps: n(7), beacons: n(6), charted: n(8), day0: 1, credit0: E.credit });
  if (r.loaded) { r.day0 = n(11); r.credit0 = n(16); }
  r.basis = unfloat(n(10), 6);
  r.total = [...Array.from({ length: GOODS }, () => (n(1) ? -1 : 1) * unfloat(n(10), 6)), ...Array.from({ length: 6 }, () => unfloat(n(10), 6))];
  r.count = n(8);
  r.stops = Array.from({ length: n(6) }, () => {
    const q = n(8), t = { at: [q & 15, q >> 4], world: null, what: null, made: 0 };
    if (n(1)) t.world = n(2);
    if (n(1)) { t.what = n(3); t.made = (n(1) ? -1 : 1) * unfloat(n(6), 3) * UNIT; }
    return t;
  });
  if (short || !r.ending || !r.seed || !r.stops.length || r.stops.length > r.count) return null;
  r.sky = galaxy(E, r.seed);
  for (const t of r.stops) {
    const q = r.sky[t.at[1]][t.at[0]];
    t.name = t.world === null ? null : q.worlds[t.world];
    if (t.name === undefined || t.what > FOUND) return null;
  }
  return r;
}
// The same voyage, however often its code is scanned and however much further it has gone: the last one saved takes its place.
export const key = (r) => `${r.seed}-${r.number}${r.loaded ? `-${r.day0}` : ""}`;
