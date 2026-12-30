// node tests/arcades.mjs, after python3 tools/arcades.py. The page's reading of each link beside the game it came from, and what the page works out for itself beside the game's own sums.
import { readFileSync } from "node:fs";
import assert from "node:assert/strict";
import { parse, key, rank, badges, SOLD } from "../site/arcade/link.js";

const { samples, more } = JSON.parse(readFileSync(new URL("../build/arcades.json", import.meta.url)));
const all = [...samples, ...more], left = {}, ends = {};
let machines = 0, months = 0, worst = 0;
for (const [link, f] of all) {
  const r = parse(link), name = `${f.months} months ${link}`, near = (a, b, by, what) => assert(Math.abs(a - b) <= by, `${name}: ${what}, ${a} for ${b}`);
  assert(r, name);
  left[r.left] = (left[r.left] || 0) + 1; ends[r.over] = (ends[r.over] || 0) + 1;
  assert.deepEqual([r.level, r.over, r.months, r.cash, r.debt, r.worth, r.name, r.short, r.first], [f.level, f.over, f.months, f.cash, f.debt, f.worth, f.rep, f.shorts.length, f.shorts.length ? f.shorts[0] + 1 : 0], name);
  assert.equal(rank(r), f.rank, `${name}: the rank`);
  if (r.left < 3) assert.deepEqual(badges(r), f.badges.map((b) => b[0] + b.slice(1).toLowerCase()), `${name}: the badges`);
  r.takings.forEach((v, i) => near(v, f.takings[i], 50, `takings of month ${i}`));
  for (const b of r.books) { near(b.cash, f.books[b.month][0], r.wide ? 300 : 150, "cash"); near(b.debt, f.books[b.month][1], 150, "debt"); }
  r.years.forEach((v, i) => { const [days, broken, full, went] = f.years[i], share = (n) => Math.min(31 / 64, n / Math.max(1, days)); assert(share(broken) - v.broken >= 0 && share(broken) - v.broken < 1 / 64 && share(full) - v.full >= 0 && share(full) - v.full < 1 / 64, name); near(v.went, Math.min(126, went), 1, "children who left"); });
  const kept = r.left < 3 ? f.ledger : f.ledger.filter((m) => !f.ledger.filter((q) => q.sold !== null).slice(0, r.gone.machines).includes(m));
  assert.equal(r.machines.length, kept.length, name);
  r.machines.forEach((m, i) => {
    const g = kept[i];
    assert.deepEqual([m.kind, m.month, m.sold, m.cost], [g.kind, g.month, g.sold, g.cost], `${name}: machine ${i}`);
    near(m.took, Math.min(12700, g.took), 50, "what a machine took");
    if (g.sold !== null) assert([m.back, Math.floor(m.back / 20) * 10].includes(g.got), `${name}: sold for ${g.got}, not ${m.back} or half`);     // half, if it was broken
    if (r.left < 2) { near(m.fixes, Math.min(60, g.fixes), 2, "repairs"); assert.equal(m.dear, g.dear, name); }
    machines++;
  });
  for (const v of r.by) if (!v.part) {       // the page works the bills out from the ledger and the loan
    if (r.left < 3) assert.equal(v.machines, f.floor[v.month], `${name}: machines in month ${v.month}`);
    const off = Math.abs(v.costs - f.bills[v.month]);
    if (r.left < 3) { worst = Math.max(worst, off); near(v.costs, f.bills[v.month], r.left ? 100 : 60, `the bills of month ${v.month}`); }
    months++;
  }
  assert.equal(r.by.at(-1).part, r.over === SOLD, name);
  // part of a link, or a link with a letter changed, is refused
  assert.equal(parse(link.slice(0, -1)), null);
  const k = 5 + (f.months % (link.length - 8)), other = link[k] === "7" ? "8" : "7";
  assert(parse(link.slice(0, k) + other + link.slice(k + 1)) === null, `a wrong letter: ${name}`);
}
assert.equal(new Set(all.map(([l]) => key(parse(l)))).size, all.length);
assert(ends[1] && ends[2] && ends[3]);
console.log(`${all.length} games of Arcade read back, ${machines} machines and ${months} months. Endings:`, ends, "Left out:", left, `The bills are within $${worst}.`);
