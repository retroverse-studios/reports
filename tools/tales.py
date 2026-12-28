"""Tales of Many Worlds played by a program, as reports to look at.

    python3 tools/tales.py          writes site/many-worlds/samples.html, with a QR code for each

The players are those of many-worlds/tools/sim.py. The runs are looked for, so
that the page has good endings and bad ones, short tales and long. Nothing
here is from a real game. build/tales.json has the same runs and
3,600 more, for tests/tales.mjs.
"""
import html
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.join(HERE, "..", "..", "many-worlds")
sys.path[:0] = [os.path.join(HERE, "..", "..", "lot-and-block", "qr-test", "tools"), os.path.join(GAME, "tools")]
import qr as q  # noqa: E402    Lot & Block's, and so before the others: Many Worlds has one too, for its cartridge
import deck     # noqa: E402
import report   # noqa: E402
import sim      # noqa: E402

SITE = "https://reports.retroverse.studio/"
SMALL = (3, "M")                            # 29 squares across, the size this link needs
q.SIZES[SMALL] = (29, (6, 22), (44,), 26)
CROWN, NEON, CAT, DOOM, PIZZA, LANDFILL = range(6)


def play(decks, world, tale, stakes, choose, rnd):
    """One run, as the page should tell it."""
    r = deck.Run(decks[world], tale, stakes)
    cards, sides, stats = [], [], []
    while r.ending is None:
        side = choose(r, rnd)
        cards.append(r.card)
        sides.append(side)
        r.answer(side)
        stats.append(list(r.stats))
    return dict(world=world, tale=tale, stakes=stakes, cards=cards, sides=sides, stats=stats, ending=r.ending,
                link=report.pack(world, tale, stakes, sides))


def find(decks, world, stakes, choose, want, seed, tale=None):
    """The first run that is what we are looking for."""
    rnd = random.Random(seed)
    for _ in range(20000):
        run = play(decks, world, rnd.randrange(256) if tale is None else tale, stakes, choose, rnd)
        if want(run):
            return run
    raise SystemExit(f"no such run in world {world}")


def samples(decks):
    ids = [[c["id"] for c in d["cards"]] for d in decks]
    reader = [sim.reader(sim.load_reads(f, d)) for f, d in zip(deck.deck_files(), decks)]
    met = lambda r, name: ids[r["world"]].index(name) in r["cards"]
    long = lambda r: len(r["cards"]) >= 10
    first = find(decks, CROWN, 1, reader[CROWN], lambda r: r["ending"] == 10 and met(r, "dragon-raise"), 1)
    return [("A reign with a dragon", first),
            ("The same tale, answered another way", find(decks, CROWN, 1, sim.coin, lambda r: r["ending"] < 8 and len(r["cards"]) > 5 and r["cards"][1] != first["cards"][1], 2, first["tale"])),
            ("A short night in Neon Alley", find(decks, NEON, 1, sim.coin, lambda r: r["ending"] < 8 and len(r["cards"]) == 4, 3)),
            ("The cat gets its way", find(decks, CAT, 1, reader[CAT], lambda r: r["ending"] >= 8 and long(r), 4)),
            ("Undone by the last cards", find(decks, DOOM, 2, reader[DOOM], lambda r: r["ending"] < 8 and long(r), 5)),
            ("Twelve cards to Neptune", find(decks, PIZZA, 1, sim.careful, lambda r: r["ending"] >= 8 and len(r["cards"]) == 12, 6)),
            ("Too much of a good thing", find(decks, LANDFILL, 1, sim.coin, lambda r: r["ending"] in (1, 3, 5, 7) and 5 < len(r["cards"]) < 10, 7)),
            ("Out of the landfill, the hard way", find(decks, LANDFILL, 2, reader[LANDFILL], lambda r: r["ending"] >= 8, 8))]


def code(link):
    """The link's QR code as an SVG."""
    q.SITE = SITE.upper()
    g = q.code(SMALL, q.alnum(q.SITE) + q.octets("#" + link))
    n = len(g)
    path = "".join(f"M{x + 4} {y + 4}h1v1h-1z" for y in range(n) for x in range(n) if g[y][x])
    return f'<svg class="qr" viewBox="0 0 {n + 8} {n + 8}" role="img" aria-label="QR code of this tale"><path fill="#fff" d="M0 0h{n + 8}v{n + 8}H0z"/><path d="{path}"/></svg>'


def main():
    decks = deck.load_all()[1]
    rows, told = [], samples(decks)
    for name, r in told:
        d, e = decks[r["world"]], r["ending"]
        end = "came through" if e >= 8 else f"{'too much' if e % 2 else 'no'} {d['stats'][e // 2].title()}{'' if e % 2 else ' left'}"
        what = f"{d['title'].title()}, tale {r['tale']}, {len(r['cards'])} cards, difficulty {'BA'[r['stakes'] - 1]}: {end}"
        print(f"{name:<38}{r['link']}  {what}")
        rows.append(f'<li><a href="./#{r["link"]}">{html.escape(name)}</a><span>{what}</span>{code(r["link"])}</li>')
    page = f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Simulated tales</title><link rel="icon" href="../icon.svg" type="image/svg+xml"><link rel="stylesheet" href="../fonts/fonts.css"><link rel="stylesheet" href="../shell.css"><link rel="stylesheet" href="game.css">
<body class="page-many-worlds"><header class="top"><div class="wrap"><a class="brand" href="./">Many Worlds: your tales</a></div></header>
<main class="wrap"><h1>Simulated tales</h1><p>A program played these runs of Many Worlds by the game's own rules. Nobody's real game is here. Open one to read its tale, or point a phone's camera at its code. The first two are the same tale with different answers.</p>
<ul class="samples">{''.join(rows)}</ul></main><footer class="wrap small"><p>Made with the help of generative AI models, under the direction of Michael Borck. <a href="../ai-use.html">How AI was used</a>.</p></footer></body></html>"""
    with open(os.path.join(HERE, "..", "site", "many-worlds", "samples.html"), "w") as f:
        f.write(page)
    rnd = random.Random(2600)               # and every world with a coin and with care, at both difficulties, for the test
    more = [play(decks, w, rnd.randrange(256), stakes, choose, rnd) for w in range(len(decks)) for stakes in (1, 2) for choose in (sim.coin, sim.careful) for _ in range(150)]
    os.makedirs(os.path.join(HERE, "..", "build"), exist_ok=True)
    with open(os.path.join(HERE, "..", "build", "tales.json"), "w") as f:
        json.dump(dict(samples=[r for _, r in told], more=more, decks=[[c["lines"][0] for c in d["cards"]] for d in decks]), f)


if __name__ == "__main__":
    main()
