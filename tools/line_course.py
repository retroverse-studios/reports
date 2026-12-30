"""What the simulated games of Junction can teach: the numbers for the book Eight Lines.

    python3 tools/line_course.py chances [N]   each of the eight, played on N times (60) from the start of every
                                               season. Writes build/line-chances.json
    python3 tools/line_course.py changes [N]   one thing changed in each of the eight, N times (300).
                                               Writes build/line-changes.json
    python3 tools/line_course.py habits [N]    one habit at a time, N games on every level (100).
                                               Writes build/line-habits.json

After N, the numbers of games (from 1) or the names of habits do only those,
and leave the rest of the file as it is.

**The chances.** Each game in tools/lines.py is played again exactly as before
and stopped at the start of every season. From there the same player finishes
it many times, with fresh dice. How many are still running at the end of 1899,
and what the middle one is worth, say where the line was heading. The one that
was sold is played on here as if it had not been.

**The changes.** From one season of a game its player goes on in another way,
and the game is finished many times, beside the same number with nothing
changed.

**The habits.** The good player of tools/line_study.py, and its habits with a
few more: the same games again with one habit changed. It walks, and opens the
office only where a person could. All three are quick with PyPy.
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
import lines as A                                                       # noqa: E402
import line_study as L                                                  # noqa: E402
from lines import COAL, F, GRAIN, MAIL, MOW, PLAIN, TIMBER, plans, report      # noqa: E402

BUILD = os.path.join(HERE, "..", "build")
ORDERS = PLAIN["loads"]


def on(g, p, stop=False):
    """Play to the end. stop: hand back at the start of every season."""
    kept, season = [], -1
    while not g.over:
        if stop and g.season != season:
            season = g.season
            kept.append(pickle.dumps((g, p)))
        g.step(*p.act(g))
    return kept


def pool():
    os.nice(5)                              # gives way to whatever else the computer is doing
    return multiprocessing.get_context("fork").Pool(int(os.environ.get("WORKERS", 2)))


def keep(name, new):
    path = os.path.join(BUILD, name)
    with open(path + ".lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        old = json.load(open(path)) if os.path.exists(path) else {}
        old.update(new)
        with open(path, "w") as f:
            json.dump(old, f)


def moments(n):
    """One of the eight as each season began."""
    _, level, who, _ = A.SAMPLES[n]
    with open(os.path.join(BUILD, "lines.json")) as f:
        link, _, seed = json.load(f)["samples"][n]
    g, p = A.Line(seed, level), A.Keeper(seed=seed, **who)
    kept = on(g, p, True)
    assert report.pack(report.facts(g)) == link, f"game {n + 1} did not go the same way twice"
    return kept


def end(g):
    return g.over == "survived", g.worth(), g.rank() == 4


def finish(job):
    frozen, seed, change = job
    g, p = pickle.loads(frozen)
    r = random.Random(seed)
    g.rand, p.rnd, p.sell_at = r.randrange(1, 65536), random.Random(seed), None
    if change:
        assert all(hasattr(p, k) for k in change) and "loads" not in change, change     # loads: what act() takes from usual
        vars(p).update(change)
    on(g, p)
    return end(g)


def middle(games):
    """How many of 100 were still running, how many were RAILWAY KING, the middle worth, and a quarter of the way in from each end."""
    w, n = sorted(v[1] for v in games), len(games)
    return dict(open=round(100 * sum(v[0] for v in games) / n), king=round(100 * sum(v[2] for v in games) / n), worth=round(statistics.median(w)), low=w[n // 4], high=w[-1 - n // 4], games=n)


def chances(runs, *only):
    which = [int(n) - 1 for n in only] or range(8)
    with pool() as p:
        for n in which:
            kept = moments(n)
            real = [pickle.loads(k)[0].worth() for k in kept]
            got = p.map(finish, [(k, 1000 * i + r, None) for i, k in enumerate(kept) for r in range(runs)], 4)
            line = [middle(got[i * runs:(i + 1) * runs]) for i in range(len(kept))]
            keep("line-chances.json", {str(n): dict(name=A.SAMPLES[n][0], real=real, line=line)})
            print(f"{n + 1} {A.SAMPLES[n][0]}: " + " ".join(f"{v['open']}/{v['worth']}" for v in line), flush=True)


GROW = dict(tracks=4, best=2, usual=ORDERS, margin=10, debt=8000)
CHANGES = {        # name: (game from 0, from which season, what is different from there on)
    "never a Heavy": (0, 0, dict(best=1)),
    "stops at three tracks": (0, 0, dict(tracks=3)),
    "sells its coal in the town": (0, 0, dict(usual=(TIMBER, MAIL, GRAIN, MAIL), summer=(TIMBER, MAIL, MAIL, MAIL), autumn=(TIMBER, MAIL, MAIL, MAIL))),
    "mail and grain at any time": (0, 0, dict(summer=None, autumn=None, holds=())),
    "never services": (0, 0, dict(service_at=0)),
    "a second track": (1, 0, dict(GROW, tracks=2)),
    "opens the rest, from the start": (1, 0, GROW),
    "opens the rest, from 1892": (1, 8, GROW),
    "opens the rest, from 1894": (1, 16, GROW),
    "opens the rest, from 1896": (1, 24, GROW),
    "opens the rest, from 1898": (1, 32, GROW),
    "sends it on, from the start": (2, 0, dict(usual=ORDERS, margin=10)),
    "sends it on, from 1893": (2, 12, dict(usual=ORDERS, margin=10)),
    "sends it on, from 1896": (2, 24, dict(usual=ORDERS, margin=10)),
    "only the coal to the port": (2, 0, dict(usual=(MAIL, MAIL, MAIL, COAL))),
    "pays it back when it can": (3, 0, dict(hoard=False)),
    "pays it back, from 1892": (3, 8, dict(hoard=False)),
    "pays it back, from 1893": (3, 12, dict(hoard=False)),
    "owes $6,000 at most": (3, 0, dict(debt=6000)),
    "services": (4, 0, dict(service_at=150)),
    "services, from 1893": (4, 12, dict(service_at=150)),
    "services, from 1896": (4, 24, dict(service_at=150)),
    "walks straight there": (6, 0, dict(dawdle=.02)),
    "walks straight there, from 1894": (6, 16, dict(dawdle=.02)),
    "waits, three tracks": (6, 0, dict(tracks=3)),
    "waits, two tracks": (6, 0, dict(tracks=2, usual="best", margin=30)),
    "waits, longer trains": (6, 0, dict(heavies=(0, 1, 2, 3))),
    "Goods first": (7, 0, dict(first=1, upgrade_from=2)),
    "Goods from 1891": (7, 4, dict(first=1, upgrade_from=2)),
    "a tank only when it must": (7, 0, dict(upgrade_from=0)),
    "tanks, two tracks at first": (7, 0, dict(buys=((0, 2), (8, 40)))),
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
            keep("line-changes.json", {name: dict(game=n, season=season, was=was, now=now)})
            print(f"game {n + 1} from {season:>2} {name:<34} {was['open']}/{was['king']}/{was['worth']} -> {now['open']}/{now['king']}/{now['worth']}", flush=True)


HABITS = {**L.HABITS, "nothing bought till 1893": dict(buys=((12, 40),)), "nothing bought after 1891": dict(buys=((0, 8),)), "nothing bought after 1892": dict(buys=((0, 12),)), "never services or mends": dict(service_at=0, mend=False), "sold at the end of 1896": dict(sell_at=28)}


def game(job):
    who, seed, level, base = job
    g, p = A.Line(seed, level), L.Wintry(seed=seed, **{**PLAIN, **who})
    kept = on(g, p, base)
    return *end(g), [pickle.loads(k)[0].worth() for k in kept], g.mended


def habits(runs, *only):
    names = [h for h in HABITS if not only or h in only]
    with pool() as p:
        for h in names:
            row = {}
            for level, name in enumerate(A.LEVELS):
                got = p.map(game, [(HABITS[h], 301 + s, level, h == "the base") for s in range(runs)], 3)
                row[name] = middle(got)
                if h == "the base":                # what it was worth as each season began, closed ones left out
                    row[name]["seasons"] = [round(statistics.median(w)) for w in zip(*(v[3] for v in got if v[0]))]
                    row[name]["broke"] = sum(v[4] for v in got)
                    row[name]["ended"] = round(statistics.median(v[1] for v in got if v[0]))
            keep("line-habits.json", {h: row})
            print(f"{h:<52}" + "  ".join(f"{k} {v['open']:>3}/{v['king']:>3}/{v['worth']:>6}" for k, v in row.items()), flush=True)


if __name__ == "__main__":
    what, n = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else dict(chances=60, changes=300, habits=100)[sys.argv[1]]
    dict(chances=chances, changes=changes, habits=habits)[what](n, *sys.argv[3:])
