// node tests/rides.mjs, after python3 tools/rides.py. Each ride read back from its link, beside the ride it came from.
import { readFileSync } from "node:fs";
import assert from "node:assert/strict";
import { parse, key, newer, land } from "../site/last-spur/link.js";
import { journal, open, tally, poster, title, line } from "../site/last-spur/words.js";

const { samples, more, ground } = JSON.parse(readFileSync(new URL("../build/rides.json", import.meta.url)));
const all = [...samples.map((v) => v.slice(-2)), ...more], sorted = (s) => [...s].sort((a, b) => a - b);
let lines = 0;
for (const [link, f] of all) {
  const r = parse(link);
  assert(r, link);
  for (const k of ["seed", "x", "y", "day", "horse", "canteen", "cash", "iron", "range", "rank", "story", "dust", "won"]) assert.equal(r[k], f[k], `${k}: ${link}`);
  assert.deepEqual([...r.has].sort(), f.flags, link);
  assert.deepEqual(sorted(r.charted), f.charted, link);
  assert.deepEqual(sorted(r.known), f.known, link);
  for (const [k, day] of Object.entries(f.days)) assert.equal(r.when[k], day, `${k}: ${link}`);
  const j = journal(r), p = poster(r), said = [...j.before, ...j.days.flatMap((d) => d.lines)];
  assert(j.days.every((d, i) => d.day > 0 && d.day <= r.day && (!i || d.day > j.days[i - 1].day)), link);
  if (f.old) assert(!j.days.length && j.before.length >= r.story - (r.story === 9), link); else assert(!j.before.length, link);
  assert.equal(said.length, r.story - (r.story === 9) + r.rank + (r.gold ? 1 : 0) + r.E.dated.filter((k) => r.has.has(k)).length, link);
  assert(p.charges.length && p.charges.length <= 4 && p.sum > 0, link);
  for (const t of [...said, ...open(r).flat(), ...tally(r).flat().map(String), ...p.charges, p.head, p.kind, p.seen, p.known, p.sign, title(r), line(r)]) assert(t && !/undefined|NaN|null|\[object|=>/.test(t), `${t}: ${link}`);
  lines += said.length;
  assert.equal(parse(link.slice(0, -3)), null, link);
  const k = 2 + f.cash % (link.length - 4), other = link[k] === "7" ? "8" : "7";
  assert.equal(parse(link.slice(0, k) + other + link.slice(k + 1)), null, `a wrong letter: ${link}`);
}
for (const [seed, cells] of Object.entries(ground)) assert.deepEqual(land(+seed).map((c) => [c.kind, c.water]), cells, `the land of seed ${seed}`);
const [a, b] = [parse(all[0][0]), { ...parse(all[0][0]), day: 200, code: "later" }];
assert(newer(b, a) && !newer(a, b) && !newer(a, a) && key(a) === key(b));
console.log(`${all.length} rides of Last Spur read back, ${lines} lines of journal, and the land of ${Object.keys(ground).length} seeds`);
