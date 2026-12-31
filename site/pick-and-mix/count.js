// Puts a party into words. No page here, so the tests can read it too.
import { bag, alone } from "./link.js";
export const SPLIT = " / ", LETTERS = 12;    // four names in the one the page keeps for a party
export const WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"];
export const word = (n) => WORDS[n] || String(n);
export const some = (n, one, many = one + "s") => `${word(n)} ${n === 1 ? one : many}`;
const cap = (t) => t[0].toUpperCase() + t.slice(1), NTH = ["", "first", "second", "third", "last"];
export const nth = (s, r) => (s === r.order.at(-1) && r.seats.length > 2 && r.order.filter((o) => o.place === s.place).length === 1 ? "last" : NTH[s.place]);

// The names, one for each seat that was played. The page keeps them as one line: Ann / Toffee / Bo
export function names(r, line) {
  const given = String(line || "").split(SPLIT);
  return r.seats.map((s, i) => { const t = (given.length === r.seats.length ? given[i] : "").trim(), own = r.E.sweets[s.seat].name; return s.cpu || t === own ? "" : t.slice(0, LETTERS); });
}
export const joined = (r, list) => (list.some((t) => t) ? list.map((t, i) => t || r.E.sweets[r.seats[i].seat].name).join(SPLIT) : "");
export const called = (r, list, s) => list[r.seats.indexOf(s)] || r.E.sweets[s.seat].name;

export const what = (r) => (r.board ? `the board, ${some(r.turns, "turn")} each` : `a party of ${some(r.games, "game")}`);
export const from = (r) => (alone(r) ? `all of them ${bag(r)}` : `out of ${r.bag === 4 ? "a bag you mixed yourselves" : `the ${bag(r)} bag`}`);
export const LEVEL = ["on easy", "on normal", "on hard"];

// What a certificate says of its owner: a heading, and a line under the name.
export function honour(r, s, say) {
  const by = r.champ.points - s.points, next = r.order[1], lead = s.points - next.points, champ = say(r.champ);
  if (s === r.champ) return { head: "Winner's certificate", rank: "Champion", line: `of ${what(r)}, ${lead ? `${some(lead, "point")} clear of ${say(next)}` : `level with ${say(next)} on points and ahead on golds`}` };
  const on = r.board ? "on" : "in", behind = by ? `${some(by, "point")} behind ${champ}` : `level with ${champ} on points, and beaten on golds`;
  if (r.seats.length > 2 && s.place === 4) return { head: "The wooden spoon", rank: s.points ? "Last, but still standing" : "Came for the sweets", line: `${r.board ? "on" : "after"} ${what(r)}, ${behind}` };
  if (s.place === 2) return { head: by <= 2 ? "Certificate of nearly" : "Runner-up's certificate", rank: "Second", line: `${on} ${what(r)}, ${behind}` };
  return { head: "Certificate of merit", rank: nth(s, r) === "last" ? "Third, and last" : "Third", line: `${on} ${what(r)}, ${behind}` };
}

// What was worth shouting about. Each is [who, a prize, why].
export function prizes(r, say) {
  const out = [], top = (get, from = r.seats) => { const best = Math.max(...from.map(get)), had = from.filter((s) => get(s) === best); return best > 0 && had.length === 1 ? had[0] : null; };
  const g = top((s) => s.medals[0]), v = top((s) => s.medals[1]), b = top((s) => s.medals[2]), people = r.seats.filter((s) => !s.cpu), rest = r.order.slice(1), next = r.order[1], lead = r.champ.points - next.points;
  if (!lead) out.push([r.champ, "By a whisker", `Level with ${say(next)} on ${some(r.champ.points, "point")}. The golds settled it, ${r.champ.medals[0]} to ${next.medals[0]}.`]);
  else if (lead <= 2) out.push([next, "Photo finish", `${cap(some(lead, "point"))} short of the top step.`]);
  else if (lead >= Math.max(8, r.champ.points / 3)) out.push([r.champ, "Out of sight", `${cap(some(lead, "point"))} clear of ${say(next)}.`]);
  if (g && g !== r.champ) out.push([g, "All that glitters", `More golds than anybody, ${word(g.medals[0])}, and still not the champion.`]);
  else if (g && g.medals[0] >= 2) out.push([g, "The golden touch", `${cap(some(g.medals[0], "gold"))}, more than anybody else.`]);
  if (v && v.medals[1] >= 2 && v !== r.champ) out.push([v, "Always second", `${cap(some(v.medals[1], "silver"))}${v.medals[0] ? "" : " and not one gold"}.`]);
  if (b && b.medals[2] >= 2) out.push([b, "Bronze collector", `${cap(some(b.medals[2], "bronze"))}. They add up. They add up to ${word(b.medals[2])}.`]);
  if (r.board) { const q = top((s) => s.squares); if (q && q.squares >= 3) out.push([q, "Quick on the squares", `${cap(some(q.squares, "point"))} from duels and squares alone.`]); }
  else for (const s of rest) if (s.won === r.games && r.seats.length > 2 && r.games > 2) out.push([s, "Never off the podium", `A medal in every one of ${some(r.games, "game")}.`]);
  if (r.champ.cpu) { const best = r.order.find((s) => !s.cpu); out.push([best, people.length > 1 ? "Best of the humans" : "Only human", `The computer won. ${cap(say(best))} came ${nth(best, r)}${people.length > 1 ? ", ahead of everybody else with a pulse" : ""}.`]); }
  for (const s of rest) if (!s.won && !s.cpu) out.push([s, "Good sport", "Not one medal, and stayed to the end."]);
  return out;
}

// How it was played, as [what, how].
export function facts(r) {
  const list = [["Played", r.board ? `On the board, ${some(r.turns, "turn")} each` : `As a party of ${some(r.games, "game")}${r.games > r.turns ? `. It was level after ${word(r.turns)}` : ""}`], ["Bag", bag(r) + (alone(r) ? ", every time" : "")], ["Level", ["Easy", "Normal", "Hard"][r.level]]];
  const p = r.plugged, had = [];
  if (r.passed) had.push("one joystick, passed round");
  else {
    if (p[2]) had.push(p[2] === 3 ? "two pairs of paddles" : "a pair of paddles");
    if (p[1]) had.push(p[1] === 3 ? "two Quadtaris" : "a Quadtari");
    if (!had.length) had.push(p[0] || r.seats.filter((s) => !s.cpu && s.seat > 1).length ? "two joysticks, shared" : "joysticks");
    else if ((p[1] | p[2]) !== 3) had.push("a joystick");
  }
  list.push(["Played with", cap(had.join(" and "))]);
  if (r.games && !alone(r) && !r.board) list.push(["The last game", r.E.games[r.last].name]);
  return list;
}

export const line = (r) => `${r.board ? `Board, ${r.turns} turns` : `Party, ${r.games} games`}, ${bag(r)}, ${["easy", "normal", "hard"][r.level]}. ${r.order.map((s) => `${r.E.sweets[s.seat].name} ${s.points}`).join(", ")}`;
export const title = (r) => `${r.board ? "The board" : "A party"} ${r.E.sweets[r.champ.seat].name} won`;
