// What a Phosphor Deep link holds, and the game's own way of making a floor from its seed.
// The phosphor-deep repo's tools/report.py writes the same letters and says what each byte is. The floors are tools/gen.py's, draw for draw, and the password is tools/password.py's.
import ONE from "./edition-1.js";
const EDITIONS = { 1: ONE };
const SAFE = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_";
const CHECK = 0xA5, SIDES = [[-1, -1], [0, -1], [1, -1], [-1, 0], [1, 0], [-1, 1], [0, 1], [1, 1]];
export const W = 24, H = 11, DEEP = 6;
export const [ROCK, FLOOR, CORR, HWALL, VWALL, DOOR, STAIRS, UP, GOLD, POTION, SWORD, ARMOUR, PRIZE] = Array(13).keys();
const NONE = 7;

// ---------------------------------------------------------------- a floor from its seed
function dice(seed) {
  let lo = seed & 255, hi = seed >> 8;
  return (n) => {
    let c = hi & 1, a = lo >> 1 | c << 7;
    c = lo & 1; a ^= hi; hi = a;
    a = a >> 1 | c << 7; a ^= lo; lo = a;
    a ^= hi; hi = a;
    return a * n >> 8;
  };
}
export function floor(E, seed, depth, dungeon) {
  const d = E.dungeons[dungeon], row = Math.min(E.rowMax, depth + d.add), r = dice(seed), tiles = [], room = [], rooms = [];
  for (let y = 0; y < H; y++) { tiles.push(Array(W).fill(ROCK)); room.push(Array(W).fill(NONE)); }
  const put = (x, y, t, n = NONE) => { tiles[y][x] = t; room[y][x] = n; };
  const spot = (n) => { const [x0, y0, x1, y1] = rooms[n], x = x0 + 1 + r(x1 - x0 - 1); return [x, y0 + 1 + r(y1 - y0 - 1)]; };
  for (let c = 0; c < 6; c++) {
    const w = 4 + r(4), h = 3 + r(3), x0 = 8 * (c % 3) + r(8 - w), y0 = 6 * Math.floor(c / 3) + r(6 - h);
    rooms.push([x0, y0, x0 + w - 1, y0 + h - 1]);
  }
  const down = 1 + r(7), startRoom = r(6), stairsRoom = r(3) + (startRoom >= 3 ? 0 : 3);
  rooms.forEach(([x0, y0, x1, y1], n) => { for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) put(x, y, y === y0 || y === y1 ? HWALL : x === x0 || x === x1 ? VWALL : FLOOR, n); });
  const walk = (x, y, tx, ty) => {
    for (;;) { put(x, y, CORR); if (x === tx) break; x += x < tx ? 1 : -1; }
    while (y !== ty) { y += y < ty ? 1 : -1; put(x, y, CORR); }
  };
  for (const a of [0, 1, 3, 4]) {
    const [, ay0, ax1, ay1] = rooms[a], [bx0, by0, , by1] = rooms[a + 1], ya = ay0 + 1 + r(ay1 - ay0 - 1), yb = by0 + 1 + r(by1 - by0 - 1), xm = ax1 + 1 + r(bx0 - ax1 - 1);
    put(ax1, ya, DOOR, a); put(bx0, yb, DOOR, a + 1);
    walk(ax1 + 1, ya, xm, yb); walk(xm, yb, bx0 - 1, yb);
  }
  for (let c = 0; c < 3; c++) if (down >> c & 1) {
    const [tx0, , tx1, ty1] = rooms[c], [ux0, uy0, ux1] = rooms[c + 3], xt = tx0 + 1 + r(tx1 - tx0 - 1), xu = ux0 + 1 + r(ux1 - ux0 - 1), ym = ty1 + 1 + r(uy0 - ty1 - 1);
    put(xt, ty1, DOOR, c); put(xu, uy0, DOOR, c + 3);
    walk(xt, ty1 + 1, xt, ym); walk(xt, ym, xu, uy0 - 1);
  }
  const stairs = spot(stairsRoom);
  put(...stairs, depth === d.floors ? PRIZE : STAIRS, stairsRoom);
  const start = spot(startRoom);
  for (const [t, n] of E.things) {
    const k = r(n);
    if (k < 6) { const [x, y] = spot(k); if (k !== startRoom && tiles[y][x] === FLOOR) put(x, y, t, k); }
  }
  const monsters = [];
  for (let n = 0; n < 6; n++) {
    if (n === startRoom) continue;
    if (depth === d.guardFloor && n === stairsRoom) { monsters.push({ x: stairs[0], y: stairs[1], kind: d.guard, room: n }); continue; }
    if (r(8) >= E.chance[row]) continue;
    const kind = E.first[row] + r(E.many[row]), [x, y] = spot(n);
    monsters.push({ x, y, kind, room: n });
  }
  put(...start, UP, startRoom);
  return { depth, dungeon, tiles, room, rooms, start, stairs, monsters };
}
const tilesOf = (f, t) => f.tiles.flatMap((row, y) => row.flatMap((v, x) => (v === t ? [[x, y]] : [])));

// How many steps from one tile to another by the game's rules: never on the slant through a doorway.
export function steps(f, from, to) {
  const far = new Map([[from.join(), 0]]), todo = [from];
  for (const [x, y] of todo) {
    if (x === to[0] && y === to[1]) return far.get(`${x},${y}`);
    for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
      const a = x + dx, b = y + dy, t = f.tiles[b]?.[a], k = `${a},${b}`;
      if (!t || t === HWALL || t === VWALL || far.has(k) || (dx && dy && (t === DOOR || f.tiles[y][x] === DOOR))) continue;
      far.set(k, far.get(`${x},${y}`) + 1); todo.push([a, b]);
    }
  }
  return null;
}

// ---------------------------------------------------------------- the password of a hero
const LETTERS = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789", KEY = [0x5A, 0xC3, 0x96, 0x3D, 0xE7];
function password(world, hp, gear, hi, lo) {      // the last four as the console has them: BCD
  const b = [hp, gear, hi, (lo & 0xF0) | (world & 15), (world >> 4 & 3) << 6];
  b[4] |= ((b[0] + b[1] + b[2] + b[3] + b[4]) & 63) ^ 0x2B;
  const c = b.map((v, i) => v ^ KEY[i]);
  for (let i = 3; i >= 0; i--) c[i] ^= (c[i + 1] << 4 | c[i + 1] >> 4) & 255;
  return c.map((v) => v.toString(2).padStart(8, "0")).join("").match(/.{5}/g).map((v) => LETTERS[parseInt(v, 2)]).join("").replace(/(.{4})/, "$1 ");
}

// ---------------------------------------------------------------- the report
// In the Deep a floor's link has only every other tile of its corridors. One between was seen if a tile beside it was, since the hero sees one step each way.
function between(f, lit, sent, seen) {
  const were = new Set(sent.map(String)), are = new Set(seen.map(String));
  return tilesOf(f, CORR).filter(([x, y]) => {
    if (were.has(`${x},${y}`)) return are.has(`${x},${y}`);
    const by = [[x, y - 1], [x - 1, y], [x + 1, y], [x, y + 1]], path = by.filter((p) => were.has(String(p)));
    return path.length ? path.some((p) => are.has(String(p))) : by.every(([a, b]) => f.tiles[b]?.[a] !== DOOR || lit.includes(f.room[b][a]));
  });
}
const num = (b) => (b >> 4 > 9 || (b & 15) > 9 ? NaN : (b >> 4) * 10 + (b & 15));
export function parse(link) {               // the report, or null if it is not a whole one
  if (!/^C[\w-]{42,127}$/.test(link)) return null;
  const bits = [...link.slice(1)].map((c) => SAFE.indexOf(c).toString(2).padStart(6, "0")).join(""), b = bits.match(/.{8}/g).map((v) => parseInt(v, 2)), E = EDITIONS[b[0]];
  if (!E || (CHECK + b.slice(0, -1).reduce((a, v) => a + v, 0) & 255) !== b.at(-1) || /1/.test(bits.slice(b.length * 8)) || b[1] & 1 || b[2] & 3) return null;
  const state = b[1] >> 6, dead = state === 1, world = b[2] >> 2, dungeon = b[3] >> 4, depth = b[3] & 15, d = E.dungeons[dungeon], many = b[29] >> 4, deepest = b[29] & 15;
  if (!d || state > 2 || !depth || (deepest ? depth > deepest : state || many || !(b[1] & 8)) || deepest > d.floors || (state === 2 && dungeon !== DEEP) || (state === 0 && dungeon === DEEP) || many > 6) return null;
  const hpmax = num(b[4]), gold = num(b[6]) * 100 + num(b[7]), low = num(b[24]), done = [];
  let at = 30;
  for (let i = 0; i < many; i++, at += 3) done.push({ dungeon: b[at] >> 5, turns: (b[at] & 31) << 8 | b[at + 1], low: num(b[at + 2]) });
  if (!(hpmax >= 12) || !(gold >= 0) || !(low >= 0) || done.some((v) => v.dungeon >= DEEP || !(world >> v.dungeon & 1) || !(v.low >= 0))) return null;
  const r = { code: link, edition: b[0], E, state: ["map", "dead", "won"][state], dead, won: state === 2, hard: !!(b[1] & 32), slow: !!(b[1] & 16), began: !!(b[1] & 8), got: !!(b[1] & 4), guard: !!(b[1] & 2),
    world, shards: [...world.toString(2)].filter((v) => v === "1").length, dungeon, depth, deepest, hpmax, atk: b[5] >> 4, dfn: b[5] & 15, gold, low, turns: b[22] << 8 | b[23],
    kills: b.slice(11, 21), potions: b[21], done, password: null, hero: null };
  if (b[25]) { r.password = password(world, ...b.slice(25, 29)); r.hero = { hpmax: num(b[25]), atk: b[26] >> 4, dfn: b[26] & 15, gold: num(b[27]) * 100 + num(b[28]) }; }
  const seeds = at;
  if (dungeon === DEEP) at += 2 * deepest;
  r.floors = Array.from({ length: deepest }, (_, i) => floor(E, dungeon === DEEP ? b[seeds + 2 * i] << 8 | b[seeds + 2 * i + 1] : E.seeds[dungeon * E.most + i], i + 1, dungeon));
  const f = r.floors[depth - 1];
  let flags = b.slice(at, -1).map((v) => v.toString(2).padStart(8, "0")).join("");
  const sent = r.floors.map((g) => tilesOf(g, CORR).filter(([x, y]) => dungeon !== DEEP || g.depth === depth || !((x + y) & 1))), need = sent.reduce((n, v) => n + 6 + v.length, 0);
  if (flags.length !== Math.ceil(need / 8) * 8 || /1/.test(flags.slice(need))) return null;
  r.walked = r.floors.map((g, i) => {       // each floor as the hero had seen it: the rooms, and the tiles of the corridors
    const lit = [0, 1, 2, 3, 4, 5].filter((n) => flags[n] === "1"), seen = sent[i].filter((_, n) => flags[6 + n] === "1");
    flags = flags.slice(6 + sent[i].length);
    return { lit, seen: between(g, lit, sent[i], seen) };
  });
  if (dead) {
    r.at = [b[8] >> 3, b[9] >> 4];
    r.killer = b[10] >> 3;
    if (!E.monsters[r.killer] || !(f.tiles[r.at[1]]?.[r.at[0]] > ROCK)) return null;
    r.killerAt = r.at.map((v, i) => v + SIDES[b[8] & 7][i]);
    r.left = { gold: b[9] >> 2 & 3, potion: b[9] >> 1 & 1, sword: b[9] & 1, armour: b[10] >> 2 & 1 };
    Object.assign(r, r.walked[depth - 1]);
  }
  r.all = done.reduce((n, v) => n + v.turns, 0) + (r.state === "map" ? 0 : r.turns);
  return r;
}
// The same hero at the same moment, however often the code is scanned.
export const key = (r) => r.code;
