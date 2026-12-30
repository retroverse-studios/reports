// Junction's report: a small railway company's report to its owners, as a country printer would have set it in 1900, with a map of the line on the front.
import { parse, key, rank, rankName, badges, resale, CLOSED, OPEN, SOLD, TRACKS, TOWN, MAIL, COAL, GRAIN, TIMBER, TANK, GOODS, HEAVY, PRICE, WAGONS } from "./link.js";
import ART from "./engines.js";
import { el, s, text, table, count, and } from "../draw.js";

const SEASONS = ["spring", "summer", "autumn", "winter"], LEVELS = ["Easy", "Normal", "Hard"], ALL = 40, FIRST = 1890, ORD = ["first", "second", "third", "fourth"];
const FAR = ["the mine", "the farm", "the forest", "the port"], AT = ["the town", ...FAR], ENGINE = ["", "tank", "Goods", "Heavy"];
const yearOf = (n) => FIRST + Math.floor(n / 4), when = (n) => `${SEASONS[n % 4]} ${yearOf(n)}`, cap = (w) => w[0].toUpperCase() + w.slice(1);
const dollars = (n) => (n < 0 ? "-$" : "$") + count(Math.abs(n)), about = (n, to = 100) => dollars(Math.round(n / to) * to || 0);
const num = (n) => ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty"][n] ?? count(n), many = (n, one, more = one + "s") => `${num(n)} ${n === 1 ? one : more}`;
const sum = (list, get = (v) => v) => list.reduce((t, v, i) => t + get(v, i), 0), most = (list, get) => list.reduce((a, b) => (get(b) > get(a) ? b : a)), percent = (a, b) => Math.round(100 * a / Math.max(1, b));
const ended = (r) => [`Closed in ${when(r.seasons - 1)}`, "Still running", `Sold in ${when(r.seasons - 1)}`][r.over];
const name = (r) => [`The line that closed in ${when(r.seasons - 1)}`, `A line worth ${dollars(r.worth)}`, `The line sold in ${when(r.seasons - 1)}`][r.over];
const dots = (kind, x, y, w, h) => ART[kind - 1].flatMap((row, j) => [...row].map((c, i) => (c === "X" ? `M${x + i * w} ${y + j * h}h${w}v${h}h${-w}z` : ""))).join("");
const tracksOpen = (r) => r.opened.filter((o) => o !== null).length;
const keys = (...list) => { const p = el("p", "", "key"); p.append(...list.map(([cls, words]) => { const k = el("span", words); k.prepend(el("i", "", cls)); return k; })); return p; };

// ---------------------------------------------------------------- the map of the line, as it was at the end. A line is drawn thicker the more its trains took
export function plan(r, box, called) {
  const small = (box.clientWidth || 900) < 560, W = small ? 400 : 960, H = small ? 390 : 420, g = s("svg", { viewBox: `0 0 ${W} ${H}`, class: "plan", role: "img" }), put = (tag, a, ...k) => { const e = s(tag, a, ...k); g.append(e); return e; };
  const x0 = small ? 44 : 118, turn = small ? 88 : 250, far = small ? 232 : 700, top = small ? 126 : 140, gap = small ? 74 : 76, mid = top + gap * 1.5, max = Math.max(1, ...r.lines.map((v) => v?.took || 0));
  g.setAttribute("aria-label", `A map of the line at the end: ${and(FAR.map((w, t) => (r.lines[t] ? `the track to ${w}, opened ${t ? when(r.opened[t]) : "at the start"}, ${count(r.trips[t])} trips` : `no track to ${w}`)))}.`);
  put("rect", { width: W, height: small ? 72 : 84, class: "board" }); put("rect", { x: 7, y: 7, width: W - 14, height: (small ? 72 : 84) - 14, class: "rim" });
  const words = put("text", { x: W / 2, y: (small ? 72 : 84) / 2 + 2, "dominant-baseline": "central", "text-anchor": "middle", class: "sign" });
  const letter = (v) => { const t = (v || "Junction").toUpperCase(); words.textContent = t; words.style.fontSize = `${Math.min(small ? 36 : 52, W * .88 / (t.length * .66))}px`; };
  letter(called);
  for (let t = TRACKS - 1; t >= 0; t--) {
    const v = r.lines[t], y = top + gap * t, x = turn + (far - turn) * (r.R.length[t] / 128), d = `M${x0} ${mid}C${(x0 + turn) / 2} ${mid} ${(x0 + turn) / 2} ${y} ${turn} ${y}H${x}`, w = v ? 5 + 9 * v.took / max : 0;
    if (v) { put("path", { d, class: "rail", "stroke-width": w }); put("path", { d, class: "sleepers", "stroke-width": w - 3 }); } else put("path", { d, class: "unlaid" });
    if (v && r.end[t]) { const a = small ? 3.6 : 5, b = small ? 2.6 : 3.6; put("path", { d: dots(r.end[t], x - 8 * a - (small ? 16 : 30), y - w / 2 - 8 * b, a, b), class: "engine" }); }
    put("circle", { cx: x, cy: y, r: small ? 7 : 9, class: v ? "stop" : "stop none" });
    const tx = x + (small ? 14 : 22), lines = v ? [t ? `Opened ${when(r.opened[t])}` : "Open from the start", `${count(r.trips[t])} trips`] : ["Never opened"];
    put("text", { x: tx, y: y - (small ? 6 : 5), class: v ? "place" : "place none" }).textContent = FAR[t].replace("the ", "The ");
    lines.forEach((w2, i) => { put("text", { x: tx, y: y + (small ? 11 : 15) + i * (small ? 15 : 18), class: "about" }).textContent = w2; });
  }
  const s0 = small ? .95 : 1.5, bx = x0 - 30 * s0;
  put("path", { d: `M${bx} ${mid + 18 * s0}v${-32 * s0}l${30 * s0} ${-15 * s0}l${30 * s0} ${15 * s0}v${32 * s0}z`, class: "house" });
  put("path", { d: `M${bx + 8 * s0} ${mid - 8 * s0}h${11 * s0}v${11 * s0}h${-11 * s0}zM${bx + 41 * s0} ${mid - 8 * s0}h${11 * s0}v${11 * s0}h${-11 * s0}zM${bx + 24 * s0} ${mid - 4 * s0}h${12 * s0}v${22 * s0}h${-12 * s0}z`, class: "panes" });
  put("text", { x: x0, y: mid - 29 * s0 - 9, "text-anchor": "middle", class: "place halo" }).textContent = small ? "Town" : "The town";
  box.replaceChildren(g);
  return letter;
}
function headline(r) {
  if (r.over === CLOSED) return `The bank takes the line in ${yearOf(r.seasons - 1)}`;
  if (r.over === SOLD) return `Sold in ${when(r.seasons - 1)}`;
  return ["Ten years on, and in the red", "Ten years, and getting by", "Ten years, and a sound line", "Ten years, and the pride of the county", "Ten years, and a railway king"][rank(r)];
}
function deck(r) {
  const L = r.R.levels[r.level], head = `The trains took ${dollars(r.total)} in ${r.seasons} season${r.seasons === 1 ? "" : "s"}, from about ${count(Math.round(r.sent / 10) * 10)} wagons.`;
  if (r.over === CLOSED) return `${head} The line closed with ${dollars(r.debt)} owed. The bank's limit is ${dollars(L.credit)}.`;
  return `${head} ${r.over === SOLD ? "It was sold" : "It ended"} with ${dollars(r.cash)} in the till and ${r.debt ? `${dollars(r.debt)} owed` : "nothing owed"}.`;
}

// ---------------------------------------------------------------- the charts: a place for each of the forty seasons, so lines can be held side by side
function frame(box, H, label, { left = 62, top = 24, below = 24 } = {}) {
  const W = Math.max(300, Math.min(900, box.clientWidth || 860)), L = left, R = 4, foot = top + H, slot = (W - L - R) / ALL, x = (n) => L + slot * n, g = s("svg", { viewBox: `0 0 ${W} ${foot + below}`, class: "chart", role: "img", "aria-label": label });
  for (let y = 0; y < 10; y++) { if (y) g.append(s("line", { x1: x(4 * y), x2: x(4 * y), y1: top - 6, y2: foot, class: "year" })); g.append(text(x(4 * y + 2), foot + 17, W < 560 ? `’${FIRST - 1800 + y}` : FIRST + y, { "text-anchor": "middle" })); }
  return { g, W, L, R, T: top, H, foot, slot, x };
}
const grid = (f, max, say = dollars) => [0, max / 2, max].forEach((v) => { const y = f.foot - v / max * f.H; f.g.append(s("line", { x1: f.L, x2: f.W - f.R, y1: y, y2: y, class: v ? "grid" : "base" }), text(f.L - 7, y + 4, say(v), { "text-anchor": "end" })); });
function slump(f, r) {                       // the years that paid less than seven eighths of a good year's prices
  const bad = r.R.levels[r.level].year.map((v, i) => [v, i]).filter(([v]) => v < 14).map(([, i]) => i), a = bad[0], b = bad.at(-1) + 1;
  f.g.prepend(s("rect", { x: f.x(4 * a), y: f.T - 6, width: f.x(4 * b) - f.x(4 * a), height: f.H + 6, class: "slump" }));
}
function ending(f, r, top = f.T - 6) {
  if (r.over === OPEN) return;
  const x = f.x(r.seasons), late = r.seasons > 30;
  f.g.append(s("line", { x1: x, x2: x, y1: top, y2: f.foot, class: "shut" }), text(x + (late ? -5 : 5), f.T + 12, ["Closed", "", "Sold"][r.over], { "text-anchor": late ? "end" : "start", class: "strong halo" }));
}
function hover(box, f, at, lines, step = 1) {      // step: seasons to a column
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
function changes(r, season) {                // what was opened, bought and sold in a season, in words
  const out = [];
  r.lines.forEach((v, t) => {
    if (!v) return;
    const fresh = t && r.opened[t] === season, i = v.had.findIndex((h) => h.since === season), now = v.had[i], was = i > 0 ? v.had[i - 1].kind : season || t ? 0 : TANK;
    if (fresh) { out.push(`opened the track to ${FAR[t]}${now?.kind ? `, with a ${ENGINE[now.kind]} engine` : ""}`); return; }
    if (i < 0 || now.kind === was) return;
    out.push(now.kind ? `put a ${ENGINE[now.kind]} engine on the track to ${FAR[t]}${was ? ` in place of the ${ENGINE[was]}` : ""}` : `sold the engine on the track to ${FAR[t]}`);
  });
  return out;
}
export function roster(r, box) {                    // the engine on each track along the seasons
  const small = (box.clientWidth || 860) < 560, high = 34, f = frame(box, high * TRACKS, "The engine on each track, season by season. The logbook below says the same in words.", { left: small ? 62 : 78, top: 8 }), { g } = f;
  r.lines.forEach((v, t) => {
    const y = f.T + high * t;
    g.append(text(0, y + high / 2 + 5, cap(FAR[t].slice(4)), { class: "strong" }), s("line", { x1: f.x(0), x2: f.x(ALL), y1: y + high / 2, y2: y + high / 2, class: "unlaid" }));
    if (!v) return;
    g.append(s("line", { x1: f.x(r.opened[t]), x2: f.x(r.seasons), y1: y + high / 2, y2: y + high / 2, class: "laid" }));
    v.had.forEach((h, i) => {
      if (!h.kind) return;
      const a = f.x(h.since), b = f.x(v.had[i + 1]?.since ?? r.seasons), word = ["", "Tank", "Goods", "Heavy"][h.kind];
      g.append(s("rect", { x: a, y: y + 5, width: Math.max(2, b - a - 1), height: high - 10, class: `e${h.kind}` }));
      if (b - a > 82) g.append(s("path", { d: dots(h.kind, a + 7, y + 9, 2.9, 2), class: `glyph on${h.kind}` }));
      if (b - a > 52) g.append(text(a + (b - a > 82 ? 37 : 7), y + high / 2 + 5, word, { class: `on on${h.kind}` }));
    });
  });
  ending(f, r, f.T);
  hover(box, f, (n) => r.by[n], (v) => [...changes(r, v.season).map(cap), ...r.lines.map((q, t) => (q && r.opened[t] <= v.season ? `${cap(FAR[t].slice(4))}: ${v.engines[t] ? `${ENGINE[v.engines[t]]} engine`.replace("tank", "Tank") : "no engine"}` : ""))]);
}
const TOPS = [2000, 4000, 6000, 8000, 10000, 12000];
export function takings(r, box) {
  const max = TOPS.find((t) => t >= Math.max(...r.by.map((v) => Math.max(v.took, v.costs || 0)))), f = frame(box, 200, "Takings season by season, with the bills as a line. The table below has the numbers.", { top: 46, left: (box.clientWidth || 860) < 560 ? 62 : 78 }), y = (v) => f.foot - v / max * f.H, bar = Math.min(17, f.slot - 2);
  slump(f, r); grid(f, max);
  for (const v of r.by) { const h = f.foot - y(v.took); if (h) f.g.append(s("rect", { x: f.x(v.season + .5) - bar / 2, y: f.foot - h, width: bar, height: h, class: `bar${v.part ? " part" : ""}` })); }
  const bills = r.by.filter((v) => v.costs);
  if (bills.length) f.g.append(s("path", { class: "bills", d: bills.map((v, i) => `${i ? "L" : "M"}${f.x(v.season)} ${y(v.costs)}H${f.x(v.season + 1)}`).join("") }));
  let last = -99;
  turns(r).forEach((t, i) => { const x = Math.max(f.x(t.season + .5), last + 21); last = x; f.g.append(s("line", { x1: f.x(t.season + .5), x2: f.x(t.season + .5), y1: 26, y2: f.foot, class: "mark" }), s("circle", { cx: x, cy: 14, r: 10, class: "pin" }), text(x, 19, i + 1, { "text-anchor": "middle", class: "pinned" })); });
  if (r.over !== OPEN) f.g.append(s("line", { x1: f.x(r.seasons), x2: f.x(r.seasons), y1: 40, y2: f.foot, class: "shut" }));
  hover(box, f, (n) => r.by[n], (v) => [v.part ? "The season it was sold in" : "", `Took about ${dollars(v.took)}`, v.costs ? `Bills about ${dollars(v.costs)}` : "", ...changes(r, v.season).map(cap)]);
}
function books(r, box) {
  const L = r.R.levels[r.level], pts = [{ season: -1, cash: L.cash, debt: r.R.debt }, ...r.books, { season: r.seasons - 1, cash: r.cash, debt: r.debt }], max = [12000, 16000, 20000, 30000, 40000, 60000].find((t) => t >= Math.max(L.credit, ...pts.map((p) => Math.max(p.cash, p.debt)))) || 100000;
  const f = frame(box, 150, "Cash in the till and money owed, year by year. The table below has the numbers."), y = (v) => f.foot - v / max * f.H;
  slump(f, r); grid(f, max);
  f.g.append(s("line", { x1: f.L, x2: f.W - f.R, y1: y(L.credit), y2: y(L.credit), class: "limit" }), text(f.L + 6, y(L.credit) - 6, `The bank's limit: ${dollars(L.credit)}`, { class: "halo" }));
  for (const k of ["debt", "cash"]) f.g.append(s("path", { class: `line ${k}`, d: pts.map((p, i) => `${i ? "L" : "M"}${f.x(p.season + 1)} ${y(p[k])}`).join("") }), ...pts.map((p) => s("circle", { cx: f.x(p.season + 1), cy: y(p[k]), r: 4, class: `dot ${k}` })));
  box.replaceChildren(f.g);
}
function trouble(r, box) {                   // breakdowns and washouts mended, and how much of their time the engines stood at the platforms
  const small = (box.clientWidth || 860) < 560, high = 30, share = r.years.some((y) => y.share !== null), f = frame(box, high * 2 + (share ? 84 : 0), "Breakdowns and washouts mended each year, and how much of the year the engines stood at the platforms.", { left: small ? 84 : 104, top: 8 }), { g } = f;
  [["broke", "Breakdowns"], ["washed", "Washouts"]].forEach(([k, word], row) => {
    const y = f.T + high * row + high / 2;
    g.append(text(0, y + 5, word, { class: "strong" }));
    if (!(row ? r.cleared : r.mended)) g.append(text(f.L + 6, y + 5, "None"));
    r.years.forEach((v, i) => { const mid = f.x(4 * i + 2), n = v[k], gap = Math.min(15, f.slot * 1.15); for (let j = 0; j < n; j++) g.append(s("circle", { cx: mid + (j - (n - 1) / 2) * gap, cy: y, r: small ? 4 : 5.5, class: `m-${k}` })); });
  });
  if (share) {
    const y0 = f.foot, h = 60, tall = (v) => v / .4 * h;
    g.append(text(0, y0 - 24, "Time spent", { class: "strong" }), text(0, y0 - 7, small ? "standing, %" : "standing", { class: "strong" }), s("line", { x1: f.L, x2: f.W - f.R, y1: y0, y2: y0, class: "base" }));
    r.years.forEach((v, i) => { const mid = f.x(4 * i + 2), w = Math.min(54, f.slot * 4 - 8), a = Math.max(1, Math.min(h, tall(v.share))); g.append(s("rect", { x: mid - w / 2, y: y0 - a, width: w, height: a, class: "idle" }), text(mid, y0 - a - 5, `${Math.round(v.share * 100)}${small ? "" : "%"}`, { "text-anchor": "middle" })); });
  }
  ending(f, r, f.T);
  hover(box, f, (n) => r.years[n], (v) => [cap(many(v.broke, "breakdown")) + (v.broke === 3 ? " or more" : ""), cap(many(v.washed, "washout")) + (v.washed === 3 ? " or more" : ""), v.share === null ? "" : `The engines stood ${Math.round(v.share * 100)}% of the time`], 4);
}
const drawn = (root, r) => { for (const [cls, fn] of [["roster", roster], ["takings", takings], ["books", books], ["trouble", trouble]]) fn(r, root.querySelector(`.${cls}`)); };

// ---------------------------------------------------------------- where it turned
const four = (r, a) => (a >= 0 && a + 4 <= r.by.filter((v) => !v.part).length ? sum(r.by.slice(a, a + 4), (v) => v.took) : null);
export function turns(r) {
  const out = [], put = (season, weight, words) => out.push({ season, weight, words }), L = r.R.levels[r.level], last = r.seasons - 1;
  const jump = (at) => { const was = four(r, at - 4), then = four(r, at + 1); return was === null || then === null ? "" : ` The four seasons before it took about ${about(was)}, and the four after it about ${about(then)}.`; };
  r.opened.forEach((at, t) => { if (!t || at === null) return; if (t < 3 && at < 4) put(at, 6, `The track to ${FAR[t]} was opened, in the first year.`); else put(at, t === 3 ? 9 : 7, `The track to ${FAR[t]} was opened${t === 3 ? ", and all four were running" : ""}.${jump(at)}`); });
  const heavy = r.lines.flatMap((v, t) => (v ? v.had.filter((h) => h.kind === HEAVY).map((h) => ({ t, at: h.since })) : [])).sort((a, b) => a.at - b.at)[0];
  if (heavy) put(heavy.at, 7, `The first Heavy engine went on the track to ${FAR[heavy.t]}.${jump(heavy.at)}`);
  const good = four(r, 8), poor = four(r, 16);
  if (good && poor && poor < good * 1.02) put(12, 8, `Prices began to fall. The trains took about ${about(good)} in 1892 and about ${about(poor)} in 1894.`);
  const pts = [...r.books, { season: last, debt: r.debt }], deep = most([{ season: -1, debt: r.R.debt }, ...pts], (p) => p.debt), clear = pts.find((p) => p.season > deep.season && p.debt < 200);
  if (deep.debt >= 5000 && deep.season < last) put(deep.season, 5, `The loan was at its largest at a year's end, about ${about(deep.debt)} of the ${dollars(L.credit)} the bank allows.`);
  if (clear && clear.season < last) put(clear.season, 6, "The year ended with the loan paid off.");
  const bad = most(r.years.map((v, i) => ({ n: v.broke, i })), (v) => v.n);
  if (r.mended >= 6) put(most(r.by.filter((v) => Math.floor(v.season / 4) === bad.i), (v) => -v.took).season, 7, `${bad.n === 3 ? "Three or more engines" : cap(many(bad.n, "engine"))} broke down out on the line this year. There were ${num(r.mended)} breakdowns to mend in all.`);
  const best = most(r.by, (v) => v.took);
  put(best.season, 5, `The best season: about ${dollars(best.took)} taken.`);
  if (r.over === CLOSED) put(last, 10, `The loan went over ${dollars(L.credit)}, and the bank took the line.`);
  if (r.over === SOLD) put(last, 10, `The line was sold, worth ${dollars(r.worth)}.`);
  return out.sort((a, b) => b.weight - a.weight).slice(0, 6).sort((a, b) => a.season - b.season || (a.weight === 10) - (b.weight === 10) || b.weight - a.weight);
}

// ---------------------------------------------------------------- what was sold where
function traffic(r) {
  const box = el("section", "", "sheet traffic"), { R } = r, t = el("table", "", "sold"), h = t.createTHead().insertRow(), b = t.createTBody(), max = Math.max(1, ...r.sold.flat()), cell = (tag, words, cls) => { const c = el(tag, words, cls); return c; };
  box.append(el("h2", "What was sold where"), el("p", "Each row is a good, and each column the place it was sold. The darker the square, the more it brought in. A dash marks the place a good comes from."));
  for (const w of ["", ...R.places]) { const c = cell("th", w); c.scope = "col"; h.append(c); }
  const all = cell("th", "In all", "all"); all.scope = "col"; h.append(all);
  R.goods.forEach((g, i) => {
    const row = b.insertRow(), head = cell("th", g); head.scope = "row"; row.append(head);
    R.places.forEach((_, p) => { const v = r.sold[p][i], none = !R.base[p][i], c = cell("td", none ? "–" : dollars(v), none ? "own" : v ? "" : "zero"); if (v) { const q = v / max; c.style.setProperty("--q", `${Math.round(8 + 92 * q)}%`); if (q > .72) c.className = "deep"; } row.append(c); });
    row.append(cell("td", about(sum(R.places, (_, p) => r.sold[p][i])), "all"));
  });
  const foot = t.createTFoot(), sums = foot.insertRow(), lost = foot.insertRow();
  sums.append(cell("th", "In all"), ...R.places.map((_, p) => cell("td", about(sum(r.sold[p])))), cell("td", dollars(r.total), "all"));
  lost.append(cell("th", "Lost to the glut"), ...r.glut.map((v) => cell("td", dollars(v))), cell("td", about(r.glutted), "all"));
  const scroll = el("div", "", "scroll"); scroll.append(t);
  box.append(scroll, el("p", `A place pays a sixteenth less for each wagon it has just bought, and comes back by a sixteenth a week. Without that, the same wagons would have brought about ${about(r.glutted)} more.`, "small"));
  const list = el("ul", "", "purse each"), rows = R.goods.map((g, i) => ({ g, n: r.wagons[i], v: sum(R.places, (_, p) => r.sold[p][i]) })).filter((v) => v.n).map((v) => ({ ...v, each: v.v / v.n })).sort((x, y) => y.each - x.each), top = Math.max(1, ...rows.map((v) => v.each));
  for (const v of rows) { const li = el("li"), g = el("span", "", "gauge"), i = el("i"); i.style.width = `${v.each / top * 100}%`; g.append(i); g.setAttribute("aria-hidden", "true"); li.append(el("span", `${v.g}, ${count(v.n)} wagon${v.n === 1 ? "" : "s"}`), el("b", `${about(v.each, 1)} each`), g); list.append(li); }
  box.append(el("h3", "What a wagon brought in"), list);
  return box;
}

// ---------------------------------------------------------------- the four tracks: what each earned, and what its engine did with its time
function tracks(r) {
  const box = el("section", "", "sheet paid"), list = el("ol"), rows = r.lines.filter(Boolean), top = Math.max(1000, ...rows.map((v) => Math.max(v.took, v.run + v.spent))), head = el("div", "", "row head");
  box.append(el("h2", "What each track earned"), el("p", "A wagon that came in on one track and went out on another was pulled by two trains, so half its price is put to each."));
  head.append(...["", "", "Brought in", "To run", "Engines", "Left"].map((w) => el("span", w)));
  for (const v of rows) {
    const li = el("li", "", "row"), who = el("span", "", "name"), bars = el("span", "", "bars"), cell = (label, words, cls = "") => { const c = el("span", words, `n ${cls}`); c.dataset.label = label; return c; };
    who.append(el("b", cap(FAR[v.t])), el("small", v.t ? `Opened ${when(r.opened[v.t])}` : "Open from the start"));
    for (const [cls, ...ns] of [["took", v.took], ["cost", v.run, v.spent]]) { const line = el("span"); ns.forEach((n, k) => { const i = el("i", "", k ? "price" : cls); i.style.width = `${Math.max(0, n) / top * 100}%`; line.append(i); }); bars.append(line); }
    bars.setAttribute("aria-hidden", "true");
    li.append(who, bars, cell("Brought in", about(v.took)), cell("To run", about(v.run)), cell("Engines", about(v.spent, 10)), cell("Left", about(v.made), v.made < 0 ? "made loss" : "made"));
    list.append(li);
  }
  const laid = r.tracks ? ` Opening ${tracksOpen(r) > 2 ? "the tracks" : "the track"} cost ${dollars(r.tracks)}. It is not in the sums, because a track counts at the end for all it cost.` : "";
  box.append(head, list, el("p", `To run: the driver's wages, the upkeep of the track, and the coal the engine burned, which is near. Engines: what they cost, less what they were sold for, with half the price of the last one back at the end.${laid}`, "small"));
  const time = el("ul", "", "time");
  for (const v of rows) {
    const li = el("li"), bar = el("span", "", "split"), stood = r.stood[v.t], stuck = r.stuck[v.t];
    for (const [cls, n] of [["ran", v.ran], ["idle", stood], ["stuck", stuck]]) { if (!n) continue; const i = el("i", "", cls); i.style.width = `${n / Math.max(1, v.weeks) * 100}%`; bar.append(i); }
    bar.setAttribute("aria-hidden", "true");
    li.append(el("b", cap(FAR[v.t])), el("span", `${cap(many(r.trips[v.t], "trip"))}. It stood ${many(stood, "week")} at the platform${stuck ? `, and ${many(stuck, "week")} out on the line behind a washout or broken down` : ""}.`), bar);
    time.append(li);
  }
  box.append(el("h3", "What the engines did with their time"), keys(["ran", "Out, and at the far station"], ["idle", "Standing at the platform"], ...(sum(r.stuck) ? [["stuck", "Broken down, or behind a washout"]] : [])), time);
  return box;
}

// ---------------------------------------------------------------- the money
function money(r) {
  const box = el("div", "", "flow"), { R } = r, L = R.levels[r.level], ins = R.goods.map((g, i) => [g, sum(R.places, (_, p) => r.sold[p][i])]).filter(([, v]) => v).sort((x, y) => y[1] - x[1]);
  const outs = [["Drivers' wages", r.wages], ["Dues to the county", r.dues], ["Upkeep of the tracks", r.upkeep], ["Coal for the engines", r.coal], ["Services", r.service], ["Breakdowns and washouts", r.mend + r.wash], ["Interest", r.interest], ["Opening tracks", r.tracks], ["Engines, less those sold", r.engines - r.back]].filter(([, v]) => v > 0).sort((x, y) => y[1] - x[1]), top = Math.max(...[...ins, ...outs].map(([, v]) => v));
  for (const [cls, head, rows, total] of [["in", "Where it came from", ins, r.total], ["out", "Where it went", outs, sum(outs, ([, v]) => v)]]) {
    const d = el("div"), ul = el("ul", "", `purse ${cls}`);
    for (const [w, v] of rows) { const li = el("li"), g = el("span", "", "gauge"), i = el("i"); i.style.width = `${v / top * 100}%`; g.append(i); g.setAttribute("aria-hidden", "true"); li.append(el("span", w), el("b", cls === "in" ? about(v) : dollars(v)), g); ul.append(li); }
    const t = el("li", "", "all"); t.append(el("span", "In all"), el("b", dollars(total))); ul.append(t);
    d.append(el("h3", head), ul); box.append(d);
  }
  return [box, el("p", `The line began with ${dollars(L.cash)} in the till and ${dollars(R.debt)} owed.`, "small")];
}

// ---------------------------------------------------------------- the logbook: a line or two for each year
function logbook(r) {
  const box = el("section", "", "sheet log"), list = el("dl"), at = new Map([...r.books, { season: r.seasons - 1, cash: r.cash, debt: r.debt }].map((b) => [Math.floor(b.season / 4), b]));
  box.append(el("h2", "The logbook"));
  r.years.forEach((y, i) => {
    const mine = r.by.filter((v) => Math.floor(v.season / 4) === i), out = [], b = at.get(i), more = (n) => (n === 3 ? "three or more" : num(n));
    for (const v of mine) { const t = changes(r, v.season); if (t.length) out.push(`${cap(SEASONS[v.season % 4])}: ${and(t)}.`); }
    if (y.broke || y.washed) out.push(`${cap(and([y.broke ? `${more(y.broke)} breakdown${y.broke === 1 ? "" : "s"}` : "", y.washed ? `${more(y.washed)} washout${y.washed === 1 ? "" : "s"} mended` : ""].filter(Boolean)))}.`);
    if (!out.length) out.push("Nothing bought, and nothing broken.");
    const tail = [`took about ${about(y.took)}`]; if (b) tail.push(`${dollars(b.cash)} in the till`, b.debt ? `${dollars(b.debt)} owed` : "nothing owed");
    const dd = el("dd", out.join(" ") + " "); dd.append(el("small", cap(tail.join(", ")) + "."));
    list.append(el("dt", FIRST + i), dd);
  });
  box.append(list);
  return box;
}

// ---------------------------------------------------------------- what went well, and what to look at again. The advice is what tests of the rules showed, with programs playing: see JOURNAL.md
export function notes(r) {
  const good = [], look = [], { R } = r, L = R.levels[r.level], open = tracksOpen(r), weeks = sum(r.lines, (v) => v?.weeks || 0), stood = sum(r.stood), stuck = sum(r.stuck), town = sum(r.sold[TOWN]), away = r.total - town, port = r.sold[4][COAL], coal = R.places.map((_, p) => r.sold[p][COAL]), mail = sum(r.sold, (row) => row[MAIL]);
  const first = (t) => r.lines[t]?.had.find((h) => h.kind === HEAVY)?.since, heavies = r.lines.map((v, t) => [v && v.had.some((h) => h.kind === HEAVY), t]).filter(([v]) => v).map(([, t]) => t), long = heavies.filter((t) => t > 1), short = heavies.filter((t) => t < 2);
  if (rank(r) === 4) good.push(`Ten years, and worth over ${dollars(R.worth.at(-1))}. There is no higher rank.`);
  if (r.opened[3] !== null && r.opened[3] < 12) good.push(`All four tracks were open by ${when(r.opened[3])}, before prices fell.`);
  if (port > 15000 && port === Math.max(...r.sold.flat())) good.push(`Coal to the port brought in ${dollars(port)}, more than anything else on the line.`);
  if (!r.broke && r.serviced && r.seasons >= 8) good.push(`No engine ever broke down out on the line. ${cap(num(r.serviced))} services at ${dollars(R.service)} each saw to that.`);
  if (long.some((t) => first(t) < 22)) good.push(`A Heavy engine was on the track to ${FAR[most(long, (t) => -first(t))]} by ${when(Math.min(...long.map(first)))}. ${r.level < 2 ? "Six wagons a trip are worth having even when prices are poor." : "It pulls six wagons for one driver's wage."}`);
  if (weeks > 300 && stood < weeks * .13 && open > 2) good.push(`The engines stood at the platforms for only ${percent(stood, weeks)}% of their time.`);
  if (!r.debt) good.push("The whole loan was paid back.");
  if (!r.short) good.push("The till paid every season's bill in full.");
  if (!good.length) good.push(`The line ran for ${many(r.seasons, "season")}.`);

  const early = r.books[0], deep = Math.max(...r.books.map((b) => b.debt), r.debt), mates = r.books.length > 2 && r.books.every((b, i, all) => !i || b.debt >= all[i - 1].debt - 200);
  if (r.over === CLOSED) look.push(`It closed ${dollars(r.debt - L.credit)} over the bank's limit.${mates || r.seasons > 8 ? " Pay the loan down whenever there is money to spare. A line that never does is caught when prices fall, for what the till cannot pay goes on the loan." : " What the till cannot pay goes on the loan, so a loan near the limit has no room for one bad season."}`);
  if (early && early.debt >= L.credit * .84 && r.over !== CLOSED || r.over === CLOSED && r.seasons <= 8) look.push(`${early ? `After one year the loan stood at about ${about(early.debt)}` : "The loan reached the limit in the first year"}. The bank allows ${dollars(L.credit)}. Owing about $8,000 is enough to open every track, and the rest is for a bad season.`);
  if (r.over === SOLD) look.push(`A line that is sold is ranked ${R.ranks.at(-2).toLowerCase()} at best.${r.seasons <= 28 ? " It is usually worth far more in 1899, even through the poor years: the trains go on earning, and prices come back." : ""}`);
  if (r.seasons >= 12 && open < TRACKS) look.push(`${cap(num(TRACKS - open))} of the four tracks ${TRACKS - open === 1 ? "was" : "were"} never opened. Two tracks are worth little more than one, and four are worth about three times as much, for the goods of one track sell best at the end of another. A track also counts at the end for all it cost.`);
  else if (r.opened[3] > 12) look.push(`The track to the port was not opened until ${when(r.opened[3])}. Have all four running by the end of 1892, while prices are good.`);
  if (open > 1 && town > r.total * .42 && r.seasons >= 8) look.push(`${percent(town, r.total)}% of the money was taken in the town, which pays least for everything. Mark the goods KEEP, and send them out to the other stations.`);
  if (open > 2 && away && (mail - r.sold[TOWN][MAIL]) > away * .5) look.push(`${mail >= away ? "The trains took nothing out but mail." : `Mail was ${percent(mail, away)}% of what the trains sold at the far stations.`} There is not enough mail to fill three or four trains, so give each track something different to carry.`);
  if (r.opened[3] !== null && r.seasons - r.opened[3] >= 8 && sum(coal) > 6000 && port < sum(coal) * .6) look.push(`${port ? `Only ${percent(port, sum(coal))}% of the coal money came from the port, and it` : "No coal went to the port, and the port"} pays the most. Keep the coal for the port train and send the others out with something else.`);
  const small = sum(r.by, (v) => v.engines.filter((k) => k === TANK).length), engines = sum(r.by, (v) => v.engines.filter(Boolean).length);
  if (small > engines * .15 && small > 8) look.push(`Tank engines pulled the trains for ${percent(small, engines)}% of the time. A tank pulls two wagons and a Goods four, for the same driver's wage. Buy a Goods for each new track, and change the first tank for one as soon as you can.`);
  if (r.mended >= 5) look.push(`${cap(num(r.mended))} breakdowns had to be mended out on the line${stuck > 10 ? `, and engines stood there ${num(stuck)} weeks` : ""}. Service an engine when its condition is between 50 and 60. It takes a quarter of a week and ${dollars(R.service)}.`);
  else if (r.serviced > 20 && sum(r.trips) / r.serviced < 4.5) look.push(`An engine was serviced after every ${num(Math.round(sum(r.trips) / r.serviced))} trips or so. The train stands while it is done. Once its condition is down to 60 is soon enough.`);
  if (stuck > weeks * .025 && r.mended < 5) look.push(`The engines stood ${num(stuck)} weeks behind washouts. A train cannot pass one, so walk out to it as soon as you see it, if it is the nearest job.`);
  if (weeks > 150 && stood > weeks * .15) look.push(`The engines stood at the platforms for ${percent(stood, weeks)}% of their time, ${num(stood)} weeks in all. Go to the nearest job each time, and keep moving. An engine at the platform has its driver to pay and earns nothing.`);
  if (short.length) look.push(`A Heavy engine was put on the track to ${and(short.map((t) => FAR[t]))}. It pays on the tracks to the port and the forest. On the other two there is not enough to fill it.`);
  if (r.seasons === ALL && open === TRACKS && !long.length) look.push(`No Heavy engine was bought for the port or the forest. It comes out in 1894, and there it ${r.level < 2 ? "pays from the day it does, though prices are poor" : "is worth having by 1896"}.`);
  else if (r.seasons === ALL && long.length && Math.min(...long.map(first)) > 23) look.push(`The first Heavy engine for a long track came in ${when(Math.min(...long.map(first)))}. It is for sale from 1894, and ${r.level < 2 ? "pays from then, though prices are poor" : "is worth having by 1896"}.`);
  const owing = r.books.filter((b) => b.debt >= 1500 && b.cash >= b.debt + 1500);
  if (owing.length > 1) look.push("For years there was enough in the till to pay the whole loan off. The interest was money for nothing.");
  if (r.seasons === ALL && look.length < 2 && r.over === OPEN && open === TRACKS && r.sold[3][MAIL] < 4000) look.push("Two more things to try. In summer, when mail pays most, send it to the farm and the forest both. And keep the autumn's grain in the yard for the winter and the spring.");
  if (!look.length) look.push(r.level < 2 ? "Little to put right. Try the next level up." : "Little to put right.");
  return { good: good.slice(0, 6), look: look.slice(0, 6) };
}

// ---------------------------------------------------------------- the whole report
let letters = null;
function draw(root, r, o) {
  const front = el("section", "", "cover"), input = document.createElement("input"), called = el("p", "", "named"), map = el("div", "", "map");
  Object.assign(input, { value: o.name, maxLength: o.most, placeholder: "Name your line", autocomplete: "off", spellcheck: false });
  input.setAttribute("aria-label", "The line's name");
  input.oninput = () => { if (letters) letters(input.value.trim()); root.dataset.called = input.value.trim(); o.rename(input.value); };
  root.dataset.called = o.name || "";
  called.append(input);
  const nums = el("dl", "", "nums"), won = badges(r), words = el("div", "", "words");
  for (const [k, v] of [["Rank", rankName(r)], ["Worth", dollars(r.worth)], ["Trips", count(sum(r.trips))], ["Tracks open", `${tracksOpen(r)} of ${TRACKS}`]]) { const d = el("div"); d.append(el("dt", k), el("dd", v)); nums.append(d); }
  words.append(called, el("h1", headline(r)), el("p", deck(r), "deck"), nums);
  if (won.length) { const b = el("ul", "", "badges"); b.append(...won.map((w) => el("li", w))); words.append(b); }
  front.append(map, words);

  const firstly = el("section", "", "sheet"), marks = el("ol", "", "turns");
  marks.append(...turns(r).map((t) => { const li = el("li"); li.append(el("b", cap(when(t.season)) + ". "), t.words); return li; }));
  const kinds = [...new Set(r.by.flatMap((v) => v.engines))].filter(Boolean).sort();
  firstly.append(el("h2", "Season by season"), el("p", "The engine on each track, and under it what came in against the bills: the dues, the drivers' wages, the upkeep and the interest."), keys(...kinds.map((k) => [`e${k}`, `${cap(ENGINE[k])} engine, ${r.R.engines[k - 1][WAGONS]} wagons`])), el("div", "", "roster"),
    el("h3", "Takings and bills"), keys(["took", "Takings"], ["bills", "Bills"], ["slump", "The poor years"]), el("div", "", "takings"), el("h3", "Where it turned"), marks);

  const out = el("section", "", "sheet out"), tally = [r.mended ? `${num(r.mended)} breakdown${r.mended === 1 ? "" : "s"}` : "", r.cleared ? `${num(r.cleared)} washout${r.cleared === 1 ? "" : "s"}` : ""].filter(Boolean);
  out.append(el("h2", "Out on the line"), el("p", `${tally.length ? `${cap(and(tally))} ${r.mended + r.cleared === 1 ? "was" : "were"} mended out on the line` : "Nothing had to be mended out on the line"}, and ${r.serviced ? `the engines were serviced ${r.serviced === 1 ? "once" : `${num(r.serviced)} times`}` : "no engine was ever serviced"}.`));
  if (tally.length) out.append(keys(...(r.mended ? [["m-broke", "A breakdown"]] : []), ...(r.cleared ? [["m-washed", "A washout"]] : [])));
  out.append(el("div", "", "trouble"));
  if (r.years.some((y) => y.broke === 3 || y.washed === 3)) out.append(el("p", "Three marks in a year stand for three or more.", "small"));

  const purse = el("section", "", "sheet"), more = el("details"), scroll = el("div", "", "scroll"), at = new Map([...r.books, { season: r.seasons - 1, cash: r.cash, debt: r.debt }].map((b) => [b.season, b]));
  purse.append(el("h2", "The money"), ...money(r), el("h3", "The till and the loan"), keys(["cash", "Cash in the till"], ["debt", "Money owed"], ["slump", "The poor years"]), el("div", "", "books"));
  scroll.append(table(["Season", "Took", "Bills", "Cash", "Owed", ...FAR.map((w) => cap(w.slice(4)))], r.by.map((v) => [cap(when(v.season)), dollars(v.took), v.costs ? dollars(v.costs) : "", at.has(v.season) ? dollars(at.get(v.season).cash) : "", at.has(v.season) ? dollars(at.get(v.season).debt) : "", ...v.engines.map((k, t) => (k ? cap(ENGINE[k]) : r.opened[t] !== null && r.opened[t] <= v.season ? "None" : ""))]), "numbers"));
  more.append(el("summary", "The numbers as a table"), el("p", "Takings are to the nearest $100, and to the nearest $250 above $3,200. Bills are worked out from the engines, the tracks and the loan, and are near. Cash is to the nearest $200, and to the nearest $1,800 above $6,400. Debt is to the nearest $400. That is so they fit in the code on the television. The last line of cash and debt is exact, and so are all the costs above.", "small"), scroll);
  if (r.left) more.append(el("p", `So much happened on this line that the till and the loan are given every second year${r.left === 2 ? ", and the engines as they were at each year's end" : ""}.`, "small"));
  purse.append(more);

  const end = el("section", "", "sheet look"), { good, look } = notes(r), list = (items) => { const u = el("ul"); u.append(...items.map((t) => el("li", t))); return u; };
  end.append(el("h2", "What went well"), list(good), el("h2", "Worth another look"), list(look));

  root.replaceChildren(front, firstly, traffic(r), tracks(r), out, purse, end, logbook(r));
  resize(root, r);
  const again = el("p", "", "again"), a = el("a", "Play Junction");
  a.href = "https://keepers.retroverse.studio/junction/";
  again.append(a);
  root.append(again);
}
function resize(root, r) { letters = plan(r, root.querySelector(".map"), root.dataset.called); drawn(root, r); }

export default {
  id: "junction", name: "Junction", yours: "Your lines",
  parse, key, title: name, draw, resize,
  line: (r) => `${LEVELS[r.level]} level. ${ended(r)}, worth ${dollars(r.worth)}`,
  sorts: [{ key: "worth", label: "Worth most", get: (r) => -r.worth }, { key: "seasons", label: "Ran longest", get: (r) => -r.seasons }, { key: "took", label: "Took most", get: (r) => -r.total }],
  filters: [{ key: "level", label: "Level", get: (r) => LEVELS[r.level] }, { key: "over", label: "Ending", get: (r) => ["Closed", "Still running", "Sold"][r.over] }],
  bests(all) {
    const rich = most(all, (v) => v.report.worth), took = most(all, (v) => v.report.total), busy = most(all, (v) => sum(v.report.trips));
    return [["Worth most", dollars(rich.report.worth), rich.name], ["Took most", dollars(took.report.total), took.name], ["Most trips", count(sum(busy.report.trips)), busy.name]];
  },
};
