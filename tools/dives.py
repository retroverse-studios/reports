"""Wake Diver's page: the wrecks as the page needs them, and dives made by programs to look at.

    python3 tools/dives.py rules        writes site/wake-diver/edition-N.js
    python3 tools/dives.py              writes site/wake-diver/samples.html, with a QR code for each

The dives are made by the wake-diver repo's own model of the rules
(tests/test_dive.py there), which the cartridge is checked against. The divers
are from here: some know the ship, some feel their way, some hurry. The dives
are looked for, so that the page has each wreck and each way a dive can end.
Nothing here is from a real dive. build/dives.json has the same dives and some
hundreds more, for tests/dives.mjs.

A link says which edition of the wrecks it was made with, so an edition that
has been written is never changed: the program stops if it would be.
"""
import html
import importlib
import json
import multiprocessing
import os
import random
import sys
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, "..", "site", "wake-diver")
GAME = os.path.join(HERE, "..", "..", "wake-diver")
for path in ("tests", "tools", os.path.join("kit", "tools")):
    sys.path.insert(0, os.path.join(GAME, path))
sys.path.insert(0, os.path.join(HERE, "..", "..", "keepers", "shared", "qr"))
import report as R          # noqa: E402  (the wake-diver repo's)

T = V = None
FRAMES = 60
SEAS = ["Coral Sea", "North Atlantic", "Mediterranean", "Indian Ocean", "Pacific, the Galápagos", "Southern Ocean"]
SHIPS = ["coastal steamer", "lighthouse tender", "grain ship", "liner", "trading schooner", "on no list"]
SANK = [1931, 1958, 1949, 1924, 1912, None]
SALVAGE = ["the pay chest", "the lens", "the ship's bell", "the strongbox", "the pay chest", "Calder's tank"]


def wreck(n):
    """The tests' model, for wreck n. They make one wreck to a program, so each worker does one."""
    global T, V
    os.environ["WRECK"] = str(n)
    V = importlib.import_module("views")
    T = importlib.import_module("test_dive")


# ---------------------------------------------------------------- a diver
class Diver:
    """knows: how much of the ship it remembers from earlier dives, 0 to 1. care: how often it looks before it swims, 0 to 1. think: seconds a turn."""

    def __init__(self, seed, level, knows, care, think, current=False):
        self.rnd = q = random.Random(seed)
        self.level, self.care, self.think = level, care, think
        self.d = T.Dive(level, current=current, rnd=q.randrange(1, 256))
        self.current = current
        self.log, self.frames, self.lamps, self.pushes = R.Log(V, level), 0, 0, 0
        self.known, self.been, self.led, self.blocked = {self.d.pos}, {self.d.pos}, {}, {}
        self.known |= {p for p, hull in enumerate(T.GRID) if not hull and q.random() < knows}
        self.tool = V.find("H")
        self.see()

    # ---- what it knows
    def see(self):
        p = self.d.pos
        self.been.add(p)
        far = 1 if V.dark_at(p) else 3
        for s in V.STEP:
            q = p
            for _ in range(far):
                q += s
                if T.GRID[q]:
                    break
                self.known.add(q)

    def swim(self, q):
        """Where a step onto q ends, as far as it knows."""
        q = self.led.get(q, q)
        return q ^ 128 if q in V.ladders() else q

    def way(self, goals):
        """The first step on the shortest way to one of goals through what it knows, or None."""
        start, came, todo = self.d.pos, {self.d.pos: None}, deque([self.d.pos])
        while todo:
            p = todo.popleft()
            if p != start and p in goals:
                while came[p][0] != start:
                    p = came[p][0]
                return came[p][1]
            order = [0, 1, 2, 3]
            self.rnd.shuffle(order)
            for d in order:
                t = p + V.STEP[d]
                if t not in self.known or T.GRID[t] or self.blocked.get(t, 0) > self.pushes:
                    continue
                q = self.swim(t)
                if q not in came:
                    came[q] = (p, d)
                    todo.append(q)
        return None

    def goal(self):
        d = self.d
        if d.got:
            return {T.START}
        want = []
        if d.spears == T.LYING and (not V.TANK or d.air < 128):
            want.append(self.tool)
        if V.FINDS and self.care > .5:
            want += [p for p, bit in ((T.LAMP, 1), (T.SLATE, 2)) if not d.trail & bit]
        for p in want + [T.CHEST]:
            if p in self.known and self.way({p}) is not None:
                return {p}
        new = {p for p in self.known if p not in self.been and p not in V.ladders()}
        if new and self.way(new) is not None:
            return new
        return {p ^ 128 for p in V.ladders()} | {p for p in self.known if p not in self.been}

    # ---- what it does
    def push(self, k):
        before = self.d.clone()
        self.d.push(k, self.rnd.randrange(1, 256))
        self.pushes += 1
        self.log.push(before, self.d, k)
        if not self.d.state:
            self.time(20 + self.rnd.expovariate(1 / (self.think * FRAMES)) if k in "UDW" else 16)

    def time(self, frames):
        self.frames += frames
        while self.frames >= self.d.air_time[self.level] and not self.d.state:
            self.frames -= self.d.air_time[self.level]
            self.d.tick()
            self.log.fell(self.d)

    def face(self, d):
        while self.d.facing != d and not self.d.state:
            self.push("R" if (d - self.d.facing) & 3 != 3 else "L")

    def hurts(self, k):
        c = self.d.clone()
        c.act(k, 1)
        return c.hurts > self.d.hurts

    def turn(self):
        d, looks = self.d, self.rnd.random() < self.care
        if d.spears in (1, 2, 3) and looks:
            for way in range(4):
                c = d.clone()
                c.facing = way
                if c.aim():
                    self.face(way)
                    if d.aim():
                        return self.push("W")
                    break
        way = self.way(self.goal())
        if way is None:
            self.blocked.clear()
            return self.push("W")
        t = d.pos + V.STEP[way]
        if t in d.grown():
            weed = not V.HERD or d.blockers()[t] == V.K_WEED
            if weed and V.KNIFE and d.spears == 0:
                self.face(way)
                return self.push("W")
            self.blocked[t] = self.pushes + (30 if weed else 9999)
            return None
        if V.HERD and d.jdir and t in T.HUSH and looks:      # tread softly near a sleeper
            return self.push("W")
        if d.facing ^ 2 == way and self.rnd.random() < .3:
            k = "D"
        else:
            self.face(way)
            k = "U"
        if d.state:
            return None
        if looks and self.hurts(k):
            if V.dark_at(d.pos) and V.HAS_SHARK and d.lamp:
                d.set_lamp(False)
                self.lamps += 1
            if not self.hurts("W"):
                return self.push("W")
            away = [w for w in range(4) if not T.GRID[d.pos + V.STEP[w]] and d.pos + V.STEP[w] not in d.grown()]
            for w in away:
                c = d.clone()
                c.facing = w
                h = c.hurts
                c.act("U", 1)
                if c.hurts == h:
                    self.face(w)
                    k = "U"
                    break
        elif not d.lamp and self.rnd.random() < .3:
            d.set_lamp(True)
        was = d.pos
        self.push(k)
        if d.pos != was and V.DOORS and t in V.DOORS:
            self.led[t] = T.WIRES[d.jdir >> 3].get(t, t)
        self.see()
        return None

    def dive(self):
        for _ in range(3000):
            if self.d.state:
                break
            self.turn()
        d = self.d
        facts = dict(wreck=V.WRECK, level=self.level, home=int(d.state == 2), got=d.got, air=d.air, lamp=min(15, self.lamps), current=int(self.current),
                     wiring=d.jdir >> 3 if V.DOORS else 0, depth=d.jwait // 3 if V.DOORS else 0, turns=self.log.turns)
        assert d.state, "a dive that never ended"
        link = R.pack(facts)
        back = R.unpack(link)
        assert back.pop("short") or back == facts, link
        return link, dict(facts, trail=d.trail, counts={k: v for k, v in d.counts.items() if v}, swum=sorted(d.swum), end=d.pos, depth_m=V.DEPTHS[d.jwait // 3] if V.DOORS else V.DEPTH)


KINDS = [(1, .97, .35), (1, .9, .8), (.7, .9, .9), (.6, .6, .7), (0, .3, .4), (1, .5, .25), (0, .9, .8)]       # knows, care, think


def one(n, level=None, kind=None):
    q = random.Random(n)
    level = q.randrange(3) if level is None else level
    knows, care, think = KINDS[q.randrange(len(KINDS)) if kind is None else kind]
    return Diver(n, level, knows, care, think, bool(V.WEED and q.random() < .5)).dive()


bites = lambda f: sum(R.STUNG <= t <= R.EEL for t in f["turns"])        # noqa: E731
SAMPLES = [                                         # name, wreck, level, kind, what we look for
    ("First time down", 0, 0, 2, lambda f: f["home"] and bites(f) == 1 and R.SPEARED_FIRST in f["turns"] and len(f["swum"]) > 60),
    ("Ten feet from the ladder", 0, 1, 3, lambda f: not f["home"] and f["got"] and f["end"] < 128 and bites(f) >= 1),
    ("By her lamp", 1, 1, 2, lambda f: f["home"] and f["lamp"] >= 1 and "took the tank" in f["counts"]),
    ("The weed closes in", 2, 2, 2, lambda f: f["home"] and f["current"] and f["counts"].get("cut weed", 0) >= 3),
    ("She sings", 3, 1, 4, lambda f: not f["home"] and R.SECOND in f["turns"] and any(p >= 128 for p in f["swum"])),
    ("One wakes, they all wake", 4, 1, 3, lambda f: f["home"] and R.WOKE in f["turns"] and R.FIRST in f["turns"]),
    ("All of her trail", 5, 1, 2, lambda f: f["home"] and f["trail"] == 3),
    ("The doors lie", 5, 2, 3, lambda f: not f["home"] and f["trail"] == 1 and f["counts"].get("led elsewhere", 0) >= 4)]


def job(a):
    n, what = a
    wreck(n)
    if what is None:
        return [one(1000 * (n + 1) + k) for k in range(50)]
    name, _, level, kind, want = SAMPLES[what]
    for k in range(500):
        link, f = one(100000 * (what + 1) + k, level, kind)
        if want(f):
            return link, f
    return name, None


# ---------------------------------------------------------------- the pages
def rules():
    wreck(0)
    out = []
    for n, w in enumerate(V.WRECKS):
        V.use(n)
        out.append(dict(name=w["title"].title() if n != 5 else "No name", ship=SHIPS[n], sea=SEAS[n], sank=SANK[n], depth=w["depth"] if n != 5 else None, maze=w["maze"], salvage=SALVAGE[n],
                        tool="tank" if V.TANK else "knife" if V.KNIFE else "harpoon", dark=V.DARK, flow=V.FLOW))
        if n == 5:
            out[-1].update(depths=w["depths"], wirings=[sorted(m.items()) for m in V.wirings()])
    data = dict(wrecks=out, hurt=T.HURT, cut=T.CUT, tank=V.TANK_AIR, air=V.AIR_TIME_30)
    path = os.path.join(SITE, f"edition-{R.EDITION}.js")
    text = f"// Edition {R.EDITION} of the wrecks of Wake Diver. Written by tools/dives.py. Dives made in it need it, so it never changes.\nexport default " + json.dumps(data, separators=(",", ":"), ensure_ascii=False) + ";\n"
    if os.path.exists(path) and open(path, encoding="utf-8").read() != text:
        sys.exit(f"{path} has other wrecks. An edition never changes: give the new one a number of its own")
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"edition {R.EDITION}: {len(text)} bytes")


def code(link):
    """The link's QR code as an SVG, the squares the cartridge draws."""
    send = importlib.import_module("send")
    g = send.squares(link)
    n = len(g)
    path = "".join(f"M{x + 4} {y + 4}h1v1h-1z" for y in range(n) for x in range(n) if g[y][x])
    return f'<svg class="qr" viewBox="0 0 {n + 8} {n + 8}" role="img" aria-label="QR code of this dive"><path fill="#fff" d="M0 0h{n + 8}v{n + 8}H0z"/><path d="{path}"/></svg>'


def main():
    jobs = [(s[1], k) for k, s in enumerate(SAMPLES)] + [(n, None) for n in range(6)]
    with multiprocessing.get_context("spawn").Pool(6, maxtasksperchild=1) as pool:      # a worker a wreck
        got = pool.map(job, jobs, 1)
    told, more = got[:len(SAMPLES)], [v for g in got[len(SAMPLES):] for v in g]
    if missing := [k for k, f in told if f is None]:
        sys.exit(f"no such dive: {missing}")
    names = ["Kittiwake", "Wick", "Plenty", "Evensong", "Dulcie May", "No name"]
    rows = []
    for (name, *_), (link, f) in zip(SAMPLES, told):
        what = f"{names[f['wreck']]}, {('easy', 'normal', 'hard')[f['level']]}. " + (f"Home with the salvage and {f['air']} air left" if f["home"] else "Out of air" + (", with the salvage aboard" if f["got"] else ""))
        print(f"{name:<28}{len(link):>4} letters, {len(f['turns']):>4} turns  {what}")
        rows.append(f'<li><a href="./?look#{link}">{html.escape(name)}</a><span>{what}</span>{code(link)}</li>')
    page = f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Simulated dives</title><link rel="icon" href="../icon.svg" type="image/svg+xml"><link rel="stylesheet" href="../fonts/fonts.css"><link rel="stylesheet" href="../shell.css"><link rel="stylesheet" href="game.css">
<body class="page-wake-diver"><header class="top"><div class="wrap"><a class="brand" href="./">Wake Diver: your dive log</a></div></header>
<main class="wrap"><h1>Simulated dives</h1><p>Programs made these, by the game's own rules. Nobody's real dive is here: "you" is the program. Open one, or point a phone's camera at its code.</p>
<ul class="samples">{''.join(rows)}</ul></main><footer class="wrap small"><p>Made with the help of generative AI models, under the direction of Michael Borck. <a href="../ai-use.html">How AI was used</a>.</p></footer></body></html>"""
    with open(os.path.join(SITE, "samples.html"), "w", encoding="utf-8") as f:
        f.write(page)
    os.makedirs(os.path.join(HERE, "..", "build"), exist_ok=True)
    with open(os.path.join(HERE, "..", "build", "dives.json"), "w") as f:
        json.dump(dict(samples=told, more=more), f)
    print(f"{len(more)} more for the test: {sum(f['home'] for _, f in more)} home. The longest link {max(len(k) for k, _ in more)} letters")


if __name__ == "__main__":
    rules() if sys.argv[1:] == ["rules"] else main()
