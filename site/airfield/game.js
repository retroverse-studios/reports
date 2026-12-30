// Airfield's report: the field from the air, as a chart maker would ink it, with its name in white letters on the grass, and the ten years under it.
import { parse, key, rank, rankName, badges, CLOSED, OPEN, SOLD, PLACES, PLACE, HANGAR, TANK, RUNWAY, NAME, FEE } from "./link.js";
import ART from "./planes.js";
import { el, s, text, table, count, and } from "../draw.js";

const SEASONS = ["spring", "summer", "autumn", "winter"], LEVELS = ["Easy", "Normal", "Hard"], ALL = 40, FIRST = 1946, WINTER = 3;
const ORD = ["first", "second", "third", "fourth", "fifth", "sixth"];
const yearOf = (n) => FIRST + Math.floor(n / 4), when = (n) => `${SEASONS[n % 4]} ${yearOf(n)}`, cap = (w) => w[0].toUpperCase() + w.slice(1);
const dollars = (n) => (n < 0 ? "-$" : "$") + count(Math.abs(n)), about = (n, to = 100) => dollars(Math.round(n / to) * to || 0);
const num = (n) => ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty"][n] ?? count(n), many = (n, one, more = one + "s") => `${num(n)} ${n === 1 ? one : more}`;
const sum = (list, get = (v) => v) => list.reduce((t, v) => t + get(v), 0), most = (list, get) => list.reduce((a, b) => (get(b) > get(a) ? b : a));
const ended = (r) => [`Closed in ${when(r.seasons - 1)}`, "Still open", `Sold in ${when(r.seasons - 1)}`][r.over];
const name = (r) => [`The field that closed in ${when(r.seasons - 1)}`, `A field worth ${dollars(r.worth)}`, `The field sold in ${when(r.seasons - 1)}`][r.over];
const dots = (kind, x, y, u) => ART[kind].flatMap((row, j) => [...row].map((c, i) => (c === "X" ? `M${x + i * 2 * u} ${y + j * u}h${2 * u}v${u}h${-2 * u}z` : ""))).join("");

// ---------------------------------------------------------------- the field from the air, as it was at the end
export function plan(r, box, called) {
  const W = (box.clientWidth || 900) < 560 ? 480 : 960, small = W < 960, H = small ? 330 : 380, g = s("svg", { viewBox: `0 0 ${W} ${H}`, class: "plan", role: "img" }), put = (tag, a, ...k) => { const e = s(tag, a, ...k); g.append(e); return e; };
  const { places, hangars, runway } = r.end, kinds = r.kinds.map((n, k) => [n, k]).filter(([n]) => n).map(([, k]) => k).reverse();
  g.setAttribute("aria-label", `The field from the air at the end: ${["a grass runway", "a long grass runway", "a paved runway"][runway]}, ${many(places, "parking place")} and ${many(hangars, "hangar")}.`);
  put("rect", { width: W, height: H, class: "grass" });
  for (let x = 0; x < W; x += 48) put("rect", { x, width: 24, height: H, class: "mown" });
  const long = W * [.56, .8, .94][runway], y = 26, deep = small ? 46 : 54, left = (W - long) / 2;
  put("rect", { x: left, y, width: long, height: deep, class: runway === 2 ? "paved" : "strip" });
  if (runway === 2) { for (let x = left + 70; x < left + long - 80; x += 56) put("rect", { x, y: y + deep / 2 - 2, width: 30, height: 4, class: "white" }); for (const x of [left + 10, left + long - 34]) for (let k = 0; k < 4; k++) put("rect", { x, y: y + 6 + k * (deep - 12) / 4, width: 24, height: (deep - 12) / 4 - 4, class: "white" }); }
  else for (const x of [left, left + long - 22]) for (const v of [y, y + deep - 4]) put("rect", { x, y: v, width: 22, height: 4, class: "white" });
  const words = put("text", { x: W / 2, y: (y + deep + H - (small ? 148 : 176)) / 2, "dominant-baseline": "central", "text-anchor": "middle", class: "chalk" }), slot = (W - (small ? 16 : 60)) / PLACES, x0 = small ? 8 : 30, top = H - (small ? 148 : 176), u = small ? 3.6 : 5.6;
  const letter = (v) => { const t = (v || "Airfield").toUpperCase(); words.textContent = t; words.style.fontSize = `${Math.min(small ? 62 : 84, W * .92 / (t.length * .5))}px`; };
  letter(called);
  put("rect", { x: x0, y: top, width: slot * places, height: H - top - 12, class: "apron" });
  for (let i = 0; i < PLACES; i++) {
    const x = x0 + slot * i, mid = x + slot / 2, w = slot * .86;
    if (i >= places) { put("rect", { x: x + slot * .07, y: top + 8, width: w, height: H - top - 28, class: "unbuilt" }); continue; }
    if (i) put("line", { x1: x, x2: x, y1: top + 8, y2: H - 20, class: "bay" });
    if (i < hangars) { const a = top + 12, h = H - top - 36; put("rect", { x: x + slot * .07, y: a, width: w, height: h, class: "roof" }); put("rect", { x: x + slot * .07, y: a, width: w, height: h / 2, class: "roof lit" }); for (let k = 1; k < 6; k++) put("line", { x1: x + slot * .07 + w * k / 6, x2: x + slot * .07 + w * k / 6, y1: a, y2: a + h, class: "seam" }); }
    else if (kinds.length && i - hangars < kinds.length) put("path", { d: dots(kinds[i - hangars], mid - 8 * u, top + 18 + (H - top - 48 - 13 * u) / 2, u), class: "white" });
    else put("path", { d: `M${mid - 16} ${top + (H - top - 12) / 2 - 13}h32m-16 0v28`, class: "tee" });
  }
  box.replaceChildren(g);
  return letter;
}
function headline(r) {
  if (r.over === CLOSED) return `The bank takes the field in ${yearOf(r.seasons - 1)}`;
  if (r.over === SOLD) return `Sold in ${when(r.seasons - 1)}`;
  return ["Ten years on, and in the red", "Ten years, and getting by", "Ten years, and a flying club", "Ten years, and an air park", "Ten years, and an airport"][rank(r)];
}
function deck(r) {
  const L = r.R.levels[r.level], head = `${count(r.landed)} planes landed in ${r.seasons} season${r.seasons === 1 ? "" : "s"} and paid ${dollars(r.total)}.`;
  if (r.over === CLOSED) return `${head} The field closed with ${dollars(r.debt)} owed. The bank's limit is ${dollars(L.credit)}.`;
  return `${head} ${r.over === SOLD ? "The lease was given up" : "It ended"} with ${dollars(r.cash)} in the till and ${r.debt ? `${dollars(r.debt)} owed` : "nothing owed"}.`;
}

// ---------------------------------------------------------------- the charts: a place for each of the forty seasons, so fields can be held side by side
function frame(box, H, label, { left = 62, top = 24, below = 24 } = {}) {
  const W = Math.max(300, Math.min(900, box.clientWidth || 860)), L = left, R = 4, foot = top + H, slot = (W - L - R) / ALL, x = (n) => L + slot * n, g = s("svg", { viewBox: `0 0 ${W} ${foot + below}`, class: "chart", role: "img", "aria-label": label });
  for (let y = 0; y < 10; y++) { if (y) g.append(s("line", { x1: x(4 * y), x2: x(4 * y), y1: top - 6, y2: foot, class: "year" })); g.append(text(x(4 * y + 2), foot + 17, W < 560 ? `’${FIRST - 1900 + y}` : FIRST + y, { "text-anchor": "middle" })); }
  return { g, W, L, R, T: top, H, foot, slot, x };
}
const grid = (f, max, say = dollars) => [0, max / 2, max].forEach((v) => { const y = f.foot - v / max * f.H; f.g.append(s("line", { x1: f.L, x2: f.W - f.R, y1: y, y2: y, class: v ? "grid" : "base" }), text(f.L - 7, y + 4, say(v), { "text-anchor": "end" })); });
function ending(f, r, top = f.T - 6) {
  if (r.over === OPEN) return;
  const x = f.x(r.seasons), late = r.seasons > 30;
  f.g.append(s("line", { x1: x, x2: x, y1: top, y2: f.foot, class: "shut" }), text(x + (late ? -5 : 5), f.T + 10, ["Closed", "", "Sold"][r.over], { "text-anchor": late ? "end" : "start", class: "strong halo" }));
}
function hover(box, f, r, at, lines, step = 1) {      // step: seasons to a column
  const tip = el("div", "", "tip"), wrap = el("div", "", "plot"), hair = s("line", { y1: f.T, y2: f.foot, class: "hair", visibility: "hidden" });
  tip.hidden = true;
  f.g.append(hair);
  const over = (e) => {
    const b = f.g.getBoundingClientRect(), n = Math.floor(((e.clientX - b.left) * f.W / b.width - f.L) / f.slot / step), v = n >= 0 && at(n);
    tip.hidden = !v; hair.setAttribute("visibility", v ? "visible" : "hidden");
    if (!v) return;
    for (const k of ["x1", "x2"]) hair.setAttribute(k, f.x((n + .5) * step));
    tip.replaceChildren(el("b", step > 1 ? String(FIRST + n) : cap(when(n))), ...lines(v).filter(Boolean).map((t) => el("span", t)));
    tip.style.left = Math.max(0, Math.min(b.width - 210, f.x((n + .5) * step) * b.width / f.W + (n * step > 19 ? -222 : 12))) + "px";
  };
  f.g.addEventListener("pointermove", over); f.g.addEventListener("pointerdown", over);
  f.g.addEventListener("pointerleave", () => { tip.hidden = true; hair.setAttribute("visibility", "hidden"); });
  wrap.append(f.g, tip); box.replaceChildren(wrap);
}
const THING = { [PLACE]: ["parking place", "parking places"], [HANGAR]: ["hangar", "hangars"], [TANK]: ["bigger tank", "bigger tanks"] };
function things(r, season) {                  // what was built in a season, in words
  const list = r.by[season].built, before = season ? r.by[season - 1].at.runway : 0, out = [];
  for (const k of [PLACE, HANGAR, TANK]) { const n = list.filter((v) => v === k).length; if (n) out.push(n === 1 ? `a ${THING[k][0]}` : `${num(n)} ${THING[k][1]}`); }
  list.filter((v) => v === RUNWAY).forEach((_, i) => out.push(before + i ? "a paved runway" : "the long runway"));
  return out;
}
export function field(r, box) {                      // the apron, the runway, the tank and the hand along the seasons
  const small = (box.clientWidth || 860) < 560, high = 22, left = small ? 62 : 78, gap = 14, rows = PLACES + 3, f = frame(box, rows * high + gap * 2, "What there was on the field, season by season: the runway, the six parking places with their hangars, the tank, and the seasons a hand worked. The logbook below says the same in words.", { left, top: 8 }), end = r.seasons, { g } = f;
  const label = (y, t) => g.append(text(0, y + high / 2 + 5, t, { class: "strong" })), band = (a, b, y, cls) => { const e = s("rect", { x: f.x(a), y: y + 2, width: Math.max(1, f.x(b) - f.x(a) - 1), height: high - 4, class: cls }); g.append(e); return e; };
  let y = f.T;
  label(y, "Runway");
  r.from.runway.forEach((a, i, all) => { const b = all[i + 1] ?? end; if (b <= a) return; band(a, b, y, `way w${i}`); const words = ["Grass", "Long grass", "Paved"][i]; if (f.x(b) - f.x(a) > words.length * 7.5 + 12) g.append(text(f.x(a) + 6, y + high / 2 + 5, words, { class: `on w${i}` })); });
  y += high + gap;
  for (let p = 0; p < PLACES; p++, y += high) {
    const a = r.from.places[p], h = r.from.hangars[p];
    label(y, `Place ${p + 1}`);
    band(0, ALL, y, "empty");
    if (a === null) continue;
    band(a, end, y, "spot");
    if (h !== undefined) band(h, end, y, "shed");
  }
  y += gap;
  label(y, "Tank");
  r.from.tank.forEach((a, i, all) => { const b = all[i + 1] ?? end; if (b <= a) return; band(a, b, y, `tank t${i}`); const words = `${r.R.tanks[i]}`; if (f.x(b) - f.x(a) > 30) g.append(text(f.x(a) + 6, y + high / 2 + 5, words, { class: `on t${i}` })); });
  y += high;
  label(y, "Hand");
  band(0, ALL, y, "empty");
  for (const v of r.by) if (v.hand) band(v.season, v.season + 1, y, "hand");
  ending(f, r, f.T);
  hover(box, f, r, (n) => r.by[n], (v) => [...things(r, v.season).map((t) => `Built ${t}`), `${cap(many(v.at.places, "place"))}, ${many(v.at.hangars, "hangar")}`, v.hand ? "A hand was working" : "No hand"]);
}
const TOPS = [2000, 4000, 6000, 10000, 12000, 16000];
function takings(r, box) {
  const max = TOPS.find((t) => t >= Math.max(...r.by.map((v) => Math.max(v.took, v.costs || 0)))), f = frame(box, 200, "Takings season by season, with the bills as a line. The table below has the numbers.", { top: 46, left: (box.clientWidth || 860) < 560 ? 62 : 78 }), y = (v) => f.foot - v / max * f.H, bar = Math.min(17, f.slot - 2);
  grid(f, max);
  for (const v of r.by) { const h = f.foot - y(v.took); if (h) f.g.append(s("rect", { x: f.x(v.season + .5) - bar / 2, y: f.foot - h, width: bar, height: h, class: `bar${v.part ? " part" : ""}` })); }
  const bills = r.by.filter((v) => v.costs);
  if (bills.length) f.g.append(s("path", { class: "bills", d: bills.map((v, i) => `${i ? "L" : "M"}${f.x(v.season)} ${y(v.costs)}H${f.x(v.season + 1)}`).join("") }));
  let last = -99;
  turns(r).forEach((t, i) => { const x = Math.max(f.x(t.season + .5), last + 21); last = x; f.g.append(s("line", { x1: f.x(t.season + .5), x2: f.x(t.season + .5), y1: 26, y2: f.foot, class: "mark" }), s("circle", { cx: x, cy: 14, r: 10, class: "pin" }), text(x, 19, i + 1, { "text-anchor": "middle", class: "pinned" })); });
  if (r.over !== OPEN) f.g.append(s("line", { x1: f.x(r.seasons), x2: f.x(r.seasons), y1: 40, y2: f.foot, class: "shut" }));
  hover(box, f, r, (n) => r.by[n], (v) => [v.part ? "The season it was sold in" : "", `Took about ${dollars(v.took)}`, v.costs ? `Bills about ${dollars(v.costs)}` : ""]);
}
const KINDS = [["served", "Seen to"], ["lost", "Left without what they came for"], ["full", "Flew on: no place free"], ["grass", "Flew on: grass too long"]];
const parts = (y) => ({ served: y.landed - y.lost, lost: y.lost, full: y.full, grass: y.grass });
function planes(r, box) {
  const rows = r.years.map((y) => ({ ...y, ...parts(y) })), top = Math.max(...rows.map((v) => v.landed + v.full + v.grass)), max = [40, 80, 100, 120, 160, 200, 240, 300, 400].find((t) => t >= top) || 500, f = frame(box, 210, "Planes year by year: how many were seen to, left without what they came for, or flew on. The table below has the numbers.", { left: 40, top: 12 }), bar = Math.min(54, f.slot * 4 - 8);
  grid(f, max, String);
  rows.forEach((v, i) => { let y = f.foot; for (const [k] of KINDS) { const h = v[k] / max * f.H; if (!h) continue; y -= h; f.g.append(s("rect", { x: f.x(i * 4 + 2) - bar / 2, y, width: bar, height: Math.max(1, h - (h > 3 ? 1 : 0)), class: `f-${k}` })); } });
  hover(box, f, r, (n) => rows[n], (v) => [`${count(v.landed)} landed`, v.lost ? `${v.lost} of them left without what they came for` : "", v.full ? `${v.full} found no place free` : "", v.grass ? `${v.grass} turned away by long grass` : ""], 4);
}
function books(r, box) {
  const L = r.R.levels[r.level], pts = [{ season: -1, cash: L.cash, debt: r.R.debt }, ...r.books, { season: r.seasons - 1, cash: r.cash, debt: r.debt }], max = [12000, 16000, 20000, 30000, 40000, 60000].find((t) => t >= Math.max(L.credit, ...pts.map((p) => Math.max(p.cash, p.debt)))) || 100000;
  const f = frame(box, 140, "Cash in the till and money owed, year by year. The table below has the numbers."), y = (v) => f.foot - v / max * f.H;
  grid(f, max);
  f.g.append(s("line", { x1: f.L, x2: f.W - f.R, y1: y(L.credit), y2: y(L.credit), class: "limit" }), text(f.L + 6, y(L.credit) - 6, `The bank's limit: ${dollars(L.credit)}`, { class: "halo" }));
  for (const k of ["debt", "cash"]) f.g.append(s("path", { class: `line ${k}`, d: pts.map((p, i) => `${i ? "L" : "M"}${f.x(p.season + 1)} ${y(p[k])}`).join("") }), ...pts.map((p) => s("circle", { cx: f.x(p.season + 1), cy: y(p[k]), r: 4, class: `dot ${k}` })));
  box.replaceChildren(f.g);
}
const drawn = (root, r) => { for (const [cls, fn] of [["field", field], ["takings", takings], ["planes", planes], ["books", books]]) fn(r, root.querySelector(`.${cls}`)); };
const keys = (...list) => { const p = el("p", "", "key"); p.append(...list.map(([cls, words]) => { const k = el("span", words); k.prepend(el("i", "", cls)); return k; })); return p; };

// ---------------------------------------------------------------- where it turned
const four = (r, a) => (a >= 0 && a + 4 <= r.by.filter((v) => !v.part).length ? sum(r.by.slice(a, a + 4), (v) => v.took) : null);
export function turns(r) {
  const out = [], put = (season, weight, words) => out.push({ season, weight, words }), L = r.R.levels[r.level], last = r.seasons - 1;
  const jump = (at) => { const was = four(r, at - 4), then = four(r, at + 1); return was === null || then === null ? "" : ` The four seasons before it took about ${about(was)}, and the four after it about ${about(then)}.`; };
  r.from.runway.slice(1).forEach((at, i) => put(at, 9, `${i ? "The runway was paved, and liners could land." : "The long runway was opened, and twins could land."}${jump(at)}`));
  if (r.from.places[5] !== null) { const at = r.from.places[5]; put(at, 7, `The sixth parking place was built${at < 4 ? ", in the first year" : ""}.${jump(at)}`); }
  if (r.first) put(r.first - 1, 8, `The till could not pay the whole bill${r.short > 1 ? " for the first time" : ""}. The rest went on the loan.`);
  const worst = (k) => most(r.years.map((y, i) => ({ n: y[k], i })), (v) => v.n), lost = worst("lost"), grass = worst("grass");
  const busy = (i) => most(r.by.filter((v) => Math.floor(v.season / 4) === i), (v) => v.took).season;
  if (lost.n >= 6) put(busy(lost.i), 6, `${cap(num(lost.n))} planes left without what they came for in ${FIRST + lost.i}. Each took 4 off the field's name.`);
  if (grass.n >= 6) put(busy(grass.i), 8, `About ${num(grass.n)} planes were turned away by long grass in ${FIRST + grass.i}. Each took 2 off the field's name.`);
  const pts = [...r.books, { season: last, debt: r.debt }], deep = most([{ season: -1, debt: r.R.debt }, ...pts], (p) => p.debt), clear = pts.find((p) => p.season > deep.season && p.debt < 200);
  if (deep.debt >= 5000 && deep.season < last) put(deep.season, 5, `The loan was at its largest at a year's end, about ${about(deep.debt)} of the ${dollars(L.credit)} the bank allows.`);
  if (clear && clear.season < last) put(clear.season, 6, "The year ended with the loan paid off.");
  const best = most(r.by, (v) => v.took);
  put(best.season, 5, `The best season: about ${dollars(best.took)} taken.`);
  if (four(r, 20) && four(r, 20) < four(r, 16) * .9) put(20, 4, `The good years ended. This year took about ${about(four(r, 20))}, and 1950 took about ${about(four(r, 16))}.`);
  if (r.over === CLOSED) put(last, 10, `The loan went over ${dollars(L.credit)}, and the bank took the field.`);
  if (r.over === SOLD) put(last, 10, `The lease was given up, with the field worth ${dollars(r.worth)}.`);
  return out.sort((a, b) => b.weight - a.weight).slice(0, 6).sort((a, b) => a.season - b.season || (a.weight === 10) - (b.weight === 10) || b.weight - a.weight);
}

// ---------------------------------------------------------------- what paid for itself
function paid(r) {
  const box = el("section", "", "sheet paid"), list = el("ol"), { R } = r, rows = r.paid.map((v) => ({ ...v, word: v.what === PLACE ? `Place ${v.n + 1}` : v.what === HANGAR ? `Hangar over place ${v.n + 1}` : ["", "Long runway", "Paved runway"][v.n], cls: ["spot", "shed", "", "way"][v.what] }));
  if (r.hired) rows.push({ word: "The hand", cls: "hand", hired: true, took: r.hand * R.sell, run: r.hand * R.buy + r.wages, price: 0, made: r.hand * (R.sell - R.buy) - r.wages });
  box.append(el("h2", "What paid for itself"), el("p", "A plane parks at the first free place from the left. So what the last place took is what would have flown on without it. A runway brought in what its bigger planes pay over a light one, which is near and not exact."));
  const top = Math.max(1000, ...rows.map((v) => Math.max(v.took, v.run + v.price))), head = el("div", "", "row head");
  head.append(...["", "", "Brought in", "To run", "To build", "Left"].map((w) => el("span", w)));
  for (const v of rows) {
    const li = el("li", "", "row"), who = el("span", "", "name"), bars = el("span", "", "bars"), cell = (label, words, cls = "") => { const c = el("span", words, `n ${cls}`); c.dataset.label = label; return c; };
    who.append(el("b", v.word), el("small", v.hired ? `He worked ${many(r.hired, "season")}` : v.what === PLACE && v.n < R.places[0] ? "There at the start" : cap(when(v.since))));
    for (const [cls, ...ns] of [[v.cls, v.took], ["cost", v.run, v.price]]) { const line = el("span"); ns.forEach((n, k) => { const i = el("i", "", k ? "price" : cls); i.style.width = `${Math.max(0, n) / top * 100}%`; line.append(i); }); bars.append(line); }
    bars.setAttribute("aria-hidden", "true");
    li.append(who, bars, cell("Brought in", about(v.took)), cell("To run", about(v.run)), cell("To build", v.price ? dollars(v.price) : "$0"), cell("Left", about(v.made), v.made < 0 ? "made loss" : "made"));
    list.append(li);
  }
  box.append(head, list, el("p", `To run: a place's share of the fuel and parts and its upkeep, a building's upkeep, or the hand's fuel and wages. Left: what it brought in, less both costs, with half the price of the building back at the end.${r.hired ? " The hand's fuel is all he pumped. Some of it the keeper would have pumped himself." : ""}${r.end.runway === 2 ? " Paving also ended the mowing, which is not counted here." : ""}`, "small"));
  return box;
}

// ---------------------------------------------------------------- the money
function money(r) {
  const box = el("div", "", "flow"), { R } = r, L = R.levels[r.level], b = r.built, ins = [["Fuel sold", r.fuel], ["Landing fees", r.fees], ["Repairs", r.repairs], ["Hangar rent", r.rents]].sort((x, y) => y[1] - x[1]);
  const outs = [["Fuel bought", r.bought * R.buy], ["Parts bought", r.lots * R.parts], ["The lease", r.lease], ["Upkeep", r.upkeep], ["The hand's wages", r.wages], ["Interest", r.interest], ["Parking places", b.places], ["Runways", b.runways], ["Hangars", b.hangars], ["Tanks", b.tanks]].filter(([, v]) => v).sort((x, y) => y[1] - x[1]), top = Math.max(...[...ins, ...outs].map(([, v]) => v));
  for (const [cls, head, rows] of [["in", "Where it came from", ins], ["out", "Where it went", outs]]) {
    const d = el("div"), ul = el("ul", "", `purse ${cls}`);
    for (const [w, v] of rows) { const li = el("li"), g = el("span", "", "gauge"), i = el("i"); i.style.width = `${v / top * 100}%`; g.append(i); g.setAttribute("aria-hidden", "true"); li.append(el("span", w), el("b", dollars(v)), g); ul.append(li); }
    const all = sum(rows, ([, v]) => v), t = el("li", "", "all"); t.append(el("span", "In all"), el("b", dollars(all))); ul.append(t);
    d.append(el("h3", head), ul); box.append(d);
  }
  return [box, el("p", `The field began with ${dollars(L.cash)} in the till and ${dollars(R.debt)} owed.`, "small")];
}

// ---------------------------------------------------------------- what landed
function landed(r) {
  const box = el("ul", "", "fleet"), { R } = r;
  r.kinds.forEach((n, k) => {
    if (!n) return;
    const li = el("li"), g = s("svg", { viewBox: "0 0 16 13", class: "craft", "aria-hidden": "true", "shape-rendering": "crispEdges" });
    g.append(s("path", { d: dots(k, 0, 0, 1) }));
    li.append(g, el("b", count(n)), el("span", `${R.planes[k][NAME].toLowerCase()}${n === 1 ? "" : "s"}, at ${dollars(R.planes[k][FEE])} a landing`));
    box.append(li);
  });
  return box;
}
const WHY = ["no parts in the shed", "too little fuel in the tank", "nobody got to them in time"];
function unhappy(r) {
  if (!r.lost) return "Every plane that landed was given what it came for.";
  const why = r.why.map((n, i) => [n, WHY[i]]).filter(([n]) => n), of = `${cap(many(r.lost, "plane"))} left without what ${r.lost === 1 ? "it" : "they"} came for`;
  return why.length === 1 ? `${of}: ${why[0][1].replace("them", r.lost === 1 ? "it" : "them")}.` : `${of}: ${and(why.sort((a, b) => b[0] - a[0]).map(([n, w]) => `${num(n)} because ${{ [WHY[0]]: "there were no parts in the shed", [WHY[1]]: "the tank held too little fuel", [WHY[2]]: "nobody got to them in time" }[w]}`))}.`;
}

// ---------------------------------------------------------------- the logbook: a line or two for each year
function logbook(r) {
  const box = el("section", "", "sheet log"), list = el("dl"), at = new Map([...r.books, { season: r.seasons - 1, cash: r.cash, debt: r.debt }].map((b) => [Math.floor(b.season / 4), b]));
  let was = "";
  box.append(el("h2", "The logbook"));
  r.years.forEach((y, i) => {
    const mine = r.by.filter((v) => Math.floor(v.season / 4) === i), out = [], b = at.get(i), helped = mine.filter((v) => v.hand);
    for (const v of mine) { const t = things(r, v.season); if (t.length) out.push(`${cap(SEASONS[v.season % 4])}: built ${and(t)}.`); }
    const hand = helped.length === mine.length ? "all through" : helped.length ? `in ${and(helped.map((v) => SEASONS[v.season % 4]))}` : "";
    if (hand !== was) out.push(hand ? `A hand worked ${hand}.` : "No hand was kept.");       // told when it changes
    was = hand;
    if (y.lost) out.push(`${cap(many(y.lost, "plane"))} left without what ${y.lost === 1 ? "it" : "they"} came for.`);
    if (y.grass) out.push(`Long grass turned ${num(y.grass)} away.`);
    if (!out.length) out.push(`Nothing built${hand ? ", and the hand as before" : ""}.`);
    const tail = [`${count(y.landed)} landed`, `took about ${about(y.took)}`]; if (b) tail.push(`${dollars(b.cash)} in the till`, b.debt ? `${dollars(b.debt)} owed` : "nothing owed");
    const dd = el("dd", out.join(" ") + " "); dd.append(el("small", cap(tail.join(", ")) + "."));
    list.append(el("dt", FIRST + i), dd);
  });
  box.append(list);
  return box;
}

// ---------------------------------------------------------------- what went well, and what to look at again. The advice is what tests of the rules showed, with programs playing: see JOURNAL.md
export function notes(r) {
  const good = [], look = [], { R } = r, L = R.levels[r.level], top = R.worth.at(-1), whole = r.by.filter((v) => !v.part), six = r.from.places[5], [, long, paved] = r.from.runway, idle = r.from.hangars[0];
  if (rank(r) === 4) good.push(`Ten years, and worth over ${dollars(top)}. There is no higher rank.`);
  if (six !== null && six < 12) good.push(`All six parking places were there by ${when(six)}. Places first is the order that pays.`);
  if (paved !== undefined && paved < 20 && r.over !== CLOSED) good.push(`The runway was paved in ${when(paved)}, while the sky was still busy.`);
  if (r.landed > 60 && r.lost <= r.landed / 50) good.push(r.lost ? `Of ${count(r.landed)} planes, only ${num(r.lost)} left without what ${r.lost === 1 ? "it" : "they"} came for.` : `All ${count(r.landed)} planes were given what they came for.`);
  if (r.name >= 240) good.push(`The field's name was ${r.name} at the end${r.name < 255 ? ", near" : ":"} the best there is.`);
  if (!r.short) good.push("The till paid every season's bill in full.");
  if (!r.debt) good.push("The whole loan was paid back.");
  if (!good.length) good.push(`The field was open for ${r.seasons} seasons.`);

  if (r.over === CLOSED) look.push(`It closed ${dollars(r.debt - L.credit)} over the bank's limit.${paved !== undefined && r.seasons - paved < 6 ? ` The paved runway had cost ${dollars(R.runway[2])} and ${dollars(R.pave[2])} a season since ${when(paved)}.` : ""} Keep a season's bill and a tank of fuel in the till before anything is built.`);
  const early = r.books[0];
  if (early && early.debt >= L.credit * .8) look.push(`After one year the loan stood at about ${about(early.debt)} of the ${dollars(L.credit)} the bank allows. A loan pays when it builds places early, but about half the limit is enough. The rest is for a bad season.`);
  if (r.over === SOLD) look.push(`A lease given up is ranked ${R.ranks[R.sold].toLowerCase()} at best, whatever the field is worth.${r.seasons <= 28 ? " A field this far on is usually worth more in 1955 than on the day it was sold, even through the lean years." : ""}`);
  if (r.grass >= 8) look.push(`Long grass turned ${count(r.grass)}${r.grass === 127 ? " or more" : ""} planes away. Each took 2 off the field's name, so fewer came afterwards. Mow when the grass is half grown or sooner, and do not wait for the runway to blink.`);
  if (r.why[1] >= 6) look.push(`${cap(num(r.why[1]))} planes left because the tank held too little fuel. Order when a quarter of the tank is gone. Half is late, for the tanker takes two weeks.`);
  if (r.why[0] >= 6) look.push(`${cap(num(r.why[0]))} planes left because there were no parts. They take three weeks to come, so order more while there is still a box in the shed.`);
  if (r.why[2] >= 6) look.push(`${cap(num(r.why[2]))} planes left because nobody got to them in time.${r.hired < r.seasons / 3 ? "" : " With a hand to pump the fuel, go to the ones that need mending first."}`);
  const need = whole.filter((v) => v.at.places >= 4 && v.season % 4 !== WINTER), alone = need.filter((v) => !v.hand);
  if (alone.length >= 4 && alone.length > need.length / 3) look.push(`There were four places or more and no hand in ${num(alone.length)} of the busy seasons. One keeper cannot fuel, mend and mow for that many planes. For ${dollars(R.wage)} a season the hand is the best bargain on the field.`);
  const last = r.end.places, late = R.places[0] < last ? r.from.places[last - 1] : null;
  if (r.seasons >= 12 && last < PLACES) look.push(`${cap(num(PLACES - last))} of the six parking places ${PLACES - last === 1 ? "was" : "were"} never built, and ${count(r.full)} planes found no place free. Build places before anything else.`);
  else if (long !== undefined && r.from.places[3] !== null && long < r.from.places[3]) look.push(`The long runway came before the fourth parking place, and ${count(r.full)} planes found no place free. Places first, then a bigger tank, then the runway.`);
  else if (late > 12) look.push(`The sixth place was not built until ${when(late)}. The planes were already flying on for want of one.`);
  if (r.seasons >= 12 && r.end.tank === 0 && last >= 4) look.push(`${cap(num(last))} places were kept going from the first small tank. It empties in a busy fortnight. A bigger one costs ${dollars(R.tank[1])}, and should come as soon as the places are built.`);
  if (idle !== undefined && (long === undefined || idle < long)) look.push("The hangars came before the long runway. The runway pays sooner.");
  if (r.end.hangars > 3) { const bad = r.paid.filter((v) => v.what === HANGAR && v.made < 0).length; look.push(`${cap(num(r.end.hangars))} hangars were built${bad === r.end.hangars ? ", and none of them earned back what it cost" : bad ? `, and ${num(bad)} of them did not earn back what ${bad === 1 ? "it" : "they"} cost` : ""}. Planes park from the left, so two or three is enough.`); }
  else { const bad = r.paid.filter((v) => v.what === HANGAR && v.made < 0 && v.since >= 24); if (bad.length && r.over !== CLOSED) look.push(`${bad.length > 1 ? `${cap(num(bad.length))} hangars` : "A hangar"} built in ${when(bad[0].since)}${bad.length > 1 ? " and after" : ""} did not earn back what ${bad.length > 1 ? "they" : "it"} cost. A hangar needs years of planes under it, so build it by 1950 or leave it.`); }
  if (r.end.tank === 2) look.push(`The biggest tank cost ${dollars(R.tank[2])}. The middle one is enough if it is ordered for early.`);
  if (r.seasons > 20 && last === PLACES && long !== undefined && (paved === undefined || paved >= 20)) look.push(paved === undefined ? `The runway was never paved. Paved by the end of 1949 it pays, even with the lean years ahead${r.level === 2 ? ", so long as the loan stays small" : ""}.` : `The runway was paved in ${when(paved)}, when the good years were over. Paved by the end of 1949 it would have had them to pay for it.`);
  else if (r.seasons > 20 && last === PLACES && long === undefined) look.push("The runway was never made longer, so no twin or liner could land. A longer runway pays as soon as the places are full.");
  const winters = r.by.filter((v) => v.hand && v.season % 4 === WINTER).length;
  if (winters >= 4) look.push(`The hand was kept on for ${num(winters)} winters. Few planes come then. Give him notice in autumn and hire him again in spring.`);
  if (r.short > r.seasons / 8 && r.short > 1) look.push(`The till could not pay the whole bill in ${num(r.short)} of ${r.seasons} seasons, the first of them ${when(r.first - 1)}. What it cannot pay goes on the loan.`);
  const owing = r.books.filter((b) => b.debt >= 1500 && b.cash >= b.debt + 3000);
  if (owing.length > 1) look.push("For years there was enough in the till to pay the whole loan off. The interest was money for nothing.");
  if (!look.length) look.push(r.level < 2 ? "Little to put right. Try the next level up." : "Little to put right.");
  return { good: good.slice(0, 6), look: look.slice(0, 6) };
}

// ---------------------------------------------------------------- the whole report
let letters = null;
function draw(root, r, o) {
  const front = el("section", "", "cover"), input = document.createElement("input"), called = el("p", "", "named"), sky = el("div", "", "air");
  Object.assign(input, { value: o.name, maxLength: o.most, placeholder: "Name your field", autocomplete: "off", spellcheck: false });
  input.setAttribute("aria-label", "The field's name");
  input.oninput = () => { if (letters) letters(input.value.trim()); root.dataset.called = input.value.trim(); o.rename(input.value); };
  root.dataset.called = o.name || "";
  called.append(input);
  const nums = el("dl", "", "nums"), won = badges(r), words = el("div", "", "words");
  for (const [k, v] of [["Rank", rankName(r)], ["Worth", dollars(r.worth)], ["Planes landed", count(r.landed)], ["Name, of 255", r.name]]) { const d = el("div"); d.append(el("dt", k), el("dd", v)); nums.append(d); }
  words.append(called, el("h1", headline(r)), el("p", deck(r), "deck"), nums);
  if (won.length) { const b = el("ul", "", "badges"); b.append(...won.map((w) => el("li", w))); words.append(b); }
  front.append(sky, words);

  const first = el("section", "", "sheet"), marks = el("ol", "", "turns");
  marks.append(...turns(r).map((t) => { const li = el("li"); li.append(el("b", cap(when(t.season)) + ". "), t.words); return li; }));
  first.append(el("h2", "Season by season"), el("p", "The field as it grew. Under it is what came in, against the bills: the lease, the upkeep, the hand's wages and the interest."), keys(["spot", "A place in use"], ...(r.end.hangars ? [["shed", "With a hangar over it"]] : []), ...(r.hired ? [["hand", "A hand at work"]] : [])), el("div", "", "field"),
    el("h3", "Takings and bills"), keys(["took", "Takings"], ["bills", "Bills"]), el("div", "", "takings"), el("h3", "Where it turned"), marks);

  const flying = el("section", "", "sheet");
  flying.append(el("h2", "The planes"), keys(...KINDS.filter(([k]) => r.years.some((y) => parts(y)[k])).map(([k, w]) => [`f-${k}`, w])), el("div", "", "planes"), landed(r), el("p", unhappy(r)));
  if (r.full) flying.append(el("p", `${cap(count(r.full))} found every place taken and flew on${r.grass ? `, and ${count(r.grass)}${r.grass === 127 ? " or more" : ""} were turned away by long grass` : ""}.`));

  const purse = el("section", "", "sheet"), more = el("details"), scroll = el("div", "", "scroll"), wide = el("div", "", "scroll"), at = new Map([...r.books, { season: r.seasons - 1, cash: r.cash, debt: r.debt }].map((b) => [b.season, b]));
  purse.append(el("h2", "The money"), ...money(r), el("h3", "The till and the loan"), keys(["cash", "Cash in the till"], ["debt", "Money owed"]), el("div", "", "books"));
  scroll.append(table(["Season", "Took", "Bills", "Cash", "Owed", "Places", "Hangars", "Hand"], r.by.map((v) => [cap(when(v.season)), dollars(v.took), v.costs ? dollars(v.costs) : "", at.has(v.season) ? dollars(at.get(v.season).cash) : "", at.has(v.season) ? dollars(at.get(v.season).debt) : "", v.at.places, v.at.hangars, v.hand ? "Yes" : ""]), "numbers"));
  wide.append(table(["Year", "Landed", "Left without", "No place free", "Long grass", "Took"], r.years.map((y, i) => [FIRST + i, y.landed, y.lost, y.full, y.grass, about(y.took)]), "numbers"));
  more.append(el("summary", "The numbers as tables"), el("p", "Takings are to the nearest $100, and to the nearest $300 above $3,200. Cash is to the nearest $200, and to the nearest $1,300 above $6,400. Debt is to the nearest $400. The planes that flew on or left without are near for each year and exact for the whole game. That is so they fit in the code on the television. The last line of cash and debt is exact, and so are the sums above.", "small"), scroll, wide);
  if (r.left) more.append(el("p", "So much was built on this field that the till and the loan are given every second year.", "small"));
  purse.append(more);

  const end = el("section", "", "sheet look"), { good, look } = notes(r), list = (items) => { const u = el("ul"); u.append(...items.map((t) => el("li", t))); return u; };
  end.append(el("h2", "What went well"), list(good), el("h2", "Worth another look"), list(look));

  root.replaceChildren(front, first, flying, purse, paid(r), end, logbook(r));
  resize(root, r);
  const again = el("p", "", "again"), a = el("a", "Play Airfield");
  a.href = "https://keepers.retroverse.studio/airfield/";
  again.append(a);
  root.append(again);
}
function resize(root, r) { letters = plan(r, root.querySelector(".air"), root.dataset.called); drawn(root, r); }

export default {
  id: "airfield", name: "Airfield", yours: "Your fields",
  parse, key, title: name, draw, resize,
  line: (r) => `${LEVELS[r.level]} level. ${ended(r)}, worth ${dollars(r.worth)}`,
  sorts: [{ key: "worth", label: "Worth most", get: (r) => -r.worth }, { key: "seasons", label: "Open longest", get: (r) => -r.seasons }, { key: "landed", label: "Most planes", get: (r) => -r.landed }],
  filters: [{ key: "level", label: "Level", get: (r) => LEVELS[r.level] }, { key: "over", label: "Ending", get: (r) => ["Closed", "Still open", "Sold"][r.over] }],
  bests(all) {
    const rich = most(all, (v) => v.report.worth), took = most(all, (v) => v.report.total), busy = most(all, (v) => v.report.landed);
    return [["Worth most", dollars(rich.report.worth), rich.name], ["Took most", dollars(took.report.total), took.name], ["Most planes", count(busy.report.landed), busy.name]];
  },
};
