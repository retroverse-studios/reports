// The page round a game's reports: opens what comes after the #, prints it,
// and keeps the player's games in the browser. Each game's page starts it
// with that game's own game.js, and has a history of its own.
import * as history from "./history.js";

const $ = (id) => document.getElementById(id);
let G = null, KEY = "", box = null, open = null, order = "saved", picks = {};      // open: { code, report, name }
try { box = window.localStorage; box.getItem("reports"); } catch { box = null; }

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

// What a page has been shown in earlier scans. A game that needs more than one code puts them together (gather).
let loose = null;
const scans = { read: () => { try { return (box && JSON.parse(box.getItem(KEY + "-scans"))) || loose; } catch { return loose; } }, write: (v) => { loose = v; try { box.setItem(KEY + "-scans", JSON.stringify(v)); } catch { /* it lasts as long as the page is open */ } } };

const check = (code) => { const report = G.parse(code); return report ? { key: G.key(report), line: G.line(report) } : null; };

// ---------------------------------------------------------------- a report
function scan(code) {
  const got = G.gather(code, scans, saved().map((r) => r.code));
  if (got.code) {
    if (got.code !== code) window.history.replaceState(null, "", "#" + got.code);
    show(got.code);
  } else { open = null; draw(); }
  if (got.say) tell(got.say, got.to ? "Go to it" : "", () => document.getElementById(got.to).scrollIntoView());
}
function show(code) {
  const report = G.parse(code), was = report && saved().find((r) => r.key === G.key(report));
  open = report ? { code, report, name: was ? was.name : "" } : null;
  if (open) $("notice").hidden = true; else tell("That link is not a whole report. Try scanning the code again.");
  // A game with `keep` puts each report on the shelf as it is opened, unless the address says it is only being looked at: a sample, or a friend's.
  let kept = false, caught = false;
  if (open && G.keep && !was && !looking() && !gone.has(G.key(report))) try { put(); kept = true; } catch { /* the button says so when it is pressed */ }
  if (open && was && G.newer && !looking() && code !== was.code) { const old = G.parse(was.code); if (!old || G.newer(report, old)) try { put(); caught = true; } catch { /* the button says so when it is pressed */ } }      // the same game, scanned again further on
  draw();
  if (caught) tell(G.caught);
  if (kept) tell(G.keep, "Take it out", () => { const r = saved().find((o) => o.key === G.key(report)); if (r) { gone.add(r.key); history.take(box, KEY, r.id); mark(); list(); } });
  if (open) window.scrollTo(0, 0);
}
const looking = () => new URLSearchParams(location.search).has("look"), gone = { read: () => { try { return JSON.parse(sessionStorage.getItem(KEY + "-gone")) || []; } catch { return []; } }, has: (k) => gone.read().includes(k), add: (k) => { try { sessionStorage.setItem(KEY + "-gone", JSON.stringify([...gone.read(), k])); } catch { /* it may come back when the page is loaded again */ } } };
// A game with `joined` has something that grows: what is saved is the old one and this one together.
const put = () => {
  const code = G.joined ? G.joined(open.code, saved().map((r) => r.code)) : open.code;
  if (code !== open.code) { open = { ...open, code, report: G.parse(code) }; draw(); }
  return history.put(box, KEY, { code: open.code, name: open.name, key: G.key(open.report), line: G.line(open.report) });
};
function draw() {
  $("open").hidden = !open;
  $("intro").hidden = !!open;
  document.title = `${G.name}: ${G.yours.toLowerCase()}`;
  if (open) {
    document.title = `${open.name || G.title(open.report)}: ${G.name}`;
    $("report").className = G.id;
    G.draw($("report"), open.report, { name: open.name, most: history.MOST, rename, saved: saved().map((r) => r.code) });
  }
  $("book").hidden = !open || !G.book || !G.book(open.report);
  $("print").textContent = $("book").hidden ? "Print, or save as PDF" : "Print the report only";
  mark();
  list();
}
function mark() {
  if (!open) return;
  const was = saved().find((r) => r.key === G.key(open.report)), same = was && was.code === open.code && was.name === open.name.trim();
  $("save").textContent = same ? "Saved" : was ? "Save the changes" : `Save to ${G.yours.toLowerCase()}`;
  $("save").disabled = !!same;
}
function rename(name) {
  open.name = name;
  document.title = `${name || G.title(open.report)}: ${G.name}`;
  mark();
}
$("save").onclick = () => {
  try {
    put();
    mark();
    list();
  } catch { tell("This browser will not let the page save anything. A private window may be the reason. You can still print the report or copy its link."); }
};
const print = (book) => { document.body.classList.toggle("whole", book); window.print(); };
$("print").onclick = () => print(false);
$("book").onclick = () => print(true);
$("copy").onclick = async () => {
  const link = location.href.split(/[?#]/)[0] + (G.keep ? "?look" : "") + "#" + open.code;
  try { await navigator.clipboard.writeText(link); tell("The link is copied. Whoever has it can see this report, without the name you gave it."); } catch { tell("Copy this link: " + link); }
};

// ---------------------------------------------------------------- the history
function choice(label, now, options, act) {
  const l = el("label", label), s = el("select", "", { onchange: () => act(s.value) });
  s.append(...options.map(([v, t]) => el("option", t, { value: v, selected: v === now })));
  l.append(s);
  return l;
}
function list() {
  const all = saved().map((r) => ({ ...r, report: G.parse(r.code) })).filter((r) => r.report);
  $("none").hidden = all.length > 0;
  $("have").hidden = !all.length;
  $("export").disabled = !all.length;
  $("sorts").hidden = $("bests").hidden = all.length < 2;
  if (all.length < 2) { order = "saved"; picks = {}; }
  const rows = all.filter((r) => G.filters.every((f) => !picks[f.key] || f.get(r.report) === picks[f.key])), s = G.sorts.find((o) => o.key === order);
  if (s) rows.sort((a, b) => s.get(a.report) - s.get(b.report));
  $("sorts").replaceChildren(choice("Sort by", order, [["saved", "Newest"], ...G.sorts.map((o) => [o.key, o.label])], (v) => { order = v; list(); }),
    ...G.filters.map((f) => choice(f.label, picks[f.key] || "", [["", "All"], ...[...new Set(all.map((r) => f.get(r.report)))].sort().map((v) => [v, v])], (v) => { picks[f.key] = v; list(); })));
  if (all.length) $("bests").replaceChildren(...G.bests(all.map((r) => ({ name: r.name || G.title(r.report), report: r.report }))).map(([what, value, who]) => {
    const d = el("div");
    d.append(el("span", what), el("b", value), el("span", who));
    return d;
  }));
  $("list").replaceChildren(...rows.map((r) => {
    const li = el("li"), a = el("a", r.name || G.title(r.report), { href: "#" + r.code });
    if (open && open.code === r.code) a.setAttribute("aria-current", "true");
    li.append(a, el("span", G.line(r.report)), el("span", `Saved ${day(r.saved)}`), el("button", "Delete", { type: "button", className: "btn", ariaLabel: `Delete ${r.name || G.line(r.report)}`, onclick: () => {
      const was = history.take(box, KEY, r.id);
      gone.add(r.key);
      mark(); list();
      if (was) tell(`Deleted ${r.name || "one report"}.`, "Undo", () => { history.back(box, KEY, was); mark(); list(); });
    } }));
    return li;
  }));
}
$("export").onclick = () => {
  const url = URL.createObjectURL(new Blob([history.pack(saved(), G.id)], { type: "application/json" }));
  el("a", "", { href: url, download: `${G.id}-${new Date().toISOString().slice(0, 10)}.json` }).click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
};
$("import").onclick = () => $("file").click();
$("file").onchange = async () => {
  const f = $("file").files[0];
  $("file").value = "";
  if (!f) return;
  try {
    const n = await history.merge(box, KEY, await f.text(), check, G.id);
    tell(`Added ${n.added}.` + (n.had ? ` ${n.had} were here already.` : "") + (n.bad ? ` ${n.bad} could not be read.` : ""));
    mark(); list();
  } catch { tell("That file is not an archive from this page."); }
};

const go = () => {
  const code = location.hash.slice(1);
  if (code === "history") { if (!open) draw(); $("history").scrollIntoView(); } else if (code) (G.gather ? scan : show)(code); else { open = null; draw(); }
};
window.addEventListener("hashchange", go);
let wide = window.innerWidth, wait = 0;
window.addEventListener("resize", () => {
  if (window.innerWidth === wide) return;
  wide = window.innerWidth;
  clearTimeout(wait);
  wait = setTimeout(() => { if (open && G.resize) G.resize($("report"), open.report); }, 150);
});

export default function start(game) {
  G = game;
  KEY = "reports-" + G.id;
  document.body.classList.add("page-" + G.id);
  try {                                     // at first this was one page with one list for every game
    const old = box && box.getItem("game-reports");
    if (old && !box.getItem(KEY)) { box.setItem(KEY, old); box.removeItem("game-reports"); }
  } catch { /* nothing to move */ }
  go();
}
