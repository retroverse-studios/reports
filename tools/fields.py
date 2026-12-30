"""Airfield's page: the rules as the page needs them, and games played by programs to look at.

    python3 tools/fields.py rules    writes site/airfield/edition-N.js and site/airfield/planes.js
    python3 tools/fields.py          writes site/airfield/samples.html, with a QR code for each

Airfield is the sixth game of Keepers. Its rules are the keepers repo's own
(games/06-airfield/sims), and so are the players: the plans that were made to
look for a trick that beats the game. They walk to every plane and open the
shed, as a person must. The games are looked for, so that the page has a closed
field, a sold one and so on. Nothing here is from a real game.
build/fields.json has the same games and some more, for tests/fields.mjs.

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
SITE = os.path.join(HERE, "..", "site", "airfield")
GAME = os.path.join(HERE, "..", "..", "keepers", "games", "06-airfield")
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
        sys.exit("the rules have changed since their edition: see keepers/games/06-airfield/tools/report.py")
    path = os.path.join(SITE, f"edition-{report.EDITION}.js")
    text = f"// Edition {report.EDITION} of the rules of Airfield. Written by tools/fields.py. Games played on it need it, so it never changes.\nexport default " + json.dumps(data, separators=(",", ":")) + ";\n"
    if os.path.exists(path) and open(path).read() != text:
        sys.exit(f"{path} is another set of rules. An edition never changes: give the new ones a number of their own")
    with open(path, "w") as f:
        f.write(text)
    spec = importlib.util.spec_from_file_location("airfield_tables", os.path.join(GAME, "tools", "make_tables.py"))
    tables = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tables)
    art = [tables.ART[p[0]].strip().split("\n") for p in F.PLANES]
    with open(os.path.join(SITE, "planes.js"), "w") as f:
        f.write("// The planes from above, as the cartridge draws them. Written by tools/fields.py.\nexport default " + json.dumps(art, separators=(",", ":")) + ";\n")
    print(f"edition {report.EDITION}: {len(text)} bytes, and {len(art)} planes")


class Watched(report.Recorded):
    """And what each kind of plane really brought in, after its fuel and parts, to hold the page's own sums to."""

    def __init__(self, *a, **k):
        self.brought, self.fresh = [0, 0, 0], 0            # fresh: wages paid on hiring
        super().__init__(*a, **k)

    def set_hand(self, on):
        fresh = self.hand == F.NO_HAND
        ok = super().set_hand(on)
        self.fresh += ok and fresh
        return ok

    def _done(self, i, what):
        kind, sold, fixed = self.plane[i], self.sold, self.repairs
        super()._done(i, what)
        self.brought[kind] += (self.sold - sold) * (F.FUEL_SELL - F.FUEL_BUY) + (self.repairs - fixed - F.PARTS_COST // F.PARTS_LOT if self.repairs > fixed else 0)


def play(seed, level, who):
    g, b = Watched(plans.seed_of(seed), level), plans.Plan(seed=seed, **who)
    while not g.over:
        g.step(*b.act(g))
    f = report.facts(g)
    f["brought"] = [v + n * p[2] for v, n, p in zip(g.brought, g.kinds, F.PLANES)]
    f["fresh"] = g.fresh
    return report.pack(f), f


P, H, T, R = plans.P, plans.H, plans.T, plans.R
WELL = dict(build=[P] * 4 + [T, R, R, H, H], fuel_at=.75, debt=6000, months=(0, 1, 2), stop=99, hand=4, mow_at=60)      # the best that was found
SAMPLES = [                                     # name, level, how it is played, what we look for
    ("Six places and a paved runway", 1, WELL, lambda f: f["rank"] == 4 and f["worth"] > 46000 and len(f["badges"]) == 4),
    ("One pair of hands", 1, dict(WELL, hand=99), lambda f: f["over"] == 1 and f["rank"] in (0, 1) and f["lost"] >= 12),
    ("The whole loan in the first spring", 1, dict(WELL, debt=11500, keep=0), lambda f: f["over"] == 0),
    ("The grass got away", 0, dict(WELL, mow_at=156), lambda f: f["over"] == 1 and f["grass"] >= 25 and f["rank"] <= 3),
    ("A long runway and two places", 2, dict(WELL, build=[R] + [P] * 4 + [T, H, H]), lambda f: f["over"] == 1 and f["rank"] == 1),
    ("The tank ran dry", 2, dict(WELL, fuel_at=.12), lambda f: f["over"] == 0 and f["seasons"] >= 18 and f["why"][report.NO_FUEL] >= 25),
    ("Sold in the last good winter", 1, dict(WELL, sell_at=19), lambda f: f["over"] == 2 and f["worth"] >= 18000),
    ("Two places for ten years", 0, dict(WELL, build=[], debt=0), lambda f: f["over"] == 1 and f["rank"] == 1)]


def sample(n):
    _, level, who, want = SAMPLES[n]
    for k in range(1, 100):
        link, f = play(1000 * (n + 1) + k, level, who)
        if want(f):
            return link, f, 1000 * (n + 1) + k
    raise LookupError(f"no such game: {SAMPLES[n][0]}")


def another(n):
    r = random.Random(n)
    who = dict(plans.made_up(r), slow=r.choice((0, 0, .1, .25)), mows=r.random() < .94, mends=r.random() < .94)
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
        ended = (f"Closed in {last}", "Still open at the end of 1955", f"Sold in {last}")[f["over"]]
        what = f"{LEVELS[f['level']].title()} level. {ended}, worth {'-' * (f['worth'] < 0)}${abs(f['worth']):,}"
        print(f"{name:<36}{len(link):>4} letters  {what}  (rank {f['rank']}, landed {sum(f['kinds'])}, lost {f['lost']} {f['why']}, no room {f['full']}, grass {f['grass']}, short {len(f['shorts'])}, end {f['end']}, left {report.unpack(link)['left']}, seed {seed})")
        rows.append(f'<li><a href="./#{link}">{html.escape(name)}</a><span>{what}</span>{code(link)}</li>')
    page = f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Simulated airfields</title><link rel="icon" href="../icon.svg" type="image/svg+xml"><link rel="stylesheet" href="../fonts/fonts.css"><link rel="stylesheet" href="../shell.css"><link rel="stylesheet" href="game.css">
<body class="page-airfield"><header class="top"><div class="wrap"><a class="brand" href="./">Airfield: your fields</a></div></header>
<main class="wrap"><h1>Simulated airfields</h1><p>A program kept these fields, by the game's own rules. Nobody's real game is here. Open one, or point a phone's camera at its code.</p>
<ul class="samples">{''.join(rows)}</ul></main><footer class="wrap small"><p>Made with the help of generative AI models, under the direction of Michael Borck. <a href="../ai-use.html">How AI was used</a>.</p></footer></body></html>"""
    with open(os.path.join(SITE, "samples.html"), "w") as f:
        f.write(page)
    os.makedirs(os.path.join(HERE, "..", "build"), exist_ok=True)
    with open(os.path.join(HERE, "..", "build", "fields.json"), "w") as f:
        json.dump(dict(samples=[h for _, h in told], more=more), f)
    left = [report.unpack(h[0])["left"] for h in more]
    print(f"{len(more)} more for the test. The longest link is {max(len(h[0]) for h in more)} letters of {report.MOST + 1}. Left out: {({v: left.count(v) for v in sorted(set(left))})}")


if __name__ == "__main__":
    rules() if sys.argv[1:] == ["rules"] else main()
