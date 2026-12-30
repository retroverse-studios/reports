"""What the simulated games of Island can teach: the numbers for the book Eight Islands.

    python3 tools/isle_course.py chances [N]   each of the eight, played on N times (60) from the start of every
                                               season. Writes build/isle-chances.json
    python3 tools/isle_course.py changes [N]   one thing changed in each of the eight, N times (200).
                                               Writes build/isle-changes.json
    python3 tools/isle_course.py habits [N]    one habit at a time, N games on every level (100).
                                               Writes build/isle-habits.json
    python3 tools/isle_course.py rare [N]      the high tax by the mood and the stores, and by the mood alone,
                                               N games on every level (1000; the slow ones in the book are 500),
                                               for how often an island is lost. Writes build/isle-rare.json

After N, the numbers of games (from 1) or the names of habits do only those,
and leave the rest of the file as it is.

**The chances.** Each game in tools/isles.py is played again exactly as before
and stopped at the start of every season. From there the same governor finishes
it many times, with fresh dice. How many are still governed at the end of 1729,
and what the middle one is worth, say where the island was heading. The one who
resigned plays on here as if he had not.

**The changes.** From one season of a game its governor goes on in another way,
and the game is finished many times, beside the same number with nothing
changed.

**The habits.** The good governor is the one of the first game: every kind of
building, the high tax at a mood of 80 with six weeks' food, hands only far
from the middle, food built early. The same islands again with one habit
changed. All of it is quick with PyPy. WORKERS is how many games are played at
once (1).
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
import isles as A                                                       # noqa: E402
from isles import BOAT, CLINIC, F, FARM, HOUSES, PLAN, WALL, WELL, WORKSHOP, report     # noqa: E402

BUILD = os.path.join(HERE, "..", "build")


class Governor(A.Keeper):
    """The player of tools/isles.py, who can also be told which kinds he leaves broken."""

    def __init__(self, leaves=(), **k):
        super().__init__(**k)
        self.leaves, self.stood = leaves, 0

    def mends_it(self, g, sq):
        return g.kind[sq] not in self.leaves and super().mends_it(g, sq)


def on(g, p, held=True, first=True, stop=False):
    """Play to the end, as run() in isles.py does. stop: hand back at the start of every season. Counts the time he stood about."""
    kept, season, ticks = [], -1, 0
    while not g.over:
        if stop and g.season != season:
            season = g.season
            kept.append(pickle.dumps((g, p, held, first)))
        ticks += 1
        if g.busy:
            held = False
            g.step()
            continue
        p.stood += p.rest > 0
        keys = "" if held or p.rest or g.season >= p.stops or g.work_here() is not None else p.visit(g)
        if g.over:
            break
        stick, fire = (F.NONE, False) if keys or first else p.act(g)
        held, first = bool(keys) or fire or first, False
        g.step(stick, fire)
    return kept, p.stood / max(1, ticks)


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
    with open(os.path.join(BUILD, "isles.json")) as f:
        link, _, seed = json.load(f)["samples"][n]
    g = report.Recorded(seed, level)
    kept, _ = on(g, Governor(seed=seed, **who), stop=True)
    assert report.pack(report.facts(g)) == link, f"game {n + 1} did not go the same way twice"
    return kept


def end(g):
    return g.over == "survived", g.worth(), g.rank() == 4, g.people, len(g.notes.hungry), g.wrecks, g.over == "sent home"


def finish(job):
    frozen, seed, n, change = job
    g, was, held, first = pickle.loads(frozen)
    r = random.Random(seed)
    g.rand = r.randrange(1, 65536)
    p = Governor(seed=seed, **{**A.SAMPLES[n][2], "resign": None, **(change or {})})
    p.fed_at = was.fed_at                   # when he last built for food
    on(g, p, held, first)
    return end(g)


def middle(games):
    """How many of 100 were governed to the end, how many were a FREE PORT, the middle worth, and a quarter of the way in from each end."""
    w, n = sorted(v[1] for v in games), len(games)
    mid = lambda k: round(statistics.median(v[k] for v in games))                                          # noqa: E731
    return dict(open=round(100 * sum(v[0] for v in games) / n), port=round(100 * sum(v[2] for v in games) / n), worth=mid(1), low=w[n // 4], high=w[-1 - n // 4], people=mid(3), hungry=mid(4), broke=mid(5), home=round(100 * sum(v[6] for v in games) / n), games=n)


def chances(runs, *only):
    which = [int(n) - 1 for n in only] or range(8)
    with pool() as p:
        for n in which:
            kept = moments(n)
            real = [pickle.loads(k)[0].worth() for k in kept]
            got = p.map(finish, [(k, 1000 * i + r, n, None) for i, k in enumerate(kept) for r in range(runs)], 4)
            line = [middle(got[i * runs:(i + 1) * runs]) for i in range(len(kept))]
            keep("isle-chances.json", {str(n): dict(name=A.SAMPLES[n][0], real=real, line=line)})
            print(f"{n + 1} {A.SAMPLES[n][0]}: " + " ".join(f"{v['open']}/{v['worth']}" for v in line), flush=True)


FEWER = lambda n: [(sq, k) for i, (sq, k) in enumerate(PLAN) if k != HOUSES or sum(q == HOUSES for _, q in PLAN[:i]) < n]        # noqa: E731
BY_MOOD, BOTH = ("band", 80, 50, 1), WELL["tax"]                         # by the mood alone, and by the mood and the stores
CHANGES = {        # name: (game from 0, from which season, what is different from there on)
    "no workshops": (0, 0, dict(without=(WORKSHOP,))),
    "eighteen buildings": (0, 0, dict(most=18)),
    "hands everywhere": (0, 0, dict(posts=None)),
    "no clinic": (0, 0, dict(without=(CLINIC,))),
    "by the mood, from the start": (1, 0, dict(tax=BOTH)),
    "by the mood, from 1721": (1, 4, dict(tax=BOTH)),
    "by the mood, from summer 1721": (1, 5, dict(tax=BOTH)),
    "fair, from 1721": (1, 4, dict(tax=2)),
    "owes $6,000 at most": (2, 0, dict(debt=6000)),
    "keeps $300 back": (2, 0, dict(keep=300)),
    "does both": (2, 0, dict(debt=6000, keep=300)),
    "does both, from 1722": (2, 8, dict(debt=6000, keep=300)),
    "high when content": (3, 0, dict(tax=BOTH)),
    "high when content, from 1723": (3, 12, dict(tax=BOTH)),
    "high when content, from 1726": (3, 24, dict(tax=BOTH)),
    "low for good": (3, 0, dict(tax=1)),
    "all seven blocks": (4, 0, dict(layout=PLAN)),
    "all seven blocks, from 1723": (4, 12, dict(layout=PLAN)),
    "all seven blocks, from 1725": (4, 20, dict(layout=PLAN)),
    "two blocks more": (4, 0, dict(layout=FEWER(4))),
    "mends everything": (5, 0, dict(mend="all")),
    "mends everything, from 1723": (5, 12, dict(mend="all")),
    "mends everything, from 1726": (5, 24, dict(mend="all")),
    "mends all but the houses": (5, 0, dict(mend="no houses")),
    "stays": (6, 23, dict()),
    "stays, hands in his lap": (6, 23, dict(stops=24)),
    "stays, builds in the lean years": (6, 23, dict(pause=None)),
    "boats too": (7, 0, dict(without=())),
    "boats too, from 1723": (7, 12, dict(without=())),
    "boats too, from 1726": (7, 24, dict(without=())),
    "no boats, more farms": (7, 0, dict(larder=250)),
}


def changes(runs, *only):
    with pool() as p:
        games, plain = {}, {}
        for name, (n, season, how) in CHANGES.items():
            if only and str(n + 1) not in only:
                continue
            games[n] = games.get(n) or moments(n)
            rate = lambda c: middle(p.map(finish, [(games[n][season], 5000 + k, n, c) for k in range(runs)], 4))       # noqa: E731
            if (n, season) not in plain:
                plain[n, season] = rate(None)
            was, now = plain[n, season], rate(how)
            keep("isle-changes.json", {name: dict(game=n, season=season, was=was, now=now)})
            print(f"game {n + 1} from {season:>2} {name:<34} {was['open']}/{was['port']}/{was['worth']}/{was['people']}p -> {now['open']}/{now['port']}/{now['worth']}/{now['people']}p", flush=True)


NO_WALLS = [(sq, k) for sq, k in PLAN if k != WALL]
HABITS = {
    "the base": {},
    # the tax
    "no tax": dict(tax=0), "low": dict(tax=1), "fair": dict(tax=2), "high": dict(tax=3), "by the mood alone": dict(tax=BY_MOOD), "high from 90": dict(tax=("food", 90, 50, 1)), "high from 70": dict(tax=("food", 70, 50, 1)), "high from 60": dict(tax=("food", 60, 50, 1)),
    "fair and high by turns": dict(tax=("turns", (2, 3))), "low under 65": dict(tax=("food", 80, 65, 1)),
    # how many buildings, and which
    "eight": dict(most=8), "twelve": dict(most=12), "eighteen": dict(most=18), "twenty-four": dict(most=24),
    "two more blocks": dict(layout=FEWER(2)), "four more blocks": dict(layout=FEWER(4)),
    "no farms": dict(without=(FARM,)), "no boats": dict(without=(BOAT,)), "two boats": dict(layout=[(sq, k) for sq, k in PLAN if k != BOAT or sq in (17, 12)]), "no workshops": dict(without=(WORKSHOP,)), "six workshops": dict(layout=[(sq, WORKSHOP if sq in (25, 4, 27) else k) for sq, k in PLAN]),
    "no clinic": dict(without=(CLINIC,)), "no walls": dict(without=(WALL,)), "no clinic or walls": dict(without=(CLINIC, WALL)), "boats where the walls were": dict(layout=[(sq, BOAT if k == WALL else k) for sq, k in PLAN]),
    # when
    "clinic first in 1722": dict(layout=[(27, CLINIC)] + PLAN), "walls first in 1721": dict(layout=[(18, WALL), (6, WALL), (24, WALL), (0, WALL)] + PLAN), "workshops first": dict(layout=[p for p in PLAN if p[1] == WORKSHOP] + [p for p in PLAN if p[1] != WORKSHOP]),
    "nothing in the first year": dict(idle=4), "nothing after 1723": dict(last=15), "nothing after 1725": dict(last=23), "builds in the lean years": dict(pause=None),
    # the stores
    "stores: nearly out": dict(larder=0), "stores: 30": dict(larder=30), "stores: 120": dict(larder=120), "stores: 250": dict(larder=250),
    # the loan
    "never borrows": dict(debt=0), "borrows to $4,500": dict(debt=4500), "borrows to $8,000": dict(debt=8000), "borrows all there is": dict(debt=99999, keep=0), "never repays": dict(repays=False), "keeps nothing back": dict(keep=0), "keeps $1,500 back": dict(keep=1500),
    # hands
    "no hands": dict(hire=False), "hands everywhere": dict(posts=None), "hands near by only": dict(posts="near"), "three hands": dict(team=3), "hands from 1724": dict(hire_from=16), "hands let go for the winter": dict(winter=True), "hands do it all": dict(posts=None, gather=False),
    # mending
    "never mends": dict(mend="none"), "leaves houses": dict(leaves=(HOUSES,)), "leaves walls": dict(leaves=(WALL,)), "leaves boats": dict(leaves=(BOAT,)),
    # the end, and his legs
    "resigns in 1725": dict(resign=23), "feet up in 1729": dict(stops=36), "never stands about": dict(dawdle=0), "stands about more": dict(dawdle=.1), "slow": dict(dawdle=.25), "slow, no hands": dict(dawdle=.25, hire=False), "slow, hands everywhere": dict(dawdle=.25, posts=None),
}


def game(job):
    who, seed, level, base = job
    g = report.Recorded(seed, level)
    kept, stood = on(g, Governor(seed=seed, **{**WELL, **who}), stop=base)
    return *end(g), [pickle.loads(k)[0].worth() for k in kept], stood, report.facts(g)


def habits(runs, *only):
    names = [h for h in HABITS if not only or h in only]
    with pool() as p:
        for h in names:
            row = {}
            for level, name in enumerate(A.LEVELS):
                got = p.map(game, [(HABITS[h], 301 + s, level, h == "the base") for s in range(runs)], 3)
                row[name] = middle(got)
                row[name]["stood"] = round(100 * statistics.mean(v[8] for v in got))
                if h == "the base":                # as each season began
                    still = [v for v in got if v[0]]
                    row[name]["seasons"] = [round(statistics.median(w)) for w in zip(*(v[7] for v in still))]
                    row[name]["ended"] = round(statistics.median(v[1] for v in still))
                    row[name]["count"] = [round(statistics.median(sum(b["built"] <= s for b in v[9]["buildings"]) for v in still)) for s in range(F.SEASONS)]
                    for i, k in enumerate(("people", "food", "mood")):
                        row[name][k + "s"] = [round(statistics.median(e[i] for e in w)) for w in zip(*(v[9]["ends"] for v in still))]
                    row[name]["taxes"] = round(statistics.median(sum(v[9]["takings"]) - v[9]["shops"] for v in still))
                    row[name]["shops"] = round(statistics.median(v[9]["shops"] for v in still))
                    row[name]["high"] = round(statistics.median(sum(r == 3 for r in v[9]["rates"]) for v in still))
            keep("isle-habits.json", {h: row})
            print(f"{h:<30}" + "  ".join(f"{k} {v['open']:>3}/{v['port']:>3}/{v['worth']:>6}/{v['people']}p" for k, v in row.items()), flush=True)


RARE = {"both": {}, "mood": dict(tax=BY_MOOD), "both, slow": dict(dawdle=.25), "mood, slow": dict(dawdle=.25, tax=BY_MOOD),
        "both, slow, food late": dict(dawdle=.25, larder=0), "mood, slow, food late": dict(dawdle=.25, larder=0, tax=BY_MOOD), "both, very slow": dict(dawdle=.6), "mood, very slow": dict(dawdle=.6, tax=BY_MOOD)}


def rare(runs, *only):
    with pool() as p:
        for h in [h for h in RARE if not only or h in only]:
            row = {}
            for level, name in enumerate(A.LEVELS):
                got = p.map(game, [(RARE[h], 2001 + s, level, False) for s in range(runs)], 10)
                row[name] = dict(middle(got), lost=sum(not v[0] for v in got), sent=sum(v[6] for v in got))
            keep("isle-rare.json", {h: row})
            print(f"{h:<26}" + "  ".join(f"{k} lost {v['lost']} of {v['games']} (sent home {v['sent']}) {v['worth']}" for k, v in row.items()), flush=True)


if __name__ == "__main__":
    what, n = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else dict(chances=60, changes=200, habits=100, rare=1000)[sys.argv[1]]
    dict(chances=chances, changes=changes, habits=habits, rare=rare)[what](n, *sys.argv[3:])
