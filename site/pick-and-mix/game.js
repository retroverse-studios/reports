// Pick & Mix's report: a certificate for the winner, one for everybody else who wants it, and how the party went.
import { el as make } from "../shell.js";
import { el, s, text, table } from "../draw.js";
import { parse, key, bag } from "./link.js";
import { LETTERS, WORDS, names, joined, called, honour, prizes, facts, line, title, some } from "./count.js";

const HOME = "https://pick-and-mix.retroverse.studio/", PICTURES = ["lolly", "toffee", "jelly", "allsort"], METAL = ["gold", "silver", "bronze"];

// One of the game's own pictures, its foot on y, x in its middle, u high to a dot. A dot of the television is wider than it is high.
function sprite(rows, ink, x, y, u) {
  const W = u * 1.6, g = s("g", { fill: ink }), left = x - rows[0].length * W / 2, high = y - rows.length * u;
  rows.forEach((t, i) => { for (const m of t.matchAll(/X+/g)) g.append(s("rect", { x: left + m.index * W, y: high + i * u, width: m[0].length * W + .15, height: u + .15 })); });
  return g;
}
const icon = (rows, ink, cls) => { const g = s("svg", { viewBox: `0 0 ${rows[0].length * 1.6} ${rows.length}`, class: cls, "aria-hidden": "true" }); g.append(sprite(rows, ink, rows[0].length * .8, rows.length, 1)); return g; };
const sweet = (r, one, cls) => { const w = r.E.sweets[one.seat]; return icon(w.dots, w.ink, cls); };

// Everybody where they finished, in the cartridge's own shapes.
function podium(r, say) {
  const wide = 360, foot = 150, g = s("svg", { viewBox: `0 0 ${wide} 176`, class: "podium", role: "img", "aria-label": r.order.map((o) => `${say(o)}: ${WORDS[o.place]}`).join(", ") });
  const x = r.order.length > 2 ? [150, 72, 228, 306] : [219, 141];
  r.order.forEach((o, i) => {
    const w = r.E.sweets[o.seat], high = [0, 72, 48, 26, 0][o.place];
    if (high) g.append(s("rect", { x: x[i] - 39, y: foot - high, width: 78, height: high, class: METAL[o.place - 1] }), text(x[i], foot - high + 21, o.place, { class: "step" }));
    g.append(sprite(w.dots, w.ink, x[i], foot - high, 3.3), text(x[i], 170, say(o), { class: "who" }));
  });
  return g;
}

function medals(one) {
  const d = el("div", "", "medals");
  METAL.forEach((m, i) => {
    if (!one.medals[i]) return;
    const p = el("p"), g = s("svg", { viewBox: "0 0 40 56", "aria-hidden": "true" });
    g.append(s("path", { d: "M8 0h10l6 20-8 4z", fill: "#e8455c" }), s("path", { d: "M32 0H22l-6 20 8 4z", fill: "#4f94f5" }), s("circle", { cx: 20, cy: 37, r: 17, class: m }), s("circle", { cx: 20, cy: 37, r: 12.5, class: "ring" }), text(20, 43, one.medals[i], { class: "n" }));
    p.append(g, el("span", some(one.medals[i], m).split(" ")[1]));
    d.append(p);
  });
  if (!d.childElementCount) d.append(el("p", "No medals, and no hard feelings", "none"));
  return d;
}

function certificate(r, one, say) {
  const h = honour(r, one, say), c = el("section", "", `cert ${PICTURES[one.seat]}`), card = el("div", "", "card"), art = make("img", "", { src: `${PICTURES[one.seat]}.jpg`, alt: `${r.E.sweets[one.seat].name} jumping for joy in a sweet shop`, width: 900, height: 900 });
  const sign = el("div", "", "sign");
  sign.append(el("span", "Date"), el("span", "Witnessed by"));
  card.append(el("p", "Pick & Mix", "game"), el("h1", h.head), art, el("p", say(one), "name"));
  if (one.cpu) card.append(el("p", "played by the computer", "cpu"));
  card.append(el("p", h.rank, "rank"), el("p", h.line, "line"), medals(one), podium(r, say), sign);
  c.append(card);
  return c;
}

// Points as a bar, by what they came from.
function bars(r, say) {
  const most = r.champ.points || 1, box = el("div", "", "bars");
  for (const o of r.order) {
    const row = el("div", "", "bar"), b = el("div", "", "run"), parts = [...o.medals.map((m, i) => [METAL[i], m * (3 - i), some(m, METAL[i])]), ["squares", Math.max(0, o.squares), "duels and squares alone"]];
    for (const [cls, points, why] of parts) if (points) { const p = el("span", points / most > .05 ? String(points) : "", cls); p.style.width = `${100 * points / most}%`; p.title = `${some(points, "point")}: ${why}`; b.append(p); }
    row.append(sweet(r, o, "px"), el("b", say(o)), b, el("strong", String(o.points)));
    box.append(row);
  }
  box.setAttribute("role", "img");
  box.setAttribute("aria-label", "Points, by what they came from. The table below has the same in figures.");
  return box;
}

function draw(root, r, o) {
  let list = names(r, o.name), shown = r.champ;
  const say = (one) => called(r, list, one), stage = el("div", "", "stage"), rest = el("div", "", "others"), report = el("div"), people = el("section", "", "people"), row = el("div", "", "seats");
  const paint = () => {
    stage.replaceChildren(certificate(r, shown, say));
    rest.replaceChildren(...r.order.filter((one) => one !== shown).map((one) => certificate(r, one, say)));
    row.querySelectorAll("button").forEach((b) => { b.setAttribute("aria-pressed", String(Number(b.dataset.seat) === shown.seat)); });
    const sheet = el("section", "", "sheet"), got = prizes(r, say), extra = r.board && r.seats.some((one) => one.squares);
    sheet.append(el("p", "Pick & Mix", "mast"), el("h2", "How it went"), bars(r, say));
    const scale = el("p", "", "key");
    for (const [c, t] of [["gold", "Golds, 3 points"], ["silver", "Silvers, 2"], ["bronze", "Bronzes, 1"], ...(extra ? [["squares", "Duels and squares alone"]] : [])]) { const k = el("span"); k.append(el("i", "", c), t); scale.append(k); }
    sheet.append(scale, table(["", "Gold", "Silver", "Bronze", ...(extra ? ["Squares"] : []), "Points"], r.order.map((one) => [say(one) + (one.cpu ? " (computer)" : ""), ...one.medals, ...(extra ? [Math.max(0, one.squares)] : []), one.points]), "sums"));
    if (got.length) {
      const ul = el("ul", "", "prizes");
      ul.append(...got.map(([one, prize, why]) => { const li = el("li"), d = el("div"); d.append(el("b", prize), el("span", say(one), "to"), el("span", why)); li.append(sweet(r, one, "px"), d); return li; }));
      sheet.append(el("h2", "Special mentions"), ul);
    }
    const dl = el("dl", "", "facts");
    for (const [t, v] of facts(r)) { const d = el("div"); d.append(el("dt", t), el("dd", v)); dl.append(d); }
    const inside = el("ul", "", "bag"), ink = r.E.sweets.map((w) => w.ink);
    inside.append(...r.inBag.map((g, i) => { const li = el("li"); li.append(icon(r.E.games[g].dots, ink[i % 4], "px"), el("span", r.E.games[g].name)); return li; }));
    sheet.append(el("h2", "The party"), dl, el("h3", r.inBag.length > 1 ? `In the bag: ${bag(r)}` : "In the bag"), inside);
    report.replaceChildren(sheet);
  };
  for (const one of [...r.seats]) {                               // a card for each seat, in the order they sit
    const own = r.E.sweets[one.seat].name, card = el("div", "", "seat"), see = make("button", one === r.champ ? "The champion's" : "Their certificate", { type: "button", className: "btn", onclick: () => { shown = one; paint(); } }), who = make("input", "", { value: list[r.seats.indexOf(one)], maxLength: LETTERS, placeholder: own, autocomplete: "off", spellcheck: false, disabled: one.cpu });
    who.setAttribute("aria-label", `Who was ${own}?`);
    if (one.cpu) who.placeholder = "The computer";
    who.oninput = () => { list[r.seats.indexOf(one)] = who.value.replace(/\//g, "").trim(); o.rename(joined(r, list)); paint(); };
    see.dataset.seat = one.seat;
    see.setAttribute("aria-label", `Show ${own}'s certificate`);
    card.append(sweet(r, one, "px"), who, see);
    row.append(card);
  }
  const every = make("button", "Print one for everybody", { type: "button", className: "btn", onclick: () => { document.body.classList.add("everybody"); window.print(); } });
  people.append(el("h2", "Who was who?"), el("p", "Type the names and they go on the certificates. They stay on this device."), row, every);
  const again = el("p", "", "again"), a = el("a", "Play again");
  a.href = HOME;
  again.append(a);
  root.replaceChildren(stage, people, rest, report, again);
  paint();
}
window.addEventListener("afterprint", () => document.body.classList.remove("everybody"));

export default {
  id: "pick-and-mix", name: "Pick & Mix", yours: "Your parties",
  parse, key, title, draw, line,
  sorts: [{ key: "close", label: "Closest", get: (r) => r.champ.points - r.order[1].points }, { key: "points", label: "Most points", get: (r) => -r.champ.points }, { key: "long", label: "Longest", get: (r) => -r.turns * (r.board ? 4 : 1) }],
  filters: [{ key: "how", label: "Played as", get: (r) => (r.board ? "The board" : "A party") }, { key: "who", label: "Won by", get: (r) => r.E.sweets[r.champ.seat].name }, { key: "level", label: "Level", get: (r) => ["Easy", "Normal", "Hard"][r.level] }],
  bests(all) {
    const wins = new Map();
    for (const { name, report: r } of all) { const who = r.champ.cpu ? "The computer" : called(r, names(r, name), r.champ), k = who.toLowerCase(); wins.set(k, { who, n: (wins.get(k)?.n || 0) + 1 }); }
    const best = Math.max(...[...wins.values()].map((w) => w.n)), had = [...wins.values()].filter((w) => w.n === best), low = all.reduce((a, b) => (gap(b.report) < gap(a.report) ? b : a)), high = all.reduce((a, b) => (b.report.champ.points > a.report.champ.points ? b : a));
    return [["Parties", String(all.length), ""], ["Most wins", String(best), had.length > 2 ? `${had.length} of you level` : had.map((w) => w.who).join(" and ")], ["Closest", `${gap(low.report)} in it`, low.name], ["Most points", String(high.report.champ.points), called(high.report, names(high.report, high.name), high.report.champ)]];
  },
};
const gap = (r) => r.champ.points - r.order[1].points;
