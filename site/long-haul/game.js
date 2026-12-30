// Long Haul's report: the route pricked out on the chart, and the ship's books.
import { el as make } from "../shell.js";
import { el, s, text, table } from "../draw.js";
import { parse, key, code, W, GOODS } from "./link.js";
import { WHAT, cased, cr, about, where, balance, best, notes } from "./count.js";

const END = {
  FLYING: ["Still flying", (r) => `Day ${r.day}, and the voyage is not over.`],
  SEALED: ["The seal holds", (r) => `You found the Blind Spot on day ${r.day}, and took the vigil on.`],
  OPENED: ["Tomorrow is open", (r) => `You found the Blind Spot on day ${r.day}, and broke the seal.`],
  STRANDED: ["Stranded", (r) => `The tanks ran dry on day ${r.day}, with no credits for a tow.`],
  DESTROYED: ["Lost with the ship", (r) => `The hull gave out on day ${r.day}.`],
};
const STEPS = ["The torn log, bought at Kestrel Station", "The last port, Ninefold", "The first follower, at Marrow", "The dark beacon at Lantern Reach, lit", "The scholar, heard", "The second follower, at Last Light", "The edge, at Threshold"];
const FITTED = [["tank", "Fuel tank"], ["hold", "Cargo hold"], ["shield", "Shields"], ["gun", "Guns"], ["drive", "Drive"], ["scanner", "Scanner"]];
const seed = (r) => "$" + r.seed.toString(16).toUpperCase().padStart(4, "0");
const rank = (r) => cased(r.E.ranks.filter(([, xp]) => r.xp >= xp).at(-1)[0]);
const some = (n, one, more = one + "s") => `${n.toLocaleString("en")} ${n === 1 ? one : more}`;
const title = (r) => `Voyage ${r.number} in ${seed(r)}`;
const missing = (r) => r.count - r.stops.length;
const Where = (t) => { const w = where(t); return w[0].toUpperCase() + w.slice(1); };

// ---------------------------------------------------------------- the chart
const size = (n) => 4 + Math.min(9, Math.sqrt(Math.abs(n)) / 3);
function chart(root, r) {
  const box = root.querySelector(".chart"), slide = root.querySelector(".along input"), say = root.querySelector(".say");
  const wide = Math.max(300, box.clientWidth || 720), M = 24, C = (wide - M) / W, tall = M + C * W, X = (q) => M + (q[0] + .5) * C, Y = (q) => (q[1] + .5) * C, stops = r.stops, last = stops.length - 1;
  const g = s("svg", { viewBox: `0 0 ${wide} ${tall}`, role: "img", "aria-label": "The route on the chart. The log below has every stop in words." });
  const [cx, cy] = r.E.centre, k = r.E.reach;
  g.append(s("rect", { x: M, y: 0, width: C * W, height: C * W, class: "sky" }), s("rect", { x: M + (cx - k) * C, y: (cy - k) * C, width: (2 * k + 1) * C, height: (2 * k + 1) * C, class: "concord" }));
  let grid = "";
  for (let i = 0; i <= W; i++) grid += `M${M + i * C} 0v${C * W}M${M} ${i * C}h${C * W}`;
  g.append(s("path", { d: grid, class: "grid" }));
  for (let i = 0; i < W; i++) g.append(text(M + (i + .5) * C, tall - 7, "ABCDEFGHIJKLMNOP"[i], { "text-anchor": "middle", class: "edge" }), text(M - 6, (i + .5) * C + 4, i + 1, { "text-anchor": "end", class: "edge" }));
  r.sky.forEach((row, y) => row.forEach((q, x) => {
    if (q.blind) {                          // static, as the cartridge's chart has it, the same each time
      let d = "", v = 7 * x + 13 * y + 1;
      for (let i = 0; i < 26; i++) { v = (v * 73 + 41) % 1009; d += `M${(M + x * C + (v % 97) / 97 * (C - 4)).toFixed(1)} ${(y * C + 2 + (v % 89) / 89 * (C - 4)).toFixed(1)}h4`; }
      g.append(s("path", { d, class: "static" }));
    } else g.append(s("circle", { cx: M + (x + .22) * C, cy: (y + .24) * C, r: Math.max(1, C * [.035, .045, .045, .06][q.star]), class: "star s" + q.star }));
  }));

  // the route: a leg between each two stops, dashed where some between were left out. It bows a little, so a way back is not under the way out
  const legs = stops.slice(1).map((t, i) => {
    const a = stops[i], [x1, y1, x2, y2] = [X(a.at), Y(a.at), X(t.at), Y(t.at)], bow = .1;
    return s("path", { d: `M${x1} ${y1}Q${(x1 + x2) / 2 - (y2 - y1) * bow} ${(y1 + y2) / 2 + (x2 - x1) * bow} ${x2} ${y2}`, class: "leg" });
  });
  g.append(...legs);
  const places = new Map();                 // a quadrant's stops together: one ring, for all that was made there
  stops.forEach((t, i) => { const p = places.get(code(t.at)) || { at: t.at, made: 0, first: i, names: new Set(), docked: false, wins: 0 }; p.made += t.made; p.wins = Math.max(p.wins, Math.abs(t.made)); p.last = i; p.docked ||= !!t.name; if (t.name) p.names.add(cased(t.name)); places.set(code(t.at), p); });
  const marks = [...places.values()].map((p) => ({ p, e: s("circle", { cx: X(p.at), cy: Y(p.at), r: p.docked ? size(p.made) : 2.5, class: "stop " + (!p.docked ? "past" : p.made < 0 ? "lost" : p.made ? "won" : "even") }, s("title", {}, `${code(p.at)}${p.names.size ? ": " + [...p.names].join(", ") : ""}${p.made ? `, ${p.made < 0 ? "lost" : "made"} ${about(p.made)}` : ""}`)) }));
  g.append(...marks.map((m) => m.e));

  // names, as many as fit: the start and the end, and then where the most was made
  const taken = marks.map(({ p }) => { const d = (p.docked ? size(p.made) : 2.5) + 1; return [X(p.at) - d, Y(p.at) - d, X(p.at) + d, Y(p.at) + d]; }), fit = (b) => b[0] >= M + 2 && b[2] <= wide - 2 && b[1] >= 1 && b[3] <= C * W - 1 && !taken.some((t) => b[0] < t[2] && b[2] > t[0] && b[1] < t[3] && b[3] > t[1]);
  const worth = (p) => (p.first === 0 || p.last === last ? 1e6 : p.wins);
  for (const p of [...places.values()].filter((q) => q.names.size).sort((a, b) => worth(b) - worth(a)).slice(0, wide < 500 ? 7 : 16)) {
    const name = [...p.names][0], w = name.length * 7.4 + 4, d = size(p.made) + 4, x = X(p.at), y = Y(p.at);
    const spot = [[x + d, y - 8, "start"], [x - d - w, y - 8, "start"], [x - w / 2, y - d - 15, "start"], [x - w / 2, y + d - 1, "start"]].find(([a, b]) => fit([a, b, a + w, b + 15]));
    if (!spot) continue;
    taken.push([spot[0], spot[1], spot[0] + w, spot[1] + 15]);
    g.append(text(spot[0] + 2, spot[1] + 12, name, { class: "name" }));
  }
  const ship = s("circle", { r: 13, class: "ship" });
  g.append(ship);
  box.replaceChildren(g);

  const tell = (i) => {
    const t = stops[i];
    legs.forEach((e, n) => e.setAttribute("class", `leg${missing(r) && r.left > 0 ? " loose" : ""}${n < i ? "" : " ahead"}`));
    marks.forEach(({ p, e }) => e.classList.toggle("ahead", p.first > i));
    ship.setAttribute("cx", X(t.at)); ship.setAttribute("cy", Y(t.at));
    say.textContent = `${i ? (i === last ? "The last stop" : `Stop ${i + 1}`) : "The first"}${r.left ? " shown" : ""}, ${code(t.at)}: ${stopSays(r, t, i)}`;
  };
  slide.max = last;
  slide.oninput = () => tell(+slide.value);
  if (+slide.value > last || !slide.dataset.set) { slide.value = last; slide.dataset.set = "1"; }
  tell(+slide.value);
}
function stopSays(r, t, i) {
  const end = i === r.stops.length - 1 && { DESTROYED: "the ship was lost here", STRANDED: "the tanks ran dry here", SEALED: "the Blind Spot", OPENED: "the Blind Spot" }[r.ending], at = t.name ? cased(t.name) + (end ? `, and ${end}` : "") : end || (!i ? "the voyage was picked up here" : i === r.stops.length - 1 ? "the ship is here now" : "passed through");
  if (!t.made) return `${at}.`;
  return `${at}. ${t.made < 0 ? "Lost" : "Made"} ${about(t.made)}, ${t.what < GOODS ? `most of it on ${WHAT[t.what].toLowerCase()}` : t.what === 5 ? "most of it from a job" : "most of it found or won"}.`;
}

// ---------------------------------------------------------------- the books: each account as a bar from the middle
function books(r) {
  const b = balance(r), box = el("div", "", "books"), most = Math.max(1, ...b.rows.map((v) => Math.abs(v.sum))), ends = (name, n) => { const d = el("p", "", "ends"); d.append(el("b", name), el("span", cr(n))); return d; };
  box.append(ends(r.loaded ? `Picked up on day ${r.day0} with` : "Set out with", r.credit0));
  const list = el("ul");
  for (const v of b.rows) {
    const li = el("li", "", v.kept ? "kept" : v.sum < 0 ? "out" : "in"), name = el("span", "", "what"), bar = el("i");
    name.append(el("b", v.name), ...(v.note ? [el("small", v.note)] : []));
    bar.style.width = `${Math.max(1, 100 * Math.abs(v.sum) / most)}%`;
    const track = el("span", "", "track");
    track.append(bar);
    li.append(name, track, el("span", `${v.sum < 0 ? "\u2212" : "+"}${Math.abs(v.sum).toLocaleString("en")}`, "sum"));
    list.append(li);
  }
  box.append(list, ends(r.ending === "FLYING" ? "In hand now" : "In hand at the end", r.credit));
  return box;
}

function draw(root, r, o) {
  const [stamp, told] = END[r.ending], front = el("section", "", "sheet cover"), name = make("input", "", { value: o.name, maxLength: o.most, placeholder: "Name this voyage", autocomplete: "off", spellcheck: false });
  name.setAttribute("aria-label", "The voyage's name");
  name.oninput = () => { root.querySelectorAll(".printed").forEach((e) => { e.textContent = name.value.trim() || title(r); }); o.rename(name.value); };
  const h = el("h1");
  h.append(name, el("span", o.name || title(r), "printed"));
  const nums = el("dl", "", "nums");
  for (const [k, v] of [["days", (r.day - (r.loaded ? r.day0 : 1)).toLocaleString("en")], [r.credit === 1 ? "credit" : "credits", r.credit.toLocaleString("en")], ["of 256 quadrants charted", r.charted === 255 ? "255+" : r.charted], ["rank", rank(r)]]) { const d = el("div"); d.append(el("dt", k), el("dd", String(v))); nums.append(d); }
  front.append(el("p", "Long Haul", "mast"), el("p", `Voyage ${r.number}, galaxy ${seed(r)}`, "over"), h, el("p", stamp, "stamp " + r.ending.toLowerCase()), el("p", told(r), "lead"), nums);

  const way = el("section", "", "sheet way"), along = el("label", "", "along"), slide = make("input", "", { type: "range", min: 0, max: r.stops.length - 1, value: r.stops.length - 1, step: 1 });
  along.append(el("span", "Fly it again"), slide);
  way.append(el("h2", "The route"), el("p", r.loaded ? `${some(r.count, "stop")}, from day ${r.day0}, when the voyage was loaded from a SaveKey. What came before is not in this report.` : `${r.count === 255 ? "255 stops or more" : some(r.count, "stop")}, from Tollgate. A round mark is a port, and the bigger it is, the more was made or lost there.`), el("div", "", "chart"), along, el("p", "", "say"));
  const legend = el("p", "", "key");
  for (const [c, t] of [["won", "made money"], ["lost", "lost money"], ["even", "docked"], ["past", "passed through"]]) { const e = el("span"); e.append(el("i", "", c), t); legend.append(e); }
  way.append(legend);
  if (missing(r) > 0) way.append(el("p", `${some(missing(r), "stop")} did not fit in the code${r.left === 1 ? ": quadrants that were only passed through" : ", the ones that made least and the oldest"}. The lines are dashed because some of them skip a stop. The books below are of the whole voyage.`, "small"));

  const money = el("section", "", "sheet money");
  money.append(el("h2", "The ship's books"), books(r), el("p", "Amounts over 127 are rounded down a little to fit in the code, so the books may be a few credits out.", "small"));

  const look = el("section", "", "sheet look"), list = el("ul");
  list.append(...notes(r).map((t) => el("li", t)));
  look.append(el("h2", "What the books say"), list);

  const ship = el("section", "", "sheet fitted"), pair = el("div", "", "pair"), left = el("div"), right = el("div"), done = STEPS.filter((_, i) => r.steps >> i & 1), lit = r.E.beacons.filter((_, i) => r.beacons >> i & 1);
  left.append(el("h3", "Fitted"), table(["Part", "Level"], FITTED.map(([k, n]) => [n, r.up[k] ? `+${r.up[k]}` : "as built"]), "parts"), el("p", `The drive reaches ${r.E.range[r.up.drive] ?? r.E.range.at(-1)} quadrants. ${lit.length} of the 6 relay beacons are lit.`));
  right.append(el("h3", "The search"), el("p", `${done.length} of 7 steps toward the Blind Spot.`));
  if (done.length) { const ol = el("ol"); ol.append(...done.map((t) => el("li", t))); right.append(ol); }
  pair.append(left, right);
  ship.append(el("h2", "The ship"), pair);

  const log = el("section", "", "sheet log"), more = el("details"), scroll = el("div", "", "scroll");
  scroll.append(table(["Stop", "Place", "Port", "Made"], r.stops.map((t, i) => [i + 1, code(t.at), t.name ? cased(t.name) : "\u2013", t.made ? `${t.made < 0 ? "\u2212" : ""}${Math.abs(t.made).toLocaleString("en")} ${WHAT[t.what].toLowerCase()}` : ""]), "stops"));
  more.append(el("summary", `The log, ${some(r.stops.length, "stop")}`), el("p", "What a stop made is after what the goods cost, and before fuel and repairs. It is rounded down, by up to one part in eight.", "small"), scroll);
  log.append(more);

  const again = el("p", "", "again"), a = el("a", "Play Long Haul");
  a.href = "https://long-haul.retroverse.studio/";
  again.append(a);
  root.replaceChildren(front, way, money, look, ship, log, again);
  chart(root, r);
}

export default {
  id: "long-haul", name: "Long Haul", yours: "Your voyages",
  parse, key, title, draw,
  resize: chart,
  line: (r) => `${END[r.ending][0]}, day ${r.day}: ${cr(r.credit0)} to ${cr(r.credit)}, ${some(r.charted, "quadrant")} charted, ${rank(r)}`,
  sorts: [{ key: "credit", label: "Most credits", get: (r) => -r.credit }, { key: "day", label: "Longest", get: (r) => -r.day }, { key: "map", label: "Most charted", get: (r) => -r.charted }],
  filters: [{ key: "end", label: "Ending", get: (r) => END[r.ending][0] }, { key: "seed", label: "Galaxy", get: seed }],
  bests(all) {
    const top = (get) => all.reduce((a, b) => (get(b.report) > get(a.report) ? b : a)), rich = top((r) => r.credit), far = top((r) => r.charted), out = [["Voyages", String(all.length), ""], ["Most credits", rich.report.credit.toLocaleString("en"), rich.name], ["Most charted", `${far.report.charted} of 256`, far.name]];
    const stop = all.map((a) => ({ name: a.name, t: best(a.report) })).filter((v) => v.t).sort((a, b) => b.t.made - a.t.made)[0], found = all.filter((a) => a.report.ending === "SEALED" || a.report.ending === "OPENED").length;
    if (stop) out.push(["Best single stop", cr(stop.t.made), `${Where(stop.t)}, ${stop.name}`]);
    if (found) out.push(["Found the Blind Spot", `${found} of ${all.length}`, ""]);
    return out;
  },
};
