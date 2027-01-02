// node tests/descents.mjs, after python3 tools/descents.py. Each descent of Last Lamp Down read back from its link, beside the books the model kept.
import { readFileSync } from "node:fs";
import assert from "node:assert/strict";
import { parse, key } from "../site/last-lamp-down/link.js";
import { title, line, opening, spent, measures, lessons, praise, stands, below } from "../site/last-lamp-down/words.js";
import { code } from "../site/last-lamp-down/code.js";

const runs = JSON.parse(readFileSync(new URL("../build/descents.json", import.meta.url))), total = (a) => a.reduce((x, y) => x + y, 0);
const kinds = new Set();
for (const [link, b] of runs) {
  const r = parse(link);
  assert(r, link);
  const of = (k) => r.strata.map((s) => s[k]);
  for (const [k, want] of [["time", b.time], ["gain", b.gain], ["burn", b.burn], ["at", b.fires], ["falls", b.falls], ["kills", b.kills], ["hurt", b.hurt], ["trips", b.trips]]) assert.deepEqual(of(k), want, `${k}: ${link}`);
  for (const k of ["bank", "swings", "hits", "verses", "opened", "gentle", "resumed", "heals", "found", "tooled"]) assert.equal(r[k], b[k], `${k}: ${link}`);
  assert.equal(r.lostAll, b.lost, link);
  assert.deepEqual(r.tools, b.tools, link);
  assert.deepEqual(r.flares, b.flares, link);
  assert.deepEqual(r.bought.map((u) => [u.tool + 1, u.at]), b.ups, link);
  assert.equal(r.fed + b.part, b.fed, `what the fires had: ${link}`);
  const out = spent(r), rest = out.find((v) => v[0].startsWith("In her pocket"));
  if (!r.resumed) {                         // the books balance: every cinder won went somewhere
    assert.equal(total(out.map((v) => v[1])), r.gain, `the books: ${link}`);
    assert.equal(rest ? rest[1] : 0, b.kept + b.part, `what is left: ${link}`);
  }
  const said = [title(r), line(r), ...opening(r), ...out.flat(), ...measures(r).flat(), ...lessons(r), ...praise(r), ...stands(r), ...below(r)].map(String);
  assert.equal(code(r), b.code, `the save code: ${link}`);
  assert.equal(stands(r).length === 0, r.lit === 5);
  for (const t of said) assert(t && !/undefined|NaN|null|Infinity|\[object|=>/.test(t), `${t}: ${link}`);
  lessons(r).forEach((t) => kinds.add(t.replace(/[\d,]+/g, "#").slice(0, 24)));
  assert(lessons(r).length <= 3);
  assert.equal(key(r), link);
  assert.equal(parse(link.slice(0, -3)), null, `cut short: ${link}`);
  const k = 2 + r.gain % (link.length - 4), other = link[k] === "7" ? "8" : "7";
  assert.equal(parse(link.slice(0, k) + other + link.slice(k + 1)), null, `a wrong letter: ${link}`);
}
console.log(`${runs.length} descents of Last Lamp Down read back, and their books balance; ${kinds.size} kinds of advice`);
