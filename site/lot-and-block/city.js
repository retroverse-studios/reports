// The town itself, from the codes after the report's. lot-and-block/grow-test/tools/city.py packs it, and says how.
import land, { W, H, BW, BH, WATER } from "./land.js";
import { bytes } from "./link.js";

export const ROAD = 3, HOUSE = 4, SHOP = 5, WORKS = 6, POWER = 7, PARK = 8, SAFETY = 9, LEVEE = 10, SCHOOL = 11, HEALTH = 12;
const SERVICES = [PARK, SAFETY, SCHOOL, HEALTH];
// The chance of a yes to each question at the start, in 256ths. The cartridge has the same numbers.
export const START = [8, 157, 100, 103, 96, 88, 234, 248, 248, 248, 248, 248, 185, 248, 153, 187, 155, 237, 186, 248, 159, 160, 135, 248, 181, 248, 152, 143, 135, 248, 87, 248, 45, 133, 151, 186, 17, 188, 73, 155,
  8, 88, 218, 227, 181, 193, 88, 94, 123, 160, 118, 101, 201, 211, 210, 240, 159, 201, 201, 202, 201, 105, 64, 127, 132, 131, 171, 48];

export function unpack(data, w) {          // the packed bytes laid over the bare land w. Gives the check
  const chance = [...START];
  let at = 8, range = 255, value = data[0] || 0, check = 0;
  const ask = (q) => {
    const split = 1 + ((range - 1) * chance[q] >> 8), yes = value < split;
    if (yes) range = split; else { value -= split; range -= split; }
    chance[q] += yes ? 256 - chance[q] >> 3 : -(chance[q] >> 3);
    while (range < 128) { range <<= 1; value = value << 1 | (data[at >> 3] || 0) >> 7 - (at & 7) & 1; at++; }
    return yes ? 1 : 0;
  };
  const side = (x, y) => { const k = x < 0 || y < 0 ? 0 : w[y * W + x] & 15; return k <= WATER ? 0 : k === ROAD ? 1 : k <= WORKS ? k - 2 : 5; };
  const lot = (left, up) => {              // one that has something on it
    if (ask(36 + (left === 1) + 2 * (up === 1))) return ROAD;
    if (ask(43)) {
      const near = left > 1 && left < 5 ? left - 1 : up > 1 && up < 5 ? up - 1 : 0, k = ask(44 + near) ? 0 : ask(48 + near) ? 1 : 2, big = ask(52 + k);
      return HOUSE + k | (big << 1 | ask(55 + 2 * k + big)) << 4;
    }
    if (ask(61)) return POWER;
    if (ask(62)) return LEVEE;
    const pair = ask(63), s = SERVICES[2 * pair + ask(64 + pair)];
    return s | (ask(66) ? 1 + ask(67) : 0) << 4;
  };
  const full = [];
  for (let b = 0; b < 64; b++) {
    full.push(ask(40 + (b % 8 && full[b - 1] ? 1 : 0) + (b > 7 && full[b - 8] ? 1 : 0)));
    if (!full[b]) continue;
    for (let i = 0; i < BW * BH; i++) {
      const x = b % 8 * BW + i % BW, y = (b >> 3) * BH + Math.floor(i / BW);
      if (w[y * W + x] === WATER) continue;
      const left = side(x - 1, y), up = side(x, y - 1);
      if (!ask(6 * left + up)) continue;
      const v = w[y * W + x] = lot(left, up);
      check = (check << 1 | check >> 7) & 255 ^ v;
    }
  }
  return check;
}

// The town of a report: its lots, 96 to a row, or null if the letters are not that town's.
export function city(letters, r) {
  const b = bytes(letters), w = land(r.land, r.number);
  return b.length > 2 && b[0] === Math.min(255, r.year) && unpack(b.slice(2), w) === b[1] ? w : null;
}

// One of the codes on the television: { chance, year, part, parts, check, data }, or null.
export function part(code) {
  if (!/^A\.[\w-]{6,126}$/.test(code)) return null;
  const [chance, year, n, check, ...data] = bytes(code.slice(2)), one = { chance, year, part: n >> 4, parts: n & 15, check, data };
  return one.part < one.parts && data.length && (one.part === one.parts - 1 ? data.length <= 90 : data.length === 90) ? one : null;
}
