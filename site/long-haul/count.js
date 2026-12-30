// What the numbers of a voyage come to, and what is worth saying about them. No drawing here, so the tests can read it.
import { GOODS, JOBS, FOUND, FUEL, REPAIR, UPGRADE, PAID, code } from "./link.js";

export const WHAT = ["Grain", "Ore", "Parts", "Medicine", "Luxuries", "Jobs", "Found and won"];
export const cased = (t) => t.toLowerCase().replace(/(^|[\s-])[a-z]/g, (c) => c.toUpperCase());
export const cr = (n) => `${Math.abs(n).toLocaleString("en")} CR`;
export const about = (n) => (Math.abs(n) > 127 ? "about " : "") + cr(n);
const some = (n, one, more = one + "s") => `${n} ${n === 1 ? one : more}`;
export const where = (t) => (t.name ? cased(t.name) : `quadrant ${code(t.at)}`);

// The books: what came in and what went out. `aboard` is what the goods were worth when a voyage was loaded, which nothing else says.
export function balance(r) {
  const t = r.total, goods = t.slice(0, GOODS), into = [], out = [];
  goods.forEach((n, i) => { if (n) (n > 0 ? into : out).push({ name: WHAT[i], sum: n, note: n > 0 ? "made, after what they cost" : "lost on the sale" }); });
  if (t[JOBS]) into.push({ name: "Jobs", sum: t[JOBS], note: "paid on delivery" });
  if (t[FOUND]) into.push({ name: "Found and won", sum: t[FOUND], note: "in the open" });
  if (t[FUEL]) out.push({ name: "Fuel", sum: -t[FUEL], note: "" });
  if (t[REPAIR]) out.push({ name: "Repairs", sum: -t[REPAIR], note: "" });
  if (t[UPGRADE]) out.push({ name: "Upgrades", sum: -t[UPGRADE], note: "" });
  if (t[PAID]) out.push({ name: "Paid and lost", sum: -t[PAID], note: "raiders, tows, the search, goods given or taken" });
  const by = (a, b) => Math.abs(b.sum) - Math.abs(a.sum), all = [...into, ...out].reduce((n, v) => n + v.sum, 0);
  const over = r.credit0 + all - r.basis - r.credit;
  if (r.loaded && over < -8) into.push({ name: "Goods aboard", sum: -over, note: "when it was loaded, at their usual price" });
  if (r.basis) out.push({ name: "In the hold", sum: -r.basis, note: "what the goods still aboard cost", kept: true });
  return { rows: [...into.sort(by), ...out.sort(by)], over };
}
export const earned = (r) => r.total.slice(0, FOUND + 1).reduce((n, v) => n + Math.max(0, v), 0);

export function best(r, sign = 1) { return r.stops.reduce((a, t) => (t.made * sign > (a ? a.made * sign : 0) ? t : a), null); }

export function notes(r) {
  const out = [], t = r.total, came = earned(r), top = t.slice(0, FOUND + 1).reduce((a, v, i, l) => (v > l[a] ? i : a), 0), b = best(r), w = best(r, -1), days = Math.max(1, r.day - r.day0);
  if (came && t[top] > 0) {
    const share = Math.round(100 * t[top] / came);
    out.push(share > 97 ? `Nearly all of what you earned came from ${WHAT[top].toLowerCase()}.` : `${WHAT[top]} brought in the most: ${about(t[top])}, or ${share}% of what you earned.`);
  }
  if (b) out.push(`Your best stop was ${where(b)}, where you made ${about(b.made)}${b.what === JOBS ? ", most of it from a job" : b.what < GOODS ? `, most of it on ${WHAT[b.what].toLowerCase()}` : ""}.`);
  if (w) out.push(`Your worst was ${where(w)}, where you lost ${about(w.made)}${w.what < GOODS ? ` on ${WHAT[w.what].toLowerCase()}` : ""}. News of a price is as old as the distance it came.`);
  const run = t[FUEL] + t[REPAIR];
  if (run && came) out.push(run > came ? `Fuel and repairs cost ${about(run)}, more than you earned.` : `Fuel and repairs cost ${about(run)}, ${Math.round(100 * run / came) || "under 1"}% of what you earned.`);
  if (t[PAID] > 50 && t[PAID] > came / 5) out.push(`About ${cr(t[PAID])} went on raiders, tows, the search, and goods given away or taken.`);
  if (r.day > 40 && !Object.values(r.up).some(Boolean)) out.push("You fitted no upgrades. A yard sells a bigger hold, and Halcyon Yard and Low Harbour sell longer drives.");
  if (came) out.push(`Over ${some(days, "day")} that is about ${Math.max(1, Math.round(came / days))} CR a day before costs.`);
  return out;
}
