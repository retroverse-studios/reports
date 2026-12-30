"""Arcade's page: the rules as the page needs them, and games played by programs to look at.

    python3 tools/arcades.py rules     writes site/arcade/edition-N.js
    python3 tools/arcades.py           writes site/arcade/samples.html, with a QR code for each

Arcade is the first game of Keepers. Its rules are the keepers repo's own
(games/01-arcade/sims), and so is the player: one that shops only for the
place it stands under, as the cartridge has it. Here it also dawdles, and has
habits. The games are looked for, so that the page has a closed arcade, a sold
one and so on. Nothing here is from a real game. build/arcades.json has the same
games and some more, for tests/arcades.mjs.

A link says which edition of the rules it was made with, so an edition that
has been written is never changed: the program stops if it would be.
"""
import html
import json
import multiprocessing
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, "..", "site", "arcade")
for path in (("lot-and-block", "qr-test", "tools"), ("keepers", "games", "01-arcade", "sims"), ("keepers", "games", "01-arcade", "tools")):
    sys.path.insert(0, os.path.join(HERE, "..", "..", *path))
import report                       # noqa: E402
import qr as q                      # noqa: E402    Lot & Block's fine code
import bots                         # noqa: E402
from report import A                # noqa: E402    the model

SHORT = "https://reports.retroverse.studio/"
LEVELS = [n.lower() for n in A.LEVEL_NAMES]


def rules():
    data = report.edition_data()
    if report.fingerprint(data) != report.EDITIONS[report.EDITION]:
        sys.exit("the rules have changed since their edition: see keepers/games/01-arcade/tools/report.py")
    path = os.path.join(SITE, f"edition-{report.EDITION}.js")
    text = f"// Edition {report.EDITION} of the rules of Arcade. Written by tools/arcades.py. Games played on it need it, so it never changes.\nexport default " + json.dumps(data, separators=(",", ":")) + ";\n"
    if os.path.exists(path) and open(path).read() != text:
        sys.exit(f"{path} is another set of rules. An edition never changes: give the new ones a number of their own")
    with open(path, "w") as f:
        f.write(text)
    print(f"edition {report.EDITION}: {len(text)} bytes")


class Person(bots.Shopper):
    """The repo's player, who also stands about now and then, and may charge one price for everything."""

    def __init__(self, seed, dawdle=.1, price=None, sell_at=None, **k):
        super().__init__(**k)
        self.rnd, self.dawdle, self.price, self.sell_at, self.rest = random.Random(seed), dawdle, price, sell_at, 0

    def act(self, g):
        if self.rest:
            self.rest -= 1
            return A.NONE, False
        if not g.busy and self.rnd.random() < self.dawdle:
            self.rest = self.rnd.randint(3, 20)
            return A.NONE, False
        return super().act(g)

    def ops(self, g):
        out = super().ops(g)
        if self.price and out != [("sellup",)]:
            out = [o for o in out if o[0] != "price"]
            slot = g.row * A.COLS + g.col
            m = g.slots[slot] if not g.busy and 0 <= g.col < A.COLS else None
            if m and not m.user and m.price != self.price:
                out = [("price",)] + [o for o in out if o[0] != "work"]
        return out


def play(seed, level, who):
    g, p = report.Recorded(seed, level=level), Person(seed, **who)
    while not g.over:
        ops = p.ops(g)
        if ops:
            p.do(g, ops)
        if not g.over:
            g.step(*p.act(g))
    f = report.facts(g)
    return report.pack(f), f


full = lambda f: max(100 * y[2] // max(1, y[0]) for y in f["years"])                             # noqa: E731
lasers = lambda f: sum(m["kind"] == 7 for m in f["ledger"])                                      # noqa: E731
SAMPLES = [                                 # name, level, how it is played, what we look for
    ("Through the crash", 1, dict(stop_buying=21, dawdle=0), lambda f: f["over"] == 2 and f["rank"] >= 3),
    ("Weeks from the end", 1, dict(stop_buying=26, dawdle=.06), lambda f: f["over"] == 1 and f["months"] in (33, 34, 35)),
    ("Too much, too soon", 1, dict(stop_buying=99, max_debt=7500, dawdle=.04), lambda f: f["over"] == 1 and 6 <= f["months"] <= 10),
    ("The boxes were full", 0, dict(stop_buying=23, box_at=32, dawdle=.1), lambda f: f["over"] == 2 and full(f) >= 16 and 0 <= f["worth"] < 5000),
    ("No loan, few machines", 1, dict(stop_buying=23, max_debt=0, dawdle=.04), lambda f: f["months"] >= 20 and len(f["ledger"]) <= 7),
    ("Buying into the crash", 0, dict(stop_buying=99, max_debt=6500, dawdle=.02), lambda f: lasers(f) >= 2 and f["over"] == 2 and f["worth"] < 2500),
    ("Sold at the top", 1, dict(stop_buying=15, max_debt=5500, dawdle=.03, sell_at=19), lambda f: f["over"] == 3 and f["rank"] >= 2),
    ("Fifty cents a play", 0, dict(stop_buying=23, max_debt=5000, dawdle=.03, price=2), lambda f: f["rep"] < 200 and f["months"] >= 12)]


def sample(n):
    _, level, who, want = SAMPLES[n]
    for k in range(1, 120):
        link, f = play(1000 * (n + 1) + k, level, who)
        if want(f):
            return link, f, 1000 * (n + 1) + k
    raise LookupError(f"no such game: {SAMPLES[n][0]}")


def another(n):
    r = random.Random(n)
    return play(n, r.randrange(3), dict(stop_buying=r.choice((12, 20, 23, 28, 99)), max_debt=r.choice((0, 3000, 4500, 6000, 7500)), box_at=r.choice((8, 16, 16, 24, 32)),
                                        dawdle=r.choice((0, .05, .1, .2)), price=r.choice((None, None, None, 1, 2)), sell_at=r.choice((None, None, None, r.randrange(1, 36)))))


def code(link):
    """The link's QR code as an SVG: the address, then # as an octet, then capitals and digits."""
    q.SITE = SHORT.upper()
    g = q.code((7, "L"), q.alnum(q.SITE) + q.octets("#") + q.alnum(link))
    n = len(g)
    path = "".join(f"M{x + 4} {y + 4}h1v1h-1z" for y in range(n) for x in range(n) if g[y][x])
    return f'<svg class="qr" viewBox="0 0 {n + 8} {n + 8}" role="img" aria-label="QR code of this game"><path fill="#fff" d="M0 0h{n + 8}v{n + 8}H0z"/><path d="{path}"/></svg>'


def when(month):
    return f"{A.MONTH_NAMES[month % 12].title()} {1981 + month // 12}"


def main():
    with multiprocessing.get_context("fork").Pool(max(2, min(6, (os.cpu_count() or 2) - 2))) as pool:
        looked, many = pool.map_async(sample, range(len(SAMPLES)), 1), pool.map_async(another, range(1, 97), 4)
        told, more = [(s[0], h) for s, h in zip(SAMPLES, looked.get())], many.get()
    rows = []
    for name, (link, f, seed) in told:
        ended = (None, f"Closed in {when(f['months'] - 1)}", "Still open at the end of 1983", f"Sold in {when(f['months'] - 1)}")[f["over"]]
        what = f"{LEVELS[f['level']].title()} level. {ended}, worth {'-' * (f['worth'] < 0)}${abs(f['worth']):,}"
        print(f"{name:<24}{len(link):>4} letters  {what}  ({len(f['ledger'])} machines, {len(f['shorts'])} short months, name {f['rep']}, full {full(f)}%, seed {seed})")
        rows.append(f'<li><a href="./#{link}">{html.escape(name)}</a><span>{what}</span>{code(link)}</li>')
    page = f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Simulated arcades</title><link rel="icon" href="../icon.svg" type="image/svg+xml"><link rel="stylesheet" href="../fonts/fonts.css"><link rel="stylesheet" href="../shell.css"><link rel="stylesheet" href="game.css">
<body class="page-arcade"><header class="top"><div class="wrap"><a class="brand" href="./">Arcade: your arcades</a></div></header>
<main class="wrap"><h1>Simulated arcades</h1><p>A program ran these arcades, by the game's own rules. Nobody's real game is here. Open one, or point a phone's camera at its code.</p>
<ul class="samples">{''.join(rows)}</ul></main><footer class="wrap small"><p>Made with the help of generative AI models, under the direction of Michael Borck. <a href="../ai-use.html">How AI was used</a>.</p></footer></body></html>"""
    with open(os.path.join(SITE, "samples.html"), "w") as f:
        f.write(page)
    os.makedirs(os.path.join(HERE, "..", "build"), exist_ok=True)
    with open(os.path.join(HERE, "..", "build", "arcades.json"), "w") as f:
        json.dump(dict(samples=[h[:2] for _, h in told], more=more), f)
    left = [report.unpack(k)["left"] for k, _ in more]
    print(f"{len(more)} more for the test. The longest link is {max(len(k) for k, _ in more)} letters of {report.MOST + 1}. Left out: {({v: left.count(v) for v in sorted(set(left))})}")


if __name__ == "__main__":
    rules() if sys.argv[1:] == ["rules"] else main()
