"""Simulated descents of Last Lamp Down, for the page of samples and the tests.

    python3 tools/descents.py

Nothing is played on a console here. A small model goes down and up by the game's own prices: what a
creature drops, what a lamp burns, what a furnace, a tool, a flare and a heal cost. How many creatures
a minute it beats, and how often it falls, are made up, to suit the kind of player each sample is. It
keeps its own books, and tests/descents.mjs compares them with what the page reads from the link.
Needs the lamp-down repo beside this one: its tools/report.py makes the letters, and tools/qr.py the codes.
"""
import html
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
GAME = HERE.parent / "lamp-down"
sys.path.insert(0, str(GAME / "tools"))
import gen_qr  # noqa: E402
import report  # noqa: E402
sys.path.insert(0, str(GAME / "model"))
import last_lamp_reference as ref  # noqa: E402
from gen_levels import NAMES, Level  # noqa: E402
from physics import FLOOR, ROW_OF, STOREY, Strip  # noqa: E402

DROP, CACHE, FIRE = (3, 4, 5, 6, 7), (12, 15, 18, 21, 24), (30, 40, 50, 60, 70)
PRICE, LASTS, CARRY = (30, 60, 110), (5, 6, 8, 10), 99
PICK, COAT, LAMP = 0, 1, 2


class Descent:
    def __init__(self, seed, kills=5.0, falls=.15, wants=(LAMP, COAT, PICK, LAMP, COAT, PICK, COAT, LAMP, PICK), home=60, curious=.6,
                 aim=.6, gentle=False, flares=.5, heals=.5, stop=5, code=None):
        self.r, self.kills_, self.falls_, self.wants, self.home = random.Random(seed), kills, falls, list(wants), home
        self.curious, self.aim, self.flares_, self.heals_, self.stop = curious, aim, flares, heals, stop
        self.v = {name: [0] * n for name, _, n in report.PARTS}
        self.v["gentle"] = [int(gentle)]
        self.gentle, self.cind, self.bank, self.clock, self.fed, self.lantern = gentle, 0, 0, 0, [0] * 5, 0
        self.tools, self.time, self.gain, self.burn, self.fires, self.ups = [0, 0, 0], [0] * 5, [0] * 5, [0] * 5, [0] * 5, []
        self.lost = self.found = self.swings = self.hits = self.waste = 0
        if code:                            # tools, bank and fires from a town code: the books begin here
            self.tools, self.bank, lit = list(code[0]), code[1], code[2]
            self.v["resumed"], self.v["lit"] = [1], [(1 << lit) - 1]
            for t, n in enumerate(self.tools):
                for _ in range(n):
                    self.wants.remove(t)
        self.play()

    def add(self, s, n):
        self.gain[s] += n
        self.waste += max(0, self.cind + n - CARRY)
        self.cind = min(CARRY, self.cind + n)

    def one(self, name, s, n=1):
        """A counter of one byte stops at 255, as it does on the cartridge."""
        self.v[name][s] = min(255, self.v[name][s] + n)

    def pay(self, n):
        n = min(n, self.cind)
        self.cind -= n
        return n

    def below(self, s, secs):
        """Half a minute or so in stratum s. True if she is still standing."""
        self.time[s] += secs
        self.clock += secs
        rate = LASTS[self.tools[LAMP]] * (2 if self.gentle else 1)
        want = secs / rate + (self.r.random() * 12 if s in (2, 3) else 0)
        self.burn[s] += self.pay(int(want + self.r.random()))
        for _ in range(int(self.kills_ * secs / 60 * (1 + .12 * self.tools[PICK]) + self.r.random())):
            self.one("kills", s)
            blows = self.r.choice((1, 1, 2)) + (s > 2)
            self.hits += blows
            self.swings += max(blows, round(blows / self.aim + self.r.random() - .5))
            self.add(s, DROP[s])
        if self.lantern and self.r.random() < .5:
            self.found += self.lantern
            self.waste += max(0, self.cind + self.lantern - CARRY)
            self.cind, self.lantern = min(CARRY, self.cind + self.lantern), 0
        for k in (1, 2):                        # the first cavern of a part has none
            b = s * 3 + k
            if self.r.random() < self.curious * secs / 300 and not self.v["caches"][b >> 3] >> (b & 7) & 1:
                self.v["caches"][b >> 3] |= 1 << (b & 7)
                self.add(s, CACHE[s])
        if self.r.random() < self.curious * secs / 400:
            self.v["verses"][0] |= 1 << s
        lit = bin(self.v["lit"][0]).count("1")
        if lit and self.r.random() < .25 * self.flares_ and self.cind >= 15:
            self.pay(5)
            self.one("flares", self.r.randrange(min(lit, 4)))
        if self.r.random() < .25:
            self.one("hurt", s)
            if self.r.random() < self.heals_ and self.cind >= 20:
                self.pay(10)
                self.one("heals", 0)
        if self.r.random() < self.falls_ * (.4 + .2 * s) / (1 + .5 * self.tools[COAT]) * secs / 60:
            self.one("deaths", s)
            self.one("hurt", s, 2)
            self.lost += self.lantern + self.cind - self.cind // 2
            self.lantern, self.cind = self.cind // 2, 0
            return False
        return True

    def town(self, s):
        """What is in her pocket goes to the bank, and the smith gets his."""
        while self.wants and len(self.ups) < 2 * s + 1:      # a step or two for each fire
            t = self.wants[0]
            cost = PRICE[self.tools[t]]
            if self.cind + self.bank < cost + 15:
                break
            self.wants.pop(0)
            own = min(cost, self.cind)
            self.cind -= own
            self.bank -= cost - own
            self.tools[t] += 1
            self.ups.append((t + 1, self.clock))
        self.bank += self.cind
        self.cind = 0
        need = FIRE[s] - self.fed[s]
        take = min(CARRY, self.bank)
        if self.bank >= need + 20:
            self.bank, self.cind = self.bank - take, take
            return True
        self.cind = min(15, self.bank)
        self.bank -= self.cind
        return False

    def play(self):
        s = bin(self.v["lit"][0]).count("1")
        while s < self.stop and self.clock < 9000:          # two hours and a half, and then they leave it
            ready = self.town(s)
            self.one("trips", s)
            up = True
            if ready:                       # straight down, and feed it
                for _ in range(3):
                    up = up and self.below(s, self.r.randrange(25, 45))
                while up and self.cind >= 5 and self.fed[s] < FIRE[s]:
                    self.fed[s] += self.pay(5)
                if self.fed[s] >= FIRE[s]:
                    self.v["lit"][0] |= 1 << s
                    self.fires[s] = self.clock
                    s += 1
            else:
                for _ in range(12):
                    up = self.below(s, self.r.randrange(20, 40))
                    if not up or self.cind >= self.home:
                        break

    def books(self):
        return dict(time=self.time, gain=self.gain, burn=self.burn, fires=self.fires, lost=self.lost, found=self.found, swings=self.swings, hits=self.hits,
                    bank=self.bank, kept=self.cind + self.lantern + self.waste, fed=sum(self.fed), part=sum(f for f in self.fed if 0 < f) - sum(FIRE[i] for i in range(5) if self.fires[i]),
                    tooled=sum(self.price()), tools=self.tools, ups=[list(u) for u in self.ups], falls=self.v["deaths"], kills=self.v["kills"], hurt=self.v["hurt"], trips=self.v["trips"],
                    verses=bin(self.v["verses"][0]).count("1"), opened=sum(bin(b).count("1") for b in self.v["caches"]), flares=self.v["flares"], heals=self.v["heals"][0],
                    code=ref.encode(self.tools, self.v["verses"][0], self.v["lit"][0], self.bank), lit=self.v["lit"][0], gentle=self.gentle, resumed=bool(self.v["resumed"][0]))

    def price(self):
        have = [n - sum(u[0] - 1 == t for u in self.ups) for t, n in enumerate(self.tools)]
        for t, _ in self.ups:
            yield PRICE[have[t - 1]]
            have[t - 1] += 1

    def link(self):
        two = lambda ns: [b for n in ns for b in (n & 255, n >> 8)]
        ups = self.ups + [(0, 0)] * (9 - len(self.ups))
        v = dict(self.v, tools=self.tools, bank=two([self.bank]), time=two(self.time), gain=two(self.gain), burn=two(self.burn), swings=two([self.swings]), hits=two([self.hits]),
                 lost=two([self.lost]), found=two([self.found]), fires=two(self.fires), ups=[u[0] for u in ups], upt=two([u[1] for u in ups]))
        return report.letters([report.EDITION] + [b for name, _, n in report.PARTS for b in v[name]])


KINDS = [
    ("The careful one", "Banks at sixty, buys the lamp first, and looks in every corner.", dict(seed=11, falls=.05, curious=1.2, aim=.8)),
    ("The one in a hurry", "Straight down, few stops, and never mind the verses.", dict(seed=23, kills=7.5, falls=.14, home=85, curious=.12, heals=.3)),
    ("The one who stayed too long", "Goes on with ninety in the pocket, and is carried home a good deal.", dict(seed=35, kills=5, falls=.3, home=95, curious=.5, aim=.33)),
    ("Only for the story", "The gentle lamp, and time to read.", dict(seed=47, kills=4, falls=.1, gentle=True, curious=1.5, aim=.5)),
    ("From a town code", "Began again with two fires lit. The book starts there.", dict(seed=59, falls=.12, code=((1, 1, 2), 64, 2))),
    ("Not finished", "Three fires lit, and the code scanned from the town.", dict(seed=61, falls=.12, stop=3)),
]


def survey(seed, ways, lit, verses, caches, tools=(1, 1, 2)):
    """A survey: for each cavern in `ways`, she goes to that many places picked by chance, by the shortest way."""
    r, walked, levels = random.Random(seed), [0] * 90, {n: Level(n) for n in NAMES}
    for name, many in ways.items():
        lv, i = levels[name], NAMES.index(name)
        starts = [(s, c) for k, s, c, _ in lv.things if k == "lift"] + [(to[1], to[2]) for o in levels.values() for *_, to in o.things if to and to[0] == name]
        strip, todo = Strip(lv.walls, lv.ropes), [(c * 4 - 2, s * STOREY + FLOOR) for s, c in starts[:None if many > 99 else 1]]
        back = {p: None for p in todo}
        for p in todo:
            for q in sorted(strip.moves(*p, updraft=lit > 1)):
                if q not in back:
                    back[q] = p
                    todo.append(q)
        for p in r.sample(todo, min(many, len(todo))):
            while p:
                row, ten = ROW_OF[p[1] - 1] // 4, (p[0] + 4) // 4 // 10
                walked[i * 6 + row * 2 + ten // 8] |= 128 >> ten % 8
                p = back[p]
    game = [*tools, (1 << min(4, lit)) - 1, (1 << lit) - 1, 40, 0, caches & 255, caches >> 8, verses] + [0] * 10
    return report.letters([report.SURVEY_EDITION] + game + [0] + walked), dict(walked=walked, verses=verses, caches=caches, lit=(1 << lit) - 1)


SURVEYS = [
    ("The first evening", "Two caverns, and a door that leads somewhere else.", (3, {"1a": 14, "1c": 3}, 0, 0, 0)),
    ("Half way down", "Three parts, most of the corners, and some things left behind.", (8, {"1a": 9, "1b": 9, "1c": 8, "2a": 8, "2b": 5, "2c": 6, "3a": 4}, 2, 1, 0b11)),
    ("Everywhere", "All fifteen caverns. This one gives the whole shaft away.", (5, {n: 9999 for n in NAMES}, 5, 31, 0x7FFF & ~1 & ~(1 << 3) & ~(1 << 6) & ~(1 << 9) & ~(1 << 12))),
]


def drawing(link):
    grid = gen_qr.squares(link)
    n = len(grid)
    d = "".join(f"M{x + 4} {y + 4}h1v1h-1z" for y, row in enumerate(grid) for x, on in enumerate(row) if on)
    return f'<svg class="qr" viewBox="0 0 {n + 8} {n + 8}" role="img" aria-label="QR code of this descent"><path fill="#fff" d="M0 0h{n + 8}v{n + 8}H0z"/><path d="{d}"/></svg>'


def samples():
    """The page of samples: the eight games in the book Eight Descents, which programs played on the cartridge."""
    import descent_words
    data = json.loads((GAME / "book" / "descents.json").read_text())
    items = []
    for c in descent_words.chapters(data):
        g = data["eight"][c["key"]]
        items.append(f'<li><a href="./?look#{g["link"]}">{html.escape(c["title"])}</a><span>{html.escape(c["line"])} <a href="./?look#{g["survey"]}">Her survey</a></span>{drawing(g["link"])}</li>')
    (HERE / "site" / "last-lamp-down" / "samples.html").write_text(f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Eight descents</title><link rel="icon" href="../icon.svg" type="image/svg+xml"><link rel="stylesheet" href="../fonts/fonts.css"><link rel="stylesheet" href="../shell.css"><link rel="stylesheet" href="game.css">
<body class="page-last-lamp-down"><header class="top"><div class="wrap"><a class="brand" href="./">Last Lamp Down: your Lamplighter’s Log</a></div></header>
<main class="wrap"><h1>Eight descents</h1><p>Programs played these on the cartridge itself, with the joystick and nothing else. Each has its own habits. Open one, or point a phone's camera at its code. The surveys show where things lie, so skip them if you would rather find your own way.</p>
<p>The book <a href="https://last-lamp-down.retroverse.studio/eight-descents.html">Eight Descents</a> follows each of them down and says what it cost.</p>
<ul class="samples">{"".join(items)}</ul></main>
<footer class="wrap small"><p>Made with the help of generative AI models, under the direction of Michael Borck. <a href="../ai-use.html">How AI was used</a>.</p></footer></body></html>
""")


def main():
    runs = []
    for name, what, kw in KINDS:
        g = Descent(**kw)
        link = g.link()
        runs.append([link, g.books()])
    for seed in range(200):
        r = random.Random(seed)
        g = Descent(seed + 1000, kills=r.uniform(3.5, 9), falls=r.uniform(0, .2), home=r.choice((40, 60, 80, 95)), curious=r.uniform(0, 1.5), aim=r.uniform(.3, .95), gentle=r.random() < .2,
                    wants=r.choice(([], [LAMP] * 3, [COAT, LAMP, PICK] * 3)), flares=r.random(), heals=r.random(), stop=r.choice((1, 2, 3, 4, 5, 5, 5)), code=None)
        runs.append([g.link(), g.books()])
    maps, extra = [survey(*a) for _, _, a in SURVEYS], random.Random(7)
    for seed in range(20):
        maps.append(survey(seed, {n: extra.randint(1, 5) for n in extra.sample(NAMES, extra.randint(1, 6))}, extra.randint(0, 5), extra.randrange(32), extra.randrange(1 << 15)))
    (HERE / "build").mkdir(exist_ok=True)
    (HERE / "build" / "surveys.json").write_text(json.dumps(maps))
    (HERE / "build" / "descents.json").write_text(json.dumps(runs))
    samples()
    for (name, _, _), (link, b) in zip(KINDS, runs):
        print(f"{name}: {len(link)} letters, {sum(b['time']) // 60} min, falls {sum(b['falls'])}, won {sum(b['gain'])}, burned {sum(b['burn'])}, verses {b['verses']}, tools {b['tools']}")


if __name__ == "__main__":
    main()
