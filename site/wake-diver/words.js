// The words of a dive log: what happened, in the order it did, and what the air went on.
import { FIRST, SECOND, EEL, STUNG, SPEARED_EEL, FULL } from "./link.js";

export const deck = (p) => (p & 128 ? "hold" : "main deck");
const hunter = (d) => d.w.dark && d.wreck !== 4;
export function biter(d, by) {              // nobody says what the hunter is: "Never explained", in wake-diver's docs/books/canon.md
  if (by === STUNG) return "the jellyfish";
  if (by === EEL) return "the eel";
  if (by === SECOND || (by === FIRST && !hunter(d) && d.wreck !== 4)) return "the shark";
  return d.wreck === 4 ? "a sea lion" : "whatever hunts down there";
}
const TOOK = {
  harpoon: "Found a harpoon.", tank: "Found a spare tank, and breathed easier.", knife: "Found a knife.",
  lamp: "Her lamp, lying on the deck. Switched off.", slate: "Her slate, and her writing on it.",
};
const some = (n, one, more = one + "s") => `${n} ${n === 1 ? one : more}`;
const Big = (t) => t[0].toUpperCase() + t.slice(1);

export function entries(d) {
  const out = [], put = (m, text, mark) => out.push({ turn: m.turn, air: m.air, at: m.to, text, mark });
  let climbs = 0, low = false, still = 0, cuts = 0, doors = 0, got = false;
  put(d.log[0], `Over the side. ${d.w.name === "No name" ? "No name on her" : d.w.name}, ${d.metres} metres.`);
  d.log.forEach((m, i) => {
    const next = d.log[i + 1];
    if (m.did === "still") still++;
    if (still >= 4 && next?.did !== "still") put(m, `Held still for ${still} turns.`);
    if (m.did !== "still" || next?.did !== "still") still = 0;
    if (m.climb) { climbs++; put(m, m.climb === "down" ? (climbs === 1 ? "Down the ladder, into the hold." : "Back down to the hold.") : got ? "Up the ladder with it." : "Up to the main deck again."); }
    if (m.did === "cut" && ++cuts < 4) put(m, cuts === 1 ? `Cut through the ${d.wreck === 2 ? "weed" : "kelp"}.` : `Cut through more ${d.wreck === 2 ? "weed" : "kelp"}.`, "cut");
    if (m.door && ++doors === 1) put(m, "Swam through a doorway and came out of another.", "door");
    if (m.took === "salvage") { got = true; put(m, d.wreck === 5 ? "Her tank. Empty, the valve shut." : `Got ${d.w.salvage}. It is heavy.`, "salvage"); } else if (m.took) put(m, TOOK[m.took], "took");
    if (m.did === "woke") put(m, "Too much noise. They all woke.", "woke");
    if (m.did === "hurt") put(m, m.by === STUNG ? "Stung by the jellyfish." : d.wreck === 4 && m.by === FIRST ? "Barged by a sea lion, and spun round." : `${Big(biter(d, m.by))} got me.`, "hurt");
    if (m.did === "speared") put(m, m.what === SPEARED_EEL ? "Speared the eel." : m.what === SPEARED_EEL + 1 && hunter(d) ? "Put a spear in whatever hunts down there." : "Speared the shark.", "speared");
    if (!low && m.air < 64 && m.air > 0) { low = true; if (i < d.log.length - 1) put(m, "A quarter of a tank left."); }
  });
  if (cuts > 3) put(d.log.at(-1), `${cuts} cuts with the knife, all told.`);
  if (doors > 1) put(d.log.at(-1), `${some(doors, "doorway")} led somewhere else, all told.`);
  if (d.lamp) put(d.log.at(-1), `Put the lamp out ${d.lamp === 1 ? "once" : d.lamp === 2 ? "twice" : d.lamp === 15 ? "15 times or more" : `${d.lamp} times`}.`);
  const last = d.log.at(-1);
  if (d.cut) put(last, "The rest of the dive did not fit in the code.");
  if (d.home) put(last, d.wreck === 5 ? ["Aboard. No sign of her.", "Aboard. She went on.", "Aboard. She went on.", "Aboard. She meant to go on."][d.trail] : `Aboard, with ${d.w.salvage}.`, "home");
  else if (d.up) put(last, d.wreck === 5 ? "Back up, with nothing landed." : "Back up, with nothing landed but the map.", "home");
  else put(last, d.got && d.end === d.start ? "Out of air, with a hand on the hatch." : `Out of air, ${d.end & 128 ? "in the hold" : "on the main deck"}.`, "out");
  return out;
}

const ADVICE = (d, by) => (by === STUNG ? "Hold still and let it drift by." : by === EEL ? "It comes out and goes in by turns: cross while it is in." : d.wreck === 4 ? "Swim softly round them: a wait between steps makes no noise." : by === FIRST && hunter(d) ? "It hunts by your light." : "It comes when it can see you down a straight run, so keep out of its line.");

// For next time: what a dive that came up without the salvage, or ran out of air, has to teach. Only from where you went and what you
// met, so it gives nothing of her away.
export function lessons(d) {
  if (d.home || d.cut) return [];
  const out = [], last = d.log.at(-1), found = d.log.findIndex((m) => m.took === "salvage"), hurts = d.log.filter((m) => m.did === "hurt"), what = d.w.salvage;
  if (found >= 0) {
    const ways = new Map(), join = (a, b) => ways.set(a, (ways.get(a) || new Set()).add(b));
    let turnBack = null;
    d.log.forEach((m, i) => {
      if (m.did === "swam") { join(m.from, m.to); if (!m.door) join(m.to, m.from); }
      if (i < found || m.air <= 0) return;
      const far = new Map([[d.start, 0]]), back = new Map(), edge = [d.start];      // squares to the hatch by the ways swum so far
      for (const [a, to] of ways) for (const b of to) back.set(b, [...(back.get(b) || []), a]);
      for (const p of edge) for (const q of back.get(p) || []) if (!far.has(q)) { far.set(q, far.get(p) + 1); edge.push(q); }
      const n = far.get(m.to);
      if (n !== undefined && 2 * n < m.air) turnBack = { m, n };
      else if (i === found && n !== undefined) turnBack = { m, n, late: true };
    });
    if (turnBack?.late) out.push(`You had ${turnBack.m.air} air when you reached ${what}, and home was about ${turnBack.n} squares by the way you knew. With it aboard every square takes 2.`);
    else if (turnBack && turnBack.m !== last) out.push(`Turn ${turnBack.m.turn} was the last you could have swum straight home from: ${some(turnBack.n, "square")} by the way you knew, 2 air each, and ${turnBack.m.air} air left.`);
  } else if (d.up && d.wreck !== 5) out.push(`You swam ${some(d.seen.size, "square")} of her, and they are on your map for the next dive. ${Big(what)} was on none of them, so try a way you have not been.`);
  else out.push(`You swam ${some(d.seen.size, "square")} of her. ${Big(what)} was on none of them, so try a way you have not been.`);
  if (hurts.length) {
    const who = new Map();
    for (const m of hurts) { const b = biter(d, m.by); who.set(b, (who.get(b) || 0) + 1); }
    const [most, n] = [...who].sort((a, b) => b[1] - a[1])[0];
    out.push(who.size > 1 ? `Stings and bites took ${d.spent.hurt} of your air, ${most} most of all.` : `${Big(most)} got you ${n === 1 ? "once" : n === 2 ? "twice" : `${n} times`}, for ${d.spent.hurt} of your air. ${ADVICE(d, hurts[0].by)}`);
  }
  if (d.spent.time > FULL / 4) out.push(`${d.spent.time} air went by while you looked and thought. It goes with the map up too.`);
  return out;
}

export function went(d) {                   // what the air went on, the most first
  const s = d.spent;
  return [["Swimming", s.swam], ["The weight of the salvage", s.load], ["Against the current", s.current], ["Holding still", s.still], ["Spears", s.spear], [d.wreck === 2 ? "Cutting weed" : "Cutting kelp", s.cut],
    ["Stings and bites", s.hurt], ["Time, looking and thinking", s.time]].filter((v) => v[1]).sort((a, b) => b[1] - a[1]);
}
