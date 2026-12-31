// Wake Diver's report: a page of a diver's log book.
import { el as make } from "../shell.js";
import { el, s, text } from "../draw.js";
import { parse, key, LEVELS } from "./link.js";
import { entries, lessons, went, deck } from "./words.js";
import { plan } from "./plan.js";

const Big = (t) => t[0].toUpperCase() + t.slice(1);
const ended = (d) => (d.cut ? "Not all told" : d.home ? "Home" : d.up ? "Came up" : "Out of air");
const title = (d) => `${d.w.name}, ${d.home ? "home" : d.up ? "a look round" : d.got ? "nearly home" : "lost"}`;
const sank = (d) => (d.w.sank ? `${Big(d.w.ship)}, sank ${d.w.sank}` : "On no list");

function air(d, marks) {                     // the tank, turn by turn
  const wide = 640, tall = 190, L = 50, B = 24, last = d.log.at(-1).turn || 1, X = (t) => L + (wide - L - 8) * t / last, Y = (a) => 8 + (tall - B - 8) * (1 - a / 255);
  const g = s("svg", { viewBox: `0 0 ${wide} ${tall}`, role: "img", "aria-label": `The air, from a full tank of 255 to ${d.air} at the end.` });
  for (const [a, t] of [[255, "full"], [127.5, "half"], [0, "empty"]]) g.append(s("path", { class: "rule", d: `M${L} ${Y(a)}H${wide - 8}` }), text(L - 5, Y(a) + 4, t, { "text-anchor": "end", class: "axis" }));
  g.append(s("path", { class: "low", d: `M${L} ${Y(64)}H${wide - 8}V${Y(0)}H${L}z` }));
  for (let t = 0, step = last > 90 ? 25 : 10; t <= last; t += step) g.append(text(X(t), tall - 7, t ? t : "turn 0", { "text-anchor": t ? "middle" : "start", class: "axis" }));
  let line = `M${X(0)} ${Y(255)}`;
  for (const m of d.log.slice(1)) line += `L${X(m.turn).toFixed(1)} ${Y(m.air).toFixed(1)}`;
  g.append(s("path", { class: "air", d: line }));
  for (const m of d.log) if (m.did === "hurt") g.append(s("path", { class: "bite", d: `M${X(m.turn) - 5} ${Y(m.air) - 5}l10 10m0-10l-10 10` }, s("title", {}, "Hurt here")));
  const now = s("circle", { r: 5, class: "you" });
  g.append(now);
  return { g, tell: (i) => { const m = d.log[i]; now.setAttribute("cx", X(m.turn)); now.setAttribute("cy", Y(m.air)); } };
}

function slip(d) {                          // what was landed, or was not
  const box = el("section", "", `sheet slip ${d.home ? "landed" : "blank"}`), dl = el("dl");
  box.append(el("h2", "Salvage slip"));
  for (const [k, v] of [["Wreck", d.w.name], ["Lying in", `${d.w.sea}, ${d.metres} metres`], ["Landed", d.home ? Big(d.w.salvage) : "Nothing"], ...(d.wreck === 5 ? [["Her trail", ["No sign of her", "Her lamp", "Her slate", "Her lamp and her slate"][d.trail]]] : [])]) { const r = el("div"); r.append(el("dt", k), el("dd", v)); dl.append(r); }
  box.append(dl, el("p", d.home ? "Received" : d.up ? "Left for another day" : d.got ? "Lost on the way up" : "Not recovered", "stamp"));
  return box;
}

function draw(root, d, o) {
  const front = el("section", "", "sheet cover"), name = make("input", "", { value: o.name, maxLength: o.most, placeholder: "Name this dive", autocomplete: "off", spellcheck: false }), h = el("h1");
  name.setAttribute("aria-label", "The dive's name");
  name.oninput = () => { root.querySelectorAll(".printed").forEach((e) => { e.textContent = name.value.trim() || title(d); }); o.rename(name.value); };
  h.append(name, el("span", o.name || title(d), "printed"));
  const form = el("dl", "", "form"), hurts = d.log.filter((m) => m.did === "hurt").length;
  for (const [k, v] of [["Wreck", d.w.name], ["Ship", sank(d)], ["Where", d.w.sea], ["Depth", `${d.metres} m`], ["Level", Big(LEVELS[d.level]) + (d.current ? ", current running" : "")], ["Turns", d.turnCount + (d.cut ? " or more" : "")], ["Air left", `${d.air} of 255`], ["Stings and bites", hurts || "None"]]) { const r = el("div"); r.append(el("dt", k), el("dd", String(v))); form.append(r); }
  front.append(el("p", "Diver's log", "mast"), h, form, el("p", ended(d), `stamp ${d.home || d.up ? "home" : "out"}`));

  const way = el("section", "", "sheet way"), decks = el("div", "", "decks"), both = [plan(d, false)], along = el("label", "", "along"), last = d.log.length - 1, slide = make("input", "", { type: "range", min: 0, max: last, value: last, step: 1 }), say = el("p", "", "say");
  if ([...d.seen].some((p) => p & 128)) both.push(plan(d, true));
  both.forEach((p, i) => { const f = el("figure"); f.append(el("figcaption", i ? "The hold" : "Main deck"), p.g); decks.append(f); });
  along.append(el("span", "Swim it again"), slide);
  const legend = el("p", "", "key"), took = new Set(d.log.map((m) => m.took).filter(Boolean)), did = new Set(d.log.map((m) => m.did));
  for (const [on, sign, t] of [[took.has("harpoon"), "h", "harpoon"], [took.has("tank"), "t", "spare tank"], [took.has("knife"), "k", "knife"], [took.has("lamp"), "l", "her lamp"], [took.has("slate"), "s", "her slate"], [took.has("salvage"), "$", d.w.salvage.replace(/^the /, "")], [did.has("hurt"), "\u00d7", "hurt"], [did.has("speared"), "\u2197", "speared something"], [did.has("cut"), "\u2307", "cut through"]]) if (on) { const e = el("span"); e.append(el("b", sign), ` ${t}`); legend.append(e); }
  way.append(el("h2", "The way you went"), el("p", `In pencil, on as much of her as you saw. The red ladder is the hatch.${d.log.some((m) => m.door) ? " A dashed line is a doorway that came out somewhere else." : ""}`, "small"), decks, along, say, legend);

  const tank = el("section", "", "sheet tank"), a = air(d), use = el("ul", "", "went"), rows = went(d), most = Math.max(1, ...rows.map((v) => v[1]));
  for (const [what, n] of rows) { const li = el("li"), bar = el("i"); bar.style.width = `${Math.max(1.5, 100 * n / most)}%`; const track = el("span", "", "track"); track.append(bar); li.append(el("span", what, "what"), track, el("span", String(n), "sum")); use.append(li); }
  tank.append(el("h2", "The air"), a.g, el("h3", "What it went on"), use, el("p", "A full tank is 255. The split between time and the rest is close, not exact.", "small"));

  const notes = el("section", "", "sheet notes"), ol = el("ol");
  for (const e of entries(d)) { const li = el("li", "", e.mark || ""); li.append(el("span", e.turn ? String(e.turn) : "", "turn"), el("span", e.text, "said"), el("span", String(e.air), "left")); ol.append(li); }
  const heads = el("p", "", "heads"); heads.append(el("span", "Turn"), el("span", ""), el("span", "Air"));
  notes.append(el("h2", "The log"), heads, ol);
  const learnt = lessons(d);
  if (learnt.length) { const next = el("div", "", "next"); next.append(el("h3", "For next time"), ...learnt.map((t) => el("p", t))); notes.append(next); }

  const again = el("p", "", "again"), link = el("a", "Play Wake Diver");
  link.href = "https://wake-diver.retroverse.studio/";
  again.append(link);
  root.replaceChildren(front, way, notes, tank, slip(d), again);
  const tell = (i) => {
    both.forEach((p) => p.tell(i)); a.tell(i);
    const m = d.log[i], what = { start: "over the side", still: "held still", cut: "cut through", hurt: "hurt", speared: "speared it", woke: "woke them", swam: m.climb ? `${m.climb} the ladder` : m.took ? `took ${m.took === "salvage" ? d.w.salvage : `the ${m.took}`}` : m.door ? "through a doorway" : `swam ${["north", "east", "south", "west"][m.way]}` }[m.did];
    say.textContent = `Turn ${m.turn}, ${deck(m.to)}: ${what}. Air ${m.air}.`;
  };
  slide.oninput = () => tell(+slide.value);
  tell(last);
}

export default {
  id: "wake-diver", name: "Wake Diver", yours: "Your dive log", keep: "This dive is in your log now.",
  parse, key, title, draw,
  line: (d) => `${d.w.name}, ${LEVELS[d.level]}: ${d.home ? `home with ${d.w.salvage}, ${d.air} air left` : d.up ? `up without the salvage, ${d.air} air left` : `out of air${d.got ? " with the salvage aboard" : ""}`}, ${d.turnCount} turns`,
  sorts: [{ key: "air", label: "Most air left", get: (d) => -d.air }, { key: "turns", label: "Fewest turns", get: (d) => d.turnCount }],
  filters: [{ key: "wreck", label: "Wreck", get: (d) => d.w.name }, { key: "end", label: "Ending", get: ended }, { key: "level", label: "Level", get: (d) => Big(LEVELS[d.level]) }],
  bests(all) {
    const home = all.filter((a) => a.report.home), out = [["Dives", String(all.length), `${home.length} home`], ["Wrecks brought home", `${new Set(home.map((a) => a.report.wreck)).size} of 6`, ""]];
    if (home.length) {
      const most = home.reduce((a, b) => (b.report.air > a.report.air ? b : a)), quick = home.reduce((a, b) => (b.report.turnCount < a.report.turnCount ? b : a));
      out.push(["Most air left", String(most.report.air), most.name], ["Fewest turns home", String(quick.report.turnCount), quick.name]);
    }
    return out;
  },
};
