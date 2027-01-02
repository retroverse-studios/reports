// Last Lamp Down's report: the Lamplighter's Log.
import { el as make } from "../shell.js";
import { el, s, text, table, count } from "../draw.js";
import { parse, key } from "./link.js";
import * as survey from "./survey.js";
import { code as saveCode } from "./code.js";
import { title as titled, line as lined, opening, spent, measures, lessons, praise, stands, below, clock, done, Big } from "./words.js";

const TOOL = ["Pick", "Coat", "Lamp"], FLAME = "M0 -11C3 -6 7 -3 7 3A7 7 0 0 1 -7 3C-7 0 -5 -2 -4 -4C-3 -2 -2 -1 -1 -1C-2 -5 -1 -8 0 -11z";

const title = (r) => (r.survey ? survey.title(r) : titled(r)), line = (r) => (r.survey ? survey.line(r) : lined(r));

// A survey is joined to the one in the book, if there is one. A link somebody sent is only looked at, until it is saved.
function joined(code, saved) {
  const old = survey.parse(code) && saved.find((c) => survey.parse(c));
  return old ? survey.join(old, code) : code;
}
const gather = (code, scans, saved) => ({ code: new URLSearchParams(location.search).has("look") ? code : joined(code, saved) });

function fires(r) {                          // five hearths, one under another as they are in the shaft, but lying down
  const g = s("svg", { viewBox: "0 0 500 84", role: "img", class: "fires", "aria-label": r.strata.map((v) => `${v.name}: ${v.lit ? "lit" : "cold"}`).join(". ") });
  g.append(s("path", { class: "rope", d: "M40 46H460" }));
  r.strata.forEach((v, i) => {
    const x = 50 + 100 * i, one = s("g", { class: v.lit ? "fire lit" : "fire", style: `--hue:${v.hue}` });
    one.append(s("circle", { cx: x, cy: 46, r: 27 }), s("path", { transform: `translate(${x} 48) scale(1.7)`, d: FLAME }));
    g.append(one);
  });
  return g;
}

function line_(r) {                          // the whole time below, left to right: the fires over the line, the smith under it
  const W = window.innerWidth < 600 ? 360 : 640, L = 16, R = 16, end = Math.max(r.time, ...r.strata.map((v) => v.at), ...r.bought.map((b) => b.at), 1), X = (t) => L + (W - L - R) * t / end;
  const marks = r.strata.filter((v) => v.lit && v.at).map((v) => { const x = X(v.at), left = x > W - 84; return { x, v, left, from: left ? x - 78 : x - 9, to: left ? x + 9 : x + 78 }; }), buys = r.bought.map((b) => { const x = Math.min(W - 30, Math.max(30, X(b.at))); return { x: X(b.at), at: x, b, from: x - 34, to: x + 34 }; });
  const rows = (list) => { const ends = []; for (const m of list.sort((a, b) => a.from - b.from)) { let k = ends.findIndex((e) => m.from >= e); if (k < 0) k = ends.length; ends[k] = m.to; m.row = k; } return Math.max(1, ends.length); };      // no two labels of a row meet
  const up = rows(marks), down = rows(buys), Y = 24 + 40 * up, tall = Y + 34 + 20 * (buys.length ? down : 0);
  const g = s("svg", { viewBox: `0 0 ${W} ${tall}`, role: "img", class: "when", "aria-label": [...marks.map((m) => `Furnace ${m.v.n} lit at ${clock(m.v.at)}`), ...buys.map((m) => `${TOOL[m.b.tool]} step ${m.b.step} bought at ${clock(m.b.at)}`)].join(". ") || "Nothing lit and nothing bought." });
  g.append(s("path", { class: "base", d: `M${L} ${Y}H${W - R}` }));
  const step = [60, 300, 600, 900, 1800, 3600].find((v) => end / v <= 8) || 7200;
  for (let t = step; t < end; t += step) g.append(s("path", { class: "tick", d: `M${X(t)} ${Y - 4}v8` }));
  for (const m of marks) { const y = Y - 26 - 40 * m.row; g.append(s("path", { class: "stalk", d: `M${m.x} ${Y}V${y + 9}` }), s("path", { class: "flame", style: `--hue:${m.v.hue}`, transform: `translate(${m.x} ${y})`, d: FLAME }), text(m.x + (m.left ? -12 : 12), y + 5, clock(m.v.at), { "text-anchor": m.left ? "end" : "start" })); }
  for (const m of buys) { const y = Y + 24 + 20 * m.row; g.append(s("path", { class: "stalk", d: `M${m.x} ${Y}V${y - 11}` }), text(m.at, y, `${TOOL[m.b.tool]} ${m.b.step}`, { "text-anchor": "middle", class: "buy" })); }
  return g;
}

function bars(rows, total) {
  const ul = el("ul", "", "bars"), top = Math.max(1, ...rows.map((v) => v[1]));
  for (const [what, n] of rows) {
    const li = el("li"), bar = el("i"), track = el("span", "", "track");
    bar.style.width = `${Math.max(1, 100 * n / top)}%`;
    track.append(bar);
    li.append(el("span", what, "what"), track, el("b", count(n)), el("span", total ? `${Math.round(100 * n / total)}%` : "", "part"));
    ul.append(li);
  }
  return ul;
}

function draw(root, r, o) {
  const cover = el("section", "", "leaf cover"), h = el("h1"), name = make("input", "", { value: o.name, maxLength: o.most, placeholder: "Write a name here", autocomplete: "off", spellcheck: false });
  name.setAttribute("aria-label", "A name for this descent");
  name.oninput = () => { root.querySelector(".printed").textContent = name.value.trim() || title(r); o.rename(name.value); };
  h.append(name, el("span", o.name || title(r), "printed"));
  if (r.survey) {
    const leaves = survey.draw(r), last = el("p", "", "again"), a = el("a", "The Surveyor's Book: empty sheets to print, and the finished maps");
    a.href = "https://last-lamp-down.retroverse.studio/survey.html";
    last.append(a);
    leaves[0].prepend(el("p", "The Lamplighter\u2019s Log", "mast"), h);
    root.replaceChildren(...leaves, last);
    return;
  }
  const facts = el("dl", "", "facts"), good = praise(r);
  for (const [k, v] of [["Time below", clock(r.time)], ["Falls", r.falls], ["Trips down", r.trips], ["Creatures beaten", r.kills], ["Cinders won", count(r.gain)], ["Caches opened", `${r.opened} of ${r.caches.length}`], ["Verses read", `${r.verses} of 5`], ["Lamp", r.gentle ? "Gentle" : "Full"]]) { const d = el("div"); d.append(el("dt", k), el("dd", String(v))); facts.append(d); }
  cover.append(el("p", "The Lamplighter\u2019s Log", "mast"), h, fires(r), ...opening(r).map((t) => el("p", t, "said")), facts);
  if (good.length) { const ul = el("ul", "", "good"); ul.append(...good.map((t) => el("li", t))); cover.append(ul); }

  const way = el("section", "", "leaf");
  way.append(el("h2", "The way down"), line_(r), el("p", "Each flame is a furnace, at the time it caught. Under the line is what the smith sold. Only time below is counted.", "small"));
  const seen = r.strata.filter((v) => v.time || v.lit), wide = el("div", "", "wide");
  if (seen.length) {
    const t = table(["", "Time", "Trips", "Falls", "Hearts lost", "Beaten", "Won", "Burned", "Verse"], seen.map((v) => [v.name, clock(v.time), v.trips, v.falls, v.hurt, v.kills, count(v.gain), count(v.burn), v.verse ? "Read" : "Not read"]), "strata");
    seen.forEach((v, i) => t.tBodies[0].rows[i].style.setProperty("--hue", v.hue));
    wide.append(t);
    wide.tabIndex = 0;
    wide.setAttribute("role", "region");
    wide.setAttribute("aria-label", "Each part of the shaft");
    way.append(wide);
  }

  const money = el("section", "", "leaf"), out = spent(r), sum = out.reduce((a, v) => a + v[1], 0);
  money.append(el("h2", "Where the light went"));
  if (out.length) money.append(el("p", `She picked up ${count(r.gain)} cinders${r.found ? `, and got ${count(r.found)} back from lanterns she had dropped` : ""}.`), bars(out, sum));
  const ms = measures(r);
  if (ms.length) { const dl = el("dl", "", "measures"); for (const [k, v, t] of ms) { const d = el("div"); d.append(el("dt", k), el("dd", v), el("dd", t, "small")); dl.append(d); } money.append(dl); }

  const kit = el("section", "", "leaf"), have = el("ul", "", "kit");
  for (const [i, t] of r.E.tools.entries()) { const li = el("li"); li.append(el("b", TOOL[i]), el("span", "\u25cf".repeat(r.tools[i]) + "\u25cb".repeat(3 - r.tools[i]), "dots"), el("span", Big(t.now[r.tools[i]]))); li.children[1].setAttribute("aria-label", `${r.tools[i]} of 3 steps`); li.children[1].setAttribute("role", "img"); have.append(li); }
  kit.append(el("h2", "What she carried"), have);
  if (r.flared) kit.append(el("h3", "Flares used"), bars(r.E.flares.map((t, i) => [t, r.flares[i]]).filter((v) => v[1])));
  const next = lessons(r);
  if (next.length) { const d = el("div", "", "next"); d.append(el("h2", done(r) ? "For the next lamplighter" : "For the next trip"), ...next.map((t) => el("p", t))); kit.append(d); }

  // where it stands: what stopped her, what is still there, and the way to go on
  const stand = el("section", "", "leaf"), now = stands(r), left = below(r);
  if (now.length) {
    stand.append(el("h2", "Where it stands"), ...now.map((t) => el("p", t)), el("h3", "To go on from here"), el("p", saveCode(r), "save"),
      el("p", "Choose ENTER A SAVE CODE on the title. It brings back her tools, the lit fires, the verses and the bank, to the nearest eight cinders. What was in her pocket stays below.", "small"));
  }
  if (left.length) { const ul = el("ul", "", "left"); ul.append(...left.map((t) => el("li", t))); stand.append(el("h2", "Still down there"), ul); }
  const map = (o.saved || []).map((c) => survey.parse(c)).find(Boolean), maps = map ? survey.draw(map).slice(1) : [];
  if (maps.length) maps[0].prepend(el("p", `Her maps, from the survey in this log: ${survey.share(map)}% of the shaft. They show only where she has walked.`, "said"));

  const again = el("p", "", "again"), link = el("a", "Play Last Lamp Down");
  link.href = "https://last-lamp-down.retroverse.studio/";
  again.append(link);
  root.replaceChildren(...[cover, stand.children.length ? stand : null, way, money, kit, ...maps, again].filter(Boolean));
}

export default {
  id: "last-lamp-down", name: "Last Lamp Down", yours: "Your Lamplighter\u2019s Log", keep: "This is in your log now.",
  parse, key, title, line, draw, gather, joined,
  newer: (now, old) => !!now.survey && (now.steps > old.steps || now.code !== old.code), caught: "The survey in your log is up to date.",
  sorts: [{ key: "time", label: "Shortest", get: (r) => (r.survey ? 1e9 : r.time) }, { key: "falls", label: "Fewest falls", get: (r) => (r.survey ? 1e9 : r.falls) }, { key: "verses", label: "Most verses", get: (r) => (r.survey ? 1e9 : -r.verses) }],
  filters: [{ key: "end", label: "Fires", get: title }, { key: "lamp", label: "Lamp", get: (r) => (r.survey ? "No lamp" : r.gentle ? "Gentle" : "Full") }],
  bests(both) {
    const all = both.filter((a) => !a.report.survey);
    if (!all.length) return [];
    const whole = all.filter((a) => done(a.report) && !a.report.resumed), out = [["Descents", String(all.length), `${all.filter((a) => done(a.report)).length} with all five lit`]];
    if (whole.length) {
      const pick = (get) => whole.reduce((a, b) => (get(b.report) < get(a.report) ? b : a)), quick = pick((r) => r.time), safe = pick((r) => r.falls);
      out.push(["Shortest", clock(quick.report.time), quick.name], ["Fewest falls", String(safe.report.falls), safe.name]);
    }
    out.push(["Most verses", `${Math.max(...all.map((a) => a.report.verses))} of 5`, ""]);
    return out;
  },
};
