// What a Last Lamp Down link holds. The lamp-down repo's tools/report.py writes the same letters and says what each byte is.
import ONE from "./edition-1.js";
const EDITIONS = { 1: ONE };
const LETTERS = "0123456789ABCDEFGHIJKLMNOPQRSTUV";

function bytes(link) {                      // the edition's number and the bytes after it, or null
  if (!/^O[0-9A-V]{8,}$/.test(link)) return null;
  const vals = [...link.slice(1)].map((c) => LETTERS.indexOf(c)), sum = vals.pop();
  if (vals.reduce((c, v) => (c * 5 + v) & 31, 0) !== sum) return null;
  const bits = vals.map((v) => v.toString(2).padStart(5, "0")).join("");
  return (bits.match(/.{8}/g) || []).map((b) => parseInt(b, 2));
}
const words = (b) => b.reduce((out, v, i) => (i & 1 ? out : [...out, v + 256 * b[i + 1]]), []);      // the console keeps the low byte first
const bit = (n, i) => !!(n >> i & 1);
const sum = (list) => list.reduce((a, b) => a + b, 0);

export function parse(link) {
  const all = bytes(link), E = all && EDITIONS[all[0]];
  if (!E || all.length !== 1 + sum(E.parts.map((p) => p[1]))) return null;
  const raw = {};
  let at = 1;
  for (const [name, n] of E.parts) { raw[name] = all.slice(at, at + n); at += n; }
  if (raw.tools.some((v) => v > 3) || raw.ups.some((v) => v > 3)) return null;
  const time = words(raw.time), gain = words(raw.gain), burn = words(raw.burn), fires = words(raw.fires), when = words(raw.upt), one = (k) => words(raw[k])[0];
  const r = {
    code: link, E, tools: raw.tools, bank: one("bank"), gentle: !!raw.gentle[0], resumed: !!raw.resumed[0],
    swings: one("swings"), hits: one("hits"), flares: raw.flares, lostAll: one("lost"), found: one("found"), heals: raw.heals[0],
    caches: E.strata.flatMap((_, s) => [0, 1, 2].map((k) => bit(raw.caches[0] + 256 * raw.caches[1], s * 3 + k))),
    strata: E.strata.map((s, i) => ({ ...s, n: i + 1, lit: bit(raw.lit[0], i), verse: bit(raw.verses[0], i), time: time[i], falls: raw.deaths[i], kills: raw.kills[i], gain: gain[i], burn: burn[i], hurt: raw.hurt[i], trips: raw.trips[i], at: fires[i] })),
    bought: raw.ups.map((v, i) => ({ tool: v - 1, at: when[i] })).filter((b) => b.tool >= 0),
  };
  const step = [0, 0, 0];
  const all3 = r.bought.reduce((n, b) => { n[b.tool]++; return n; }, [0, 0, 0]);
  for (const b of r.bought) b.step = r.tools[b.tool] - all3[b.tool] + ++step[b.tool];      // after a code, some steps were bought before the ledger began
  if (r.bought.some((b) => b.step < 1 || b.step > 3)) return null;
  for (const b of r.bought) b.cost = E.price[b.step - 1];
  const of = (k) => sum(r.strata.map((s) => s[k]));
  Object.assign(r, { time: of("time"), falls: of("falls"), kills: of("kills"), gain: of("gain"), burn: of("burn"), hurt: of("hurt"), trips: of("trips"), lit: r.strata.filter((s) => s.lit).length, verses: r.strata.filter((s) => s.verse).length, opened: r.caches.filter(Boolean).length });
  // where the cinders went. What a furnace lit before a code was fed is not in this ledger.
  r.fed = sum(r.strata.filter((s) => s.lit && (!r.resumed || s.at)).map((s) => s.fire));
  r.tooled = sum(r.bought.map((b) => b.cost));
  r.flared = sum(r.flares) * E.flare;
  r.healed = r.heals * E.heal;
  r.lost = Math.max(0, r.lostAll);
  return r;
}
export const key = (r) => r.code;          // no two games go the same way, second for second
