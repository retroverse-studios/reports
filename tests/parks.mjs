// node tests/parks.mjs, after python3 tools/parks.py. The page's reading of each link beside the game it came from, and what the page works out for itself beside the game's own sums.
import { readFileSync } from "node:fs";
import assert from "node:assert/strict";
import { parse, key, rank, badges, SOLD, SHUT, BUILT, FENCE } from "../site/paddock/link.js";

const { samples, more } = JSON.parse(readFileSync(new URL("../build/parks.json", import.meta.url)));
const all = [...samples, ...more], left = {}, ends = {}, off = [], food = [];
let seasons = 0, worst = 0;
for (const [link, f] of all) {
  const r = parse(link), name = `${f.seasons} seasons ${link}`, near = (a, b, by, what) => assert(Math.abs(a - b) <= by, `${name}: ${what}, ${a} for ${b}`);
  assert(r, name);
  left[r.left] = (left[r.left] || 0) + 1; ends[r.over] = (ends[r.over] || 0) + 1;
  assert.deepEqual([r.level, r.over, r.seasons, r.cash, r.debt, r.worth, r.name, r.hurt, r.escapes, r.short, r.first], [f.level, f.over, f.seasons, f.cash, f.debt, f.worth, f.name, f.hurt, Math.min(127, f.escapes), f.shorts.length, f.shorts.length ? f.shorts[0] + 1 : 0], name);
  assert.deepEqual([r.end.kinds, r.end.built], [f.kinds, f.built], name);
  assert.equal(rank(r), f.rank, `${name}: the rank`);
  assert.deepEqual(badges(r), f.badges.map((b) => b[0] + b.slice(1).toLowerCase()), `${name}: the badges`);
  r.takings.forEach((v, i) => near(v, f.takings[i], f.takings[i] < 6350 ? 50 : 250, `takings of season ${i}`));
  for (const b of r.books) { const [cash, debt, good] = f.ends[b.season]; near(b.cash, cash, cash < 6350 ? 50 : 750, "cash"); near(b.debt, debt, 200, "debt"); assert(good - b.name >= 0 && good - b.name < 8, name); }
  r.years.forEach((v, i) => { const [heads, hungry, weak, dear, cheap] = f.years[i], share = (n) => Math.min(15 / 32, n / Math.max(1, heads)); for (const [a, b] of [[v.hungry, hungry], [v.weak, weak]]) assert(share(b) - a >= 0 && share(b) - a < 1 / 32, name); near(v.dear, dear, 4, "dear"); near(v.cheap, cheap, 4, "cheap"); });
  const told = f.events.filter((e) => e.season >= r.start && (r.left < 2 || e.what !== FENCE));
  if (!f.full_up) assert.deepEqual(r.events.map(({ season, what, pen, kind, answer, hurt, out }) => (what === 5 ? { season, what, pen, answer, hurt, out } : what === 1 ? { season, what, pen, kind } : { season, what, pen })), told.map(({ season, what, pen, kind, answer, hurt, out }) => (what === 5 ? { season, what, pen, answer, hurt, out } : what === 1 ? { season, what, pen, kind } : { season, what, pen })), name);
  for (const v of r.by) if (v.known && !v.part) { const by = Math.abs(v.costs - f.bills[v.season]); worst = Math.max(worst, by); seasons++; }      // the bills, from the pens and the loan
  if (r.start === 0) { assert.equal(r.stays.length, f.stays.length, name); r.stays.forEach((s, i) => { const g = f.stays[i]; assert.deepEqual([s.pen, s.kind], [g.pen, g.kind], name); if (s.seasons >= 4) { off.push(Math.abs(s.took - g.took) / Math.max(1000, g.took)); food.push(Math.abs(s.feed - g.feed) / Math.max(300, g.feed)); } }); }
  assert.equal(r.by.at(-1).part, r.over === SOLD || r.over === SHUT, name);
  // part of a link, or a link with a letter changed, is refused
  assert.equal(parse(link.slice(0, -1)), null);
  const k = 5 + (f.seasons % (link.length - 8)), other = link[k] === "7" ? "8" : "7";
  assert(parse(link.slice(0, k) + other + link.slice(k + 1)) === null, `a wrong letter: ${name}`);
}
assert.equal(new Set(all.map(([l]) => key(parse(l)))).size, all.length);
assert(ends[0] && ends[1] && ends[2] && ends[3] && BUILT === 0);
assert(worst <= 300, `the bills are out by $${worst}`);
const at = (list, q) => Math.round(list.sort((a, b) => a - b)[Math.floor(list.length * q)] * 100);
console.log(`${all.length} games of Paddock read back, ${seasons} seasons. Endings:`, ends, "Left out:", left, `The bills are within $${worst}. What an animal brought in is out by ${at(off, .5)}% in the middle case and ${at(off, .95)}% in the worst twentieth; its feed by ${at(food, .5)}% and ${at(food, .95)}%.`);
