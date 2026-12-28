// Many Worlds' report: a run told again as a booklet, with its bars as charts.
import { parse, key } from "./link.js";
import { el, s, text, table, and } from "../draw.js";

const make = (tag, props) => Object.assign(document.createElement(tag), props);

const LOW = { of: 1, on: 1, the: 1, and: 1, a: 1 };
const proper = (t) => t.toLowerCase().replace(/[a-z]+/g, (m, i) => (i && LOW[m] ? m : m[0].toUpperCase() + m.slice(1)));
const world = (r) => proper(r.world.title), stat = (r, i) => proper(r.world.stats[i]);
const NUMBERS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"];
const how = (r) => (r.won ? "You made it" : r.end.kind === "low" ? `No ${stat(r, r.end.stat)} left` : `Too much ${stat(r, r.end.stat)}`);
const cards = (n) => (n === 1 ? "1 card" : `${n} cards`), sign = (v) => (v > 0 ? "+" : "\u2212") + Math.abs(v);
const title = (r) => `${world(r)}, tale ${r.tale}`;
const game = (r) => (r.stakes === 2 ? "difficulty A" : "difficulty B");
const said = (r, i) => r.world.cards[r.steps[i].card].a[r.steps[i].side];

// ---------------------------------------------------------------- the cartridge's own pictures: 96 dots by 25 rows, a colour a row
function picture(r, n, label) {
  const p = r.world.pics[n], g = s("svg", { viewBox: "0 0 1152 350", class: "pic", ...(label ? { role: "img", "aria-label": label } : { "aria-hidden": "true" }) });
  g.append(s("rect", { width: 1152, height: 350, class: "night" }));
  p.rows.forEach((hex, y) => {
    let d = "", from = -1;
    const row = [...hex].map((c) => parseInt(c, 16).toString(2).padStart(4, "0")).join("") + "0";
    for (let x = 0; x <= 96; x++) {
      if (row[x] === "1" && from < 0) from = x;
      if (row[x] !== "1" && from >= 0) { d += `M${from * 12} ${y * 14}h${(x - from) * 12}v14H${from * 12}z`; from = -1; }
    }
    if (d) g.append(s("path", { d, fill: "#" + p.colours[y] }));
  });
  return g;
}
function icon(r, i) {
  const d = r.world.icons[i].flatMap((v, y) => Array.from({ length: 7 }, (_, x) => (v >> (7 - x) & 1 ? `M${x * 6} ${y * 7}h6v7h-6z` : ""))).join("");
  const g = s("svg", { viewBox: "0 0 42 35", class: "icon", "aria-hidden": "true" });
  g.append(s("path", { d, fill: "#" + r.world.hues[i] }));
  return g;
}

// ---------------------------------------------------------------- what happened, from the run alone
export function story(r) {
  const out = [], w = r.world, n = r.steps.length;
  let near = null;
  r.steps.slice(0, -1).forEach((v, i) => v.after.forEach((x, k) => { const d = Math.min(x, 20 - x); if (d <= 3 && (!near || d < near.d)) near = { d, i, k, x }; }));
  if (near) out.push(`Your closest call was at card ${near.i + 1}, when ${stat(r, near.k)} ${near.x < 10 ? "was down to" : "was up to"} ${near.x} of 20.`);
  else if (n > 1) out.push("Until the last card no bar came within three points of either end.");
  const late = r.steps.findIndex((v) => v.late);
  if (late >= 0) out.push(`The stakes went up at card ${late + 1}: from there every answer moved its bars ${r.stakes === 2 ? "two points" : "one point"} further.`);
  const back = r.steps.flatMap((v, i) => (v.because === null || v.because === undefined ? [] : [i + 1]));
  if (back.length) out.push(`${back.length === 1 ? "Card" : "Cards"} ${and(back)} came because of something you had done.`);
  const last = r.steps[n - 1], up = last.late ? ` It would have been safe earlier, before the stakes went up.` : "";
  if (!r.won) {
    const k = r.end.stat, safe = w.cards[last.card].fx[last.side].every((f, i) => last.before[i] + f > 0 && last.before[i] + f < 20);
    const both = last.after.flatMap((v, i) => (i !== k && (v === 0 || v === 20) ? [`${stat(r, i)} ${v ? "filled up" : "ran out"}`] : []));
    out.push(`${stat(r, k)} stood at ${last.before[k]}, and your last answer moved it by ${sign(last.fx[last.side][k])}.${safe ? up : ""}`);
    if (both.length) out.push(`${and(both)} on the same answer.`);
  } else out.push(`This is one of the world's ${NUMBERS[w.wins]} good endings.`);
  out.push(`You saw ${n} of the ${w.cards.length} cards in this world.`);
  return out;
}

// ---------------------------------------------------------------- the four bars, card by card
function bars(root, r) {
  const box = root.querySelector(".bars"), W = Math.max(280, box.clientWidth || 640), H = 78, L = 74, R = 40, n = r.steps.length, at = (i) => L + (W - L - R) * i / n;
  const points = [r.world.start, ...r.steps.map((v) => v.after)], say = box.parentNode.querySelector(".say");
  const g = s("svg", { viewBox: `0 0 ${W} ${4 * H + 26}`, class: "chart", role: "img", "aria-label": "The four bars after each card. The table below has the numbers." }), y = (k, v) => k * H + 10 + (H - 22) * (1 - v / 20);
  r.world.stats.forEach((_, k) => {
    const c = "#" + r.world.hues[k];
    g.append(s("rect", { x: L, y: y(k, 20), width: W - L - R, height: y(k, 17) - y(k, 20), class: "edge" }), s("rect", { x: L, y: y(k, 3), width: W - L - R, height: y(k, 0) - y(k, 3), class: "edge" }));
    for (const v of [0, 20]) g.append(s("line", { x1: L, x2: W - R, y1: y(k, v), y2: y(k, v), class: "base" }));
    g.append(text(0, y(k, 10) + 5, stat(r, k), { class: "strong" }));
    g.append(s("polyline", { points: points.map((p, i) => `${at(i)},${y(k, p[k])}`).join(" "), class: "line", stroke: c }));
    points.forEach((p, i) => g.append(s("circle", { cx: at(i), cy: y(k, p[k]), r: 4, fill: c, class: "dot" })));
    const end = points[n][k];
    if (!r.won && r.end.stat === k) g.append(s("circle", { cx: at(n), cy: y(k, end), r: 9, class: "out" }));
    g.append(text(W - R + 14, y(k, end) + 5, end, { class: "strong" }));
  });
  const every = (W - L - R) / n < 26 ? 2 : 1;
  for (let i = every; i <= n; i += every) g.append(text(at(i), 4 * H + 18, i, { "text-anchor": "middle" }));
  g.append(text(0, 4 * H + 18, "Card"));
  const hair = s("line", { y1: 6, y2: 4 * H, class: "hair", visibility: "hidden" });
  g.append(hair);
  const tell = (i) => { say.textContent = `${i ? `After card ${i}` : "At the start"}: ${and(r.world.stats.map((_, k) => `${stat(r, k)} ${points[i][k]}`))}.`; };
  g.addEventListener("pointermove", (e) => {
    const b = g.getBoundingClientRect(), i = Math.max(0, Math.min(n, Math.round(((e.clientX - b.left) * W / b.width - L) * n / (W - L - R))));
    hair.setAttribute("x1", at(i)); hair.setAttribute("x2", at(i)); hair.setAttribute("visibility", "visible");
    tell(i);
  });
  g.addEventListener("pointerleave", () => { hair.setAttribute("visibility", "hidden"); tell(n); });
  tell(n);
  box.replaceChildren(g);
}

// ---------------------------------------------------------------- the tale, a card at a time
function moves(r, fx) {
  const p = el("p", "", "moves");
  fx.forEach((v, i) => { if (v) { const one = el("span", ` ${stat(r, i)} ${sign(v)}`); one.prepend(icon(r, i)); p.append(one); } });
  return p;
}
function card(r, v, i) {
  const c = r.world.cards[v.card], li = el("li", "", "card"), top = el("p", `Card ${i + 1}`, "no");
  if (v.because !== null && v.because !== undefined) top.append(el("span", `Because at card ${v.because + 1} you chose \u201c${said(r, v.because)}\u201d`));
  else if (v.led) top.append(el("span", "Straight from your last answer"));
  li.append(picture(r, c.pic), top, el("p", c.q, "ask"));
  const list = el("ul", "", "answers");
  [0, 1].forEach((side) => {
    const a = el("li", "", side === v.side ? "mine" : "other");
    a.append(el("b", c.a[side]), ...(side === v.side ? [el("span", "Your answer", "mark")] : []), moves(r, v.fx[side]));
    list.append(a);
  });
  li.append(list);
  return li;
}

function draw(root, r, o) {
  const front = el("section", "", "sheet cover"), h = el("h1"), name = make("input", { value: o.name, maxLength: o.most, placeholder: "Name your tale", autocomplete: "off", spellcheck: false });
  name.setAttribute("aria-label", "The tale's name");
  name.oninput = () => { root.querySelectorAll(".printed").forEach((e) => { e.textContent = name.value.trim() || world(r); }); o.rename(name.value); };
  h.append(name, el("span", o.name || world(r), "printed"));
  const art = make("img", { src: `art/${r.world.folder}.jpg`, alt: "", width: 960, height: 721, onerror: () => art.remove() }), words = el("div", "", "words");
  words.append(el("p", `Many Worlds: ${world(r)}`, "over"), h, el("p", how(r), r.won ? "stamp won" : "stamp"),
    el("p", `Tale ${r.tale}, told in ${cards(r.steps.length)} at ${game(r)}.`, "lead"));
  front.append(art, words);

  const went = el("section", "", "sheet went"), told = el("ul", "", "story");
  told.append(...story(r).map((t) => el("li", t)));
  const more = el("details");
  more.append(el("summary", "The bars as a table"), table(["After card", ...r.world.stats.map((_, i) => stat(r, i))], [["Start", ...r.world.start], ...r.steps.map((v, i) => [i + 1, ...v.after])], "numbers"));
  went.append(el("h2", "How it went"), told, el("h3", "The four bars"), el("p", "A bar that touches the top or the bottom ends the tale. The shaded edges are where it flashes.", "small"), el("div", "", "bars"), el("p", "", "say"), more);

  const tale = el("section", "", "sheet tale"), all = make("button", { type: "button", className: "btn", id: "others" }), row = el("div", "", "tools"), list = el("ol");
  const show = (on) => { tale.classList.toggle("both", on); all.setAttribute("aria-pressed", on); all.textContent = on ? "Hide what the other answers would have done" : "Show what the other answers would have done"; };
  all.onclick = () => show(!tale.classList.contains("both"));
  show(false);
  row.append(all, el("p", "It gives some of the world away, so leave it if you mean to play it again.", "small"));
  list.append(...r.steps.map((v, i) => card(r, v, i)));
  tale.append(el("h2", "The tale"), row, list);

  const end = el("section", "", "sheet end");
  end.append(picture(r, r.end.pic), el("p", how(r), r.won ? "stamp won" : "stamp"), el("p", r.end.text, "last"));
  const again = el("p", "", "again"), a = el("a", "Play Many Worlds");
  a.href = "https://many-worlds.retroverse.studio/";
  again.append(a);
  root.replaceChildren(front, went, tale, end, again);
  bars(root, r);
}

export default {
  id: "many-worlds", name: "Many Worlds", yours: "Your tales",
  parse, key, title, draw,
  resize: bars,
  line: (r) => `${world(r)}: ${how(r).toLowerCase().replace(stat(r, r.end.stat ?? 0).toLowerCase(), stat(r, r.end.stat ?? 0))}, ${cards(r.steps.length)}, ${game(r)}`,
  sorts: [{ key: "long", label: "Longest", get: (r) => -r.steps.length }, { key: "short", label: "Shortest", get: (r) => r.steps.length }],
  filters: [{ key: "world", label: "World", get: world }, { key: "end", label: "Ending", get: (r) => (r.won ? "Made it" : "Did not") }, { key: "game", label: "Difficulty", get: (r) => (r.stakes === 2 ? "A" : "B") }],
  bests(all) {
    const runs = all.map((a) => a.report), won = runs.filter((r) => r.won), ends = new Set(runs.map((r) => `${r.world.folder} ${r.ending}`)), out = [];
    const worlds = [...new Map(runs.map((r) => [r.world.folder, r.world])).values()], met = new Set(runs.flatMap((r) => r.steps.map((v) => `${r.world.folder} ${r.world.cards[v.card].id}`)));
    const where = worlds.length === 1 ? `in ${proper(worlds[0].title)}` : `in the ${NUMBERS[worlds.length] || worlds.length} worlds here`;
    out.push(["Tales you came through", `${won.length} of ${runs.length}`, ""], ["Endings found", `${ends.size} of ${worlds.reduce((n, w) => n + 8 + w.wins, 0)}`, where], ["Cards seen", `${met.size} of ${worlds.reduce((n, w) => n + w.cards.length, 0)}`, where]);
    return out;
  },
};
