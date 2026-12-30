// Points & Crossings' report: the run as a strip of the places it went through, with every crash the code has room for.
import { el as make } from "../shell.js";
import { el, s, text, table } from "../draw.js";
import { parse, key, where, PLACE, LAP, LOGGED } from "./link.js";
import { some, hit, spot, long, share, visited, notes, line } from "./count.js";

const HOME = "https://points-and-crossings.retroverse.studio/", STEPS = PLACE * LAP;
const cased = (t) => t[0].toUpperCase() + t.slice(1), title = (r) => `A run of ${r.far.toLocaleString("en")}`;
const more = (n, most) => (n >= most ? `${n} or more` : n);

// One of the game's own pictures, standing on y, x in its middle. A dot of the television is wider than it is high.
function sprite(rows, x, y, u, cls) {
  const wide = Math.max(...rows.map(([t]) => t.length)), g = s("g", { class: cls || "" }), W = u * 3.2, left = x - wide * W / 2, top = y - rows.length * u;
  rows.forEach(([t, ink], i) => { for (const m of t.matchAll(/X+/g)) g.append(s("rect", { x: left + m.index * W, y: top + i * u, width: m[0].length * W + .2, height: u + .2, fill: ink })); });
  return g;
}

// ---------------------------------------------------------------- the strip: a lap to a row, five places in each
function strip(root, r) {
  const box = root.querySelector(".strip"), wide = Math.max(300, box.clientWidth || 860), small = wide < 560, k = wide / STEPS;
  const SKY = small ? 44 : 78, TOWN = SKY * .26, LAND = small ? 34 : 50, HEAD = small ? 36 : 46, FOOT = small ? 44 : 50, tall = HEAD + SKY + LAND + FOOT, laps = Math.ceil(Math.max(1, r.far) / STEPS), u = small ? .8 : 1.35;
  const shown = laps > 4 ? [0, 1, laps - 1] : Array.from({ length: laps }, (_, i) => i), rows = [];     // a very long run: the laps the code knows most about, and the last
  shown.forEach((lap, n) => {
    if (n && lap !== shown[n - 1] + 1) rows.push(el("p", `Laps ${shown[n - 1] + 2} to ${lap} went by here. The code has no room for what happened in them.`, "small"));
    const g = s("svg", { viewBox: `0 0 ${wide} ${tall}`, role: "img", "aria-label": `Lap ${lap + 1}. The tables below have it in words.` }), from = lap * STEPS, end = Math.min(STEPS, r.far - from), X = (d) => (d - from) * k, ground = HEAD + SKY;
    for (let half = 0; half < LAP * 2; half++) {                      // a place is a hundred steps, half by day and half by night
      const d = from + half * PLACE / 2, w = where(r, d), p = r.E.places[w.place], x = X(d), full = k * PLACE / 2, W = Math.min(full, Math.max(3, X(from + end) - x)), met = half * PLACE / 2 < end || (!half && !end);
      if (!met) continue;
      let y = HEAD;
      const lines = p.sky[w.night].reduce((a, [, h]) => a + h, 0);
      for (const [ink, h] of p.sky[w.night]) { g.append(s("rect", { x, y, width: W + .3, height: h * SKY / lines + .3, fill: ink })); y += h * SKY / lines; }
      const cell = full / 20, high = TOWN / 3;                        // the skyline is forty blocks, twenty to each half
      p.skyline.forEach((t, i) => { for (const m of t.slice(half % 2 * 20, half % 2 * 20 + 20).matchAll(/X+/g)) if (m.index * cell < W) g.append(s("rect", { x: x + m.index * cell, y: ground - TOWN + i * high, width: Math.min(m[0].length * cell, W - m.index * cell) + .3, height: high + .3, fill: p.ink[w.night] })); });
      for (let i = 0; i < 5; i++) g.append(s("rect", { x, y: ground + i * LAND / 5, width: W + .3, height: LAND / 5 + .3, fill: p.ground[w.night][i % 2] }));
    }
    for (const f of [.26, .56, .86]) g.append(s("path", { d: `M0 ${ground + LAND * f}H${X(from + end)}`, class: "rail" }));
    for (let i = 0; i < LAP; i++) {
      const at = from + i * PLACE, p = r.E.places[where(r, at).place], x = X(at), coins = r.places[lap * LAP + i], met = i * PLACE < end || (!i && !end);
      if (i && met) g.append(s("path", { d: `M${x} ${HEAD}V${ground + LAND}`, class: "edge" }));
      g.append(text(x + 5, ground + LAND + (small ? 16 : 19), p.name.replace("The c", "C"), { class: "place" + (met ? "" : " not") }));
      if (met && coins !== undefined) g.append(s("circle", { cx: x + 10, cy: ground + LAND + (small ? 31 : 36), r: small ? 4 : 5, class: "coin" }), text(x + (small ? 18 : 21), ground + LAND + (small ? 36 : 42), coins, { class: "coins" }));
    }
    // The crashes. Two that are close together take turns in height.
    let last = -1e9, up = false;
    for (const c of r.crashes.filter((q) => q.at >= from && (q.at < from + STEPS || (q.last && lap === laps - 1)))) {
      const x = Math.min(wide - 14, Math.max(14, X(c.at))), art = r.E.places[where(r, c.at).place].art[c.kind - 1];
      up = x - last < (small ? 34 : 46) && !up; last = x;
      g.append(s("path", { d: `M${x} ${up ? 14 : HEAD - 9}V${ground + LAND * .72 - art.length * u - 2}`, class: "pin" + (c.last ? " last" : "") }), sprite(art, x, ground + LAND * .72, u), text(x, up ? 12 : HEAD - 13, c.at.toLocaleString("en"), { "text-anchor": x < 26 ? "start" : x > wide - 26 ? "end" : "middle", class: "at" + (c.last ? " last" : "") }));
    }
    rows.push(...(laps > 1 ? [el("h3", `Lap ${lap + 1}`)] : []), g);
  });
  box.replaceChildren(...rows);
}

function draw(root, r, o) {
  const end = r.crashes.at(-1), front = el("section", "", "sheet cover"), name = make("input", "", { value: o.name, maxLength: o.most, placeholder: "Name this run", autocomplete: "off", spellcheck: false });
  name.setAttribute("aria-label", "The run's name");
  name.oninput = () => { root.querySelectorAll(".printed").forEach((e) => { e.textContent = name.value.trim() || title(r); }); o.rename(name.value); };
  const h = el("h1"), far = el("p", "", "far"), nums = el("dl", "", "nums"), first = where(r, 0), w = where(r, r.far);
  h.append(name, el("span", o.name || title(r), "printed"));
  far.append(el("b", r.far.toLocaleString("en")), el("span", r.far === 1 ? "step" : "steps"));
  for (const [t, v] of [[r.coins === 1 ? "coin" : "coins", r.coins], ["of the coins that came along", `${share(r)}%`], [r.count === 2 ? "star spent" : "stars spent", more(r.count - 1, 14)], [r.jumps === 1 ? "jump" : "jumps", more(r.jumps, 99)]]) { const d = el("div"); d.append(el("dt", t), el("dd", String(v))); nums.append(d); }
  const from = `${r.E.places[first.place].the}${first.night ? " by night" : ""}`, to = r.E.places[w.place].the;
  front.append(el("p", "Points & Crossings", "mast"), h, far, el("p", `Ended by ${hit(r, end)}`, "stamp"),
    el("p", `${r.far < PLACE ? `You ran in ${from}` : `You ran from ${from} to ${to}${w.lap > 1 ? `, in lap ${w.lap}` : ""}`}, for about ${long(r)}.`, "lead"), nums);

  const way = el("section", "", "sheet way");
  way.append(el("h2", "The run"), el("p", `Each place is a hundred steps, and halfway through it day turns to night, or night to day. The pins are your crashes, with what you ran into${r.count > r.crashes.length ? `. You had ${more(r.count, 15)}, and the code has room for the first ${LOGGED} and the last` : ""}. The number under a place is the coins you picked up there${r.far > 1000 ? ", for the first ten places" : ""}.`), el("div", "", "strip"));

  const hits = el("section", "", "sheet hits");
  hits.append(el("h2", r.count > 1 ? "The crashes" : "The crash"), table(["Steps", "What", "Where", ""], r.crashes.map((c) => [c.last ? c.at.toLocaleString("en") : `${c.at.toLocaleString("en")} or so`, cased(hit(r, c)), cased(spot(r, c.at)), c.last ? "The end of the run" : "A star spent"]), "list"));
  if (r.count > r.crashes.length) hits.append(el("p", `${some(r.count - r.crashes.length, "more crash", "more crashes")} came between the last two, a star each.`, "small"));

  const look = el("section", "", "sheet look"), ul = el("ul");
  ul.append(...notes(r).map((t) => el("li", t)));
  look.append(el("h2", "What the numbers say"), ul);

  const all = el("section", "", "sheet all"), pair = el("div", "", "pair"), left = el("div"), right = el("div");
  left.append(table(["Counted", ""], [["Coins that came along", r.seen], ["Coins picked up", r.coins], ["Ramps with coins in the air", more(r.ramps, 15)], ["Ramps with coins on the track", more(r.decoys, 7)], ["Bolts", more(r.bolts, 15)], ["Jumps", more(r.jumps, 99)], ["Crashes", more(r.count, 15)]], "sums"));
  right.append(table(["Place", "Coins"], visited(r).map((p) => [`${r.E.places[p.w.place].name}${r.far > STEPS ? `, lap ${p.w.lap}` : ""}${p.ran < 1 ? ", part of it" : ""}`, p.coins]), "sums"));
  pair.append(left, right);
  all.append(el("h2", "Everything it counted"), pair, el("p", "A coin counts once here. In the game a bolt counts it double. The time is worked out from the distance, so it is only about right.", "small"));

  const again = el("p", "", "again"), a = el("a", "Run again");
  a.href = HOME;
  again.append(a);
  root.replaceChildren(front, way, hits, look, all, again);
  strip(root, r);
}

export default {
  id: "points-and-crossings", name: "Points & Crossings", yours: "Your runs",
  parse, key, title, draw, line,
  resize: strip,
  sorts: [{ key: "far", label: "Farthest", get: (r) => -r.far }, { key: "coins", label: "Most coins", get: (r) => -r.coins }, { key: "share", label: "Best share of the coins", get: (r) => -share(r) }],
  filters: [{ key: "start", label: "Started in", get: (r) => { const w = where(r, 0); return r.E.places[w.place].name + (w.night ? ", by night" : ""); } }, { key: "end", label: "Ended by", get: (r) => cased(hit(r, r.crashes.at(-1))) }],
  bests(all) {
    const top = (get) => all.reduce((a, b) => (get(b.report) > get(a.report) ? b : a)), far = top((r) => r.far), rich = top((r) => r.coins), calm = top((r) => r.far / r.count);
    return [["Runs", String(all.length), ""], ["Farthest", far.report.far.toLocaleString("en"), far.name], ["Most coins", rich.report.coins.toLocaleString("en"), rich.name], ["Fewest crashes for the distance", `${Math.round(calm.report.far / calm.report.count)} steps each`, calm.name]];
  },
};
