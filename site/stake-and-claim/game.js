// Stake & Claim's report: a page of history, with a map that plays the game again.
import { el as make } from "../shell.js";
import { el, s, text, table, and } from "../draw.js";
import { parse, key, W, H, N, PLAIN, HILL, WOOD, WATER, BARE, FARM, MINE, FORT, NOTHING, CLAIM, ATTACK, GAVE, HOMES, beside } from "./link.js";

const RIVAL = ["", "an easy rival", "a normal rival", "a hard rival"], LAND = ["plain", "hill", "wood", "water"], THING = ["nothing", "farm", "mine", "fort"], REALM = ["red", "blue"];
export const square = (i) => "ABCDEFGH"[i % W] + (Math.floor(i / W) + 1);
const who = (r, p) => (r.two ? ["Red", "Blue"][p] : ["you", "the rival"][p]);
const Who = (r, p) => { const w = who(r, p); return w[0].toUpperCase() + w.slice(1); };
const whose = (r, p) => (r.two ? ["Red\u2019s", "Blue\u2019s"][p] : ["your", "the rival\u2019s"][p]);
const some = (n, one, more = one + "s") => `${n} ${n === 1 ? one : more}`;
const times = (n) => (n === 1 ? "once" : n === 2 ? "twice" : `${n} times`);
const versus = (r) => (r.two ? "Two players" : `One player against ${RIVAL[r.level]}`);
const loser = (r) => 1 - r.winner;
const headline = (r) => (r.winner === 2 ? `${r.name}, divided` : r.how === "home" ? `The fall of ${whose(r, loser(r))} home` : r.how === "gave" ? `${Who(r, loser(r))} gave up ${r.name}` : `${Who(r, r.winner)} ${!r.two && !r.winner ? "hold" : "holds"} ${r.name}`);
const title = (r) => `${r.name}: ${r.winner === 2 ? "a draw" : `${who(r, r.winner)} won`}`;
const STAMP = { home: "Home taken", squares: "Squares counted", stores: "Stores counted", gave: "Given up" };

// ---------------------------------------------------------------- the words
const mine = (r, p) => r.steps.filter((v) => v.p === p);
export function inWhich(r) {               // the line under the title, as an old book has it
  const p = r.two && r.winner !== 2 ? r.winner : 0, st = r.stats[p], c = r.cards[p], did = [];
  if (st.claim) did.push(`${r.two ? "stakes" : "stake"} ${some(st.claim, "claim")}`);
  if (c.sites) did.push(`${r.two ? "builds" : "build"} ${and([[st.farm, "farm"], [st.mine, "mine"]].filter(([n]) => n).map(([n, w]) => some(n, w)))}`);
  if (st.took - (r.how === "home" && r.winner === p)) did.push(`${r.two ? "takes" : "take"} ${some(st.took - (r.how === "home" && r.winner === p), "square")} by force`);
  if (r.how === "home") did.push(r.winner === p ? `${r.two ? "takes" : "take"} ${whose(r, 1 - p)} home on turn ${r.turns}` : `lose your home on turn ${r.turns}`);
  else if (r.how === "gave") did.push(r.winner === p ? `${r.two ? "sees" : "see"} ${who(r, 1 - p)} give up on turn ${r.turns}` : `give up on turn ${r.turns}`);
  else did.push(r.held[0] === r.held[1] ? `${r.two ? "ends" : "end"} level at ${r.held[0]} squares, with ${[0, 1].map((k) => r.last.food[k] + r.last.gold[k]).sort((a, b) => (r.winner === p ? b - a : a - b)).join(" food and gold in store to ")}` : `${r.two ? "ends" : "end"} with ${some(r.held[p], "square")} to ${r.held[1 - p]}`);
  return `In which ${who(r, p)} ${and(did)}.`;
}
export function told(r, v, brief) {        // one turn, in words. brief: 1 without the look, 2 without what was lost too
  const out = [], land = LAND[r.land[v.at]];
  if (v.look !== null && !brief) out.push(`looked round ${square(v.look)}${v.found.length ? ` and saw ${some(v.found.length, "new square")}` : ""}`);
  if (v.what === CLAIM) out.push(`staked a claim on ${square(v.at)}, ${land}, for ${v.paid} food`);
  else if (v.what === ATTACK) out.push(HOMES.includes(v.at) ? `took ${whose(r, 1 - v.p)} home for ${v.paid} gold` : `took ${square(v.at)} from ${who(r, 1 - v.p)} for ${v.paid} gold${v.lost && brief !== 2 ? `, and the ${THING[v.lost]} there was lost` : ""}`);
  else if (v.what === GAVE) out.push("gave up");
  else if (v.what !== NOTHING) out.push(`built a ${THING[v.what - 1]} on ${square(v.at)}, ${land}, for ${v.paid} gold`);
  else out.push(v.look === null || brief ? "did nothing" : "did nothing more");
  return out.join(", and ").replace(", and did", " and did");
}
const signs = (r) => r.steps.map((v) => Math.sign(v.held[0] - v.held[1]));
export const leads = (r) => signs(r).filter(Boolean).filter((v, i, a) => i && v !== a[i - 1]).length;

// The step the game turned at: for a home taken, when the winner came to stand beside it for good; if not, when the lead was won for good.
export function turned(r) {
  const all = signs(r), end = r.steps.length - 1;
  if (r.how === "home") {
    const home = HOMES[loser(r)];
    let i = end;
    while (i > 0 && r.X.touches(r.steps[i - 1].after, r.winner, home)) i--;
    return { at: i, kind: "siege" };
  }
  const want = r.winner === 2 || r.how === "stores" ? 0 : r.how === "gave" ? all[end] : r.winner ? -1 : 1;
  let i = end;
  while (i > 0 && all[i - 1] === want) i--;
  if (i > 1 && all.slice(0, i).some((v) => v && v !== want)) return { at: i, kind: want ? "lead" : "level" };
  // the lead never went the other way: the end of the ten steps in which it grew most
  const gap = r.steps.map((v) => (v.held[0] - v.held[1]) * (want || 1));
  let best = 0, most = -99;
  gap.forEach((g, k) => { const d = g - (k >= 10 ? gap[k - 10] : 0); if (d > most) { most = d; best = k; } });
  return want ? { at: best, kind: "away" } : { at: i, kind: "level" };
}
function deeds(r, from, to, p) {            // what p did between two steps, counted
  const v = r.steps.slice(from, to + 1).filter((x) => x.p === p), n = (k) => v.filter((x) => x.what === k).length, out = [];
  if (n(CLAIM)) out.push(`staked ${some(n(CLAIM), "claim")}`);
  const built = [[n(2), "farm"], [n(3), "mine"], [n(4), "fort"]].filter(([k]) => k);
  if (built.length) out.push(`built ${and(built.map(([k, w]) => some(k, w)))}`);
  if (n(ATTACK)) out.push(`took ${some(n(ATTACK), "square")}`);
  if (n(NOTHING)) out.push(`let ${some(n(NOTHING), "turn")} go by`);
  return out.length ? and(out) : "did nothing";
}
export function turnStory(r) {
  const t = turned(r), v = r.steps[t.at], end = r.steps.at(-1), out = [], w = r.winner, them = who(r, v.p);
  if (t.kind === "siege") {
    const l = loser(r), home = HOMES[l], its = r.two ? whose(r, l) : ["yours", "the rival\u2019s"][l], rival = who(r, l);
    const fort = r.steps.filter((x, i) => i < t.at && x.p === l && x.what === 4 && x.at === v.at).at(-1), by = (x) => beside[home].filter((i) => x.before.own[i] === w + 1);
    out.push(`On turn ${v.turn} ${who(r, w)} ${v.what === ATTACK ? "took" : "claimed"} ${square(v.at)}, beside ${whose(r, l)} home, and stood beside it from then on.${v.lost === FORT && fort ? ` A fort had been there since turn ${fort.turn}, and a home cannot be taken while a fort of its own stands beside it.` : ""}`);
    const price = r.X.attackCost(end.before, w, home), near = beside[home].filter((i) => end.before.own[i] === l + 1).length;
    out.push(`After that it was a matter of gold. The home cost ${price} on turn ${end.turn}, and ${who(r, w)} had ${end.before.gold[w]}.${near ? ` Each square beside it that was still ${its} put 3 on the price, and there ${near === 1 ? "was one" : `were ${near}`}.` : ` No square beside it was ${its} by then, or the price would have been higher.`}`);
    const theirs = r.steps.map((x, i) => ({ x, i })).filter(({ x }) => x.p === l), during = theirs.filter(({ i }) => i > t.at);
    const back = during.filter(({ x }) => by(x).length === 1 && x.at !== by(x)[0] && r.X.can(x.before, l, ATTACK, by(x)[0])).at(-1);
    if (back) { const x = back.x, i = by(x)[0]; out.push(`There was something to try. On turn ${x.turn} ${rival} could have taken ${square(i)} back: it cost ${r.X.attackCost(x.before, l, i)} gold, and ${rival} had ${x.before.gold[l]}. ${Who(r, l)} ${told(r, x, 2)} instead.`); }
    if (!(v.lost === FORT)) {
      const could = theirs.filter(({ x }) => x.what !== 4 && !beside[home].some((i) => x.before.own[i] === l + 1 && x.before.up[i] === FORT) && beside[home].some((i) => r.X.can(x.before, l, 4, i))).at(-1);
      if (could) out.push(`A home cannot be taken while a fort of its own stands beside it. ${Who(r, l)} could last have built one on turn ${could.x.turn}, and ${told(r, could.x, 2)} instead.`);
      else if (!r.stats[l].fort) out.push(`A home cannot be taken while a fort of its own stands beside it. A fort needs a square with nothing built on it, and ${rival} never had one there with the gold to hand.`);
    }
    if (end.before.own.filter((k) => k === l + 1).length > end.before.own.filter((k) => k === w + 1).length) out.push(`${Who(r, l)} held more squares, ${r.X.held(end.before, l)} to ${r.X.held(end.before, w)}. With the home gone they do not count.`);
    return out;
  }
  const hi = Math.max(...v.held), lo = Math.min(...v.held), n = leads(r);
  if (t.kind === "lead") out.push(`On turn ${v.turn} ${who(r, w === 2 ? 0 : r.how === "gave" ? (v.held[0] > v.held[1] ? 0 : 1) : w)} went ahead, ${hi} squares to ${lo}, and stayed ahead. The lead changed hands ${times(n)} in the game.`);
  else if (t.kind === "level") out.push(`From turn ${v.turn} the two realms were level, at ${v.held[0]} squares each, and they ended level. So the stores were counted: ${who(r, 0)} had ${r.last.food[0]} food and ${r.last.gold[0]} gold, ${who(r, 1)} ${r.last.food[1]} and ${r.last.gold[1]}.`);
  else out.push(`${n ? "The lead was settled early." : "The lead never changed hands."} ${Who(r, v.held[0] > v.held[1] ? 0 : 1)} pulled away most in the five turns to turn ${v.turn}, when it stood at ${hi} squares to ${lo}.`);
  const from = Math.max(0, t.at - 9);
  if (t.at > 1) out.push(`In the turns from ${r.steps[from].turn} to ${v.turn}, ${who(r, 0)} ${deeds(r, from, t.at, 0)}, and ${who(r, 1)} ${deeds(r, from, t.at, 1)}.`);
  if (t.kind === "lead") out.push(`The move that did it: ${them} ${told(r, v, 1)}.`);
  return out;
}
const list = (turns) => (turns.length > 8 ? `${turns.slice(0, 7).join(", ")} and ${turns.length - 7} more` : and(turns.map(String)));
export function notes(r) {                  // what is worth another look: [how much it matters, the words]
  const out = [];
  for (const p of r.two ? [0, 1] : [0]) {
    const I = Who(r, p), them = who(r, 1 - p), st = r.stats[p], c = r.cards[p], turns = mine(r, p), home = HOMES[1 - p];
    const chance = turns.filter((v) => v.at !== home && r.X.can(v.before, p, ATTACK, home));
    if (chance.length) { const v = chance[0]; out.push([2, `On turn ${v.turn} ${who(r, p)} could have taken ${whose(r, 1 - p)} home and won. It cost ${r.X.attackCost(v.before, p, home)} gold, and ${who(r, p)} had ${v.before.gold[p]}. ${I} ${told(r, v, 2)} instead.${chance.length > 1 ? ` The chance was there on ${chance.length} turns in all.` : ""}`]); }
    const idle = turns.filter((v) => v.what === NOTHING && v.before.own.some((_, i) => [1, 2, 3, 4, 5].some((k) => r.X.can(v.before, p, k, i))));
    if (idle.length >= 2) out.push([idle.length / 8, `${I} let ${idle.length} turns go by with something to do and the means to do it: turn${idle.length === 1 ? "" : "s"} ${list(idle.map((v) => v.turn))}.`]);
    const hit = r.steps.filter((v) => v.p !== p && v.what === ATTACK && v.at !== HOMES[p]), gone = hit.filter((v) => v.lost);
    if (hit.length >= 3 && hit.length >= st.took) out.push([hit.length / 10, `${Who(r, 1 - p)} took ${hit.length} of ${whose(r, p)} squares by force${gone.length ? `, and what stood on ${gone.length === hit.length ? "them" : `${gone.length} of them`} was lost` : ""}. ${st.fort ? `${I} built ${some(st.fort, "fort")}.` : `${I} built no fort. No square beside a fort can be taken while it stands.`}`]);
    if (st.miss >= 4 && st.miss > st.look) out.push([st.miss / 14, `${I} passed up a look round on ${st.miss} turns. A look is free, and the turn is still there to use.`]);
    const poorM = st.mine - st.mineRich, poorF = st.farm - st.farmRich;
    if (poorM >= 2) out.push([poorM / 9, `${poorM === st.mine ? "None" : `Only ${st.mineRich}`} of ${whose(r, p)} ${some(st.mine, "mine")} stood on a hill. There a mine brings 2 gold a turn, and anywhere else 1.`]);
    if (poorF >= 2) out.push([poorF / 9, `${poorF} of ${whose(r, p)} ${some(st.farm, "farm")} stood off the plain. On plain a farm brings 2 food a turn, and anywhere else 1.`]);
    if (c.gold >= r.E.tips.hoard) out.push([c.gold / 60, `${I} ended with ${c.gold} gold unspent.`]);
    if (c.food >= r.E.tips.glut && st.farm) out.push([c.food / 220, `${I} ended with ${c.food} food. Food pays for claims and nothing else. A mine in place of a farm would have brought gold.`]);
    const ten = turns.find((v) => v.turn === 10);
    if (ten && ten.held[1 - p] - ten.held[p] >= 3) out.push([(ten.held[1 - p] - ten.held[p]) / 10, `By turn 10 ${them} held ${ten.held[1 - p]} squares to ${ten.held[p]}.`]);
  }
  return out.sort((a, b) => b[0] - a[0]).slice(0, r.two ? 6 : 4).map((v) => v[1]);
}
export function measures(r) {
  const share = (a, b) => (a + b ? Math.round((100 * a) / (a + b)) : 50), earned = [0, 1].map((p) => mine(r, p).reduce((n, v) => n + r.X.income(v.before, p).reduce((a, b) => a + b), 0));
  const of = (name, value, say) => ({ name, value: [0, 1].map((p) => Math.round(value(r.stats[p], r.cards[p], p))), say: [0, 1].map((p) => say(r.stats[p], r.cards[p], p)) });
  const out = [of("Land", (a, c, p) => share(r.held[p], r.held[1 - p]), (a, c, p) => some(r.held[p], "square")),
    of("Income", (a, c, p) => share(earned[p], earned[1 - p]), (a, c, p) => `${earned[p]} food and gold in all`),
    of("Sites", (a, c) => (c.sites ? (100 * c.rich) / c.sites : 0), (a, c) => (c.sites ? `${c.rich} of ${some(c.sites, "farm or mine", "farms and mines")} on the best land` : "no farms or mines"))];
  if (!r.clear) out.push(of("Looking", (a, c) => (c.chances ? (100 * c.looked) / c.chances : 100), (a, c) => `${c.looked} looks in ${some(c.chances, "chance")}`));
  const did = (p) => mine(r, p).filter((v) => v.what !== NOTHING).length;
  out.push(of("Busy", (a, c, p) => (100 * did(p)) / Math.max(1, mine(r, p).length), (a, c, p) => `${did(p)} of ${some(mine(r, p).length, "turn")} used`),
    of("Fight", (a, c) => share(c.took, c.lost), (a, c) => `${some(c.took, "square")} taken, ${c.lost} lost`));
  return out;
}

// ---------------------------------------------------------------- the map
const block = (rows, x, y, w, h, cls) => s("path", { class: cls, d: rows.flatMap((v, j) => [0, 1, 2, 3].filter((i) => (v >> i) & 1).map((i) => `M${x + i * w} ${y + j * h}h${w}v${h}h-${w}z`)).join("") });
const SIGN = [                              // plain, hill, wood and water, as an old map draws them, in a box of 44 by 26
  "M9 19v-5M12 19v-7M15 19v-5M28 13v-5M31 13v-7M34 13v-5",
  "M4 21q8-15 16 0M17 21q9-19 19 0M9 21q2-6 5-8M25 21q2-8 5-11",
  "M11 21v-6M11 16l-6 0 6-11 6 11zM24 23v-6M24 18l-7 0 7-12 7 12zM36 20v-6M36 15l-5 0 5-9 5 9z",
  "M5 9q5-5 10 0t10 0t10 0M9 16q5-5 10 0t10 0t10 0M5 23q5-5 10 0t10 0t10 0"];
export function map(r, g, words, o = {}) {  // o: view (whose sight, or null for all of it), at (a square just changed), look, rings (a list)
  const A = 62, B = 56, M = 20, out = s("svg", { viewBox: `0 0 ${W * A + M + 2} ${H * B + M + 2}`, class: "map", role: "img", "aria-label": words });
  for (let x = 0; x < W; x++) out.append(text(M + x * A + A / 2, 14, "ABCDEFGH"[x], { "text-anchor": "middle", class: "edge" }));
  for (let y = 0; y < H; y++) out.append(text(8, M + y * B + B / 2 + 5, y + 1, { "text-anchor": "middle", class: "edge" }));
  for (let i = 0; i < N; i++) {
    const x = M + (i % W) * A, y = M + Math.floor(i / W) * B, own = g.own[i], seen = o.view === undefined || o.view === null || g.seen[o.view][i], land = r.land[i], c = s("g", { transform: `translate(${x} ${y})` }), names = [square(i)];
    if (!seen && !own) { c.append(s("rect", { width: A, height: B, class: "unseen" })); names.push("not seen yet"); }
    else {
      c.append(s("rect", { width: A, height: B, class: seen ? `land ${LAND[land]}` : "unseen" }));
      if (!own) { c.append(s("path", { d: SIGN[land], transform: `translate(${(A - 44) / 2} ${(B - 28) / 2})`, class: `sign ${LAND[land]}` })); names.push(LAND[land]); }
      else {
        c.append(s("rect", { x: 1, y: 1, width: A - 2, height: B - (seen ? 17 : 2), class: `own ${REALM[own - 1]}${seen ? "" : " dim"}` }));
        const home = HOMES.includes(i), pic = home ? "home" : ["bare", "farm", "mine", "fort"][g.up[i]];
        if (seen) { c.append(block(r.E.pictures[pic], A / 2 - 13.5, 6, 9, 5.6, "pic"), s("path", { d: SIGN[land], transform: `translate(${(A - 26) / 2} ${B - 15.5}) scale(.6 .52)`, class: `sign ${LAND[land]}` })); names.push(LAND[land], home ? `${whose(r, HOMES.indexOf(i))} home` : `${whose(r, own - 1)} ${g.up[i] ? THING[g.up[i]] : "claim"}`); }
        else names.push(`${whose(r, own - 1)}, and not seen`);
      }
    }
    c.append(s("rect", { width: A, height: B, class: "grid" }), s("title", {}, names.join(", ")));
    out.append(c);
  }
  const ring = (i, cls) => out.append(s("rect", { x: M + (i % W) * A + 2.5, y: M + Math.floor(i / W) * B + 2.5, width: A - 5, height: B - 5, class: cls }));
  (o.rings || []).forEach((i) => ring(i, "ringed"));
  if (o.look !== undefined && o.look !== null) ring(o.look, "looked");
  if (o.at !== undefined && o.at !== null) ring(o.at, "now");
  return out;
}
const swatch = (r) => { const p = el("p", "", "key"); [0, 1].forEach((k) => { const e = el("span"); e.append(el("i", "", REALM[k]), Who(r, k)); p.append(e); }); return p; };

const seat = { code: "", at: 0, view: "all", timer: 0 };      // where the map stands. It lasts while the page is open
function player(root, r) {
  const box = root.querySelector(".replay");
  if (seat.code !== r.code) Object.assign(seat, { code: r.code, at: r.steps.length, view: "all" });
  clearInterval(seat.timer);
  seat.timer = 0;
  const shown = el("div", "", "shown"), say = el("p", "", "said-now"), stores = el("div", "", "stores"), bar = el("div", "", "deck-row"), slide = make("input", "", { type: "range", min: 0, max: r.steps.length, value: seat.at });
  slide.setAttribute("aria-label", "The turn shown on the map");
  const go = (n, by) => { seat.at = Math.max(0, Math.min(r.steps.length, n)); if (by !== "play") stop(); paint(); };
  const stop = () => { clearInterval(seat.timer); seat.timer = 0; play.textContent = "Play"; };
  const button = (words, label, act) => { const b = make("button", words, { type: "button", className: "btn", onclick: act }); if (label) b.setAttribute("aria-label", label); return b; };
  const play = button("Play", "", () => {
    if (seat.timer) return stop();
    if (seat.at === r.steps.length) go(0);
    play.textContent = "Stop";
    seat.timer = setInterval(() => { if (!box.isConnected) return clearInterval(seat.timer); go(seat.at + 1, "play"); if (seat.at === r.steps.length) stop(); }, 850);
  });
  slide.oninput = () => go(+slide.value);
  bar.append(button("\u25c0", "One move back", () => go(seat.at - 1)), play, button("\u25b6", "One move on", () => go(seat.at + 1)), slide);
  const view = el("div", "", "views"), pick = (v, words) => { const b = button(words, "", () => { seat.view = v; paint(); }); b.dataset.v = v; return b; };
  if (!r.clear && !r.two) view.append(pick("all", "The whole land"), pick("0", "What you had seen"), pick("1", "What the rival had seen"));
  if (!r.clear && r.two) view.append(pick("all", "The whole land"), pick("0", "What had been seen"));
  function paint() {
    const n = seat.at, v = n ? r.steps[n - 1] : null, g = v ? v.after : r.begin, held = v ? v.held : [1, 1], sight = seat.view === "all" ? null : +seat.view;
    shown.replaceChildren(map(r, g, v ? `The land after turn ${v.turn}, ${who(r, v.p)}: ${held[0]} squares to ${held[1]}` : "The land as the game began", { view: sight, at: v && v.at, look: v && v.look }));
    say.replaceChildren(el("b", v ? `Turn ${v.turn}. ` : "The start. "), v ? `${Who(r, v.p)} ${told(r, v)}.` : "Two homes, and a land to find out about.");
    stores.replaceChildren(table(["", "Squares", "Food", "Gold"], [0, 1].map((p) => [Who(r, p), held[p], g.food[p], g.gold[p]]), "count"));
    slide.value = n;
    slide.setAttribute("aria-valuetext", v ? `Turn ${v.turn}, ${who(r, v.p)}` : "The start");
    view.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.v === seat.view)));
    root.querySelectorAll(".course .hair").forEach((h) => h.dispatchEvent(new CustomEvent("move", { detail: n })));
  }
  box.replaceChildren(shown, bar, say, stores, view);
  box.go = go;
  paint();
}

// ---------------------------------------------------------------- the charts: squares, gold and food turn by turn, and what each turn was used for
const PICS = (r) => ["", "bare", "farm", "mine", "fort"].map((k) => k && r.E.pictures[k]).concat([[2, 2, 2, 7, 2]]);      // the last is the cartridge's sword
function course(root, r) {
  const box = root.querySelector(".course"), say = root.querySelector(".went .say");
  if (!box) return;
  const w = Math.max(290, box.clientWidth || 640), narrow = w < 560, L = narrow ? 30 : 84, R = narrow ? 8 : 92, all = r.steps.length, x = (n) => L + ((w - L - R) * n) / all, g = s("svg", { class: "chart", role: "img", "aria-label": "Squares held, gold and food in store, and what each turn was used for. The chronicle at the end has it in words." });
  let y0 = 26;
  const panel = (name, tall, get, step) => {
    g.append(text(0, narrow ? y0 - 8 : y0 + 12, name, { class: "strong" }));
    const most = Math.ceil(Math.max(step, ...[0, 1].flatMap((p) => get(p).map((v) => v[1]))) / step) * step, y = (n) => y0 + tall * (1 - n / most);
    for (let n = 0; n <= most; n += most / step > 3 ? step * Math.ceil(most / step / 3) : step) g.append(s("line", { x1: L, x2: w - R, y1: y(n), y2: y(n), class: n ? "ring" : "rim" }), ...(narrow || n ? [text(L - 6, y(n) + 5, n, { "text-anchor": "end" })] : []));
    const ends = [0, 1].map((p) => get(p).at(-1)[1]), put = ends.map(y), hi = ends[0] >= ends[1] ? 0 : 1, gap = 18 - Math.abs(put[0] - put[1]);
    if (gap > 0) { put[hi] -= gap / 2; put[1 - hi] += gap / 2; }
    for (const p of [1, 0]) {
      const d = get(p);
      g.append(s("path", { d: d.map(([a, v], i) => (i ? `H${x(a).toFixed(1)}V${y(v).toFixed(1)}` : `M${x(a).toFixed(1)} ${y(v).toFixed(1)}`)).join("") + `H${x(all).toFixed(1)}`, class: `line ${REALM[p]}` }));
      if (!narrow) g.append(text(w - R + 8, put[p] + 5, `${Who(r, p)} ${ends[p]}`, { class: "strong" }));
    }
    y0 += tall + 34;
  };
  const t = turned(r), tx = x(t.at + 1), right = tx > w - 170;
  panel("Squares", narrow ? 130 : 170, (p) => [[0, 1], ...r.steps.map((v, i) => [i + 1, v.held[p]])], 5);
  g.append(s("line", { x1: tx, x2: tx, y1: 14, y2: y0 - 34, class: "turnline" }), text(tx + (right ? -6 : 6), 12, `${t.kind === "siege" ? "At the home" : "The turn"}, turn ${r.steps[t.at].turn}`, { "text-anchor": right ? "end" : "start", class: "turnword" }));
  panel("Gold", 62, (p) => [[0, r.begin.gold[p]], ...r.steps.map((v, i) => [i + 1, v.after.gold[p]])], 10);
  panel("Food", 62, (p) => [[0, r.begin.food[p]], ...r.steps.map((v, i) => [i + 1, v.after.food[p]])], 10);
  const pics = PICS(r), cell = (2 * (w - L - R)) / all, px = Math.min(5, Math.max(1.6, (cell - 3) / 3)), py = Math.min(4, px * .95);
  for (const p of [0, 1]) {
    if (narrow) g.append(text(0, y0 - 8, `${Who(r, p)}, turn by turn`, { class: "strong" })); else g.append(text(0, y0 + 14, Who(r, p), { class: "strong" }));
    r.steps.forEach((v, i) => {
      if (v.p !== p) return;
      const cx = x(i - p) + cell / 2, one = s("g", { class: `deed ${REALM[p]}` });
      if (v.what === NOTHING || v.what === GAVE) one.append(s("circle", { cx, cy: y0 + 10, r: Math.min(3.4, cell / 3), class: "none" }));
      else one.append(v.at === HOMES[1 - p] ? block(r.E.pictures.home, cx - 1.5 * px, y0, px, py, "did") : block(pics[v.what], cx - 1.5 * px, y0, px, py, "did"));
      if (v.look !== null) one.append(s("circle", { cx, cy: y0 + 5 * py + 7, r: Math.min(2.2, cell / 4), class: "eye" }));
      one.append(s("title", {}, `Turn ${v.turn}: ${who(r, p)} ${told(r, v)}`));
      g.append(one);
    });
    y0 += narrow ? 56 : 38;
  }
  for (let n = 1; n <= r.turns; n += n === 1 ? 9 : 10) g.append(text(x(Math.min(all, 2 * n - 1)), y0 + (narrow ? -16 : 4), n, { "text-anchor": "middle" }));
  if (!narrow) g.append(text(0, y0 + 4, "Turn"));
  const hair = s("line", { y1: 18, y2: y0 - 12, class: "hair" });
  hair.addEventListener("move", (e) => { hair.setAttribute("x1", x(e.detail)); hair.setAttribute("x2", x(e.detail)); });
  g.append(hair);
  g.setAttribute("viewBox", `0 0 ${w} ${y0 + 12}`);
  const where = (e) => { const b = g.getBoundingClientRect(); return Math.round(((((e.clientX - b.left) * w) / b.width - L) / (w - L - R)) * all); }, rest = "Point at a turn to read it. Press on one and the map goes to it.";
  g.addEventListener("pointermove", (e) => { const n = where(e), v = r.steps[n - 1]; if (!v) { say.textContent = rest; return; } say.replaceChildren(el("b", `Turn ${v.turn}. `), `${Who(r, v.p)} ${told(r, v)}. Squares: ${v.held[0]} and ${v.held[1]}.`); });
  g.addEventListener("pointerleave", () => { say.textContent = rest; });
  g.addEventListener("click", (e) => { const p = root.querySelector(".replay"); p.go(where(e)); });
  say.textContent = rest;
  box.replaceChildren(g);
  hair.dispatchEvent(new CustomEvent("move", { detail: seat.code === r.code ? seat.at : all }));
}
function radar(r) {
  const m = measures(r), n = m.length, W_ = 440, H_ = 350, X = W_ / 2, Y = 180, Q = 122, at = (i, v) => { const a = -Math.PI / 2 + (i * 2 * Math.PI) / n; return [X + Math.cos(a) * Q * v, Y + Math.sin(a) * Q * v]; };
  const line = (get) => m.map((x, i) => at(i, get(x)).map((v) => v.toFixed(1)).join(",")).join(" "), g = s("svg", { viewBox: `0 0 ${W_} ${H_}`, class: "radar", role: "img", "aria-label": m.map((x) => `${x.name}: ${who(r, 0)} ${x.value[0]}, ${who(r, 1)} ${x.value[1]}`).join(". ") });
  for (const v of [.25, .5, .75, 1]) g.append(s("polygon", { points: line(() => v), class: v === 1 ? "rim" : "ring" }));
  m.forEach((_, i) => { const [x, y] = at(i, 1); g.append(s("line", { x1: X, y1: Y, x2: x, y2: y, class: "ring" })); });
  for (const p of [1, 0]) {
    g.append(s("polygon", { points: line((x) => x.value[p] / 100), class: `shape ${REALM[p]}` }));
    m.forEach((x, i) => { const [cx, cy] = at(i, x.value[p] / 100), dot = s("circle", { cx, cy, r: 4.5, class: `dot ${REALM[p]}` }); dot.append(s("title", {}, `${Who(r, p)}, ${x.name.toLowerCase()}: ${x.say[p]}`)); g.append(dot); });
  }
  m.forEach((x, i) => { const [lx, ly] = at(i, 1.1), side = Math.abs(lx - X) < 5 ? "middle" : lx > X ? "start" : "end"; g.append(text(lx, ly + (side === "middle" ? (ly < Y ? -4 : 16) : 5), x.name, { "text-anchor": side, class: "strong" })); });
  return g;
}

// ---------------------------------------------------------------- the page of history
function draw(root, r, o) {
  const sheet = (cls, head) => { const x = el("section", "", "sheet " + cls); if (head) x.append(el("h2", head)); return x; };
  const front = sheet("cover"), name = make("input", "", { value: o.name, maxLength: o.most, placeholder: "Name this game", autocomplete: "off", spellcheck: false }), named = el("p", "", "named"), nums = el("dl", "", "nums");
  name.setAttribute("aria-label", "The game's name");
  name.oninput = () => { named.querySelector(".printed").textContent = name.value.trim(); o.rename(name.value); };
  named.append(name, el("span", o.name || "", "printed"));
  [0, 1].forEach((p) => { const d = el("div", "", REALM[p]); d.append(el("dd", String(r.held[p])), el("dt", `${Who(r, p)}, squares`)); nums.append(d); });
  { const d = el("div"); d.append(el("dd", String(r.steps[turned(r).at].turn)), el("dt", "the turn that settled it")); nums.append(d); }
  front.append(el("p", `A Short History of ${r.name}`, "mast"), el("p", [versus(r), r.clear ? "No fog" : "Fog", some(r.turns, "turn")].join("  \u00b7  "), "strap"), el("p", STAMP[r.how], "stamp"), el("h1", headline(r)), el("p", inWhich(r), "deck"), nums, named);

  const again = sheet("again", "The game, played again"), pair = el("div", "", "replay");
  again.append(swatch(r), pair);
  const plates = el("div", "", "plates"), picked = [...new Set([.25, .5, .75, 1].map((k) => Math.max(1, Math.round(r.steps.length * k))))];
  for (const n of picked) { const v = r.steps[n - 1], f = el("figure"); f.append(map(r, v.after, `The land after turn ${v.turn}`), el("figcaption", `After turn ${v.turn}: ${v.held[0]} squares to ${v.held[1]}`)); plates.append(f); }
  again.append(plates, el("p", "A flag is a claim, a fenced field a farm, works with a chimney a mine, a tower a fort, and a house a home. The land shows under each.", "small"));

  const went = sheet("went", "How it went"), n = leads(r), pics = el("p", "Under the lines: what each turn was used for. A ring is a turn with nothing done, and a dot under a picture is a look round.", "small");
  went.append(el("p", n ? `The lead in squares changed hands ${times(n)}.` : "The lead in squares never changed hands."), swatch(r), el("div", "", "course"), el("p", "", "say"), pics);

  const t = turned(r), v = r.steps[t.at], turn = sheet("turn", t.kind === "siege" ? "How the home fell" : "Where it turned"), two = el("div", "", "pair"), fig = el("figure"), words = el("div");
  const ago = r.steps[Math.max(0, t.at - 10)].after, rings = v.after.own.flatMap((k, i) => (k && ago.own[i] && ago.own[i] !== k ? [i] : []));
  fig.append(map(r, v.after, `The land after turn ${v.turn}`, { rings, at: v.at }), el("figcaption", `The land after ${whose(r, v.p) === "your" ? "your" : whose(r, v.p)} turn ${v.turn}. The gold ring is the move just made.${rings.filter((i) => i !== v.at).length ? " A white ring is a square that changed hands in the five turns before." : ""}`));
  words.append(...turnStory(r).map((x) => el("p", x)));
  two.append(fig, words);
  turn.append(two);

  const how = sheet("how", "The two realms"), both = el("div", "", "pair"), m = measures(r), left = el("div"), side = el("div"), [a, b] = r.cards;
  left.append(radar(r), el("p", `Each spoke runs from 0 in the middle to 100 at the rim. Land, Income and Fight are each realm\u2019s share of the two. Sites is how many farms stood on plain and mines on hill.${r.clear ? "" : " Looking is looks taken, of the turns with something left to see."} Busy is turns with something done.`, "small"));
  const card = [["Squares", a.squares, b.squares], ["Lost by force", a.lost, b.lost], ["Idle turns", a.idle, b.idle], ["Food, and a turn", `${a.food}, +${a.foodIn}`, `${b.food}, +${b.foodIn}`], ["Gold, and a turn", `${a.gold}, +${a.goldIn}`, `${b.gold}, +${b.goldIn}`], ["The card\u2019s tip", ...[a, b].map((c) => c.tip[0] + c.tip.slice(1).toLowerCase())]];
  side.append(swatch(r), table(["", Who(r, 0), Who(r, 1)], m.map((x) => [x.name, ...x.say]), "said"), el("h3", "The report card, for both"), table(["", Who(r, 0), Who(r, 1)], card, "card"));
  both.append(left, side);
  how.append(both);

  const out = [front, again, went, turn, how], look = notes(r);
  if (look.length) { const x = sheet("look", "Worth another look"), ul = el("ul"); ul.append(...look.map((k) => el("li", k))); x.append(ul); out.push(x); }
  const book = sheet("chronicle", "The chronicle"), rows = [];
  for (let k = 0; k < r.steps.length; k += 2) { const p = r.steps[k], q = r.steps[k + 1], say = (z) => { const w = told(r, z); return w[0].toUpperCase() + w.slice(1); }; rows.push([p.turn, say(p), q ? say(q) : "", (q || p).held.join(" to ")]); }
  book.append(table(["Turn", Who(r, 0), Who(r, 1), "Squares"], rows, "log"));
  out.push(book);
  const more = el("p", "", "again-link"), link = el("a", "Play Stake & Claim");
  link.href = "https://stake-and-claim.retroverse.studio/";
  more.append(link);
  root.replaceChildren(...out, more);
  player(root, r);
  course(root, r);
}

const against = (r) => (r.two ? "Two players" : ["", "Easy rival", "Normal rival", "Hard rival"][r.level]);
export default {
  id: "stake-and-claim", name: "Stake & Claim", yours: "Your games",
  parse, key, title, draw,
  resize: course,
  line: (r) => `${r.held[0]} squares to ${r.held[1]}, ${against(r).toLowerCase()}, ${r.how === "home" ? `home taken on turn ${r.turns}` : r.how === "gave" ? `given up on turn ${r.turns}` : r.how === "stores" ? "settled by the stores" : `${r.turns} turns`}`,
  sorts: [{ key: "squares", label: "Most squares", get: (r) => -Math.max(...(r.two ? r.held : [r.held[0]])) }, { key: "quick", label: "Quickest", get: (r) => r.turns }, { key: "close", label: "Closest", get: (r) => Math.abs(r.held[0] - r.held[1]) }],
  filters: [{ key: "land", label: "Land", get: (r) => r.name }, { key: "against", label: "Against", get: against }],
  bests(all) {
    const alone = all.filter((a) => !a.report.two), out = [["Games", String(all.length), ""]], homes = alone.filter((a) => a.report.how === "home" && a.report.winner === 0);
    if (alone.length) { const best = alone.reduce((a, b) => (b.report.held[0] > a.report.held[0] ? b : a)); out.push(["Won against the rival", `${alone.filter((a) => a.report.winner === 0).length} of ${alone.length}`, ""], ["Your most squares", String(best.report.held[0]), best.name]); }
    if (homes.length) { const b = homes.reduce((a, v) => (v.report.turns < a.report.turns ? v : a)); out.push(["Quickest home taken", `Turn ${b.report.turns}`, b.name]); }
    return out;
  },
};
