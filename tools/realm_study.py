"""What the simulated games of Stake & Claim can teach: the numbers for the book about them.

    python3 tools/realm_study.py chances [N]   each of the eight, played on N times (100) from every turn.
                                               Writes build/realm-chances.json
    python3 tools/realm_study.py changes [N]   one thing changed in each of the eight, N times (400).
                                               Writes build/realm-changes.json
    python3 tools/realm_study.py habits [N]    one habit at a time, N times (2) on each of the 32 lands, a side each.
                                               Writes build/realm-habits.json
    python3 tools/realm_study.py rivals [N]    some of the habits against the cartridge's own rival, N times (6) on
                                               each land. Writes build/realm-rivals.json

After N, the numbers of games (from 1) or the names of habits do only those,
and leave the rest of the file as it is.

**The chances.** Each game in tools/realms.py is played again exactly as
before and stopped at the start of every one of red's turns. From there the
same two players finish it many times, with fresh dice. How often red wins is
its chance at that turn.

**The changes.** One turn of a game is played another way, or a player goes on
in another way from there, and the game is finished many times, beside the
same number with nothing changed.

**The habits.** Two players of the same kind meet on a land of the game's,
twice, a side each. One has one habit changed. If the habit is worth nothing
it wins 50 games in 100. The three kinds are the stake-and-claim repo's:
shrewd (steady), sharp (guards its home and saves for the other's) and rusher
(goes for the other side of the land).
"""
import fcntl
import json
import multiprocessing
import os
import pickle
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import realms as R                      # noqa: E402
from realms import M, report, rivals    # noqa: E402

BUILD = os.path.join(HERE, "..", "build")
KINDS = ("shrewd", "sharp", "rusher")
CLAIM, FARM, MINE, FORT, ATTACK, PASS, LOOK = M.CLAIM, M.BUILD_FARM, M.BUILD_MINE, M.BUILD_FORT, M.ATTACK, M.PASS, M.EXPLORE


def pool():
    os.nice(10)                             # gives way to whatever else the computer is doing
    return multiprocessing.get_context("fork").Pool(int(os.environ.get("WORKERS", max(2, min(6, (os.cpu_count() or 2) - 2)))))


def keep(name, new):
    """What was worked out, into its file beside what was there. Two runs at once do not lose each other's."""
    path = os.path.join(BUILD, name)
    with open(path + ".lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        old = json.load(open(path)) if os.path.exists(path) else {}
        old.update(new)
        with open(path, "w") as f:
            json.dump(old, f)


# ---------------------------------------------------------------- the eight, turn by turn
def told():
    with open(os.path.join(BUILD, "realms.json")) as f:
        return json.load(f)["samples"]


def moments(job):
    """A simulated game at the start of every turn of either player, {(turn, player): frozen}."""
    number, level, code = job
    g, who, rnd, dice, level, land, clear = R.begin(number, level)
    kept, fresh = {}, True
    while g.winner is None:
        if fresh:
            kept[g.turn, g.player] = pickle.dumps((g, who, level))
        m = R.move(g, who, rnd, dice, level)
        fresh = m[0] != LOOK
        g.play(m)
    assert report.pack(level, land, clear, g.log) == code, "the game did not go the same way twice"
    return kept


def finish(job):
    """Play on from a frozen moment: red's part of the win, 1, 0 or a half. change is (what kind, ...), or None."""
    frozen, seed, change = job
    g, who, level = pickle.loads(frozen)
    rnd = random.Random(seed)
    dice = R.rival.Dice(rnd.randrange(1, 256), rnd.randrange(256))
    g.orders = {}
    if change:
        name, really = change
        CHANGES[name][4 if really else 3](g, who)
    while g.winner is None:
        told = g.orders.get(g.player)
        g.play(told.pop(0) if told and told[0] in g.moves(g.player) else R.move(g, who, rnd, dice, level))
    return (.5, 1, 0)[g.winner]


def chances(runs, *only):
    which = [int(n) - 1 for n in only] or range(8)
    with pool() as p:
        games = p.map(moments, [(told()[n][1]["number"], told()[n][1]["level"], told()[n][0]) for n in which], 1)
        for n, kept in zip(which, games):
            turns = [t for t, player in kept if player == 1]
            won = p.map(finish, [(kept[t, 1], 1000 * t + k, None) for t in turns for k in range(runs)], 10)
            line = [(t, sum(won[i * runs:(i + 1) * runs]) / runs) for i, t in enumerate(turns)]
            keep("realm-chances.json", {str(n): dict(name=R.SAMPLES[n][0], runs=runs, line=line)})
            print(f"{n + 1} {R.SAMPLES[n][0]:<26} won by {'red blue'.split()[told()[n][1]['winner']]:<5}" + " ".join(f"{100 * v:.0f}" for _, v in line), flush=True)


# ---------------------------------------------------------------- one thing changed
def do(action, name=None):
    """The player whose turn it is does this instead."""
    def change(g, who):
        x, y = ("ABCDEFGH".index(name[0]), int(name[1]) - 1) if name else (0, 0)
        assert (action, x, y) in g.moves(g.player), (action, name, g.turn)
        g.play((action, x, y))
    return change


def style(p, kind=None, slips=None):
    """A player goes on in another way."""
    def change(g, who):
        who[p] = (kind or who[p][0], who[p][1] if slips is None else slips)
    return change


def orders(p, *moves):
    """A player does these, each as soon as it can be done, and goes on in its own way between them and after."""
    def change(g, who):
        g.orders = {p: [(a, "ABCDEFGH".index(at[0]), int(at[1]) - 1) for a, at in moves]}
    return change


CHANGES = {        # name: (game from 0, turn, whose turn, how, and for one move, what was really played)
    "red walks to the other home": (0, 15, 1, orders(1, (CLAIM, "E1"), (CLAIM, "F1"), (CLAIM, "G1"), (ATTACK, "H1")), do(CLAIM, "A1")),
    "red shuts its own door": (0, 15, 1, orders(1, (CLAIM, "B6"), (FORT, "B6")), do(CLAIM, "A1")),
    "red goes back for A5": (1, 33, 1, do(ATTACK, "A5"), do(CLAIM, "F1")),
    "blue shuts the road at F1": (1, 31, 2, orders(2, (CLAIM, "F1")), do(CLAIM, "E2")),
    "red takes the home": (2, 30, 1, do(ATTACK, "H1"), do(ATTACK, "A4")),
    "red misses nothing": (2, 1, 1, style(1, None, 0)),
    "blue does nothing at the end": (3, 40, 2, do(PASS), do(MINE, "C2")),
    "red takes the home early": (4, 15, 1, do(ATTACK, "H1"), do(CLAIM, "G2")),
    "red puts a fort across the corner": (4, 16, 1, orders(1, (CLAIM, "B5"), (FORT, "B5")), do(ATTACK, "G1")),
    "red uses every turn": (5, 1, 1, style(1, None, 0)),
    "red plays to a plan, from 10": (5, 10, 1, style(1, "shrewd", .1)),
    "red plays to a plan, from 20": (5, 20, 1, style(1, "shrewd", .1)),
    "blue claims before its fort": (6, 2, 2, do(CLAIM, "G2"), do(FORT, "G1")),
    "blue misses nothing": (6, 1, 2, style(2, None, 0)),
    "blue misses nothing, from 31": (6, 31, 2, style(2, None, 0), do(PASS)),
    "blue shuts the middle": (7, 15, 2, do(CLAIM, "C3"), do(ATTACK, "B2")),
}


def changes(runs, *only):
    with pool() as p:
        games, plain = {}, {}
        for name, (n, turn, player, *how) in CHANGES.items():
            if only and str(n + 1) not in only:
                continue
            if n not in games:
                link, f = told()[n]
                games[n] = moments((f["number"], f["level"], link))
            frozen = games[n][turn, player]
            rate = lambda c: sum(p.map(finish, [(frozen, 5000 + k, c) for k in range(runs)], 5)) / runs   # noqa: E731
            # Beside one move played otherwise, the move that was really played. Beside a player going on in another way, no change
            at = (n, turn, player, len(how))
            if at not in plain:
                plain[at] = rate((name, True) if len(how) > 1 else None)
            now = rate((name, False))
            keep("realm-changes.json", {name: dict(game=n, turn=turn, player=player, runs=runs, was=plain[at], now=now)})
            print(f"game {n + 1}, turn {turn:>2} {'red blue'.split()[player - 1]:<5}{name:<62} red {100 * plain[at]:.0f} -> {100 * now:.0f}", flush=True)


# ---------------------------------------------------------------- one habit at a time
def home_side(g, p, x, y):
    return (x, y) in M.beside(*g.homes[p])


def far(g, p, x, y):
    ex, ey = g.homes[3 - p]
    return abs(x - ex) + abs(y - ey)


def guarded(g, p):
    return any(g.owner[y][x] == p and g.building[y][x] == M.FORT for x, y in M.beside(*g.homes[p]))


def corner(g, p):
    """The square across the corner from a player's home. It touches both squares beside the home."""
    hx, hy = g.homes[p]
    return hx + (1 if hx == 0 else -1), hy + (1 if hy == 0 else -1)


def cornered(g, p, m, s, turn):
    """A claim on that square and then a fort, from this turn on."""
    x, y = corner(g, p)
    if g.turn < turn or (g.owner[y][x] == p and g.building[y][x] == M.FORT):
        return s
    return 95 if m == (CLAIM, x, y) or m == (FORT, x, y) else NO if m[0] in (FARM, MINE) and m[1:] == (x, y) else s


def rival_near(g, p, steps):
    hx, hy = g.homes[p]
    return any(g.owner[y][x] == 3 - p and abs(x - hx) + abs(y - hy) <= steps for y in range(M.H) for x in range(M.W) if g.seen[p][y][x])


def poor(g, m):
    a, x, y = m
    return a in (FARM, MINE) and g.land[y][x] != (M.PLAIN if a == FARM else M.HILL)


def built(g, p, what):
    return sum(g.owner[y][x] == p and g.building[y][x] == what for y in range(M.H) for x in range(M.W))


NO = -999
# Each is a rule (game, player, move, its score) -> a new score. A score of 0 or less is never done.
HABITS = {
    "no habit": lambda g, p, m, s: s,
    # looking
    "never looks round": lambda g, p, m, s: NO if m[0] == LOOK else s,
    "stops looking after turn 5": lambda g, p, m, s: NO if m[0] == LOOK and g.turn > 5 else s,
    # forts
    "no forts": lambda g, p, m, s: NO if m[0] == FORT else s,
    "a fort by the home by turn 5": lambda g, p, m, s: 90 if m[0] == FORT and home_side(g, p, *m[1:]) and g.turn >= 4 and not guarded(g, p) else s,
    "a fort by the home by turn 10": lambda g, p, m, s: 90 if m[0] == FORT and home_side(g, p, *m[1:]) and g.turn >= 9 and not guarded(g, p) else s,
    "a fort by the home when the rival is 3 squares off": lambda g, p, m, s: 90 if m[0] == FORT and home_side(g, p, *m[1:]) and not guarded(g, p) and rival_near(g, p, 3) else s,
    "a fort across the corner from the home, from turn 5": lambda g, p, m, s: cornered(g, p, m, s, 5),
    "a fort across the corner from the home, from turn 10": lambda g, p, m, s: cornered(g, p, m, s, 10),
    "a fort across the corner from the home, from turn 15": lambda g, p, m, s: cornered(g, p, m, s, 15),
    "a fort across the corner from the home, when the rival is 4 squares off": lambda g, p, m, s: cornered(g, p, m, s, 0 if rival_near(g, p, 4) else 99),
    "forts all along the border": lambda g, p, m, s: 60 if m[0] == FORT and rivals.sees_enemy_beside(g, p, *m[1:]) else s,
    "keeps a square by the home bare": lambda g, p, m, s: NO if m[0] in (FARM, MINE) and home_side(g, p, *m[1:]) else s,
    # building
    "farms on plain and mines on hills only": lambda g, p, m, s: NO if poor(g, m) else s,
    "no farms": lambda g, p, m, s: NO if m[0] == FARM else s,
    "no more than 2 farms": lambda g, p, m, s: NO if m[0] == FARM and built(g, p, M.FARM) >= 2 else s,
    "no more than 4 farms": lambda g, p, m, s: NO if m[0] == FARM and built(g, p, M.FARM) >= 4 else s,
    "no mines": lambda g, p, m, s: NO if m[0] == MINE else s,
    "no more than 2 mines": lambda g, p, m, s: NO if m[0] == MINE and built(g, p, M.MINE) >= 2 else s,
    "mines before farms": lambda g, p, m, s: s + 6 if m[0] == MINE else s,
    "builds nothing before 6 squares": lambda g, p, m, s: NO if m[0] in (FARM, MINE) and g.count(p) < 6 else s,
    "builds on every square before the next claim": lambda g, p, m, s: s + 20 if m[0] in (FARM, MINE) else s,
    "builds nothing after turn 20": lambda g, p, m, s: NO if m[0] in (FARM, MINE) and g.turn > 20 else s,
    "builds nothing after turn 30": lambda g, p, m, s: NO if m[0] in (FARM, MINE) and g.turn > 30 else s,
    # claims
    "claims nearest the rival first": lambda g, p, m, s: s + 2 * (12 - far(g, p, *m[1:])) if m[0] == CLAIM else s,
    "claims nearest home first": lambda g, p, m, s: s + 1.5 * far(g, p, *m[1:]) if m[0] == CLAIM else s,
    "claims before it builds": lambda g, p, m, s: s + 20 if m[0] == CLAIM else s,
    "claims good land first": lambda g, p, m, s: s + (4, 4, 0, 0)[g.land[m[2]][m[1]]] if m[0] == CLAIM else s,
    # force
    "never attacks": lambda g, p, m, s: NO if m[0] == ATTACK and m[1:] != g.homes[3 - p] else s,
    "attacks whenever it can": lambda g, p, m, s: s + 30 if m[0] == ATTACK else s,
    "claims while it can, then attacks": lambda g, p, m, s: s - 6 if m[0] == ATTACK and m[1:] != g.homes[3 - p] else s,
    "takes farms and mines, not bare land": lambda g, p, m, s: NO if m[0] == ATTACK and m[1:] != g.homes[3 - p] and g.building[m[2]][m[1]] == M.NONE else s,
    "attacks only beside the rival's home": lambda g, p, m, s: NO if m[0] == ATTACK and m[1:] != g.homes[3 - p] and not home_side(g, 3 - p, *m[1:]) else s,
    "keeps 10 gold back": lambda g, p, m, s: NO if m[0] in (FARM, MINE, FORT, ATTACK) and m[1:] != g.homes[3 - p] and g.gold[p] - g.cost(p, m)[1] < 10 and g.turn > 8 else s,
    "keeps 20 gold back": lambda g, p, m, s: NO if m[0] in (FARM, MINE, FORT, ATTACK) and m[1:] != g.homes[3 - p] and g.gold[p] - g.cost(p, m)[1] < 20 and g.turn > 12 else s,
    "walks to the rival's home once it has 15 gold": lambda g, p, m, s: s + 40 - 4 * far(g, p, *m[1:]) if m[0] in (CLAIM, ATTACK) and g.gold[p] >= 15 else s,
    "walks to the rival's home once it has 25 gold": lambda g, p, m, s: s + 40 - 4 * far(g, p, *m[1:]) if m[0] in (CLAIM, ATTACK) and g.gold[p] >= 25 else s,
    "goes for the rival's home": lambda g, p, m, s: s + 30 if m[0] in (CLAIM, ATTACK) and home_side(g, 3 - p, *m[1:]) else s + 1.2 * (12 - far(g, p, *m[1:])) if m[0] in (CLAIM, ATTACK) else s,
    "gives up on the rival's home": lambda g, p, m, s: NO if m[0] == ATTACK and m[1:] == g.homes[3 - p] else s,
}
LETS_GO = {"lets one turn in ten go by": .1, "lets one turn in five go by": .2}
TOGETHER = {
    "mines first, 10 gold back": ["mines before farms", "keeps 10 gold back"],
    "mines first, 2 farms": ["mines before farms", "no more than 2 farms"],
    "mines first, 2 farms, 10 gold back": ["mines before farms", "no more than 2 farms", "keeps 10 gold back"],
    "mines first, a corner fort": ["mines before farms", "a fort across the corner from the home, when the rival is 4 squares off"],
}       # name: the habits in it


def choose(g, kind, rnd, habit):
    p, best, most, rules = g.player, (PASS, 0, 0), 0.0, [HABITS[h] for h in TOGETHER.get(habit, [habit] if habit in HABITS else [])]
    if habit in LETS_GO and rnd.random() < LETS_GO[habit]:
        return best
    for m in g.moves(p)[:-1]:
        s = rivals.score(g, p, m, rivals.STYLES[kind]) + rnd.uniform(0, rivals.STYLES[kind]["noise"])
        for rule in rules:
            s = rule(g, p, m, s)
        if s > most:
            best, most = m, s
    return best


def meet(job):
    """One game: 1 if the player with the habit won, a half for a draw."""
    kind, habit, land, side, again = job
    g, rnd = report.start(1, land, False), random.Random(f"{land} {side} {again}")
    while g.winner is None:
        g.play(choose(g, kind, rnd, habit if g.player == side else "no habit"))
    return .5 if g.winner == 0 else float(g.winner == side)


def habits(times, *only):
    names = [h for h in [*HABITS, *LETS_GO, *TOGETHER] if not only or h in only]
    with pool() as p:
        for habit in names:
            row = {}
            for kind in KINDS:
                r = p.map(meet, [(kind, habit, land, side, k) for land in range(32) for side in (1, 2) for k in range(times)], 4)
                row[kind] = 100 * sum(r) / len(r)
            row["all"], row["games"] = sum(row.values()) / len(KINDS), 64 * times * len(KINDS)
            keep("realm-habits.json", {habit: row})
            print(f"{habit:<52}" + "  ".join(f"{k} {v:5.1f}" for k, v in row.items()), flush=True)


# ---------------------------------------------------------------- and against the cartridge's own rival
RIVALS = ("easy", "normal", "hard")


def face(job):
    """One game with the habit, red, against the cartridge's rival: 1 if red won."""
    kind, habit, land, level, again = job
    g, rnd = report.start(level, land, False), random.Random(f"{land} {level} {again}")
    dice = R.rival.Dice(rnd.randrange(1, 256), rnd.randrange(256))
    while g.winner is None:
        g.play(choose(g, kind, rnd, habit) if g.player == 1 else R.rival.choose(g, level, dice))
    return (.5, 1., 0.)[g.winner]


def rivals_met(times, *only):
    names = [h for h in [*HABITS, *LETS_GO, *TOGETHER] if h in (only or FACED)]
    with pool() as p:
        for habit in names:
            row = {}
            for level, name in enumerate(RIVALS, 1):
                r = p.map(face, [(kind, habit, land, level, k) for kind in KINDS for land in range(32) for k in range(times)], 4)
                row[name] = 100 * sum(r) / len(r)
            row["games"] = 32 * times * len(KINDS)
            keep("realm-rivals.json", {habit: row})
            print(f"{habit:<52}" + "  ".join(f"{k} {v:5.1f}" for k, v in row.items()), flush=True)


FACED = ["no habit", "mines before farms", "no farms", "keeps 10 gold back", "walks to the rival's home once it has 25 gold",
         "a fort across the corner from the home, when the rival is 4 squares off", *TOGETHER]


if __name__ == "__main__":
    what, n = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else dict(chances=100, changes=400, habits=2, rivals=6)[sys.argv[1]]
    dict(chances=chances, changes=changes, habits=habits, rivals=rivals_met)[what](n, *sys.argv[3:])
