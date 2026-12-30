// What an Island link holds. The keepers repo's games/05-island/tools/report.py writes the same letters and says what each bit is.
// The rules' numbers are here too, so what the island was worth, the bills and the interest are worked out and not sent.
import ONE from "./edition-1.js";
import TWO from "./edition-2.js";
const EDITIONS = { 1: ONE, 2: TWO };
const LETTERS = "0123456789ABCDEFGHIJKLMNOPQRSTUV";
export const RECALLED = 0, SERVED = 1, RESIGNED = 2, HOME = 3, ROWS = 5, COLS = 6, SQUARES = 30, KINDS = 6, WEEKS = 13;
export const [FARM, BOAT, HOUSES, WORKSHOP, WALL, CLINIC] = [0, 1, 2, 3, 4, 5];
export const [NAME, YEAR, COST, ASHORE, MAKES, MUCH, WAGE, UPKEEP] = [0, 1, 2, 3, 4, 5, 6, 7];
export const isShore = (sq) => sq % COLS === 0 || sq % COLS === COLS - 1, isMaker = (kind) => kind === FARM || kind === BOAT || kind === WORKSHOP;
const stepped = (v, unit, step, half) => (v < half ? v * unit : half * unit + (v - half) * step);
const add = (l, get = (v) => v) => l.reduce((t, v, i) => t + get(v, i), 0), floor = Math.floor, list = (k, f) => Array.from({ length: Math.max(0, k) }, (_, i) => f(i));

export function parse(code) {               // the report, or null if it is not a whole one
  try {
    if (!/^I[0-9A-V]+$/.test(code)) return null;
    const v = [...code.slice(1)].map((c) => LETTERS.indexOf(c)), last = v.pop();
    if (v.reduce((c, x) => (5 * c + x) & 31, 0) !== last) return null;
    const bits = v.map((x) => x.toString(2).padStart(5, "0")).join("");
    let at = 0;
    const n = (k) => { if (at + k > bits.length) throw new Error("short"); at += k; return parseInt(bits.slice(at - k, at), 2); }, told = (k, unit = 1) => (n(1) ? n(k) * unit : 0);
    const edition = n(3), R = EDITIONS[edition];
    if (!R) return null;
    const r = { code, edition, R, level: n(2), over: n(2), seasons: n(6), left: n(3), cash: n(14) * 10, debt: n(12) * 10, people: n(7), food: n(9), mood: n(7), short: 0, shortFirst: 0, hungry: 0, hungryFirst: 0 };
    if (r.level > 2 || r.seasons < 1 || r.seasons > 40 || r.left > 5) return null;
    if (n(1)) { r.short = n(6); r.shortFirst = n(6); }
    if (n(1)) { r.hungry = n(9); r.hungryFirst = n(6); }
    Object.assign(r, { crowded: n(6) * 8, idle: told(6, 8), lay: n(7) * 8, wasted: told(9, 20), full: told(16, 10), mending: n(12) * 10, storms: n(7), stopped: n(6), wrecks: n(7), spoiled: n(11), byHand: list(3, () => n(11)), bySelf: list(3, () => n(11)) });
    r.part = r.over > SERVED; r.whole = r.seasons - (r.part ? 1 : 0);       // whole: the seasons that were paid for
    const parted = n(1), wreck = n(1), { left } = r;
    r.buildings = [];
    for (let sq = 0; sq < SQUARES; sq++) {
      while (n(1)) {
        const b = { sq, kind: isShore(sq) ? [BOAT, WALL][n(1)] : [FARM, HOUSES, WORKSHOP, CLINIC][n(2)], built: n(6), gone: null, ruin: false, wreck: false, since: null, paid: left === 5 ? null : 0, spoiled: null, broke: null };
        if (parted && left < 5 && n(1)) { b.gone = n(6); b.ruin = !!n(1); }
        if (wreck && b.gone === null) b.wreck = !!n(1);
        if (b.built >= r.seasons) return null;
        if (isMaker(b.kind)) {
          if (left === 4) b.paid = told(7);
          else if (left < 4 && n(1)) {
            b.since = n(1) ? b.built : n(6); b.every = !!n(1);
            b.paid = b.every ? 1 + Math.max(0, (b.gone === null ? r.whole : b.gone) - b.since) : n(7);
          }
          if (left < 2) { const s = n(1) ? n(4) + 1 : 0; b.spoiled = s < 9 ? s : 8 * (s - 8) + 4; }
        }
        if (left < 3) { b.broke = 0; while (b.broke < 3 && n(1)) b.broke++; if (b.broke === 3) b.broke += n(2); }
        r.buildings.push(b);
        if (!parted || left > 3) break;
      }
    }
    r.untold = left > 3 && parted ? { number: n(7), cost: n(15) * 10, ran: n(14) * 10 } : { number: 0, cost: 0, ran: 0 };
    if (left === 5) r.wages = n(14) * 10;
    if (left > 1) r.taxes = n(15) * 10;
    r.rates = [R.rate];
    for (let k = 1; k < r.seasons; k++) r.rates.push(left === 5 || n(1) ? n(2) : r.rates[k - 1]);
    const after = (step, get) => { const out = []; for (let k = step; k < r.seasons; k += step) out.push({ season: k - 1, v: get(k) }); return out; };     // season: the one that had just ended
    let was = R.people;
    r.peoples = after(left > 1 ? 4 : 1, () => { if (left > 1) return n(7); const v = n(3); was += v < 7 ? v - 1 : n(5) - 16; return was; });
    was = R.mood;
    const calm = [1, 1, 2, 2, 2, 4][left];
    r.moods = after(calm, (k) => { if (!n(1)) { for (let i = k - calm; i < k; i++) was = Math.max(0, Math.min(99, was + WEEKS * (R.taxMood[r.rates[i]] + 1))); } else if (n(1)) was = n(4) * 7; return was; });
    r.foods = after([1, 2, 2, 2, 2, 4][left], () => n(4) * 27);
    r.books = after(left ? 8 : 4, () => 0).map((b) => ({ season: b.season, cash: stepped(n(6), 200, 3000, 32), debt: told(5, 400) }));
    if (bits.length - at > 4 || /1/.test(bits.slice(at))) return null;
    return Object.assign(r, sums(r));
  } catch { return null; }
}
export const key = (r) => r.code;

// Was a hand paid here for this season? If he was not kept on from the first, the seasons are taken to have run on from it.
export const handAt = (b, season) => b.paid > 0 && b.since !== null && season >= b.since && season < b.since + Math.max(1, b.paid - (b.every ? 1 : 0)) && (b.gone === null || season <= b.gone);
export const standing = (r, season) => r.buildings.filter((b) => b.built <= season && (b.gone === null || b.gone > season));
export const roomAt = (r, season) => Math.min(r.R.room[2], r.R.room[0] + r.R.room[1] * standing(r, season).filter((b) => b.kind === HOUSES).length);
// A value known at the end of some seasons, for the end of any season
function along(points, start, end, last) {
  const all = [{ season: -1, v: start }, ...points, { season: last, v: end }];
  return (s) => { const i = all.findIndex((p) => p.season >= s), b = all[i], a = all[Math.max(0, i - 1)]; return b.season === s || a === b ? b.v : a.v + (b.v - a.v) * (s - a.season) / (b.season - a.season); };
}

// What the page works out for itself, from the rules.
function sums(r) {
  const { R } = r, L = R.levels[r.level], last = r.seasons - 1, k = (b, i) => R.kinds[b.kind][i], half = (b) => k(b, COST) / 2;
  const people = along(r.peoples, R.people, r.people, last), debt = along(r.books.map((b) => ({ season: b.season, v: b.debt })), R.debt, r.debt, last);
  const by = list(r.seasons, (season) => {
    const year = floor(season / 4), up = standing(r, season), s = { season, year, rate: r.rates[season], people: Math.round(people(season)), part: r.part && season === last, standing: up.length, room: roomAt(r, season) };
    if (s.part) return s;
    s.taxes = s.people * R.tax[s.rate]; s.due = L.due[year];
    if (r.left > 3 && (r.untold.number || r.left === 5)) return s;     // when each hand worked is not known then, so no season's bills are
    s.upkeep = add(up, (b) => k(b, UPKEEP)); s.wages = add(up, (b) => (handAt(b, season) ? k(b, WAGE) : 0)); s.interest = floor(debt(season - .5) / 320) * 10;
    s.costs = s.due + s.upkeep + s.wages + s.interest;
    return s;
  });
  for (const [sq, kind] of R.given) { const b = r.buildings.find((v) => v.sq === sq); if (b && b.kind === kind && b.built === 0) b.given = true; }     // what the settlers landed with
  for (const b of r.buildings) {
    b.stood = Math.max(0, (b.gone === null ? r.whole : b.gone) - b.built); b.wages = (b.paid || 0) * k(b, WAGE); b.upkeep = b.stood * k(b, UPKEEP);
    b.price = b.given ? 0 : k(b, COST); b.back = b.gone === null || b.ruin ? 0 : half(b); b.mended = b.broke === null ? null : b.broke - (b.wreck || b.ruin ? 1 : 0);
  }
  const whole = by.filter((s) => !s.part), lost = add(R.given, ([sq, kind]) => (r.buildings.some((b) => b.given && b.sq === sq) ? 0 : R.kinds[kind][COST]));        // a building they landed with, and not told of
  const taxes = r.taxes ?? add(whole, (s) => s.taxes), wages = r.wages ?? add(r.buildings, (b) => b.wages), due = add(whole, (s) => s.due), upkeep = add(r.buildings, (b) => b.upkeep), built = add(r.buildings, (b) => b.price), back = add(r.buildings, (b) => b.back);
  const made = list(3, (i) => (r.byHand[i] + r.bySelf[i]) * R.kinds[[FARM, BOAT, WORKSHOP][i]][MUCH]), shops = made[2];
  const interest = L.cash - R.debt + taxes + shops + back + lost - built - r.untold.cost - r.untold.ran - wages - upkeep - due - r.mending - r.full - (r.cash - r.debt);       // what is left when all the rest is known
  const stands = r.buildings.filter((b) => b.gone === null), worth = Math.min(R.till, r.cash - r.debt + add(stands, (b) => (b.wreck ? 0 : half(b)))), eaten = Math.max(0, R.food + made[0] + made[1] - r.wasted - r.food);
  return { by, stands, taxes, wages, due, upkeep, built, back, shops, made, interest, worth, eaten };
}
export function rank(r) {
  if (r.over === RECALLED) return 5;
  if (r.over === HOME) return 6;
  if (r.debt > r.cash) return 0;
  const n = r.R.rankPeople.filter((p, i) => r.people >= p && r.worth >= r.R.rankWorth[i]).length;
  return r.over === RESIGNED ? Math.min(3, n) : n;
}
export const rankName = (r) => r.R.ranks[rank(r)] ?? ["Recalled", "Sent home"][rank(r) - 5];
export const badges = (r) => [["Debt free", r.debt === 0], ["Never hungry", r.hungry === 0], ["Content", r.mood >= r.R.content], ["Every kind", new Set(r.stands.filter((b) => !b.wreck).map((b) => b.kind)).size === KINDS]].filter(([, on]) => on).map(([n]) => n);
