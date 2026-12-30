// node tests/lines.mjs, after python3 tools/lines.py. The page's reading of each link beside the game it came from, and what the page works out for itself beside the game's own sums.
import { readFileSync } from "node:fs";
import assert from "node:assert/strict";
import { parse, key, rank, badges, CLOSED, SOLD } from "../site/junction/link.js";
const { samples, more } = JSON.parse(readFileSync(new URL("../build/lines.json", import.meta.url))), all = [...samples, ...more], sum = (l) => l.reduce((a, b) => a + b, 0);
const near = (a, b, by, what) => assert(Math.abs(a - b) <= by, `${what}: ${a} for ${b}`), ends = {};
let longest = 0, worst = 0, seasons = 0;
for (const [link, f, seed] of all) {
  const r = parse(link), name = `game ${seed}`;
  assert(r, `${name} is not read`);
  longest = Math.max(longest, link.length); ends[f.over] = (ends[f.over] || 0) + 1;
  // the numbers the page reads or works out that must be the game's own, to the dollar
  assert.deepEqual([r.level, r.over, r.seasons, r.cash, r.debt, r.worth, r.total, r.coal, r.broke, r.serviced, r.mended, r.cleared], [f.level, f.over, f.seasons, f.cash, f.debt, f.worth, f.total, f.coal, !!f.broke, f.serviced, f.mended, f.cleared], name);
  assert.deepEqual([r.opened, r.bought, r.parted, r.trips], [f.opened, f.bought, f.parted, f.trips], name);
  assert.deepEqual([r.short, r.first], [f.shorts.length, f.shorts.length ? f.shorts[0] + 1 : 0], name);
  assert.equal(rank(r), Math.min(5, f.rank), name);
  assert.deepEqual(badges(r).map((b) => b.toUpperCase()), f.badges, name);
  assert.equal(r.interest, sum(f.bills) - r.dues - r.upkeep - r.wages, `${name}: the interest`);
  // the numbers that are rounded in the link
  r.by.forEach((s, i) => {
    near(s.took, f.takings[i], f.takings[i] < 3150 ? 50 : 125, `${name}, takings of season ${i}`);
    if (r.left < 2 || s.known) assert.deepEqual(s.engines, f.fleet[i], `${name}, the engines of season ${i}`);
    if (!s.part && r.left < 2) { worst = Math.max(worst, Math.abs(s.costs - f.bills[i])); seasons++; }
  });
  r.sold.forEach((row, p) => row.forEach((v, g) => near(v, f.sold[p][g], f.sold[p][g] < 12750 ? 50 : 150, `${name}, ${g} sold at ${p}`)));
  r.glut.forEach((v, p) => near(v, f.dear[p], 100, `${name}, the glut at ${p}`));
  r.wagons.forEach((v, g) => near(v, f.wagons[g], 2, `${name}, wagons of ${g}`));
  r.stood.forEach((v, t) => near(v, f.waits[t], 3, `${name}, weeks stood on ${t}`));
  r.stuck.forEach((v, t) => near(v, Math.min(127, f.stuck[t]), 1, `${name}, weeks stuck on ${t}`));
  for (const b of r.books) { const [cash, debt] = f.ends[b.season]; near(b.cash, cash, cash < 6300 ? 100 : 900, `${name}, cash`); near(b.debt, debt, 200, `${name}, debt`); }
  r.years.forEach((y, i) => { const [broke, washed, stood] = f.years[i]; assert.deepEqual([y.broke, y.washed], [Math.min(3, broke), Math.min(3, washed)], name); if (y.stood !== null) near(y.stood, stood, 7, `${name}, weeks stood in year ${i}`); });
  // what each track took is every sale shared out once, and what they were charged is what was paid
  near(sum(r.lines.map((v) => v?.took || 0)), sum(f.sold.flat()), 1500, `${name}: the tracks' takings`);
  near(sum(r.lines.map((v) => v?.coal || 0)), f.coal, 1, `${name}: the tracks' coal`);
  if (r.left < 2) assert.equal(sum(r.lines.map((v) => v?.wages || 0)), r.wages, name);
  assert.equal(parse(link.slice(0, -1)), null);
  const k = 5 + (f.seasons % (link.length - 8)), other = link[k] === "7" ? "8" : "7";
  assert(parse(link.slice(0, k) + other + link.slice(k + 1)) === null, `a wrong letter: ${name}`);
}
assert.equal(new Set(all.map(([l]) => key(parse(l)))).size, all.length);
assert(ends[CLOSED] && ends[1] && ends[SOLD]);
console.log(`${all.length} games of Junction read back, ${seasons} seasons. Endings:`, ends, `The longest link is ${longest} letters. A season's bills are within $${worst}.`);
