"""What the simulated games of Paddock can teach: the numbers for the book Eight Parks.

    python3 tools/park_study.py chances [N]   each of the eight, played on N times (40) from the start of every
                                              season. Writes build/park-chances.json
    python3 tools/park_study.py changes [N]   one thing changed in each of the eight, N times (200).
                                              Writes build/park-changes.json
    python3 tools/park_study.py habits [N]    one habit at a time, N games on normal (100) and half as many on easy
                                              and on hard. Writes build/park-habits.json

After N, the numbers of games (from 1) or the names of habits do only those,
and leave the rest of the file as it is.

**The chances.** Each game in tools/parks.py is played again exactly as before
and stopped at the start of every season. From there the same player finishes
it many times, with fresh dice. How many stay open to the end of 1934, and what
the middle one is worth, say where the park was heading. The one that was sold
is played on here as if it had not been.

**The changes.** From one season of a game its player goes on in another way,
and the game is finished many times, beside the same number with nothing
changed.

**The habits.** One player, the careful one, plays many games. Then it plays
the same ones again with one habit changed. It walks, and opens a page only at
a gate, as a person must.
"""
import fcntl
import json
import multiprocessing
import os
import pickle
import random
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parks as R                       # noqa: E402
from parks import A, B, I, P, S, T, X, plans, report    # noqa: E402

BUILD = os.path.join(HERE, "..", "build")


class Keeper(plans.Plan):
    """The plans' player with more habits to change. With none changed it plays the same game, move for move.

    over: asks this many dollars more than the fair price. out: the animal that makes room for the tyrannosaur.
    settled: from this season on he buys an animal only for a pen that has lost one."""
    def __init__(self, over=0, out=S, **k):
        super().__init__(**k)
        self.over, self.out = over, out

    def ticket(self, g):
        return max(1, min(P.PRICE_MAX, super().ticket(g) + self.over))

    def wants_row(self, g):
        row = super().wants_row(g)
        return g.row if row is None and self.over and g.price != self.ticket(g) else row

    def options(self, g):
        if self.out == S or not self.swap:
            return super().options(g)
        late = g.season >= 12
        out = [k for k in self.want if not g.owned(k) and P.ANIMALS[k][1] <= g.season // 4 and k != (self.out if late else X)]
        return sorted(out)

    def unwanted(self, g):
        if self.out == S:
            return super().unwanted(g)
        if self.swap and g.season >= 12 and self.buying(g) and g.owned(self.out) and not g.owned(X) and g.full():
            p = g.kind.index(self.out)
            if g.on_show(p) and not g.sick[p] and self.room(g) + P.resale(self.out) >= P.ANIMALS[X][2]:
                return [p]
        return []


def on(g, p, stop=False):
    """Play to the end. stop: hand back at the start of every season."""
    kept, season = [], -1
    while not g.over:
        if stop and g.season != season and not g.pending:
            season = g.season
            kept.append(pickle.dumps((g, p)))
        if g.pending:
            o = plans.Pages(g, alarm=True)
            o.choose(p.loose_answer(g))
            p.pushed = P.NONE
        else:
            if p.visit(g):
                p.pushed = P.NONE
                if not g.over:
                    g.step(P.NONE, False)
                continue
        stick, fire = p.act(g)
        g.step(stick, fire)
        p.pushed = stick
    return kept


def pool():
    os.nice(5)                              # gives way to whatever else the computer is doing
    return multiprocessing.get_context("fork").Pool(int(os.environ.get("WORKERS", 4)))


def keep(name, new):
    path = os.path.join(BUILD, name)
    with open(path + ".lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        old = json.load(open(path)) if os.path.exists(path) else {}
        old.update(new)
        with open(path, "w") as f:
            json.dump(old, f)


def told():
    with open(os.path.join(BUILD, "parks.json")) as f:
        return json.load(f)


def moments(n):
    """One of the eight as each season began."""
    _, level, who, _ = R.SAMPLES[n]
    game = told()["samples"][n]
    g, p = report.Recorded(game[2], level), Keeper(seed=game[2], **who)
    kept = on(g, p, True)
    assert report.pack(report.facts(g)) == game[0], f"game {n + 1} did not go the same way twice"
    return kept


def end(g):
    return g.over == "survived", g.worth(), g.rank() == 4


def finish(job):
    frozen, seed, change = job
    g, p = pickle.loads(frozen)
    r = random.Random(seed)
    g.rand, p.rnd, p.leave = r.randrange(1, 65536), random.Random(seed), 99
    if change:
        vars(p).update(change)
    on(g, p)
    return end(g)


def middle(games):
    """How many of 100 stayed open, how many were WORLD FAMOUS, the middle worth, and a quarter of the way in from each end."""
    w, n = sorted(v[1] for v in games), len(games)
    return dict(open=round(100 * sum(v[0] for v in games) / n), famous=round(100 * sum(v[2] for v in games) / n), worth=round(statistics.median(w)), low=w[n // 4], high=w[-1 - n // 4], games=n)


def chances(runs, *only):
    which = [int(n) - 1 for n in only] or range(8)
    with pool() as p:
        for n in which:
            kept = moments(n)
            real = [pickle.loads(k)[0].worth() for k in kept]
            got = p.map(finish, [(k, 1000 * i + r, None) for i, k in enumerate(kept) for r in range(runs)], 4)
            line = [middle(got[i * runs:(i + 1) * runs]) for i in range(len(kept))]
            keep("park-chances.json", {str(n): dict(name=R.SAMPLES[n][0], real=real, line=line)})
            print(f"{n + 1} {R.SAMPLES[n][0]}: " + " ".join(f"{v['open']}/{v['worth']}" for v in line), flush=True)


ALL, CARE = plans.ALL, dict(feed_at=96, mend_at=120, dawdle=0)
CHANGES = {        # name: (game from 0, from which season, what is different from there on)
    "never buys the tyrannosaur": (0, 0, dict(swap=False, want=(I, S, T, B, A))),
    "borrows nothing more": (0, 0, dict(max_debt=0)),
    "fills the park from summer 1927": (1, 9, dict(want=ALL, swap=True)),
    "fills the park from spring 1929": (1, 16, dict(want=ALL, swap=True, spans=((0, 39),))),
    "fills the park from spring 1931": (1, 24, dict(want=ALL, swap=True, spans=((0, 39),))),
    "owes $6,000 at most": (2, 0, dict(max_debt=6000)),
    "owes $6,000 at most, from spring 1928": (2, 12, dict(max_debt=6000)),
    "never behind": (3, 0, CARE),
    "never behind, from 1929": (3, 16, CARE),
    "no tyrannosaur on hard": (3, 0, dict(swap=False, want=(I, S, T, B, A))),
    "buys an animal for the empty pen, 1929": (3, 17, dict(spans=((0, 39),))),
    "never behind, from summer 1929": (3, 17, CARE),
    "borrows less for the tyrannosaur": (2, 12, dict(swap=False, want=(I, S, T, B, A))),
    "clears the path": (4, 0, dict(answer=P.CLEAR_PATH)),
    "mends in time": (4, 0, dict(mend_at=120)),
    "mends in time, from 1927": (4, 8, dict(mend_at=120)),
    "clears the path, from 1929": (4, 16, dict(answer=P.CLEAR_PATH)),
    "keeps all five": (6, 18, dict(sell=None)),
    "keeps all five, and replaces the lost": (6, 18, dict(sell=None, spans=((0, 39),))),
    "calls the vet": (7, 0, dict(vets=True)),
    "mends in time, easy": (7, 0, dict(mend_at=120)),
    "catches them himself": (7, 0, dict(answer=P.CLEAR_PATH)),
}


def changes(runs, *only):
    with pool() as p:
        games, plain = {}, {}
        for name, (n, season, how) in CHANGES.items():
            if only and str(n + 1) not in only:
                continue
            games[n] = games.get(n) or moments(n)
            rate = lambda c: middle(p.map(finish, [(games[n][season], 5000 + k, c) for k in range(runs)], 4))       # noqa: E731
            if (n, season) not in plain:
                plain[n, season] = rate(None)
            was, now = plain[n, season], rate(how)
            keep("park-changes.json", {name: dict(game=n, season=season, was=was, now=now)})
            print(f"game {n + 1} from {season:>2} {name:<42} {was['open']}/{was['famous']}/{was['worth']} -> {now['open']}/{now['famous']}/{now['worth']}", flush=True)


GOOD = dict(R.FILL, dawdle=.01)
ALWAYS = ((0, 39),)
HABITS = {
    "the careful player": {},
    # which animals
    "only the iguanodon": dict(want=(I,), swap=False), "the two cheapest": dict(want=(I, S), swap=False), "the three cheapest": dict(want=(I, S, T), swap=False), "the four plant-eaters": dict(want=(I, S, T, B), swap=False),
    "never the tyrannosaur": dict(want=(I, S, T, B, A), swap=False), "never the allosaur": dict(want=(I, S, T, B, X), swap=False), "the triceratops makes room": dict(out=T), "the dearest first": dict(pick="dear", swap=False),
    # when he buys
    "buys nothing after 1926": dict(buy=((0, 7),)), "buys nothing after 1927": dict(buy=((0, 11),)), "buys nothing after 1928": dict(buy=((0, 15),)), "never stops buying": dict(buy=ALWAYS),
    "buys only in spring": dict(when=(0,)), "never buys in autumn": dict(when=(0, 1, 3)), "builds from 1926": dict(buy=((4, 15), (31, 39))), "builds from 1927": dict(buy=((8, 15), (31, 39))),
    # the loan
    "never borrows more": dict(debt=0), "owes $4,500 at most": dict(debt=4500), "owes $7,500 at most": dict(debt=7500), "owes $9,000 at most": dict(debt=9000), "borrows to the limit": dict(debt=12000), "never repays": dict(repay=99999), "keeps $1,500 back": dict(reserve=1500),
    # the ticket
    "$1 always": dict(price=1), "$2 always": dict(price=2), "$3 always": dict(price=3), "a dollar under": dict(over=-1), "a dollar over": dict(over=1), "$4 in summer": dict(price=("fair", 4)), "$4 all 1934": dict(top=36),
    # feeding and fences
    "feeds as soon as he can": dict(feed=32), "feeds at 64": dict(feed=64), "feeds when it turns grey": dict(feed=128), "feeds when it is very hungry": dict(feed=170),
    "mends when it may give way": dict(mend=96), "mends at 80": dict(mend=80), "mends at 150": dict(mend=150), "mends at 180": dict(mend=180), "wire only": dict(fence=0), "timber at most": dict(fence=1), "better fences first": dict(spare=0),
    # troubles
    "stays open": dict(alarm=P.STAY_OPEN), "calls the wardens": dict(alarm=P.WARDENS), "never calls the vet": dict(vets=False),
    # the slump
    "sells down to three in 1929": dict(sell=(18, (I, S, T))), "sells the tyrannosaur in 1929": dict(sell=(18, (I, T, B, A)), buy=(plans.GOOD,)), "sells one when short": dict(bail=True),
    # standing about
    "never stands about": dict(dawdle=0), "stands about a little": dict(dawdle=.03), "stands about a lot": dict(dawdle=.08), "stands about a lot, no tyrannosaur": dict(dawdle=.08, want=(I, S, T, B, A), swap=False), "stands about a lot, three cheapest": dict(dawdle=.08, want=(I, S, T), swap=False),
    # together
    "never stops buying, triceratops out": dict(buy=ALWAYS, out=T), "the same, never stands about": dict(buy=ALWAYS, out=T, dawdle=0), "the same, timber": dict(buy=ALWAYS, out=T, dawdle=0, fence=1),
}


def game(job):
    who, seed, level = job
    g, p = P.Park(seed, level), Keeper(seed=seed, **{**GOOD, **who})
    kept = on(g, p, True)
    return *end(g), [pickle.loads(k)[0].worth() for k in kept] if not who else [], g.escapes, g.hurt


def habits(runs, *only):
    names = [h for h in HABITS if not only or h in only]
    seeds = lambda level: [7919 * (k + 1) % 65521 for k in range(runs if level == 1 else runs // 2)]              # noqa: E731
    with pool() as p:
        for h in names:
            row = {}
            for level, name in enumerate(R.LEVELS):
                got = p.map(game, [(HABITS[h], s, level) for s in seeds(level)], 3)
                row[name] = dict(middle(got), escapes=round(statistics.mean(v[4] for v in got), 1))
                if h == "the careful player":       # what it was worth as each season began, closed ones left out
                    row[name]["seasons"] = [round(statistics.median(w)) for w in zip(*(v[3] for v in got if v[0]))]
                    row[name]["ended"] = round(statistics.median(v[1] for v in got if v[0]))
            keep("park-habits.json", {h: row})
            print(f"{h:<36}" + "  ".join(f"{k} {v['open']:>3}/{v['famous']:>3}/{v['worth']:>6}/{v['escapes']}" for k, v in row.items()), flush=True)


if __name__ == "__main__":
    what, n = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else dict(chances=40, changes=200, habits=100)[sys.argv[1]]
    dict(chances=chances, changes=changes, habits=habits)[what](n, *sys.argv[3:])
