"""What the simulated games of Arcade can teach: the numbers for the book Eight Arcades.

    python3 tools/arcade_study.py chances [N]   each of the eight, played on N times (60) from the start of every
                                                month. Writes build/arcade-chances.json
    python3 tools/arcade_study.py changes [N]   one thing changed in each of the eight, N times (200).
                                                Writes build/arcade-changes.json
    python3 tools/arcade_study.py habits [N]    one habit at a time, N games on normal (100) and half as many on easy
                                                and on hard. Writes build/arcade-habits.json

After N, the numbers of games (from 1) or the names of habits do only those,
and leave the rest of the file as it is.

**The chances.** Each game in tools/arcades.py is played again exactly as
before and stopped at the start of every month. From there the same player
finishes it many times, with fresh dice. How many stay open to the end of
1983, and what the middle one is worth, say where the arcade was heading.
The one that was sold is played on here as if it had not been.

**The changes.** From one month of a game its player goes on in another way,
and the game is finished many times, beside the same number with nothing
changed.

**The habits.** One player, the careful one, plays many games. Then it plays
the same ones again with one habit changed. It walks, shops and borrows only
as the cartridge lets a person do.
"""
import fcntl
import functools
import json
import multiprocessing
import os
import pickle
import random
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import arcades as R                     # noqa: E402
from arcades import A, plans, report    # noqa: E402
import bots                             # noqa: E402

BUILD = os.path.join(HERE, "..", "build")
for module in (A, bots):                # the same answers, looked up the second time: a game is played in half the time
    for name in ("pull_of", "cost", "resale", "dist", "draw"):
        if hasattr(module, name):
            setattr(module, name, functools.lru_cache(None)(getattr(module, name)))


class Keeper(plans.Plan):
    """The plans' player with more habits to change. With none changed it plays the same game, move for move.

    gap: how much stronger a new machine must be to be swapped in. sheds: sells a machine once its pull is this low.
    repays: pays the loan back. guards: goes to the troublemaker. worn: sells a machine after this many repairs (3 at most).
    first: the kinds to buy first. keep: cash it will not spend on machines. early: what is changed from which month on."""
    def __init__(self, gap=3, sheds=2, repays=True, guards=True, worn=None, first=(), keep=0, then=None, **k):
        super().__init__(**k)
        self.gap, self.sheds, self.repays, self.guards, self.worn, self.first, self.keep, self.then = gap, sheds, repays, guards, worn, list(first), keep, then

    def choose(self, g, extra=0):
        if self.first and g.month <= self.stop_buying and A.cost(self.first[0], g.month) <= g.cash + extra + max(0, self.max_debt - g.debt) // 500 * 500 - g.rent():
            return self.first[0]
        return super().choose(g, extra - self.keep)

    def weak(self, g):
        w = super().weak(g) if self.gap == 3 else self.other_gap(g)
        return w

    def other_gap(self, g):
        if not self.swap or g.month > self.stop_buying or not all(g.slots) or self.share(g) >= min(16, self.enough):
            return None
        i = min((i for i, m in enumerate(g.slots) if not m.user and not m.broken), key=lambda i: A.pull_of(g.slots[i].kind, g.month), default=None)
        if i is None:
            return None
        k = self.choose(g, A.resale(g.slots[i].kind, g.month))
        return (i, k) if k is not None and A.pull_of(k, g.month) >= A.pull_of(g.slots[i].kind, g.month) + self.gap else None

    def act(self, g):
        if self.then and g.month >= self.then[0]:
            vars(self).update(self.then[1])
            self.then = None
        pest = g.pest_slot
        if self.guards or pest is None or g.busy or self.rest:
            return super().act(g)
        m = g.slots[pest]                       # does not see him
        m.user, kept = "someone", m.user
        try:
            return super().act(g)
        finally:
            m.user = kept

    def ops(self, g):
        out, slot = super().ops(g), g.row * A.COLS + g.col
        m = g.slots[slot] if 0 <= g.col < A.COLS else None
        if not self.repays:
            out = [o for o in out if o[0] != "repay"]
        if m and not m.user and not g.busy and g.tick == 0 and self.sheds != 2 and ("buy" not in [o[0] for o in out]):
            out = [o for o in out if o[0] != "sell"] + ([("sell",)] if A.pull_of(m.kind, g.month) <= self.sheds else [])
            out = [o for o in out if o[0] != "work"] if ("sell",) in out else out
        if self.worn and m and not m.user and not m.broken and not g.busy and m.fixes >= self.worn and g.month <= self.stop_buying and ("sell",) not in out:
            k = self.choose(g, A.resale(m.kind, g.month))
            if k is not None:
                out = [("sell",)] + [("borrow",)] * max(0, -(-(A.cost(k, g.month) + g.rent() // 2 - g.cash - A.resale(m.kind, g.month)) // 500)) + [("buy", k)]
        if any(o[0] == "buy" for o in out) and self.first:
            self.first = self.first[1:]
        return out


def on(g, p, stop=None):
    """Play to the end. stop: hand back at the start of every month."""
    kept, month = [], -1
    while not g.over:
        if stop and g.month != month:
            month = g.month
            kept.append(pickle.dumps((g, p)))
        ops = p.ops(g)
        if ops:
            p.do(g, ops)
        if not g.over:
            g.step(*p.act(g))
    return kept


def pool():
    os.nice(3)                              # gives way to whatever else the computer is doing
    return multiprocessing.get_context("fork").Pool(int(os.environ.get("WORKERS", 3)))


def keep(name, new):
    path = os.path.join(BUILD, name)
    with open(path + ".lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        old = json.load(open(path)) if os.path.exists(path) else {}
        old.update(new)
        with open(path, "w") as f:
            json.dump(old, f)


def told():
    with open(os.path.join(BUILD, "arcades.json")) as f:
        return json.load(f)


def moments(n):
    """One of the eight as each month began, and the months' real worth."""
    _, level, who, sell_at, _ = R.SAMPLES[n]
    game = told()["samples"][n]
    g, p = report.Recorded(game[2], level=level), Keeper(seed=game[2], **who)
    p.sell_at = sell_at
    kept = on(g, p, True)
    assert report.pack(report.facts(g)) == game[0], f"game {n + 1} did not go the same way twice"
    return kept


def finish(job):
    frozen, seed, change = job
    g, p = pickle.loads(frozen)
    r = random.Random(seed)
    g.rand, p.rnd, p.sell_at = r.randrange(1, 65536), random.Random(seed), None
    if change:
        vars(p).update(change)
    on(g, p)
    return g.over == "survived", g.worth(), g.month


def middle(games):
    """How many of 100 stayed open, the middle worth, and a quarter of the way in from each end."""
    w = sorted(v[1] for v in games)
    return dict(open=round(100 * sum(v[0] for v in games) / len(games)), worth=round(statistics.median(w)), low=w[len(w) // 4], high=w[-1 - len(w) // 4], games=len(games))


def chances(runs, *only):
    which = [int(n) - 1 for n in only] or range(8)
    with pool() as p:
        for n in which:
            kept = moments(n)
            real = [pickle.loads(k)[0].worth() for k in kept]
            got = p.map(finish, [(k, 1000 * i + r, None) for i, k in enumerate(kept) for r in range(runs)], 6)
            line = [middle(got[i * runs:(i + 1) * runs]) for i in range(len(kept))]
            keep("arcade-chances.json", {str(n): dict(name=R.SAMPLES[n][0], real=real, line=line)})
            print(f"{n + 1} {R.SAMPLES[n][0]}: " + " ".join(f"{v['open']}/{v['worth']}" for v in line), flush=True)


GOOD = dict(R.GOOD)
CHANGES = {        # name: (game from 0, from which month, what is different from there on)
    "stops buying after June 1982": (0, 18, dict(stop_buying=17)),
    "lets the loan alone": (0, 0, dict(max_debt=0)),
    "stops buying at the end of 1982": (1, 24, dict(stop_buying=23)),
    "stops buying after June 1982, hard": (1, 18, dict(stop_buying=17)),
    "never stands about": (1, 0, dict(dawdle=0)),
    "stops at ten machines": (2, 0, dict(enough=16, least=10, swap=True)),
    "stops at ten machines, from February": (2, 1, dict(enough=16, least=10, swap=True)),
    "stops buying in February": (2, 1, dict(stop_buying=0)),
    "empties at half full": (3, 0, dict(box_at=16)),
    "empties at half full and does not stand about": (3, 0, dict(box_at=16, dawdle=.03)),
    "empties at half full, from 1982": (3, 12, dict(box_at=16)),
    "buys hits from January 1982": (4, 12, dict(only=None, enough=16, least=10, swap=True)),
    "buys hits from the start": (4, 0, dict(only=None, enough=16, least=10, swap=True)),
    "buys hits from March 1982": (4, 14, dict(only=None, enough=16, least=10, swap=True)),
    "stops buying after 1982": (5, 24, dict(stop_buying=23)),
    "stops buying after September 1982": (5, 21, dict(stop_buying=20)),
    "keeps to 25c": (7, 0, dict(price=25)),
    "goes to 25c in July 1981": (7, 6, dict(price=25)),
    "goes to 25c in October 1981": (7, 9, dict(price=25)),
    "50c on the strong ones only": (7, 0, dict(price="smart")),
}


def changes(runs, *only):
    with pool() as p:
        games, plain = {}, {}
        for name, (n, month, how) in CHANGES.items():
            if only and str(n + 1) not in only:
                continue
            games.setdefault(n, None)
            games[n] = games[n] or moments(n)
            rate = lambda c: middle(p.map(finish, [(games[n][month], 5000 + k, c) for k in range(runs)], 5))        # noqa: E731
            if (n, month) not in plain:
                plain[n, month] = rate(None)
            now = rate(how)
            keep("arcade-changes.json", {name: dict(game=n, month=month, was=plain[n, month], now=now)})
            print(f"game {n + 1} from {month:>2} {name:<48} {plain[n, month]['open']}/{plain[n, month]['worth']} -> {now['open']}/{now['worth']}", flush=True)


HABITS = {
    "the careful player": {},
    # what to buy
    "no Silverballs or Rock Storms": dict(only=[2, 3, 4, 5, 6, 7]),
    "waits for the next hit, never fills up": dict(only=[2, 4, 6, 7]),
    "only Silverballs": dict(only=[0], swap=False, least=0, enough=99),
    "only Maze Mouse": dict(only=[2]),
    "two Silverballs first": dict(first=[0, 0]),
    "never swaps": dict(swap=False),
    "swaps for one point more": dict(gap=1),
    "swaps for two points more": dict(gap=2),
    "swaps for four points more": dict(gap=4),
    "swaps for five points more": dict(gap=5),
    # how many
    "at least 6 machines": dict(least=6), "at least 8 machines": dict(least=8), "at least 9 machines": dict(least=9), "at least 12 machines": dict(least=12),
    "at least 14 machines": dict(least=14), "all 18 places filled": dict(least=18),
    "stops at three quarters of the crowd": dict(enough=12), "stops at half the crowd": dict(enough=8),
    # when to stop
    "buys nothing after June 1981": dict(stop=5), "buys nothing after 1981": dict(stop=11), "buys nothing after March 1982": dict(stop=14), "buys nothing after June 1982": dict(stop=17), "buys nothing after August 1982": dict(stop=19),
    "buys nothing after 1982": dict(stop=23), "buys nothing after March 1983": dict(stop=26), "never stops buying": dict(stop=99),
    # the loan
    "never borrows more": dict(debt=0), "owes $3,000 at most": dict(debt=3000), "owes $6,000 at most": dict(debt=6000), "owes $7,500 at most": dict(debt=7500), "never repays": dict(repays=False), "keeps $500 back": dict(keep=500), "keeps $1,000 back": dict(keep=1000),
    # the price
    "25c for everything": dict(price=25), "50c for everything": dict(price=50), "50c from pull 6": dict(price=106), "50c from pull 7": dict(price=107), "50c from pull 8": dict(price=108), "50c at pull 10 and over": dict(price=110),
    # on the floor
    "empties a box at 8 coins": dict(box_at=8), "empties a box at 12 coins": dict(box_at=12), "empties a box at 24 coins": dict(box_at=24), "empties a box when it is full": dict(box_at=31),
    "never stands about": dict(dawdle=0), "stands about a little": dict(dawdle=.1), "stands about a lot": dict(dawdle=.25),
    "leaves the troublemaker alone": dict(guards=False),
    # selling
    "never sells a weak machine": dict(sheds=0), "sells a machine at pull 1": dict(sheds=1), "sells a machine at pull 3": dict(sheds=3), "sells a machine at pull 4": dict(sheds=4),
    # together
    "sells at pull 3, three quarters": dict(sheds=3, enough=12),
    "sells at pull 3, three quarters, 8 coins": dict(sheds=3, enough=12, box_at=8),
    "sells at pull 3, three quarters, owes $6,000": dict(sheds=3, enough=12, debt=6000),
    "sells at pull 3, three quarters, 8 coins, owes $6,000": dict(sheds=3, enough=12, box_at=8, debt=6000),
    "sells at pull 3, half the crowd, 8 coins, owes $6,000": dict(sheds=3, enough=8, box_at=8, debt=6000),
    "sells at pull 3, three quarters, 8 coins, owes $7,500": dict(sheds=3, enough=12, box_at=8, debt=7500),
    "sells a machine after 2 repairs": dict(worn=2), "sells a machine after 3 repairs": dict(worn=3),
}


def game(job):
    who, seed, level = job
    g, p = A.Arcade(seed, level=level), Keeper(seed=seed, **{**GOOD, **who})
    worth, month = [], 0
    while not g.over:
        if g.month != month:
            month = g.month
            worth.append(g.worth())
        ops = p.ops(g)
        if ops:
            p.do(g, ops)
        if not g.over:
            g.step(*p.act(g))
    return g.over == "survived", g.worth(), g.month, worth


def habits(runs, *only):
    names = [h for h in HABITS if not only or h in only]
    seeds = lambda level: [7919 * (k + 1) % 65521 for k in range(runs if level == 1 else runs // 2)]              # noqa: E731
    with pool() as p:
        for h in names:
            row = {}
            for level, name in enumerate(R.LEVELS):
                got = p.map(game, [(HABITS[h], s, level) for s in seeds(level)], 3)
                row[name] = middle(got)
                if h == "the careful player":       # what it was worth as each month ended, closed ones left out
                    row[name]["months"] = [round(statistics.median(w)) for w in zip(*(v[3] for v in got if v[0]))]
            keep("arcade-habits.json", {h: row})
            print(f"{h:<40}" + "  ".join(f"{k} {v['open']:>3}/{v['worth']:>6}" for k, v in row.items()), flush=True)


if __name__ == "__main__":
    what, n = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else dict(chances=60, changes=200, habits=100)[sys.argv[1]]
    dict(chances=chances, changes=changes, habits=habits)[what](n, *sys.argv[3:])
