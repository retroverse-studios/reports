"""Stake & Claim's page: the lands and rules as the page needs them, and games played by programs to look at.

    python3 tools/realms.py lands      writes site/stake-and-claim/edition-N.js
    python3 tools/realms.py            writes site/stake-and-claim/samples.html, with a QR code for each

The second player is the cartridge's own computer rival, from the
stake-and-claim repo, sum for sum. The first is one of that repo's test
players, made to overlook things now and then as a person does. The games
are looked for, so that the page has a home taken, a lead that changed hands
and so on. Nothing here is from a real game. build/realms.json has the same
games and some hundreds more, for tests/realms.mjs.

A link says which edition of the lands and rules it was made with, so an
edition that has been written is never changed: the program stops if it would be.
"""
import html
import json
import multiprocessing
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, "..", "site", "stake-and-claim")
for path in (("lot-and-block", "qr-test", "tools"), ("stake-and-claim", "game-colour", "tools")):
    sys.path.insert(0, os.path.join(HERE, "..", "..", *path))
import report                       # noqa: E402
import qr as q                      # noqa: E402    Lot & Block's fine code
from report import M                # noqa: E402    the model
import rival                        # noqa: E402    the cartridge's computer player
import rivals                       # noqa: E402    the model's

SHORT = "https://reports.retroverse.studio/"
LEVELS = ("two players", "easy rival", "normal rival", "hard rival")
NAMES = [n.title() for n in report.S.LAND_NAMES]


def lands():
    data = report.edition_data()
    if report.fingerprint(data) != report.EDITIONS[report.EDITION]:
        sys.exit("the lands or the rules have changed since their edition: see stake-and-claim/game-colour/tools/report.py")
    path = os.path.join(SITE, f"edition-{report.EDITION}.js")
    text = f"// Edition {report.EDITION} of the lands and rules of Stake & Claim. Written by tools/realms.py. Games played on it need it, so it never changes.\nexport default " + json.dumps(data, separators=(",", ":")) + ";\n"
    if os.path.exists(path) and open(path).read() != text:
        sys.exit(f"{path} is another set of lands. An edition never changes: give the new ones a number of their own")
    with open(path, "w") as f:
        f.write(text)
    print(f"edition {report.EDITION}: {len(text)} bytes")


def person(g, style, slips, rnd):
    """A test player who overlooks some of what could be done: each move open is missed with a chance of `slips`."""
    p, seen = g.player, g.moves
    kept = [m for m in seen(p)[:-1] if rnd.random() >= slips]
    if style == "careless":
        return rnd.choice(kept) if kept and rnd.random() > .2 else (M.PASS, 0, 0)
    best, most = (M.PASS, 0, 0), 0.0
    for m in kept:
        s = rivals.score(g, p, m, rivals.STYLES[style]) + rnd.uniform(0, rivals.STYLES[style]["noise"])
        if s > most:
            best, most = m, s
    return best


def begin(n, level=None):
    """Game number n, before its first move: the game, its players and their dice, and what it is."""
    rnd = random.Random(n)
    level = rnd.randrange(4) if level is None else level
    land, clear = rnd.randrange(len(NAMES)), rnd.random() < .2
    g, dice = report.start(level, land, clear), rival.Dice(n & 255 or 1, (n * 37 + 11) & 255)
    who = {p: (rnd.choice(("plain", "shrewd", "sharp", "sharp", "rusher", "turtle", "careless")), rnd.choice((0, .1, .3, .6))) for p in (1, 2)}
    return g, who, rnd, dice, level, land, clear


def move(g, who, rnd, dice, level):
    """The move the player whose turn it is makes."""
    p = g.player
    return rival.choose(g, level, dice) if p == 2 and level else person(g, *who[p], rnd)


def play(n, level=None, trace=False):
    """Game number n: (link, its facts). play(n, level) is the same game again."""
    g, who, rnd, dice, level, land, clear = begin(n, level)
    squares, states, missed, idled = [], [], [0, 0], [0, 0]
    while g.winner is None:
        p, (hx, hy) = g.player, g.homes[3 - g.player]
        m = move(g, who, rnd, dice, level)
        missed[p - 1] += m[0] not in (M.EXPLORE, M.ATTACK) and (M.ATTACK, hx, hy) in g.moves_at(p, hx, hy)
        idled[p - 1] += m[0] == M.PASS and any(k[0] not in (M.EXPLORE, M.PASS) for k in g.moves(p))
        g.play(m)
        if m[0] != M.EXPLORE:
            squares.append([g.count(1), g.count(2)])
        if trace:
            states.append(["".join(str(v) for row in g.owner for v in row), "".join(str(v) for row in g.building for v in row),
                           "".join(str(int(v)) for p in (1, 2) for row in g.seen[p] for v in row), g.food[1], g.food[2], g.gold[1], g.gold[2]])
    f = dict(number=n, land=land, level=level, clear=clear, turn=g.turn, winner=(2, 0, 1)[g.winner], how=g.how, squares=squares, missed=missed, idled=idled,
             cards=[M.report(g, p) for p in (1, 2)])
    if trace:
        f["states"] = states
    return report.pack(level, land, clear, g.log), f


def leads(f):
    signs = [a > b for a, b in f["squares"] if a != b]
    return sum(x != y for x, y in zip(signs, signs[1:]))


end = lambda f: f["squares"][-1]                                                                # noqa: E731
at = lambda f, turn: f["squares"][min(2 * turn, len(f["squares"])) - 1]                          # noqa: E731
taken = lambda f: f["how"] == "home taken"                                                       # noqa: E731
SAMPLES = [                                 # name, the rival's level, what we look for
    ("The home left open", 2, lambda f: taken(f) and f["winner"] == 1 and 18 <= f["turn"] <= 26 and end(f)[0] >= 10),
    ("Behind, and then the home", 3, lambda f: taken(f) and f["winner"] == 0 and f["turn"] > 24 and end(f)[1] >= end(f)[0] + 4),
    ("One square in it", 2, lambda f: f["how"] == "squares counted" and end(f)[0] - end(f)[1] == 1 and leads(f) >= 4),
    ("Level, and a fuller store", 1, lambda f: f["how"] == "stores counted" and f["winner"] == 0),
    ("The chance not taken", 3, lambda f: f["missed"][0] >= 1 and f["winner"] == 1 and f["turn"] > 20),
    ("Idle hands", 1, lambda f: f["idled"][0] >= 7 and f["winner"] == 1 and f["how"] == "squares counted" and end(f)[0] >= 8),
    ("Two players, to and fro", 0, lambda f: leads(f) >= 6 and f["cards"][0]["lost"] >= 5 and f["cards"][1]["lost"] >= 5),
    ("Behind at half time", 2, lambda f: f["turn"] == 40 and f["winner"] == 0 and at(f, 20)[1] - at(f, 20)[0] >= 5 and f["how"] == "squares counted")]


def sample(n):
    _, level, want = SAMPLES[n]
    for k in range(6000):
        link, f = play(100000 * (n + 1) + k, level)
        if want(f):
            return play(100000 * (n + 1) + k, level, True)
    raise LookupError(f"no such game: {SAMPLES[n][0]}")


def another(n):
    return play(n, trace=True)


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
    rows = []
    for name, (link, f) in told:
        won = "A draw" if f["winner"] == 2 else ("Red won", "Blue won")[f["winner"]] if not f["level"] else ("You won", "The rival won")[f["winner"]]
        a, b = max(end(f)), min(end(f))
        how = f"by taking the home on turn {f['turn']}" if taken(f) else f"{a} squares to {b}" if a != b else f"with {a} squares each and more in store"
        what = f"{NAMES[f['land']]}, {LEVELS[f['level']]}{', no fog' if f['clear'] else ''}. {won}, {how}"
        print(f"{name:<28}{len(link):>4} letters  {what}  (game {f['number']})")
        rows.append(f'<li><a href="./#{link}">{html.escape(name)}</a><span>{what}</span>{code(link)}</li>')
    page = f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Simulated games</title><link rel="icon" href="../icon.svg" type="image/svg+xml"><link rel="stylesheet" href="../fonts/fonts.css"><link rel="stylesheet" href="../shell.css"><link rel="stylesheet" href="game.css">
<body class="page-stake-and-claim"><header class="top"><div class="wrap"><a class="brand" href="./">Stake &amp; Claim: your games</a></div></header>
<main class="wrap"><h1>Simulated games</h1><p>Programs played both realms, by the game's own rules. Nobody's real game is here. In a one-player game, "you" is the program with the red realm. Open one, or point a phone's camera at its code.</p><p>What won each of them, and what to try yourself: <a href="https://stake-and-claim.retroverse.studio/eight-realms.html">Eight Realms</a>, a book.</p>
<ul class="samples">{''.join(rows)}</ul></main><footer class="wrap small"><p>Made with the help of generative AI models, under the direction of Michael Borck. <a href="../ai-use.html">How AI was used</a>.</p></footer></body></html>"""
    with open(os.path.join(SITE, "samples.html"), "w") as f:
        f.write(page)
    os.makedirs(os.path.join(HERE, "..", "build"), exist_ok=True)
    with open(os.path.join(HERE, "..", "build", "realms.json"), "w") as f:
        json.dump(dict(samples=[h for _, h in told], more=more), f)
    print(f"{len(more)} more for the test. The longest link is {max(len(k) for k, _ in more)} letters of {report.MOST + 1}")


if __name__ == "__main__":
    lands() if sys.argv[1:] == ["lands"] else main()
