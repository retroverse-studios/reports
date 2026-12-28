// node tests/heroes.mjs, after python3 tools/heroes.py. The page's reading of each link beside the hero it came from: every number, and every floor drawn from its seed.
import { readFileSync } from "node:fs";
import assert from "node:assert/strict";
import { parse, key, steps } from "../site/phosphor-deep/link.js";
import game, { story } from "../site/phosphor-deep/game.js";
import * as history from "../site/history.js";

const { samples, more } = JSON.parse(readFileSync(new URL("../build/heroes.json", import.meta.url)));
const GLYPHS = " .#-|+><$!)[*", states = ["map", "dead", "won"], ends = {}, places = new Set();
const all = [...samples, ...more];
let drawn = 0, sure = 0, off = 0;
for (const [link, t] of all) {
  const r = parse(link), name = `${states[t.state]} ${t.dungeon} ${link}`;
  assert(r, name);
  assert.deepEqual([r.state, r.dungeon, r.depth, r.world, r.hpmax, r.atk, r.dfn, r.gold], [states[t.state], t.dungeon, t.depth, t.world, t.hpmax, t.atk, t.dfn, t.gold], name);
  assert.deepEqual([r.hard, r.slow, r.began, r.got, r.guard, r.potions, r.turns, r.low], [t.hard, t.slow, t.began, t.got, t.guard, t.potions, t.turns, t.low], name);
  assert.deepEqual(r.kills, t.kills, name);
  assert.deepEqual(r.done.map((v) => [v.dungeon, v.turns, v.low]), t.done, name);
  assert.equal(r.password && r.password.replace(" ", ""), t.word, `${name}: the password`);
  if (t.state === 1) {
    assert.deepEqual([r.at, r.killer, r.killerAt, r.lit], [t.at, t.killer, t.killerAt, t.lit[t.depth - 1]], name);
    assert.deepEqual(r.seen.map(String).sort(), t.seen[t.depth - 1].map(String).sort(), `${name}: the corridors walked`);
    assert.deepEqual(["$", "!", ")", "["].map((c) => t.left.filter((v) => v === c).length), Object.values(r.left), `${name}: what is left`);
  }
  r.floors.forEach((f, i) => {              // the floors, letter for letter, as tools/gen.py makes them
    const rows = f.tiles.map((row) => row.map((v) => GLYPHS[v]));
    for (const m of f.monsters) rows[m.y][m.x] = r.E.monsters[m.kind].letter;
    rows[f.start[1]][f.start[0]] = "@";
    assert.deepEqual(rows.map((v) => v.join("")), t.floors[i], `${name}: floor ${i + 1}`);
    assert(steps(f, f.start, f.stairs) > 0, name);
    assert.deepEqual(r.walked[i].lit, t.lit[i], `${name}: the rooms seen on floor ${i + 1}`);
    const got = new Set(r.walked[i].seen.map(String)), had = new Set(t.seen[i].map(String)), wrong = [...got].filter((v) => !had.has(v)).length + [...had].filter((v) => !got.has(v)).length;
    if (t.dungeon !== 6 || f.depth === t.depth) assert.equal(wrong, 0, `${name}: the corridors of floor ${i + 1}`);
    else { sure += had.size; off += wrong; }
    drawn++;
  });
  assert.equal(r.floors.length, t.floors.length, name);
  const told = [...story(r), game.line(r), game.title(r)];
  assert(told.length > 3 && told.every((l) => l && !/undefined|NaN|null|  |\bs\b(?<!'s)/.test(l)), `${name}: ${told.join(" / ")}`);
  assert(!told.some((l) => /\ban? (\w+)\b.*\ban? \1\b/i.test(l.split(" slept on")[0]) && / slept on/.test(l)), `${name}: the same beast twice: ${told.join(" / ")}`);
  ends[r.state] = (ends[r.state] || 0) + 1; places.add(`${r.state} ${t.dungeon}`);
}
let taken = 0, tried = 0;
for (const [link] of samples) {
  for (let i = 0; i < link.length; i++) assert.equal(parse(link.slice(0, i)), null, "part of a link is refused");
  for (let i = 1; i < link.length; i += 3) for (const c of "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_") if (c !== link[i]) { tried++; if (parse(link.slice(0, i) + c + link.slice(i + 1))) taken++; }
}
for (const bad of ["", "A" + samples[0][0].slice(1), samples[0][0] + "A", "C<script>", "C" + "_".repeat(60), "C" + "A".repeat(60)]) assert.equal(parse(bad), null, bad);
assert(off / sure < 0.03, `${off} of ${sure} corridor tiles in the Deep are wrong`);
assert(taken / tried < 0.01, `${taken} of ${tried} links with a wrong letter were taken`);

const store = new Map(), box = { getItem: (k) => store.get(k) ?? null, setItem: (k, v) => store.set(k, v) };
for (const [link] of samples) { const r = parse(link); history.put(box, "reports-phosphor-deep", { code: link, name: "", key: key(r), line: game.line(r) }); }
const saved = history.read(box, "reports-phosphor-deep").map((r) => ({ name: r.name, report: parse(r.code) }));
assert.equal(saved.length, samples.length);
assert(game.bests(saved).every((v) => v.every((x) => !/undefined|NaN/.test(x))));
for (const o of [...game.sorts, ...game.filters]) assert(saved.every((r) => o.get(r.report) !== undefined));
console.log(`ok: ${all.length} heroes read as they were (${ends.dead} dead, ${ends.map} on the road, ${ends.won} home with the Phosphor), and ${drawn} floors drawn as the game makes them. ${taken} of ${tried} links with one wrong letter were taken. In the Deep, where the page fills in half the corridors, ${off} of ${sure} tiles are wrong`);
console.log(samples.map(([l]) => "  " + game.line(parse(l))).join("\n"));
