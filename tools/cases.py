"""Cases of Please Go On closed by a program, as reports to look at.

    python3 tools/cases.py books    writes site/please-go-on/edition-N.js from the game's books
    python3 tools/cases.py          writes site/please-go-on/samples.html, with a QR code for each

The player knows one way through the book, and wanders. HUNCH is how often it
takes the next step of that way; the rest of the time it asks about words it
has just been given, or tries something. Nothing here is from a real game.
build/cases.json has the same cases and 1,600 more, for tests/cases.mjs.
"""
import html
import json
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.join(HERE, "..", "..", "please-go-on")
SITE = os.path.join(HERE, "..", "site", "please-go-on")
sys.path[:0] = [os.path.join(HERE, "..", "..", "lot-and-block", "qr-test", "tools"), os.path.join(GAME, "tools")]
import qr as q      # noqa: E402    Lot & Block's fine code
import engine       # noqa: E402
import report       # noqa: E402

SMALL = set("I YOU HE SHE ME MY YOUR HIS HER WHAT WHO WHY WHERE WHEN HOW ABOUT AND THE A IS ARE IT THAT THERE TO IN AT NOT WAS WERE DID YES NO KNOW TELL SAID SAW HEARD HAPPENED".split())
FORMS = dict(name=["WHAT ABOUT {}", "TELL ME ABOUT {}", "WHO IS {}", "WHERE WAS {}"], deed=["YOU {}", "WHO {}", "WHY {}"],
             thing=["WHAT ABOUT THE {}", "TELL ME ABOUT THE {}", "WHAT ABOUT THAT {}", "WHO SAW THE {}"])


class Player:
    def __init__(self, book, way, hunch, seed):
        self.b, self.way, self.hunch, self.r = book, way, hunch, random.Random(seed)
        self.names = {x for w in book.witnesses.values() for x in w.name.split()} & set(book.words)
        self.deeds = set(book.groups.get("DO", [])) - SMALL if not book.glyphs else set()

    def dress(self, g, wid, toks):
        """The words as a person might put them, if that gets the same rule."""
        if len(toks) > 1 or self.b.glyphs or toks[0] in SMALL:
            return list(toks)
        t = toks[0]
        want = engine.choose(self.b, wid, list(toks), g.flags, g.trust[wid], g.act)
        for f in self.r.sample(FORMS["name" if t in self.names else "deed" if t in self.deeds else "thing"], 3):
            out = f.format(t).split()
            if all(x in g.held for x in out):
                got = engine.choose(self.b, wid, out, g.flags, g.trust[wid], g.act)
                if got[0] is want[0] and got[3] == want[3]:
                    return out
        return list(toks)

    def play(self, most=250):
        g, log, r, b = engine.Game(self.b), report.Log(self.b), self.r, self.b
        step, fresh, wid, said, turns = 0, [], self.way[0][0], [], []
        while not g.ending and len(said) < most:
            if r.random() < self.hunch:
                wid, toks = self.way[step % len(self.way)]
                step += 1
                if g.check_sentence(list(toks)):
                    continue
                toks = self.dress(g, wid, toks)
            else:
                if r.random() < .3:
                    wid = r.choice(list(b.witnesses))
                topics = [w for w in b.words if w in g.held and w not in SMALL]
                t = fresh.pop() if fresh and r.random() < .6 else r.choice(topics)
                toks = [t] if b.glyphs and r.random() < .6 else [t, r.choice(topics)] if b.glyphs else self.dress(g, wid, [t])
                if t in self.names and self.deeds & g.held and r.random() < .3:
                    toks = [t, r.choice(sorted(self.deeds & g.held))]
                rule = engine.choose(b, wid, toks, g.flags, g.trust[wid], g.act)[0]
                if rule and rule.ending:            # it closes the case only when it means to
                    continue
            res, turn = log.say(g, wid, toks)
            fresh += [w for w in res.new_words if w not in SMALL]
            said.append([list(b.witnesses).index(wid), " ".join(toks), res.reply])
            if turn:
                turns.append(len(said) - 1)
        if not g.ending:
            return None
        n = report.BOOKS.index(b.path.parent.name)
        link, left, size = report.pack(b, n, log.asked, log.turns, log.lost)
        return dict(book=n, link=link, left=left, size=size, ending=g.ending, asked=log.asked, said=said, turns=turns,
                    words=len(g.held - set(b.start)), flags=sorted(g.flags), trust=list(g.trust.values()))


def books():
    data = report.edition_data(report.load())
    if report.fingerprint(data) != report.EDITIONS[report.EDITION]:
        sys.exit("the books have changed since their edition: see please-go-on/tools/report.py")
    path = os.path.join(SITE, f"edition-{report.EDITION}.js")
    text = f"// Edition {report.EDITION} of the books of Please Go On. Written by tools/cases.py. Cases closed with it need it, so it never changes.\nexport default " + json.dumps(data, separators=(",", ":"), ensure_ascii=False) + ";\n"
    if os.path.exists(path) and open(path).read() != text:
        sys.exit(f"{path} is another set of books. An edition never changes: give the new ones a number of their own")
    with open(path, "w") as f:
        f.write(text)
    print(f"edition {report.EDITION}: {len(data)} books, {len(text)} bytes")


def ways(bs):
    with ProcessPoolExecutor(len(bs)) as pool:
        return list(pool.map(report.fewest, [b.path for b in bs]))


def find(b, way, hunch, want, seed):
    for s in range(seed * 1000, seed * 1000 + 4000):
        c = Player(b, way, hunch, s).play()
        if c and want(c):
            return c
    raise SystemExit("no such case")


def main():
    bs = report.load()
    way = ways(bs)
    n = lambda c: len(c["said"])
    told = [("A steady evening on Gannet Rock", find(bs[0], way[0]["nell"], .4, lambda c: 28 <= n(c) <= 40, 1)),
            ("The same case, asked every way there is", find(bs[0], way[0]["report"], .1, lambda c: n(c) > 110 and not c["left"], 2)),
            ("Straight to the point", find(bs[0], way[0]["keeper"], .95, lambda c: n(c) <= 13, 3)),
            ("The purser puts down his pen", find(bs[1], way[1]["list"], .3, lambda c: 30 <= n(c) <= 50, 4)),
            ("Never tell a child", find(bs[1], way[1]["teatime"], .2, lambda c: n(c) > 60 and not c["left"], 5)),
            ("A long night at the annexe", find(bs[2], way[2]["ruth"], .25, lambda c: 45 <= n(c) <= 70, 6)),
            ("Everything you have said is on it", find(bs[2], way[2]["tape"], .5, lambda c: 20 <= n(c) <= 32, 7)),
            ("A case told in signs", find(bs[3], way[3]["garden"], .3, lambda c: 25 <= n(c) <= 45, 8))]
    rows = []
    q.SITE = "HTTPS://REPORTS.RETROVERSE.STUDIO/"
    for name, c in told:
        b = bs[c["book"]]
        what = f"{b.title.title()}, {b.year}. {n(c)} questions, {len(c['turns'])} turning points. {c['size']} bytes in the code"
        print(f"{name:<42}{what}")
        g = q.code((7, "L"), q.alnum(q.SITE, (7, "L")) + q.octets("#" + c["link"], (7, "L")))
        m = len(g)
        path = "".join(f"M{x + 4} {y + 4}h1v1h-1z" for y in range(m) for x in range(m) if g[y][x])
        rows.append(f'<li><a href="./#{c["link"]}">{html.escape(name)}</a><span>{what}</span><svg class="qr" viewBox="0 0 {m + 8} {m + 8}" role="img" aria-label="QR code of this case"><path fill="#fff" d="M0 0h{m + 8}v{m + 8}H0z"/><path d="{path}"/></svg></li>')
    page = f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Simulated cases</title><link rel="icon" href="../icon.svg" type="image/svg+xml"><link rel="stylesheet" href="../fonts/fonts.css"><link rel="stylesheet" href="../shell.css"><link rel="stylesheet" href="game.css">
<body class="page-please-go-on"><header class="top"><div class="wrap"><a class="brand" href="./">Please Go On: your cases</a></div></header>
<main class="wrap"><h1>Simulated cases</h1><p>A program asked these questions, by the game's own rules. Nobody's real game is here. Open one to read its file, or point a phone's camera at its code.</p><p class="notice">Each of these gives its case away, from the first question to the end. Close the case yourself first.</p><p>The same cases are in a book, <a href="https://please-go-on.retroverse.studio/eight-cases.html">Eight Cases</a>, which shows where each one stood still and what moved it.</p>
<ul class="samples">{''.join(rows)}</ul></main><footer class="wrap small"><p>Made with the help of generative AI models, under the direction of Michael Borck. <a href="../ai-use.html">How AI was used</a>.</p></footer></body></html>"""
    with open(os.path.join(SITE, "samples.html"), "w") as f:
        f.write(page)
    more, lost = [], 0
    for i, b in enumerate(bs):
        for j, (e, w) in enumerate(way[i].items()):
            for hunch in (.95, .5, .25, .12):
                for s in range(34):
                    c = Player(b, w, hunch, 7919 * j + s).play()
                    if c:
                        more.append(c)
                    else:
                        lost += 1
    for i, b in enumerate(bs):
        mine = [c for c in more if c["book"] == i]
        size = sorted(c["size"] for c in mine)
        turns = sorted(len(c["turns"]) for c in mine)
        print(f"{b.title:<22}{len(mine)} cases, turning points {turns[0]} to {turns[-1]}, middle {turns[len(turns) // 2]}; bytes: middle {size[len(size) // 2]}, most {size[-1]}; without gaps {sum(c['left'] == ['gaps'] for c in mine)}, more left out {sum(len(c['left']) > 1 for c in mine)}")
    print(f"{lost} not closed in 250 questions")
    os.makedirs(os.path.join(HERE, "..", "build"), exist_ok=True)
    with open(os.path.join(HERE, "..", "build", "cases.json"), "w") as f:
        json.dump(dict(samples=[c for _, c in told], more=more), f)


if __name__ == "__main__":
    books() if sys.argv[1:] == ["books"] else main()
