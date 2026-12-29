"""The words of the book Eight Counties, and the checks that they are true. tools/eightcounties.py puts it together."""
import json
import os

import county_study as S
from county_study import HOUSE, SHOP, WORKS, HALL

read = lambda name: json.load(open(os.path.join(S.BUILD, name)))           # noqa: E731
GAMES = [f for _, f in read("counties.json")["samples"]]
LINKS = [link for link, _ in read("counties.json")["samples"]]
CHANCES, CHANGES = read("county-chances.json"), read("county-changes.json")
HABITS, LANDS = read("county-habits.json")["habits"], read("county-habits.json")["lands"]
YELLOW, BLUE = 0, 1
PER = LANDS * 2 * 3                         # games for each habit: a side each, three plans


def at(n, month):
    return next(s for s in GAMES[n]["samples"] if s["month"] == month)


def people(n, month):
    return at(n, month)["people"]


def have(n, month, town, kind):
    return sum(o == town + 1 and k == kind and z > 0 for o, k, z in at(n, month)["board"])


def took(n, a, b):
    """The lots each town took from the other between two months."""
    return [y - x for x, y in zip(at(n, a)["taken"], at(n, b)["taken"])]


def swapped(n, a, b):
    """The lots that were one town's in month a and the other's in month b."""
    return [i for i, ((p, *_), (q, *_)) in enumerate(zip(at(n, a)["board"], at(n, b)["board"])) if p and q and p != q]


def odds(n, month):
    return round(100 * dict(map(tuple, CHANCES[n]["line"]))[month])


def decided(n):
    """The month from which the winner never again had less than 75 chances in 100."""
    line = [(m, v if GAMES[n]["winner"] == YELLOW else 1 - v) for m, v in CHANCES[n]["line"]]
    return next(m for i, (m, _) in enumerate(line) if all(v >= .75 for _, v in line[i:]))


def change(n, words):
    c, = [c for c in CHANGES if c["game"] == n and c["words"] == words]
    return round(100 * c["was"]), round(100 * c["now"])


def worth(habit):
    return round(HABITS[habit]["all"])


def crossroads(n, month, town):
    return sum(t == 3 and b[0] == town + 1 and b[2] > 0 for t, b in zip(GAMES[n]["terrain"], at(n, month)["board"]))


def cut(n, month, town):
    b = at(n, month)["board"]
    seen = {i for i, (o, k, z) in enumerate(b) if o == town + 1 and k == HALL and z}
    todo = list(seen)
    while todo:
        for j in S.G.BESIDE[todo.pop()]:
            if j not in seen and b[j][0] == town + 1:
                seen.add(j)
                todo.append(j)
    return {i for i, v in enumerate(b) if v[0] == town + 1} - seen


def facts():
    """What the chapters say, checked against the games themselves."""
    months = lambda a, b: range(a, b + 1, 5)        # noqa: E731
    g = GAMES
    # 1. behind, blue full, and shut out of its own corner
    assert all(people(0, m)[0] < people(0, m)[1] for m in months(20, 120)) and all(64 <= people(0, m)[1] <= 67 for m in months(60, 150))
    assert all(at(0, m)["board"][i][0] == 0 for m in months(40, 150) for i in (67, 68, 69, 78, 79)) and all(at(0, m)["board"][i][:2] == [2, SHOP] for m in months(40, 150) for i in (66, 77))
    assert have(0, 40, YELLOW, HOUSE) == 13 and have(0, 150, YELLOW, HOUSE) == 25 and g[0]["full"][1] > 90 and decided(0) == 10
    # 2. works, all together
    assert [have(1, m, YELLOW, WORKS) for m in (20, 30, 40)] == [1, 7, 16] and people(1, 30)[0] < 17 and people(1, 30)[1] == 30 and took(1, 30, 40) == [15, 2] and g[1]["month"] == 120
    assert have(1, 120, YELLOW, WORKS) == 28 and have(1, 120, YELLOW, HOUSE) == 9 and all(people(1, m)[1] <= 5 for m in months(70, 115)) and decided(1) == 30
    # 3. rich and slow
    assert g[2]["full"][0] > 80 and g[2]["marks"] == [53, 98] and people(2, 50)[0] < 20 and people(2, 150) == [15, 66]
    # 4. the crossroads nobody took
    first = next(s["month"] for s in g[3]["samples"] if s["board"][30][0])
    assert first == 140, first
    assert g[3]["leads"] == 22 and people(3, 150) == [42, 40] and (min(odds(3, m) for m in range(0, 131, 10)), max(odds(3, m) for m in range(0, 131, 10))) == (23, 56) and crossroads(3, 120, BLUE) == 1 and crossroads(3, 150, YELLOW) == 3 and crossroads(3, 130, BLUE) == 0
    assert at(3, 100)["board"][42][:2] == [1, WORKS] and at(3, 100)["board"][52][:2] == [1, HOUSE] and all(at(3, 100)["board"][i][0] == 0 for i in (30, 31, 40, 41, 50, 51))
    # 5. the hall at the border
    assert at(4, 95)["board"][65][:2] == [2, HALL] and at(4, 110)["board"][65][0] == 1 and all(people(4, m) == [50, 53] for m in (100, 110, 120)) and odds(4, 90) < 25 and odds(4, 110) > 95 and people(4, 150) == [50, 46]
    # 6. quick, and one chain cut
    assert {50, 61, 62, 71} == cut(5, 45, BLUE) and all(at(5, 50)["board"][i][0] == 1 for i in (50, 61, 62, 71)) and people(5, 45)[1] == 25 and people(5, 50)[1] == 15
    assert have(5, 150, YELLOW, SHOP) == 13 and people(5, 150) == [99, 12] and g[5]["terrain"][71] == 3
    # 7. the wave
    assert people(6, 70) == [57, 19] and [have(6, m, BLUE, WORKS) for m in (70, 80)] == [3, 12] and took(6, 70, 80) == [2, 11] and people(6, 80)[0] == 30 and odds(6, 70) >= 80 and odds(6, 80) < 25 and people(6, 150) == [18, 23]
    # 8. even, until the crossroads went
    assert people(7, 20) == [38, 38] and odds(7, 20) == 10 and crossroads(7, 30, BLUE) == 3 and crossroads(7, 20, YELLOW) == 1 and people(7, 150) == [42, 57] and have(7, 20, YELLOW, WORKS) == 0 and have(7, 30, BLUE, WORKS) == 3
    assert all(decided(n) < g[n]["turn"] for n in range(8))
    # the habits
    assert worth("never rallies") < 25 and worth("no shops") < 25 and worth("every shop to a house, from month 140") >= 58 and worth("idle lots to houses, all game") < 35 and abs(worth("no habit") - 50) <= 3 and "never rallies" in sorted(HABITS, key=lambda h: HABITS[h]["all"])[:2]


def picture(n, month, ring, words):
    return dict(month=month, lots=at(n, month)["board"], ring=ring, words=words)


def what(n, key, words):
    was, now = change(n, key)
    return dict(words=words, was=was, now=now)


def turned(n, key, words):
    """The same for blue's chance."""
    was, now = change(n, key)
    return dict(words=words, was=100 - was, now=100 - now)


def chapters():
    g = GAMES
    told = [
        ("From behind, late on", "Room to grow", "Land 87. One player against an easy rival, in fog. Yellow won, 78 people to 65.",
         "Yellow is behind for a hundred months and wins in the end. It looks like a comeback. It was hardly ever in danger.",
         [picture(0, 40, [66, 77], "Blue has the lead, and no way on. The two ringed shops stand between its houses and the empty corner beyond them."),
          picture(0, 150, [66, 77], "The end. Yellow has filled the country to its north and east. The corner is still empty.")],
         [("Blue ran out of land", f"By month 60 blue had about 65 people, and it had about 65 for the rest of the game. It was not under attack. It had nowhere left to put a house, and for {g[0]['full'][1]} months its purse was full."),
          ("A shop is a wall", "Five empty lots lay in blue's own corner the whole time. Only a house or a hall lets a town mark the lots beside it, and blue had closed that corner with two shops. Pulling one down for a house costs $3. That alone would not have saved it, as the second change below shows: it came too late, and five lots are not many. It is still the cheapest land blue could have had."),
          ("Behind is not losing", f"Yellow had 13 houses in month 40, with open country beside them, and 25 at the end. Buildings also grow twice as fast in the town with fewer people, so for a hundred months the rules were on yellow's side. In month 10 its chance was already {odds(0, 10)} in 100.")],
         [what(0, "the empty land north and east of yellow is water", "From month 40, the empty land beside yellow is water. Yellow's chance of winning:"),
          turned(0, "blue's two shops by the empty corner are houses", "From month 40, blue's two ringed shops are houses. Blue's chance of winning:")],
         "Count the empty lots you can still reach. The town with more of them is the one that is growing."),
        ("A hall falls", "Works, all together", "Land 110. One player against a hard rival, in fog. Yellow won in month 120, when blue's last hall fell.",
         "Yellow has half as many people as blue when it wins this game. The people come later.",
         [picture(1, 30, [], "Month 30: 16 people to 30. Yellow's works stand in a block, facing blue's houses."),
          picture(1, 40, swapped(1, 30, 40), "Ten months later. The ringed lots have changed hands.")],
         [("One, seven, sixteen", "Yellow had one works in month 20, seven in month 30 and sixteen in month 40. Works beat houses, and blue had houses along that side. Between months 30 and 40 yellow took 15 lots and lost two."),
          ("Close together", "A lot is judged with the eight lots round it, so each works helps the ones beside it. Seven in a block push harder than seven along a line."),
          ("What works do not do", "They hold nobody and earn nothing. At the end yellow had 28 of them and nine houses, and it had stood at 31 people for months. It won because a hall fell. Against a rival that held on, it would have needed houses.")],
         [what(1, "yellow's works are houses", "In month 30, yellow's seven works are houses, which would have given it more people that day. Yellow's chance of winning:")],
         "Works win ground. Build them side by side, facing houses, before the people are counted."),
        ("The full purse", "Rich and slow", "Land 188. One player against a normal rival. Blue won, 66 people to 15.",
         f"Yellow has $99, the most a town may hold, for {g[2]['full'][0]} months. It ends with fewer people than it had in month 20.",
         [picture(2, 30, [], "Month 30. There is empty land all round yellow, and $58 in its purse."),
          picture(2, 100, [], "Month 100. Yellow has had $99 for months. The land beside it is still empty.")],
         [("Money nobody spent", f"Yellow marked {g[2]['marks'][0]} lots in 150 months, and blue {g[2]['marks'][1]}. A full purse takes in nothing more, so every dollar that came after it was lost."),
          ("It was the hand", "The first thought is that yellow should have bought works. Played on with works wherever the towns met, it hardly did better. Played on with the same plan and a quick hand, it won most of its games. This player moved only one time in three."),
          ("How to be quicker", "Keep your cursor by the border, where the next thing will happen. Mark two or three lots with one tool before you change it. A month is two seconds: try to mark something in every one.")],
         [what(2, "yellow turns its money into works", "From month 50, yellow spends its money on works. Its chance of winning:"),
          what(2, "yellow has a quick hand", "From month 50, yellow keeps its plan and moves three times as fast. Its chance of winning:")],
         "If your purse is full, you are not short of money. You are short of marks."),
        ("Two towns, neck and neck", "The crossroads nobody took", "Deep Woods. Two players. Yellow won, 42 people to 40.",
         "The lead changes hands 22 times. For 130 months yellow's chance stays between 23 and 56 in 100.",
         [picture(3, 100, [30], "Month 100. The ringed crossroads on the left edge has been empty all game."),
          picture(3, 140, swapped(3, 120, 140) + [30], "Month 140. Yellow has it at last. The other ringed lots changed hands since month 120.")],
         [("Four people, lying in the grass", "Each crossroads with anything built on it counts as four people, one more than a house at its full size. This one was still empty in month 135. It was on yellow's side of the land, and yellow won by two."),
          ("The other swing", "Between months 120 and 130 yellow also took a crossroads in the middle from blue. That is four people less for one town and four more for the other, eight in all, from a single lot."),
          ("Why yellow took so long", "Works had the lot nearest to it, and works do not let a town spread. The way round, from the house below, was three houses long. That is $9, and yellow had $40 or more from month 40 on.")],
         [what(3, "yellow builds on the empty crossroads", "Yellow builds on it in month 100. Its chance of winning:")],
         "Before you fight for a crossroads, look for one that nobody has."),
        ("Won at the crossroads", "The hall in the wrong place", "Great Lake. One player against an easy rival, in fog. Yellow won, 50 people to 46.",
         f"In month 90 yellow has {odds(4, 90)} chances in 100. In month 110 it has {odds(4, 110)}. The people hardly move.",
         [picture(4, 95, [65], "Month 95. Blue's second hall, ringed, is on the border, with yellow's works beside it."),
          picture(4, 110, swapped(4, 95, 110), "Month 110. The hall is gone, and so are the lots round it.")],
         [("What the score did not show", "From month 100 to month 120 the score stood at 50 to 53. Anyone watching the bar would have said blue was winning. But the hall had held up that end of blue's town, and once it was down yellow's works went on taking the lots beyond it."),
          ("What halls cost", "Blue founded three second halls in this game and lost two. A hall goes on a full-grown house, so each one costs $30 and the three people who lived there. Blue lost by four."),
          ("Where yellow's works were", "It had one block of them, south of the lake, and kept adding to it. Most of the rest of its border was water, which needs no guard.")],
         [turned(4, "blue's hall at the border is a full house", "In month 90 that hall is still a full-grown house, and the $30 is already spent. Blue's chance of winning:")],
         "Put a second hall deep in your own town. At the border it is a present."),
        ("Never behind", "A quick start", "Neighbours. One player against an easy rival. Yellow won, 99 people to 12.",
         "Yellow leads from the first houses. By month 50 there are 76 people in one town and 15 in the other.",
         [picture(5, 45, [50, 61, 62, 71], "Month 45. The ringed lots are blue's, and nothing joins them to its hall."),
          picture(5, 50, swapped(5, 45, 50), "Month 50. All of them are yellow's.")],
         [("Twice the marks", "In twenty months yellow marked 17 lots and blue nine. Both began with $12. Yellow spent its money as it came, and it never had more than about $40."),
          ("Cut the chain", "A lot with no chain of its own town back to a hall has no strength at all. Blue had four such lots in month 45, a crossroads among them. Five months later they were all yellow's."),
          ("Even the winner wasted some", "Yellow ended with 13 shops, and only four ever pay. The other nine, as houses, could have held 27 more people.")],
         [turned(5, "blue has a quick hand", "From month 20, blue moves as fast as yellow does. Blue's chance of winning:")],
         "Be quick early. Then look for the one lot that joins two halves of the rival's town."),
        ("Boom years, two players", "The wave", "Far Towns, in boom years. Two players. Blue won, 23 people to 18.",
         "In month 70 yellow has 57 people and blue 19. Ten months later yellow has 30.",
         [picture(6, 70, [], "Month 70. Yellow's houses stand along the bottom with nothing to guard them."),
          picture(6, 80, swapped(6, 70, 80), "Month 80. The ringed lots were yellow's.")],
         [("Three works, then twelve", "Both towns had been rich for thirty months. Blue spent it: three works in month 70, twelve in month 80. Some of those had been yellow's own, because a lot that is taken keeps its kind. Blue took 11 lots in that time and lost two."),
          ("Yellow never rallied", "Marking a built lot of yours again, as the kind it already is, makes it stronger for six seconds. Yellow did not do it once in the whole game, with $99 in hand. The first change below is that and nothing else."),
          ("Not a cure", f"Begun in month 70, when the wave was already coming, the same change made things worse: from {change(6, 'yellow rallies before it builds, from 70')[0]} chances in 100 to {change(6, 'yellow rallies before it builds, from 70')[1]}. A border has to be strong before it is needed.")],
         [what(6, "yellow rallies before it builds", "From month 60, yellow rallies its border before it builds. Its chance of winning:"),
          what(6, "blue goes on without works", "From month 70, blue builds no more works. Yellow's chance of winning:")],
         "The time to guard your border is when you are ahead."),
        ("The hard rival, in fog", "Even, but not equal", "Wetlands. One player against a hard rival, in fog. Blue won, 57 people to 42.",
         f"In month 20 the score is 38 to 38. Yellow has {odds(7, 20)} chances in 100.",
         [picture(7, 20, [35], "Month 20, and level. Yellow holds the ringed crossroads with houses only."),
          picture(7, 30, swapped(7, 20, 30), "Month 30. Blue has all three crossroads.")],
         [("Twelve people in three lots", "By month 30 blue had three works, and one of them stood on the ringed crossroads. It held all three crossroads then, and it held them at the end. Together they count for 12 people, and blue won by 15."),
          ("What stood beside it", "Yellow had no works at all in month 20, and houses are what works beat. Fog hides what the rival builds, so expect works wherever the towns meet."),
          ("Two answers", "The study tried two, both from month 20: rallying the border first, and works of its own there. Each made yellow's chance about five times as good. Neither made it even. The hard rival has a quick hand, and yellow was poor all game.")],
         [what(7, "yellow rallies before it builds", "From month 20, yellow rallies its border before it builds. Its chance of winning:"),
          what(7, "yellow puts works at the border", "From month 20, yellow puts works where the towns meet. Its chance of winning:")],
         "At an even score, look at who holds the crossroads, and at what stands next to them."),
    ]
    out = []
    for n, (title, about, place, how, boards, parts, whats, last) in enumerate(told):
        assert title == S.C.SAMPLES[n][0]
        f, d = GAMES[n], decided(n)
        out.append(dict(title=title, about=about, place=place, how=how, boards=boards, parts=parts, whats=whats, last=last, link=LINKS[n], decided=d, high=f["winner"] == BLUE,
                        people=[[s["month"], *s["people"]] for s in f["samples"]], chance=CHANCES[n]["line"],
                        say=f"People in both towns by month, ending {f['samples'][-1]['people'][0]} to {f['samples'][-1]['people'][1]}. Under it, yellow's chance of winning, every ten months: " + ", ".join(str(odds(n, int(m))) for m, _ in CHANCES[n]["line"]) + " in 100."))
    return out


def introduction():
    return f"""<p><i>County Seat</i> tells you who won, and the month the lead last changed hands. This book asks two more questions about eight games. When was each one really won? And what won it?</p>
<h3>Whose games these are</h3>
<p>Programs played both towns, by the game's own rules, and no person's game is here. Some are quick and some are slow, some love houses and some love works. Each game has a report too, on <a href="https://reports.retroverse.studio/county-seat/samples.html">the report page</a>. In this book the first town is always Yellow and the second is Blue.</p>
<h3>How the book knows</h3>
<p>A program went back to every tenth month of each game and let the same two players finish it from there, {CHANCES[0]['runs']} times over, with the luck new each time. If yellow won 80 of those, yellow's chance in that month was 80 in 100.</p>
<p>Then one thing was changed, and the game was finished {CHANGES[0]['runs']} times more. That is how a chapter can say what a hall in the wrong place cost. These chances belong to those players. Yours will be different, and the reasons should still hold. A gap of ten or less may only be luck.</p>
<h3>How to read the charts</h3>
<p><b>The upper lines</b> are the people in each town, which is what the bar on your television shows. The red mark is the month the report calls the turn.</p>
<p><b>The lower line</b> is yellow's chance of winning from that month. At the top yellow cannot lose, at the bottom it cannot win, and the dotted line in the middle is an even game. The black mark is where the game was as good as won: from there on, the winner never had less than 75 chances in 100.</p>
<p><b>The boards</b> use the game's own pictures. A pointed roof is a house, a flat roof a shop, a chimney works, and battlements a hall. A dark bar under a lot is a crossroads. A red ring is a lot the words talk about.</p>
<h3>How to use it</h3>
<p>Play a few games first. Then read a chapter, take one idea from it, and try that idea alone in your next game. The last pages have what each habit is worth, and a list to pick from.</p>"""


def bars(rows):
    out = ""
    for words, habit in rows:
        v = worth(habit)
        side = f"left:{min(v, 50)}%;width:{max(.6, abs(v - 50))}%"
        out += f'<li class="{"good" if v > 54 else "bad" if v < 46 else ""}"><span>{words}</span><span class="track"><i style="{side}"></i></span><b>{v}</b></li>'
    return f'<ul class="worth">{out}</ul>'


def study():
    """The pages after the games: (id, title, a line for the contents, the page)."""
    rows = "".join(f'<tr><th scope="row">{S.C.SAMPLES[n][0]}</th><td>{("Yellow", "Blue")[f["winner"]]}</td><td>{decided(n) or "The start"}</td><td>{f["turn"]}</td></tr>' for n, f in enumerate(GAMES))
    late = [worth(f"every shop to a house, from month {m}") for m in (120, 130, 140)]
    tried = sum(1 for h in HABITS if h != "no habit")
    return [
        ("early", "Won before it shows", "When all eight were decided, and four signs to look for", f"""<p>In all eight games the winner was as good as decided before the lead changed for the last time, and in some of them long before. The bar under the board counts people, and people come last. Land, works and crossroads come first.</p>
<table class="count"><thead><tr><th scope="col">Game</th><th scope="col">Won by</th><th scope="col">As good as won, month</th><th scope="col">The turn in the report, month</th></tr></thead><tbody>{rows}</tbody></table>
<h3>Four signs to look for</h3>
<ol class="try"><li><b>Open land.</b> Which town still has empty lots beside its houses? The other one has stopped growing, whatever the score.</li>
<li><b>What faces what.</b> Works opposite houses will win that ground. Houses opposite shops will, and so will shops opposite works.</li>
<li><b>The crossroads.</b> Three of them are 12 people and $6 a month. Look at what stands next to each one, because that decides who has it in ten months.</li>
<li><b>The halls.</b> A hall with works beside it is about to fall, and everything joined only to that hall goes with it.</li></ol>
<p>In the Turning Point Replay you can check them yourself. It shows up to five boards from round the turn. Look at the first one, and ask which town you would rather have been.</p>"""),
        ("habits", "What a habit is worth", f"{tried} habits, over {PER * tried:,} games", f"""<p>Two players with the same plan and equally quick hands met on {LANDS} lands, and then changed sides. One of them had one habit changed. Each habit was tried with three plans, {PER} games in all. With nothing changed, a player wins about 50 games in 100. The number is how many the player with the habit won. The shaded band in the middle is where it may only be luck.</p>
<h3>The hand</h3>{bars([("Moves half as fast", "a slower hand")])}
<h3>The border</h3>{bars([("Never rallies", "never rallies"), ("Rallies only what is about to fall", "rallies only what is about to fall"), ("Rallies before it builds", "rallies before it builds"), ("Ignores what the rival puts opposite", "never answers what is opposite"), ("Looks a month ahead before it marks", "looks one month ahead at the border"), ("Works before it is losing ground", "works before it is losing")])}
<h3>Money and halls</h3>{bars([("No shops at all", "no shops"), ("Two shops at most", "no more than 2 shops"), ("Four shops at most", "no more than 4 shops"), ("No shop before three houses", "no shop before 3 houses"), ("Never a second hall", "no second hall"), ("A second hall as soon as it can", "a second hall as soon as it can")])}
<h3>Where to go</h3>{bars([("Goes for the crossroads first", "goes for crossroads first"), ("Does not care for crossroads", "does not care for crossroads"), ("Heads straight for the rival's hall", "heads for the rival's hall")])}
<p class="small">These programs all rally and all build shops, so a habit is measured against a player who already does the usual things. Going for a crossroads first gains nothing here because the other player wants it too.</p>"""),
        ("last", "The last ten months", "What to do with your shops when the clock is running out", f"""<p>When the clock runs out only people count. A shop holds nobody, and neither do works. So near the end, a shop behind your lines is a lot with nobody in it, and the dollar it pays has nothing left to buy. A house in its place costs $3.</p>
<p>The question is when. The same test as on the last page was run with a player who pulls down every shop and works behind its lines, from a set month, and builds houses there.</p>
{bars([("All game long, idle ones only", "idle lots to houses, all game"), ("From month 75, idle ones only", "idle lots to houses, from month 75"), ("From month 120, every one", "every shop to a house, from month 120"), ("From month 130, every one", "every shop to a house, from month 130"), ("From month 140, every one", "every shop to a house, from month 140")])}
<h3>Late is best</h3>
<p>From month 140 it won {late[2]} games in 100, and from month 130 it won {late[1]}, which is too close to tell apart. From month 120 it won {late[0]}, and there it gained nothing. A new house starts bare, and while you are building behind the lines you are not rallying at the front. Done all game long, it was one of the worst habits tried.</p>
<h3>How to do it</h3>
<ol class="try"><li>Month 140 is 20 seconds from the end. The tick gets faster 30 seconds from the end, and faster again at 10 seconds. The time to start is between the two.</li>
<li>Have your pointer on the house before then.</li>
<li>Go along your shops and works behind the lines, and mark each one. Leave everything that touches the rival.</li>
<li>Stop when there are about five seconds left. A lot marked later than that may not be built in time.</li></ol>
<p>Nobody in the eight games does this. Yellow in <i>Two towns, neck and neck</i> had $99 and eight shops in month 140, and won by two.</p>"""),
        ("try", "Ten things to try", "One at a time", f"""<p>Take one into your next game and leave the rest. The numbers are games won in 100 by the player who does it, or who does not, against an equal who plays as usual.</p>
<ol class="try">
<li><b>Mark something every month.</b> A month is two seconds. A hand half as quick won {worth("a slower hand")}.</li>
<li><b>Rally the border.</b> Mark your own built lots there again, as the kind they already are. Never doing it won {worth("never rallies")}, one of the two worst results of all.</li>
<li><b>Rally early.</b> Waiting until a lot was about to fall won {worth("rallies only what is about to fall")}.</li>
<li><b>Build four shops and stop.</b> Two at most won {worth("no more than 2 shops")}. More than four never pay.</li>
<li><b>Keep houses on your open side.</b> Only a house or a hall lets you mark the next lot. A shop there is a wall.</li>
<li><b>Answer what is opposite.</b> Works against houses, houses against shops, shops against works. Ignoring it won {worth("never answers what is opposite")}.</li>
<li><b>Put works side by side.</b> A block of them pushes harder than a line.</li>
<li><b>Put a second hall deep in your town.</b> It guards against losing the game in one blow, but not from the border.</li>
<li><b>Look for a crossroads nobody has.</b> It is four people for the price of a house.</li>
<li><b>Turn your shops into houses at the end.</b> With 20 seconds left, it won {late[2]}.</li></ol>
<p>Three habits together did better than any one of them alone: four shops at most, a second hall as soon as there was $30 for it, and a look at what the border would do next month before each mark. That player won {worth('4 shops, an early hall and a look ahead')}.</p>
<h3>Then look at your own</h3>
<p>After each game, watch the Turning Point Replay and find the month you think it was really won. Was it before the turn? What stood where the border broke?</p>"""),
    ]
