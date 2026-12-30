"""What the simulated games of Airfield can teach: the numbers for the book Eight Fields.

    python3 tools/field_study.py chances [N]   each of the eight, played on N times (40) from the start of every
                                               season. Writes build/field-chances.json
    python3 tools/field_study.py changes [N]   one thing changed in each of the eight, N times (200).
                                               Writes build/field-changes.json
    python3 tools/field_study.py habits [N]    one habit at a time, N games on normal (100) and half as many on easy
                                               and on hard. Writes build/field-habits.json

After N, the numbers of games (from 1) or the names of habits do only those,
and leave the rest of the file as it is.

**The chances.** Each game in tools/fields.py is played again exactly as before
and stopped at the start of every season. From there the same player finishes
it many times, with fresh dice. How many stay open to the end of 1955, and what
the middle one is worth, say where the field was heading. The one that was sold
is played on here as if it had not been.

**The changes.** From one season of a game its player goes on in another way,
and the game is finished many times, beside the same number with nothing
changed.

**The habits.** One player, the careful one, plays many games. Then it plays
the same ones again with one habit changed. It walks, and opens the shed only
where a person could.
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
import fields as A                                  # noqa: E402
from fields import F, H, P, R, T, WELL, plans, report    # noqa: E402

BUILD = os.path.join(HERE, "..", "build")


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
    return multiprocessing.get_context("fork").Pool(int(os.environ.get("WORKERS", 4)))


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
    with open(os.path.join(BUILD, "fields.json")) as f:
        link, _, seed = json.load(f)["samples"][n]
    g, p = report.Recorded(plans.seed_of(seed), level), plans.Plan(seed=seed, **who)
    kept = on(g, p, True)
    assert report.pack(report.facts(g)) == link, f"game {n + 1} did not go the same way twice"
    return kept


def end(g):
    return g.over == "survived", g.worth(), g.rank() == 4


def to_build(g, plan):
    """What is left of a list of things to build, on a field that has some of them."""
    has, left = {P: g.places - F.START_PLACES, H: g.hangars, T: g.tank, R: g.runway}, []
    for what in plan:
        if has[what] > 0:
            has[what] -= 1
        else:
            left.append(what)
    return left


def finish(job):
    frozen, seed, change = job
    g, p = pickle.loads(frozen)
    r = random.Random(seed)
    g.rand, p.rnd, p.sell_when = r.randrange(1, 65536), random.Random(seed), None
    if change:
        assert all(k == "build" or hasattr(p, k) for k in change), change
        vars(p).update({k: v for k, v in change.items() if k != "build"})
        if "build" in change:
            p.plan = to_build(g, change["build"])
    on(g, p)
    return end(g)


def middle(games):
    """How many of 100 stayed open, how many were AIRPORT, the middle worth, and a quarter of the way in from each end."""
    w, n = sorted(v[1] for v in games), len(games)
    return dict(open=round(100 * sum(v[0] for v in games) / n), airport=round(100 * sum(v[2] for v in games) / n), worth=round(statistics.median(w)), low=w[n // 4], high=w[-1 - n // 4], games=n)


def chances(runs, *only):
    which = [int(n) - 1 for n in only] or range(8)
    with pool() as p:
        for n in which:
            kept = moments(n)
            real = [pickle.loads(k)[0].worth() for k in kept]
            got = p.map(finish, [(k, 1000 * i + r, None) for i, k in enumerate(kept) for r in range(runs)], 4)
            line = [middle(got[i * runs:(i + 1) * runs]) for i in range(len(kept))]
            keep("field-chances.json", {str(n): dict(name=A.SAMPLES[n][0], real=real, line=line)})
            print(f"{n + 1} {A.SAMPLES[n][0]}: " + " ".join(f"{v['open']}/{v['worth']}" for v in line), flush=True)


FULL = WELL["build"]
P4 = [P] * 4
CHANGES = {        # name: (game from 0, from which season, what is different from there on)
    "never paves": (0, 0, dict(build=P4 + [T, R, H, H])),
    "never makes the runway longer": (0, 0, dict(build=P4 + [T])),
    "a hangar over every place": (0, 0, dict(build=P4 + [T, R, R] + [H] * 6)),
    "hires a hand": (1, 0, dict(hand=4)),
    "hires a hand, from 1948": (1, 8, dict(hand=4)),
    "hires a hand, from 1951": (1, 20, dict(hand=4)),
    "owes $6,000 at most": (2, 0, dict(debt=6000, keep=1.0)),
    "keeps a season's bills": (2, 0, dict(keep=1.0)),
    "waits with the paving": (2, 10, dict(keep=1.0)),
    "mows in time": (3, 0, dict(mow_at=60)),
    "mows in time, from 1949": (3, 12, dict(mow_at=60)),
    "mows in time, from 1951": (3, 20, dict(mow_at=60)),
    "places first": (4, 0, dict(build=P4 + [T, R, H, H])),
    "places first, and paves": (4, 0, dict(build=FULL)),
    "places next, from 1947": (4, 4, dict(keep=0.5)),
    "never builds the runway": (4, 0, dict(build=P4 + [T, H, H])),
    "orders in time": (5, 0, dict(fuel_at=.75)),
    "orders in time, from 1948": (5, 8, dict(fuel_at=.75)),
    "orders in time, from 1950": (5, 16, dict(fuel_at=.75)),
    "orders at a quarter": (5, 0, dict(fuel_at=.25)),
    "builds from 1947": (7, 4, dict(build=FULL, debt=6000)),
    "builds from 1949": (7, 12, dict(build=FULL, debt=6000)),
    "builds from 1951": (7, 20, dict(build=FULL, debt=6000)),
    "builds from 1947, no loan": (7, 4, dict(build=FULL)),
    "two more places, 1947": (7, 4, dict(build=[P, P])),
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
            keep("field-changes.json", {name: dict(game=n, season=season, was=was, now=now)})
            print(f"game {n + 1} from {season:>2} {name:<34} {was['open']}/{was['airport']}/{was['worth']} -> {now['open']}/{now['airport']}/{now['worth']}", flush=True)


HABITS = {
    "the careful player": {},
    # what he builds
    "builds nothing": dict(build=[]), "two more places": dict(build=[P, P, T, R, R, H, H]), "only places": dict(build=P4), "never a bigger tank": dict(build=P4 + [R, R, H, H]), "the biggest tank": dict(build=P4 + [T, R, R, H, H, T]), "never a longer runway": dict(build=P4 + [T]), "never paves": dict(build=P4 + [T, R, H, H]),
    "no hangars": dict(build=P4 + [T, R, R]), "one hangar": dict(build=P4 + [T, R, R, H]), "three hangars": dict(build=P4 + [T, R, R] + [H] * 3), "four hangars": dict(build=P4 + [T, R, R] + [H] * 4), "six hangars": dict(build=P4 + [T, R, R] + [H] * 6),
    # in which order
    "the runway first": dict(build=[R] + P4 + [T, R, H, H]), "the tank first": dict(build=[T] + P4 + [R, R, H, H]), "hangars first": dict(build=[H, H] + P4 + [T, R, R]), "hangars before paving": dict(build=P4 + [T, R, H, H, R]), "two places, tank, runway, two places": dict(build=[P, P, T, R, P, P, R, H, H]), "the runway before the tank": dict(build=P4 + [R, T, R, H, H]),
    # when
    "stops building in 1948": dict(stop=8), "stops building in 1949": dict(stop=12), "stops building in 1950": dict(stop=16), "stops building in 1951": dict(stop=20),
    # the loan
    "takes no new loan": dict(debt=0), "owes $4,500 at most": dict(debt=4500), "owes $7,500 at most": dict(debt=7500), "owes $9,000 at most": dict(debt=9000), "borrows to the limit": dict(debt=12000), "borrows to the limit, keeps nothing": dict(debt=12000, keep=0), "never repays": dict(repays=False), "keeps nothing back": dict(keep=0), "keeps two seasons' bills": dict(keep=2),
    # stores
    "fuel at nine-tenths": dict(fuel_at=.9), "fuel at half": dict(fuel_at=.5), "fuel at a quarter": dict(fuel_at=.25), "fuel at an eighth": dict(fuel_at=.125), "parts when there are none": dict(parts_at=0), "parts at two": dict(parts_at=2), "parts at four": dict(parts_at=4), "never mends": dict(mends=False),
    # the grass
    "mows at 40": dict(mow_at=40), "mows at 80": dict(mow_at=80), "mows at 110": dict(mow_at=110), "mows at 140": dict(mow_at=140), "never mows": dict(mows=False),
    # the hand
    "no hand": dict(hand=99), "the hand from the first day": dict(hand=2), "the hand at six places": dict(hand=6), "the hand all year": dict(months=(0, 1, 2, 3)), "the hand in spring and summer": dict(months=(0, 1)), "the hand in summer": dict(months=(1,)), "no hand after 1950": dict(hand_until=20),
    # standing about
    "stands about a little": dict(slow=.03), "stands about a lot": dict(slow=.1), "stands about most of the time": dict(slow=.25),
    # the manual, as it was
    "the manual as it was": dict(build=plans.PLAN, stop=18, fuel_at=.5, hand=4, months=(0, 1, 2), mow_at=80),
}


def game(job):
    who, seed, level = job
    g, p = F.Field(plans.seed_of(seed), level), plans.Plan(seed=seed, **{**WELL, **who})
    kept = on(g, p, True)
    return *end(g), [pickle.loads(k)[0].worth() for k in kept] if not who else [], g.lost, g.away


def habits(runs, *only):
    names = [h for h in HABITS if not only or h in only]
    with pool() as p:
        for h in names:
            row = {}
            for level, name in enumerate(A.LEVELS):
                got = p.map(game, [(HABITS[h], 9000 + s, level) for s in range(runs if level == 1 else runs // 2)], 3)
                row[name] = dict(middle(got), lost=round(statistics.mean(v[4] for v in got), 1), away=round(statistics.mean(v[5] for v in got), 1))
                if h == "the careful player":       # what it was worth as each season began, closed ones left out
                    row[name]["seasons"] = [round(statistics.median(w)) for w in zip(*(v[3] for v in got if v[0]))]
                    row[name]["ended"] = round(statistics.median(v[1] for v in got if v[0]))
            keep("field-habits.json", {h: row})
            print(f"{h:<38}" + "  ".join(f"{k} {v['open']:>3}/{v['airport']:>3}/{v['worth']:>6}/{v['lost']}" for k, v in row.items()), flush=True)


if __name__ == "__main__":
    what, n = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else dict(chances=40, changes=200, habits=100)[sys.argv[1]]
    dict(chances=chances, changes=changes, habits=habits)[what](n, *sys.argv[3:])
