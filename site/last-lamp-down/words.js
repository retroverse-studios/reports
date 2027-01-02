// What a Last Lamp Down report says. Every line is picked by the numbers in the link.
import { count, and } from "../draw.js";

export const clock = (s) => (s >= 3600 ? `${Math.floor(s / 3600)}:${String(Math.floor(s / 60) % 60).padStart(2, "0")}` : String(Math.floor(s / 60))) + ":" + String(s % 60).padStart(2, "0");
const NUMBERS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen"];
export const num = (n) => NUMBERS[n] || count(n);
const s = (n, one, many = one + "s") => `${num(n)} ${n === 1 ? one : many}`;
export const Big = (t) => t[0].toUpperCase() + t.slice(1);
const short = (t) => t.replace(/^The /, "the ");
const most = (list, get) => list.reduce((a, b) => (get(b) > get(a) ? b : a));

export const done = (r) => r.lit === 5;
export const title = (r) => (done(r) ? "All five lit" : r.lit ? `${Big(s(r.lit, "fire"))} lit` : "Nothing lit yet");
export const line = (r) => `${title(r)} in ${clock(r.time)}, ${r.falls ? s(r.falls, "fall") : "no falls"}, ${s(r.verses, "verse")}, ${count(r.gain)} cinders won${r.gentle ? ", gentle lamp" : ""}`;

export function opening(r) {                 // two or three sentences for the cover
  const out = [], where = r.strata.filter((v) => v.time);
  if (done(r)) out.push(r.falls ? `The five furnaces under Overhang are burning. It took ${s(r.falls, "fall")} to get there, and the town carried her home every time.` : "The five furnaces under Overhang are burning, and nobody had to carry her home.");
  else out.push(r.lit ? `${Big(s(r.lit, "furnace"))} under Overhang ${r.lit === 1 ? "is" : "are"} burning, and ${num(5 - r.lit)} ${5 - r.lit === 1 ? "is" : "are"} still cold.` : "All five furnaces are still cold.");
  if (where.length > 1) { const v = most(where, (x) => x.time); out.push(`She spent the longest in ${short(v.name)}: ${clock(v.time)}.`); }
  out.push(r.verses === 5 ? "She read all five verse-stones, so she knows how the song ends." : r.verses ? `She read ${s(r.verses, "verse-stone")} of the five.` : "She walked past every verse-stone.");
  if (r.resumed) out.push("This book begins where a town code was entered, so what came before is not in it.");
  return out;
}

export function stands(r) {                  // what stopped her, and what comes next. Nothing once the last is lit
  if (done(r)) return [];
  const out = [], next = r.strata.find((v) => !v.lit), worst = most(r.strata, (v) => v.falls), fire = `It takes ${next.fire} cinders, less whatever it has been fed`;
  if (r.falls) out.push(worst.falls === r.falls ? `${r.falls === 1 ? "Her one fall was" : `All ${num(r.falls)} of her falls were`} in ${short(worst.name)}.` : `${Big(num(worst.falls))} of her ${num(r.falls)} falls were in ${short(worst.name)}.`);
  out.push(`The next cold furnace is in ${short(next.name)}. ${fire}, and there ${r.bank === 1 ? "is" : "are"} ${r.bank ? count(r.bank) : "none"} in the bank.`);
  return out;
}

export function below(r) {                   // what is left behind, in the parts she has been to
  const out = [], each = r.caches.length / r.strata.length, been = r.strata.filter((v) => v.time || v.lit);
  for (const v of been) {
    const shut = r.caches.slice((v.n - 1) * each, v.n * each).filter((c) => !c).length, parts = [];
    if (!v.verse) parts.push("a verse-stone not read");
    if (shut) parts.push(`${s(shut, "cache")} not opened`);
    if (parts.length) out.push(`${v.name}: ${and(parts)}.`);
  }
  const deepest = been[been.length - 1];
  if (deepest && deepest.n < r.strata.length) out.push(`Below ${short(deepest.name)}: nobody has been, so nobody can say.`);
  return out;
}

export function spent(r) {                   // where the cinders went: [what, how many]
  const rows = [["Burned in the lamp, with what water and wind took", r.burn], ["Fed to furnaces", r.fed], ["Paid to the smith", r.tooled], ["Flares", r.flared], ["Healing", r.healed], ["Gone in falls", r.lost]];
  if (!r.resumed) {
    rows.push(["In the bank", r.bank]);
    const rest = r.gain - rows.reduce((a, v) => a + v[1], 0);
    if (rest > 0) rows.push(["In her pocket, in a lantern, or too many to carry", rest]);
  }
  return rows.filter((v) => v[1] > 0);
}

export function measures(r) {                // [what, value, what it means]
  const out = [], each = r.gain && r.time ? Math.round(r.gain * 60 / r.time) : 0;
  if (r.time) out.push(["Cinders won a minute", String(each), "Counting every minute below, and every cinder picked up."]);
  if (r.burn) out.push(["Seconds to a cinder", (r.time / r.burn).toFixed(1), `Her lamp is rated at ${num(r.E.lasts[r.tools[2]])}${r.gentle ? ", and twice that on the gentle setting" : ""}. Water and wind bring this down. Time with an empty lamp brings it up.`]);
  if (r.swings) out.push(["Swings that landed", `${Math.round(100 * Math.min(r.hits, r.swings) / r.swings)}%`, `${count(r.hits)} of ${count(r.swings)}.`]);
  if (r.kills) out.push(["Hearts lost for ten creatures", (10 * r.hurt / r.kills).toFixed(1), `${count(r.kills)} beaten, ${s(r.hurt, "heart")} lost.`]);
  return out;
}

export function lessons(r) {                 // for next time: three at the most, the dearest first
  const out = [], say = (worth, t) => out.push([worth, t]), E = r.E;
  const worst = most(r.strata, (v) => v.falls);
  if (r.lost >= 40) say(r.lost, `Falls took ${count(r.lost)} cinders. Going home with sixty and banking them would have kept most of those.`);
  if (worst.falls >= 3) say(30 * worst.falls, `${Big(s(worst.falls, "fall"))} came in ${short(worst.name)}. A coat before going back down gives one more heart each time.`);
  const wet = r.strata[2];
  if (wet.time && wet.burn > 1.6 * wet.time / E.lasts[r.tools[2]]) say(wet.burn - wet.time / E.lasts[r.tools[2]], "The Drip Halls put out a good deal of light. The Ward takes a curtain of water for five cinders, and walking through one costs ten.");
  if (r.swings >= 50 && r.hits < .4 * r.swings) say(45, `${Math.round(100 - 100 * r.hits / r.swings)} swings in a hundred hit nothing. Let them walk on to the pick.`);
  if (!r.resumed && !r.bought.length && r.time > 600) say(60, "The smith sold nothing. The first step of a lamp costs thirty and makes every cinder last a second longer.");
  else if (!r.resumed && r.bought.length > 1 && r.bought.findIndex((b) => b.tool === 2) < 0) say(55, "The lamp was never bettered. It is the only tool that pays for itself.");
  if (r.opened <= 3 && r.lit >= 3 && !r.resumed) say(50, `${Big(s(E.caches - r.opened, "cache"))} ${E.caches - r.opened === 1 ? "is" : "are"} still shut. They hold 12 cinders at the top of the shaft and 24 at the bottom.`);
  if (!r.flared && r.lit > 1) say(20, "No flare was ever used. The Updraft lifts her a whole floor for five cinders.");
  if (r.verses < 5 && done(r)) { const v = r.strata.filter((x) => !x.verse).map((x) => short(x.name)); say(15, `There ${v.length === 1 ? "is a verse-stone" : "are verse-stones"} still to read in ${and(v)}.`); }
  return out.sort((a, b) => b[0] - a[0]).slice(0, 3).map((v) => v[1]);
}

export function praise(r) {                  // marks in the margin: what was done well
  const out = [];
  if (done(r) && !r.falls) out.push("Never carried home");
  if (r.verses === 5) out.push("Knows the whole song");
  if (r.opened === r.caches.length) out.push("Every cache");
  if (r.tools.every((v) => v === 3)) out.push("The smith's best customer");
  if (done(r) && !r.resumed && !r.bought.length) out.push("Her own old tools");
  if (r.swings >= 50 && r.hits >= .75 * r.swings) out.push("Wastes no swing");
  if (done(r) && !r.resumed && r.time < 1800) out.push("Home in half an hour");
  return out;
}
