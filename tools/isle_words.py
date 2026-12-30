"""The words of the book Eight Islands, and the checks that they are true. tools/eightislands.py puts it together."""
import json
import os
import statistics
from collections import Counter

import isle_course as S
from isle_course import BOAT, CLINIC, F, FARM, HOUSES, PLAN, WALL, WORKSHOP

read = lambda name: json.load(open(os.path.join(S.BUILD, name)))           # noqa: E731
LINKS, GAMES = zip(*[(s[0], s[1]) for s in read("isles.json")["samples"]])
CHANCES, CHANGES, HABITS, RARE = read("isle-chances.json"), read("isle-changes.json"), read("isle-habits.json"), read("isle-rare.json")
GOOD = HABITS["the base"]
QUARTERS = ("spring", "summer", "autumn", "winter")
LEVELS = ("easy", "normal", "hard")
SURE = 3000                             # a gap in dollars smaller than this may be luck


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
    """How much of the ten years this governor stood still with work to do, measured on the clock, in words."""
    v = sum(HABITS[habit][level]["stood"] for level in LEVELS) / 3
    return min(((5, "a twentieth"), (10, "a tenth"), (12.5, "an eighth"), (16.7, "a sixth"), (20, "a fifth"), (25, "a quarter"), (33, "a third"), (40, "two fifths"), (50, "half"), (60, "three fifths"), (67, "two thirds")), key=lambda f: abs(f[0] - v))[1]


def change(name):
    return CHANGES[name]["was"], CHANGES[name]["now"]


def real(n, season):
    """What the island was worth as this season began."""
    return CHANCES[str(n)]["real"][season]


def year(n, y, what="takings"):
    """What one of the eight took in a year, or its bills."""
    return sum(GAMES[n][what][4 * (y - 1720):4 * (y - 1719)])


def standing(n, season, kind=None):
    return sum(b["built"] <= season and kind in (None, b["kind"]) for b in GAMES[n]["buildings"])


def taxes(n):
    return sum(GAMES[n]["takings"]) - GAMES[n]["shops"]


def rare(name, what):
    """How many games of these many were lost, or sent home, on the three levels together."""
    return sum(RARE[name][level][what] for level in LEVELS)


def what(name, words, by_open=False):
    was, now = change(name)
    return dict(words=words, open=by_open, was=was["open" if by_open else "worth"], now=now["open" if by_open else "worth"])


def facts():
    """Every number the words give, held to the games and the study. A failed line here means the words want changing."""
    g, w, K = GAMES, worth, F.KINDS_TABLE
    PEOPLE, FOOD, MOOD, CASH, DEBT = range(5)
    end = lambda n, season, k: g[n]["ends"][season][k]                      # noqa: E731     as each season ended
    col = lambda n, k: [e[k] for e in g[n]["ends"]]                         # noqa: E731
    kinds = lambda n: Counter(b["kind"] for b in g[n]["buildings"])         # noqa: E731
    # the rules the words give
    assert (F.CAMP_ROOM, F.HOUSE_ROOM, F.FOOD_MAX, F.HUNGRY_MOOD, F.CONTENT, F.GROW_MOOD, F.WEEKS, F.EATS_SHIFT, F.START_DEBT) == (12, 12, 400, 4, 75, 40, 13, 2, 3000) and F.TAX == [0, 30, 40, 50] and F.TAX_MOOD == [2, 1, 0, -2]
    assert F.RANK_PEOPLE == [0, 30, 50, 75] and F.RANK_WORTH[3] == 30000 and [v["credit"] for v in F.LEVELS] == [12000, 12000, 8000] and [K[k][2] for k in (FARM, BOAT, HOUSES)] == [800, 600, 1000] and K[HOUSES][7] == 0 and F.FARM_GROWS[3] == 0 and 1.4 < F.MEND_TICKS / 15 < 1.7
    assert F.LEVELS[1]["rain"][5:9] == [4, 2, 2, 2] and F.LEVELS[2]["rain"][4:8] == [4, 3, 2, 1] and F.LEVELS[1]["storm"][0:5] == [4] * 5 and F.LEVELS[1]["storm"][6:9] == [10, 12, 10]
    # 1. every kind, and the tax by the mood
    assert g[0]["worth"] == 63420 and g[0]["rank"] == 4 and g[0]["rates"].count(3) == 31 and g[0]["people"] == 95 and len(g[0]["buildings"]) == 29 and not g[0]["hungry"] and taxes(0) == 117830 and g[0]["shops"] == 26760 and kinds(0)[WORKSHOP] == 3
    assert set(col(0, DEBT)[7:16]) == {6000} == {max(col(0, DEBT))} and end(0, 20, DEBT) > 0 == end(0, 21, DEBT) and [r for r in range(12, 40) if g[0]["rates"][r] == 2] == [28, 29] and end(0, 27, FOOD) == 50 and all(v["open"] == 100 for v in CHANCES["0"]["line"]) and [b["built"] for b in g[0]["buildings"] if b["kind"] == CLINIC] == [11]
    # 2. always high
    assert g[1]["seasons"] == 7 and g[1]["worth"] == -170 and g[1]["rates"] == [2] + [3] * 6 and col(1, MOOD) == [73, 60, 47, 34, 21, 8] and g[1]["takings"][4:6] == [1490, 1490] and g[1]["bills"][4:6] == [820, 820] and end(1, 3, PEOPLE) == g[1]["people"] == 25 and g[1]["food"] == 354 and not sum(g[1]["broke"]) and kinds(1)[HOUSES] == 2 and end(1, 5, DEBT) == 5500 and not g[1]["hungry"]
    # 3. all the Company would lend
    assert g[2]["seasons"] == 14 and g[2]["worth"] == 2980 and g[2]["cash"] == 1070 and g[2]["debt"] == 8040 and set(col(2, DEBT)[4:13]) == {8000} and len(g[2]["buildings"]) == 16 and g[2]["people"] == 56 and g[2]["takings"][13] == 3280 and g[2]["bills"][13] == 1850 and kinds(2)[CLINIC] == 1 and [b["built"] for b in g[2]["buildings"] if b["kind"] == WORKSHOP][2] == 13 and end(2, 13, MOOD) == 99
    assert 35 <= statistics.mean(v["open"] for v in CHANCES["2"]["line"]) <= 60 and any(v["worth"] > 38000 for v in CHANCES["2"]["line"])
    # 4. always fair
    assert set(g[3]["rates"]) == {2} and g[3]["worth"] == 28940 and g[3]["rank"] == 3 and col(3, MOOD)[1] < 99 and set(col(3, MOOD)[2:]) == {99} and taxes(3) == 91920 and abs(sum(g[3]["bills"]) - sum(g[0]["bills"])) <= 600 and [standing(n, 15) for n in (3, 0)] == [14, 17] and end(3, 24, DEBT) > 0 == end(3, 25, DEBT) and end(3, 24, PEOPLE) < end(0, 24, PEOPLE) and end(3, 24, CASH) < end(0, 24, CASH)
    # 5. three blocks
    assert g[4]["worth"] == 45650 and g[4]["rank"] == 2 and [b["built"] for b in g[4]["buildings"] if b["kind"] == HOUSES] == [0, 1, 8] and set(col(4, PEOPLE)[14:]) == {48} and end(4, 13, PEOPLE) < 48 and end(4, 23, CASH) == 14220 and g[4]["cash"] == 35200 and end(4, 15, DEBT) > 0 == end(4, 16, DEBT)
    # 6. never mended
    ruins = Counter(b["kind"] for b in g[5]["buildings"] if b["wreck"])
    assert g[5]["worth"] == 24730 and g[5]["rank"] == 2 and len(g[5]["buildings"]) == 29 and sum(ruins.values()) == 21 and ruins[HOUSES] == 4 and g[5]["broke"][:7] == [0, 1, 1, 0, 0, 0, 9] and end(5, 27, PEOPLE) == 81 and end(5, 27, CASH) == 22580 and len(g[5]["hungry"]) == 62 and min(g[5]["hungry"]) >= 28 and max(g[5]["hungry"]) == 39 and g[5]["people"] == 33 and end(5, 31, MOOD) == 2 and min(col(5, CASH)[27:]) > 19000
    # 7. resigned
    assert g[6]["worth"] == 20910 and g[6]["seasons"] == 24 and g[6]["rank"] == 3 and g[6]["people"] == 71 and end(6, 22, FOOD) > 380 and [kinds(6)[k] for k in (HOUSES, FARM, BOAT, WALL, WORKSHOP, CLINIC)] == [6, 5, 3, 4, 3, 1] and end(6, 19, DEBT) > 0 == end(6, 20, DEBT)
    # 8. no boats
    assert g[7]["worth"] == 31340 and g[7]["rank"] == 2 and kinds(7)[FARM] == 8 and not kinds(7)[BOAT] and end(7, 23, PEOPLE) == 75 and end(7, 31, PEOPLE) == 30 and [end(7, n, FOOD) for n in (23, 24, 26)] == [136, 22, 0] and len(g[7]["hungry"]) == 51 and min(g[7]["hungry"]) == 25 and max(g[7]["hungry"]) == 31 and [year(7, y) for y in (1725, 1727)] == [17780, 8760] and min(col(7, CASH)[23:32]) > 11000
    # the changes
    was, now = (lambda c, k="worth": change(c)[0][k]), (lambda c, k="worth": change(c)[1][k])                  # noqa: E731
    assert set(CHANGES) == set(S.CHANGES) and all(v[k]["games"] == 200 for v in CHANGES.values() for k in ("was", "now"))
    assert all(now(c) < was(c) - SURE for c in ("eighteen buildings", "no workshops", "hands everywhere", "low for good", "no boats, more farms")) and abs(now("no clinic") - was("no clinic")) < SURE
    assert now("by the mood, from the start") > now("by the mood, from 1721") > now("by the mood, from summer 1721") > now("fair, from 1721") > 0 and now("fair, from 1721", "open") >= 90 and not was("by the mood, from the start", "open")
    assert now("owes $6,000 at most", "open") == now("does both", "open") == 100 and was("keeps $300 back", "open") < now("keeps $300 back", "open") < 75 and was("does both, from 1722", "open") < now("does both, from 1722", "open") < 85
    assert now("high when content") > now("high when content, from 1723") - SURE and all(now(c) > was(c) + 10000 for c in ("high when content", "high when content, from 1723", "high when content, from 1726", "all seven blocks", "all seven blocks, from 1723", "two blocks more", "boats too, from 1723", "mends everything", "mends everything, from 1723", "mends everything, from 1726"))
    assert now("two blocks more", "people") < 75 <= now("all seven blocks", "people") and was("all seven blocks, from 1725") + SURE < now("all seven blocks, from 1725") < now("all seven blocks, from 1723")
    assert 80 <= was("mends everything", "open") < 90 and 9000 < was("mends everything") < 11000 and now("mends all but the houses") < now("mends everything") - 10000
    assert now("stays", "open") == 100 and 2.6 < now("stays") / g[6]["worth"] < 3 and now("stays, hands in his lap", "open") < 10 and now("stays, builds in the lean years") > now("stays") and now("boats too") > was("boats too") + 5000 and now("boats too, from 1726") > was("boats too, from 1726") + 5000
    # the habits
    port = lambda h, v="normal": HABITS[h][v]["port"]                       # noqa: E731
    n, h = GOOD["normal"], GOOD["hard"]
    assert set(HABITS) == set(S.HABITS) and all(r["games"] == 100 for x in HABITS.values() for r in x.values()) and all(runs("the base", v) == 100 for v in LEVELS)
    assert not any(runs(x, v) for x in ("high", "no tax") for v in LEVELS) and all(abs(gap(x)) < SURE for x in ("by the mood alone", "high from 90", "high from 70", "high from 60", "low under 65", "no clinic", "no walls", "no clinic or walls", "never borrows", "keeps nothing back", "twenty-four", "nothing after 1725"))
    assert F.CAMP_ROOM + 6 * F.HOUSE_ROOM == 84 == n["people"] and HABITS["four more blocks"]["normal"]["people"] == 72 and not port("four more blocks") and port("builds in the lean years") == 100 and gap("builds in the lean years") > SURE and gap("six workshops") > SURE and gap("workshops first") < -SURE
    assert all(gap(x) < -SURE for x in ("fair", "two more blocks", "nothing in the first year", "never mends", "leaves houses", "hands everywhere", "hands near by only", "leaves boats")) and gap("no boats", "easy") > 0 > gap("no boats", "hard") + SURE
    assert runs("borrows to $8,000", "hard") < 80 and gap("never borrows", "hard") < -SURE and abs(gap("never borrows", "easy")) < SURE and port("twenty-four") < 50 and port("nothing after 1725") < 50
    assert n["ended"] > 2 * n["seasons"][24] and n["peoples"][24:36] == [72] * 12 and 5 <= h["hungry"] <= 12 and gap("no walls", "hard") < -SURE and abs(gap("no clinic", "hard")) < SURE and all(abs(gap(x, "easy")) < SURE for x in ("no clinic", "no walls")) and abs(gap("no hands")) < SURE and w("slow, no hands") < w("slow") - 10000
    # the high tax by the mood alone
    assert set(RARE) == set(S.RARE) and rare("mood", "lost") <= rare("both", "lost") + 1 <= 5 and not any(rare(x, "sent") for x in RARE if x != "mood, very slow") and 10 <= rare("mood, very slow", "sent") <= 30
    page = "".join(p for *_, p in study())
    assert page.count('<th scope="row">') >= len(HABITS) - 1 + 3


def chapters():
    still, middle = "Games served to the end:", "The middle finish is worth:"
    lucky = change("mends everything")[0]
    roofs = "The dashed line over the people is the room there was in the camp and the houses. Under the dashed line across the mood nobody new comes."
    told = [
        ("Every kind of building, and the tax by the mood", "Normal level. Served, FREE PORT", "Thirty-one seasons of the high tax, and nobody hungry",
         "Twenty-nine buildings in ten years. The tax was high whenever the people were content, and nobody ever went hungry.",
         0, "The clinic opens", 11, 3, roofs,
         [("In debt for five years", f"Every dollar went into the island. It owed $6,000 from the winter of 1721 to the end of 1723, and paid the last of it in the summer of 1725. As 1724 began it was worth {money(real(0, 16))}. Every finish played from every season is served to the end."),
          ("Where the money came from", "Its people paid $117,830 in tax over the ten years. Its three workshops made $26,760. At the end there were 95 people, and at the high tax each one pays $50 a season."),
          ("Every second season, then nearly every one", "The high tax took 13 off the mood, and a season of the fair tax put 13 back. From the end of 1722 the clinic made up the difference, and the tax stayed high but for two seasons in 1727, when the stores were low.")],
         [what("eighteen buildings", f"The same island, and it stops at eighteen buildings. {middle}"), what("no workshops", f"It never builds a workshop. {middle}"), what("hands everywhere", f"It hires for near squares as well as far ones. {middle}"), what("no clinic", f"It never builds the clinic. {middle}")],
         "Keep them fed and housed. Then ask for the high tax."),
        ("The high tax, season after season", "Hard level. Sent home in the autumn of 1721", "Food in the stores, empty beds, and a mood of nothing",
         "It asked for the high tax in its first season and never went back. There was food, and there was room, and the people sent the governor home.",
         1, "The mood is under 40", 4, 3, roofs,
         [("Thirteen points a season", "The high tax takes 2 off the mood every week. People who are fed and housed give 1 back. That leaves 13 points lost in a season. The mood was 73 when the first high season began, 8 at the end of the summer of 1721, and nothing before the autumn was out."),
          ("It looked like good money", "In each of its last two whole seasons it took $1,490 and paid $820 in bills. It had 354 food in the stores, no broken building, and $2,500 still to borrow. Nothing was wrong but the mood."),
          ("Nobody new came", "Under a mood of 40 no new settlers arrive. There were 25 people at the end of 1720 and 25 the day it ended, with room for 36.")],
         [what("by the mood, from the start", f"It asks for the high tax only at a mood of 80 or more. {middle}"), what("by the mood, from 1721", f"The same, from the spring of 1721. {middle}"), what("by the mood, from summer 1721", f"The same, from the summer of 1721. {middle}"), what("fair, from 1721", f"It goes back to the fair tax for good in the spring of 1721. {middle}")],
         "High when they are content. Fair when they are not."),
        ("Everything the Company would lend", "Hard level. Recalled in the summer of 1723", "$40 over the limit, with $1,070 in the till",
         "It borrowed to the limit in the spring of 1721 and built fast. The people were content and fed, and there were sixteen buildings.",
         2, "The debt is at the limit", 5, 3, roofs,
         [("Lost for forty dollars", "On hard the Company allows $8,000. The debt had been $8,000 for more than two years. Late in the summer of 1723 the governor bought a third workshop, which left $10 in the till, and hired a hand there for $50. What the till cannot pay goes on the debt. The taxes came in at the season’s end and left $1,070 in the till, but the debt was $8,040, and the Company recalled him."),
          ("Why the dashed line jumps", "About half the finishes from here are recalled and worth next to nothing. The rest have a full island and are worth $40,000. The middle one is now one kind and now the other."),
          ("It was a good island", "It took $3,280 in its last season, against bills of $1,850. It had a clinic and 56 people. With the debt at the limit and an empty till, one small bill is enough: a wage, or a boat to mend.")],
         [what("keeps $300 back", f"It keeps $300 in the till when it builds. {still}", True), what("owes $6,000 at most", f"It spends all it has, but never borrows past $6,000. {still}", True), what("does both", f"It does both. {still}", True), what("does both, from 1722", f"It does both, but only from the spring of 1722. {still}", True)],
         "Owe $6,000 at most. Leave the rest for bad luck."),
        ("The fair tax for ten years", "Normal level. Served, TOWN", "A mood of 99, and nothing asked of it",
         "The same governor as the first island’s, and nearly the same buildings. But the tax was fair from the first season to the last.",
         3, "The mood is 99", 3, 3, roofs,
         [("A mood that was never used", "The mood reached 99 in the autumn of 1720 and stayed there. It has to be 40 for new people to come. Past that a better mood brings nobody extra."),
          ("Ten dollars a head", "The fair tax is $40 and the high tax is $50. That sounds like a small thing. Over ten years these people paid $91,920, and the first island’s paid $117,830. The bills of the two were the same to within $600."),
          ("And everything came later", "It had 14 buildings at the end of 1723, and the first island had 17. Its last debt was paid in the summer of 1726, a year after the first island’s. So the lean years began with fewer people and less in the till.")],
         [what("high when content", f"It asks for the high tax at a mood of 80 or more. {middle}"), what("high when content, from 1723", f"The same, from the spring of 1723. {middle}"), what("high when content, from 1726", f"The same, from the spring of 1726. {middle}"), what("low for good", f"It asks for the low tax for ten years. {middle}")],
         "A mood over 80 is money you have not asked for."),
        ("Three blocks of houses, and no more", "Easy level. Served, VILLAGE", "Forty-eight people from 1723 to the end",
         "It had its third block by the spring of 1722 and never built a fourth. It paid its debt early, and then the money piled up.",
         4, "The debt is paid", 16, 3, roofs,
         [("Full from 1723", "The camp holds 12 people and each block of houses holds 12 more. That makes 48. The forty-eighth settler came in the autumn of 1723, and nobody came after."),
          ("Money doing nothing", "There was $14,220 in the till at the end of 1725, and $35,200 at the end of 1729. A block of houses costs $1,000 and has no upkeep. Twelve people pay $600 a season at the high tax."),
          ("Why it is only a VILLAGE", "An island worth $45,650 is rich enough for a FREE PORT. But a TOWN needs 50 people and a FREE PORT needs 75. Two more settlers would have made it a TOWN.")],
         [what("two blocks more", f"It builds two blocks more. {middle}"), what("all seven blocks", f"It builds a block whenever the houses are nearly full. {middle}"), what("all seven blocks, from 1723", f"The same, from the spring of 1723. {middle}"), what("all seven blocks, from 1725", f"The same, from the spring of 1725. {middle}")],
         "When the houses are nearly full, build another block."),
        ("Nothing was ever mended", "Easy level. Served, VILLAGE, and lucky", f"A lucky one: the middle finish is worth {money(lucky['worth'])}",
         "It put up twenty-nine buildings, and when a storm broke one the governor walked past. At the end, twenty-one of them were rubble.",
         5, "The rain fails", 24, 3, "The dashed line over the people is the room there would be with every house standing. Four blocks were rubble at the end.",
         [("Do not go by this one", f"This island ended worth $24,730, and that was luck. Played again from the first season, the middle finish is worth {money(lucky['worth'])}, and {100 - lucky['open']} in 100 do not last the ten years."),
          ("Good until 1726", "Not counting sea walls, storms broke two buildings in the first six years, and nine in 1726. That year still ended with 81 people and $22,580 in the till. Then the stores ran out. There were 62 hungry weeks in three years, and the 81 people became 33. At the end of 1727 the mood was 2, two points from being sent home."),
          ("It had the money", "There was never less than $19,000 in the till after 1726. Mending costs a quarter of what the building cost, and takes a second and a half. A farm is $200 to mend, and a boat is $150.")],
         [what("mends everything", f"It mends whatever a storm breaks. {middle}"), what("mends everything, from 1723", f"The same, from the spring of 1723. {middle}"), what("mends everything, from 1726", f"The same, from the spring of 1726. {middle}"), what("mends all but the houses", f"It mends everything but the houses. {middle}")],
         "After a storm, walk its row and mend."),
        ("Resigned before the lean years", "Normal level. Resigned in the winter of 1725, TOWN", "$20,910, with four years to go",
         "The debt was paid, there were 71 people, and the stores were full. The governor gave up the post as the winter of 1725 began.",
         6, "The debt is paid", 20, 2, roofs,
         [("What was coming", "On normal the farms grow at half their speed from 1726 to 1728, and there are two and a half to three times as many storms as in the first years. This island had twenty-two buildings to meet them: six blocks of houses, five farms, three boats, four sea walls, three workshops and a clinic."),
          ("If he had stayed", f"Played on, every one of {change('stays')[1]['games']} finishes is served to the end of 1729. The middle one has {change('stays')[1]['people']} people, and is worth nearly three times what he left with."),
          ("But not by sitting still", f"The lean years do want a governor. If he stays and puts his feet up, so that nothing is mended and only the hands gather, {change('stays, hands in his lap')[1]['open']} games in 100 last."),
          ("The rank", "A governor who resigns can be no higher than TOWN. FREE PORT is for ten years served.")],
         [dict(words="He stays, and goes on as before. What it ends with:", open=False, was=GAMES[6]["worth"], now=change("stays")[1]["worth"]), dict(words="He stays, and goes on building houses and workshops in the lean years too. What it ends with:", open=False, was=GAMES[6]["worth"], now=change("stays, builds in the lean years")[1]["worth"])],
         "Stay. The last four years are the ones that pay."),
        ("Farms, and not one boat", "Hard level. Served, VILLAGE", "From 75 people to 30 in two years",
         "Its farms fed everybody well for six years, and there were eight of them by the end. It never put a boat on the shore. Then the rain failed.",
         7, "The rain fails", 24, 3, roofs,
         [("An empty store by summer", "On hard, farms grow at half their speed in 1726 and a quarter of it in 1727, and never in winter. The stores held 136 when 1726 began, 22 when its spring was over, and nothing by the autumn. There were 51 hungry weeks in two years."),
          ("What hunger costs", "Each hungry week takes 4 off the mood, and one person leaves. The 75 people became 30. The island took $17,780 in 1725 and $8,760 in 1727."),
          ("The money was there", "There was never less than $11,000 in the till in those two years, but food cannot be bought. A boat costs $600. It goes out in winter and in a drought. A storm that finds it always wrecks it, and it costs $150 to mend.")],
         [what("boats too", f"It builds boats as well. {middle}"), what("boats too, from 1723", f"The same, from the spring of 1723. {middle}"), what("boats too, from 1726", f"The same, from the spring of 1726, as the rain fails. {middle}"), what("no boats, more farms", f"Still no boats, but it builds its farms before anything else. {middle}")],
         "Boats go out when the rain does not come."),
    ]
    return [dict(title=t, place=place, about=line, how=how, link=LINKS[n], real=CHANCES[str(n)]["real"], line=CHANCES[str(n)]["line"], takings=GAMES[n]["takings"], bills=GAMES[n]["bills"], ends=GAMES[n]["ends"], mark=mark, marked=marked, split=split, note=note, parts=parts, whats=whats, last=last,
                 say=f"A chart in three parts for {t}: what the island was worth and where it was heading, how many games in 100 were still governed at the end from each season, and what it took each season against its bills")
            for (t, place, line, how, n, marked, mark, split, note, parts, whats, last) in told]


def introduction():
    times, more = CHANCES["0"]["line"][0]["games"], CHANGES["no clinic"]["now"]["games"]
    return f"""<p>The report at the end of <i>Island</i> tells you what each building gave and what the storms broke. This guide takes eight games further. Where was each one won or lost? And what would have changed it?</p>
<h3>Whose games these are</h3>
<p>Programs played all eight, by the game’s own rules, and no person’s game is here. They all start from the same plan of building, and each has a habit of its own, some of them bad on purpose. You can read their reports on <a href="https://reports.retroverse.studio/island/samples.html">the report page</a>.</p>
<h3>How the guide knows</h3>
<p>A program went back to the start of every season and let the same governor finish the game from there, {times} times over, with new weather each time. That shows where the island was heading. Then one thing was changed, and the game was finished {more} times more. These numbers belong to that governor. The good one stands still for only about {stood("the base")} of the time, so yours may be lower. The reasons should still hold.</p>
<h3>How to read the charts</h3>
<p><b>The red line</b> is what the island was worth as each season began: the cash, less the debt, plus half the cost of every building that is not broken. <b>The dashed blue line</b> is where it was heading, the worth of the middle one of the {times} finishes from there.</p>
<p><b>The black line with dots</b> is how many games in 100 were still governed at the end of 1729, from that season. <b>The green columns</b> are what each season took, and the black steps across them are its bills. The pale band is the lean years, 1726 to 1728, when the rain fails and the storms come.</p>
<h3>Three rules to know first</h3>
<ol class="try"><li><b>A new tax starts with the next season.</b> You ask for it now, and the people live under it for thirteen weeks before you can change it again.</li>
<li><b>What the till cannot pay goes on the debt.</b> An empty till does not lose the game. A debt over the Company’s limit at a season’s end does, whatever is in the till.</li>
<li><b>What the island makes waits for somebody.</b> A farm, boat or workshop is ready about five weeks after it was last gathered, and spoils two and a half weeks after that. A hired hand gathers at once. Only you can mend.</li></ol>"""


def cell(habit, level):
    r, plain = HABITS[habit][level], GOOD[level]
    gain = r["worth"] - plain["worth"]
    cls = ' class="good"' if gain >= SURE and r["open"] > plain["open"] - 10 else ' class="bad"' if gain <= -SURE or r["open"] <= plain["open"] - 10 else ""
    if habit.startswith("resigns"):                         # he gave it up, so it is not served to the end and it was not lost
        return f"<td{cls}>{money(r['worth'])}</td>"
    return f"<td{cls}>{'all lost' if r['open'] == 0 else money(r['worth'])}</td>" if not 0 < r["open"] < 96 else f"<td{cls}><small>{100 - r['open']} lost</small>{money(r['worth'])}</td>"


def table(*groups):
    rows = f'<tr class="plain"><th scope="row">The good governor, as he is</th>{"".join(cell("the base", v) for v in LEVELS)}</tr>'
    for name, habits in groups:
        rows += f'<tr class="group"><th colspan="4" scope="colgroup">{name}</th></tr>' + "".join(f'<tr><th scope="row">{words}</th>{"".join(cell(h, v) for v in LEVELS)}</tr>' for words, h in habits)
    return f'<table class="habits"><thead><tr><th scope="col">What is changed</th><th scope="col">Easy</th><th scope="col">Normal</th><th scope="col">Hard</th></tr></thead><tbody>{rows}</tbody></table>'


def curve():
    """What the good governor's island was worth as each season began, on the three levels."""
    W, L, R, T, H = 900, 78, 90, 20, 280
    top, low = 70000, -10000
    x, y = lambda n: L + (W - L - R) * n / 40, lambda v: T + H * (top - v) / (top - low)      # noqa: E731
    out = [f'<svg viewBox="0 0 {W} {T + H + 30}" class="course" role="img" aria-label="What the good governor’s island is worth as each season begins, on easy, normal and hard"><rect x="{x(24):.1f}" y="{T}" width="{x(36) - x(24):.1f}" height="{H}" class="after"/>']
    for v in range(0, top + 1, 20000):
        out.append(f'<line x1="{L}" x2="{W - R}" y1="{y(v):.1f}" y2="{y(v):.1f}" class="{"grid" if v else "base"}"/><text x="{L - 8}" y="{y(v) + 5:.1f}" text-anchor="end">{money(v)}</text>')
    out.append(f'<text x="{x(24) + 8:.1f}" y="{T + H - 10}" class="ital">The dry and stormy years</text>')
    for level, cls in zip(LEVELS, ("heading", "worthline", "openline")):
        pts = GOOD[level]["seasons"] + [GOOD[level]["ended"]]
        assert min(pts) > low and max(pts) < top
        out.append(f'<path class="line {cls}" d="{"".join(f"{"L" if i else "M"}{x(i):.1f} {y(v):.1f}" for i, v in enumerate(pts))}"/><text x="{x(40) + 8:.1f}" y="{y(pts[-1]) + 5:.1f}" class="strong">{level.title()}</text>')
    for yr in range(10):
        out.append(f'<text x="{x(4 * yr + 2):.1f}" y="{T + H + 22}" text-anchor="middle">{F.FIRST_YEAR + yr}</text>')
    return "".join(out) + "</svg>"


def study():
    """The pages after the islands: (id, title, a line for the contents, the page)."""
    w, tried = worth, len(HABITS) - 1
    games = sum(r["games"] for h in HABITS.values() for r in h.values())
    ends = [("Served, FREE PORT", "The tax followed the mood, and nobody went hungry"), ("Sent home, autumn 1721", "The high tax six seasons running"), ("Recalled, summer 1723", "A debt at the limit, and one more bill"), ("Served, TOWN", "Good will that was never used"),
            ("Served, VILLAGE", "Full houses for six years"), ("Served, VILLAGE", "Rubble, and then hunger"), ("Resigned, TOWN", "Leaving four years before the money came"), ("Served, VILLAGE", "No boats when the rain failed")]
    rows = "".join(f'<tr><th scope="row">{c["title"]}</th><td>{a}</td><td>{b}</td></tr>' for c, (a, b) in zip(chapters(), ends))
    n, e, h = GOOD["normal"], GOOD["easy"], GOOD["hard"]
    s = n["seasons"]
    return [
        ("ends", "What settled the eight", "One reason each, and five questions to ask", f"""<table><thead><tr><th scope="col">Island</th><th scope="col">How it ended</th><th scope="col">What settled it</th></tr></thead><tbody>{rows}</tbody></table>
<p>Two governors lost their post. One asked too much of his people, and the other owed too much. Four served ten years and ended with far less than they could have had: one never asked for the high tax, one stopped building houses, one never mended, and one had no boats. One gave the post up. The first governor did none of these things, and he was in debt for five years.</p>
<h3>Five questions to ask each season</h3>
<ol class="try"><li><b>What is the mood?</b> At 80 or more, with food in the stores, ask for the high tax for next season. If it is falling toward 50, go back to fair.</li>
<li><b>Are the houses nearly full?</b> Then a block of houses comes next.</li>
<li><b>What broke in the last storm?</b> Mend that before you build.</li>
<li><b>Will the stores last?</b> The people eat a quarter of their number each week, and the farms stand still in winter.</li>
<li><b>What do you owe?</b> On hard, stay $2,000 under the limit.</li></ol>
<p>Your own report has all of this in its chart and its tables.</p>"""),
        ("seasons", "An island, season by season", "What it is worth as the years go by", f"""<p>The good governor is the one the next pages measure everything against. He played {n["games"]} games on each level, and none was lost. These lines are what the middle island was worth as each season began.</p>
<div class="wide">{curve()}</div>
<h3>Poor until 1724</h3>
<p>On normal a well-run island is worth less than nothing until the {in_(next(i for i in range(40) if min(s[i:]) > 0))}, and only {about(s[12], 500)} when 1723 begins. Every dollar goes into the ground, and a building counts for half as soon as you have paid for it.</p>
<h3>People come slowly</h3>
<p>There are {n["peoples"][3]} at the end of 1720, {n["peoples"][7]} at the end of 1721, {n["peoples"][15]} at the end of 1723 and {n["peoples"][23]} at the end of 1725. In a good season two or three arrive. A season with full houses, or with a mood under 40, is lost for good.</p>
<h3>The lean years are not the end</h3>
<p>On normal this governor stops building houses in 1726 and waits, and the people stay at {n["peoples"][30]} for three years. Even so the island goes from {about(s[24])} to {about(s[36])} in that time. On hard there are about {h["hungry"]} hungry weeks, and the stores are down to {h["foods"][31]} at the end of 1727.</p>
<h3>What that means for you</h3>
<p>More than half of what the island is worth comes after 1725. Do not judge it by its worth in 1722. Look at how many people it has, and whether there is room for more.</p>"""),
        ("habits", "What a habit is worth: tax and money", f"{tried} habits, over {games:,} games", f"""<p>The good governor starts with houses, farms and a boat, then workshops from 1721 and a clinic from 1722. He goes on until there is room for 84 people or more, with the farms and boats to feed them. He asks for the high tax at a mood of 80 with six weeks’ food in the stores, and goes back to fair when either is low. He owes no more than $6,000. Here one habit at a time is changed. The numbers are what the middle game was worth at the end. Green is at least $3,000 better, red at least $3,000 worse or many more games lost. Anything between may be luck. A small number is how many games in 100 were lost, where it was five or more.</p>
{table(("The tax, the same for ten years", [("None", "no tax"), ("Low", "low"), ("Fair", "fair"), ("High", "high")]),
       ("The high tax, some of the time", [("Fair and high by turns", "fair and high by turns"), ("At a mood of 80, whatever is in the stores", "by the mood alone"), ("At a mood of 90, not 80", "high from 90"), ("At a mood of 70", "high from 70"), ("At a mood of 60", "high from 60"), ("As before, and the low tax under 65", "low under 65")]),
       ("The loan", [("Takes no new loan", "never borrows"), ("Owes $4,500 at most", "borrows to $4,500"), ("Owes $8,000 at most", "borrows to $8,000"), ("Owes all the Company will lend", "borrows all there is"), ("Never pays any back", "never repays")]),
       ("Kept in the till when he builds", [("Nothing", "keeps nothing back"), ("$1,500", "keeps $1,500 back")]))}"""),
        ("habits2", "What a habit is worth: what to build", "How many buildings, which kinds and when", f"""{table(("How many buildings", [("Eight", "eight"), ("Twelve", "twelve"), ("Eighteen", "eighteen"), ("Twenty-four", "twenty-four")]),
       ("How many blocks of houses", [("Three", "two more blocks"), ("Five", "four more blocks")]),
       ("Which kinds", [("No farms but the first", "no farms"), ("No boats", "no boats"), ("Two boats", "two boats"), ("No workshops", "no workshops"), ("Six workshops, not three", "six workshops"), ("No clinic", "no clinic"), ("No sea walls", "no walls"), ("No clinic and no sea walls", "no clinic or walls"), ("Boats where the sea walls were", "boats where the walls were")]),
       ("When", [("Workshops before anything else", "workshops first"), ("Sea walls first, in 1721", "walls first in 1721"), ("The clinic first, in 1722", "clinic first in 1722"), ("Nothing in the first year", "nothing in the first year"), ("Nothing after 1723", "nothing after 1723"), ("Nothing after 1725", "nothing after 1725"), ("Goes on building in the lean years", "builds in the lean years")]))}
<p>Worth is not the whole of it. An island with five blocks has room for 72 people, and a FREE PORT needs 75. Stopping at twenty-four buildings, or in 1725, costs no money, but on normal only {HABITS["twenty-four"]["normal"]["port"]} and {HABITS["nothing after 1725"]["normal"]["port"]} games in 100 were FREE PORT, against {n["port"]}. The clinic and the sea walls bring in about what they cost, except that on hard the walls bring in more.</p>"""),
        ("habits3", "What a habit is worth: food and work", "Stores, hands, mending and standing about", f"""{table(("Builds food first when the stores are under", [("Nothing: he waits until they are nearly out", "stores: nearly out"), ("30", "stores: 30"), ("120", "stores: 120"), ("250", "stores: 250")]),
       ("Hired hands", [("None", "no hands"), ("Everywhere", "hands everywhere"), ("Only near the middle", "hands near by only"), ("Three at most", "three hands"), ("None before 1724", "hands from 1724"), ("Let go for the winter", "hands let go for the winter"), ("Everywhere, and he gathers nothing himself", "hands do it all")]),
       ("After a storm", [("Never mends", "never mends"), ("Leaves the houses", "leaves houses"), ("Leaves the sea walls", "leaves walls"), ("Leaves the boats", "leaves boats")]),
       ("The end", [("Resigns at the end of 1725", "resigns in 1725"), ("Puts his feet up in 1729", "feet up in 1729")]),
       ("On his feet", [(f"Stands still for {stood('never stands about')} of the time", "never stands about"), (f"For {stood('stands about more')}", "stands about more"), (f"For {stood('slow')}", "slow"), (f"For {stood('slow, no hands')}, with no hands", "slow, no hands"), (f"For {stood('slow, hands everywhere')}, with hands everywhere", "slow, hands everywhere")]))}
<p>The good governor puts food first when the stores are under 80, and stands still with work to do for {stood("the base")} of the time. He is quick enough on normal to make as much money with no hands at all, but then only {HABITS["no hands"]["normal"]["port"]} of his games in 100 were FREE PORT.</p>"""),
        ("try", "Ten things to try", "One at a time", f"""<p>Take one into your next game and leave the rest. The numbers are what the middle game was worth on normal, where the good governor ends with {money(w("the base"))}.</p>
<ol class="try">
<li><b>Ask for the high tax when the mood is 80 or more, and the fair tax when it is not.</b> Fair for ten years ends with {money(w("fair"))}. High for ten years is sent home every time.</li>
<li><b>Keep about 80 food in the stores, and build a farm or a boat when there is less.</b> Waiting until they are nearly out costs {less("stores: nearly out", "hard")} on hard. Piling up 250 before anything else costs {less("stores: 250")}. With food kept up, the mood is all you need to look at before you ask for the high tax. In {rare("mood", "games"):,} games that lost {rare("mood", "lost")}, and looking in the stores as well lost {rare("both", "lost")}. If you are very slow on your feet, look in the stores too. On the mood alone {rare("mood, very slow", "sent")} of {rare("mood, very slow", "games"):,} very slow governors were sent home, and with both none was.</li>
<li><b>Build houses until there is room for 84.</b> That is six blocks and the camp. With three blocks an island ends with {money(w("two more blocks"))}. With five it holds 72, and a FREE PORT needs 75.</li>
<li><b>Build in the first year.</b> An island that waits until 1721 ends with {money(w("nothing in the first year"))}.</li>
<li><b>Mend everything a storm breaks.</b> The governor who never mends is lost in {100 - runs("never mends")} games of 100. One who mends all but the houses ends with {money(w("leaves houses"))}.</li>
<li><b>Go on building in the lean years.</b> The good governor stops and waits, and that is a mistake of his. Going on is worth {money(round(gap("builds in the lean years"), -2))} more, and every such island was a FREE PORT.</li>
<li><b>Build more than three workshops, but not first.</b> Six are worth {money(round(gap("six workshops"), -2))} more than three. Workshops before farms and houses cost {less("workshops first")}.</li>
<li><b>Have boats before 1726.</b> On hard an island without them ends with {money(w("no boats", "hard"))}, against {money(w("the base", "hard"))}. On easy, where the rain fails less, they are not needed.</li>
<li><b>Hire hands only for squares more than two steps from the middle.</b> Hands everywhere cost {less("hands everywhere")}, and hands only near the middle cost {less("hands near by only")}. Gather the near ones yourself. If you are slow on your feet, you need hands more: with none, an island ends with {money(w("slow, no hands"))} where it was {money(w("slow"))}.</li>
<li><b>Owe $6,000 at most.</b> On hard, a limit of $8,000 loses {100 - runs("borrows to $8,000", "hard")} islands in 100. Taking no new loan at all costs {less("never borrows", "hard")} on hard, and very little on the other two.</li></ol>
<h3>Then look at your own</h3>
<p>Play a game and write down three things: how many seasons had the high tax, how many people there were at the start of 1726, and how many buildings were broken at the end. Then compare them with the islands in this guide.</p>"""),
    ]
