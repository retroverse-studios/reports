"""Paddock's page: the rules as the page needs them, and games played by programs to look at.

    python3 tools/parks.py rules     writes site/paddock/edition-N.js and site/paddock/animals.js
    python3 tools/parks.py           writes site/paddock/samples.html, with a QR code for each

Paddock is the third game of Keepers. Its rules are the keepers repo's own
(games/03-paddock/sims), and so are the players: the plans that were made to
look for a trick that beats the game. They walk to every gate and page, as a
person must. The games are looked for, so that the page has a closed park, one
that was shut, a sold one and so on. Nothing here is from a real game.
build/parks.json has the same games and some more, for tests/parks.mjs.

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
SITE = os.path.join(HERE, "..", "site", "paddock")
GAME = os.path.join(HERE, "..", "..", "keepers", "games", "03-paddock")
for path in (os.path.join(HERE, "..", "..", "lot-and-block", "qr-test", "tools"), os.path.join(GAME, "sims"), os.path.join(GAME, "tools")):
    sys.path.insert(0, path)
import report                       # noqa: E402
import qr as q                      # noqa: E402    Lot & Block's fine code
import plans                        # noqa: E402    the players
from report import P                # noqa: E402    the model

SHORT = "https://reports.retroverse.studio/"
LEVELS = [n.lower() for n in P.LEVEL_NAMES]
SEASONS = ["spring", "summer", "autumn", "winter"]


def rules():
    data = report.edition_data()
    if report.fingerprint(data) != report.EDITIONS[report.EDITION]:
        sys.exit("the rules have changed since their edition: see keepers/games/03-paddock/tools/report.py")
    path = os.path.join(SITE, f"edition-{report.EDITION}.js")
    text = f"// Edition {report.EDITION} of the rules of Paddock. Written by tools/parks.py. Games played on it need it, so it never changes.\nexport default " + json.dumps(data, separators=(",", ":")) + ";\n"
    if os.path.exists(path) and open(path).read() != text:
        sys.exit(f"{path} is another set of rules. An edition never changes: give the new ones a number of their own")
    with open(path, "w") as f:
        f.write(text)
    spec = importlib.util.spec_from_file_location("paddock_tables", os.path.join(GAME, "tools", "make_tables.py"))
    tables = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tables)
    art = [[row for row in a.strip("\n").split("\n")] for _, a in tables.ANIMALS.values()]
    with open(os.path.join(SITE, "animals.js"), "w") as f:
        f.write("// The animals as the cartridge draws them, each dot twice as wide as it is high. Written by tools/parks.py.\nexport default " + json.dumps(art, separators=(",", ":")) + ";\n")
    print(f"edition {report.EDITION}: {len(text)} bytes, and {len(art)} animals")


class Watched(report.Recorded):
    """And what each animal really brought in, to hold the page's own sums to."""

    def __init__(self, *a, **k):
        self.stays, self.here = [], [None] * P.PENS
        super().__init__(*a, **k)
        self.arrive(0, P.IGUANODON)

    def arrive(self, p, kind):
        self.here[p] = dict(pen=p, kind=kind, took=0, feed=0)
        self.stays.append(self.here[p])

    def buy_animal(self, p, kind):
        ok = super().buy_animal(p, kind)
        if ok:
            self.arrive(p, kind)
        return ok

    def _finish(self, job, p):
        if job == "feed" and self.on_show(p):
            self.here[p]["feed"] += P.ANIMALS[self.kind[p]][4]
        super()._finish(job, p)

    def _week(self):
        parts, all_, seen = [0] * P.PENS, max(1, self.draw()), 0
        for p in range(P.PENS):
            if self.on_show(p):
                k, bad = P.ANIMALS[self.kind[p]][3], self.hunger[p] >= P.HUNGRY or self.sick[p]
                parts[p] = k - (k >> P.HIDES_SHIFT) if bad else k
                seen += not bad
        well = [self.on_show(p) and self.hunger[p] < P.HUNGRY and not self.sick[p] for p in range(P.PENS)]
        here, took, stalls = list(self.here), self.takings, self.stalls
        super()._week()
        gate, stalls = self.takings - took - (self.stalls - stalls), self.stalls - stalls
        for p in range(P.PENS):
            if parts[p]:
                here[p]["took"] += gate * parts[p] / all_ + (stalls / seen if well[p] else 0)


def play(seed, level, who):
    g, b = Watched(seed, level), plans.Plan(seed=seed, **who)
    while not g.over:
        if g.pending:
            o = plans.Pages(g, alarm=True)
            o.choose(b.loose_answer(g))
            b.pushed = P.NONE
        else:
            if b.visit(g):
                b.pushed = P.NONE
                if not g.over:
                    g.step(P.NONE, False)
                continue
        stick, fire = b.act(g)
        g.step(stick, fire)
        b.pushed = stick
    f = report.facts(g)
    f["stays"] = [dict(s, took=round(s["took"])) for s in g.stays]
    return report.pack(f), f


I, S, T, B, A, X = range(P.KINDS)
FILL = dict(pick="cheap", swap=True)            # the cheapest animal he does not have, pen by pen; then the stegosaur out and the tyrannosaur in
SLOW = dict(feed=140, mend=110, dawdle=.03)     # feeds and mends late, and stands about
SAMPLES = [                                     # name, level, how it is played, what we look for
    ("Five pens, five animals", 1, FILL, lambda f: f["rank"] == 4 and f["worth"] > 85000 and f["escapes"] == 1),
    ("Three is company", 1, plans.THREE, lambda f: f["over"] == 1 and f["rank"] == 3 and f["escapes"] >= 1),
    ("Too much, too soon", 1, dict(FILL, debt=12000), lambda f: f["over"] == 0 and 12 <= f["seasons"] <= 26),
    ("Behind with the feeding", 2, dict(FILL, **SLOW), lambda f: f["over"] == 0 and f["seasons"] >= 24 and f["escapes"] >= 3),
    ("The fences went", 1, dict(FILL, mend=60, alarm=P.STAY_OPEN, dawdle=.02), lambda f: f["over"] == 2 and 8 <= f["seasons"] <= 30),
    ("Sold at the top", 1, dict(FILL, leave=18), lambda f: f["over"] == 3 and f["rank"] >= 2),
    ("Fewer animals for the slump", 1, dict(FILL, sell=(18, (I, S, T)), buy=(plans.GOOD,)), lambda f: f["over"] == 1 and 10000 <= f["worth"] < 60000 and f["escapes"]),
    ("The wardens' best customer", 0, dict(FILL, mend=78, alarm=P.WARDENS, vets=False), lambda f: f["over"] == 1 and f["escapes"] >= 14 and any(e["what"] == report.DIE for e in f["events"]))]


def sample(n):
    _, level, who, want = SAMPLES[n]
    for k in range(1, 100):
        link, f = play(1000 * (n + 1) + k, level, who)
        if want(f):
            return link, f, 1000 * (n + 1) + k
    raise LookupError(f"no such game: {SAMPLES[n][0]}")


def another(n):
    r = random.Random(n)
    return play(n, r.randrange(3), dict(plans.made_up(r), swap=r.random() < .4, dawdle=r.choice((0, .02, .05))))


def code(link):
    """The link's QR code as an SVG: the address, then # as an octet, then capitals and digits."""
    q.SITE = SHORT.upper()
    g = q.code((7, "L"), q.alnum(q.SITE) + q.octets("#") + q.alnum(link))
    n = len(g)
    path = "".join(f"M{x + 4} {y + 4}h1v1h-1z" for y in range(n) for x in range(n) if g[y][x])
    return f'<svg class="qr" viewBox="0 0 {n + 8} {n + 8}" role="img" aria-label="QR code of this game"><path fill="#fff" d="M0 0h{n + 8}v{n + 8}H0z"/><path d="{path}"/></svg>'


def when(season):
    return f"{SEASONS[season % 4]} {1925 + season // 4}"


def main():
    with multiprocessing.get_context("fork").Pool(max(2, min(5, (os.cpu_count() or 2) - 3))) as pool:
        looked, many = pool.map_async(sample, range(len(SAMPLES)), 1), pool.map_async(another, range(1, 97), 4)
        told, more = [(s[0], h) for s, h in zip(SAMPLES, looked.get())], many.get()
    rows = []
    for name, (link, f, seed) in told:
        last = when(f["seasons"] - 1)
        ended = (f"Closed in {last}", "Still open at the end of 1934", f"Shut by the county in {last}", f"Sold in {last}")[f["over"]]
        what = f"{LEVELS[f['level']].title()} level. {ended}, worth {'-' * (f['worth'] < 0)}${abs(f['worth']):,}"
        print(f"{name:<28}{len(link):>4} letters  {what}  ({len(f['events'])} events, {f['escapes']} escapes, {f['hurt']} hurt, left {report.unpack(link)['left']}, seed {seed})")
        rows.append(f'<li><a href="./#{link}">{html.escape(name)}</a><span>{what}</span>{code(link)}</li>')
    page = f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Simulated parks</title><link rel="icon" href="../icon.svg" type="image/svg+xml"><link rel="stylesheet" href="../fonts/fonts.css"><link rel="stylesheet" href="../shell.css"><link rel="stylesheet" href="game.css">
<body class="page-paddock"><header class="top"><div class="wrap"><a class="brand" href="./">Paddock: your parks</a></div></header>
<main class="wrap"><h1>Simulated parks</h1><p>A program kept these parks, by the game's own rules. Nobody's real game is here. Open one, or point a phone's camera at its code.</p>
<ul class="samples">{''.join(rows)}</ul></main><footer class="wrap small"><p>Made with the help of generative AI models, under the direction of Michael Borck. <a href="../ai-use.html">How AI was used</a>.</p></footer></body></html>"""
    with open(os.path.join(SITE, "samples.html"), "w") as f:
        f.write(page)
    os.makedirs(os.path.join(HERE, "..", "build"), exist_ok=True)
    with open(os.path.join(HERE, "..", "build", "parks.json"), "w") as f:
        json.dump(dict(samples=[h for _, h in told], more=more), f)
    left = [report.unpack(k)["left"] for k, _ in more]
    print(f"{len(more)} more for the test. The longest link is {max(len(k) for k, _ in more)} letters of {report.MOST + 1}. Left out: {({v: left.count(v) for v in sorted(set(left))})}")


if __name__ == "__main__":
    rules() if sys.argv[1:] == ["rules"] else main()
