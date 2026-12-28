// Phosphor Deep's report: a hero's gravestone, or the way home, with the floor they fell on drawn from its seed.
import { parse, key, steps, W, H, DEEP, ROCK, CORR, DOOR, STAIRS, UP, GOLD, POTION, SWORD, ARMOUR, PRIZE } from "./link.js";
import { el, s, table, count, and } from "../draw.js";

const make = (tag, props) => Object.assign(document.createElement(tag), props);
const SMALL = { of: 1, the: 1, and: 1 };
const proper = (t) => t.toLowerCase().replace(/[a-z]+/g, (m, i) => (i && SMALL[m] ? m : m[0].toUpperCase() + m.slice(1)));
const place = (r, d = r.dungeon) => proper(r.E.dungeons[d].name).replace(/^The /, "the "), bare = (r, d) => proper(r.E.dungeons[d].name).replace(/^The /, "");
const NUMBERS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"];
const word = (n) => NUMBERS[n] || count(n), some = (n, one, many = one + "s") => `${word(n)} ${n === 1 ? one : many}`, first = (t) => t[0].toUpperCase() + t.slice(1);
const guards = (r) => new Set(r.E.dungeons.map((d) => d.guard));
const beast = (r, k) => r.E.monsters[k].name.toLowerCase(), the = (r, k) => "the " + beast(r, k), a = (r, k) => (guards(r).has(k) ? "the " : /^[aeiou]/.test(beast(r, k)) ? "an " : "a ") + beast(r, k);
const hurt = (n) => (n === 1 ? "1 hit point" : `${n} hit points`);
const prize = (r) => (r.dungeon === DEEP ? "the Phosphor" : "the shard");
// The colour the game gives a place: its region's, or in the Deep its floor's.
const heat = (r, dungeon, depth) => (dungeon === DEEP ? Math.floor((depth - 1) / 3) : r.E.dungeons[dungeon].region);
const title = (r) => (r.dead ? `Fell in ${place(r)}, floor ${r.depth}` : r.won ? "Home with the Phosphor" : `On the road with ${some(r.shards, "shard")}`);

// ---------------------------------------------------------------- what was where, on the floor where the hero fell
const at = (f, [x, y]) => f.room[y][x];
const things = (f, t) => f.tiles.flatMap((row, y) => row.flatMap((v, x) => (v === t ? [[x, y]] : [])));
const unseen = (r, f) => [0, 1, 2, 3, 4, 5].filter((n) => !r.lit.includes(n));
const here = (r) => r.floors[r.depth - 1];
const passed = (r) => r.floors.map((f, i) => ({ f, ...r.walked[i] })).filter(({ f }) => !r.dead || f.depth !== r.depth);      // the other floors of the place, as they were seen
// What lay in the rooms never entered there, so it was never taken.
const missed = (r, f, lit) => [GOLD, POTION, SWORD, ARMOUR].flatMap((t) => things(f, t).filter((p) => !lit.includes(at(f, p))).map((p) => ({ t, at: p })));
// Whether what lived on a floor was still asleep there: climbing back in with the prize wakes it all.
const slept = (r, f) => !(r.dead ? r.got && f.depth >= r.depth : true) || f.depth === r.E.dungeons[r.dungeon].floors;
const again = (r) => r.got && (r.depth < r.deepest);          // climbed back into, so what lived here has woken and moved
// What still lay there. A thing in a room never entered was not taken; of the gold in the others the report has only how many.
function lying(r) {
  const f = here(r), dark = unseen(r, f), out = [];
  for (const [t, n] of [[GOLD, r.left.gold], [POTION, r.left.potion], [SWORD, r.left.sword], [ARMOUR, r.left.armour]]) {
    const all = things(f, t), hid = all.filter((p) => dark.includes(at(f, p))), lit = all.filter((p) => !hid.includes(p));
    out.push(...hid.map((p) => ({ t, at: p, dark: true })), ...(n - hid.length >= lit.length ? lit.map((p) => ({ t, at: p, dark: false })) : []));
  }
  if (!r.got && r.depth === r.E.dungeons[r.dungeon].floors) out.push({ t: PRIZE, at: f.stairs, dark: dark.includes(at(f, f.stairs)) });
  return out;
}

export function story(r) {
  const out = [];
  if (r.dead) {
    const f = here(r), goal = r.got ? f.start : f.stairs, far = steps(f, r.at, goal), last = r.depth === r.E.dungeons[r.dungeon].floors, dark = unseen(r, f), seen = !dark.includes(at(f, goal));
    if (r.got) out.push(`You had ${prize(r)}, and ${r.depth === 1 ? "daylight was one flight of stairs away" : `${some(r.depth - 1, "floor")} still to climb after this one`}.`);
    if (far === 0) out.push(r.got ? "You fell on the stairs up." : last ? `You fell on top of ${prize(r)}.` : "You fell on the stairs down.");
    else out.push(`${r.got ? "The stairs up were" : last ? `${first(prize(r))} was` : "The stairs down were"} ${some(far, "step")} away${seen ? "" : ", in a room you had not found"}.`);
    const lay = lying(r).find((v) => v.t === POTION);
    if (lay) out.push(`There was a potion on this floor${lay.dark ? ", in a room you never saw" : ", and you had seen the room it was in"}. It was ${some(steps(f, r.at, lay.at), "step")} away.`);
    const lain = r.got ? [] : f.monsters.filter((m) => dark.includes(m.room));
    if (lain.length) out.push(`${first(and([...new Set(lain.map((m) => m.kind))].map((k) => { const n = lain.filter((m) => m.kind === k).length; return n === 1 ? a(r, k) : some(n, beast(r, k)); })))} slept on in ${lain.length === 1 ? "a room" : "rooms"} you never entered.`);
    out.push(r.done.length || r.turns > 30 ? `You lasted ${count(r.turns)} turns in ${place(r)}${r.done.length ? `, and ${count(r.all)} in all` : ""}.` : `It was over in ${some(r.turns, "turn")}.`);
  } else if (r.won) {
    out.push(`The Deep took you ${count(r.turns)} turns, down nine floors and up again. The whole adventure took ${count(r.all)}${r.began ? " since your last password" : ""}.`);
    out.push(`At the worst of it you had ${hurt(r.low)} left.`);
  } else {
    const v = r.done.at(-1);
    if (v) out.push(`${first(place(r, v.dungeon))} took you ${count(v.turns)} turns, and at the worst of it you had ${hurt(v.low)} left.`);
    else out.push("You have only just come back, and have not gone in anywhere yet.");
    out.push(r.shards < 4 ? `${first(some(4 - r.shards, "more shard"))} will open the Phosphor Deep.` : r.shards < 6 ? `The Phosphor Deep is open to you. ${r.shards === 4 ? "Each shard past the fourth holds back some of the dead there." : "The fifth shard holds back some of the dead there, and a sixth would hold back more."}` : "The Phosphor Deep is open to you, and there is nothing left to fetch first.");
  }
  const others = passed(r), left = others.flatMap(({ f, lit }) => missed(r, f, lit)), n = (t) => left.filter((v) => v.t === t).length;
  if (left.length) {
    const what = [...(n(POTION) ? [n(POTION) === 1 ? "a potion" : some(n(POTION), "potion")] : []), ...(n(SWORD) ? [n(SWORD) === 1 ? "a sword" : some(n(SWORD), "sword")] : []), ...(n(ARMOUR) ? [n(ARMOUR) === 1 ? "armour" : `${word(n(ARMOUR))} suits of armour`] : []), ...(n(GOLD) ? [`${n(GOLD) * 10} gold`] : [])];
    out.push(`${r.dead ? "On the other floors" : `In ${place(r)}`} you left ${and(what)} in rooms you never entered.`);
  } else if (others.length > 1 && others.every(({ lit }) => lit.length === 6)) out.push(`You looked into every room of ${r.dead ? "the other floors" : place(r)}.`);
  const near = r.done.reduce((m, v) => (!m || v.low < m.low ? v : m), null);
  if (near && (!(r.state === "map") || near !== r.done.at(-1))) out.push(`Your closest call ${r.dead ? "before that " : ""}was in ${place(r, near.dungeon)}, with ${hurt(near.low)} left.`);
  if (r.potions) out.push(`You drank ${some(r.potions, "potion")}${r.began ? " since your last password" : ""}.`);
  const how = [...(r.hard ? ["the monsters hitting harder"] : []), ...(r.slow ? ["slow healing"] : [])];
  if (how.length) out.push(`You played with ${and(how)}.`);
  return out;
}

// What is cut into the stone. The words go by how it ended.
const LAST = { RAT: "It was only a rat", KOBOLD: "Beaten by something small", SNAKE: "Should have looked down", ORC: "Hit hard, but not first", ZOMBIE: "The dead do not tire", BUGBEAR: "It was bigger", HELLHOUND: "Good dog", WRAITH: "The Deep wanted it back",
  DRAGON: "Let sleeping dragons lie", GHOST: "The dead wanted company", GHOUL: "Good to the last bite", "RAT KING": "Long live the king", SERPENT: "Bitten once", CHIEFTAIN: "Did not bow", WARLORD: "Lost the war", LICH: "One more for the collection", TROLL: "Should have paid the toll" };
const epitaph = (r) => (r.got && r.depth === 1 ? "Saw the daylight" : r.got && r.dungeon === DEEP ? "Held it, for a while" : LAST[r.E.monsters[r.killer].name]);

// ---------------------------------------------------------------- dots
// Many squares of one colour as one path: rows of runs.
function dots(cells, w, dx, dy, cls, fill) {         // cells: a Set of y * w + x
  let d = "";
  for (const n of cells) {
    if (n % w && cells.has(n - 1)) continue;
    let e = n + 1;
    while (e % w && cells.has(e)) e++;
    d += `M${n % w * dx} ${Math.floor(n / w) * dy}h${(e - n) * dx}v${dy}h${(n - e) * dx}z`;
  }
  return s("path", { d, ...(cls ? { class: cls } : {}), ...(fill ? { fill } : {}) });
}
const CROSS = ".#.###.#..#..#.";                      // where the hero fell: a cross in place of the @
// A floor in the game's own letters: 4 dots by 6 a letter, a dot 12 wide and 14 tall as on a television.
export function letters(r, cells, cls, extra = {}) {        // cells: [x, y, letter, class]
  const w = W * 4, by = new Map();
  for (const [x, y, c, k] of cells) {
    const g = c === "\u2020" ? CROSS : r.E.font[c], set = by.get(k) || by.set(k, new Set()).get(k);
    [...g].forEach((v, i) => { if (v === "#") set.add((y * 6 + Math.floor(i / 3)) * w + x * 4 + i % 3); });
  }
  const g = s("svg", { viewBox: `-24 -20 ${w * 12 + 36} ${H * 84 + 26}`, class: cls, ...extra });
  for (const [k, set] of by) g.append(dots(set, w, 12, 14, k));
  return g;
}
export const GLYPH = { 1: ".", 2: "#", 3: "-", 4: "|", 5: "+", 6: ">", 7: "<" };
export const THING = { [GOLD]: "$", [POTION]: "!", [SWORD]: ")", [ARMOUR]: "[", [PRIZE]: "*" };
function knew(f, lit, seen) {                        // had the hero seen the tile at x, y?
  const walked = new Set(seen.map(String));
  return (x, y) => {
    const n = f.room[y][x], t = f.tiles[y][x];
    if (n < 6) return lit.includes(n) || (t === DOOR && [[0, 1], [1, 0], [0, -1], [-1, 0]].some(([a, b]) => walked.has(`${x + a},${y + b}`)));
    return walked.has(`${x},${y}`);
  };
}
export function fallen(r) {                                 // the floor as the hero knew it, and the rest of it, which a button shows
  const f = here(r), cells = [], known = knew(f, r.lit, r.seen);
  const lay = lying(r), over = new Map([[r.at.join(), ["\u2020", "me"]], [r.killerAt.join(), [r.E.monsters[r.killer].letter, "foe"]]]);
  for (const v of lay) if (!over.has(v.at.join())) over.set(v.at.join(), [THING[v.t], v.dark ? "dark thing" : "thing"]);
  if (!r.got) for (const m of f.monsters) if (!r.lit.includes(m.room) && !over.has(`${m.x},${m.y}`)) over.set(`${m.x},${m.y}`, [r.E.monsters[m.kind].letter, "dark beast"]);
  f.tiles.forEach((row, y) => row.forEach((t, x) => {
    const o = over.get(`${x},${y}`);
    if (o) cells.push([x, y, ...o]);
    else if (t !== ROCK) cells.push([x, y, GLYPH[t] || ".", known(x, y) ? "seen" : "dark"]);
  }));
  return letters(r, cells, `floor heat${heat(r, r.dungeon, r.depth)}`, { role: "img", "aria-label": `Floor ${r.depth} of ${place(r)}. A cross marks where the hero fell, with ${the(r, r.killer)} beside it.` });
}
export function plain(r, { f, lit, seen }) {                // another floor of the place, small
  const cells = [], over = new Map(missed(r, f, lit).map((v) => [v.at.join(), [THING[v.t], "dark thing"]])), known = knew(f, lit, seen);
  if (slept(r, f)) for (const m of f.monsters) if (!lit.includes(m.room) && !over.has(`${m.x},${m.y}`)) over.set(`${m.x},${m.y}`, [r.E.monsters[m.kind].letter, "dark beast"]);
  f.tiles.forEach((row, y) => row.forEach((t, x) => {
    const o = over.get(`${x},${y}`), c = t === PRIZE ? "*" : GLYPH[t] || ".", k = known(x, y);
    if (o) cells.push([x, y, ...o]); else if (t !== ROCK) cells.push([x, y, c, k ? (t === STAIRS || t === UP || t === PRIZE ? "thing" : "seen") : "dark"]);
  }));
  return letters(r, cells, `floor heat${heat(r, f.dungeon, f.depth)}`, { "aria-hidden": "true" });
}

// The chart of the land from the game, a colour for each region, a flag on each dungeon conquered, and a cross on the one that was the last.
export function chart(r) {
  const sets = [new Set(), new Set(), new Set()], left = new Set();
  r.E.chart.forEach((hex, y) => [...hex].forEach((c, i) => { const v = parseInt(c, 16); for (let b = 0; b < 4; b++) if (v >> (3 - b) & 1) left.add(y * 96 + i * 4 + b); }));
  for (const n of left) {                          // each hill or tree whole, in the colour of the land its middle is in
    const shape = [n];
    left.delete(n);
    for (const m of shape) for (const d of [-97, -96, -95, -1, 1, 95, 96, 97]) if (left.has(m + d) && Math.abs((m + d) % 96 - m % 96) < 2) { left.delete(m + d); shape.push(m + d); }
    const xs = shape.map((m) => m % 96), mid = (Math.min(...xs) + Math.max(...xs)) / 2;
    for (const m of shape) { const x = shape.length > 40 ? m % 96 : mid; sets[x < 37 ? 0 : x < 62 ? 1 : 2].add(m); }
  }
  const flags = new Set(), cross = new Set(), hole = new Set();
  r.E.sites.forEach(([x, y], n) => { if (r.world >> n & 1) r.E.flag.forEach((row, j) => [...row].forEach((c, i) => { if (c === "#") flags.add((y - 6 + j) * 96 + x + 1 + i); })); });
  if (r.dead) {
    const [x, y] = r.E.sites[r.dungeon];
    for (let j = -4; j <= 4; j++) for (let i = -3; i <= 3; i++) hole.add((y + j) * 96 + x + i);
    [...CROSS].forEach((c, i) => { if (c === "#") cross.add((y - 3 + Math.floor(i / 3)) * 96 + x - 1 + i % 3); });
    cross.add((y + 2) * 96 + x); cross.add((y + 3) * 96 + x);
    for (const set of sets) for (const n of hole) set.delete(n);
  }
  const g = s("svg", { viewBox: "0 0 1152 756", class: "chart", role: "img", "aria-label": `The land, from the Green Vale to the Phosphor Deep. ${r.shards ? `Flags on ${and(r.E.sites.flatMap((_, n) => (r.world >> n & 1 ? [place(r, n)] : [])))}.` : "No dungeon conquered."}${r.dead ? ` A cross on ${place(r)}.` : ""}` });
  sets.forEach((set, i) => g.append(dots(set, 96, 12, 14, "land" + i)));
  g.append(dots(flags, 96, 12, 14, "flag"), dots(cross, 96, 12, 14, "me"));
  return g;
}

// ---------------------------------------------------------------- the picture on the front
const PW = 112, PH = 76;
const noise = (x, y) => { let n = Math.imul(x * 374761393 + y * 668265263 | 0, 1274126177); n ^= n >>> 13; return (Math.imul(n, 1103515245) >>> 16 & 255) / 255; };
const GLOW = [["#123a1c", "#1f6b30", "#6fd26f"], ["#3d2a0c", "#7a5719", "#e0b252"], ["#3f1410", "#8a2c22", "#e8685a"]];
const HILLS = [["..##..", ".####.", "######", "######", ".####.", "..##.."], ["...######...", ".##########.", "############", "############"], ["....#....", "...##....", "...####..", "..#####..", ".#######.", ".########", "#########"]];
// A headstone for the dead, the way out into the daylight for a winner, and a camp by the road for the rest.
export function scene(r) {
  const g = Array.from({ length: PH }, () => Array(PW).fill("#05070a")), h = heat(r, r.dungeon, r.dead ? r.depth : 1), glow = r.won ? ["#5c3a12", "#b5651d", "#ffd98a"] : GLOW[h], land = 62;
  const put = (x, y, c) => { if (x >= 0 && x < PW && y >= 0 && y < PH) g[y][x] = c; };
  const stamp = (rows, x, y, c) => rows.forEach((row, j) => [...row].forEach((v, i) => { if (v === "#") put(x + i, y + j, typeof c === "function" ? c(i, j) : c); }));
  const glyph = (c, x, y, k, col) => [...(r.E.font[c])].forEach((v, i) => { if (v === "#") for (let a2 = 0; a2 < k; a2++) for (let b = 0; b < k; b++) put(x + i % 3 * k + a2, y + Math.floor(i / 3) * k + b, col); });
  for (let y = 0; y < land; y++) for (let x = 0; x < PW; x++) {
    const up = (y - 26) / (land - 26);               // the light comes up out of the ground
    if (r.won) { const d = Math.hypot(x - 56, (y - 40) * 1.1), ray = Math.cos(Math.atan2(y - 40, x - 56) * 16) > .35; put(x, y, d < 44 && noise(x, y) > d / 60 ? "#8a4a16" : ray && noise(x, y) > d / 90 ? "#5c3a12" : y > 34 ? "#2a1a10" : "#120d14"); } else if (up > 0 && noise(x, y) < up * up * .75) put(x, y, glow[0]);
    else if (y < 40 && noise(x + 7, y + 3) > .988) put(x, y, noise(y, x) > .5 ? "#cfd8d0" : "#66706a");
  }
  for (let i = 0; i < 9; i++) { const shape = HILLS[h], x = i * 13 - 3 + Math.floor(noise(i, 9) * 6); stamp(shape, x, land - shape.length - Math.floor(noise(i, 5) * 2), glow[0]); for (let y = land - 3; y < land; y++) for (let k = 0; k < 13; k++) put(x + k, y, glow[0]); }
  for (let y = land; y < PH; y++) for (let x = 0; x < PW; x++) put(x, y, y === land || noise(x, y) > .9 - (y === land + 1 ? .4 : 0) ? glow[1] : noise(x, y) > .5 ? "#0d120e" : glow[0]);
  const L = 28, R = 83, T = 6, B = land + 3, edge = (y) => Math.max(0, [16, 12, 9, 7, 5, 4, 3, 2, 2, 1, 1][y - T] ?? 0);     // the stone, or the arch, with its shoulders
  for (let y = T; y <= B; y++) for (let x = L + edge(y); x <= R - edge(y); x++) {
    const l = x - L - edge(y), e = R - edge(y) - x, v = noise(x, y);
    if (r.won) put(x, y, l < 3 || e < 3 || y < T + 3 ? (v > .5 ? "#6b5a48" : "#574838") : v > .8 ? "#ffe9b0" : "#ffdf96");
    else if (r.dead) put(x, y, l < 2 || y < T + 2 ? "#b9c4bb" : e < 3 ? "#4d5850" : v > .93 ? "#6f7b72" : v < .05 ? "#98a59b" : "#828f85");
    else put(x, y, l < 2 || e < 2 || y < T + 2 || y > B - 2 ? "#5d3b1c" : (y - T) % 11 === 10 ? "#7d5429" : v > .9 ? "#8d6233" : "#9a6d3b");
  }
  if (r.dead) [[36, 58], [35, 59], [35, 60], [36, 61], [37, 62], [76, 12], [77, 13], [77, 14], [78, 15], [77, 16]].forEach(([x, y]) => put(x, y, "#4d5850"));
  for (let x = 0; x < PW; x++) { const n = noise(x, 77), t = n > .55 ? 1 + Math.floor(n * 3) : 0; for (let k = 0; k < t; k++) put(x, B + 1 - k, glow[1]); }
  if (r.dead) { glyph(r.E.monsters[r.killer].letter, 93, land - 14, 3, glow[2]); [96, 100].forEach((x) => put(x, land + 2, "#05070a")); } else { glyph("@", 93, land - 14, 3, "#f3f6f0"); if (r.won) glyph("*", 95, land - 27, 2, "#ffffff"); }
  for (let i = 0; i < r.shards; i++) { const x = 3 + i % 3 * 8, y = land + 1 - Math.floor(i / 3) * 9; stamp([".#.", "###", ".#."], x + 1, y - 3, "#ffffff"); put(x + 2, y - 2, glow[2]); }
  const by = new Map();
  g.forEach((row, y) => row.forEach((c, x) => (by.get(c) || by.set(c, new Set()).get(c)).add(y * PW + x)));
  const svg = s("svg", { viewBox: `0 0 ${PW * 12} ${PH * 12}`, preserveAspectRatio: "xMidYMid slice", "aria-hidden": "true" });
  for (const [c, set] of by) svg.append(dots(set, PW, 12, 12, "", c));
  return svg;
}

// ---------------------------------------------------------------- the sheets
function pass(r) {
  const box = el("section", "", "sheet pass"), n = r.shards;
  box.append(el("h2", r.dead ? "The way back" : "Your password"), el("p", r.password, "code"),
    el("p", `Choose CONTINUE on the title and put this in. You are on the map with ${some(n, "shard")}, ${hurt(r.hero.hpmax)}, attack ${r.hero.atk}, defence ${r.hero.dfn} and ${count(r.hero.gold)} gold${r.dead ? `, as you were before you went into ${place(r)}` : ""}.`));
  return box;
}
function ground(r) {
  const box = el("section", "", "sheet ground"), svg = fallen(r), b = make("button", { type: "button", className: "btn" }), row = el("div", "", "tools"), hidden = svg.querySelector(".dark");
  const show = (on) => { svg.classList.toggle("whole", on); b.setAttribute("aria-pressed", on); b.textContent = on ? "Only what you saw" : "Show the whole floor"; };
  b.onclick = () => show(!svg.classList.contains("whole"));
  show(false);
  box.append(el("h2", "Where you fell"), el("p", `Floor ${r.depth} of ${place(r)}, as far as you had seen it. The cross is you. The ${r.E.monsters[r.killer].letter} is ${the(r, r.killer)}.`), svg);
  if (hidden) { row.append(b, el("p", r.dungeon === DEEP ? "What you missed, and what was asleep there. The Deep is new every time, so this gives nothing away." : "What you missed, and what was asleep there. This place never changes, so leave it if you would rather find out for yourself.", "small")); box.append(row); }
  return box;
}
function walked(r) {                                 // every floor of the last place, as it had been seen
  if (!r.floors.length || (r.dead && r.floors.length === 1)) return null;           // (the one they fell on is drawn already)
  const box = el("section", "", "sheet walked"), list = el("ol"), b = make("button", { type: "button", className: "btn" }), row = el("div", "", "tools"), made = r.dungeon === DEEP;
  r.floors.forEach((f, i) => {
    const end = r.dead && f.depth === r.depth, li = el("li", "", end ? "end" : ""), n = r.walked[i].lit.length, svg = end ? fallen(r) : plain(r, { f, ...r.walked[i] });
    if (end) { svg.removeAttribute("role"); svg.removeAttribute("aria-label"); svg.setAttribute("aria-hidden", "true"); }
    li.append(svg, el("span", `Floor ${f.depth}${end ? ": you fell here" : made && f.depth === 8 ? ": the dragon's" : f.depth === r.E.dungeons[r.dungeon].floors ? (made ? ": the Phosphor's" : ": the shard's") : ""}`), el("span", n === 6 ? "Every room seen" : `${first(word(n))} of six rooms seen`));
    list.append(li);
  });
  const show = (on) => { list.classList.toggle("whole", on); b.setAttribute("aria-pressed", on); b.textContent = on ? "Only what you saw" : "Show the whole floors"; };
  b.onclick = () => show(!list.classList.contains("whole"));
  show(false);
  box.append(el("h2", r.dead ? "The way you came" : `Your way through ${place(r)}`), el("p", `${first(place(r))}, as you had seen it when you ${r.dead ? "fell" : "came out"}.${made ? ` The Deep is laid out afresh each time somebody goes in, so ${r.deepest === 1 ? "this floor was" : `these ${word(r.deepest)} floors were`} yours, and nobody will walk them again.` : ""}`), list);
  if (list.querySelector(".dark")) { row.append(b, el("p", made ? "The rooms you passed by, what lay in them, and what was asleep there." : "The rooms you passed by, what lay in them, and what was asleep there. This place never changes, so leave it if you would rather find out for yourself.", "small")); box.append(row); }
  return box;
}
function road(r) {
  const box = el("section", "", "sheet road"), rows = [...r.done.map((v) => ({ ...v, end: "Conquered" })), ...(r.state === "map" ? [] : [{ dungeon: r.dungeon, turns: r.turns, low: r.dead ? null : r.low, end: r.dead ? `Fell on floor ${r.depth}` : "Won" }])], top = Math.max(...rows.map((v) => v.turns), 1);
  const before = [0, 1, 2, 3, 4, 5].filter((n) => r.world >> n & 1 && !r.done.some((v) => v.dungeon === n)), t = el("ol", "", "legs");
  rows.forEach((v) => {
    const li = el("li", "", `heat${heat(r, v.dungeon, 9)}`), bar = el("i");
    bar.style.width = `${Math.max(1, 100 * v.turns / top)}%`;
    li.append(el("b", bare(r, v.dungeon)), el("span", v.end + (v.low === null ? "" : `. Closest call: ${hurt(v.low)}`)), bar, el("em", `${count(v.turns)} turns`));
    t.append(li);
  });
  box.append(el("h2", "The road"), chart(r));
  if (before.length) box.append(el("p", `Conquered before your last password: ${and(before.map((n) => place(r, n)))}.`));
  if (rows.length) box.append(t);
  return box;
}
function killed(r) {
  const n = r.kills.reduce((a2, b) => a2 + b, 0), won = r.done.map((v) => r.E.dungeons[v.dungeon].guard).concat(r.guard && r.state !== "map" ? [r.E.dungeons[r.dungeon].guard] : []), box = el("section", "", "sheet killed"), list = el("ul");
  if (!n && !won.length) return null;
  r.kills.forEach((v, i) => {
    if (!v) return;
    const k = r.E.kinds[i], li = el("li"), tally = el("span", Array(v).fill(r.E.monsters[k].letter).join(" "), "tally");
    tally.setAttribute("aria-hidden", "true");
    li.append(el("b", `${first(beast(r, k))}${v === 1 ? "" : "s"}`), el("em", v === 255 ? "255 or more" : count(v)), tally);
    list.append(li);
  });
  box.append(el("h2", "What you killed"), ...(won.length ? [el("p", `${first(and(won.map((k) => the(r, k))))}${n ? `, and ${count(n)} more${r.began ? " since your last password" : ""}` : ""}.`)] : []), list);
  return box;
}

function draw(root, r, o) {
  const front = el("section", "", `front ${r.state}`), face = el("div", "", "face"), h = el("h1"), none = r.dead ? "Here lies a hero" : r.won ? "A hero came home" : "A hero on the road";
  const name = make("input", { value: o.name, maxLength: o.most, placeholder: "Name your hero", autocomplete: "off", spellcheck: false });
  name.setAttribute("aria-label", "The hero's name");
  name.oninput = () => { h.querySelector(".printed").textContent = name.value.trim() || none; o.rename(name.value); };
  h.append(name, el("span", o.name || none, "printed"));
  const stat = `HP ${r.hpmax}  )${r.atk}  [${r.dfn}  *${r.shards}  $${count(r.gold)}`;
  if (r.dead) face.append(el("p", "Rest in peace", "over"), h, el("p", `Killed by ${the(r, r.killer)}`, "by"), el("p", `Floor ${r.depth}, ${bare(r, r.dungeon)}`), el("p", stat, "stat"), el("p", epitaph(r), "last"));
  else if (r.won) face.append(el("p", "Out of the Deep", "over"), h, el("p", "with the Phosphor", "by"), el("p", "into the daylight"), el("p", stat, "stat"));
  else face.append(el("p", "On the road", "over"), h, el("p", `with ${some(r.shards, "shard")}`, "by"), el("p", r.deepest ? `out of ${place(r)}` : "back with a password"), el("p", stat, "stat"));
  front.append(scene(r), face);
  const went = el("section", "", "sheet went"), told = el("ul", "", "story");
  told.append(...story(r).map((t) => el("li", t)));
  went.append(el("h2", "How it went"), told);
  const more = el("p", "", "again"), link = make("a", { href: "https://phosphor-deep.retroverse.studio/", textContent: "Play Phosphor Deep" });
  more.append(link);
  root.replaceChildren(...[front, r.state === "map" ? pass(r) : null, went, r.dead ? ground(r) : null, walked(r), r.dead && r.password ? pass(r) : null, road(r), killed(r), more].filter(Boolean));
}

const deepness = (r) => (r.won ? 1000 : 0) + r.shards * 20 + (r.dead ? r.depth : 0);
export default {
  id: "phosphor-deep", name: "Phosphor Deep", yours: "Your heroes",
  parse, key, title, draw,
  line: (r) => `${r.dead ? `Killed by ${a(r, r.killer)} on floor ${r.depth} of ${place(r)}${r.got ? `, with ${prize(r)}` : ""}` : r.won ? "Out of the Deep with the Phosphor" : r.deepest ? `On the road, out of ${place(r)}` : "Back on the road with a password"}. ${first(some(r.shards, "shard"))}, ${count(r.gold)} gold`,
  sorts: [{ key: "far", label: "Furthest", get: (r) => -deepness(r) }, { key: "gold", label: "Most gold", get: (r) => -r.gold }],
  filters: [{ key: "end", label: "Ending", get: (r) => ({ dead: "Fell", won: "Came home", map: "On the road" })[r.state] }, { key: "place", label: "Last place", get: (r) => (r.deepest ? bare(r, r.dungeon) : "None yet") }],
  bests(all) {
    const over = all.filter((v) => v.report.state !== "map"), home = all.filter((v) => v.report.won), rich = all.reduce((m, v) => (v.report.gold > m.report.gold ? v : m)), by = new Map(), out = [];
    out.push(["Home with the Phosphor", `${home.length} of ${over.length}`, ""], ["Most gold", count(rich.report.gold), rich.name]);
    over.filter((v) => v.report.dead).forEach((v) => { const n = first(beast(v.report, v.report.killer)); by.set(n, (by.get(n) || 0) + 1); });
    const worst = [...by].sort((x, y) => y[1] - x[1])[0];
    if (worst) out.push(["Killed most often by", worst[0], worst[1] === 1 ? "once" : `${worst[1]} times`]);
    return out;
  },
};
