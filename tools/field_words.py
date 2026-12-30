"""The words of the book Eight Fields, and the checks that they are true. tools/eightfields.py puts it together."""
import json
import os

import field_study as S
from field_study import F

read = lambda name: json.load(open(os.path.join(S.BUILD, name)))           # noqa: E731
LINKS, GAMES = zip(*[(s[0], s[1]) for s in read("fields.json")["samples"]])
CHANCES, CHANGES, HABITS = read("field-chances.json"), read("field-changes.json"), read("field-habits.json")
CAREFUL = HABITS["the careful player"]
PLACE, HANGAR, TANK, RUNWAY = range(4)
NO_PARTS, NO_FUEL, NOBODY = range(3)
QUARTERS = ("spring", "summer", "autumn", "winter")
LEVELS = ("easy", "normal", "hard")
SURE = 3000                             # a gap in dollars smaller than this may be luck


def money(v):
    return f"{'-' if v < 0 else ''}${abs(v):,}"


def about(v, to=1000):
    return money(round(v / to) * to)


def when(n):
    return f"{QUARTERS[n % 4]} {F.FIRST_YEAR + n // 4}"


def worth(habit, level="normal"):
    return HABITS[habit][level]["worth"]


def stay(habit, level="normal"):
    return HABITS[habit][level]["open"]


def change(name):
    return CHANGES[name]["was"], CHANGES[name]["now"]


def built(n, what):
    return [s for s, k in GAMES[n]["built"] if k == what]


def real(n, season):
    """What the field was worth as this season began."""
    return CHANCES[str(n)]["real"][season]


def later(n, season, what="worth"):
    return CHANCES[str(n)]["line"][season][what]


def facts():
    """Every number the words give, held to the games and the study. A failed line here means the words want changing."""
    g, w = GAMES, worth
    # the rules the words give
    assert F.STAY == 2 * F.TICKS_PER_WEEK and F.FUEL_WEEKS == 2 and F.PARTS_WEEKS == 3 and F.FUEL_SELL == 30 and F.FUEL_BUY == 10 and F.LOST_NAME == 4 and F.AWAY_NAME == 2 and F.HAND_WAGE == 250 and F.PARTS_LOT == 4
    assert F.TANKS == [24, 48, 96] and [p[3] for p in F.PLANES] == [4, 8, 12] and F.PLACE_COST == 1500 and F.HANGAR_COST == 2000 and F.TANK_COST[1:] == [2000, 4000] and F.RUNWAY_COST[1:] == [4000, 9000] and F.RUNWAY_UPKEEP[2] == 1000
    assert [v["credit"] for v in F.LEVELS] == [12000, 12000, 10000] and F.START_DEBT == 3000 and [p[2] for p in F.PLANES] == [30, 60, 120] and F.RANK_WORTH[1:] == [10000, 18000, 30000]
    assert [k[2] for k in F.MIX] == [0, 0, 4] and [k[1] for k in F.MIX] == [0, 6, 6] and [p[4] for p in F.PLANES] == [150, 200, 350]
    # 1. six places
    assert built(0, PLACE) == [0, 0, 1, 2] and built(0, TANK) == [5] and built(0, RUNWAY) == [9, 14] and built(0, HANGAR) == [16, 17] and max(e[1] for e in g[0]["ends"]) == 5500 and g[0]["shorts"] == [] and g[0]["worth"] == 47630
    assert all(real(0, n) < 0 for n in range(7)) and real(0, 7) > 0 and real(0, 20) == 16990 and g[0]["ends"][18][1] == 0 and all(v["open"] == 100 for v in CHANCES["0"]["line"]) and g[0]["ends"][12][2] == 255
    assert sum(g[0]["takings"][36:]) == 28570 and sum(g[0]["takings"][12:16]) == 21770
    # 2. one pair of hands
    assert g[1]["worth"] == 4720 and g[1]["grass"] == 115 and g[1]["why"] == [0, 3, 10] and built(1, PLACE) == [0, 0, 0, 2] and built(1, RUNWAY) == [14] and g[1]["ends"][-1][2] == 149 and max(CHANCES["1"]["real"]) < 7000 and sum(g[1]["kinds"]) == 533 and sum(g[0]["kinds"]) == 738
    assert change("hires a hand, from 1951")[1]["worth"] < 12000 and change("hires a hand, from 1948")[1]["worth"] > 30000
    # 3. the whole loan
    assert g[2]["ends"][0][1] == 10000 and built(2, PLACE) == [0] * 4 and built(2, TANK) == [0] and built(2, RUNWAY) == [5, 10] and g[2]["shorts"] == [5, 10] and g[2]["ends"][9][0] == 6570 and g[2]["ends"][9][1] == 11190 and g[2]["debt"] == 12710 and g[2]["seasons"] == 11 and g[2]["bills"][10] == 2540 and g[2]["takings"][10] == 4850 and g[2]["why"] == [0, 0, 0]
    assert max(v["open"] for v in CHANCES["2"]["line"]) <= 15 and change("keeps a season's bills")[1]["open"] >= 98 and change("waits with the paving")[1]["open"] >= 98
    # 4. the grass
    assert g[3]["grass"] == 98 and [y[2] for y in g[3]["years"]] == [11, 6, 16, 32, 16, 5, 12, 0, 0, 0] and g[3]["ends"][12][2] == 172 and g[3]["ends"][13][2] == 126 and built(3, RUNWAY) == [13, 25] and g[3]["worth"] == 23480 and g[3]["ends"][37][2] == 255 and change("mows in time")[0]["open"] == 84 and change("mows in time")[0]["worth"] == 3350
    assert F.ROUGH_MAX == 160 and F.MOW == 80
    # 5. the runway first
    assert built(4, RUNWAY) == [0] and built(4, PLACE) == [14, 17, 21, 21] and built(4, TANK) == [23] and built(4, HANGAR) == [26, 37] and g[4]["full"] == 531 and sum(y[1] for y in g[4]["years"][:5]) == 481 and sum(y[0] for y in g[4]["years"][:4]) == 119 and max(e[0] for e in g[4]["ends"][:14]) <= 1070 and g[4]["worth"] == 20
    assert later(4, 0) > 20000 and later(4, 14) < 1000 and change("places first")[0]["worth"] == 22300 and change("places first")[1]["worth"] == 27330 and CHANCES["4"]["line"][0]["low"] > 10000
    # 6. the tank
    assert g[5]["why"][NO_FUEL] == 38 and built(5, TANK) == [] and built(5, PLACE) == [0, 0, 1, 6] and g[5]["seasons"] == 24 and g[5]["debt"] == 10220 and g[5]["ends"][-1][2] == 100 and max(CHANCES["5"]["real"]) == -1500 and later(5, 0, "open") <= 25 and later(5, 9, "open") == 0
    # 7. sold
    assert g[6]["worth"] == 19490 and g[6]["seasons"] == 20 and g[6]["rank"] == F.SOLD_RANK and later(6, 19) > 48000 and later(6, 19, "open") == 100 and built(6, RUNWAY) == [9, 13] and built(6, HANGAR) == [14, 15] and g[6]["ends"][17][1] == 0 and real(6, 16) == 7650 and real(6, 19) == 19340
    # 8. two places
    assert g[7]["full"] == 1123 and sum(g[7]["kinds"]) == 333 and g[7]["worth"] == 6120 and g[7]["built"] == [] and g[7]["ends"][4][1] == 0 and all(v["open"] == 100 for v in CHANCES["7"]["line"]) and max(g[7]["ends"], key=lambda e: e[0])[0] == 6980
    # the habits
    c = {v: CAREFUL[v]["seasons"] for v in LEVELS}
    assert all(s[39] > s[20] + 20000 for s in c.values()) and all(s[4 * y + 4] > s[4 * y] for s in c.values() for y in range(5, 9)) and stay("the careful player", "hard") == 100
    assert w("no hand") < 10000 and w("never mends") < 0 and stay("never mends") == 0 and stay("fuel at an eighth") < 70 and w("fuel at a quarter") < 30000 and stay("borrows to the limit, keeps nothing") == 0 and stay("keeps nothing back", "hard") < 50 and stay("borrows to the limit", "hard") < 80 and stay("borrows to the limit", "easy") < 80
    assert w("parts at two") > w("the careful player") and w("fuel at half") < w("the careful player") - SURE and w("the hand all year") < w("the careful player") and w("stops building in 1950") < w("the careful player") - SURE and abs(w("stops building in 1951") - w("the careful player")) < 1000
    assert w("three hangars") >= w("the careful player") - 1000 and w("six hangars") < w("the careful player") - 5000 and w("hangars first") < 25000 and w("never a bigger tank") < 0 and abs(w("the runway before the tank") - w("the careful player")) < SURE


def what(name, words, by_open=True):
    was, now = change(name)
    return dict(words=words, open=by_open, was=was["open" if by_open else "worth"], now=now["open" if by_open else "worth"])


def chapters():
    g, still, middle = GAMES, "Games still open at the end:", "The middle finish is worth:"
    told = [
        ("Six places and a paved runway", "Normal level. Open to the end, AIRPORT", "Places first, then the runway, then the paving",
         "Four parking places in the first year, a bigger tank in the second, and a paved runway before the lean years came.",
         0, "Paved", 14,
         [("In the red for nearly two years", "Until the winter of 1947 this field was worth less than nothing, and that was no mistake. Every finish played from every one of those seasons stays open. It never owed more than $5,500, and the till paid every bill."),
          ("The order", "Places came first, because a plane that finds no place flies on. Then the tank, because a hand and six places empty a small one in no time. The longer runway came in the summer of 1948 and the paving in the autumn of 1949. The two hangars were last."),
          ("The lean years", f"The field was worth {money(real(0, 20))} when they began in 1951, and $47,630 at the end. It took $28,570 in 1955 and $21,770 in 1949, the busiest sky but one. Fewer planes came, but some were liners, and a liner pays four times what a light plane does to land.")],
         [what("never makes the runway longer", f"The same field on its first short runway. {middle}", False), what("never paves", f"It makes the runway longer and never paves it. {middle}", False), what("a hangar over every place", f"It builds six hangars, not two. {middle}", False)],
         "Places, a tank, then the runway. Be ready before 1951."),
        ("One pair of hands", "Normal level. Open to the end, GETTING BY", "Six places, a runway, and nobody to help",
         "It set out to build the same field as the first one, and never hired a hand.",
         1, "The long runway", 14,
         [("The grass, not the planes", "You would expect planes to leave without their fuel. Only 13 did in ten years. This keeper ran from place to place and fuelled nearly all of them. But all that time nobody mowed, and long grass turned 115 planes away."),
          ("What it did to the name", "Each plane turned away takes 2 off the field’s name, and the name is what brings the planes. This one ended at 149, not far above the 128 it started with. The first field reached 255, the most there is, in the spring of 1949. It landed 738 planes in all, and this one 533."),
          ("Never any money", "It was never worth $7,000, so it could not pave the runway, and the mowing never ended. By 1951 it is too late for a hand to change much. The sky is emptier, and there is nothing left to build with.")],
         [what("hires a hand", f"It hires a hand once it has four places. {middle}", False), what("hires a hand, from 1948", f"The same, from the spring of 1948. {middle}", False), what("hires a hand, from 1951", f"The same, from the spring of 1951. {middle}", False)],
         "At four places, hire the hand. He gives you time to mow."),
        ("The whole loan in the first spring", "Normal level. Closed in the autumn of 1948", "A good field, and an empty till",
         "In the first spring it built four places and a bigger tank. It owed $10,000 by the end of the season.",
         2, "The paving", 10,
         [("There was nothing wrong with the field", "Six places and a good tank in the first spring is the best start in this book. Not one plane ever left without what it came for. In three years no plane was turned away by long grass."),
          ("What closed it", "As the autumn of 1948 began it had $6,570 in the till and owed $11,190. The planes brought in $4,850, and it paved the runway for $9,000. Then the season’s bills came to $2,540. What the till cannot pay goes on the loan, and the bank’s limit is $12,000. It closed owing $12,710."),
          ("The loan or the till?", f"Both changes below still borrow nearly all the bank will lend. All they do is hold back enough for the season’s bills before they build. That one habit takes {change('keeps a season' + chr(39) + 's bills')[0]['open']} open field in 100 to {change('keeps a season' + chr(39) + 's bills')[1]['open']}.")],
         [what("keeps a season's bills", f"From the first day it keeps a season’s bills in the till. {still}"), what("waits with the paving", f"The same, but only from the autumn of 1948, so the paving has to wait. {still}")],
         "Before you build, put the season’s bills aside."),
        ("The grass got away", "Easy level. Open to the end, AIR PARK", "A keeper who mowed too late",
         "It did nearly everything the first field did. But it went out to mow only when the grass was almost too long.",
         3, "Paved", 25,
         [("Ninety-eight planes", "Grass that is too long turns planes away. This keeper waited until it was nearly there, and a week of summer growth or one storm did the rest."),
          ("The summer of 1949", "It had just paid for the longer runway. Then the grass got away, and in one season its name fell from 172 to 126. The twins it had built for found the field shut. That year 32 planes were turned back."),
          ("What saved it", "Paving. A paved runway never needs mowing, and from the summer of 1952 not one plane was turned away. The name climbed to 255 and the money followed, about six years after the first field’s. It was lucky too. From the first day, 16 games in 100 played this way close, and the middle one ends with $3,350.")],
         [what("mows in time", f"It mows when the grass is less than half way to too long. {middle}", False), what("mows in time, from 1949", f"The same, from the spring of 1949. {middle}", False), what("mows in time, from 1951", f"The same, from the spring of 1951. {middle}", False)],
         "Mow before the runway goes dark. Better still, pave it."),
        ("A long runway and two places", "Hard level. Open to the end, GETTING BY", "Bigger planes, and nowhere to put them",
         "It spent its first $4,000 on a longer runway, so that twins could land. It had two places to park.",
         4, "The third place", 14,
         [("Three planes in four flew on", "A plane stays two weeks, so two places can serve one plane a week. From 1946 to 1949 this field landed 119 planes. By the end of 1950, 481 had found it full and flown on. They were the planes of the best years."),
          ("Stuck", "The runway had used up the loan it allowed itself, and two places earn little. It never ended a season before the autumn of 1949 with more than $1,070 in the till. A place costs $1,500, and it wanted the bills and a tank of fuel in hand as well."),
          ("Partly bad luck", "This one did far worse than most. From the first day, the middle game played this way ends with $22,300. The order still costs money: with the places first, the middle game ends $5,030 better.")],
         [what("places first", f"The same things, with the places first and the runway after the tank. {middle}", False), what("places next, from 1947", f"From the spring of 1947 it keeps less in the till, and builds its places sooner. {middle}", False)],
         "First somewhere to park. Then a runway for bigger planes."),
        ("The tank ran dry", "Hard level. Closed in the winter of 1951", "Ordered when it was empty, and it takes two weeks",
         "It ordered fuel when there was enough left for less than one light plane.",
         5, "The sixth place", 6,
         [("Two weeks and two weeks", "The tanker takes two weeks to come. A plane stays for two weeks. So a plane that lands on an empty tank has gone before the fuel arrives. Thirty-eight planes left this field without fuel."),
          ("Paid for twice", "Fuel is most of what a field earns. It costs $10 a unit and sells for $30. Each plane that leaves without it also takes 4 off the name. This field’s name fell from 128 to 100, so fewer planes came each year, and it never had the money for a bigger tank."),
          ("How soon it was lost", f"The field was never worth more than on its first day. From the spring of 1948 hardly a finish stays open, and from the spring of 1950 even good habits come too late.")],
         [what("orders at a quarter", f"It orders when a quarter of the tank is left. {still}"), what("orders in time", f"It orders when a quarter of the tank is gone. {still}"), what("orders in time, from 1948", f"The same, from the spring of 1948. {still}"), what("orders in time, from 1950", f"The same, from the spring of 1950. {still}")],
         "Order when a quarter is gone, not when a quarter is left."),
        ("Sold in the last good winter", "Normal level. Sold in the winter of 1950, FLYING CLUB", "A field given up just as it began to pay",
         "Six places, a paved runway, two hangars and nothing owed. It gave up the lease before the lean years could hurt it.",
         6, "Sold", 19,
         [("What it had built", "The runway was paved in the summer of 1949 and the hangars went up that autumn and winter. The loan was gone by the end of the next summer. Everything was paid for, and from there nearly all it took over the bills was its own."),
          ("What it gave up", f"In three seasons of 1950 it went from being worth {money(real(6, 16))} to {money(real(6, 19))}. Played on from its last winter, every game stays open, and the middle one ends with {money(later(6, 19))}. The lean years bring fewer planes, and a good name and a paved runway bring the ones that pay."),
          ("Is it ever right to sell?", "Only if the field is losing ground every year. A lease you give up can rank no higher than FLYING CLUB, however much it is worth. AIR PARK and AIRPORT are for those who stay the ten years.")],
         [dict(words="It stays, from the winter of 1950. What it ends with:", open=False, was=g[6]["worth"], now=later(6, 19))],
         "The lean years are where a finished field makes its money."),
        ("Two places for ten years", "Easy level. Open to the end, GETTING BY", "No risk, no debt and no room",
         "It built nothing at all. It paid the loan off in the spring of 1947 and looked after its two places.",
         7, "The loan is paid", 5,
         [("Nothing went wrong", "No plane left without what it came for. The grass was always short. The name reached 255, the best there is. Not one finish from any season closes."),
          ("Nothing could go right", "While 333 planes landed, 1,123 found both places taken and flew on. A good name brings planes, and there was nowhere to put them. The till never held more than $6,980 at a season’s end."),
          ("How late is too late?", "The changes below start to build a full field in 1947, in 1949 and in 1951. The sooner, the better. But even in 1951, with the lean years begun, building beats standing still.")],
         [what("builds from 1947", f"It builds a full field from the spring of 1947. {middle}", False), what("builds from 1949", f"The same, from the spring of 1949. {middle}", False), what("builds from 1951", f"The same, from the spring of 1951. {middle}", False)],
         "A plane that flies on is money you never see. Count them in your report."),
    ]
    return [dict(title=t, place=place, about=line, how=how, link=LINKS[n], real=CHANCES[str(n)]["real"], line=CHANCES[str(n)]["line"], mark=mark, marked=marked, parts=parts, whats=whats, last=last,
                 say=f"A chart in three parts for {t}: what the field was worth and where it was heading, how many games in 100 stayed open from each season, and the planes that landed and flew on each year")
            for (t, place, line, how, n, marked, mark, parts, whats, last) in told]


def introduction():
    runs, more = CHANCES["0"]["line"][0]["games"], CHANGES["hires a hand"]["now"]["games"]
    return f"""<p>The report at the end of <i>Airfield</i> tells you what each thing you built brought in, and which planes you lost. This guide takes eight games further. Where was each one won or lost? And what would have changed it?</p>
<h3>Whose games these are</h3>
<p>Programs played all eight, by the game’s own rules, and no person’s game is here. Each plays in a different style, some of them bad on purpose. You can read their reports on <a href="https://reports.retroverse.studio/airfield/samples.html">the report page</a>.</p>
<h3>How the guide knows</h3>
<p>A program went back to the start of every season and let the same player finish the game from there, {runs} times over, with the luck new each time. That shows where the field was heading. Then one thing was changed, and the game was finished {more} times more. These numbers belong to that player. It never stops to think, so yours may be lower. The reasons should still hold.</p>
<h3>How to read the charts</h3>
<p><b>The blue line</b> is what the field was worth as each season began: the cash, less the loan, plus half of what was spent on building. <b>The dashed magenta line</b> is where it was heading, the worth of the middle one of the {runs} finishes from there.</p>
<p><b>The black line</b> is how many games in 100 stayed open to the end of 1955 from that season. <b>The columns</b> are each year’s planes: those that landed in green, and those that flew on in pale blue.</p>
<h3>Three rules to know first</h3>
<ol class="try"><li><b>A plane stays two weeks, whatever you do.</b> So a place serves one plane every two weeks, and a plane that finds every place taken flies on.</li>
<li><b>Orders take time.</b> Fuel comes in two weeks and parts in three.</li>
<li><b>The sky empties by itself.</b> More planes come every year to 1950. From 1951 there are far fewer, and 1953 is the worst year. The bills stay as they are.</li></ol>"""


def cell(habit, level):
    r, plain = HABITS[habit][level], CAREFUL[level]
    gap = r["worth"] - plain["worth"]
    cls = ' class="good"' if gap >= SURE and r["open"] > plain["open"] - 10 else ' class="bad"' if gap <= -SURE or r["open"] <= plain["open"] - 10 else ""
    return f"<td{cls}>{'all close' if r['open'] == 0 else money(r['worth'])}</td>" if not 0 < r["open"] < 90 else f"<td{cls}><small>{100 - r['open']} close</small>{money(r['worth'])}</td>"


def table(*groups):
    rows = f'<tr class="plain"><th scope="row">The careful player, as it is</th>{"".join(cell("the careful player", v) for v in LEVELS)}</tr>'
    for name, habits in groups:
        rows += f'<tr class="group"><th colspan="4" scope="colgroup">{name}</th></tr>' + "".join(f'<tr><th scope="row">{words}</th>{"".join(cell(h, v) for v in LEVELS)}</tr>' for words, h in habits)
    return f'<table class="habits"><thead><tr><th scope="col">What is changed</th><th scope="col">Easy</th><th scope="col">Normal</th><th scope="col">Hard</th></tr></thead><tbody>{rows}</tbody></table>'


def curve():
    """What the careful player's field was worth as each season began, on the three levels."""
    W, L, R, T, H = 900, 78, 90, 20, 280
    top, low = 60000, -10000
    x, y = lambda n: L + (W - L - R) * n / 40, lambda v: T + H * (top - v) / (top - low)      # noqa: E731
    out = [f'<svg viewBox="0 0 {W} {T + H + 30}" class="course" role="img" aria-label="What the careful player’s field is worth as each season begins, on easy, normal and hard">']
    for v in range(low, top + 1, 10000):
        out.append(f'<line x1="{L}" x2="{W - R}" y1="{y(v):.1f}" y2="{y(v):.1f}" class="{"grid" if v else "base"}"/><text x="{L - 8}" y="{y(v) + 5:.1f}" text-anchor="end">{money(v)}</text>')
    out.append(f'<line x1="{x(20):.1f}" x2="{x(20):.1f}" y1="{T}" y2="{T + H}" class="shut"/><text x="{x(20) + 7:.1f}" y="{T + H - 8}" class="strong">The lean years begin</text>')
    for level, cls in zip(LEVELS, ("heading", "worthline", "openline")):
        pts = CAREFUL[level]["seasons"] + [CAREFUL[level]["ended"]]
        out.append(f'<path class="line {cls}" d="{"".join(f"{"L" if i else "M"}{x(i):.1f} {y(v):.1f}" for i, v in enumerate(pts))}"/><text x="{x(40) + 8:.1f}" y="{y(pts[-1]) + 5:.1f}" class="strong">{level.title()}</text>')
    for yr in range(10):
        out.append(f'<text x="{x(4 * yr + 2):.1f}" y="{T + H + 22}" text-anchor="middle">{F.FIRST_YEAR + yr}</text>')
    return "".join(out) + "</svg>"


def study():
    """The pages after the fields: (id, title, a line for the contents, the page)."""
    w, tried = worth, sum(1 for h in HABITS if h != "the careful player")
    games = sum(r["games"] for h in HABITS.values() for r in h.values())
    ends = [("Open, AIRPORT", "Built in the right order, and paved by 1949"), ("Open, GETTING BY", "No hand, so nobody mowed"), ("Closed, autumn 1948", "Nothing kept back for the bills"), ("Open, AIR PARK", "Mowed too late until it was paved"),
            ("Open, GETTING BY", "A runway before places to park"), ("Closed, winter 1951", "Fuel ordered too late"), ("Sold, FLYING CLUB", "Leaving as it began to pay"), ("Open, GETTING BY", "Building nothing")]
    rows = "".join(f'<tr><th scope="row">{c["title"]}</th><td>{a}</td><td>{b}</td></tr>' for c, (a, b) in zip(chapters(), ends))
    s = {v: CAREFUL[v]["seasons"] for v in LEVELS}
    return [
        ("ends", "What settled the eight", "One reason each, and five questions to ask", f"""<table><thead><tr><th scope="col">Field</th><th scope="col">How it ended</th><th scope="col">What settled it</th></tr></thead><tbody>{rows}</tbody></table>
<p>Two fields closed, and neither for want of planes. One spent the money for its bills, and the other let its tank run dry. Four more stayed small, or were built in the wrong order, or turned planes away. One left early. Only the first had room, fuel, short grass and a runway for the big planes, all before 1951.</p>
<h3>Five questions to ask each season</h3>
<ol class="try"><li><b>Did planes fly on?</b> If every place was taken in spring or summer, build another place before anything else.</li>
<li><b>Is a quarter of the tank gone?</b> Then order.</li>
<li><b>Is the grass getting greener?</b> Mow now, before the next plane needs you.</li>
<li><b>Could the till pay this season’s bill today?</b> The books show it. If not, do not build.</li>
<li><b>Is it nearly 1951?</b> If the runway is not paved, that is the next thing to save for.</li></ol>
<p>Your own report has all of this in its charts and in its logbook.</p>"""),
        ("lean", "Through the lean years", "What a field is worth, season by season", f"""<p>The careful player is the one the next pages measure everything against. It played {CAREFUL["normal"]["games"]} games on normal and {CAREFUL["easy"]["games"]} on each of the others, and not one closed. These lines are what the middle field was worth as each season began.</p>
<div class="wide">{curve()}</div>
<p>For the first two years a well-run field is worth less than nothing. It is borrowing and building. In the spring of 1949 the middle one on normal was worth only {about(s["normal"][12])}. By the spring of 1951 it was {about(s["normal"][20])}, and it ended with {about(CAREFUL["normal"]["ended"])}. Nearly two thirds of what it made came in the lean years.</p>
<h3>Why it goes on rising</h3>
<p>The planes that come are bigger. The loan is gone, and so is the interest. The name is at its best, and nothing more has to be built. The line dips each winter, when the bills are more than the takings, and climbs again in spring.</p>
<h3>What that means for you</h3>
<p>The time to spend is from 1946 to 1950. A field that is finished by then can sit through anything. One that is still small in 1951 cannot catch up: a field of two places that starts to build in 1951 ends with {money(change("builds from 1951")[1]["worth"])}, and one that starts in 1947 with {money(change("builds from 1947")[1]["worth"])}.</p>"""),
        ("habits", "What a habit is worth: building", f"{tried} habits, over {games:,} games", f"""<p>The careful player builds four places, a bigger tank, the longer runway, the paving and two hangars, in that order, as soon as it can without owing more than $6,000. It keeps a season’s bills and a tank of fuel in hand. It hires a hand at four places in all but winter, orders fuel when a quarter of the tank is gone, orders parts at one box, and mows early. Here one habit at a time is changed. The numbers are what the middle game was worth at the end. Green is at least $3,000 better, red at least $3,000 worse or many more games closed. Anything between may be luck.</p>
{table(("What to build", [("Nothing", "builds nothing"), ("Two more places, not four", "two more places"), ("Four places and nothing else", "only places"), ("Never a bigger tank", "never a bigger tank"), ("The biggest tank as well", "the biggest tank"), ("Never a longer runway", "never a longer runway"), ("Never paves", "never paves"), ("No hangars", "no hangars"), ("Three hangars", "three hangars"), ("Six hangars", "six hangars")]),
       ("In what order", [("The runway first", "the runway first"), ("The bigger tank first", "the tank first"), ("Two hangars first", "hangars first"), ("The longer runway before the tank", "the runway before the tank"), ("Two places, tank and runway, then two places", "two places, tank, runway, two places")]))}"""),
        ("habits2", "What a habit is worth: money", "When to stop, the loan and the bills", f"""{table(("When to stop building", [("At the end of 1947", "stops building in 1948"), ("At the end of 1948", "stops building in 1949"), ("At the end of 1949", "stops building in 1950"), ("At the end of 1950", "stops building in 1951")]),
       ("The loan", [("Takes no new loan", "takes no new loan"), ("Owes $4,500 at most", "owes $4,500 at most"), ("Owes $9,000 at most", "owes $9,000 at most"), ("Borrows to the limit", "borrows to the limit"), ("Never pays any back early", "never repays")]),
       ("The till", [("Keeps nothing back for bills", "keeps nothing back"), ("Keeps two seasons’ bills", "keeps two seasons' bills"), ("Keeps nothing, and borrows to the limit", "borrows to the limit, keeps nothing")]))}
<p>Borrowing more builds the field sooner, and the fields that live are worth a little more for it. Some do not live. The line between the two is the bills. With a season’s bills kept back, $9,000 is nearly as safe as $6,000. With nothing kept back, even $6,000 closes {100 - stay("keeps nothing back", "hard")} fields in 100 on hard.</p>
<p>The bank lends $12,000 on easy and normal, and $10,000 on hard.</p>"""),
        ("habits3", "What a habit is worth: the work", "Fuel, parts, grass and the hand", f"""{table(("Fuel: orders when", [("A tenth of the tank is gone", "fuel at nine-tenths"), ("Half is gone", "fuel at half"), ("Three quarters are gone", "fuel at a quarter")]),
       ("Parts", [("Orders when there are none", "parts when there are none"), ("Orders at two boxes", "parts at two"), ("Never mends a plane", "never mends")]),
       ("The grass", [("Mows a little later", "mows at 80"), ("Later still", "mows at 110"), ("When it is nearly too long", "mows at 140"), ("Never mows", "never mows")]),
       ("The hand", [("No hand", "no hand"), ("From the first day", "the hand from the first day"), ("All year, winter too", "the hand all year"), ("In spring and summer only", "the hand in spring and summer"), ("In summer only", "the hand in summer"), ("Let go for good in 1951", "no hand after 1950")]),
       ("On the path", [("Stops to think a little", "stands about a little"), ("Stops to think a lot", "stands about a lot"), ("Stands there most of the time", "stands about most of the time")]))}
<p>The bar for the fuel flashes at half a tank. That is already late. A full field in summer can empty half a tank before the tanker comes.</p>"""),
        ("try", "Ten things to try", "One at a time", f"""<p>Take one into your next game and leave the rest. The numbers are what the middle game was worth on normal, where the careful player ends with {money(w("the careful player"))}.</p>
<ol class="try">
<li><b>Build two places on the first day.</b> Borrow for them, and have all six within the year. A field that stops at four places ends with {money(w("two more places"))}.</li>
<li><b>Then a bigger tank.</b> Without one, {100 - stay("never a bigger tank")} fields in 100 close. One size up is enough: the biggest never earns its price.</li>
<li><b>Hire a hand by the time you have four places,</b> early in a season. From the first day does as well. Without him the field ends with {money(w("no hand"))}.</li>
<li><b>Let him go every autumn,</b> and hire him again in spring. Keeping him through the winters costs {money(w("the careful player") - w("the hand all year"))} by the end.</li>
<li><b>Order fuel when a quarter of the tank is gone.</b> Waiting for half costs {money(w("the careful player") - w("fuel at half"))}.</li>
<li><b>Order parts while there is still a box in the shed,</b> or two. Waiting until there are none ends with {money(w("parts when there are none"))}.</li>
<li><b>Mow while the runway is still green,</b> whenever no plane is waiting.</li>
<li><b>Pave the runway by the end of 1950.</b> It costs $9,000 and $1,000 a season, and it pays on every level. A field that never paves ends with {money(w("never paves"))}.</li>
<li><b>Two or three hangars, last of all.</b> Planes park from the left, so the first ones are used the most. Two hangars before anything else ends with {money(w("hangars first"))}.</li>
<li><b>Keep a season’s bills in the till before you build.</b> It is the difference between a big loan and a closed field.</li></ol>
<h3>Then look at your own</h3>
<p>Play a game and write down three things: the season your sixth place was built, the season the runway was paved, and WORTH at the start of 1951. Then compare them with the keepers in this guide.</p>"""),
    ]
