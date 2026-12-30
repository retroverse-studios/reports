"""The words of the book Eight Arcades, and the checks that they are true. tools/eightarcades.py puts it together."""
import json
import os

import arcade_study as S
from arcade_study import A

read = lambda name: json.load(open(os.path.join(S.BUILD, name)))           # noqa: E731
LINKS, GAMES = zip(*[(s[0], s[1]) for s in read("arcades.json")["samples"]])
CHANCES, CHANGES, HABITS = read("arcade-chances.json"), read("arcade-changes.json"), read("arcade-habits.json")
CAREFUL = HABITS["the careful player"]
SILVER, ROCK, MAZE, DUSK, GIRDER, BUG, STAR, LASER = range(8)
NAMES = "January February March April May June July August September October November December".split()
LEVELS = ("easy", "normal", "hard")
SURE = 1000                             # a gap in dollars smaller than this may be luck
BEST = "sells at pull 3, three quarters, 8 coins"
ART = "A painting: a dim arcade at night, two rows of glowing machines, and an attendant in a white shirt walking down the orange aisle between them"


def money(v):
    return f"{'-' if v < 0 else ''}${abs(v):,}"


def when(m):
    return f"{NAMES[m % 12]} {1981 + m // 12}"


def worth(habit, level="normal"):
    return HABITS[habit][level]["worth"]


def change(name):
    return CHANGES[name]["was"], CHANGES[name]["now"]


def bought(n, a=0, b=35, kind=None):
    return [m for m in GAMES[n]["ledger"] if a <= m["month"] <= b and (kind is None or m["kind"] == kind)]


def real(n, month):
    """What the arcade was worth as this month began."""
    return CHANCES[str(n)]["real"][month]


def later(n, month, what="worth"):
    return CHANCES[str(n)]["line"][month][what]


def best_month(level):
    """The month end at which the careful player's arcade was worth most, and what."""
    line = CAREFUL[level]["months"]         # line[0] is the end of January 1981
    k = max(range(len(line)), key=line.__getitem__)
    return k, line[k]


def facts():
    """What the words below say, held to the games. A line that fails is a sentence to write again."""
    g = GAMES
    assert [f["over"] for f in g] == [2, 1, 1, 2, 1, 2, 3, 1] and [f["months"] for f in g] == [36, 34, 4, 36, 36, 36, 21, 14] and [f["worth"] for f in g] == [9040, -3090, -1420, 2000, -4000, 1940, 6870, -6230]
    # 1. keeping up
    assert len(bought(0, 0, 0, MAZE)) == 7 and len(bought(0, 0, 1, SILVER)) == 3 and len(g[0]["ledger"]) == 18 and g[0]["books"][0][1] == 7520 and g[0]["books"][9][1] == 20 and g[0]["books"][8][1] > 500
    assert all(m["sold"] is not None and 25 <= m["sold"] <= 30 for m in bought(0, 0, 0, MAZE)) and all(m["took"] >= 4800 and m["sold"] is None for m in bought(0, 0, 1, SILVER)) and g[0]["shorts"] == [0]
    assert [m["kind"] for m in g[0]["ledger"][10:]] == [GIRDER, GIRDER, BUG, BUG, BUG, GIRDER, STAR, STAR] and max(m["month"] for m in g[0]["ledger"]) == 21 and all(later(0, m) > 6000 for m in range(36)) and max(CHANCES["0"]["real"]) == real(0, 28) == 14290
    # 2. weeks from the end
    late = bought(1, 18)
    assert len(late) == 9 - 1 and sum(m["cost"] for m in late) == 8120 + 0 and g[1]["debt"] == 8030 and g[1]["floor"][-1] == 16 and len(g[1]["shorts"]) == 22 and max(CHANCES["1"]["real"]) == real(1, 16) == 3840 and sum(m["took"] for m in late) < sum(m["cost"] for m in late)
    assert max(v["open"] for v in CHANCES["1"]["line"]) < 40 and later(1, 18, "open") <= 12 and change("stops buying after June 1982, hard")[1]["open"] >= 85 and change("never stands about")[1]["open"] >= 80
    # 3. too much
    assert g[2]["floor"] == [9, 10, 14, 18] and g[2]["books"][0][1] == 7500 and g[2]["debt"] == 8330 and len(bought(2, 0, 0)) == 9 and len(bought(2, 2, 3, SILVER)) == 8 and sum(m["cost"] for m in bought(2, 2, 3)) == 3200
    assert sum(A.draw(A.pull_of(m["kind"], 0), False) for m in bought(2, 0, 0)) >= 28 and change("stops at ten machines, from February")[1]["open"] == 100 and sum(m["took"] for m in bought(2, 2, 3)) < 1000
    # 4. full boxes
    y = g[3]["years"]
    assert y[1][0] // y[1][2] == 6 and g[3]["rep"] == 200 and y[0][3] == 65 and change("empties at half full")[1]["worth"] > change("empties at half full")[0]["worth"] + 2500 and len(g[3]["ledger"]) == 18
    # 5. Silverballs
    assert all(m["kind"] == SILVER for m in g[4]["ledger"]) and len(g[4]["ledger"]) == 18 and g[4]["floor"][4] == 18 and [A.pull_of(SILVER, m) for m in (0, 16, 17, 35)] == [4, 4, 3, 3] and max(CHANCES["4"]["real"]) == real(4, 16) == 9800 and g[4]["books"][11][1] == 270 == g[4]["books"][27][1] < g[4]["books"][28][1] and g[4]["debt"] == 8020
    assert change("buys hits from January 1982")[1]["open"] == 100
    # 6. into the crash
    late = bought(5, 24)
    assert [m["cost"] for m in late if m["kind"] == LASER] == [2500, 2280, 2080] and sum(m["took"] for m in late if m["kind"] == LASER) == 1430 and len(late) == 8 and real(5, 24) == 10560 and "EVERY KIND" in g[5]["badges"] and g[5]["books"][23][1] == 470 and g[5]["debt"] == 5360
    # 7. sold
    assert g[6]["cash"] == -30 and g[6]["floor"][-1] == 18 and len(g[6]["shorts"]) == 7 and later(6, 20) < 4000 and sum(m["kind"] == SILVER and m["sold"] is None for m in g[6]["ledger"]) == 7 and A.DEMAND[29] * 3 < A.DEMAND[17] and 60 < HABITS["stands about a little"]["hard"]["open"] < 70 and g[7]["rep"] < 128
    # 8. fifty cents
    assert all(m["dear"] for m in bought(7, 0, 0)) and len(g[7]["ledger"]) == 7 and max(g[7]["takings"]) <= 850 and change("goes to 25c in July 1981")[1]["worth"] < 0 < 90 < change("goes to 25c in July 1981")[1]["open"] and change("goes to 25c in October 1981")[1]["open"] < 10
    # the habits
    w = worth
    assert min(w("sells a machine at pull 3", v) - w("the careful player", v) for v in LEVELS) > 1400 and w("sells a machine at pull 4") < -5000 and HABITS["sells a machine after 3 repairs"]["normal"]["open"] == 0 and HABITS["50c for everything"]["easy"]["open"] == 0
    assert w("stops at three quarters of the crowd") > w("the careful player") + 1000 and w("never borrows more") < w("the careful player") - 2000 and w("no Silverballs or Rock Storms") < w("the careful player") - 5000 and w("never stops buying") < w("the careful player") - 2500
    assert all(best_month(v)[0] == 27 for v in LEVELS) and best_month("hard")[1] > 5000 and worth("the careful player", "hard") < 0 and worth(BEST, "hard") > 2500 and all(HABITS[BEST][v]["open"] == 100 for v in LEVELS)


def what(name, words, by_open=True):
    was, now = change(name)
    return dict(words=words, open=by_open, was=was["open" if by_open else "worth"], now=now["open" if by_open else "worth"])


def chapters():
    g = GAMES
    told = [
        ("Keeping up with the hits", "Normal level. Open to the end, an ARCADE KING", "Seven hits on day one, on the bank’s money",
         "This owner borrowed $4,500 on the first day and bought seven Maze Mouses. By the end of October all but $20 of the loan was paid.",
         0, "Loan paid back", 10,
         [("What went right", "In January 1981 a Maze Mouse has a pull of 9. Seven of them bring in every child there is, and three Silverballs gave the children who could not get on one something to play. The till came up short once, at the end of the first month, and never again."),
          ("Swapping", f"When a stronger kind came out, a weak machine made room for it: Girder Gus, then Bug Garden, then Star Picket. The last purchase was in October 1982. All seven Maze Mouses were sold between February and July 1983, while they would still fetch something.\nThe three Silverballs stayed to the end. Each cost $400 and took more than $4,800. They bring in few children themselves, and live off the crowd that the hits draw."),
          ("Steady all the way", f"The dashed line climbs slowly, with no big step in it. No single month won this game. The same few habits, kept up for three years, did.")],
         [what("lets the loan alone", f"From the first day, no more is borrowed. The middle finish is worth:", False), what("stops buying after June 1982", "Nothing is bought after June 1982. The middle finish is worth:", False)],
         "Borrow for hits while the crowd is growing, and pay it back before the crowd goes."),
        ("Weeks from the end", "Hard level. Closed in October 1983", "Machines bought for a crowd that was leaving",
         "It closed $30 over the bank’s limit, with 16 machines still on the floor and ten weeks to go.",
         1, "Last good month to stop buying", 18,
         [("What the last machines did", f"After June 1982 this owner bought eight more machines for {money(8120)}. They took less than they cost. The crowd is at its height in June and July 1982, and every month after that a new machine has fewer children to pay for it."),
          ("Behind from the first year", "On hard the rent is higher and the troublemakers come more often. The till could not pay all the bills in 22 of the 34 months, and what it cannot pay goes on the loan. This owner also stood about now and then. On easy that costs a little. Here it cost the arcade."),
          ("The month it was worth most", f"The arcade was worth {money(real(1, 16))} at the start of May 1982. Selling up then would have been a SOLID TRADE.")],
         [what("stops buying after June 1982, hard", "Nothing is bought after June 1982. Games still open at the end:"), what("never stands about", "From the first day, there is always a job in hand. Games still open at the end:")],
         "On hard, stop buying in the summer of 1982."),
        ("Too much, too soon", "Normal level. Closed in April 1981", "Eighteen machines in four months",
         "The first nine machines were enough. The next nine closed the doors.",
         2, "Enough machines", 1,
         [("Enough in January", "The nine machines bought in January already had the pull to bring in every child there was. More pull than that brings nobody."),
          ("What the rest did", f"In March and April the owner filled every place left with eight Silverballs, for {money(3200)}. Between them they took less than $1,000, because the same children were now spread over 18 machines. Each one also costs $20 a month in power."),
          ("No room for a bad month", "The loan stood at $7,500 from the first day, and the bank’s limit is $8,000. Two months of short bills were enough to go over it. The arcade closed owing $8,330, with good machines on the floor.")],
         [what("stops at ten machines, from February", "From February it buys only what the crowd needs, with ten machines at least. Games still open at the end:"), what("stops buying in February", "It buys nothing at all after January. Games still open at the end:")],
         "Count the children, then the machines. And leave a month’s bills between you and the bank."),
        ("The boxes were full", "Easy level. Open to the end, worth $2,000", "Good machines that could not take a coin",
         "The right machines at the right time, on the easy level, and very little to show for it.",
         3, "The new year", 12,
         [("What was wrong", "This owner waited until a coin box was full before emptying it, and stood about in between. In 1982, the best year there is, a machine stood with a full box one day in six. A full box takes no more coins and no child will play that machine."),
          ("It costs twice", "The coins are lost, and so is the name. In 1981 about 65 children went home with half their money or more. Each one makes the arcade’s name a little worse, and fewer children come the next day."),
          ("The box is a clock", "A box holds 32 coins. At the height of the crowd a strong machine fills it in about two months. Walk the rows even when nothing blinks.")],
         [what("empties at half full", "From the first day, a box is emptied when it is half full. The middle finish is worth:", False), what("empties at half full, from 1982", "The same, but only from January 1982. The middle finish is worth:", False)],
         "Empty a box at half full. On the way past, empty it sooner."),
        ("Nothing but Silverballs", "Normal level. Closed in December 1983, the last month", "The cheapest machine, eighteen times",
         f"In May 1982 this arcade was worth {money(real(4, 16))}. It closed on the last day of the game.",
         4, "The Silverball’s pull drops to 3", 17,
         [("Why it looked so good", "Silverballs are cheap, they fade slowly and they earn well. By the end of 1981 the loan was almost paid."),
          ("What happened in June 1982", "Only a machine’s pull above 3 brings children in. A Silverball’s pull is 4 until May 1982, so 18 of them bring in a fair crowd, one point each. In June 1982 the pull drops to 3. That is the month when most children are about, and from then on this floor brought in nobody but the few who come anyway."),
          ("A slow end", "After that the takings could not pay the rent. The cash lasted until the spring of 1983, and then every month went on the loan. It closed $20 over the limit.")],
         [what("buys hits from January 1982", "From January 1982 it buys the strongest machines out, and swaps Silverballs for them. Games still open at the end:")],
         "Old machines live off the crowd. Something else has to bring the crowd in."),
        ("Buying into the crash", "Normal level. Open to the end, worth $1,940", "Three Laser Lanes in 1983",
         f"At the start of 1983 this arcade was worth {money(real(5, 24))}. It kept on buying, and gave nearly all of it back.",
         5, "The crash begins", 24,
         [("The last eight machines", "Eight machines were bought in 1983. Three of them were Laser Lanes, the strongest machine in the game, for $2,500, $2,280 and $2,080. Between them the three took $1,430."),
          ("A strong pull on an empty street", "Laser Lanes comes out in June 1983. By then there are under a third as many children about as there were a year before, and by December a tenth. A machine can only draw children who are there. It wears three times as fast as the others, too."),
          ("What it did win", "It has the badge for EVERY KIND, and that badge needs a Laser Lanes. If you want the badge, buy one, and buy nothing else that year.")],
         [what("stops buying after 1982", "It buys nothing after December 1982. The middle finish is worth:", False)],
         "The best machine in the shop comes out in the worst year to buy it."),
        ("Sold at the top", "Normal level. Sold in September 1982, a LOCAL LEGEND", "Leaving before the crowd does",
         "This owner sold up two months after the crowd’s height, and kept what the arcade was worth.",
         6, "Sold", 20,
         [("Was it right to sell?", f"Yes, for this owner. The till was empty, seven months had come up short, and seven of the 18 machines were old Silverballs. Played on from the last month, the middle finish was worth {money(later(6, 20))}. Selling brought {money(g[6]['worth'])}."),
          ("What selling costs", "A sold arcade can be a LOCAL LEGEND and no more. ARCADE KING is kept for those who stay open for the three years."),
          ("Could it have waited?", f"A tidier arcade goes on gaining for longer. The careful player in this book is worth most at the end of April 1983. The page after the eight games shows it month by month.")],
         [dict(words="It stays open instead, from September 1982. What it ends with:", open=False, was=g[6]["worth"], now=later(6, 20))],
         "If the arcade is only getting by, sell it while it is worth something."),
        ("Fifty cents a play", "Easy level. Closed in February 1982", "Twice the money from nobody",
         "Seven machines at 50c, on the easy level. The best month took $850.",
         7, "Too late to change", 6,
         [("What 50c does", "At 50c a machine counts as 4 weaker, both when children choose what to play and when they decide to come in. A Maze Mouse goes from 9 to 5, so it brings in a third as many children. A Silverball at 50c goes from 4 to nothing."),
          ("The name goes too", "Children who came in found nothing they would pay for, and left with their money. The name fell, and then fewer came."),
          ("Going back takes too long", "The second change below puts the price back to 25c in July 1981. Nearly every game then stays open, but the middle one ends worth less than nothing. In October it is too late: 4 games in 100 stay open.")],
         [what("keeps to 25c", "The same machines at 25c, from the first day. Games still open at the end:"), what("goes to 25c in October 1981", "25c from October 1981. Games still open at the end:")],
         "Ask 50c for a machine with a pull of 9 or more. Leave the rest at 25c."),
    ]
    return [dict(title=t, place=place, about=about, how=how, link=LINKS[n], real=CHANCES[str(n)]["real"], line=CHANCES[str(n)]["line"], mark=mark, marked=marked, parts=parts, whats=whats, last=last,
                 say=f"A chart in three parts for {t}: what the arcade was worth and where it was heading, how many games in 100 stayed open from each month, and the machines on its floor")
            for (t, place, about, how, n, marked, mark, parts, whats, last) in told]


def introduction():
    return f"""<p>The report at the end of <i>Arcade</i> tells you what your machines made and where the money went. This guide takes eight games further. Where was each one won or lost? And what would have changed it?</p>
<h3>Whose games these are</h3>
<p>Programs played all eight, by the game’s own rules, and no person’s game is here. Each plays in a different style, some of them bad on purpose. You can read their reports on <a href="https://reports.retroverse.studio/arcade/samples.html">the report page</a>.</p>
<h3>How the guide knows</h3>
<p>A program went back to the start of every month and let the same player finish the game from there, {CHANCES['0']['line'][0]['games']} times over, with the luck new each time. That shows where the arcade was heading. Then one thing was changed, and the game was finished {CHANGES['keeps to 25c']['now']['games']} times more. These numbers belong to that player. Yours will be different, and the reasons should still hold.</p>
<h3>How to read the charts</h3>
<p><b>The orange line</b> is what the arcade was worth as each month began: the cash, less the loan, plus the machines at their second-hand price. <b>The dashed blue line</b> is where it was heading, the worth of the middle one of the {CHANCES['0']['line'][0]['games']} finishes from there.</p>
<p><b>The black line</b> is how many games in 100 stayed open to the end of 1983 from that month. <b>The columns</b> are the machines on the floor. The black part is those with a pull above 3, which bring children in. The grey part is the rest, which only serve those who come.</p>
<h3>Three rules to know first</h3>
<ol class="try"><li><b>Only pull above 3 brings children in.</b> Add up what each machine has above 3. At 28 every child about comes in, and more than that brings no more.</li>
<li><b>Pull and price fall together.</b> A machine is worth half of what it would cost to buy that month.</li>
<li><b>The crowd comes and goes by itself.</b> It is at its height in June and July 1982. By December 1983 it is a tenth of that.</li></ol>"""


def cell(habit, level):
    r, plain = HABITS[habit][level], CAREFUL[level]
    gap = r["worth"] - plain["worth"]
    cls = ' class="good"' if gap >= SURE else ' class="bad"' if gap <= -SURE or r["open"] <= plain["open"] - 10 else ""
    return f"<td{cls}>{'all close' if r['open'] == 0 else money(r['worth'])}</td>" if not 0 < r["open"] < 90 else f"<td{cls}><small>{100 - r['open']} close</small>{money(r['worth'])}</td>"


def table(*groups):
    rows = f'<tr class="plain"><th scope="row">The careful player, as it is</th>{"".join(cell("the careful player", v) for v in LEVELS)}</tr>'
    for name, habits in groups:
        rows += f'<tr class="group"><th colspan="4" scope="colgroup">{name}</th></tr>' + "".join(f'<tr><th scope="row">{words}</th>{"".join(cell(h, v) for v in LEVELS)}</tr>' for words, h in habits)
    return f'<table class="habits"><thead><tr><th scope="col">What is changed</th><th scope="col">Easy</th><th scope="col">Normal</th><th scope="col">Hard</th></tr></thead><tbody>{rows}</tbody></table>'


def curve():
    """What the careful player's arcade was worth as each month ended, on the three levels."""
    W, L, R, T, P = 900, 74, 90, 20, 280
    top, low = 16000, -4000
    x, y = lambda m: L + (W - L - R) * m / 36, lambda v: T + P * (top - v) / (top - low)      # noqa: E731
    out = [f'<svg viewBox="0 0 {W} {T + P + 30}" class="course" role="img" aria-label="What the careful player’s arcade is worth as each month ends, on easy, normal and hard. All three are highest at the end of April 1983">']
    for v in range(low, top + 1, 4000):
        out.append(f'<line x1="{L}" x2="{W - R}" y1="{y(v):.1f}" y2="{y(v):.1f}" class="{"grid" if v else "base"}"/><text x="{L - 8}" y="{y(v) + 5:.1f}" text-anchor="end">{money(v)}</text>')
    k = best_month("normal")[0] + 1
    out.append(f'<line x1="{x(k):.1f}" x2="{x(k):.1f}" y1="{T}" y2="{T + P}" class="shut"/><text x="{x(k) + 7:.1f}" y="{T + P - 8}" class="strong">End of April 1983</text>')
    for level, cls in zip(LEVELS, ("heading", "worthline", "openline")):
        pts = CAREFUL[level]["months"] + [CAREFUL[level]["worth"]]
        out.append(f'<path class="line {cls}" d="{"".join(f"{"L" if i else "M"}{x(i + 1):.1f} {y(v):.1f}" for i, v in enumerate(pts))}"/><text x="{x(36) + 8:.1f}" y="{y(pts[-1]) + 5:.1f}" class="strong">{level.title()}</text>')
    for yr in range(3):
        out.append(f'<text x="{x(12 * yr + 6):.1f}" y="{T + P + 22}" text-anchor="middle">{1981 + yr}</text>')
    return "".join(out) + "</svg>"


def study():
    """The pages after the games: (id, title, a line for the contents, the page)."""
    w, tried = worth, sum(1 for h in HABITS if h != "the careful player" and not h.startswith("sells at pull 3, "))
    games = sum(r["games"] for h in HABITS.values() for r in h.values())
    ends = [("Open, ARCADE KING", "Hits on the first day, with borrowed money"), ("Closed, October 1983", "Buying after the crowd’s height"), ("Closed, April 1981", "Nine machines more than it needed"), ("Open, $2,000", "Full coin boxes"),
            ("Closed, December 1983", "Nothing on the floor to bring children in"), ("Open, $1,940", "Buying in 1983"), ("Sold, LOCAL LEGEND", "Leaving in time"), ("Closed, February 1982", "50c for everything")]
    rows = "".join(f'<tr><th scope="row">{c["title"]}</th><td>{a}</td><td>{b}</td></tr>' for c, (a, b) in zip(chapters(), ends))
    peak = {v: best_month(v)[1] for v in LEVELS}
    return [
        ("ends", "What settled the eight", "One reason each, and five questions to ask", f"""<table><thead><tr><th scope="col">Game</th><th scope="col">How it ended</th><th scope="col">What settled it</th></tr></thead><tbody>{rows}</tbody></table>
<p>Three of the four that closed did so because of what they bought, and the fourth because of what it charged. Every one of the four still had machines on the floor when the bank came.</p>
<h3>Five questions to ask in January and July</h3>
<ol class="try"><li><b>What brings the children in?</b> Add up each machine’s pull above 3, and see how far it is from 28.</li>
<li><b>Which machine has dropped to 3?</b> Sell it, or swap it for a strong one.</li>
<li><b>How far is the loan from $8,000?</b> Keep at least one month’s bills between them.</li>
<li><b>Is the crowd growing or shrinking?</b> It grows until June 1982. A machine bought after that has less and less time to pay for itself.</li>
<li><b>If you sold up today, what would you have?</b> SEE BOOKS shows it, under WORTH.</li></ol>
<p>Your own report has all of this in its charts and in its list of machines.</p>"""),
        ("sell", "When to sell the arcade", "What it is worth, month by month", f"""<p>The careful player is the one the next pages measure everything against. It played {CAREFUL["normal"]["games"]} games on normal and {CAREFUL["easy"]["games"]} on each of the others. These lines are what the middle game was worth as each month ended.</p>
<div class="wide">{curve()}</div>
<p>On all three levels an arcade is worth most at the <b>end of April 1983</b>: about {money(peak["easy"])} on easy, {money(peak["normal"])} on normal and {money(peak["hard"])} on hard. After that the takings no longer pay the rent, and the machines lose their price. Those who stay to the end have {money(w("the careful player", "easy"))}, {money(w("the careful player"))} and {money(w("the careful player", "hard"))}.</p>
<h3>So sell in April?</h3>
<p>It depends what you want. A sold arcade is a LOCAL LEGEND at best, and it needs $5,000 for that. On hard, selling in April 1983 makes one of an arcade that would have ended IN THE RED.</p>
<p>To be an ARCADE KING you have to stay, and end with $8,000 or more. That means going into the bad months with little on the loan and no weak machines, and giving back as little as you can.</p>"""),
        ("habits", "What a habit is worth: buying", f"{tried} habits, over {games:,} games", f"""<p>The careful player buys the strongest machine it can afford until the crowd is full and it has ten machines. It swaps weak ones for strong ones, owes $4,500 at most, empties a box at half full, asks 50c at pull 9 and over, and stops buying in October 1982. Here one habit at a time is changed. The numbers are what the middle game was worth at the end. Green is at least $1,000 better, red at least $1,000 worse or many more games closed. Anything between may be luck. Where some games closed, it says how many in 100.</p>
{table(("Which machines", [("Never buys a Silverball or a Rock Storm", "no Silverballs or Rock Storms"), ("Two Silverballs before anything else", "two Silverballs first"), ("Only Silverballs", "only Silverballs"), ("Never swaps a weak machine for a strong one", "never swaps")]),
       ("How many", [("Stops at half the crowd", "stops at half the crowd"), ("Stops at three quarters of the crowd", "stops at three quarters of the crowd"), ("At least 14 machines", "at least 14 machines"), ("Fills all 18 places", "all 18 places filled")]),
       ("When to stop buying", [("After June 1981", "buys nothing after June 1981"), ("After 1981", "buys nothing after 1981"), ("After June 1982", "buys nothing after June 1982"), ("After 1982", "buys nothing after 1982"), ("Never", "never stops buying")]),
       ("When to sell a machine", [("Never", "never sells a weak machine"), ("At pull 1", "sells a machine at pull 1"), ("At pull 3", "sells a machine at pull 3"), ("At pull 4", "sells a machine at pull 4"), ("After its third repair", "sells a machine after 3 repairs")]))}
<p>Selling at pull 3 is the best single habit here. Selling after three repairs is the worst: a busy machine is repaired dozens of times, and a repair costs $30.</p>"""),
        ("habits2", "What a habit is worth: money and work", "The loan, the price and the walking", f"""{table(("The loan", [("Never borrows more", "never borrows more"), ("Owes $6,000 at most", "owes $6,000 at most"), ("Owes $7,500 at most", "owes $7,500 at most"), ("Never pays any back", "never repays"), ("Always keeps $1,000 in the till", "keeps $1,000 back")]),
       ("The price of a play", [("25c for everything", "25c for everything"), ("50c for everything", "50c for everything"), ("50c from pull 8", "50c from pull 8")]),
       ("On the floor", [("Empties a box at 8 coins", "empties a box at 8 coins"), ("Empties a box when it is full", "empties a box when it is full"), ("Leaves the troublemaker alone", "leaves the troublemaker alone"), ("Never stands about", "never stands about"), ("Stands about a lot", "stands about a lot")]))}
<p>Standing about costs more than any mistake in the shop. On hard, an owner who stands about only a little more loses a third of the games.</p>
<h3>The good habits together</h3>
{table(("Sells at pull 3, and", [("stops at three quarters of the crowd", "sells at pull 3, three quarters"), ("the same, and empties a box at 8 coins", BEST), ("half the crowd, 8 coins, owes $6,000", "sells at pull 3, half the crowd, 8 coins, owes $6,000")]))}
<p>Together they are worth about {money(round((w(BEST) - w("the careful player")) / 100) * 100)} more on normal, and on hard they turn a loss into {money(w(BEST, "hard"))}. On normal that is just short of ARCADE KING, which leaves the rest to you.</p>"""),
        ("try", "Ten things to try", "One at a time", f"""<p>Take one into your next game and leave the rest. The numbers are what the middle game was worth on normal, where the careful player ends with {money(w("the careful player"))}.</p>
<ol class="try">
<li><b>Borrow in January 1981.</b> Never borrowing more ends with {money(w("never borrows more"))}. The crowd grows for 18 months, and a hit pays for itself long before that.</li>
<li><b>Buy Maze Mouse first.</b> It is the strongest machine out, for $1,100.</li>
<li><b>Then buy a few Silverballs.</b> They serve the crowd the hits bring in, for $400. An owner who never buys an old machine ends with {money(w("no Silverballs or Rock Storms"))}.</li>
<li><b>Stop before the crowd is full.</b> Three quarters of it, a total of about 20 above 3, ends with {money(w("stops at three quarters of the crowd"))}.</li>
<li><b>Sell a machine when its pull is 3.</b> That ends with {money(w("sells a machine at pull 3"))}. Do not hurry: selling at 4 ruins the game.</li>
<li><b>Keep repairing.</b> A repaired machine breaks more often, but a new one costs far more than the repairs.</li>
<li><b>Ask 50c only at pull 9 or more.</b> Asking it at 7 costs about {money(round((w("the careful player") - w("50c from pull 7")) / 100) * 100)}.</li>
<li><b>Never stand still.</b> Empty boxes as you pass them, even at 8 coins.</li>
<li><b>Buy nothing in 1983.</b> Going on buying ends with {money(w("never stops buying"))}.</li>
<li><b>Look at WORTH in April 1983.</b> Decide then whether to sell, or to stay and try for ARCADE KING.</li></ol>
<h3>Then look at your own</h3>
<p>Play a game and write down three things: the month you stopped buying, the month your loan was paid, and WORTH at the end of April 1983. Then compare them with the owners in this guide.</p>"""),
    ]
