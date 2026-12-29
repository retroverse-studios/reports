"""Eight Counties: the simulated games of County Seat as a book to learn from.

    python3 tools/eightcounties.py            writes a draft to look at, in build/eight-counties
    python3 tools/eightcounties.py publish    writes the book beside County Seat's own page, in the repo next to
                                              this one. That folder goes on the web when it is pushed

The report page's own code draws the boards, in Chrome, and the result is
saved as a plain page: it opens with no script, and it prints. The numbers in
the words are read from build/counties.json and build/county-*.json
(tools/counties.py and tools/county_study.py), and facts() stops the build if
one of the things the words say is no longer true.
"""
import functools
import html
import json
import os
import shutil
import subprocess
import sys
import threading

from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import serve                        # noqa: E402
import county_words as words        # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, "..", "site")
GAME = os.path.join(HERE, "..", "..", "county-seat", "site")
OUT = GAME if sys.argv[1:] == ["publish"] else os.path.join(HERE, "..", "build", "eight-counties")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

DRAW = r"""async (games) => {
  const { board } = await import(`${location.origin}/county-seat/game.js`), { parse } = await import(`${location.origin}/county-seat/link.js`), { s, el, text } = await import(`${location.origin}/draw.js`);
  await document.fonts.ready;
  const TOWN = ["yellow", "blue"], NAME = ["Yellow", "Blue"];
  const chart = (c, r) => {            // people above, and under it, on the same months, yellow's chance of winning
    const W = 900, L = 56, R = 104, T = 30, P = 190, G = 58, C = 150, H = T + P + G + C + 34, x = (m) => L + (W - L - R) * m / r.months, most = Math.ceil(Math.max(...c.people.flatMap((p) => [p[1], p[2]])) / 20) * 20;
    const y = (v) => T + P * (1 - v / most), top = T + P + G, z = (v) => top + C * (1 - v), g = s("svg", { viewBox: `0 0 ${W} ${H}`, class: "course", role: "img", "aria-label": c.say });
    g.append(text(L, T - 12, "People", { class: "strong" }), text(L, top - 12, "Yellow\u2019s chance of winning from here", { class: "strong" }));
    for (let v = 0; v <= most; v += most > 80 ? 40 : 20) g.append(s("line", { x1: L, x2: W - R, y1: y(v), y2: y(v), class: v ? "ring" : "rim" }), text(L - 8, y(v) + 5, v, { "text-anchor": "end" }));
    for (const v of [0, .5, 1]) g.append(s("line", { x1: L, x2: W - R, y1: z(v), y2: z(v), class: v === .5 ? "even" : v ? "ring" : "rim" }), text(L - 8, z(v) + 5, v * 100, { "text-anchor": "end" }));
    const far = x(r.turn), end = far > W - 330;
    g.append(s("line", { x1: far, x2: far, y1: T - 6, y2: y(0), class: "turnline" }), text(far + (end ? -7 : 7), T - 12, `The lead changed for good, month ${r.turn}`.replace("The lead changed for good", r.went ? "The lead changed for good" : "Pulled away most"), { "text-anchor": end ? "end" : "start", class: "turnword" }));
    const dx = x(c.decided), late = dx > W - 330;
    g.append(s("line", { x1: dx, x2: dx, y1: top - 6, y2: z(0), class: "decided" }), text(dx + (late ? -7 : 7), z(0) - 8 - (c.high ? C - 26 : 0), `As good as won, month ${c.decided}`, { "text-anchor": late ? "end" : "start", class: "strong" }));
    for (const t of [1, 0]) g.append(s("path", { d: c.people.map((p, i) => `${i ? "L" : "M"}${x(p[0]).toFixed(1)} ${y(p[t + 1]).toFixed(1)}`).join(""), class: `line ${TOWN[t]}` }));
    const last = c.people.at(-1), ends = [y(last[1]), y(last[2])], hi = ends[0] <= ends[1] ? 0 : 1, gap = 20 - Math.abs(ends[0] - ends[1]);
    if (gap > 0) { ends[hi] -= gap / 2; ends[1 - hi] += gap / 2; }
    for (const t of [0, 1]) g.append(text(W - R + 9, ends[t] + 5, `${NAME[t]} ${last[t + 1]}`, { class: "strong" }));
    g.append(s("path", { d: `M${x(0)} ${z(.5)}` + c.chance.map(([m, v]) => `L${x(m).toFixed(1)} ${z(v).toFixed(1)}`).join("") + `L${x(c.chance.at(-1)[0])} ${z(.5)}z`, class: "swing" }), s("path", { d: c.chance.map(([m, v], i) => `${i ? "L" : "M"}${x(m).toFixed(1)} ${z(v).toFixed(1)}`).join(""), class: "odds" }));
    c.chance.forEach(([m, v]) => { const d = s("circle", { cx: x(m), cy: z(v), r: 4, class: "odot" }); d.append(s("title", {}, `Month ${m}: ${Math.round(v * 100)} in 100`)); g.append(d); });
    for (const yy of [y(0) + 18, z(0) + 20]) for (let m = 0; m <= r.months; m += 50) g.append(text(x(m), yy, m ? m : "month 0", { "text-anchor": m ? "middle" : "start" }));
    return g;
  };
  return games.map((c, i) => {
    const r = { ...parse(c.link), two: true }, box = el("section", "", "county-seat chapter"), one = el("div", "", "sheet leaf"), two = el("div", "", "sheet leaf"), pair = el("div", "", "boards");
    box.id = `game-${i + 1}`;
    const key = el("p", "", "key"), wide = el("div", "", "wide");
    wide.append(chart(c, r));
    TOWN.forEach((t, k) => { const v = el("span"); v.append(el("i", "", t), NAME[k]); key.append(v); });
    one.append(el("p", `Game ${i + 1}`, "over"), el("h2", c.title), el("p", c.place, "place"), el("p", c.how, "lead"), key, wide);
    c.boards.forEach((b) => {
      const f = el("figure"), lots = b.lots.map(([town, kind, size]) => ({ town, kind: town ? kind : undefined, size: town ? size : undefined }));
      f.append(el("p", `Month ${b.month}`, "at"), board(r, lots, b.ring, b.words), el("figcaption", b.words));
      f.querySelectorAll("svg title").forEach((t) => t.remove());
      pair.append(f);
    });
    one.append(pair);
    for (const [a, b] of c.parts) two.append(el("h3", a), ...b.split("\n").map((t) => el("p", t)));
    const what = el("div", "", "what");
    what.append(el("h3", "One thing changed"));
    c.whats.forEach((w) => {
      const d = el("div", "", "change");
      d.append(el("p", w.words));
      [["As it was", w.was, ""], ["Changed", w.now, "new"]].forEach(([n, v, cls]) => { const row = el("p", "", `bar ${cls}`), track = el("span", "", "track"), i = el("i"); i.style.width = `${Math.max(.6, v)}%`; track.append(i); row.append(el("span", n), track, el("b", `${v} in 100`)); d.append(row); });
      what.append(d);
    });
    two.append(what, el("p", c.last, "moral"));
    box.append(one, two);
    return box.outerHTML;
  });
}"""

LOOK = """
/* Eight Counties. Written by tools/eightcounties.py in the reports repo: the report page's own look above, and the book's here. */
* { box-sizing:border-box; } html { scroll-padding-top:1rem; } body { margin:0; background:#1d1a12; color:#f3e6c4; font:500 1.13rem/1.5 Rokkitt, Georgia, serif; }
.top { background:#14120c; border-bottom:1px solid #54482c; } .top div { max-width:60rem; margin:0 auto; padding:.8rem 1rem; display:flex; flex-wrap:wrap; gap:.3rem 1.4rem; align-items:baseline; } .top a { color:#e8c35a; text-decoration:none; } .top a:hover { text-decoration:underline; } .top .brand { font:400 1.4rem/1.2 'IM Fell English', Georgia, serif; color:#f3e6c4; margin-right:auto; }
main { max-width:60rem; margin:0 auto; padding:1.5rem 1rem 3rem; }
.county-seat .btn { display:inline-block; background:#251f16; color:#f7f1e1; font-weight:800; padding:.7rem 1.1rem; text-decoration:none; } .county-seat .btn:hover { background:#4a3f2d; } .county-seat a { color:#23589c; }
.front h1 { font:400 clamp(3.2rem, 12vw, 6.4rem)/1 'IM Fell English', Georgia, serif; margin:.4rem 0 .8rem; } .front .art { display:block; width:100%; margin:0 0 1.2rem; } .county-seat .lead { font-size:1.2em; line-height:1.4; } .county-seat .over { font-weight:800; color:var(--red); margin:0; } .front .over { text-align:center; }
.front .lead { text-align:center; margin:0 auto 1.4rem; font-size:1.35em; text-wrap:balance; }
.contents ol { list-style:none; margin:0; padding:0; } .contents li { border-top:1px solid var(--line); padding:.4rem 0; } .contents .page-no { display:none; font-style:normal; } .contents a { font-size:1.15em; font-weight:800; text-decoration:none; color:var(--ink); } .contents a:hover { text-decoration:underline; } .contents span { display:block; color:var(--soft); }
.chapter h2 { border:0; padding:0; font-size:clamp(1.9rem, 6vw, 2.7rem); margin:0 0 .2rem; } .chapter .place { color:var(--soft); margin:0 0 .6rem; }
.course { display:block; width:100%; margin-top:.4rem; } .county-seat .even { stroke:var(--soft); stroke-dasharray:2 5; } .county-seat .odds { fill:none; stroke:var(--ink); stroke-width:2.4; stroke-linejoin:round; } .county-seat .swing { fill:#e6dcc3; } .county-seat .odot { fill:var(--ink); stroke:var(--sheet); stroke-width:1.5; } .county-seat .decided { stroke:var(--ink); stroke-width:1.5; }
.boards { display:grid; grid-template-columns:repeat(2, minmax(0,1fr)); gap:1.4rem; margin-top:1rem; } .county-seat .at { font-weight:800; margin:0 0 .3rem; }
.what { border-top:3px double var(--ink); margin-top:1.4rem; } .county-seat .what h3 { margin-top:.7rem; } .change { margin:0 0 1rem; } .county-seat .bar { display:grid; grid-template-columns:6.5rem minmax(0,1fr) 6rem; gap:.8rem; align-items:center; max-width:none; margin:.15rem 0; } .bar .track, .worth .track { background:#ece2c9; height:16px; display:block; position:relative; } .bar i { display:block; height:16px; background:#a99a78; } .bar.new i { background:var(--ink); } .bar b { font-weight:800; }
.county-seat .moral { border:2px solid var(--ink); padding:.8rem 1rem; font-size:1.25em; line-height:1.35; margin:1.3rem 0 0; max-width:none; }
.worth { list-style:none; margin:.5rem 0 1rem; padding:0; } .worth li { display:grid; grid-template-columns:19rem minmax(0,1fr) 3rem; gap:.9rem; align-items:center; padding:.22rem 0; } .worth .track { background:linear-gradient(90deg, transparent calc(50% - 1px), var(--soft) calc(50% - 1px), var(--soft) calc(50% + 1px), transparent calc(50% + 1px)), linear-gradient(90deg, #f7f1e1 44%, #ece2c9 44%, #ece2c9 56%, #f7f1e1 56%); } .worth i { position:absolute; top:2px; height:12px; background:#a99a78; } .worth .good i { background:#2f6b3a; } .worth .bad i { background:var(--red); } .worth b { font-weight:800; text-align:right; }
.county-seat .try { padding-left:1.4rem; max-width:44rem; } .county-seat .try li { margin:.55rem 0; } .county-seat .try b { font-weight:800; } .county-seat .wide { overflow-x:auto; }
@media (max-width:680px) { .boards { grid-template-columns:minmax(0,1fr); } .chapter .course { width:680px; } .worth li { grid-template-columns:minmax(0,1fr) 3rem; gap:0 .9rem; } .worth li > span:first-child { grid-column:1 / -1; } .county-seat .bar { grid-template-columns:5rem minmax(0,1fr) 5.5rem; gap:.5rem; } }
@page { size:A4; margin:13mm 15mm 15mm; @bottom-right { content:counter(page); font:500 10pt Rokkitt, serif; color:#444; } @bottom-left { content:"County Seat: Eight Counties"; font:500 10pt Rokkitt, serif; color:#444; } }
@page :first { @bottom-right { content:""; } @bottom-left { content:""; } }
@media print {
  :root { color-scheme:light; } body { background:#fff; color:#000; font-size:11pt; } main { max-width:none; padding:0; } .top, .screen { display:none !important; } .county-seat { --sheet:#fff; font-size:13pt; line-height:1.42; } .county-seat .chapter { font-size:13pt; } .county-seat .worth li { padding:.1rem 0; } #habits { font-size:12pt; } #introduction { font-size:12.3pt; } .county-seat .sheet { padding:0; margin:0; } .county-seat a { color:inherit; text-decoration:none; }
  .leaf { break-after:page; } .leaf.end { break-after:auto; } .contents .page-no { display:inline; float:right; } .front h1 { font-size:60pt; text-align:center; } .front .art { margin-top:6mm; }
  .worth .track, .worth i, .bar .track, .bar i, .county-seat svg, .key i { print-color-adjust:exact; -webkit-print-color-adjust:exact; } .what, .change, .moral { break-inside:avoid; } .county-seat .figures, .county-seat .how { break-inside:auto; }
}
"""
FONTS = "https://fonts.googleapis.com/css2?family=IM+Fell+English&family=Rokkitt:wght@500;800&display=swap"


def main():
    words.facts()
    told = words.chapters()
    if OUT != GAME:
        os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
        for name in ("hero.jpg", "icon.svg"):
            shutil.copyfile(os.path.join(GAME, "assets", name), os.path.join(OUT, "assets", name))
    server = serve.Server(("127.0.0.1", 0), functools.partial(serve.Handler, directory=SITE))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with open(os.path.join(SITE, "county-seat", "game.css")) as f:
        css = f.read()
    with open(os.path.join(OUT, "eight-counties.css"), "w") as f:
        f.write(css.split("/* the page round the report")[0] + LOOK)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        g = b.new_page(viewport=dict(width=1000, height=900))
        g.on("pageerror", lambda e: sys.exit(f"the page failed: {e}"))
        g.goto(f"http://127.0.0.1:{server.server_address[1]}/county-seat/")
        made = g.evaluate(DRAW, told)
        ends = words.study()
        # the cover, the list, the introduction, two pages for each game, and the pages at the end
        listed = [("introduction", "Introduction", "What this book is for, and how to read the charts", 3)]
        listed += [(f"game-{i + 1}", c["title"], c["about"], 4 + 2 * i) for i, c in enumerate(told)]
        listed += [(at, t, line, 20 + i) for i, (at, t, line, _) in enumerate(ends)]
        pages = 19 + len(ends)
        rows = "".join(f'<li><a href="#{at}">{html.escape(t)}<i class="page-no">{n}</i></a><span>{html.escape(line)}</span></li>' for at, t, line, n in listed)
        last = "".join(f'<section class="county-seat" id="{at}"><div class="sheet leaf{" end" if i == len(ends) - 1 else ""}"><h2>{html.escape(t)}</h2>{body}</div></section>' for i, (at, t, _, body) in enumerate(ends))
        page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>County Seat: Eight Counties</title>
<meta name="description" content="Eight games of County Seat for the Atari 2600, to learn from: when each was really won, what won it, and what twenty habits are worth over thousands of games.">
<meta name="theme-color" content="#1d1a12">
<link rel="canonical" href="https://county-seat.retroverse.studio/eight-counties.html">
<link rel="icon" href="assets/icon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS.replace('&', '&amp;')}">
<link rel="stylesheet" href="eight-counties.css">
</head>
<body>
<div class="top"><div><a class="brand" href="./">County Seat</a><a href="./#play">Play</a><a href="manual.html">The manual</a><a href="https://reports.retroverse.studio/county-seat/samples.html">The eight reports</a></div></div>
<main>
<section class="county-seat front"><div class="sheet leaf">
<p class="over">County Seat</p>
<h1 style="text-align:center">Eight Counties</h1>
<p class="lead">When eight games were really won, what won them, and what to try in your next one</p>
<img class="art" src="assets/hero.jpg" alt="A painting of two prairie towns either side of a river">
<p>A book of tactics and strategy, for players of <i>County Seat</i> on the Atari 2600.</p>
<p class="screen"><a class="btn" href="eight-counties.pdf">Download the book (PDF, {pages} pages)</a></p>
<p class="small">RetroVerse Studios, 2026. Made with the help of generative AI models, under the direction of Michael Borck. <a href="ai-use.html">How AI is used</a>.</p>
</div></section>
<section class="county-seat contents"><div class="sheet leaf"><h2>Contents</h2><ol>{rows}</ol></div></section>
<section class="county-seat" id="introduction"><div class="sheet leaf"><h2>Introduction</h2>{words.introduction()}</div></section>
{"".join(made)}
{last}
</main>
</body>
</html>
"""
        with open(os.path.join(OUT, "eight-counties.html"), "w") as f:
            f.write(page)
        g.goto("file://" + os.path.realpath(os.path.join(OUT, "eight-counties.html")))
        g.evaluate("document.fonts.ready")
        g.pdf(path=os.path.join(OUT, "eight-counties.pdf"), prefer_css_page_size=True, print_background=True)
        b.close()
    size = subprocess.run(["pdfinfo", os.path.join(OUT, "eight-counties.pdf")], capture_output=True, text=True).stdout
    if f"Pages:           {pages}\n" not in size:
        sys.exit(f"the list of pages is for {pages}: {size}")
    print(f"{len(told)} games, {pages} pages")


if __name__ == "__main__":
    main()
