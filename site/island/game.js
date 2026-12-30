// Island's report: an engraved chart of the settlement, coloured by hand, as a trading company of the 1720s might have had one made, and behind it the governor's ten years.
import { parse, key, rank, rankName, badges, handAt, standing, isShore, isMaker, RECALLED, SERVED, RESIGNED, HOME, ROWS, COLS, SQUARES, KINDS, WEEKS, FARM, BOAT, HOUSES, WORKSHOP, WALL, CLINIC, COST, MUCH, WAGE, UPKEEP } from "./link.js";
import ART from "./buildings.js";
import { el, s, text, table, count, and } from "../draw.js";

const SEASONS = ["spring", "summer", "autumn", "winter"], LEVELS = ["Easy", "Normal", "Hard"], ALL = 40, FIRST = 1720, LEAN = 24, LEAN_END = 36, RATES = ["none", "low", "fair", "high"], KIND = ["farm", "boat", "block of houses", "workshop", "sea wall", "clinic"], KIND_S = ["farms", "boats", "blocks of houses", "workshops", "sea walls", "clinics"], SHORT = ["Farm", "Boat", "Houses", "Workshop", "Sea wall", "Clinic"], RUBBLE = 6;
const yearOf = (n) => FIRST + Math.floor(n / 4), when = (n) => `${SEASONS[n % 4]} ${yearOf(n)}`, cap = (w) => w[0].toUpperCase() + w.slice(1);
const dollars = (n) => (n < 0 ? "-$" : "$") + count(Math.abs(n)), about = (n, to = 100) => dollars(Math.round(n / to) * to || 0);
const num = (n) => ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty"][n] ?? count(n), many = (n, one, more = one + "s") => `${num(n)} ${n === 1 ? one : more}`, times = (n) => (n === 1 ? "once" : n === 2 ? "twice" : `${num(n)} times`);
const sum = (list, get = (v) => v) => list.reduce((t, v, i) => t + get(v, i), 0), most = (list, get) => list.reduce((a, b) => (get(b) > get(a) ? b : a)), percent = (a, b) => Math.round(100 * a / Math.max(1, b)), span = (n, f) => Array.from({ length: n }, (_, i) => f(i));
const ended = (r) => ["Recalled", "Served to the end of 1729", "Resigned", "Sent home"][r.over] + (r.over === SERVED ? "" : ` in ${when(r.seasons - 1)}`);
const name = (r) => [`The governor recalled in ${yearOf(r.seasons - 1)}`, `An island of ${r.people} people`, `The governor who resigned in ${yearOf(r.seasons - 1)}`, `The governor sent home in ${yearOf(r.seasons - 1)}`][r.over];
const at = (sq) => `row ${Math.floor(sq / COLS) + 1}, square ${sq % COLS + 1}`;
const dots = (kind, x, foot, w, h) => ART[kind].flatMap((row, j) => [...row].map((c, i) => (c === "X" ? `M${(x + i * w).toFixed(1)} ${(foot - (ART[kind].length - j) * h).toFixed(1)}h${w}v${h}h${-w}z` : ""))).join("");
const keys = (...list) => { const p = el("p", "", "key"); p.append(...list.map(([cls, words]) => { const k = el("span", words); k.prepend(el("i", "", cls)); return k; })); return p; };
const named = (list) => { const n = Array(KINDS).fill(0); list.forEach((b) => n[b.kind]++); return and(n.map((v, k) => (v ? (v === 1 ? `a ${KIND[k]}` : `${num(v)} ${KIND_S[k]}`) : "")).filter(Boolean)); };

// ---------------------------------------------------------------- the chart: the island with its thirty squares, engraved, with the washes laid on by hand
const wob = (n) => Math.sin(n * 12.9898) * 43758.5453 % 1;                  // always the same coast
function coast(x, y, w, h, by) {             // a shore round the squares, never quite straight
  const pts = [], step = 34, side = (n, f) => { for (let i = 0; i < n; i++) pts.push(f(i / n)); }, nx = Math.max(4, Math.round(w / step)), ny = Math.max(4, Math.round(h / step));
  side(nx, (t) => [x + w * t, y]); side(ny, (t) => [x + w, y + h * t]); side(nx, (t) => [x + w * (1 - t), y + h]); side(ny, (t) => [x, y + h * (1 - t)]);
  const out = (i) => by * (.2 + .5 * Math.abs(wob(i + 1)) + .75 * Math.max(0, Math.sin(i * .83 + 1))), p = pts.map(([a, b], i) => [a + (a < x + w / 2 ? -1.35 : 1) * out(i), b + (b < y + h / 2 ? -1 : 1) * out(i + 5)]), n = p.length, mid = (i) => [(p[i % n][0] + p[(i + 1) % n][0]) / 2, (p[i % n][1] + p[(i + 1) % n][1]) / 2], f = (v) => v.map((c) => c.toFixed(1)).join(" ");
  return `M${f(mid(n - 1))}` + p.map((v, i) => `Q${f(v)} ${f(mid(i))}`).join("") + "z";
}
function rose(cx, cy, r) {                   // a compass rose of sixteen points
  const g = s("g", { class: "rose" }), pt = (a, d) => `${(cx + d * Math.sin(a)).toFixed(1)} ${(cy - d * Math.cos(a)).toFixed(1)}`, turn = Math.PI * 2;
  g.append(s("circle", { cx, cy, r: r * .62 }), s("circle", { cx, cy, r: r * .56 }));
  for (const [from, len, wide] of [[1 / 16, .56, .13], [1 / 8, .72, .17], [0, 1, .2]]) for (let i = 0; i < (from === 1 / 16 ? 8 : 4); i++) { const a = turn * (from + i / (from === 1 / 16 ? 8 : 4)), b = turn / 16; g.append(s("path", { d: `M${cx} ${cy}L${pt(a - b, r * wide)}L${pt(a, r * len)}z`, class: "dark" }), s("path", { d: `M${cx} ${cy}L${pt(a + b, r * wide)}L${pt(a, r * len)}z`, class: "light" })); }
  g.append(text(cx, cy - r - (r < 40 ? 2 : 5), "N", { "text-anchor": "middle", class: "north" }));
  return g;
}
function ship(x, y, k) { return s("path", { class: "ship", transform: `translate(${x} ${y}) scale(${k})`, d: "M-15 6C-9 12 10 12 16 5L12 5L12 2L7 3L-9 4L-14 1zM-7 3V-15M3 3V-19M10 2V-10M-12 -1C-6 -4 -5 -9 -7 -13L-1 -12C1 -8 0 -4 -3 -1zM-2 -4C2 -7 2 -13 0 -17L8 -16C10 -11 9 -7 6 -3zM10 -9L15 1L10 1" }); }
export function chart(r, box, called) {
  const wide = box.clientWidth || 900, small = wide < 620, W = small ? Math.max(320, wide) : 928, edge = small ? 9 : 14, room = small ? 28 : 46, cell = small ? (W - 2 * (edge + room)) / COLS : 88, tall = small ? cell * 1.76 : 114, left = small ? edge + room : W - edge - room - COLS * cell, top = small ? 268 : edge + room, H = top + ROWS * tall + room + edge, g = s("svg", { viewBox: `0 0 ${W} ${H}`, class: "chart-map", role: "img" }), put = (tag, a, ...k) => { const e = s(tag, a, ...k); g.append(e); return e; };
  put("defs", {}, s("clipPath", { id: "isle-frame" }, s("rect", { x: edge, y: edge, width: W - 2 * edge, height: H - 2 * edge })));
  put("rect", { width: W, height: H, class: "sheet-edge" }); put("rect", { x: edge, y: edge, width: W - 2 * edge, height: H - 2 * edge, class: "sea" });
  const sea = put("g", { "clip-path": "url(#isle-frame)" }), mid = left / 2 + edge / 2, rx = small ? W - 62 : mid, ry = small ? 203 : H - 128, rr = small ? 33 : 74;
  for (let i = 0; i < 16; i++) { const a = Math.PI * i / 8; sea.append(s("line", { x1: rx, y1: ry, x2: rx + 1600 * Math.sin(a), y2: ry - 1600 * Math.cos(a), class: "rhumb" })); }
  const d = coast(left, top, COLS * cell, ROWS * tall, small ? 9 : 17);
  for (const [w, cls] of [[44, "w4"], [42.4, "off"], [31, "w3"], [29.2, "off"], [20, "w2"], [17.8, "off"], [10.5, "w1"], [7.8, "off"]]) sea.append(s("path", { d, class: `tide ${cls}`, "stroke-width": small ? w * .62 : w }));
  put("path", { d, class: "land" });
  const a = small ? cell * .083 : 6, b = small ? cell * .068 : 4.7, broken = [];
  for (let sq = 0; sq < SQUARES; sq++) {
    const c = sq % COLS, x = left + c * cell, y = top + Math.floor(sq / COLS) * tall, here = r.buildings.filter((v) => v.sq === sq), v = here.at(-1), on = v && v.gone === null, foot = y + 14 * b + (small ? 8 : 9), mx = x + cell / 2, pad = small ? 2 : 4;
    put("rect", { x: x + pad, y: y + pad, width: cell - 2 * pad, height: tall - 2 * pad, class: `plot${isShore(sq) ? " strand" : ""}${on ? ` wash${v.kind}` : ""}` });
    if (on) {
      put("path", { d: dots(v.wreck ? RUBBLE : v.kind, mx - 4 * a, foot, a, b), class: `ink${v.kind}` });
      put("text", { x: mx, y: foot + (small ? 13 : 16), "text-anchor": "middle", class: "what" }).textContent = small && v.kind === WORKSHOP ? "Shop" : small && v.kind === WALL ? "Wall" : SHORT[v.kind];
      put("text", { x: mx, y: foot + (small ? 25 : 31), "text-anchor": "middle", class: "since" }).textContent = v.wreck ? "broken" : v.given ? "1720" : yearOf(v.built);
      if (v.wreck) broken.push(at(sq));
    } else if (isShore(sq)) for (let i = 0; i < 3; i++) put("path", { d: `M${mx - 9 + (i % 2) * 5 - 6} ${y + tall * (.38 + i * .13)}q4 -4 8 0t8 0`, class: "tuft" });
    else for (const [dx, dy] of [[-.2, .42], [.17, .33], [.03, .62]]) put("path", { d: `M${mx + dx * cell - 4} ${y + dy * tall}l2 -6m2 6v-8m2 8l2 -6`, class: "tuft" });
    if (v && !on) put("text", { x: mx, y: foot + (small ? 13 : 16), "text-anchor": "middle", class: "since" }).textContent = small ? "gone" : `gone ${yearOf(v.gone)}`;
  }
  for (let i = 0; i < ROWS; i++) for (const x of [left - (small ? 17 : 30), left + COLS * cell + (small ? 17 : 30)]) put("text", { x, y: top + (i + .5) * tall + 5, "text-anchor": "middle", class: "ref" }).textContent = i + 1;
  for (let i = 0; i < COLS; i++) put("text", { x: left + (i + .5) * cell, y: top - (small ? 14 : 27), "text-anchor": "middle", class: "ref" }).textContent = i + 1;
  put("path", { d: `M${edge} ${edge}H${W - edge}V${H - edge}H${edge}z`, class: "neat" });
  const ticks = (n, f) => span(n, (i) => (i % 2 ? "" : f(i))).join(""), nx = Math.round(W / 32) | 1, ny = Math.round(H / 32) | 1, e = edge * .42, o = edge * .3, tx = (W - 2 * edge) / nx, ty = (H - 2 * edge) / ny;
  put("path", { d: ticks(nx, (i) => `M${edge + i * tx} ${o}h${tx}v${e}h${-tx}zM${edge + i * tx} ${H - o - e}h${tx}v${e}h${-tx}z`) + ticks(ny, (i) => `M${o} ${edge + i * ty}h${e}v${ty}h${-e}zM${W - o - e} ${edge + i * ty}h${e}v${ty}h${-e}z`), class: "scale" }); put("rect", { x: o, y: o, width: W - 2 * o, height: H - 2 * o, class: "neat thin" });
  g.append(rose(rx, ry, rr)); if (small) g.append(ship(66, 208, 1.25)); else g.append(ship(mid + 74, 316, 1.7), ship(mid - 92, 348, 1.1));
  // the title, in its frame
  const cw = small ? W - 2 * edge - 24 : left - edge - 74, cx = small ? W / 2 : edge + 22 + cw / 2, cy = small ? edge + 12 : 40, ch = small ? 128 : 212, frame = put("g", { class: "cartouche" }), q = small ? 12 : 18, box_ = (i) => `M${cx - cw / 2 + i + q} ${cy + i}H${cx + cw / 2 - i - q}q0 ${q} ${q} ${q}V${cy + ch - i - q}q${-q} 0 ${-q} ${q}H${cx - cw / 2 + i + q}q0 ${-q} ${-q} ${-q}V${cy + i + q}q${q} 0 ${q} ${-q}z`;
  frame.append(s("path", { d: box_(0), class: "outer" }), s("path", { d: box_(small ? 4 : 6), class: "inner" }));
  const line = (y, words, cls, size) => frame.append(text(cx, cy + y, words, { "text-anchor": "middle", class: cls, style: `font-size:${size}px` })), called_ = s("g", {});
  line(small ? 27 : 42, "A New CHART of", "ital", small ? 15 : 20); frame.append(called_);
  line(small ? 96 : 146, small ? `under its Governor, 1720 to ${yearOf(r.seasons - 1)}` : "as it stood under its Governor,", "ital", small ? 14 : 15.5); if (!small) line(167, `1720 to ${yearOf(r.seasons - 1)}`, "ital", 15.5); line(small ? 114 : 189, `${many(r.stands.length, "building")}, ${r.people} ${r.people === 1 ? "soul" : "souls"}`, "ital", small ? 14 : 16.5);
  const letter = (v) => {
    const t = (v || "THE ISLAND").toUpperCase(), words = t.split(/\s+/), lines = [t];
    if (t.length > 13 && words.length > 1) { let best = [t, ""], gap = 99; words.forEach((_, i) => { const p = [words.slice(0, i).join(" "), words.slice(i).join(" ")], d = Math.abs(p[0].length - p[1].length); if (i && d < gap) { gap = d; best = p; } }); lines.splice(0, 1, ...best); }
    const size = Math.min((small ? 38 : 47) / (lines.length > 1 ? 1.35 : 1), (cw - 44) / (Math.max(...lines.map((l) => l.length)) * .74)), y0 = cy + (small ? 59 : 88) + size * .33;
    called_.replaceChildren(...lines.map((l, i) => text(cx, y0 + (i - (lines.length - 1) / 2) * size * 1.02, l, { "text-anchor": "middle", class: "title", style: `font-size:${size}px` })));
  };
  letter(called);
  g.setAttribute("aria-label", `A chart of the island, five rows of six squares. ${span(SQUARES, (sq) => { const v = r.stands.find((b) => b.sq === sq); return v ? `${cap(at(sq))}: ${KIND[v.kind]}, ${v.given ? "from the start" : when(v.built)}${v.wreck ? ", broken" : ""}.` : ""; }).filter(Boolean).join(" ")} The other squares are empty.`);
  box.replaceChildren(g);
  return letter;
}
function headline(r) {
  const y = yearOf(r.seasons - 1);
  if (r.over === RECALLED) return `The Company recalls the governor in ${y}`;
  if (r.over === HOME) return `The people send the governor home in ${y}`;
  if (r.over === RESIGNED) return `The governor resigns in ${y}`;
  return ["Ten years served, and in the red", "Ten years served, and an outpost", "Ten years served, and a village", "Ten years served, and a town", "Ten years served, and a free port"][rank(r)];
}
function deck(r) {
  const L = r.R.levels[r.level], owed = r.debt ? `${dollars(r.debt)} owed to the Company` : "nothing owed to the Company", grew = r.people > r.R.people ? `Sixteen settlers became ${r.people} people.` : r.people < r.R.people ? `Of sixteen settlers and all who followed, ${num(r.people)} ${r.people === 1 ? "is" : "are"} left.` : "Sixteen settlers landed, and sixteen people live here now.";
  if (r.over === RECALLED) return `${grew} The debt went to ${dollars(r.debt)}. The Company allows ${dollars(L.credit)}.`;
  if (r.over === HOME) return `${grew} Their mood fell to nothing, with ${owed}.`;
  return `${grew} There was ${dollars(r.cash)} in the till at the end, and ${owed}.`;
}

// ---------------------------------------------------------------- the settlement, a small map for each year
export function squares(box, fill, label, w = 96) {   // five rows of six; fill(sq) gives [class, words] or nothing
  const cw = w / COLS, ch = cw * .92, g = s("svg", { viewBox: `-1 -1 ${w + 2} ${ch * ROWS + 2}`, class: "mini", role: "img", "aria-label": label });
  g.append(s("rect", { x: 0, y: 0, width: w, height: ch * ROWS, class: "ground" }), ...[0, COLS - 1].map((c) => s("rect", { x: c * cw, y: 0, width: cw, height: ch * ROWS, class: "strand" })));
  for (let sq = 0; sq < SQUARES; sq++) { const f = fill(sq), x = sq % COLS * cw, y = Math.floor(sq / COLS) * ch; g.append(s("rect", { x: x + .7, y: y + .7, width: cw - 1.4, height: ch - 1.4, class: f ? f[0] : "bare" })); if (f?.[1]) g.append(text(x + cw / 2, y + ch / 2 + cw * .22, f[1], { "text-anchor": "middle", class: f[2] || "on", style: `font-size:${cw * .6}px` })); }
  box.append(g);
  return g;
}
function years(r) {
  const box = el("section", "", "sheet"), row = el("ol", "", "years"), used = [...new Set(r.buildings.map((b) => b.kind))].sort();
  box.append(el("h2", "The settlement, year by year"), el("p", `What stood as each year ended. An outlined square was built on in that year.${r.untold.number ? ` ${cap(many(r.untold.number, "building"))} pulled down earlier ${r.untold.number === 1 ? "is" : "are"} not shown.` : ""}`), keys(...used.map((k) => [`wash${k}`, SHORT[k]])));
  for (let y = 0; y < Math.ceil(r.seasons / 4); y++) {
    const end = Math.min(r.seasons - 1, 4 * y + 3), up = standing(r, end), li = el("li"), fresh = up.filter((b) => !b.given && Math.floor(b.built / 4) === y);
    squares(li, (sq) => { const b = up.find((v) => v.sq === sq); return b && [`wash${b.kind}${fresh.includes(b) ? " new" : ""}`]; }, `${FIRST + y}: ${up.length} buildings${fresh.length ? `. New: ${named(fresh)}` : ""}.`);
    li.append(el("b", String(FIRST + y)), el("span", `${r.by[end].people} people`));
    row.append(li);
  }
  box.append(row);
  return box;
}

// ---------------------------------------------------------------- the ten years: people, food and mood, with the rate of tax under them
function frame(box, H, label, { left = 62, top = 24, below = 24 } = {}) {
  const W = Math.max(300, Math.min(900, box.clientWidth || 860)), L = left, R = 4, foot = top + H, slot = (W - L - R) / ALL, x = (n) => L + slot * n, g = s("svg", { viewBox: `0 0 ${W} ${foot + below}`, class: "chart", role: "img", "aria-label": label });
  g.append(s("rect", { x: x(LEAN), y: top - 6, width: slot * (LEAN_END - LEAN), height: H + 6, class: "lean" }));
  for (let y = 0; y < 10; y++) { if (y) g.append(s("line", { x1: x(4 * y), x2: x(4 * y), y1: top - 6, y2: foot, class: "year" })); g.append(text(x(4 * y + 2), foot + 17, W < 560 ? `’${20 + y}` : FIRST + y, { "text-anchor": "middle" })); }
  return { g, W, L, R, T: top, H, foot, slot, x, small: W < 560 };
}
function hover(box, f, get, lines) {
  const tip = el("div", "", "tip"), wrap = el("div", "", "holder"), hair = s("line", { y1: f.T, y2: f.foot, class: "hair", visibility: "hidden" });
  tip.hidden = true;
  f.g.append(hair);
  const over = (e) => {
    const b = f.g.getBoundingClientRect(), n = Math.floor(((e.clientX - b.left) * f.W / b.width - f.L) / f.slot), v = n >= 0 && get(n);
    tip.hidden = !v; hair.setAttribute("visibility", v ? "visible" : "hidden");
    if (!v) return;
    for (const k of ["x1", "x2"]) hair.setAttribute(k, f.x(n + .5));
    tip.replaceChildren(el("b", cap(when(n))), ...lines(v).filter(Boolean).map((t) => el("span", t)));
    tip.style.left = Math.max(0, Math.min(b.width - 215, f.x(n + .5) * b.width / f.W + (n > 19 ? -227 : 12))) + "px";
  };
  f.g.addEventListener("pointermove", over); f.g.addEventListener("pointerdown", over);
  f.g.addEventListener("pointerleave", () => { tip.hidden = true; hair.setAttribute("visibility", "hidden"); });
  wrap.append(f.g, tip); box.replaceChildren(wrap);
}
function changes(r, season) {                // what was built, hired, pulled down and taxed in a season, in words
  const out = [], here = (get) => r.buildings.filter((b) => get(b) === season), up = here((b) => (b.given ? -1 : b.built)), hired = here((b) => b.since ?? -1), at_once = up.length && hired.length && hired.every((b) => up.includes(b)) && hired.length === up.filter((b) => isMaker(b.kind)).length;
  if (up.length) out.push(`built ${named(up)}${at_once ? (hired.length > 1 ? ", with hands" : ", with a hand") : ""}`);
  const down = here((b) => b.gone); if (down.length) out.push(`pulled down ${named(down)}`);
  if (hired.length && !at_once) out.push(hired.length === 1 ? `hired a hand for the ${KIND[hired[0].kind]} at ${at(hired[0].sq)}` : `hired ${num(hired.length)} hands`);
  if (season && r.rates[season] !== r.rates[season - 1]) out.push(r.rates[season] ? `a ${RATES[r.rates[season]]} tax began` : "no tax was asked");
  return out;
}
const pointsOf = (r) => ({ people: [{ season: -1, v: r.R.people }, ...r.peoples, { season: r.seasons - 1, v: r.people }], food: [{ season: -1, v: r.R.food }, ...r.foods, { season: r.seasons - 1, v: r.food }], mood: [{ season: -1, v: r.R.mood }, ...r.moods, { season: r.seasons - 1, v: r.mood }] });
export function decade(r, box) {
  const small = (box.clientWidth || 860) < 560, P = small ? 96 : 118, gap = 34, strip = 24, H = 3 * P + 3 * gap + strip, f = frame(box, H, "People, food and mood, season by season, with the rate of tax under them. The table below has the numbers.", { left: small ? 40 : 52, top: 58 }), { g } = f, p = pointsOf(r);
  if (r.seasons > LEAN) g.append(text(f.x(LEAN) + 5, f.T + 8, small ? "Lean years" : "The dry and stormy years", { class: "ital" }));
  const panel = (i, head, max, steps) => { const top = f.T + 18 + i * (P + gap), y = (v) => top + P - v / max * P; steps.forEach((v) => g.append(s("line", { x1: f.L, x2: f.W - f.R, y1: y(v), y2: y(v), class: v ? "grid" : "base" }), text(f.L - 6, y(v) + 5, count(v), { "text-anchor": "end" }))); g.append(text(f.L + 5, top - 5, head, { class: "strong halo" })); return y; };
  const line = (pts, y, cls) => pts.map((q, i) => `${i ? "L" : "M"}${f.x(q.season + 1).toFixed(1)} ${y(q.v).toFixed(1)}`).join("");
  let y = panel(0, "People", 100, [0, 50, 100]);
  g.append(s("path", { d: line(p.people, y) + `L${f.x(r.seasons)} ${y(0)}H${f.x(0)}z`, class: "area people" }), s("path", { d: r.by.map((v, i) => `${i ? "L" : "M"}${f.x(i)} ${y(v.room)}H${f.x(i + 1)}`).join(""), class: "roofs" }), s("path", { d: line(p.people, y), class: "line people" }));
  y = panel(1, "Food in the stores", 400, [0, 200, 400]);
  g.append(s("path", { d: line(p.food, y) + `L${f.x(r.seasons)} ${y(0)}H${f.x(0)}z`, class: "area food" }), s("path", { d: line(p.food, y), class: "line food" }));
  if (r.hungryFirst) { const x = f.x(r.hungryFirst - .5), late = r.hungryFirst > 26; g.append(s("path", { d: `M${x} ${y(0) - 1}l-6 -11h12z`, class: "hungry" }), text(x + (late ? -9 : 9), y(0) - 5, "First hungry week", { "text-anchor": late ? "end" : "start", class: "halo strong" })); }
  y = panel(2, "Mood", 100, [0, 50, 100]);
  g.append(s("line", { x1: f.L, x2: f.W - f.R, y1: y(r.R.grow), y2: y(r.R.grow), class: "limit" }), s("path", { d: line(p.mood, y), class: "line mood" }));
  const foot = f.foot - strip;
  g.append(text(f.L - 6, foot + 17, "Tax", { "text-anchor": "end", class: "strong" }));
  for (let i = 0; i < r.seasons;) { let j = i; while (j < r.seasons && r.rates[j] === r.rates[i]) j++; const w = f.x(j) - f.x(i), word = [cap(RATES[r.rates[i]]), RATES[r.rates[i]][0].toUpperCase()]; g.append(s("rect", { x: f.x(i) + .5, y: foot, width: w - 1, height: strip, class: `rate${r.rates[i]}` })); const say = w > 44 ? word[0] : w > 14 ? word[1] : ""; if (say) g.append(text(f.x(i) + w / 2, foot + 17, say, { "text-anchor": "middle", class: `on${r.rates[i] > 1 ? "" : " dark"}` })); i = j; }
  let last = -99;
  turns(r).forEach((t, i) => { const x = Math.max(f.x(t.season + .5), last + 23); last = x; g.append(s("line", { x1: f.x(t.season + .5), x2: f.x(t.season + .5), y1: 26, y2: foot, class: "mark" }), s("circle", { cx: x, cy: 14, r: 11, class: "pin" }), text(x, 19, i + 1, { "text-anchor": "middle", class: "pinned" })); });
  if (r.over !== SERVED) g.append(s("line", { x1: f.x(r.seasons), x2: f.x(r.seasons), y1: 40, y2: f.foot, class: "shut" }));
  const near = (list, n) => list.find((q) => q.season === n);
  hover(box, f, (n) => r.by[n], (v) => { const food = near(p.food, v.season), mood = near(p.mood, v.season); return [`${r.left > 1 && !near(p.people, v.season) ? "About " : ""}${v.people} people, room for ${v.room}`, food && `Food ${food.v === r.food && v.season === r.seasons - 1 ? food.v : `about ${food.v}`}`, mood && `Mood about ${mood.v}`, `Tax: ${RATES[v.rate]}${v.taxes ? `, ${r.left > 1 ? about(v.taxes) : dollars(v.taxes)}` : ""}`, ...changes(r, v.season).filter((t) => !/tax/.test(t)).map(cap)]; });
}
function books(r, box) {
  const L = r.R.levels[r.level], pts = [{ season: -1, cash: L.cash, debt: r.R.debt }, ...r.books, { season: r.seasons - 1, cash: r.cash, debt: r.debt }], max = [12000, 16000, 20000, 30000, 40000, 60000, 80000, 100000].find((t) => t >= Math.max(L.credit, ...pts.map((p) => Math.max(p.cash, p.debt))));
  const f = frame(box, 170, "Cash in the till and money owed, year by year. The table below has the numbers.", { left: 68 }), y = (v) => f.foot - v / max * f.H;
  [0, max / 2, max].forEach((v) => f.g.append(s("line", { x1: f.L, x2: f.W - f.R, y1: y(v), y2: y(v), class: v ? "grid" : "base" }), text(f.L - 7, y(v) + 5, dollars(v), { "text-anchor": "end" })));
  f.g.append(s("line", { x1: f.L, x2: f.W - f.R, y1: y(L.credit), y2: y(L.credit), class: "limit" }));
  for (const k of ["debt", "cash"]) f.g.append(s("path", { class: `line ${k}`, d: pts.map((p, i) => `${i ? "L" : "M"}${f.x(p.season + 1)} ${y(p[k])}`).join("") }), ...pts.map((p) => s("circle", { cx: f.x(p.season + 1), cy: y(p[k]), r: 4, class: `dot ${k}` })));
  f.g.append(text(f.L + 6, y(L.credit) - 6, `${f.small ? "Limit" : "The Company's limit"}: ${dollars(L.credit)}`, { class: "halo" }));
  box.replaceChildren(f.g);
}
const drawn = (root, r) => { for (const [cls, fn] of [["decade", decade], ["books", books]]) fn(r, root.querySelector(`.${cls}`)); };

// ---------------------------------------------------------------- where it turned
export function turns(r) {
  const out = [], put = (season, weight, words) => out.push({ season, weight, words }), L = r.R.levels[r.level], last = r.seasons - 1, bought = r.buildings.filter((b) => !b.given).sort((a, b) => a.built - b.built), told = !r.untold.number, n = r.by.map((v) => v.standing), top = Math.max(...n), topped = n.indexOf(top);
  const food = bought.find((b) => b.kind === FARM || b.kind === BOAT), clinic = bought.find((b) => b.kind === CLINIC), hands = r.buildings.filter((b) => b.since !== null).map((b) => b.since), peak = most(pointsOf(r).people, (p) => p.v), fell = pointsOf(r).people.filter((p) => p.season > peak.season);
  if (food && told) put(food.built, food.built < 4 ? 4 : 7, `The first ${KIND[food.kind]} was built, the first new food since they landed.`);
  if (told && top > 4) put(topped, 7, top === SQUARES ? "The last empty square was built on." : `The island reached ${num(top)} buildings, the most it ever had.`);
  if (hands.length) { const first = Math.min(...hands), k = hands.filter((v) => v === first).length; put(first, 5, k === 1 ? "The first hired hand started." : `The first hired hands started, ${num(k)} of them.`); }
  if (clinic) put(clinic.built, 6, "The clinic opened. It lifts the mood every week.");
  if (r.hungryFirst) put(r.hungryFirst - 1, 8, `The stores ran out for the first time. ${r.hungry === 1 ? "It was the only hungry week." : `There were ${num(r.hungry)} hungry weeks in all.`}`);
  if (r.shortFirst) put(r.shortFirst - 1, 7, "The till could not pay the season's bills, and the rest went on the debt.");
  if (peak.v >= 24 && peak.season >= 0) { const low = fell.length ? fell.reduce((a, b) => (b.v < a.v ? b : a)) : peak; put(peak.season, peak.v - low.v > 8 ? 9 : 4, peak.v - low.v > 8 ? `There were ${peak.v} people. There were ${low.v} left by ${low.season === last ? "the end" : `the end of ${when(low.season)}`}.` : `There were ${peak.v} people, the most there ever were.`); }
  const pts = [...r.books, { season: last, debt: r.debt }], deep = most([{ season: -1, debt: r.R.debt }, ...pts], (p) => p.debt), clear = pts.find((p) => p.season > deep.season && p.debt < 200);
  if (deep.debt >= 5000 && deep.season < last) put(deep.season, 5, `The debt was at its largest at a year's end, about ${about(deep.debt)} of the ${dollars(L.credit)} the Company allows.`);
  if (clear && clear.season < last) put(clear.season, 6, "The year ended with nothing owed.");
  if (r.seasons > LEAN + 1) put(LEAN, 5, `The dry and stormy years began, with ${r.by[LEAN].people} people to feed.`);
  if (r.over === RECALLED) put(last, 10, `The debt went over ${dollars(L.credit)}, and the Company recalled the governor.`);
  if (r.over === HOME) put(last, 10, "The mood reached nothing, and the people sent the governor home.");
  if (r.over === RESIGNED) put(last, 10, `The governor resigned, with the island worth ${dollars(r.worth)}.`);
  return out.sort((x, y) => y.weight - x.weight).slice(0, 6).sort((x, y) => x.season - y.season || (x.weight === 10) - (y.weight === 10) || y.weight - x.weight);
}

// ---------------------------------------------------------------- what was gathered, and by whom
const NAMES = [["Food from the farms", FARM], ["Food from the boats", BOAT], ["Money from the workshops", WORKSHOP]];
function gathered(r) {
  const box = el("section", "", "sheet"), all = NAMES.map(([words, kind], i) => ({ words, kind, hand: r.byHand[i], self: r.bySelf[i], much: r.R.kinds[kind][MUCH] })).filter((v) => v.hand + v.self), top = Math.max(1, ...all.map((v) => v.hand + v.self)), list = el("ul", "", "who"), own = sum(r.bySelf), hired = sum(r.byHand), all_ = own + hired;
  box.append(el("h2", "What was gathered"), el("p", all_ ? `${cap(hired ? `the hired hands gathered ${count(hired)} times and the governor ${count(own)} times` : `the governor gathered ${count(own)} times, all of it alone`)}.${r.spoiled ? ` ${r.spoiled === 1 ? "Once something" : `${cap(num(r.spoiled))} times something`} waited too long and spoiled.` : " Nothing was left to spoil."}` : "Nothing was ever gathered."));
  if (all.length) box.append(keys(...(hired ? [["hands", "By hired hands"]] : []), ["self", "By the governor"]));
  for (const v of all) { const li = el("li"), g = el("span", "", "gauge"); for (const [cls, n] of [["hands", v.hand], ["self", v.self]]) { if (!n) continue; const i = el("i", "", cls); i.style.width = `${n / top * 100}%`; g.append(i); } g.setAttribute("aria-hidden", "true"); li.append(el("span", v.words), el("b", v.kind === WORKSHOP ? dollars((v.hand + v.self) * v.much) : count((v.hand + v.self) * v.much)), g, el("small", `${v.hand ? `Hands ${count(v.hand)} times, ` : ""}${v.hand ? "governor" : "Governor"} ${count(v.self)} times`)); list.append(li); }
  box.append(list);
  const flow = el("div", "", "flow"), a = el("div"), b = el("div"), fed = [["In the stores when they landed", r.R.food], ["Gathered", r.made[0] + r.made[1]], ["Eaten", -r.eaten], ["Lost, the stores being full", -r.wasted], ["Left at the end", r.food]].filter(([, v]) => v), ul = el("ul", "", "ledger");
  for (const [w, v] of fed) { const li = el("li", "", w.startsWith("Left") ? "all" : ""); li.append(el("span", w), el("b", (v < 0 ? "-" : "") + count(Math.abs(v)))); ul.append(li); }
  a.append(el("h3", "The food"), ul, el("p", r.hungry ? `The stores were empty for ${many(r.hungry, "week")}. A hungry week costs a life and four points of mood.` : "Nobody ever went hungry.", "small"));
  const bad = r.buildings.filter((v) => v.spoiled), paid = r.buildings.filter((v) => v.paid);
  if (bad.length) {
    const most_ = Math.max(...bad.map((v) => v.spoiled)), alone = sum(bad.filter((v) => !v.paid), (v) => v.spoiled), all2 = sum(bad, (v) => v.spoiled);
    b.append(el("h3", "What spoiled")); squares(b, (sq) => { const v = bad.filter((q) => q.sq === sq), n = sum(v, (q) => q.spoiled); return n ? [n > most_ * .5 ? "heat2" : "heat1", String(n), n > most_ * .5 ? "on" : "on dark"] : r.stands.some((q) => q.sq === sq) ? ["built"] : null; }, `How often what was made spoiled, square by square: ${bad.map((v) => `${at(v.sq)}, ${v.spoiled}`).join("; ")}.`, 210);
    b.append(el("p", alone === all2 ? "All of it where no hand ever worked." : alone ? `${percent(alone, all2)}% of it where no hand ever worked, and the rest where one did, before he was hired or when he would not work.` : "All of it where a hand worked, before he was hired or when he would not work.", "small"));
  } else if (paid.length && r.left < 4) { b.append(el("h3", "Where the hands worked")); squares(b, (sq) => { const v = paid.filter((q) => q.sq === sq); return v.length ? ["heat2", String(sum(v, (q) => Math.max(1, q.paid - 1)))] : r.stands.some((q) => q.sq === sq) ? ["built"] : null; }, `The seasons a hand worked, square by square: ${paid.map((v) => `${at(v.sq)}, ${Math.max(1, v.paid - 1)}`).join("; ")}.`, 210); b.append(el("p", "The number is the seasons a hand worked there.", "small")); }
  flow.append(a); if (b.childNodes.length) flow.append(b);
  box.append(flow);
  if (r.wages) box.append(el("p", `The hands were paid ${dollars(r.wages)}, which is ${hired ? `about ${dollars(Math.round(r.wages / hired))} for each time they gathered` : "money for nothing, for they never gathered"}. A crop from a farm is 20 food, a catch is 10, and a workshop's goods are $120.${r.idle ? ` For about ${many(r.idle, "week")} the mood was under ${r.R.restless} and they would not work at all.` : ""}`));
  return box;
}

// ---------------------------------------------------------------- the storms, what they broke, and what the walls kept off
export function walls(r) {                   // near: what stood behind each wall is taken over the time it stood. A storm breaks a boat always, and anything else 3 times in 8
  const all = r.buildings.filter((b) => b.kind === WALL); let kept = 0, spared = 0;
  for (const w of all) {
    const row = Math.floor(w.sq / COLS), east = w.sq % COLS === COLS - 1, seasons = r.by.filter((v) => v.season >= w.built && (w.gone === null || v.season < w.gone)), stops = w.broke ?? r.stopped / all.length;
    if (!seasons.length || !stops) continue;
    let hit = 0, cost = 0, weight = 0;
    for (const { season } of seasons) {
      const danger = r.R.stormy[season % 4] * r.R.levels[r.level].storm[Math.floor(season / 4)], up = standing(r, season).filter((b) => b !== w && Math.floor(b.sq / COLS) === row && b.kind !== WALL), other = standing(r, season).some((b) => b.kind === WALL && b.sq === row * COLS + (east ? 0 : COLS - 1)), share = danger * (other ? 1 : .5);
      weight += danger; for (const b of up) { const p = share * (b.kind === BOAT ? 1 : .375); hit += p; cost += p * Math.floor(r.R.kinds[b.kind][COST] / 40) * 10; }
    }
    kept += stops * hit / weight; spared += stops * cost / weight;
  }
  const paid = sum(all, (b) => (b.price - (b.gone === null && b.wreck || b.ruin ? 0 : b.price / 2))) + 100 * (r.left < 3 ? sum(all, (b) => b.mended) : Math.max(0, r.stopped - sum(all, (b) => (b.wreck ? 1 : 0))));
  return { all, kept, spared, paid };
}
function storms(r) {
  const box = el("section", "", "sheet"), w = walls(r), flow = el("div", "", "flow"), a = el("div"), b = el("div"), say = [];
  box.append(el("h2", "The storms"), el("p", r.storms ? `${cap(many(r.storms, "storm"))} came ashore${r.wrecks ? ` and broke ${many(r.wrecks, "building")}` : " and broke nothing"}${r.stopped ? `, and a sea wall stopped ${r.stopped === r.storms ? "every one" : num(r.stopped)}` : ""}.` : "No storm came ashore."));
  if (r.wrecks) say.push(`${r.mending ? `Mending cost ${dollars(r.mending)}.` : "Nothing was ever mended."} A broken building lay about ${many(Math.max(1, Math.round(r.lay / Math.max(1, r.wrecks + r.stopped))), "week")}.`);
  const left = r.stands.filter((v) => v.wreck).length; if (left) say.push(`${cap(many(left, "building"))} ${left === 1 ? "was" : "were"} still broken at the end.`);
  if (w.all.length && r.stopped) say.push(`Behind the walls about ${many(Math.round(w.kept), "building")} ${Math.round(w.kept) === 1 ? "was" : "were"} spared, and about ${about(w.spared)} of mending. The walls cost about ${about(w.paid)} with their own mending, and half of what they cost to build comes back in the island's worth.`);
  else if (w.all.length) say.push("The sea walls never met a storm.");
  if (say.length) a.append(...say.map((t) => el("p", t)));
  const hit = r.buildings.filter((v) => v.broke);
  if (hit.length) {
    const top = Math.max(...hit.map((v) => v.broke)); b.append(el("h3", "What they broke"));
    squares(b, (sq) => { const n = sum(hit.filter((q) => q.sq === sq), (q) => q.broke), wall = r.stands.some((q) => q.sq === sq && q.kind === WALL); return n ? [wall ? "stone" : n > top * .5 ? "heat2" : "heat1", String(n), wall || n > top * .5 ? "on" : "on dark"] : r.stands.some((q) => q.sq === sq) ? ["built"] : null; }, `How often a storm broke each square: ${hit.map((v) => `${at(v.sq)}, ${v.broke}`).join("; ")}.`, 210);
    b.append(el("p", `The number is how often a storm broke what stood there${hit.some((v) => v.broke === 6) ? ", and 6 is six or more" : ""}.${hit.some((v) => v.kind === WALL) ? " Grey is a sea wall, broken by the storm it stopped." : ""}`, "small"));
  }
  flow.append(a); if (b.childNodes.length) flow.append(b);
  box.append(flow);
  if (r.left > 2 && r.wrecks) box.append(el("p", "So much happened on this island that the code has no room for which squares the storms broke.", "small"));
  return box;
}

// ---------------------------------------------------------------- what each kind of building gave for what it cost
export function byKind(r) {
  return span(KINDS, (kind) => {
    const all = r.buildings.filter((b) => b.kind === kind), i = [FARM, BOAT, WORKSHOP].indexOf(kind), got = i < 0 ? 0 : r.made[i], price = sum(all, (b) => (b.given ? 0 : b.price / 2) + (b.wreck || b.ruin ? r.R.kinds[kind][COST] / 2 : 0)), run = sum(all, (b) => b.upkeep + b.wages), mend = sum(all, (b) => (b.mended || 0) * Math.floor(r.R.kinds[kind][COST] / 40) * 10);
    return { kind, n: all.length, stood: sum(all, (b) => b.stood), got, cost: price + run + mend, mend };
  }).filter((v) => v.n);
}
function kinds(r) {
  const box = el("section", "", "sheet"), scroll = el("div", "", "scroll"), heads = sum(r.by.filter((v) => !v.part), (v) => v.people), food = byKind(r).filter((v) => v.kind < 2 && v.got), each = heads ? r.taxes / heads : 0, per = sum(food, (v) => v.cost) / Math.max(1, sum(food, (v) => v.got));
  const gave = (v) => (v.kind < 2 ? `${count(v.got)} food` : v.kind === WORKSHOP ? dollars(v.got) : v.kind === HOUSES ? `Roofs for ${v.n * 12}` : v.kind === WALL ? (r.stopped ? `Stopped ${many(r.stopped, "storm")}` : "Nothing yet") : "13 mood a season"), so = (v) => (v.kind < 2 ? (v.got ? `${dollars(Math.round(v.cost / v.got * 100))} for 100 food` : "No food at all") : v.kind === WORKSHOP ? (v.got >= v.cost ? `${about(v.got - v.cost)} made` : `${about(v.cost - v.got)} lost`) : v.kind === HOUSES ? `${about(v.cost / v.n / 12, 10)} a person` : v.kind === WALL ? "See the storms" : `${about(v.cost / Math.max(1, v.stood), 10)} a season`);
  box.append(el("h2", "What each kind gave"), el("p", "The cost is half of what it took to build, for the other half still counts in the island's worth, and then the upkeep, the hands and the mending."));
  scroll.append(table(["Kind", "Gave", "Cost", "So"], byKind(r).map((v) => [`${SHORT[v.kind]}${v.n > 1 ? ` (${v.n})` : ""}`, gave(v), about(v.cost), so(v)]), "numbers pays"));
  box.append(scroll);
  if (heads > 100 && each) box.append(el("p", `A person paid about ${dollars(Math.round(each))} of tax a season${per && food.length ? `, and ate about 3 food, which cost about ${dollars(Math.max(1, Math.round(per * 3.25)))} to raise` : ""}. The people are the income.`));
  if (r.left > 2 || r.untold.number) box.append(el("p", `${r.left > 2 ? "The mending is not in these sums, because the code has no room for what was broken where." : ""}${r.untold.number ? ` Buildings pulled down earlier are not here${r.left === 5 ? ", nor are the hands" : ""}.` : ""}`.trim(), "small"));
  return box;
}

// ---------------------------------------------------------------- the money
function money(r) {
  const box = el("div", "", "flow"), { R } = r, L = R.levels[r.level], ins = [["Taxes", r.taxes], ["Workshops", r.shops]].filter(([, v]) => v).sort((x, y) => y[1] - x[1]);
  const outs = [["The Company's due", r.due], ["Hands' wages", r.wages], ["Upkeep of buildings", r.upkeep], [r.back ? "Buildings, less those pulled down" : "Buildings", r.built - r.back], ["Buildings not shown", r.untold.cost + r.untold.ran], ["Mending", r.mending], ["Interest", r.interest], ["What the till had no room for", r.full]].filter(([, v]) => v > 0).sort((x, y) => y[1] - x[1]), top = Math.max(1, ...[...ins, ...outs].map(([, v]) => v));
  for (const [cls, head, rows] of [["in", "Where it came from", ins], ["out", "Where it went", outs]]) {
    const d = el("div"), ul = el("ul", "", `purse ${cls}`);
    for (const [w, v] of rows) { const li = el("li"), g = el("span", "", "gauge"), i = el("i"); i.style.width = `${v / top * 100}%`; g.append(i); g.setAttribute("aria-hidden", "true"); li.append(el("span", w), el("b", dollars(v)), g); ul.append(li); }
    const t = el("li", "", "all"); t.append(el("span", "In all"), el("b", dollars(sum(rows, ([, v]) => v)))); ul.append(t);
    d.append(el("h3", head), ul); box.append(d);
  }
  return [box, el("p", `The governor landed with ${dollars(L.cash)} in the till and ${dollars(R.debt)} owed.`, "small")];
}

// ---------------------------------------------------------------- the logbook: a line or two for each year
function logbook(r) {
  const box = el("section", "", "sheet log"), list = el("dl"), ends = new Map([...r.books, { season: r.seasons - 1, cash: r.cash, debt: r.debt }].map((b) => [Math.floor(b.season / 4), b])), p = pointsOf(r);
  box.append(el("h2", "The governor's log"));
  for (let i = 0; i < Math.ceil(r.seasons / 4); i++) {
    const mine = r.by.filter((v) => v.year === i), out = [], b = ends.get(i), end = mine.at(-1).season, food = p.food.find((q) => q.season === end), mood = p.mood.find((q) => q.season === end), its = mine.map((v) => RATES[v.rate]);
    for (const v of mine) { const t = changes(r, v.season).filter((w) => !/tax/.test(w)); if (r.hungryFirst === v.season + 1) t.push("the stores ran out for the first time"); if (r.shortFirst === v.season + 1) t.push("the till could not pay the bills, for the first time"); if (t.length) out.push(`${cap(SEASONS[v.season % 4])}: ${t.join("; ")}.`); }
    if (!out.length) out.push(r.untold.number ? "Nothing the code has room for." : "Nothing built, and nobody hired.");
    const same = its.every((v) => v === its[0]); out.push(its.length === 1 || same ? (its[0] === "none" ? "No tax was asked." : `The tax was ${its[0]}${its.length > 3 ? " all year" : ""}.`) : `The tax by season: ${its.join(", ")}.`);
    const tail = [`${mine.at(-1).people} people`]; if (food) tail.push(`food ${food.v}`); if (mood) tail.push(`mood ${mood.v}`); if (b) tail.push(`${dollars(b.cash)} in the till`, b.debt ? `${dollars(b.debt)} owed` : "nothing owed");
    const dd = el("dd", out.join(" ") + " "); dd.append(el("small", cap(tail.join(", ")) + "."));
    list.append(el("dt", String(FIRST + i)), dd);
  }
  box.append(list);
  return box;
}

// ---------------------------------------------------------------- what went well, and what to look at again. The advice is what tests of the rules showed, with programs playing: see JOURNAL.md
const far = (sq) => Math.abs(Math.floor(sq / COLS) - 2) + Math.abs(sq % COLS - 3) > 2;          // more than two squares from the first farm, in the middle
export function notes(r) {
  const good = [], look = [], { R } = r, L = R.levels[r.level], last = r.seasons - 1, n = r.by.map((v) => v.standing), told = !r.untold.number, late = r.seasons >= 12, asked = r.rates.slice(1), high = asked.filter((v) => v === 3).length, soft = asked.filter((v) => v < 2).length, p = pointsOf(r), low = Math.min(...p.mood.map((q) => q.v));
  const homes = Math.max(...r.by.map((v) => (v.room - R.room[0]) / R.room[1])), full = r.by.filter((v) => !v.part && v.people >= v.room - 1).length, posts = r.buildings.filter((b) => b.paid && b.since !== null), near = sum(posts.filter((b) => !far(b.sq)), (b) => b.paid), away = sum(posts.filter((b) => far(b.sq)), (b) => b.paid), knocks = r.wrecks + r.stopped, lay = Math.round(r.lay / Math.max(1, knocks)), wrecks = r.stands.filter((b) => b.wreck).length;
  const bought = r.buildings.filter((b) => !b.given), stop = bought.length ? Math.max(...bought.map((b) => b.built)) : -1, boats = r.buildings.filter((b) => b.kind === BOAT), shops = r.buildings.filter((b) => b.kind === WORKSHOP), deep = Math.max(...r.books.map((b) => b.debt), r.debt), top = Math.max(...n), run = (() => { let k = 0; while (k < r.seasons && r.rates[last - k] === 3) k++; return k; })(), own = sum(r.bySelf), hired = sum(r.byHand);
  if (rank(r) === 4) good.push(`Ten years served, with ${r.people} people and an island worth over ${dollars(R.rankWorth.at(-1))}. There is no higher rank.`);
  if (late && high >= asked.length * .45 && low >= 30) good.push(`The tax was high in ${num(high)} of ${r.seasons} seasons, and the mood was never seen under ${Math.max(1, low - 3)}. That is where the money is.`);
  if (late && !r.hungry) good.push("Nobody ever went hungry.");
  if (away > 20 && near < away * .25) good.push("The hands worked on the squares furthest off, and the governor gathered what was close by. In our tests that beat a hand on every square on all three levels.");
  if (late && knocks >= 8 && lay <= 2) good.push("What the storms broke was mended within two weeks or so.");
  if (late && own + hired > 150 && r.spoiled < (own + hired) * .02) good.push(r.spoiled ? `Of ${count(own + hired + r.spoiled)} crops, catches and loads, only ${num(r.spoiled)} spoiled.` : "Not one crop, catch or load was left to spoil.");
  if (!r.debt) good.push("The whole debt was paid back.");
  if (!r.short && r.whole > 1) good.push("The till paid every season's bills in full.");
  if (!good.length) good.push(r.seasons > 1 ? `The settlement lasted ${many(r.seasons, "season")}.` : "Sixteen people crossed an ocean and landed safely.");

  if (r.over === RECALLED) look.push(`The debt ended ${dollars(r.debt - L.credit)} over what the Company allows. What the till cannot pay at a season's end goes on the debt.${deep > 7000 && r.seasons <= 24 ? ` In our tests borrowing up to $6,000 built a full island on every level. Borrowing to the limit did no better${r.level === 2 ? ", and on the hard level most of those governors were recalled" : ""}.` : ""}`);
  if (r.over === HOME) look.push(run >= 2 ? `The tax had been high for ${many(run, "season")} running. Without a clinic each one takes 13 points off the mood, and more if people are hungry or crowded. Ask for the high tax when the mood is 80 or more, and go back to fair for the season after.` : r.hungry ? `People were hungry for ${many(r.hungry, "week")}. Each one takes four points off the mood, and one life. Only food puts that right.` : "Crowding, hunger and the high tax are what bring the mood down.");
  if (late && !high) look.push(`The high tax was never asked for. In our tests a governor who asked for it whenever the mood was 80 or more, and for the fair one when it was not, ended worth about $18,000 more.`);
  else if (late && r.over !== HOME && high < asked.length * .3 && soft < asked.length * .4) look.push(`The tax was high in ${num(high)} of ${r.seasons} seasons. Ask for it whenever the mood is 80 or more. In our tests that is most seasons, and it is worth more than any building.`);
  if (late && soft >= asked.length * .4) look.push(`The tax was low, or none, in ${num(soft)} of ${r.seasons} seasons. Low tax is for a mood under 50, a season at a time. The people are the income.`);
  if (late && r.hungry > 5) look.push(`The stores were empty for ${many(r.hungry, "week")}, first in ${when(Math.max(0, r.hungryFirst - 1))}. Build the next farm or boat when the stores hold about 80, not when they are nearly out. In our tests waiting that long cost $1,000 to $3,000.`);
  if (told && r.seasons > LEAN && !boats.length) look.push(`There were no boats. The rain fails from 1726 to 1728, and the farms with it. In our tests an island with no boats was worth ${["as much on the easy level, but about $5,000 less on normal", "about $5,000 less", "about $8,000 less"][r.level]}.`);
  if (late && told && homes < 5 && full >= 6) look.push(`The houses were full for ${many(full, "season")}, with ${num(homes)} ${homes === 1 ? "block" : "blocks"} standing at most. Nobody comes where there is no roof. Two more blocks after the first, and no others, left our islands about ${dollars([17000, 15000, 16000][r.level])} poorer. Five or more did best.`);
  if (told && r.seasons >= 20 && top < 20 && !(homes < 5 && full >= 6)) look.push(`There were never more than ${num(top)} buildings${stop >= 0 && stop < 20 ? `, and none was built after ${yearOf(stop)}` : ""}. Eighteen left our islands $7,000 to $11,000 poorer than twenty-four. The last six squares mattered much less.`);
  if (knocks >= 5 && (lay >= 6 || wrecks > 3)) look.push(`A broken building lay about ${many(Math.max(1, lay), "week")}${wrecks > 3 ? `, and ${num(wrecks)} were still broken at the end` : ""}. Broken houses crowd the people and a broken farm feeds nobody. Even leaving only the houses broken cost our islands ${["about $11,000", "about $15,000", "about $19,000"][r.level]}.`);
  if (near > away && near > 30) look.push(`Most of the hands' seasons were on squares close to the middle of the island. In our tests it was best to hire only for squares more than two steps from there, and to gather the near ones yourself. It was worth ${r.level === 2 ? "$7,000 to $8,000" : "$5,000 to $8,000"}.`);
  if (r.left < 4 && r.seasons >= 20 && !posts.length && top >= 12) look.push("Nobody was ever hired. A governor who never stops to think can do without. One who does ended about $8,000 poorer without hands. Hire for the squares furthest off first.");
  if (hired > 40 && own < hired * .2) look.push("Nearly all the gathering was left to the hands. There is one hand for every eight people and no more, so the rest of the island waits for the governor's own two.");
  if (told && r.seasons >= 24 && !shops.length) look.push("There was no workshop. Three of them made our islands about $10,000 richer, and six did better still.");
  if (r.wasted > 1200) look.push(`About ${count(Math.round(r.wasted / 100) * 100)} food was lost because the stores were full. They hold ${R.stores}. Food past that is a farm's upkeep spent for nothing, so build houses to eat it.`);
  if (r.over === RESIGNED) look.push(`A governor who resigns is ranked ${R.ranks[3].toLowerCase()} at best.${r.seasons > 16 && r.seasons <= LEAN + 3 ? " The lean years look worse than they are. In our tests an island was worth about three times as much if its governor stayed to the end." : ""}`);
  if (r.books.filter((b) => b.debt >= 1000 && b.cash >= b.debt + 1500).length > (r.left ? 0 : 1)) look.push("For a year or more there was enough in the till to pay the whole debt. Governors who never repaid ended $3,000 to $4,000 poorer.");
  if (!look.length) look.push(r.level < 2 ? "Little to put right. Try the next level up." : "Little to put right.");
  return { good: good.slice(0, 6), look: look.slice(0, 6) };
}

// ---------------------------------------------------------------- the whole report
let letters = null;
function draw(root, r, o) {
  const front = el("section", "", "cover"), input = document.createElement("input"), called = el("p", "", "named"), card = el("div", "", "card");
  Object.assign(input, { value: o.name, maxLength: o.most, placeholder: "Name your island", autocomplete: "off", spellcheck: false });
  input.setAttribute("aria-label", "The island's name");
  input.oninput = () => { if (letters) letters(input.value.trim()); root.dataset.called = input.value.trim(); o.rename(input.value); };
  root.dataset.called = o.name || "";
  called.append(input);
  const nums = el("dl", "", "nums"), won = badges(r), words = el("div", "", "words");
  for (const [k, v] of [["Rank", rankName(r)], ["Worth", dollars(r.worth)], ["People", String(r.people)], ["Mood", String(r.mood)]]) { const d = el("div"); d.append(el("dt", k), el("dd", v)); nums.append(d); }
  words.append(called, el("h1", headline(r)), el("p", deck(r), "deck"), nums);
  if (won.length) { const b = el("ul", "", "badges"); b.append(...won.map((w) => el("li", w))); words.append(b); }
  front.append(card, words);

  const firstly = el("section", "", "sheet"), marks = el("ol", "", "turns");
  marks.append(...turns(r).map((t) => { const li = el("li"); li.append(el("b", cap(when(Math.max(0, t.season))) + ". "), t.words); return li; }));
  firstly.append(el("h2", "The people, the food and the mood"), el("p", `The dashed line over the people is how many there were roofs for. The dashed line across the mood is ${r.R.grow}: below it nobody new comes.`), el("div", "", "decade"), el("h3", "Where it turned"), marks);

  const purse = el("section", "", "sheet"), more = el("details"), scroll = el("div", "", "scroll"), p = pointsOf(r), end = (list, v) => { const q = list.find((x) => x.season === v.season); return q ? count(q.v) : ""; }, ends = new Map([...r.books, { season: r.seasons - 1, cash: r.cash, debt: r.debt }].map((b) => [b.season, b])), bills = r.by.some((v) => v.costs);
  purse.append(el("h2", "The Company's books"), ...money(r), el("h3", "The till and the debt"), keys(["cash", "Cash in the till"], ["debt", "Money owed"]), el("div", "", "books"));
  scroll.append(table(["Season", "People", "Food", "Mood", "Tax", "Taxes", ...(bills ? ["Bills"] : []), "Cash", "Owed"], r.by.map((v) => [cap(when(v.season)), r.left > 1 && !p.people.some((q) => q.season === v.season) ? "" : v.people, end(p.food, v), end(p.mood, v), cap(RATES[v.rate]), v.part ? "" : r.left > 1 ? about(v.taxes) : dollars(v.taxes), ...(bills ? [v.costs ? about(v.costs, 10) : ""] : []), ends.has(v.season) ? dollars(ends.get(v.season).cash) : "", ends.has(v.season) ? dollars(ends.get(v.season).debt) : ""]), "numbers"));
  more.append(el("summary", "The numbers as a table"), el("p", `Food is to the nearest 27 and the mood to within 3. Bills are worked out from the buildings, the hands and the debt, and are near; a new hand's first wage and the mending are paid at once and are not in them. Cash is to the nearest $200, and to the nearest $3,000 above $6,400. Debt is to the nearest $400. That is so they fit in the code on the television. The last line is exact, and so are the sums above.`, "small"), scroll);
  if (r.left) more.append(el("p", `So much happened on this island that the food is given every ${r.left === 5 ? "year" : "second season"} and the till every second year${r.left > 1 ? ", the mood every " + (r.left === 5 ? "year" : "second season") + " and the people every year" : ""}.`, "small"));
  purse.append(more);

  const last = el("section", "", "sheet look"), { good, look } = notes(r), list = (items) => { const u = el("ul"); u.append(...items.map((t) => el("li", t))); return u; };
  last.append(el("h2", "What went well"), list(good), el("h2", "Worth another look"), list(look));

  root.replaceChildren(front, years(r), firstly, gathered(r), storms(r), kinds(r), purse, last, logbook(r));
  resize(root, r);
  const again = el("p", "", "again"), a = el("a", "Play Island");
  a.href = "https://keepers.retroverse.studio/island/";
  again.append(a);
  root.append(again);
}
function resize(root, r) { letters = chart(r, root.querySelector(".card"), root.dataset.called); drawn(root, r); }

export default {
  id: "island", name: "Island", yours: "Your islands",
  parse, key, title: name, draw, resize,
  line: (r) => `${LEVELS[r.level]} level. ${ended(r)}, worth ${dollars(r.worth)}`,
  sorts: [{ key: "worth", label: "Worth most", get: (r) => -r.worth }, { key: "people", label: "Most people", get: (r) => -r.people }, { key: "seasons", label: "Served longest", get: (r) => -r.seasons }],
  filters: [{ key: "level", label: "Level", get: (r) => LEVELS[r.level] }, { key: "over", label: "Ending", get: (r) => ["Recalled", "Served", "Resigned", "Sent home"][r.over] }],
  bests(all) {
    const rich = most(all, (v) => v.report.worth), big = most(all, (v) => v.report.people), glad = most(all, (v) => v.report.mood);
    return [["Worth most", dollars(rich.report.worth), rich.name], ["Most people", String(big.report.people), big.name], ["Best mood", String(glad.report.mood), glad.name]];
  },
};
