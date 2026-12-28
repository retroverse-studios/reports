// Please Go On's report: a closed case as a file, in the look of its year.
import { parse, key, SENTENCE, TRUST, TOGETHER } from "./link.js";
import { el, s, text, table, and } from "../draw.js";

const make = (tag, props) => Object.assign(document.createElement(tag), props);
const LOW = { of: 1, on: 1, the: 1, and: 1, a: 1 };
const proper = (t) => t.toLowerCase().replace(/[a-z]+/g, (m, i) => ((i && LOW[m]) || t[i - 1] === "'" ? m : m[0].toUpperCase() + m.slice(1))).replaceAll("'", "\u2019");
const NUMBERS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"];
const say = (n) => (n <= 10 ? NUMBERS[n] : String(n)), some = (n, one, many) => `${say(n)} ${n === 1 ? one : many || one + "s"}`, up1 = (t) => t[0].toUpperCase() + t.slice(1);
const HOUSE = ["dark-light", "one-passenger-short", "night-operator", "signs-of-life"], which = (r) => HOUSE.indexOf(r.book.id);
const title = (r) => proper(r.book.title), name = (r, i) => proper(r.book.witnesses[i].name), who = (r, i) => name(r, i).replace(/^The /, "the "), Who = (r, i) => up1(who(r, i));

// What each fact is, in a few words, and the account it goes against. The first one named is the one told.
const FACTS = {
  nell_confessed: ["She changes her story", "nell_asleep"], tom_confessed: ["He owns up"], nell_slipped: ["A slip"], neat_hand: ["A hand that does not match"], nell_asleep: ["Her account"], fenwick_open: ["He opens the records"],
  vance_confessed: ["She changes her story", "vance_alone"], danny_told: ["He tells what he heard"], vance_slipped: ["A slip"], vance_alone: ["Her account"], gale_open: ["He opens the list"],
  hal_confessed: ["He changes his story", "hal_home"], ruth_confessed: ["She owns up"], ruth_session: ["The session was hers"], hal_cold: ["A slip"], hal_home: ["His account"],
  keeper_confessed: ["The keeper changes the story", "keeper_lied"], power_found: ["Where the power goes"], gardener_told: ["The gardener points to someone"], keeper_lied: ["The keeper's account"],
};
const fact = (v) => Object.keys(FACTS).find((f) => v.found.includes(f));

// ---------------------------------------------------------------- the words, as each year would write them
const NAMES = /\b(abel|rusk|tom|pardoe|nell|fenwick|ashby|god|gannet rock|mr|mrs|miss|board of lights|board of trade|board|merrow|kell|port ashby|vance|danny|shore|pip|gale|grey|henry|ottoline|march|christmas|friday|i)\b/g;
export function cased(t, house) {           // the 1871 and 1909 files are in small letters. The others keep the television's capitals
  if (house > 1) return t;
  return t.toLowerCase().replace(NAMES, (m) => m.replace(/\b(?!of\b)[a-z]/g, (c) => c.toUpperCase()))
    .replace(/(^|[^.][.!?] (?:\.\.\. )?|[^.][.!?]' |^\.\.\. )('?)([a-z])/g, (_, a, q, c) => a + q + c.toUpperCase()).replace(/ '([a-z])/g, (_, c) => ` '${c.toUpperCase()}`).replace(/(^| )'/g, "$1\u2018").replace(/'/g, "\u2019");
}
const ASKS = /^(WHO|WHAT|WHERE|WHEN|WHY|HOW|IS|ARE|WAS|WERE|DID)\b/;
const question = (r, words) => { const t = words.join(" "); return r.signs ? t : cased(t, which(r)) + (ASKS.test(t) || (words.length === 1 && !/^(SORRY|YES|NO|NOT|PRIVATE)$/.test(t)) ? "?" : "."); };

function put(r, node, t) {                  // text, with a book's signs drawn as the television draws them
  t.split(/(:[A-Z]+:)/).forEach((part) => {
    const rows = r.book.signs[part];
    if (!rows) { if (part) node.append(part); return; }
    const d = rows.flatMap((row, y) => [...row].map((c, x) => (c === "#" ? `M${x * 2} ${y * 2.6}h2v2.6h-2z` : ""))).join("");
    node.append(s("svg", { viewBox: "0 0 14 13", class: "sign", role: "img", "aria-label": part.replaceAll(":", "").toLowerCase() }, s("path", { d })));
  });
  return node;
}

// ---------------------------------------------------------------- how the case was asked: everything from 0 to 100
export function measures(r) {
  const learned = r.held.size - r.book.start.length, moves = r.steps.filter((v) => v.was !== v.now), rose = moves.filter((v) => v.now > v.was).length, even = r.total / r.asked.length, least = r.asked.indexOf(Math.min(...r.asked));
  const pc = (v) => Math.round(Math.min(100, Math.max(0, 100 * v)));
  const unit = r.signs ? "signs" : "words";
  return [
    { name: "Straight to it", value: pc(r.fewest / r.total), say: `You asked ${r.total}${r.more ? " or more" : ""}. The same ending can be reached in ${r.fewest}.` },
    { name: r.signs ? "Signs found" : "Words found", value: pc(learned / r.book.learn), say: `You learned ${learned} of the ${r.book.learn} ${unit} the witnesses can teach.` },
    { name: "Manner", value: moves.length ? pc(rose / moves.length) : 50, say: moves.length ? `Of the ${some(moves.length, "time")} trust moved, it went up ${rose === moves.length ? "every time" : rose ? say(rose) : "never"}.` : "Nobody's trust in you moved." },
    { name: "Everyone heard", value: pc(r.asked[least] / even), say: r.asked[least] ? `${Who(r, least)} was asked least: ${say(r.asked[least])} of the ${r.total}.` : `You never asked ${who(r, least)} anything.` },
    { name: "To the bottom", value: pc(r.flags.size / r.book.flags.length), say: `You had ${r.flags.size} of the ${r.book.flags.length} facts of the case out of them.` },
  ];
}
function manner(r) {
  const [direct, words, kind, all, deep] = measures(r).map((m) => m.value);
  if (direct >= 70) return ["Straight to the point", "Hardly a question wasted."];
  if (words >= 90 && deep >= 90) return ["No stone unturned", "You went on asking until there was little left to learn."];
  if (kind >= 80) return ["A kind listener", "People told you things because you let them."];
  if (all >= 70) return ["Hears everyone out", "Nobody was left waiting in the corridor."];
  return ["The long way round", "You got there, by a road of your own."];
}
export function story(r) {
  const keys = r.steps.filter((v) => v.key).length, out = [`${up1(some(r.steps.length, "question"))} changed something, and ${keys === r.steps.length ? "the case needed all of them" : `the case could not have closed without ${say(keys)} of them`}.`];
  if (r.gaps && !r.more) {
    const long = r.steps.reduce((a, v) => (v.gap > a.gap ? v : a));
    if (long.gap >= 5) {
      const how = long.ending ? "you closed the case" : fact(long) ? `${who(r, long.w)} told you something` : long.taught.length ? `a new ${r.signs ? "sign" : "word"} turned up` : long.act ? "the case moved on" : `${who(r, long.w)}\u2019s trust in you moved`;
      out.push(`Your longest stretch without news was ${long.gap} questions. Then, at question ${long.at}, ${how}.`);
    }
  }
  const f = r.steps.find((v) => fact(v) && FACTS[fact(v)][1] && r.steps.some((x) => x.found.includes(FACTS[fact(v)][1])));
  if (f) out.push(`${Who(r, f.w)} told you one thing${r.gaps ? ` at question ${r.steps.find((x) => x.found.includes(FACTS[fact(f)][1])).at}` : ""} and another${r.gaps ? ` at question ${f.at}` : " later"}.`);
  return out;
}

// ---------------------------------------------------------------- the charts
function radar(r) {
  const m = measures(r), W = 440, H = 340, X = W / 2, Y = 188, R = 116, at = (i, v) => { const a = -Math.PI / 2 + (i * 2 * Math.PI) / m.length; return [X + Math.cos(a) * R * v, Y + Math.sin(a) * R * v]; };
  const ring = (v) => m.map((_, i) => at(i, v).map((n) => n.toFixed(1)).join(",")).join(" "), g = s("svg", { viewBox: `0 0 ${W} ${H}`, class: "radar", role: "img", "aria-label": m.map((x) => `${x.name} ${x.value}`).join(", ") });
  for (const v of [.25, .5, .75, 1]) g.append(s("polygon", { points: ring(v), class: v === 1 ? "rim" : "ring" }));
  m.forEach((_, i) => { const [x, y] = at(i, 1); g.append(s("line", { x1: X, y1: Y, x2: x, y2: y, class: "ring" })); });
  g.append(s("polygon", { points: m.map((x, i) => at(i, x.value / 100).join(",")).join(" "), class: "shape" }));
  m.forEach((x, i) => {
    const [px, py] = at(i, x.value / 100), [lx, ly] = at(i, i === 1 || i === 4 ? 1.06 : 1.17), side = Math.abs(lx - X) < 5 ? "middle" : lx > X ? "start" : "end", dot = s("circle", { cx: px, cy: py, r: 5, class: "dot" });
    dot.append(s("title", {}, `${x.name}: ${x.value} of 100. ${x.say}`));
    const dy = side === "middle" ? -14 : i === 1 || i === 4 ? -24 : 10;
    g.append(dot, text(lx, ly + dy, x.name, { "text-anchor": side, class: "strong" }), text(lx, ly + dy + 18, x.value, { "text-anchor": side }));
  });
  return g;
}

const what = (v, r) => (v.ending ? "Case closed" : fact(v) ? FACTS[fact(v)][0] : v.act ? "The case moves on" : v.taught.length ? (v.taught.length === 1 ? "A new " : "New ") + (r.signs ? "sign" : "word") + (v.taught.length === 1 ? "" : "s") : v.now > v.was ? "More trust" : "Less trust");
function lanes(root, r) {                   // each witness's trust, question by question, with the turning points on it
  const box = root.querySelector(".lanes"), say = root.querySelector(".say"), W = Math.max(290, box.clientWidth || 640), narrow = W < 520, L = narrow ? 8 : 128, R = 14, H = narrow ? 86 : 66, T = narrow ? 24 : 8, last = r.steps.at(-1).at;
  const x = (n) => L + ((W - L - R) * n) / last, y = (k, v) => k * H + T + (H - T - 14) * (1 - v / 7), tall = r.book.witnesses.length * H;
  const g = s("svg", { viewBox: `0 0 ${W} ${tall + 24}`, class: "chart", role: "img", "aria-label": "How far each witness trusted you, question by question. The statements below have the same turning points." });
  r.book.witnesses.forEach((w, k) => {
    for (const v of [0, 7]) g.append(s("line", { x1: L, x2: W - R, y1: y(k, v), y2: y(k, v), class: "ring" }));
    if (narrow) g.append(text(0, k * H + 16, Who(r, k), { class: "strong" }), text(W - R, k * H + 16, some(r.asked[k], "question"), { "text-anchor": "end" }));
    else g.append(text(0, y(k, 3.5) - 2, Who(r, k), { class: "strong" }), text(0, y(k, 3.5) + 16, some(r.asked[k], "question")));
    let d = `M${x(0)} ${y(k, w.trust)}`;
    r.steps.forEach((v) => { if (v.w === k) d += `H${x(v.at).toFixed(1)}V${y(k, v.now).toFixed(1)}`; });
    g.append(s("path", { d: d + `H${x(last)}`, class: "line" }));
  });
  const marks = [...r.steps].sort((a, b) => a.key - b.key).map((v) => {
    const c = s("circle", { cx: x(v.at), cy: y(v.w, v.now), r: v.key ? 6 : 4.5, class: v.key ? "dot" : "dot open" });
    g.append(c);
    return [v, c];
  });
  const mid = Math.round(last / 2);
  for (const n of narrow ? [0, last] : [0, mid, last]) g.append(text(x(n), tall + 14, n, { "text-anchor": n === 0 ? "start" : n === last ? "end" : "middle" }));
  g.append(text(x(0) + 16, tall + 14, r.gaps ? "questions asked" : "turning points"));
  const rest = "Point at a dot, or touch it, to see what it was.", tell = (v) => { say.replaceChildren(); if (!v) { say.textContent = rest; return; } put(r, say, `${r.gaps ? `Question ${v.at}` : `Turning point ${v.at}`}, to ${who(r, v.w)}: ${v.words ? question(r, v.words) + " " : ""}`); say.append(el("b", what(v, r) + (v.key ? ", and needed" : ""))); };
  g.addEventListener("pointermove", (e) => {
    const b = g.getBoundingClientRect(), px = ((e.clientX - b.left) * W) / b.width, py = ((e.clientY - b.top) * W) / b.width;
    let near = null;
    marks.forEach(([v, c]) => { const d = Math.hypot(c.getAttribute("cx") - px, c.getAttribute("cy") - py); if (d < 26 && (!near || d < near[0])) near = [d, v, c]; });
    marks.forEach(([, c]) => c.classList.toggle("on", !!near && near[2] === c));
    tell(near && near[1]);
  });
  tell(null);
  box.replaceChildren(g);
}

// ---------------------------------------------------------------- the file
function statement(r, v) {
  const li = el("li", "", v.key ? "turn key" : "turn"), h = which(r), num = el("span", String(v.at), "at"), body = el("div", "", "body"), notes = el("p", "", "notes");
  li.id = `q${v.at}`;
  if (v.kind === TRUST || v.kind === TOGETHER) {
    li.classList.add("quiet");
    const p = el("p"), better = v.now > v.was, them = who(r, v.w);
    if (v.kind === TRUST) { put(r, p, r.signs ? v.word : `\u201c${cased(v.word, h)}\u201d`); p.append(better ? ` put ${them} a little more at ease.` : ` made ${them} close up a little.`); } else p.textContent = v.now === v.was ? `${up1(them)}\u2019s trust in you moved, and came back to where it was.` : `Over a few questions ${them} came to trust you ${better ? "more" : "less"}.`;
    if (v.key) p.append(el("span", "Needed", "tag"));
    body.append(p);
  } else {
    body.append(put(r, el("p", "", "you"), v.words ? question(r, v.words) : `(You asked about ${cased(v.rule.key.filter((x) => r.held.has(x))[0], h)}.)`), put(r, el("p", "", "reply"), cased(v.reply, h)));
    const f = fact(v), against = f && FACTS[f][1] && r.steps.find((x) => x.found.includes(FACTS[f][1]) && x !== v);
    if (f || v.ending) notes.append(el("b", v.ending ? "The case is closed" : FACTS[f][0]));
    if (v.taught.length) { const t = el("span", `New ${r.signs ? "sign" : "word"}${v.taught.length === 1 ? "" : "s"}: `); put(r, t, v.taught.map((x) => cased(x, h)).join(r.signs ? " " : ", ")); notes.append(t); }
    if (v.act) notes.append(el("span", up1(r.book.acts[v.act - 1].toLowerCase()).replace(/: ./, (m) => m.toUpperCase())));
    if (v.now !== v.was) notes.append(el("span", v.now > v.was ? "Trusts you more" : "Trusts you less"));
    if (against) { const q = el("blockquote", "", "before"); q.append(el("span", r.gaps ? `At question ${against.at}: ` : "Before that: ")); put(r, q, r.signs ? against.reply : `\u201c${cased(against.reply, h)}\u201d`); body.append(q); }
  }
  if (v.key && v.kind !== TRUST && v.kind !== TOGETHER) notes.append(el("span", "Needed", "tag"));
  if (notes.childNodes.length) body.append(notes);
  li.append(num, body);
  return li;
}

function draw(root, r, o) {
  root.classList.add("year-" + r.book.year);
  const last = r.steps.at(-1), h = which(r), sheet = (cls, head) => { const x = el("section", "", "sheet " + cls); if (head) x.append(el("h2", head)); return x; };
  const front = sheet("cover"), h1 = el("h1"), name = make("input", { value: o.name, maxLength: o.most, placeholder: "Name this case", autocomplete: "off", spellcheck: false });
  name.setAttribute("aria-label", "The case's name");
  name.oninput = () => { root.querySelectorAll(".printed").forEach((e) => { e.textContent = name.value.trim() || title(r); }); front.classList.toggle("bare", !name.value.trim()); o.rename(name.value); };
  front.classList.toggle("bare", !o.name);
  h1.append(name, el("span", o.name || title(r), "printed"));
  const nums = el("dl", "", "nums");
  [[r.total + (r.more ? "+" : ""), "questions asked"], [r.fewest, "the fewest it can take"], [r.steps.length, "turning points"]].forEach(([n, t]) => { const d = el("div"); d.append(el("dd", String(n)), el("dt", t)); nums.append(d); });
  front.append(el("p", `${proper(r.book.place)}, ${r.book.year}`, "place"), el("p", title(r), "over"), h1, el("p", "Case closed", "stamp"), el("h2", proper(r.end.title)), el("p", cased(r.end.text, h === 3 ? 0 : h), "outcome"), el("p", `You told ${who(r, last.w)}.`, "told"), nums);

  const how = sheet("how", "How you asked"), [kind, line] = manner(r), pair = el("div", "", "pair"), side = el("div"), list = el("dl", "", "spokes");
  measures(r).forEach((m) => { const d = el("div"); d.append(el("dt", m.name), el("dd", String(m.value), "n"), el("dd", m.say)); list.append(d); });
  side.append(el("h3", kind), el("p", line), list);
  pair.append(radar(r), side);
  how.append(pair, el("p", "Each spoke runs from 0 in the middle to 100 at the rim. Asking less and learning more pull against each other, so no case fills them all.", "small"));

  const went = sheet("went", "How the case turned"), told = el("ul", "", "story");
  told.append(...story(r).map((t) => el("li", t)));
  const legend = el("p", "", "small legend");
  legend.append(el("i", "", "k"), "a turning point the case needed", el("i", "", "k open"), "one it could have closed without", ". Each line is how far that witness trusted you: up is more.");
  went.append(told, el("div", "", "lanes"), el("p", "", "say"), legend);

  const needed = sheet("needed", "The questions that mattered"), short = el("ol");
  r.steps.filter((v) => v.key).forEach((v) => {
    const li = el("li"), a = el("a", "", "ask");
    a.href = "#" + r.code;
    a.onclick = (e) => { e.preventDefault(); document.getElementById(`q${v.at}`).scrollIntoView({ block: "center" }); };
    put(r, a, v.words ? question(r, v.words) : v.word ? (r.signs ? v.word : cased(v.word, h)) : "(A few questions.)");
    li.append(a, el("span", ` to ${who(r, v.w)}`), el("span", what(v, r), "why"));
    short.append(li);
  });
  needed.append(el("p", "Take any one of these away, and with the rest as they were the case does not close."), short);

  const said = sheet("said", "The statements"), flow = el("div");
  let now = -1, ol = null;
  r.steps.forEach((v) => {
    if (v.w !== now) { now = v.w; ol = el("ol"); const head = el("h3"); head.append(proper(r.book.witnesses[now].line)); flow.append(head, ol); }
    ol.append(statement(r, v));
  });
  said.append(el("p", `Only the questions that changed something are here${r.gaps ? ", with their places in the conversation" : ""}. ${r.total > r.steps.length ? `The other ${r.total - r.steps.length} changed nothing.` : ""}`), flow);

  const book = sheet("words", "Your notebook"), words = el("ul", "", "wordlist"), learned = r.steps.flatMap((v) => v.taught.map((w) => [w, v]));
  learned.forEach(([w, v]) => { const li = el("li"); put(r, li, cased(w, h)); li.append(el("span", Who(r, v.w))); words.append(li); });
  const left = r.book.learn - learned.length, others = Object.keys(r.book.endings).length - 1;
  book.append(el("p", `${r.signs ? "The signs" : "The words"} you learned, in order, and who taught you each.`), words, el("h3", "Still in the drawer"), el("p", `${left ? `${up1(some(left, r.signs ? "sign" : "word"))} you never learned, and ` : "You learned every one there is. There are still "}${some(others, "other way")} to close this case.`));
  const again = el("p", "", "again"), a = el("a", "Play Please Go On");
  a.href = "https://please-go-on.retroverse.studio/";
  again.append(a);
  root.replaceChildren(front, how, went, needed, said, book, again);
  lanes(root, r);
}

const direct = (r) => measures(r)[0].value;
export default {
  id: "please-go-on", name: "Please Go On", yours: "Your cases",
  parse, key, title, draw,
  resize: lanes,
  line: (r) => `${title(r)}: ${proper(r.end.title)}, in ${r.total}${r.more ? " or more" : ""} questions`,
  sorts: [{ key: "few", label: "Fewest questions", get: (r) => r.total }, { key: "words", label: "Most words found", get: (r) => -measures(r)[1].value }],
  filters: [{ key: "book", label: "Book", get: title }],
  bests(all) {
    const best = all.reduce((a, b) => (direct(b.report) > direct(a.report) ? b : a)), runs = all.map((a) => a.report), books = new Set(runs.map((r) => r.book.id));
    return [["Books closed", `${books.size} of 4`, ""], ["Endings found", `${new Set(runs.map((r) => r.book.id + r.ending)).size} of 12`, ""], ["Straightest case", `${best.report.total} questions`, `${best.name}, where ${best.report.fewest} is the fewest`]];
  },
};
