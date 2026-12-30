// What a Roadside link holds. The keepers repo's games/04-roadside/tools/report.py writes the same letters and says what each bit is.
// The rules' numbers are here too, so what the town was worth, and what each building made, is worked out and not sent.
import ONE from "./edition-1.js";
const EDITIONS = { 1: ONE };
const LETTERS = "0123456789ABCDEFGHIJKLMNOPQRSTUV";
export const CLOSED = 0, OPEN = 1, SOLD = 2, LOTS = 12, COLS = 6, KINDS = 6;
export const [GAS, DINER, MOTEL, GARAGE, CURIOS, DRIVE_IN] = [0, 1, 2, 3, 4, 5];
export const [NAME, OUT, COST, PAYS, HOLDS, GOODS, WAGE, UPKEEP] = [0, 1, 2, 3, 4, 5, 6, 7];
const stepped = (v, unit, step, half) => (v < half ? v * unit : half * unit + (v - half) * step);
const add = (list, get = (v) => v) => list.reduce((t, v, i) => t + get(v, i), 0), floor = Math.floor, list = (k, f) => Array.from({ length: k }, (_, i) => f(i));

export function parse(code) {               // the report, or null if it is not a whole one
  try {
    if (!/^R[0-9A-V]+$/.test(code)) return null;
    const v = [...code.slice(1)].map((c) => LETTERS.indexOf(c)), last = v.pop();
    if (v.reduce((c, x) => (5 * c + x) & 31, 0) !== last) return null;
    const bits = v.map((x) => x.toString(2).padStart(5, "0")).join("");
    let at = 0;
    const n = (k) => { if (at + k > bits.length) throw new Error("short"); at += k; return parseInt(bits.slice(at - k, at), 2); }, cars = () => stepped(n(5), 1, 16, 16);
    const edition = n(3), R = EDITIONS[edition];
    if (!R) return null;
    const r = { code, edition, R, level: n(2), over: n(2), seasons: n(6), left: n(2), cash: n(14) * 10, debt: n(12) * 10, name: n(7), short: 0, first: 0 };
    if (r.level > 2 || r.over > SOLD || r.seasons < 1 || r.seasons > 40 || r.name > 99) return null;
    if (n(1)) { r.short = n(6); r.first = n(6); }
    r.boards = list(n(2), () => n(6));
    const e = n(5);
    Object.assign(r, { exit: e ? e + 19 : null, total: n(16) * 10, restock: n(15) * 10, rounds: n(7) * 16, full: n(1) ? n(16) * 10 : 0, soldOut: list(KINDS, cars), busy: n(7) * 40, noneHere: n(7) * 40 });
    const parted = n(1), least = r.left === 3, whole = r.seasons - (r.over === SOLD ? 1 : 0);       // whole: the seasons that were paid for
    r.whole = whole; r.buildings = [];
    for (let lot = 0; lot < LOTS; lot++) {
      while (n(1)) {
        const b = { lot, kind: n(3), built: n(6), gone: null, worked: false, since: null, paid: 0, own: null };
        if (parted && n(1)) b.gone = n(6);
        b.served = least ? n(8) * 8 : n(9) * 4; b.second = least ? n(5) * 16 : n(6) * 8; b.gaveUp = least || n(1) ? cars() : 0;
        if (b.kind >= KINDS || b.built >= r.seasons) return null;
        r.buildings.push(b);
        if (least) { b.paid = n(6); b.worked = b.paid > 0; break; }
        if (n(1)) {
          b.worked = true; b.since = n(1) ? b.built : n(6);
          b.every = !!n(1);
          b.paid = b.every ? Math.max(0, (b.gone === null ? whole : b.gone + 1) - b.since) : n(6);
          b.own = n(1) ? n(5) / 32 : 0;
        } else b.own = 1;
        if (!parted) break;
      }
    }
    r.untold = least && parted ? { number: n(6), cost: n(15) * 10, ran: n(14) * 10 } : { number: 0, cost: 0, ran: 0 };
    if (r.left < 2) r.took = list(r.seasons, () => stepped(n(6), 200, 800, 32));
    else r.tookYears = list(Math.ceil(r.seasons / 4), () => n(7) * 800);
    const step = r.left ? 8 : 4;
    r.books = list(Math.ceil(r.seasons / step) - 1, (i) => ({ season: (i + 1) * step - 1, cash: stepped(n(6), 200, 3000, 32), debt: n(1) ? n(5) * 400 : 0, name: n(1) ? 99 : n(4) * 7 }));
    if (bits.length - at > 4 || /1/.test(bits.slice(at))) return null;
    return Object.assign(r, sums(r));
  } catch { return null; }
}
export const key = (r) => r.code;

// What the page works out for itself, from the rules.
function sums(r) {
  const { R } = r, L = R.levels[r.level], last = r.seasons - 1, there = (b, s) => b.built <= s && (b.gone === null || b.gone > s);     // standing as the season ended
  const books = [{ season: -1, debt: R.debt }, ...r.books, { season: last, debt: r.debt }];
  const debtAt = (s) => { const i = books.findIndex((b) => b.season >= s), b = books[i], a = books[i - 1] || b; return b.season === a.season ? b.debt : a.debt + (b.debt - a.debt) * (s - a.season) / (b.season - a.season); };
  const by = list(r.seasons, (season) => {
    const year = floor(season / 4), s = { season, year, took: r.took ? r.took[season] : null, part: r.over === SOLD && season === last, standing: r.buildings.filter((b) => there(b, season)).length };
    if (!r.took) {                           // only the year's is known: shared out as the road was, and the page says so
      const mine = list(4, (i) => i + 4 * year).filter((v) => v < r.seasons), all = add(mine, (v) => R.season[v % 4]);
      s.took = r.tookYears[year] * R.season[season % 4] / all; s.near = true;
    }
    if (s.part) return s;
    s.rates = L.rates[year];
    if (r.left === 3) return s;              // when each hand worked is not known then, so no season's bills are
    s.upkeep = add(r.buildings, (b) => (there(b, season) ? R.kinds[b.kind][UPKEEP] : 0)) + R.sign[1] * r.boards.filter((v) => v <= season).length;
    s.wages = add(r.buildings, (b) => (handAt(b, season) ? R.kinds[b.kind][WAGE] : 0)); s.interest = floor(debtAt(season - .5) / 320) * 10;
    s.costs = s.rates + s.upkeep + s.wages + s.interest;
    return s;
  });
  const whole = by.filter((s) => !s.part), k = (b, i) => R.kinds[b.kind][i], half = (b) => k(b, COST) / 2;
  for (const b of r.buildings) {             // what each building brought in and cost. What was sold is near, by a car or two
    b.stood = Math.max(0, (b.gone === null ? r.whole : b.gone) - b.built);
    b.took = b.served * k(b, PAYS); b.goods = b.served * k(b, GOODS); b.wages = b.paid * k(b, WAGE); b.upkeep = b.stood * k(b, UPKEEP); b.price = k(b, COST) - half(b);
    if (b.lot === R.start && b.kind === GAS && b.built === 0 && b === r.buildings.find((v) => v.lot === R.start)) { b.given = true; b.price = 0; }       // the one he began with
    b.made = b.took - b.goods - b.wages - b.upkeep - b.price;
    b.byHand = b.own === null ? null : b.served * (1 - b.own); b.handLeft = b.byHand === null ? null : b.byHand * (k(b, PAYS) - k(b, GOODS)) - b.wages;
  }
  const bought = r.buildings.filter((b) => !b.given), rates = add(whole, (s) => s.rates), wages = add(r.buildings, (b) => b.wages), upkeep = add(r.buildings, (b) => b.upkeep), boards = r.boards.length * R.sign[0], boardsUpkeep = R.sign[1] * add(r.boards, (v) => r.whole - Math.min(v, r.whole));
  const built = add(bought, (b) => k(b, COST)), back = add(r.buildings, (b) => (b.gone === null ? 0 : half(b))), exit = r.exit === null ? 0 : R.exit[1];
  const interest = L.cash - R.debt + r.total + back + (r.untold.number && !r.buildings.some((b) => b.given) ? R.kinds[GAS][COST] : 0) - rates - wages - upkeep - boards - boardsUpkeep - r.untold.cost - r.untold.ran - r.restock - built - exit - r.full - (r.cash - r.debt);     // what is left when all the rest is known
  const stands = r.buildings.filter((b) => b.gone === null), worth = Math.min(R.till, r.cash - r.debt + add(stands, half) + boards / 2 + exit / 2);
  const second = add(r.buildings, (b) => b.second), served = add(r.buildings, (b) => b.served), gaveUp = add(r.buildings, (b) => b.gaveUp), out = add(r.soldOut);
  return { by, stands, rates, wages, upkeep, boardsCost: boards, boardsUpkeep, built, back, exitCost: exit, interest, worth, second, served, gaveUp, out, secondTook: add(r.buildings, (b) => b.second * k(b, PAYS)) };
}
// Was a hand paid here for this season? If he was not paid for every one, the seasons are taken to have run on from the first.
export const handAt = (b, season) => b.paid > 0 && b.since !== null && season >= b.since && season < b.since + b.paid;
export function rank(r) {
  if (r.over === CLOSED) return 5;
  const n = r.R.worth.filter((w) => r.worth >= w).length;
  return r.over === SOLD ? Math.min(r.R.ranks.length - 2, n) : n;
}
export const rankName = (r) => (rank(r) < 5 ? r.R.ranks[rank(r)] : "Bank took it");
export const badges = (r) => [["Debt free", r.debt === 0], ["Never short", r.short === 0], ["Full street", new Set(r.stands.map((b) => b.lot)).size === LOTS], ["Every kind", new Set(r.stands.map((b) => b.kind)).size === KINDS]].filter(([, on]) => on).map(([n]) => n);
