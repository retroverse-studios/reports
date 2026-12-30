// Roadside's report: a large-letter postcard of the town, the sort sold on every counter along the highway in the 1950s, and behind it the street, lot by lot.
import { parse, key, rank, rankName, badges, handAt, CLOSED, OPEN, SOLD, LOTS, COLS, KINDS, GAS, DINER, MOTEL, GARAGE, CURIOS, DRIVE_IN, NAME, OUT, COST, PAYS, GOODS, WAGE, UPKEEP } from "./link.js";
import ART from "./buildings.js";
import { el, s, text, table, count, and } from "../draw.js";

const SEASONS = ["spring", "summer", "autumn", "winter"], LEVELS = ["Easy", "Normal", "Hard"], ALL = 40, FIRST = 1950, BYPASS = 28, ONE = ["the gas station", "the diner", "the motel", "the garage", "the curios shop", "the drive-in"], KIND = ["gas station", "diner", "motel", "garage", "curios shop", "drive-in"], KIND_S = ["gas stations", "diners", "motels", "garages", "curios shops", "drive-ins"], SHORT = ["Gas", "Diner", "Motel", "Garage", "Curios", "Drive-in"];
const yearOf = (n) => FIRST + Math.floor(n / 4), when = (n) => `${SEASONS[n % 4]} ${yearOf(n)}`, cap = (w) => w[0].toUpperCase() + w.slice(1);
const dollars = (n) => (n < 0 ? "-$" : "$") + count(Math.abs(n)), about = (n, to = 100) => dollars(Math.round(n / to) * to || 0), cars = (n) => count(Math.round(n / 10) * 10);
const num = (n) => ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty"][n] ?? count(n), many = (n, one, more = one + "s") => `${num(n)} ${n === 1 ? one : more}`;
const sum = (list, get = (v) => v) => list.reduce((t, v, i) => t + get(v, i), 0), most = (list, get) => list.reduce((a, b) => (get(b) > get(a) ? b : a)), percent = (a, b) => Math.round(100 * a / Math.max(1, b));
const ended = (r) => [`Closed in ${when(r.seasons - 1)}`, "Still open", `Sold in ${when(r.seasons - 1)}`][r.over];
const name = (r) => [`The town that closed in ${when(r.seasons - 1)}`, `A town worth ${dollars(r.worth)}`, `The town sold in ${when(r.seasons - 1)}`][r.over];
const place = (lot) => `${lot < COLS ? "Far" : "Near"} side, lot ${lot % COLS + 1}`, at = (lot) => `lot ${lot % COLS + 1} on the ${lot < COLS ? "far" : "near"} side`;
const dots = (kind, x, foot, w, h) => ART[kind].flatMap((row, j) => [...row].map((c, i) => (c === "X" ? `M${(x + i * w).toFixed(1)} ${(foot - (ART[kind].length - j) * h).toFixed(1)}h${w}v${h}h${-w}z` : ""))).join("");
const keys = (...list) => { const p = el("p", "", "key"); p.append(...list.map(([cls, words]) => { const k = el("span", words); k.prepend(el("i", "", cls)); return k; })); return p; };
const standing = (r, season) => r.buildings.filter((b) => b.built <= season && (b.gone === null || b.gone > season));

// ---------------------------------------------------------------- the postcard. The letters are the town's name, and the street stands along the bottom
export function postcard(r, box, called) {
  const small = (box.clientWidth || 900) < 560, W = small ? 400 : 960, H = small ? 300 : 500, g = s("svg", { viewBox: `0 0 ${W} ${H}`, class: "postcard", role: "img" }), put = (tag, a, ...k) => { const e = s(tag, a, ...k); g.append(e); return e; };
  const stop = (o, c) => s("stop", { offset: o, "stop-color": c }), grad = (id, ...stops) => s("linearGradient", { id, x1: 0, y1: 0, x2: 0, y2: 1 }, ...stops), edge = small ? 9 : 18, ground = H - (small ? 62 : 104), sun = small ? 62 : 118;
  put("defs", {}, grad("road-sky", stop(0, "#1c8f9c"), stop(.45, "#7cc7bd"), stop(.75, "#f8d79a"), stop(1, "#f0914f")), grad("road-ink", stop(0, "#ffe48a"), stop(.5, "#f7a53b"), stop(1, "#d9392b")), s("clipPath", { id: "road-card" }, s("rect", { x: edge, y: edge, width: W - 2 * edge, height: H - 2 * edge, rx: 3 })));
  put("rect", { width: W, height: H, class: "paper" });
  const view = put("g", { "clip-path": "url(#road-card)" }), draw = (tag, a) => view.append(s(tag, a));
  draw("rect", { width: W, height: ground, fill: "url(#road-sky)" });
  draw("circle", { cx: W * .76, cy: ground - sun * .35, r: sun, class: "sun" });
  const mesa = (x, w, h, step) => `M${x} ${ground}l${step} ${-h * .5}h${step * .4}l${step * .3} ${-h * .5}h${w - step * 3.4}l${step * .3} ${h * .5}h${step * .4}l${step} ${h * .5}z`;
  draw("path", { d: mesa(W * .02, W * .3, H * .17, W * .035) + mesa(W * .7, W * .34, H * .13, W * .04) + mesa(W * .37, W * .2, H * .08, W * .03), class: "mesa" });
  draw("rect", { y: ground, width: W, height: H, class: "sand" }); draw("rect", { y: ground + (small ? 13 : 22), width: W, height: small ? 26 : 44, class: "asphalt" }); draw("path", { d: `M0 ${ground + (small ? 26 : 44)}H${W}`, class: "stripe", "stroke-width": small ? 2 : 3.5, "stroke-dasharray": small ? "14 10" : "30 22" });
  const row = r.stands, a = small ? 2.6 : 5.4, b = small ? 2.4 : 5, step = Math.min((W - 2 * edge - 10) / Math.max(1, row.length), small ? 44 : 92), x0 = W / 2 - step * row.length / 2;
  row.forEach((v, i) => view.append(s("path", { d: dots(v.kind, x0 + step * (i + .5) - 4 * a, ground + (small ? 5 : 9), a, b), class: `k${v.kind} stood` })));
  put("text", { x: W * (small ? .07 : .06), y: small ? 52 : 92, class: "greet", style: `font-size:${small ? 25 : 47}px`, transform: `rotate(-4 ${W * .06} ${small ? 52 : 92})` }).textContent = r.over === CLOSED ? "The last of" : "Greetings from";
  const big = put("g", { "text-anchor": "middle", class: "letters" });
  const letter = (v) => {
    const t = (v || "Roadside").toUpperCase(), words = t.split(/\s+/), lines = [t];
    if (t.length > 11 && words.length > 1) { let best = [t, ""], gap = 99; words.forEach((_, i) => { const p = [words.slice(0, i).join(" "), words.slice(i).join(" ")], d = Math.abs(p[0].length - p[1].length); if (i && d < gap) { gap = d; best = p; } }); lines.splice(0, 1, ...best); }
    const room = small ? 108 : 208, long = Math.max(...lines.map((l) => l.length)), size = Math.min(room / lines.length * .98, W * .9 / (long * .5)), top = small ? 70 : 118, deep = size > 60 ? 7 : 3;
    big.replaceChildren(...lines.flatMap((l, i) => { const y = top + room / 2 + (i - (lines.length - 1) / 2) * size * 1.02 + size * .38; return [...Array.from({ length: deep }, (_, d) => text(W / 2 + deep - d, y + deep - d, l, { class: "deep", style: `font-size:${size}px` })), text(W / 2, y, l, { class: "face", style: `font-size:${size}px;stroke-width:${Math.max(3, size * .06)}px` })]; }));
  };
  letter(called);
  g.setAttribute("aria-label", `A postcard of the town, with ${many(row.length, "building")} standing at the end.`);
  box.replaceChildren(g);
  return letter;
}
function headline(r) {
  const y = yearOf(r.seasons - 1);
  if (r.over === CLOSED) return `The bank closes the town in ${y}`;
  if (r.over === SOLD) return `Sold in ${when(r.seasons - 1)}`;
  return ["Still open, and in the red", "Still open, and getting by", "Still open: a proper town", "Still open: the county seat", "Still open: a boom town"][rank(r)];
}
function deck(r) {
  const L = r.R.levels[r.level], head = `The town took ${dollars(r.total)} in ${r.seasons} season${r.seasons === 1 ? "" : "s"}${r.untold.number ? "" : `, from about ${count(Math.round(r.served / 10) * 10)} cars`}.`;
  if (r.over === CLOSED) return `${head} It closed with ${dollars(r.debt)} owed. The bank's limit is ${dollars(L.credit)}.`;
  return `${head} ${r.over === SOLD ? "It was sold" : "It ended"} with ${dollars(r.cash)} in the till and ${r.debt ? `${dollars(r.debt)} owed` : "nothing owed"}.`;
}

// ---------------------------------------------------------------- the street from above, as a strip map: six lots on the far side, the road, six on the near side
export function street(r, box) {
  const W = Math.max(300, Math.min(900, box.clientWidth || 860)), small = W < 560, slot = W / COLS, a = small ? 4 : 7, b = small ? 4 : 6.4, tall = 17 * b, band = small ? 62 : 84, head = small ? 38 : 66, H = 2 * (head + tall + 14) + band, road = head + tall + 14, g = s("svg", { viewBox: `0 0 ${W} ${H}`, class: "street", role: "img" });
  g.append(s("rect", { y: road, width: W, height: band, class: "asphalt" }), s("path", { d: `M0 ${road + band / 2}H${W}`, class: "stripe", "stroke-width": small ? 3 : 4, "stroke-dasharray": small ? "16 12" : "28 20" }));
  const said = [];
  for (let lot = 0; lot < LOTS; lot++) {
    const far = lot < COLS, here = r.buildings.filter((v) => v.lot === lot), v = here.at(-1), mid = slot * (lot % COLS + .5), foot = far ? road - 8 : road + band + 8 + tall, words = v ? [SHORT[v.kind], small ? String(yearOf(v.built)) : v.given ? "from the start" : when(v.built), v.gone === null ? (small ? "" : `${cars(v.served)} cars`) : small ? `to ${yearOf(v.gone)}` : `gone ${when(v.gone)}`] : ["Empty"];
    if (v) g.append(s("path", { d: dots(v.kind, mid - 4 * a, foot, a, b), class: `k${v.kind}${v.gone === null ? "" : " lost"}` })); else g.append(s("rect", { x: mid - slot * .3, y: foot - tall * .62, width: slot * .6, height: tall * .62, class: "vacant" }));
    const lines = words.filter(Boolean), gap = small ? 14 : 18, y0 = far ? head - 8 - gap * (lines.length - 1) : foot + (small ? 18 : 22);
    lines.forEach((w, i) => g.append(text(mid, y0 + i * gap, w, { "text-anchor": "middle", class: i ? "" : v ? "strong" : "" })));
    said.push(`${place(lot)}: ${v ? `${KIND[v.kind]}, ${v.given ? "from the start" : when(v.built)}${v.gone === null ? "" : `, pulled down ${when(v.gone)}`}` : "empty"}`);
  }
  g.setAttribute("aria-label", said.join(". ") + ".");
  box.replaceChildren(g);
}

// ---------------------------------------------------------------- the charts: a place for each of the forty seasons, so towns can be held side by side
function frame(box, H, label, { left = 62, top = 24, below = 24 } = {}) {
  const W = Math.max(300, Math.min(900, box.clientWidth || 860)), L = left, R = 4, foot = top + H, slot = (W - L - R) / ALL, x = (n) => L + slot * n, g = s("svg", { viewBox: `0 0 ${W} ${foot + below}`, class: "chart", role: "img", "aria-label": label });
  for (let y = 0; y < 10; y++) { if (y) g.append(s("line", { x1: x(4 * y), x2: x(4 * y), y1: top - 6, y2: foot, class: "year" })); g.append(text(x(4 * y + 2), foot + 17, W < 560 ? `’${50 + y}` : FIRST + y, { "text-anchor": "middle" })); }
  return { g, W, L, R, T: top, H, foot, slot, x, small: W < 560 };
}
const grid = (f, max, say = dollars, steps = [0, max / 2, max]) => steps.forEach((v) => { const y = f.foot - v / max * f.H; f.g.append(s("line", { x1: f.L, x2: f.W - f.R, y1: y, y2: y, class: v ? "grid" : "base" }), text(f.L - 7, y + 4, say(v), { "text-anchor": "end" })); });
function bypass(f, r, words = "The bypass opens") {       // the mark at the start of 1957
  if (r.seasons <= BYPASS) return;
  f.g.append(s("line", { x1: f.x(BYPASS), x2: f.x(BYPASS), y1: f.T - 6, y2: f.foot, class: "bypass" }));
  if (words) f.g.append(text(f.x(BYPASS) + 6, f.T + 5, f.small ? "Bypass" : words, { class: "strong halo" }));
}
function ending(f, r, top = f.T - 6) {
  if (r.over === OPEN) return;
  const x = f.x(r.seasons), late = r.seasons > 30;
  f.g.append(s("line", { x1: x, x2: x, y1: top, y2: f.foot, class: "shut" }), text(x + (late ? -5 : 5), f.T + 12, ["Closed", "", "Sold"][r.over], { "text-anchor": late ? "end" : "start", class: "strong halo" }));
}
function hover(box, f, get, lines, step = 1) {      // step: seasons to a column
  const tip = el("div", "", "tip"), wrap = el("div", "", "plot"), hair = s("line", { y1: f.T, y2: f.foot, class: "hair", visibility: "hidden" });
  tip.hidden = true;
  f.g.append(hair);
  const over = (e) => {
    const b = f.g.getBoundingClientRect(), n = Math.floor(((e.clientX - b.left) * f.W / b.width - f.L) / f.slot / step), v = n >= 0 && get(n);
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
function changes(r, season) {                // what was built, bought, hired and pulled down in a season, in words
  const out = [], here = (get) => r.buildings.filter((b) => get(b) === season), up = here((b) => (b.given ? -1 : b.built)), named = (list) => { const n = Array(KINDS).fill(0); list.forEach((b) => n[b.kind]++); return and(n.map((v, k) => (v ? (v === 1 ? `a ${KIND[k]}` : `${num(v)} ${KIND_S[k]}`) : "")).filter(Boolean)); };
  const hired = here((b) => (b.worked ? b.since : -1)), at_once = up.length && hired.length === up.length && hired.every((b) => up.includes(b));
  if (up.length) out.push(`built ${named(up)}${at_once ? (up.length > 1 ? ", each with a hand" : ", with a hand") : ""}`);
  const down = here((b) => b.gone); if (down.length) out.push(`pulled down ${named(down)}`);
  if (hired.length && !at_once) out.push(hired.length === 1 ? `hired a hand for the ${KIND[hired[0].kind]} at ${at(hired[0].lot)}` : `hired ${num(hired.length)} hands`);
  const left = here((b) => (b.paid && !b.every && b.since !== null && b.gone === null ? b.since + b.paid : -1)); if (left.length) out.push(left.length === 1 ? `let the hand at the ${KIND[left[0].kind]} go` : `let ${num(left.length)} hands go`);
  const boards = r.boards.filter((v) => v === season).length; if (boards) out.push(`bought ${boards === 1 ? "a billboard" : `${num(boards)} billboards`}`);
  if (r.exit === season) out.push("bought the exit sign");
  return out;
}
export function lots(r, box) {               // what stood on each lot along the seasons, and when a hand was paid there
  const small = (box.clientWidth || 860) < 560, high = small ? 25 : 28, gap = 14, f = frame(box, high * LOTS + gap, "What stood on each lot, season by season. The logbook below says the same in words.", { left: small ? 46 : 78, top: 8 }), { g } = f;
  for (let lot = 0; lot < LOTS; lot++) {
    const y = f.T + high * lot + (lot >= COLS ? gap : 0), here = r.buildings.filter((b) => b.lot === lot);
    g.append(text(0, y + high / 2 + 5, `${lot < COLS ? "Far" : "Near"} ${lot % COLS + 1}`, { class: "strong" }), s("line", { x1: f.x(0), x2: f.x(ALL), y1: y + high / 2, y2: y + high / 2, class: "vacant-line" }));
    for (const b of here) {
      const from = f.x(b.built), to = f.x(b.gone ?? r.seasons), wide = Math.max(3, to - from - 1), word = small ? SHORT[b.kind] : cap(KIND[b.kind]);
      g.append(s("rect", { x: from, y: y + 2, width: wide, height: high - 4, class: `k${b.kind}` }));
      let run = null;
      for (let n = b.built; n <= r.seasons; n++) { const on = n < r.seasons && handAt(b, n) || n === r.seasons - 1 && r.over === SOLD && b.worked && b.every && b.gone === null; if (on && run === null) run = n; if (!on && run !== null) { g.append(s("rect", { x: f.x(run), y: y + high - 7, width: Math.max(2, f.x(n) - f.x(run) - 1), height: 3, class: "hand" })); run = null; } }
      if (wide > word.length * 7.4 + 10) g.append(text(from + 6, y + high / 2 + 3.5, word, { class: `on on${b.kind}` }));
    }
  }
  bypass(f, r, ""); ending(f, r, f.T);
  hover(box, f, (n) => r.by[n], (v) => [...changes(r, v.season).map(cap), r.untold.number ? "" : `${cap(many(v.standing, "building"))}${v.part ? "" : `, ${many(r.buildings.filter((b) => handAt(b, v.season)).length, "hand")}`}`]);
}
const TOPS = [2000, 4000, 6000, 8000, 10000, 12000, 16000, 20000, 24000, 28000, 32000];
export function takings(r, box) {
  const max = TOPS.find((t) => t >= Math.max(...r.by.map((v) => Math.max(v.took, v.costs || 0)))) || 40000, f = frame(box, 200, "Takings season by season, with the bills as a line. The table below has the numbers.", { top: 46, left: (box.clientWidth || 860) < 560 ? 62 : 78 }), y = (v) => f.foot - v / max * f.H, bar = Math.min(17, f.slot - 2);
  grid(f, max);
  for (const v of r.by) { const h = f.foot - y(v.took); if (h > .5) f.g.append(s("rect", { x: f.x(v.season + .5) - bar / 2, y: f.foot - h, width: bar, height: h, class: `bar${v.part ? " part" : ""}` })); }
  const bills = r.by.filter((v) => v.costs);
  if (bills.length) f.g.append(s("path", { class: "bills", d: bills.map((v, i) => `${i ? "L" : "M"}${f.x(v.season)} ${y(v.costs)}H${f.x(v.season + 1)}`).join("") }));
  let last = -99;
  turns(r).forEach((t, i) => { const x = Math.max(f.x(t.season + .5), last + 21); last = x; f.g.append(s("line", { x1: f.x(t.season + .5), x2: f.x(t.season + .5), y1: 26, y2: f.foot, class: "mark" }), s("circle", { cx: x, cy: 14, r: 10, class: "pin" }), text(x, 19, i + 1, { "text-anchor": "middle", class: "pinned" })); });
  if (r.over !== OPEN) f.g.append(s("line", { x1: f.x(r.seasons), x2: f.x(r.seasons), y1: 40, y2: f.foot, class: "shut" }));
  hover(box, f, (n) => r.by[n], (v) => [v.part ? "The season it was sold in" : "", `Took about ${about(v.took)}`, v.costs ? `Bills about ${dollars(v.costs)}` : "", ...changes(r, v.season).map(cap)]);
}
function books(r, box) {
  const L = r.R.levels[r.level], pts = [{ season: -1, cash: L.cash, debt: r.R.debt }, ...r.books, { season: r.seasons - 1, cash: r.cash, debt: r.debt }], max = [12000, 16000, 20000, 30000, 40000, 60000, 80000, 100000].find((t) => t >= Math.max(L.credit, ...pts.map((p) => Math.max(p.cash, p.debt))));
  const f = frame(box, 170, "Cash in the till and money owed, year by year. The table below has the numbers.", { left: 66 }), y = (v) => f.foot - v / max * f.H;
  grid(f, max); bypass(f, r);
  f.g.append(s("line", { x1: f.L, x2: f.W - f.R, y1: y(L.credit), y2: y(L.credit), class: "limit" }));
  for (const k of ["debt", "cash"]) f.g.append(s("path", { class: `line ${k}`, d: pts.map((p, i) => `${i ? "L" : "M"}${f.x(p.season + 1)} ${y(p[k])}`).join("") }), ...pts.map((p) => s("circle", { cx: f.x(p.season + 1), cy: y(p[k]), r: 4, class: `dot ${k}` })));
  f.g.append(text(f.L + 6, y(L.credit) - 6, `${f.small ? "Limit" : "The bank's limit"}: ${dollars(L.credit)}`, { class: "halo" }));
  box.replaceChildren(f.g);
}
// The road in each season, as the rules have it with no holiday weeks: what passed the town, what a long street and billboards added, and what the exit sign kept.
export function road(r, season) {
  const L = r.R.levels[r.level], year = Math.floor(season / 4), flow = (list) => Math.floor(r.R.season[season % 4] * list[year] / 4), sign = r.exit !== null && r.exit <= season, base = flow(L.year), t = sign ? flow(L.exit) : base;
  const more = Math.floor(t / 16) * (r.boards.filter((v) => v <= season).length + (r.untold.number ? 0 : 2 * Math.max(0, standing(r, season).length - r.R.long)));
  return { season, base, sign: t - base, more, all: t + more };
}
function highway(r, box) {
  const all = r.by.map((v) => road(r, v.season)), max = 200, f = frame(box, 150, "How busy the road past the town was, season by season, and what the signs and a long street added.", { left: (box.clientWidth || 860) < 560 ? 40 : 78 }), y = (v) => f.foot - v / max * f.H, bar = Math.min(17, f.slot - 2);
  grid(f, max, (v) => String(v), [0, 100, 200]);
  for (const v of all) { let from = 0; for (const [cls, n] of [["asphalt", v.base], ["kept", v.sign], ["drew", v.more]]) { if (!n) continue; f.g.append(s("rect", { x: f.x(v.season + .5) - bar / 2, y: y(from + n), width: bar, height: y(from) - y(from + n), class: cls })); from += n; } }
  bypass(f, r); ending(f, r);
  hover(box, f, (n) => all[n], (v) => [`The road itself: ${v.base}`, v.sign ? `Kept by the exit sign: ${v.sign}` : "", v.more ? `Drawn by the street${r.boards.length ? " and billboards" : ""}: ${v.more}` : ""]);
}
const drawn = (root, r) => { for (const [cls, fn] of [["map", street], ["lots", lots], ["takings", takings], ["highway", highway], ["books", books]]) fn(r, root.querySelector(`.${cls}`)); };

// ---------------------------------------------------------------- where it turned
const four = (r, a) => (a >= 0 && a + 4 <= r.by.filter((v) => !v.part).length ? sum(r.by.slice(a, a + 4), (v) => v.took) : null);
export function turns(r) {
  const out = [], put = (season, weight, words) => out.push({ season, weight, words }), L = r.R.levels[r.level], last = r.seasons - 1, bought = r.buildings.filter((b) => !b.given).sort((a, b) => a.built - b.built);
  const count_ = r.by.map((v) => v.standing), full = count_.indexOf(LOTS), top = Math.max(...count_), topped = count_.indexOf(top);
  const told = !r.untold.number;             // with buildings left out of the code, nothing is said of how the street grew
  if (bought.length && told) put(bought[0].built, bought[0].built < 4 ? 3 : 7, `The first building of your own: a ${KIND[bought[0].kind]}, ${bought[0].lot === 2 ? "straight across the road from the gas station" : [7, 9].includes(bought[0].lot) ? "next door to the gas station" : `on ${at(bought[0].lot)}`}.`);
  if (full >= 0 && told) put(full, 9, "The last empty lot was filled. All twelve were working for the town.");
  else if (told && top > 2 && topped > (bought[0]?.built ?? 0)) put(topped, 7, `The street reached ${num(top)} buildings, the most it ever had.`);
  const hands = r.buildings.filter((b) => b.worked && b.since !== null).map((b) => b.since);
  if (hands.length) { const first = Math.min(...hands), n = hands.filter((v) => v === first).length; put(first, 5, n === 1 ? "The first hired hand started." : `The first hired hands started, ${num(n)} of them.`); }
  if (r.exit !== null) put(r.exit, r.seasons > BYPASS ? 8 : 5, `The exit sign was bought for ${dollars(r.R.exit[1])}.`);
  const a = four(r, 24), b = four(r, 28);
  if (r.seasons > BYPASS) put(BYPASS, 9, `The bypass opened.${a && b ? ` The town took about ${about(a)} in 1956 and about ${about(b)} in 1957.` : ""}`);
  const pts = [...r.books, { season: last, debt: r.debt }], deep = most([{ season: -1, debt: r.R.debt }, ...pts], (p) => p.debt), clear = pts.find((p) => p.season > deep.season && p.debt < 200);
  if (deep.debt >= 5000 && deep.season < last) put(deep.season, 5, `The loan was at its largest at a year's end, about ${about(deep.debt)} of the ${dollars(L.credit)} the bank allows.`);
  if (clear && clear.season < last) put(clear.season, 6, "The year ended with nothing owed.");
  const gone = r.buildings.filter((v) => v.gone !== null);
  if (gone.length) { const first = Math.min(...gone.map((v) => v.gone)), n = gone.filter((v) => v.gone === first); put(first, 6, n.length === 1 ? `The ${KIND[n[0].kind]} at ${at(n[0].lot)} was pulled down.` : `${cap(num(n.length))} buildings were pulled down.`); }
  const best = most(r.by, (v) => v.took);
  if (r.left < 2) put(best.season, 5, `The best season: about ${about(best.took)} taken.`);
  if (r.over === CLOSED) put(last, 10, `The debt went over ${dollars(L.credit)}, and the bank closed the town.`);
  if (r.over === SOLD) put(last, 10, `The town was sold, worth ${dollars(r.worth)}.`);
  return out.sort((x, y) => y.weight - x.weight).slice(0, 6).sort((x, y) => x.season - y.season || (x.weight === 10) - (y.weight === 10) || y.weight - x.weight);
}

// ---------------------------------------------------------------- what each building earned, and what the hands did
function earned(r) {
  const box = el("section", "", "sheet menu"), list = el("ol"), rows = [...r.buildings].sort((a, b) => b.made - a.made), top = Math.max(1000, ...rows.map((v) => Math.max(v.took, v.goods + v.wages + v.upkeep + v.price))), head = el("div", "", "row head");
  box.append(el("h2", "What each building earned"), el("p", "The upper bar is what its cars paid. The lower one is what it cost. The best is first."), keys(["took", "What the cars paid"], ["goods", "Goods to restock it"], ["wage", "The hand"], ["keep", "Upkeep"], ["price", "Half what it cost to build"]));
  head.append(...["", "", "Cars", "Paid", "Cost", "Left"].map((w) => el("span", w)));
  for (const v of rows) {
    const li = el("li", "", "row"), who = el("span", "", "name"), bars = el("span", "", "bars"), pic = s("svg", { viewBox: "0 0 32 51", class: "pic", "aria-hidden": "true" }), cell = (label, words, cls = "") => { const c = el("span", words, `n ${cls}`); c.dataset.label = label; return c; }, words = el("span");
    pic.append(s("path", { d: dots(v.kind, 0, 51, 4, 3), class: `k${v.kind}` }));
    words.append(el("b", cap(KIND[v.kind])), el("small", `${place(v.lot)}. ${v.given ? "From the start" : cap(when(v.built))}${v.gone === null ? "" : ` to ${when(v.gone)}`}`)); who.append(pic, words);
    for (const parts of [[["took", v.took]], [["goods", v.goods], ["wage", v.wages], ["keep", v.upkeep], ["price", v.price]]]) { const line = el("span"); for (const [cls, n] of parts) { if (!n) continue; const i = el("i", "", cls); i.style.width = `${Math.max(0, n) / top * 100}%`; line.append(i); } bars.append(line); }
    bars.setAttribute("aria-hidden", "true");
    li.append(who, bars, cell("Cars", count(v.served)), cell("Paid", about(v.took)), cell("Cost", about(v.took - v.made)), cell("Left", about(v.made), v.made < 0 ? "made loss" : "made"));
    list.append(li);
  }
  box.append(head, list, el("p", `Cars are counted to the nearest ${r.left === 3 ? "eight" : "four"}, so the sums are near. A building counts at the end for half what it cost, so the other half is its price here. The rates and the interest are the whole town's, and are not in these sums.${r.untold.number ? ` ${cap(many(r.untold.number, "building"))} pulled down earlier ${r.untold.number === 1 ? "is" : "are"} not shown.` : ""}`, "small"));
  return box;
}
// By kind: how many cars one of them served in a season, and what it left. Seasons a kind stood are added up over all of that kind.
export function byKind(r) {
  return Array.from({ length: KINDS }, (_, kind) => {
    const all = r.buildings.filter((b) => b.kind === kind), stood = sum(all, (b) => b.stood), left = sum(all, (b) => b.took - b.goods - b.wages - b.upkeep);
    return { kind, n: all.length, stood, cars: sum(all, (b) => b.served) / Math.max(1, stood), each: left / Math.max(1, stood), left, price: r.R.kinds[kind][COST] };
  }).filter((v) => v.n && v.stood);
}
function kinds(r) {
  const box = el("section", "", "sheet"), rows = byKind(r).sort((a, b) => b.each - a.each), scroll = el("div", "", "scroll");
  box.append(el("h2", "What paid for itself"), el("p", "One building of each kind, over an average season: the cars it served, and what they left when its goods, its hand and its upkeep were paid."));
  scroll.append(table(["Kind", "Cars a season", "Left a season", "Cost to build", "Seasons to pay it back"], rows.map((v) => [cap(v.n > 1 ? `${KIND_S[v.kind]}, ${num(v.n)}` : KIND[v.kind]), String(Math.round(v.cars)), about(v.each, 10), dollars(v.price), v.each <= 0 ? "never" : v.price / v.each > 40 ? "over 40" : String(Math.max(1, Math.ceil(v.price / v.each)))]), "numbers pays"));
  box.append(scroll);
  const hired = r.buildings.filter((b) => b.worked && b.byHand !== null && b.paid);
  if (hired.length) {
    const list = el("ul", "", "purse hired"), all = hired.map((b) => ({ b, in: b.byHand * (r.R.kinds[b.kind][PAYS] - r.R.kinds[b.kind][GOODS]) })).sort((x, y) => (y.in - y.b.wages) - (x.in - x.b.wages)), top = Math.max(...all.map((v) => Math.max(v.in, v.b.wages))), took = sum(all, (v) => v.in), paid = sum(all, (v) => v.b.wages);
    box.append(el("h3", "What the hands earned"), el("p", `${took >= paid ? `The hands were paid ${dollars(paid)}, and the cars they served left about ${about(took)} when the goods were paid for.` : `The hands were paid ${dollars(paid)}, more than the ${about(took)} or so their cars left when the goods were paid for.`} Each figure is what was left after his wages. Some of those cars you could have served yourself.`), keys(["took", "Left by the cars he served"], ["wage", "His wages"]));
    for (const { b, in: n } of all) { const li = el("li"), two = el("span", "", "two"); for (const [cls, v] of [["took", n], ["wage", b.wages]]) { const i = el("i", "", cls); i.style.width = `${v / top * 100}%`; two.append(i); } two.setAttribute("aria-hidden", "true"); li.append(el("span", `${cap(KIND[b.kind])}, ${place(b.lot).toLowerCase()}, ${many(b.paid, "season")}`), el("b", about(n - b.wages), n < b.wages ? "loss" : ""), two); list.append(li); }
    box.append(list);
  }
  return box;
}

// ---------------------------------------------------------------- the cars: what became of every one that turned off the road
function traffic(r) {
  const box = el("section", "", "sheet cars"), first = r.served - r.second, all = [["served", "Served", first], ["twice", "Served again, on a second stop", r.second], ["busy", "Drove on: every one was busy", r.busy], ["none", "Drove on: the town had not got it", r.noneHere], ["out", "Lost: it was sold out", r.out], ["gave", "Lost: nobody came in time", r.gaveUp]].filter(([, , n]) => n), total = sum(all, ([, , n]) => n), bar = el("div", "", "split"), list = el("ul", "", "tally");
  box.append(el("h2", "The cars"), el("p", `About ${cars(total - r.second)} cars turned off the road. This is what became of them. A car that drives on thinks no worse of the town. A car that is lost tells people, and the town's name falls.`));
  for (const [cls, , n] of all) { const i = el("i", "", cls); i.style.width = `${n / total * 100}%`; bar.append(i); }
  bar.setAttribute("aria-hidden", "true");
  list.append(...all.map(([cls, w, n]) => { const li = el("li"), who = el("span", w); who.prepend(el("i", "", cls)); li.append(who, el("b", n < 40 ? count(n) : cars(n))); return li; }));
  box.append(bar, list);
  if (r.second) box.append(el("p", `The second stops brought in about ${about(r.secondTook)}, ${percent(r.secondTook, r.total)}% of all the town took, from cars that were in town already.`));
  const gone = r.buildings.filter((b) => b.gaveUp).sort((a, b) => b.gaveUp - a.gaveUp), dry = r.soldOut.map((n, k) => ({ n, k })).filter((v) => v.n).sort((a, b) => b.n - a.n);
  if (gone.length || dry.length) {
    const flow = el("div", "", "flow"), top = Math.max(...gone.map((b) => b.gaveUp), ...dry.map((v) => v.n));
    for (const [head, rows, none] of [["Sold out", dry.map((v) => [cap(KIND_S[v.k]), v.n]), "No car ever found a thing sold out."], ["Nobody came in time", gone.map((b) => [`${cap(KIND[b.kind])}, ${place(b.lot).toLowerCase()}`, b.gaveUp]), "Every car that stopped was served."]]) {
      const d = el("div"), ul = el("ul", "", "purse out"); d.append(el("h3", head));
      for (const [w, n] of rows) { const li = el("li"), g = el("span", "", "gauge"), i = el("i"); i.style.width = `${n / top * 100}%`; g.append(i); g.setAttribute("aria-hidden", "true"); li.append(el("span", w), el("b", n > 15 ? `about ${n}` : String(n)), g); ul.append(li); }
      d.append(rows.length ? ul : el("p", none)); flow.append(d);
    }
    box.append(flow);
  }
  return box;
}

// ---------------------------------------------------------------- the money
function money(r) {
  const box = el("div", "", "flow"), { R } = r, L = R.levels[r.level], took = Array.from({ length: KINDS }, (_, k) => sum(r.buildings.filter((b) => b.kind === k), (b) => b.took)), known = sum(took), ins = took.map((v, k) => [cap(KIND_S[k]), v]).filter(([, v]) => v);
  if (r.untold.number && r.total > known) ins.push(["Buildings not shown", r.total - known]);
  ins.sort((x, y) => y[1] - x[1]);
  const outs = [["Restocking", r.restock], ["Hands' wages", r.wages], ["Rates on the town", r.rates], ["Upkeep of buildings", r.upkeep], [r.back ? "Buildings, less those pulled down" : "Buildings", r.built - r.back], ["Buildings not shown", r.untold.cost + r.untold.ran], ["Billboards", r.boardsCost + r.boardsUpkeep], ["The exit sign", r.exitCost], ["Interest", r.interest], ["What the till had no room for", r.full]].filter(([, v]) => v > 0).sort((x, y) => y[1] - x[1]), top = Math.max(...[...ins, ...outs].map(([, v]) => v));
  for (const [cls, head, rows, total] of [["in", "Where it came from", ins, r.total], ["out", "Where it went", outs, sum(outs, ([, v]) => v)]]) {
    const d = el("div"), ul = el("ul", "", `purse ${cls}`);
    for (const [w, v] of rows) { const li = el("li"), g = el("span", "", "gauge"), i = el("i"); i.style.width = `${v / top * 100}%`; g.append(i); g.setAttribute("aria-hidden", "true"); li.append(el("span", w), el("b", cls === "in" ? about(v) : dollars(v)), g); ul.append(li); }
    const t = el("li", "", "all"); t.append(el("span", "In all"), el("b", dollars(total))); ul.append(t);
    d.append(el("h3", head), ul); box.append(d);
  }
  return [box, el("p", `The town began with ${dollars(L.cash)} in the till and ${dollars(R.debt)} owed.`, "small")];
}

// ---------------------------------------------------------------- the road, the signs and the name
function signs(r) {
  const box = el("section", "", "sheet"), late = r.by.filter((v) => v.season >= BYPASS), way = r.by.map((v) => road(r, v.season)), kept = sum(way, (v) => v.sign), after = sum(way.slice(BYPASS), (v) => v.base + v.sign), names = [...r.books.map((b) => [yearOf(b.season), b.name]), [r.over === OPEN ? 1959 : cap(when(r.seasons - 1)), r.name]];
  const say = [r.boards.length ? `${cap(many(r.boards.length, "billboard"))} stood on the highway, the first from ${when(r.boards[0])}. ${r.boards.length === 1 ? "It" : "They"} cost ${dollars(r.boardsCost + r.boardsUpkeep)} with the upkeep.` : "No billboard was put up.",
    r.exit !== null ? `The exit sign was bought in ${when(r.exit)}${late.length && after ? `, and ${percent(kept, after)}% of the road from 1957 on was there because of it` : ""}.` : r.seasons > 20 ? "The exit sign was never bought." : ""].filter(Boolean);
  box.append(el("h2", "The road and the signs"), el("p", "How many cars passed, as the rules have it. A season of 200 is about as busy as the road ever gets."), keys(["asphalt", "The road itself"], ...(kept ? [["kept", "Kept by the exit sign"]] : []), ...(way.some((v) => v.more) ? [["drew", r.boards.length ? "Drawn by a long street and billboards" : "Drawn by a long street"]] : [])), el("div", "", "highway"), el("p", say.join(" ")));
  const strip = el("ol", "", "names");
  strip.append(...names.map(([y, n]) => { const li = el("li"); li.append(el("span", String(y)), el("b", String(n))); li.style.setProperty("--n", n / 99); return li; }));
  box.append(el("h3", "The town's name"), el("p", `It began at 50. It is the chance in a hundred that a passing car turns off at all${r.left ? ", here at the end of every second year" : ", here at the end of each year"}.`), strip);
  return box;
}

// ---------------------------------------------------------------- the logbook: a line or two for each year
function logbook(r) {
  const box = el("section", "", "sheet log"), list = el("dl"), ends = new Map([...r.books, { season: r.seasons - 1, cash: r.cash, debt: r.debt, name: r.name }].map((b) => [Math.floor(b.season / 4), b]));
  box.append(el("h2", "The logbook"));
  for (let i = 0; i < Math.ceil(r.seasons / 4); i++) {
    const mine = r.by.filter((v) => v.year === i), out = [], b = ends.get(i), n = mine.at(-1).standing, tale = !r.untold.number;
    for (const v of mine) { const t = changes(r, v.season); if (t.length) out.push(`${cap(SEASONS[v.season % 4])}: ${and(t)}.`); }
    if (r.first && Math.floor((r.first - 1) / 4) === i) out.push(`The till could not pay ${SEASONS[(r.first - 1) % 4]}'s bills, for the first time.`);
    if (!out.length) out.push(tale ? "Nothing built, and nobody hired." : "Nothing the code has room for.");
    const tail = [`took about ${about(sum(mine, (v) => v.took))}`, ...(tale ? [many(n, "building")] : [])]; if (b) tail.push(`${dollars(b.cash)} in the till`, b.debt ? `${dollars(b.debt)} owed` : "nothing owed");
    const dd = el("dd", out.join(" ") + " "); dd.append(el("small", cap(tail.join(", ")) + "."));
    list.append(el("dt", FIRST + i), dd);
  }
  box.append(list);
  return box;
}

// ---------------------------------------------------------------- what went well, and what to look at again. The advice is what tests of the rules showed, with programs playing: see JOURNAL.md
export function notes(r) {
  const good = [], look = [], { R } = r, L = R.levels[r.level], n = r.by.map((v) => v.standing), top = Math.max(...n), full = n.indexOf(LOTS), last = r.seasons - 1, turned = r.served - r.second + r.busy + r.noneHere + r.out + r.gaveUp;
  const has = Array.from({ length: KINDS }, (_, k) => r.stands.filter((b) => b.kind === k).length), way = r.by.map((v) => road(r, v.season)), known = r.left < 3, deep = Math.max(...r.books.map((b) => b.debt), r.debt), early = r.books.find((b) => b.season === 3) ?? (r.seasons <= 4 ? { debt: r.debt } : null);
  const busy = known ? r.by.filter((v) => v.standing >= 5 && !v.part && v.season < BYPASS) : [], posts = sum(busy, (v) => v.standing), manned = sum(busy, (v) => r.buildings.filter((b) => handAt(b, v.season)).length), quit = known ? r.stands.filter((b) => b.paid && b.since !== null && !b.every && b.since < BYPASS && b.since + b.paid >= 24 && b.since + b.paid <= last - 2) : [];
  const on = Array(LOTS).fill(-1); r.stands.forEach((b) => { on[b.lot] = b.kind; });
  const alike = sum(on, (k, i) => (k < 0 ? 0 : (i % COLS < COLS - 1 && on[i + 1] === k) + (i < COLS && on[i + COLS] === k)));      // how many pairs of neighbours are the same kind
  if (rank(r) === 4) good.push(`Ten years, and worth over ${dollars(R.worth.at(-1))}. There is no higher rank.`);
  if (full >= 0 && full < 20) good.push(`All twelve lots were filled by ${when(full)}. Every building after the eighth brings an eighth more cars to all of them.`);
  if (r.exit !== null && r.exit <= BYPASS && r.seasons > BYPASS + 3) good.push(`The exit sign was up in time for the bypass, and the road was nearly twice as busy for it.`);
  if (r.seasons >= 8 && r.gaveUp + r.out < turned * .02 && r.served > 500) good.push(r.gaveUp + r.out ? `Hardly a car was lost: about ${count(r.gaveUp + r.out)} of the ${cars(turned)} that turned off found nobody to serve them, or the thing sold out.` : "Not one car was lost. Nobody waited in vain, and nothing was sold out.");
  if (r.served > 1000 && r.second > r.served * .115 && alike < 4) good.push(`One car in ${num(Math.round(r.served / r.second))} was served on a second stop. Unlike things stand next door and across the road, as they should.`);
  if (busy.length > 8 && manned > posts * .92) good.push("Nearly every building had a hand in every season, once there were too many for one pair of legs.");
  if (!r.debt) good.push("The whole loan was paid back.");
  if (!r.short) good.push("The till paid every season's bill in full.");
  if (!good.length) good.push(`The town stayed open for ${many(r.seasons, "season")}.`);

  if (r.over === CLOSED) look.push(`It closed ${dollars(r.debt - L.credit)} over the bank's limit. What the till cannot pay at a season's end goes on the loan${r.seasons <= 14 ? ", so keep about $1,500 in the till when you build" : ", season after season, and the interest with it"}.`);
  if (early && early.debt > 8000 && (r.level === 2 || r.over === CLOSED)) look.push(`${r.seasons > 4 ? `After one year the loan stood at about ${about(early.debt)}` : "The loan went over the limit in the first year"}. The bank allows ${dollars(L.credit)}. Owing up to $7,000 is enough to fill the street, on every level.`);
  if (known && r.over !== CLOSED && r.seasons > 12 && deep < 5000 && n[Math.min(last, 11)] < 9) look.push(`The loan was never above about ${about(Math.max(deep, R.debt))}, and there were ${num(n[Math.min(last, 11)])} buildings at the end of 1952. Borrow up to $7,000 early on, and build with it. In our tests a town that borrowed no more than it began with was worth ${r.level ? "less than a third" : "two thirds"} as much.`);
  if (r.over === SOLD) look.push(`A town that is sold is ranked ${R.ranks.at(-2).toLowerCase()} at best.${r.seasons <= BYPASS && top >= 8 ? " With the exit sign, a long street goes on earning after the bypass, and is worth more in 1959." : ""}`);
  if (known && r.seasons >= 16 && top < LOTS) look.push(`${cap(num(LOTS - top))} of the twelve lots ${LOTS - top === 1 ? "was" : "were"} always empty. A full street is worth nearly twice what eight buildings are, for a long street brings more cars to every door in it. Have all twelve up by the end of 1954.`);
  else if (known && r.seasons >= 16 && full > 19) look.push(`The street was not full until ${when(full)}. Have all twelve lots built on by the end of 1954. Building as soon as you can pay for it is as good as waiting for spring.`);
  if (r.exit === null && r.seasons > BYPASS + 3) look.push(`The exit sign was never bought. It costs ${dollars(R.exit[1])}, and a full street without it was worth about $40,000 less in our tests. It does nothing until the bypass opens, so any time before the spring of 1957 will do.${r.level && top >= 8 ? " Without it, let the hands at the garage, the curios and the drive-in go when the bypass opens." : ""}`);
  else if (r.exit > BYPASS + 1) look.push(`The exit sign came in ${when(r.exit)}. The bypass opens in the spring of 1957, and each year without the sign costs a full street more than $12,000.`);
  if (busy.length >= 4 && manned < posts * .75) look.push(`${manned ? `Before the bypass, with five buildings or more, ${percent(posts - manned, posts)}% of them had no hand` : "Nobody was ever hired, with five buildings or more to serve"}${r.gaveUp > 40 ? `, and about ${cars(r.gaveUp)} cars drove off because nobody came` : ""}. One pair of legs can serve four. From then on every building is worth a hand, the garage and the curios too.`);
  if (quit.length && r.exit !== null && r.stands.length >= 8) look.push(`${cap(many(quit.length, "hand"))} ${quit.length === 1 ? "was" : "were"} let go about the time of the bypass. With the exit sign up, a full street is still busy enough for a hand to earn his wages at nearly every building.`);
  if (r.out > Math.max(60, turned * .023)) look.push(`About ${cars(r.out)} cars found a thing sold out, most often at the ${KIND_S[most(r.soldOut.map((v, k) => ({ v, k })), (x) => x.v).k]}. Each one costs the town's name. Restock when three or four are left, not when the last has gone.`);
  if (r.seasons >= 12 && top >= 6) {
    const short = [GAS, DINER, MOTEL].filter((k) => !has[k]);
    if (short.length) look.push(`There was no ${and(short.map((k) => KIND[k])).replace(" and ", " and no ")} at the end. Fuel, a meal and a bed are what most cars want. Of twelve buildings, three gas stations, three diners and two motels did best.`);
    else if (has[GAS] === 1 && r.stands.length >= 8) look.push("There was only the one gas station. Fuel is what most cars want, all year round, and in a long street three gas stations do much better than one.");
    if (r.noneHere > turned * .2 && !short.length) look.push(`About ${cars(r.noneHere)} cars wanted something the town had not got. More kinds of building would have stopped them.`);
  }
  if (alike >= 4 && known) look.push(`${cap(num(alike))} pairs of neighbours are the same kind of building. A car's second want is never the thing it has just had, so put unlike things next door and across the road. In our tests that was worth about $13,000 to a full street.`);
  if (r.boards.length) look.push(`${r.boards.length === 1 ? "The billboard" : `The ${num(r.boards.length)} billboards`} cost ${dollars(r.boardsCost + r.boardsUpkeep)}. In our tests they never brought back what they cost. Each building after the eighth draws twice as many cars as one of them.`);
  const parted = r.buildings.filter((b) => b.gone !== null && b.gone >= 24 && b.gone < 38).length;
  if (parted > 1) look.push(`${cap(many(parted, "building"))} ${parted === 1 ? "was" : "were"} pulled down in the late years. A long street is what draws the cars that are left, so pulling down to eight made our towns worth a fifth less.`);
  const owing = r.books.filter((b) => b.debt >= 1500 && b.cash >= b.debt + 1500);
  if (owing.length > 1) look.push("For years there was enough in the till to pay the whole loan off. The interest was money for nothing.");
  if (!look.length) look.push(r.level < 2 ? "Little to put right. Try the next level up." : "Little to put right.");
  return { good: good.slice(0, 6), look: look.slice(0, 6) };
}

// ---------------------------------------------------------------- the whole report
let letters = null;
function draw(root, r, o) {
  const front = el("section", "", "cover"), input = document.createElement("input"), called = el("p", "", "named"), card = el("div", "", "card");
  Object.assign(input, { value: o.name, maxLength: o.most, placeholder: "Name your town", autocomplete: "off", spellcheck: false });
  input.setAttribute("aria-label", "The town's name");
  input.oninput = () => { if (letters) letters(input.value.trim()); root.dataset.called = input.value.trim(); o.rename(input.value); };
  root.dataset.called = o.name || "";
  called.append(input);
  const nums = el("dl", "", "nums"), won = badges(r), words = el("div", "", "words");
  for (const [k, v] of [["Rank", rankName(r)], ["Worth", dollars(r.worth)], [r.untold.number ? "Cars, where known" : "Cars served", count(Math.round(r.served / 10) * 10)], ["Buildings", `${r.stands.length} of ${LOTS} lots`]]) { const d = el("div"); d.append(el("dt", k), el("dd", v)); nums.append(d); }
  words.append(called, el("h1", headline(r)), el("p", deck(r), "deck"), nums);
  if (won.length) { const b = el("ul", "", "badges"); b.append(...won.map((w) => el("li", w))); words.append(b); }
  front.append(card, words);

  const plan = el("section", "", "sheet town"), hand = r.buildings.some((b) => b.paid && b.since !== null), least = r.left === 3 && r.buildings.some((b) => b.paid);
  plan.append(el("h2", r.over === OPEN ? "The street at the end of 1959" : "The street at the end"), el("div", "", "map"), el("h3", "Lot by lot"), el("p", `Every lot along the ten years. ${hand ? "The white line along the foot of a building is the seasons its hand was paid. " : ""}The dashed line is the day the bypass opened.`), el("div", "", "lots"));
  if (least) plan.append(el("p", "So much was built and pulled down here that the code has no room for when each hand worked, or for the buildings that came before.", "small"));

  const firstly = el("section", "", "sheet"), marks = el("ol", "", "turns");
  marks.append(...turns(r).map((t) => { const li = el("li"); li.append(el("b", cap(when(t.season)) + ". "), t.words); return li; }));
  firstly.append(el("h2", "Takings and bills"), el("p", r.left === 3 ? "What came in each season. The bills are not known for this town, because the code has no room for when each hand worked." : "What came in each season, against the bills at its end: the rates, the hands, the upkeep and the interest. Restocking is paid for as you go, and is not in the line."), keys(["took", "Takings"], ...(r.by.some((v) => v.costs) ? [["bills", "Bills"]] : [])), el("div", "", "takings"), el("h3", "Where it turned"), marks);

  const purse = el("section", "", "sheet"), more = el("details"), scroll = el("div", "", "scroll"), ends = new Map([...r.books, { season: r.seasons - 1, cash: r.cash, debt: r.debt }].map((b) => [b.season, b]));
  purse.append(el("h2", "The money"), ...money(r), el("h3", "The till and the loan"), keys(["cash", "Cash in the till"], ["debt", "Money owed"]), el("div", "", "books"));
  scroll.append(table(["Season", "Took", "Bills", "Cash", "Owed", "Buildings"], r.by.map((v) => [cap(when(v.season)), about(v.took), v.costs ? dollars(v.costs) : "", ends.has(v.season) ? dollars(ends.get(v.season).cash) : "", ends.has(v.season) ? dollars(ends.get(v.season).debt) : "", r.untold.number ? "" : v.standing]), "numbers"));
  more.append(el("summary", "The numbers as a table"), el("p", `${r.left < 2 ? "Takings are to the nearest $200, and to the nearest $800 above $6,400." : "Takings are known for each year only, and are shared out here by how busy the road was in each season."} Bills are worked out from the buildings, the hands and the loan, and are near. Cash is to the nearest $200, and to the nearest $3,000 above $6,400. Debt is to the nearest $400. That is so they fit in the code on the television. The last line of cash and debt is exact, and so are the costs above.`, "small"), scroll);
  if (r.left) more.append(el("p", `So much happened in this town that the till, the loan and the name are given every second year${r.left > 1 ? ", and the takings year by year" : ""}.`, "small"));
  purse.append(more);

  const end = el("section", "", "sheet look"), { good, look } = notes(r), list = (items) => { const u = el("ul"); u.append(...items.map((t) => el("li", t))); return u; };
  end.append(el("h2", "What went well"), list(good), el("h2", "Worth another look"), list(look));

  root.replaceChildren(front, plan, firstly, earned(r), kinds(r), traffic(r), signs(r), purse, end, logbook(r));
  resize(root, r);
  const again = el("p", "", "again"), a = el("a", "Play Roadside");
  a.href = "https://keepers.retroverse.studio/roadside/";
  again.append(a);
  root.append(again);
}
function resize(root, r) { letters = postcard(r, root.querySelector(".card"), root.dataset.called); drawn(root, r); }

export default {
  id: "roadside", name: "Roadside", yours: "Your towns",
  parse, key, title: name, draw, resize,
  line: (r) => `${LEVELS[r.level]} level. ${ended(r)}, worth ${dollars(r.worth)}`,
  sorts: [{ key: "worth", label: "Worth most", get: (r) => -r.worth }, { key: "seasons", label: "Ran longest", get: (r) => -r.seasons }, { key: "took", label: "Took most", get: (r) => -r.total }],
  filters: [{ key: "level", label: "Level", get: (r) => LEVELS[r.level] }, { key: "over", label: "Ending", get: (r) => ["Closed", "Still open", "Sold"][r.over] }],
  bests(all) {
    const rich = most(all, (v) => v.report.worth), took = most(all, (v) => v.report.total), busy = most(all, (v) => v.report.served);
    return [["Worth most", dollars(rich.report.worth), rich.name], ["Took most", dollars(took.report.total), took.name], ["Most cars served", cars(busy.report.served), busy.name]];
  },
};
