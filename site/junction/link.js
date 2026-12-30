// What a Junction link holds. The keepers repo's games/02-junction/tools/report.py writes the same letters and says what each bit is.
// The rules' numbers are here too, so what the line was worth, and what each season cost, is worked out and not sent.
import ONE from "./edition-1.js";
const EDITIONS = { 1: ONE };
const LETTERS = "0123456789ABCDEFGHIJKLMNOPQRSTUV";
export const CLOSED = 0, OPEN = 1, SOLD = 2, TRACKS = 4;
export const [MAIL, COAL, GRAIN, TIMBER, FISH] = [0, 1, 2, 3, 4], TOWN = 0;
export const [TANK, GOODS, HEAVY] = [1, 2, 3];                       // an engine on a track; 0 is none
export const [NAME, OUT, PRICE, WAGONS, SPEED, BURNS] = [0, 1, 2, 3, 4, 5];
const stepped = (v, unit, step, half) => (v < half ? v * unit : half * unit + (v - half) * step);
const add = (list, get = (v) => v) => list.reduce((t, v, i) => t + get(v, i), 0), floor = Math.floor, list = (k, f) => Array.from({ length: k }, (_, i) => f(i));
export const resale = (R, kind) => (kind ? floor(R.engines[kind - 1][PRICE] / 20) * 10 : 0);

export function parse(code) {               // the report, or null if it is not a whole one
  try {
    if (!/^J[0-9A-V]+$/.test(code)) return null;
    const v = [...code.slice(1)].map((c) => LETTERS.indexOf(c)), last = v.pop();
    if (v.reduce((c, x) => (5 * c + x) & 31, 0) !== last) return null;
    const bits = v.map((x) => x.toString(2).padStart(5, "0")).join("");
    let at = 0;
    const n = (k) => { if (at + k > bits.length) throw new Error("short"); at += k; return parseInt(bits.slice(at - k, at), 2); };
    const edition = n(3), R = EDITIONS[edition];
    if (!R) return null;
    const r = { code, edition, R, level: n(2), over: n(2), seasons: n(6), left: n(2), broke: !!n(1), cash: n(14) * 10, debt: n(11) * 10, short: n(6), first: n(6), opened: [0, ...list(3, () => { const s = n(6); return s ? s - 1 : null; })],
      bought: list(3, () => n(5)), parted: list(3, () => n(5)), total: n(15) * 10, wagons: list(5, () => n(8) * 4), coal: n(11) * 10, serviced: n(9), mended: n(6), cleared: n(6),
      trips: list(4, () => n(8)), stood: list(4, () => n(7) * 4), stuck: list(4, () => n(6) * 2), glut: list(5, () => n(7) * 200) };
    if (r.level > 2 || r.over > SOLD || r.left > 2 || r.seasons < 1 || r.seasons > 40) return null;
    r.sold = R.base.map((row) => row.map((p) => (p && n(1) ? stepped(n(8), 100, 300, 128) : 0)));
    let now = [TANK, 0, 0, 0];
    r.by = list(r.seasons, (season) => {
      const s = { season, took: stepped(n(6), 100, 250, 32), known: r.left < 2 || season % 4 === 3 || season === r.seasons - 1 };
      if (s.known && n(1)) now = r.opened.map((o) => (o !== null && o <= season ? n(2) : 0));
      return { ...s, engines: now };
    });
    r.years = list(Math.ceil(r.seasons / 4), () => ({ broke: n(2), washed: n(2), stood: r.left ? null : n(5) * 8 }));
    const step = r.left ? 8 : 4;
    r.books = list(Math.ceil(r.seasons / step) - 1, (i) => ({ season: (i + 1) * step - 1, cash: stepped(n(6), 200, 1800, 32), debt: n(5) * 400 }));
    if (r.left === 2) {                      // the engines are of each year's end: the seasons before it are taken to have had the same
      r.paid = n(8);
      for (let i = r.seasons - 1; i >= 0; i--) if (!r.by[i].known) r.by[i].engines = r.by[i + 1].engines.map((k, t) => (r.opened[t] !== null && r.opened[t] <= i ? k : 0));
    }
    if (bits.length - at > 4 || /1/.test(bits.slice(at))) return null;
    return Object.assign(r, sums(r));
  } catch { return null; }
}
export const key = (r) => r.code;

// What the page works out for itself, from the rules.
function sums(r) {
  const { R } = r, L = R.levels[r.level], end = r.by.at(-1).engines, last = r.seasons - 1, open = (t, s) => r.opened[t] !== null && r.opened[t] <= s;
  const books = [{ season: -1, debt: R.debt }, ...r.books, { season: last, debt: r.debt }];
  const debtAt = (s) => { const i = books.findIndex((b) => b.season >= s), b = books[i], a = books[i - 1] || b; return b.season === a.season ? b.debt : a.debt + (b.debt - a.debt) * (s - a.season) / (b.season - a.season); };
  if (r.over === SOLD) r.by[last].part = true;
  for (const s of r.by) {
    s.open = r.opened.filter((o) => o !== null && o <= s.season).length;
    if (s.part) continue;
    s.dues = L.dues[floor(s.season / 4)]; s.wages = R.wages * s.engines.filter(Boolean).length; s.upkeep = add(R.upkeep, (v, t) => (open(t, s.season) ? v : 0)); s.interest = floor(debtAt(s.season - .5) / 320) * 10;
    s.costs = s.dues + s.wages + s.upkeep + s.interest;
  }
  if (!r.left) { let more = add(r.stood) + 6 - add(r.years, (y) => y.stood); r.years.forEach((y, i) => { const v = Math.max(0, Math.min(7, Math.round(more / (r.years.length - i)))); y.stood += v; more -= v; }); }     // each year's were cut down to eights
  r.years.forEach((y, i) => { const mine = r.by.filter((s) => floor(s.season / 4) === i), weeks = 13 * add(mine, (s) => (s.part ? .5 : 1) * s.engines.filter(Boolean).length); y.took = add(mine, (s) => s.took); y.share = y.stood === null || !weeks ? null : Math.min(1, y.stood / weeks); });
  const whole = r.by.filter((s) => !s.part), dues = add(whole, (s) => s.dues), upkeep = add(whole, (s) => s.upkeep), wages = r.left === 2 ? r.paid * R.wages : add(whole, (s) => s.wages);
  const price = (k) => R.engines[k][PRICE], engines = add(r.bought, (n, k) => n * price(k)), back = add(r.parted, (n, k) => n * resale(R, k + 1)), tracks = add(R.open, (v, t) => (r.opened[t] === null ? 0 : v));
  const service = r.serviced * R.service, mend = r.mended * R.mend, wash = r.cleared * R.wash;
  const interest = L.cash - R.debt + r.total + back - dues - upkeep - wages - r.coal - service - mend - wash - engines - tracks - (r.cash - r.debt);      // what is left when all the rest is known
  const worth = r.cash - r.debt + add(end, (k) => resale(R, k)) + tracks;
  const out = { end, dues, upkeep, wages, engines, back, tracks, service, mend, wash, interest, worth, sent: add(r.wagons), glutted: add(r.glut) };
  return { ...out, lines: list(TRACKS, (t) => line({ ...r, ...out }, t, whole)) };
}
// What one track brought in, and what it cost. A wagon that came in on one track and went out on another was carried by two trains, so half its price is put to each. The mail, and what was sold in the town, was carried by one.
function line(r, t, whole) {
  if (r.opened[t] === null) return null;
  const { R } = r, good = t + 1, place = t + 1, cells = r.sold.flatMap((row, p) => row.map((v, g) => ({ p, g, v })));
  const took = add(cells, ({ p, g, v }) => { const out = p === place, home = g === good; return out && g === MAIL || home && p === TOWN ? v : out || home ? v / 2 : 0; });
  const mine = r.by.filter((s) => s.engines[t]), weeks = Math.max(r.stood[t] + r.stuck[t], 13 * add(mine, (s) => (s.part ? .5 : 1)));
  const burn = (u) => { const m = r.by.filter((s) => s.engines[u]); return m.length ? r.trips[u] * add(m, (s) => R.engines[s.engines[u] - 1][BURNS]) / m.length : 0; }, all = add([0, 1, 2, 3], burn);
  const coal = all ? r.coal * burn(t) / all : 0, wages = R.wages * add(mine, (s) => (s.part ? 0 : 1)), upkeep = R.upkeep[t] * add(whole, (s) => (s.season >= r.opened[t] ? 1 : 0));
  let was = t ? 0 : TANK, spent = 0;
  const had = [];                                                     // the engines it had, and from when
  if (was) had.push({ kind: was, since: 0 });
  for (const s of r.by) { const k = s.engines[t]; if (k === was) continue; spent += (k ? R.engines[k - 1][PRICE] : 0) - resale(R, was); if (s.season === 0) had.length = 0; had.push({ kind: k, since: s.season }); was = k; }
  spent -= resale(R, was);                                            // the engine still there counts for half
  const run = coal + wages + upkeep;
  return { t, took, coal, wages, upkeep, run, spent, had, weeks, ran: Math.max(0, weeks - r.stood[t] - r.stuck[t]), made: took - run - spent };
}
export function rank(r) {
  if (r.over === CLOSED) return 5;
  const n = r.R.worth.filter((w) => r.worth >= w).length;
  return r.over === SOLD ? Math.min(r.R.ranks.length - 2, n) : n;
}
export const rankName = (r) => (rank(r) < 5 ? r.R.ranks[rank(r)] : `Gone in ${1890 + floor((r.seasons - 1) / 4)}`);
export const badges = (r) => [["Debt free", r.debt === 0], ["Never short", r.short === 0], ["Four tracks", r.opened.every((o) => o !== null)], ["No breakdown", !r.broke]].filter(([, on]) => on).map(([n]) => n);
