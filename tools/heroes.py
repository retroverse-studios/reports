"""Phosphor Deep's page: the game's rules as the page needs them, and heroes played by a program to look at.

    python3 tools/heroes.py rules       writes site/phosphor-deep/edition-N.js
    python3 tools/heroes.py             writes site/phosphor-deep/samples.html, with a QR code for each

The player is phosphor-deep/tools/campaign.py. The heroes are looked for, so
that the page has a win, deaths of several kinds, and one still on the road.
Nothing here is from a real game. build/heroes.json has the same heroes and
some hundreds more, for tests/heroes.mjs.

A link says which edition of the rules it was made with, so an edition that
has been written is never changed: the program stops if it would be.
"""
import html
import json
import multiprocessing
import os
import random
import sys
from types import SimpleNamespace

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.join(HERE, "..", "..", "phosphor-deep")
SITE = os.path.join(HERE, "..", "site", "phosphor-deep")
sys.path.insert(0, os.path.join(HERE, "..", "..", "lot-and-block", "qr-test", "tools"))
import qr as q      # noqa: E402    Lot & Block's fine code
sys.path.insert(0, os.path.join(GAME, "tools"))
import campaign as C    # noqa: E402
import mkdata as M      # noqa: E402
import password         # noqa: E402
import report           # noqa: E402

BARROW, WELL, MINE, WARREN, CRYPT, KEEP, DEEP = range(7)
SHORT = "https://reports.retroverse.studio/"


def rules():
    data = report.edition_data()
    build, want = report.EDITIONS[report.EDITION]
    if report.fingerprint(data) != want:
        sys.exit("the rules have changed since their edition: see phosphor-deep/tools/report.py")
    path = os.path.join(SITE, f"edition-{report.EDITION}.js")
    text = f"// Edition {report.EDITION} of the rules of Phosphor Deep, {build}. Written by tools/heroes.py. Heroes who played by it need it, so it never changes.\nexport default " + json.dumps(data, separators=(",", ":")) + ";\n"
    if os.path.exists(path) and open(path).read() != text:
        sys.exit(f"{path} is another set of rules. An edition never changes: give the new ones a number of their own")
    with open(path, "w") as f:
        f.write(text)
    print(f"edition {report.EDITION}: {len(text)} bytes")


def find(want, order, seed, hero=None, **style):
    """The first adventure that is what we are looking for: (link, the truth of it)."""
    for n in range(400):
        for state, g, floors, code, t in C.play(order, C.Style(random.Random(seed * 10000 + n), **style), hero):
            if want(t):
                return code, t
    raise LookupError(f"no such hero: search {seed}")


kind = lambda t: t["killer"] is not None and M.NAMES[t["killer"]]                               # noqa: E731
dead = lambda t, d: t["state"] == report.DEAD and t["dungeon"] == d                             # noqa: E731
ROAD = range(7)
SAMPLES = [                                 # name, what we look for, the dungeons gone into, and how it is played
    ("Home with the Phosphor", lambda t: t["state"] == report.WON and len(t["done"]) == 6, ROAD, None, dict(rest=.95)),
    ("The shard, and not the daylight", lambda t: dead(t, MINE) and t["got"] and t["depth"] < 5, [BARROW, WELL, MINE], None, dict(rest=.9, home=.1)),
    ("Three shards, and still walking", lambda t: t["state"] == report.MAP and len(t["done"]) == 3, [BARROW, WELL, MINE], None, dict(rest=.9)),
    ("The dragon woke", lambda t: dead(t, DEEP) and kind(t) == "DRAGON", [BARROW, WELL, MINE, WARREN, DEEP], None, dict(rest=.9)),
    ("A first try", lambda t: dead(t, BARROW) and 1 < t["depth"] < 4 and not t["got"], ROAD, None, dict(rest=.3, curious=1)),
    ("Back with a password", lambda t: dead(t, CRYPT) and "!" in t["left"] and t["depth"] > 2, [CRYPT], (0b001111, 26, 7, 5, 690), dict(rest=.7)),
    ("The Phosphor in hand", lambda t: dead(t, DEEP) and t["got"], ROAD, None, dict(rest=.95, home=.05)),
    ("The hard way", lambda t: dead(t, WARREN) and t["depth"] > 2, [MINE, WARREN], (0b000011, 18, 5, 3, 310), dict(rest=.95, hard=True, slow=True))]


def sample(n):
    _, want, order, hero, style = SAMPLES[n]
    return find(want, order, n + 1, hero, **style)


def adventure(n):
    """One of the many for the test: every link it made on its way."""
    hero = (0b11, 18, 5, 3, 310) if n % 6 == 5 else None
    order = [MINE, WARREN, CRYPT, KEEP, DEEP] if hero else ROAD
    st = C.Style(random.Random(n), rest=(.4, .7, .95, .95)[n % 4], curious=n % 3 / 2, hard=n % 5 == 0, slow=n % 7 == 0, home=(None, .1, .4)[n % 3])
    return [(link, t) for _, _, _, link, t in C.play(order, st, hero)]


def begun():
    """Heroes back with a password, their report opened before they have gone in anywhere."""
    out = []
    for hero in ((0b000001, 15, 5, 3, 110), (0b000101, 26, 7, 5, 690), (0b111111, 40, 9, 8, 600)):
        log, g = report.Log(hero), SimpleNamespace(lev=SimpleNamespace(dungeon=0, depth=1), hard=False, slow=False, got=False, side=0, px=0, py=0, lit=set(), seen=set(), turns=0, tiles=[])
        g.world, g.hpmax, g.atk, g.dfn, g.gold = hero
        log.enter(0)
        out.append((report.pack(report.MAP, g, log, [], 0), dict(state=0, dungeon=0, depth=1, world=hero[0], hpmax=hero[1], atk=hero[2], dfn=hero[3], gold=hero[4], hard=False, slow=False,
            began=True, got=False, guard=False, kills=[0] * 10, potions=0, turns=0, low=log.low, word=password.make(*hero), done=[], floors=[], lit=[], seen=[])))
    return out


def code(link):
    """The link's QR code as an SVG."""
    q.SITE = SHORT.upper()
    g = q.code((7, "L"), q.alnum(q.SITE) + q.octets("#" + link))
    n = len(g)
    path = "".join(f"M{x + 4} {y + 4}h1v1h-1z" for y in range(n) for x in range(n) if g[y][x])
    return f'<svg class="qr" viewBox="0 0 {n + 8} {n + 8}" role="img" aria-label="QR code of this hero"><path fill="#fff" d="M0 0h{n + 8}v{n + 8}H0z"/><path d="{path}"/></svg>'


def main():
    with multiprocessing.get_context("fork").Pool(max(2, min(6, (os.cpu_count() or 2) - 2))) as pool:
        looked, many = pool.map_async(sample, range(len(SAMPLES)), 1), pool.map_async(adventure, range(120), 4)
        told, more = [(s[0], h) for s, h in zip(SAMPLES, looked.get())], [h for one in many.get() for h in one] + begun()
    rows = []
    for name, (link, t) in told:
        d = M.DUNGEONS[t["dungeon"]][0].title()
        what = {report.MAP: f"On the road with {len(t['done'])} shards", report.WON: "Out of the Deep with the Phosphor"}.get(
            t["state"], f"Killed by the {M.NAMES[t['killer']].lower()}" if t["killer"] is not None else "") + (f" on floor {t['depth']} of {d.replace('The ', 'the ')}" if t["state"] == report.DEAD else "")
        print(f"{name:<38}{len(link):>4} letters  {what}")
        rows.append(f'<li><a href="./#{link}">{html.escape(name)}</a><span>{what}</span>{code(link)}</li>')
    page = f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Simulated heroes</title><link rel="icon" href="../icon.svg" type="image/svg+xml"><link rel="stylesheet" href="../fonts/fonts.css"><link rel="stylesheet" href="../shell.css"><link rel="stylesheet" href="game.css">
<body class="page-phosphor-deep"><header class="top"><div class="wrap"><a class="brand" href="./">Phosphor Deep: your heroes</a></div></header>
<main class="wrap"><h1>Simulated heroes</h1><p>A program played these heroes of Phosphor Deep by the game's own rules. Nobody's real game is here. Open one, or point a phone's camera at its code.</p><p><a href="https://phosphor-deep.retroverse.studio/heroes.html">Eight Heroes</a> is a book about them: where each one was won or lost, and what would have saved them.</p>
<ul class="samples">{''.join(rows)}</ul></main><footer class="wrap small"><p>Made with the help of generative AI models, under the direction of Michael Borck. <a href="../ai-use.html">How AI was used</a>.</p></footer></body></html>"""
    with open(os.path.join(SITE, "samples.html"), "w") as f:
        f.write(page)
    os.makedirs(os.path.join(HERE, "..", "build"), exist_ok=True)
    with open(os.path.join(HERE, "..", "build", "heroes.json"), "w") as f:
        json.dump(dict(samples=[h for _, h in told], more=more), f)
    print(f"{len(more)} more for the test")


if __name__ == "__main__":
    rules() if sys.argv[1:] == ["rules"] else main()
