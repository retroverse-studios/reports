// Last Spur's report: a Wanted poster, the ride journal, and the map as far as it has been ridden.
import { el as make } from "../shell.js";
import { el, s, text } from "../draw.js";
import { parse, key, newer, land, fmt } from "./link.js";
import { journal, open, tally, poster, title, line } from "./words.js";

// The likeness: twenty-four dots across, by an artist who was told about it. # ink, + half ink, o the light
const HATS = [
  ["........######..........", ".......########.........", ".......########.........", ".......########.........", ".......++++++++.........", ".....############.......", "..##################....", "....+++++++++++++......."],
  [".......###..###.........", "......##########........", "......##########........", "......##########........", "......++++++++++........", "...################.....", "#####################...", "..+++++++++++++++++....."],
  [".........####...........", "........######..........", ".......########.........", "......##########........", "......++++++++++........", "....##############......", "..##################....", ".#.+++++++++++++++.#...."],
];
const FACES = [
  [".......#oooooooo#.......", ".......#o##oo##o#.......", ".......#o#ooo#oo#.......", ".......#oooo+ooo#.......", ".......#ooo++ooo#.......", ".......#o######o#.......", ".......#+#oooo#+#.......", "........#++++++#........", ".........######........."],
  [".......#oooooooo#.......", ".......#o##oo##o#.......", ".......#o#ooo#oo#.......", ".......############.....", ".......#+#+#+#+#+###....", ".......##+#+#+#+##.##...", "........#+#+#+#+#...#...", ".........#+#+#+#........", "..........####.........."],
  [".......#oooooooo#.......", ".......#+##oo##+#.......", ".......#o#ooo#oo#.......", ".......#oooo+ooo#.......", ".......#ooo++ooo#.......", ".......#+++oo+++#.......", ".......#++####++#.......", "........#++++++#........", ".........######........."],
];
const COAT = ["......###++++++###......", "....#####+oooo+#####....", "..########+oo+########..", ".##########++##########.", ".####+#####oo#####+####.", "#####+#####oo#####+#####"];
function likeness(r) {
  const rows = [...HATS[r.id % 3], ...FACES[(r.id >> 1) % 3], ...COAT], g = s("svg", { viewBox: `0 0 48 ${rows.length * 2}`, class: "likeness", role: "img", "aria-label": "A rough drawing of a rider in a hat", "shape-rendering": "crispEdges" });
  rows.forEach((row, y) => { for (const m of row.matchAll(/#+|\++|o+/g)) g.append(s("rect", { x: m.index * 2, y: y * 2, width: m[0].length * 2, height: 2, class: { "#": "ink", "+": "half", o: "light" }[m[0][0]] })); });
  return g;
}

function bill(r, o) {                       // the poster
  const p = poster(r), box = el("section", "", `bill ${p.side === "i" ? "line" : "range"}`), sheet = el("div", "", "sheet-in"), name = make("input", "", { value: o.name, maxLength: Math.min(28, o.most), placeholder: "Put your name here", autocomplete: "off", spellcheck: false }), who = el("p", "", "who"), printed = el("span", o.name || "A rider in a hat", "printed"), list = el("ul");
  name.setAttribute("aria-label", "The name on the poster");
  name.oninput = () => { printed.textContent = name.value.trim() || "A rider in a hat"; o.rename(name.value); };
  who.append(name, printed);
  p.charges.forEach((c) => list.append(el("li", c)));
  sheet.append(el("h1", p.head), el("p", p.kind, "kind"), likeness(r), who, el("p", "for", "for"), list, el("p", `$${p.sum}`, "sum"), el("p", "Reward", "reward"), el("p", p.seen, "seen"), el("p", p.known, "seen"), el("p", p.sign, "sign"));
  box.append(sheet);
  return box;
}

function chart(r) {                         // the basin, as far as it has been ridden
  const U = 40, L = 26, ground = land(r.seed), g = s("svg", { viewBox: `0 0 ${16 * U + L + 4} ${16 * U + L + 4}`, class: "basin", role: "img", "aria-label": `Map of the Cinder Basin. ${r.charted.size} of 256 squares ridden. You are at ${fmt(r.x, r.y)}.` });
  for (let i = 0; i < 16; i++) g.append(text(L + (i + .5) * U, 17, "ABCDEFGHIJKLMNOP"[i], { class: "edge" }), text(12, L + (i + .5) * U + 5, i + 1, { class: "edge" }));
  g.append(s("rect", { x: L, y: L, width: 16 * U, height: 16 * U, class: "blank" }));
  for (const i of r.charted) {
    const x = L + (i & 15) * U, y = L + (i >> 4) * U, { kind, water } = ground[i], c = s("g", { transform: `translate(${x} ${y})` });
    c.append(s("rect", { width: U + .5, height: U + .5, class: kind }));
    const mark = { prairie: "M8 28v-6m4 6v-9m4 9v-6M25 16v-5m4 5v-7m4 7v-5", canyon: "M6 30l7-14h8l5 14M22 16l4-6h6l4 10", pine: "M11 31v-5m-6 0l6-12 6 12zM28 24v-4m-5 0l5-11 5 11z", alkali: "M7 12h5m8 6h6M10 27h5m12 4h5" }[kind];
    c.append(s("path", { d: mark, class: "sign" }));
    if (water) c.append(s("path", { d: "M3 36q5-5 10 0t10 0t10 0", class: "creek" }));
    g.append(c);
  }
  for (const [a, b] of r.E.wires) g.append(s("path", { d: `M${[a, b].map((i) => `${L + (r.E.places[i].x + .5) * U} ${L + (r.E.places[i].y + .5) * U}`).join("L")}`, class: "wire" }));
  const shown = r.E.places.filter((p, i) => r.known.has(i) || r.charted.has(p.y * 16 + p.x));
  r.E.places.forEach((p, i) => {
    if (!shown.includes(p)) return;
    const x = L + (p.x + .5) * U, y = L + (p.y + .5) * U, left = p.x > 13, below = p.y === 0 || shown.some((o) => o.y === p.y && o.x < p.x && p.x - o.x < 3);      // two names side by side: the second goes under
    g.append(i < 7 ? s("rect", { x: x - 6, y: y - 6, width: 12, height: 12, class: "town" }) : s("circle", { cx: x, cy: y, r: 5, class: "place" }), text(x + (left ? 8 : p.x < 1 ? -14 : 0), below ? y + 18 : y - 10, p.name, { class: "label", "text-anchor": left ? "end" : p.x < 1 ? "start" : "middle" }));
  });
  g.append(s("path", { d: `M${L + (r.x + .5) * U - 9} ${L + (r.y + .5) * U - 9}l18 18m0-18l-18 18`, class: "you" }));
  return g;
}

function draw(root, r, o) {
  const pages = el("section", "", "book"), j = journal(r), left = el("div", "", "leaf"), days = el("ol", "", "days");
  left.append(el("h2", "The ride journal"));
  if (j.before.length) { const b = el("div", "", "before"); b.append(el("h3", "Before I kept a journal"), ...j.before.map((t) => el("p", t))); left.append(b); }
  for (const { day, lines } of j.days) { const li = el("li"), all = el("div"); all.append(...lines.map((t) => el("p", t))); li.append(el("h3", `Day ${day}`), all); days.append(li); }
  left.append(j.days.length ? days : el("p", j.before.length ? "Nothing since." : "Nothing to write down yet. The pages are dry, which is more than can be said for the boots."));
  const todo = open(r);
  if (todo.length) { const n = el("div", "", "todo"), dl = el("dl"); for (const [k, v] of todo) { const d = el("div"); d.append(el("dt", k), el("dd", v)); dl.append(d); } n.append(el("h3", "Still to do"), dl); left.append(n); }
  pages.append(left);
  const map = el("section", "", "sheet map"), sum = el("dl", "", "tally");
  for (const [k, v] of tally(r)) { const d = el("div"); d.append(el("dt", k), el("dd", String(v))); sum.append(d); }
  const seed = r.seed.toString(16).toUpperCase().padStart(4, "0");
  map.append(el("h2", "The Cinder Basin"), el("p", `Seed ${seed}. The red cross is you, at ${fmt(r.x, r.y)}. White paper is where you have not been.`, "small"), chart(r), el("h2", "The tally"), sum);
  const again = el("p", "", "again"), link = el("a", "Play Last Spur");
  link.href = "https://last-spur.retroverse.studio/";
  again.append(link);
  root.replaceChildren(bill(r, o), pages, map, again);
}

export default {
  id: "last-spur", name: "Last Spur", yours: "Your rides", keep: "This ride is kept here now. Scan again later and it catches up.", newer, caught: "The journal has caught up with your ride.",
  parse, key, title, line, draw,
  sorts: [{ key: "day", label: "Longest ride", get: (r) => -r.day }, { key: "rich", label: "Most cash", get: (r) => -r.rich }],
  filters: [{ key: "end", label: "The wire", get: (r) => (r.story === 9 ? "Poles pulled" : r.story === 8 ? "Wire spliced" : "Not finished") }],
  bests(all) {
    const top = (f) => all.reduce((a, b) => (f(b.report) > f(a.report) ? b : a)), rich = top((r) => r.rich), won = top((r) => r.won), far = top((r) => r.charted.size);
    return [["Rides", String(all.length), `${all.filter((a) => a.report.story > 7).length} to the end`], ["Most cash", `$${rich.report.rich}`, rich.name], ["Showdowns won", String(won.report.won), won.name], ["Most ground ridden", `${Math.round(far.report.charted.size / 2.56)}%`, far.name]];
  },
};
