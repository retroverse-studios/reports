"""Eight Fields: the simulated games of Airfield as a strategy guide.

    python3 tools/eightfields.py            writes a draft to look at, in build/eight-fields
    python3 tools/eightfields.py publish    writes the book beside Airfield's own page, in the repo next to
                                          this one. That folder goes on the web when it is pushed

The same way as eightparks.py: Chrome draws the charts, one of them with the
report page's own code, and the result is saved as a plain page that opens
with no script, and prints. The numbers in the words are read from
build/fields.json and build/field-*.json (tools/fields.py and
tools/field_study.py), and facts() in field_words.py stops the build if one of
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
import serve                        # noqa: E402
import field_words as words          # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, "..", "site")
GAME = os.path.join(HERE, "..", "..", "keepers", "site", "airfield")
OUT = GAME if sys.argv[1:] == ["publish"] else os.path.join(HERE, "..", "build", "eight-fields")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

DRAW = r"""async (games) => {
  const { parse } = await import(`${location.origin}/airfield/link.js`), { plan, field } = await import(`${location.origin}/airfield/game.js`), { default: ART } = await import(`${location.origin}/airfield/planes.js`), { s, el, text } = await import(`${location.origin}/draw.js`);
  await document.fonts.ready;
  const ALL = 40, money = (v) => (v < 0 ? "-$" : "$") + Math.abs(v).toLocaleString("en"), low = (w) => w[0] + w.slice(1).toLowerCase();
  const chart = (c, r) => {            // what it was worth and where it was heading; how many finishes stayed open; the planes of each year
    const W = 900, L = 78, R = 92, T = 30, P = 190, G = 58, C = 92, M = 74, H = T + P + G + C + G + M + 26, X = (n) => L + (W - L - R) * n / ALL;
    const all = [...c.real, r.worth, ...c.line.map((v) => v.worth)], step = Math.max(...all) > 50000 ? 20000 : Math.max(...all) > 24000 ? 10000 : 5000, most = Math.ceil(Math.max(...all) / step) * step, least = Math.min(0, Math.floor(Math.min(...all) / step) * step);
    const y = (v) => T + P * (most - v) / (most - least), top = T + P + G, z = (v) => top + C * (1 - v / 100), base = top + C + G + M, g = s("svg", { viewBox: `0 0 ${W} ${H}`, class: "course", role: "img", "aria-label": c.say });
    const line = (pts, cls) => s("path", { d: pts.map(([a, b], i) => `${i ? "L" : "M"}${X(a).toFixed(1)} ${b.toFixed(1)}`).join(""), class: `line ${cls}` });
    g.append(text(L, T - 12, "Worth", { class: "strong" }));
    for (let v = least; v <= most; v += step) g.append(s("line", { x1: L, x2: W - R, y1: y(v), y2: y(v), class: v ? "grid" : "base" }), text(L - 8, y(v) + 5, money(v), { "text-anchor": "end" }));
    for (const v of [0, 50, 100]) g.append(s("line", { x1: L, x2: W - R, y1: z(v), y2: z(v), class: v ? "grid" : "base" }), text(L - 8, z(v) + 5, v, { "text-anchor": "end" }));
    const sky = Math.ceil(Math.max(...r.years.map((v) => v.landed + v.full + v.grass)) / 50) * 50; for (const v of [0, sky]) g.append(s("line", { x1: L, x2: W - R, y1: base - M * v / sky, y2: base - M * v / sky, class: v ? "grid" : "base" }), text(L - 8, base - M * v / sky + 5, v, { "text-anchor": "end" }));
    for (let n = 4; n < ALL; n += 4) g.append(s("line", { x1: X(n), x2: X(n), y1: T, y2: base, class: "year" }));
    if (c.mark !== null) { const late = c.mark > 24; g.append(s("line", { x1: X(c.mark), x2: X(c.mark), y1: T - 6, y2: base, class: "shut" }), text(late ? X(c.mark) - 7 : Math.max(L + 62, X(c.mark) + 7), T - 12, c.marked, { "text-anchor": late ? "end" : "start", class: "strong" })); }
    g.append(text(L, top - 12, "Games in 100 that stay open to the end, from here", { class: "strong halo" }), text(L, base - M - 12, "Planes each year", { class: "strong halo" }));
    const end = r.over === 1 ? ALL : r.seasons, there = c.line.map((v, i) => [i, v]);
    g.append(line(there.map(([i, v]) => [i, y(v.worth)]), "heading"), line([...c.real.map((v, i) => [i, y(v)]), [end, y(r.worth)]], "worthline"));
    g.append(line(there.map(([i, v]) => [i, z(v.open)]), "openline"));
    there.forEach(([i, v]) => g.append(s("circle", { cx: X(i), cy: z(v.open), r: 2.8, class: "odot" })));
    g.append(text(X(end) + 8, y(r.worth) + 5, money(r.worth), { class: "strong halo" }));
    r.years.forEach((v, i) => { const x = X(i * 4) + 9, width = X(4) - X(0) - 18, a = M * v.landed / sky, b = M * (v.full + v.grass) / sky; g.append(s("rect", { x, width, y: base - a, height: a, class: "landed" })); if (b >= 1) g.append(s("rect", { x, width, y: base - a - b, height: Math.max(1, b - 1.5), class: "flown" })); });
    for (let yr = 0; yr < 10; yr++) g.append(text(X(yr * 4 + 2), base + 20, 1946 + yr, { "text-anchor": "middle" }));
    return g;
  };
  const stage = el("div");             // the report's chart asks how wide its place is
  stage.style.cssText = "width:900px;position:absolute;left:0;top:0"; document.body.append(stage);
  const made = games.map((c, i) => {
    const r = parse(c.link), box = el("section", "", "airfield chapter"), one = el("div", "", "sheet leaf"), two = el("div", "", "sheet leaf"), key = el("p", "", "key"), wide = el("div", "", "wide");
    box.id = `game-${i + 1}`;
    const keys = (at, list) => list.forEach(([k, w]) => { const v = el("span"); v.append(el("i", "", k), w); at.append(v); });
    keys(key, [["worthline", "What it was worth"], ["heading", "What the middle finish from here was worth"], ["landed", "Planes that landed"], ["flown", "Planes that flew on"]]);
    wide.append(chart(c, r));
    one.append(el("p", `Field ${i + 1}`, "over"), el("h2", c.title), el("p", c.place, "place"), el("p", c.how, "lead"), key, wide);
    const put = (at, parts) => { for (const [a, b] of parts) at.append(el("h3", a), ...b.split("\n").map((t) => el("p", t))); };
    put(one, c.parts.slice(0, 2));
    const all = el("div", "", "wide pens"), k2 = el("p", "", "key");
    field(r, stage); all.append(stage.querySelector("svg.chart"));
    keys(k2, [["spot", "A place in use"], ...(r.end.hangars ? [["shed", "With a hangar over it"]] : []), ...(r.hired ? [["hand", "A hand at work"]] : [])]);
    two.append(el("h3", "What there was on the field"), k2, all);
    put(two, c.parts.slice(2));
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
  const best = parse(games[0].link), part = (box) => { plan(best, stage, " "); const g = stage.querySelector("svg"); g.setAttribute("viewBox", box); g.removeAttribute("role"); g.removeAttribute("aria-label"); g.setAttribute("aria-hidden", "true"); return g.outerHTML; };
  return [made, [part("0 0 960 104"), part("0 192 960 188")], games.map((c) => { const r = parse(c.link); return [r.worth, r.seasons, r.over]; })];
}"""

LOOK = """
/* Eight Fields. Written by tools/eightfields.py in the reports repo: the report page's own look above, and the book's here. */
* { box-sizing:border-box; } html { scroll-padding-top:1rem; } body { margin:0; background:#c3d9ea; color:#14254a; font:400 1.06rem/1.6 Barlow, system-ui, sans-serif; }
.top { background:#14254a; } .top div { max-width:60rem; margin:0 auto; padding:.8rem 1rem; display:flex; flex-wrap:wrap; gap:.3rem 1.4rem; align-items:baseline; } .top a { color:#fff; text-decoration:none; } .top a:hover { text-decoration:underline; } .top .brand { font:700 1.5rem/1.2 'Barlow Condensed', sans-serif; margin-right:auto; }
main { max-width:60rem; margin:0 auto; padding:1.5rem 1rem 3rem; }
.airfield a { color:#1d4f96; } .airfield a.btn { display:inline-block; background:#fff; color:#14254a; padding:.6rem 1.1rem; text-decoration:none; font-weight:600; border-radius:4px; } .airfield a.btn:hover { background:#e2edf7; }
.front .poster { --turf:#37602c; --mown:#3f6b33; background:linear-gradient(90deg, var(--mown) 50%, var(--turf) 50%) 0 0 / 5% 100%; color:#fff; margin:0 0 1.2rem; } .front .plan { display:block; width:100%; } .front .plan .grass, .front .plan .mown { fill:none; } .front .words2 { padding:1.6rem 2rem; }
.front .poster h1 { font-size:clamp(4.2rem, 19vw, 11.5rem); line-height:.9; max-width:none; margin:1rem 0 1.4rem; text-transform:uppercase; letter-spacing:.02em; text-align:center; } .front .poster p { max-width:none; } .airfield .front-lead { font-size:1.5em; line-height:1.35; max-width:32ch; margin:0 0 1.6rem; } .front .poster .small { color:#e6efe2; } .front .poster .small a { color:#fff; }
.airfield .lead { font-size:1.2em; line-height:1.4; } .airfield .over { font-weight:700; color:var(--mag); margin:0; }
.contents ol { list-style:none; margin:0; padding:0; } .contents li { border-top:1px solid var(--line); padding:.42rem 0; } .contents .page-no { display:none; font-style:normal; } .contents a { font-size:1.12em; font-weight:700; text-decoration:none; color:var(--ink) !important; } .contents a:hover { text-decoration:underline; } .contents span { display:block; color:var(--soft); }
.airfield.chapter h2 { font-size:clamp(2rem, 6.5vw, 3rem); margin:0 0 .2rem; } .chapter .place { color:var(--soft); margin:0 0 .6rem; }
.course { display:block; width:100%; margin-top:.4rem; } .airfield .line.worthline { stroke:var(--blue); stroke-width:2.8; } .airfield .line.heading { stroke:var(--mag); stroke-width:2.2; stroke-dasharray:7 4; } .airfield .line.openline { stroke:var(--ink); stroke-width:2; } .airfield .odot { fill:var(--ink); } .airfield .landed { fill:#5b7f3c; } .airfield .flown { fill:#b9cbe2; }
.airfield .key i.worthline { background:var(--blue); height:4px; vertical-align:.25em; } .airfield .key i.heading { background:var(--mag); height:4px; vertical-align:.25em; } .airfield .key i.landed { background:#5b7f3c; } .airfield .key i.flown { background:#b9cbe2; } .airfield .leaf > h3:first-child { margin-top:0; }
.what { border-top:4px solid var(--ink); margin-top:1.4rem; } .airfield .what h3 { margin-top:.7rem; } .change { margin:0 0 1rem; } .airfield .barrow { display:grid; grid-template-columns:6.5rem minmax(0,1fr) 6rem; gap:.8rem; align-items:center; max-width:none; margin:.15rem 0; } .barrow .track { background:#edf1f5; height:16px; display:block; position:relative; } .barrow i { display:block; height:16px; background:#9aa5b8; } .barrow.new i { background:var(--blue); } .barrow b { font-weight:700; }
.airfield .moral { border:3px solid var(--ink); padding:.8rem 1.1rem; font:700 1.6em/1.2 'Barlow Condensed', sans-serif; margin:1.5rem 0 0; max-width:none; }
.habits thead th:nth-child(n+2), .habits td { text-align:right !important; font-variant-numeric:tabular-nums; white-space:nowrap; } .habits th, .habits td { padding:.24rem 0 .24rem .7rem !important; } .habits th:first-child { padding-left:0 !important; } .habits .good { color:#1f6b36; font-weight:700; } .habits .bad { color:#a11a34; font-weight:700; } .habits small { font-weight:400; margin-right:.5rem; } .habits .group th { font:700 1.3em/1.2 'Barlow Condensed', sans-serif; padding-top:.8rem !important; border-bottom:2px solid var(--ink); } .habits .plain th, .habits .plain td { background:#e6eef6; font-weight:700; }
.airfield .try { padding-left:1.5rem; max-width:44rem; } .airfield .try li { margin:.55rem 0; } .airfield .wide { overflow-x:auto; }
@media (max-width:680px) { .chapter .course, .chapter .pens .chart, #lean .course { width:680px; } .front .words2 { padding:1.1rem 1rem; } .airfield .barrow { grid-template-columns:5rem minmax(0,1fr) 4.6rem; gap:.5rem; } .habits { font-size:.88em; } .habits th, .habits td { padding-left:.4rem !important; } .habits small { display:block; margin:0; } .habits thead th:nth-child(n+2) { width:4.6rem; } }
@page { size:A4; margin:13mm 15mm 15mm; @bottom-right { content:counter(page); font:400 10pt Barlow, sans-serif; color:#444; } @bottom-left { content:"Airfield: Eight Fields"; font:400 10pt Barlow, sans-serif; color:#444; } }
@page :first { @bottom-right { content:""; } @bottom-left { content:""; } }
@media print {
  :root { color-scheme:light; } body { background:#fff; color:#000; font-size:11pt; } main { max-width:none; padding:0; } .top, .screen { display:none !important; } .airfield { --sheet:#fff; font-size:12pt; line-height:1.45; } #habits, #habits2, #habits3 { font-size:11pt; } .airfield .sheet { padding:0; margin:0; } .airfield a { color:inherit; text-decoration:none; }
  .leaf { break-after:page; } .leaf.end { break-after:auto; } .contents .page-no { display:inline; float:right; } .front .poster { height:264mm; display:flex; flex-direction:column; margin:0; } .front .words2 { padding:10mm 12mm; flex:1; display:flex; flex-direction:column; } .front .poster h1 { font-size:150pt; margin:14mm 0 16mm; } .front .front-lead { font-size:21pt; margin-bottom:auto; } .front .poster .small a { color:#fff; }
  .airfield .poster, .barrow .track, .barrow i, .airfield svg, .key i, .habits .plain th, .habits .plain td { print-color-adjust:exact; -webkit-print-color-adjust:exact; } .what, .change, .moral { break-inside:avoid; }
}
"""
FONTS = "https://fonts.googleapis.com/css2?family=Barlow:wght@400;600;700&family=Barlow+Condensed:wght@700&display=swap"


def main():
    words.facts()
    told = words.chapters()
    os.makedirs(OUT, exist_ok=True)
    server = serve.Server(("127.0.0.1", 0), functools.partial(serve.Handler, directory=SITE))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with open(os.path.join(SITE, "airfield", "game.css")) as f:
        css = f.read()
    with open(os.path.join(OUT, "eight-fields.css"), "w") as f:
        f.write(css.split("/* the page round the report")[0] + LOOK)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        g = b.new_page(viewport=dict(width=1000, height=900))
        g.on("pageerror", lambda e: sys.exit(f"the page failed: {e}"))
        g.goto(f"http://127.0.0.1:{server.server_address[1]}/airfield/")
        made, (strip, apron), ended = g.evaluate(DRAW, told)
        assert ended == [[v["worth"], v["seasons"], v["over"]] for v in words.GAMES], ended
        ends = words.study()
        # the cover, the list, the introduction, two pages for each field, and the pages at the end
        listed = [("introduction", "Introduction", "What this book is for, and how to read the charts", 3)]
        listed += [(f"game-{i + 1}", c["title"], c["about"], 4 + 2 * i) for i, c in enumerate(told)]
        listed += [(at, t, line, 20 + i) for i, (at, t, line, _) in enumerate(ends)]
        pages = 19 + len(ends)
        rows = "".join(f'<li><a href="#{at}">{html.escape(t)}<i class="page-no">{n}</i></a><span>{html.escape(line)}</span></li>' for at, t, line, n in listed)
        last = "".join(f'<section class="airfield" id="{at}"><div class="sheet leaf{" end" if i == len(ends) - 1 else ""}"><h2>{html.escape(t)}</h2>{body}</div></section>' for i, (at, t, _, body) in enumerate(ends))
        page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Airfield: Eight Fields</title>
<meta name="description" content="A strategy guide to Airfield, a management game for the Atari 2600: eight country airfields, where each was won or lost, and what each habit is worth over thousands of games.">
<meta name="theme-color" content="#14254a">
<link rel="canonical" href="https://keepers.retroverse.studio/airfield/eight-fields.html">
ICON
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS.replace('&', '&amp;')}">
<link rel="stylesheet" href="eight-fields.css">
</head>
<body>
<div class="top"><div><a class="brand" href="./">Airfield</a><a href="./#play">Play</a><a href="manual.html">Manual</a><a href="https://reports.retroverse.studio/airfield/samples.html">The eight reports</a></div></div>
<main>
<section class="airfield front"><div class="poster leaf">
{strip}
<div class="words2">
<p>Keepers: Airfield</p>
<h1>Eight Fields</h1>
<p class="front-lead">Where eight games were won or lost, and what to try in your next one</p>
<p>A strategy guide for players of <i>Airfield</i> on the Atari 2600.</p>
<p class="screen"><a class="btn" href="eight-fields.pdf">Download the guide (PDF, {pages} pages)</a></p>
<p class="small">RetroVerse Studios, 2026. Made with the help of generative AI models, under the direction of Michael Borck. <a href="https://github.com/retroverse-studios/keepers/blob/main/AI-USE.md">How AI is used</a>.</p>
</div>
{apron}
</div></section>
<section class="airfield contents"><div class="sheet leaf"><h2>Contents</h2><ol>{rows}</ol></div></section>
<section class="airfield" id="introduction"><div class="sheet leaf"><h2>Introduction</h2>{words.introduction()}</div></section>
{"".join(made)}
{last}
</main>
</body>
</html>
"""
        with open(os.path.join(GAME, "index.html")) as f:
            page = page.replace("ICON", next(line.strip() for line in f if 'rel="icon"' in line))
        with open(os.path.join(OUT, "eight-fields.html"), "w") as f:
            f.write(page)
        g.goto("file://" + os.path.realpath(os.path.join(OUT, "eight-fields.html")))
        g.evaluate("document.fonts.ready")
        g.pdf(path=os.path.join(OUT, "eight-fields.pdf"), prefer_css_page_size=True, print_background=True)
        b.close()
    size = subprocess.run(["pdfinfo", os.path.join(OUT, "eight-fields.pdf")], capture_output=True, text=True).stdout
    if f"Pages:           {pages}\n" not in size:
        sys.exit(f"the list of pages is for {pages}: {size}")
    print(f"{len(told)} fields, {pages} pages")


if __name__ == "__main__":
    main()
