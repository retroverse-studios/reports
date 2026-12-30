// Arcade's report: two pages of a trade paper for arcade owners. The arcade's months, what each machine made, and what to look at again.
import { parse, key, pull, rank, badges, CLOSED, OPEN, SOLD, FULL_HOUSE } from "./link.js";
import { el, s, text, table, count, and } from "../draw.js";

const SHORT = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(" "), LONG = "January February March April May June July August September October November December".split(" ");
const LEVELS = ["Easy", "Normal", "Hard"], year = (m) => 1981 + Math.floor(m / 12);
const when = (m) => `${LONG[m % 12]} ${year(m)}`, brief = (m) => `${SHORT[m % 12]} ${year(m)}`;
const dollars = (n) => (n < 0 ? "-$" : "$") + count(Math.abs(n)), tens = (n) => Math.round(n / 100) * 100;
const many = (n, one, more = one + "s") => `${count(n)} ${n === 1 ? one : more}`, title = (w) => w.toLowerCase().replace(/\b[a-z]/g, (c) => c.toUpperCase());
const kind = (r, m) => title(r.R.kinds[m.kind][0]), sum = (list, get) => list.reduce((t, v) => t + get(v), 0), most = (list, get) => list.reduce((a, b) => (get(b) > get(a) ? b : a));
const inTen = (v) => { const n = Math.round(1 / v); return n < 2 ? "more than half the time" : `about one day in ${n}`; };
const ended = (r) => (r.over === CLOSED ? `Closed in ${when(r.months - 1)}` : r.over === SOLD ? `Sold in ${when(r.months - 1)}` : "Still open");
const name = (r) => (r.over === CLOSED ? `The arcade that closed in ${when(r.months - 1)}` : r.over === SOLD ? `The arcade sold in ${when(r.months - 1)}` : `An arcade worth ${dollars(r.worth)}`);

// ---------------------------------------------------------------- the front of the paper
function headline(r) {
  if (r.over === CLOSED) return `Doors close in ${when(r.months - 1)}`;
  if (r.over === SOLD) return r.worth >= 0 ? `Sold up, ${dollars(r.worth)} to the good` : `Sold up, and still owing`;
  return r.worth < 0 ? "Open to the last, and in the red" : r.worth >= 5000 ? "Open to the last, and ahead" : "Open to the last day of 1983";
}
function deck(r) {
  const top = most(r.by, (v) => v.took), limit = r.R.levels[r.level][1];
  const first = `The arcade took about ${dollars(tens(r.total))} in ${many(r.months, "month")}, and its best was ${when(top.month)}, with ${dollars(top.took)}.`;
  if (r.over === CLOSED) return `${first} It closed with ${dollars(r.debt)} owed. The bank's limit is ${dollars(limit)}.`;
  if (r.over === SOLD) return `${first} The owner sold with ${dollars(r.cash)} in the till and ${r.debt ? dollars(r.debt) + " owed" : "nothing owed"}.`;
  return `${first} It ended with ${dollars(r.cash)} in the till and ${r.debt ? dollars(r.debt) + " owed" : "nothing owed"}.`;
}

// ---------------------------------------------------------------- the charts: a column a month, always 36 wide, so arcades can be held side by side
const TOPS = [1000, 2000, 3000, 4000, 6000, 8000, 10000];
function frame(box, H, label, below = 26) {
  const W = Math.max(300, Math.min(900, box.clientWidth || 860)), L = 54, R = 6, T = 26, foot = T + H, slot = (W - L - R) / 36;
  const g = s("svg", { viewBox: `0 0 ${W} ${foot + below}`, class: "chart", role: "img", "aria-label": label }), x = (m) => L + slot * m;
  for (let y = 0; y < 3; y++) { if (y) g.append(s("line", { x1: x(12 * y), x2: x(12 * y), y1: T - 8, y2: foot, class: "year" })); g.append(text(x(12 * y + 6), foot + 18, 1981 + y, { "text-anchor": "middle" })); }
  return { g, W, L, R, T, H, foot, slot, x };
}
const grid = (f, max, show) => [0, max / 2, max].forEach((v) => { const y = f.foot - v / max * f.H; f.g.append(s("line", { x1: f.L, x2: f.W - f.R, y1: y, y2: y, class: v ? "grid" : "base" }), text(f.L - 7, y + 4, show(v), { "text-anchor": "end" })); });
function hover(box, f, r, lines) {
  const tip = el("div", "", "tip"), wrap = el("div", "", "plot"), hair = s("line", { y1: f.T, y2: f.foot, class: "hair", visibility: "hidden" });
  tip.hidden = true;
  f.g.append(hair);
  const over = (e) => {
    const b = f.g.getBoundingClientRect(), m = Math.floor(((e.clientX - b.left) * f.W / b.width - f.L) / f.slot), v = r.by[m];
    tip.hidden = !v;
    hair.setAttribute("visibility", v ? "visible" : "hidden");
    if (!v) return;
    hair.setAttribute("x1", f.x(m + .5)); hair.setAttribute("x2", f.x(m + .5));
    tip.replaceChildren(el("b", when(m)), ...lines(v).map((t) => el("span", t)));
    tip.style.left = Math.max(0, Math.min(b.width - 178, f.x(m + .5) * b.width / f.W + (m > 17 ? -190 : 12))) + "px";
  };
  f.g.addEventListener("pointermove", over);
  f.g.addEventListener("pointerdown", over);
  f.g.addEventListener("pointerleave", () => { tip.hidden = true; hair.setAttribute("visibility", "hidden"); });
  wrap.append(f.g, tip);
  box.replaceChildren(wrap);
}
function takings(r, box) {
  const f = frame(box, 210, "Takings month by month, with the bills as a line. The table below has the numbers."), max = TOPS.find((t) => t >= Math.max(...r.by.map((v) => Math.max(v.took, v.costs)))), y = (v) => f.foot - v / max * f.H, bar = Math.min(18, f.slot - 2);
  grid(f, max, dollars);
  for (const v of r.by) { const h = f.foot - y(v.took), c = Math.min(3, h); if (h) f.g.append(s("path", { d: `M${f.x(v.month + .5) - bar / 2} ${f.foot}v${-(h - c)}q0 ${-c} ${c} ${-c}h${bar - 2 * c}q${c} 0 ${c} ${c}v${h - c}z`, class: v.part ? "bar part" : "bar" })); }
  const bills = r.by.filter((v) => !v.part);
  if (bills.length) f.g.append(s("path", { class: "bills", d: bills.map((v, i) => `${i ? "L" : "M"}${f.x(v.month)} ${y(v.costs)}H${f.x(v.month + 1)}`).join("") }));
  if (r.over !== OPEN) { const at = Math.min(f.x(r.months) + 6, f.W - f.R), end = r.months > 26; f.g.append(s("line", { x1: f.x(r.months), x2: f.x(r.months), y1: f.T - 8, y2: f.foot, class: "shut" }), text(end ? f.x(r.months) - 6 : at, f.T + 4, r.over === CLOSED ? "Closed" : "Sold", { "text-anchor": end ? "end" : "start", class: "strong halo" })); }
  hover(box, f, r, (v) => [v.part ? "Part of a month" : "", `Took about ${dollars(v.took)}`, v.part ? "" : `Bills about ${dollars(v.costs)}`, many(v.machines, "machine")].filter(Boolean));
}
function crowd(r, box) {
  const f = frame(box, 84, "The children about each month, and how many of them the arcade's machines could draw."), max = Math.max(...r.R.demand), y = (v) => f.foot - v / max * f.H, bar = Math.min(18, f.slot - 2);
  f.g.append(s("line", { x1: f.L, x2: f.W - f.R, y1: f.foot, y2: f.foot, class: "base" }));
  r.R.demand.forEach((v, m) => f.g.append(s("rect", { x: f.x(m + .5) - bar / 2, y: y(v), width: bar, height: f.foot - y(v), class: "about" })));
  for (const v of r.by) f.g.append(s("rect", { x: f.x(v.month + .5) - bar / 2, y: y(v.drew), width: bar, height: f.foot - y(v.drew), class: "drew" }));
  hover(box, f, r, (v) => [`Pull above ${r.R.over}, in all: ${v.draw}`, v.draw >= FULL_HOUSE ? "Enough for every child" : `Could draw ${Math.round(v.drew / v.crowd * 100)} in 100`]);
}
function books(r, box) {
  const pts = [{ month: -1, cash: r.R.levels[r.level][0], debt: r.R.debt }, ...r.books.filter((b) => b.month < r.months - 1), { month: r.months - 1, cash: r.cash, debt: r.debt }], limit = r.R.levels[r.level][1];
  const f = frame(box, 150, "Cash in the till and money owed. The table below has the numbers."), max = [10000, 15000, 20000, 30000].find((t) => t >= Math.max(...pts.map((p) => p.cash))) || 30000, y = (v) => f.foot - Math.max(0, v) / max * f.H;
  grid(f, max, dollars);
  f.g.append(s("line", { x1: f.L, x2: f.W - f.R, y1: y(limit), y2: y(limit), class: "limit" }), text(f.L + 6, y(limit) - 6, `The bank's limit: ${dollars(limit)}`, { class: "halo" }));
  for (const k of ["debt", "cash"]) f.g.append(s("path", { class: `line ${k}`, d: pts.map((p, i) => `${i ? "L" : "M"}${f.x(p.month + 1)} ${y(p[k])}`).join("") }), ...pts.map((p) => s("circle", { cx: f.x(p.month + 1), cy: y(p[k]), r: 4, class: `dot ${k}` })));
  box.replaceChildren(f.g);
}
const drawn = (root, r) => { takings(r, root.querySelector(".takings")); crowd(r, root.querySelector(".crowd")); books(r, root.querySelector(".books")); };
const keys = (...list) => { const p = el("p", "", "key"); p.append(...list.map(([cls, words]) => { const k = el("span", words); k.prepend(el("i", "", cls)); return k; })); return p; };

// ---------------------------------------------------------------- the ledger: what each machine cost, took and made
function ledger(r) {
  const box = el("section", "", "sheet ledger"), top = Math.max(...r.machines.map((m) => Math.max(m.took, m.cost)), 1000), list = el("ol");
  box.append(el("h2", "What each machine made"));
  if (!r.machines.length) { box.append(el("p", "No machine was ever bought.")); return box; }
  box.append(el("p", "Made is what a machine took, less its price, its repairs and its power, and with what it would fetch second-hand. What it took is to the nearest $100."), keys(["took", "What it took"], ["paid", "What it cost"]));
  const head = el("div", "", "row head");
  head.append(el("span", "Machine"), el("span", ""), el("span", "Cost"), el("span", "Took"), el("span", "Repairs"), el("span", "Made"));
  for (const m of r.machines) {
    const li = el("li", "", "row"), who = el("span", "", "who"), bars = el("span", "", "bars"), made = Math.round(m.made / 50) * 50;
    who.append(el("b", kind(r, m)), el("small", `${brief(m.month)} to ${m.sold === null ? (r.over === OPEN ? "the end" : brief(r.months - 1)) : brief(m.sold) + ", sold"}${m.dear ? ", at 50c" : ""}`));
    for (const [cls, v] of [["took", m.took], ["paid", m.cost]]) { const i = el("i", "", cls); i.style.width = `${v / top * 100}%`; bars.append(i); }
    bars.setAttribute("aria-hidden", "true");
    const cell = (label, words, cls = "") => { const c = el("span", words, `n ${cls}`); c.dataset.label = label; return c; };
    li.append(who, bars, cell("Cost", dollars(m.cost)), cell("Took", dollars(m.took)), cell("Repairs", m.fixes === null ? "" : m.fixes ? `about ${m.fixes}` : "few", "fix"), cell("Made", dollars(made), made < 0 ? "made loss" : "made"));
    list.append(li);
  }
  box.append(head, list);
  if (r.gone.machines) box.append(el("p", `${many(r.gone.machines, "more machine was", "more machines were")} bought and sold early on. Together they took about ${dollars(r.gone.took)}.`));
  return box;
}

// ---------------------------------------------------------------- how it was kept: five things, each from the middle (poor) to the rim
function five(r) {
  const days = (get) => { const w = r.years.map((_, y) => sum(r.by.filter((v) => Math.floor(v.month / 12) === y), (v) => v.machines)); return sum(r.years, (v) => get(v) * w[r.years.indexOf(v)]) / Math.max(1, sum(w, (v) => v)); };
  const broken = days((v) => v.broken), full = days((v) => v.full), paid = r.machines.filter((m) => m.made > 0).length, clip = (v) => Math.max(0, Math.min(1, v)), share = (v) => (v < .015 ? "hardly ever" : inTen(v));
  return [["Money", clip(r.worth / r.R.worth[3]), `Worth ${dollars(r.worth)} at the end`, `${dollars(r.R.worth[3])}, an arcade king`],
    ["Crowd", r.name / 255, `A name of ${r.name}`, "255, the best there is"],
    ["Machines", r.machines.length ? paid / r.machines.length : 0, `${paid} of ${r.machines.length} made money`, "All of them"],
    ["Repairs", clip(1 - broken * 5), `Machines stood broken ${share(broken)}`, "Never. The middle is one day in 5"],
    ["Boxes", clip(1 - full * 5), `Boxes stood full ${share(full)}`, "Never. The middle is one day in 5"]];
}
function radar(rows) {
  const C = 170, M = 158, R = 108, g = s("svg", { viewBox: "0 0 340 285", class: "radar", role: "img", "aria-label": "Five things about how the arcade was kept. The table beside it says the same." });
  const at = (i, v) => { const a = -Math.PI / 2 + i * 2 * Math.PI / 5; return [C + Math.cos(a) * R * v, M + Math.sin(a) * R * v]; };
  for (let k = 1; k <= 4; k++) g.append(s("polygon", { points: rows.map((_, i) => at(i, k / 4).join()).join(" "), class: k < 4 ? "ring" : "ring rim" }));
  rows.forEach(([word], i) => { const [x, y] = at(i, 1), [tx, ty] = at(i, 1.16); g.append(s("line", { x1: C, y1: M, x2: x, y2: y, class: "ring" }), text(tx, ty + 5, word, { "text-anchor": i === 0 ? "middle" : i < 3 ? "start" : "end", class: "strong", dx: i === 1 ? -8 : i === 4 ? 8 : 0 })); });
  g.append(s("polygon", { points: rows.map(([, v], i) => at(i, v).join()).join(" "), class: "shape" }), ...rows.map(([, v], i) => { const [cx, cy] = at(i, v); return s("circle", { cx, cy, r: 4.5, class: "dot cash" }); }));
  return g;
}

// ---------------------------------------------------------------- where the money came from and went
function money(r) {
  const start = r.R.levels[r.level][0], bought = sum(r.machines, (m) => m.cost), sold = sum(r.machines.filter((m) => m.sold !== null), (m) => m.back), whole = r.by.filter((v) => !v.part), fixes = r.left < 2 ? sum(r.machines, (m) => m.fixes * r.R.fix) : null;
  const rent = sum(whole, (v) => r.R.levels[r.level][2 + Math.floor(v.month / 12)]), power = sum(whole, (v) => v.machines * r.R.power), interest = sum(whole, (v) => v.costs) - rent - power;
  const say = (v) => `about ${dollars(tens(v))}`;
  return [["The coin boxes", say(r.total), "in"], ["Machines sold", sold ? say(sold) : "$0", "in"], ["The cash you began with", dollars(start), "in"], ["Machines bought", r.left === 3 ? `${say(bought)}, and the early ones` : dollars(bought), "out"], ["Rent", dollars(rent), "out"], ["Power", say(power), "out"], ["Interest", say(interest), "out"], ...(fixes === null ? [] : [["Repairs", say(fixes), "out"]])];
}

// ---------------------------------------------------------------- what went well, and what to look at again, from the numbers and the rules
export function notes(r) {
  const good = [], look = [], { R } = r, limit = R.levels[r.level][1], M = r.machines, best = M.length && most(M, (m) => m.made), peak = R.demand.indexOf(Math.max(...R.demand)), worst = (get) => most(r.years.map((v, y) => ({ v: get(v), y })), (o) => o.v);
  if (best && best.made > 0) good.push(`The best machine was the ${kind(r, best)} bought in ${when(best.month)}. It cost ${dollars(best.cost)} and took about ${dollars(best.took)}.`);
  const early = r.by.find((v) => v.draw >= FULL_HOUSE);
  if (early) good.push(`From ${when(early.month)} the machines had pull enough for every child there was. That takes ${FULL_HOUSE}, counting only each machine's pull above ${R.over}: about five new ones.`);
  if (r.name >= R.good) good.push("Children spoke well of the place. By the end its name was as good as it gets.");
  if (r.over === SOLD && r.months > 14 && r.months < 27) good.push("It was sold before the thin months of 1983, when the crowd falls to a tenth of its peak.");
  if (!r.short) good.push("The till paid every month's bills in full.");
  if (r.debt === 0) good.push("The whole loan was paid back.");
  if (!good.length) good.push(`The doors stayed open for ${many(r.months, "month")}.`);

  const value = r.worth + r.debt - r.cash;                     // what the machines and the coins in them would fetch
  if (r.over === CLOSED) look.push(`It closed ${dollars(r.debt - limit)} over the bank's limit, with machines and coins worth ${dollars(value)} still on the floor.` + (value > r.debt - limit ? " Selling a machine or two before the month ended would have bought more time." : ""));
  if (r.months > peak && r.by[peak].draw < FULL_HOUSE * .75) look.push(`When the crowd was at its biggest, in ${when(peak)}, the machines' pull above ${R.over} came to ${r.by[peak].draw}. It takes ${FULL_HOUSE} to draw everyone, so about ${Math.round(100 - r.by[peak].drew / r.by[peak].crowd * 100)} children in 100 never came in.`);
  const full = worst((v) => v.full), broken = worst((v) => v.broken), went = worst((v) => v.went);
  if (full.v >= .06) look.push(`In ${1981 + full.y} a machine stood with a full box ${inTen(full.v)}. A full box takes no more coins, so walk the rows and empty them before they fill.`);
  if (broken.v >= .09) look.push(`In ${1981 + broken.y} a machine stood broken ${inTen(broken.v)}. It earns nothing until you reach it, so go to a broken one first. Its first repairs each bring it back a little worse, but a new machine costs far more than they do.`);
  if (r.short > 2) look.push(`The till could not pay all the bills in ${r.short} of ${r.months} months, the first of them ${when(r.first - 1)}. What it cannot pay goes on the loan, and the loan costs about $15 a month for every $1,000.`);
  const dear = M.filter((m) => m.dear && pull(R, m.kind, m.sold ?? r.months - 1) < 9), idle = dear.filter((m) => pull(R, m.kind, m.month) < 5);
  if (idle.length > 2) look.push(`${idle.length} machines with a pull of 4 or less were at 50c. A child counts a 50c machine as four less pull, so nobody plays those at all, and they bring nobody in.`);
  else if (dear.length > 2) look.push(`${dear.length} machines were at 50c with little pull left. A child counts a 50c machine as four less pull, so a weak one stands empty at that price and brings fewer children in.`);
  const late = M.filter((m) => m.month >= 24 && m.made < 0);
  if (late.length) look.push(`${late.length === 1 ? `The ${kind(r, late[0])} bought in ${when(late[0].month)}` : `${late.length} machines bought in 1983`} never paid for ${late.length === 1 ? "itself" : "themselves"}: ${dollars(sum(late, (m) => m.cost))} spent, about ${dollars(sum(late, (m) => m.took))} taken. The crowd was already going.`);
  const flat = M.filter((m) => m.month < 24 && m.made < 0 && !dear.includes(m));
  if (flat.length === 1) look.push(`The ${kind(r, flat[0])} bought in ${when(flat[0].month)} lost money.`);
  else if (flat.length && flat.length <= 3) look.push(`${flat.length} machines bought before 1983 lost money: ${and([...new Set(flat.map((m) => `${kind(r, m)}, ${brief(m.month)}`))].map((w) => { const n = flat.filter((m) => `${kind(r, m)}, ${brief(m.month)}` === w).length; return n > 1 ? `${w} (${n} of them)` : w; }))}.`);
  else if (flat.length) look.push(`${flat.length} machines bought before 1983 lost money. With more machines than children to play them, each one takes less.`);
  if (went.v >= 20) look.push(`${went.v > 124 ? "More than 120" : `About ${went.v}`} children went home in ${1981 + went.y} with half their money or more unspent. Each one costs the arcade some of its name, and a poor name brings fewer children.`);
  if (!look.length) look.push("Little to put right. Try the next level up.");
  return { good, look: look.slice(0, 6) };
}
const leftOut = (r) => (r.left ? `So many machines passed through that not all of it fits in one code. The till and the loan are shown twice a year here${r.left > 1 ? ", and the repairs and the price of a play are left out" : ""}${r.left > 2 ? ". The first machines sold are only counted" : ""}.` : "");

// ---------------------------------------------------------------- the whole report
function draw(root, r, o) {
  const front = el("section", "", "sheet front"), field = document.createElement("input"), called = el("p", "", "named"), printed = el("span", o.name || "", "printed");
  Object.assign(field, { value: o.name, maxLength: o.most, placeholder: "Name your arcade", autocomplete: "off", spellcheck: false });
  field.setAttribute("aria-label", "The arcade's name");
  field.oninput = () => { printed.textContent = field.value.trim(); o.rename(field.value); };
  called.append(field, printed);
  const nums = el("dl", "", "nums"), won = badges(r);
  for (const [k, v] of [["Rank", r.R.ranks[rank(r)]], ["Worth", dollars(r.worth)], ["Months open", r.months]]) { const d = el("div"); d.append(el("dt", k), el("dd", v)); nums.append(d); }
  front.append(el("p", "The Quarterly", "mast"), el("p", `The trade paper for arcade owners. ${brief(r.months)}`, "strap"), called, el("h1", headline(r)), el("p", deck(r), "deck"), nums);
  if (won.length) { const b = el("ul", "", "badges"); b.append(...won.map((w) => el("li", w))); front.append(b); }

  const months = el("section", "", "sheet months"), more = el("details");
  months.append(el("h2", r.months === 36 ? "Three years of takings" : `${many(r.months, "month")} of takings`), keys(["took", "Emptied from the coin boxes"], ["bills", "Rent, power and interest"]), el("div", "", "takings"),
    el("h3", "The crowd"), el("p", "The town's children come and then go, whatever you do. The dark part is how many your machines had the pull to draw. Only pull above 3 counts for that, so old machines bring in few."), keys(["about", "Children about"], ["drew", "Your machines could draw"]), el("div", "", "crowd"),
    el("h3", "The till and the loan"), keys(["cash", "Cash in the till"], ["debt", "Money owed"]), el("div", "", "books"));
  const at = new Map([...r.books, ...(r.over === SOLD ? [] : [{ month: r.months - 1, cash: r.cash, debt: r.debt }])].map((b) => [b.month, b]));
  const scroll = el("div", "", "scroll");
  scroll.append(table(["Month", "Took", "Bills", "Cash", "Owed", "Machines", "Pull above 3"], r.by.map((v) => [brief(v.month), dollars(v.took), v.part ? "" : dollars(v.costs), at.has(v.month) ? dollars(at.get(v.month).cash) : "", at.has(v.month) ? dollars(at.get(v.month).debt) : "", v.machines, v.draw]), "numbers"));
  more.append(el("summary", "The numbers as a table"), el("p", `Takings are to the nearest $100, debt to the nearest $300 and cash to the nearest $${r.wide ? 600 : 300}, to fit in the code on the television.`, "small"), scroll);
  months.append(more);
  if (leftOut(r)) months.append(el("p", leftOut(r), "small"));

  const kept = el("section", "", "sheet kept"), two = el("div", "", "two"), rows = five(r), side = el("div");
  side.append(table(["", "This arcade", "The rim is"], rows.map(([w, , now, rim]) => [w, now, rim]), "spokes"));
  two.append(radar(rows), side);
  const flow = el("div", "", "flow"), all = money(r);
  for (const [way, head] of [["in", "Money in"], ["out", "Money out"]]) { const d = el("div"); d.append(el("h3", head), table(["", ""], all.filter((v) => v[2] === way).map(([a, b]) => [a, b]), "sums")); flow.append(d); }
  kept.append(el("h2", "How it was kept"), two, flow);

  const said = el("section", "", "sheet look"), { good, look } = notes(r), list = (items) => { const u = el("ul"); u.append(...items.map((t) => el("li", t))); return u; };
  said.append(el("h2", "What went well"), list(good), el("h2", "Worth another look"), list(look));

  root.replaceChildren(front, months, ledger(r), kept, said);
  drawn(root, r);
  const again = el("p", "", "again"), a = el("a", "Play Arcade");
  a.href = "https://keepers.retroverse.studio/arcade/";
  again.append(a);
  root.append(again);
}

export default {
  id: "arcade", name: "Arcade", yours: "Your arcades",
  parse, key, title: name, draw, resize: drawn,
  line: (r) => `${LEVELS[r.level]} level. ${ended(r)}, worth ${dollars(r.worth)}`,
  sorts: [{ key: "worth", label: "Worth most", get: (r) => -r.worth }, { key: "months", label: "Open longest", get: (r) => -r.months }, { key: "took", label: "Took most", get: (r) => -r.total }],
  filters: [{ key: "level", label: "Level", get: (r) => LEVELS[r.level] }, { key: "over", label: "Ending", get: (r) => ["", "Closed", "Still open", "Sold"][r.over] }],
  bests(all) {
    const rich = most(all, (v) => v.report.worth), took = most(all, (v) => v.report.total), top = all.filter((v) => v.report.machines.length).map((v) => ({ ...v, m: most(v.report.machines, (m) => m.made) }));
    const out = [["Worth most", dollars(rich.report.worth), rich.name], ["Took most", `About ${dollars(tens(took.report.total))}`, took.name]];
    if (top.length) { const b = most(top, (v) => v.m.made); out.push(["Best machine", kind(b.report, b.m), `Made about ${dollars(tens(b.m.made))}. ${b.name}`]); }
    return out;
  },
};
