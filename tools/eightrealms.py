"""Eight Realms: the simulated games of Stake & Claim as a book to learn from.

    python3 tools/eightrealms.py            writes a draft to look at, in build/eight-realms
    python3 tools/eightrealms.py publish    writes the book beside Stake & Claim's own page, in the repo next to
                                            this one. That folder goes on the web when it is pushed

The report page's own code draws the maps, in Chrome, and the result is saved
as a plain page: it opens with no script, and it prints. The numbers in the
words are read from build/realms.json and build/realm-*.json (tools/realms.py
and tools/realm_study.py), and facts() stops the build if one of the things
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
import realm_words as words         # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, "..", "site")
GAME = os.path.join(HERE, "..", "..", "stake-and-claim", "site")
OUT = GAME if sys.argv[1:] == ["publish"] else os.path.join(HERE, "..", "build", "eight-realms")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

DRAW = r"""async (games) => {
  const { map, turned } = await import(`${location.origin}/stake-and-claim/game.js`), { parse } = await import(`${location.origin}/stake-and-claim/link.js`), { s, el, text } = await import(`${location.origin}/draw.js`);
  await document.fonts.ready;
  const REALM = ["red", "blue"], NAME = ["Red", "Blue"];
  const chart = (c, r) => {            // squares above, and under them, on the same turns, red's chance of winning
    const W = 900, L = 56, R = 104, T = 30, P = 180, G = 58, C = 150, H = T + P + G + C + 34, all = r.steps.length / 2, x = (n) => L + (W - L - R) * n / Math.ceil(all), most = Math.ceil(Math.max(...r.steps.flatMap((v) => v.held)) / 10) * 10;
    const y = (v) => T + P * (1 - v / most), top = T + P + G, z = (v) => top + C * (1 - v), g = s("svg", { viewBox: `0 0 ${W} ${H}`, class: "course", role: "img", "aria-label": c.say });
    g.append(text(L, T - 12, "Squares", { class: "strong" }), text(L, top - 12, "Red\u2019s chance of winning from here", { class: "strong" }));
    for (let v = 0; v <= most; v += 10) g.append(s("line", { x1: L, x2: W - R, y1: y(v), y2: y(v), class: v ? "ring" : "rim" }), text(L - 8, y(v) + 5, v, { "text-anchor": "end" }));
    for (const v of [0, .5, 1]) g.append(s("line", { x1: L, x2: W - R, y1: z(v), y2: z(v), class: v === .5 ? "even" : v ? "ring" : "rim" }), text(L - 8, z(v) + 5, v * 100, { "text-anchor": "end" }));
    const t = turned(r), far = x((t.at + 1) / 2), end = far > W - 330;
    g.append(s("line", { x1: far, x2: far, y1: T - 6, y2: y(0), class: "turnline" }), text(far + (end ? -7 : 7), T - 12, `${{ siege: "At the home", lead: "Ahead for good", level: "Level for good", away: "Pulled away" }[t.kind]}, turn ${r.steps[t.at].turn}`, { "text-anchor": end ? "end" : "start", class: "turnword" }));
    const dx = x(c.decided - 1), late = dx > W - 330, near = c.chance.filter(([n]) => (late ? n <= c.decided && n > c.decided - 12 : n >= c.decided && n < c.decided + 12)), low = near.filter((q) => q[1] < .25).length > near.filter((q) => q[1] > .75).length ? z(1) + 20 : z(0) - 8;
    g.append(s("line", { x1: dx, x2: dx, y1: top - 6, y2: z(0), class: "decided" }), text(dx + (late ? -7 : 7), low, c.decided > 1 ? `As good as won, turn ${c.decided}` : "As good as won from the start", { "text-anchor": late ? "end" : "start", class: "strong" }));
    for (const p of [1, 0]) g.append(s("path", { d: `M${x(0)} ${y(1).toFixed(1)}` + r.steps.map((v, i) => `H${x((i + 1) / 2).toFixed(1)}V${y(v.held[p]).toFixed(1)}`).join(""), class: `line ${REALM[p]}` }));
    const last = r.steps.at(-1).held, ends = last.map(y), hi = ends[0] <= ends[1] ? 0 : 1, gap = 20 - Math.abs(ends[0] - ends[1]);
    if (gap > 0) { ends[hi] -= gap / 2; ends[1 - hi] += gap / 2; }
    for (const p of [0, 1]) g.append(text(x(all) + 9, ends[p] + 5, `${NAME[p]} ${last[p]}`, { class: "strong" }));
    const pts = [...c.chance.map(([n, v]) => [n - 1, v]), [all, [1, 0, .5][r.winner]]];
    g.append(s("path", { d: `M${x(0)} ${z(.5)}` + pts.map(([n, v]) => `L${x(n).toFixed(1)} ${z(v).toFixed(1)}`).join("") + `L${x(pts.at(-1)[0])} ${z(.5)}z`, class: "swing" }), s("path", { d: pts.map(([n, v], i) => `${i ? "L" : "M"}${x(n).toFixed(1)} ${z(v).toFixed(1)}`).join(""), class: "odds" }));
    c.chance.forEach(([n, v]) => { const d = s("circle", { cx: x(n - 1), cy: z(v), r: 3.2, class: "odot" }); d.append(s("title", {}, `Turn ${n}: ${Math.round(v * 100)} in 100`)); g.append(d); });
    for (const yy of [y(0) + 18, z(0) + 20]) for (let n = 1; n <= all; n += n === 1 ? 9 : 10) g.append(text(x(n - 1), yy, n === 1 ? "turn 1" : n, { "text-anchor": n === 1 ? "start" : "middle" }));
    return g;
  };
  return games.map((c, i) => {
    const r = parse(c.link), box = el("section", "", "stake-and-claim chapter"), one = el("div", "", "sheet leaf"), two = el("div", "", "sheet leaf"), pair = el("div", "", "boards");
    const settled = r.steps[turned(r).at].turn;
    r.two = true;                       // the book says Red and Blue
    box.id = `game-${i + 1}`;
    const key = el("p", "", "key"), wide = el("div", "", "wide");
    wide.append(chart(c, r));
    REALM.forEach((t, k) => { const v = el("span"); v.append(el("i", "", t), NAME[k]); key.append(v); });
    one.append(el("p", `Game ${i + 1}`, "over"), el("h2", c.title), el("p", c.place, "place"), el("p", c.how, "lead"), key, wide);
    c.boards.forEach((b) => {
      const f = el("figure"), v = r.steps.find((q) => q.turn === b.turn && q.p === b.player), who = NAME[b.player], over = b.after && v === r.steps.at(-1);
      f.append(el("p", b.after ? `Turn ${b.turn}, after ${who} moved` : `Turn ${b.turn}, before ${who} moves`, "at"), map(r, b.after ? v.after : v.before, b.words, { rings: b.ring }), el("figcaption", b.words));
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
      [["As it was", w.was, ""], ["Changed", w.now, "new"]].forEach(([n, v, cls]) => { const row = el("p", "", `bar ${cls}`), track = el("span", "", "track"), k = el("i"); k.style.width = `${Math.max(.6, v)}%`; track.append(k); row.append(el("span", n), track, el("b", `${v} in 100`)); d.append(row); });
      what.append(d);
    });
    two.append(what, el("p", c.last, "moral"));
    box.append(one, two);
    return [box.outerHTML, settled];
  });
}"""

LOOK = """
/* Eight Realms. Written by tools/eightrealms.py in the reports repo: the report page's own look above, and the book's here. */
* { box-sizing:border-box; } html { scroll-padding-top:1rem; } body { margin:0; background:#14201a; color:#f1e7c9; font:400 1.06rem/1.6 Spectral, Georgia, serif; }
.top { background:#0d1511; border-bottom:1px solid #3b5244; } .top div { max-width:60rem; margin:0 auto; padding:.8rem 1rem; display:flex; flex-wrap:wrap; gap:.3rem 1.4rem; align-items:baseline; } .top a { color:#e0b84a; text-decoration:none; } .top a:hover { text-decoration:underline; } .top .brand { font:400 1.4rem/1.2 'IM Fell English', Georgia, serif; color:#f1e7c9; margin-right:auto; }
main { max-width:60rem; margin:0 auto; padding:1.5rem 1rem 3rem; }
.stake-and-claim a.btn { display:inline-block; background:var(--ink); color:#f4ecd8; border-color:var(--ink); padding:.6rem 1.1rem; text-decoration:none; } .stake-and-claim a.btn:hover:not(:disabled):hover { background:#4a3f2d; } .stake-and-claim a { color:var(--blue); }
.front h1 { font-size:clamp(3.2rem, 12vw, 6.2rem) !important; margin:.4rem 0 .8rem !important; } .front .art { display:block; width:100%; margin:0 0 1.2rem; } .stake-and-claim .lead { font:400 1.28em/1.4 'IM Fell English', Georgia, serif; } .stake-and-claim .over { font-weight:700; color:var(--gold); margin:0; } .front .over { text-align:center; max-width:none !important; }
.front .lead { text-align:center; margin:0 auto 1.4rem !important; font-size:1.45em !important; text-wrap:balance; }
.contents ol { list-style:none; margin:0; padding:0; } .contents li { border-top:1px solid var(--line); padding:.4rem 0; } .contents .page-no { display:none; font-style:normal; } .contents a { font-size:1.12em; font-weight:700; text-decoration:none; color:var(--ink) !important; } .contents a:hover { text-decoration:underline; } .contents span { display:block; color:var(--soft); }
.stake-and-claim.chapter h2 { font-size:clamp(1.9rem, 6vw, 2.7rem); margin:0 0 .2rem; } .stake-and-claim.chapter h2::after { display:none; } .chapter .place { color:var(--soft); margin:0 0 .6rem; }
.course { display:block; width:100%; margin-top:.4rem; } .stake-and-claim .even { stroke:var(--soft); stroke-dasharray:2 5; } .stake-and-claim .odds { fill:none; stroke:var(--ink); stroke-width:2.2; stroke-linejoin:round; } .stake-and-claim .swing { fill:#e2d5b6; } .stake-and-claim .odot { fill:var(--ink); stroke:var(--sheet); stroke-width:1; } .stake-and-claim .decided { stroke:var(--ink); stroke-width:1.5; }
.boards { display:grid; grid-template-columns:repeat(2, minmax(0,1fr)); gap:1.4rem; margin-top:1rem; } .stake-and-claim .at { font-weight:700; margin:0 0 .3rem; } .stake-and-claim .boards .ringed { stroke:#fffdf2; stroke-width:5; paint-order:stroke; filter:drop-shadow(0 0 1px #26201a) drop-shadow(0 0 1px #26201a); }
.what { border-top:5px double var(--ink); margin-top:1.4rem; } .stake-and-claim .what h3 { margin-top:.7rem; } .change { margin:0 0 1rem; } .stake-and-claim .bar { display:grid; grid-template-columns:6.5rem minmax(0,1fr) 6rem; gap:.8rem; align-items:center; max-width:none; margin:.15rem 0; } .bar .track, .worth .track { background:#e6dabd; height:16px; display:block; position:relative; } .bar i { display:block; height:16px; background:#a3946f; } .bar.new i { background:var(--ink); } .bar b { font-weight:700; }
.stake-and-claim .moral { border:1px solid var(--ink); outline:1px solid var(--ink); outline-offset:3px; padding:.8rem 1.1rem; font:400 1.4em/1.35 'IM Fell English', Georgia, serif; margin:1.5rem 4px 4px; max-width:none; }
.worth { list-style:none; margin:.4rem 0 .9rem; padding:0; } .worth li { display:grid; grid-template-columns:22rem minmax(0,1fr) 3rem; gap:.9rem; align-items:center; padding:.16rem 0; } .worth .track { background:linear-gradient(90deg, transparent calc(50% - 1px), var(--soft) calc(50% - 1px), var(--soft) calc(50% + 1px), transparent calc(50% + 1px)), linear-gradient(90deg, #f4ecd8 44%, #e6dabd 44%, #e6dabd 56%, #f4ecd8 56%); } .worth i { position:absolute; top:2px; height:12px; background:#a3946f; } .worth .good i { background:#2f6b3a; } .worth .bad i { background:#8a5a10; } .worth b { font-weight:700; text-align:right; }
.stake-and-claim .try { padding-left:1.4rem; max-width:44rem; } .stake-and-claim .try li { margin:.5rem 0; } .stake-and-claim .wide { overflow-x:auto; } .won td:nth-child(2), .won td:nth-child(3), .won thead th:nth-child(2), .won thead th:nth-child(3) { text-align:left !important; }
@media (max-width:680px) { .boards { grid-template-columns:minmax(0,1fr); } .chapter .course { width:680px; } .worth li { grid-template-columns:minmax(0,1fr) 3rem; gap:0 .9rem; } .worth li > span:first-child { grid-column:1 / -1; } .stake-and-claim .bar { grid-template-columns:5rem minmax(0,1fr) 5.5rem; gap:.5rem; } .stake-and-claim .won { font-size:.88em; } .stake-and-claim .won th, .stake-and-claim .won td { padding-right:.4rem; } }
@page { size:A4; margin:13mm 15mm 15mm; @bottom-right { content:counter(page); font:400 10pt Spectral, serif; color:#444; } @bottom-left { content:"Stake & Claim: Eight Realms"; font:400 10pt Spectral, serif; color:#444; } }
@page :first { @bottom-right { content:""; } @bottom-left { content:""; } }
@media print {
  :root { color-scheme:light; } body { background:#fff; color:#000; font-size:11pt; } main { max-width:none; padding:0; } .top, .screen { display:none !important; } .stake-and-claim { --sheet:#fff; font-size:12.6pt; line-height:1.45; } #habits { font-size:11pt; } #rival, #early, #introduction { font-size:11.6pt; } .stake-and-claim .sheet { padding:0; margin:0; } .stake-and-claim a { color:inherit; text-decoration:none; }
  .leaf { break-after:page; } .leaf.end { break-after:auto; } .contents .page-no { display:inline; float:right; } .front h1 { font-size:58pt !important; } .front .art { margin-top:6mm; }
  .worth .track, .worth i, .bar .track, .bar i, .stake-and-claim svg, .key i { print-color-adjust:exact; -webkit-print-color-adjust:exact; } .what, .change, .moral { break-inside:avoid; }
}
"""
FONTS = "https://fonts.googleapis.com/css2?family=IM+Fell+English&family=Spectral:ital,wght@0,400;0,700;1,400&display=swap"


def main():
    words.facts()
    told = words.chapters()
    if OUT != GAME:
        os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
        for name in ("hero.jpg", "icon.svg"):
            shutil.copyfile(os.path.join(GAME, "assets", name), os.path.join(OUT, "assets", name))
    server = serve.Server(("127.0.0.1", 0), functools.partial(serve.Handler, directory=SITE))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with open(os.path.join(SITE, "stake-and-claim", "game.css")) as f:
        css = f.read()
    with open(os.path.join(OUT, "eight-realms.css"), "w") as f:
        f.write(css.split("/* the page round the report")[0] + LOOK)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        g = b.new_page(viewport=dict(width=1000, height=900))
        g.on("pageerror", lambda e: sys.exit(f"the page failed: {e}"))
        g.goto(f"http://127.0.0.1:{server.server_address[1]}/stake-and-claim/")
        made = g.evaluate(DRAW, told)
        ends = words.study([t for _, t in made])
        # the cover, the list, the introduction, two pages for each game, and the pages at the end
        listed = [("introduction", "Introduction", "What this book is for, and how to read the charts", 3)]
        listed += [(f"game-{i + 1}", c["title"], c["about"], 4 + 2 * i) for i, c in enumerate(told)]
        listed += [(at, t, line, 20 + i) for i, (at, t, line, _) in enumerate(ends)]
        pages = 19 + len(ends)
        rows = "".join(f'<li><a href="#{at}">{html.escape(t)}<i class="page-no">{n}</i></a><span>{html.escape(line)}</span></li>' for at, t, line, n in listed)
        last = "".join(f'<section class="stake-and-claim" id="{at}"><div class="sheet leaf{" end" if i == len(ends) - 1 else ""}"><h2>{html.escape(t)}</h2>{body}</div></section>' for i, (at, t, _, body) in enumerate(ends))
        page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Stake &amp; Claim: Eight Realms</title>
<meta name="description" content="Eight games of Stake &amp; Claim for the Atari 2600, to learn from: when each was really won, which move did it, and what each habit is worth over thousands of games.">
<meta name="theme-color" content="#14201a">
<link rel="canonical" href="https://stake-and-claim.retroverse.studio/eight-realms.html">
<link rel="icon" href="assets/icon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS.replace('&', '&amp;')}">
<link rel="stylesheet" href="eight-realms.css">
</head>
<body>
<div class="top"><div><a class="brand" href="./">Stake &amp; Claim</a><a href="./#play">Play</a><a href="how-to-play.html">How to play</a><a href="https://reports.retroverse.studio/stake-and-claim/samples.html">The eight reports</a></div></div>
<main>
<section class="stake-and-claim front"><div class="sheet leaf">
<p class="over">Stake &amp; Claim</p>
<h1>Eight Realms</h1>
<p class="lead">When eight games were really won, which move did it, and what to try in your next one</p>
<img class="art" src="assets/hero.jpg" alt="A painting of a small stone keep by a lake, with red flags staked in the fields round it and a mountain behind">
<p>A book of tactics and strategy, for players of <i>Stake &amp; Claim</i> on the Atari 2600.</p>
<p class="screen"><a class="btn" href="eight-realms.pdf">Download the book (PDF, {pages} pages)</a></p>
<p class="small">RetroVerse Studios, 2026. Made with the help of generative AI models, under the direction of Michael Borck. <a href="https://github.com/retroverse-studios/stake-and-claim/blob/main/AI-USE.md">How AI is used</a>.</p>
</div></section>
<section class="stake-and-claim contents"><div class="sheet leaf"><h2>Contents</h2><ol>{rows}</ol></div></section>
<section class="stake-and-claim" id="introduction"><div class="sheet leaf"><h2>Introduction</h2>{words.introduction()}</div></section>
{"".join(h for h, _ in made)}
{last}
</main>
</body>
</html>
"""
        with open(os.path.join(OUT, "eight-realms.html"), "w") as f:
            f.write(page)
        g.goto("file://" + os.path.realpath(os.path.join(OUT, "eight-realms.html")))
        g.evaluate("document.fonts.ready")
        g.pdf(path=os.path.join(OUT, "eight-realms.pdf"), prefer_css_page_size=True, print_background=True)
        b.close()
    size = subprocess.run(["pdfinfo", os.path.join(OUT, "eight-realms.pdf")], capture_output=True, text=True).stdout
    if f"Pages:           {pages}\n" not in size:
        sys.exit(f"the list of pages is for {pages}: {size}")
    print(f"{len(told)} games, {pages} pages")


if __name__ == "__main__":
    main()
