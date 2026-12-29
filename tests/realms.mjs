// node tests/realms.mjs, after python3 tools/realms.py. The page plays each game again from its link, and every move must leave the land as the game's own model did.
import { readFileSync } from "node:fs";
import assert from "node:assert/strict";
import { parse, key, ATTACK } from "../site/stake-and-claim/link.js";

const { samples, more } = JSON.parse(readFileSync(new URL("../build/realms.json", import.meta.url)));
const all = [...samples, ...more], HOW = { "home taken": "home", "squares counted": "squares", "stores counted": "stores" }, how = {}, tips = {};
let moves = 0;
for (const [link, f] of all) {
  const r = parse(link), name = `game ${f.number} ${link}`;
  assert(r, name);
  assert.deepEqual([r.number, r.level, r.clear, r.turns, r.winner, r.how], [f.land, f.level, f.clear, f.turn, f.winner, HOW[f.how]], name);
  how[r.how] = (how[r.how] || 0) + 1;
  // the model's log has a look and what followed it as two moves; the page has them as one step
  let k = 0;
  const same = (g, [own, up, seen, ...stores], what) => {
    const both = [g.own.join(""), g.up.join(""), g.seen.flat().map(Number).join(""), ...g.food, ...g.gold];
    assert.deepEqual(both.slice(0, 3), [own, up, seen], `${name}: ${what}`);
    return [both.slice(3), stores];
  };
  r.steps.forEach((s, i) => {
    if (s.look !== null) { const [a, b] = same(s.before, f.states[k++], `the look on turn ${s.turn}`); assert.deepEqual(a, b, name); }
    const [mine, model] = same(s.after, f.states[k++], `turn ${s.turn}`), next = r.steps[i + 1];
    // the model has already paid the next player's income; the page does it as that turn begins
    if (next) { const q = next.p; mine[q] = next.before.food[q]; mine[2 + q] = next.before.gold[q]; }
    assert.deepEqual(mine, model, `${name}: the stores after turn ${s.turn}`);
    assert.deepEqual(s.held, f.squares[i], name);
  });
  assert.equal(k, f.states.length, name);
  moves += k;
  f.cards.forEach((c, p) => {
    const m = r.cards[p];
    tips[c.tip] = (tips[c.tip] || 0) + 1;
    assert.deepEqual([m.looked, m.chances, m.idle, m.rich, m.sites, m.squares, m.lost, m.food, m.gold, m.foodIn, m.goldIn, m.tip], [c.looked, c.chances, c.idle, c.rich, c.sites, c.squares, c.lost, c.food, c.gold, c.food_in, c.gold_in, c.tip], `${name}: the card`);
    assert.equal(r.steps.filter((s) => s.p === p && s.what === ATTACK).length, m.took, name);
  });
  // part of a link, or a link with a letter changed, is refused
  assert.equal(parse(link.slice(0, -1)), null);
  for (const at of [3, 9, link.length >> 1, link.length - 2]) { const other = link[at] === "7" ? "8" : "7"; assert.equal(parse(link.slice(0, at) + other + link.slice(at + 1)), null, `a wrong letter: ${name}`); }
}
assert.equal(new Set(all.map(([l]) => key(parse(l)))).size, all.length);
console.log(`${all.length} games of Stake & Claim played again, ${moves} moves. Ended by:`, how, "Tips:", tips);
