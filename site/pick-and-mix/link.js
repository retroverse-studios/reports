// What a Pick & Mix link holds. The pick-and-mix repo's tools/report.py writes the same letters and says what each bit is.
import ONE from "./edition-1.js";
const EDITIONS = { 1: ONE }, LETTERS = "0123456789ABCDEFGHIJKLMNOPQRSTUV", MIX = 4, WORTH = [3, 2, 1];

export function parse(link) {               // the report, or null if it is not a whole one
  if (!/^M[0-9A-V]{36}$/.test(link)) return null;
  const v = [...link.slice(1)].map((c) => LETTERS.indexOf(c)), last = v.pop();
  if (v.reduce((a, x) => (5 * a + x) & 31, 0) !== last) return null;
  const bits = v.map((x) => x.toString(2).padStart(5, "0")).join("");
  let at = 0;
  const n = (k) => { at += k; return parseInt(bits.slice(at - k, at), 2); }, four = (k) => [n(k), n(k), n(k), n(k)];
  const medals = [four(5), four(5), four(5)], points = four(7), who = four(2);
  const r = { code: link, board: !!n(1), bag: n(5), many: n(2), level: n(2), passed: !!n(1), mix: n(12), games: n(6), last: n(4), plugged: [n(2), n(2), n(2)], chance: n(16), edition: n(2) };
  const E = EDITIONS[r.edition];
  if (!E || r.bag > MIX + E.games.length || r.level > 2 || r.last >= E.games.length || who.includes(3)) return null;
  r.E = E;
  r.seats = who.map((w, i) => ({ seat: i, cpu: w === 2, here: !!w, medals: medals.map((m) => m[i]), points: points[i] })).filter((s) => s.here);
  if (r.seats.length < 2 || !r.seats.some((s) => !s.cpu)) return null;
  for (const s of r.seats) {
    s.won = s.medals.reduce((a, m) => a + m, 0);
    s.squares = s.points - s.medals.reduce((a, m, i) => a + m * WORTH[i], 0);      // what the board gave besides the medals
    s.place = 1 + r.seats.filter((o) => o.points > s.points || (o.points === s.points && o.medals[0] > s.medals[0])).length;
    if (s.points < 99 && (s.squares < 0 || (!r.board && s.squares))) return null;
  }
  r.order = [...r.seats].sort((a, b) => a.place - b.place);
  if (r.order[1].place === 1) return null;    // the cartridge plays on until there is one champion
  r.champ = r.order[0];
  r.turns = (r.board ? E.turns : E.rounds)[r.many];
  r.inBag = E.games.map((g, i) => i).filter((i) => (r.bag < MIX ? E.bags[r.bag].games.includes(i) : r.bag === MIX ? r.mix >> (E.games.length - 1 - i) & 1 : r.bag === MIX + 1 + i));
  if (!r.inBag.length) return null;
  return r;
}
export const key = (r) => r.code;           // the number picked by chance keeps two parties apart
export const bag = (r) => (r.bag <= MIX ? (r.bag === MIX ? "YOUR MIX" : r.E.bags[r.bag].name) : r.E.games[r.bag - MIX - 1].name);
export const alone = (r) => r.bag > MIX;     // one game, over and over
