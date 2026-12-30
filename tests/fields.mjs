// node tests/fields.mjs, after python3 tools/fields.py. The page's reading of each link beside the game it came from, and what the page works out for itself beside the game's own sums.
import { readFileSync } from "node:fs";
import assert from "node:assert/strict";
import { parse, key, rank, badges, SOLD, CLOSED } from "../site/airfield/link.js";

const { samples, more } = JSON.parse(readFileSync(new URL("../build/fields.json", import.meta.url)));
const all = [...samples, ...more], ends = {}, extra = [], sum = (l) => l.reduce((a, b) => a + b, 0);
let seasons = 0, worst = 0, longest = 0;
for (const [link, f] of all) {
  const r = parse(link), name = `${f.seasons} seasons ${link}`, near = (a, b, by, what) => assert(Math.abs(a - b) <= by, `${name}: ${what}, ${a} for ${b}`);
  assert(r, name);
  ends[r.over] = (ends[r.over] || 0) + 1; longest = Math.max(longest, link.length);
  assert.deepEqual([r.level, r.over, r.seasons, r.cash, r.debt, r.worth, r.name, r.short, r.first], [f.level, f.over, f.seasons, f.cash, f.debt, f.worth, f.name, f.shorts.length, f.shorts.length ? f.shorts[0] + 1 : 0], name);
  assert.deepEqual([r.kinds, r.sold, r.hand, r.bought, r.repairs, r.lots, r.rents, r.full], [f.kinds, f.sold, f.hand, f.bought, f.repairs, f.lots, f.hangars, f.full], name);
  assert.deepEqual([r.end.places, r.end.hangars, r.end.tank, r.end.runway], f.end, name);
  assert.equal(rank(r), f.rank, `${name}: the rank`);
  assert.deepEqual(badges(r), f.badges.map((b) => b[0] + b.slice(1).toLowerCase()), `${name}: the badges`);
  assert.equal(r.total, sum(f.takings), `${name}: what came in`);
  assert.deepEqual(r.by.flatMap((s) => s.built.map((k) => [s.season, k])), f.built, name);
  assert.deepEqual(r.by.map((s) => +s.hand), f.helped, name);
  r.by.forEach((s, i) => { near(s.took, f.takings[i], f.takings[i] < 3150 ? 50 : 150, `takings of season ${i}`); if (!s.part) { worst = Math.max(worst, Math.abs(s.costs - f.bills[i])); seasons++; } });
  r.spots.forEach((v, i) => near(v, f.spots[i], i ? 50 : 250, "a place"));
  r.sheds.forEach((v, i) => near(v, f.sheds[i], 50, "a hangar"));
  for (const b of r.books) { const [cash, debt] = f.ends[b.season]; near(b.cash, cash, cash < 6300 ? 100 : 650, "cash"); near(b.debt, debt, 200, "debt"); }
  r.years.forEach((y, i) => { const [landed, full, grass, lost] = f.years[i]; assert.equal(y.landed, landed, name); near(y.full, full, full > 191 ? 60 : 8, "no room"); near(y.grass, grass, grass < 2 ? 0 : 2 ** Math.floor(Math.log2(grass)), "grass"); near(y.lost, lost, 3, "lost"); });
  assert.deepEqual([sum(r.years.map((y) => y.full)), sum(r.years.map((y) => y.lost)), sum(r.years.map((y) => y.landed))], [f.full, f.lost, sum(f.kinds)], `${name}: the years do not add up to the game`);
  if (f.grass < 128) assert.equal(sum(r.years.map((y) => y.grass)), f.grass, name);
  // the interest is what is left when all the rest is known: the hand's next wage is in it if the bank came while he was hired
  const real = sum(f.bills) - r.lease - r.upkeep - (r.wages - 250 * hiredFresh(f));
  assert(r.interest >= 0 && Math.abs(r.interest - real) <= 1, `${name}: interest ${r.interest} for ${real}`);
  // what a bigger plane brings in over a light one, beside what it did
  const each = f.brought.map((v, k) => v / Math.max(1, f.kinds[k]));
  for (const v of r.paid) if (v.what === 3 && f.kinds[v.n] > 60 && f.kinds[0] > 60) extra.push(v.took / (f.kinds[v.n] * (each[v.n] - each[0])) - 1);
  assert.equal(parse(link.slice(0, -1)), null);
  const k = 5 + (f.seasons % (link.length - 8)), other = link[k] === "7" ? "8" : "7";
  assert(parse(link.slice(0, k) + other + link.slice(k + 1)) === null, `a wrong letter: ${name}`);
}
function hiredFresh(f) { return f.fresh; }
assert.equal(new Set(all.map(([l]) => key(parse(l)))).size, all.length);
assert(ends[CLOSED] && ends[1] && ends[SOLD]);
const mid = extra.map(Math.abs).sort((a, b) => a - b), at = (q) => Math.round(mid[Math.floor(mid.length * q)] * 100);
console.log(`${all.length} games of Airfield read back, ${seasons} seasons. Endings:`, ends, `The longest link is ${longest} letters. A season's bills are within $${worst}. What a runway brought in is out by ${at(.5)}% in the middle case and ${at(.95)}% in the worst twentieth.`);
