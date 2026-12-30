// What the numbers of a run say, in words.
import { where, PLACE, LAP, LOW, FAST, STILL } from "./link.js";
import { and } from "../draw.js";

export const some = (n, one, more = one + "s") => `${n.toLocaleString("en")} ${n === 1 ? one : more}`;
const A_LAP = { bolts: 8 }, FRAMES = 60, UNIT = 32, DOWN = 1.5;      // a step of the distance is 32 of the ground's
export const hit = (r, c) => r.E.places[where(r, c.at).place].hits[c.kind - 1];
export const spot = (r, d) => { const w = where(r, d), p = r.E.places[w.place]; return `${p.the}, by ${w.night ? "night" : "day"}`; };

// How long it took: each place starts at one speed and ends at another. A bolt makes it a little shorter.
export function seconds(r) {
  let t = 0;
  for (let d = 0, i = 0; d < r.far; d += PLACE, i++) {
    const [a, b] = r.E.speeds[Math.min(i, r.E.speeds.length - 1)], part = Math.min(1, (r.far - d) / PLACE), top = a + (b - a) * part;
    t += (part * PLACE * UNIT) / ((a + top) / 2);
  }
  return t / FRAMES + (r.count - 1) * DOWN;
}
export function long(r) {
  const s = Math.max(5, Math.round(seconds(r) / 5) * 5), m = Math.floor(s / 60);
  return m ? `${some(m, "minute")}${s % 60 ? ` ${s % 60} seconds` : ""}` : `${s} seconds`;
}
export const share = (r) => (r.seen ? Math.min(100, Math.round(100 * r.coins / r.seen)) : 0);
// The places the run went through, as far as the code has them: [number in the run, coins, how much of it was run]
export const visited = (r) => r.places.map((coins, i) => ({ i, coins, w: where(r, i * PLACE), ran: Math.min(1, (r.far - i * PLACE) / PLACE) })).filter((p) => p.ran > 0 || !p.i);

const TIPS = {
  [LOW]: ["low", "Those can be jumped: press when it is about a quarter of a second away. That is further off when you run faster."],
  [FAST]: ["fast", "Its rail flashes red before it appears. Leave that track when you see the red, and not when you see what is coming."],
  [STILL]: ["standing still", "Those are too tall to jump. Go round them, or go over them from a ramp."],
};
export function notes(r) {
  const out = [], all = visited(r), whole = all.filter((p) => p.ran >= 1), next = PLACE - r.far % PLACE, to = where(r, r.far + next);
  if (r.seen) out.push(`${some(r.seen, "coin")} came along and you picked up ${r.coins === r.seen ? "all of them" : r.coins || "none"}${r.coins && r.coins !== r.seen ? `, ${share(r)} in every hundred` : ""}. Fifty make a star, and a bolt counts them double.`);
  if (whole.length > 1) {
    const most = Math.max(...whole.map((p) => p.coins)), best = whole.filter((p) => p.coins === most);
    if (most && best.length === 1) out.push(`Your best place for coins was ${r.E.places[best[0].w.place].the}${best[0].i >= LAP ? `, in lap ${best[0].w.lap}` : ""}, with ${most}. About 35 come along in each.`);
  }
  const by = [LOW, FAST, STILL].map((k) => [k, r.crashes.filter((c) => c.kind === k).length]).sort((a, b) => b[1] - a[1])[0], known = r.crashes.length;
  if (known === 1) out.push(`One crash, and it was the end: ${hit(r, r.crashes[0])}. ${TIPS[r.crashes[0].kind][1]}`);
  else if (by[1] > known / 2) out.push(`${by[1] === known ? `All ${known}` : `${by[1]} of the ${known}`} crashes ${r.count > known ? "listed here " : ""}were with something ${TIPS[by[0]][0]}. ${TIPS[by[0]][1]}`);
  else out.push("No one thing stopped you: the crashes were with different things.");
  const dark = r.crashes.filter((c) => where(r, c.at).night).length;
  if (known > 2 && (dark === known || dark === 0)) out.push(`Every one of them was by ${dark ? "night" : "day"}.`);
  if (r.decoys) out.push(`${r.decoys === 7 ? "Seven or more" : r.decoys === 1 ? "One" : r.decoys} of the ${r.ramps === 15 ? "" : `${r.ramps + r.decoys} `}ramps you took had the coins on the track, so you flew over them. A coin in the air has a shadow under it. Look for the shadows first.`);
  else if (r.ramps) out.push(`You took ${some(r.ramps, "ramp")}, and every one had its coins in the air. You read the shadows right.`);
  if (r.bolts) out.push(`${r.bolts === 15 ? "Fifteen bolts or more" : some(r.bolts, "bolt")} taken. About ${A_LAP.bolts} come along in a lap.`);
  if (next <= 30) out.push(`${some(next, "more step")} and you would have been in ${to.lap > where(r, r.far).lap ? `lap ${to.lap}` : r.E.places[to.place].the}.`);
  return out;
}
export const line = (r) => {
  const names = [...new Set(visited(r).map((p) => r.E.places[p.w.place].name.toLowerCase().replace("the ", "")))];
  return `${some(r.far, "step")}, ${some(r.coins, "coin")}, ${some(r.count - 1, "star")} spent, ended by ${hit(r, r.crashes.at(-1))}. ${names.length < 5 ? and(names).replace(/^./, (c) => c.toUpperCase()) : "All five places"}`;
};
