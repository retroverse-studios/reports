"""Roadside's habits, one at a time: what is each worth to a town that is run well?

    python3 tools/road_study.py [GAMES] [FROM TO]    100 games of each if none is given; three levels, three at a time.
                                                     FROM and TO: only these rows, counted from 0; the base is always played

The base is a good player: twelve buildings of all six kinds, a hand in each
once there are three, and about a sixth of his time spent standing about.
Each row changes one thing and plays the same games again (the last ones beside another town than the base): the middle worth,
the middle difference, how often it did better, and how many towns closed. A
closed town is counted as -$9,999. The till is let hold any sum here, for a
full till would hide the difference between two good towns. The advice on the
page is what these rows show. With PyPy it takes a quarter of an hour.
"""
import multiprocessing
import statistics as st
import sys

from roads import BASE, CURIOS, DINER, DRIVE_IN, F, GARAGE, GAS, MOTEL, run

ALL = range(6)
PLAN = BASE["plan"]
NEAR, FAR = [6, 7, 8, 9, 10, 11], [0, 1, 2, 3, 4, 5]                                  # the lots of each side
ALIKE = {GAS: [8, 7, 6], DINER: [2, 1, 0], MOTEL: [9, 10], CURIOS: [3, 4], GARAGE: [11], DRIVE_IN: [5]}      # like beside like, with the first five where the base puts them
ONE_SIDE = NEAR[2:] + NEAR[:2] + FAR


def swapped(a, b):
    """The same street with every a changed for b."""
    return [b if k == a else k for k in PLAN]


HABITS = {
    "the base": {},
    "one building": dict(most=1), "three": dict(most=3), "five": dict(most=5), "six": dict(most=6), "eight": dict(most=8), "nine": dict(most=9), "ten": dict(most=10), "eleven": dict(most=11),
    "no gas but the first": dict(plan=[GAS] + swapped(GAS, CURIOS)[1:]), "no diner": dict(plan=swapped(DINER, GAS)), "no motel": dict(plan=swapped(MOTEL, GAS)), "no garage": dict(plan=swapped(GARAGE, GAS)), "no curios": dict(plan=swapped(CURIOS, GAS)), "no drive-in": dict(plan=swapped(DRIVE_IN, GAS)),
    "like beside like": dict(layout=ALIKE), "one side filled first": dict(order=ONE_SIDE), "from the ends of town inward": dict(order=[8, 0, 5, 6, 11, 1, 4, 7, 10, 2, 3, 9]),
    "borrows to $3,000": dict(max_debt=3000), "borrows to $5,000": dict(max_debt=5000), "borrows to $6,000": dict(max_debt=6000), "borrows to $7,000": dict(max_debt=7000), "borrows to $8,000": dict(max_debt=8000), "borrows to $9,000": dict(max_debt=9000), "borrows to $10,000": dict(max_debt=10000), "never repays": dict(repays=False),
    "keeps nothing back": dict(reserve=0), "keeps $500 back": dict(reserve=500), "keeps $1,000 back": dict(reserve=1000), "keeps $1,500 back": dict(reserve=1500), "keeps $2,500 back": dict(reserve=2500),
    "hands from the first building": dict(hands_from=1), "hands from two": dict(hands_from=2), "hands from three": dict(hands_from=3), "hands from four": dict(hands_from=4), "hands from five": dict(hands_from=5), "hands from six": dict(hands_from=6), "hands from eight": dict(hands_from=8), "no hands": dict(hands_from=99),
    **{f"no hand at the {F.KINDS_TABLE[k][0].lower()}": dict(hand_kinds=tuple(x for x in ALL if x != k)) for k in ALL},
    "hands only at gas and diners": dict(hand_kinds=(GAS, DINER)), "no hands at curios or the drive-in in winter": dict(winter=True), "first hands on gas and diner, the rest from five": dict(hands_from=5, first=(GAS, DINER)), "first hands on motel and garage, the rest from five": dict(hands_from=5, first=(MOTEL, GARAGE)),
    "restocks when empty": dict(restock_at=0), "restocks at 1": dict(restock_at=1), "restocks at 2": dict(restock_at=2), "restocks at 3": dict(restock_at=3), "restocks at 4": dict(restock_at=4), "restocks at 5": dict(restock_at=5), "restocks at 8": dict(restock_at=8),
    "builds only in spring": dict(months=(0,)), "builds only in summer": dict(months=(1,)), "builds only in autumn": dict(months=(2,)), "builds only in winter": dict(months=(3,)),
    "stops building at the end of 1953": dict(stop=16), "stops at the end of 1954": dict(stop=20), "stops at the end of 1955": dict(stop=24), "stops at the end of 1956": dict(stop=28), "builds to the end": dict(stop=38),
    "no exit sign": dict(exit=False), "exit sign in 1956": dict(exit_from=24), "exit sign at the end of 1956": dict(exit_from=27), "exit sign in 1957": dict(exit_from=28), "exit sign in 1958": dict(exit_from=32),
    "no billboards": dict(boards=0), "one billboard": dict(boards=1), "three billboards": dict(boards=3), "three, once the street is full": dict(boards=3, boards_from=20),
    "after the bypass no hand at gas": dict(quiet=(GAS,)), "none at the diners": dict(quiet=(DINER,)), "none at the motels": dict(quiet=(MOTEL,)), "none at the garage": dict(quiet=(GARAGE,)), "none at curios": dict(quiet=(CURIOS,)), "none at the drive-in": dict(quiet=(DRIVE_IN,)), "none at curios or the drive-in": dict(quiet=(CURIOS, DRIVE_IN)), "none anywhere": dict(lets_go=True),
    "pulls down to eight after the bypass": dict(shrink=8), "pulls the town down in the last weeks": dict(strip=True), "sold at the end of 1956": dict(sell_at=27),
    "never stands about": dict(dawdle=0), "stands about a third of the time": dict(dawdle=.04), "stands about more than half": dict(dawdle=.12), "waits at the first gas station": dict(home=8), "waits in the middle of the far side": dict(home=2)}

LATE, BARE, FIVE = dict(max_debt=4000, reserve=2500), dict(exit=False), dict(most=5)
AGAINST = {                                 # the same, each beside another town than the base
    "fills the street late": (LATE, {}), "late, and stops at the end of 1953": (LATE, dict(stop=16)), "late, and stops at the end of 1954": (LATE, dict(stop=20)), "late, and stops at the end of 1955": (LATE, dict(stop=24)), "late, and stops at the end of 1956": (LATE, dict(stop=28)), "late, and builds to the end": (LATE, dict(stop=38)),
    "no exit sign, hands all stay": (BARE, {}), "no exit sign, no hand at curios": (BARE, dict(quiet=(CURIOS,))), "no exit sign, none at the garage": (BARE, dict(quiet=(GARAGE,))), "no exit sign, none at curios, garage or drive-in": (BARE, dict(quiet=(CURIOS, GARAGE, DRIVE_IN))), "no exit sign, none at the motels": (BARE, dict(quiet=(MOTEL,))), "no exit sign, none anywhere": (BARE, dict(lets_go=True)),
    "five buildings": (FIVE, {}), "five, no hands after the bypass": (FIVE, dict(lets_go=True)), "five, none at the motel or garage": (FIVE, dict(quiet=(MOTEL, GARAGE))), "five, no exit sign": (FIVE, dict(exit=False))}


def row(job):
    level, name, games = job
    F.MONEY_MAX = 10 ** 7
    out = []
    for seed in range(301, 301 + games):
        g = run(seed, level, {**BASE, **(HABITS[name] if name in HABITS else {**AGAINST[name][0], **AGAINST[name][1]})})
        out.append(g.worth() if g.over != "closed" else -9999)
    return out


def main():
    a = [int(v) for v in sys.argv[1:]]
    games, names = a[0] if a else 100, [*HABITS, *AGAINST]
    if len(a) == 3:
        names = names[:1] + [n for n in names[a[1]:a[2]] if n != names[0]]
    if any(n in AGAINST for n in names):       # each is set beside the row of its own town with nothing else changed
        names = [*names, *(n for n, (_, more) in AGAINST.items() if not more and n not in names)]
    jobs = [(level, name, games) for name in names for level in (0, 1, 2)]
    with multiprocessing.get_context("fork").Pool(3) as pool:
        got = dict(zip(((lv, n) for lv, n, _ in jobs), pool.map(row, jobs, 1)))
    print(f"{games} games each: middle worth, middle difference, better in, closed\n{'':54}" + "".join(f"{n.title():36}" for n in F.LEVEL_NAMES))
    for name in names:
        cells = []
        for level in (0, 1, 2):
            w, base = got[level, name], got[level, "the base" if name in HABITS else next(n for n, (b, more) in AGAINST.items() if b is AGAINST[name][0] and not more)]
            cells.append(f"{st.median_low(w):8} {st.median_low([x - y for x, y in zip(w, base)]):+8} {100 * sum(x > y for x, y in zip(w, base)) // games:4}% {sum(v == -9999 for v in w):4}     ")
        print(f"{name:54}" + "  ".join(cells))


if __name__ == "__main__":
    main()
