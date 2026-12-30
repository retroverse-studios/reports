// What a Paddock link holds. The keepers repo's games/03-paddock/tools/report.py writes the same letters and says what each bit is.
// The rules' numbers are here too, so what the park was worth, and what each season cost, is worked out and not sent.
import ONE from "./edition-1.js";
const EDITIONS = { 1: ONE };
const LETTERS = "0123456789ABCDEFGHIJKLMNOPQRSTUV";
export const CLOSED = 0, OPEN = 1, SHUT = 2, SOLD = 3, PENS = 5, NONE = 6;
export const [BUILT, BOUGHT, LEFT, DIED, FENCE, ESCAPE] = [0, 1, 2, 3, 4, 5];
const stepped = (v, step) => (v < 64 ? v * 100 : 6400 + (v - 64) * step), floor = Math.floor;

export function parse(code) {               // the report, or null if it is not a whole one
  try {
    if (!/^P[0-9A-V]+$/.test(code)) return null;
    const v = [...code.slice(1)].map((c) => LETTERS.indexOf(c)), last = v.pop();
    if (v.reduce((c, x) => (5 * c + x) & 31, 0) !== last) return null;
    const bits = v.map((x) => x.toString(2).padStart(5, "0")).join("");
    let at = 0;
    const n = (k) => { if (at + k > bits.length) throw new Error("short"); at += k; return parseInt(bits.slice(at - k, at), 2); };
    const edition = n(3), R = EDITIONS[edition];
    if (!R) return null;
    const r = { code, edition, R, level: n(2), over: n(2), seasons: n(6), left: n(2), cash: n(14) * 10, debt: n(11) * 10, name: n(8), hurt: n(3), escapes: n(7), short: n(6), first: n(6) };
    if (r.level > 2 || r.seasons < 1 || r.seasons > 40) return null;
    const list = (k, f) => Array.from({ length: k }, (_, i) => f(i)), step = r.left ? 8 : 4;
    r.takings = list(r.seasons, () => stepped(n(7), 500));
    r.books = list(Math.ceil(r.seasons / step) - 1, (i) => ({ season: (i + 1) * step - 1, cash: stepped(n(7), 1500), debt: n(5) * 400, name: n(5) * 8 }));
    r.years = list(Math.ceil(r.seasons / 4), () => ({ hungry: n(4) / 32, weak: n(4) / 32, dear: n(3) * 8, cheap: n(3) * 8 }));
    r.start = r.left === 3 ? n(6) : 0;
    r.built = r.left === 3 ? n(3) : 1;
    r.kinds = r.left === 3 ? list(PENS, () => n(3)) : [0, NONE, NONE, NONE, NONE];
    r.events = [];
    for (let season = r.start; season < r.seasons; season++) while (n(1)) {
      const e = { season, what: n(3) };
      if (e.what > ESCAPE) return null;
      if (e.what !== BUILT) e.pen = n(3);
      if (e.what === BOUGHT) e.kind = n(3);
      if (e.what === ESCAPE) Object.assign(e, { answer: n(2), hurt: n(2), out: n(3) });
      if (e.pen >= PENS || e.kind >= NONE) return null;
      r.events.push(e);
    }
    if (bits.length - at > 4 || /1/.test(bits.slice(at))) return null;
    return Object.assign(r, sums(r));
  } catch { return null; }
}
export const key = (r) => r.code;

// ---------------------------------------------------------------- the rules, as sims/park_model.py has them
export const [NAME, OUT, PRICE, DRAW, FEED, HUNGER, WEAR, DANGER, MEAT, WAGES] = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9];
export const resale = (R, kind) => floor(R.animals[kind][PRICE] / 2);
export const fair = (R, draw) => Math.min(4, 1 + (draw >> R.fair));

function sums(r) {
  const { R } = r, L = R.levels[r.level], end = r.seasons - 1, cut = r.over === SHUT || r.over === SOLD;
  let built = r.built, kinds = [...r.kinds];
  const stays = [], here = kinds.map((kind, pen) => { if (kind === NONE) return null; const s = { pen, kind, from: r.start, bought: null, to: null, how: null, first: r.start === 0 }; stays.push(s); return s; });
  const pens = Array.from({ length: PENS }, (_, i) => ({ built: i < built ? r.start : null, fences: [] }));
  const by = r.takings.map((took, season) => ({ season, took, part: cut && season === end, known: season >= r.start }));
  for (const v of by) if (v.known) {
    for (const e of r.events.filter((x) => x.season === v.season)) {
      if (e.what === BUILT) { e.pen = built; pens[built].built = v.season; built++; }
      if (e.what === FENCE) { e.grade = pens[e.pen].fences.length + 1; pens[e.pen].fences.push(v.season); }
      if (e.what === LEFT || e.what === DIED) { e.kind = kinds[e.pen]; Object.assign(here[e.pen], { to: v.season, how: e.what }); here[e.pen] = null; kinds[e.pen] = NONE; }
      if (e.what === BOUGHT) { kinds[e.pen] = e.kind; here[e.pen] = { pen: e.pen, kind: e.kind, from: v.season, bought: v.season, to: null, how: null }; stays.push(here[e.pen]); }
      if (e.what === ESCAPE) e.kind = kinds[e.pen];
    }
    v.kinds = [...kinds]; v.built = built; v.count = kinds.filter((k) => k !== NONE).length;
    v.draw = kinds.reduce((t, k) => t + (k === NONE ? 0 : R.animals[k][DRAW]), 0);
  }
  if (r.start === r.seasons) built = r.built;
  // the debt between the seasons the link has, in a straight line
  const pts = [{ season: -1, debt: R.debt }, ...r.books, { season: end, debt: r.debt }];
  const debtAt = (season) => { const b = pts.find((p) => p.season >= season), a = pts.filter((p) => p.season <= season).at(-1); return b.season === a.season ? a.debt : a.debt + (b.debt - a.debt) * (season - a.season) / (b.season - a.season); };
  for (const v of by) if (v.known && !v.part) {
    v.wages = v.kinds.reduce((t, k) => t + (k === NONE ? 0 : R.animals[k][WAGES]), 0); v.rates = L.rates[floor(v.season / 4)]; v.upkeep = R.upkeep * v.built;
    v.interest = Math.round(debtAt(v.season) / 320) * 10; v.costs = v.wages + v.rates + v.upkeep + v.interest;
  }
  // what each animal brought in: its share of a season's takings, by its draw. Half a season for the one it came or went in
  for (const s of stays) { s.took = 0; s.seasons = 0; s.wages = 0; }
  const time = (s, season) => (season < s.from || (s.to !== null && season > s.to) ? 0 : (season === s.bought || season === s.to) ? .5 : 1);
  for (const v of by) if (v.known) {
    const there = stays.map((s) => [s, time(s, v.season)]).filter(([, t]) => t), all = there.reduce((t, [s, w]) => t + w * R.animals[s.kind][DRAW], 0), heads = there.reduce((t, [, w]) => t + w, 0), stall = Math.min(5, heads) / 16, price = fair(R, all), part = stall / (stall + price);
    for (const [s, w] of there) { s.took += v.took * ((1 - part) * w * R.animals[s.kind][DRAW] / all + part * w / heads); s.seasons += w * (v.part ? .5 : 1); if (!v.part && v.kinds[s.pen] === s.kind && (s.to === null || s.to > v.season)) s.wages += R.animals[s.kind][WAGES]; }
  }
  // the feed, the mending and the vet are what is left when everything else that came in and went out is known
  const got = r.takings.reduce((t, v) => t + v, 0) + L.cash - R.debt, whole = by.filter((v) => !v.part), fees = r.events.filter((e) => e.what === ESCAPE && e.answer === 2).map((e) => e.season).length * R.wardens + r.hurt * R.hurt;
  const bought = r.events.reduce((t, e) => t + (e.what === BUILT ? R.pens[e.pen] : e.what === BOUGHT ? R.animals[e.kind][PRICE] : e.what === FENCE ? R.fences[e.grade][2] : e.what === LEFT ? -resale(R, e.kind) : 0), 0);
  const daily = r.start || r.left > 1 ? null : Math.max(0, got - (r.cash - r.debt) - bought - fees - whole.reduce((t, v) => t + v.costs, 0));
  for (const s of stays) s.feed = Math.round(s.seasons * 13 * R.animals[s.kind][HUNGER] / 105) * R.animals[s.kind][FEED];      // as if it were fed at a hunger of 96 or so
  const mends = stays.reduce((t, s) => t + s.seasons * 13 / 12 * R.fences[Math.min(2, pens[s.pen].fences.length)][3], 0), guess = mends + stays.reduce((t, s) => t + s.feed, 0);
  for (const s of stays) {
    const a = R.animals[s.kind];
    if (daily !== null && guess) s.feed *= daily / guess;
    s.paid = s.bought === null ? 0 : a[PRICE]; s.back = s.how === DIED ? 0 : resale(R, s.kind);
    s.made = s.took + s.back - s.paid - s.wages - s.feed;
  }
  const worth = Math.min(99990, r.cash - r.debt + kinds.reduce((t, k) => t + (k === NONE ? 0 : resale(R, k)), 0) + R.pens.slice(0, built).reduce((t, c) => t + floor(c / 2), 0));
  return { by, stays, pens, worth, daily, end: { kinds, built }, total: r.takings.reduce((a, b) => a + b, 0) };
}
export const full = (r) => r.end.kinds.every((k) => k !== NONE);
export function rank(r) {
  if (r.over === CLOSED || r.over === SHUT) return 5 + floor((r.seasons - 1) / 4);
  const n = r.R.worth.filter((w) => r.worth >= w).length;
  return r.over !== SOLD && full(r) ? n : Math.min(3, n);
}
export const rankName = (r) => (rank(r) < 5 ? r.R.ranks[rank(r)] : `Gone in ${1920 + rank(r)}`);
export const badges = (r) => [["Debt free", r.debt === 0], ["Never short", r.short === 0], ["Full park", full(r)], ["No escape", r.escapes === 0]].filter(([, on]) => on).map(([n]) => n);
