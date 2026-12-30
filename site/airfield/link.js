// What an Airfield link holds. The keepers repo's games/06-airfield/tools/report.py writes the same letters and says what each bit is.
// The rules' numbers are here too, so what the field was worth, and what each season cost, is worked out and not sent.
import ONE from "./edition-1.js";
const EDITIONS = { 1: ONE };
const LETTERS = "0123456789ABCDEFGHIJKLMNOPQRSTUV";
export const CLOSED = 0, OPEN = 1, SOLD = 2, PLACES = 6;
export const [PLACE, HANGAR, TANK, RUNWAY] = [0, 1, 2, 3];
export const [NAME, FEE, TAKES, REPAIR, TROUBLE, RENT] = [0, 1, 2, 3, 4, 5];
const stepped = (v, unit, step, half) => (v < half ? v * unit : half * unit + (v - half) * step), coarse = (v, exact, step) => (v < exact ? v : exact + (v - exact) * step);
const add = (list, get = (v) => v) => list.reduce((t, v) => t + get(v), 0), floor = Math.floor;

export function parse(code) {               // the report, or null if it is not a whole one
  try {
    if (!/^L[0-9A-V]+$/.test(code)) return null;
    const v = [...code.slice(1)].map((c) => LETTERS.indexOf(c)), last = v.pop();
    if (v.reduce((c, x) => (5 * c + x) & 31, 0) !== last) return null;
    const bits = v.map((x) => x.toString(2).padStart(5, "0")).join("");
    let at = 0;
    const n = (k) => { if (at + k > bits.length) throw new Error("short"); at += k; return parseInt(bits.slice(at - k, at), 2); }, list = (k, f) => Array.from({ length: k }, (_, i) => f(i));
    const edition = n(3), R = EDITIONS[edition];
    if (!R) return null;
    const r = { code, edition, R, level: n(2), over: n(2), seasons: n(6), left: n(1), cash: n(14) * 10, debt: n(11) * 10, name: n(8), short: n(6), first: n(6), kinds: list(3, () => n(10)),
      sold: n(11) * 4, hand: n(11) * 4, bought: n(11) * 4, repairs: n(10) * 50, lots: n(6), rents: n(12) * 10, why: list(3, () => n(6)), full: n(11), grass: n(7), spots: list(PLACES - 1, () => n(9) * 100) };
    if (r.level > 2 || r.over > SOLD || r.seasons < 1 || r.seasons > 40) return null;
    r.by = list(r.seasons, (season) => { const s = { season, took: stepped(n(6), 100, 300, 32), hand: !!n(1), built: [] }; while (n(1)) s.built.push(n(2)); return s; });
    r.years = list(Math.ceil(r.seasons / 4), () => { const y = { landed: n(7), full: coarse(n(5), 8, 8) }, g = n(3); return { ...y, grass: g && 1 << g - 1, lost: coarse(n(4), 10, 4) }; });
    const step = r.left ? 8 : 4;
    r.books = list(Math.ceil(r.seasons / step) - 1, (i) => ({ season: (i + 1) * step - 1, cash: stepped(n(6), 200, 1300, 32), debt: n(5) * 400 }));
    r.sheds = list(add(r.by, (s) => s.built.filter((k) => k === HANGAR).length), () => n(8) * 100);
    if (bits.length - at > 4 || /1/.test(bits.slice(at)) || r.sheds.length > PLACES) return null;
    return Object.assign(r, sums(r));
  } catch { return null; }
}
export const key = (r) => r.code;

// Each year's count is a little low where it was cut down. The whole game's is exact, so what is missing goes back to the years that may lack it.
function spread(years, k, room, total) {
  const rooms = years.map((y) => room(y[k])), all = add(rooms), lack = Math.max(0, total - add(years, (y) => y[k]));
  let run = 0, given = 0;
  years.forEach((y, i) => { run += all ? rooms[i] / all * lack : 0; const n = Math.round(run) - given; y[k] += n; given += n; });
}

// ---------------------------------------------------------------- the rules, as sims/field_model.py has them
function sums(r) {
  const { R } = r, L = R.levels[r.level], end = r.seasons - 1, cut = r.over === SOLD;
  const at = { places: R.places[0], hangars: 0, tank: 0, runway: 0 }, from = { places: Array.from({ length: PLACES }, (_, i) => (i < R.places[0] ? 0 : null)), hangars: [], tank: [0], runway: [0] };
  for (const s of r.by) {
    for (const what of s.built) {
      if (what === PLACE) from.places[at.places++] = s.season;
      if (what === HANGAR) { from.hangars.push(s.season); at.hangars++; }
      if (what === TANK) { from.tank.push(s.season); at.tank++; }
      if (what === RUNWAY) { from.runway.push(s.season); at.runway++; }
    }
    if (at.places > PLACES || at.hangars > at.places || at.tank > 2 || at.runway > 2) throw new Error("built too much");
    s.at = { ...at }; s.part = cut && s.season === end;
  }
  // the debt between the years the link has, in a straight line
  const pts = [{ season: -1, debt: R.debt }, ...r.books, { season: end, debt: r.debt }];
  const debtAt = (n) => { const b = pts.find((p) => p.season >= n), a = pts.filter((p) => p.season <= n).at(-1); return b.season === a.season ? a.debt : a.debt + (b.debt - a.debt) * (n - a.season) / (b.season - a.season); };
  for (const s of r.by) if (!s.part) {
    s.lease = R.lease[floor(s.season / 4)]; s.interest = Math.round(debtAt(s.season) / 320) * 10;
    s.upkeep = s.at.places * R.place[1] + s.at.hangars * R.hangar[1] + s.at.tank * R.tanked + R.pave[s.at.runway];
    s.wage = s.season < 39 && (r.by[s.season + 1] || s).hand ? R.wage : 0;           // for the season to come
    s.costs = s.lease + s.interest + s.upkeep + s.wage;
  }
  const y = r.years, lost = add(r.why), landed = add(r.kinds), hired = r.by.filter((s) => s.hand).length, fees = add(r.kinds.map((n, k) => n * R.planes[k][FEE])), fuel = r.sold * R.sell, total = fees + fuel + r.repairs + r.rents;
  spread(y, "full", (v) => (v < 8 ? 0 : v > 191 ? 60 : 7), r.full);
  spread(y, "grass", (v) => (v > 63 ? 64 : Math.max(0, v - 1)), r.grass);
  spread(y, "lost", (v) => (v < 10 ? 0 : v > 29 ? 20 : 3), lost);
  y.forEach((v, i) => { v.took = add(r.by.filter((s) => floor(s.season / 4) === i), (s) => s.took); });
  const built = { places: (at.places - R.places[0]) * R.place[0], hangars: at.hangars * R.hangar[0], tanks: add(R.tank.slice(0, at.tank + 1)), runways: add(R.runway.slice(0, at.runway + 1)) }, building = add(Object.values(built));
  const whole = r.by.filter((s) => !s.part), lease = add(whole, (s) => s.lease), upkeep = add(whole, (s) => s.upkeep), wages = hired * R.wage, goods = r.bought * R.buy + r.lots * R.parts;
  const worth = Math.min(99990, r.cash - r.debt + floor(building / 2)), interest = L.cash - R.debt + total - building - lease - upkeep - wages - goods - (r.cash - r.debt);      // the interest is what is left when all the rest is known
  const spots = [total - add(r.spots), ...r.spots];
  return { end: at, from, landed, lost, hired, fees, fuel, total, built, building, lease, upkeep, wages, goods, interest, worth, spots, paid: earners({ ...r, at, from, spots, goods, total, hired }) };
}
// What each thing that was built brought in, and what it cost. A plane parks at the first free place from the left, so what a place took would have flown on without it.
function earners(r) {
  const { R, from } = r, ends = r.over === SOLD ? r.seasons - 1 : r.seasons, held = (n) => ends - n, goods = r.goods / Math.max(1, r.total - r.rents), out = [];
  const put = (what, n, since, took, run, price) => out.push({ what, n, since, took, run, price, made: took - run - price + floor(price / 2) });
  from.places.forEach((since, i) => { if (since === null) return; const took = Math.max(0, r.spots[i] - (r.sheds[i] || 0)); put(PLACE, i, since, took, took * goods + R.place[1] * held(since), i < R.places[0] ? 0 : R.place[0]); });
  from.hangars.forEach((since, i) => put(HANGAR, i, since, r.sheds[i], R.hangar[1] * held(since), R.hangar[0]));
  // a runway is worth what a bigger plane brings in over a light one, after its fuel and parts
  const each = R.planes.map((p) => p[FEE] + p[TAKES] * (R.sell - R.buy) + p[TROUBLE] / 256 * (p[REPAIR] - R.parts / R.lot));
  from.runway.slice(1).forEach((since, i) => put(RUNWAY, i + 1, since, r.kinds[i + 1] * (each[i + 1] - each[0]), (R.pave[i + 1] - R.pave[i]) * held(since), R.runway[i + 1]));
  return out;
}
export function rank(r) {
  if (r.over === CLOSED) return 5;
  const n = r.R.worth.filter((w) => r.worth >= w).length;
  return r.over === SOLD ? Math.min(r.R.sold, n) : n;
}
export const rankName = (r) => (rank(r) < 5 ? r.R.ranks[rank(r)] : `Gone in ${1946 + floor((r.seasons - 1) / 4)}`);
export const badges = (r) => [["Debt free", r.debt === 0], ["Never short", r.short === 0], ["Full apron", r.end.places === PLACES], ["Paved", r.end.runway === 2]].filter(([, on]) => on).map(([n]) => n);
