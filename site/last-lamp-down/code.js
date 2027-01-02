// The six-letter save code for a descent, as the cartridge makes it: model/last_lamp_reference.py in the lamp-down repo.
// Six bits of tools, the first four verses, the fires, the bank by eights, the fifth verse, and a check of seven bits.
const LETTERS = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";           // no I, O, 0 or 1

export function code(r) {
  const bits = (list, k) => list.reduce((n, v, i) => n + (v[k] ? 1 << i : 0), 0), verses = bits(r.strata, "verse");
  const v = r.tools[0] | r.tools[1] << 2 | r.tools[2] << 4 | (verses & 15) << 6 | bits(r.strata, "lit") << 10 | (r.bank >> 3 & 127) << 15 | (verses >> 4) << 22;
  let check = 0x5A;
  for (const at of [0, 8, 16]) check = (check << 1 | check >> 7) & 255 ^ v >> at & 255;
  const full = v + (check & 127) * 2 ** 23;
  return [0, 1, 2, 3, 4, 5].map((i) => LETTERS[Math.floor(full / 32 ** i) % 32]).join("");
}
