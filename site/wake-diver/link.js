// What a Wake Diver link holds, and the dive swum again from it.
// The wake-diver repo's tools/report.py writes the same letters and says what each bit is.
import ONE from "./edition-1.js";
const EDITIONS = { 1: ONE };
const LETTERS = "0123456789ABCDEFGHIJKLMNOPQRSTUV", SUM = 0x5A;
export const LEVELS = ["easy", "normal", "hard"], STEP = [-16, 1, 16, -1];
export const WAIT = 4, STUNG = 8, FIRST = 9, SECOND = 10, EEL = 11, SPEARED_EEL = 12, SPEARED_FIRST = 13, SPEARED_SECOND = 14, WOKE = 15, CUT = 16, AIR = 20;
export const FULL = 255;
const FLOWS = [6, 7, 8], LULLS = [4, 3, 2];        // turns the Evensong's current flows, and slackens, by level

function read(link) {                       // what the letters say, or null
  if (!/^W[0-9A-V]{8,}$/.test(link)) return null;
  const all = [...link.slice(1)].map((c) => LETTERS.indexOf(c).toString(2).padStart(5, "0")).join(""), data = (all.match(/.{8}/g) || []).map((v) => parseInt(v, 2)), last = data.pop();
  if ((SUM + data.reduce((a, b) => a + b, 0) & 255) !== last) return null;
  const bits = data.map((b) => b.toString(2).padStart(8, "0")).join("");
  let at = 0, short = false;
  const n = (k) => { const t = bits.slice(at, at + k); at += k; if (t.length < k) { short = true; return 0; } return parseInt(t, 2); };
  const E = EDITIONS[n(3)];
  if (!E) return null;
  const d = { code: link, E, wreck: n(3), level: n(2), home: n(1), got: n(1), air: n(8), lamp: n(4), current: n(1), cut: n(1), wiring: 0, depth: 0, turns: [] };
  if (d.wreck > 5 || d.level > 2) return null;
  d.up = d.home && !d.got ? 1 : 0;           // back at the hatch, and up without the salvage: home is with it
  if (d.up) d.home = 0;
  if (d.wreck === 5) { d.wiring = n(3); d.depth = n(2); }
  for (let way = 0; !short;) {
    let ones = 0;
    while (ones < 6 && n(1)) ones++;
    if (ones === 6) return d;
    const what = ones === 0 ? way : ones === 1 ? way + (n(1) ? 1 : 3) & 3 : ones === 2 ? (n(1) ? WAIT : way ^ 2) : ones === 3 ? STUNG + n(3) : ones === 4 ? CUT + n(2) : AIR;
    d.turns.push(what);
    if (what < 4) way = what;
  }
  return null;
}

// Swim it again: every turn with where it ended, the air then, and what happened.
export function parse(link) {
  const d = read(link);
  if (!d) return null;
  const w = d.E.wrecks[d.wreck], maze = w.maze, L = d.level, at = (p) => maze[p >> 4]?.[p & 15] ?? "#", find = (c) => { const y = maze.findIndex((r) => r.includes(c)); return y < 0 ? -1 : y * 16 + maze[y].indexOf(c); };
  const start = find("S"), wires = w.wirings ? new Map(w.wirings[d.wiring]) : new Map();
  if (w.wirings && !w.wirings[d.wiring]) return null;
  Object.assign(d, { w, metres: w.depth || w.depths[d.depth], start, find, hull: (p) => at(p) === "#" });
  const log = [{ turn: 0, from: start, to: start, air: FULL, did: "start" }], spent = { swam: 0, load: 0, current: 0, still: 0, spear: 0, cut: 0, hurt: 0, time: 0 }, seen = new Set([start]), have = new Set();
  let pos = start, air = FULL, band = 15, tide = 0, turn = 0, got = false, home = false, turnOf = null;
  const pay = (n, what) => { spent[what] += Math.min(n, air); air = Math.max(0, air - n); }, add = (o) => { turnOf = { turn, from: pos, to: pos, air, ...o }; log.push(turnOf); return turnOf; };
  const flow = () => {
    if (w.flow === null) return;
    tide++;
    if (tide & 128) { if ((tide & 127) >= LULLS[L]) tide = 0; } else if (tide >= FLOWS[L]) tide = 128;
  };
  for (const what of d.turns) {
    if (what === AIR) {
      if (--band < 0) return null;
      if (air > 16 * band + 15) { spent.time += air - (16 * band + 15); air = 16 * band + 15; }
      turnOf.air = air;
      continue;
    }
    if (home) return null;
    if (what >= STUNG && what <= EEL || what === WOKE) {
      if (what === WOKE) add({ did: "woke" });
      else { pay(d.E.hurt[L], "hurt"); add({ did: "hurt", by: what }); }
      continue;
    }
    turn++;
    if (what === WAIT) { pay(1, "still"); add({ did: "still" }); flow(); continue; }
    if (what >= SPEARED_EEL && what <= SPEARED_SECOND) { pay(1, "spear"); add({ did: "speared", what }); flow(); continue; }
    if (what >= CUT) { pay(d.E.cut[L], "cut"); add({ did: "cut", at: pos + STEP[what - CUT] }); flow(); continue; }
    const t = pos + STEP[what];
    if (at(t) === "#") return null;
    pay(1, "swam");
    if (got) pay(1, "load");
    if (w.flow !== null && what === (w.flow ^ 2) && !(tide & 128)) pay(1, "current");
    const out = wires.get(t) ?? t, c = at(out), to = c === "D" || c === "U" ? out ^ 128 : out, m = add({ did: "swam", way: what, on: t, to });
    if (out !== t) m.door = true;
    if (to !== out) m.climb = to & 128 ? "down" : "up";
    pos = to;
    seen.add(pos);
    flow();
    if (m.climb) continue;
    const take = { H: w.tool, C: "lamp", N: "slate" }[c];
    if (take && !have.has(take)) {
      have.add(take);
      m.took = take;
      if (take === "tank") { band = Math.min(15, band + (d.E.tank[L] >> 4)); air = Math.min(FULL, air + d.E.tank[L]); m.air = air; }
    } else if (c === "$" && !got) { got = true; m.took = "salvage"; } else if (pos === start && got) home = !!d.home;      // the last breath can go on the last step: at the hatch, and too late
  }
  if (!d.cut && (got !== !!d.got || home !== !!d.home || (d.up && (pos !== start || !turn)))) return null;
  if (air > d.air && !d.cut) { spent.time += air - d.air; air = d.air; }
  log.at(-1).air = d.cut ? log.at(-1).air : d.air;
  return Object.assign(d, { log, spent, seen, have, turnCount: turn, end: pos, trail: (have.has("lamp") ? 1 : 0) + (have.has("slate") ? 2 : 0) });
}
export const key = (d) => d.code;           // no two dives go the same way, turn for turn
