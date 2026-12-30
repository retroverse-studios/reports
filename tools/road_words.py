"""The words of the book Eight Towns, and the checks that they are true. tools/eighttowns.py puts it together."""
import json
import os

import road_course as S
from road_course import F

read = lambda name: json.load(open(os.path.join(S.BUILD, name)))           # noqa: E731
LINKS, GAMES = zip(*[(s[0], s[1]) for s in read("roads.json")["samples"]])
CHANCES, CHANGES, HABITS = read("road-chances.json"), read("road-changes.json"), read("road-habits.json")
GOOD = HABITS["the base"]
QUARTERS = ("spring", "summer", "autumn", "winter")
LEVELS = ("easy", "normal", "hard")
SURE = 3000                             # a gap in dollars smaller than this may be luck
MOST = F.MONEY_MAX


def money(v):
    return f"{'-' if v < 0 else ''}${abs(v):,}"


def about(v, to=1000):
    return money(round(v / to) * to)


def when(n):
    return f"{QUARTERS[n % 4]} {F.FIRST_YEAR + n // 4}"


def in_(n):
    return when(n).replace(" ", " of ")


def worth(habit, level="normal"):
    return HABITS[habit][level]["worth"]


def runs(habit, level="normal"):
    return HABITS[habit][level]["open"]


def gap(habit, level="normal"):
    return worth(habit, level) - worth("the base", level)


def less(habit, level="normal"):
    """What a habit costs, to the $100."""
    return about(-gap(habit, level), 100)


def stood(habit):
    """How much of the ten years this keeper stood still with work to do, measured on the clock, in words."""
    v = sum(HABITS[habit][level]["stood"] for level in LEVELS) / 3
    return min(((10, "a tenth"), (12.5, "an eighth"), (16.7, "a sixth"), (20, "a fifth"), (25, "a quarter"), (33, "a third"), (40, "two fifths"), (50, "half")), key=lambda f: abs(f[0] - v))[1]


def change(name):
    return CHANGES[name]["was"], CHANGES[name]["now"]


def real(n, season):
    """What the town was worth as this season began."""
    return CHANCES[str(n)]["real"][season]


def later(n, season, what="worth"):
    return CHANCES[str(n)]["line"][season][what]


def year(n, y, what="takings"):
    """What one of the eight took in a year, or its bills."""
    return sum(GAMES[n][what][4 * (y - 1950):4 * (y - 1949)])


def standing(n, season):
    return sum(b["built"] <= season for b in GAMES[n]["buildings"])


def what(name, words, by_open=True):
    was, now = change(name)
    return dict(words=words, open=by_open, was=was["open" if by_open else "worth"], now=now["open" if by_open else "worth"])


def facts():
    """Every number the words give, held to the games and the study. A failed line here means the words want changing."""
    g, w, K = GAMES, worth, F.KINDS_TABLE
    ends = lambda n: g[n]["ends"]                                           # noqa: E731     cash, debt and name as each season ended
    # the rules the words give
    assert (F.EXIT_COST, F.EXIT_YEAR, F.SIGN_COST, F.SIGN_UPKEEP, F.START_DEBT, F.LONG_STREET, F.LONG_DRAW, 1 << F.SIGN_SHIFT, F.CHAIN) == (4000, 5, 1000, 200, 3000, 8, 2, 16, 128) and F.HAND_TICKS / 15 < 1
    assert [v["credit"] for v in F.LEVELS] == [12000, 12000, 10000] and F.LEVELS[2]["year"][6:8] == [18, 4] and F.LEVELS[2]["exit"][7] == 8 and F.LEVELS[1]["exit"][7] * 2 == F.LEVELS[1]["year"][6]
    assert [K[k][4] for k in (S.GARAGE, S.MOTEL)] == [6, 8] and sorted(k[4] for k in K)[:2] == [6, 8] and F.RANK_WORTH[1:] == [15000, 40000, 75000] and F.MONEY_MAX == 99990
    plan = S.BASE["plan"]
    assert sum(k[6] for k in map(K.__getitem__, plan)) == 2500 and sum(K[k][6] + K[k][7] for k in plan) + 950 == 5000 and sum(K[k][2] for k in plan[5:]) == 22500 and sum(K[k][6] for k in plan[:5]) == 900
    # 1. a full street
    assert g[0]["worth"] == 98580 and g[0]["rank"] == 4 and [standing(0, n) for n in (0, 11, 12, 15, 16)] == [2, 6, 8, 11, 12] and all(e[0] < 800 for e in ends(0)[4:17]) and len(g[0]["shorts"]) == 6 and max(e[1] for e in ends(0)) == 8830 and ends(0)[17][1] == 0 < ends(0)[16][1]
    assert [year(0, y) for y in (1952, 1953, 1954, 1956, 1957)] == [28100, 48390, 75740, 75700, 44020] and min(year(0, y) for y in (1957, 1958, 1959)) > 40000 and g[0]["exit"] == 20 and all(v["open"] == 100 for v in CHANCES["0"]["line"]) and 1.2 < F.LEVELS[1]["year"][4] / F.LEVELS[1]["year"][2] < 1.3
    # 2. five buildings
    line = CHANCES["1"]["line"]
    assert standing(1, 40) == standing(1, 6) == 5 and g[1]["lost"] == 21 and g[1]["shorts"] == [0] and ends(1)[10][1] == 0 < ends(1)[9][1] and ends(1)[15][0] == 10800 and ends(1)[27][0] == 37340 and g[1]["busy"] == 1371 and g[1]["noneHere"] == 825 and g[1]["rank"] == 3 and max(v["worth"] for v in line) - min(v["worth"] for v in line) < SURE
    # 3. no sign
    assert standing(2, 19) == 12 > standing(2, 18) and [year(2, y) for y in (1956, 1957, 1959)] == [71230, 21670, 9760] and ends(2)[27][0] == 41690 and g[2]["cash"] == 11020 and set(g[2]["bills"][20:]) == {5000} and g[2]["rank"] == 2 and g[2]["exit"] is None
    # 4. the limit
    assert g[3]["seasons"] == 9 and ends(3)[0][1] == 9380 and standing(3, 0) == 4 and year(3, 1950) == 10870 > max(year(2, 1950), year(7, 1950)) and max(e[0] for e in ends(3)) == 750 and all(e[1] >= 8980 for e in ends(3)) and g[3]["takings"][3] == 1410 and g[3]["takings"][8] == 5640 == sorted(g[3]["takings"])[-2] and g[3]["bills"][8] == 2760 and ends(3)[7][1] == 8980 and g[3]["debt"] == 11590 and all(1930 <= b <= 1940 for b in g[3]["bills"][:4])
    assert all(b[2] > a[2] for a, b in zip(ends(3), ends(3)[1:])) and max(v["open"] for v in CHANCES["3"]["line"]) == 0
    # 5. no hands
    names = [e[2] for e in ends(4)]
    assert g[4]["seasons"] == 30 and [round(g[n]["served"], -1) for n in (1, 4)] == [4290, 1170] and sum(g[4]["soldOut"]) == 107 and sum(b["gave_up"] for b in g[4]["buildings"]) == 69 and names[7] == max(names) == 79 and names[21] == min(names) == 27 and year(4, 1955) < year(4, 1951) and ends(4)[27][1] == 10820 and standing(4, 7) == 5 > standing(4, 6)
    assert 1.5 < F.LEVELS[0]["year"][5] / F.LEVELS[0]["year"][1] < 1.7 and 1400 < sum(g[4]["takings"][3:28:4]) / 7 < 1650 and 1750 <= min(g[4]["bills"][23:]) <= max(g[4]["bills"][23:]) <= 1870 and max(v["open"] for v in CHANCES["4"]["line"]) == 0
    # 6. empty shelves
    assert sum(g[5]["soldOut"]) == 226 and g[5]["lost"] == 226 and len(g[5]["shorts"]) == 13 and standing(5, 21) == 12 > standing(5, 20) and ends(5)[24][1] == 0 < ends(5)[23][1] and g[5]["rank"] == 3 and g[5]["worth"] == 68290
    # 7. the hands let go
    assert year(6, 1956) == 75670 and year(6, 1957) == 9960 and [ends(6)[n][2] for n in (27, 31, 34)] == [90, 26, 10] and g[6]["bills"][28:30] == [5000, 2500] and standing(6, 17) == 12 > standing(6, 16) and g[6]["exit"] == 20 and g[6]["rank"] == 3
    # 8. sold
    assert g[7]["worth"] == 63280 and g[7]["cash"] == 46530 and g[7]["takings"][21] == 25030 == max(g[7]["takings"]) and standing(7, 18) == 12 > standing(7, 17) and g[7]["seasons"] == 28 and g[7]["rank"] == 3 and ends(7)[20][1] == 0
    # the changes
    was, now = (lambda c, k="worth": change(c)[0][k]), (lambda c, k="worth": change(c)[1][k])                  # noqa: E731
    assert set(CHANGES) == set(S.CHANGES) and all(v[k]["games"] == 200 for v in CHANGES.values() for k in ("was", "now"))
    assert all(now(c) < was(c) - 10000 for c in ("stops at eight", "never buys the sign", "like beside like", "takes no new loan"))
    assert now("fills the street, from the start") >= now("fills the street, from 1953") > now("fills the street, from 1955") > 90000 and now("fills the street, from 1957") - was("fills the street, from 1957") > SURE
    assert now("buys the sign, by 1957") > 2 * was("buys the sign, by 1957") and now("buys the sign, in 1958") < now("buys the sign, by 1957") - SURE and SURE < now("no sign, fewer hands") - was("no sign, fewer hands") < now("buys the sign, in 1958") - was("no sign, fewer hands")
    assert max(now(c, "open") for c in ("owes $7,000 at most", "keeps $1,500 back")) <= 5 and min(now(c, "open") for c in ("does both", "does both, from 1951")) >= 95
    assert now("hires from the third") == now("hires, from 1952") == MOST and now("hires, from 1955", "open") < 50 and 15000 < now("no hands, three buildings") < 20000
    assert now("restocks at three") > now("restocks at three, from 1954") > now("restocks at three, from 1957") > was("restocks at three, from 1957") and now("stands about less") < now("restocks at three")
    assert now("keeps them all") > now("keeps them at gas, diners and motels") + 15000 and abs(now("takes them back in 1958") - was("takes them back in 1958")) < SURE and 256 / 100 * 5 < F.WEEKS < 256 / 100 * 5.5
    assert 0 < now("stays, with the sign") - g[7]["worth"] < 5000 and now("stays, no sign, fewer hands") < g[7]["worth"] - 10000
    # the habits
    assert set(HABITS) == set(S.HABITS) and all(r["games"] == 100 for h in HABITS.values() for r in h.values()) and all(runs("the base", v) == 100 for v in LEVELS)
    assert w("eight") <= w("five") < w("ten") and all(abs(gap(h)) < SURE for h in ("no garage", "no curios", "builds only in spring", "exit sign in 1957", "borrows to $8,000", "restocks at 3", "hands from four")) and w("pulls the town down in the last weeks") > w("the base")
    assert all(gap(h) < -SURE for h in ("no diner", "no gas but the first", "no motel", "like beside like", "borrows to $3,000", "builds only in summer", "no exit sign", "three billboards", "restocks when empty", "none anywhere", "none at curios", "none at the drive-in", "pulls down to eight after the bypass", "no hand at the garage", "no hand at the curios"))
    assert gap("borrows to $9,000") > SURE and all(95 <= runs("borrows to $9,000", v) < 100 for v in ("easy", "normal")) and runs("borrows to $8,000", "hard") < 90 and gap("keeps $500 back") > SURE and runs("keeps $500 back") == 100 and runs("keeps $500 back", "hard") < 50
    assert w("no exit sign, none at curios, garage or drive-in") > w("no exit sign") + SURE and w("no exit sign, none at curios, garage or drive-in", "hard") > w("no exit sign", "hard") + SURE and w("no exit sign, none at curios, garage or drive-in", "easy") <= w("no exit sign", "easy")
    assert runs("hands from six") < 10 and GAMES[7]["worth"] < now("stays, with the sign") and [w("the base", v) - w("sold at the end of 1956", v) for v in LEVELS] == sorted((w("the base", v) - w("sold at the end of 1956", v) for v in LEVELS), reverse=True)
    c = GOOD["normal"]["seasons"]
    assert GOOD["easy"]["ended"] == MOST and c[12] < 2000 and c[28] - c[16] > 60000 and all(v < 0 for v in c[:10]) and min(c[10:]) > 0
    page = "".join(p for *_, p in study())
    assert page.count("<tr><th") >= len(HABITS)


def chapters():
    still, middle = "Games still open at the end:", "The middle finish is worth:"
    told = [
        ("Twelve lots, and all six kinds", "Normal level. Still open, BOOM TOWN", "A full street three years before the bypass",
         "A diner in the first spring, four more buildings by the end of 1952, and the last six in the five seasons after that.",
         0, "Twelve lots", 16,
         [("Nothing in the till", "From the spring of 1951 to the spring of 1954 the till never held $800 when a season closed. Six times it could not pay the bills in full, and the rest went on the loan. At its highest the loan was $8,830. The money was all in the street. Every finish played from every season is still open in 1959."),
          ("What the last four did", "Each building after the eighth brings an eighth more cars to every door in town. This town took $28,100 in 1952, $48,390 in 1953, and $75,740 in 1954, when the street was full. The road got busier too, but only by about a quarter."),
          ("The exit sign", f"It paid $4,000 for the sign in the spring of 1955, two years before the sign did anything. When the bypass opened its takings fell from $75,700 a year to $44,020, and stayed over $40,000 to the end. The town was worth {money(real(0, 28))} that spring, and $98,580 when 1959 was out.")],
         [what("stops at eight", f"The same town, and it stops at eight buildings. {middle}", False), what("never buys the sign", f"It fills the street, and never buys the exit sign. {middle}", False), what("takes no new loan", f"It borrows nothing beyond the $3,000 every town starts with. {middle}", False), what("like beside like", f"The same twelve buildings, with like beside like. {middle}", False)],
         "A full street by the end of 1954, and the sign by 1957."),
        ("Five buildings, and no more", "Easy level. Still open, COUNTY SEAT", "No debt, no trouble, and seven empty lots",
         "It had five buildings by the autumn of 1951, with a hand at each, and paid off its loan a year later. Then it saved.",
         1, "The loan is paid", 11,
         [("Nothing went wrong", "It lost 21 cars in ten years. After the first spring the till paid every bill. Whichever season the finishes start from, the middle one is worth much the same, which is what the flat dashed line shows."),
          ("Money doing nothing", "At the end of 1953 there was $10,800 in the till, and at the end of 1956 there was $37,340. The seven buildings it never put up cost $22,500 together. With money like that saved, even the spring of 1955 is not too late to start building."),
          ("The cars it could not take", "About 1,370 cars drove past because the building they wanted had a car at it already. More than 800 others wanted something the town had not got. It never had a garage or a drive-in. A driver who goes on like that thinks no worse of the town, but the money is spent somewhere else.")],
         [what("fills the street, from the start", f"It goes on building, as money allows, until all twelve lots are full. {middle}", False), what("fills the street, from 1953", f"The same, but only from the spring of 1953. {middle}", False), what("fills the street, from 1955", f"The same, from the spring of 1955. {middle}", False), what("fills the street, from 1957", f"The same, from the spring of 1957, with the bypass open. {middle}", False)],
         "Money in the till earns nothing. Put up another building."),
        ("The exit sign was never bought", "Hard level. Still open, PROPER TOWN", "$41,690 in the till the day before the bypass",
         "A full street by the end of 1954, and more money every summer. Then the bypass opened, and it had no sign on it.",
         2, "Twelve lots", 19,
         [("The day the road went quiet", "This town was as well built as the first one. It took $71,230 in 1956. In 1957 it took $21,670, and in 1959 only $9,760."),
          ("The bills did not go quiet", "Twelve hands, the upkeep of twelve buildings and the rates came to $5,000 a season, busy or not. In three years the till went from $41,690 down to $11,020."),
          ("What the sign does", "On hard, the bypass leaves two cars in nine of the road there was in 1956. With the sign it leaves four in nine. That is twice as many cars at every door for three years, for $4,000, and half of that counts in the town’s worth at the end."),
          ("When to buy it", "It is for sale from 1955, but it does nothing until the bypass opens in the spring of 1957. If the money can fill a lot first, fill the lot. But have the sign by then.")],
         [what("buys the sign, by 1957", f"It buys the sign in the last winter before the bypass. {middle}", False), what("buys the sign, in 1958", f"It buys the sign in the spring of 1958, a year late. {middle}", False), what("no sign, fewer hands", f"Still no sign, but it lets the hands go at the garage, the curios shops and the drive-in. {middle}", False)],
         "Four thousand dollars, any time before the spring of 1957."),
        ("Borrowed to the limit in the first year", "Hard level. Closed in the spring of 1952", "Four buildings in the first spring, and $620 of credit left",
         "It put up a diner, a motel and a second gas station in its first spring, hired four hands, and owed $9,380 when the season closed.",
         3, "Six buildings", 8,
         [("A good town, with no room", "The bank’s limit on hard is $10,000. This town took more in its first year than any other on that level in this guide, $10,870, and its name went up every season. But the till was as good as empty at the end of every season, with about $1,000 or less left to borrow."),
          ("What the bills were", "Four hands, four buildings, the rates and the interest came to about $1,940 a season. A summer pays that easily. A winter does not: in the first one the town took $1,410. What the till cannot pay goes on the loan."),
          ("The last straw", "In the spring of 1952 it owed $8,980 and borrowed again, for a second motel. It took $5,640, its best season but one, and still could not pay $2,760 of bills. It owed $11,590, and the bank closed it."),
          ("Two rules, and it needs both", "A lower limit alone does not save it, because the till is still empty when the bills come. Money kept back alone does not save it either, because there is no credit left when a bad season takes it. A year late is soon enough to start. The first town in this guide kept both rules.")],
         [what("keeps $1,500 back", f"It keeps $1,500 in the till when it buys. {still}"), what("owes $7,000 at most", f"It spends all it has, but never borrows past $7,000. {still}"), what("does both", f"It does both. {still}"), what("does both, from 1951", f"It does both, but only from the spring of 1951. {still}")],
         "Owe $7,000 at most, and keep $1,500 back. Do both."),
        ("Nobody was ever hired", "Easy level. Closed in the summer of 1957", "One pair of legs, and five buildings",
         "It had the same five buildings as the second town, by the winter of 1951. Its keeper served every car himself.",
         4, "Five buildings", 7,
         [("What it saved", "Five hands cost $900 a season. It never paid a cent of that."),
          ("What it cost", "The second town served 4,290 cars. This one served 1,170, and it was open for thirty seasons. While the keeper was at one door there was nobody at the others, and he restocked them all as well. In 107 cases a car found the thing sold out, and 69 cars waited and gave up."),
          ("The name went first", "The town’s name is the chance in a hundred that a passing car turns off. It went up to 79 by the end of 1951, and fell to 27 by the summer of 1955. In those years the road got more than half as busy again, and this town took less."),
          ("It was not the bypass", "It owed $10,820 at the end of 1956, before the bypass opened, with bills of about $1,800 a season and winters that brought in about $1,500. One keeper can look after three buildings, or four, and those do not earn much.")],
         [what("hires from the third", f"It hires a hand for every building, once it has three. {middle}", False), what("hires, from 1952", f"The same, from the spring of 1952. {middle}", False), what("hires, from 1955", f"The same, from the spring of 1955. {middle}", False), what("no hands, three buildings", f"It never hires, and stops at three buildings. {middle}", False)],
         "Serve three doors yourself. After that, hire for every door."),
        ("Restocked when it was empty", "Easy level. Still open, COUNTY SEAT", "Two hundred and twenty-six cars found nothing left",
         "It filled every lot and put a hand at each. But it restocked a building only when the last thing in it was sold.",
         5, "Twelve lots", 21,
         [("The hands do not restock", "A hand serves every car that comes, and never fills a shelf. That is the keeper’s own walk, for all twelve buildings. This one waited for a shelf to empty before he set out, and a car could be there before him."),
          ("A year behind", "A sold-out car takes the town’s name down a little, but the sales it takes are worth more. The first town in this guide had its twelfth building in the spring of 1954. This one had its own in the summer of 1955, and on the easiest level."),
          ("What it does to the loan", "Thirteen times the till could not pay the season’s bills. The loan was paid off in the spring of 1956, nearly two years after the first town’s."),
          ("How early is early enough?", "Filling a shelf costs the same for each thing on it, whether you do it early or late. So the only price of going early is the walk. Three or four left is soon enough. A garage holds six and a motel eight, so look at those first.")],
         [what("restocks at three", f"It restocks a building when three are left. {middle}", False), what("restocks at three, from 1954", f"The same, from the spring of 1954. {middle}", False), what("restocks at three, from 1957", f"The same, from the spring of 1957. {middle}", False), what("stands about less", f"It still waits for empty shelves, but spends half as long standing about. {middle}", False)],
         "Fill the shelf while there are three left on it."),
        ("Let the hands go in 1957", "Normal level. Still open, COUNTY SEAT", "It had the sign, and nobody at the doors",
         "It did everything the first town did until the bypass opened. Then it let all twelve hands go, to save their wages.",
         6, "Twelve lots", 17,
         [("Two thousand five hundred a season", "That is what twelve hands cost, half of all the bills. The road had just fallen to half of what it was, even with the sign. It looks like an easy saving."),
          ("What it did", "In 1956 the town took $75,670. In 1957 it took $9,960. The first town, with the same sign and its hands kept on, took $44,020 that year. One keeper cannot serve twelve doors, on a quiet road or a busy one."),
          ("The name again", "Cars pulled in and nobody came. The name fell from 90 at the end of 1956 to 26 at the end of 1957, and to 10 in 1958. By then only one passing car in ten turned off at all, so there was less to serve than ever."),
          ("Are some hands worth letting go?", "With a full street and the sign, no. If only the garage, the curios shops and the drive-in do without, the town still loses by it, because the keeper is always at one of them. Without the sign it is another matter: see the third town.\nTaking them all back a year later does not help. The town’s name comes back by about 5 a season at best.")],
         [what("keeps them all", f"It keeps every hand. {middle}", False), what("keeps them at gas, diners and motels", f"It lets them go only at the garage, the curios shops and the drive-in. {middle}", False), what("takes them back in 1958", f"It lets them all go, and takes them all back in the spring of 1958. {middle}", False)],
         "With the sign up, the hands still earn their wages."),
        ("Sold before the bypass", "Hard level. Sold in the winter of 1956, COUNTY SEAT", "$63,280, and no last three years",
         "It filled the street by the autumn of 1954, paid off the loan, and sold up in the last winter before the bypass.",
         7, "Twelve lots", 18,
         [("A fair price", "It was worth $63,280 on the day, with $46,530 of that in the till. In its best season, the summer of 1955, it took $25,030."),
          ("If it had stayed", f"With no exit sign it was right to go. Played on without the sign, the middle finish is worth {money(change('stays, with the sign')[0]['worth'])}. The bills go on, and most of the cars do not."),
          ("With the sign", "The sign costs $4,000, and it had that ten times over. Played on with the sign it ends worth a little more than it was sold for, and that is on the hardest level. On normal and easy the gap is much wider."),
          ("Is it ever right to sell?", "If the bypass is about to open and you cannot pay for the sign, yes. But a town that is sold can rank no higher than COUNTY SEAT. BOOM TOWN is for ten years kept.")],
         [dict(words="It stays, and buys the sign that winter. What it ends with:", open=False, was=GAMES[7]["worth"], now=change("stays, with the sign")[1]["worth"]), dict(words="It stays without the sign, and lets the hands go at the garage, the curios shops and the drive-in. What it ends with:", open=False, was=GAMES[7]["worth"], now=change("stays, no sign, fewer hands")[1]["worth"])],
         "Buy the sign and stay. Sell only if you cannot."),
    ]
    return [dict(title=t, place=place, about=line, how=how, link=LINKS[n], real=CHANCES[str(n)]["real"], line=CHANCES[str(n)]["line"], takings=GAMES[n]["takings"], bills=GAMES[n]["bills"], mark=mark, marked=marked, parts=parts, whats=whats, last=last,
                 say=f"A chart in three parts for {t}: what the town was worth and where it was heading, how many games in 100 were still open from each season, and what it took each season against its bills")
            for (t, place, line, how, n, marked, mark, parts, whats, last) in told]


def introduction():
    times, more = CHANCES["0"]["line"][0]["games"], CHANGES["stops at eight"]["now"]["games"]
    return f"""<p>The report at the end of <i>Roadside</i> tells you what each building earned and what became of every car. This guide takes eight games further. Where was each one won or lost? And what would have changed it?</p>
<h3>Whose games these are</h3>
<p>Programs played all eight, by the game’s own rules, and no person’s game is here. They all build in the same order, and each has a habit of its own, some of them bad on purpose. You can read their reports on <a href="https://reports.retroverse.studio/roadside/samples.html">the report page</a>.</p>
<h3>How the guide knows</h3>
<p>A program went back to the start of every season and let the same player finish the game from there, {times} times over, with the luck new each time. That shows where the town was heading. Then one thing was changed, and the game was finished {more} times more. These numbers belong to that player. The good one stands still with work to do for only about {stood("the base")} of the time, so yours may be lower. The reasons should still hold.</p>
<h3>How to read the charts</h3>
<p><b>The red line</b> is what the town was worth as each season began: the cash, less the loan, plus half what the buildings and signs cost. <b>The dashed blue line</b> is where it was heading, the worth of the middle one of the {times} finishes from there.</p>
<p><b>The black line with dots</b> is how many games in 100 were still open at the end of 1959, from that season. <b>The green columns</b> are what each season took, and the black steps across them are its bills. Restocking is paid for as you go and is not in the bills. The pale band is the three years after the bypass opens.</p>
<h3>Three rules to know first</h3>
<ol class="try"><li><b>A building takes one car at a time.</b> If it is busy, the next car that wants the same thing drives on. A hand clears the door in under a second.</li>
<li><b>Half the cars that are served want something more.</b> They get it only from the building next door or straight across the road, and only if it sells something else.</li>
<li><b>What the till cannot pay goes on the loan.</b> Only a loan over the bank’s limit closes a town. An empty till does not.</li></ol>"""


def cell(habit, level):
    r, plain = HABITS[habit][level], GOOD[level]
    gain = r["worth"] - plain["worth"]
    cls = ' class="good"' if gain >= SURE and r["open"] > plain["open"] - 10 else ' class="bad"' if gain <= -SURE or r["open"] <= plain["open"] - 10 else ""
    if habit.startswith("sold"):                            # it was sold, so it is not open at the end and did not close
        return f"<td{cls}>{money(r['worth'])}</td>"
    return f"<td{cls}>{'all close' if r['open'] == 0 else money(r['worth'])}</td>" if not 0 < r["open"] < 90 else f"<td{cls}><small>{100 - r['open']} close</small>{money(r['worth'])}</td>"


def table(*groups):
    rows = f'<tr class="plain"><th scope="row">The good player, as it is</th>{"".join(cell("the base", v) for v in LEVELS)}</tr>'
    for name, habits in groups:
        rows += f'<tr class="group"><th colspan="4" scope="colgroup">{name}</th></tr>' + "".join(f'<tr><th scope="row">{words}</th>{"".join(cell(h, v) for v in LEVELS)}</tr>' for words, h in habits)
    return f'<table class="habits"><thead><tr><th scope="col">What is changed</th><th scope="col">Easy</th><th scope="col">Normal</th><th scope="col">Hard</th></tr></thead><tbody>{rows}</tbody></table>'


def curve():
    """What the good player's town was worth as each season began, on the three levels."""
    W, L, R, T, H = 900, 78, 90, 20, 280
    top, low = 100000, -10000
    x, y = lambda n: L + (W - L - R) * n / 40, lambda v: T + H * (top - v) / (top - low)      # noqa: E731
    out = [f'<svg viewBox="0 0 {W} {T + H + 30}" class="course" role="img" aria-label="What the good player’s town is worth as each season begins, on easy, normal and hard"><rect x="{x(28):.1f}" y="{T}" width="{x(40) - x(28):.1f}" height="{H}" class="after"/>']
    for v in range(0, top + 1, 20000):
        out.append(f'<line x1="{L}" x2="{W - R}" y1="{y(v):.1f}" y2="{y(v):.1f}" class="{"grid" if v else "base"}"/><text x="{L - 8}" y="{y(v) + 5:.1f}" text-anchor="end">{money(v)}</text>')
    out.append(f'<text x="{x(28) + 8:.1f}" y="{T + H - 10}" class="strong">The bypass is open</text>')
    for level, cls in zip(LEVELS, ("heading", "worthline", "openline")):
        pts = GOOD[level]["seasons"] + [GOOD[level]["ended"]]
        out.append(f'<path class="line {cls}" d="{"".join(f"{"L" if i else "M"}{x(i):.1f} {y(v):.1f}" for i, v in enumerate(pts))}"/><text x="{x(40) + 8:.1f}" y="{y(pts[-1]) + 5:.1f}" class="strong">{level.title()}</text>')
    for yr in range(10):
        out.append(f'<text x="{x(4 * yr + 2):.1f}" y="{T + H + 22}" text-anchor="middle">{F.FIRST_YEAR + yr}</text>')
    return "".join(out) + "</svg>"


def study():
    """The pages after the towns: (id, title, a line for the contents, the page)."""
    w, tried = worth, len(HABITS) - 1
    games = sum(r["games"] for h in HABITS.values() for r in h.values())
    ends = [("Open, BOOM TOWN", "Twelve buildings by 1954, a hand at each, and the exit sign"), ("Open, COUNTY SEAT", "Seven empty lots, and the money in the till"), ("Open, PROPER TOWN", "No sign on the bypass"), ("Closed, spring 1952", "A good town with no room left on its loan"),
            ("Closed, summer 1957", "One keeper for five buildings"), ("Open, COUNTY SEAT", "Shelves left to run empty"), ("Open, COUNTY SEAT", "Twelve doors, and nobody at them"), ("Sold, COUNTY SEAT", "Leaving when $4,000 would have kept the road")]
    rows = "".join(f'<tr><th scope="row">{c["title"]}</th><td>{a}</td><td>{b}</td></tr>' for c, (a, b) in zip(chapters(), ends))
    s, t = {v: GOOD[v]["seasons"] for v in LEVELS}, {v: GOOD[v]["took"] for v in LEVELS}
    return [
        ("ends", "What settled the eight", "One reason each, and five questions to ask", f"""<table><thead><tr><th scope="col">Town</th><th scope="col">How it ended</th><th scope="col">What settled it</th></tr></thead><tbody>{rows}</tbody></table>
<p>Two towns closed. One borrowed too much too soon, and the other let its cars wait. Four stayed open and ended with far less than they could have had: one stopped building, one never bought the sign, one let its shelves run empty, and one sent its hands away. One was sold. The first town did none of these things, and it was poor until 1954.</p>
<h3>Five questions to ask each season</h3>
<ol class="try"><li><b>Is any door without a hand?</b> With four buildings or more, that comes before the next building.</li>
<li><b>Which shelf is down to three or four?</b> Walk there now, while no car is waiting for you.</li>
<li><b>Will there be $1,500 left in the till?</b> If not, the next building can wait a season.</li>
<li><b>Is there an empty lot?</b> If the till and the loan can carry it, build. Do not wait for spring.</li>
<li><b>Is it 1956, with no exit sign?</b> Then nothing else you could buy matters as much.</li></ol>
<p>Your own report has all of this in its charts and in its logbook.</p>"""),
        ("seasons", "A town, season by season", "What it is worth as the years go by", f"""<p>The good player is the one the next pages measure everything against. It played {GOOD["normal"]["games"]} games on each level, and none closed. These lines are what the middle one was worth as each season began.</p>
<div class="wide">{curve()}</div>
<h3>Poor until 1954</h3>
<p>On normal a well-run town is worth less than nothing until the {in_(next(i for i, v in enumerate(s["normal"]) if v > 0))}, and only {about(s["normal"][12])} when 1953 begins. Every dollar has gone into the street, and a building counts for half as soon as you have paid for it. The last lot is filled in the {in_(GOOD["normal"]["filled"])}.</p>
<h3>Three rich years</h3>
<p>Then it turns. In 1954, 1955 and 1956 the town goes from {about(s["normal"][16])} to {about(s["normal"][28])}. In its best summer it takes about {about(max(t["normal"]))}, against bills of $5,000.</p>
<h3>Three quiet years</h3>
<p>The bypass takes half the road, even with the sign. On normal the town goes on earning, and adds about {about(GOOD["normal"]["ended"] - s["normal"][28])} in three years. On hard it adds about {about(GOOD["hard"]["ended"] - s["hard"][28])}. On easy it is held back by something else: the till and the books show no more than {money(MOST)}, and a good town on easy gets there.</p>
<h3>What that means for you</h3>
<p>Do not judge a town by its worth in 1952. Look at how many lots are full. What pays in the end is twelve buildings with three busy years still to come.</p>"""),
        ("habits", "What a habit is worth: the street", f"{tried} habits, over {games:,} games", f"""<p>The good player starts from the gas station and adds a diner, a motel and a curios shop, then a second gas station and a second motel, a garage, two more diners, a third gas station, a drive-in and another curios shop. It puts unlike things side by side, and hires a hand for every building once it has three. It owes no more than $7,000, keeps $1,500 back when it buys, and restocks when six are left. Here one habit at a time is changed. The numbers are what the middle game was worth at the end. Green is at least $3,000 better, red at least $3,000 worse or many more towns closed. Anything between may be luck. A small number is how many towns in 100 closed.</p>
{table(("How many buildings", [("One", "one building"), ("Three", "three"), ("Five", "five"), ("Eight", "eight"), ("Ten", "ten"), ("Eleven", "eleven")]),
       ("Which kinds", [("Only the first gas station", "no gas but the first"), ("No diner", "no diner"), ("No motel", "no motel"), ("No garage", "no garage"), ("No curios shop", "no curios"), ("No drive-in", "no drive-in")]),
       ("Where", [("Like beside like", "like beside like"), ("One side of the road filled first", "one side filled first"), ("From the ends of town inward", "from the ends of town inward")]),
       ("When", [("Only in spring", "builds only in spring"), ("Only in summer", "builds only in summer"), ("Only in winter", "builds only in winter"), ("Nothing after 1953", "stops building at the end of 1953")]))}
<p>On easy no gain can show: {money(MOST)} is the most a town can be worth.</p>"""),
        ("habits2", "What a habit is worth: money and signs", "What to owe, what to keep back, and what to buy", f"""{table(("The loan", [("Takes no new loan", "borrows to $3,000"), ("Owes $5,000 at most", "borrows to $5,000"), ("Owes $8,000 at most", "borrows to $8,000"), ("Owes $9,000 at most", "borrows to $9,000"), ("Owes $10,000 at most", "borrows to $10,000"), ("Never pays any back", "never repays")]),
       ("Kept in the till when it buys", [("Nothing", "keeps nothing back"), ("$500", "keeps $500 back"), ("$2,500", "keeps $2,500 back")]),
       ("Signs", [("Never buys the exit sign", "no exit sign"), ("The same, and fewer hands after the bypass", "no exit sign, none at curios, garage or drive-in"), ("Buys the exit sign in spring 1957", "exit sign in 1957"), ("Buys the exit sign in spring 1958", "exit sign in 1958"), ("One billboard", "one billboard"), ("Three billboards", "three billboards")]),
       ("The last years", [("Sells the town at the end of 1956", "sold at the end of 1956"), ("Pulls down to eight buildings in 1957", "pulls down to eight after the bypass"), ("Pulls the town down in the last weeks of 1959", "pulls the town down in the last weeks")]))}
<p>Fewer hands means none at the garage, the curios shops and the drive-in. That helps only a town without the sign, and on easy not even that one.</p>
<p>A billboard costs $1,000 and $200 a season, and brings a sixteenth more cars. One building past the eighth brings twice that, and earns money of its own.</p>
<p>The last row is a small trick. A building pulled down pays you the half it would have counted for anyway, and its upkeep is not in the last season’s bill.</p>"""),
        ("habits3", "What a habit is worth: the work", "Hands, shelves and standing about", f"""{table(("When to hire, for every building", [("From the fourth building", "hands from four"), ("From the fifth", "hands from five"), ("From the sixth", "hands from six"), ("Never", "no hands")]),
       ("A hand everywhere but here", [("The gas stations", "no hand at the gas"), ("The diners", "no hand at the diner"), ("The motels", "no hand at the motel"), ("The garage", "no hand at the garage"), ("The curios shops", "no hand at the curios"), ("The drive-in", "no hand at the drive-in")]),
       ("Restocks when this many are left", [("None", "restocks when empty"), ("One", "restocks at 1"), ("Two", "restocks at 2"), ("Three", "restocks at 3"), ("Eight", "restocks at 8")]),
       ("After the bypass, no hand", [("At the garage", "none at the garage"), ("At the curios shops", "none at curios"), ("At the drive-in", "none at the drive-in"), ("Anywhere", "none anywhere")]),
       ("On the street", [("Never stands still", "never stands about"), (f"Stands still for {stood('stands about a third of the time')} of the time", "stands about a third of the time"), (f"Stands still for {stood('stands about more than half')} of the time", "stands about more than half"), ("Goes back to the first gas station to wait", "waits at the first gas station")]))}
<p>One building without a hand holds up all the others. Each car there takes the keeper away from the shelves, and by then there are a dozen of them.</p>"""),
        ("try", "Ten things to try", "One at a time", f"""<p>Take one into your next game and leave the rest. The numbers are what the middle game was worth on normal, where the good player ends with {money(w("the base"))}.</p>
<ol class="try">
<li><b>Fill all twelve lots, and do it by the end of 1954.</b> A town that stops at eight ends with {money(w("eight"))}, and one that stops at five with {money(w("five"))}. The money comes from the ninth on.</li>
<li><b>Build three gas stations, three diners and two motels.</b> Fuel, a meal and a bed are what most cars want. Without a diner a town ends with {money(w("no diner"))}, and with only the first gas station, {money(w("no gas but the first"))}. A garage or a curios shop makes hardly any difference.</li>
<li><b>Put unlike things next door and across the road.</b> The same twelve buildings with like beside like cost {less("like beside like")}.</li>
<li><b>Borrow up to $7,000 in the first years.</b> A town that takes no new loan ends with {money(w("borrows to $3,000"))}. On normal a limit of $9,000 is worth {money(round(gap("borrows to $9,000"), -2))} more, and closes {100 - runs("borrows to $9,000")} towns in 100. On hard stop at $7,000: at $8,000, {100 - runs("borrows to $8,000", "hard")} towns in 100 close, and at $9,000, {100 - runs("borrows to $9,000", "hard")}.</li>
<li><b>Leave about $1,500 in the till when you build.</b> A town that spends its last dollar closes in {100 - runs("keeps nothing back")} games of 100, and on hard in {100 - runs("keeps nothing back", "hard")}. On normal $500 is enough. On hard it is not.</li>
<li><b>From the fourth building, hire a hand for every door.</b> Wait until the sixth and {100 - runs("hands from six")} towns in 100 close. The garage and the curios shop want one too. With no hand at the garage the town ends with {money(w("no hand at the garage"))}.</li>
<li><b>Restock when three or four are left.</b> Waiting until the shelf is empty costs {less("restocks when empty")}.</li>
<li><b>Build as soon as you can pay for it.</b> Waiting for spring gains nothing, and waiting for summer costs {less("builds only in summer")}.</li>
<li><b>Buy the exit sign by the spring of 1957, and leave the billboards.</b> Without the sign a town ends with {money(w("no exit sign"))}. Three billboards cost {less("three billboards")} more than they bring.</li>
<li><b>After the bypass, keep your hands and your buildings.</b> Letting every hand go costs {less("none anywhere")}, and pulling down to eight buildings costs {less("pulls down to eight after the bypass")}. Fewer hands help only a town with no exit sign, on normal and hard.</li></ol>
<h3>Then look at your own</h3>
<p>Play a game and write down three things: the season your twelfth lot was filled, the most you ever owed, and WORTH at the start of 1957. Then compare them with the towns in this guide.</p>"""),
    ]
