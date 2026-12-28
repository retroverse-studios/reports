// What a Many Worlds link holds, and the game's rules, to play the run again from it.
// The many-worlds repo's tools/report.py writes the same letters and says what each byte is. The rules are class Run of its tools/deck.py.
import ONE from "./edition-1.js";
const EDITIONS = { 1: ONE };
const SAFE = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_";
const CHECK = 0xA5, TOP = 20, LATE = 4, DRAW = 0xE0, STORY = 0xF0, NONE = 15;

const stir = (v, side) => { v = (v + side + 1) & 255; return v & 1 ? (v >> 1) ^ 0xB8 : v >> 1; };

// One run: the cards it showed, each with the bars before and after, and how it ended. Null if the answers stop before the end or go on after it.
export function play(w, tale, stakes, answers) {
  let stats = [...w.start], flags = 0, drawn = 0, lfsr = tale, card = 0, ending = null, led = false;
  const seen = new Set(), steps = [], setBy = {};
  const fits = (c) => { const q = w.cards[c].req; return !q || (flags >> q[0] & 1) === q[1]; };
  const gate = (c) => { while (!fits(c)) c++; return c; };
  for (const side of answers) {
    if (ending !== null) return null;
    const c = w.cards[card], up = w.length - drawn <= LATE ? stakes : 0, fx = c.fx.map((f) => f.map((v) => v + Math.sign(v) * up));
    seen.add(card);
    const step = { card, side, fx, late: up, led, because: c.req && c.req[1] ? setBy[c.req[0]] : null, before: stats };
    stats = stats.map((v, i) => Math.min(TOP, Math.max(0, v + fx[side][i])));
    steps.push({ ...step, after: stats });
    const over = stats.findIndex((v) => v === 0 || v === TOP);
    if (over >= 0) { ending = 2 * over + (stats[over] ? 1 : 0); continue; }
    if (c.set[side] !== NONE) { flags |= 1 << c.set[side]; setBy[c.set[side]] = steps.length - 1; }
    lfsr = stir(lfsr, side);
    const next = c.next[side];
    led = next < DRAW;
    if (next >= STORY) ending = 8 + next - STORY;
    else if (led) card = gate(next);
    else {
      const can = drawn < w.length ? w.cards.flatMap((k, i) => (k.pool && !seen.has(i) && fits(i) ? [i] : [])) : [];
      if (can.length) { drawn++; card = can[lfsr % can.length]; } else card = gate(w.finale);
    }
  }
  return ending === null ? null : { steps, ending };
}

export function parse(link) {               // the report, or null if it is not a whole one
  if (!/^B[\w-]{8}$/.test(link)) return null;
  const b = [...link.slice(1)].map((c) => SAFE.indexOf(c).toString(2).padStart(6, "0")).join("").match(/.{8}/g).map((v) => parseInt(v, 2));
  const worlds = EDITIONS[b[0]], w = worlds && worlds[b[1] >> 4], bits = (b[3] << 8 | b[4]).toString(2).slice(1);
  if (!w || b[1] & 7 || !bits || (CHECK + b[0] + b[1] + b[2] + b[3] + b[4] & 255) !== b[5]) return null;
  const stakes = b[1] >> 3 & 1 ? 2 : 1, run = play(w, b[2], stakes, [...bits].map(Number));
  return run && { code: link, edition: b[0], world: w, tale: b[2], stakes, ...run, end: w.endings[run.ending], won: run.ending >= 8 };
}
// The same run, however often its code is scanned. The same tale with other answers is another run.
export const key = (r) => r.code;
