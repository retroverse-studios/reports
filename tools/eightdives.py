"""Eight Dives: the simulated dives of Wake Diver as a book to learn from.

    python3 tools/eightdives.py            writes a draft to look at, in build/eight-dives
    python3 tools/eightdives.py publish    writes the book for Wake Diver's own site, in the repo next to
                                           this one. That folder goes on the web when it is pushed

The same way as eightislands.py: Chrome draws the charts and the decks, the
decks with the report page's own code. The result is saved as a plain page that
opens with no script, and prints. The numbers in the words are read from
build/dives.json and build/dive-*.json (tools/dives.py and
tools/dive_study.py), and facts() in dive_words.py stops the build if one of
the things the words say is no longer true.
"""
import functools
import html
import os
import subprocess
import sys
import threading

from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dive_words as words         # noqa: E402
import serve                        # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, "..", "site")
GAME = os.path.join(HERE, "..", "..", "wake-diver", "site")
OUT = GAME if sys.argv[1:] == ["publish"] else os.path.join(HERE, "..", "build", "eight-dives")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

DRAW = r"""async ([dives, ships]) => {
  const { parse } = await import(`${location.origin}/wake-diver/link.js`), { plan } = await import(`${location.origin}/wake-diver/plan.js`), { s, el, text } = await import(`${location.origin}/draw.js`);
  await document.fonts.ready;
  const turnOf = (d, k) => d.turns.slice(0, k).filter((t) => t < 8 || (t >= 12 && t !== 15 && t !== 20)).length;       // what counts as a turn: not a bite, not a wakening, not the clock
  const course = (c, d) => {                         // the air, and the chance of getting home, over the same turns
    const W = 900, L = 64, R = 20, T = 28, A = 170, G = 56, C = 130, H = T + A + G + C + 30, last = d.turnCount, X = (t) => L + (W - L - R) * t / last, y = (a) => T + A * (1 - a / 255), top = T + A + G, z = (v) => top + C * (1 - v / 100);
    const g = s("svg", { viewBox: `0 0 ${W} ${H}`, class: "course", role: "img", "aria-label": c.say });
    const line = (pts, cls) => s("path", { d: pts.map(([a, b], i) => `${i ? "L" : "M"}${X(a).toFixed(1)} ${b.toFixed(1)}`).join(""), class: `line ${cls}` });
    for (const [a, t] of [[255, "full"], [127.5, "half"], [0, "empty"]]) g.append(s("path", { class: "rule", d: `M${L} ${y(a)}H${W - R}` }), text(L - 8, y(a) + 5, t, { "text-anchor": "end" }));
    for (const v of [0, 50, 100]) g.append(s("path", { class: "rule", d: `M${L} ${z(v)}H${W - R}` }), text(L - 8, z(v) + 5, v, { "text-anchor": "end" }));
    for (let t = 0; t <= last; t += 20) g.append(text(X(t), H - 8, t ? t : "turn 0", { "text-anchor": t ? "middle" : "start" }));
    g.append(text(L, T - 12, "Air", { class: "strong" }), text(L, top - 14, "Dives in 100 that get home from here", { class: "strong" }));
    const pts = c.points.map((p) => ({ t: turnOf(d, p.turn), ...p }));
    pts.push({ t: last, asis: d.home ? 100 : 0, best: d.home ? 100 : 0 });
    g.append(line(pts.map((p) => [p.t, z(p.best)]), "could"), line(pts.map((p) => [p.t, z(p.asis)]), "asis"));
    g.append(line(d.log.map((m) => [m.turn, y(m.air)]), "airline"));
    for (const m of d.log) {
      if (m.did === "hurt") g.append(s("path", { class: "bite", d: `M${X(m.turn) - 5} ${y(m.air) - 5}l10 10m0-10l-10 10` }));
      if (m.took === "salvage") g.append(s("circle", { class: "coin", cx: X(m.turn), cy: y(m.air), r: 10 }), text(X(m.turn), y(m.air) + 5, "$", { "text-anchor": "middle", class: "strong" }));
    }
    for (const [t, label] of c.marks) { const late = t > last * .62; g.append(s("path", { class: "markline", d: `M${X(t)} ${T - 6}V${top + C}` }), text(X(t) + (late ? -7 : 7), T - 12, label, { "text-anchor": late ? "end" : "start", class: "strong red" })); }
    return g;
  };
  const decks = (d) => { const box = el("div", "", "decks"); for (const hold of [false, true]) { if (hold && ![...d.seen].some((p) => p & 128)) continue; const p = plan(d, hold), f = el("figure"); p.tell(d.log.length - 1); f.append(el("figcaption", hold ? "The hold" : "Main deck"), p.g); box.append(f); } return box; };
  const SIGN = { harpoon: "h", tank: "t", knife: "k", lamp: "l", slate: "s", salvage: "$" };
  const made = dives.map((c, i) => {
    const d = parse(c.link), box = el("section", "", "wake-diver chapter"), one = el("div", "", "sheet leaf"), two = el("div", "", "sheet leaf"), key = el("p", "", "keys"), wide = el("div", "", "wide");
    box.id = `dive-${i + 1}`;
    for (const [k, w] of [["airline", "Air"], ["asis", "As this diver swam"], ["could", "Still possible, for a diver who knows her"]]) { const v = el("span"); v.append(el("i", "", k), w); key.append(v); }
    wide.append(course(c, d));
    one.append(el("p", `Dive ${i + 1}`, "over"), el("h2", c.title), el("p", c.place, "place"), el("p", d.home ? "Home" : "Out of air", `stamp ${d.home ? "home" : "out"}`), el("p", c.how, "lead"), key, wide);
    const put = (at, parts) => { for (const [a, b] of parts) at.append(el("h3", a), ...b.split("\n").map((t) => el("p", t))); };
    put(one, c.parts.slice(0, c.split));
    const legend = el("p", "", "legend"), took = [...new Set(d.log.map((m) => m.took).filter(Boolean))], did = new Set(d.log.map((m) => m.did));
    for (const [sign, t] of [...took.map((k) => [SIGN[k], k === "salvage" ? d.w.salvage.replace(/^the /, "") : { tank: "spare tank", lamp: "her lamp", slate: "her slate" }[k] || k]), ...(did.has("hurt") ? [["\u00d7", "hurt"]] : []), ...(did.has("speared") ? [["\u2197", "a spear struck"]] : []), ...(did.has("cut") ? [["\u2307", "cut through"]] : [])]) { const v = el("span"); v.append(el("b", sign), ` ${t}`); legend.append(v); }
    two.append(el("h3", "The way they went"), decks(d), legend);
    put(two, c.parts.slice(c.split));
    const what = el("div", "", "what");
    what.append(el("h3", "The same dive, with one thing changed"), el("p", c.note, "small"));
    c.whats.forEach((w) => { const row = el("p", "", `barrow ${w.cls || ""}`), track = el("span", "", "track"), k = el("i"); k.style.width = `${Math.max(.6, w.home)}%`; track.append(k); row.append(el("span", w.words), track, el("b", `${w.home} in 100`)); what.append(row); });
    two.append(what, el("p", c.last, "moral"));
    box.append(one, two);
    return box.outerHTML;
  });
  // the six ships whole, drawn as if every square had been swum
  const whole = ships.map((w) => {
    const at = (p) => w.maze[p >> 4]?.[p & 15] ?? "#", all = [...Array(256).keys()].filter((p) => at(p) !== "#"), find = (c) => { const p = all.find((v) => at(v) === c); return p === undefined ? -1 : p; };
    const d = { seen: new Set(all), log: [{ did: "start", to: find("S"), from: find("S"), turn: 0 }], hull: (p) => at(p) === "#", start: find("S"), find, w };
    return [false, true].map((hold) => {
      const p = plan(d, hold); p.g.querySelectorAll(".you").forEach((e) => e.remove());
      const X = (q) => 10 + ((q & 15) + .5) * 30, Y = (q) => 10 + ((q >> 4 & 7) + .5) * 30;
      for (const q of all) if ((q >= 128) === hold && w.marks[at(q)]) { const [sign, cls] = w.marks[at(q)]; p.g.append(s("g", { class: `mark ${cls}` }, s("circle", { cx: X(q), cy: Y(q), r: 11 }), text(X(q), Y(q) + 6, sign, { "text-anchor": "middle" }))); }
      return p.g.outerHTML;
    });
  });
  const cover = dives.map((c) => { const d = parse(c.link), p = plan(d, false); p.g.querySelectorAll(".you").forEach((e) => e.remove()); return p.g.outerHTML; });
  return [made, whole, cover, dives.map((c) => { const d = parse(c.link); return [d.home, d.air, d.turnCount]; })];
}"""

LOOK = """
/* Eight Dives. Written by tools/eightdives.py in the reports repo: the report page's own look above, and the book's here. */
* { box-sizing:border-box; } html { scroll-padding-top:1rem; } body { margin:0; background:#0b2b38; color:#33291d; font:400 1.04rem/1.6 Barlow, system-ui, sans-serif; }
.top { background:#061a23; } .top div { max-width:60rem; margin:0 auto; padding:.8rem 1rem; display:flex; flex-wrap:wrap; gap:.3rem 1.4rem; align-items:baseline; } .top a { color:#fff; text-decoration:none; } .top a:hover { text-decoration:underline; } .top .brand { font:700 1.35rem/1.3 'Barlow Condensed', sans-serif; margin-right:auto; }
main { max-width:60rem; margin:0 auto; padding:1.5rem 1rem 3rem; display:grid; gap:1rem; grid-template-columns:minmax(0,1fr); }
.wake-diver { --paper:#f3e8cf; --deckpaper:#fbf4e2; --print:#40331f; --pen:#1b3350; --lead:#4c4a4c; --red:#a02a1e; --hull:#a4794c; --hand:Caveat, 'Bradley Hand', cursive; color:var(--print); }
.wake-diver p { max-width:42rem; margin:.5rem 0; } .wake-diver h2 { font:700 clamp(2rem,6vw,2.9rem)/1.15 var(--hand); color:var(--pen); border:0; padding:0; margin:0 0 .3rem; text-wrap:balance; } .wake-diver h3 { font:700 1.22rem/1.25 'Barlow Condensed', sans-serif; margin:1.3rem 0 .3rem; } .wake-diver .leaf > h3:first-child { margin-top:0; } .wake-diver a { color:#8a2318; }
.wake-diver a.btn { display:inline-block; background:#1b3350; color:#fff; padding:.6rem 1.1rem; text-decoration:none; font-weight:600; } .wake-diver a.btn:hover { background:#2b4d75; }
.wake-diver .over { font:700 1.25rem/1 'Barlow Condensed', sans-serif; margin:0 0 .3rem; } .wake-diver .place { color:#5e4d35; margin:0 0 .6rem; font-weight:600; } .wake-diver .lead { font-size:1.12em; line-height:1.5; }
.wake-diver .chapter .stamp, .wake-diver.chapter .stamp { position:absolute; right:2rem; top:1.1rem; margin:0; }
.wake-diver .keys, .wake-diver .legend { display:flex; flex-wrap:wrap; gap:.2rem 1.3rem; font-size:.95em; max-width:none; } .keys i { display:inline-block; width:1.7rem; height:0; border-top:3.4px solid var(--pen); vertical-align:.3em; margin-right:.45rem; } .keys i.asis { border-color:var(--red); } .keys i.could { border-color:#2d6b52; border-top-style:dashed; } .legend b { margin-right:.2rem; font:700 1.5rem/1 var(--hand); color:var(--pen); }
.wake-diver .course text { font:400 15px/1 Barlow, sans-serif; fill:#5e4d35; } .wake-diver .course .strong { font-weight:700; fill:#33291d; } .wake-diver .course .red { fill:var(--red); } .wake-diver .line { fill:none; stroke-width:2.8; stroke-linejoin:round; } .airline { stroke:var(--pen); } .asis { stroke:var(--red); } .could { stroke:#2d6b52; stroke-dasharray:7 5; } .markline { stroke:var(--red); stroke-width:1.4; stroke-dasharray:2 4; } .coin { fill:#eec04f; stroke:#6d4c08; stroke-width:1.6; }
.wake-diver .wide { overflow-x:auto; } .wake-diver .decks { max-width:none; } .wake-diver .small { font-size:.92em; }
.what { border-top:2px solid var(--print); margin-top:1.2rem; padding-top:.1rem; } .wake-diver .what h3 { margin-top:.7rem; } .wake-diver .barrow { display:grid; grid-template-columns:minmax(0,17rem) minmax(0,1fr) 5.4rem; gap:.8rem; align-items:center; max-width:none; margin:.18rem 0; line-height:1.3; } .barrow .track { background:#e0d2b0; } .wake-diver .barrow .track i { background:#7f7462; border-radius:0; } .wake-diver .barrow.new .track i { background:var(--red); } .barrow b { text-align:right; font-weight:700; font-variant-numeric:tabular-nums; }
.wake-diver .moral { font:700 1.95em/1.2 var(--hand); color:var(--red); margin:1.3rem 0 0; max-width:none; text-wrap:balance; }
.front .cover { background:#0f3a4c; color:#f3e8cf; } .wake-diver.front h1 { font:700 clamp(4rem,15vw,8.4rem)/.9 var(--hand); color:#fff; margin:.2rem 0 1rem; } .front .cover p { max-width:36rem; } .front .cover a:not(.btn) { color:#c9e4ea; } .front .cover a.btn { background:#e8b84a; color:#1c1606; } .front .cover .small { color:#c0d4d8; } .front .front-lead { font:700 2rem/1.2 'Barlow Condensed', sans-serif; margin:0; } .front .routes { display:grid; grid-template-columns:1fr 1fr; gap:.8rem 1.4rem; margin:1.6rem 0; padding:0; list-style:none; } .front .routes li { font:700 1.35rem/1.2 var(--hand); color:#f3e8cf; } .front .warn { border-left:4px solid #e8b84a; padding-left:.9rem; }
.contents ol { list-style:none; margin:0; padding:0; } .contents li { border-top:1px solid #cdb98f; padding:.4rem 0; } .contents .page-no { display:none; font:700 1.1rem/1.4 Barlow, sans-serif; } .contents a { font:700 1.6em/1.15 var(--hand); text-decoration:none; color:var(--pen) !important; } .contents a:hover { text-decoration:underline; } .contents span { display:block; color:#5e4d35; }
.wake-diver table { border-collapse:collapse; width:100%; margin:.8rem 0; font-variant-numeric:tabular-nums; } .wake-diver th { text-align:left; font-weight:600; } .wake-diver th, .wake-diver td { padding:.32rem .5rem; border-bottom:1px solid #cdb98f; vertical-align:top; } .wake-diver thead th { border-bottom:2px solid var(--print); vertical-align:bottom; line-height:1.2; } .wake-diver .n td, .wake-diver .n thead th:nth-child(n+2) { text-align:right; } .habits td.few { background:#eab9a8; } .habits td.some { background:#f3dcb4; } .habits td.most { background:#cfe0c8; } .habits .plain th, .habits .plain td { border-bottom:2px solid var(--print); font-weight:700; }
.ship-plan { margin:0 0 1.6rem; } .ship-plan h3 { font:700 1.8rem/1.1 var(--hand) !important; color:var(--pen); } .wake-diver .mark.bad circle { fill:#eec3b6; stroke:var(--red); } .wake-diver .mark.bad text { fill:#7d1f14; } .wake-diver .mark.door circle { fill:#d9e3ea; } .wake-diver .mark.water circle { fill:#7fa9bd; stroke:none; opacity:.55; } .wake-diver .mark.weed circle { fill:#cfe0c8; stroke:#2f6a3c; } .wake-diver .mark.weed text { fill:#1f4a2a; }
.wake-diver ol.try { padding-left:1.5rem; max-width:44rem; } .try li { margin:.55rem 0; } .try li::marker { color:var(--red); font-weight:700; }
@media (max-width:680px) { .wake-diver .course { width:680px; } .wake-diver.chapter .stamp { position:static; transform:rotate(-2deg); } .front .routes { gap:.6rem; } .wake-diver .barrow { grid-template-columns:minmax(0,1fr) 5rem; gap:.1rem .6rem; } .barrow .track { grid-column:1 / 3; grid-row:2; margin-bottom:.4rem; } .habits { font-size:.86em; min-width:33rem; } .habits th:first-child { min-width:9rem; } .wake-diver .habits th, .wake-diver .habits td { padding-left:.25rem; padding-right:.25rem; } }
@page { size:A4; margin:13mm 15mm 15mm; @bottom-right { content:counter(page); font:600 10pt Barlow, sans-serif; color:#444; } @bottom-left { content:"Wake Diver: Eight Dives"; font:400 10pt Barlow, sans-serif; color:#444; } }
@page :first { @bottom-right { content:""; } @bottom-left { content:""; } }
@media print {
  :root { color-scheme:light; } body { background:#fff; color:#000; font-size:10.4pt; line-height:1.45; } main { max-width:none; padding:0; display:block; } .top, .screen { display:none !important; } .wake-diver .sheet { padding:0; margin:0; background:#fff; box-shadow:none; } .wake-diver a { color:inherit; text-decoration:none; } .wake-diver .chapter h2, .wake-diver h2 { font-size:29pt; }
  .wake-diver .leaf { break-after:page; break-inside:auto; } .wake-diver .leaf.end { break-after:auto; } .contents .page-no { display:inline; float:right; } .wake-diver.front .cover { height:264mm; background:#0f3a4c; padding:12mm 12mm 9mm; display:flex; flex-direction:column; } .front .routes { margin:auto 0; } .wake-diver.front h1 { font-size:92pt; } .wake-diver.chapter .stamp { right:1mm; top:4mm; }
  .wake-diver .ship-plan .decks { grid-template-columns:1fr 1fr; } .wake-diver.chapter .decks { grid-template-columns:minmax(0,116mm); gap:2mm; } .wake-diver.chapter .decks figure:only-child { max-width:none; } .wake-diver .cover, .wake-diver svg, .barrow .track, .barrow i, .keys i, .habits td { print-color-adjust:exact; -webkit-print-color-adjust:exact; } .what, .moral, .ship-plan { break-inside:avoid; }
}
"""
FONTS = "https://fonts.googleapis.com/css2?family=Anton&family=Barlow+Condensed:wght@700&family=Barlow:wght@400;600;700&family=Caveat:wght@700&display=swap"


def main():
    words.facts()
    told, ships = words.chapters(), words.ships()
    os.makedirs(OUT, exist_ok=True)
    server = serve.Server(("127.0.0.1", 0), functools.partial(serve.Handler, directory=SITE))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with open(os.path.join(SITE, "wake-diver", "game.css")) as f:
        css = "\n".join(line for line in f.read().split("@media print")[0].splitlines() if ".page-wake-diver" not in line and "--paper:#" not in line)
    with open(os.path.join(OUT, "eight-dives.css"), "w") as f:
        f.write(css + LOOK)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        g = b.new_page(viewport=dict(width=1000, height=900))
        g.on("pageerror", lambda e: sys.exit(f"the page failed: {e}"))
        g.goto(f"http://127.0.0.1:{server.server_address[1]}/wake-diver/")
        made, whole, cover, ended = g.evaluate(DRAW, [told, ships])
        assert [[bool(a), b] for a, b, _ in ended] == [[bool(f["home"]), f["air"]] for f in words.DIVES], ended
        ends = words.study(whole)
        listed = [("introduction", "Introduction", "What this book is for, and how to read the charts", 3)]
        listed += [(f"dive-{i + 1}", c["title"], c["about"], 4 + 2 * i) for i, c in enumerate(told)]
        listed += [(at, t, line, 20 + i) for i, (at, t, line, _) in enumerate(ends) if t]
        pages = 19 + len(ends)
        rows = "".join(f'<li><a href="#{at}">{html.escape(t)}<i class="page-no">{n}</i></a><span>{html.escape(line)}</span></li>' for at, t, line, n in listed)
        last = "".join(f'<section class="wake-diver" id="{at}"><div class="sheet leaf{" end" if i == len(ends) - 1 else ""}">{f"<h2>{html.escape(t)}</h2>" if t else ""}{body}</div></section>' for i, (at, t, _, body) in enumerate(ends))
        page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Wake Diver: Eight Dives</title>
<meta name="description" content="A book to learn from, for players of Wake Diver on the Atari 2600: eight dives on six wrecks, where each was won or lost, and what looking, waiting and hurrying are worth.">
<meta name="theme-color" content="#061a23">
<link rel="canonical" href="https://wake-diver.retroverse.studio/eight-dives.html">
<link rel="icon" href="assets/icon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS.replace('&', '&amp;')}">
<link rel="stylesheet" href="eight-dives.css">
</head>
<body>
<div class="top"><div><a class="brand" href="./">Wake Diver</a><a href="./#play">Play</a><a href="manual.html">Manual</a><a href="https://reports.retroverse.studio/wake-diver/">Your dive log</a></div></div>
<main>
<section class="wake-diver front"><div class="sheet cover leaf">
<p class="front-lead">Wake Diver</p>
<h1>Eight Dives</h1>
<p class="front-lead">Five came home and three did not. What made the difference, and what to try on your next one.</p>
<ol class="routes">{"".join(f"<li>{html.escape(c['title'])}{v}</li>" for c, v in list(zip(told, cover))[::2])}</ol>
<p class="warn">This book gives the wrecks away: the ways through them, where the salvage lies, and plans of all six at the end.</p>
<p class="screen"><a class="btn" href="eight-dives.pdf">Download the book (PDF, {pages} pages)</a></p>
<p class="small">RetroVerse Studios, 2026. Made with the help of generative AI models, under the direction of Michael Borck. <a href="ai-use.html">How AI is used</a>.</p>
</div></section>
<section class="wake-diver contents"><div class="sheet leaf"><h2>Contents</h2><ol>{rows}</ol></div></section>
<section class="wake-diver" id="introduction"><div class="sheet leaf"><h2>Introduction</h2>{words.introduction()}</div></section>
{"".join(made)}
{last}
</main>
</body>
</html>
"""
        with open(os.path.join(OUT, "eight-dives.html"), "w") as f:
            f.write(page)
        g.goto("file://" + os.path.realpath(os.path.join(OUT, "eight-dives.html")))
        g.evaluate("document.fonts.ready")
        g.pdf(path=os.path.join(OUT, "eight-dives.pdf"), prefer_css_page_size=True, print_background=True)
        b.close()
    size = subprocess.run(["pdfinfo", os.path.join(OUT, "eight-dives.pdf")], capture_output=True, text=True).stdout
    got = next(line for line in size.splitlines() if line.startswith("Pages:")).split()[1]
    print(f"{len(told)} dives, {got} pages")
    if int(got) != pages:
        sys.exit(f"the list of pages is for {pages}")


if __name__ == "__main__":
    main()
