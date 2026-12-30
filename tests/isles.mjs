// node tests/isles.mjs, after python3 tools/isles.py. The page's reading of each link beside the game it came from, and what the page works out for itself beside the game's own sums.
import { readFileSync } from "node:fs";
import assert from "node:assert/strict";
import { parse, key, rank, badges } from "../site/island/link.js";
const { samples, more } = JSON.parse(readFileSync(new URL("../build/isles.json", import.meta.url))), all = [...samples, ...more], sum = (l) => l.reduce((a, b) => a + b, 0);
const near = (a, b, by, what) => assert(Math.abs(a - b) <= by, `${what}: ${a} for ${b}`), ends = {}, lefts = {};
let longest = 0, worst = 0, seasons = 0, told = 0;
for (const [link, f, seed] of all) {
  const r = parse(link), name = `game ${seed ?? link.slice(0, 12)}`;
  assert(r, `${name} is not read`);
  longest = Math.max(longest, link.length); ends[f.over] = (ends[f.over] || 0) + 1; lefts[r.left] = (lefts[r.left] || 0) + 1;
  // the numbers the page reads or works out that must be the game's own, to the dollar
  assert.deepEqual([r.level, r.over, r.seasons, r.cash, r.debt, r.people, r.food, r.mood, r.worth, r.spoiled, r.wrecks, r.storms, r.stopped, r.mending], [f.level, f.over, f.seasons, f.cash, f.debt, f.people, f.food, f.mood, f.worth, f.spoiled, f.wrecks, f.storms, f.stopped, f.mending], name);
  assert.deepEqual([r.byHand, r.bySelf, r.rates, r.shops], [f.byHand, f.bySelf, f.rates, f.shops], name);
  assert.deepEqual([r.short, r.shortFirst, r.hungry, r.hungryFirst], [f.shorts.length, f.shorts.length ? f.shorts[0] + 1 : 0, f.hungry.length, f.hungry.length ? f.hungry[0] + 1 : 0], name);
  assert.equal(rank(r), f.rank, name);
  assert.deepEqual(badges(r).map((b) => b.toUpperCase()), f.badges, name);
  assert.equal(r.taxes + r.shops, sum(f.takings), `${name}: all that came in`);
  near(r.wasted, f.wasted, Math.max(20, f.wasted - 10200), `${name}, food lost`); near(r.crowded, f.crowded, Math.max(4, f.crowded - 500), `${name}, crowded weeks`); near(r.lay, f.lay, Math.max(4, f.lay - 1010), `${name}, weeks broken`); near(r.idle, f.idle, Math.max(8, f.idle - 500), `${name}, idle weeks`);
  // what stands at the end, from the notes of what was built, is what stood on the game's own squares
  const stands = Array(30).fill(6); r.stands.forEach((b) => { stands[b.sq] = b.kind; });
  assert.deepEqual(stands, f.stands, `${name}: the island at the end`);
  // every building, one by one
  const want = f.buildings.map((b, i) => [b, i]).sort(([a, i], [b, j]) => a.sq - b.sq || i - j).map(([b]) => b).filter((b, i, l) => r.left < 4 || (l[i + 1]?.sq !== b.sq && (r.left < 5 || b.gone === null)));
  assert.equal(r.buildings.length, want.length, name);
  assert.equal(r.untold.number, f.buildings.length - want.length, name);
  const wage = r.R.kinds.map((k) => k[6]), keep = r.R.kinds.map((k) => k[7]);
  r.buildings.forEach((b, i) => {
    const w = want[i], what = `${name}, kind ${w.kind} on square ${w.sq}`; told++;
    assert.deepEqual([b.sq, b.kind, b.built, b.gone, b.ruin, b.wreck], [w.sq, w.kind, w.built, w.gone, w.ruin, w.wreck], what);
    if (r.left < 5) assert.equal(b.paid, w.paid, what);
    if (r.left < 4) assert.equal(b.since, w.paid ? w.first : null, what);
    if (r.left < 3) assert.equal(b.broke, Math.min(6, w.broke), what);
    if (r.left < 2 && b.spoiled !== null) near(b.spoiled, w.spoiled, w.spoiled < 9 ? 0 : Math.max(4, w.spoiled - 60), `${what}, spoiled`);
    assert.equal(b.upkeep, keep[w.kind] * ((w.gone ?? r.whole) - w.built), what);
  });
  if (!r.untold.number) assert.equal(r.wages, sum(f.buildings.map((b) => b.paid * wage[b.kind])), `${name}: wages`);
  // the interest is what is left over: it must be what the game's bills come to when all the rest is taken away. A hand's first wage is paid as he starts, and is in no season's bill
  const atOnce = sum(f.buildings.map((b) => b.hires * wage[b.kind]));
  assert.equal(r.interest, sum(f.bills) - r.due - r.wages - r.upkeep - r.untold.ran + atOnce, `${name}: the interest`);
  for (const p of r.peoples) assert.equal(p.v, f.ends[p.season][0], `${name}, people`);
  for (const p of r.moods) near(p.v, f.ends[p.season][2], 3, `${name}, the mood`);
  for (const p of r.foods) near(p.v, f.ends[p.season][1], 13, `${name}, the food`);
  for (const b of r.books) { const [, , , cash, debt] = f.ends[b.season]; near(b.cash, cash, cash < 6300 ? 100 : Math.max(1500, cash - 99400), `${name}, cash`); near(b.debt, debt, debt && debt < 400 ? 400 : 200, `${name}, debt`); }
  r.by.forEach((s, i) => { if (s.costs === undefined || !r.buildings.every((b) => b.every !== false)) return; worst = Math.max(worst, Math.abs(s.costs - f.bills[i])); seasons++; });
  assert.equal(parse(link.slice(0, -1)), null);
  const k = 5 + (f.seasons % (link.length - 8)), other = link[k] === "7" ? "8" : "7";
  assert(parse(link.slice(0, k) + other + link.slice(k + 1)) === null, `a wrong letter: ${name}`);
}
assert.equal(new Set(all.map(([l]) => key(parse(l)))).size, all.length);
assert([0, 1, 2, 3].every((v) => ends[v]));
// a link made with the first edition of the rules is still read as it was then
const first = parse("I5D14JB005STUT0848JHIODK9U060G1MO8GG22L2CJ7FR4LAE8NA77KRVJ6UQFA6Q0JC8A9FKFVMGD83I0101K0FCGKMH4C449I9UPP3BM6USM9PPESHUVFNRTO0067RG1MI5LOGSVAAIK0VALBRSAKM7RT6RN9EBI8IDE7RH2N29O1");
assert.deepEqual([first.edition, first.worth, first.people, first.storms, first.wrecks, rank(first), first.R.stormy], [1, 61700, 94, 27, 31, 4, [4, 8, 24, 16]]);
assert(samples.every(([l]) => parse(l).edition === 2));
console.log(`${all.length} games of Island read back, ${told} buildings. Endings:`, ends, "Left out:", lefts, `The longest link is ${longest} letters. A season's bills are within $${worst}, in ${seasons} seasons.`);
