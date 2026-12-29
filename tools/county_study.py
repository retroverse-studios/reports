"""What the simulated games of County Seat can teach: the numbers for the book Eight Counties.

    python3 tools/county_study.py chances [N]   each of the eight, played on N times (100) from every tenth month.
                                                Writes build/county-chances.json
    python3 tools/county_study.py changes [N]   one thing changed in each of the eight, N times (200).
                                                Writes build/county-changes.json
    python3 tools/county_study.py habits [N]    one habit at a time, on N lands (100). Writes build/county-habits.json

**The chances.** Each game in tools/counties.py is played again exactly as
before and stopped every ten months. From there the same two players finish
it many times, with fresh dice for the building and growing and for the
small chances in their own choices. How often the yellow town wins is its
chance at that month.

**The changes.** From one month of a game, one thing is made different and the
game is finished many times, beside the same number with nothing changed.

**The habits.** Two players with the same plan and the same quick hand meet
on a land, twice, a side each. One of them has one habit changed. If the
habit is worth nothing it wins 50 games in 100. The three plans are the
county-seat repo's: spread (houses first), hold (works where the towns
meet) and bank (shops first).
"""
import json
import multiprocessing
import os
import pickle
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import counties as C                    # noqa: E402
from counties import G, gen, report     # noqa: E402
from rivals import PLANS, Plan          # noqa: E402

BUILD = os.path.join(HERE, "..", "build")
HALL, HOUSE, SHOP, WORKS = G.HALL, G.HOUSE, G.SHOP, G.WORKS


def pool():
    os.nice(10)                             # gives way to whatever else the computer is doing
    return multiprocessing.get_context("fork").Pool(int(os.environ.get("WORKERS", max(2, min(6, (os.cpu_count() or 2) - 2)))))


# ---------------------------------------------------------------- the eight, from every tenth month
def moments(job):
    """Every tenth month of a simulated game, as [(month, the game and both players, frozen)], and its facts."""
    number, two, code = job
    kept, was = [], report.play

    def watched(g, west, east):
        class Watch:
            def choose(self, game, side):
                if game.tick % game.rules["ticks_a_month"] == 0 and game.month % 10 == 0:
                    kept.append((game.month, pickle.dumps((game, west, east))))
                return west.choose(game, side)
        return was(g, Watch(), east)
    report.play = watched
    try:
        link, f = C.play(number, two)
    finally:
        report.play = was
    assert link == code, "the game did not go the same way twice"
    return kept, f


def shake(g, players, seed):
    rnd = random.Random(seed)
    g.dice.state = rnd.randrange(1, 65536)
    for p in players:
        p.rnd = random.Random(rnd.random())
        if hasattr(p, "dice"):
            p.dice.state = rnd.randrange(1, 65536)


def finish(job):
    """Play on from a frozen moment: 0 yellow won, 1 blue, 2 a draw."""
    frozen, seed = job
    g, west, east = pickle.loads(frozen)
    shake(g, (west, east), seed)
    while g.winner is None:
        g.step(west.choose(g, G.WEST), east.choose(g, G.EAST))
    a, b = gen.sides(g)
    return {a: 0, b: 1}.get(g.winner, 2)


def chances(runs):
    with open(os.path.join(BUILD, "counties.json")) as f:
        told = json.load(f)["samples"]
    out = []
    with pool() as p:
        games = p.map(moments, [(f["number"], f["two"], link) for link, f in told], 1)
        for (name, *_), (kept, f) in zip(C.SAMPLES, games):
            jobs = [(frozen, 1000 * month + k) for month, frozen in kept for k in range(runs)]
            won = p.map(finish, jobs, 10)
            line = [(month, sum({0: 1, 1: 0, 2: .5}[w] for w in won[i * runs:(i + 1) * runs]) / runs) for i, (month, _) in enumerate(kept)]
            out.append(dict(name=name, runs=runs, line=line))
            print(f"{name:<28} won by {('yellow', 'blue', 'nobody')[f['winner']]:<7} turn {f['turn']:>3}  " + " ".join(f"{100 * v:.0f}" for _, v in line), flush=True)
    with open(os.path.join(BUILD, "county-chances.json"), "w") as f:
        json.dump(out, f)


# ---------------------------------------------------------------- one thing changed
def lot(i, kind=None, size=None, town=None, land=None):
    """A lot made something else, in the month it is changed."""
    def do(g, players):
        if kind is not None:
            g.kind[i] = kind
        if size is not None:
            g.size[i] = size
        if town is not None:
            g.owner[i] = gen.sides(g)[town] if town >= 0 else G.NOBODY
        if land is not None:
            g.land[i] = land
    return do


def style(town, **numbers):
    """A town's player goes on in another way."""
    def do(g, players):
        p = players[gen.sides(g)[town]]
        for k, v in numbers.items():
            setattr(p, k, v)
        p.target = None
    return do


def all_of(town, was, now):
    """Every building of one kind a town has is another kind."""
    def do(g, players):
        p = gen.sides(g)[town]
        for i in range(G.LOTS):
            if g.owner[i] == p and g.kind[i] == was:
                g.kind[i] = now
    return do


def drown(lots):
    """These lots are water, if nobody has them."""
    def do(g, players):
        for i in lots:
            if g.owner[i] == G.NOBODY:
                g.land[i] = G.WATER
    return do


def both(*things):
    return lambda g, players: [do(g, players) for do in things]


CHANGES = [         # game (from 0), month, what is different, how
    (0, 40, "the empty land north and east of yellow is water", drown(range(50))),
    (0, 40, "blue's two shops by the empty corner are houses", both(lot(66, HOUSE), lot(77, HOUSE))),
    (1, 30, "yellow's works are houses", all_of(0, WORKS, HOUSE)),
    (2, 50, "yellow turns its money into works", style(0, works=40, nerve=1, rich=30)),
    (2, 50, "yellow has a quick hand", style(0, every=1)),
    (3, 100, "yellow builds on the empty crossroads", lot(30, HOUSE, 0, 0)),
    (4, 90, "blue's hall at the border is a full house", lot(65, HOUSE, 3)),
    (5, 20, "blue has a quick hand", style(1, every=1)),
    (6, 60, "yellow rallies before it builds", style(0, improve=60)),
    (6, 70, "yellow rallies before it builds, from 70", style(0, improve=60)),
    (6, 70, "blue goes on without works", style(1, works=0, nerve=-99, rich=999)),
    (6, 70, "yellow has a quick hand", style(0, every=1)),
    (7, 20, "yellow rallies before it builds", style(0, improve=40)),
    (7, 20, "yellow puts works at the border", style(0, works=40, nerve=1, rich=40)),
]


def altered(job):
    frozen, seed, change = job
    g, west, east = pickle.loads(frozen)
    if change is not None:
        CHANGES[change][3](g, {G.WEST: west, G.EAST: east})
    return finish((pickle.dumps((g, west, east)), seed))


def changes(runs, *only):
    """Every change, or only those of the games named (from 1), put beside the others in the file."""
    path, out = os.path.join(BUILD, "county-changes.json"), []
    if only:
        with open(path) as f:
            out = [c for c in json.load(f) if str(c["game"] + 1) not in only]
        assert all(c["runs"] == runs for c in out)
    with open(os.path.join(BUILD, "counties.json")) as f:
        told = json.load(f)["samples"]
    with pool() as p:
        games = p.map(moments, [(f["number"], f["two"], link) for link, f in told], 1)
        plain = {}
        rate = lambda frozen, c: sum({0: 1, 1: 0, 2: .5}[w] for w in p.map(altered, [(frozen, 5000 + k, c) for k in range(runs)], 5)) / runs   # noqa: E731
        for c, (n, month, words, _) in enumerate(CHANGES):
            if only and str(n + 1) not in only:
                continue
            frozen = dict(games[n][0])[month]
            if (n, month) not in plain:
                plain[n, month] = rate(frozen, None)
            now = rate(frozen, c)
            out.append(dict(game=n, month=month, words=words, runs=runs, was=plain[n, month], now=now))
            print(f"game {n + 1}, month {month:>3}: {words:<62} yellow {100 * plain[n, month]:.0f} -> {100 * now:.0f}", flush=True)
    with open(path, "w") as f:
        json.dump(sorted(out, key=lambda c: (c["game"], c["month"])), f)


# ---------------------------------------------------------------- one habit at a time
class Student(Plan):
    """One of the three plans, with habits a person could take up."""
    roads = 0           # added to how much it wants a crossroads
    most_shops = 99     # it builds no more shops than this
    hall = "rich"       # when it founds a second hall: rich (with $30 to spare), soon, never
    rallies = True
    homes_from = 999    # from this month it pulls down what does no work behind the lines, and builds houses there
    homes_all = 999     # from this month every shop behind the lines goes too
    homes_want = 25     # how much it wants that: 25 before nearly all else, 3 only when there is nothing better to do
    saves = 99          # it rallies a lot only when its strength is within this much of the rival's
    first_houses = 0    # no shop before it has this many houses

    def score(self, game, side, lot, kind):
        mine, was = game.owner[lot] == side, game.kind[lot]
        if kind == HALL and self.hall == "never":
            return 0
        if mine and kind == was and not self.rallies:
            return 0
        if mine and kind == was and self.saves < 99 and self.weak(game, side, lot) > self.saves:
            return 0
        if kind == SHOP and self.first_houses and sum(game.kind[i] == HOUSE for i in self.mine) < self.first_houses:
            return 0
        if kind == HOUSE and mine and was in (SHOP, WORKS) and lot not in self.front:
            if game.month >= self.homes_all or (game.month >= self.homes_from and (was == WORKS or self.n_shops > 4)):
                return self.homes_want
        if kind == SHOP and game.owner[lot] == G.NOBODY and self.n_shops >= self.most_shops:
            return 0
        base = super().score(game, side, lot, kind)
        if base > 0 and game.owner[lot] == G.NOBODY and game.land[lot] == G.PRIZE:
            base = max(1, base + self.roads)
        return base


def student(plan, seed, **habits):
    s = Student(seed)
    for k in ("house", "shop", "lots_a_shop", "works", "nerve", "rich"):
        setattr(s, k, getattr(PLANS[plan], k))
    for k, v in habits.items():
        setattr(s, k, v)
    return s


HABITS = {
    "no habit": {},
    "does not care for crossroads": dict(roads=-10),
    "goes for crossroads first": dict(roads=30),
    "no more than 2 shops": dict(most_shops=2),
    "no more than 4 shops": dict(most_shops=4),
    "no shops": dict(most_shops=0),
    "no second hall": dict(hall="never"),
    "a second hall as soon as it can": dict(hall_spare=0),
    "never rallies": dict(rallies=False),
    "never answers what is opposite": dict(counter=0),
    "looks one month ahead at the border": dict(foresight=3),
    "idle lots to houses, all game": dict(homes_from=0),
    "idle lots to houses, from month 75": dict(homes_from=75),
    "idle lots to houses, from month 120": dict(homes_from=120),
    "and every shop from month 110": dict(homes_from=75, homes_all=110),
    "and every shop from month 130": dict(homes_from=75, homes_all=130),
    "and every shop from month 140": dict(homes_from=75, homes_all=140),
    "heads for the rival's hall": dict(drive=3),
    "a slower hand": dict(every=2),
    "spare lots to houses when idle, from month 100": dict(homes_from=100, homes_want=3),
    "spare lots to houses when idle, from month 120": dict(homes_from=120, homes_want=3),
    "every shop to a house when idle, from month 120": dict(homes_from=120, homes_all=120, homes_want=3),
    "every shop to a house, from month 120": dict(homes_from=120, homes_all=120),
    "every shop to a house, from month 130": dict(homes_from=130, homes_all=130),
    "every shop to a house, from month 140": dict(homes_from=140, homes_all=140),
    "works as soon as there is $20": dict(rich=20),
    "works only where it is losing": dict(rich=999),
    "works before it is losing": dict(nerve=4),
    "rallies only what is about to fall": dict(saves=1),
    "rallies before it builds": dict(improve=30),
    "no shop before 3 houses": dict(first_houses=3),
    "no shop before 6 houses": dict(first_houses=6),
    "4 shops, an early hall and a look ahead": dict(most_shops=4, hall_spare=0, foresight=3),
}


def meet(job):
    """One game: 1 if the player with the habit won, a half for a draw."""
    plan, habit, land, side = job
    a, b = student(plan, land, **HABITS[habit]), student(plan, land + 5000)
    g = G.Game(land)
    west, east = (a, b) if side == G.WEST else (b, a)
    while g.winner is None:
        g.step(west.choose(g, G.WEST), east.choose(g, G.EAST))
    return .5 if g.winner == G.NOBODY else float(g.winner == side)


def habits(lands, *only):
    """Every habit, or only those named, added to what is in the file."""
    path, out = os.path.join(BUILD, "county-habits.json"), {}
    if only and os.path.exists(path):
        with open(path) as f:
            was = json.load(f)
        assert was["lands"] == lands, "the others were tried on another number of lands"
        out = was["habits"]
    with pool() as p:
        for habit in HABITS:
            if only and habit not in only:
                continue
            row = {}
            for plan in PLANS:
                r = p.map(meet, [(plan, habit, land, side) for land in range(1, lands + 1) for side in (G.WEST, G.EAST)], 4)
                row[plan] = 100 * sum(r) / len(r)
            row["all"] = sum(row.values()) / len(row)
            out[habit] = row
            print(f"{habit:<40}" + "  ".join(f"{k} {v:5.1f}" for k, v in row.items()), flush=True)
    if only and os.path.exists(path):       # another run may have finished meanwhile
        with open(path) as f:
            out = {**json.load(f)["habits"], **{k: v for k, v in out.items() if k in only}}
    with open(path, "w") as f:
        json.dump(dict(lands=lands, habits=out), f)


if __name__ == "__main__":
    what, n = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 100
    {"chances": chances, "changes": changes}.get(what, habits)(n, *sys.argv[3:])
