"""The words of the book Eight Lines, and the checks that they are true. tools/eightlines.py puts it together."""
import json
import os

import line_course as S
from line_course import F

read = lambda name: json.load(open(os.path.join(S.BUILD, name)))           # noqa: E731
LINKS, GAMES = zip(*[(s[0], s[1]) for s in read("lines.json")["samples"]])
CHANCES, CHANGES, HABITS = read("line-chances.json"), read("line-changes.json"), read("line-habits.json")
CAREFUL = HABITS["the base"]
TOWN, MINE, FARM, FOREST, PORT = range(5)
MAIL, COAL, GRAIN, TIMBER, FISH = range(5)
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


def runs(habit, level="normal"):
    return HABITS[habit][level]["open"]


def less(habit, level="normal"):
    """What a habit costs, to the $10."""
    return money(round((worth("the base", level) - worth(habit, level)) / 10) * 10)


def change(name):
    return CHANGES[name]["was"], CHANGES[name]["now"]


def real(n, season):
    """What the line was worth as this season began."""
    return CHANCES[str(n)]["real"][season]


def later(n, season, what="worth"):
    return CHANCES[str(n)]["line"][season][what]


def facts():
    """Every number the words give, held to the games and the study. A failed line here means the words want changing."""
    g, w = GAMES, worth
    # the rules the words give
    assert F.BASE[TOWN] == [0, 80, 70, 70, 100] and F.BASE[PORT][COAL] == 200 and F.BASE[MINE][TIMBER] == 150 and F.BASE[FOREST][GRAIN] == 130 and F.GLUT_MAX == 12 and F.STOCK_MAX == 12
    assert all(F.BASE[TOWN][k] == min(F.BASE[p][k] for p in range(5) if F.BASE[p][k]) for k in (COAL, GRAIN, TIMBER)) and F.BASE[TOWN][FISH] == max(F.BASE[p][FISH] for p in range(5))
    assert F.OPEN_COST == [0, 2000, 2700, 4000] and [e[2:4] for e in F.ENGINES] == [(1500, 2), (3000, 4), (5000, 6)] and F.WAGES == 240 and F.SERVICE_COST == 20 and F.MEND_COST == 80 and F.TICKS_PER_WEEK / F.SERVICE_TICKS == 4
    assert [v["credit"] for v in F.LEVELS] == [12000, 12000, 10000] and F.START_DEBT == 3000 and F.RANK_WORTH[1:] == [10000, 25000, 40000] and all(min(v["year"]) == v["year"][5] and v["year"][2] == 17 for v in F.LEVELS)
    assert [max(range(4), key=lambda s: F.SEASON_MUL[k][s]) for k in (MAIL, COAL, TIMBER)] == [1, 3, 1] and F.SEASON_MUL[GRAIN] == [10, 8, 6, 10] and F.MAKES[GRAIN][2] == 20
    # 1. four tracks
    a = g[0]
    assert a["opened"] == [0, 1, 6, 11] and a["worth"] == 65060 and a["rank"] == 4 and all(real(0, n) < 0 for n in range(5)) and real(0, 5) > 0 and max(e[1] for e in a["ends"]) == 8770 and a["ends"][23][1] == 0 and a["ends"][22][1] == 580
    assert a["sold"][PORT][COAL] == 39110 and a["sold"][MINE][TIMBER] == 34250 and a["sold"][FOREST][GRAIN] == 20100 and a["total"] == 163870 and [i for i, f in enumerate(a["fleet"]) if 3 in f][0] == 16 and a["fleet"][16] == [2, 2, 3, 3]
    assert real(0, 12) == 6530 and real(0, 32) == 36410 and all(v["open"] == 100 for v in CHANCES["0"]["line"]) and a["mended"] == 0 and a["serviced"] == 45 and min(e[0] for e in a["ends"][:23]) == 0
    # 2. one track
    a = g[1]
    assert a["worth"] == 24870 and a["trips"][0] == 119 and a["ends"][4][1] == 0 and a["ends"][3][1] == 500 and a["shorts"] == [] and a["cash"] == 23370 and sum(a["dear"]) == 9870 and a["total"] == 61090 and a["rank"] == 2 and all(v["open"] == 100 for v in CHANCES["1"]["line"])
    assert later(1, 0, "high") - later(1, 0, "low") < 500 and a["ends"][15][0] == 11830
    # 3. the town
    a = g[2]
    town = sum(a["sold"][TOWN])
    assert town == 77580 and round(100 * town / a["total"]) == 65 and a["dear"][TOWN] == 17670 and sum(a["trips"]) == 322 and a["wagons"][MAIL] == 550 and a["worth"] == 21160 and a["opened"] == [0, 0, 5, 9] and a["rank"] == 2
    assert all(e[1] > 4000 for e in a["ends"][9:33]) and [i for i, e in enumerate(a["ends"]) if e[1] == 0][0] == 37
    # 4. the loan
    a = g[3]
    assert a["seasons"] == 15 and a["ends"][11] == [5810, 8670] and a["opened"][3] == 12 and a["debt"] == 10040 and a["worth"] == 4660 and a["takings"][8:12] == [3660, 2820, 3440, 3600] and a["takings"][12:] == [2600, 2220, 2420] and a["bills"][14] == 2230 and a["mended"] == 0 and a["fleet"][12] == [2, 2, 2, 2]
    assert max(v["open"] for v in CHANCES["3"]["line"]) <= 8 and change("pays it back when it can")[1]["open"] >= 95 and change("pays it back, from 1893")[1]["open"] >= 95 and change("pays it back, from 1893")[0]["open"] <= 5
    # 5. the engines
    a = g[4]
    assert a["serviced"] == 0 and a["mended"] == 27 and sum(a["stuck"]) == 119 and sum(a["trips"]) == 279 and a["worth"] == 18750 and a["cleared"] == 30 and a["opened"] == [0, 1, 6, 12] and [i for i, f in enumerate(a["fleet"]) if 3 in f][0] == 35 and all(e[1] >= 4900 for e in a["ends"][12:38])
    assert change("services")[0]["open"] == 53 and later(4, 0, "open") < 50 and change("services, from 1896")[1]["worth"] < change("services, from 1893")[1]["worth"] < change("services")[1]["worth"]
    # 6. sold
    a = g[5]
    assert a["worth"] == 11360 and a["over"] == 2 and a["rank"] == 2 and a["opened"] == [0, 0, 5, 9] and a["ends"][11][1] == 3340 and a["takings"][11] == 5920 and later(5, 12) > 74000 and later(5, 12, "open") == 100 and a["mended"] == 0 and all(v["open"] == 100 for v in CHANCES["5"]["line"]) and real(5, 8) == 4420 and max(e[1] for e in a["ends"]) == 9240
    # 7. waiting
    a = g[6]
    assert sum(a["waits"]) == 288 and sum(g[0]["waits"]) == 232 and a["opened"] == [0, 1, 7, 30] and a["worth"] == 20490 and sum(a["trips"]) == 252 and sum(g[0]["trips"]) == 316 and a["mended"] == 0 and a["rank"] == 2 and a["waits"][FARM - 1] == 65 and a["stuck"][1] == 33
    assert change("waits, three tracks")[1]["open"] == 100 and change("waits, three tracks")[0]["open"] < 95 and abs(change("waits, three tracks")[1]["worth"] - change("waits, three tracks")[0]["worth"]) < SURE and change("waits, longer trains")[1]["worth"] < change("waits, longer trains")[0]["worth"]
    # 8. tanks
    a = g[7]
    assert a["bought"] == [3, 3, 1] and a["opened"] == [0, 0, 2, 39] and a["ends"][2][1] == 8890 and a["worth"] == 5470 and a["rank"] == 1 and a["ends"][38][1] == 5930 and a["debt"] == 9480 and a["fleet"][2] == [1, 1, 1, 0] and a["fleet"][8] == [1, 2, 1, 0] and a["fleet"][12] == [2, 2, 1, 0] and a["fleet"][33] == [2, 2, 1, 0] and a["fleet"][34] == [2, 2, 2, 0]
    assert change("Goods first")[1]["worth"] > 50000 and change("Goods from 1891")[1]["worth"] < 10000 and max(e[0] for e in a["ends"][2:]) < 300 and change("a tank only when it must")[1]["worth"] < change("Goods first")[1]["worth"] and change("tanks, two tracks at first")[1]["open"] == 100 and 20000 < change("tanks, two tracks at first")[1]["worth"]
    # the habits
    assert set(HABITS) == set(S.HABITS) and all(r["games"] == 100 for h in HABITS.values() for r in h.values())
    gap = lambda h, v="normal": w(h, v) - w("the base", v)                  # noqa: E731
    c = {v: CAREFUL[v]["seasons"] for v in LEVELS}
    assert all(runs("the base", v) == 100 for v in ("easy", "normal")) and 90 <= runs("the base", "hard") < 100
    assert all(runs(h, v) == 0 for h in ("borrows to $12,000", "leaves washouts") for v in LEVELS) and runs("borrows to $10,000", "hard") == 0 and runs("borrows to $9,000", "hard") < 60
    assert all(runs("borrows to $10,000", v) == 100 and gap("borrows to $10,000", v) > 0 for v in ("easy", "normal"))
    assert c["normal"][5] < 0 < c["normal"][6] and 0.6 < 1 - c["normal"][28] / CAREFUL["normal"]["ended"] < 0.667 and c["hard"][28] - c["hard"][16] < 1000 and all(c[v][17] < c[v][16] for v in LEVELS)
    assert all(h <= n for h, n in zip(F.LEVELS[2]["year"][3:7], F.LEVELS[1]["year"][3:7])) and sum(F.LEVELS[2]["year"][3:7]) < sum(F.LEVELS[1]["year"][3:7])
    assert all(gap(h, v) < -SURE or runs(h, v) < 90 for h in ("one track", "two tracks", "three tracks", "tanks first", "never serviced", "stands about 10%", "everything sold in the town", "coal to the farm too in winter") for v in LEVELS)
    assert all(gap(h, v) > SURE for h in ("summer mail to the farm and the forest", "grain kept back in autumn", "both") for v in LEVELS)
    assert all(abs(gap(h, v)) < SURE for h in ("serviced at 50%", "serviced at 66%") for v in LEVELS) and gap("serviced at 39%") < -SURE and gap("serviced at 74%") < -SURE
    assert all(gap(h, v) < 0 for h in ("washouts and breakdowns first", "every train turned before he mends, wherever he is") for v in LEVELS)
    assert all(CAREFUL[v]["broke"] == 0 for v in LEVELS) and gap("keeps $2,000 back") < -SURE and all(gap("keeps nothing back", v) > 0 for v in LEVELS)
    assert HABITS["stands about 17%"]["easy"]["king"] == 100 and runs("stands about 17%", "hard") < 50
    assert gap("Heavy to the mine too") < -SURE and gap("Heavy to the farm too") < -SURE and gap("no Heavy") < -SURE and gap("buys nothing mid 1892 to 1894") < 0 < gap("buys nothing mid 1892 to 1894", "hard")
    page = "".join(p for *_, p in study()) + "borrows to $12,000"
    assert page.count("<tr><th") >= len(HABITS)

def what(name, words, by_open=True):
    was, now = change(name)
    return dict(words=words, open=by_open, was=was["open" if by_open else "worth"], now=now["open" if by_open else "worth"])


def chapters():
    g, still, middle = GAMES, "Games still running at the end:", "The middle finish is worth:"
    told = [
        ("Four tracks, and the coal to the port", "Normal level. Still running, RAILWAY KING", "Every track open before the slump, and a load for each",
         "The farm in the first summer, the forest in the second autumn, and the port at the end of 1892, just before prices fell.",
         0, "Four tracks", 11,
         [("In the red for a year", f"Until the summer of 1891 this line was worth less than nothing. The till was empty at the end of most seasons to the middle of the slump, and the loan went as high as $8,770. That was no mistake. Every finish played from every season is still running in 1899."),
          ("A load for each track", "Timber from the forest went to the mine. Grain from the farm went to the forest. The mine’s coal went to the port, and alone brought in $39,110, about a quarter of all the line took. In summer the farm’s train and the forest’s train both carried mail."),
          ("The poor years", f"It was worth {money(real(0, 12))} as prices began to fall in 1893, and {money(real(0, 32))} when they had nearly come back in 1898. Two Heavy engines went on the long tracks as soon as they were for sale, in the spring of 1894, and the loan was paid off by the end of 1895.")],
         [what("stops at three tracks", f"The same line, and it never opens the port. {middle}", False), what("sells its coal in the town", f"It opens the port, but sells its coal in the town and sends mail to the port. {middle}", False), what("never a Heavy", f"It never buys a Heavy engine. {middle}", False), what("mail and grain at any time", f"It sends the same loads all year round, and sells the harvest as it comes. {middle}", False)],
         "Open all four by the end of 1892, and send the coal to the port."),
        ("One track for ten years", "Easy level. Still running, SOUND LINE", "No debt, no trouble, and nowhere to sell",
         "It bought a Goods engine for the mine, paid off the loan by the spring of 1891, and never opened another track.",
         1, "The loan is paid", 5,
         [("Nothing went wrong", "No engine broke down. The till paid every bill. The train made 119 trips with hardly a wait, and nearly every finish from every season is worth about the same."),
          ("Nothing could go right", "One track has two loads: coal in, for the town, and mail out, for the mine. Each place pays less for every wagon it has just bought, and these two never had time to forget. That took $9,870 off the price."),
          ("Money doing nothing", "By the end of 1893 there was $11,830 in the till. The farm, the forest and the port cost $8,700 to open. The money sat there for six more years."),
          ("Is a second track enough?", f"No. A second track has another engine and driver to pay, and its goods still have few places to go. The gain comes with the third and the fourth, when each track’s load is wanted at the end of another.")],
         [what("a second track", f"It opens the farm track in 1890 and stops there. {middle}", False), what("opens the rest, from 1892", f"It opens all the tracks it can, from the spring of 1892. {middle}", False), what("opens the rest, from 1896", f"The same, from the spring of 1896. {middle}", False), what("opens the rest, from 1898", f"The same, from the spring of 1898. {middle}", False)],
         "Four tracks are not four times one track. They sell to each other."),
        ("Everything sold in the town", "Easy level. Still running, SOUND LINE", "Four tracks, and one customer",
         "It opened every track by the summer of 1892. Every wagon that came in was sold on the spot, and every train went out with mail.",
         2, "Four tracks", 9,
         [("The town pays least", "Fish is the one good the town pays well for. It pays $70 for timber, and the mine pays $150. It pays $80 for coal, and the port pays $200. This line took $77,580 in the town, 65% of all its money."),
          ("And less each time", "Four trains tipped everything on one town, so it was always full. The glut took $17,670 off what the town paid."),
          ("Half-empty trains", "The town does not make mail for four trains. In 322 trips they carried 550 wagons of it, fewer than two a trip. The engines could pull four or six."),
          ("What that did to the loan", "It owed more than $4,000 at the end of every season from the middle of 1892 to the spring of 1898. The line had been built as well as the first one in this guide, and it earned enough to stand still.")],
         [what("only the coal to the port", f"It changes one thing: the coal is kept for the port. {middle}", False), what("sends it on, from the start", f"It gives each track its own load, from the first day. {middle}", False), what("sends it on, from 1893", f"The same, from the spring of 1893. {middle}", False), what("sends it on, from 1896", f"The same, from the spring of 1896. {middle}", False)],
         "Mark it KEEP. Someone further down the line pays more."),
        ("The loan was never paid down", "Hard level. Closed in the autumn of 1893", "Money in the till, and the loan left standing",
         "Its trains ran well and nothing ever broke down. It borrowed to build, and never gave any of it back.",
         3, "Four tracks", 12,
         [("The end of 1892", "It had $5,810 in the till and owed $8,670. The bank’s limit on hard is $10,000, so there was $1,330 of room left. In the spring it spent the till on the port track and an engine for it."),
          ("Then prices fell", "In 1892 it took between $2,820 and $3,660 a season. In the first three of 1893 it took $2,600, $2,220 and $2,420, and the bills had gone up to $2,230 with coal and repairs still to pay. What the till cannot pay goes on the loan. By autumn it owed $10,040."),
          ("Worth more than it owed", f"It closed with four tracks and four engines, worth $4,660 after the loan. The bank does not look at that. From the first day, no more than 8 games in 100 played this way are still running at the end."),
          ("Paying back leaves room", "The changed keeper buys the same things. It repays $500 whenever the till can spare it, and borrows again when there is something to buy. When the bad season comes there is room for it.")],
         [what("pays it back when it can", f"It pays the loan down whenever the till can spare it. {still}"), what("pays it back, from 1893", f"The same, but only from the spring of 1893. {still}"), what("owes $6,000 at most", f"It still never pays it back, but does not borrow past $6,000. {still}")],
         "The bank’s limit is for a bad season. Do not build with it."),
        ("Nobody serviced the engines", "Hard level. Still running, SOUND LINE", "Twenty-seven breakdowns, and a long walk to each",
         "It never paid $20 for a service. It paid $80 a time to mend the engines out on the line.",
         4, "The first Heavy", 35,
         [("The time, not the money", "Twenty-seven breakdowns cost $2,160. But the engines also stood out on the line for nearly 120 weeks, broken down or behind a washout, and while the stationmaster walked out to one, the others stood at their platforms."),
          ("Always behind", "All four tracks were open by the spring of 1893, about when the first line in this guide had them. But this one owed about $5,000 or more until the autumn of 1899, and could not buy a Heavy until the winter of 1898."),
          ("Lucky to be here", f"Of the games played this way from the first day, about half close. A service takes a quarter of a week, with the train already in and the stationmaster beside it. Below 50 an engine may break down on any trip.")],
         [what("services", f"It services each engine when its condition is under 60. {still}"), what("services", f"The same games. {middle}", False), what("services, from 1893", f"It starts in the spring of 1893. {middle}", False), what("services, from 1896", f"It starts in the spring of 1896. {middle}", False)],
         "Twenty dollars at the platform, or eighty and a walk."),
        ("Sold at the start of 1893", "Easy level. Sold in the spring of 1893, SOUND LINE", "A good line, given up as the slump began",
         "Four tracks, four Goods engines and most of the loan paid off. It was sold on the first day of the slump.",
         5, "Four tracks", 9,
         [("What it had built", f"The farm track opened in the first spring, the forest in the summer of 1891 and the port in the summer of 1892. The loan went up to $9,240 for that and was down to $3,340 by the end of the year. In its last winter the line took $5,920, twice what most seasons had brought it."),
          ("What it gave up", f"It was sold for $11,360. Played on from that day, every game is still running at the end, and the middle one is worth {money(later(5, 12))}. Prices fall for the next three years, but with four tracks, a load for each and a small loan, the line gets through them."),
          ("Is it ever right to sell?", "Only if the loan is about to pass the limit and nothing can stop it. A line that is sold can rank no higher than COUNTY PRIDE. RAILWAY KING is for ten years served.")],
         [dict(words="It stays, from the spring of 1893. What it ends with:", open=False, was=g[5]["worth"], now=later(5, 12))],
         "By 1893 the building is done. The next seven years are the pay."),
        ("The trains stood waiting", "Normal level. Still running, SOUND LINE", "A stationmaster who stopped to think",
         "It set out to build the same line as the first one, and stood still for half of the ten years.",
         6, "Four tracks", 30,
         [("A little at a time", "A train that is in earns nothing until it is turned round, and its driver is still paid. This one made 252 trips in ten years, and the first line made 316. At the platforms its engines stood for 288 weeks, though for most of the game it had only three."),
          ("What it could not afford", "It opened the forest at the end of 1891, only a season behind. After that the money never came. The port was not opened until the autumn of 1897, with two years to go."),
          ("If this is you", f"Anyone may be slow. This keeper does no better with bigger engines everywhere: on the short tracks there is not enough to fill them. If it stops at three tracks it ends with about as much money, and none of its games close.")],
         [what("walks straight there", f"It goes straight from one job to the next. {middle}", False), what("walks straight there, from 1894", f"The same, from the spring of 1894. {middle}", False), what("waits, three tracks", f"It is just as slow, and never opens the port. {middle}", False)],
         "Always be walking. Decide on the way."),
        ("Tank engines to begin with", "Normal level. Still running, GETTING BY", "Two wagons, and a full wage",
         "It opened the farm and the forest in the first year, and put a tank engine on each because they were cheap.",
         7, "The first Goods", 8,
         [("Cheap to buy", "A tank costs $1,500 and a Goods engine $3,000. But a tank pulls two wagons and a Goods four, and the driver, the track and the walk to turn it round cost the same. Three tanks bring in little more than one Goods and a half."),
          ("Then stuck with them", "By the autumn of 1890 it owed $8,890 for its tracks and its tanks, and had nothing left to change them with. The farm got a Goods engine in 1892, the mine in 1893, and the forest not until the autumn of 1898. From the autumn of 1890 to the end, the till never held $300 when a season closed."),
          ("The first year settles it", "Starting to buy Goods engines in 1891 is already too late to help much. There is no money for them. Two tracks and no more until 1892 is better, even with tanks, because it leaves room on the loan."),
          ("The last season", "It opened the port in its last winter. A track counts at the end for all it cost, so that lost it little and gained it nothing.")],
         [what("Goods first", f"It buys a Goods engine for each track from the first day. {middle}", False), what("a tank only when it must", f"It buys a Goods when it can pay for one, and a tank when it cannot. {middle}", False), what("tanks, two tracks at first", f"It still buys tanks, but nothing more from the autumn of 1890 until 1892. {middle}", False), what("Goods from 1891", f"It starts to buy Goods engines in the spring of 1891. {middle}", False)],
         "Wait a season for the Goods engine. Then open the next track."),
    ]
    return [dict(title=t, place=place, about=line, how=how, link=LINKS[n], real=CHANCES[str(n)]["real"], line=CHANCES[str(n)]["line"], mark=mark, marked=marked, parts=parts, whats=whats, last=last,
                 say=f"A chart in three parts for {t}: what the line was worth and where it was heading, how many games in 100 were still running from each season, and what it took each season against its bills")
            for (t, place, line, how, n, marked, mark, parts, whats, last) in told]


def introduction():
    times, more = CHANCES["0"]["line"][0]["games"], CHANGES["never a Heavy"]["now"]["games"]
    return f"""<p>The report at the end of <i>Junction</i> tells you what each track earned, and what was sold where. This guide takes eight games further. Where was each one won or lost? And what would have changed it?</p>
<h3>Whose games these are</h3>
<p>Programs played all eight, by the game’s own rules, and no person’s game is here. Each plays in a different style, some of them bad on purpose. You can read their reports on <a href="https://reports.retroverse.studio/junction/samples.html">the report page</a>.</p>
<h3>How the guide knows</h3>
<p>A program went back to the start of every season and let the same player finish the game from there, {times} times over, with the luck new each time. That shows where the line was heading. Then one thing was changed, and the game was finished {more} times more. These numbers belong to that player. The good ones stand still for only an eighth of the time, so yours may be lower. The reasons should still hold.</p>
<h3>How to read the charts</h3>
<p><b>The red line</b> is what the railway was worth as each season began: the cash, less the loan, plus the tracks at what they cost and the engines at half. <b>The dashed blue line</b> is where it was heading, the worth of the middle one of the {times} finishes from there.</p>
<p><b>The black line with dots</b> is how many games in 100 were still running at the end of 1899, from that season. <b>The green columns</b> are what each season took, and the black steps across them are its bills. The pale band is the poor years, 1893 to 1897.</p>
<h3>Three rules to know first</h3>
<ol class="try"><li><b>A train runs one round and stops.</b> Until you turn it, it earns nothing and its driver is paid.</li>
<li><b>Every wagon sold lowers the price for the next.</b> It comes back by a sixteenth a week. So one good is worth most in two or three places, a little at a time.</li>
<li><b>A track is never money lost.</b> At the end it counts for all it cost. An engine counts for half.</li></ol>"""


def cell(habit, level):
    r, plain = HABITS[habit][level], CAREFUL[level]
    gap = r["worth"] - plain["worth"]
    cls = ' class="good"' if gap >= SURE and r["open"] > plain["open"] - 10 else ' class="bad"' if gap <= -SURE or r["open"] <= plain["open"] - 10 else ""
    if habit.startswith("sold"):                            # it was sold, so it is not running at the end and did not close
        return f"<td{cls}>{money(r['worth'])}</td>"
    return f"<td{cls}>{'all close' if r['open'] == 0 else money(r['worth'])}</td>" if not 0 < r["open"] < 90 else f"<td{cls}><small>{100 - r['open']} close</small>{money(r['worth'])}</td>"


def table(*groups):
    rows = f'<tr class="plain"><th scope="row">The good player, as it is</th>{"".join(cell("the base", v) for v in LEVELS)}</tr>'
    for name, habits in groups:
        rows += f'<tr class="group"><th colspan="4" scope="colgroup">{name}</th></tr>' + "".join(f'<tr><th scope="row">{words}</th>{"".join(cell(h, v) for v in LEVELS)}</tr>' for words, h in habits)
    return f'<table class="habits"><thead><tr><th scope="col">What is changed</th><th scope="col">Easy</th><th scope="col">Normal</th><th scope="col">Hard</th></tr></thead><tbody>{rows}</tbody></table>'


def curve():
    """What the good player's line was worth as each season began, on the three levels."""
    W, L, R, T, H = 900, 78, 90, 20, 280
    top, low = 80000, -10000
    x, y = lambda n: L + (W - L - R) * n / 40, lambda v: T + H * (top - v) / (top - low)      # noqa: E731
    out = [f'<svg viewBox="0 0 {W} {T + H + 30}" class="course" role="img" aria-label="What the good player’s line is worth as each season begins, on easy, normal and hard"><rect x="{x(12):.1f}" y="{T}" width="{x(32) - x(12):.1f}" height="{H}" class="slump"/>']
    for v in range(low, top + 1, 10000):
        out.append(f'<line x1="{L}" x2="{W - R}" y1="{y(v):.1f}" y2="{y(v):.1f}" class="{"grid" if v else "base"}"/><text x="{L - 8}" y="{y(v) + 5:.1f}" text-anchor="end">{money(v)}</text>')
    out.append(f'<text x="{x(12) + 8:.1f}" y="{T + 18}" class="strong">The poor years</text>')
    for level, cls in zip(LEVELS, ("heading", "worthline", "openline")):
        pts = CAREFUL[level]["seasons"] + [CAREFUL[level]["ended"]]
        out.append(f'<path class="line {cls}" d="{"".join(f"{"L" if i else "M"}{x(i):.1f} {y(v):.1f}" for i, v in enumerate(pts))}"/><text x="{x(40) + 8:.1f}" y="{y(pts[-1]) + 5:.1f}" class="strong">{level.title()}</text>')
    for yr in range(10):
        out.append(f'<text x="{x(4 * yr + 2):.1f}" y="{T + H + 22}" text-anchor="middle">{F.FIRST_YEAR + yr}</text>')
    return "".join(out) + "</svg>"


def study():
    """The pages after the lines: (id, title, a line for the contents, the page)."""
    w, tried = worth, sum(1 for h in HABITS if h != "the base")
    games = sum(r["games"] for h in HABITS.values() for r in h.values())
    ends = [("Running, RAILWAY KING", "Four tracks by 1892, and a load for each"), ("Running, SOUND LINE", "Never opened a second track"), ("Running, SOUND LINE", "One customer, who pays the least"), ("Closed, autumn 1893", "A big loan left standing"),
            ("Running, SOUND LINE", "No services, so 27 breakdowns"), ("Sold, SOUND LINE", "Leaving when the building was done"), ("Running, SOUND LINE", "Trains left standing at the platforms"), ("Running, GETTING BY", "Two wagons for the wage of four")]
    rows = "".join(f'<tr><th scope="row">{c["title"]}</th><td>{a}</td><td>{b}</td></tr>' for c, (a, b) in zip(chapters(), ends))
    s = {v: CAREFUL[v]["seasons"] for v in LEVELS}
    return [
        ("ends", "What settled the eight", "One reason each, and five questions to ask", f"""<table><thead><tr><th scope="col">Line</th><th scope="col">How it ended</th><th scope="col">What settled it</th></tr></thead><tbody>{rows}</tbody></table>
<p>Only one line closed, and it was a good line with too big a loan. The others lost their money more quietly. One had a single track, and one had four tracks and a single customer. One spent its days walking out to breakdowns, one stood about, and one paid full wages for half a train. One left early. The first line did none of these things.</p>
<h3>Five questions to ask each season</h3>
<ol class="try"><li><b>Is a train standing in?</b> Turn the nearest one now. Think while you walk.</li>
<li><b>Is any engine under 60?</b> Service it while it stands at the platform.</li>
<li><b>What am I selling in the town?</b> Fish, and what no other train can take. Everything else is worth more down the line.</li>
<li><b>Could the loan take a bad season?</b> Keep $2,000 or more between it and the bank’s limit.</li>
<li><b>Is the next track open?</b> If prices are still good and the till and the loan can carry it, that comes before anything else you could buy.</li></ol>
<p>Your own report has all of this in its charts and in its logbook.</p>"""),
        ("slump", "Through the poor years", "What a line is worth, season by season", f"""<p>The good player is the one the next pages measure everything against. It played {CAREFUL["normal"]["games"]} games on each level. None closed on easy or normal, and {100 - runs("the base", "hard")} in 100 closed on hard. These lines are what the middle one was worth as each season began.</p>
<div class="wide">{curve()}</div>
<p>On normal a well-run line is worth less than nothing until the autumn of 1891. By the spring of 1893, when prices fall, it is worth about {about(s["normal"][12])}. Four years later it is only {about(s["normal"][28])}. Then prices come back, and it ends with {about(CAREFUL["normal"]["ended"])}. Nearly two thirds of what it is worth at the end comes in the last three years.</p>
<h3>On hard, it is a wait</h3>
<p>Prices fall further there. From the spring of 1894 to the spring of 1897 the line earns its bills and hardly anything more: it is worth about {about(s["hard"][16])} at the start and {about(s["hard"][28])} at the end. All a keeper has to do is hold on, with the trains moving and the loan coming down.</p>
<h3>What that means for you</h3>
<p>Build from 1890 to 1892. Do not judge a line by its worth in 1895. What pays in the end is four tracks, still running when prices come back. The small dip in 1894 is the price of the two Heavy engines. An engine counts for half as soon as you buy it.</p>"""),
        ("habits", "What a habit is worth: tracks and engines", f"{tried} habits, over {games:,} games", f"""<p>The good player opens every track as soon as it can without owing more than $8,000, and buys a Goods engine for each. From 1894 it changes the forest’s and the port’s for Heavies. It sends timber to the mine, mail to the farm, grain to the forest and coal to the port. It services an engine under 60, goes to the nearest job, and pays the loan down when the till can spare it. Here one habit at a time is changed. The numbers are what the middle game was worth at the end. Green is at least $3,000 better, red at least $3,000 worse or many more games closed. Anything between may be luck.</p>
{table(("How many tracks", [("One track", "one track"), ("Two tracks", "two tracks"), ("Three tracks", "three tracks")]),
       ("When to build", [("Nothing bought till 1891", "nothing bought till 1891"), ("Nothing bought till 1892", "nothing bought till 1892"), ("Nothing bought till 1893", "nothing bought till 1893"), ("Nothing bought after 1891", "nothing bought after 1891"), ("Nothing bought after 1892", "nothing bought after 1892"), ("Nothing from autumn 1892 to the end of 1894", "buys nothing mid 1892 to 1894"), ("Nothing from autumn 1892 to the end of 1895", "buys nothing mid 1892 to 1895"), ("Nothing from autumn 1892 to the end of 1897", "buys nothing mid 1892 to 1897"), ("In the slump, only when nothing is owed", "buys in the slump only when nothing is owed")]),
       ("Which engines", [("Tanks first", "tanks first"), ("No Heavy", "no Heavy"), ("A Heavy for the port only", "Heavy to the port only"), ("A Heavy for the farm as well", "Heavy to the farm too"), ("A Heavy for the mine as well", "Heavy to the mine too")]))}"""),
        ("habits2", "What a habit is worth: loads and the loan", "What to send where, and how much to owe", f"""{table(("What the trains carry", [("Everything sold in the town, mail out", "everything sold in the town"), ("Nothing but mail out", "nothing but mail out"), ("Whatever pays best that day", "the best price of the day, every trip"), ("The same, allowing for the glut", "the same, counting the glut"), ("Coal to the farm as well as the port", "coal to the farm and the port"), ("The same, in winter only", "coal to the farm too in winter"), ("Grain to the port, coal to the forest", "grain to the port, coal to the forest"), ("Mail to the farm and the forest in summer", "summer mail to the farm and the forest"), ("Autumn’s grain kept for winter and spring", "grain kept back in autumn"), ("Both of those", "both")]),
       ("The loan", [("Takes no new loan", "borrows to $3,000"), ("Owes $5,000 at most", "borrows to $5,000"), ("Owes $6,000 at most", "borrows to $6,000"), ("Owes $9,000 at most", "borrows to $9,000"), ("Owes $10,000 at most", "borrows to $10,000"), ("Never pays any back", "never repays")]),
       ("The till", [("Keeps nothing back", "keeps nothing back"), ("Keeps $2,000 back", "keeps $2,000 back"), ("Sells the line at the end of 1892", "sold at the end of 1892"), ("Sells the line at the end of 1896", "sold at the end of 1896")]))}
<p>To borrow up to the bank’s limit on easy and normal, $12,000, closed every line on every level.</p>"""),
        ("habits3", "What a habit is worth: the work", "Services, the walk and standing about", f"""{table(("Services an engine when it is under", [("Never", "never serviced"), ("39", "serviced at 39%"), ("50", "serviced at 50%"), ("66", "serviced at 66%"), ("74", "serviced at 74%"), ("82", "serviced at 82%")]),
       ("What to go to first", [("Every train that is in, then the washouts", "every train turned before he mends, wherever he is"), ("The same, but only from the platforms", "the same, only if he is at the platforms"), ("Washouts and breakdowns, then the trains", "washouts and breakdowns first"), ("Never mends a washout", "leaves washouts"), ("Never services, and never mends a breakdown", "never services or mends")]),
       ("On the platform", [("Stands still for a third of the time", "stands about 10%"), ("Stands still for half the time", "stands about 17%")]))}
<p>Leave the washouts and nothing gets through: every line closed, on every level. Otherwise go to whatever is nearest, a train or a washout. A keeper who walks past a waiting train to reach a washout loses by it, most of all on hard, and so does one who walks home to turn a train before mending what is beside him.</p>
<p>The good player never had a breakdown, in 300 games. A service at 50 is as good as one at 60. Much later and the breakdowns begin. Much sooner and the time goes on services the engine did not need.</p>
<p>The last two rows are the ones to look at if you are new to the game. On easy, a keeper who stands still for half the time still ends as a RAILWAY KING. On hard, {100 - runs("stands about 17%", "hard")} in 100 of those lines close.</p>"""),
        ("try", "Ten things to try", "One at a time", f"""<p>Take one into your next game and leave the rest. The numbers are what the middle game was worth on normal, where the good player ends with {money(w("the base"))}.</p>
<ol class="try">
<li><b>Open the farm track in the first year.</b> Borrow for it. A line that buys nothing until 1892 ends with {money(w("nothing bought till 1892"))}.</li>
<li><b>Put a Goods engine on it.</b> A line that begins with tanks ends with {money(w("tanks first"))}, and {100 - runs("tanks first")} in 100 of them close.</li>
<li><b>Have all four tracks open by the end of 1892.</b> Three tracks end with {money(w("three tracks"))}, and two with {money(w("two tracks"))}.</li>
<li><b>Stay $2,000 under the bank’s limit.</b> That is $10,000 on easy and normal, and $8,000 on hard. A line that borrows right up to the limit always closes. Pay the loan down whenever the till can spare $500, and do not save. Keeping $2,000 in the till costs {less("keeps $2,000 back")}.</li>
<li><b>Give each track its own load:</b> timber to the mine, mail to the farm, grain to the forest, coal to the port. Mark coal, grain and timber KEEP, and sell the fish in the town.</li>
<li><b>In summer, send mail to the forest as well.</b> Mail pays half as much again then. It is worth {money(w("summer mail to the farm and the forest") - w("the base"))} over the ten years.</li>
<li><b>Keep the autumn’s grain in the yard</b> for the winter and the spring, up to the 12 wagons it holds. That is worth {money(w("grain kept back in autumn") - w("the base"))}.</li>
<li><b>Service an engine when it is under 60.</b> Anywhere from 50 to 65 will do. Without services a line ends with {money(w("never serviced"))} on normal, and on hard {100 - runs("never serviced", "hard")} in 100 close.</li>
<li><b>Buy a Heavy for the forest and the port in 1894,</b> poor prices or not. Leave the Goods engines at the mine and the farm. On hard you can wait a year.</li>
<li><b>Go to the nearest job, whatever it is.</b> Standing still for a third of the time costs {less("stands about 10%")}.</li></ol>
<h3>Then look at your own</h3>
<p>Play a game and write down three things: the season your fourth track opened, the most you ever owed, and WORTH at the start of 1893. Then compare them with the lines in this guide.</p>"""),
    ]
