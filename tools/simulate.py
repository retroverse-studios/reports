"""Towns played by a program, as reports to look at.

    python3 tools/simulate.py          writes site/lot-and-block/samples.html, with a QR code for each

The simulated players of Lot & Block (lot-and-block/grow-test/tools/tune.py)
play its rules for 25 years. Nothing here is from a real game.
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
tune.PLAYERS["spender"] = dict(services={town.PARK: 0, town.FIRE: 0, town.HEALTH: 0, town.SCHOOL: 0}, reserve=0, pace=4, follow=False)


def play(player, level, land, seed, focus):
    """One game -> its report, as report.pack wants it, and its lots."""
    rng = random.Random(seed)
    number = rng.randrange(256) if land == town.L_RANDOM else 0
    if player == "wander":
        t = wander(level, land, number, seed)
    else:
        town.world = lambda which=0, _=None: bare(which, town.number_seed(number) if which == town.L_RANDOM else None)
        tune.game((player, level, land, seed, ()))
        town.world = bare
        t = made[-1]
    t.focus = focus
    final = None if t.bankrupt or t.year < town.GOAL_YEAR else t.final_grade()
    return dict(chance=rng.randrange(256), land=land, number=number, level=level, focus=focus, bankrupt=int(t.bankrupt), year=t.year, city=t.won,
                final=final, people=t.pop, money=t.funds, years=t.hist), t.w


# what to call it, who plays, level, land, chance, focus
TOWNS = [("A town that did well", "planner", 1, 0, 3, 0), ("A town of winding streets", "wander", 1, 2, 10, 3), ("Streets by the river", "wander", 1, 0, 13, 3),
         ("A town that struggled", "tax 3", 1, 1, 2, 3), ("A town that went bankrupt", "low at start", 2, 3, 8, 2),
         ("Rich, with no services", "no services", 1, 1, 2, 0), ("A random land", "slow planner", 0, 5, 12, 1), ("Works beside the houses", "careless", 2, 3, 8, 3),
         ("Bankrupt in two years", "spender", 2, 0, 5, 0), ("A forest town", "late power", 1, 2, 7, 3)]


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
    for name, player, level, land, seed, focus in TOWNS:
        r, w = play(player, level, land, seed, focus)
        text = report.pack(r)
        parts, whole = city.codes(w, r["chance"], r["year"]), city.whole(text, w, r["year"])
        out.append(dict(name=name, link=text, codes=parts, whole=whole, report=r, lots=[city.plain(v) for row in w for v in row]))
        what = f"{LEVELS[level].title()} level, {r['people']} people, " + (f"bankrupt in year {r['year']}" if r["bankrupt"] else f"final grade {town.GRADES[r['final']]}")
        print(f"{name:<28}{what:<50}{len(text)} letters and {len(parts)} for the town, {len(city.pack(w))} bytes")
        labels = ["The report"] + ["The town"] * (len(parts) == 1) + [f"The town, {i + 1} of {len(parts)}" for i in range(len(parts)) if len(parts) > 1]
        codes = "".join(f"<figure>{qr(SITE, c)}<figcaption>{label}</figcaption></figure>" for c, label in zip([text] + parts, labels))
        rows.append(f'<li><a href="./#{whole}">{html.escape(name)}</a><span>{what}</span><div class="codes">{codes}</div></li>')
    page = f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Simulated towns</title><link rel="icon" href="../icon.svg" type="image/svg+xml"><link rel="stylesheet" href="../fonts/fonts.css"><link rel="stylesheet" href="../shell.css"><link rel="stylesheet" href="game.css">
<body class="page-lot-and-block"><header class="top"><div class="wrap"><a class="brand" href="./">Lot &amp; Block: your towns</a></div></header>
<main class="wrap"><h1>Simulated towns</h1><p>A program played these games of Lot &amp; Block by the game's own rules. Nobody's real game is here. Open one to see its report and its book. Or do as you would at the television: point a phone's camera at the report's code, and then at the town's. The same ten are <a href="https://lot-and-block.retroverse.studio/towns.html">a book to study</a>, with how each was played.</p>
<ul class="samples">{''.join(rows)}</ul></main><footer class="wrap small"><p>Made with the help of generative AI models, under the direction of Michael Borck. <a href="../ai-use.html">How AI was used</a>.</p></footer></body></html>"""
    with open(os.path.join(HERE, "..", "site", "lot-and-block", "samples.html"), "w") as f:
        f.write(page)
    os.makedirs(os.path.join(HERE, "..", "build"), exist_ok=True)
    with open(os.path.join(HERE, "..", "build", "samples.json"), "w") as f:
        json.dump(out, f)


if __name__ == "__main__":
    main()
