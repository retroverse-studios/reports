"""What a habit is worth on Island: the good governor of tools/isles.py plays, and one thing is changed at a time.

    python3 -B tools/isle_study.py                  every habit on every level: some minutes with PyPy, an hour without
    python3 -B tools/isle_study.py 100 0 10         a hundred games a level of the first ten habits, to run it in parts

The same islands are played with and without the habit. What is printed for
each level: the middle worth, how far that is from the good governor's, in how
many of a hundred games the change did better, how many did not last the ten
years, and the people at the end. The page's advice, and the guide's, rests on
these numbers. The first line for "slow" is a governor who stops to think a
quarter of the time; the habits named "slow" are set beside him.
"""
import multiprocessing
import os
import statistics as st
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from isles import BASE, BOAT, CLINIC, FARM, HOUSES, WALL, WORKSHOP, PLAN, F, plans, run     # noqa: E402

MOVED = [(sq, k) for sq, k in PLAN if k != WALL]
RINGS = [(6, WALL), (11, WALL), (12, WALL), (17, WALL)]             # both ends of the two rows with the houses
SHOPS = [(sq, WORKSHOP if k in (CLINIC, WALL) and not F.is_shore(sq) else k) for sq, k in PLAN if not (k == WALL)]
FEWER = lambda n: [(sq, k) for i, (sq, k) in enumerate(PLAN) if k != HOUSES or sum(q == HOUSES for _, q in PLAN[:i]) < n]        # noqa: E731
SHIFT = {17: 23, 12: 18, 11: 24, 23: 29, 5: 12, 29: 17}              # the same boats, the last two rows first
LOW = [(SHIFT.get(sq, sq) if k == BOAT else sq, k) for sq, k in PLAN if k != WALL]
HABITS = {
    "the good governor": {},
    "tax: fair for ever": dict(tax=2), "tax: low for ever": dict(tax=1), "tax: high for ever": dict(tax=3), "tax: none": dict(tax=0),
    "tax: by the mood alone": dict(tax=("band", 80, 50, 1)), "tax: high from 90": dict(tax=("food", 90, 50, 1)), "tax: high from 70": dict(tax=("food", 70, 50, 1)), "tax: high from 60": dict(tax=("food", 60, 50, 1)),
    "tax: low only under 35": dict(tax=("food", 80, 35, 1)), "tax: low under 65": dict(tax=("food", 80, 65, 1)), "tax: none under 50": dict(tax=("food", 80, 50, 0)),
    "no clinic": dict(without=(CLINIC,)), "a clinic, first thing in 1722": dict(layout=[(27, CLINIC)] + PLAN), "clinic, fair tax for ever": dict(tax=2, layout=[(27, CLINIC)] + PLAN), "no clinic from 1724 on, tax 2": dict(tax=2, without=(CLINIC,)),
    "no walls": dict(without=(WALL,)), "walls in 1721": dict(layout=[(18, WALL), (6, WALL), (24, WALL), (0, WALL)] + PLAN), "boats where the walls were": dict(layout=[(sq, BOAT if k == WALL else k) for sq, k in PLAN]),
    "no hands": dict(hire=False), "hands for the shops only": dict(only=(WORKSHOP,)), "hands for food only": dict(only=(FARM, BOAT)), "hands far off only": dict(posts="far"), "hands near by only": dict(posts="near"),
    "never borrows": dict(debt=0), "borrows up to 3,000": dict(debt=3000), "borrows up to 4,500": dict(debt=4500), "borrows up to 8,000": dict(debt=8000), "borrows all there is": dict(debt=99999, keep=0), "never repays": dict(repays=False),
    "keeps 1,500 in the till": dict(keep=1500), "keeps nothing in the till": dict(keep=0),
    "builds in the bad years": dict(pause=None), "builds nothing after 1725": dict(last=23), "builds nothing after 1723": dict(last=15), "twelve buildings": dict(most=12), "eighteen buildings": dict(most=18), "twenty-four buildings": dict(most=24),
    "two more houses, no more": dict(layout=FEWER(2)), "four more houses": dict(layout=FEWER(4)), "six more houses": dict(layout=FEWER(6)),
    "stores: food only when nearly out": dict(larder=0), "stores: food early": dict(larder=80), "stores: food always first": dict(larder=250),
    "no boats": dict(without=(BOAT,)), "no farms": dict(without=(FARM,)), "no workshops": dict(without=(WORKSHOP,)), "nothing in the first season": dict(idle=1), "nothing in the first year": dict(idle=4),
    "never mends": dict(mend="none"), "leaves houses broken": dict(mend="no houses"), "leaves all the gathering to the hands": dict(gather=False), "stops work in 1728": dict(stops=32),
    "resigns at the end of 1725": dict(resign=23), "resigns at the end of 1727": dict(resign=31),
    "slow": dict(dawdle=.25), "slow, no hands": dict(dawdle=.25, hire=False), "slow, hands far off only": dict(dawdle=.25, posts="far"), "slow, hands near by only": dict(dawdle=.25, posts="near"), "slow, fair tax for ever": dict(dawdle=.25, tax=2),
    "slow, tax by the mood alone": dict(dawdle=.25, tax=("band", 80, 50, 1)), "slow, no walls": dict(dawdle=.25, without=(WALL,)), "slow, no clinic": dict(dawdle=.25, without=(CLINIC,)), "slow, twenty-four buildings": dict(dawdle=.25, most=24),
    "never more than three hands": dict(team=3), "never more than five hands": dict(team=5), "never more than eight hands": dict(team=8), "hands from 1724": dict(hire_from=16), "hands let go for the winter": dict(winter=True),
    "slow, never more than three hands": dict(dawdle=.25, team=3), "slow, never more than five hands": dict(dawdle=.25, team=5),
    "walls at both ends of rows 2 and 3": dict(layout=[(sq, k) for sq, k in PLAN if k != WALL and sq not in (11, 12, 17)] + RINGS), "walls in rows 4 and 5 only": dict(layout=[(sq, k) for sq, k in PLAN if k != WALL or sq > 17]), "walls in rows 1 and 2 only": dict(layout=[(sq, k) for sq, k in PLAN if k != WALL or sq < 18]),
    "boats in rows 4 and 5 first": dict(layout=LOW), "two boats": dict(layout=[(sq, k) for sq, k in PLAN if k != BOAT or sq in (17, 12)]), "eight farms, no more boats after two": dict(layout=[(sq, k) for sq, k in PLAN if k != BOAT or sq in (17, 12)] + [(18, WALL)]),
    "no clinic or walls": dict(without=(CLINIC, WALL)), "workshops first": dict(layout=[p for p in PLAN if p[1] == WORKSHOP] + [p for p in PLAN if p[1] != WORKSHOP]), "six workshops": dict(layout=[(sq, WORKSHOP if sq in (25, 4, 27) else k) for sq, k in PLAN]),
    "hands far off, stores built early": dict(posts="far", larder=80), "hands far off, stores early, mood alone": dict(posts="far", larder=80, tax=("band", 80, 50, 1)), "stores: a little early, 55": dict(larder=55), "stores: early, 120": dict(larder=120),
}


def one(job):
    name, level, seed = job
    g = run(seed, level, dict(BASE, **HABITS[name]))
    return g.worth(), g.over in ("recalled", "sent home"), g.people


def main():
    games, first, last = [int(v) for v in sys.argv[1:4]] if len(sys.argv) > 3 else (int((sys.argv[1:2] or [60])[0]), 0, len(HABITS))
    names = [n for n in list(HABITS)[first:last]]
    need = list(dict.fromkeys([n for n in ("the good governor", "slow") if n == "the good governor" or any(v.startswith("slow") for v in names)] + names))
    jobs = [(n, level, 500 + s) for n in need for level in range(3) for s in range(games)]
    with multiprocessing.get_context("fork").Pool(2) as pool:
        got = dict(zip(jobs, pool.map(one, jobs, 8)))
    print(f"{'':<40}" + "".join(f"{v:^38}" for v in ("easy", "normal", "hard")))
    for n in names:
        row = f"{n:<40}"
        for level in range(3):
            mine = [got[n, level, 500 + s] for s in range(games)]
            base = [got["slow" if n.startswith("slow") else "the good governor", level, 500 + s] for s in range(games)]
            row += f"{st.median(v[0] for v in mine):>7.0f}{st.median(a[0] - b[0] for a, b in zip(mine, base)):>+8.0f}{100 * sum(a[0] > b[0] for a, b in zip(mine, base)) / games:>4.0f}%{sum(v[1] for v in mine):>4} gone{st.median(v[2] for v in mine):>4.0f}p | "
        print(row, flush=True)


if __name__ == "__main__":
    main()
