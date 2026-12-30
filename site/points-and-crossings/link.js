// What a Points & Crossings link holds. The points-and-crossings repo's tools/report.py writes the same letters and says what each bit is.
import ONE from "./edition-1.js";
const EDITIONS = { 1: ONE }, LETTERS = "0123456789ABCDEFGHIJKLMNOPQRSTUV";
export const LOGGED = 4, PLACE = 100, LAP = 5, LOW = 1, FAST = 2, STILL = 3;

export function parse(link) {               // the report, or null if it is not a whole one
  if (!/^T[0-9A-V]{36}$/.test(link)) return null;
  const v = [...link.slice(1)].map((c) => LETTERS.indexOf(c)), last = v.pop();
  if (v.reduce((a, x) => (5 * a + x) & 31, 0) !== last) return null;
  const bits = v.map((x) => x.toString(2).padStart(5, "0")).join("");
  let at = 0, bad = false;
  const n = (k) => { at += k; return parseInt(bits.slice(at - k, at), 2); }, figure = () => { const d = n(4); if (d > 9) bad = true; return d; }, two = () => figure() * 10 + figure();
  const coins = Array.from({ length: 10 }, () => n(6)), low = [two(), two()], high = [figure(), figure()];
  const r = { code: link, places: coins, coins: high[0] * 100 + low[0], seen: high[1] * 100 + low[1], bolts: n(4), ramps: n(4), decoys: n(3), jumps: two() };
  const ended = n(2), crashes = n(4), log = Array.from({ length: LOGGED }, () => ({ hundred: n(5), kind: n(2), ten: figure() }));
  const edition = n(2), start = n(4);
  r.far = two() * 100 + two();
  if (bad || !EDITIONS[edition] || start > 9 || !crashes || !ended) return null;
  // The first four crashes to the nearest ten below, and the last one, which ended the run, exactly.
  const known = log.slice(0, Math.min(crashes, LOGGED));
  if (known.some((c) => !c.kind)) return null;
  r.crashes = known.map((c) => ({ at: c.hundred * 100 + c.ten * 10, kind: c.kind }));
  if (crashes <= LOGGED) r.crashes.pop();
  r.crashes.push({ at: r.far, kind: ended, last: true });
  return Object.assign(r, { edition, E: EDITIONS[edition], start, count: crashes });
}
export const key = (r) => r.code;           // two runs with the same of everything are the same run

// Where a run is after so many steps: the place, by day or by night, and which lap.
export const where = (r, d) => ({ place: ((r.start >> 1) + Math.floor(d / PLACE)) % LAP, night: ((r.start & 1) + Math.floor(d / (PLACE / 2))) % 2, lap: 1 + Math.floor(d / (PLACE * LAP)) });
