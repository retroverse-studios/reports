// node tests/voyages.mjs, after python3 tools/voyages.py. The page's reading of each link beside the voyage it came from.
import { readFileSync } from "node:fs";
import assert from "node:assert/strict";
import { parse, key } from "../site/long-haul/link.js";
import { balance, notes } from "../site/long-haul/count.js";

const OLD = "HIAdVnCAYDQAAAAB6iEoAAAAAH6AAAAACAAAAAACCh4Q5Z8D8";     // made by the cartridge: medicine to Noros. It must open for good.
const was = parse(OLD);
assert(was && was.seed === 0xACE1 && was.stops.length === 2 && was.stops[1].name === "NOROS" && was.stops[1].what === 3, "the cartridge's own");

const { samples, more } = JSON.parse(readFileSync(new URL("../build/voyages.json", import.meta.url)));
const all = [...samples, ...more], left = {}, bits = (n) => n.toString(2).split("1").length - 1;
for (const [link, f] of all) {
  const r = parse(link), name = link;
  assert(r, name);
  left[f.left] = (left[f.left] || 0) + 1;
  for (const k of ["edition", "left", "ending", "number", "seed", "day", "credit", "xp", "up", "steps", "beacons", "charted", "day0", "credit0", "basis", "total", "count"]) assert.deepEqual(r[k], f[k], `${k}: ${name}`);
  assert.equal(r.loaded, !!f.loaded, name);
  assert.deepEqual(r.stops.map((t) => [t.at, t.world, t.what === null ? null : ["grain", "ore", "parts", "medicine", "luxuries", "jobs", "found"][t.what], t.made, t.name]), f.stops.map((t, i) => [t.at, t.world, t.what, t.made, f.names[i]]), name);
  // the accounts add up to the credits, but for what the rounding took
  const b = balance(r), slack = [...f.exact.total.map(Math.abs), f.exact.basis].reduce((a, v) => a + v / 64 + 1, 0);
  if (!r.loaded) assert(Math.abs(b.over) <= slack, `the books: ${b.over} over, ${slack} allowed: ${name}`);
  assert(b.rows.every((v) => Number.isFinite(v.sum)), name);
  assert(notes(r).every((t) => t && !/undefined|NaN|null/.test(t)), `${notes(r)}: ${name}`);
  assert(bits(r.steps) <= 7);
  // part of a link, or a link with a letter changed, is refused
  assert.equal(parse(link.slice(0, -3)), null, name);
  const k = 5 + (f.day % (link.length - 8)), other = link[k] === "7" ? "8" : "7";
  assert.equal(parse(link.slice(0, k) + other + link.slice(k + 1)), null, `a wrong letter: ${name}`);
}
assert(new Set(all.map(([, f]) => f.ending)).size === 5 && all.some(([, f]) => f.loaded));
assert.equal(new Set(samples.map(([l]) => key(parse(l)))).size, samples.length);
console.log(`${all.length} voyages of Long Haul read back. Left out:`, left);
