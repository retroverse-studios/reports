// Lot & Block's report: the town's charter, its years as charts, its grades as a radar plot, and what happened.
import { parse, key, letters, SUBJECTS } from "./link.js";
import { part } from "./city.js";
import { el, s, text, table, count, and } from "../draw.js";
import { cover, pages } from "./book.js";
import TILES from "./tiles.js";

const LANDS = ["River Bend", "Lakeland", "Forest", "Crossing", "Plains"], LEVELS = ["Easy", "Normal", "Hard"], FOCUS = ["Money", "Learning", "Leisure", "All round"];
const LETTERS = "ABCDF", LUCK = ["", "a boom year", "a town fair", "a state grant"], CITY = 200;
const NUMBERS = { 2: "two", 4: "four", 10: "Ten years", 25: "Twenty-five years", 50: "Fifty years", 99: "Ninety-nine years" };
const bars = (r) => Math.ceil(r.term.years / r.term.step), short = (r) => r.term.years === 25;     // in 25 years the goal is to be a city
const land = (r) => (r.land < 5 ? LANDS[r.land] : `Land no. ${String(r.number).padStart(3, "0")}`);
const rank = (r) => (r.people >= CITY ? "City" : r.people >= 40 ? "Town" : r.people >= 10 ? "Village" : "Camp");
const dollars = (n) => "$" + count(n), grade = (g) => (g === null || g === undefined ? "-" : LETTERS[g]);
const people = (n) => (n === 1 ? "1 person" : `${count(n)} people`);
const title = (r) => `A ${rank(r).toLowerCase()} on ${land(r)}`;
const ending = (r) => (r.bankrupt ? `bankrupt in year ${r.year}` : r.final === null ? `year ${r.year}, no final grade yet` : `final grade ${LETTERS[r.final]}`);

// ---------------------------------------------------------------- what happened, from the numbers alone
// In a game of 50 or 99 years a column stands for two years or four, so the words are about those stretches.
export function story(r) {
  const { goal, years: end, step } = r.term, one = step === 1, y = r.years, out = [], span = (v) => (v.from >= v.year ? `${v.year}` : `${v.from} to ${v.year}`), at = (list) => and(list.map(span));
  const word = (list) => (list.length > 1 || !one ? "years" : "year"), of = (n) => `${n} of its ${y.length} ${one ? "years" : `stretches of ${NUMBERS[step]} years`}`;
  if (!y.length) return ["The first year has not ended yet, so there is nothing to tell."];
  const top = y.reduce((a, b) => (b.people > a.people ? b : a));
  if (r.city) out.push(`${short(r) ? "It became a city" : `It met its goal of ${people(goal)}`} in year ${r.city}` + (r.city < end ? `, ${end - r.city === 1 ? "a year" : `${end - r.city} years`} before the ${short(r) ? "goal" : "end"}.` : "."));
  else if (r.year < end && !r.bankrupt) out.push(`It has until year ${end} to ${short(r) ? "become a city" : `reach ${people(goal)}`}, and needs ${people(Math.max(1, goal - r.people))} more.`);
  else out.push(`${short(r) ? `It never became a city. That takes ${goal} people, and the` : `It never reached its goal of ${people(goal)}. The`} most it had as a year ended was about ${count(top.people)}, in year ${top.year}.`);
  if (r.bankrupt) out.push(`It went bankrupt in year ${r.year}: it could not pay its upkeep two years running.`);
  const loss = y.filter((v) => v.loss);
  if (loss.length === y.length) out.push(y.length > 1 ? (one ? "It lost money every year." : `It lost money in every stretch of ${NUMBERS[step]} years.`) : `It lost money in its first ${one ? "year" : `${NUMBERS[step]} years`}.`);
  else if (loss.length > 6) out.push(`It spent more than its tax brought in ${one ? "for" : "at some time in"} ${of(loss.length)}.`);
  else if (loss.length) out.push(`It lost money ${one ? "" : "at some time "}in ${word(loss)} ${at(loss)}, and paid its way in the rest.`);
  let best = null;
  y.forEach((v, i) => { const up = v.people - (i ? y[i - 1].people : 0); if (!best || up > best.up) best = { up, v }; });
  if (best.up > 4) out.push(`${one ? "Its best year for growth was year" : "It grew most in years"} ${span(best.v)}, with about ${count(best.up)} more people.`);
  const hot = y.filter((v) => v.fires), bad = hot.filter((v) => v.fires > 2);
  if (!hot.length) out.push("Nothing burned.");
  else if (y.indexOf(hot.at(-1)) < y.length - 5) out.push(`The last fire was in ${word(hot.slice(-1))} ${span(hot.at(-1))}.` + (r.stages.at(-1).grades[1] === 0 ? " Safety ended on an A." : ""));
  else out.push(`There were fires in ${of(hot.length)}` + (bad.length ? `, and three or more in ${bad.length} of them.` : "."));
  const wet = y.filter((v) => v.flood), big = wet.filter((v) => v.flood === 2);
  if (wet.length) out.push(`The water rose in ${wet.length === 1 ? `${word(wet)} ${at(wet)}` : one ? `${wet.length} years` : of(wet.length)}` + (big.length > 7 ? `, with a big flood in ${big.length} of them.` : big.length ? `, with a big flood in ${word(big)} ${at(big)}.` : "."));
  const last = r.stages.at(-1).grades, low = SUBJECTS.filter((_, i) => last[i] !== null && last[i] >= 3);
  if (low.length) out.push(`${and(low)} finished low. ${low.length > 1 ? "Those are" : "That is"} where the next town could do better.`);
  else if (last.every((g) => g === 0)) out.push("All five subjects finished on an A.");
  return out;
}

// ---------------------------------------------------------------- the street under the charter
function street(r) {
  const rows = { City: "hospital house3 shop3 works3 arena house3 hq shop3 university house3 shop3 house3", Town: "trees0 house shop works school house park shop fire house works trees1",
    Village: "trees1 trees0 house1 house shop1 park house1 works1 house trees0 trees1 trees0", Camp: "trees0 trees1 trees0 trees1 house1 trees0 house1 trees1 trees0 trees1 trees0 trees1" }[rank(r)].split(" ");
  let d = "";
  rows.forEach((name, i) => TILES[name].forEach((b, row) => { for (let k = 0; k < 8; k++) if (b & (128 >> k)) d += `M${i * 9 + k} ${row}h1v1h-1z`; }));
  return s("svg", { viewBox: `0 0 ${rows.length * 9 - 1} 9`, class: "street", "aria-hidden": "true", "shape-rendering": "crispEdges" }, s("path", { d }), s("path", { d: `M0 8h${rows.length * 9 - 1}v.5H0z` }));
}

// ---------------------------------------------------------------- the charts: a column a year, or two or four years
const TOPS = [100, 200, 400, 600, 1000, 2000, 4000, 6000, 8000, 10000];
function columns(r, box, o) {
  const W = Math.max(300, Math.min(900, box.clientWidth || 860)), L = 66, R = 8, top = 24, H = o.high, foot = top + H, rows = o.rows, tall = foot + 26 + rows.length * 20;
  const slot = (W - L - R) / bars(r), bar = Math.min(24, slot - 2), max = TOPS.find((t) => t >= Math.max(...r.years.map(o.get), o.least)), y = (v) => foot - v / max * H, mid = (n) => L + slot * (n - .5), last = r.years.length;
  const g = s("svg", { viewBox: `0 0 ${W} ${tall}`, class: "chart", role: "img", "aria-label": o.label });
  for (const v of [0, max / 2, max]) g.append(s("line", { x1: L, x2: W - R, y1: y(v), y2: y(v), class: v ? "grid" : "base" }), text(L - 8, y(v) + 4, o.show(v), { "text-anchor": "end" }));
  for (let n = 1; n <= bars(r); n++) if (n === 1 || n % 5 === 0 || bars(r) < 11) g.append(text(mid(n), foot + 17, Math.min(n * r.term.step, r.term.years), { "text-anchor": "middle" }));
  for (const [i, v] of r.years.entries()) {
    const h = Math.max(o.get(v) ? 1.5 : 0, foot - y(o.get(v))), c = Math.min(3, h), x = mid(i + 1) - bar / 2;
    g.append(s("path", { d: `M${x} ${foot}v${-(h - c)}q0 ${-c} ${c} ${-c}h${bar - 2 * c}q${c} 0 ${c} ${c}v${h - c}z`, class: "bar", "data-year": v.year }));
  }
  if (o.line) g.append(s("line", { x1: L, x2: W - R, y1: y(o.line[0]), y2: y(o.line[0]), class: "goal" }), text(L + 6, y(o.line[0]) - 6, o.line[1], { class: "strong halo" }));
  if (o.flag) {
    const i = r.years.findIndex((v) => v.year >= o.flag);
    if (i >= 0) g.append(text(Math.min(mid(i + 1), W - R - 34), y(o.get(r.years[i])) - 8, short(r) ? "City" : "Goal", { "text-anchor": "middle", class: "strong halo" }));
  }
  rows.forEach(([name, mark], i) => {
    const at = foot + 38 + i * 20;
    g.append(text(L - 8, at + 4, name, { "text-anchor": "end" }), s("line", { x1: L, x2: W - R, y1: at, y2: at, class: "grid" }));
    for (const [i, v] of r.years.entries()) { const m = mark(v); if (m) g.append(m(mid(i + 1), at, Math.min(6, slot / 2 - 1))); }
  });
  const tip = el("div", "", "tip"), wrap = el("div", "", "plot");      // a year's numbers, under the pointer or a finger
  tip.hidden = true;
  const over = (e) => {
    const b = g.getBoundingClientRect(), n = Math.floor(((e.clientX - b.left) * W / b.width - L) / slot), v = r.years[n];
    g.querySelectorAll(".on").forEach((p) => p.classList.remove("on"));
    tip.hidden = !v;
    if (!v) return;
    g.querySelector(`[data-year="${v.year}"]`).classList.add("on");
    tip.replaceChildren(el("b", v.from < v.year ? `Years ${v.from} to ${v.year}` : `Year ${v.year}`), ...facts(v).map((t) => el("span", t)));
    tip.style.left = Math.max(0, Math.min(b.width - 170, mid(n + 1) * b.width / W + (n >= bars(r) / 2 ? -180 : 14))) + "px";
  };
  g.addEventListener("pointermove", over);
  g.addEventListener("pointerdown", over);
  g.addEventListener("pointerleave", () => { tip.hidden = true; g.querySelectorAll(".on").forEach((p) => p.classList.remove("on")); });
  wrap.append(g, tip);
  box.replaceChildren(wrap);
}
const events = (v) => [v.fires && (v.fires > 2 ? "3 fires or more" : v.fires === 1 ? "1 fire" : "2 fires"), ["", "a flood", "a big flood"][v.flood], LUCK[v.luck], v.loss && "lost money", v.debt && "in debt"].filter(Boolean);
const facts = (v) => [`About ${people(v.people)}`, `About ${dollars(v.money)}`, ...events(v).map((t) => t[0].toUpperCase() + t.slice(1))];
const flame = (n) => (x, y, k) => s("g", { class: "fire" }, ...Array.from({ length: n }, (_, i) => s("rect", { x: x - k, y: y + 5 - i * 5, width: 2 * k, height: 4 })));
const wave = (n) => (x, y, k) => s("rect", { class: "flood", x: x - k, y: n > 1 ? y - 6 : y + 1, width: 2 * k, height: n > 1 ? 14 : 7 });
const gem = (x, y, k) => s("path", { class: "luck", d: `M${x} ${y - k}l${k} ${k}l${-k} ${k}l${-k} ${-k}z` });
const cross = (x, y, k) => s("path", { class: "lost", d: `M${x - k + 1} ${y - k + 1}l${2 * k - 2} ${2 * k - 2}m0 ${2 - 2 * k}l${2 - 2 * k} ${2 * k - 2}` });
function charts(root, r) {
  columns(r, root.querySelector(".people"), { high: 190, get: (v) => v.people, least: r.term.goal + 1, show: count, line: [r.term.goal, `${short(r) ? "A city" : "The goal"}: ${people(r.term.goal)}`], flag: r.city, label: `People as years ended, to year ${r.years.at(-1).year}. The table below has the numbers.`,
    rows: [["Fires", (v) => v.fires && flame(v.fires)], ["Floods", (v) => v.flood && wave(v.flood)]] });
  columns(r, root.querySelector(".money"), { high: 120, get: (v) => v.money, least: 1, show: dollars, label: `Money as years ended, to year ${r.years.at(-1).year}. The table below has the numbers.`,
    rows: [["Luck", (v) => v.luck && gem], ["Loss", (v) => v.loss && cross]] });
}

// ---------------------------------------------------------------- the radar plot: five subjects, three stages of the town's life
function radar(r) {
  const C = 170, R = 112, g = s("svg", { viewBox: "0 0 340 285", class: "radar", role: "img", "aria-label": "The five grades at three stages of the town. The table beside it has the letters." });
  const at = (i, v) => { const a = -Math.PI / 2 + i * 2 * Math.PI / 5; return [C + Math.cos(a) * R * v, 160 + Math.sin(a) * R * v]; }, ring = (v) => SUBJECTS.map((_, i) => at(i, v).join()).join(" ");
  for (let k = 1; k <= 5; k++) g.append(s("polygon", { points: ring(k / 5), class: "ring" }));
  SUBJECTS.forEach((name, i) => {
    const [x, y] = at(i, 1), [tx, ty] = at(i, 1.17);
    g.append(s("line", { x1: C, y1: 160, x2: x, y2: y, class: "ring" }), text(tx, ty + 4, name, { "text-anchor": i === 0 ? "middle" : i < 3 ? "start" : "end", class: "strong", dx: i === 1 ? -8 : i === 4 ? 8 : 0 }));
  });
  const reach = (v) => (v === null ? 0 : (5 - v) / 5), shades = r.stages.map((_, i) => 3 - r.stages.length + i);
  r.stages.forEach((st, i) => {
    g.append(s("polygon", { points: st.grades.map((v, k) => at(k, reach(v)).join()).join(" "), class: `stage s${shades[i]}` }));
    if (i === r.stages.length - 1) st.grades.forEach((v, k) => { const [x, y] = at(k, reach(v)); g.append(s("circle", { cx: x, cy: y, r: 4.5, class: "dot" })); });
  });
  LETTERS.split("").forEach((l, i) => { const y = 160 - R * (5 - i) / 5; g.append(text(C + 6, y + 12, l, { class: "scale halo" })); });
  return g;
}
function moreCodes() {
  const p = el("section", "", "sheet more");
  p.append(el("h2", "The town as a book"), el("p", "This report can grow into a book: your whole town from above, a survey map, and a page for every block you have built on, to look through or to print."));
  const soon = el("p", "On the television, push the stick right from this report's code. The town's own codes come next, one or two for most towns. Scan each of them, in any order, and the book opens here. To see what it looks like, "), a = el("a", "look through a simulated town's");
  a.href = "samples.html";
  soon.append(a, ".");
  p.append(soon);
  return p;
}

// ---------------------------------------------------------------- the town's own codes, which come after the report's
// m keeps what has been scanned: the last reports, and codes that wait for the rest. saved is the links of the saved towns.
export function gather(code, m, saved) {
  const kept = { reports: [], parts: [], ...m.read() }, p = part(code), r = p ? null : parse(code);
  if (!p && !r) return { code };
  if (r) kept.reports = [code, ...kept.reports.filter((c) => c !== code && c.split(".")[0] !== code.split(".")[0])].slice(0, 8);
  else kept.parts = [code, ...kept.parts.filter((c) => c !== code)].slice(0, 40);
  m.write(kept);
  if (r && r.town) return { code };
  const { chance, year } = p || { chance: r.chance, year: Math.min(255, r.year) }, mine = (c) => { const t = parse(c); return t && t.chance === chance && Math.min(255, t.year) === year ? t : null; };
  const reports = [...kept.reports, ...saved].filter(mine), first = r ? code : reports[0];
  const ready = first && [...reports.filter((c) => c.split(".")[0] === first.split(".")[0])].find((c) => parse(c).town);
  if (!p && ready) return { code: ready };
  const all = kept.parts.map(part).filter((q) => q && q.chance === chance && q.year === year), want = p || all[0];
  if (!want) return { code };
  const set = Array.from({ length: want.parts }, (_, i) => all.find((q) => q.part === i && q.parts === want.parts && q.check === want.check)), missing = set.flatMap((q, i) => (q ? [] : [i + 1]));
  const have = want.parts === 1 ? "The town's code is here" : missing.length ? `Code ${and(set.flatMap((q, i) => (q ? [i + 1] : [])))} of the town's ${want.parts} is here` : `All ${want.parts} of the town's codes are here`;
  if (!first) return { say: `${have}. Now scan the report's code, the one that says POINT YOUR PHONE AT THIS, and the book opens.` };
  if (missing.length) return { code: first, say: `${have}. Scan ${missing.length > 1 ? "codes" : "code"} ${and(missing)} as well, and the book opens.` };
  const whole = `${first.split(".")[0]}.${letters([year, want.check, ...set.flatMap((q) => q.data)])}`;
  if (!parse(whole).town) return { code: first, say: "The town's code does not fit this report. Scan the report's code again, and then the town's." };
  m.write({ ...kept, parts: kept.parts.filter((c) => { const q = part(c); return q && (q.chance !== chance || q.year !== year); }) });
  return { code: whole, say: "Your town's book is ready. It comes after the report.", to: "town-book" };
}

// ---------------------------------------------------------------- the whole report
function draw(root, r, o) {
  const charter = el("section", "", "sheet charter"), h = el("h1"), name = document.createElement("input");
  Object.assign(name, { value: o.name, maxLength: o.most, placeholder: "Name your town", autocomplete: "off", spellcheck: false });
  name.setAttribute("aria-label", "The town's name");
  const printed = el("span", o.name || title(r), "printed");
  name.oninput = () => { root.querySelectorAll(".printed, .named").forEach((e) => { e.textContent = name.value.trim() || title(r); }); o.rename(name.value); };
  h.append(name, printed);
  const seal = el("div", "", "seal");
  seal.append(el("span", r.bankrupt ? "Year" : r.final === null ? "So far" : "Final grade"), el("b", r.bankrupt ? r.year : r.final === null ? grade(r.stages.at(-1)?.grades[0]) : LETTERS[r.final]),
    el("span", r.bankrupt ? "Bankrupt" : r.final === null ? "Money" : FOCUS[r.focus]));
  const lead = el("p", `Founded on ${r.land < 5 ? "the land called " : ""}${land(r)}, on the ${LEVELS[r.level].toLowerCase()} level${short(r) ? "" : `, for a game of ${r.term.years} years`}. In year ${r.year} it is a ${rank(r).toLowerCase()} of ${people(r.people)}, with ${dollars(r.money)} in hand.`, "lead");
  const list = el("dl");
  for (const [k, v] of [["Rank", rank(r)], ["People", count(r.people)], ["Money", dollars(r.money)], [short(r) ? "Became a city" : `Reached ${count(r.term.goal)} people`, r.city ? `Year ${r.city}` : r.year < r.term.years && !r.bankrupt ? "Not yet" : "Never"]]) { const d = el("div"); d.append(el("dt", k), el("dd", v)); list.append(d); }
  charter.append(el("p", "Lot & Block: town charter", "over"), h, seal, lead, list, street(r));

  const years = el("section", "", "sheet years");
  const step = r.term.step, last = r.years.at(-1)?.year, ended = step > 1 ? `as every ${step === 2 ? "second" : "fourth"} year ended` : "as each year ended";
  years.append(el("h2", last === r.term.years ? NUMBERS[last] : last === 1 ? "One year" : `${last} years`), ...(step > 1 ? [el("p", `A column is ${NUMBERS[step]} years. The marks under it are for all of them.`, "small")] : []), el("h3", `People, ${ended}`), el("div", "", "people"), el("h3", `Money, ${ended}`), el("div", "", "money"));
  const more = el("details");
  more.append(el("summary", "The numbers as a table"), el("p", "People and money for each year are rounded a little, to fit in the code on the television.", "small"),
    table(["Year", "People", "Money", "What happened"], r.years.map((v) => [v.year, count(v.people), dollars(v.money), events(v).join(", ")]), "numbers"));
  years.append(more);

  const report = el("section", "", "sheet report"), two = el("div", "", "two"), side = el("div");
  const stages = r.stages.map((st, i) => { const k = el("span", `Year ${st.year}`, "key"); k.prepend(el("i", "", `s${3 - r.stages.length + i}`)); return k; });
  side.append(table(["", ...stages], SUBJECTS.map((n, i) => [n, ...r.stages.map((st) => grade(st.grades[i]))]), "grades"), el("p", "The outer ring is an A and the inner one an F.", "small"));
  if (r.stages.length) two.append(radar(r), side);
  const told = el("ul", "", "story");
  told.append(...story(r).map((t) => el("li", t)));
  report.append(el("h2", "What kind of town"), two, el("h3", "How it went"), told);

  const front = `A ${rank(r).toLowerCase()} of ${people(r.people)}, in its year ${r.year}. ${land(r)}, ${LEVELS[r.level].toLowerCase()} level.`;
  root.replaceChildren(...(r.town ? [cover(r, o.name || title(r), front)] : []), charter, ...(r.years.length ? [years, report] : []), ...(r.town ? pages(r, o.name || title(r)) : []));
  if (!r.town) root.append(moreCodes());
  if (r.years.length) charts(root, r);
  const again = el("p", "", "again"), a = el("a", "Play Lot & Block");
  a.href = "https://lot-and-block.retroverse.studio/";
  again.append(a);
  root.append(again);
}

const lowest = (list, get) => list.reduce((a, b) => (get(b.report) < get(a.report) ? b : a));
export default {
  id: "lot-and-block", name: "Lot & Block", yours: "Your towns",
  parse, key, title, draw, gather,
  book: (r) => !!r.town,
  resize: (root, r) => { if (r.years.length) charts(root, r); },
  line: (r) => `${rank(r)} of ${people(r.people)}, ${ending(r)}`,
  sorts: [{ key: "people", label: "Most people", get: (r) => -r.people }, { key: "money", label: "Most money", get: (r) => -r.money },
    { key: "grade", label: "Best final grade", get: (r) => (r.final === null ? 9 : r.final) }, { key: "city", label: "Soonest to its goal", get: (r) => (r.city ? r.city / r.term.years : 999) }],
  filters: [{ key: "term", label: "Length", get: (r) => `${r.term.years} years` }, { key: "land", label: "Land", get: land }, { key: "level", label: "Level", get: (r) => LEVELS[r.level] }, { key: "focus", label: "Focus", get: (r) => FOCUS[r.focus] }],
  bests(all) {
    const most = lowest(all, (r) => -r.people), rich = lowest(all, (r) => -r.money), out = [["Most people", count(most.report.people), most.name], ["Most money", dollars(rich.report.money), rich.name]];
    const cities = all.filter((r) => r.report.city && short(r.report));
    if (cities.length) { const c = lowest(cities, (r) => r.city); out.push(["Soonest a city", `Year ${c.report.city}`, c.name]); }
    return out;
  },
};
