// node tests/counties.mjs, after python3 tools/counties.py. The page's reading of each link beside the game it came from.
import { readFileSync } from "node:fs";
import assert from "node:assert/strict";
import { parse, key, town, holders, leftOut } from "../site/county-seat/link.js";

const OLD = [["E41N4NG7520000H13SUQCQL6V1J3GH2717KLQ4ASF12713H751O001O1OTRPUF1SUF7O6CTUMU6SPQ1CB0007G19A8264C0980C0024E801G008G60001005182032L00T0O4DA0O05PQ061I91G1CK13710P5AEE3I0G6J", 120, 0], ["E40GGPCBGMB11G0C6OUGNA4SAS4QJOPGEA71ESSAJ6AA02804713IS00AJHJ5J6CPJ5PPPRIMDO55579UC900UFG18HPHJOG008274120I0034001PQ003007648O00JOG41I0FA30KJMDSG089Q28A01K00TS0303M9603P11K1CO5VVVUSG1", 150, 0]];
// Two links from before a link said who conceded: they must open for good.
for (const [link, months, winner] of OLD) { const r = parse(link); assert(r && r.edition === 1 && r.gave === 0 && r.months === months && r.winner === winner, link); }

const { samples, more } = JSON.parse(readFileSync(new URL("../build/counties.json", import.meta.url)));
const all = [...samples, ...more], left = {}, close = (a, b, by, name) => a.forEach((v, i) => assert(Math.abs(v - b[i]) <= by, `${name}: ${a} for ${b}`));
for (const [link, f] of all) {
  const r = parse(link), name = `land ${f.land} ${link}`, end = f.samples.at(-1);
  assert(r, name);
  left[f.left] = (left[f.left] || 0) + 1;
  assert.deepEqual([r.number, r.two, r.level, r.boom, r.fog, r.gave, r.months, r.leads, r.turn, r.went, r.who], [f.land, f.two, f.level, f.boom, f.fog, f.gave, f.month, Math.min(63, f.leads), f.turn, f.went, f.who], name);
  assert.deepEqual([r.full, r.cut, r.marks], [f.full, f.cut.map((v) => Math.min(127, v)), f.marks.map((v) => Math.min(255, v))], name);
  assert.deepEqual(r.land, f.terrain, name);
  assert.deepEqual(r.ends, end.people, name);
  assert.equal(r.winner, f.winner, `${name}: who won`);
  const same = (lots, board, kinds, sizes) => board.forEach(([o, k, s], i) => assert.deepEqual([lots[i].town, kinds && o ? lots[i].kind : 0, sizes && o ? lots[i].size : 0], [o, kinds ? k : 0, sizes ? s : 0], `${name}: lot ${i}`));
  same(r.last, end.board, true, !(f.left & 1));
  for (const p of r.people) close(p.people, f.samples.find((s) => s.month === p.month).people, 1, name);
  for (const g of r.fights) { const [a, b] = [g.from, g.to].map((m) => f.samples.find((s) => s.month === m).taken); assert.deepEqual(g.took, [b[0] - a[0], b[1] - a[1]], `${name}: lots taken`); }
  const holds = [0, 0, 0], halls = [1, 1];
  for (const s of f.samples.slice(1)) {     // the crossroads and halls, followed from change to change
    for (const c of r.changes.filter((v) => v.month === s.month)) if (c.hall) halls[c.hall - 1] += c.more ? 1 : -1; else { assert.equal(holds[c.road], c.was, name); holds[c.road] = c.town; }
    assert.deepEqual(holds, holders(r, s.month), name);
    assert.deepEqual(holds, r.crossroads.map((i) => (s.board[i][2] ? s.board[i][0] : 0)), `${name}: crossroads in month ${s.month}`);
    assert.deepEqual(halls, [1, 2].map((t) => s.board.filter(([o, k]) => o === t && k === 3).length), `${name}: halls in month ${s.month}`);
  }
  assert.equal(!!leftOut(r), f.left > 0, `${name}: the page must say when something was left out`);
  if (f.left & 8) assert(!r.then); else {
    const now = f.samples.find((s) => s.month === r.then.month).board, was = f.samples.find((s) => s.month === r.then.from).board;
    same(r.then.lots, now, !(f.left & 2) || r.then.month === f.month, false);
    assert.deepEqual(r.then.took, now.flatMap(([o], i) => (o && was[i][0] && was[i][0] !== o ? [i] : [])).slice(0, 15), `${name}: lots that changed hands`);
    assert(r.then.month >= r.turn && r.then.month - r.turn < 5 && r.then.from < r.turn, `${name}: ${r.then.from} ${r.turn} ${r.then.month}`);
  }
  if (!(f.left & 1)) for (const t of [0, 1]) assert(town(r, t).roads <= 3 && town(r, t).pay <= 4);
  // part of a link, or a link with a letter changed, is refused
  assert.equal(parse(link.slice(0, -1)), null);
  const k = 5 + (f.land % (link.length - 8)), other = link[k] === "7" ? "8" : "7";
  assert(parse(link.slice(0, k) + other + link.slice(k + 1)) === null, `a wrong letter: ${name}`);
}
assert.equal(new Set(all.map(([l]) => key(parse(l)))).size, all.length);
assert(all.some(([, f]) => f.gave === 1) && all.some(([, f]) => f.gave === 2));
console.log(`${all.length} games of County Seat read back. Left out:`, left);
