"""Junction's habits, one at a time: what is each worth to a line that is run well?

    python3 tools/line_study.py [GAMES]      100 games of each if none is given; three levels, three at a time

The base is the good player of tools/lines.py without its two late tricks (the
summer mail and the grain kept back). Each row changes one thing and plays the
same games again: the middle worth, the middle difference, how often it did
better, and how many lines closed. A closed line is counted as -$9,999. The
advice on the page is what these rows show. With PyPy it takes a minute or two.
"""
import multiprocessing
import statistics as st
import sys

from lines import COAL, F, GRAIN, MAIL, MOW, PLAIN, TIMBER, Keeper, Line, plans

ORDERS = PLAIN["loads"]


class Walker(Keeper):
    """first: what he goes to when there is a choice. nearest, or trains: every train that is in, wherever he is, or
    here: the trains only while he is at the platforms, or mends: the washouts and breakdowns. owing: False, he buys
    nothing in the slump while anything is owed, but never leaves a track without its engine."""

    def __init__(self, first_job="nearest", owing=True, **k):
        super().__init__(**k)
        self.first_job, self.owing = first_job, owing

    def buying(self, g):
        if not self.owing and 10 <= g.season < 24 and g.debt and all(g.trains[t] for t in range(4) if g.open[t]):
            return False
        return super().buying(g)

    def jobs(self, g):
        all_, how = super().jobs(g), self.first_job
        if how == "nearest" or how == "here" and g.x:
            return all_
        trains, line = [j for j in all_ if not j[2]], [j for j in all_ if j[2]]
        return (line or trains) if how == "mends" else (trains or line)


HABITS = {
    "the base": {},
    "summer mail to the farm and the forest": dict(summer=MOW), "grain kept back in autumn": dict(autumn=MOW, holds=(GRAIN,)), "both": dict(summer=MOW, autumn=MOW, holds=(GRAIN,)),
    "one track": dict(tracks=1, best=1, loads="best", margin=30), "two tracks": dict(tracks=2, loads="best", margin=30, heavies=(1,)), "three tracks": dict(tracks=3, loads=(TIMBER, MAIL, GRAIN, COAL), heavies=(2,)),
    "nothing bought till 1891": dict(buys=((4, 40),)), "nothing bought till 1892": dict(buys=((8, 40),)),
    "borrows to $3,000": dict(debt=3000), "borrows to $5,000": dict(debt=5000), "borrows to $6,000": dict(debt=6000), "borrows to $9,000": dict(debt=9000), "borrows to $10,000": dict(debt=10000), "borrows to $12,000": dict(debt=12000), "never repays": dict(hoard=True),
    "everything sold in the town": dict(loads="mail", margin=999), "nothing but mail out": dict(loads="mail"), "coal to the farm and the port": dict(loads=(TIMBER, COAL, MAIL, COAL)), "grain to the port, coal to the forest": dict(loads=(TIMBER, MAIL, COAL, GRAIN)),
    "the best price of the day, every trip": dict(loads="best"), "the same, counting the glut": dict(loads="sum"), "coal to the farm too in winter": dict(winter=(TIMBER, COAL, GRAIN, COAL)),
    "never serviced": dict(service_at=0), "serviced at 39%": dict(service_at=100), "serviced at 50%": dict(service_at=130), "serviced at 66%": dict(service_at=170), "serviced at 74%": dict(service_at=190), "serviced at 82%": dict(service_at=210),
    "every train turned before he mends, wherever he is": dict(first_job="trains"), "the same, only if he is at the platforms": dict(first_job="here"), "washouts and breakdowns first": dict(first_job="mends"), "leaves washouts": dict(wash=False),
    "stands about 10%": dict(dawdle=.10), "stands about 17%": dict(dawdle=.17),
    "tanks first": dict(first=0, upgrade_from=8), "no Heavy": dict(best=1), "Heavy to the port only": dict(heavies=(3,)), "Heavy to the mine too": dict(heavies=(0, 2, 3)), "Heavy to the farm too": dict(heavies=(1, 2, 3)),
    "buys nothing mid 1892 to 1894": dict(buys=((0, 10), (20, 40))), "buys nothing mid 1892 to 1895": dict(buys=((0, 10), (24, 40))), "buys nothing mid 1892 to 1897": dict(buys=((0, 10), (32, 40))), "buys in the slump only when nothing is owed": dict(owing=False),
    "keeps nothing back": dict(reserve=0), "keeps $2,000 back": dict(reserve=2000), "sold at the end of 1892": dict(sell_at=12)}


class Wintry(Walker):
    def __init__(self, winter=None, **k):
        super().__init__(**k)
        self.winter = winter

    def act(self, g):
        usual = self.usual
        if self.winter and g.season % 4 == 3:
            self.usual = self.winter
        out = super().act(g)
        self.usual = usual
        return out


def row(job):
    level, name, games = job
    out = []
    for seed in range(301, 301 + games):
        g, p = Line(seed, level), Wintry(seed=seed, **{**PLAIN, **HABITS[name]})
        while not g.over:
            g.step(*p.act(g))
        out.append(g.worth() if g.over != "closed" else -9999)
    return out


def main():
    games = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    jobs = [(level, name, games) for name in HABITS for level in (0, 1, 2)]
    with multiprocessing.get_context("fork").Pool(3) as pool:
        got = dict(zip(((lv, n) for lv, n, _ in jobs), pool.map(row, jobs, 1)))
    print(f"{games} games each: middle worth, middle difference, better in, closed\n{'':52}" + "".join(f"{n.title():34}" for n in F.LEVEL_NAMES))
    for name in HABITS:
        cells = []
        for level in (0, 1, 2):
            w, base = got[level, name], got[level, "the base"]
            cells.append(f"{st.median_low(w):7} {st.median_low([a - b for a, b in zip(w, base)]):+7} {100 * sum(a > b for a, b in zip(w, base)) // games:4}% {sum(v == -9999 for v in w):4}     ")
        print(f"{name:52}" + "  ".join(cells))


if __name__ == "__main__":
    main()
