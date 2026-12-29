// County Seat's report: the county paper, the morning after.
import { el as make } from "../shell.js";
import { el, s, text, table, and } from "../draw.js";
import { parse, key, town, holders, leftOut, cutOff, W, H, LOTS, WATER, PRIZE, HOUSE, SHOP, WORKS, HALL } from "./link.js";

const RIVAL = ["an easy rival", "a normal rival", "a hard rival"], KIND = ["house", "shop", "works", "hall"], TOWN = ["yellow", "blue"];
const cased = (t) => t.toLowerCase().replace(/\b[a-z]/g, (c) => c.toUpperCase());
const place = (r) => (r.E.named[r.number] ? cased(r.E.named[r.number]) : `Land ${r.number}`);
const paper = (r) => `The ${r.E.named[r.number] ? place(r).replace(/^The /, "") : "County"} Courier`;
const who = (r, t) => (r.two ? ["Yellow", "Blue"][t] : ["you", "the rival"][t]);
const Who = (r, t) => { const w = who(r, t); return w[0].toUpperCase() + w.slice(1); };
const whose = (r, t) => (r.two ? ["Yellow\u2019s", "Blue\u2019s"][t] : ["yours", "the rival\u2019s"][t]);
const some = (n, one, more = one + "s") => `${n} ${n === 1 ? one : more}`;
const headline = (r) => (r.winner === 2 ? "A draw for the county seat" : `${Who(r, r.winner)} ${!r.two && !r.winner ? "win" : "wins"} the county seat`);
const versus = (r) => (r.two ? "Two players" : `One player against ${RIVAL[r.level]}`);
const title = (r) => `${place(r)}: ${r.winner === 2 ? "a draw" : r.two ? `${who(r, r.winner)} won` : `${who(r, r.winner)} won`}`;

// Why it was won, by the cartridge's own rule.
export function reason(r) {
  if (r.winner === 2) return ["", "Both towns ended with as many people."];
  const a = town(r, r.winner), b = town(r, 1 - r.winner), they = Who(r, r.winner), up = a.people - b.people;
  if (r.gave) return ["Conceded", `${Who(r, r.gave - 1)} conceded in month ${r.months}, with ${some(b.people, "person", "people")} to ${a.people}.`];
  if (r.byHall) return ["Won by hall", `${they} took the last hall in month ${r.months}, and with no hall a town is finished.`];
  if (a.roads > b.roads && 4 * (a.roads - b.roads) >= up) return ["Won by roads", `${they} won by ${some(up, "person", "people")}. Each crossroads counts for 4, and ${they.toLowerCase() === "you" ? "you" : they} held ${a.roads} to ${b.roads}.`];
  if (a.took !== null && a.took >= b.took + r.E.fight) return ["Won by land", `${they} took ${a.took} lots along the border and lost ${b.took}.`];
  return ["Won by homes", `${they} simply housed more people.`];
}
const MARKS = ["Strong", "Good", "Fair", "Weak"];
export function marks(r, t) {                // the four marks of the cartridge's report card, for either town
  const a = town(r, t), b = town(r, 1 - t), fight = a.took === null ? null : a.took >= b.took + r.E.fight ? 0 : a.took >= b.took ? 1 : a.took + 5 >= b.took ? 2 : 3;
  return [r.E.homes.filter((n) => a.people < n).length, Math.min(3, 4 - a.pay), fight, 3 - a.roads].map((n) => (n === null ? "" : MARKS[n]));
}

// How long each town held each crossroads: [{ from, to, town }] for each of the three, by the boards kept every fifth month.
const spans = (r) => r.crossroads.map((_, j) => {
  const out = [{ from: 0, town: 0 }];
  for (const c of r.changes) if (c.road === j) { out.at(-1).to = c.month; out.push({ from: c.month, town: c.town }); }
  out.at(-1).to = r.months;
  return out.filter((v) => v.to > v.from);
});
const held = (r, t) => spans(r).flat().reduce((n, v) => n + (v.town === t + 1 ? v.to - v.from : 0), 0);

export function measures(r) {
  const T = [town(r, 0), town(r, 1)], share = (a, b) => (a + b ? Math.round((100 * a) / (a + b)) : 50);
  const of = (name, value, say) => ({ name, value: [0, 1].map((t) => Math.max(0, Math.min(100, Math.round(value(T[t], T[1 - t], t))))), say: [0, 1].map((t) => say(T[t], T[1 - t], t)) });
  const out = [
    of("Homes", (a) => a.people, (a) => some(a.people, "person", "people")),
    of("Land", (a, b) => share(a.lots, b.lots), (a) => some(a.lots, "lot")),
    of("Trade", (a) => 25 * a.pay, (a) => `${some(a.shops, "shop")}, ${a.pay} paying`)];
  if (r.changes) out.push(of("Roads", (a, b, t) => (100 * held(r, t)) / (3 * r.months), (a, b, t) => `${(held(r, t) / r.months).toFixed(1)} crossroads on average`));
  if (r.fights) out.push(of("Fight", (a, b) => share(a.took, b.took), (a, b) => `${a.took} lots taken, ${b.took} lost`));
  out.push(of("Purse", (a) => 100 - (100 * a.full) / r.months, (a) => (a.full ? `${some(a.full, "month")} full at $${r.E.money}` : `never full at $${r.E.money}`)));
  return out;
}

// ---------------------------------------------------------------- the words
const near = (r, month) => r.people && r.people.find((p) => p.month === month);
export function turnStory(r) {
  const out = [], them = Who(r, r.who), last = r.turn === r.months, t = r.then;
  if (!r.went) out.push(`The lead never changed hands. ${them} pulled away most in the five months to month ${r.turn}.`);
  else if (last && !r.byHall && !r.gave) out.push(`${them} went ahead in month ${r.turn}, the very last.`);
  else out.push(`In month ${r.turn} ${who(r, r.who)} went ahead, and ${who(r, 1 - r.who)} never got the lead back.${r.leads > 1 ? ` It had changed hands ${r.leads === 2 ? "once" : `${r.leads - 1} times`} before that.` : ""}`);
  if (!t) return out;
  const a = near(r, t.from), b = near(r, t.month), roads = r.changes.filter((c) => c.road !== undefined && c.month > t.from && c.month <= t.month), halls = r.changes.filter((c) => c.hall && c.month > t.from && c.month <= t.month);
  if (a && b) {
    const go = (k) => { const x = a.people[k], y = b.people[k]; return Math.abs(y - x) < 2 ? `${who(r, k)} stayed at about ${y}` : `${who(r, k)} ${y > x ? "grew" : "fell"} from about ${x} people to ${y}`; }, one = go(r.who);
    out.push(`From month ${t.from} to month ${t.month}, ${one}, and ${go(1 - r.who)}.`);
  }
  for (const k of [r.who, 1 - r.who]) {
    const won = t.took.filter((i) => t.lots[i].town === k + 1), cross = won.filter((i) => r.land[i] === PRIZE);
    if (won.length) out.push(`${Who(r, k)} took ${t.took.length === 15 ? "at least " : ""}${some(won.length, "lot")} from ${who(r, 1 - k)} in that time${cross.length ? `, and ${cross.length === 1 ? (won.length === 1 ? "it was a crossroads" : "one was a crossroads") : `${cross.length} of them were crossroads`}` : ""}.`);
  }
  if (!t.took.length) out.push("No lot on this board had changed hands in that time, so it was building that did it.");
  const gain = roads.filter((c) => c.town), lost = halls.filter((c) => !c.more), new_ = halls.filter((c) => c.more);
  for (const k of [0, 1]) { const g = gain.filter((c) => c.town === k + 1).map((c) => c.road + 1); if (g.length) out.push(`${Who(r, k)} built on crossroads ${and([...new Set(g)].map(String))}, worth 4 people ${g.length > 1 ? "each" : ""}`.trim() + "."); }
  lost.forEach((c) => out.push(`${Who(r, c.hall - 1)} lost a hall.`));
  new_.forEach((c) => out.push(`${Who(r, c.hall - 1)} founded a second hall.`));
  return out;
}
export function notes(r) {                  // what is worth another look: [how much it matters, the words]
  const out = [];
  for (const t of r.two ? [0, 1] : [0]) {
    const a = town(r, t), b = town(r, 1 - t), I = Who(r, t), i = who(r, t);
    if (a.full >= 10) out.push([a.full / r.months, `${I} ended ${a.full} of the ${r.months} months with $${r.E.money}, the most a town may hold. What came in on top of that was lost.`]);
    if (a.shops > a.pay) out.push([(a.shops - a.pay) / 12, `${I} had ${some(a.shops, "shop")} at the end, and ${a.pay} paid. Each needs three houses to buy from it, and no more than four ever pay.`]);
    if (r.changes) { const mine = held(r, t) / r.months, theirs = held(r, 1 - t) / r.months; if (theirs - mine >= .5) out.push([(theirs - mine) / 2.5, `Through the game ${i} held ${mine.toFixed(1)} of the three crossroads on average, and ${who(r, 1 - t)} ${theirs.toFixed(1)}. Each is worth 4 people and $2 a month.`]); }
    if (a.took !== null && b.took >= a.took + 6) out.push([(b.took - a.took) / 60, `${I} lost ${b.took} lots along the border and took ${a.took}. Works beat houses, houses beat shops, and shops beat works.`]);
    if (a.cut >= 12) out.push([a.cut / 60, `Lots of ${i === "you" ? "yours" : whose(r, t)} stood cut off from their hall, ${a.cut === 127 ? "127 or more" : a.cut} months in all. A lot cut off has no strength, pays nothing and does not grow.`]);
    if (b.marks > a.marks * 1.35) out.push([(b.marks / Math.max(1, a.marks) - 1) / 2, `${I} marked ${a.marks} lots, and ${who(r, 1 - t)} ${b.marks === 255 ? "255 or more" : b.marks}.`]);
  }
  return out.sort((a, b) => b[0] - a[0]).slice(0, r.two ? 6 : 4).map((v) => v[1]);
}

// ---------------------------------------------------------------- the pictures
const block = (rows, x, y, w, h, cls) => s("path", { class: cls, d: rows.flatMap((v, j) => [0, 1, 2].filter((i) => (v >> i) & 1).map((i) => `M${x + i * w} ${y + j * h}h${w}v${h}h-${w}z`)).join("") });
export function board(r, lots, took, words) {
  const A = 46, B = 42, g = s("svg", { viewBox: `0 0 ${W * A} ${H * B}`, class: "board", role: "img", "aria-label": words }), off = lots.some((v) => v.kind === null) ? new Set() : cutOff(lots);
  for (let i = 0; i < LOTS; i++) {
    const x = (i % W) * A, y = Math.floor(i / W) * B, v = lots[i], land = r.land[i], cell = s("g", { transform: `translate(${x} ${y})` }), names = [];
    cell.append(s("rect", { x: 1, y: 1, width: A - 2, height: B - 2, class: v.town ? `lot ${TOWN[v.town - 1]}${v.size === 0 ? " bare" : ""}` : `ground${land === WATER ? " water" : ""}` }));
    if (!v.town && land === 1) cell.append(s("path", { d: "M13 30l7-15l7 15zM23 30l6-12l6 12z", class: "wood" }));
    if (land === WATER) cell.append(s("path", { d: "M8 17q5-5 10 0t10 0t10 0M8 27q5-5 10 0t10 0t10 0", class: "wave" }));
    if (v.town) {
      if (v.size === 0) cell.append(s("circle", { cx: A / 2, cy: B / 2 - 1, r: 3, class: "pic" }));
      else if (v.kind !== null) cell.append(block(r.E.pictures[KIND[v.kind]][(v.size ?? 3) - 1].map((n, j) => (off.has(i) && j % 2 ? 0 : n)), A / 2 - 12, 7, 8, 5, "pic"));
      names.push(`${Who(r, v.town - 1)}: ${v.kind === null ? "a lot" : KIND[v.kind]}${v.size === 0 ? ", marked and not yet built" : v.size && v.size < 3 ? `, size ${v.size} of 3` : ""}${off.has(i) ? ", cut off from its hall" : ""}`);
    } else names.push(["Open land", "Wood", "Water", "Open land"][land]);
    if (land === PRIZE) { const n = r.crossroads.indexOf(i) + 1; cell.append(s("rect", { x: 5, y: B - 7, width: A - 10, height: 4, class: `cross${v.town ? " on-" + TOWN[v.town - 1] : ""}` }), text(A - 5, 13, n, { "text-anchor": "end", class: `num${v.town ? " on-" + TOWN[v.town - 1] : ""}` })); names.push(`crossroads ${n}`); }
    if (took && took.includes(i)) { cell.append(s("rect", { x: 2.5, y: 2.5, width: A - 5, height: B - 5, class: "took" })); names.push(`${whose(r, 2 - v.town)} ten months before`); }
    cell.append(s("title", {}, names.join(", ")));
    g.append(cell);
  }
  return g;
}
function legend(r, items) {
  const p = el("p", "", "key");
  [0, 1].forEach((t) => { const k = el("span"); k.append(el("i", "", TOWN[t]), Who(r, t)); p.append(k); });
  items.forEach(([cls, words]) => { const k = el("span"); k.append(el("i", "", cls), words); p.append(k); });
  return p;
}
function radar(r) {
  const m = measures(r), n = m.length, W_ = 440, H_ = 350, X = W_ / 2, Y = 180, R = 122, at = (i, v) => { const a = -Math.PI / 2 + (i * 2 * Math.PI) / n; return [X + Math.cos(a) * R * v, Y + Math.sin(a) * R * v]; };
  const line = (get) => m.map((x, i) => at(i, get(x)).map((v) => v.toFixed(1)).join(",")).join(" "), g = s("svg", { viewBox: `0 0 ${W_} ${H_}`, class: "radar", role: "img", "aria-label": m.map((x) => `${x.name}: ${who(r, 0)} ${x.value[0]}, ${who(r, 1)} ${x.value[1]}`).join(". ") });
  for (const v of [.25, .5, .75, 1]) g.append(s("polygon", { points: line(() => v), class: v === 1 ? "rim" : "ring" }));
  m.forEach((_, i) => { const [x, y] = at(i, 1); g.append(s("line", { x1: X, y1: Y, x2: x, y2: y, class: "ring" })); });
  for (const t of [1, 0]) {
    g.append(s("polygon", { points: line((x) => x.value[t] / 100), class: `shape ${TOWN[t]}` }));
    m.forEach((x, i) => { const [cx, cy] = at(i, x.value[t] / 100), dot = s("circle", { cx, cy, r: 4.5, class: `dot ${TOWN[t]}` }); dot.append(s("title", {}, `${Who(r, t)}, ${x.name.toLowerCase()}: ${x.say[t]}`)); g.append(dot); });
  }
  m.forEach((x, i) => { const [lx, ly] = at(i, 1.1), side = Math.abs(lx - X) < 5 ? "middle" : lx > X ? "start" : "end"; g.append(text(lx, ly + (side === "middle" ? (ly < Y ? -4 : 16) : 5), x.name, { "text-anchor": side, class: "strong" })); });
  return g;
}

function course(root, r) {                  // the game along one line of months: people, the crossroads, and the lots taken
  const box = root.querySelector(".course"), say = root.querySelector(".say");
  if (!box) return;
  const w = Math.max(290, box.clientWidth || 640), narrow = w < 560, L = narrow ? 30 : 104, R = narrow ? 14 : 96, top = 30, tall = narrow ? 170 : 210, x = (m) => L + ((w - L - R) * m) / r.months;
  const most = Math.ceil(Math.max(20, ...r.people.flatMap((p) => p.people)) / 20) * 20, y = (n) => top + tall * (1 - n / most), g = s("svg", { class: "chart", role: "img", "aria-label": "People in each town, who held the crossroads, and the lots taken, month by month. The figures are in the table at the end." });
  for (let n = 0; n <= most; n += most > 80 ? 40 : 20) g.append(s("line", { x1: L, x2: w - R, y1: y(n), y2: y(n), class: n ? "ring" : "rim" }), text(L - 7, y(n) + 5, n, { "text-anchor": "end" }));
  const ends = [0, 1].map((t) => y(r.ends[t])), hi = ends[0] <= ends[1] ? 0 : 1, gap = 19 - Math.abs(ends[0] - ends[1]);
  if (gap > 0) { ends[hi] -= gap / 2; ends[1 - hi] += gap / 2; }
  const over = ends[1 - hi] - y(0);
  if (over > 0) { ends[0] -= over; ends[1] -= over; }
  const tx = x(r.turn), right = tx > w - 190;
  g.append(s("line", { x1: tx, x2: tx, y1: top - 8, y2: y(0), class: "turnline" }), text(tx + (right ? -7 : 7), top - 10, `The turn, month ${r.turn}`, { "text-anchor": right ? "end" : "start", class: "turnword" }));
  for (const t of [1, 0]) {
    g.append(s("path", { d: r.people.map((p, i) => `${i ? "L" : "M"}${x(p.month).toFixed(1)} ${y(p.people[t]).toFixed(1)}`).join(""), class: `line ${TOWN[t]}` }), s("circle", { cx: x(r.months), cy: y(r.ends[t]), r: 4.5, class: `dot ${TOWN[t]}` }));
    if (!narrow) g.append(text(w - R + 10, ends[t] + 5, `${Who(r, t)} ${r.ends[t]}`, { class: "strong" }));
  }
  let at = y(0) + 18;
  const months = (yy) => { for (let m = 0; m <= r.months; m += 50) g.append(text(x(m), yy, m, { "text-anchor": m ? "middle" : "start" })); };
  months(at);
  at += 22;
  const name = (words, yy, h) => { if (narrow) { g.append(text(0, yy + 12, words, { class: "strong" })); return yy + 20; } g.append(text(L - 8, yy + h / 2 + 5, words, { "text-anchor": "end", class: "strong" })); return yy; };
  spans(r).forEach((list, j) => {
    if (narrow && !j) at = name("Crossroads", at, 0);
    if (narrow) g.append(text(L - 7, at + 12, j + 1, { "text-anchor": "end" })); else name(`Crossroads ${j + 1}`, at, 14);
    for (const v of list) { const a = x(v.from), b = x(v.to), bar = s("rect", { x: a + (v.from ? 1 : 0), y: at, width: Math.max(1, b - a - (v.from ? 1 : 0)), height: 14, class: `span ${TOWN[v.town - 1] || "nobody"}` }); bar.append(s("title", {}, `Crossroads ${j + 1}, months ${v.from} to ${v.to}: ${v.town ? who(r, v.town - 1) : "nobody"}`)); g.append(bar); }
    at += 18;
  });
  const halls = r.changes.filter((c) => c.hall);
  if (halls.length) {
    at = name("Halls", at + 6, 16);
    g.append(s("line", { x1: L, x2: w - R, y1: at + 8, y2: at + 8, class: "ring" }));
    const stack = {};
    for (const c of halls) {
      const k = (stack[c.month] = (stack[c.month] || 0) + 1) - 1, cx = Math.min(w - R, x(c.month)) - k * 14, mark = c.more ? s("rect", { x: cx - 6, y: at + 2, width: 12, height: 12, class: `mark ${TOWN[c.hall - 1]}` }) : s("path", { d: `M${cx - 6} ${at + 2}l12 12M${cx + 6} ${at + 2}l-12 12`, class: `lost ${TOWN[c.hall - 1]}` });
      mark.append(s("title", {}, `By month ${c.month} ${who(r, c.hall - 1)} ${c.more ? "founded a second hall" : "lost a hall"}`));
      g.append(mark);
    }
    at += 20;
  }
  const top2 = Math.max(4, ...r.fights.flatMap((f) => f.took)), half = 44;
  at = name("Lots taken", at + 10, 2 * half);
  g.append(s("line", { x1: L, x2: w - R, y1: at + half, y2: at + half, class: "rim" }));
  r.fights.forEach((f) => [0, 1].forEach((t) => {
    if (!f.took[t]) return;
    const h = (half * f.took[t]) / top2, a = x(f.from) + 2, b = x(f.to) - 2;
    g.append(s("rect", { x: a, y: t ? at + half + 1 : at + half - 1 - h, width: Math.max(2, b - a), height: h, class: `span ${TOWN[t]}` }));
  }));
  if (!narrow) g.append(text(w - R + 10, at + 18, "taken by"), text(w - R + 10, at + 35, who(r, 0)), text(w - R + 10, at + half + 21, "taken by"), text(w - R + 10, at + half + 38, who(r, 1)));
  at += 2 * half + 18;
  months(at);
  const hair = s("line", { y1: top, y2: at - 14, class: "hair", visibility: "hidden" });
  g.append(hair);
  g.setAttribute("viewBox", `0 0 ${w} ${at + 8}`);
  const rest = "Point at a month, or touch it, to read it.", tell = (m) => {
    if (m === null) { say.textContent = rest; hair.setAttribute("visibility", "hidden"); return; }
    const p = r.people.reduce((a, b) => (Math.abs(b.month - m) < Math.abs(a.month - m) ? b : a)), f = r.fights.find((v) => p.month > v.from && p.month <= v.to), holds = holders(r, p.month), n = (t) => holds.filter((h) => h === t + 1).length;
    hair.setAttribute("x1", x(p.month)); hair.setAttribute("x2", x(p.month)); hair.setAttribute("visibility", "visible");
    say.replaceChildren(el("b", `Month ${p.month}. `), `People: ${who(r, 0)} ${p.people[0]}, ${who(r, 1)} ${p.people[1]}. Crossroads: ${n(0)} and ${n(1)}.${f ? ` Lots taken, months ${f.from} to ${f.to}: ${f.took[0]} and ${f.took[1]}.` : ""}`);
  };
  g.addEventListener("pointermove", (e) => { const b = g.getBoundingClientRect(), m = ((((e.clientX - b.left) * w) / b.width - L) / (w - L - R)) * r.months; tell(m < -4 || m > r.months + 4 ? null : m); });
  g.addEventListener("pointerleave", () => tell(null));
  tell(null);
  box.replaceChildren(g);
}

// ---------------------------------------------------------------- the paper
function draw(root, r, o) {
  const sheet = (cls, head) => { const x = el("section", "", "sheet " + cls); if (head) x.append(el("h2", head)); return x; }, T = [town(r, 0), town(r, 1)], [stamp, why] = reason(r);
  const front = sheet("cover"), name = make("input", "", { value: o.name, maxLength: o.most, placeholder: "Name this game", autocomplete: "off", spellcheck: false }), h1 = el("h1", headline(r)), named = el("p", "", "named"), nums = el("dl", "", "nums");
  name.setAttribute("aria-label", "The game's name");
  name.oninput = () => { named.querySelector(".printed").textContent = name.value.trim(); o.rename(name.value); };
  named.append(name, el("span", o.name || "", "printed"));
  [0, 1].forEach((t) => { const d = el("div", "", TOWN[t]); d.append(el("dd", String(r.ends[t])), el("dt", `${Who(r, t)}, people`)); nums.append(d); });
  { const d = el("div"); d.append(el("dd", String(r.turn)), el("dt", "the month it turned")); nums.append(d); }
  const under = [place(r), versus(r), r.boom ? "Boom years" : "Lean years"].concat(r.fog ? ["Fog"] : [], [`${r.months} months`]);
  front.append(el("p", paper(r), "mast"), el("p", under.join("  \u00b7  "), "strap"), h1, el("p", why, "deck"), nums, named);
  if (r.left) front.append(el("p", leftOut(r), "small short"));
  if (stamp) front.insertBefore(el("p", stamp, "stamp"), h1);
  const out = [front];

  if (r.people) {
    const went = sheet("went", "Who was ahead");
    went.append(el("p", r.leads ? `The lead in people changed hands ${r.leads === 1 ? "once" : r.leads === 63 ? "63 times or more" : `${r.leads} times`}.` : "The lead in people never changed hands."), legend(r, []), el("div", "", "course"), el("p", "", "say"));
    out.push(went);
  }
  const turn = sheet("turn", r.went ? "Where it turned" : "Where it was won"), words = el("div");
  words.append(...turnStory(r).map((t) => el("p", t)));
  if (r.then) {
    const pair = el("div", "", "pair"), side = el("figure"), shown = r.then.took.length ? " Lots with a red ring had been the other town\u2019s ten months before." : "";
    side.append(board(r, r.then.lots, r.then.took, `The county in month ${r.then.month}: ${who(r, 0)} with ${r.then.lots.filter((v) => v.town === 1).length} lots, ${who(r, 1)} with ${r.then.lots.filter((v) => v.town === 2).length}`), el("figcaption", `The county in month ${r.then.month}, the first board kept after the turn.${shown}${r.then.lots.some((v) => v.kind === null) ? " What stood on each lot did not fit in the code." : ""}`));
    pair.append(side, words);
    turn.append(pair);
  } else turn.append(words);
  out.push(turn);

  const end = sheet("end", "How it stood at the end"), two = el("div", "", "pair"), fig = el("figure"), rows = [["Houses", "houses"], ["Shops", "shops"], ["Works", "works"], ["Halls", "halls"], ["Crossroads", "roads"], ["Lots held", "lots"]].map(([n, k]) => [n, T[0][k], T[1][k]]);
  if (r.fights) rows.push(["Lots taken", T[0].took, T[1].took]);
  rows.push(["Lots marked", ...T.map((t) => (t.marks === 255 ? "255+" : t.marks))]);
  fig.append(board(r, r.last, null, `The county as the game ended: ${who(r, 0)} with ${T[0].lots} lots, ${who(r, 1)} with ${T[1].lots}`), legend(r, [["cross", "Crossroads"], ["dash", "Marked, not built"]]), el("figcaption", `A pointed roof is a house, a flat roof a shop, a chimney works, and battlements a hall.${r.left & 1 ? " Their sizes did not fit in the code, so all are drawn full size." : ""}`));
  two.append(fig, table(["", Who(r, 0), Who(r, 1)], rows, "count"));
  end.append(two);
  out.push(end);

  const how = sheet("how", "The two towns"), pair = el("div", "", "pair"), m = measures(r), right = el("div");
  right.append(legend(r, []), table(["", Who(r, 0), Who(r, 1)], m.map((x) => [x.name, ...x.say]), "said"), el("h3", "The report card, for both"), table(["", Who(r, 0), Who(r, 1)], ["Homes", "Trade", "Fight", "Roads"].map((n, i) => [n, marks(r, 0)[i], marks(r, 1)[i]]).filter((v) => v[1]), "marks"));
  const left = el("div");
  left.append(radar(r), el("p", "Each spoke runs from 0 in the middle to 100 at the rim. Homes is people, 100 at the rim. Land and Fight are each town\u2019s share of the two. Trade is full with four shops paying. Roads is full with all three crossroads held all game. Purse is full if the town was never stuck at the most money it may hold.", "small"));
  pair.append(left, right);
  how.append(pair);
  out.push(how);

  const look = notes(r);
  if (look.length) { const x = sheet("look", "Worth another look"), ul = el("ul"); ul.append(...look.map((t) => el("li", t))); x.append(ul); out.push(x); }
  if (r.people) {
    const x = sheet("figures", "The figures"), rows3 = r.fights.map((f) => { const p = near(r, f.to), h = holders(r, f.to); return [`${f.to}`, ...p.people, ...[1, 2].map((t) => h.filter((v) => v === t).length), ...f.took]; });
    const t = table(["Month", ...["people", "roads", "taken"].flatMap((n) => [0, 1].map((k) => `${Who(r, k)}: ${n}`))], rows3, "ten");
    const wrap = el("div", "", "scroll");
    wrap.append(t);
    x.append(wrap, el("p", "Roads are the crossroads held that month, and taken is the lots taken from the other town since the line above. People before the end may be one out, to fit the code.", "small"));
    out.push(x);
  }
  const again = el("p", "", "again"), a = el("a", "Play County Seat");
  a.href = "https://county-seat.retroverse.studio/";
  again.append(a);
  root.replaceChildren(...out, again);
  course(root, r);
}

const against = (r) => (r.two ? "Two players" : ["Easy rival", "Normal rival", "Hard rival"][r.level]);
export default {
  id: "county-seat", name: "County Seat", yours: "Your games",
  parse, key, title, draw,
  resize: course,
  line: (r) => `${r.ends[0]} people to ${r.ends[1]}, ${against(r).toLowerCase()}, turned in month ${r.turn}${r.gave ? ", conceded" : r.byHall ? ", ended by a hall" : ""}`,
  sorts: [{ key: "people", label: "Most people", get: (r) => -Math.max(...(r.two ? r.ends : [r.ends[0]])) }, { key: "close", label: "Closest", get: (r) => Math.abs(r.ends[0] - r.ends[1]) }, { key: "late", label: "Latest turn", get: (r) => -r.turn / r.months }],
  filters: [{ key: "land", label: "Land", get: place }, { key: "against", label: "Against", get: against }],
  bests(all) {
    const alone = all.filter((a) => !a.report.two), out = [["Games", String(all.length), ""]], late = all.filter((a) => a.report.went);
    if (alone.length) { const best = alone.reduce((a, b) => (b.report.ends[0] > a.report.ends[0] ? b : a)); out.push(["Won against the rival", `${alone.filter((a) => a.report.winner === 0).length} of ${alone.length}`, ""], ["Your most people", String(best.report.ends[0]), best.name]); }
    if (late.length) { const b = late.reduce((a, v) => (v.report.turn / v.report.months > a.report.turn / a.report.months ? v : a)); out.push(["Latest turn", `Month ${b.report.turn}`, b.name]); }
    return out;
  },
};
