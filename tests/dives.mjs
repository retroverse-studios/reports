// node tests/dives.mjs, after python3 tools/dives.py. Each dive swum again from its link, beside the dive it came from.
import { readFileSync } from "node:fs";
import assert from "node:assert/strict";
import { parse, key } from "../site/wake-diver/link.js";
import { entries, lessons, went } from "../site/wake-diver/words.js";

const { samples, more } = JSON.parse(readFileSync(new URL("../build/dives.json", import.meta.url)));
const all = [...samples.map((v) => v.slice(-2)), ...more], took = { tank: "took the tank", knife: "took the knife", harpoon: "took the harpoon", lamp: "found her lamp", slate: "found her slate" };
for (const [link, f] of all) {
  const d = parse(link);
  assert(d, link);
  for (const k of ["wreck", "level", "air", "lamp", "current", "trail"]) assert.equal(d[k], +f[k], `${k}: ${link}`);
  assert.equal(!!d.home, !!f.home); assert.equal(!!d.got, !!f.got);
  assert.equal(d.metres, f.depth_m, link);
  assert.deepEqual([...d.seen].sort((a, b) => a - b), f.swum, link);
  assert.equal(d.end, f.end, link);
  for (const [k, what] of Object.entries(took)) assert.equal(d.have.has(k), !!f.counts[what], `${what}: ${link}`);
  assert.equal(d.spent.still, f.counts.waits || 0, link);
  assert.equal(d.spent.current, f.counts["against the current"] || 0, link);
  assert.equal(d.log.filter((m) => m.door).length, f.counts["led elsewhere"] || 0, link);
  assert(d.log.every((m, i) => m.air >= 0 && m.air <= 255 && (!i || m.took === "tank" || m.air <= d.log[i - 1].air)), link);
  for (const t of [...entries(d).map((e) => e.text), ...went(d).map((v) => v[0]), ...lessons(d)]) assert(t && !/undefined|NaN|null/.test(t), `${t}: ${link}`);
  assert.equal(parse(link.slice(0, -3)), null, link);
  const k = 4 + f.air % (link.length - 6), other = link[k] === "7" ? "8" : "7";
  assert.equal(parse(link.slice(0, k) + other + link.slice(k + 1)), null, `a wrong letter: ${link}`);
}
assert.equal(new Set(all.map(([l]) => key(parse(l)))).size, all.length);
console.log(`${all.length} dives of Wake Diver swum again`);
