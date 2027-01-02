// A survey: the caverns as far as Wren has walked. The cartridge keeps a bit for every ten columns of every floor.
// The caverns are the same in every game, so every scan adds to one survey, whichever game it came from.
import { el, s, text, count } from "../draw.js";
import { bytes, letters, bit } from "./letters.js";
import FIRST from "./caverns-65.js";
import MAP from "./caverns-66.js";
import ONE from "./edition-1.js";

export const EDITIONS = { 65: FIRST, 66: MAP };                      // a root of the second furnace stands in another place since 66
export const GAME = 20, SIZE = 1 + GAME + 1 + 90;      // the edition, the game so far, whether it came from a town code, and what she walked
const SHORT = ["first", "second", "third"];

export function parse(link) {
  const all = bytes(link);
  const E = all && EDITIONS[all[0]];
  if (!E || all.length !== SIZE) return null;
  const g = all.slice(1, 1 + GAME), at = 2 + GAME, has = (i, row) => all[at + i * 6 + row * 2] * 256 + all[at + i * 6 + row * 2 + 1];
  if (g.slice(0, 3).some((v) => v > 3)) return null;
  const caverns = E.caverns.map((c, i) => {
    const walked = [0, 1, 2].map((row) => has(i, row)), count = (list) => list.reduce((n, v) => { while (v) { n += v & 1; v >>= 1; } return n; }, 0);
    const near = (row, col) => [col - 2, col + 2].some((x) => walked[row] >> (15 - Math.floor(Math.min(159, Math.max(0, x)) / 10)) & 1);
    return { ...c, i, part: Math.floor(i / 3), n: i % 3, walked, steps: count(walked.map((v, k) => v & c.open[k])), all: count(c.open), seen: c.marks.filter(([, row, col]) => near(row, col)) };
  });
  const sum = (k) => caverns.reduce((n, c) => n + c[k], 0);
  const [at4, col, row, cinders] = g.slice(16), lantern = at4 < 15 && cinders && row < 3 && col < 160 ? { i: at4, col, row, cinders } : null;      // the one she dropped
  return { survey: true, code: link, caverns, lantern, steps: sum("steps"), all: sum("all"), lit: [0, 1, 2, 3, 4].map((i) => bit(g[4], i)), verses: [0, 1, 2, 3, 4].map((i) => bit(g[9], i)), caches: Array.from({ length: 15 }, (_, i) => bit(g[7] + 256 * g[8], i)) };
}

// Two surveys as one link: the newer game's, with everything either of them knows.
export function join(old, now) {
  const a = bytes(old), b = bytes(now), out = [...b], keep = (i) => { out[i] = a[i] | b[i]; };
  [5, 8, 9, 10].forEach(keep);                // the fires, the caches and the verses
  for (let i = 1; i < 4; i++) out[i] = Math.max(a[i], b[i]);
  for (let i = 2 + GAME; i < SIZE; i++) keep(i);
  return letters(out);
}

export const share = (r) => (r.steps === r.all ? 100 : Math.min(99, Math.floor(100 * r.steps / r.all)));
export const title = () => "Survey of the shaft";
export const line = (r) => `${share(r)}% walked, ${r.caverns.filter((c) => c.steps).length} of 15 caverns`;

export function notes(r) {                   // what is still to be found, from what she has seen
  const out = [], l = r.lantern;
  if (l) out.push(`Her lantern is in ${where(r.caverns[l.i])}, on floor ${l.row + 1}, with ${count(l.cinders)} ${l.cinders === 1 ? "cinder" : "cinders"} in it.`);
  for (const c of r.caverns) for (const [kind, , , to] of c.seen) {
    if (kind === "door" && !r.caverns[to].steps) out.push(`There is a door in ${where(c)} that she has not been through.`);
    if (kind === "cache" && !r.caches[c.i]) out.push(`She has walked past a cache in ${where(c)} and not opened it.`);
    if (kind === "verse" && !r.verses[c.part]) out.push(`There is a verse-stone in ${where(c)} that she has not read.`);
  }
  return out.slice(0, 5);
}
const where = (c) => `the ${SHORT[c.n]} cavern of ${ONE.strata[c.part].name.replace(/^The/, "the")}`;

let ids = 0;
export function picture(c, r) {
  const id = `walked-${++ids}`, g = s("svg", { viewBox: `-2 -2 ${MAP.wide + 4} ${MAP.high + 4}`, role: "img", class: "cavern", "aria-label": `${c.name}: ${c.steps} of ${c.all} stretches walked. ${c.seen.length ? "On it: " + c.seen.map((m) => WORD[m[0]]).join(", ") + "." : ""}${r.lantern && r.lantern.i === c.i ? " Her lantern is here." : ""}` });
  const clip = s("clipPath", { id });
  c.walked.forEach((v, row) => { for (let k = 0; k < 16; k++) if (v >> (15 - k) & 1) clip.append(s("rect", { x: k * MAP.step - .5, y: row * MAP.storey - (row ? MAP.storey - MAP.floor : 0), width: MAP.step + 1, height: MAP.storey + (row ? MAP.storey - MAP.floor : 0) })); });
  const box = `M0 0H${MAP.wide}V${MAP.high}H0z`, inside = s("g", { "clip-path": `url(#${id})` });
  inside.append(s("path", { class: "air", d: box }), s("path", { class: "rock", d: c.rock }), s("path", { class: "ladder", d: c.ladders }));
  g.append(clip, s("path", { class: "dark", d: box }), inside);
  for (const [kind, row, col, to] of c.seen) {
    const done = (kind === "cache" && r.caches[c.i]) || (kind === "verse" && r.verses[c.part]) || (kind === "furn" && r.lit[c.part]), m = s("g", { class: `mark ${kind}${done ? " done" : ""}`, transform: `translate(${col * MAP.col} ${row * MAP.storey + MAP.floor})` });
    m.innerHTML = MAP.marks[kind];           // our own drawing, from caverns-65.js
    if (kind === "door") m.append(text(0, -29, `to ${to % 3 + 1}`));
    g.append(m);
  }
  if (r.lantern && r.lantern.i === c.i) {
    const m = s("g", { class: "mark lantern", transform: `translate(${r.lantern.col * MAP.col} ${r.lantern.row * MAP.storey + MAP.floor})` });
    m.innerHTML = '<path class="solid" d="M-6 0V-3H6V0z"/><path d="M-5-3V-12H5V-3M-4-12A4 5 0 0 1 4-12"/><path class="light" d="M0-11C3-8 3-7 3-6A3 2.5 0 0 1-3-6C-3-7-1-8 0-11z"/>';
    m.append(text(0, -22, "lantern"));
    g.append(m);
  }
  return g;
}
const WORD = { lift: "the lift", door: "a door", cache: "a cache", verse: "a verse-stone", furn: "the furnace", root: "roots", water: "a curtain of water" };

export function draw(r) {                    // the leaves of the page
  const cover = el("section", "", "leaf cover"), left = notes(r), out = [cover];
  cover.append(el("p", `${share(r)}% of the shaft is on this map. It shows only where Wren has walked${r.steps === r.all ? ", and that is everywhere" : ", so the dark parts are for you to find"}.`, "said"));
  cover.append(el("p", "Scan the survey again after another trip and the map grows. Every game you play adds to the same one.", "small mid"));
  if (left.length) { const ul = el("ul", "", "left"); ul.append(...left.map((t) => el("li", t))); cover.append(el("h2", "Seen, and not done"), ul); }
  ONE.strata.forEach((v, p) => {
    const mine = r.caverns.filter((c) => c.part === p && c.walked.some(Boolean));
    if (!mine.length) return;
    const leaf = el("section", "", "leaf deep");
    leaf.style.setProperty("--hue", v.hue);
    leaf.append(el("h2", v.name));
    for (const c of mine) {
      const roll = el("div", "", "scroll");
      roll.tabIndex = 0; roll.setAttribute("role", "region"); roll.setAttribute("aria-label", c.name);
      roll.append(picture(c, r));
      leaf.append(el("h3", `${c.n + 1}. ${c.name}`), roll);
    }
    out.push(leaf);
  });
  return out;
}
