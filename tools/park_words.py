"""The words of the book Eight Parks, and the checks that they are true. tools/eightparks.py puts it together."""
import json
import os

import park_study as S
from park_study import P

read = lambda name: json.load(open(os.path.join(S.BUILD, name)))           # noqa: E731
LINKS, GAMES = zip(*[(s[0], s[1]) for s in read("parks.json")["samples"]])
CHANCES, CHANGES, HABITS = read("park-chances.json"), read("park-changes.json"), read("park-habits.json")
CAREFUL = HABITS["the careful player"]
IGUANODON, STEGOSAUR, TRICERATOPS, BRACHIOSAUR, ALLOSAUR, TYRANNOSAUR = range(6)
BUILT, BOUGHT, LEFT, DIED, FENCE, ESCAPE = range(6)
QUARTERS = ("spring", "summer", "autumn", "winter")
LEVELS = ("easy", "normal", "hard")
SURE = 5000                             # a gap in dollars smaller than this may be luck
BEST = "the same, never stands about"
TOP = P.MONEY_MAX


def money(v):
    return f"{'-' if v < 0 else ''}${abs(v):,}"


def about(v, to=1000):
    return money(round(v / to) * to)


def when(n):
    return f"{QUARTERS[n % 4]} {1925 + n // 4}"


def worth(habit, level="normal"):
    return HABITS[habit][level]["worth"]


def stay(habit, level="normal"):
    return HABITS[habit][level]["open"]


def change(name):
    return CHANGES[name]["was"], CHANGES[name]["now"]


def events(n, what, a=0, b=39, kind=None):
    return [e for e in GAMES[n]["events"] if e["what"] == what and a <= e["season"] <= b and (kind is None or e.get("kind") == kind)]


def real(n, season):
    """What the park was worth as this season began."""
    return CHANCES[str(n)]["real"][season]


def later(n, season, what="worth"):
    return CHANCES[str(n)]["line"][season][what]


def herds(n):
    """How many animals the park had as each season ended."""
    out, pens = [], [IGUANODON] + [None] * 4
    for season in range(GAMES[n]["seasons"]):
        for e in GAMES[n]["events"]:
            if e["season"] == season and e["what"] in (BOUGHT, LEFT, DIED):
                pens[e["pen"]] = e["kind"] if e["what"] == BOUGHT else None
        out.append(sum(k is not None for k in pens))
    assert sorted(k for k in pens if k is not None) == sorted(k for k in GAMES[n]["kinds"] if k != P.NO_KIND)
    return out


def facts():
    """Every number the words give, held to the games and the study. A failed line here means the words want changing."""
    g, bought = GAMES, lambda n, k: [e["season"] for e in events(n, BOUGHT, kind=k)]
    owed = lambda n: [e[1] for e in g[n]["ends"]]                                                                  # noqa: E731
    # the rules the words give
    assert P.HUNGRY * 100 // 256 == 50 and P.WEAK * 100 // 256 == 37 and P.PEN_COST[1:] == [1000, 1500, 2000, 3000] and P.VET == 150 and P.WARDEN_FEE == 400 and P.SICK_MAX == 4
    draws = [a[3] for a in P.ANIMALS]
    assert sum(draws[:3]) == 63 and sum(draws[:4]) == 85 and sum(draws[:5]) == 113 and sum(draws) - draws[1] == 139 and sum(draws) - draws[2] == 140 and draws[TYRANNOSAUR] == 44
    assert [a[10] for a in P.ANIMALS] == [200, 400, 600, 800, 1100, 2000] and [a[4] for a in P.ANIMALS] == [30, 50, 80, 200, 150, 250]
    # 1. five pens
    assert bought(0, STEGOSAUR) == [0] and bought(0, TRICERATOPS) == [5] and bought(0, BRACHIOSAUR) == [9] and bought(0, ALLOSAUR) == [12] and bought(0, TYRANNOSAUR) == [13]
    assert max(owed(0)) == 7300 and owed(0)[16:] == [0] * 24 and len(g[0]["shorts"]) == 7 and all(real(0, n) < 0 for n in range(9)) and real(0, 9) > 0 and g[0]["escapes"] == 1 and g[0]["worth"] == 93800
    assert all(later(0, n, "open") >= 98 for n in range(40)) and [e["season"] for e in events(0, DIED)] == [29] and bought(0, IGUANODON) == [31]
    # 2. three
    assert g[1]["built"] == 3 and g[1]["worth"] == 30250 and [v["kind"] for v in g[1]["stays"]] == [0, 1, 2] and g[1]["ends"][11][0] == 1700 and owed(1)[9:] == [0] * 31 and g[1]["ends"][16][0] == 15120
    assert all(v["open"] == 100 for v in CHANCES["1"]["line"]) and P.PEN_COST[3] + P.PEN_COST[4] + P.ANIMALS[BRACHIOSAUR][2] + P.ANIMALS[ALLOSAUR][2] == 17000 and g[0]["takings"][9] == 10860 and g[0]["takings"][17] == 33000
    a, b, c = (change(f"fills the park from {s}")[1] for s in ("summer 1927", "spring 1929", "spring 1931"))
    assert a["worth"] > 90000 and 60000 < b["worth"] < 85000 and c["worth"] < 32000 and min(v["open"] for v in (a, b, c)) >= 95
    # 3. too much
    assert g[2]["debt"] == 14190 and owed(2)[0] == 10520 and bought(2, TYRANNOSAUR) == [12] and g[2]["seasons"] == 13 and [e["season"] for e in events(2, BOUGHT)] == [0, 0, 8, 9, 12] and len(events(2, FENCE, 12, 12)) == 2 and owed(2)[11] == 6470
    assert max(later(2, n, "open") for n in range(7)) <= 6 and later(2, 7, "open") >= 45 and later(2, 12, "open") >= 90 and change("owes $6,000 at most")[1]["open"] >= 95 and stay("borrows to the limit") <= 6
    # 4. behind
    y = g[3]["years"]
    assert [e["season"] for e in events(3, DIED, 0, 20)] == [16] and events(3, DIED, 16, 16)[0]["pen"] == 4 and bought(3, ALLOSAUR) == [13, 31] and bought(3, TYRANNOSAUR) == [14] and g[3]["seasons"] == 36 and max(CHANCES["3"]["real"]) == real(3, 23) == 35680
    assert later(3, 16, "open") >= 45 and max(later(3, n, "open") for n in range(17, 36)) <= 6 and change("never behind")[1]["open"] >= 88 and change("never behind, from summer 1929")[1]["open"] < 40 and g[3]["debt"] == 14930 and y[3][:2] == [240, 49] and g[0]["years"][3][:2] == [253, 2]
    assert g[3]["ends"][30][1] == 0 and g[3]["ends"][31][1] == 6190
    # 5. fences
    assert g[4]["escapes"] == 13 and g[4]["hurt"] == 3 and all(e["answer"] == 0 for e in events(4, ESCAPE)) and events(4, ESCAPE)[0]["season"] == 4 and len(events(4, ESCAPE, 16, 16)) == 5 and g[4]["name"] < P.START_NAME and g[4]["seasons"] == 18
    assert change("mends in time")[1]["open"] >= 88 and change("clears the path")[1]["open"] < 40 and sum(e["hurt"] for e in events(4, ESCAPE)) == 3
    # 6. sold
    assert g[5]["worth"] == 55560 and g[5]["over"] == 3 and g[5]["seasons"] == 19 and later(5, 18) > 90000 and later(5, 18, "open") == 100 and real(5, 18) == 55590 and P.LEVELS[1]["year"][5] == 13 and P.LEVELS[1]["year"][1] == 14 and P.LEVELS[1]["year"][7] * 2 < P.LEVELS[1]["year"][4] and g[5]["rank"] == 3 and real(5, 17) == 33370
    # 7. fewer
    assert [e["season"] for e in events(6, LEFT)][-3:] == [18] * 3 and g[6]["worth"] == 28510 and real(6, 18) == 48120 and g[6]["takings"][17] == 33150 and g[6]["takings"][18] == 4290 and change("keeps all five")[1]["worth"] > 85000 and max(CHANCES["6"]["real"]) == 50080
    # 8. the vet
    assert len(events(7, DIED)) == 11 and all(e["answer"] == 2 for e in events(7, ESCAPE)) and 60 <= 100 - change("calls the vet")[0]["open"] <= 72 and change("calls the vet")[1]["open"] > 90 and change("mends in time, easy")[1]["open"] < 60 and max(CHANCES["7"]["real"]) == real(7, 23) == 84150
    spent = sum(P.ANIMALS[e["kind"]][2] for e in events(7, BOUGHT, 31))
    assert spent == SPENT, spent
    # the habits
    n, h = CAREFUL["normal"]["seasons"], CAREFUL["hard"]["seasons"]
    assert max(n) == n[27] and max(h) == h[27] and n[20] - n[12] > n[27] - n[20] and abs(CAREFUL["normal"]["ended"] - n[27]) < 8000 and h[27] - CAREFUL["hard"]["ended"] > 20000
    w = worth
    assert w("feeds as soon as he can") < 30000 and w("feeds when it is very hungry") < 20000 and stay("mends at 180") < 65 and w("mends at 150") < w("the careful player") and stay("never calls the vet") < 25 and stay("$2 always") == 0 and all(stay("a dollar over", v) == 0 for v in LEVELS)
    assert stay("owes $9,000 at most", "hard") == 0 and w("never borrows more") < 15000 and stay("owes $9,000 at most") < 85 and w("sells down to three in 1929") < 40000 and w("the triceratops makes room") > w("the careful player") + 5000 and w("never the allosaur", "hard") > w("the careful player", "hard") + 5000
    assert w("never stops buying") > w("the careful player") and w(BEST) >= 95000 and w(BEST, "hard") > w("the careful player", "hard") + 15000


SPENT = 58000                           # by park 8, on animals, from the winter of 1932 on


def what(name, words, by_open=True):
    was, now = change(name)
    return dict(words=words, open=by_open, was=was["open" if by_open else "worth"], now=now["open" if by_open else "worth"])


def chapters():
    g, still = GAMES, "Games still open at the end:"
    told = [
        ("Five pens, five animals", "Normal level. Open to the end, WORLD FAMOUS", "One more animal each time the park could carry it",
         "This keeper filled the park a pen at a time, the cheapest animal first, and had the tyrannosaur by the summer of 1928.",
         0, "The tyrannosaur", 13,
         [("In the red for two years", f"If this park had been sold in any season before the summer of 1927, it would have been worth less than nothing. The loan reached $7,300, and in seven seasons the till could not pay all the costs. None of that was a mistake. Nearly every game played on from any of those seasons stays open."),
          ("Why the last animals matter most", "A fourth animal brings the $2 ticket. Five with the tyrannosaur bring the $3 one, and every animal adds to the stalls as well. A summer’s takings went from $10,860 in 1927 to $33,000 in 1929."),
          ("After 1929", "The debt was gone by the spring of 1929, before the crash. Through the slump the park made about as much as it cost, and it stood still at about $90,000. When the iguanodon died in 1932, another took its pen the same year.")],
         [what("never buys the tyrannosaur", "The same park with no tyrannosaur. The middle finish is worth:", False), what("borrows nothing more", "Nothing is borrowed from the first day. The middle finish is worth:", False)],
         "Fill the park while the crowds are growing."),
        ("Three is company", "Normal level. Open to the end, COUNTY PRIDE", "Safe, and nowhere to go",
         "Three cheap animals, the loan paid by the summer of 1927, and then nothing changed for seven years.",
         1, "The loan is paid", 10,
         [("What was wrong with it?", "Nothing went wrong. Of all the finishes from every season of this game, not one closed. But three cheap animals draw 63 between them, and the visitors will not pay a $2 ticket until the park draws 64. This one asked $1 for ten years."),
          ("The money was there", f"In the spring of 1929 there was $15,120 in the till and nothing on the loan. The last two pens, a brachiosaur and an allosaur cost $17,000 together."),
          ("How late is too late?", "The first two changes below start to fill the park in 1927 and in 1929. Both pay well. The same thing begun in the spring of 1931 gains nothing: the slump is at its worst, and the new animals cannot earn back their price.")],
         [what("fills the park from summer 1927", "It fills the park from the summer of 1927. The middle finish is worth:", False), what("fills the park from spring 1929", "The same, from the spring of 1929:", False), what("fills the park from spring 1931", "The same, from the spring of 1931:", False)],
         "A safe park with money in the till is the one that should buy."),
        ("Too much, too soon", "Normal level. Closed in the spring of 1928", "The bank’s last dollar",
         "This keeper borrowed all the bank would lend, twice. The first time it was lucky.",
         2, "The tyrannosaur", 12,
         [("The first time", "On the first day it built two pens and bought two animals, and ended the season owing $10,520. The bank closes a park that owes more than $12,000. From there, 97 games in 100 close, nearly all of them in the autumn of 1926, when the same keeper borrows to the limit again for a brachiosaur. This one put that off until 1927, and by then it could pay."),
          ("The second time", "In the spring of 1928 it had five animals and good crowds. In that one season it put up two better fences and bought the tyrannosaur. When the season’s costs came, the till was empty and the loan had no room. It closed owing $14,190."),
          ("What it had", "A full park, no escape in three years, and takings of $12,710 in its last season. Played again from the start of that season, 93 games in 100 stay open. It was unlucky at the end, and it had left no room for bad luck.")],
         [what("owes $6,000 at most", f"It never owes more than $6,000. {still}")],
         "Half of what the bank will lend fills a park. All of it closes one."),
        ("Behind with the feeding", "Hard level. Closed in the winter of 1933", "Late to the gate, and one death too many",
         "It fed late, mended late and stood about in between. On hard, that was enough.",
         3, "The allosaur dies", 17,
         [("One death", "As the spring of 1929 began, one finish in two stayed open. That season the allosaur fell sick and died. The other four draw less than 128 between them, so the fair ticket fell from $3 to $2, with the tyrannosaur’s $2,000 in wages still to pay each season. From then on nearly every finish closes."),
          ("Why it died", "In 1928 its animals were hungry one week in five. In park 1 it was one in a hundred. A starving animal is far likelier to fall sick, and a sick one dies after four weeks. A hungry one also wears its fence twice as fast."),
          ("The chance to leave", f"The park was worth the most at the start of the winter of 1930, {money(real(3, 23))}. Selling it then would have made it COUNTY PRIDE. It stayed, and in the winter of 1932 it borrowed again for another allosaur.")],
         [what("never behind", f"From the first day it feeds and mends in time, and never stands about. {still}"), what("never behind, from summer 1929", f"The same, but only from the summer of 1929. {still}")],
         "Feed first. The rest of the park hangs on it."),
        ("The fences went", "Normal level. Shut by the county in the summer of 1929", "Thirteen escapes and an open gate",
         "It mended a fence only when it was all but gone, and never once cleared the path.",
         4, "The first escape", 4,
         [("Thirteen times", "The first animal got out in the spring of 1926, and twelve more followed. Each escape takes a piece off the park’s name, and the crowd goes with it. The name was lower in 1929 than on the first day."),
          ("Three visitors", "Each time, this keeper chose STAY OPEN. The gate goes on taking money, and while the animal is out a visitor may be hurt. On normal the third one shuts the park. Two of the three were hurt by animals that got out in the spring of 1929. There were five escapes that season."),
          ("The fence or the answer?", "Clearing the path helps a little. Mending in time helps far more, because then there is seldom an animal to answer for. Mending costs $30 to $80, and it costs the same whether the fence is half worn or nearly gone.")],
         [what("clears the path", f"It clears the path at every escape. {still}"), what("mends in time", f"It mends when a fence is down to two rails. {still}")],
         "Mend at two rails. Do not wait for the red flash."),
        ("Sold at the top", "Normal level. Sold in the autumn of 1929, COUNTY PRIDE", "Weeks before the crash",
         f"A full park, no debt, and $55,560 in hand. It sold up as the crowds were about to go.",
         5, "Sold", 19,
         [("Was it right to sell?", f"Not this park. Played on from its last season, every game stays open, and the middle finish is worth {money(later(5, 18))}. The slump takes more than half of the crowd by 1932. Those who still come pay the $3 ticket, and spend at the stalls."),
          ("Where the rest would have come from", "In the summer of 1929 alone this park went from being worth $33,370 to $55,590. The crowds hold until the end of 1929, and in 1930 they are still nearly as big as they were in 1926."),
          ("When to sell", "Sell a park that is not getting better: one with too few animals, or one that is always behind. Park 4 in this book would have done well to sell in 1930. A sold park cannot be WORLD FAMOUS. That is kept for those who stay for the ten years.")],
         [dict(words="It stays open instead, from the autumn of 1929. What it ends with:", open=False, was=g[5]["worth"], now=later(5, 18))],
         "Sell a weak park before the crash. Keep a strong one."),
        ("Fewer animals for the slump", "Normal level. Open to the end, FINE PARK", "Saving the wages and losing the crowd",
         "In the autumn of 1929 it sold the three dearest animals, to be ready for the bad years.",
         6, "Three animals sold", 19,
         [("It looked careful", "Those three cost $3,900 a season in wages. With the crash coming, three cheap animals and no debt seemed a safe way through, and it was safe: the park never came near closing."),
          ("What it cost", "In the summer of 1929 it took $33,150, and in the autumn, with three animals, $4,290. The ticket went back to $1, and with three animals there are three to see at the stalls, not five. The park had $43,340 in the till that winter. By the end it had spent half of it on keeping the gate open."),
          ("The buyer’s price", "An animal sells for half of what it cost. Selling is the dear way to save wages, and buying again costs the whole price.")],
         [what("keeps all five", "It keeps all five animals. The middle finish is worth:", False)],
         "Few people still pay for a full park. Nobody pays much for half of one."),
        ("The wardens’ best customer", "Easy level. Open to the end, FINE PARK", "Eleven animals dead for want of a vet",
         "It called the wardens at every escape and paid $400 each time. It never once called the vet.",
         7, "The best it was worth", 23,
         [("Eleven deaths", f"A sick animal blinks, and it dies after four weeks. The vet costs $150 and cures it at once. This park let eleven die. To fill the pens again it spent {money(SPENT)} from the winter of 1932 on, in years when a new animal cannot earn its price."),
          ("Where the money went", f"At the start of the winter of 1930 the park was worth {money(real(7, 23))}. It ended with $23,910. From the first day, two games in three played this way close, and that is on easy."),
          ("And the wardens?", "They were not the trouble. On easy and on normal, a park that calls the wardens every time ends about as well as one that clears the path and catches the animal itself. The fences here were mended late as well, and mending them in time helps a little. The vet helps far more.")],
         [what("calls the vet", f"From the first day it calls the vet when an animal is sick. {still}"), what("mends in time, easy", f"It mends in time, and still calls no vet. {still}")],
         "An animal that blinks comes before everything else."),
    ]
    return [dict(title=t, place=place, about=line, how=how, link=LINKS[n], real=CHANCES[str(n)]["real"], line=CHANCES[str(n)]["line"], mark=mark, marked=marked, herd=herds(n), parts=parts, whats=whats, last=last,
                 say=f"A chart in three parts for {t}: what the park was worth and where it was heading, how many games in 100 stayed open from each season, and the animals in its pens")
            for (t, place, line, how, n, marked, mark, parts, whats, last) in told]


def introduction():
    runs, more = CHANCES["0"]["line"][0]["games"], CHANGES["calls the vet"]["now"]["games"]
    return f"""<p>The report at the end of <i>Paddock</i> tells you what each animal earned and where the money went. This guide takes eight games further. Where was each one won or lost? And what would have changed it?</p>
<h3>Whose games these are</h3>
<p>Programs played all eight, by the game’s own rules, and no person’s game is here. Each plays in a different style, some of them bad on purpose. You can read their reports on <a href="https://reports.retroverse.studio/paddock/samples.html">the report page</a>.</p>
<h3>How the guide knows</h3>
<p>A program went back to the start of every season and let the same player finish the game from there, {runs} times over, with the luck new each time. That shows where the park was heading. Then one thing was changed, and the game was finished {more} times more. These numbers belong to that player. Yours will be different, and the reasons should still hold.</p>
<h3>How to read the charts</h3>
<p><b>The red line</b> is what the park was worth as each season began: the cash, less the loan, plus the animals and pens at half of what they cost. <b>The dashed blue line</b> is where it was heading, the worth of the middle one of the {runs} finishes from there. The game counts no more than {money(TOP)}, so that is as high as either can go.</p>
<p><b>The black line</b> is how many games in 100 stayed open to the end of 1934 from that season. <b>The columns</b> are the animals in the pens.</p>
<h3>Three rules to know first</h3>
<ol class="try"><li><b>The ticket follows the draw.</b> Add up what your animals draw. Under 64, visitors will pay $1. From 64 they will pay $2, and from 128 they will pay $3. The three cheapest come to 63.</li>
<li><b>A feed costs the same whenever you give it,</b> and so does a mended fence. Too early wastes money. Too late costs an animal or an escape.</li>
<li><b>The crowds come and go by themselves.</b> They grow every year to 1929, fall to well under half of that by 1932, and come back a little in 1933 and 1934.</li></ol>"""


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
    """What the careful player's park was worth as each season began, on the three levels."""
    W, L, R, T, H = 900, 78, 90, 20, 280
    top, low = 100000, 0
    x, y = lambda n: L + (W - L - R) * n / 40, lambda v: T + H * (top - v) / (top - low)      # noqa: E731
    out = [f'<svg viewBox="0 0 {W} {T + H + 30}" class="course" role="img" aria-label="What the careful player’s park is worth as each season begins, on easy, normal and hard">']
    for v in range(low, top + 1, 20000):
        out.append(f'<line x1="{L}" x2="{W - R}" y1="{y(v):.1f}" y2="{y(v):.1f}" class="{"grid" if v else "base"}"/><text x="{L - 8}" y="{y(v) + 5:.1f}" text-anchor="end">{money(v)}</text>')
    out.append(f'<line x1="{x(20):.1f}" x2="{x(20):.1f}" y1="{T}" y2="{T + H}" class="shut"/><text x="{x(20) + 7:.1f}" y="{T + H - 8}" class="strong">The crowds fall from here</text>')
    for level, cls in zip(LEVELS, ("heading", "worthline", "openline")):
        pts = CAREFUL[level]["seasons"] + [CAREFUL[level]["ended"]]
        out.append(f'<path class="line {cls}" d="{"".join(f"{"L" if i else "M"}{x(i):.1f} {y(max(v, 0)):.1f}" for i, v in enumerate(pts))}"/><text x="{x(40) + 8:.1f}" y="{y(pts[-1]) + 5:.1f}" class="strong">{level.title()}</text>')
    for yr in range(10):
        out.append(f'<text x="{x(4 * yr + 2):.1f}" y="{T + H + 22}" text-anchor="middle">{1925 + yr}</text>')
    return "".join(out) + "</svg>"


def study():
    """The pages after the parks: (id, title, a line for the contents, the page)."""
    w, tried = worth, sum(1 for h in HABITS if h != "the careful player" and h not in TOGETHER)
    games = sum(r["games"] for h in HABITS.values() for r in h.values())
    ends = [("Open, WORLD FAMOUS", "Five pens by the summer of 1928"), ("Open, COUNTY PRIDE", "Stopping at three animals"), ("Closed, spring 1928", "A loan with no room left"), ("Closed, winter 1933", "Late feeding, and a death"),
            ("Shut, summer 1929", "Fences left until they went"), ("Sold, COUNTY PRIDE", "Leaving a park that was doing well"), ("Open, FINE PARK", "Selling three animals in 1929"), ("Open, FINE PARK", "Never calling the vet")]
    rows = "".join(f'<tr><th scope="row">{c["title"]}</th><td>{a}</td><td>{b}</td></tr>' for c, (a, b) in zip(chapters(), ends))
    seasons = {v: CAREFUL[v]["seasons"] for v in LEVELS}
    return [
        ("ends", "What settled the eight", "One reason each, and five questions to ask", f"""<table><thead><tr><th scope="col">Park</th><th scope="col">How it ended</th><th scope="col">What settled it</th></tr></thead><tbody>{rows}</tbody></table>
<p>Three parks were lost: one to the bank for borrowing, one to the bank for falling behind, and one to the county. Three more gave away a full park, or never made one. Only the first was filled, looked after and kept.</p>
<h3>Five questions to ask each spring</h3>
<ol class="try"><li><b>Is there a pen with no animal?</b> If the year is 1929 or earlier, find the money.</li>
<li><b>What do the animals draw together?</b> See how far it is from 64, or from 128. The next animal may bring a dearer ticket for all of them.</li>
<li><b>How far is the loan from the bank’s limit?</b> Keep it at half the limit or less.</li>
<li><b>Am I getting round in time?</b> If animals are turning grey before you reach them, do not buy a harder one to keep.</li>
<li><b>Which fence is down to two rails?</b> Storms come in spring and autumn. Look at them all after one.</li></ol>
<p>Your own report has all of this in its charts and in its day book.</p>"""),
        ("slump", "Through the slump", "What a park is worth, season by season", f"""<p>The careful player is the one the next pages measure everything against. It played {CAREFUL["normal"]["games"]} games on normal and {CAREFUL["easy"]["games"]} on each of the others. These lines are what the middle park was worth as each season began, among those that stayed open. The game counts no more than {money(TOP)}.</p>
<div class="wide">{curve()}</div>
<p>A park makes most of its money in 1928 and 1929. In the spring of 1928 the middle one on normal was worth {about(seasons["normal"][12])}, and two years later {about(seasons["normal"][20])}. It goes on gaining until the winter of 1931, when it is worth {about(seasons["normal"][27])}. After that a full park on normal pays its way and little more.</p>
<h3>So sell in 1931?</h3>
<p>On easy and normal, a full park loses little by staying, and only a park that stays can be WORLD FAMOUS. On hard, the middle park is worth the most, {about(max(seasons["hard"]))}, in the {when(max(range(40), key=seasons["hard"].__getitem__)).replace(" ", " of ")}. By the end that has come down to {about(CAREFUL["hard"]["ended"])}, and {100 - stay("the careful player", "hard")} parks in 100 have closed.</p>
<p>If you are on hard and running late, 1931 is the time to look at WORTH in the books and think about it. A sold park needs {money(P.RANK_WORTH[3])} for WORLD FAMOUS and cannot have it, so {money(P.RANK_WORTH[2])}, for COUNTY PRIDE, is the number to watch.</p>"""),
        ("habits", "What a habit is worth: buying", f"{tried} habits, over {games:,} games", f"""<p>The careful player buys the cheapest animal it does not have, and builds the next pen, whenever it can without owing more than $6,000. From 1928, with every pen full, it sells the stegosaur and buys the tyrannosaur. It asks the fair ticket, feeds a little before an animal turns grey and mends at two rails. It buys nothing from 1929 until the end of 1932. Here one habit at a time is changed. The numbers are what the middle game was worth at the end. Green is at least $5,000 better, red at least $5,000 worse or many more games closed. Anything between may be luck.</p>
{table(("Which animals", [("Only the iguanodon", "only the iguanodon"), ("The three cheapest", "the three cheapest"), ("The four cheapest, all plant-eaters", "the four plant-eaters"), ("Never the tyrannosaur", "never the tyrannosaur"), ("Never the allosaur", "never the allosaur"), ("The triceratops makes room, not the stegosaur", "the triceratops makes room"), ("The dearest first, and no tyrannosaur", "the dearest first")]),
       ("When", [("Buys nothing after 1926", "buys nothing after 1926"), ("Buys nothing after 1927", "buys nothing after 1927"), ("Never stops buying", "never stops buying"), ("Buys only in spring", "buys only in spring"), ("Starts to build in 1926", "builds from 1926")]))}
<p>Every animal up to the fifth adds to the park, on every level. On hard, the four plant-eaters alone nearly always stay open.</p>
<p>The triceratops and the stegosaur draw about the same. The triceratops costs more in wages and feed, and is harder on its fence.</p>"""),
        ("habits2", "What a habit is worth: money", "The loan, the slump, the ticket and troubles", f"""{table(("The loan", [("Never borrows more", "never borrows more"), ("Owes $4,500 at most", "owes $4,500 at most"), ("Owes $7,500 at most", "owes $7,500 at most"), ("Owes $9,000 at most", "owes $9,000 at most"), ("Borrows to the limit", "borrows to the limit"), ("Never pays any back", "never repays")]),
       ("The slump", [("Sells down to three in 1929", "sells down to three in 1929"), ("Sells the tyrannosaur in 1929", "sells the tyrannosaur in 1929")]),
       ("The ticket", [("A dollar over the fair price", "a dollar over"), ("A dollar under it", "a dollar under"), ("$4 through 1934", "$4 all 1934")]),
       ("Troubles", [("Stays open when one is out", "stays open"), ("Calls the wardens every time", "calls the wardens"), ("Never calls the vet", "never calls the vet")]))}
<p>On hard the bank lends $10,000, not $12,000, and there $9,000 is as bad as all of it.</p>
<p>Each week with the ticket a dollar too high takes a little off the park’s name. The people who do come pay more, and there are fewer of them every week.</p>"""),
        ("habits3", "What a habit is worth: the work", "The gate, the fence and the path", f"""{table(("Feeding", [("As soon as an animal will eat", "feeds as soon as he can"), ("When it turns grey", "feeds when it turns grey"), ("Well after it turns grey", "feeds when it is very hungry")]),
       ("Fences", [("Mends at three rails", "mends at 150"), ("As soon as a fence is worn at all", "mends at 180"), ("Mends when it flashes", "mends at 80"), ("Never better than wire", "wire only"), ("Never better than timber", "timber at most"), ("Better fences before animals", "better fences first")]),
       ("On the path", [("Never stands about", "never stands about"), ("Stands about a lot", "stands about a lot"), ("Stands about a lot, only the three cheapest", "stands about a lot, three cheapest")]))}
<p>Too much care costs as much as neglect. A brachiosaur’s feed is $200 whether it is a little hungry or very hungry, so feeding it three times as often costs three times as much.</p>
<h3>The good habits together</h3>
{table(("Never stops buying, sells the triceratops for the tyrannosaur", [("and nothing else", "never stops buying, triceratops out"), ("and never stands about", BEST), ("and puts up timber at most", "the same, timber")]))}"""),
        ("try", "Ten things to try", "One at a time", f"""<p>Take one into your next game and leave the rest. The numbers are what the middle game was worth on normal, where the careful player ends with {money(w("the careful player"))}.</p>
<ol class="try">
<li><b>Buy the stegosaur on the first day.</b> Build the second pen for it, and borrow for both.</li>
<li><b>Fill the park, cheapest first.</b> Stopping at three animals ends with {money(w("the three cheapest"))}, and at four with {money(w("the four plant-eaters"))}.</li>
<li><b>Owe about half of what the bank will lend.</b> Never borrowing more ends with {money(w("never borrows more"))}. Borrowing to the limit closes {"every park" if stay("borrows to the limit") == 0 else "nearly every park"}.</li>
<li><b>Buy the tyrannosaur in 1928.</b> With it a full park earns the $3 ticket.</li>
<li><b>Sell the triceratops to make room for it,</b> not the stegosaur. That ends with {money(w("the triceratops makes room"))}. The stegosaur costs less to feed and to look after, and is easier on its fence.</li>
<li><b>Let an animal get hungry before you feed it.</b> Feed it a little before it turns grey, at about 40 on its page. Feeding it as soon as it will eat ends with {money(w("feeds as soon as he can"))}.</li>
<li><b>Mend a fence at two rails.</b> Above that you pay for wood you did not need. Below one rail it may give way.</li>
<li><b>Get the vet the moment an animal blinks.</b> Without the vet {100 - stay("never calls the vet")} parks in 100 close.</li>
<li><b>Ask the fair price, and look at it after every change.</b> It falls when an animal dies. A dollar too much closes every park.</li>
<li><b>Buy again if a pen falls empty,</b> even in the slump. A park that never stops buying ends with {money(w("never stops buying"))}.</li></ol>
<h3>Then look at your own</h3>
<p>Play a game and write down three things: the season your fifth pen was filled, the most you owed, and WORTH at the start of 1930. Then compare them with the keepers in this guide.</p>"""),
    ]


TOGETHER = ("never stops buying, triceratops out", BEST, "the same, timber")
