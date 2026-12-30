// node tests/roads.mjs, after python3 tools/roads.py. The page's reading of each link beside the game it came from, and what the page works out for itself beside the game's own sums.
import { readFileSync } from "node:fs";
import assert from "node:assert/strict";
import { parse, key, rank, badges, CLOSED, SOLD } from "../site/roadside/link.js";
const { samples, more } = JSON.parse(readFileSync(new URL("../build/roads.json", import.meta.url))), all = [...samples, ...more], sum = (l) => l.reduce((a, b) => a + b, 0);
const near = (a, b, by, what) => assert(Math.abs(a - b) <= by, `${what}: ${a} for ${b}`), ends = {}, lefts = {};
const few = (v) => (v < 16 ? 0 : 8);                                          // how far a small count of cars may be out
let longest = 0, worst = 0, seasons = 0, told = 0;
for (const [link, f, seed] of all) {
  const r = parse(link), name = `game ${seed ?? link.slice(0, 12)}`;
  assert(r, `${name} is not read`);
  longest = Math.max(longest, link.length); ends[f.over] = (ends[f.over] || 0) + 1; lefts[r.left] = (lefts[r.left] || 0) + 1;
  // the numbers the page reads or works out that must be the game's own, to the dollar
  assert.deepEqual([r.level, r.over, r.seasons, r.cash, r.debt, r.worth, r.name, r.total, r.restock, r.full, r.exit], [f.level, f.over, f.seasons, f.cash, f.debt, f.worth, f.name, f.total, f.restock, f.full, f.exit], name);
  assert.deepEqual(r.boards, f.boards, name);
  assert.deepEqual([r.short, r.first], [f.shorts.length, f.shorts.length ? f.shorts[0] + 1 : 0], name);
  assert.equal(rank(r), Math.min(5, f.rank), name);
  assert.deepEqual(badges(r).map((b) => b.toUpperCase()), f.badges, name);
  // what stands at the end, from the notes of what was built, is what stood on the game's own lots
  const stands = Array(12).fill(6); r.stands.forEach((b) => { stands[b.lot] = b.kind; });
  assert.deepEqual(stands, f.stands, `${name}: the street at the end`);
  // every building, one by one
  const want = f.buildings.map((b, i) => [b, i]).sort(([a, i], [b, j]) => a.lot - b.lot || i - j).map(([b]) => b).filter((b, i, l) => r.left < 3 || l[i + 1]?.lot !== b.lot);
  assert.equal(r.buildings.length, want.length, name);
  assert.equal(r.untold.number, r.left < 3 ? 0 : f.buildings.length - want.length, name);
  const wage = r.R.kinds.map((k) => k[6]), keep = r.R.kinds.map((k) => k[7]), whole = r.over === SOLD ? f.seasons - 1 : f.seasons;
  r.buildings.forEach((b, i) => {
    const w = want[i], what = `${name}, the ${w.kind} on lot ${w.lot}`; told++;
    assert.deepEqual([b.lot, b.kind, b.built, b.gone, b.paid], [w.lot, w.kind, w.built, w.gone, w.hands.length], what);
    near(b.served, w.served, r.left < 3 ? 2 : 4, `${what}, cars`); near(b.second, w.second, r.left < 3 ? Math.max(4, w.second - 504) : Math.max(8, w.second - 496), `${what}, second stops`); near(b.gaveUp, w.gave_up, w.gave_up > 264 ? w.gave_up - 256 : few(w.gave_up), `${what}, gave up`);
    if (b.own !== null) near(b.own * w.served, w.own, w.served / 32 + 1, `${what}, by the keeper himself`);
    if (w.hands.length && r.left < 3) assert.equal(b.since, w.hands[0], what);
    assert.equal(b.upkeep, keep[w.kind] * ((w.gone ?? whole) - w.built), what);
  });
  if (r.left < 3) assert.equal(r.wages, sum(f.buildings.map((b) => b.hands.length * wage[b.kind])), `${name}: wages`);
  // the interest is what is left over: it must be what the game's bills come to when all the rest is taken away
  const paid = sum(f.buildings.map((b) => (b.gone === null ? 0 : b.hands.filter((s) => s === b.gone).length * wage[b.kind])));       // hands paid off as a building came down are in no season's bill
  assert.equal(r.interest, sum(f.bills) - r.rates - r.wages - r.upkeep - r.boardsUpkeep - r.untold.ran + paid, `${name}: the interest`);
  r.soldOut.forEach((v, k) => near(v, f.soldOut[k], f.soldOut[k] > 264 ? f.soldOut[k] - 256 : few(f.soldOut[k]), `${name}, sold out of ${k}`));
  near(r.busy, f.busy, 20, `${name}, busy`); near(r.noneHere, f.noneHere, Math.max(20, f.noneHere - 5080), `${name}, none here`); near(r.rounds, f.rounds, 8, `${name}, times restocked`);
  if (r.took) r.took.forEach((v, i) => near(v, f.takings[i], f.takings[i] < 6300 ? 100 : 400, `${name}, takings of season ${i}`));
  else r.tookYears.forEach((v, i) => near(v, sum(f.takings.slice(4 * i, 4 * i + 4)), 400, `${name}, takings of year ${i}`));
  r.by.forEach((s, i) => { if (s.part || r.left === 3) return; const steady = r.buildings.every((b) => b.every !== false && (b.gone === null || b.gone !== i)); if (steady) { worst = Math.max(worst, Math.abs(s.costs - f.bills[i])); seasons++; } });
  for (const b of r.books) { const [cash, debt, good] = f.ends[b.season]; near(b.cash, cash, cash < 6300 ? 100 : 1500, `${name}, cash`); near(b.debt, debt, Math.max(200, debt - 12400), `${name}, debt`); near(b.name, good, 3, `${name}, the town's name`); }
  // what the buildings took is what the town took, but for a car or two at each
  if (r.left < 3) near(sum(r.buildings.map((b) => b.took)), f.total, sum(want.map((b) => 2 * r.R.kinds[b.kind][3])), `${name}: the buildings' takings`);
  assert.equal(parse(link.slice(0, -1)), null);
  const k = 5 + (f.seasons % (link.length - 8)), other = link[k] === "7" ? "8" : "7";
  assert(parse(link.slice(0, k) + other + link.slice(k + 1)) === null, `a wrong letter: ${name}`);
}
assert.equal(new Set(all.map(([l]) => key(parse(l)))).size, all.length);
assert(ends[CLOSED] && ends[1] && ends[SOLD]);
console.log(`${all.length} games of Roadside read back, ${told} buildings. Endings:`, ends, "Left out:", lefts, `The longest link is ${longest} letters. A season's bills are within $${worst}, in ${seasons} seasons.`);
