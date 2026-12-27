// node tests/test.mjs, after python3 tools/simulate.py. The page's reading of each link beside the game it was made from, and the history.
import { readFileSync } from "node:fs";
import assert from "node:assert/strict";
import { parse, key } from "../site/lot-and-block/link.js";
import game, { story } from "../site/lot-and-block/game.js";
import * as history from "../site/history.js";

const all = JSON.parse(readFileSync(new URL("../build/samples.json", import.meta.url)));
for (const { name, link, report: t } of all) {
  const r = parse(link);
  assert(r, name);
  for (const k of ["chance", "land", "number", "level", "focus", "year", "city", "final", "people", "money"]) assert.equal(r[k], t[k], `${name}: ${k}`);
  assert.equal(r.bankrupt, !!t.bankrupt);
  assert.equal(r.years.length, t.years.length);
  const step = (list) => { let s = 1; while (Math.floor(Math.max(...list) / s) > 255) s *= 2; return s; }, sp = step(t.years.map((y) => y.pop)), sm = step(t.years.map((y) => y.funds));
  t.years.forEach((y, i) => {
    const v = r.years[i];
    assert(y.pop - v.people >= 0 && y.pop - v.people < sp && y.funds - v.money >= 0 && y.funds - v.money < sm, `${name}: year ${i + 1}`);
    assert.deepEqual([v.fires, v.flood, v.luck, v.loss, v.debt], [Math.min(3, y.fires), y.flood, y.luck, !!y.loss, !!y.debt]);
  });
  for (const s of r.stages) { const y = t.years[s.year - 1], [park, safety, school, health] = y.subj; assert.deepEqual(s.grades, [y.grade, safety, health, school, park], `${name}: grades of year ${s.year}`); }
  assert(link.length <= 124 && story(r).length > 2 && game.line(r));
  for (let i = 0; i < link.length; i++) assert.equal(parse(link.slice(0, i)), null, "part of a link is refused");
}
assert.equal(new Set(all.map((a) => key(parse(a.link)))).size, all.length, "every town has a key of its own");
for (const bad of ["", "B" + all[0].link.slice(1), all[0].link + "A", "A<script>", "A" + "_".repeat(123)]) assert.equal(parse(bad), null);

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
const town = (years, more) => ({ ...parse(all[0].link), years, city: 0, stages: [{ year: years.length, grades: [4, null, 4, 0, 0] }], ...more });
const y = (year, more) => ({ year, people: 5, money: 9, fires: 0, flood: 0, luck: 0, loss: true, debt: false, ...more });
assert(story(town([y(1), y(2)])).includes("It lost money every year."));
assert(story(town([y(1), y(2, { loss: false })])).some((t) => t.startsWith("It lost money in year 1, and paid")));
assert.equal(story(town([])).length, 1);
console.log(`ok: ${all.length} towns read as they were made, and the history saves, deletes, archives and loads`);
