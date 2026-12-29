"""County Seat's page: the lands as the page needs them, and games played by programs to look at.

    python3 tools/counties.py lands      writes site/county-seat/edition-N.js
    python3 tools/counties.py            writes site/county-seat/samples.html, with a QR code for each

The players are the county-seat repo's: its plans, and the computer rival as
the cartridge has it. The games are looked for, so that the page has a late
turn, a hall taken, a rich town that lost and so on. Nothing here is from a
real game. build/counties.json has the same games and some hundreds more,
for tests/counties.mjs.

A link says which edition of the lands it was made with, so an edition that
has been written is never changed: the program stops if it would be.
"""
import html
import json
import multiprocessing
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, "..", "site", "county-seat")
for path in (("lot-and-block", "qr-test", "tools"), ("county-seat", "model"), ("county-seat", "game", "tools")):
    sys.path.insert(0, os.path.join(HERE, "..", "..", *path))
import report                       # noqa: E402
import colour                       # noqa: E402
import gen                          # noqa: E402
import qr as q                      # noqa: E402    Lot & Block's fine code
from gen import G                   # noqa: E402
from cart_rival import CartRival    # noqa: E402
from rivals import make             # noqa: E402

SHORT = "https://reports.retroverse.studio/"
PLANS, LEVELS = ("spread", "hold", "bank"), ("easy", "normal", "hard")
NAMED = [n for _, n in gen.NAMED]


def lands():
    data = report.edition_data()
    if report.fingerprint(data) != report.EDITIONS[report.EDITION]:
        sys.exit("the lands or the rules have changed since their edition: see county-seat/game/tools/report.py")
    data["pictures"] = {name: [[colour.nib(r) for r in shape.split()] for shape in colour.SHAPES[k]] for name, k in (("house", 0), ("shop", 1), ("works", 2), ("hall", 3))}
    number = min(n for n, p in report.EDITIONS.items() if p == report.EDITIONS[report.EDITION])      # editions may share their lands
    path = os.path.join(SITE, f"edition-{number}.js")
    text = f"// Edition {number} of the lands of County Seat. Written by tools/counties.py. Games played on it need it, so it never changes.\nexport default " + json.dumps(data, separators=(",", ":")) + ";\n"
    if os.path.exists(path) and open(path).read() != text:
        sys.exit(f"{path} is another set of lands. An edition never changes: give the new ones a number of their own")
    with open(path, "w") as f:
        f.write(text)
    print(f"edition {report.EDITION}: {len(text)} bytes")


def play(n, two=None, land=None, concedes=False):
    """Game number n: (link, its facts)."""
    rnd = random.Random(n)
    two = rnd.random() < .3 if two is None else two
    land = land or rnd.choice(NAMED + [rnd.randint(1, 255)] * 5)
    level, fog, boom = rnd.randrange(3), rnd.random() < .3, rnd.random() < .3
    g = G.Game(land, G.VARIATIONS["boom"] if boom else None)
    a, b = gen.sides(g)
    who = {a: make(rnd.choice(PLANS), n, rnd.choice(LEVELS)),
           b: make(rnd.choice(PLANS), n + 1, rnd.choice(LEVELS)) if two else CartRival(rnd.choice(PLANS), n, LEVELS[level])}
    f = report.facts(report.play(g, who[G.WEST], who[G.EAST], (rnd.randrange(1, 140), rnd.choice((a, b))) if concedes else None), two, 0 if two else level, fog and not two)
    f["winner"] = {a: 0, b: 1}.get(g.winner, 2)
    link, f["left"] = report.pack(f)
    f["number"] = n                     # play(number, two, land) is this game again, for tools/county_study.py
    return link, f


ends = lambda f: f["samples"][-1]["people"]                                                     # noqa: E731
hall = lambda f: f["month"] < 150                                                               # noqa: E731
roads = lambda f, t: report.holders(f["terrain"], f["samples"][-1]["board"])[0].count(t + 1)     # noqa: E731
SAMPLES = [                                 # name, two players?, what we look for
    ("From behind, late on", False, lambda f: f["winner"] == 0 and f["went"] and 105 < f["turn"] < 135 and not f["left"]),
    ("A hall falls", False, lambda f: hall(f) and f["month"] > 30),
    ("The full purse", False, lambda f: f["winner"] == 1 and f["full"][0] > 60 and f["full"][1] < 10 and f["turn"] > 30),
    ("Two towns, neck and neck", True, lambda f: f["leads"] > 12 and abs(ends(f)[0] - ends(f)[1]) < 6 and not hall(f)),
    ("Won at the crossroads", False, lambda f: f["winner"] == 0 and roads(f, 0) > roads(f, 1) and 0 < ends(f)[0] - ends(f)[1] <= 4 * (roads(f, 0) - roads(f, 1)) and not hall(f)),
    ("Never behind", False, lambda f: f["winner"] == 0 and not f["went"] and not hall(f) and f["level"] == 0),
    ("Boom years, two players", True, lambda f: f["boom"] and f["went"] and 40 < f["turn"] < 110 and not hall(f)),
    ("The hard rival, in fog", False, lambda f: f["winner"] == 1 and f["level"] == 2 and f["fog"] and f["went"] and 30 < f["turn"] < 100)]


def sample(n):
    _, two, want = SAMPLES[n]
    for k in range(1500):
        link, f = play(100000 * (n + 1) + k, two)
        if want(f):
            return link, f
    raise LookupError(f"no such game: {SAMPLES[n][0]}")


def another(n):
    """For the test: every sixth is conceded."""
    return play(n, concedes=n % 6 == 5)


def code(link):
    """The link's QR code as an SVG: the address, then # as an octet, then capitals and digits."""
    q.SITE = SHORT.upper()
    g = q.code((7, "L"), q.alnum(q.SITE) + q.octets("#") + q.alnum(link))
    n = len(g)
    path = "".join(f"M{x + 4} {y + 4}h1v1h-1z" for y in range(n) for x in range(n) if g[y][x])
    return f'<svg class="qr" viewBox="0 0 {n + 8} {n + 8}" role="img" aria-label="QR code of this game"><path fill="#fff" d="M0 0h{n + 8}v{n + 8}H0z"/><path d="{path}"/></svg>'


def main():
    with multiprocessing.get_context("fork").Pool(max(2, min(6, (os.cpu_count() or 2) - 2))) as pool:
        looked, many = pool.map_async(sample, range(len(SAMPLES)), 1), pool.map_async(another, range(240), 8)
        told, more = [(s[0], h) for s, h in zip(SAMPLES, looked.get())], many.get()
    rows, names = [], {n: name.title() for name, n in gen.NAMED}
    for name, (link, f) in told:
        won = "A draw" if f["winner"] == 2 else ("Yellow won", "Blue won")[f["winner"]] if f["two"] else ("You won", "The rival won")[f["winner"]]
        what = f"{names.get(f['land'], 'Land %d' % f['land'])}, {'two players' if f['two'] else 'one player, rival ' + LEVELS[f['level']]}. {won}, {max(ends(f))} people to {min(ends(f))}" + (f", in month {f['month']}" if hall(f) else "")
        print(f"{name:<28}{len(link):>4} letters, left out {f['left']:>2}  {what}, turn {f['turn']}")
        rows.append(f'<li><a href="./#{link}">{html.escape(name)}</a><span>{what}</span>{code(link)}</li>')
    page = f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Simulated games</title><link rel="icon" href="../icon.svg" type="image/svg+xml"><link rel="stylesheet" href="../fonts/fonts.css"><link rel="stylesheet" href="../shell.css"><link rel="stylesheet" href="game.css">
<body class="page-county-seat"><header class="top"><div class="wrap"><a class="brand" href="./">County Seat: your games</a></div></header>
<main class="wrap"><h1>Simulated games</h1><p>Programs played both towns, by the game's own rules. Nobody's real game is here. In a one-player game, "you" is the program with the yellow town. Open one, or point a phone's camera at its code.</p><p>What won each of them, and what to try yourself: <a href="https://county-seat.retroverse.studio/eight-counties.html">Eight Counties</a>, a book.</p>
<ul class="samples">{''.join(rows)}</ul></main><footer class="wrap small"><p>Made with the help of generative AI models, under the direction of Michael Borck. <a href="../ai-use.html">How AI was used</a>.</p></footer></body></html>"""
    with open(os.path.join(SITE, "samples.html"), "w") as f:
        f.write(page)
    os.makedirs(os.path.join(HERE, "..", "build"), exist_ok=True)
    with open(os.path.join(HERE, "..", "build", "counties.json"), "w") as f:
        json.dump(dict(samples=[h for _, h in told], more=more), f)
    left = [f["left"] for _, f in more]
    print(f"{len(more)} more for the test. Left out:", {v: left.count(v) for v in sorted(set(left))})


if __name__ == "__main__":
    lands() if sys.argv[1:] == ["lands"] else main()
