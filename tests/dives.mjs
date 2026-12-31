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
// Up without the salvage: the first squares of a dive and back again, written here as the cartridge would.
const LETTERS = "0123456789ABCDEFGHIJKLMNOPQRSTUV";
function look(d, n) {
  const out = d.log.slice(1, n + 1);
  if (out.length < n || out.some((m) => m.did !== "swam" || m.climb || m.door || m.took)) return null;
  const ways = [...out.map((m) => m.way), ...out.map((m) => m.way ^ 2).reverse()], b = (v, k) => v.toString(2).padStart(k, "0");
  let bits = b(1, 3) + b(d.wreck, 3) + b(d.level, 2) + "10" + b(255 - 2 * n, 8) + "0000" + b(d.current, 1) + "0" + (d.wreck === 5 ? b(d.wiring, 3) + b(d.depth, 2) : ""), way = 0, band = 15;
  ways.forEach((w, i) => { bits += ["0", "101", "1100", "100"][w - way & 3]; way = w; while (255 - i - 1 >> 4 < band) { band--; bits += "111110"; } });
  bits += "111111";
  bits = bits.padEnd(Math.ceil(bits.length / 8) * 8, "0");
  const sum = bits.match(/.{8}/g).reduce((a, v) => a + parseInt(v, 2), 0x5A) & 255;
  return "W" + (bits + b(sum, 8)).match(/.{1,5}/g).map((v) => LETTERS[parseInt(v.padEnd(5, "0"), 2)]).join("");
}
const looks = all.map(([l]) => look(parse(l), 3)).filter(Boolean);
assert(looks.length > 5);
for (const l of looks) {
  const d = parse(l);
  assert(d && d.up && !d.home && !d.got && d.end === d.start && d.air === 249, l);
  assert.match(entries(d).at(-1).text, /^Back up/);
  assert(lessons(d).length && !/undefined|NaN/.test(lessons(d).join()), l);
}
assert.equal(new Set(all.map(([l]) => key(parse(l)))).size, all.length);
console.log(`${all.length} dives of Wake Diver swum again, and ${looks.length} that came up without the salvage`);
