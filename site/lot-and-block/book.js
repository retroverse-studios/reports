// The town as a book: its cover, the survey map, and a page for each block with something on it.
import TILES, { ROADS } from "./tiles.js";
import { W, H, BW, BH, TREES, WATER } from "./land.js";
import { ROAD, HOUSE, SHOP, WORKS, POWER, PARK, SAFETY, LEVEE, SCHOOL, HEALTH } from "./city.js";
import { el, s, text, table, count, and } from "../draw.js";

const NAMES = {                             // each building: its picture, and what one and more of them are called
  [HOUSE]: [["house0", "House lot, still empty", "House lots, still empty"], ["house1", "Cottage", "Cottages"], ["house", "House", "Houses"], ["house3", "Tall house", "Tall houses"]],
  [SHOP]: [["shop0", "Shop lot, still empty", "Shop lots, still empty"], ["shop1", "Small shop", "Small shops"], ["shop", "Shop", "Shops"], ["shop3", "Big store", "Big stores"]],
  [WORKS]: [["works0", "Works lot, still empty", "Works lots, still empty"], ["works1", "Workshop", "Workshops"], ["works", "Works", "Works"], ["works3", "Factory", "Factories"]],
  [PARK]: [["park", "Park", "Parks"], ["sports", "Sports ground", "Sports grounds"], ["arena", "Arena", "Arenas"]],
  [SAFETY]: [["fire", "Watch house", "Watch houses"], ["station", "Station", "Stations"], ["hq", "Headquarters", "Headquarters"]],
  [SCHOOL]: [["school", "School", "Schools"], ["college", "College", "Colleges"], ["university", "University", "Universities"]],
  [HEALTH]: [["doctor", "Doctor", "Doctors"], ["clinic", "Clinic", "Clinics"], ["hospital", "Hospital", "Hospitals"]],
  [POWER]: [["power", "Power station", "Power stations"]], [LEVEE]: [["levee", "Levee", "Levees"]], [ROAD]: [["", "Lot of road", "Lots of road"]],
};
const ORDER = [HOUSE, SHOP, WORKS, PARK, SAFETY, SCHOOL, HEALTH, POWER, LEVEE, ROAD], LOOK = { [HOUSE]: "house", [SHOP]: "shop", [WORKS]: "works", [POWER]: "power", [PARK]: "park", [SAFETY]: "safety", [LEVEE]: "levee", [SCHOOL]: "school", [HEALTH]: "health", [ROAD]: "road", [TREES]: "trees", [WATER]: "water", 0: "grass" };
const SERVED = [[PARK, "Park"], [SAFETY, "Safety"], [SCHOOL, "School"], [HEALTH, "Health"]];
const kind = (v) => v & 15, size = (v) => v >> 4 & 3, block = (b) => "ABCDEFGH"[b % 8] + ((b >> 3) + 1);
const at = (w, x, y) => (x < 0 || y < 0 || x >= W || y >= H ? 0 : w[y * W + x]);

export function survey(w) {                 // what each block has, and which services reach it
  const blocks = Array.from({ length: 64 }, (_, b) => ({ b, name: block(b), built: 0, people: 0, shops: 0, works: 0, views: 0, has: new Map(), served: new Set() }));
  w.forEach((v, i) => {
    const k = kind(v), x = i % W, y = Math.floor(i / W), o = blocks[(y >> 3) * 8 + Math.floor(x / BW)];
    if (k <= WATER) return;
    o.built++;
    o.has.set(v, (o.has.get(v) || 0) + 1);
    if (k === HOUSE) {
      o.people += size(v);
      if (size(v) && [[0, -1], [1, 0], [0, 1], [-1, 0]].some(([a, c]) => [TREES, WATER, PARK].includes(kind(at(w, x + a, y + c))))) o.views++;
    }
    if (k === SHOP) o.shops += size(v);
    if (k === WORKS) o.works += size(v);
    if (SERVED.some(([n]) => n === k)) {    // a service reaches a block further for each rank, and health one more
      const far = size(v) + (k === HEALTH ? 1 : 0), reach = far === 3 ? 8 : far;
      for (const q of blocks) if (Math.abs(q.b % 8 - o.b % 8) <= reach && Math.abs((q.b >> 3) - (o.b >> 3)) <= reach) q.served.add(k);
    }
  });
  return blocks;
}

// The parts of a town that stand apart. Two lots with anything on them, a road
// included, are in one district when they touch or are no more than two lots
// apart. So a road from one to another makes the two one. A part with no
// building anybody uses, such as a power station by itself, is not a district.
const NEAR = 3;
const rankOf = (people) => (people >= 200 ? "city" : people >= 40 ? "town" : people >= 10 ? "village" : "camp");
export function districts(w) {
  const whose = new Int16Array(W * H).fill(-1), out = [];
  for (let i = 0; i < w.length; i++) {
    if (kind(w[i]) <= WATER || whose[i] >= 0) continue;
    const n = out.length, next = [i], d = { lots: 0, people: 0, shops: 0, works: 0, roads: 0, has: new Set(), at: [] };
    whose[i] = n;
    while (next.length) {
      const j = next.pop(), v = w[j], k = kind(v), x = j % W, y = Math.floor(j / W);
      d.lots++;
      d.at.push(j);
      d.has.add(k);
      if (k === ROAD) d.roads++;
      if (k === HOUSE) d.people += size(v);
      if (k === SHOP) d.shops += size(v);
      if (k === WORKS) d.works += size(v);
      for (let b = Math.max(0, y - NEAR); b <= Math.min(H - 1, y + NEAR); b++) for (let a = Math.max(0, x - NEAR); a <= Math.min(W - 1, x + NEAR); a++) {
        const q = b * W + a;
        if (whose[q] < 0 && kind(w[q]) > WATER) { whose[q] = n; next.push(q); }
      }
    }
    out.push(d);
  }
  for (const d of out) {                    // named by its size and the block it mostly stands in
    const inn = new Map();
    for (const j of d.at) { const b = (Math.floor(j / W) >> 3) * 8 + Math.floor(j % W / BW), v = w[j]; inn.set(b, (inn.get(b) || 0) + 1 + (kind(v) === HOUSE ? 4 * size(v) : 0)); }
    d.blocks = [...inn.keys()].sort((a, b) => a - b).map(block);
    d.home = [...inn].reduce((a, b) => (b[1] > a[1] ? b : a))[0];
    d.name = `${rankOf(d.people)} at ${block(d.home)}`;
  }
  const alone = out.filter((d) => !(d.people + d.shops + d.works)), list = out.filter((d) => d.people + d.shops + d.works).sort((a, b) => b.people - a.people || b.lots - a.lots);
  for (const d of list) {                   // and how many lots of road would join it to the nearest
    for (const q of list) if (q !== d) for (const i of d.at) for (const j of q.at) {
      const gap = Math.abs(i % W - j % W) + Math.abs(Math.floor(i / W) - Math.floor(j / W)) - 1;
      if (!(d.gap <= gap)) { d.gap = gap; d.near = q; }
    }
  }
  return { list, alone };
}

// ---------------------------------------------------------------- the pictures
function tile(w, x, y) {
  const v = at(w, x, y), k = kind(v), odd = (x ^ y) & 1;
  if (k === ROAD) return ROADS[(kind(at(w, x, y - 1)) === ROAD) + 2 * (kind(at(w, x + 1, y)) === ROAD) + 4 * (kind(at(w, x, y + 1)) === ROAD) + 8 * (kind(at(w, x - 1, y)) === ROAD)];
  return k <= WATER ? TILES[["grass", "trees", "water"][k] + odd] : TILES[NAMES[k][size(v)][0]];
}
const dots = (rows, x, y) => rows.map((b, r) => {       // a run of dots is one piece of the path
  let d = "";
  for (let i = 0; i < 8; i++) if (b & 128 >> i) { let n = 1; while (i + n < 8 && b & 128 >> i + n) n++; d += `M${x + i} ${y + r}h${n}v1h${-n}z`; i += n; }
  return d;
}).join("");
function plate(w, x0, y0, nx, ny, attrs, look = (v) => LOOK[kind(v)]) {        // lots in the game's own dots, coloured by what they are
  const g = s("svg", { viewBox: `0 0 ${nx * 8} ${ny * 8}`, role: "img", "shape-rendering": "crispEdges", ...attrs }), back = {}, ink = {};
  for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++) {
    const k = look(at(w, x0 + x, y0 + y));
    back[k] = (back[k] || "") + `M${x * 8} ${y * 8}h8v8h-8z`;
    ink[k] = (ink[k] || "") + dots(tile(w, x0 + x, y0 + y), x * 8, y * 8);
  }
  for (const [k, d] of Object.entries(back)) g.append(s("path", { d, class: `back ${k}` }));
  for (const [k, d] of Object.entries(ink)) if (d) g.append(s("path", { d, class: `ink ${k}` }));
  return g;
}
export function plan(w, blocks) {           // everything built, close up: as many blocks as that takes
  const has = blocks.filter((o) => o.built), xs = has.map((o) => o.b % 8), ys = has.map((o) => o.b >> 3), x = Math.min(...xs), y = Math.min(...ys), nx = Math.max(...xs) - x + 1, ny = Math.max(...ys) - y + 1;
  const g = plate(w, x * BW, y * BH, nx * BW, ny * BH, { class: "plan", "aria-label": "The whole town from above, in the game's own pictures" });
  g.style.setProperty("--shape", nx * BW / (ny * BH));
  return g;
}
function map(w, blocks, go) {               // the whole land, a square a lot
  const L = 5, g = s("svg", { viewBox: `-${L} -${L} ${W + L + 1} ${H + L + 1}`, class: "map", role: "img", "aria-label": `The survey map. Built on: blocks ${and(blocks.filter((o) => o.built).map((o) => o.name))}.` }), d = {};
  for (let y = 0; y < H; y++) for (let x = 0; x < W;) {
    const k = LOOK[kind(at(w, x, y))];
    let n = 1;
    while (x + n < W && LOOK[kind(at(w, x + n, y))] === k) n++;
    d[k] = (d[k] || "") + `M${x} ${y}h${n}v1h${-n}z`;
    x += n;
  }
  for (const [k, p] of Object.entries(d)) g.append(s("path", { d: p, class: `lot ${k}`, "shape-rendering": "crispEdges" }));
  for (let i = 0; i <= 8; i++) g.append(s("path", { class: "edge", d: `M${i * BW} 0v${H}M0 ${i * BH}h${W}` }));
  for (let i = 0; i < 8; i++) g.append(text(i * BW + BW / 2, -1.4, "ABCDEFGH"[i], { "text-anchor": "middle" }), text(-1.6, i * BH + BH / 2 + 1.2, i + 1, { "text-anchor": "end" }));
  for (const o of blocks) if (o.built) {
    const r = s("rect", { x: o.b % 8 * BW, y: (o.b >> 3) * BH, width: BW, height: BH, class: "mine" });
    r.append(s("title", {}, `Block ${o.name}`));
    r.addEventListener("click", () => go(o.name));
    g.append(r);
  }
  return g;
}
const COLOURS = 5;                          // and the rest are grey. Every one has its number on the map as well
function parts(w, { list, alone }) {        // the whole land, a colour for each district
  const L = 5, g = s("svg", { viewBox: `-${L} -${L} ${W + L + 1} ${H + L + 1}`, class: "map parts", role: "img", "aria-label": `A map of the districts: ${and(list.map((d, i) => `${i + 1}, the ${d.name}`))}.` });
  const cells = (at) => at.map((j) => `M${j % W} ${Math.floor(j / W)}h1v1h-1z`).join(""), bare = (k) => cells([...w.keys()].filter((j) => kind(w[j]) === k));
  g.append(s("rect", { x: 0, y: 0, width: W, height: H, class: "lot grass" }), s("path", { d: bare(TREES), class: "lot trees", "shape-rendering": "crispEdges" }), s("path", { d: bare(WATER), class: "lot water", "shape-rendering": "crispEdges" }));
  for (let i = 0; i <= 8; i++) g.append(s("path", { class: "edge", d: `M${i * BW} 0v${H}M0 ${i * BH}h${W}` }));
  for (let i = 0; i < 8; i++) g.append(text(i * BW + BW / 2, -1.4, "ABCDEFGH"[i], { "text-anchor": "middle" }), text(-1.6, i * BH + BH / 2 + 1.2, i + 1, { "text-anchor": "end" }));
  g.append(s("path", { d: cells(alone.flatMap((d) => d.at)), class: "part p-", "shape-rendering": "crispEdges" }));
  list.forEach((d, i) => {
    const p = s("g", { class: `p${i < COLOURS ? i : "-"}`, "shape-rendering": "crispEdges" });
    p.append(s("title", {}, `The ${d.name}, ${count(d.people)} people`), s("path", { d: cells(d.at.filter((j) => kind(w[j]) === ROAD)), class: "part way" }), s("path", { d: cells(d.at.filter((j) => kind(w[j]) !== ROAD)), class: "part" }));
    g.append(p);
  });
  list.forEach((d, i) => {                  // its number over it, or under it at the top of the map
    const ys = d.at.map((j) => Math.floor(j / W)), top = Math.min(...ys), low = Math.max(...ys), end = top > 7 ? top : low, xs = d.at.filter((j) => Math.floor(j / W) === end).map((j) => j % W);
    const x = Math.min(W - 3, Math.max(3, (Math.min(...xs) + Math.max(...xs) + 1) / 2)), y = top > 7 ? top - 3.4 : low + 4.6;
    g.append(s("circle", { cx: x, cy: y, r: 2.7, class: `disc p${i < COLOURS ? i : "-"}` }), text(x, y + 1.35, i + 1, { "text-anchor": "middle", class: "num" }));
  });
  return g;
}
function where(blocks, o) {                 // a small map that says which block this is
  const g = s("svg", { viewBox: "-1 -1 98 66", class: "where", role: "img", "aria-label": `Block ${o.name} on the map of blocks` });
  for (const q of blocks) g.append(s("rect", { x: q.b % 8 * BW, y: (q.b >> 3) * BH, width: BW, height: BH, class: q === o ? "here" : q.built ? "town" : "bare" }));
  return g;
}

// ---------------------------------------------------------------- the words
const FEW = ["", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten"], many = (v) => FEW[v] || count(v);
function about(o, blocks) {                 // a line or two on what sort of block it is
  const town = blocks.filter((q) => q.built), out = [], top = (get) => get(o) > 0 && town.length > 1 && town.every((q) => q === o || get(q) < get(o)), only = (get) => get(o) > 0 && town.length > 1 && town.every((q) => q === o || !get(q));
  const all = o.people + o.shops + o.works, homes = [...o.has].filter(([v]) => kind(v) === HOUSE && size(v)).reduce((a, [, c]) => a + c, 0);
  if (!all) out.push([...o.has.keys()].every((v) => kind(v) === ROAD) ? "Only a road so far." : "Nobody lives, sells or works here yet.");
  else if (only((q) => q.people)) out.push("Everyone in the town lives here.");
  else if (top((q) => q.people)) out.push("More people live here than in any other block.");
  else if (!o.people) out.push("Nobody lives here.");
  if (only((q) => q.works)) out.push("All the town's works are here."); else if (top((q) => q.works) && o.works > o.people / 2) out.push("The town does most of its work here.");
  if (only((q) => q.shops)) out.push("All the shops are here."); else if (top((q) => q.shops)) out.push("The busiest shops are here.");
  const near = [], far = [];
  for (const [k] of SERVED) {
    const best = Math.max(-1, ...[...o.has.keys()].filter((v) => kind(v) === k).map(size)), reach = best < 0 ? 0 : best + (k === HEALTH ? 1 : 0);
    if (reach) (reach > 2 ? far : near).push(NAMES[k][best][1].toLowerCase());
  }
  if (near.length) out.push(`The ${and(near)} here serve${near.length > 1 ? "" : "s"} the blocks around as well.`);
  if (far.length) out.push(`The ${and(far)} here serves the whole town.`);
  if (homes && o.views) out.push(o.views === homes ? "Every home has a view." : `${many(o.views)} ${o.views === 1 ? "home has" : "homes have"} a view of water, woods or a park.`);
  if (o.people && !o.served.size) out.push("No service reaches it.");
  return out.join(" ");
}
function buildings(o) {
  const list = [...o.has].sort(([a], [b]) => ORDER.indexOf(kind(a)) - ORDER.indexOf(kind(b)) || size(b) - size(a)), t = el("table", "", "stock"), b = t.createTBody();
  for (const [v, c] of list) {
    const r = b.insertRow(), pic = el("td"), many = el("td", count(c)), th = el("th", NAMES[kind(v)][size(v)][c === 1 ? 1 : 2]);
    const g = s("svg", { viewBox: "0 0 8 8", class: "pic", "aria-hidden": "true", "shape-rendering": "crispEdges" });
    g.append(s("path", { d: "M0 0h8v8H0z", class: `back ${LOOK[kind(v)]}` }), s("path", { d: dots(kind(v) === ROAD ? ROADS[10] : TILES[NAMES[kind(v)][size(v)][0]], 0, 0), class: `ink ${LOOK[kind(v)]}` }));
    pic.append(g);
    th.scope = "row";
    r.append(pic, th, many);
  }
  return t;
}

// ---------------------------------------------------------------- the pages
const named = (title) => el("span", title, "named");
export function cover(r, title, words) {    // printed only, at the front
  const c = el("section", "", "sheet cover leaf"), blocks = survey(r.town), h = el("h1"), foot = el("p", words, "lead");
  h.append(named(title));
  c.append(el("p", "Lot & Block", "over"), el("p", "The book of", "of"), h, plan(r.town, blocks), foot);
  return c;
}
export function pages(r, title) {
  const blocks = survey(r.town), town = blocks.filter((o) => o.built), out = [], go = (name) => document.getElementById(`block-${name}`).scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
  const above = el("section", "", "sheet above"), m = el("section", "", `sheet survey leaf${town.length > 16 ? " crowd" : ""}`);
  above.id = "town-book";
  above.append(el("h2", "The town from above"), el("p", `Every building, as the game draws it. ${town.length === 1 ? "It all stands in one block" : `It stands in ${town.length} blocks`} of the world's 64, and each has a page below.`), plan(r.town, blocks));
  const key = el("ul", "", "legend");
  for (const [k, name] of [["house", "Houses"], ["shop", "Shops"], ["works", "Works"], ["power", "Power"], ["park", "Parks"], ["safety", "Safety"], ["school", "Schools"], ["health", "Health"], ["levee", "Levees"], ["road", "Roads"], ["trees", "Woods"], ["water", "Water"]]) {
    if (![...r.town].some((v) => LOOK[kind(v)] === k)) continue;
    const li = el("li", name);
    li.prepend(el("i", "", k));
    key.append(li);
  }
  m.append(el("h2", "The survey map"), el("p", "The whole land, a square to a lot. A heavy square is a block, which is one screen of the game. The ones with something on them are outlined in red."), map(r.town, blocks, go), key,
    table(["Block", "People", "Shops", "Works", "Services"], town.map((o) => [o.name, count(o.people), count(o.shops), count(o.works), SERVED.filter(([k]) => o.served.has(k)).map(([, t]) => t).join(", ") || "None"]), "blocks"),
    el("p", "These are counted from the buildings as they stood. The charter has the game's own count, taken once a month, so the two can differ by a few. Woods cleared and left bare are drawn as woods.", "small"));
  out.push(above, m);
  const all = districts(r.town), { list } = all;
  if (list.length > 1) {
    const d = el("section", "", "sheet districts leaf"), gap = (q) => `${count(q.gap)} ${q.gap === 1 ? "lot" : "lots"} from ${list.indexOf(q.near) + 1}`;
    d.append(el("h2", "The districts"),
      el("p", `The town stands in ${FEW[list.length]?.toLowerCase() || count(list.length)} parts with open land between them. The game keeps one purse for them all, so these counts are the page's own, from the buildings. Roads are the paler squares. A road from one to another would make the two one district.${all.alone.length ? " What is grey stands alone, with nobody in it." : ""}`),
      parts(r.town, all));
    const t = table(["", "District", "People", "Shops", "Works", "Services at its centre", "Nearest"], list.map((q, i) => [i + 1, q.name[0].toUpperCase() + q.name.slice(1), count(q.people), count(q.shops), count(q.works), SERVED.filter(([k]) => blocks[q.home].served.has(k)).map(([, n]) => n).join(", ") || "None", gap(q)]), "blocks apart");
    [...t.tBodies[0].rows].forEach((row, i) => row.cells[0].classList.add("tag", `p${i < COLOURS ? i : "-"}`));
    d.append(t);
    out.push(d);
  }
  for (const o of town) {
    const p = el("section", "", "sheet block leaf"), two = el("div", "", "facts"), side = el("div"), dl = el("dl");
    p.id = `block-${o.name}`;
    for (const [k, v] of [["People", count(o.people)], ["Shops", count(o.shops)], ["Works", count(o.works)]]) { const d = el("div"); d.append(el("dt", k), el("dd", v)); dl.append(d); }
    const reach = el("p", "", "reach");
    for (const [k, t] of SERVED) reach.append(el("span", `${o.served.has(k) ? "✓" : "✗"} ${t}`, o.served.has(k) ? "yes" : "no"));
    side.append(dl, el("h3", "Services that reach it"), reach, where(blocks, o));
    two.append(buildings(o), side);
    const foot = el("p", "", "foot"), back = el("button", "Back to the map", "btn");
    back.type = "button";
    back.onclick = () => m.scrollIntoView();
    const whose = el("span");
    whose.append(named(title), ` in year ${r.year}`);
    foot.append(whose, back);
    const mine = list.length > 1 ? list.filter((q) => q.blocks.includes(o.name)) : [];
    p.append(el("h2", `Block ${o.name}`), el("p", [about(o, blocks), mine.length ? `Part of ${and(mine.map((q) => `the ${q.name}`))}.` : ""].filter(Boolean).join(" ")), plate(r.town, o.b % 8 * BW, (o.b >> 3) * BH, BW, BH, { class: "plate", "aria-label": `Block ${o.name} as the game draws it. The list below says what stands there.` }), two, foot);
    out.push(p);
  }
  return out;
}
