// node tests/tales.mjs, after python3 tools/tales.py. The page plays each run again from its link: every card, every bar and the ending as the game's own rules have them.
import { readFileSync } from "node:fs";
import assert from "node:assert/strict";
import { parse, key } from "../site/many-worlds/link.js";
import game, { story } from "../site/many-worlds/game.js";
import * as history from "../site/history.js";

const { samples, more } = JSON.parse(readFileSync(new URL("../build/tales.json", import.meta.url)));
const ends = new Set(), shown = new Set();
for (const t of [...samples, ...more]) {
  const r = parse(t.link), name = `${t.world} ${t.tale} ${t.link}`;
  assert(r, name);
  assert.deepEqual([r.tale, r.stakes, r.ending, r.won], [t.tale, t.stakes, t.ending, t.ending >= 8], name);
  assert.deepEqual(r.steps.map((v) => v.card), t.cards, `${name}: the cards`);
  assert.deepEqual(r.steps.map((v) => ["left", "right"][v.side]), t.sides, `${name}: the answers`);
  assert.deepEqual(r.steps.map((v) => v.after), t.stats, `${name}: the bars`);
  for (const v of r.steps) if (v.because !== null) {     // a card that came back names the answer that brought it
    const c = r.world.cards[v.card], from = r.steps[v.because];
    assert.equal(r.world.cards[from.card].set[from.side], c.req[0], `${name}: why card ${c.id} came`);
  }
  assert(story(r).length >= 3 && story(r).every((l) => !/undefined|NaN|null/.test(l)) && game.line(r) && game.title(r), name);
  ends.add(`${t.world} ${t.ending}`); t.cards.forEach((c) => shown.add(`${t.world} ${c}`));
}
const sample = samples[0].link;
for (let i = 0; i < sample.length; i++) assert.equal(parse(sample.slice(0, i)), null, "part of a link is refused");
for (const bad of ["", "A" + sample.slice(1), sample + "A", "B<script>", "B________", "BAAAAAAAA"]) assert.equal(parse(bad), null, bad);
let taken = 0, tried = 0;                   // a letter misread: the check and the run itself both have to fit
for (const t of samples) for (let i = 1; i < 9; i++) for (const c of "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_") if (c !== t.link[i]) { tried++; if (parse(t.link.slice(0, i) + c + t.link.slice(i + 1))) taken++; }
assert(taken / tried < 0.01, `${taken} of ${tried} links with a wrong letter were taken`);
assert.equal(new Set(samples.map((t) => key(parse(t.link)))).size, samples.length);

const store = new Map(), box = { getItem: (k) => store.get(k) ?? null, setItem: (k, v) => store.set(k, v) };
for (const t of samples) { const r = parse(t.link); history.put(box, "reports-many-worlds", { code: t.link, name: "", key: key(r), line: game.line(r) }); }
const saved = history.read(box, "reports-many-worlds").map((r) => ({ name: r.name, report: parse(r.code) }));
assert.equal(saved.length, samples.length);
const best = game.bests(saved);
assert.equal(best[0][1], `${samples.filter((t) => t.ending >= 8).length} of ${samples.length}`);
for (const o of [...game.sorts, ...game.filters]) assert(saved.every((r) => o.get(r.report) !== undefined));
console.log(`ok: ${samples.length + more.length} tales told as they were played: ${ends.size} endings of 66 and ${shown.size} cards. ${taken} of ${tried} links with one wrong letter were taken`);
console.log(samples.map((t) => "  " + game.line(parse(t.link))).join("\n"));
