// The page round every game's report: what comes after the # is opened by its
// game's own folder, and saved games are kept in the browser.
import GAMES from "./games.js";
import * as history from "./history.js";

const KEY = "game-reports", $ = (id) => document.getElementById(id);
let box = null, open = null, only = "", order = "saved", picks = {};      // open: { code, game, report, name }
try { box = window.localStorage; box.getItem(KEY); } catch { box = null; }

export function el(tag, text, props) {     // text is always text: a name may hold anything
  const e = document.createElement(tag);
  if (text) e.textContent = text;
  return Object.assign(e, props);
}
function tell(text, label, act) {
  const n = $("notice");
  n.replaceChildren(document.createTextNode(text + " "));
  if (label) n.append(el("button", label, { type: "button", className: "btn", onclick: () => { n.hidden = true; act(); } }));
  n.hidden = false;
}
const saved = () => (box ? history.read(box, KEY) : []);
const day = (t) => new Date(t).toLocaleDateString(undefined, { day: "numeric", month: "short", year: "numeric" });

const loaded = {};
async function game(code) {                 // the folder of the game a code is from, or null
  const about = Object.hasOwn(GAMES, code[0]) ? GAMES[code[0]] : null;
  if (!about) return null;
  if (!loaded[about.id]) {
    const g = (await about.load()).default;
    if (g.css) await new Promise((done) => document.head.append(el("link", "", { rel: "stylesheet", href: `games/${about.id}/${g.css}`, onload: done, onerror: done })));
    loaded[about.id] = { ...about, ...g };
  }
  return loaded[about.id];
}
async function check(code) {
  const g = await game(code), report = g && g.parse(code);
  return report ? { key: g.key(report), line: g.line(report) } : null;
}

// ---------------------------------------------------------------- a report
async function show(code) {
  let g = null, report = null;
  try { g = await game(code); report = g && g.parse(code); } catch (e) { console.error(e); tell("This report could not be loaded. Check the connection and try again.", "Try again", () => location.reload()); }
  open = report ? { code, game: g, report, name: "" } : null;
  if (!report && $("notice").hidden) tell("That link is not a whole report. Try scanning the code again.");
  if (open) { const was = saved().find((r) => r.key === g.key(report)); open.name = was ? was.name : ""; $("notice").hidden = true; }
  draw();
  if (open) window.scrollTo(0, 0);
}
function draw() {
  $("open").hidden = !open;
  $("intro").hidden = !!open;
  document.title = "Game reports: RetroVerse Studios";
  if (open) {
    document.title = `${open.name || open.game.title(open.report)}: ${open.game.name}`;
    $("report").className = `game ${open.game.id}`;
    open.game.draw($("report"), open.report, { name: open.name, most: history.MOST, rename });
  }
  mark();
  list();
}
function mark() {
  if (!open) return;
  const was = saved().find((r) => r.key === open.game.key(open.report)), same = was && was.code === open.code && was.name === open.name.trim();
  $("save").textContent = same ? "Saved" : was ? "Save the changes" : "Save to your games";
  $("save").disabled = !!same;
}
function rename(name) {
  open.name = name;
  document.title = `${name || open.game.title(open.report)}: ${open.game.name}`;
  mark();
}
$("save").onclick = () => {
  try {
    history.put(box, KEY, { code: open.code, name: open.name, key: open.game.key(open.report), line: open.game.line(open.report) });
    mark();
    list();
  } catch { tell("This browser will not let the page save anything. A private window may be the reason. You can still print the report or copy its link."); }
};
$("print").onclick = () => window.print();
$("copy").onclick = async () => {
  const link = location.href.split("#")[0] + "#" + open.code;
  try { await navigator.clipboard.writeText(link); tell("The link is copied. Whoever has it can see this report, without the name you gave it."); } catch { tell("Copy this link: " + link); }
};

// ---------------------------------------------------------------- the history
const chip = (text, on, act) => el("button", text, { type: "button", className: "chip", ariaPressed: String(on), onclick: act });
function choice(label, now, options, act) {
  const l = el("label", label), s = el("select", "", { onchange: () => act(s.value) });
  s.append(...options.map(([v, t]) => el("option", t, { value: v, selected: v === now })));
  l.append(s);
  return l;
}
async function list() {
  const all = saved(), letters = [...new Set(all.map((r) => r.code[0]))].filter((c) => GAMES[c]);
  $("none").hidden = all.length > 0;
  $("have").hidden = !all.length;
  $("export").disabled = !all.length;
  if (only && !letters.includes(only)) only = "";
  const one = only || (letters.length === 1 ? letters[0] : "");
  $("games").hidden = letters.length < 2;
  $("games").replaceChildren(chip(`All games (${all.length})`, !only, () => { only = ""; list(); }),
    ...letters.map((c) => chip(`${GAMES[c].name} (${all.filter((r) => r.code[0] === c).length})`, only === c, () => { only = c; order = "saved"; picks = {}; list(); })));
  let rows = one ? all.filter((r) => r.code[0] === one) : all;
  $("sorts").hidden = $("bests").hidden = !one || rows.length < 2;
  if (one && rows.length) {                  // one game: its own ways to sort and sift, and its bests
    let g;
    try { g = await game(one); } catch { g = null; }
    if (g) {
      const full = rows.map((r) => ({ ...r, report: g.parse(r.code) })).filter((r) => r.report);
      rows = full.filter((r) => g.filters.every((f) => !picks[f.key] || f.get(r.report) === picks[f.key]));
      const s = g.sorts.find((o) => o.key === order);
      if (s) rows.sort((a, b) => s.get(a.report) - s.get(b.report));
      $("sorts").replaceChildren(choice("Sort by", order, [["saved", "Newest"], ...g.sorts.map((o) => [o.key, o.label])], (v) => { order = v; list(); }),
        ...g.filters.map((f) => {
          const has = [...new Set(full.map((r) => f.get(r.report)))].sort();
          return choice(f.label, picks[f.key] || "", [["", "All"], ...has.map((v) => [v, v])], (v) => { picks[f.key] = v; list(); });
        }));
      $("bests").replaceChildren(...g.bests(full.map((r) => ({ name: r.name || g.title(r.report), report: r.report }))).map(([what, value, who]) => {
        const d = el("div");
        d.append(el("span", what), el("b", value), el("span", who));
        return d;
      }));
    }
  }
  $("list").replaceChildren(...rows.map((r) => {
    const li = el("li"), about = GAMES[r.code[0]], a = el("a", r.name || (about ? about.name : "A game this page does not know"), { href: "#" + r.code });
    if (about) li.style.setProperty("--game", about.colour);
    if (open && open.code === r.code) a.setAttribute("aria-current", "true");
    li.append(a, el("span", r.line || ""), el("span", `${about && !one ? about.name + ", " : ""}saved ${day(r.saved)}`, { className: "when" }), el("button", "Delete", { type: "button", className: "btn", ariaLabel: `Delete ${r.name || r.line}`, onclick: () => {
      const gone = history.take(box, KEY, r.id);
      mark(); list();
      if (gone) tell(`Deleted ${r.name || "one report"}.`, "Undo", () => { history.back(box, KEY, gone); mark(); list(); });
    } }));
    return li;
  }));
}
$("export").onclick = () => {
  const url = URL.createObjectURL(new Blob([history.pack(saved())], { type: "application/json" }));
  el("a", "", { href: url, download: `game-reports-${new Date().toISOString().slice(0, 10)}.json` }).click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
};
$("import").onclick = () => $("file").click();
$("file").onchange = async () => {
  const f = $("file").files[0];
  $("file").value = "";
  if (!f) return;
  try {
    const n = await history.merge(box, KEY, await f.text(), check);
    tell(`Added ${n.added}.` + (n.had ? ` ${n.had} were here already.` : "") + (n.bad ? ` ${n.bad} could not be read.` : ""));
    mark(); list();
  } catch { tell("That file is not an archive from this page."); }
};

const go = () => {
  const code = location.hash.slice(1);
  if (code === "history") { if (!open) draw(); $("history").scrollIntoView(); } else if (code) show(code); else { open = null; draw(); }
};
window.addEventListener("hashchange", go);
let wide = window.innerWidth, wait = 0;
window.addEventListener("resize", () => {
  if (window.innerWidth === wide) return;
  wide = window.innerWidth;
  clearTimeout(wait);
  wait = setTimeout(() => { if (open && open.game.resize) open.game.resize($("report"), open.report); }, 150);
});
go();
