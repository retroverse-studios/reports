// node tests/cases.mjs, after python3 tools/cases.py. The page plays each case again from its link: every reply at a turning point, the words, the facts, the trust and the ending as the game's own engine had them.
import { readFileSync } from "node:fs";
import assert from "node:assert/strict";
import { parse, key } from "../site/please-go-on/link.js";
import game, { measures, story, cased } from "../site/please-go-on/game.js";
import * as history from "../site/history.js";

const { samples, more } = JSON.parse(readFileSync(new URL("../build/cases.json", import.meta.url)));
const ends = new Set(), rules = new Set();
let replies = 0;
for (const c of [...samples, ...more]) {
  const r = parse(c.link), name = `${c.book} ${c.link}`;
  assert(r, name);
  assert.deepEqual([r.ending, r.asked, r.trust, [...r.flags].sort(), r.held.size - r.book.start.length], [c.ending, c.asked, c.trust, c.flags, c.words], name);
  if (!c.left.length) {                      // everything was sent: each reply, and where it came
    assert.deepEqual(r.steps.map((v) => v.at - 1), c.turns, name);
    r.steps.forEach((v) => {
      const [w, words, reply] = c.said[v.at - 1];
      assert.equal(v.w, w, name);
      if (v.words) { assert.deepEqual([v.words.join(" "), v.reply], [words, reply], name); replies++; }
      else assert(words.split(" ").includes(v.word), name);
    });
  } else r.steps.forEach((v) => { if (v.reply) { assert(c.said.some((q) => q[0] === v.w && (q[2] === v.reply || !v.words)), name); replies++; } });
  const keys = r.steps.filter((v) => v.key);
  assert(keys.length >= r.fewest && keys.at(-1).ending === r.ending, `${name}: ${keys.length} key questions, and the fewest is ${r.fewest}`);
  for (const m of measures(r)) assert(m.value >= 0 && m.value <= 100 && m.say && !/NaN|undefined/.test(m.say), `${name} ${m.name} ${m.value}`);
  assert(story(r).every((l) => l && !/undefined|NaN|null/.test(l)) && game.line(r) && game.title(r), name);
  ends.add(`${c.book} ${c.ending}`); r.steps.forEach((v) => v.rule && rules.add(v.reply));
}
assert.equal(ends.size, 12);
const sample = samples[0].link;
for (let i = 0; i < sample.length; i++) assert.equal(parse(sample.slice(0, i)), null, "part of a link is refused");
for (const bad of ["", "A" + sample.slice(1), sample + "A", "D<script>", "D" + "_".repeat(40), "D" + "A".repeat(40)]) assert.equal(parse(bad), null, bad);
let taken = 0, tried = 0;
for (const c of samples) for (let i = 1; i < c.link.length; i++) for (const x of "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_") if (x !== c.link[i]) { tried++; if (parse(c.link.slice(0, i) + x + c.link.slice(i + 1))) taken++; }
assert(taken / tried < 0.001, `${taken} of ${tried} links with a wrong letter were taken`);
assert.equal(cased("HE WAS ONLY ... WHEN I CAME UP, MR FENWICK. I'M SURE.", 0), "He was only ... when I came up, Mr Fenwick. I\u2019m sure.");

const store = new Map(), box = { getItem: (k) => store.get(k) ?? null, setItem: (k, v) => store.set(k, v) };
for (const c of samples) { const r = parse(c.link); history.put(box, "reports-please-go-on", { code: c.link, name: "", key: key(r), line: game.line(r) }); }
const saved = history.read(box, "reports-please-go-on").map((r) => ({ name: r.name, report: parse(r.code) }));
assert.equal(saved.length, samples.length);
assert(game.bests(saved).every((b) => b.length === 3 && !/undefined|NaN/.test(b.join())));
for (const o of [...game.sorts, ...game.filters]) assert(saved.every((r) => o.get(r.report) !== undefined));
console.log(`ok: ${samples.length + more.length} cases told as they were played: 12 endings of 12, ${replies} replies the same letter for letter, ${rules.size} different ones. ${taken} of ${tried} links with one wrong letter were taken`);
console.log(samples.map((c) => "  " + game.line(parse(c.link))).join("\n"));
