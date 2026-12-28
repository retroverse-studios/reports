"""Ten Towns: the simulated towns as one book, a chapter each, for the game's own site.

    python3 tools/towns.py         after tools/simulate.py. Writes ../lot-and-block/site/towns.html, towns.css and print/lot-and-block-ten-towns.pdf

The report page's own code draws the chapters in Chrome, and what it drew is
saved as a plain page. Needs Playwright, Chrome and pdfinfo.
"""
import functools
import html
import json
import os
import subprocess
import sys
import threading

from playwright.sync_api import sync_playwright

import serve

HERE = os.path.dirname(os.path.abspath(__file__))
SITE, OUT = os.path.join(HERE, "..", "site"), os.path.join(HERE, "..", "..", "lot-and-block", "site")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
# In order: which simulated town, what the chapter is called, how it was played, and what to look for.
CHAPTERS = [
    ("A town that did well", "The careful town", "This player builds only what the town asks for, and keeps the works and the power stations away from the houses. A park comes at 8 people, a school at 16, safety at 40 and health at 60.",
     "Each block has two streets, and two rows are left free. The services go in the row between the streets and most of the power stations along the bottom, so nothing has to be pulled down for them later."),
    ("A forest town", "The town that waited for power", "The same careful player, but one who buys a power station only when the report card says NEEDS POWER.",
     "It is the largest town in this book and was the first to become a city. Waiting for the card did it no harm here."),
    ("A random land", "The slow town", "Land no. 242, on the easy level, which starts with a road, a power station and ten lots marked out. This player builds one lot a month at most.",
     "You do not have to hurry. One lot a month was enough for a city in year 17."),
    ("Rich, with no services", "The town with no services", "This player never buys a park, a school, safety or health.",
     "The money grade is an A, because nothing is spent on upkeep but roads and power. But look at the fires, and at the sizes of the houses: without a school none of them grows to the largest size. It ended one person short of a city."),
    ("Works beside the houses", "The town that mixed everything", "This player does everything the careful one does except keep things apart. Works stand wherever there is a lot.",
     "Look for cottages with a works or a power station beside them. They cannot grow. The town scored an A all round and still never became a city."),
    ("A town of winding streets", "The town of winding streets", "The streets here turn and branch as they go, and services are put wherever there is room.",
     "It became a city, and its final grade is still a D. Its focus is ALL ROUND, which takes the worst grade, and that is safety. Find the blocks that no watch house reaches."),
    ("Streets by the river", "The town by the river", "Winding streets again, beside the river of River Bend.",
     "Count the blocks: the town is spread thin, and a service in one block does nothing for a house three blocks away."),
    ("A town that struggled", "The town that taxed too little", "The tax was set to 3 at the start and left there.",
     "The people stop at about 30, because the town never has the money to build more. Low tax pleases the people who are there. It does not pay for the next street."),
    ("A town that went bankrupt", "The town that cut its tax", "On the hard level. When the money ran low this player dropped the tax to 3, meaning to put it back when the town was rich.",
     "It never was. The upkeep stayed the same while the tax fell, and in year 16 the town could not pay for the second year running."),
    ("Bankrupt in two years", "The town that bought everything first", "On the hard level, with all four services bought as soon as the first lots were marked.",
     "Services cost money every year whether anyone uses them or not. This one was over before its third year."),
]

BUILD = r"""async (chapters) => {
  const { default: game } = await import("/lot-and-block/game.js"), { plan, survey } = await import("/lot-and-block/book.js"), { el } = await import("/lot-and-block/draw.js");
  const main = document.querySelector("main"), pages = [];
  for (const [i, c] of chapters.entries()) {
    const box = el("section", "", "lot-and-block chapter"), n = i + 1, r = game.parse(c.link);
    box.id = `chapter-${n}`;
    main.append(box);
    game.draw(box, r, { name: c.title, most: 60, rename() {} });
    const open = el("section", "", "sheet opener leaf"), facts = box.querySelector(".charter dl"), lead = box.querySelector(".charter .lead"), blocks = box.querySelectorAll(".block").length;
    open.append(el("p", `Chapter ${n}`, "over"), el("h2", c.title), plan(r.town, survey(r.town)), lead, facts, el("h3", "How it was played"), el("p", c.how), el("h3", "What to look for"), el("p", c.look));
    box.querySelectorAll(".cover, .charter, .above, .again, .years details, .tip").forEach((e) => e.remove());
    const story = el("div", "", "pair leaf");
    story.append(...box.querySelectorAll(".years, .report"));
    box.prepend(open, story);
    const all = el("details"), what = el("summary", blocks === 1 ? "The town's one block, close up" : `The town's ${blocks} blocks, one by one`);
    box.querySelectorAll(".mine").forEach((m) => {
      const name = m.querySelector("title").textContent.split(" ")[1], a = document.createElementNS("http://www.w3.org/2000/svg", "a");
      a.setAttribute("href", `#c${n}-${name}`);
      m.replaceWith(a);
      a.append(m);
    });
    box.querySelector(".survey").id = `c${n}-map`;
    all.append(what);
    box.querySelectorAll(".block").forEach((b) => {
      b.id = b.id.replace("block-", `c${n}-`);
      const a = el("a", "Back to the map", "btn");
      a.href = `#c${n}-map`;
      b.querySelector("button").replaceWith(a);
      all.append(b);
    });
    box.append(all);
    pages.push({ blocks, line: game.line(r) });
  }
  return { pages, body: main.innerHTML, front: main.querySelector("#chapter-6 .plan").outerHTML };
}"""

LOOK = """/* Ten Towns. Written by tools/towns.py in the reports repo: the report page's own look, and then the book's. */
* { box-sizing:border-box; }
body { margin:0; background:#f3ead2; }
.top { border-bottom:2px solid #23324a; background:#fbf5e3; font:700 1rem/1.6 'Courier Prime', monospace; } .top div { max-width:1000px; margin:0 auto; padding:.7rem 1rem; display:flex; flex-wrap:wrap; gap:.3rem 1.4rem; } .top a { color:#a93420; text-decoration:none; } .top .brand { font:800 1.25rem/1.2 Rokkitt, Georgia, serif; color:#23324a; margin-right:auto; }
main { max-width:1000px; margin:0 auto; padding:1.5rem 1rem 3rem; }
.btn { font:700 .95rem/1.2 'Courier Prime', monospace; color:#23324a !important; background:#fbf5e3; border:2px solid #23324a; padding:.6rem .9rem; display:inline-block; text-decoration:none; }
.lot-and-block .front h1 { font-size:clamp(3rem, 11vw, 5.5rem); } .front ol { padding-left:0; list-style:none; } .front li { display:grid; grid-template-columns:2.2rem 1fr; padding:.35rem 0; border-bottom:1px dashed var(--line); } .front li b { font:800 1.2rem/1.4 var(--disp); color:var(--roof); } .front li span { grid-column:2; color:var(--soft); font-size:.92rem; } .front .page-no { display:none; }
.chapter { padding-top:1.5rem; } .lot-and-block .opener h2 { font-size:2.4rem; } .opener dl { display:grid; grid-template-columns:repeat(4,auto); justify-content:space-between; gap:.5rem 1.2rem; margin:1rem 0; border-block:1px dashed var(--ink); padding:.7rem 0; }
.chapter summary { font:800 1.2rem/1.3 var(--disp); background:var(--sheet); border:2px solid var(--ink); padding:.8rem 1rem; margin-bottom:1.2rem; }
@media (max-width:640px) { .opener dl { grid-template-columns:1fr 1fr; justify-content:stretch; } }
@page { size:A4; margin:14mm 14mm 16mm; @bottom-right { content:counter(page); font:400 9pt 'Courier Prime', monospace; color:#56627a; } @bottom-left { content:"Lot & Block: Ten Towns"; font:400 9pt 'Courier Prime', monospace; color:#56627a; } }
@page :first { @bottom-right { content:""; } @bottom-left { content:""; } }
@media print {
  body { background:#fff; } main { max-width:none; padding:0; } .top, .screen, .chapter summary { display:none !important; } .chapter { padding:0; } .lot-and-block.chapter details { display:block; }
  .lot-and-block .front { border:0; background:none; padding:0; break-after:page; } .front .page-no { display:inline; float:right; } .front li { padding:.2rem 0; }
  .whole .lot-and-block .opener .plan { width:min(100%, calc(var(--shape) * 105mm)); } .pair { zoom:.8; } .pair .years, .pair .report { border:0; background:none; padding:0 !important; } .lot-and-block .pair .report { break-before:auto; margin-top:1.5rem; }
  a { color:inherit !important; text-decoration:none; }
}
"""


def main():
    server = serve.Server(("127.0.0.1", 0), functools.partial(serve.Handler, directory=SITE))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with open(os.path.join(HERE, "..", "build", "samples.json")) as f:
        towns = {t["name"]: t for t in json.load(f)}
    assert set(towns) - {c[0] for c in CHAPTERS} == {"Country towns"}, "a simulated town has no chapter"
    chapters = [dict(title=title, how=how, look=look, link=towns[name]["whole"]) for name, title, how, look in CHAPTERS]
    with open(os.path.join(SITE, "lot-and-block", "game.css")) as f:
        css = f.read()
    with open(os.path.join(OUT, "towns.css"), "w") as f:
        f.write(css.split("/* the page round the report")[0] + css[css.index("/* the town as a book */"):] + LOOK)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        g = b.new_page(viewport=dict(width=1000, height=900))
        g.on("pageerror", lambda e: sys.exit(f"the page failed: {e}"))
        g.goto(f"http://127.0.0.1:{server.server_address[1]}/lot-and-block/samples.html")
        g.evaluate("document.body.innerHTML = '<main class=wrap></main>'")
        made = g.evaluate(BUILD, chapters)
        at, rows = 3, []                # the cover, this list, and then the chapters
        for i, (c, m) in enumerate(zip(chapters, made["pages"]), 1):
            rows.append(f'<li><b>{i}</b><a href="#chapter-{i}">{html.escape(c["title"])}<i class="page-no">{at}</i></a><span>{html.escape(m["line"])}</span></li>')
            at += 3 + m["blocks"]
        fonts = "https://fonts.googleapis.com/css2?family=Rokkitt:wght@500;800&family=Courier+Prime:wght@400;700&display=swap"
        page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Lot &amp; Block: Ten Towns</title>
<meta name="description" content="Ten finished towns of Lot &amp; Block for the Atari 2600, a chapter each: how each was played, its years as charts, its survey map, and every block close up.">
<meta name="theme-color" content="#f3ead2">
<link rel="canonical" href="https://lot-and-block.retroverse.studio/towns.html">
<link rel="icon" href="assets/icon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{fonts}">
<link rel="stylesheet" href="towns.css">
</head>
<body class="whole">
<div class="top"><div><a class="brand" href="./">Lot &amp; Block</a><a href="./#play">Play the game</a><a href="manual.html">The manual</a><a href="maps.html">Survey maps</a><a href="strategy.html">Strategy guide</a></div></div>
<main>
<section class="lot-and-block"><div class="sheet front">
  <p class="over">Lot &amp; Block</p>
  <h1>Ten Towns</h1>
  <p class="lead">Ten finished games to study. Each chapter says how the town was played and what to look for. Then come its years as charts, its survey map, and a page for every block that was built on.</p>
  {made["front"]}
  <p>A program played these towns by the game's own rules, each time with a different habit. No person's game is here. The book gives some answers away, so if you would rather work the game out by playing, come back later.</p>
  <p class="screen"><a class="btn" href="print/lot-and-block-ten-towns.pdf">Download the book (PDF, {at - 1} pages)</a></p>
  <p class="screen">You can have a book like this of your own town. At the end of the report card the Atari shows a code for the report, and right of it the codes for the map. Scan them, and <a href="https://reports.retroverse.studio/lot-and-block/">the report page</a> makes the book.</p>
</div></section>
<section class="lot-and-block"><div class="sheet front"><h2>The towns</h2><ol>{''.join(rows)}</ol><p class="small">Made with the help of generative AI models, under the direction of Michael Borck. <a href="ai-use.html">How AI is used</a>.</p></div></section>
{made["body"]}
</main>
<script>
// a link to a block opens the list it is in
const show = () => {{ const e = location.hash.length > 1 && document.getElementById(location.hash.slice(1)), d = e && e.closest("details"); if (d && !d.open) {{ d.open = true; e.scrollIntoView(); }} }};
addEventListener("hashchange", show);
show();
</script>
</body>
</html>
"""
        with open(os.path.join(OUT, "towns.html"), "w") as f:
            f.write(page)
        g.goto("file://" + os.path.realpath(os.path.join(OUT, "towns.html")))
        g.evaluate("document.querySelectorAll('details').forEach((d) => { d.open = true; }); document.fonts.ready")
        g.pdf(path=os.path.join(OUT, "print", "lot-and-block-ten-towns.pdf"), prefer_css_page_size=True, print_background=True)
        b.close()
    size = subprocess.run(["pdfinfo", os.path.join(OUT, "print", "lot-and-block-ten-towns.pdf")], capture_output=True, text=True).stdout
    assert f"Pages:           {at - 1}\n" in size, f"the list of towns is for {at - 1} pages: {size}"
    print(f"{len(chapters)} chapters, {at - 1} pages")


if __name__ == "__main__":
    main()
