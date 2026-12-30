"""What the simulated games of Roadside can teach: the numbers for the book Eight Towns.

    python3 tools/road_course.py chances [N]   each of the eight, played on N times (60) from the start of every
                                               season. Writes build/road-chances.json
    python3 tools/road_course.py changes [N]   one thing changed in each of the eight, N times (200).
                                               Writes build/road-changes.json
    python3 tools/road_course.py habits [N]    one habit at a time, N games on every level (100).
                                               Writes build/road-habits.json

After N, the numbers of games (from 1) or the names of habits do only those,
and leave the rest of the file as it is.

**The chances.** Each game in tools/roads.py is played again exactly as before
and stopped at the start of every season. From there the same player finishes
it many times, with fresh dice. How many are still open at the end of 1959,
and what the middle one is worth, say where the town was heading. The one that
was sold is played on here as if it had not been.

**The changes.** From one season of a game its player goes on in another way,
and the game is finished many times, beside the same number with nothing
changed.

**The habits.** The good player and the habits of tools/road_study.py: the same
games again with one habit changed. The study lets the till hold any sum, to
tell two rich towns apart. Here it holds what the real one does. All three are
quick with PyPy. WORKERS is how many games are played at once (1).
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
import road_study as L                                                  # noqa: E402
import roads as A                                                       # noqa: E402
from roads import BASE, CURIOS, DRIVE_IN, F, GARAGE, MOTEL, report      # noqa: E402

BUILD = os.path.join(HERE, "..", "build")


def on(g, p, prev=F.NONE, stop=False):
    """Play to the end, as run() in roads.py does. stop: hand back at the start of every season. Counts the time he stood about."""
    kept, season, stood, ticks = [], -1, 0, 0
    while not g.over:
        if stop and g.season != season:
            season = g.season
            kept.append(pickle.dumps((g, p, prev)))
        toward, keys = F.UP if g.side == F.FAR else F.DOWN, ""
        if not g.busy and prev != toward:
            g.open_at = g.lot_here()
            keys = p.visit(g)
            g.open_at = None
        if keys:
            stick, fire, prev = F.NONE, False, toward
        else:
            stood += p.rest > 0 and not g.busy
            stick, fire = p.act(g)
            prev = stick
        ticks += 1
        g.step(stick, fire)
    return kept, stood / max(1, ticks)


def pool():
    os.nice(5)                              # gives way to whatever else the computer is doing
    return multiprocessing.get_context("fork").Pool(int(os.environ.get("WORKERS", 1)))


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
    with open(os.path.join(BUILD, "roads.json")) as f:
        link, _, seed = json.load(f)["samples"][n]
    g, p = A.Road(seed, level), A.Keeper(seed=seed, **who)
    kept, _ = on(g, p, stop=True)
    assert report.pack(report.facts(g)) == link, f"game {n + 1} did not go the same way twice"
    return kept


def end(g):
    return g.over == "survived", g.worth(), g.rank() == 4


def finish(job):
    frozen, seed, change = job
    g, p, prev = pickle.loads(frozen)
    r = random.Random(seed)
    g.rand, p.rnd, p.sell_at = r.randrange(1, 65536), random.Random(seed), None
    if change:
        assert all(hasattr(p, k) for k in change) and not {"exit", "boards"} & set(change), change      # those two are taken from usual
        vars(p).update(change)
    on(g, p, prev)
    return end(g)


def middle(games):
    """How many of 100 were still open, how many were a BOOM TOWN, the middle worth, and a quarter of the way in from each end."""
    w, n = sorted(v[1] for v in games), len(games)
    return dict(open=round(100 * sum(v[0] for v in games) / n), boom=round(100 * sum(v[2] for v in games) / n), worth=round(statistics.median(w)), low=w[n // 4], high=w[-1 - n // 4], games=n)


def chances(runs, *only):
    which = [int(n) - 1 for n in only] or range(8)
    with pool() as p:
        for n in which:
            kept = moments(n)
            real = [pickle.loads(k)[0].worth() for k in kept]
            got = p.map(finish, [(k, 1000 * i + r, None) for i, k in enumerate(kept) for r in range(runs)], 4)
            line = [middle(got[i * runs:(i + 1) * runs]) for i in range(len(kept))]
            keep("road-chances.json", {str(n): dict(name=A.SAMPLES[n][0], real=real, line=line)})
            print(f"{n + 1} {A.SAMPLES[n][0]}: " + " ".join(f"{v['open']}/{v['worth']}" for v in line), flush=True)


SIGN, QUIET = dict(usual=(True, 0)), (GARAGE, CURIOS, DRIVE_IN)
CHANGES = {        # name: (game from 0, from which season, what is different from there on)
    "stops at eight": (0, 0, dict(most=8)),
    "never buys the sign": (0, 0, dict(usual=(False, 0))),
    "like beside like": (0, 0, dict(layout=L.ALIKE)),
    "takes no new loan": (0, 0, dict(max_debt=3000)),
    "fills the street, from the start": (1, 0, dict(most=12)),
    "fills the street, from 1953": (1, 12, dict(most=12)),
    "fills the street, from 1955": (1, 20, dict(most=12)),
    "fills the street, from 1957": (1, 28, dict(most=12, stop=38)),
    "buys the sign, by 1957": (2, 27, SIGN),
    "buys the sign, in 1958": (2, 32, SIGN),
    "no sign, fewer hands": (2, 27, dict(quiet=QUIET)),
    "owes $7,000 at most": (3, 0, dict(max_debt=7000)),
    "keeps $1,500 back": (3, 0, dict(reserve=1500)),
    "does both": (3, 0, dict(max_debt=7000, reserve=1500)),
    "does both, from 1951": (3, 4, dict(max_debt=7000, reserve=1500)),
    "hires from the third": (4, 0, dict(hands_from=3)),
    "hires, from 1952": (4, 8, dict(hands_from=3)),
    "hires, from 1955": (4, 20, dict(hands_from=3)),
    "no hands, three buildings": (4, 0, dict(most=3)),
    "restocks at three": (5, 0, dict(restock_at=3)),
    "restocks at six": (5, 0, dict(restock_at=6)),
    "restocks at three, from 1954": (5, 16, dict(restock_at=3)),
    "restocks at three, from 1957": (5, 28, dict(restock_at=3)),
    "stands about less": (5, 0, dict(dawdle=.02)),
    "keeps them all": (6, 27, dict(lets_go=False)),
    "keeps them at gas, diners and motels": (6, 27, dict(lets_go=False, quiet=QUIET)),
    "keeps them at the gas stations": (6, 27, dict(lets_go=False, quiet=(1, MOTEL, *QUIET))),
    "takes them back in 1958": (6, 32, dict(lets_go=False)),
    "stays, with the sign": (7, 27, SIGN),
    "stays, no sign, fewer hands": (7, 27, dict(quiet=QUIET)),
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
            keep("road-changes.json", {name: dict(game=n, season=season, was=was, now=now)})
            print(f"game {n + 1} from {season:>2} {name:<38} {was['open']}/{was['boom']}/{was['worth']} -> {now['open']}/{now['boom']}/{now['worth']}", flush=True)


BOOK = ("the base", "one building", "three", "five", "eight", "ten", "eleven", "no gas but the first", "no diner", "no motel", "no garage", "no curios", "no drive-in", "like beside like", "one side filled first", "from the ends of town inward",
        "builds only in spring", "builds only in summer", "builds only in winter", "stops building at the end of 1953", "borrows to $3,000", "borrows to $5,000", "borrows to $8,000", "borrows to $9,000", "borrows to $10,000", "never repays",
        "keeps nothing back", "keeps $500 back", "keeps $2,500 back", "no exit sign", "no exit sign, none at curios, garage or drive-in", "exit sign in 1957", "exit sign in 1958", "one billboard", "three billboards",
        "pulls down to eight after the bypass", "pulls the town down in the last weeks", "sold at the end of 1956", "hands from four", "hands from five", "hands from six", "no hands", "no hand at the gas", "no hand at the diner", "no hand at the motel",
        "no hand at the garage", "no hand at the curios", "no hand at the drive-in", "restocks when empty", "restocks at 1", "restocks at 2", "restocks at 3", "restocks at 8", "none at the garage", "none at curios", "none at the drive-in", "none anywhere",
        "never stands about", "stands about a third of the time", "stands about more than half", "waits at the first gas station")     # the rows of the study that the book prints
HABITS = {k: L.HABITS[k] if k in L.HABITS else {**L.AGAINST[k][0], **L.AGAINST[k][1]} for k in BOOK}


def game(job):
    who, seed, level, base = job
    g, p = A.Road(seed, level), A.Keeper(seed=seed, **{**BASE, **who})
    kept, stood = on(g, p, stop=base)
    f = report.facts(g)
    return *end(g), [pickle.loads(k)[0].worth() for k in kept], stood, f


def habits(runs, *only):
    names = [h for h in HABITS if not only or h in only]
    with pool() as p:
        for h in names:
            row = {}
            for level, name in enumerate(A.LEVELS):
                got = p.map(game, [(HABITS[h], 301 + s, level, h == "the base") for s in range(runs)], 3)
                row[name] = middle(got)
                row[name]["stood"] = round(100 * statistics.mean(v[4] for v in got))
                row[name]["till"] = sum(v[5]["full"] > 0 for v in got)         # towns whose till would not hold it all
                if h == "the base":                # what it was worth as each season began, closed ones left out
                    still = [v for v in got if v[0]]
                    row[name]["seasons"] = [round(statistics.median(w)) for w in zip(*(v[3] for v in still))]
                    row[name]["ended"] = round(statistics.median(v[1] for v in still))
                    row[name]["took"] = [round(statistics.median(w)) for w in zip(*(v[5]["takings"] for v in still))]
                    row[name]["filled"] = round(statistics.median(sorted(b["built"] for b in v[5]["buildings"])[-1] for v in still))
            keep("road-habits.json", {h: row})
            print(f"{h:<52}" + "  ".join(f"{k} {v['open']:>3}/{v['boom']:>3}/{v['worth']:>6}" for k, v in row.items()), flush=True)


if __name__ == "__main__":
    what, n = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else dict(chances=60, changes=200, habits=100)[sys.argv[1]]
    dict(chances=chances, changes=changes, habits=habits)[what](n, *sys.argv[3:])
