// node tests/runs.mjs, after python3 tools/runs.py play. The page's reading of each link beside the run it came from.
import { readFileSync } from "node:fs";
import assert from "node:assert/strict";
import { parse, key, where } from "../site/points-and-crossings/link.js";
import { notes, line, hit, seconds, visited } from "../site/points-and-crossings/count.js";

const sum = (a) => a.reduce((x, y) => x + y, 0);
const OLD = "TAN24I0000000EKOG2D24E83J1B1P0ST00RO6";       // made by the first cartridge with a report. It must open for good.
const was = parse(OLD);
assert(was && was.far === 378 && was.coins === 75 && was.seen === 131 && was.count === 4, "the cartridge's own");

const all = JSON.parse(readFileSync(new URL("../build/runs.json", import.meta.url)));
let worst = 0;
for (const f of all) {
  const r = parse(f.link), name = `run ${f.n}: ${f.link}`;
  assert(r, name);
  assert.deepEqual(r.places, f.places, name);
  assert.equal(r.far, f.far, name);
  assert.equal(r.start, f.chosen, name);
  for (const [k, most] of [["bolts", 15], ["jumps", 99]]) assert.equal(r[k], Math.min(most, f[k]), `${k}, ${name}`);
  if (r.ramps < 15 && r.decoys < 7) assert.equal(r.ramps + r.decoys, f.ramps, `ramps, ${name}`);
  assert(r.coins >= sum(r.places) && (r.far >= 1000 || r.coins === sum(r.places)) && r.coins <= r.seen, `coins, ${name}`);
  assert.equal(r.count, Math.min(15, f.crashes.length), name);
  const known = [...f.crashes.slice(0, f.crashes.length > 4 ? 4 : -1).map(([d, k]) => [Math.floor(d / 10) * 10, k]), f.crashes.at(-1)];
  assert.deepEqual(r.crashes.map((c) => [c.at, c.kind]), known, name);
  // the place and the light, all along the run
  for (const [d, look] of f.looks) { const w = where(r, d); assert.equal(w.place * 2 + w.night, look, `at ${d}, ${name}`); }
  worst = Math.max(worst, Math.abs(seconds(r) - f.seconds) / f.seconds);
  assert([line(r), ...notes(r), ...r.crashes.map((c) => hit(r, c))].every((t) => t && !/undefined|NaN|null/.test(t)), name);
  assert(visited(r).length === Math.min(10, Math.ceil(r.far / 100) || 1), name);
  // part of a link, or a link with a letter changed, is refused
  assert.equal(parse(f.link.slice(0, -1)), null, name);
  for (let k = 1; k < f.link.length; k++) assert.equal(parse(f.link.slice(0, k) + (f.link[k] === "7" ? "8" : "7") + f.link.slice(k + 1)), null, `a wrong letter: ${name}`);
}
assert(all.length > 5 && worst < .1, `the time is up to ${Math.round(100 * worst)}% out`);
assert.equal(new Set(all.map((f) => key(parse(f.link)))).size, all.length);
console.log(`${all.length} runs of Points & Crossings read back. The time is at most ${Math.round(100 * worst)}% out.`);
