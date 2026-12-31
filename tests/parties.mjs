// node tests/parties.mjs, after python3 tools/parties.py. The page's reading of each link beside the party it came from.
import { readFileSync } from "node:fs";
import assert from "node:assert/strict";
import { parse, key, bag, alone } from "../site/pick-and-mix/link.js";
import { names, joined, called, honour, prizes, facts, line, title, LETTERS } from "../site/pick-and-mix/count.js";
import { MOST } from "../site/history.js";

const all = JSON.parse(readFileSync(new URL("../build/parties.json", import.meta.url))), seen = {};
for (const f of all) {
  const r = parse(f.link), at = f.link;
  assert(r, at);
  assert.equal(r.seats.length, f.seats.filter((s) => s).length, at);
  for (const s of r.seats) {
    assert.deepEqual(s.medals, [f.golds[s.seat], f.silvers[s.seat], f.bronzes[s.seat]], at);
    assert.equal(s.points, f.points[s.seat], at);
    assert.equal(s.cpu, f.seats[s.seat] === 2, at);
    assert(s.place >= 1 && s.place <= r.seats.length, at);
  }
  assert.equal(r.order.filter((s) => s.place === 1).length, 1, at);
  assert(r.order.every((s, i) => !i || r.order[i - 1].points > s.points || (r.order[i - 1].points === s.points && r.order[i - 1].medals[0] >= s.medals[0])), at);
  assert.deepEqual([+r.board, r.bag, r.many, r.level, +r.passed, r.games, r.last], [f.board, f.bag, f.many, f.level, f.passed, f.games, f.last], at);
  assert((r.board || r.inBag.includes(r.last)) && (!alone(r) || r.inBag.length === 1) && bag(r), at);
  assert(!r.board || !facts(r).some(([k]) => k === "The last game"), at);        // on the board the last game can be a duel, which is not out of the bag
  // four names go into one line and come out again, and it is no longer than the page keeps
  const typed = r.seats.map((s, i) => (s.cpu || i === 1 ? "" : "Wwwwwwwwwwww".slice(0, LETTERS - i))), one = joined(r, typed), say = (s) => called(r, typed, s);
  assert(one.length <= MOST && !names(r, "").some((t) => t) && !names(r, "Ann").some((t) => t), at);
  assert.deepEqual(names(r, one), typed, at);
  // every line of words is whole, and nobody has two certificates alike
  const words = [line(r), title(r), ...r.order.flatMap((s) => Object.values(honour(r, s, say))), ...prizes(r, say).flatMap(([s, a, b]) => { assert(s, at); seen[a] = (seen[a] || 0) + 1; return [a, b]; }), ...facts(r).flat()];
  assert(words.every((t) => t && !/undefined|NaN|null|\b(\w+) \1\b/.test(t)), at + words.find((t) => !t || /undefined|NaN|null|\b(\w+) \1\b/.test(t)));
  assert.equal(honour(r, r.champ, say).rank, "Champion", at);
  assert.equal(parse(at.slice(0, -1)), null, at);
  for (let k = 1; k < at.length; k++) assert.equal(parse(at.slice(0, k) + (at[k] === "7" ? "8" : "7") + at.slice(k + 1)), null, `a wrong letter: ${at}`);
}
assert(all.length > 400 && new Set(all.map((f) => key(parse(f.link)))).size === all.length);
console.log(`${all.length} parties of Pick & Mix read back. Special mentions: ${Object.entries(seen).map(([k, n]) => `${k} ${n}`).join(", ")}`);
