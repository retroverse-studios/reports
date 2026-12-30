"""Eight Arcades: the simulated games of Arcade as a strategy guide.

    python3 tools/eightarcades.py            writes a draft to look at, in build/eight-arcades
    python3 tools/eightarcades.py publish    writes the book beside Arcade's own page, in the repo next to
                                            this one. That folder goes on the web when it is pushed

The report page's own code draws the charts, in Chrome, and the result is saved
as a plain page: it opens with no script, and it prints. The numbers in the
words are read from build/arcades.json and build/arcade-*.json (tools/arcades.py
and tools/arcade_study.py), and facts() stops the build if one of the things
the words say is no longer true.
"""
import functools
import html
import os
import shutil
import subprocess
import sys
import threading

from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import serve                        # noqa: E402
import arcade_words as words        # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, "..", "site")
GAME = os.path.join(HERE, "..", "..", "keepers", "site", "arcade")
OUT = GAME if sys.argv[1:] == ["publish"] else os.path.join(HERE, "..", "build", "eight-arcades")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

DRAW = r"""async (games) => {
  const { parse, pull } = await import(`${location.origin}/arcade/link.js`), { s, el, text } = await import(`${location.origin}/draw.js`);
  await document.fonts.ready;
  const LONG = "January February March April May June July August September October November December".split(" "), when = (m) => `${LONG[m % 12]} ${1981 + Math.floor(m / 12)}`, money = (v) => (v < 0 ? "-$" : "$") + Math.abs(v).toLocaleString("en");
  const chart = (c, r) => {            // what it was worth and where it was heading; how many finishes stayed open; the machines
    const W = 900, L = 74, R = 108, T = 30, P = 190, G = 58, C = 92, M = 84, H = T + P + G + C + G + M + 26, X = (m) => L + (W - L - R) * m / 36, n = c.line.length;
    const all = [...c.real, r.worth, ...c.line.map((v) => v.worth)], most = Math.max(4000, Math.ceil(Math.max(...all) / 2000) * 2000), least = Math.min(0, Math.floor(Math.min(...all) / 2000) * 2000);
    const y = (v) => T + P * (most - v) / (most - least), top = T + P + G, z = (v) => top + C * (1 - v / 100), base = top + C + G + M, g = s("svg", { viewBox: `0 0 ${W} ${H}`, class: "course", role: "img", "aria-label": c.say });
    const line = (pts, cls) => s("path", { d: pts.map(([a, b], i) => `${i ? "L" : "M"}${X(a).toFixed(1)} ${b.toFixed(1)}`).join(""), class: `line ${cls}` });
    g.append(text(L, T - 12, "Worth", { class: "strong" }), text(L, top - 12, "Games in 100 that stay open to the end, from here", { class: "strong" }), text(L, base - M - 12, "Machines on the floor", { class: "strong" }));
    for (let v = least; v <= most; v += most - least > 12000 ? 4000 : 2000) g.append(s("line", { x1: L, x2: W - R, y1: y(v), y2: y(v), class: v ? "grid" : "base" }), text(L - 8, y(v) + 5, money(v), { "text-anchor": "end" }));
    for (const v of [0, 50, 100]) g.append(s("line", { x1: L, x2: W - R, y1: z(v), y2: z(v), class: v ? "grid" : "base" }), text(L - 8, z(v) + 5, v, { "text-anchor": "end" }));
    for (const v of [0, 18]) g.append(s("line", { x1: L, x2: W - R, y1: base - M * v / 18, y2: base - M * v / 18, class: v ? "grid" : "base" }), text(L - 8, base - M * v / 18 + 5, v, { "text-anchor": "end" }));
    for (const m of [12, 24]) g.append(s("line", { x1: X(m), x2: X(m), y1: T, y2: base, class: "year" }));
    if (c.mark !== undefined) { const late = c.mark > 20; g.append(s("line", { x1: X(c.mark), x2: X(c.mark), y1: T - 6, y2: base, class: "shut" }), text(late ? X(c.mark) - 7 : Math.max(L + 62, X(c.mark) + 7), T - 12, c.marked, { "text-anchor": late ? "end" : "start", class: "strong" })); }
    const end = r.over === 2 ? 36 : r.months, there = c.line.map((v, i) => [i, v]);
    g.append(line(there.map(([i, v]) => [i, y(v.worth)]), "heading"), line([...c.real.map((v, i) => [i, y(v)]), [end, y(r.worth)]], "worthline"));
    g.append(line(there.map(([i, v]) => [i, z(v.open)]), "openline"));
    there.forEach(([i, v]) => g.append(s("circle", { cx: X(i), cy: z(v.open), r: 2.8, class: "odot" })));
    const last = [y(r.worth), y(c.line.at(-1).worth)];
    g.append(text(X(end) + 8, last[0] + 5, money(r.worth), { class: "strong" }));
    r.by.forEach((b) => {
      const here = r.machines.filter((m) => m.month <= b.month && (m.sold === null || m.sold > b.month)), strong = here.filter((m) => pull(r.R, m.kind, b.month) - (m.dear ? r.R.dear : 0) > r.R.over).length, w = (W - L - R) / 36 - 3, u = M / 18;
      if (strong) g.append(s("rect", { x: X(b.month) + 1.5, width: w, y: base - strong * u, height: strong * u, class: "strongbar" }));
      if (here.length > strong) g.append(s("rect", { x: X(b.month) + 1.5, width: w, y: base - here.length * u, height: (here.length - strong) * u - (strong ? 1.5 : 0), class: "weakbar" }));
    });
    for (const yr of [0, 1, 2]) g.append(text(X(yr * 12 + 6), base + 20, 1981 + yr, { "text-anchor": "middle" }));
    return g;
  };
  const title = (w) => w.toLowerCase().replace(/\b[a-z]/g, (x) => x.toUpperCase());
  const floor = (r) => {               // every machine, from the month it was bought to the month it went: black while it brings children in
    const W = 900, L = 128, R = 78, row = r.machines.length > 24 ? 13 : 16, T = 22, H = T + row * r.machines.length + 24, end = r.over === 2 ? 36 : r.months, X = (m) => L + (W - L - R) * m / 36, g = s("svg", { viewBox: `0 0 ${W} ${H}`, class: "course machines", role: "img", "aria-label": "Every machine, from the month it was bought to the month it went" });
    g.append(text(W - R + 8, T - 8, "Took", { class: "strong" }), text(0, T - 8, "Machine", { class: "strong" }));
    for (const m of [0, 12, 24, 36]) g.append(s("line", { x1: X(m), x2: X(m), y1: T, y2: H - 22, class: "year" }));
    r.machines.forEach((m, i) => {
      const y = T + i * row, last = m.sold === null ? end : Math.max(m.sold, m.month + 1);
      let weak = m.month; while (weak < last && pull(r.R, m.kind, weak) - (m.dear ? r.R.dear : 0) > r.R.over) weak++;
      if (weak > m.month) g.append(s("rect", { x: X(m.month), y: y + 3, width: X(weak) - X(m.month), height: row - 5, class: "strongbar" }));
      if (last > weak) g.append(s("rect", { x: X(weak), y: y + 3, width: X(last) - X(weak), height: row - 5, class: "weakbar" }));
      g.append(text(0, y + row - 3, title(r.R.kinds[m.kind][0])), text(W, y + row - 3, money(m.took), { "text-anchor": "end" }));
    });
    for (const yr of [0, 1, 2]) g.append(text(X(yr * 12 + 6), H - 4, 1981 + yr, { "text-anchor": "middle" }));
    return g;
  };
  return games.map((c, i) => {
    const r = parse(c.link), box = el("section", "", "arcade chapter"), one = el("div", "", "sheet leaf"), two = el("div", "", "sheet leaf"), key = el("p", "", "key"), wide = el("div", "", "wide");
    box.id = `game-${i + 1}`;
    [["worthline", "What it was worth"], ["heading", "What the middle finish from here was worth"], ["strongbar", "Machines that bring children in"], ["weakbar", "Machines at pull 3 or less"]].forEach(([k, w]) => { const v = el("span"); v.append(el("i", "", k), w); key.append(v); });
    wide.append(chart(c, r));
    one.append(el("p", `Game ${i + 1}`, "over"), el("h2", c.title), el("p", c.place, "place"), el("p", c.how, "lead"), key, wide);
    const put = (at, parts) => { for (const [a, b] of parts) at.append(el("h3", a), ...b.split("\n").map((t) => el("p", t))); };
    put(one, c.parts.slice(0, 2)); put(two, c.parts.slice(2));
    const all = el("div", "", "wide");
    all.append(floor(r)); two.prepend(el("h3", "Every machine"), all);
    const what = el("div", "", "what");
    what.append(el("h3", c.whats.length > 1 ? "Things changed, one at a time" : "One thing changed"));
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
}"""

LOOK = """
/* Eight Arcades. Written by tools/eightarcades.py in the reports repo: the report page's own look above, and the book's here. */
* { box-sizing:border-box; } html { scroll-padding-top:1rem; } body { margin:0; background:#121017; color:#f4ede4; font:400 1.06rem/1.6 Barlow, system-ui, sans-serif; }
.top { background:#0b090f; border-bottom:1px solid #453e50; } .top div { max-width:60rem; margin:0 auto; padding:.8rem 1rem; display:flex; flex-wrap:wrap; gap:.3rem 1.4rem; align-items:baseline; } .top a { color:#f0a070; text-decoration:none; } .top a:hover { text-decoration:underline; } .top .brand { font:400 1.35rem/1.2 Anton, Impact, sans-serif; color:#f4ede4; margin-right:auto; }
main { max-width:60rem; margin:0 auto; padding:1.5rem 1rem 3rem; }
.arcade a { color:var(--blue); } .arcade a.btn { display:inline-block; background:var(--ink); color:#fbfaf6; padding:.6rem 1.1rem; text-decoration:none; font-weight:600; border-radius:3px; } .arcade a.btn:hover { background:#3b3547; }
.front h1 { font:400 clamp(3.4rem, 14vw, 8.2rem)/.98 Anton, Impact, sans-serif !important; color:var(--spot); max-width:none !important; margin:.5rem 0 1rem !important; } .front .art { display:block; width:100%; margin:0 0 1.2rem; } .arcade .lead { font-size:1.25em; line-height:1.4; } .front .lead { font-size:1.5em; max-width:34ch; } .arcade .over { font-weight:700; color:var(--spot); margin:0; }
.contents ol { list-style:none; margin:0; padding:0; } .contents li { border-top:1px solid var(--line); padding:.42rem 0; } .contents .page-no { display:none; font-style:normal; } .contents a { font-size:1.12em; font-weight:700; text-decoration:none; color:var(--ink) !important; } .contents a:hover { text-decoration:underline; } .contents span { display:block; color:var(--soft); }
.arcade.chapter h2 { font-size:clamp(2rem, 6.5vw, 3rem); margin:0 0 .2rem; } .chapter .place { color:var(--soft); margin:0 0 .6rem; }
.course { display:block; width:100%; margin-top:.4rem; } .arcade .line.worthline { stroke:var(--spot); stroke-width:2.8; } .arcade .line.heading { stroke:var(--blue); stroke-width:2.2; stroke-dasharray:7 4; } .arcade .line.openline { stroke:var(--ink); stroke-width:2; } .arcade .odot { fill:var(--ink); } .arcade .strongbar { fill:var(--ink); } .arcade .weakbar { fill:#b9b4bd; }
.arcade .key i.worthline { background:var(--spot); height:4px; vertical-align:.25em; } .arcade .key i.heading { background:var(--blue); height:4px; vertical-align:.25em; } .arcade .key i.strongbar { background:var(--ink); } .arcade .key i.weakbar { background:#b9b4bd; }
.what { border-top:4px solid var(--ink); margin-top:1.4rem; } .arcade .what h3 { margin-top:.7rem; } .change { margin:0 0 1rem; } .arcade .barrow { display:grid; grid-template-columns:6.5rem minmax(0,1fr) 6rem; gap:.8rem; align-items:center; max-width:none; margin:.15rem 0; } .barrow .track, .worth .track { background:#ebe7df; height:16px; display:block; position:relative; } .barrow i { display:block; height:16px; background:#a7a2ab; } .barrow.new i { background:var(--spot); } .barrow b { font-weight:700; }
.arcade .moral { border:3px solid var(--ink); padding:.8rem 1.1rem; font:700 1.5em/1.2 'Barlow Condensed', sans-serif; margin:1.5rem 0 0; max-width:none; }
.habits thead th:nth-child(n+2), .habits td { text-align:right !important; font-variant-numeric:tabular-nums; white-space:nowrap; } .habits th, .habits td { padding:.24rem 0 .24rem .7rem !important; } .habits th:first-child { padding-left:0 !important; } .habits .good { color:#1f6b36; font-weight:700; } .habits .bad { color:#a3170f; font-weight:700; } .arcade .machines text { font-size:12.5px; } .habits small { font-weight:400; margin-right:.5rem; } .habits .group th { font:700 1.2em/1.2 'Barlow Condensed', sans-serif; padding-top:.8rem !important; border-bottom:2px solid var(--ink); } .habits .plain th, .habits .plain td { background:#ebe7df; font-weight:700; }
.arcade .try { padding-left:1.5rem; max-width:44rem; } .arcade .try li { margin:.55rem 0; } .arcade .wide { overflow-x:auto; }
@media (max-width:680px) { .chapter .course { width:680px; } .arcade .barrow { grid-template-columns:5rem minmax(0,1fr) 4.6rem; gap:.5rem; } .habits { font-size:.88em; } .habits th, .habits td { padding-left:.4rem !important; } .habits small { display:block; margin:0; } .habits thead th:nth-child(n+2) { width:4.6rem; } }
@page { size:A4; margin:13mm 15mm 15mm; @bottom-right { content:counter(page); font:400 10pt Barlow, sans-serif; color:#444; } @bottom-left { content:"Arcade: Eight Arcades"; font:400 10pt Barlow, sans-serif; color:#444; } }
@page :first { @bottom-right { content:""; } @bottom-left { content:""; } }
@media print {
  :root { color-scheme:light; } body { background:#fff; color:#000; font-size:11pt; } main { max-width:none; padding:0; } .top, .screen { display:none !important; } .arcade { --sheet:#fff; font-size:12pt; line-height:1.45; } #habits, #habits2 { font-size:11pt; } .arcade .sheet { padding:0; margin:0; } .arcade a { color:inherit; text-decoration:none; }
  .leaf { break-after:page; } .leaf.end { break-after:auto; } .contents .page-no { display:inline; float:right; } .front h1 { font-size:86pt !important; } .front .art { margin-top:6mm; }
  .barrow .track, .barrow i, .arcade svg, .key i, .habits .plain th, .habits .plain td { print-color-adjust:exact; -webkit-print-color-adjust:exact; } .what, .change, .moral { break-inside:avoid; }
}
"""
FONTS = "https://fonts.googleapis.com/css2?family=Anton&family=Barlow:wght@400;600;700&family=Barlow+Condensed:wght@700&display=swap"


def main():
    words.facts()
    told = words.chapters()
    os.makedirs(OUT, exist_ok=True)
    if OUT != GAME:
        os.makedirs(os.path.join(OUT, "..", "assets"), exist_ok=True)
        shutil.copyfile(os.path.join(GAME, "..", "assets", "series-key.jpg"), os.path.join(OUT, "..", "assets", "series-key.jpg"))
    server = serve.Server(("127.0.0.1", 0), functools.partial(serve.Handler, directory=SITE))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with open(os.path.join(SITE, "arcade", "game.css")) as f:
        css = f.read()
    with open(os.path.join(OUT, "eight-arcades.css"), "w") as f:
        f.write(css.split("/* the page round the report")[0] + LOOK)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        g = b.new_page(viewport=dict(width=1000, height=900))
        g.on("pageerror", lambda e: sys.exit(f"the page failed: {e}"))
        g.goto(f"http://127.0.0.1:{server.server_address[1]}/arcade/")
        made = g.evaluate(DRAW, told)
        ends = words.study()
        # the cover, the list, the introduction, two pages for each game, and the pages at the end
        listed = [("introduction", "Introduction", "What this book is for, and how to read the charts", 3)]
        listed += [(f"game-{i + 1}", c["title"], c["about"], 4 + 2 * i) for i, c in enumerate(told)]
        listed += [(at, t, line, 20 + i) for i, (at, t, line, _) in enumerate(ends)]
        pages = 19 + len(ends)
        rows = "".join(f'<li><a href="#{at}">{html.escape(t)}<i class="page-no">{n}</i></a><span>{html.escape(line)}</span></li>' for at, t, line, n in listed)
        last = "".join(f'<section class="arcade" id="{at}"><div class="sheet leaf{" end" if i == len(ends) - 1 else ""}"><h2>{html.escape(t)}</h2>{body}</div></section>' for i, (at, t, _, body) in enumerate(ends))
        page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Arcade: Eight Arcades</title>
<meta name="description" content="A strategy guide to Arcade, a management game for the Atari 2600: eight arcades, where each was won or lost, and what each habit is worth over thousands of games.">
<meta name="theme-color" content="#121017">
<link rel="canonical" href="https://keepers.retroverse.studio/arcade/eight-arcades.html">
ICON
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS.replace('&', '&amp;')}">
<link rel="stylesheet" href="eight-arcades.css">
</head>
<body>
<div class="top"><div><a class="brand" href="./">Arcade</a><a href="./#play">Play</a><a href="manual.html">Manual</a><a href="https://reports.retroverse.studio/arcade/samples.html">The eight reports</a></div></div>
<main>
<section class="arcade front"><div class="sheet leaf">
<p class="over">Keepers: Arcade</p>
<h1>Eight Arcades</h1>
<p class="lead">Where eight games were won or lost, and what to try in your next one</p>
<img class="art" src="../assets/series-key.jpg" alt="{words.ART}">
<p>A strategy guide for players of <i>Arcade</i> on the Atari 2600.</p>
<p class="screen"><a class="btn" href="eight-arcades.pdf">Download the guide (PDF, {pages} pages)</a></p>
<p class="small">RetroVerse Studios, 2026. Made with the help of generative AI models, under the direction of Michael Borck. <a href="https://github.com/retroverse-studios/keepers/blob/main/AI-USE.md">How AI is used</a>.</p>
</div></section>
<section class="arcade contents"><div class="sheet leaf"><h2>Contents</h2><ol>{rows}</ol></div></section>
<section class="arcade" id="introduction"><div class="sheet leaf"><h2>Introduction</h2>{words.introduction()}</div></section>
{"".join(made)}
{last}
</main>
</body>
</html>
"""
        with open(os.path.join(GAME, "index.html")) as f:
            page = page.replace("ICON", next(line.strip() for line in f if 'rel="icon"' in line))
        with open(os.path.join(OUT, "eight-arcades.html"), "w") as f:
            f.write(page)
        g.goto("file://" + os.path.realpath(os.path.join(OUT, "eight-arcades.html")))
        g.evaluate("document.fonts.ready")
        g.pdf(path=os.path.join(OUT, "eight-arcades.pdf"), prefer_css_page_size=True, print_background=True)
        b.close()
    size = subprocess.run(["pdfinfo", os.path.join(OUT, "eight-arcades.pdf")], capture_output=True, text=True).stdout
    if f"Pages:           {pages}\n" not in size:
        sys.exit(f"the list of pages is for {pages}: {size}")
    print(f"{len(told)} games, {pages} pages")


if __name__ == "__main__":
    main()
