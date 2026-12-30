// Paddock's report: a county park's poster and the keeper's day book. The five pens as the cartridge stacks them, with the seasons along them.
import { parse, key, rank, rankName, badges, full, fair, resale, CLOSED, OPEN, SHUT, SOLD, PENS, NONE, BUILT, BOUGHT, LEFT, DIED, FENCE, ESCAPE, NAME, PRICE, DRAW } from "./link.js";
import ART from "./animals.js";
import { el, s, text, table, count, and } from "../draw.js";

const SEASONS = ["spring", "summer", "autumn", "winter"], LEVELS = ["Easy", "Normal", "Hard"], ALL = 40;
const FENCES = ["wire", "timber", "steel"], ORD = ["first", "second", "third", "fourth", "fifth"];
const year = (n) => 1925 + Math.floor(n / 4), when = (n) => `${SEASONS[n % 4]} ${year(n)}`, cap = (w) => w[0].toUpperCase() + w.slice(1);
const dollars = (n) => (n < 0 ? "-$" : "$") + count(Math.abs(n)), about = (n, to = 100) => dollars(Math.round(n / to) * to);
const many = (n, one, more = one + "s") => `${count(n)} ${n === 1 ? one : more}`, num = (n) => ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"][n] ?? count(n);
const beast = (r, kind) => r.R.animals[kind][NAME].toLowerCase(), an = (w) => (/^[aeiou]/.test(w) ? "an " : "a ") + w;
const sum = (list, get) => list.reduce((t, v) => t + get(v), 0), most = (list, get) => list.reduce((a, b) => (get(b) > get(a) ? b : a));
const share = (v) => (v < 1 / 32 ? "hardly ever" : v >= 15 / 32 ? "about half the time or more" : `about one day in ${Math.round(1 / (v + 1 / 64))}`);
const ended = (r) => [`Closed in ${when(r.seasons - 1)}`, "Still open", `Shut by the county in ${when(r.seasons - 1)}`, `Sold in ${when(r.seasons - 1)}`][r.over];
const name = (r) => [`The park that closed in ${when(r.seasons - 1)}`, `A park worth ${dollars(r.worth)}`, `The park the county shut in ${year(r.seasons - 1)}`, `The park sold in ${when(r.seasons - 1)}`][r.over];

function animal(kind, cls = "beast") {        // as the cartridge draws it: eight dots across, each twice as wide as it is high
  const art = ART[kind], g = s("svg", { viewBox: `0 0 16 ${art.length}`, class: `${cls} k${kind}`, "aria-hidden": "true", "shape-rendering": "crispEdges" });
  g.append(s("path", { d: dots(kind, 0, 0, 1) }));
  return g;
}
const dots = (kind, x, y, u) => ART[kind].flatMap((row, j) => [...row].map((c, i) => (c === "X" ? `M${x + i * 2 * u} ${y + j * u}h${2 * u}v${u}h${-2 * u}z` : ""))).join("");

// ---------------------------------------------------------------- the poster
function headline(r) {
  if (r.over === SHUT) return "Shut by order of the county";
  if (r.over === CLOSED) return `The gates close in ${year(r.seasons - 1)}`;
  if (r.over === SOLD) return `Sold in ${when(r.seasons - 1)}`;
  return full(r) ? "Five pens, five animals, still open" : r.worth < 0 ? "Still open, and in the red" : "Still open after ten years";
}
function deck(r) {
  const top = most(r.by, (v) => v.took), L = r.R.levels[r.level], head = `The park took about ${about(r.total, 1000)} at the gate and the stalls in ${many(r.seasons, "season")}. Its best was ${when(top.season)}, with ${about(top.took)}.`;
  const owed = r.debt ? `${dollars(r.debt)} owed` : "nothing owed";
  if (r.over === CLOSED) return `${head} It closed with ${dollars(r.debt)} owed. The bank's limit is ${dollars(L.credit)}.`;
  if (r.over === SHUT) return `${head} The county shut it when a ${ORD[r.hurt - 1]} visitor was hurt.`;
  return `${head} ${r.over === SOLD ? "The keeper sold up" : "It ended"} with ${dollars(r.cash)} in the till and ${owed}.`;
}

// ---------------------------------------------------------------- the charts: a place for each of the forty seasons, so parks can be held side by side
function frame(box, H, label, { left = 62, top = 24, below = 24 } = {}) {
  const W = Math.max(300, Math.min(900, box.clientWidth || 860)), L = left, R = 4, foot = top + H, slot = (W - L - R) / ALL, x = (n) => L + slot * n, g = s("svg", { viewBox: `0 0 ${W} ${foot + below}`, class: "chart", role: "img", "aria-label": label });
  for (let y = 0; y < 10; y++) { if (y) g.append(s("line", { x1: x(4 * y), x2: x(4 * y), y1: top - 6, y2: foot, class: "year" })); g.append(text(x(4 * y + 2), foot + 17, W < 560 ? `’${25 + y}` : 1925 + y, { "text-anchor": "middle" })); }
  return { g, W, L, R, T: top, H, foot, slot, x };
}
const grid = (f, max) => [0, max / 2, max].forEach((v) => { const y = f.foot - v / max * f.H; f.g.append(s("line", { x1: f.L, x2: f.W - f.R, y1: y, y2: y, class: v ? "grid" : "base" }), text(f.L - 7, y + 4, dollars(v), { "text-anchor": "end" })); });
function ending(f, r, top = f.T - 6) {
  if (r.over === OPEN) return;
  const x = f.x(r.seasons), late = r.seasons > 30;
  f.g.append(s("line", { x1: x, x2: x, y1: top, y2: f.foot, class: "shut" }), text(x + (late ? -5 : 5), f.T + 8, ["Closed", "", "Shut", "Sold"][r.over], { "text-anchor": late ? "end" : "start", class: "strong halo" }));
}
function hover(box, f, r, lines) {
  const tip = el("div", "", "tip"), wrap = el("div", "", "plot"), hair = s("line", { y1: f.T, y2: f.foot, class: "hair", visibility: "hidden" });
  tip.hidden = true;
  f.g.append(hair);
  const over = (e) => {
    const b = f.g.getBoundingClientRect(), n = Math.floor(((e.clientX - b.left) * f.W / b.width - f.L) / f.slot), v = r.by[n];
    tip.hidden = !v; hair.setAttribute("visibility", v ? "visible" : "hidden");
    if (!v) return;
    for (const k of ["x1", "x2"]) hair.setAttribute(k, f.x(n + .5));
    tip.replaceChildren(el("b", cap(when(n))), ...lines(v).filter(Boolean).map((t) => el("span", t)));
    tip.style.left = Math.max(0, Math.min(b.width - 200, f.x(n + .5) * b.width / f.W + (n > 19 ? -212 : 12))) + "px";
  };
  f.g.addEventListener("pointermove", over); f.g.addEventListener("pointerdown", over);
  f.g.addEventListener("pointerleave", () => { tip.hidden = true; hair.setAttribute("visibility", "hidden"); });
  wrap.append(f.g, tip); box.replaceChildren(wrap);
}
const people = (n) => `${num(n)} ${n === 1 ? "visitor was" : "visitors were"}`;
const said = (r, e) => (e.what === BUILT ? `Pen ${e.pen + 1} built` : e.what === FENCE ? `Pen ${e.pen + 1}: ${FENCES[e.grade]} fence` : `${cap(beast(r, e.kind))} ${{ [BOUGHT]: "bought", [LEFT]: "sold", [DIED]: "died", [ESCAPE]: "got out" }[e.what]}`);
function pens(r, box) {
  const H = 62, f = frame(box, H * PENS, "The five pens, one above the other, season by season: which animal stood in each, its fence, and when one got out. The day book below says the same in words.", { left: 26, top: 6 }), small = f.W < 560, end = r.seasons;
  for (let p = 0; p < PENS; p++) {
    const y = f.T + H * p, pen = r.pens[p], built = pen.built;
    f.g.append(text(8, y + H / 2 + 6, p + 1, { class: "strong" }), s("rect", { x: f.x(0), y: y + 3, width: f.x(ALL) - f.x(0), height: H - 6, class: "field" }));
    if (r.start) f.g.append(s("rect", { x: f.x(0), y: y + 3, width: f.x(r.start) - f.x(0), height: H - 6, class: "lost" }));
    if (!p && r.start > 9) f.g.append(text(f.x(0) + 8, y + H / 2 + 5, "Not in the code"));
    if (built === null) continue;
    f.g.append(s("rect", { x: f.x(built), y: y + 3, width: f.x(end) - f.x(built), height: H - 6, class: `ground g${p}` }));
    for (const v of r.stays.filter((q) => q.pen === p)) {
      const a = f.x(v.from) + (v.bought === null ? 0 : f.slot * .3), b = Math.max(a + 3, v.to === null ? f.x(end) : f.x(v.to) + f.slot * .3), wide = b - a, u = 1.5, lines = ART[v.kind].length;
      f.g.append(s("rect", { x: a, y: y + H - 17, width: wide, height: 7, class: `stay k${v.kind}` }));
      if (wide > 28) f.g.append(s("path", { d: dots(v.kind, a + 3, y + H - 19 - lines * u, u), class: `k${v.kind}` }));
      if (wide > (small ? 118 : 128)) f.g.append(text(a + 33, y + H - 24, cap(beast(r, v.kind)), { class: "who" }));
      if (v.how === DIED) f.g.append(s("path", { d: `M${b - 5} ${y + H - 18.5}l9 9m0 -9l-9 9`, class: "died" }));
    }
    if (r.left < 2) [built, ...pen.fences].forEach((from, grade, all) => { const to = all[grade + 1] ?? end; for (let k = 0; k <= grade; k++) f.g.append(s("line", { x1: f.x(from) + (grade ? f.slot * .5 : 0), x2: f.x(to) + (all[grade + 1] ? f.slot * .5 : 0), y1: y + 7 + k * 3.5, y2: y + 7 + k * 3.5, class: "rail" })); });
    const outs = r.events.filter((e) => e.what === ESCAPE && e.pen === p);
    for (const n of new Set(outs.map((e) => e.season))) { const here = outs.filter((e) => e.season === n), x = f.x(n + .5); f.g.append(s("path", { d: `M${x} ${y + 3}l7 12h-14z`, class: "flag", transform: `rotate(180 ${x} ${y + 10})` })); if (here.length > 1) f.g.append(text(x, y + 28, here.length, { "text-anchor": "middle", class: "strong halo" })); }
  }
  ending(f, r, f.T);
  hover(box, f, r, (v) => (v.known ? [...r.events.filter((e) => e.season === v.season).map((e) => said(r, e)), v.count ? `${many(v.count, "animal")} at the season's end` : "No animal at the season's end"] : ["Too long ago: not in the code"]));
}
const TOPS = [2000, 4000, 6000, 10000, 16000, 20000, 30000, 40000];
function takings(r, box) {
  const max = TOPS.find((t) => t >= Math.max(...r.by.map((v) => Math.max(v.took, v.costs || 0)))), f = frame(box, 200, "Takings season by season, with the bills as a line. The table below has the numbers."), y = (v) => f.foot - v / max * f.H, bar = Math.min(17, f.slot - 2);
  grid(f, max);
  for (const v of r.by) { const h = f.foot - y(v.took), c = Math.min(3, h, bar / 2); if (h) f.g.append(s("path", { d: `M${f.x(v.season + .5) - bar / 2} ${f.foot}v${-(h - c)}q0 ${-c} ${c} ${-c}h${bar - 2 * c}q${c} 0 ${c} ${c}v${h - c}z`, class: `bar${v.part ? " part" : ""}` })); }
  const bills = r.by.filter((v) => v.costs);
  if (bills.length) f.g.append(s("path", { class: "bills", d: bills.map((v, i) => `${i ? "L" : "M"}${f.x(v.season)} ${y(v.costs)}H${f.x(v.season + 1)}`).join("") }));
  ending(f, r);
  hover(box, f, r, (v) => [v.part ? "Part of a season" : "", `Took about ${dollars(v.took)}`, v.costs ? `Bills about ${dollars(v.costs)}` : ""]);
}
const FULL = (R) => R.animals.reduce((t, a) => t + a[DRAW], 0) - Math.min(...R.animals.map((a) => a[DRAW]));      // the five best
function crowd(r, box) {
  const { R } = r, all = R.levels[r.level].year.flatMap((y) => R.seasons.map((v) => v * y)), max = Math.max(...all), best = FULL(R), f = frame(box, 84, "The visitors a full park could draw each season, and how many of them these animals could."), bar = Math.min(17, f.slot - 2), H = (v) => v / max * f.H;
  f.g.append(s("line", { x1: f.L, x2: f.W - f.R, y1: f.foot, y2: f.foot, class: "base" }));
  all.forEach((v, n) => f.g.append(s("rect", { x: f.x(n + .5) - bar / 2, y: f.foot - H(v), width: bar, height: H(v), class: "about" })));
  for (const v of r.by) if (v.known) { const h = H(all[v.season] * v.draw / best); f.g.append(s("rect", { x: f.x(v.season + .5) - bar / 2, y: f.foot - h, width: bar, height: h, class: "drew" })); }
  hover(box, f, r, (v) => (v.known ? [`The animals' draw: ${v.draw} of ${best}`, `A fair ticket: ${dollars(fair(R, v.draw))}`] : ["Too long ago: not in the code"]));
}
function books(r, box) {
  const L = r.R.levels[r.level], pts = [{ season: -1, cash: L.cash, debt: r.R.debt }, ...r.books, { season: r.seasons - 1, cash: r.cash, debt: r.debt }], max = [12000, 20000, 40000, 60000, 80000, 100000].find((t) => t >= Math.max(L.credit, ...pts.map((p) => Math.max(p.cash, p.debt)))) || 100000;
  const f = frame(box, 140, "Cash in the till and money owed, year by year. The table below has the numbers."), y = (v) => f.foot - v / max * f.H;
  grid(f, max);
  f.g.append(s("line", { x1: f.L, x2: f.W - f.R, y1: y(L.credit), y2: y(L.credit), class: "limit" }), text(f.L + 6, y(L.credit) - 6, `The bank's limit: ${dollars(L.credit)}`, { class: "halo" }));
  for (const k of ["debt", "cash"]) f.g.append(s("path", { class: `line ${k}`, d: pts.map((p, i) => `${i ? "L" : "M"}${f.x(p.season + 1)} ${y(p[k])}`).join("") }), ...pts.map((p) => s("circle", { cx: f.x(p.season + 1), cy: y(p[k]), r: 4, class: `dot ${k}` })));
  box.replaceChildren(f.g);
}
const drawn = (root, r) => { for (const [cls, fn] of [["pens", pens], ["takings", takings], ["crowd", crowd], ["books", books]]) fn(r, root.querySelector(`.${cls}`)); };
const keys = (...list) => { const p = el("p", "", "key"); p.append(...list.map(([cls, words]) => { const k = el("span", words); k.prepend(el("i", "", cls)); return k; })); return p; };

// ---------------------------------------------------------------- the animals: what each brought in, and what it cost
function animals(r) {
  const box = el("section", "", "sheet animals"), list = el("ol"), told = r.stays;
  box.append(el("h2", "What each animal brought in"));
  if (!told.length) { box.append(el("p", "The code had no room to say which animals came and went.")); return box; }
  box.append(el("p", "An animal's part of the takings is worked out from its draw, and its feed from its appetite and what the park spent, so both are near and not exact. Its keep is its feed and its hands' wages. What is left is its part, less its price and its keep, with half the price back at the end."));
  const top = Math.max(1000, ...told.map((v) => v.took)), head = el("div", "", "row head");
  head.append(el("span", ""), el("span", "Animal"), el("span", ""), el("span", "Its part"), el("span", "Keep"), el("span", "Price"), el("span", "Left"));
  for (const v of told) {
    const li = el("li", "", "row"), who = el("span", "", "name"), bars = el("span", "", "bars"), cell = (label, words, cls = "") => { const c = el("span", words, `n ${cls}`); c.dataset.label = label; return c; };
    const until = v.to === null ? (r.over === OPEN ? "the end" : when(r.seasons - 1)) : `${when(v.to)}, ${v.how === DIED ? "died" : "sold"}`;
    who.append(el("b", cap(beast(r, v.kind))), el("small", `Pen ${v.pen + 1}, ${v.bought === null && !r.start ? "there at the start" : when(v.from)} to ${until}`));
    for (const [cls, n] of [[`k${v.kind}`, v.took], ["paid", v.wages + v.feed]]) { const i = el("i", "", cls); i.style.width = `${Math.min(100, n / top * 100)}%`; bars.append(i); }
    bars.setAttribute("aria-hidden", "true");
    li.append(animal(v.kind), who, bars, cell("Its part", about(v.took)), cell("Keep", about(v.wages + v.feed)), cell("Price", v.paid ? dollars(v.paid) : "$0"), cell("Left", about(v.made), v.made < 0 ? "made loss" : "made"));
    list.append(li);
  }
  box.append(head, list);
  return box;
}

// ---------------------------------------------------------------- when they got out
const DID = ["Stayed open", "Cleared the path", "Called the wardens", "Never answered"];
function escapes(r) {
  const box = el("section", "", "sheet escapes"), list = r.events.filter((e) => e.what === ESCAPE), scroll = el("div", "", "scroll"), any = list.some((e) => e.hurt);
  box.append(el("h2", "When they got out"));
  if (!r.escapes) { box.append(el("p", "No animal ever got out.")); return box; }
  if (list.length < r.escapes) box.append(el("p", `Animals got out ${r.escapes === 127 ? "127 times or more" : many(r.escapes, "time")}. The code had room for ${list.length ? `the last ${list.length}` : "none of them"}.`));
  if (list.length) { scroll.append(table(["Season", "Animal", "What you did", "Out for", ...(any ? ["Hurt"] : [])], list.map((e) => [cap(when(e.season)), `${cap(beast(r, e.kind))}, pen ${e.pen + 1}`, DID[e.answer], e.out ? (e.out === 7 ? "7 weeks or more" : many(e.out, "week")) : "Under a week", ...(any ? [e.hurt || ""] : [])]), "outs")); box.append(scroll); }
  return box;
}

// ---------------------------------------------------------------- the day book: a line or two for each year
function diary(r) {
  const box = el("section", "", "sheet diary"), list = el("dl"), at = new Map([...r.books, { season: r.seasons - 1, name: r.name }].map((b) => [Math.floor(b.season / 4), b.name]));
  box.append(el("h2", "The day book"));
  r.years.forEach((y, i) => {
    const mine = r.by.filter((v) => Math.floor(v.season / 4) === i), out = [];
    for (const v of mine) {
      const ev = r.events.filter((e) => e.season === v.season); if (!ev.length) continue;
      const w = [], built = ev.filter((e) => e.what === BUILT), got = ev.filter((e) => e.what === BOUGHT), sold = ev.filter((e) => e.what === LEFT), died = ev.filter((e) => e.what === DIED), fence = ev.filter((e) => e.what === FENCE), esc = ev.filter((e) => e.what === ESCAPE);
      if (built.length) w.push(`built ${built.length > 1 ? "pens" : "pen"} ${and(built.map((e) => e.pen + 1))}`);
      if (sold.length) w.push(`sold ${and(sold.map((e) => `the ${beast(r, e.kind)}`))}`);
      if (got.length) w.push(`bought ${and(got.map((e) => an(beast(r, e.kind))))}`);
      if (fence.length) w.push(`put up ${and(FENCES.map((n, g) => [n, fence.filter((e) => e.grade === g).map((e) => e.pen + 1).sort()]).filter(([, p]) => p.length).map(([n, p]) => `${n} round ${p.length > 1 ? "pens" : "pen"} ${and(p)}`))}`);
      const S = cap(SEASONS[v.season % 4]);
      if (w.length) out.push(`${S}: ${and(w)}.`);
      if (esc.length === 1) out.push(`${w.length ? "The" : `${S}: the`} ${beast(r, esc[0].kind)} got out${esc[0].hurt ? `, and ${people(esc[0].hurt)} hurt` : ""}.`);
      else if (esc.length) { const hurt = sum(esc, (e) => e.hurt); out.push(`${w.length ? "Animals" : `${S}: animals`} got out ${esc.length === 2 ? "twice" : num(esc.length) + " times"}${hurt ? `, and ${people(hurt)} hurt` : ""}.`); }
      if (died.length) out.push(`${w.length || esc.length ? "The" : `${S}: the`} ${and(died.map((e) => beast(r, e.kind)))} died.`);
    }
    if (mine.every((v) => !v.known)) out.push("Too long ago to fit in the code.");
    else if (!out.length) out.push("Nothing built, bought or lost.");
    const tail = [`took ${about(sum(mine, (v) => v.took))}`]; if (at.has(i)) tail.push(`name ${at.get(i)}${at.get(i) === 248 ? " or more" : ""}`);
    const dd = el("dd", out.join(" ") + " "); dd.append(el("small", cap(tail.join(", ")) + "."));
    list.append(el("dt", 1925 + i), dd);
  });
  box.append(list);
  return box;
}

// ---------------------------------------------------------------- how it was kept
function gauges(r) {
  const known = r.by.filter((v) => v.known), w = r.years.map((_, y) => Math.max(1, sum(known.filter((v) => Math.floor(v.season / 4) === y), (v) => v.count))), over = (get) => sum(r.years, (v) => get(v) * w[r.years.indexOf(v)]) / sum(w, (v) => v), clip = (v) => Math.max(0, Math.min(1, v));
  const hungry = over((v) => v.hungry), weak = over((v) => v.weak), filled = known.length ? sum(known, (v) => v.count) / (known.length * PENS) : 0, weeks = r.seasons * 13, wrong = sum(r.years, (v) => v.dear + v.cheap), top = r.R.worth.at(-1);
  return [["Worth", clip(r.worth / top), `${dollars(r.worth)}. Full is ${dollars(top)}`],
    ["Good name", r.name / 255, `${r.name}. Full is 255`],
    ["Pens in use", filled, `${Math.round(filled * 5 * 10) / 10} of five, on average`],
    ["Feeding", clip(1 - hungry * 2), `Animals went hungry ${share(hungry)}`],
    ["Fences", clip(1 - weak * 2), `Fences were weak ${share(weak)}`],
    ["Ticket", clip(1 - wrong / weeks), wrong ? `Not at the fair price for about ${Math.min(weeks, wrong)} of ${weeks} weeks` : "At the fair price nearly all the time"]];
}
function kept(r) {
  const box = el("section", "", "sheet kept"), list = el("ul", "", "gauges"), flow = el("div", "", "flow"), all = money(r);
  for (const [word, v, say] of gauges(r)) { const li = el("li"), bar = el("span", "", "gauge"), i = el("i"); i.style.width = `${Math.max(1, v * 100)}%`; bar.append(i); bar.setAttribute("aria-hidden", "true"); li.append(el("b", word), bar, el("span", say)); list.append(li); }
  box.append(el("h2", "How it was kept"), list);
  if (all) { for (const [way, head] of [["in", "Money in"], ["out", "Money out"]]) { const d = el("div"); d.append(el("h3", head), table(["", ""], all.filter((v) => v[2] === way).map(([a, b]) => [a, b]), "sums")); flow.append(d); } box.append(flow); }
  return box;
}
function money(r) {
  if (r.start) return null;
  const L = r.R.levels[r.level], whole = r.by.filter((v) => !v.part), get = (k) => sum(whole, (v) => v[k]), say = (v) => `about ${about(v)}`;
  const rows = [["The gate and the stalls", say(r.total), "in"], ["Animals sold", dollars(sum(r.stays.filter((v) => v.how === LEFT), (v) => v.back)), "in"], ["The cash you began with", dollars(L.cash), "in"],
    ["Animals bought", dollars(sum(r.stays, (v) => v.paid)), "out"], ["Hands' wages", dollars(get("wages")), "out"], ["Rates on the park", dollars(get("rates")), "out"], ["Pens built, and their upkeep", dollars(get("upkeep") + sum(r.R.pens.slice(0, r.end.built), (v) => v)), "out"], ["Interest", say(get("interest")), "out"]];
  if (r.left < 2) rows.push(["Better fences", dollars(sum(r.events.filter((e) => e.what === FENCE), (e) => r.R.fences[e.grade][2])), "out"]);
  if (r.daily !== null) rows.push(["Feed, mending and the vet", say(r.daily), "out"]);
  const calls = r.events.filter((e) => e.what === ESCAPE && e.answer === 2).length;
  if (calls) rows.push(["Wardens", `up to ${dollars(calls * r.R.wardens)}`, "out"]);
  return rows;
}

// ---------------------------------------------------------------- what went well, and what to look at again, from the numbers and the rules
export function notes(r) {
  const good = [], look = [], { R } = r, L = R.levels[r.level], known = r.by.filter((v) => v.known), fullAt = known.find((v) => v.count === PENS), top = R.worth.at(-1), X = R.animals.length - 1, outs = r.events.filter((e) => e.what === ESCAPE), last = r.by.at(-1), worst = (get) => most(r.years.map((v, y) => ({ v: get(v), y })), (o) => o.v);
  if (fullAt && !r.start) good.push(`All five pens had an animal by ${when(fullAt.season)}${fullAt.season < 20 ? ", while the crowds were still growing" : ""}.`);
  if (rank(r) === 4) good.push(`Ten years, a full park, and worth over ${dollars(top)}. There is no higher rank.`);
  const star = known.find((v) => v.kinds.includes(X) && fair(R, v.draw) === 3);
  if (star) good.push(`${star.season > r.start ? "From" : "By"} ${when(star.season)} the animals were worth a $3 ticket. Only a park with the tyrannosaur and most of the others can ask it.`);
  if (r.name >= 240) good.push(`The park's name was ${r.name} at the end${r.name < 255 ? ", near" : ":"} the best there is.`);
  if (!r.escapes && r.seasons > 7) good.push("No animal ever got out.");
  if (!r.short) good.push("The till paid every season's costs in full.");
  if (r.debt === 0) good.push("The whole loan was paid back.");
  if (r.over === SOLD && r.seasons > 14 && r.seasons < 22) good.push("It was sold near the top, before the crowds stopped coming.");
  if (!good.length) good.push(`The gates stayed open for ${many(r.seasons, "season")}.`);

  if (r.over === CLOSED) { const back = r.end.kinds.map((k) => (k === NONE ? 0 : resale(R, k))), herd = sum(back, (v) => v), over = r.debt - L.credit; look.push(`It closed ${dollars(r.debt - L.credit)} over the bank's limit${herd ? `, with animals in the pens that would have sold for ${dollars(herd)}` : ""}. ${Math.max(...back) >= over ? "Selling one before the season ended would have kept the gates open a while longer." : herd >= over ? "Selling some of them before the season ended would have kept the gates open a while longer." : ""}`.trim()); }
  if (r.over === SHUT) look.push(`${cap(num(r.hurt))} visitors hurt, and on this level the county shuts the park. Clearing the path or calling the wardens stops any more being hurt.`);
  const open = outs.filter((e) => e.answer === 0 && e.hurt);
  if (open.length && r.over !== SHUT) look.push(`${cap(people(sum(open, (e) => e.hurt)))} hurt while the park stayed open with an animal out. Each costs $300 and 24 of the park's name.`);
  if (!r.start && r.seasons > 19) {
    const by = known.filter((v) => v.season >= 12 && v.season < 36), empty = by.length ? PENS - sum(by, (v) => v.count) / by.length : 0;
    if (empty >= .8) look.push(`From 1928 on, ${empty >= 1.5 ? `about ${num(Math.round(empty))} of the five pens` : "about one pen in five"} had no animal in ${empty >= 1.5 ? "them" : "it"}. Any four animals earn the $2 ticket, and every animal adds to the stalls, so an empty pen usually costs more than it saves.`);
    const thin = r.stays.filter((v) => v.how === LEFT && v.to >= 16 && v.to < 32 && !r.stays.some((q) => q.bought === v.to && q.pen === v.pen));
    if (thin.length > 1) look.push(`${cap(num(thin.length))} animals were sold off around the slump and not replaced at once. Fewer people came, but a full park could still have asked them for the dearer ticket.`);
  }
  if (r.over === OPEN && full(r) && !r.end.kinds.includes(X)) look.push("The five animals at the end did not include the tyrannosaur. It draws half as many again as any other, and brings the $3 ticket." + (r.level === 2 ? " On this level it is only for a keeper who is never behind with the feeding and the fences." : ""));
  const cheap = sum(r.years, (v) => v.cheap), dear = sum(r.years, (v) => v.dear), hungry = worst((v) => v.hungry), weak = worst((v) => v.weak);
  if (cheap >= 16) look.push(`The ticket was below the fair price for about ${cheap} weeks. Look at FAIR in the books whenever an animal arrives.`);
  if (dear >= 16) look.push(`The ticket was above the fair price for about ${dear} weeks. Each of those weeks takes 2 off the park's name.`);
  if (hungry.v >= .125) look.push(`In ${1925 + hungry.y} the animals went hungry ${share(hungry.v)}. A hungry animal draws a quarter fewer people and wears its fence twice as fast. Feed on the way past, before the post turns grey.`);
  if (weak.v >= .09) look.push(`In ${1925 + weak.y} the fences were weak enough to give way ${share(weak.v)}. Mend all the fences each time you are out at that end.`);
  const died = r.events.filter((e) => e.what === DIED);
  if (died.length) look.push(`${cap(and([...new Set(died.map((e) => `the ${beast(r, e.kind)}`))]))} died${died.length > 1 ? `, ${num(died.length)} animals in all` : ""}. The vet costs $${R.vet}, and an animal left sick for more than four weeks is lost.`);
  if (r.short > r.seasons / 5) look.push(`The till could not pay all the costs in ${r.short} of ${r.seasons} seasons, the first of them ${when(r.first - 1)}. What it cannot pay goes on the loan.`);
  if (outs.length > 5) { const f = most([...new Set(outs.map((e) => e.pen))].map((p) => ({ p, n: outs.filter((e) => e.pen === p).length })), (v) => v.n); if (f.n > 3) look.push(`Pen ${f.p + 1} was broken out of ${num(f.n)} times. After a catch the fence is only roped shut, so mend it at once.`); }
  if (!look.length) look.push(r.level < 2 ? "Little to put right. Try the next level up." : "Little to put right.");
  return { good, look: look.slice(0, 6), last };
}
const leftOut = (r) => (r.left ? `So much happened in this park that not all of it fits in one code. The till, the loan and the name are given every second year${r.left > 1 ? ", and the better fences are not told" : ""}${r.left > 2 && r.start < r.seasons ? `. What happened before ${when(r.start)} is not told` : r.left > 2 ? ", nor what came and went" : ""}.` : "");

// ---------------------------------------------------------------- the whole report
function draw(root, r, o) {
  const front = el("section", "", "poster"), field = document.createElement("input"), called = el("p", "", "named"), printed = el("span", o.name || "", "printed"), herd = el("div", "", "herd");
  Object.assign(field, { value: o.name, maxLength: o.most, placeholder: "Name your park", autocomplete: "off", spellcheck: false });
  field.setAttribute("aria-label", "The park's name");
  field.oninput = () => { printed.textContent = field.value.trim(); o.rename(field.value); };
  called.append(field, printed);
  herd.append(...r.end.kinds.filter((k) => k !== NONE).map((k) => animal(k)));
  if (!herd.children.length) herd.append(el("span", "No animals left"));
  const nums = el("dl", "", "nums"), won = badges(r);
  for (const [k, v] of [["Rank", rankName(r)], ["Worth", dollars(r.worth)], ["Seasons open", r.seasons]]) { const d = el("div"); d.append(el("dt", k), el("dd", v)); nums.append(d); }
  front.append(called, el("h1", headline(r)), herd, el("p", deck(r), "deck"), nums);
  if (won.length) { const b = el("ul", "", "badges"); b.append(...won.map((w) => el("li", w))); front.append(b); }

  const five = el("section", "", "sheet");
  five.append(el("h2", "The five pens"), keys(...(r.left < 2 ? [["rails", "One rail for wire, two for timber, three for steel"]] : []), ["flag", "An animal got out"], ...(r.stays.some((v) => v.how === DIED) ? [["cross", "An animal died"]] : [])), el("div", "", "pens"));
  if (leftOut(r)) five.append(el("p", leftOut(r), "small"));

  const seasons = el("section", "", "sheet"), more = el("details"), scroll = el("div", "", "scroll"), at = new Map([...r.books, { season: r.seasons - 1, cash: r.cash, debt: r.debt }].map((b) => [b.season, b]));
  seasons.append(el("h2", "The gate and the stalls"), keys(["took", "Takings"], ["bills", "Rates, wages, upkeep and interest"]), el("div", "", "takings"),
    el("h3", "The crowd"), el("p", "The pale part is what the five best animals could have drawn, as the years were good and bad. The dark part is what yours could."), keys(["about", "A full park"], ["drew", "Your animals"]), el("div", "", "crowd"),
    el("h3", "The till and the loan"), keys(["cash", "Cash in the till"], ["debt", "Money owed"]), el("div", "", "books"));
  scroll.append(table(["Season", "Took", "Bills", "Cash", "Owed", "Animals", "Draw"], r.by.map((v) => [cap(when(v.season)), dollars(v.took), v.costs ? dollars(v.costs) : "", at.has(v.season) ? dollars(at.get(v.season).cash) : "", at.has(v.season) ? dollars(at.get(v.season).debt) : "", v.known ? v.count : "", v.known ? v.draw : ""]), "numbers"));
  more.append(el("summary", "The numbers as a table"), el("p", "Takings are to the nearest $100, and to the nearest $500 above $6,400. Cash is to the nearest $100, and to the nearest $1,500 above $6,400. Debt is to the nearest $400. That is so they fit in the code on the television. The last line is exact for cash and debt.", "small"), scroll);
  seasons.append(more);

  const last = el("section", "", "sheet look"), { good, look } = notes(r), list = (items) => { const u = el("ul"); u.append(...items.map((t) => el("li", t))); return u; };
  last.append(el("h2", "What went well"), list(good), el("h2", "Worth another look"), list(look));

  root.replaceChildren(front, five, seasons, animals(r), escapes(r), kept(r), last, diary(r));
  drawn(root, r);
  const again = el("p", "", "again"), a = el("a", "Play Paddock");
  a.href = "https://keepers.retroverse.studio/paddock/";
  again.append(a);
  root.append(again);
}

export default {
  id: "paddock", name: "Paddock", yours: "Your parks",
  parse, key, title: name, draw, resize: drawn,
  line: (r) => `${LEVELS[r.level]} level. ${ended(r)}, worth ${dollars(r.worth)}`,
  sorts: [{ key: "worth", label: "Worth most", get: (r) => -r.worth }, { key: "seasons", label: "Open longest", get: (r) => -r.seasons }, { key: "escapes", label: "Fewest escapes", get: (r) => r.escapes }],
  filters: [{ key: "level", label: "Level", get: (r) => LEVELS[r.level] }, { key: "over", label: "Ending", get: (r) => ["Closed", "Still open", "Shut by the county", "Sold"][r.over] }],
  bests(all) {
    const rich = most(all, (v) => v.report.worth), took = most(all, (v) => v.report.total), whole = all.filter((v) => v.report.over === OPEN), out = [["Worth most", dollars(rich.report.worth), rich.name], ["Took most", `About ${about(took.report.total, 1000)}`, took.name]];
    if (whole.length) { const safe = most(whole, (v) => -v.report.escapes); out.push(["Fewest escapes in ten years", safe.report.escapes ? count(safe.report.escapes) : "None", safe.name]); }
    return out;
  },
};
