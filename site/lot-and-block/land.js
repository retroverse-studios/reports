// The bare land of a game, drawn from its number as the cartridge draws it: woods, then lakes, then rivers.
// lot-and-block/grow-test/tools/town.py's world() is the same sum. tests/test.mjs compares them.
export const W = 96, H = 64, BW = 12, BH = 8, RANDOM = 5;
export const GRASS = 0, TREES = 1, WATER = 2;
//             number, clumps of woods, lakes, added to a lake's size, rivers
const LANDS = [[0x2600, 50, 1, 2, 0b00001], [0x1977, 40, 5, 2, 0b00000], [0x6507, 150, 1, 0, 0b01000], [0x0C0D, 45, 0, 0, 0b10110], [0x4B1D, 12, 0, 0, 0b00000]];
const CLUMP = 12, BANDS = [[24, 42], [64, 86], [4, 19], [38, 56]], HOME = [46, 61, 22, 33];

export default function land(which, number) {
  let s, clumps, lakes, size, rivers;
  const step = () => { s = s & 1 ? s >> 1 ^ 0xB400 : s >> 1; }, byte = () => { for (let i = 0; i < 8; i++) step(); return s & 255; }, two = () => { step(); step(); return s & 3; };
  if (which === RANDOM) {
    s = (number ^ 255) << 8 | number;
    clumps = byte() & 127; lakes = byte() & 3; lakes += byte() & 1; size = byte() & 1; rivers = byte() & 31;
  } else [s, clumps, lakes, size, rivers] = LANDS[which];
  const w = new Uint8Array(W * H), put = (x, y, kind) => { if (x >= 0 && x < W && y >= 0 && y < H) w[y * W + x] = kind; };
  while (clumps--) {
    let x, y;
    do x = byte() & 127; while (x >= W);
    y = byte() & 63;
    for (let i = 0; i < CLUMP; i++) {
      put(x, y, TREES);
      const d = two();
      x = x + [0, 1, 0, -1][d] & 255; y = y + [-1, 0, 1, 0][d] & 255;
    }
  }
  while (lakes) {
    let cx = 8 + (byte() & 63); cx += byte() & 15;
    let cy = 8 + (byte() & 31); cy += byte() & 15;
    const r = 3 + (byte() & 3) + size;
    if (cx + r + 1 >= HOME[0] && cx - r - 1 <= HOME[1] && cy + r >= HOME[2] && cy - r <= HOME[3]) continue;     // too near the start: another
    for (let dy = -r; dy <= r; dy++) {
      const half = Math.floor(Math.sqrt(r * r - dy * dy) + .5) + (two() & 1);
      for (let x = cx - half; x <= cx + half; x++) put(x, cy + dy, WATER);
    }
    lakes--;
  }
  BANDS.forEach(([lo, hi], bit) => {
    if (!(rivers >> bit & 1)) return;
    let p = lo + (byte() & 15);
    for (let t = 0; t < (bit < 2 ? H : W); t++) {
      for (let k = 0; k < 2 + (rivers >> 4 & 1); k++) if (bit < 2) put(p + k, t, WATER); else put(t, p + k, WATER);
      const d = two();
      p = Math.max(lo, Math.min(hi, p + (d === 0 ? -1 : d === 1 ? 1 : 0)));
    }
  });
  return w;
}
