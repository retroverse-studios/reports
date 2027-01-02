// The letters of a Last Lamp Down link. The lamp-down repo's tools/report.py writes the same ones.
const LETTERS = "0123456789ABCDEFGHIJKLMNOPQRSTUV";
const check = (vals) => vals.reduce((c, v) => (c * 5 + v) & 31, 0);

export function bytes(link) {               // the edition's number and the bytes after it, or null
  if (!/^O[0-9A-V]{8,}$/.test(link)) return null;
  const vals = [...link.slice(1)].map((c) => LETTERS.indexOf(c)), sum = vals.pop();
  if (check(vals) !== sum) return null;
  const bits = vals.map((v) => v.toString(2).padStart(5, "0")).join("");
  return (bits.match(/.{8}/g) || []).map((b) => parseInt(b, 2));
}
export function letters(list) {
  const bits = list.map((b) => b.toString(2).padStart(8, "0")).join(""), vals = bits.match(/.{1,5}/g).map((b) => parseInt(b.padEnd(5, "0"), 2));
  return "O" + [...vals, check(vals)].map((v) => LETTERS[v]).join("");
}
export const bit = (n, i) => !!(n >> i & 1);
