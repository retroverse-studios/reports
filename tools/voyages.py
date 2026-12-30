"""Long Haul's page: the galaxy's rules as the page needs them, and voyages flown by programs to look at.

    python3 tools/voyages.py rules      writes site/long-haul/edition-N.js
    python3 tools/voyages.py            writes site/long-haul/samples.html, with a QR code for each (pypy3 is about ten times faster)

The captains are the long-haul repo's (model/players.py) and two careless
ones from here, and they fly by its model of the game. The voyages are looked for, so that the page has each
way one can end, a long one, a loaded one and so on. Nothing here is from a
real game. build/voyages.json has the same voyages and some hundreds more,
for tests/voyages.mjs.

A link says which edition of the galaxy it was made with, so an edition that
has been written is never changed: the program stops if it would be.
"""
import html
import json
import multiprocessing
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, "..", "site", "long-haul")
for path in (("long-haul",), ("long-haul", "rom", "tools")):
    sys.path.insert(0, os.path.join(HERE, "..", "..", *path))
import report as R                                      # noqa: E402
import send                                             # noqa: E402
from model import galaxy as G, game as GM, players as P  # noqa: E402

ENDED = {GM.STRANDED: R.STRANDED, GM.DESTROYED: R.DESTROYED}
KIND = {"refuel": R.FUEL, "repair": R.REPAIR, "upgrade": R.UPGRADE}


def rules():
    data = R.edition_data()
    if R.fingerprint(data) != R.EDITIONS[R.EDITION]:
        sys.exit("the galaxy has changed since its edition: see long-haul/rom/tools/report.py")
    path = os.path.join(SITE, f"edition-{R.EDITION}.js")
    text = f"// Edition {R.EDITION} of the galaxy of Long Haul. Written by tools/voyages.py. Voyages flown in it need it, so it never changes.\nexport default " + json.dumps(data, separators=(",", ":")) + ";\n"
    if os.path.exists(path) and open(path).read() != text:
        sys.exit(f"{path} is another galaxy. An edition never changes: give the new one a number of its own")
    with open(path, "w") as f:
        f.write(text)
    print(f"edition {R.EDITION}: {len(text)} bytes")


class Fighter(P.Trader):
    """Never pays raiders, never mends the hull, and trades out in the Drift, where they are."""

    def __init__(self, seed):
        super().__init__(seed)
        self.rnd = random.Random(seed)

    def answer(self, g):
        return ("answer", 1)

    def at_port(self, g):
        a = super().at_port(g)
        return None if a and a[0] in ("repair", "upgrade") else a

    def upgrade(self, g):
        return None

    def plan(self, g):
        far = [m for m in G.markets(g.seed) if G.quadrant(g.seed, m.pos).danger > 1 and G.dist(m.pos, g.pos) and g.can_dock(m)]
        return (self.rnd.choice(far), "look")


class Dry(P.Trader):
    """Forgets to look at the gauge: it buys fuel only when there is none, and flies as far as the tank goes."""

    def at_port(self, g):
        a = super().at_port(g)
        if a and a[0] == "refuel" and g.fuel > 3:
            full, g.fuel = g.fuel, g.fuel_max()         # the rest of its business, as if the tank were full
            a = super().at_port(g)
            g.fuel = full
        return a

    def hop(self, g, dest):
        near = [p for y in range(G.H) for x in range(G.W) if g.can_jump(p := (x, y))]
        return ("jump", min(near, key=lambda p: (G.dist(p, dest), p))) if near else ("wait",)


class Ship:
    """What the ledger looks at, at one moment."""

    def __init__(self, g):
        self.day, self.credit, self.goods, self.pos, self.xp, self.up = g.day, g.credit, list(g.goods), g.pos, g.xp, dict(g.up)
        self.steps = sum(1 << i for i, f in enumerate(GM.STORY_FLAGS) if f in g.flags)
        self.beacons = sum(1 << i for i, (c, _, _) in enumerate(G.BEACONS) if G.parse(c) in g.lit)
        self.charted = len(g.charted)


def fly(n, captain=None, days=None, seed=None, loaded=None):
    """Voyage number n: (link, its facts). `loaded`: the day it was loaded from a SaveKey."""
    rnd = random.Random(n)
    seed = seed or rnd.choice([0xACE1, rnd.randrange(1, 65536)])
    captain = captain or rnd.choice((P.Story, P.Story, P.Trader, Fighter, Dry))
    days = days or rnd.choice((rnd.randrange(3, 60), rnd.randrange(3, 60), rnd.randrange(60, 400)))
    if loaded is None and rnd.random() < .15:
        loaded = rnd.randrange(2, 80)
    g, who = GM.Game(seed, noise=n & 0xFFFF), captain(n & 0xFFFF)
    log, aboard = R.Log(seed, n & 255, Ship(g), 0), 0
    while not g.over and g.day < days:
        a = who.choose(g)
        g.act(a)
        s = Ship(g)
        if a[0] in ("jump", "leave", "answer"):
            log.arrive(s)
        elif a[0] == "dock":
            log.dock(s, g.quad().worlds.index(a[1]))
        elif a[0] in ("buy", "sell"):
            log.trade(s, a[1], a[2])
        elif a[0] in KIND:
            log.trade(s, KIND[a[0]])
        if loaded and g.day >= loaded and not g.docked and not g.over:
            log, loaded = R.Log(seed, n & 255, s, None, True), None
            aboard = sum(log.basis)
    s = Ship(g)
    log.close(s)
    ending = R.FLYING if not g.over else ENDED.get(g.over) or rnd.choice((R.SEALED, R.OPENED))
    link = R.pack(log, s, ending)
    f = R.read(link)
    assert log.credit0 + aboard + sum(log.total) - sum(log.basis) == g.credit
    f["names"] = [G.quadrant(seed, t["at"]).worlds[t["world"]].name if t["world"] is not None else None for t in f["stops"]]
    f["exact"] = dict(total=log.total, basis=sum(log.basis), charted=s.charted)
    return link, f


made = lambda f: f["credit"] - f["credit0"]                                                      # noqa: E731
SAMPLES = [                                 # name, captain, days, loaded, what we look for
    ("The seal holds", P.Story, 900, 0, lambda f: f["ending"] == "SEALED" and f["left"] < 2 and f["count"] < 60),
    ("Tomorrow is open", P.Story, 900, 0, lambda f: f["ending"] == "OPENED" and f["left"] < 3 and f["beacons"] > 15),
    ("Lost with goods aboard", Fighter, 900, 0, lambda f: f["ending"] == "DESTROYED" and f["basis"] > 50 and f["count"] > 10),
    ("Dry tanks", Dry, 900, 0, lambda f: f["ending"] == "STRANDED" and f["count"] > 6),
    ("Twelve days out", P.Trader, 12, 0, lambda f: f["ending"] == "FLYING" and made(f) > 50 and f["count"] > 4),
    ("A year of trading", P.Trader, 366, 0, lambda f: f["ending"] == "FLYING" and f["left"] > 3),
    ("Halfway through the search", P.Story, 60, 0, lambda f: bin(f["steps"]).count("1") == 4 and f["ending"] == "FLYING"),
    ("Picked up again", P.Story, 900, 60, lambda f: f["loaded"] and f["ending"] == "SEALED" and f["count"] > 15)]


def sample(n):
    name, captain, days, loaded, want = SAMPLES[n]
    for k in range(300):
        link, f = fly(100000 * (n + 1) + k, captain, days, None, loaded)
        if want(f):
            return link, f
    raise LookupError(f"no such voyage: {name}")


def code(link):
    """The link's QR code as an SVG, the cartridge's own squares."""
    g = send.squares(link)
    n = len(g)
    path = "".join(f"M{x + 4} {y + 4}h1v1h-1z" for y in range(n) for x in range(n) if g[y][x])
    return f'<svg class="qr" viewBox="0 0 {n + 8} {n + 8}" role="img" aria-label="QR code of this voyage"><path fill="#fff" d="M0 0h{n + 8}v{n + 8}H0z"/><path d="{path}"/></svg>'


SAID = {"FLYING": "still flying", "SEALED": "the seal held", "OPENED": "the seal broken", "STRANDED": "stranded", "DESTROYED": "the ship lost"}


def main():
    with multiprocessing.get_context("fork").Pool(max(2, min(6, (os.cpu_count() or 2) - 2))) as pool:
        looked, many = pool.map_async(sample, range(len(SAMPLES)), 1), pool.map_async(fly, range(160), 4)
        told, more = [(s[0], v) for s, v in zip(SAMPLES, looked.get())], many.get()
    rows = []
    for name, (link, f) in told:
        what = f"Seed ${f['seed']:04X}, day {f['day']}: {SAID[f['ending']]}. {f['credit0']:,} credits to {f['credit']:,}, {f['count']} stops"
        print(f"{name:<28}{len(link):>4} letters, left out {f['left']:>2}  {what}")
        rows.append(f'<li><a href="./#{link}">{html.escape(name)}</a><span>{what}</span>{code(link)}</li>')
    page = f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Simulated voyages</title><link rel="icon" href="../icon.svg" type="image/svg+xml"><link rel="stylesheet" href="../fonts/fonts.css"><link rel="stylesheet" href="../shell.css"><link rel="stylesheet" href="game.css">
<body class="page-long-haul"><header class="top"><div class="wrap"><a class="brand" href="./">Long Haul: your voyages</a></div></header>
<main class="wrap"><h1>Simulated voyages</h1><p>Programs flew these, by the game's own rules. Nobody's real voyage is here: "you" is the program. Open one, or point a phone's camera at its code.</p>
<ul class="samples">{''.join(rows)}</ul></main><footer class="wrap small"><p>Made with the help of generative AI models, under the direction of Michael Borck. <a href="../ai-use.html">How AI was used</a>.</p></footer></body></html>"""
    with open(os.path.join(SITE, "samples.html"), "w") as f:
        f.write(page)
    os.makedirs(os.path.join(HERE, "..", "build"), exist_ok=True)
    with open(os.path.join(HERE, "..", "build", "voyages.json"), "w") as f:
        json.dump(dict(samples=[v for _, v in told], more=more), f)
    left = [f["left"] for _, f in more]
    print(f"{len(more)} more for the test. Left out:", {v: left.count(v) for v in sorted(set(left))}, {e: sum(f["ending"] == e for _, f in more) for e in SAID})


if __name__ == "__main__":
    rules() if sys.argv[1:] == ["rules"] else main()
