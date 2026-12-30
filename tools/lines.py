"""Junction's page: the rules as the page needs them, and games played by programs to look at.

    python3 tools/lines.py rules    writes site/junction/edition-N.js and site/junction/engines.js
    python3 tools/lines.py          writes site/junction/samples.html, with a QR code for each

Junction is the second game of Keepers. Its rules are the keepers repo's own
(games/02-junction/sims), and so are the players: the plans that were made to
look for a trick that beats the game. They walk to every train and open the
office, as a person must. The games are looked for, so that the page has a
closed line, a sold one and so on. Nothing here is from a real game.
build/lines.json has the same games and some more, for tests/lines.mjs.

A link says which edition of the rules it was made with, so an edition that
has been written is never changed: the program stops if it would be.
"""
import html
import importlib.util
import json
import multiprocessing
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, "..", "site", "junction")
GAME = os.path.join(HERE, "..", "..", "keepers", "games", "02-junction")
for path in (os.path.join(HERE, "..", "..", "lot-and-block", "qr-test", "tools"), os.path.join(GAME, "sims"), os.path.join(GAME, "tools")):
    sys.path.insert(0, path)
import report                       # noqa: E402
import qr as q                      # noqa: E402    Lot & Block's fine code
import plans                        # noqa: E402    the players
from report import F                # noqa: E402    the model

SHORT = "https://reports.retroverse.studio/"
LEVELS = [n.lower() for n in F.LEVEL_NAMES]
SEASONS = ["spring", "summer", "autumn", "winter"]


def rules():
    data = report.edition_data()
    if report.fingerprint(data) != report.EDITIONS[report.EDITION]:
        sys.exit("the rules have changed since their edition: see keepers/games/02-junction/tools/report.py")
    path = os.path.join(SITE, f"edition-{report.EDITION}.js")
    text = f"// Edition {report.EDITION} of the rules of Junction. Written by tools/lines.py. Games played on it need it, so it never changes.\nexport default " + json.dumps(data, separators=(",", ":")) + ";\n"
    if os.path.exists(path) and open(path).read() != text:
        sys.exit(f"{path} is another set of rules. An edition never changes: give the new ones a number of their own")
    with open(path, "w") as f:
        f.write(text)
    spec = importlib.util.spec_from_file_location("junction_tables", os.path.join(GAME, "tools", "make_tables.py"))
    tables = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tables)
    art = [tables.TRAINS[e[0]].strip().split("\n") for e in F.ENGINES]
    with open(os.path.join(SITE, "engines.js"), "w") as f:
        f.write("// The engines, as the cartridge draws them. Written by tools/lines.py.\nexport default " + json.dumps(art, separators=(",", ":")) + ";\n")
    print(f"edition {report.EDITION}: {len(text)} bytes, and {len(art)} engines")


class Line(plans.Cart, report.Recorded):
    """The game with the notes, and with the referee that stops a program from doing what a person could not."""


class Keeper(plans.Plan):
    """One of the plans, and two habits more. summer: other standing orders for the summer, and autumn: for the
    autumn. holds: goods he keeps in the yard whatever his orders are, so long as their own track runs."""

    def __init__(self, summer=None, autumn=None, holds=(), **k):
        super().__init__(**k)
        self.usual, self.summer, self.autumn, self.holds = self.loads, summer, autumn, holds

    def act(self, g):
        self.loads = {1: self.summer, 2: self.autumn}.get(g.season % 4) or self.usual
        return super().act(g)

    def visit(self, g):
        keep = g.set_keep
        if self.holds:
            g.set_keep = lambda good, on: None if good in self.holds and not on and g.trains[good - 1] else keep(good, on)
        super().visit(g)
        g.__dict__.pop("set_keep", None)


def play(seed, level, who):
    g, p = Line(seed, level), Keeper(seed=seed, **who)
    while not g.over:
        g.step(*p.act(g))
    f = report.facts(g)
    return report.pack(f), f


MAIL, COAL, GRAIN, TIMBER, FISH = range(5)
MOW = (TIMBER, MAIL, MAIL, COAL)        # the mail to the farm and the forest, for the summer price
WELL = dict(first=1, best=2, heavies=(2, 3), buys=plans.ALWAYS, debt=8000, reserve=600, margin=10, loads=(TIMBER, MAIL, GRAIN, COAL), summer=MOW, autumn=MOW, holds=(GRAIN,))      # the best that was found
PLAIN = dict(WELL, summer=None, autumn=None, holds=())
SAMPLES = [                                     # name, level, how it is played, what we look for
    ("Four tracks, and the coal to the port", 1, WELL, lambda f: f["rank"] == 4 and f["worth"] > 60000 and len(f["badges"]) >= 3),
    ("One track for ten years", 0, dict(PLAIN, tracks=1, best=1, loads="mail", debt=4000), lambda f: f["over"] == 1 and f["rank"] == 2),
    ("Everything sold in the town", 0, dict(PLAIN, loads="mail", margin=999), lambda f: f["over"] == 1 and f["rank"] in (1, 2)),
    ("The loan was never paid down", 2, dict(PLAIN, hoard=True), lambda f: f["over"] == 0 and 13 <= f["seasons"] <= 20),
    ("Nobody serviced the engines", 2, dict(PLAIN, service_at=0), lambda f: f["over"] == 1 and f["mended"] >= 18 and f["rank"] <= 2),
    ("Sold at the start of 1893", 0, dict(PLAIN, sell_at=12), lambda f: f["over"] == 2),
    ("The trains stood waiting", 1, dict(PLAIN, dawdle=.17), lambda f: f["over"] == 1 and f["rank"] in (1, 2)),
    ("Tank engines to begin with", 1, dict(PLAIN, first=0, upgrade_from=8), lambda f: f["over"] == 1 and f["rank"] <= 1)]


def sample(n):
    _, level, who, want = SAMPLES[n]
    for k in range(1, 100):
        link, f = play(1000 * (n + 1) + k, level, who)
        if want(f):
            return link, f, 1000 * (n + 1) + k
    raise LookupError(f"no such game: {SAMPLES[n][0]}")


def another(n):
    r = random.Random(n)
    who = dict(plans.made_up(n), dawdle=r.choice((0, .02, .02, .1, .25)))
    if r.random() < .3:
        who = dict(WELL, debt=r.choice((6000, 8000, 9000)), reserve=r.choice((0, 300, 1200)))
    if r.random() < .12:
        who["sell_at"] = r.randrange(2, 39)
    return play(n, r.randrange(3), who)


def code(link):
    """The link's QR code as an SVG: the address, then # as an octet, then capitals and digits."""
    q.SITE = SHORT.upper()
    g = q.code((7, "L"), q.alnum(q.SITE) + q.octets("#") + q.alnum(link))
    n = len(g)
    path = "".join(f"M{x + 4} {y + 4}h1v1h-1z" for y in range(n) for x in range(n) if g[y][x])
    return f'<svg class="qr" viewBox="0 0 {n + 8} {n + 8}" role="img" aria-label="QR code of this game"><path fill="#fff" d="M0 0h{n + 8}v{n + 8}H0z"/><path d="{path}"/></svg>'


def when(season):
    return f"{SEASONS[season % 4]} {F.FIRST_YEAR + season // 4}"


def main():
    with multiprocessing.get_context("fork").Pool(3) as pool:
        looked, many = pool.map_async(sample, range(len(SAMPLES)), 1), pool.map_async(another, range(1, 97), 4)
        told, more = [(s[0], h) for s, h in zip(SAMPLES, looked.get())], many.get()
    rows = []
    for name, (link, f, seed) in told:
        last = when(f["seasons"] - 1)
        ended = (f"Closed in {last}", "Still running at the end of 1899", f"Sold in {last}")[f["over"]]
        what = f"{LEVELS[f['level']].title()} level. {ended}, worth {'-' * (f['worth'] < 0)}${abs(f['worth']):,}"
        print(f"{name:<36}{len(link):>4} letters  {what}  (rank {f['rank']}, tracks {f['opened']}, bought {f['bought']}, broke {f['mended']}, washed {f['cleared']}, stood {f['waits']}, stuck {f['stuck']}, glut {f['dear']}, short {len(f['shorts'])}, left {report.unpack(link)['left']}, seed {seed})")
        rows.append(f'<li><a href="./#{link}">{html.escape(name)}</a><span>{what}</span>{code(link)}</li>')
    page = f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Simulated railways</title><link rel="icon" href="../icon.svg" type="image/svg+xml"><link rel="stylesheet" href="../fonts/fonts.css"><link rel="stylesheet" href="../shell.css"><link rel="stylesheet" href="game.css">
<body class="page-junction"><header class="top"><div class="wrap"><a class="brand" href="./">Junction: your lines</a></div></header>
<main class="wrap"><h1>Simulated railways</h1><p>A program ran these lines, by the game's own rules. Nobody's real game is here. Open one, or point a phone's camera at its code.</p>
<ul class="samples">{''.join(rows)}</ul></main><footer class="wrap small"><p>Made with the help of generative AI models, under the direction of Michael Borck. <a href="../ai-use.html">How AI was used</a>.</p></footer></body></html>"""
    with open(os.path.join(SITE, "samples.html"), "w") as f:
        f.write(page)
    os.makedirs(os.path.join(HERE, "..", "build"), exist_ok=True)
    with open(os.path.join(HERE, "..", "build", "lines.json"), "w") as f:
        json.dump(dict(samples=[h for _, h in told], more=more), f)
    left = [report.unpack(h[0])["left"] for h in more]
    print(f"{len(more)} more for the test. The longest link is {max(len(h[0]) for h in more)} letters of {report.MOST + 1}. Left out: {({v: left.count(v) for v in sorted(set(left))})}")


if __name__ == "__main__":
    rules() if sys.argv[1:] == ["rules"] else main()
