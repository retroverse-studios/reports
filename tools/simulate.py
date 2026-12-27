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
tune.PLAYERS["spender"] = dict(services={town.PARK: 0, town.FIRE: 0, town.HEALTH: 0, town.SCHOOL: 0}, reserve=0, pace=4, follow=False)


def play(player, level, land, seed, focus):
    """One game -> its report, as report.pack wants it."""
    r = tune.game((player, level, land, seed, ()))
    t = made[-1]
    rng = random.Random(seed)
    number = rng.randrange(256) if land == town.L_RANDOM else 0
    return dict(chance=rng.randrange(256), land=land, number=number, level=level, focus=focus, bankrupt=int(t.bankrupt), year=t.year, city=t.won,
                final=None if t.bankrupt or t.year < town.GOAL_YEAR else r["finals"][focus], people=t.pop, money=t.funds, years=t.hist)


# what to call it, who plays, level, land, chance, focus
TOWNS = [("A town that did well", "planner", 1, 0, 3, 0), ("A town that struggled", "tax 3", 1, 1, 2, 3), ("A town that went bankrupt", "low at start", 2, 3, 8, 2),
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
        r = play(player, level, land, seed, focus)
        text = report.pack(r)
        out.append(dict(name=name, link=text, report=r))
        what = f"{LEVELS[level].title()} level, {r['people']} people, " + (f"bankrupt in year {r['year']}" if r["bankrupt"] else f"final grade {town.GRADES[r['final']]}")
        print(f"{name:<28}{what:<50}{len(text)} letters")
        rows.append(f'<li><a href="./#{text}">{html.escape(name)}</a><span>{what}</span>{qr(SITE, text)}</li>')
    page = f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Simulated towns</title><link rel="icon" href="../icon.svg" type="image/svg+xml"><link rel="stylesheet" href="../fonts/fonts.css"><link rel="stylesheet" href="../shell.css"><link rel="stylesheet" href="game.css">
<body class="page-lot-and-block"><header class="top"><div class="wrap"><a class="brand" href="./">Lot &amp; Block: your towns</a></div></header>
<main class="wrap"><h1>Simulated towns</h1><p>A program played these games of Lot &amp; Block by the game's own rules. Nobody's real game is here. Open one to see its report, or point a phone's camera at its code.</p>
<ul class="samples">{''.join(rows)}</ul></main><footer class="wrap small"><p>Made with the help of generative AI models, under the direction of Michael Borck. <a href="../ai-use.html">How AI was used</a>.</p></footer></body></html>"""
    with open(os.path.join(HERE, "..", "site", "lot-and-block", "samples.html"), "w") as f:
        f.write(page)
    os.makedirs(os.path.join(HERE, "..", "build"), exist_ok=True)
    with open(os.path.join(HERE, "..", "build", "samples.json"), "w") as f:
        json.dump(out, f)


if __name__ == "__main__":
    main()
