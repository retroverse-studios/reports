// node tests/surveys.mjs, after python3 tools/descents.py. Each survey of Last Lamp Down read back from its link, and joined to others.
import { readFileSync } from "node:fs";
import assert from "node:assert/strict";
import { parse, key } from "../site/last-lamp-down/link.js";
import { join, notes, line, share } from "../site/last-lamp-down/survey.js";
import { bytes, letters } from "../site/last-lamp-down/letters.js";

const all = JSON.parse(readFileSync(new URL("../build/surveys.json", import.meta.url))), flat = (r) => r.caverns.flatMap((c) => c.walked.flatMap((v) => [v >> 8, v & 255])), set = (n, many) => Array.from({ length: many }, (_, i) => !!(n >> i & 1));
for (const [link, b] of all) {
  const r = parse(link);
  assert(r && r.survey, link);
  assert.deepEqual(flat(r), b.walked);
  assert.deepEqual([r.verses, r.caches, r.lit], [set(b.verses, 5), set(b.caches, 15), set(b.lit, 5)]);
  assert.equal(key(r), "survey");
  assert.equal(letters(bytes(link)), link);
  for (const c of r.caverns) c.walked.forEach((v, row) => assert.equal(v & ~c.open[row], 0, `${c.name}: she stood where the map says nobody can`));
  for (const t of [line(r), ...notes(r)]) assert(t && !/undefined|NaN|null/.test(t), t);
  assert.equal(parse(link.slice(0, 40) + (link[40] === "7" ? "8" : "7") + link.slice(41)), null);
}
for (let i = 1; i < all.length; i++) {
  const [a, b] = [all[i - 1], all[i]], r = parse(join(a[0], b[0]));
  assert.deepEqual(flat(r), a[1].walked.map((v, k) => v | b[1].walked[k]));
  assert.deepEqual([r.verses, r.caches, r.lit], [set(a[1].verses | b[1].verses, 5), set(a[1].caches | b[1].caches, 15), set(a[1].lit | b[1].lit, 5)]);
  assert.equal(join(r.code, r.code), r.code, "a second scan of the same survey changes it");
}
assert.equal(share(parse(all[2][0])), 100, "the sample that has been everywhere");
console.log(`${all.length} surveys of Last Lamp Down read back and joined`);
