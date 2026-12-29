// What a County Seat link holds. The county-seat repo's game/tools/report.py writes the same letters and says what each bit is.
import { and } from "../draw.js";
import ONE from "./edition-1.js";
const EDITIONS = { 1: ONE, 2: ONE };     // the same lands and rules. A link of edition 2 says who conceded, too
const LETTERS = "0123456789ABCDEFGHIJKLMNOPQRSTUV";
export const W = 10, H = 8, LOTS = W * H, WATER = 2, PRIZE = 3, HOUSE = 0, SHOP = 1, WORKS = 2, HALL = 3;
const SIZES = 1, KINDS = 2, TENS = 4, TURN = 8, REST = 16;

function reader(bits) {
  let at = 0;
  const n = (k) => { const t = bits.slice(at, at + k); if (t.length < k) throw new Error("short"); at += k; return parseInt(t, 2); };
  const ones = (most) => { let k = 0; while (k < most && n(1)) k++; return k; };
  return { n, ones, left: () => bits.slice(at) };
}
const delta = (b) => [() => 0, () => b.n(2) + 1, () => b.n(2) + 5, () => -b.n(3) - 1, () => b.n(3) + 9, () => { const v = b.n(8); return v > 127 ? v - 256 : v; }][b.ones(5)]();
const tally = (b) => [() => 0, () => 1, () => b.n(1) + 2, () => b.n(2) + 4, () => b.n(5) + 8][b.ones(4)]();

function board(b, land, kinds, sizes) {     // a lot is { town 0 nobody, 1 yellow, 2 blue, kind, size }. What was not sent is null
  const out = [], none = { town: 0 };
  for (let i = 0; i < LOTS; i++) {
    if (land[i] === WATER) { out.push(none); continue; }
    const left = i % W ? out[i - 1] : none, up = i >= W ? out[i - W] : none, like = left.town || up.town;
    const town = b.n(1) ? [0, 1, 2].filter((x) => x !== like)[b.n(1)] : like;
    if (!town) { out.push(none); continue; }
    let kind = null, size = null;
    if (kinds) {
      const near = left.town === town ? left.kind : up.town === town ? up.kind : HOUSE, k = b.ones(3);
      kind = k ? [0, 1, 2, 3].filter((x) => x !== near)[k - 1] : near;
    }
    if (sizes) size = b.n(1) ? b.n(2) : 3;
    out.push({ town, kind, size });
  }
  return out;
}
const beside = (i) => [[i >= W, i - W], [i % W < W - 1, i + 1], [i < LOTS - W, i + W], [i % W > 0, i - 1]].filter(([ok]) => ok).map(([, n]) => n);
// The lots with no chain of their own town's lots back to a hall that is built.
export function cutOff(lots) {
  const joined = new Set(), todo = [];
  lots.forEach((v, i) => { if (v.kind === HALL && v.size !== 0) { joined.add(i); todo.push(i); } });
  while (todo.length) { const i = todo.pop(); for (const n of beside(i)) if (!joined.has(n) && lots[n].town === lots[i].town) { joined.add(n); todo.push(n); } }
  return new Set(lots.flatMap((v, i) => (v.town && !joined.has(i) ? [i] : [])));
}

export function parse(code) {
  try {
    if (!/^E[0-9A-V]+$/.test(code)) return null;
    const v = [...code.slice(1)].map((c) => LETTERS.indexOf(c)), last = v.pop();
    if (v.reduce((c, x) => (5 * c + x) & 31, 0) !== last) return null;
    const b = reader(v.map((x) => x.toString(2).padStart(5, "0")).join("")), edition = b.n(3), E = EDITIONS[edition];
    if (!E) return null;
    const r = { code, edition, E, left: b.n(5) }, two = (k) => [b.n(k), b.n(k)], times = [];
    Object.assign(r, { number: b.n(8), two: !!b.n(1), level: b.n(2), boom: !!b.n(1), fog: !!b.n(1), gave: edition > 1 ? b.n(2) : 0, months: b.n(8), leads: b.n(6), turn: b.n(8), went: !!b.n(1), who: b.n(1), full: two(8), cut: two(7), marks: two(8) });
    if (!r.number || !r.months || r.gave > 2) return null;
    const [letters, ...homes] = E.lands[r.number - 1];
    r.land = [...letters].map(Number);
    r.homes = homes;
    r.crossroads = r.land.flatMap((k, i) => (k === PRIZE ? [i] : []));
    for (let m = 0; m < r.months; m += 5) times.push(m);
    times.push(r.months);
    const tens = times.filter((_, i) => i % 2 === 0 || i === times.length - 1), odd = two(1);
    if (!(r.left & REST)) {
      const half = [0, 0];
      const at = r.left & TENS ? tens : times;
      r.people = at.map((month, i) => ({ month, people: [0, 1].map((t) => (half[t] += i ? delta(b) : 0) * 2) }));
      r.people.at(-1).people = r.people.at(-1).people.map((p, t) => p + odd[t]);
      r.fights = tens.slice(1).map((to, i) => ({ from: tens[i], to, took: [tally(b), tally(b)] }));
      r.changes = [];
      const roads = [0, 0, 0];
      times.slice(1).forEach((month) => {
        while (b.n(1)) {
          const j = b.n(2);
          if (j === 3) { r.changes.push({ month, hall: b.n(1) + 1, more: !!b.n(1) }); continue; }
          const town = [0, 1, 2].filter((x) => x !== roads[j])[b.n(1)];
          r.changes.push({ month, road: j, was: roads[j], town });
          roads[j] = town;
        }
      });
    }
    r.last = board(b, r.land, true, !(r.left & SIZES));
    if (!(r.left & TURN)) {
      const n = Math.min(times.length - 1, Math.floor((r.turn + 4) / 5)), was = Math.max(0, n - 2);
      const lots = board(b, r.land, !(r.left & KINDS), false), mine = lots.flatMap((x, i) => (x.town ? [i] : [])), took = [];
      for (let k = b.n(4), j = -1; k > 0; k--) { let gap = 0, g; do { g = b.n(3); gap += g; } while (g === 7); j += gap + 1; if (j >= mine.length) return null; took.push(mine[j]); }
      if (n === times.length - 1) lots.forEach((x, i) => Object.assign(x, r.last[i]));     // the turn's board is the last one, which is sent in full
      r.then = { month: times[n], from: times[was], lots, took };
    }
    if (!/^0{0,4}$/.test(b.left())) return null;
    r.ends = r.people ? r.people.at(-1).people : [0, 1].map((t) => count(r, r.last, t));
    r.halls = [1, 2].map((t) => r.last.filter((x) => x.town === t && x.kind === HALL).length);
    const gone = r.halls.map((h) => !h);
    r.byHall = !r.gave && (gone[0] || gone[1]);
    r.winner = r.gave ? 2 - r.gave : gone[0] !== gone[1] ? (gone[0] ? 1 : 0) : r.ends[0] > r.ends[1] ? 0 : r.ends[1] > r.ends[0] ? 1 : 2;
    return r;
  } catch { return null; }
}
const built = (v, t) => v.town === t + 1 && v.size !== 0;
// People, as the game counts them: a house its size, a crossroads with anything on it 4.
const count = (r, lots, t) => lots.reduce((n, v, i) => n + (built(v, t) ? (v.kind === HOUSE ? v.size ?? 3 : 0) + (r.land[i] === PRIZE ? 4 : 0) : 0), 0);
export const key = (r) => r.code;
// Whose each crossroads was in a month: 0 nobody, 1 yellow, 2 blue.
export const holders = (r, month) => r.crossroads.map((_, j) => r.changes.reduce((t, c) => (c.road === j && c.month <= month ? c.town : t), 0));

// A town as the game ended, in the numbers the cartridge's report card goes by.
export function town(r, t) {
  const off = cutOff(r.last), has = (k, joined) => r.last.filter((v, i) => built(v, t) && v.kind === k && !(joined && off.has(i))).length;
  const shops = has(SHOP), houses = has(HOUSE), pay = Math.min(4, has(SHOP, true), Math.floor(houses / 3));
  return { people: r.ends[t], lots: r.last.filter((v) => v.town === t + 1).length, houses, shops, works: has(WORKS), pay, off: r.last.filter((v, i) => v.town === t + 1 && off.has(i)).length,
    roads: r.crossroads.filter((i) => built(r.last[i], t)).length, took: r.fights ? r.fights.reduce((n, f) => n + f.took[t], 0) : null, halls: r.halls[t], full: r.full[t], cut: r.cut[t], marks: r.marks[t] };
}

// What a long game had to leave out to fit in one code, or "" if all of it is here. link.js has the numbers.
const LEFT = [[1, "the sizes of the buildings"], [2, "what stood on each lot at the turn"], [4, "every other count of the people"], [8, "the board at the turn"], [16, "the story month by month"]];
export function leftOut(r) {
  const out = LEFT.filter(([bit]) => r.left & bit && !(bit === 2 && (r.left & 8 || (r.then && r.then.month === r.months))) && !(bit === 4 && r.left & 16)).map(([, words]) => words);
  return out.length ? `This game was too long for all of it to fit in one code. Left out: ${and(out)}.` : "";
}
