"""What the eight simulated dives of Wake Diver can teach, for the book Eight Dives.

    python3 -B tools/dive_study.py chances      plays on from moments in each dive: build/dive-chances.json
    python3 -B tools/dive_study.py plans        what was still possible at each of those moments, by the best of several plans: adds to it
    python3 -B tools/dive_study.py changes      the same dives from the start, one thing changed: build/dive-changes.json
    python3 -B tools/dive_study.py habits       what a habit is worth in each wreck, and on each level: build/dive-habits.json

About five minutes for the first and two for each of the others, on four cores.
The divers are the ones of tools/dives.py. "As they swam" plays on with the
diver as it was at that moment, with what it knew of the ship by then.
"Still possible" plays on with a diver who, from that moment, knows the whole
ship, looks before every swim and takes half a second over a turn.

The creatures keep a fixed round, so a step more or less at the start moves
where they are for the whole dive. The changes and the habits are therefore
measured with each dive starting at a point of their rounds chosen by chance.
Without that, a detour of a few squares can look like good advice.
"""
import json
import multiprocessing
import os
import random
import statistics as st
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dives as D          # noqa: E402

BUILD = os.path.join(D.HERE, "..", "build")
STEP, TRIES, FROM_START, MANY = 3, 100, 400, 200
QUICK = .5                                      # seconds over a turn, for a diver who knows what to do
BASE = dict(knows=1, care=.9, think=QUICK)
HABITS = {                                      # one thing changed from a diver who knows the ship
    "base": {}, "one second a turn": dict(think=1), "two seconds a turn": dict(think=2), "three seconds a turn": dict(think=3),
    "looks half the time": dict(care=.45), "never looks": dict(care=0), "leaves the tool": dict(leaves=True), "keeps the lamp lit": dict(lit=True),
    "knows half of her": dict(knows=.5), "never seen her": dict(knows=0), "never seen her, two seconds a turn": dict(knows=0, think=2), "the current on": dict(current=True),
    "the tank on the way in": dict(tank="in"), "the tank on the way home": dict(tank="back"), "leaves her lamp and slate": dict(finds=False),
}
ONLY = {"keeps the lamp lit": (1, 3, 5), "the current on": (2,), "the tank on the way in": (1,), "the tank on the way home": (1,), "leaves her lamp and slate": (5,)}        # in these wrecks and no others


class Diver(D.Diver):
    """The same diver, who can be copied in the middle of a dive, and changed."""

    def __init__(self, seed, level, knows=1, care=.9, think=QUICK, current=False, **what):
        super().__init__(seed, level, knows, care, think, current)
        self.tank, self.finds = None, True
        self.change(**what)

    def change(self, leaves=False, lit=False, chart=False, **what):
        if leaves:
            self.tool = -1                      # on no square, so it is never gone for
        if lit:
            self.d.set_lamp = lambda on: None   # the lamp's switch does nothing
        if chart:
            self.known |= {p for p, hull in enumerate(D.T.GRID) if not hull}
        self.__dict__.update(what)
        return self

    def copy(self, seed):
        c = object.__new__(type(self))
        c.__dict__.update(self.__dict__)
        c.rnd, c.d = random.Random(seed), self.d.clone()
        c.d.swum = set(self.d.swum)
        c.known, c.been, c.led, c.blocked = set(self.known), set(self.been), dict(self.led), dict(self.blocked)
        c.log = Deaf()
        return c

    def goal(self):
        d = self.d
        if self.tank == ("back" if d.got else "in") and d.spears == D.T.LYING and self.tool in self.known and self.way({self.tool}) is not None:       # the tank first: way() uses up numbers, and a dive must go the same way twice
            return {self.tool}
        if not self.finds and not d.got and D.T.CHEST in self.known:
            return {D.T.CHEST}
        return super().goal()

    def shuffle(self, seed):
        """The creatures somewhere else on their rounds, before the first push."""
        q = random.Random(seed)
        for _ in range(q.randrange(40)):
            self.d.creatures(q.randrange(1, 256))
        self.d.counts, self.d.state, self.d.air, self.d.got = Counter(), 0, D.T.AIR_FULL, 0
        self.d.look()
        return self

    def finish(self):
        for _ in range(3000):
            if self.d.state:
                break
            self.turn()
        return self.d


class Deaf:
    """In the log's place, for the copies."""
    push = fell = lambda *a: None


def sample(n):
    """The diver of one of the eight, found the way dives.py finds it."""
    name, wreck, level, kind, want = D.SAMPLES[n]
    D.wreck(wreck)
    for k in range(500):
        seed = 100000 * (n + 1) + k
        link, f = D.one(seed, level, kind)
        if want(f):
            q = random.Random(seed)
            knows, care, think = D.KINDS[kind]
            return seed, link, f, lambda: Diver(seed, level, knows, care, think, bool(D.V.WEED and q.random() < .5))


def chances(n):
    """The dive again, stopping every third push to play on from there."""
    seed, link, f, make = sample(n)
    diver, points, facts, last = make(), [], [], -STEP
    turns = lambda: len([t for t in diver.log.turns])           # noqa: E731
    while not diver.d.state:
        if diver.pushes - last >= STEP:
            last = diver.pushes
            here = [diver.copy(1000 * diver.pushes + k).finish().state == 2 for k in range(TRIES)]
            could = [diver.copy(1000 * diver.pushes + k).change(chart=True, care=.9, think=QUICK).finish().state == 2 for k in range(TRIES)]
            points.append(dict(push=diver.pushes, turn=turns(), air=diver.d.air, pos=diver.d.pos, got=diver.d.got, asis=100 * sum(here) // TRIES, could=100 * sum(could) // TRIES))
        diver.turn()
    assert (diver.d.state == 2) == bool(f["home"]) and diver.d.air == f["air"] and turns() == len(f["turns"]), (n, "not the same dive")
    return dict(name=D.SAMPLES[n][0], seed=seed, link=link, points=points, pushes=diver.pushes, turns=turns(), air=diver.d.air, home=f["home"])


PLANS = {"her tool first": {}, "straight to the salvage": dict(leaves=True, finds=False), "straight there with the tool on the way": dict(finds=False), "the tank first": dict(tank="in"), "the tank on the way home": dict(tank="back")}


def plans(n):
    """At each moment of chances(), a diver who knows the whole ship, always looks and is quick, on each plan that fits the wreck: how many in 100 the best of them brought home."""
    seed, link, f, make = sample(n)
    diver, last, got = make(), -STEP, []
    fit = [k for k, v in PLANS.items() if (D.V.TANK or "tank" not in v) and (D.V.FINDS or k != "straight there with the tool on the way")]
    while not diver.d.state:
        if diver.pushes - last >= STEP:
            last = diver.pushes
            home = {}
            for name in fit:
                home[name] = 100 * sum(diver.copy(1000 * diver.pushes + k).change(chart=True, care=1, think=QUICK, **PLANS[name]).finish().state == 2 for k in range(TRIES // 2)) // (TRIES // 2)
            best = max(home, key=home.get)
            got.append(dict(push=diver.pushes, best=home[best], plan=best, all=home))
        diver.turn()
    assert diver.d.air == f["air"] and diver.log.turns == f["turns"], (n, "not the same dive")
    return got


def changes(n):
    """From the hatch, with the ship as it was and what this diver knew: as it was, and with one thing changed."""
    seed, link, f, make = sample(n)
    first, out = make(), {}
    ways = {"as it was": {}, "looks every time": dict(care=1), "never looks": dict(care=0), "half the time over a turn": dict(think=first.think / 2), "twice the time over a turn": dict(think=first.think * 2),
            "quick": dict(think=QUICK), "knows the whole ship": dict(chart=True), "leaves the tool": dict(leaves=True), "keeps the lamp lit": dict(lit=True), "knows her, looks and is quick": dict(chart=True, care=.9, think=QUICK)}
    for name, what in ways.items():
        got = [first.copy(77000 + k).shuffle(k).change(**what).finish() for k in range(FROM_START)]
        home = [d for d in got if d.state == 2]
        out[name] = dict(home=100 * len(home) / FROM_START, air=st.median(d.air for d in home) if home else 0, got=100 * sum(d.got for d in got) / FROM_START)
    return dict(name=D.SAMPLES[n][0], think=first.think, care=first.care, knew=len(first.known), out=out)


def habit(job):
    wreck, name, level = job
    D.wreck(wreck)
    got = [Diver(5000 + k, level, **{**BASE, **HABITS[name]}).shuffle(k).finish() for k in range(MANY)]
    home = [d for d in got if d.state == 2]
    counts = lambda *k: sum(d.counts[v] for d in got for v in k) / MANY         # noqa: E731
    return dict(wreck=wreck, habit=name, level=level, home=100 * len(home) / MANY, air=st.median(d.air for d in home) if home else 0, hurts=sum(d.hurts for d in got) / MANY,
                got=100 * sum(d.got for d in got) / MANY, swum=st.mean(len(d.swum) for d in got), jelly=counts("jelly in the way", "jelly drifted in"), eel=counts("swam at the eel", "the eel came out"), shark=counts("swam at the shark", "the shark came"))


def main():
    what = sys.argv[1]
    work, jobs = {"chances": (chances, list(range(8))), "changes": (changes, list(range(8))), "plans": (plans, list(range(8))),
                  "habits": (habit, [(w, h, 1) for h in HABITS for w in ONLY.get(h, range(6))] + [(w, h, v) for h in ("base", "two seconds a turn", "never seen her", "never looks") for v in (0, 2) for w in range(6)])}[what]
    with multiprocessing.get_context("spawn").Pool(4 if what != "habits" else 5, maxtasksperchild=1) as pool:           # a worker a wreck
        got = pool.map(work, jobs, 1)
    if what == "plans":
        with open(os.path.join(BUILD, "dive-chances.json")) as f:
            had = json.load(f)
        for c, more in zip(had, got):
            assert [p["push"] for p in c["points"]] == [p["push"] for p in more]
            for p, m in zip(c["points"], more):
                p.update(best=m["best"], plan=m["plan"], all=m["all"])
        what, got = "chances", had
    with open(os.path.join(BUILD, f"dive-{what}.json"), "w") as f:
        json.dump(got, f)
    if what == "chances":
        for c in got:
            print(c["name"], c["turns"], "turns", "home" if c["home"] else "lost")
            print("   " + " ".join(f"{p['turn']}:{p['air']}{'$' if p['got'] else ''}={p['asis']}/{p['could']}/{p.get('best', '')}" for p in c["points"]))
    elif what == "changes":
        for c in got:
            print(f"{c['name']}: {c['think']} s, looks {c['care']}, knew {c['knew']}\n   " + "; ".join(f"{k} {v['home']:.0f}" for k, v in c["out"].items()))
    else:
        for h in HABITS:
            print(f"{h:<38}" + " ".join("|" + "".join(f"{next((round(g['home']) for g in got if (g['wreck'], g['habit'], g['level']) == (w, h, v)), '')!s:>5}" for v in range(3)) for w in range(6)))


if __name__ == "__main__":
    main()
