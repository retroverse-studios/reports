// node tests/test.mjs, after python3 tools/simulate.py. The page's reading of each link beside the game it was made from, and the history.
import { readFileSync } from "node:fs";
import assert from "node:assert/strict";
import { parse, key } from "../site/lot-and-block/link.js";
import game, { story } from "../site/lot-and-block/game.js";
import * as history from "../site/history.js";
import { START, part } from "../site/lot-and-block/city.js";
import { survey, districts } from "../site/lot-and-block/book.js";
import { execFileSync } from "node:child_process";

const all = JSON.parse(readFileSync(new URL("../build/samples.json", import.meta.url)));
for (const { name, link, report: t, codes, whole, lots } of all) {
  const r = parse(link);
  assert(r, name);
  for (const k of ["chance", "land", "number", "level", "focus", "year", "city", "final", "people", "money"]) assert.equal(r[k], t[k], `${name}: ${k}`);
  assert.equal(r.bankrupt, !!t.bankrupt);
  assert.equal(r.years.length, t.years.length);
  const step = (list) => { let s = 1; while (Math.floor(Math.max(...list) / s) > 255) s *= 2; return s; }, sp = step(t.years.map((y) => y.pop)), sm = step(t.years.map((y) => y.funds));
  const [last, goal, step1] = [[10, 80, 1], [25, 200, 1], [50, 500, 2], [99, 1000, 4]][t.term];
  assert.deepEqual([r.term.years, r.term.goal, r.term.step], [last, goal, step1], `${name}: how long the game is`);
  t.years.forEach((y, i) => {
    const v = r.years[i];
    assert.equal(v.year, Math.min(step1 * (i + 1), last, t.year), `${name}: column ${i + 1}'s year`);
    assert(y.pop - v.people >= 0 && y.pop - v.people < sp && y.funds - v.money >= 0 && y.funds - v.money < sm, `${name}: year ${i + 1}`);
    assert.deepEqual([v.fires, v.flood, v.luck, v.loss, v.debt], [Math.min(3, y.fires), y.flood, y.luck, !!y.loss, !!y.debt]);
  });
  for (const s of r.stages) { const y = t.years[s.at - 1], [park, safety, school, health] = y.subj; assert.deepEqual(s.grades, [y.grade, safety, health, school, park], `${name}: grades of year ${s.year}`); }
  assert(link.length <= 124 && story(r).length > 2 && game.line(r));
  for (let i = 0; i < link.length; i++) assert.equal(parse(link.slice(0, i)), null, "part of a link is refused");
}
assert.equal(new Set(all.map((a) => key(parse(a.link)))).size, all.length, "every town has a key of its own");
for (const bad of ["", "B" + all[0].link.slice(1), all[0].link + "A", "A<script>", "A" + "_".repeat(123)]) assert.equal(parse(bad), null);

// The town itself: every lot as it was, from the one link, and from the codes scanned in any order.
const city = execFileSync("python3", ["-B", "-c", "import city; print(city.START)"], { cwd: new URL("../../lot-and-block/grow-test/tools", import.meta.url) }).toString();
assert.deepEqual(START, JSON.parse(city), "the page and the cartridge start from the same chances");
const memory = () => { let v = null; return { read: () => v, write: (o) => { v = JSON.parse(JSON.stringify(o)); } }; };
let several = 0;
for (const { name, link, codes, whole, lots, report } of all) {
  const w = parse(whole).town;
  lots.forEach((v, i) => assert((v & 15) < 3 ? (w[i] === v || (v === 0 && w[i] === 1)) : w[i] === v, `${name}: lot ${i}`));      // (cleared woods come back)
  const s = survey(w), sum = (k) => s.reduce((a, o) => a + o[k], 0);
  assert(Math.abs(sum("people") - report.people) < 12, `${name}: ${sum("people")} people in the blocks, ${report.people} in the report`);
  assert(codes.every((c) => c.length <= 128 && part(c)) && codes.length <= 14);
  const orders = [[link, ...codes], [...codes, link], [codes.at(-1), link, ...codes.slice(0, -1)]];
  for (const order of orders) {
    const m = memory(), got = order.map((c) => game.gather(c, m, []));
    assert.equal(got.at(-1).code, whole, `${name}: the codes make the whole town`);
    assert(got.slice(0, -1).every((g) => !g.code || g.code === link));
    assert.equal(game.gather(link, m, [whole]).code, whole, "the report scanned again still has its town");
  }
  if (codes.length > 1) { several++; assert.match(game.gather(codes[1], memory(), [link]).say, codes.length > 3 ? /^Code 2 of the town's \d+ is here\. Scan codes 1, 3,? .*as well/ : codes.length > 2 ? /^Code 2 of the town's 3 is here\. Scan codes 1 and 3 as well/ : /^Code 2 of the town's 2 is here\. Scan code 1 as well/); }
  const other = all.find((a) => a.report.chance !== report.chance), m = memory();
  game.gather(other.link, m, []);
  assert.equal(game.gather(codes[0], m, []).code, undefined, "another town's report does not take it");
  const bad = whole.slice(0, -4) + (whole.at(-4) === "A" ? "B" : "A") + whole.slice(-3);
  assert(parse(bad).town === null || parse(bad).town.length === 6144);
  assert.equal(key(parse(whole)), key(parse(link)), "with its town or without, it is the same game");
}
assert(several > 0, "one of the towns needs two codes");

// The districts: a road makes two of them one, a gap of two lots does not part them, and every lot is in one of them.
{
  const bare = () => new Uint8Array(96 * 64), put = (w, x, y, v) => { w[y * 96 + x] = v; }, homes = (w, x, y, n) => { for (let i = 0; i < n; i++) put(w, x + i, y, 4 | 3 << 4); };
  const w = bare();
  homes(w, 0, 0, 8); homes(w, 88, 60, 2);
  let d = districts(w);
  assert.deepEqual(d.list.map((q) => [q.name, q.people, q.blocks, q.gap]), [["village at A1", 24, ["A1"], 140], ["camp at H8", 6, ["H8"], 140]]);
  put(w, 40, 30, 7);
  d = districts(w);
  assert(d.list.length === 2 && d.alone.length === 1, "a power station by itself is no district");
  for (let x = 8; x < 88; x++) put(w, x, 0, 3);
  for (let y = 0; y < 61; y++) put(w, 87, y, 3);
  d = districts(w);
  assert.deepEqual([d.list.length, d.list[0].people, d.list[0].near], [1, 30, undefined], "a road joins them");
  const v = bare();
  homes(v, 10, 10, 1); homes(v, 13, 10, 1);
  assert.equal(districts(v).list.length, 1, "two bare lots between them");
  put(v, 13, 10, 0); homes(v, 14, 10, 1);
  assert.deepEqual(districts(v).list.map((q) => q.gap), [3, 3], "three part them");
  for (const { name, whole } of all) {
    const t = parse(whole).town, { list, alone } = districts(t), at = [...list, ...alone].flatMap((q) => q.at);
    assert.equal(new Set(at).size, at.length);
    assert.equal(at.length, [...t].filter((k) => (k & 15) > 2).length, `${name}: every lot is in one district`);
    assert.equal(list.length, ({ "Country towns": 4, "Ten years": 2 })[name] ?? 1, `${name}: ${list.length} districts`);
  }
}

const store = {}, box = { getItem: (k) => store[k] ?? null, setItem: (k, v) => { store[k] = v; } };
const check = async (code) => { const r = parse(code); return r ? { key: key(r), line: game.line(r) } : null; };
for (const a of all) history.put(box, "t", { code: a.link, name: a.name, ...(await check(a.link)) });
assert.equal(history.read(box, "t").length, all.length);
history.put(box, "t", { code: all[0].link, name: "Again", ...(await check(all[0].link)) });
assert.equal(history.read(box, "t").length, all.length, "the same town is not saved twice");
const file = history.pack(history.read(box, "t"), game.id), gone = history.take(box, "t", history.read(box, "t")[2].id);
assert.deepEqual(await history.merge(box, "t", file, check, game.id), { added: 1, had: all.length - 1, bad: 0 });
assert(history.read(box, "t").some((r) => r.name === gone.name));
assert.deepEqual(await history.merge(box, "t", file.replace(all[1].link, "Aoops"), check, game.id), { added: 0, had: all.length - 1, bad: 1 });
await assert.rejects(history.merge(box, "t", "{}", check, game.id));
await assert.rejects(history.merge(box, "t", file, check, "another-game"), "another game's archive is refused");
const town = (years, more) => ({ ...parse(all[0].link), years, city: 0, stages: [{ at: years.length, year: years.length, grades: [4, null, 4, 0, 0] }], ...more });
const y = (year, more) => ({ year, from: year, people: 5, money: 9, fires: 0, flood: 0, luck: 0, loss: true, debt: false, ...more });
assert(story(town([y(1), y(2)])).includes("It lost money every year."));
assert(story(town([y(1), y(2, { loss: false })])).some((t) => t.startsWith("It lost money in year 1, and paid")));
assert.equal(story(town([])).length, 1);
// A game of 50 years: a column is two of them.
const long = parse(all.find((a) => a.report.term === 2).link).term, z = (i, more) => ({ ...y(2 * i, more), from: 2 * i - 1 });
assert(story(town([z(1), z(2)], { term: long })).includes("It lost money in every stretch of two years."));
assert(story(town([z(1), z(2, { loss: false })], { term: long })).some((t) => t.startsWith("It lost money at some time in years 1 to 2, and paid")));
assert(story(town([z(1), z(2, { people: 90 })], { term: long })).includes("It grew most in years 3 to 4, with about 85 more people."));
assert.deepEqual(new Set(all.map((a) => a.report.term)).size, 4, "a town of every length");
console.log(`ok: ${all.length} towns read as they were made, lot for lot, their districts too, and the history saves, deletes, archives and loads`);
