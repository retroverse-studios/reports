"""Last Spur's page: the basin as the page needs it, and rides made by programs to look at.

    python3 tools/rides.py rules        writes site/last-spur/edition-N.js
    python3 tools/rides.py              writes site/last-spur/samples.html, with a QR code for each

The rides are made by the last-spur repo's own model of the rules (model/ there), which the cartridge is
checked against, and the links by its rom/tools/report.py. The riders are from here: each has a list of
people to see and a way of answering them. Nothing here is from a real ride. build/rides.json has the same
rides and some more, for tests/rides.mjs.

A link says which edition it was made with, so an edition that has been written is never changed: the
program stops if it would be.
"""
import html
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, "..", "site", "last-spur")
GAME = os.path.join(HERE, "..", "..", "last-spur")
sys.path[:0] = [GAME, os.path.join(GAME, "rom", "tools")]
import gen_qr  # noqa: E402
import report as R  # noqa: E402
from model import basin as B, game as G, riders as P, tales as T  # noqa: E402

TOOLS = ["wire cutters", "a splicer", "field glasses", "heavy iron", "a gold pan"]
CALLED = {"Retired Lineman": "Old Tom's cabin", "East Spur Depot": "East Spur"}


class Ride:
    """A rider: likes, the answers to give when they are offered, and who to go and see, in order."""

    def __init__(self, seed, number, likes, errands, ending=None, until=200, hint="LEAVE"):
        self.g, self.likes, self.errands = G.Game(seed), likes, list(errands)
        self.ending, self.until, self.number = ending, until, number
        self.g.look_around()
        self.days, self.steps, self.ranks = {}, [0] * 9, [0] * 4
        self.gold = self.jobs = self.lost = self.falls = 0
        self.rich, self.rnd, self.refill = 0, random.Random(seed), False

    def note(self):
        """What the cartridge's journal.inc writes down."""
        g = self.g
        day = min(g.day, 254)
        for f in g.tale.flags:
            self.days.setdefault(f, day)
        for v, n in ((self.steps, g.story), (self.ranks, g.rank)):
            for i in range(n):
                v[i] = v[i] or day
        if g.dust and not self.gold:
            self.gold = day
        self.rich = max(self.rich, g.cash)

    def talk(self, out):
        """Answer until they are done."""
        g, asked = self.g, set()
        for _ in range(40):
            self.note()
            if out[0] != "page":
                return
            name = out[1]
            p = T.PAGES[name]
            steps = p["do"]
            ch = T.choices(g, name)
            if ch:
                fresh = [c for c in ch if (name, c[0]) not in asked] or ch
                pick = next((c for like in self.likes for c in fresh if c[0] == like), None) or fresh[-1]
                asked.add((name, pick[0]))
                steps = pick[1]
            out = T.run(g, steps, True)

    def look(self):
        g = self.g
        if g.dust == 0 and g.has_tool("gold_pan") and g.sector().water == "creek":
            g.pan()
        if g.at_camp:
            _, name = T.camp_night(g)
            if name and name != "NOKEY":
                self.talk(T.enter(g, name))

    def errand(self):
        """Ride to the next person on the list, and talk to them."""
        g = self.g
        where, how = self.errands[0]
        if g.pos != B.BY_NAME[where].pos:
            return P._travel_toward(g, B.BY_NAME[where].pos)
        self.errands.pop(0)
        name = T.fire(g) if how == "FIRE" else how
        if name:
            self.talk(T.enter(g, name))

    def go(self):
        g, n = self.g, 0
        while g.ending is None and g.day < self.until and n < 4000:
            n += 1
            before = g.stats["showdowns"] - g.stats["showdowns_won"], g.stats["collapses"]
            self.turn()
            lost = g.stats["showdowns"] - g.stats["showdowns_won"] - before[0]
            self.lost += lost
            self.falls += g.stats["collapses"] - before[1] - lost
            self.look()
            self.note()
        return self

    def turn(self):
        g = self.g
        P._shop_for_story(g)
        if not g.has_tool("gold_pan") and g.cash >= 60 and B.BY_POS.get(g.pos) in B.TOWNS:
            g.buy_tool("gold_pan")
        if (self.ending or g.story < 2) and g.advance_story(self.ending or "PULL"):
            return None
        if g.contract is not None and g.pos == g.contract.target_pos:
            g.complete_contract()
            self.jobs += 1
            return None
        if g.pos[1] >= 4:
            self.refill = g.water <= 2 or (self.refill and g.water < G.CANTEEN_CAP[g.canteen] - 1)
            if self.refill:
                return P._travel_toward(g, P._nearest_water_pos(g.pos))
        if self.errands and g.day > 2:
            return self.errand()
        aim = P._story_target(g) if self.ending else None
        if aim is not None:
            salt = aim == B.BY_NAME["Hidden Valley"].pos and g.pos[1] <= 4
            if g.pos == aim or (salt and g.pos[1] == 4 and g.tick >= 6 and g.water >= 10):
                return g.make_camp(cold=False)
            return P._travel_toward(g, aim, salt_push=salt)
        if g.contract is not None:
            return P._travel_toward(g, g.contract.target_pos)
        here = B.BY_POS.get(g.pos)
        if here is None or here.tier != "town":
            return P._travel_toward(g, B.nearest_town(g.pos).pos)
        if not g.take_contract():
            return P._travel_toward(g, B.TOWNS[(here.id + 1) % len(B.TOWNS)].pos)
        return None

    def link(self, old=False):
        """The letters the cartridge would send. old: a game that was saved before there was a journal."""
        g = self.g
        bits = lambda n, on: [sum(1 << (i & 7) for i in on if i >> 3 == b) for b in range(n)]      # noqa: E731
        high = lambda n, on: [sum(0x80 >> (i & 7) for i in on if i >> 3 == b) for b in range(n)]   # noqa: E731
        two = lambda v: [v & 255, v >> 8]                                                          # noqa: E731
        was = lambda v, n: [255] * n + [0] * (len(v) - n) if old else v                            # noqa: E731
        return R.letters(R.data(
            seed=two(g.seed), at=list(g.pos), day=[g.day], gear=[g.canteen << 4 | g.horse], id=[self.number],
            charted=high(32, [y * 16 + x for x, y in g.charted]), known=high(3, g.known_landmarks), cash=two(g.cash),
            tools=[g.tools], rep=[g.rep_range << 4 | g.rep_iron], xp=[min(255, g.xp)], rank=[g.rank], story=[g.story],
            dust=[g.dust], nan=[g.nan_fires], won=[min(255, g.stats["showdowns_won"])], flags=bits(8, [T.F[f] for f in g.tale.flags]),
            steps=was(self.steps, g.story), ranks=was(self.ranks, g.rank), lost=[0 if old else self.lost], falls=[0 if old else self.falls],
            jobs=[0 if old else self.jobs], rich=two(0 if old else self.rich), gold=[0 if old else self.gold],
            days=[0 if old else self.days.get(f, 0) for f in R.DATED]))

    def facts(self, old=False):
        g = self.g
        return dict(seed=g.seed, x=g.pos[0], y=g.pos[1], day=g.day, horse=g.horse, canteen=g.canteen, cash=g.cash, iron=g.rep_iron,
                    range=g.rep_range, rank=g.rank, story=g.story, dust=g.dust, won=g.stats["showdowns_won"], old=old,
                    flags=sorted(g.tale.flags), charted=sorted(y * 16 + x for x, y in g.charted), known=sorted(g.known_landmarks),
                    days={} if old else {f: self.days[f] for f in R.DATED if f in self.days})


KIND = ["HELP HER LOOK", "WILL YOU SWEAR TO IT?", "GIVE IT TO THE MARSHAL", "WHICH WAY DID THEY GO?", "I WILL TALK TO HIM", "TELL HIM ALL OF IT",
        "TELL WENDELL", "YOU NEVER SAW IT", "DIG", "WHO SAW HER DO IT?", "WHERE DOES HE DRINK?", "COME AND BE ALIVE", "LET LEM TELL IT",
        "$5 FOR THE TRAIN HOME", "WHAT'S IN THE POT?", "STIR (A QUARTER DAY)", "I'LL CARRY IT", "NIGHT TRAIN, $15",
        "HOW CAN I HELP?", "I WILL LOOK INTO IT", "CUT THE STRAP", "SHOOT THE LOCK", "TAKE THE ONE LETTER", "READ THE LETTER OUT"]
HARD = ["HELP HER LOOK", "WILL YOU SWEAR TO IT?", "SELL IT TO MR. LISLE", "WHICH WAY DID THEY GO?", "THEY GO BACK TODAY", "TELL WENDELL",
        "TAKE THE $100", "WHERE IS SHE?", "YOU'RE COMING WITH ME", "FEED HIM, LET HIM GO"]
WILD = ["HELP HER LOOK", "WILL YOU SWEAR TO IT?", "WHO ELSE WANTS IT?", "PRINT IT", "TELL WENDELL", "YOU NEVER SAW IT", "USE THE OLD POWDER",
        "DRAW", "SAY THEY ARE GONE", "WHICH WAY DID THEY GO?", "I WILL TALK TO HIM", "I'LL CARRY IT", "SEND IT BY WIRE"]
BOX = [("Stagecoach Wreck", "FIRE"), ("Stagecoach Wreck", "FIRE"), ("Horse Thief Hollow", "FIRE"), ("Brimstone", "DEPOT")]
FLOCK = [("Preacher's Rock", "FIRE"), ("Outlaw Ridge", "FIRE"), ("Preacher's Rock", "FIRE")]
MINE = [("Old Mine Shaft", "FIRE"), ("Brimstone", "BAR"), ("Old Mine Shaft", "FIRE")]
BOUNTY = [("Hangman's Notch", "FIRE"), ("Dry Well Canyon", "FIRE"), ("Bitter Springs", "BAR"), ("Hangman's Notch", "FIRE")]
DOCTOR = [("Alkali Spring", "FIRE"), ("Redwater", "DEPOT"), ("East Spur Depot", "BAR"), ("Redwater", "DEPOT")]
LATER = [("Redwater", "DEPOT"), ("Alkali Spring", "FIRE")]
WELL = [("Coyote Wells", "FIRE"), ("Stagecoach Wreck", "FIRE"), ("Coyote Wells", "FIRE")]
JACK = [("Red Jack's Roost", "FIRE")]
SAMPLES = [
    ("Three days out of Redwater", "Somebody who has only just got off the train.", dict(seed=0x1879, number=41, likes=KIND, errands=[], until=4), False),
    ("Everybody's friend", "Six stories, all of them ended kindly, and then the long ride north.",
     dict(seed=0x1879, number=101, likes=KIND, errands=WELL + BOX + FLOCK + MINE + DOCTOR + BOUNTY + LATER, ending="PULL"), False),
    ("A hundred dollars at a time", "This one took the money, every time it was offered.",
     dict(seed=0x2B07, number=7, likes=HARD, errands=BOX + MINE + FLOCK + BOUNTY[:2], ending="SPLICE"), False),
    ("No friend of the railway", "Red Jack's press, the old powder, and a man named Quill.",
     dict(seed=0x0C11, number=83, likes=WILD, errands=BOX + JACK + MINE + BOUNTY[:2] + BOUNTY[3:] + FLOCK, until=60), False),
    ("An old saved game", "Saved before the game kept a journal. What was done is there, but not when.",
     dict(seed=0x7A55, number=19, likes=KIND, errands=FLOCK + BOX, until=40), True),
]


def rules():
    out = dict(parts=[[p[0], p[3]] for p in R.PARTS], flags=T.FLAGS, dated=R.DATED, tools=TOOLS,
               places=[dict(name=CALLED.get(m.name, m.name), x=m.pos[0], y=m.pos[1]) for m in B.LANDMARKS],
               wires=[[a, b] for a, b, _ in B.TELEGRAPH_SPANS])
    path = os.path.join(SITE, f"edition-{R.EDITION}.js")
    text = (f"// Edition {R.EDITION} of Last Spur's report. Written by tools/rides.py. Rides made in it need it, so it never changes.\nexport default "
            + json.dumps(out, separators=(",", ":"), ensure_ascii=False) + ";\n")
    if os.path.exists(path) and open(path, encoding="utf-8").read() != text:
        sys.exit(f"{path} says something else. An edition never changes: give the new one a number of its own")
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"edition {R.EDITION}: {len(text)} bytes")


def code(link):
    """The link's QR code as an SVG, the squares the cartridge draws."""
    g = gen_qr.squares(link)
    n = len(g)
    path = "".join(f"M{x + 4} {y + 4}h1v1h-1z" for y in range(n) for x in range(n) if g[y][x])
    return f'<svg class="qr" viewBox="0 0 {n + 8} {n + 8}" role="img" aria-label="QR code of this ride"><path fill="#fff" d="M0 0h{n + 8}v{n + 8}H0z"/><path d="{path}"/></svg>'


def main():
    rows, told = [], []
    for name, what, how, old in SAMPLES:
        r = Ride(**how).go()
        g, link = r.g, r.link(old)
        ends = [f for f in ("CW_DONE", "R_REPLY", "P_DONE", "S_DONE", "M_DONE", "N_DONE") if f in g.tale.flags]
        print(f"{name:<30} day {g.day:>3}  story {g.story}  ${g.cash:<4} {len(g.charted):>3} squares  won {g.stats['showdowns_won']} lost {r.lost}  {' '.join(ends)}  left {len(r.errands)}")
        rows.append(f'<li><a href="./?look#{link}">{html.escape(name)}</a><span>{html.escape(what)}</span>{code(link)}</li>')
        told.append([name, link, r.facts(old)])
    more, rnd = [], random.Random(5)
    for k in range(60):
        errands = [e for part in rnd.sample([WELL, BOX, BOX + JACK, FLOCK, MINE, BOUNTY, DOCTOR], 4) for e in part]
        r = Ride(rnd.randrange(1, 65536), rnd.randrange(1, 256, 2), rnd.sample(KIND + HARD + WILD, 30), errands, rnd.choice((None, "PULL", "SPLICE")), rnd.randrange(2, 70)).go()
        more.append([r.link(k % 6 == 0), r.facts(k % 6 == 0)])
    page = f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Simulated rides</title><link rel="icon" href="../icon.svg" type="image/svg+xml"><link rel="stylesheet" href="../fonts/fonts.css"><link rel="stylesheet" href="../shell.css"><link rel="stylesheet" href="game.css">
<body class="page-last-spur"><header class="top"><div class="wrap"><a class="brand" href="./">Last Spur: your ride journal</a></div></header>
<main class="wrap"><h1>Simulated rides</h1><p>Programs made these, by the game's own rules. Nobody's real ride is here. Open one, or point a phone's camera at its code. They tell how the side stories and the main story end.</p>
<ul class="samples">{''.join(rows)}</ul></main><footer class="wrap small"><p>Made with the help of generative AI models, under the direction of Michael Borck. <a href="../ai-use.html">How AI was used</a>.</p></footer></body></html>"""
    with open(os.path.join(SITE, "samples.html"), "w", encoding="utf-8") as f:
        f.write(page)
    ground = {str(s): [[c.biome, c.water in ("creek", "spring")] for c in (B.sector(s, (i & 15, i >> 4)) for i in range(256))] for s in (0, 1, 0x1879, 0xBEEF)}
    os.makedirs(os.path.join(HERE, "..", "build"), exist_ok=True)
    with open(os.path.join(HERE, "..", "build", "rides.json"), "w", encoding="utf-8") as f:
        json.dump(dict(samples=told, more=more, ground=ground), f)
    print(f"{len(rows)} rides to look at, {len(more)} more for the tests")


if __name__ == "__main__":
    rules() if sys.argv[1:] == ["rules"] else main()
