// What a Lot & Block link holds. The lot-and-block repo's grow-test/tools/report.py and city.py write the same and say what each byte is.
import { city } from "./city.js";
const SAFE = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_", HEAD = 17;
// How long the game is: the last year, the people to have by then, the years to a column of its charts, and which columns have grades besides the last.
const TERMS = [{ years: 25, goal: 200, step: 1, stages: [5, 15] }, { years: 10, goal: 80, step: 1, stages: [3, 6] }, { years: 99, goal: 1000, step: 4, stages: [5, 15] }, { years: 50, goal: 500, step: 2, stages: [5, 15] }];
export const SUBJECTS = ["Money", "Safety", "Health", "Learning", "Fun"];

export const bytes = (letters) => ([...letters].map((c) => SAFE.indexOf(c).toString(2).padStart(6, "0")).join("").match(/.{8}/g) || []).map((v) => parseInt(v, 2));
export const letters = (data) => (data.map((v) => v.toString(2).padStart(8, "0")).join("").match(/.{1,6}/g) || []).map((v) => SAFE[parseInt(v.padEnd(6, "0"), 2)]).join("");

export function parse(link) {               // the report, or null if it is not a whole one. After a full stop may come the town itself
  const [code, town] = link.split(".");
  if (!/^A[\w-]{23,123}$/.test(code) || !/^[\w.-]{24,2500}$/.test(link) || link.split(".").length > 2 || town === "") return null;
  const b = bytes(code.slice(1)), n = b[5] >> 3, final = b[5] & 7;
  if (n > 25 || code.length !== 1 + Math.ceil((HEAD + 3 * n) * 8 / 6)) return null;
  const g = b.slice(11, 17).map((v) => v.toString(2).padStart(8, "0")).join("").match(/.{3}/g).map((v) => parseInt(v, 2));
  const kp = b[6] >> 5, km = b[6] >> 2 & 7, term = TERMS[b[6] & 3];
  const r = { chance: b[0], land: b[1] >> 5, level: b[1] >> 3 & 3, focus: b[1] >> 1 & 3, bankrupt: !!(b[1] & 1), number: b[2], year: b[3], city: b[4], term,        // city: the year it met its goal, or 0
    final: final > 4 ? null : final, people: b[7] * 256 + b[8], money: b[9] * 256 + b[10], years: [], stages: [], town: null };
  for (let i = 0; i < n; i++) {
    const [p, m, e] = b.slice(HEAD + 3 * i);
    const year = Math.min(term.step * (i + 1), term.years, r.year);        // (a town that goes bankrupt ends on a column, whatever the year)
    r.years.push({ year, from: term.step * i + 1, people: p << kp, money: m << km, fires: e >> 6, flood: e >> 4 & 3, luck: e >> 2 & 3, loss: !!(e & 2), debt: !!(e & 1) });
  }
  [...term.stages, n].forEach((at, i) => {  // the grades as year 5, year 15 and the last year ended, or the like
    const five = g.slice(5 * i, 5 * i + 5);
    if (n && at <= n && five.every((v) => v < 6) && !r.stages.some((s) => s.at === at)) r.stages.push({ at, year: r.years[at - 1].year, grades: five.map((v) => (v > 4 ? null : v)) });
  });
  r.stages.sort((a, c) => a.year - c.year);
  if (r.land > 5 || r.level > 2 || r.people > 9999 || r.money > 9999 || n > (term.years === 10 ? 10 : 25) || (n && r.year <= term.step * (n - 1))) return null;
  if (town) r.town = city(town, r);         // 6,144 lots, or null when the letters are another town's
  return r;
}
// The same town, however often its code is scanned: chance, land, level, focus and its first year.
export const key = (r) => ["A", r.chance, r.land, r.number, r.level, r.focus, ...(r.term.years === 25 ? [] : [`${r.term.years}y`]), ...(r.years[0] ? [r.years[0].fires, r.years[0].luck, r.years[0].flood] : [])].join(".");
