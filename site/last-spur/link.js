// What a Last Spur link holds: a ride through the Cinder Basin, and the day of each thing done on it.
// The last-spur repo's rom/tools/report.py makes the same letters and says what each byte is.
import ONE from "./edition-1.js";
const EDITIONS = { 1: ONE };
const LETTERS = "0123456789ABCDEFGHIJKLMNOPQRSTUV";
export const RANKS = ["Drifter", "Hand", "Gun", "Name", "Legend"], NEVER = 0, BEFORE = 255;
export const fmt = (x, y) => `${"ABCDEFGHIJKLMNOP"[x]}-${y + 1}`;

function read(link) {                       // the bytes the letters say, or null
  if (!/^S[0-9A-V]{20,}$/.test(link)) return null;
  const vals = [...link.slice(1)].map((c) => LETTERS.indexOf(c)), last = vals.pop();
  if (vals.reduce((a, v) => a * 5 + v & 31, 0) !== last) return null;
  const bits = vals.map((v) => v.toString(2).padStart(5, "0")).join(""), bytes = bits.match(/.{8}/g).map((b) => parseInt(b, 2)), E = EDITIONS[bytes[0]];
  if (!E || bytes.length !== 1 + E.parts.reduce((a, p) => a + p[1], 0) || /1/.test(bits.slice(bytes.length * 8))) return null;
  const d = { E };
  let at = 1;
  for (const [name, n] of E.parts) { d[name] = bytes.slice(at, at + n); at += n; }
  return d;
}

export function parse(link) {
  const d = read(link);
  if (!d) return null;
  const E = d.E, two = (v) => v[0] + 256 * v[1], bit = (v, i) => !!(v[i >> 3] >> (i & 7) & 1), high = (v, i) => !!(v[i >> 3] << (i & 7) & 128);      // the cartridge keeps its map the other way round
  const r = { code: link, E, seed: two(d.seed), x: d.at[0], y: d.at[1], day: d.day[0], horse: d.gear[0] & 15, canteen: d.gear[0] >> 4, id: d.id[0], cash: two(d.cash), iron: d.rep[0] & 15, range: d.rep[0] >> 4,
    xp: d.xp[0], rank: d.rank[0], story: d.story[0], dust: d.dust[0], nan: d.nan[0], won: d.won[0], lost: d.lost[0], falls: d.falls[0], jobs: d.jobs[0], rich: Math.max(two(d.rich), two(d.cash)), gold: d.gold[0] };
  if (r.x > 15 || r.y > 15 || r.rank > 4 || r.story > 9 || r.iron > 3 || r.range > 3 || r.horse > 3 || r.canteen > 3) return null;
  r.tools = E.tools.filter((_, i) => d.tools[0] >> i & 1);
  r.has = new Set(E.flags.filter((_, i) => bit(d.flags, i)));
  r.when = Object.fromEntries(E.dated.map((f, i) => [f, d.days[i]]));
  r.steps = d.steps;
  r.ranks = d.ranks;
  r.charted = new Set([...Array(256).keys()].filter((i) => high(d.charted, i)));
  r.known = new Set(E.places.map((_, i) => i).filter((i) => high(d.known, i)));
  r.towns = E.places.filter((p, i) => i < 7 && r.charted.has(p.y * 16 + p.x)).length;
  return r;
}
export const key = (r) => `${r.id}-${r.seed}`;      // the game gives itself a number when it starts
export const newer = (r, was) => r.day > was.day || (r.day === was.day && r.code !== was.code);

// The country is not in the link. It grows from the seed, a square at a time, as it does on the cartridge.
export function land(seed) {
  let s = seed || 0xACE1;
  const out = [];
  for (let i = 0; i < 256; i++) {
    for (let k = 0; k < 8; k++) s = s >> 1 ^ (s & 1 ? 0xB400 : 0);
    const lo = s & 255, y = i >> 4, wet = lo >> 4 & 7;
    if (y < 4) { out.push({ kind: "alkali", water: false }); continue; }
    const kind = (y < 7 ? ["alkali", "canyon", "prairie", "pine"] : ["prairie", "canyon", "prairie", "pine"])[lo & 3];
    out.push({ kind, water: kind !== "alkali" && wet >= 4 });
  }
  return out;
}
