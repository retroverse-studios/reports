"""What the simulated heroes of Phosphor Deep can teach: the numbers for the book Eight Heroes.

    python3 tools/study.py heroes       each hero's last dungeon, moment by moment. Writes build/study-heroes.json
    python3 tools/study.py many [N]     N whole adventures (1000) for each way of playing. Writes build/study-many.json

    python3 tools/study.py others       what two of the eight could have done instead, what a sword is worth, and the
                                        odds of every fight. Writes build/study-others.json

(PyPy runs it about ten times faster than Python, and nothing here needs more
than the standard library.)

**The heroes.** Each of the eight in tools/heroes.py is played again exactly
as before, and stopped before everything it does in its last dungeon. From
some of those moments the program plays on many times with fresh dice, and
counts how often the hero comes out alive: once playing as it always did,
once the same but standing still to let a monster come (for the first blow),
and once as a careful hero does. That one does so too, rests to nearly full
whenever it is alone, and of what sleeps in the six fixed dungeons it wakes only what it is 95%
sure to beat. In the Deep it cannot know what is behind a door. So the book can say when a hero's chances fell, and whether care would
have helped. (In the Deep, floors not reached yet are new each time too.)

**The many.** Whole adventures by the rules, one life each, the six dungeons
in the road's order and then the Deep.
"""
import json
import multiprocessing
import os
import pickle
import random
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import heroes as H          # noqa: E402
from heroes import C, M, report     # noqa: E402

BUILD = os.path.join(HERE, "..", "build")
POINTS, RUNS = 30, 200
CARE = dict(rest=.95, home=.95, sure=.95, patient=True)


def again(n):
    """Hero n's style and the seed that found it: heroes.find's search, once more."""
    _, want, order, hero, style = H.SAMPLES[n]
    for k in range(400):
        seed = (n + 1) * 10000 + k
        out = C.play(order, C.Style(random.Random(seed), **style), hero)
        for i, (state, g, floors, code, t) in enumerate(out):
            if want(t):
                return seed, order[:i + 1], hero, style, code, t
    raise LookupError(n)


def moments(n):
    """Every moment of hero n's last dungeon: what it was, and all that is needed to play on from it."""
    seed, order, hero, style, code, t = again(n)
    seen = []

    class Watching(C.Style):
        def watch(self, g):
            if g.lev.dungeon != order[-1]:
                return
            near = sorted(M.NAMES[m[2]] for m in g.mons if m and m[4] & 2 and m[4] & 1)
            seen.append((dict(turn=g.log.turns, floor=g.lev.depth, hp=g.hp, most=g.hpmax, got=bool(g.got), near=near, at=[g.px, g.py], room=g.room(g.px, g.py), gold=g.gold, atk=g.atk, dfn=g.dfn,
                              potions=g.log.potions, killed=sum(g.log.kills), guard=g.log.guard), pickle.dumps((g, self.floors, g.log))))
    end = C.play(order, Watching(random.Random(seed), **style), hero)[-1]
    assert end[3] == code, "the hero did not live the same life twice"
    return seen, style, code, t


def chance(job):
    """How often the hero comes out alive from one moment: (as it plays, the same but letting monsters come, with care)."""
    frozen, style, seed, runs = job
    out = []
    for way in (style, {**style, "patient": True}, {**style, **CARE}):
        lived = 0
        for k in range(runs):
            g, floors, log = pickle.loads(frozen)
            rnd = random.Random(seed * 1000003 + k)
            g.rng.lo, g.rng.hi = rnd.randrange(1, 256), rnd.randrange(256)
            lived += C.onward(g, floors, log, C.Style(rnd, **way))[0] != report.DEAD
        out.append(lived / runs)
    return out


def heroes(pool):
    lives = pool.map(moments, range(len(H.SAMPLES)), 1)
    jobs, at = [], []
    for n, (seen, style, _, _) in enumerate(lives):
        last = len(seen) - 1
        for i in sorted({round(last * k / POINTS) for k in range(POINTS + 1)} | set(range(max(0, last - 14), last + 1))):
            jobs.append((seen[i][1], style, n * 5000 + i, RUNS)); at.append((n, i))
    got = pool.map(chance, jobs, 2)
    out = []
    for n, (seen, style, code, t) in enumerate(lives):
        out.append(dict(name=H.SAMPLES[n][0], style=style, code=code, end=t, moments=[m for m, _ in seen], chance=[[i, *c] for (k, i), c in zip(at, got) if k == n]))
    with open(os.path.join(BUILD, "study-heroes.json"), "w") as f:
        json.dump(out, f)
    print(len(jobs), "moments,", len(jobs) * RUNS * 3, "times played on")


REST = [.2, .4, .5, .6, .7, .8, .9, .95]
WAYS = {
    **{f"rest {r}": {**CARE, "rest": r, "home": r} for r in REST},
    "careful, but hurries home": {**CARE, "home": .1}, "careful, straight down": {**CARE, "curious": 0}, "careful, every room": {**CARE, "curious": 1},
    "careful, walks up to them": {**CARE, "patient": False}, "careful, doorways": {**CARE, "door": True}, "bold": {**CARE, "sure": 0}, "careful, hard": {**CARE, "hard": True}, "careful, slow": {**CARE, "slow": True},
    "four shards": {**CARE, "curious": 1}, "five shards": {**CARE, "curious": 1}}
ORDER = {"four shards": [0, 1, 2, 3, 6], "five shards": [0, 1, 2, 3, 4, 6]}


def many(job):
    way, a, b = job
    tried, lived, how, turns, floors = Counter(), Counter(), Counter(), Counter(), Counter()
    for k in range(a, b):
        for state, g, fl, code, t in C.play(ORDER.get(way, range(7)), C.Style(random.Random(k * 7919 + 17), **WAYS[way])):
            d = t["dungeon"]
            tried[d] += 1; turns[d] += t["turns"]
            if state == report.DEAD:
                how[f"{d},{t['depth']},{int(t['got'])},{M.NAMES[t['killer']]}"] += 1
            else:
                lived[d] += 1
    return way, tried, lived, how, turns


def whole(pool, n):
    step = 50
    jobs = [(w, a, min(n, a + step)) for w in WAYS for a in range(0, n, step)]
    out = {w: [Counter() for _ in range(4)] for w in WAYS}
    for way, *parts in pool.imap_unordered(many, jobs, 1):
        for have, more in zip(out[way], parts):
            have.update(more)
    with open(os.path.join(BUILD, "study-many.json"), "w") as f:
        json.dump(dict(runs=n, ways={w: dict(zip(("tried", "lived", "how", "turns"), v)) for w, v in out.items()}), f)
    for w, (tried, lived, how, turns) in out.items():
        print(f"{w:<28}" + " ".join(f"{100 * lived[d] / tried[d]:4.0f}%" if tried[d] else "   - " for d in range(7)) + f"  home {100 * lived[6] / n:.1f}%  turns {sum(turns.values()) / n:.0f}")


# ---------------------------------------------------------------- the other ways, and the fights
OTHER_RUNS = 1000


def usual(n=200):
    """The hero who usually comes to each dungeon, one who takes care and the road in order: (world, HP, attack, defence, gold)."""
    came = {d: Counter() for d in range(7)}
    for k in range(n):
        for state, g, *_ in C.play(range(6), C.Style(random.Random(k), **{**CARE, "curious": 1})):
            if state != report.DEAD:
                came[g.lev.dungeon + 1][(g.world & 63, g.hpmax, g.atk, g.dfn, g.gold)] += 1
    return {0: (0, 12, M.P_ATK, M.P_DEF, 0), **{d: c.most_common(1)[0][0] for d, c in came.items() if c}}


def tries(job):
    """Of so many heroes who set out like this: how many were alive after each dungeon."""
    name, order, hero, style, runs, seed = job
    alive = [0] * len(order)
    for k in range(runs):
        for i, (state, *_) in enumerate(C.play(order, C.Style(random.Random(seed * 1000003 + k), **style), hero)):
            alive[i] += state != report.DEAD
    return name, [a / runs for a in alive]


def others(pool):
    who, went = usual(), {}
    for n in (3, 7):
        seed, order, hero, style, *_ = again(n)
        g = C.play(order, C.Style(random.Random(seed), **style), hero)[-2][1]
        went[H.SAMPLES[n][0]] = (g.world & 63, g.hpmax, g.atk, g.dfn, g.gold)
    a, b = went["The dragon woke"], went["The hard way"]
    hard = {**CARE, "hard": True, "slow": True}
    geared = (b[0], b[1], b[2] + 1, b[3] + 1, b[4])
    bare = lambda d, atk, dfn: (who[d][0], who[d][1], atk, dfn, who[d][4])              # noqa: E731
    jobs = [("dragon|The Deep, as they did", [6], a, CARE), ("dragon|The Ash Crypt first, then the Deep", [4, 6], a, CARE), ("dragon|The Crypt and the Black Keep first, then the Deep", [4, 5, 6], a, CARE),
            ("hard|The Goblin Warren, as they did", [3], b, hard), ("hard|The same, straight down", [3], b, {**hard, "curious": 0}),
            ("hard|The same, with healing at the normal speed", [3], b, {**hard, "slow": False}), ("hard|The same, with both switches at normal", [3], b, CARE),
            ("hard|The same, with the Barrow's sword and armour", [3], geared, hard), ("hard|The sword and armour, and both switches at normal", [3], geared, CARE),
            ("well|With the Barrow's sword and armour", [1], bare(1, 5, 3), CARE), ("well|With the sword only", [1], bare(1, 5, 2), CARE),
            ("well|With the armour only", [1], bare(1, 4, 3), CARE), ("well|With neither", [1], bare(1, 4, 2), CARE),
            *[(n + ", walking up to them", o, h, {**c, "patient": False}) for n, o, h, c in [("dragon|All six, then the Deep", [6], who[6], CARE), ("well|With the Barrow's sword and armour", [1], bare(1, 5, 3), CARE)]],
            ("dragon|All six, then the Deep", [6], who[6], CARE)]
    got = dict(pool.imap_unordered(tries, [(n, o, h, s, OTHER_RUNS, 3) for n, o, h, s in jobs], 1))
    fights = {}
    for d, (_, hp, atk, dfn, _) in who.items():             # every kind that lives there, and what rises
        kinds = {m[2] for f in range(1, M.DUNGEONS[d][2] + 1) for m in C.gen.Level(M.floor_seed(d, f), f, d).monsters if m} if d < 6 else \
                {k for f in range(1, 10) for r in [min(M.ROW_MAX, f + M.DUNGEONS[6][3])] for k in range(M.MON_FIRST[r], M.MON_FIRST[r] + M.MON_KINDS[r])} | {M.DRAGON}
        fights[d] = {M.NAMES[k]: [[round(v, 4) for v in C.duel(h, M.MONSTERS[k][2], atk, dfn, k)] for h in range(1, hp + 1)] for k in sorted(kinds | {M.DUNGEONS[d][6]})}
    with open(os.path.join(BUILD, "study-others.json"), "w") as f:
        json.dump(dict(usual=who, went=went, others={n: got[n] for n, *_ in jobs}, fights=fights), f)
    print(who, went)
    for k in got and [n for n, *_ in jobs]:
        print(f"{k:<62}", got[k])
    for d, f in fights.items():
        print(M.DUNGEONS[d][0], who[d][1:4], {k: (round(v[-1][0], 2), round(len(v) - v[-1][1])) for k, v in f.items()})


if __name__ == "__main__":
    with multiprocessing.get_context("fork").Pool(max(2, min(6, (os.cpu_count() or 2) - 2))) as pool:
        if sys.argv[1:2] == ["heroes"]:
            heroes(pool)
        elif sys.argv[1:2] == ["others"]:
            others(pool)
        else:
            whole(pool, int(sys.argv[2]) if len(sys.argv) > 2 else 1000)
