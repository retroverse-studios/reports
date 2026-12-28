"""Towns played by a program, as reports to look at.

    python3 tools/simulate.py          writes site/lot-and-block/samples.html, with a QR code for each

The simulated players of Lot & Block (lot-and-block/grow-test/tools/tune.py)
play its rules for 25 years, or for 10, 50 or 99. Nothing here is from a real game.
"""
import html
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.join(HERE, "..", "..", "lot-and-block")
sys.path[:0] = [HERE, os.path.join(LAB, "grow-test", "tools"), os.path.join(LAB, "qr-test", "tools")]
import city     # noqa: E402
import report   # noqa: E402
import town     # noqa: E402
import tune     # noqa: E402

SITE = "https://reports.retroverse.studio/"
LEVELS = [n for n, _, _ in town.LEVELS]
made = []


class Kept(town.Town):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        made.append(self)


town.Town = Kept
bare = town.world
TOOL = {kind: i for i, (_, kind, _) in enumerate(town.TOOLS) if kind is not None}


def wander(level, land, number, seed, bend=.12, pace=3):
    """A town laid out more as a person might: streets that turn and branch, and services where there is room."""
    rng = random.Random(seed)
    t = Kept(bare(land, town.number_seed(number) if land == town.L_RANDOM else None), funds=town.LEVELS[level][1])
    t.rnd = rng.randrange(1, 256)
    ways = [(0, -1), (1, 0), (0, 1), (-1, 0)]
    ends, beside = [(town.START_BX * town.BW + 4, town.START_BY * town.BH + 4, 1)], []

    def road(n):
        i = rng.randrange(len(ends))
        x, y, d = ends[i]
        for _ in range(n):
            if rng.random() < bend:
                d = (d + rng.choice((1, 3))) % 4
            nx, ny = x + ways[d][0], y + ways[d][1]
            if not (0 < nx < town.WW - 1 and 0 < ny < town.WH - 1) or not (t.w[ny][nx] == town.ROAD or t.use(TOOL[town.ROAD], nx, ny)):
                d = (d + 1) % 4
                continue
            x, y = nx, ny
            beside.extend((x + a, y + b) for a, b in ways)
            if rng.random() < .1:
                ends.append((x, y, (d + 1) % 4))
        ends[i] = (x, y, d)

    road(9)
    while t.months < town.GOAL_YEAR * 12 + 1 and not t.bankrupt:
        short = t.pop + t.shops + t.works + 8 >= t.stn * town.CAP
        for _ in range(rng.randint(1, pace)):
            free = [p for p in beside if t.w[p[1]][p[0]] in (town.GRASS, town.TREES)]
            if len(free) < 4 and t.funds > 200:
                road(rng.randint(3, 9))
            elif free and t.funds > 200:
                spot = free[0] if rng.random() < .6 else rng.choice(free)
                want = [k for k, w in zip((town.HOUSE, town.SHOP, town.WORKS), t.want) if w]
                if short and t.funds > 450:
                    t.use(TOOL[town.POWER], *spot)
                    short = False
                elif t.pop > 14 and t.funds > 400 and rng.random() < .13:
                    t.use(TOOL[rng.choice(town.SERVICES)], *spot)
                elif want:
                    t.use(TOOL[rng.choice(want)], *spot)
        tune.month(t)
    return t


def country(level, land, number, seed, places):
    """A middle and small places far from it. places: the year each is begun, where, and whether a road is laid to it."""
    rng = random.Random(seed)
    t = Kept(bare(land, town.number_seed(number) if land == town.L_RANDOM else None), funds=town.LEVELS[level][1])
    t.rnd = rng.randrange(1, 256)
    spots, todo, way = [], [], []

    def street(x0, y0, long):               # a street with a cross street, and the lots beside them
        cells = [(x0 + i, y0) for i in range(long)] + [(x0 + long // 2, y0 + j) for j in range(-3, 4)]
        way.extend(c for c in cells if 0 <= c[0] < town.WW and 0 <= c[1] < town.WH)
        beside = [(x + a, y + b) for x, y in cells for a, b in ((0, -1), (0, 1), (-1, 0), (1, 0)) if (x + a, y + b) not in cells]
        spots.append([p for p in dict.fromkeys(beside) if 0 <= p[0] < town.WW and 0 <= p[1] < town.WH])

    hx, hy = town.START_BX * town.BW + 2, town.START_BY * town.BH + 4
    street(hx, hy, 14)
    places = sorted(places)
    while t.months < town.GOAL_YEAR * 12 + 1 and not t.bankrupt:
        while places and t.months >= places[0][0] * 12 and t.funds > 600:
            _, x, y, joined = places.pop(0)
            if joined:                      # a road across country, and then along
                way.extend((hx + 7, j) for j in range(min(hy, y), max(hy, y) + 1))
                way.extend((i, y) for i in range(min(hx + 7, x), max(hx + 7, x) + 1))
            street(x, y, 9)
        if t.months in (60, 132):
            street(hx, hy + (6 if t.months == 60 else -6), 14)
        while way and t.funds > 160:
            c = way.pop(0)
            if t.w[c[1]][c[0]] in (town.GRASS, town.TREES):
                t.use(TOOL[town.ROAD], *c)
        for _ in range(3):
            k = rng.choices(range(len(spots)), [6] + [2] * (len(spots) - 1))[0]
            free = [p for p in spots[k] if t.w[p[1]][p[0]] in (town.GRASS, town.TREES)]
            want = [v for v, w in zip((town.HOUSE, town.SHOP, town.WORKS), t.want) if w]
            if not free or way or t.funds < 200:
                continue
            spot = free[0] if rng.random() < .5 else rng.choice(free)
            if t.pop + t.shops + t.works + 8 >= t.stn * town.CAP:
                if t.funds > 560:
                    t.use(TOOL[town.POWER], *spot)
            elif t.pop > 14 and t.funds > 500 and rng.random() < .12:
                t.use(TOOL[rng.choice(town.SERVICES)], *spot)
            elif want:
                t.use(TOOL[rng.choice(want)], *spot)
        tune.month(t)
    return t


COUNTRY = [(6, 8, 9, False), (8, 76, 28, True), (12, 14, 54, False), (15, 80, 57, False)]
tune.PLAYERS["spender"] = dict(services={town.PARK: 0, town.FIRE: 0, town.HEALTH: 0, town.SCHOOL: 0}, reserve=0, pace=4, follow=False)


def play(player, level, land, seed, focus, term=town.TERM_25):
    """One game -> its report, as report.pack wants it, and its lots."""
    rng = random.Random(seed)
    number = rng.randrange(256) if land == town.L_RANDOM else 0
    if player == "wander":
        t = wander(level, land, number, seed)
    elif player == "country":
        t = country(level, land, number, seed, COUNTRY)
    else:
        town.world = lambda which=0, _=None: bare(which, town.number_seed(number) if which == town.L_RANDOM else None)
        tune.game((player, level, land, seed, (), [term]))
        town.world = bare
        t = made[-1]
    t.focus = focus
    final = None if t.bankrupt or t.year < t.goal_year else t.final_grade()
    return dict(term=term, chance=rng.randrange(256), land=land, number=number, level=level, focus=focus, bankrupt=int(t.bankrupt), year=t.year, city=t.won,
                final=final, people=t.pop, money=t.funds, years=t.hist), t.w


# what to call it, who plays, level, land, chance, focus, and how long the game is (town.TERMS) if not 25 years
TOWNS = [("A town that did well", "planner", 1, 0, 3, 0), ("A town of winding streets", "wander", 1, 2, 10, 3), ("Streets by the river", "wander", 1, 0, 13, 3),
         ("A town that struggled", "tax 3", 1, 1, 2, 3), ("A town that went bankrupt", "low at start", 2, 3, 8, 2),
         ("Rich, with no services", "no services", 1, 1, 2, 0), ("A random land", "slow planner", 0, 5, 12, 1), ("Works beside the houses", "careless", 2, 3, 8, 3),
         ("Bankrupt in two years", "spender", 2, 0, 5, 0), ("A forest town", "late power", 1, 2, 7, 3),
         ("Country towns", "country", 0, 4, 4, 3),           # (the ten before it are the book of Ten Towns)
         ("Ten years", "planner", 1, 3, 1003, 0, 0), ("Fifty years", "slow planner", 1, 0, 1000, 3, 2), ("Ninety-nine years", "careless", 1, 4, 1004, 0, 3),
         ("Bankrupt in a long game", "low at start", 2, 0, 2000, 3, 3)]


def qr(address, text):
    """The link's QR code as an SVG, made as the QR test's cartridge has it."""
    import qr as q
    q.SITE = address.upper()
    bits = q.alnum(q.SITE) + q.octets("#" + text)
    size = sum(q.SIZES[7, "L"][2]) * 8
    if len(bits) > size:
        raise SystemExit(f"{address} is too long: {len(bits)} bits, and there is room for {size}")
    g = q.code((7, "L"), bits)
    n = len(g)
    path = "".join(f"M{x + 4} {y + 4}h1v1h-1z" for y in range(n) for x in range(n) if g[y][x])
    return f'<svg class="qr" viewBox="0 0 {n + 8} {n + 8}" role="img" aria-label="QR code of this report"><path fill="#fff" d="M0 0h{n + 8}v{n + 8}H0z"/><path d="{path}"/></svg>'


def main():
    rows, out = [], []
    for name, player, level, land, seed, focus, *term in TOWNS:
        r, w = play(player, level, land, seed, focus, *term)
        text = report.pack(r)
        parts, whole = city.codes(w, r["chance"], r["year"]), city.whole(text, w, r["year"])
        out.append(dict(name=name, link=text, codes=parts, whole=whole, report=r, lots=[city.plain(v) for row in w for v in row]))
        what = f"{LEVELS[level].title()} level, {town.TERMS[r['term']][0]} years, {r['people']} people, " + (f"bankrupt in year {r['year']}" if r["bankrupt"] else f"final grade {town.GRADES[r['final']]}")
        print(f"{name:<28}{what:<50}{len(text)} letters and {len(parts)} for the town, {len(city.pack(w))} bytes")
        labels = ["The report"] + ["The town"] * (len(parts) == 1) + [f"The town, {i + 1} of {len(parts)}" for i in range(len(parts)) if len(parts) > 1]
        codes = "".join(f"<figure>{qr(SITE, c)}<figcaption>{label}</figcaption></figure>" for c, label in zip([text] + parts, labels))
        rows.append(f'<li><a href="./#{whole}">{html.escape(name)}</a><span>{what}</span><div class="codes">{codes}</div></li>')
    page = f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Simulated towns</title><link rel="icon" href="../icon.svg" type="image/svg+xml"><link rel="stylesheet" href="../fonts/fonts.css"><link rel="stylesheet" href="../shell.css"><link rel="stylesheet" href="game.css">
<body class="page-lot-and-block"><header class="top"><div class="wrap"><a class="brand" href="./">Lot &amp; Block: your towns</a></div></header>
<main class="wrap"><h1>Simulated towns</h1><p>A program played these games of Lot &amp; Block by the game's own rules. Nobody's real game is here. Open one to see its report and its book. Or do as you would at the television: point a phone's camera at the report's code, and then at the town's. The first ten are <a href="https://lot-and-block.retroverse.studio/towns.html">a book to study</a>, with how each was played. The eleventh has districts: a city with country towns around it. The last few are games of 10, 50 and 99 years.</p>
<ul class="samples">{''.join(rows)}</ul></main><footer class="wrap small"><p>Made with the help of generative AI models, under the direction of Michael Borck. <a href="../ai-use.html">How AI was used</a>.</p></footer></body></html>"""
    with open(os.path.join(HERE, "..", "site", "lot-and-block", "samples.html"), "w") as f:
        f.write(page)
    os.makedirs(os.path.join(HERE, "..", "build"), exist_ok=True)
    with open(os.path.join(HERE, "..", "build", "samples.json"), "w") as f:
        json.dump(out, f)


if __name__ == "__main__":
    main()
