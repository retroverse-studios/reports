"""Island's page: the rules as the page needs them, and games played by programs to look at.

    python3 tools/isles.py rules    writes site/island/edition-N.js and site/island/buildings.js
    python3 tools/isles.py          writes site/island/samples.html, with a QR code for each

Island is the fifth game of Keepers. Its rules are the keepers repo's own
(games/05-island/sims), and so are the players: the plans that were made to
look for a trick that beats the game. They walk to every square and open its
page, as a person must. The games are looked for, so that the page has a
governor recalled, one sent home and so on. Nothing here is from a real game.
build/isles.json has the same games and some more, for tests/isles.mjs.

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
SITE = os.path.join(HERE, "..", "site", "island")
GAME = os.path.join(HERE, "..", "..", "keepers", "games", "05-island")
for path in (os.path.join(HERE, "..", "..", "lot-and-block", "qr-test", "tools"), os.path.join(GAME, "sims"), os.path.join(GAME, "tools")):
    sys.path.insert(0, path)
import report                       # noqa: E402
import plans                        # noqa: E402    the players
from report import F                # noqa: E402    the model
from bots import PLAN, dist         # noqa: E402

SHORT = "https://reports.retroverse.studio/"
LEVELS = [n.lower() for n in F.LEVEL_NAMES]
SEASONS = ["spring", "summer", "autumn", "winter"]
FARM, BOAT, HOUSES, WORKSHOP, WALL, CLINIC = range(6)
BASE = dict(script=True, tax=("food", 80, 50, 1), dawdle=.03)       # a good governor: every kind of building, and tax by the mood and the stores


class Keeper(plans.Plan):
    """One of the plans, and some habits more. layout: the squares and what goes on them, in order. larder: he
    builds food while the stores hold less than this and a week or three more. most: he has no more buildings than
    this. since: for some kinds, the season he builds them from. posts: "near" or "far", the only squares that get
    a hand. team: he never has more hands than this. hire_from: the season he hires from. winter: he lets the
    farms' hands go for each winter. idle: he builds nothing in the first so many seasons. churn: he pulls a building down every season, and
    builds another: nobody would, but the link must hold it."""

    def __init__(self, layout=None, larder=30, most=F.SQUARES, since=(), posts=None, team=99, hire_from=0, winter=False, idle=0, churn=False, **k):
        super().__init__(**k)
        self.plan, self.larder, self.most, self.since, self.posts, self.idle, self.churn, self.pulled = layout or self.plan, larder, most, dict(since), posts, idle, churn, -1
        self.whole, self.team, self.hire_from, self.winter = self.plan, team, hire_from, winter

    def wants(self, g):
        if g.season < self.idle:
            return None
        if self.since:
            self.plan = [(sq, k) for sq, k in self.whole if g.season >= self.since.get(k, 0)]
        return super().wants(g)

    def wants_hand(self, g, sq):
        far = dist(sq, plans.CENTRE) > 2
        if g.hands() >= self.team or g.season < self.hire_from or self.winter and (g.season % 4 == 3 or g.season % 4 == 2 and g.week >= 11) and g.kind[sq] == FARM:
            return False
        return (self.posts is None or far == (self.posts == "far")) and super().wants_hand(g, sq)

    def lets_go(self, g, sq):
        return super().lets_go(g, sq) or self.winter and g.season % 4 == 2 and g.week >= 11 and g.kind[sq] == FARM and g.hand[sq]

    def sells(self, g, sq):
        if self.churn:
            there = [s for s in range(F.SQUARES) if g.kind[s] != F.NO_KIND]
            return g.season != self.pulled and len(there) > 5 and there[g.season * 7 % len(there)] == sq
        return super().sells(g, sq)

    def visit(self, g):
        if self.churn and self.sells(g, g.sq):
            self.pulled = g.season
            p = plans.Pages(g, g.sq)
            p.pull_down()
            return p.leave()
        return super().visit(g)


def run(seed, level, who):
    """One game with the buttons as the cartridge has them: the loop of plans.game, with the notes."""
    g, bot, held, first = report.Recorded(seed, level), Keeper(seed=seed, **who), True, True
    while not g.over:
        if g.busy:
            held = False
            g.step()
            continue
        keys = "" if held or bot.rest or g.season >= bot.stops or g.work_here() is not None else bot.visit(g)
        if g.over:
            break
        stick, fire = (F.NONE, False) if keys or first else bot.act(g)
        held, first = bool(keys) or fire or first, False
        g.step(stick, fire)
    return g


def play(seed, level, who):
    f = report.facts(run(seed, level, who))
    return report.pack(f), f


def rules():
    data = report.edition_data()
    if report.fingerprint(data) != report.EDITIONS[report.EDITION]:
        sys.exit("the rules have changed since their edition: see keepers/games/05-island/tools/report.py")
    path = os.path.join(SITE, f"edition-{report.EDITION}.js")
    text = f"// Edition {report.EDITION} of the rules of Island. Written by tools/isles.py. Games played on it need it, so it never changes.\nexport default " + json.dumps(data, separators=(",", ":")) + ";\n"
    if os.path.exists(path) and open(path).read() != text:
        sys.exit(f"{path} is another set of rules. An edition never changes: give the new ones a number of their own")
    with open(path, "w") as f:
        f.write(text)
    spec = importlib.util.spec_from_file_location("island_tables", os.path.join(GAME, "tools", "make_tables.py"))
    tables = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tables)
    names = {"SEA WALL": "WALL"}
    art = [tables.ART[names.get(k[0], k[0])].strip().split("\n") for k in F.KINDS_TABLE] + [tables.ART["RUBBLE"].strip().split("\n")]
    with open(os.path.join(SITE, "buildings.js"), "w") as f:
        f.write("// The six buildings and a heap of rubble, as the cartridge draws them. Written by tools/isles.py.\nexport default " + json.dumps(art, separators=(",", ":")) + ";\n")
    print(f"edition {report.EDITION}: {len(text)} bytes, and {len(art)} drawings")


WELL = dict(BASE, posts="far", larder=80)                          # what the study found to be better still: see JOURNAL.md
SAMPLES = [                                     # name, level, how it is played, what we look for
    ("Every kind of building, and the tax by the mood", 1, WELL, lambda f: f["rank"] == 4 and f["worth"] > 54000 and len(f["badges"]) == 4 and len(f["buildings"]) >= 28 and f["stopped"] > 3),
    ("The high tax, season after season", 2, dict(WELL, tax=3), lambda f: f["over"] == 3 and not f["hungry"]),
    ("Everything the Company would lend", 2, dict(WELL, debt=99999, keep=0), lambda f: f["over"] == 0 and 10 <= f["seasons"] <= 18),
    ("The fair tax for ten years", 1, dict(WELL, tax=2), lambda f: f["over"] == 1 and f["rank"] == 3 and not f["hungry"]),
    ("Three blocks of houses, and no more", 0, dict(WELL, layout=[(sq, k) for i, (sq, k) in enumerate(PLAN) if k != HOUSES or sum(q == HOUSES for _, q in PLAN[:i]) < 2]), lambda f: f["over"] == 1 and f["rank"] == 2),
    ("Nothing was ever mended", 0, dict(WELL, mend="none"), lambda f: f["over"] == 1 and f["rank"] in (1, 2) and f["wrecks"] > 10),
    ("Resigned before the lean years", 1, dict(WELL, resign=23), lambda f: f["over"] == 2 and f["rank"] == 3),
    ("Farms, and not one boat", 2, dict(WELL, without=(BOAT,)), lambda f: f["over"] == 1 and len(f["hungry"]) > 20 and f["rank"] == 2)]


def sample(n):
    _, level, who, want = SAMPLES[n]
    for k in range(1, 100):
        link, f = play(1000 * (n + 1) + k, level, who)
        if want(f):
            return link, f, 1000 * (n + 1) + k
    raise LookupError(f"no such game: {SAMPLES[n][0]}")


def another(n):
    r = random.Random(n)
    if n % 3 == 0:                              # the good governor, with a habit or two changed
        who = dict(BASE, debt=r.choice((3000, 6000, 9000)), hire=r.random() < .8, most=r.choice((8, 16, 30, 30)), larder=r.choice((0, 30, 100)), mend=r.choice(("all", "all", "no houses")),
                   without=r.choice(((), (), (WALL,), (CLINIC, WALL), (FARM,))), tax=r.choice((BASE["tax"], "mood", 2, 3, ("turns", (3, 0)))), letgo=r.choice((None, None, 10)))
    else:
        who = dict(plans.made_up(n))
    who["dawdle"] = r.choice((0, .03, .1, .3))
    if r.random() < .15:
        who["resign"] = r.randrange(1, 40)
    if r.random() < .12:
        who["sell_in"] = r.randrange(8, 40)
    if n % 12 == 5:
        who = dict(BASE, churn=True, layout=PLAN if n % 24 == 5 else [(sq, k) for sq, k in PLAN if k != CLINIC], tax=r.choice((BASE["tax"], ("turns", (3, 2, 1)))))
    if n % 48 == 10:
        return play(n, 0, dict(BASE, farms=0, script=False, debt=9000, dawdle=0))
    return play(n, r.randrange(3), who)



def code(link):
    """The link's QR code as an SVG: the address, then # as an octet, then capitals and digits."""
    import qr as q                              # Lot & Block's fine code
    q.SITE = SHORT.upper()
    g = q.code((7, "L"), q.alnum(q.SITE) + q.octets("#") + q.alnum(link))
    n = len(g)
    path = "".join(f"M{x + 4} {y + 4}h1v1h-1z" for y in range(n) for x in range(n) if g[y][x])
    return f'<svg class="qr" viewBox="0 0 {n + 8} {n + 8}" role="img" aria-label="QR code of this game"><path fill="#fff" d="M0 0h{n + 8}v{n + 8}H0z"/><path d="{path}"/></svg>'


def when(season):
    return f"{SEASONS[season % 4]} {F.FIRST_YEAR + season // 4}"


def main():
    with multiprocessing.get_context("fork").Pool(2) as pool:
        looked, many = pool.map_async(sample, range(len(SAMPLES)), 1), pool.map_async(another, range(1, 97), 4)
        told, more = [(s[0], h) for s, h in zip(SAMPLES, looked.get())], many.get()
    rows = []
    for name, (link, f, seed) in told:
        last = when(f["seasons"] - 1)
        ended = (f"Recalled in {last}", "Served to the end of 1729", f"Resigned in {last}", f"Sent home in {last}")[f["over"]]
        what = f"{LEVELS[f['level']].title()} level. {ended}, worth {'-' * (f['worth'] < 0)}${abs(f['worth']):,}"
        print(f"{name:<48}{len(link):>4} letters  {what}  (rank {f['rank']}, {f['badges']}, people {f['people']}, buildings {len(f['buildings'])}, hungry {len(f['hungry'])}, storms {f['storms']}, stopped {f['stopped']}, broke {f['wrecks']}, spoiled {f['spoiled']}, left {report.unpack(link)['left']}, seed {seed})")
        rows.append(f'<li><a href="./#{link}">{html.escape(name)}</a><span>{what}</span>{code(link)}</li>')
    page = f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Simulated islands</title><link rel="icon" href="../icon.svg" type="image/svg+xml"><link rel="stylesheet" href="../fonts/fonts.css"><link rel="stylesheet" href="../shell.css"><link rel="stylesheet" href="game.css">
<body class="page-island"><header class="top"><div class="wrap"><a class="brand" href="./">Island: your islands</a></div></header>
<main class="wrap"><h1>Simulated islands</h1><p>A program governed these islands, by the game's own rules. Nobody's real game is here. Open one, or point a phone's camera at its code.</p>
<ul class="samples">{''.join(rows)}</ul></main><footer class="wrap small"><p>Made with the help of generative AI models, under the direction of Michael Borck. <a href="../ai-use.html">How AI was used</a>.</p></footer></body></html>"""
    with open(os.path.join(SITE, "samples.html"), "w") as f:
        f.write(page)
    os.makedirs(os.path.join(HERE, "..", "build"), exist_ok=True)
    with open(os.path.join(HERE, "..", "build", "isles.json"), "w") as f:
        json.dump(dict(samples=[h for _, h in told], more=more), f)
    left = [report.unpack(h[0])["left"] for h in more]
    size = sorted(len(h[0]) for h in more if len(h[1]["buildings"]) >= 20 and h[1]["seasons"] == 40)
    print(f"{len(more)} more for the test. The longest link is {max(len(h[0]) for h in more + [h for _, h in told])} letters of {report.MOST + 1}; a full island over ten years is about {size[len(size) // 2]}. Left out: {({v: left.count(v) for v in sorted(set(left))})}")


if __name__ == "__main__":
    rules() if sys.argv[1:] == ["rules"] else main()
