// The route in pencil on the ship's two decks. Only squares that were swum are drawn, as on the cartridge's own map: the rest of the ship stays unknown.
import { s, text } from "../draw.js";
import { STEP } from "./link.js";

const W = 16, H = 8, C = 30, PAD = 10;
const wobble = (n) => { const v = Math.sin(n * 127.1) * 43758.5453; return (v - Math.floor(v) - .5) * 2; };     // -1 to 1, the same each time

export function plan(d, hold) {
  const mine = (p) => (p >= 128) === hold, X = (p) => PAD + ((p & 15) + .5) * C, Y = (p) => PAD + ((p >> 4 & 7) + .5) * C, wide = PAD * 2 + C * W + 44, tall = PAD * 2 + C * H;
  const g = s("svg", { viewBox: `0 0 ${wide} ${tall}`, role: "img", "aria-label": `Your route on the ${hold ? "hold" : "main deck"}. The log has every turn that mattered in words.` });
  g.append(s("path", { class: "ship", d: `M${PAD} ${PAD}H${PAD + C * W}L${wide - PAD} ${tall / 2}L${PAD + C * W} ${tall - PAD}H${PAD}z` }));
  const swum = [...d.seen].filter(mine), on = new Set(swum);
  for (const m of d.log) if (m.on !== undefined && mine(m.on)) on.add(m.on);                     // the ladder's foot and the doorways too
  const cells = [...on];
  g.append(s("path", { class: "deck", d: cells.map((p) => `M${X(p) - C / 2} ${Y(p) - C / 2}h${C}v${C}h${-C}z`).join("") }));
  let walls = "";
  for (const p of cells) for (const [i, step] of STEP.entries()) {
    const q = p + step, x = X(p), y = Y(p), h = C / 2;
    if (on.has(q)) continue;
    walls = "";
    const side = [`M${x - h} ${y - h}h${C}`, `M${x + h} ${y - h}v${C}`, `M${x - h} ${y + h}h${C}`, `M${x - h} ${y - h}v${C}`][i];
    g.append(s("path", { class: d.hull(q) ? "wall" : "unseen", d: side }));
  }
  const ladder = (p, cls, title) => { const x = X(p), y = Y(p), e = s("g", { class: `ladder ${cls}` }, s("title", {}, title), s("path", { d: `M${x - 6} ${y - 11}v22M${x + 6} ${y - 11}v22M${x - 6} ${y - 7}h12M${x - 6} ${y - 1}h12M${x - 6} ${y + 5}h12` })); g.append(e); };
  if (!hold) ladder(d.start, "hatch", "The hatch, and the way home");
  const link = d.find(hold ? "U" : "D");
  if (on.has(link)) ladder(link, "", hold ? "The ladder up" : "The ladder down");

  // the pencil: one line along the middle of the way, kept a little to the right, so that a way back lies beside the way out
  const legs = [], steps = d.log.map((m, i) => ({ ...m, i })).filter((m) => m.did === "swam"), DX = [0, 1, 0, -1], DY = [-1, 0, 1, 0], off = (i) => 4.4 + wobble(i) * .9;
  const point = (p, a, b, i) => { const k = off(i), ways = a === undefined ? [b] : b === undefined || a === b || (a ^ b) === 2 ? [a] : [a, b]; return [X(p) - k * ways.reduce((t, w) => t + DY[w], 0), Y(p) + k * ways.reduce((t, w) => t + DX[w], 0)]; };
  steps.forEach((m, n) => {
    const was = steps[n - 1], next = steps[n + 1], joined = was && !was.climb && !was.door, on = next && !m.climb && !m.door;
    const back = joined && (was.way ^ m.way) === 2;
    if (mine(m.from)) {
      const [x1, y1] = back || !joined ? point(m.from, undefined, m.way, m.i) : point(m.from, was.way, m.way, m.i), [x2, y2] = point(m.on, m.way, on ? next.way : undefined, m.i + (on ? 1 : 0));
      let path = `M${x1.toFixed(1)} ${y1.toFixed(1)}`;
      if (back) { const [x0, y0] = point(m.from, was.way, undefined, m.i); path = `M${x0.toFixed(1)} ${y0.toFixed(1)}q${DX[was.way] * 7} ${DY[was.way] * 7} ${(x1 - x0).toFixed(1)} ${(y1 - y0).toFixed(1)}`; }
      legs.push({ i: m.i, e: s("path", { class: "leg", d: `${path}L${x2.toFixed(1)} ${y2.toFixed(1)}` }) });
    }
    if (m.door && mine(m.to)) legs.push({ i: m.i, e: s("path", { class: "leg jump", d: `M${X(m.on)} ${Y(m.on)}Q${(X(m.on) + X(m.to)) / 2} ${Math.min(Y(m.on), Y(m.to)) - 26} ${X(m.to)} ${Y(m.to)}` }) });
  });
  g.append(...legs.map((l) => l.e));

  // what happened, and where
  const marks = [], cross = (x, y, r) => `M${x - r} ${y - r}l${2 * r} ${2 * r}M${x + r} ${y - r}l${-2 * r} ${2 * r}`, used = new Map();
  const shift = (p) => { const n = used.get(p) || 0; used.set(p, n + 1); return n * 9 + (d.log.some((m) => m.took && m.to === p) ? 9 : 0); };
  d.log.forEach((m, i) => {
    const p = m.did === "cut" ? m.at : m.to;
    if (!mine(p)) return;
    const x = X(p), y = Y(p), put = (cls, title, ...kids) => marks.push({ i, e: s("g", { class: `mark ${cls}` }, s("title", {}, title), ...kids) });
    if (m.did === "hurt") { const k = shift(p); put("hurt", "Hurt here", s("path", { d: cross(x + k - 4, y - 4, 6) })); }
    if (m.did === "speared") put("spear", "A spear struck home from here", s("path", { d: `M${x - 8} ${y + 8}L${x + 8} ${y - 8}M${x + 1} ${y - 8}h7v7` }));
    if (m.did === "cut") put("cut", "Cut through here", s("path", { d: `M${x - 7} ${y + 8}c5-5-3-9 1-15M${x + 1} ${y + 8}c5-5-3-9 1-15` }));
    if (m.took) put(m.took === "salvage" ? "prize" : "took", m.took === "salvage" ? `Took ${d.w.salvage}` : `Took the ${m.took}`, s("circle", { cx: x, cy: y, r: 10 }), text(x, y + 6, m.took === "salvage" ? "$" : { harpoon: "h", tank: "t", knife: "k", lamp: "l", slate: "s" }[m.took], { "text-anchor": "middle" }));
  });
  g.append(...marks.map((m) => m.e));
  const you = s("circle", { r: 7, class: "you" });
  g.append(you);
  const tell = (i) => {
    for (const l of [...legs, ...marks]) l.e.classList.toggle("ahead", l.i > i);
    const m = d.log[i];
    you.style.display = mine(m.to) ? "" : "none";
    you.setAttribute("cx", X(m.to)); you.setAttribute("cy", Y(m.to));
  };
  return { g, tell };
}
