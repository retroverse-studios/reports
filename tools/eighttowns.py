"""Eight Towns: the simulated games of Roadside as a strategy guide.

    python3 tools/eighttowns.py            writes a draft to look at, in build/eight-towns
    python3 tools/eighttowns.py publish    writes the book beside Roadside's own page, in the repo next to
                                           this one. That folder goes on the web when it is pushed

The same way as eightlines.py: Chrome draws the charts, one of them with the
report page's own code, and the postcards on the cover too. The result is
saved as a plain page that opens with no script, and prints. The numbers in
the words are read from build/roads.json and build/road-*.json
(tools/roads.py and tools/road_course.py), and facts() in road_words.py stops
the build if one of the things the words say is no longer true.
"""
import functools
import html
import os
import subprocess
import sys
import threading

from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import road_words as words          # noqa: E402
import serve                        # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, "..", "site")
GAME = os.path.join(HERE, "..", "..", "keepers", "site", "roadside")
OUT = GAME if sys.argv[1:] == ["publish"] else os.path.join(HERE, "..", "build", "eight-towns")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

DRAW = r"""async (games) => {
  const { parse } = await import(`${location.origin}/roadside/link.js`), { postcard, lots } = await import(`${location.origin}/roadside/game.js`), { s, el, text } = await import(`${location.origin}/draw.js`);
  await document.fonts.ready;
  const ALL = 40, BYPASS = 28, money = (v) => (v < 0 ? "-$" : "$") + Math.abs(v).toLocaleString("en");
  const chart = (c, r) => {            // what it was worth and where it was heading; how many finishes were still open; what each season took, and its bills, from the game itself, for a link has them rounded
    const W = 900, L = 78, R = 92, T = 30, P = 190, G = 58, C = 92, M = 74, H = T + P + G + C + G + M + 26, X = (n) => L + (W - L - R) * n / ALL;
    const all = [...c.real, r.worth, ...c.line.map((v) => v.worth)], step = Math.max(...all) > 50000 ? 20000 : Math.max(...all) > 24000 ? 10000 : 5000, most = Math.ceil(Math.max(...all) / step) * step, least = Math.min(0, Math.floor(Math.min(...all) / step) * step);
    const y = (v) => T + P * (most - v) / (most - least), top = T + P + G, z = (v) => top + C * (1 - v / 100), base = top + C + G + M, g = s("svg", { viewBox: `0 0 ${W} ${H}`, class: "course", role: "img", "aria-label": c.say });
    const line = (pts, cls) => s("path", { d: pts.map(([a, b], i) => `${i ? "L" : "M"}${X(a).toFixed(1)} ${b.toFixed(1)}`).join(""), class: `line ${cls}` });
    g.append(s("rect", { x: X(BYPASS), y: T, width: X(ALL) - X(BYPASS), height: base - T, class: "after" }), text(L, T - 12, "Worth", { class: "strong" }));
    for (let n = 4; n < ALL; n += 4) g.append(s("line", { x1: X(n), x2: X(n), y1: T, y2: base, class: "year" }));
    for (let v = least; v <= most; v += step) g.append(s("line", { x1: L, x2: W - R, y1: y(v), y2: y(v), class: v ? "grid" : "base" }), text(L - 8, y(v) + 5, money(v), { "text-anchor": "end" }));
    for (const v of [0, 50, 100]) g.append(s("line", { x1: L, x2: W - R, y1: z(v), y2: z(v), class: v ? "grid" : "base" }), text(L - 8, z(v) + 5, v, { "text-anchor": "end" }));
    const took = [4000, 8000, 12000, 16000, 20000, 24000, 28000].find((v) => v >= Math.max(...c.takings, ...c.bills));
    for (const v of [0, took]) g.append(s("line", { x1: L, x2: W - R, y1: base - M * v / took, y2: base - M * v / took, class: v ? "grid" : "base" }), text(L - 8, base - M * v / took + 5, money(v), { "text-anchor": "end" }));
    if (c.mark !== null) { const late = c.mark > 24; g.append(s("line", { x1: X(c.mark), x2: X(c.mark), y1: T - 6, y2: base, class: "shut" }), text(late ? X(c.mark) - 7 : Math.max(L + 62, X(c.mark) + 7), T - 12, c.marked, { "text-anchor": late ? "end" : "start", class: "strong" })); }
    g.append(text(L, top - 12, "Games in 100 still open at the end, from here", { class: "strong halo wipe" }), text(L, base - M - 12, "Takings each season, and the bills", { class: "strong halo wipe" }));
    const end = r.over === 1 ? ALL : r.seasons, there = c.line.map((v, i) => [i, v]);
    g.append(line(there.map(([i, v]) => [i, y(v.worth)]), "heading"), line([...c.real.map((v, i) => [i, y(v)]), [end, y(r.worth)]], "worthline"));
    g.append(line(there.map(([i, v]) => [i, z(v.open)]), "openline"));
    there.forEach(([i, v]) => g.append(s("circle", { cx: X(i), cy: z(v.open), r: 2.8, class: "odot" })));
    g.append(text(X(end) + 8, y(r.worth) + 5, money(r.worth), { class: "strong halo" }));
    c.takings.forEach((v, i) => { const h = M * v / took; if (h) g.append(s("rect", { x: X(i) + 2, width: X(1) - X(0) - 4, y: base - h, height: h, class: "tookbar" })); });
    g.append(s("path", { class: "billsline", d: c.bills.map((v, i) => `${i ? "L" : "M"}${X(i).toFixed(1)} ${(base - M * v / took).toFixed(1)}H${X(i + 1).toFixed(1)}`).join("") }));
    for (let yr = 0; yr < 10; yr++) g.append(text(X(yr * 4 + 2), base + 20, 1950 + yr, { "text-anchor": "middle" }));
    return g;
  };
  const stage = el("div");             // the report's drawings ask how wide their place is
  stage.style.cssText = "width:900px;position:absolute;left:0;top:0"; document.body.append(stage);
  const card = (r, called, wide, i, say) => { stage.style.width = `${wide}px`; postcard(r, stage, called); const v = stage.querySelector("svg"); v.setAttribute("aria-label", say); if (i) v.querySelector("#road-ink").remove(); return v.outerHTML.replace(/road-(sky|card)/g, `road-$1-${i}`); };      // game.css asks for the letters' colours by name, so the cover has the one copy
  const front = card(parse(games[0].link), "Eight Towns", 900, 0, "Eight Towns: greetings from a street of twelve buildings"), cards = games.map((c, i) => card(parse(c.link), `Town ${i + 1}`, 400, i + 1, `Town ${i + 1}: ${c.title}`));
  stage.style.width = "900px";
  const made = games.map((c, i) => {
    const r = parse(c.link), box = el("section", "", "roadside chapter"), one = el("div", "", "sheet leaf"), two = el("div", "", "sheet leaf"), key = el("p", "", "key"), wide = el("div", "", "wide");
    box.id = `game-${i + 1}`;
    const keys = (at, list) => list.forEach(([k, w]) => { const v = el("span"); v.append(el("i", "", k), w); at.append(v); });
    keys(key, [["worthline", "What it was worth"], ["heading", "What the middle finish from here was worth"], ["took", "Takings"], ["bills", "Bills"], ["after", "The bypass is open"]]);
    wide.append(chart(c, r));
    one.append(el("p", `Town ${i + 1}`, "over"), el("h2", c.title), el("p", c.place, "place"), el("p", c.how, "lead"), key, wide);
    const put = (at, parts) => { for (const [a, b] of parts) at.append(el("h3", a), ...b.split("\n").map((t) => el("p", t))); };
    const first = Math.max(2, c.parts.length - 1);      // the second page has the lots and the changes, and room for one more
    put(one, c.parts.slice(0, first));
    const all = el("div", "", "wide"), hands = r.buildings.some((b) => b.paid);
    lots(r, stage); const drawn = stage.querySelector("svg.chart"); drawn.querySelector(".hair").remove(); drawn.setAttribute("aria-label", "What stood on each lot, season by season"); all.append(drawn);
    two.append(el("h3", "Lot by lot"), el("p", `${hands ? "The white line along the foot of a building is the seasons its hand was paid." : "No building ever had a hand."}${r.seasons > BYPASS ? " The dashed line is the day the bypass opened." : ""}`, "small"), all);
    put(two, c.parts.slice(first));
    const what = el("div", "", "what");
    what.append(el("h3", c.whats.some((w) => w.words.startsWith("It does both")) ? "One thing changed, and then both" : "Things changed, one at a time"));
    c.whats.forEach((w) => {
      const d = el("div", "", "change"), top = w.open ? 100 : Math.max(10000, w.was, w.now);
      d.append(el("p", w.words));
      [["As it was", w.was, ""], ["Changed", w.now, "new"]].forEach(([n, v, cls]) => { const row = el("p", "", `barrow ${cls}`), track = el("span", "", "track"), k = el("i"); k.style.width = `${Math.max(.6, 100 * v / top)}%`; track.append(k); row.append(el("span", n), track, el("b", w.open ? `${v} in 100` : money(v))); d.append(row); });
      what.append(d);
    });
    two.append(what, el("p", c.last, "moral"));
    box.append(one, two);
    return box.outerHTML;
  });
  return [made, front, cards, games.map((c) => { const r = parse(c.link); return [r.worth, r.seasons, r.over]; })];
}"""

LOOK = """
/* Eight Towns. Written by tools/eighttowns.py in the reports repo: the report page's own look above, and the book's here. */
* { box-sizing:border-box; } html { scroll-padding-top:1rem; } body { margin:0; background:#b7d9d3; color:#262a31; font:400 1.08rem/1.55 Barlow, system-ui, sans-serif; }
.top { background:#3b4048; } .top div { max-width:60rem; margin:0 auto; padding:.8rem 1rem; display:flex; flex-wrap:wrap; gap:.3rem 1.4rem; align-items:baseline; } .top a { color:#fff; text-decoration:none; } .top a:hover { text-decoration:underline; } .top .brand { font:400 1.35rem/1.3 Pacifico, cursive; margin-right:auto; }
main { max-width:60rem; margin:0 auto; padding:1.5rem 1rem 3rem; }
.roadside a { color:#a8261f; } .roadside a.btn { display:inline-block; background:#b52a24; color:#fff; padding:.6rem 1.1rem; text-decoration:none; font-weight:700; border-radius:4px; } .roadside a.btn:hover { background:#8f1f1a; }
.front .series { margin:0; padding:.9rem 1.2rem; max-width:none; background:var(--road); color:#fff; font:700 1.3rem/1.2 'Barlow Condensed', sans-serif; } .roadside.front h1 { margin:0; } .front .words2 { padding:1.3rem 2rem 1.8rem; } .front .words2 p { max-width:none; } .roadside .front-lead { font:700 1.9em/1.15 'Barlow Condensed', sans-serif; max-width:30ch !important; margin:0 0 1rem; } .front .cards { display:grid; grid-template-columns:repeat(4, minmax(0, 1fr)); gap:.7rem; margin:1.3rem 0; } .front .cards svg { box-shadow:0 1px 4px rgb(0 0 0 / .35); }
.roadside .lead { font-size:1.2em; line-height:1.4; } .roadside .over { font:700 1.3rem/1.2 'Barlow Condensed', sans-serif; color:var(--teal); margin:0; }
.contents ol { list-style:none; margin:0; padding:0; } .contents li { border-top:1px solid var(--line); padding:.42rem 0; } .contents .page-no { display:none; font-style:normal; } .contents a { font:700 1.3em/1.2 'Barlow Condensed', sans-serif; text-decoration:none; color:var(--ink) !important; } .contents a:hover { text-decoration:underline; } .contents span { display:block; color:var(--soft); }
.roadside.chapter h2 { font-size:clamp(1.9rem, 5.6vw, 2.7rem); line-height:1.25; margin:0 0 .3rem; text-wrap:balance; } .chapter .place { color:var(--soft); margin:0 0 .6rem; }
.course { display:block; width:100%; margin-top:.4rem; } .roadside .course text { font-size:15px; } .roadside .wipe { stroke-width:11px; } .roadside .after { fill:#f7ead0; } .roadside i.after { background:#f0dcb0; } .roadside .line.worthline { stroke:var(--red); stroke-width:2.8; } .roadside .line.heading { stroke:#24427c; stroke-width:2.2; stroke-dasharray:7 4; } .roadside .line.openline { stroke:var(--ink); stroke-width:2; } .roadside .odot { fill:var(--ink); } .roadside .tookbar { fill:var(--teal); } .roadside .billsline { fill:none; stroke:var(--ink); stroke-width:1.8; }
.roadside .key i.worthline { background:var(--red); height:4px; vertical-align:.25em; } .roadside .key i.heading { background:#24427c; height:4px; vertical-align:.25em; } .roadside .leaf > h3:first-child { margin-top:0; }
.what { border-top:4px solid var(--ink); margin-top:1.4rem; } .roadside .what h3 { margin-top:.7rem; } .change { margin:0 0 1rem; } .roadside .barrow { display:grid; grid-template-columns:6.5rem minmax(0,1fr) 6rem; gap:.8rem; align-items:center; max-width:none; margin:.15rem 0; } .barrow .track { background:#e9eeea; height:16px; display:block; position:relative; } .barrow i { display:block; height:16px; background:#a4abb3; } .barrow.new i { background:var(--red); } .barrow b { font-weight:700; }
.roadside .moral { background:var(--teal); color:#fff; border-radius:10px; box-shadow:inset 0 0 0 4px var(--teal), inset 0 0 0 7px #fff; padding:1.1rem 1.5rem; font:700 1.6em/1.2 'Barlow Condensed', sans-serif; margin:1.5rem 0 0; max-width:none; }
.habits thead th:nth-child(n+2), .habits td { text-align:right !important; font-variant-numeric:tabular-nums; white-space:nowrap; } .habits th, .habits td { padding:.22rem 0 .22rem .7rem !important; } .habits th:first-child { padding-left:0 !important; } .habits .good { color:#0f6364; font-weight:700; } .habits .bad { color:#a8261f; font-weight:700; } .habits small { font-weight:400; margin-right:.5rem; } .habits .group th { font:700 1.3em/1.2 'Barlow Condensed', sans-serif; padding-top:.8rem !important; border-bottom:2px solid var(--ink); } .habits .plain th, .habits .plain td { background:#f7ead0; font-weight:700; } .roadside .habits .plain th { padding-left:.4rem !important; } .roadside .habits .plain td:last-child { padding-right:.4rem !important; }
@media (min-width:681px) { #ends td:nth-child(2) { white-space:nowrap; } }
.roadside .try { padding-left:1.5rem; max-width:44rem; } .roadside .try li { margin:.55rem 0; } .roadside .try li::marker { color:#a8261f; font-weight:700; } .roadside .wide { overflow-x:auto; }
@media (max-width:680px) { .chapter .course, .chapter .wide .chart, #seasons .course { width:680px; } .front .words2 { padding:1rem; } .front .cards { grid-template-columns:repeat(2, minmax(0, 1fr)); } .roadside .barrow { grid-template-columns:5rem minmax(0,1fr) 4.6rem; gap:.5rem; } .habits { font-size:.88em; } .habits th, .habits td { padding-left:.4rem !important; } .habits small { display:block; margin:0; } .habits thead th:nth-child(n+2) { width:4.6rem; } .roadside .menu { padding-top:2.6rem; } }
@page { size:A4; margin:13mm 15mm 15mm; @bottom-right { content:counter(page); font:400 10pt Barlow, sans-serif; color:#444; } @bottom-left { content:"Roadside: Eight Towns"; font:400 10pt Barlow, sans-serif; color:#444; } }
@page :first { @bottom-right { content:""; } @bottom-left { content:""; } }
@media print {
  :root { color-scheme:light; } body { background:#fff; color:#000; font-size:11pt; } main { max-width:none; padding:0; } .top, .screen { display:none !important; } .roadside { --sheet:#fff; font-size:11.8pt; line-height:1.42; } #habits, #habits2, #habits3 { font-size:10.8pt; } .habits th, .habits td { padding-top:.13rem !important; padding-bottom:.13rem !important; } .habits .group th { padding-top:.55rem !important; } .roadside .sheet { padding:0; margin:0; } .roadside .sheet.menu { padding-top:9mm; } .roadside a { color:inherit; text-decoration:none; } .roadside h2 { font-size:23pt; }
  .leaf { break-after:page; } .leaf.end { break-after:auto; } .contents .page-no { display:inline; float:right; } .front .cover { height:264mm; display:flex; flex-direction:column; margin:0; background:#fffdf4; } .front .series { font-size:19pt; padding:5mm 7mm; } .front .words2 { padding:9mm 7mm 7mm; flex:1; display:flex; flex-direction:column; } .front .words2 > * { flex:none; } .roadside .front-lead { font-size:27pt; } .front .cards { margin:auto 0; gap:4mm; } .front .cards svg { box-shadow:none; outline:.3mm solid #cfc9b4; } .chapter h2 { font-size:27pt !important; }
  .front .cover, .front .series, .barrow .track, .barrow i, .roadside svg, .roadside .key i, .moral, .menu::before, .habits .plain th, .habits .plain td { print-color-adjust:exact; -webkit-print-color-adjust:exact; } .what, .change, .moral { break-inside:avoid; }
}
"""
FONTS = "https://fonts.googleapis.com/css2?family=Anton&family=Barlow:wght@400;600;700&family=Barlow+Condensed:wght@700&family=Pacifico&display=swap"


def main():
    words.facts()
    told = words.chapters()
    os.makedirs(OUT, exist_ok=True)
    server = serve.Server(("127.0.0.1", 0), functools.partial(serve.Handler, directory=SITE))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with open(os.path.join(SITE, "roadside", "game.css")) as f:
        css = f.read()
    with open(os.path.join(OUT, "eight-towns.css"), "w") as f:
        f.write(css.split("/* the page round the report")[0] + LOOK)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        g = b.new_page(viewport=dict(width=1000, height=900))
        g.on("pageerror", lambda e: sys.exit(f"the page failed: {e}"))
        g.goto(f"http://127.0.0.1:{server.server_address[1]}/roadside/")
        made, front, cards, ended = g.evaluate(DRAW, told)
        assert ended == [[v["worth"], v["seasons"], v["over"]] for v in words.GAMES], ended
        ends = words.study()
        # the cover, the list, the introduction, two pages for each town, and the pages at the end
        listed = [("introduction", "Introduction", "What this book is for, and how to read the charts", 3)]
        listed += [(f"game-{i + 1}", c["title"], c["about"], 4 + 2 * i) for i, c in enumerate(told)]
        listed += [(at, t, line, 20 + i) for i, (at, t, line, _) in enumerate(ends)]
        pages = 19 + len(ends)
        rows = "".join(f'<li><a href="#{at}">{html.escape(t)}<i class="page-no">{n}</i></a><span>{html.escape(line)}</span></li>' for at, t, line, n in listed)
        last = "".join(f'<section class="roadside" id="{at}"><div class="sheet leaf{" menu" if at.startswith("habits") else ""}{" end" if i == len(ends) - 1 else ""}"><h2>{html.escape(t)}</h2>{body}</div></section>' for i, (at, t, _, body) in enumerate(ends))
        page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Roadside: Eight Towns</title>
<meta name="description" content="A strategy guide to Roadside, a management game for the Atari 2600: eight highway towns, where each was won or lost, and what each habit is worth over thousands of games.">
<meta name="theme-color" content="#3b4048">
<link rel="canonical" href="https://keepers.retroverse.studio/roadside/eight-towns.html">
ICON
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS.replace('&', '&amp;')}">
<link rel="stylesheet" href="eight-towns.css">
</head>
<body>
<div class="top"><div><a class="brand" href="./">Roadside</a><a href="./#play">Play</a><a href="manual.html">Manual</a><a href="https://reports.retroverse.studio/roadside/samples.html">The eight reports</a></div></div>
<main>
<section class="roadside front"><div class="cover leaf">
<p class="series">Keepers: Roadside</p>
<h1>{front}</h1>
<div class="words2">
<p class="front-lead">Where eight games were won or lost, and what to try in your next one</p>
<p>A strategy guide for players of <i>Roadside</i> on the Atari 2600.</p>
<div class="cards">{"".join(cards)}</div>
<p class="screen"><a class="btn" href="eight-towns.pdf">Download the guide (PDF, {pages} pages)</a></p>
<p class="small">RetroVerse Studios, 2026. Made with the help of generative AI models, under the direction of Michael Borck. <a href="https://github.com/retroverse-studios/keepers/blob/main/AI-USE.md">How AI is used</a>.</p>
</div>
</div></section>
<section class="roadside contents"><div class="sheet leaf"><h2>Contents</h2><ol>{rows}</ol></div></section>
<section class="roadside" id="introduction"><div class="sheet leaf"><h2>Introduction</h2>{words.introduction()}</div></section>
{"".join(made)}
{last}
</main>
</body>
</html>
"""
        with open(os.path.join(GAME, "index.html")) as f:
            page = page.replace("ICON", next(line.strip() for line in f if 'rel="icon"' in line))
        with open(os.path.join(OUT, "eight-towns.html"), "w") as f:
            f.write(page)
        g.goto("file://" + os.path.realpath(os.path.join(OUT, "eight-towns.html")))
        g.evaluate("document.fonts.ready")
        g.pdf(path=os.path.join(OUT, "eight-towns.pdf"), prefer_css_page_size=True, print_background=True)
        b.close()
    size = subprocess.run(["pdfinfo", os.path.join(OUT, "eight-towns.pdf")], capture_output=True, text=True).stdout
    if f"Pages:           {pages}\n" not in size:
        sys.exit(f"the list of pages is for {pages}: {size}")
    print(f"{len(told)} towns, {pages} pages")


if __name__ == "__main__":
    main()
