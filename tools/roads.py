"""Roadside's page: the rules as the page needs them, and games played by programs to look at.

    python3 tools/roads.py rules    writes site/roadside/edition-N.js and site/roadside/buildings.js
    python3 tools/roads.py          writes site/roadside/samples.html, with a QR code for each

Roadside is the fourth game of Keepers. Its rules are the keepers repo's own
(games/04-roadside/sims), and so are the players: the plans that were made to
look for a trick that beats the game. They walk to every lot and open its
page, as a person must. The games are looked for, so that the page has a
closed town, a sold one and so on. Nothing here is from a real game.
build/roads.json has the same games and some more, for tests/roads.mjs.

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
SITE = os.path.join(HERE, "..", "site", "roadside")
GAME = os.path.join(HERE, "..", "..", "keepers", "games", "04-roadside")
for path in (os.path.join(HERE, "..", "..", "lot-and-block", "qr-test", "tools"), os.path.join(GAME, "sims"), os.path.join(GAME, "tools")):
    sys.path.insert(0, path)
import report                       # noqa: E402
import plans                        # noqa: E402    the players
from report import F                # noqa: E402    the model

SHORT = "https://reports.retroverse.studio/"
LEVELS = [n.lower() for n in F.LEVEL_NAMES]
SEASONS = ["spring", "summer", "autumn", "winter"]
GAS, DINER, MOTEL, GARAGE, CURIOS, DRIVE_IN = range(6)
BASE = dict(plan=[GAS, DINER, MOTEL, CURIOS, GAS, MOTEL, GARAGE, DINER, DINER, GAS, DRIVE_IN, CURIOS], hands_from=3, restock_at=6, max_debt=7000, reserve=1500, stop=26, boards=0, dawdle=.02)      # a good player, found by a search


class Road(plans.Refereed, report.Recorded):
    """The game with the notes, and with the referee that stops a program from doing what a person could not."""


class Keeper(plans.Plan):
    """One of the plans, and some habits more. layout: for each kind, the lots it goes on, in order. months: the
    seasons of the year he builds in. exit_from: the season he will buy the exit sign from. quiet: from quiet_from
    on, these kinds have no hand. home: the lot he walks to when there is nothing to do. first: these kinds get a
    hand before he has hands_from buildings, and the rest after. churn: he pulls a building down every season, and
    builds another: nobody would, but the link must hold it."""

    def __init__(self, layout=None, months=(0, 1, 2, 3), exit_from=20, quiet=(), quiet_from=28, home=None, first=(), boards_from=0, churn=False, **k):
        super().__init__(**k)
        self.layout, self.months, self.exit_from, self.quiet, self.quiet_from, self.home, self.first, self.boards_from, self.churn, self.pulled = layout, months, exit_from, quiet, quiet_from, home, first, boards_from, churn, -1
        self.usual = self.exit, self.boards

    def wants(self, g):
        w = super().wants(g) if g.season % 4 in self.months else None
        if w and self.layout:
            free = [lot for lot in self.layout.get(w[1], ()) if g.kind[lot] == F.NO_KIND] or [w[0]]
            return free[0], w[1], w[2]
        return w

    def unwanted(self, g):
        if not self.churn:
            return super().unwanted(g)
        there = [lot for lot in range(F.LOTS) if g.kind[lot] != F.NO_KIND]
        if len(there) < 4 or g.season == self.pulled:
            return None
        return there[g.season * 7 % len(there)]

    def hand_wanted(self, g, lot):
        k = g.kind[lot]
        if k in self.quiet and g.season >= self.quiet_from:
            return False
        return super().hand_wanted(g, lot) or k in self.first and self.phase != "off"

    def visit(self, g):
        if self.churn and g.lot_here() == self.unwanted(g) and not g.wait[g.lot_here()]:
            self.pulled = g.season
            p = plans.Pages(g, g.lot_here())
            p.pull_down()
            p.leave()
            return p.keys
        self.exit, self.boards = self.usual[0] and g.season >= self.exit_from, self.usual[1] if g.season >= self.boards_from else 0
        return super().visit(g)

    def act(self, g):
        stick, fire = super().act(g)
        if self.home is not None and stick == F.NONE and not fire and not g.busy and not self.rest and g.lot_here() != self.home:
            return self.goto(g, self.home), False
        return stick, fire


def run(seed, level, who):
    """One game as the cartridge would have it: a page needs a fresh push, and the tick after it has the stick at rest."""
    g, p, prev = Road(seed, level), Keeper(seed=seed, **who), F.NONE
    while not g.over:
        toward, keys = F.UP if g.side == F.FAR else F.DOWN, ""
        if not g.busy and prev != toward:
            g.open_at = g.lot_here()
            keys = p.visit(g)
            g.open_at = None
        if keys:
            stick, fire, prev = F.NONE, False, toward
        else:
            stick, fire = p.act(g)
            prev = stick
        g.step(stick, fire)
    return g


def play(seed, level, who):
    f = report.facts(run(seed, level, who))
    return report.pack(f), f


def rules():
    data = report.edition_data()
    if report.fingerprint(data) != report.EDITIONS[report.EDITION]:
        sys.exit("the rules have changed since their edition: see keepers/games/04-roadside/tools/report.py")
    path = os.path.join(SITE, f"edition-{report.EDITION}.js")
    text = f"// Edition {report.EDITION} of the rules of Roadside. Written by tools/roads.py. Games played on it need it, so it never changes.\nexport default " + json.dumps(data, separators=(",", ":")) + ";\n"
    if os.path.exists(path) and open(path).read() != text:
        sys.exit(f"{path} is another set of rules. An edition never changes: give the new ones a number of their own")
    with open(path, "w") as f:
        f.write(text)
    spec = importlib.util.spec_from_file_location("roadside_tables", os.path.join(GAME, "tools", "make_tables.py"))
    tables = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tables)
    art = [tables.ART[k[0]].strip().split("\n") for k in F.KINDS_TABLE]
    with open(os.path.join(SITE, "buildings.js"), "w") as f:
        f.write("// The six buildings, as the cartridge draws them. Written by tools/roads.py.\nexport default " + json.dumps(art, separators=(",", ":")) + ";\n")
    print(f"edition {report.EDITION}: {len(text)} bytes, and {len(art)} buildings")


SAMPLES = [                                     # name, level, how it is played, what we look for
    ("Twelve lots, and all six kinds", 1, BASE, lambda f: f["rank"] == 4 and f["worth"] > 85000 and len(f["badges"]) >= 3),
    ("Five buildings, and no more", 0, dict(BASE, most=5), lambda f: f["over"] == 1 and f["rank"] == 3),
    ("The exit sign was never bought", 2, dict(BASE, exit=False), lambda f: f["over"] == 1 and f["rank"] == 2),
    ("Borrowed to the limit in the first year", 2, dict(BASE, max_debt=10000, reserve=0), lambda f: f["over"] == 0 and 8 <= f["seasons"] <= 12),
    ("Nobody was ever hired", 0, dict(BASE, hands_from=99), lambda f: f["over"] == 0 and f["seasons"] > 28),
    ("Restocked when it was empty", 0, dict(BASE, restock_at=0, dawdle=.04), lambda f: f["over"] == 1 and f["rank"] == 3 and sum(f["soldOut"]) > 220),
    ("Let the hands go in 1957", 1, dict(BASE, lets_go=True), lambda f: f["over"] == 1 and f["exit"] is not None),
    ("Sold before the bypass", 2, dict(BASE, sell_at=27, exit=False), lambda f: f["over"] == 2)]


def sample(n):
    _, level, who, want = SAMPLES[n]
    for k in range(1, 100):
        link, f = play(1000 * (n + 1) + k, level, who)
        if want(f):
            return link, f, 1000 * (n + 1) + k
    raise LookupError(f"no such game: {SAMPLES[n][0]}")


def another(n):
    r = random.Random(n)
    if n % 3 == 0:                              # one of the good players, with a habit or two changed
        who = dict(BASE, max_debt=r.choice((5000, 7000, 9000)), restock_at=r.randrange(9), hands_from=r.choice((1, 3, 6, 99)), boards=r.choice((0, 1, 3)), strip=r.random() < .3, dodge=r.random() < .2,
                   shrink=r.choice((None, None, 5, 8)), lets_go=r.random() < .3, winter=r.random() < .4)
    else:
        who = dict(plans.made_up(n))
    who["dawdle"] = r.choice((0, .02, .04, .12))
    if r.random() < .15:
        who["sell_at"] = r.randrange(1, 40)
    if r.random() < .12:
        who.update(drop=r.choice(((GAS,), (DINER, CURIOS))))        # built, and pulled down again
    if n % 12 == 5:
        who = dict(BASE, stop=40, churn=True, restock_at=r.randrange(2, 7), dodge=n % 24 == 5)
    if n % 24 == 10:
        return play(n, 0, dict(BASE, max_debt=9000, reserve=1000, strip=True, dawdle=0))        # more money than the till holds
    return play(n, r.randrange(3), who)


def code(link):
    """The link's QR code as an SVG: the address, then # as an octet, then capitals and digits."""
    import qr as q                              # Lot & Block's fine code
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
        ended = (f"Closed in {last}", "Still open at the end of 1959", f"Sold in {last}")[f["over"]]
        what = f"{LEVELS[f['level']].title()} level. {ended}, worth {'-' * (f['worth'] < 0)}${abs(f['worth']):,}"
        print(f"{name:<40}{len(link):>4} letters  {what}  (rank {f['rank']}, {f['badges']}, buildings {len(f['buildings'])}, served {f['served']}, gave up {sum(b['gave_up'] for b in f['buildings'])}, sold out {f['soldOut']}, none here {f['noneHere']}, name {f['name']}, short {len(f['shorts'])}, left {report.unpack(link)['left']}, seed {seed})")
        rows.append(f'<li><a href="./#{link}">{html.escape(name)}</a><span>{what}</span>{code(link)}</li>')
    page = f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Simulated towns</title><link rel="icon" href="../icon.svg" type="image/svg+xml"><link rel="stylesheet" href="../fonts/fonts.css"><link rel="stylesheet" href="../shell.css"><link rel="stylesheet" href="game.css">
<body class="page-roadside"><header class="top"><div class="wrap"><a class="brand" href="./">Roadside: your towns</a></div></header>
<main class="wrap"><h1>Simulated towns</h1><p>A program ran these towns, by the game's own rules. Nobody's real game is here. Open one, or point a phone's camera at its code.</p>
<ul class="samples">{''.join(rows)}</ul></main><footer class="wrap small"><p>Made with the help of generative AI models, under the direction of Michael Borck. <a href="../ai-use.html">How AI was used</a>.</p></footer></body></html>"""
    with open(os.path.join(SITE, "samples.html"), "w") as f:
        f.write(page)
    os.makedirs(os.path.join(HERE, "..", "build"), exist_ok=True)
    with open(os.path.join(HERE, "..", "build", "roads.json"), "w") as f:
        json.dump(dict(samples=[h for _, h in told], more=more), f)
    left = [report.unpack(h[0])["left"] for h in more]
    size = sorted(len(h[0]) for h in more if len(h[1]["buildings"]) >= 8 and h[1]["seasons"] == 40)
    print(f"{len(more)} more for the test. The longest link is {max(len(h[0]) for h in more + [h for _, h in told])} letters of {report.MOST + 1}; a long street over ten years is about {size[len(size) // 2]}. Left out: {({v: left.count(v) for v in sorted(set(left))})}")


if __name__ == "__main__":
    rules() if sys.argv[1:] == ["rules"] else main()
