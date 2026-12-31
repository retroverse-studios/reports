"""The words of the book Eight Dives, and the checks that they are true. tools/eightdives.py puts it together."""
import html
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "..", "build")
sys.path.insert(0, os.path.join(HERE, "..", "..", "wake-diver", "tools"))
import views as V          # noqa: E402

read = lambda name: json.load(open(os.path.join(BUILD, name)))          # noqa: E731
LINKS, DIVES = zip(*read("dives.json")["samples"])
CHANCES, CHANGES, LEGS = read("dive-chances.json"), read("dive-changes.json"), read("dive-legs.json")
HABITS = {(h["habit"], h["wreck"], h["level"]): h for h in read("dive-habits.json")}
NAMES = ["Kittiwake", "Wick", "Plenty", "Evensong", "Dulcie May", "No name"]
KIT, WICK, PLENTY, EVEN, DULCIE, LAST = range(6)
TRIES, MANY = 400, 200                  # dives behind each number, in dive_study.py
IN_WORDS = "none one two three four five six seven eight nine ten".split()


def turn_of(n, k):
    """The turn a reader sees for the first k things on dive n's list: not a bite, not a wakening, not the clock."""
    return sum(t < 8 or 12 <= t < 15 or 16 <= t < 20 for t in DIVES[n]["turns"][:k])


def points(n):
    return [dict(p, t=turn_of(n, p["turn"])) for p in CHANCES[n]["points"]]


def gone(n):
    """The first moment from which no plan brought anybody home again."""
    p = points(n)
    k = len(p)
    while k and p[k - 1]["best"] == 0:
        k -= 1
    return p[k]


def safe(n):
    """The first moment from which this diver always got home, if there was one before the end."""
    p = points(n)
    k = len(p)
    while k and p[k - 1]["asis"] >= 99:
        k -= 1
    return p[k] if k < len(p) else None


def at(n, turn, what="asis"):
    """The chance at the last moment looked at, up to this turn."""
    return [p for p in points(n) if p["t"] <= turn][-1][what]


def home(habit, wreck, level=1):
    return round(HABITS[habit, wreck, level]["home"])


def change(n, name):
    return round(CHANGES[n]["out"][name]["home"])


def whats(n, *more):
    rows = [("as it was", "As it was", ""), ("looks every time", "Looked before every swim", ""), ("half the time over a turn", "Took half the time over a turn", ""), ("twice the time over a turn", "Took twice the time over a turn", ""), *more,
            ("knows the whole ship", "Knew the whole ship", "new"), ("knows her, looks and is quick", "Knew her, looked, and was quick", "new")]
    return [dict(words=w, home=change(n, k), cls=c) for k, w, c in rows]


def shortest(wreck, tool=True):
    """Swims in, swims back, and the air they take: straight there and home, by way of the tool or not. The last wreck: the middle of her wirings."""
    legs = sorted((g["tool"] + g["tool_chest"] if tool else g["chest"], g["home"]) for g in LEGS[wreck]["legs"])
    there, back = legs[len(legs) // 2]
    return there, back, there + 2 * back


# ---------------------------------------------------------------- the eight
def chapters():
    note = f"{TRIES} dives for each line, by the same diver, with the same memory of her and the creatures anywhere on their rounds."
    g = [gone(n) if not DIVES[n]["home"] else None for n in range(8)]
    s = [safe(n) if DIVES[n]["home"] else None for n in range(8)]
    tool = lambda name: ("leaves the tool", f"Left the {name} where it lay", "")          # noqa: E731
    told = [
        dict(title="Three breaths left", about="Kittiwake, easy. Home with 3 air", place="Kittiwake, Coral Sea, 30 metres. Easy.", marks=[[s[0]["t"], "Sure of home"]], split=2,
             how="A diver who had been aboard before and remembered about two thirds of her. They looked before nearly every swim, and took about a second over a turn.",
             parts=[("Where it was nearly lost", "On the main deck, in the first 56 turns. The harpoon took 9. From there the ladder down is 23 squares, and this diver took 47 turns to find it, trying one passage after another. Nothing bit them up there. The air just went.\nThe green line never moves. Someone who knew the ship could have brought this dive home from any moment in it."),
                    ("What went right", f"The hold went well. The eel bit once, and three turns later a spear had gone into the eel and another into the shark. After that there was nothing left to fear between the chest and the ladder.\nThe way home was 40 squares, and they swam it in 43 turns. They were sure of it only from turn {s[0]['t']}, with {s[0]['air']} air left."),
                    ("Swim the chest home in your head", "With the chest aboard every square takes 2 air, so the way home from it is 80. This diver picked it up with 107. Had the ladder taken them ten turns more to find, they would have been lost.")],
             whats=whats(0, tool("harpoon")), last="Find the ladder first. You will need it twice."),
        dict(title="Eight squares short", about="Kittiwake, normal. Out of air on the main deck, with the chest", place="Kittiwake, Coral Sea, 30 metres. Normal.", marks=[[g[1]["t"], "Lost from here"]], split=2,
             how="The same ship and the same sort of memory. This diver was a little quicker, and looked before only about six swims in ten.",
             parts=[("Where it was lost", f"At turn 74, when the eel came out. A bite takes 40 air on normal. It left them 110, with the chest still to reach. From turn {g[1]['t']} on, none of our divers got home from where this one was, whatever they tried. There was {g[1]['air']} air in the tank and {124 - g[1]['t']} turns still to swim."),
                    ("What would have saved it", f"A look. The eel keeps time: quiet, then eyes, then out. Wait beside the hole until it goes in, and cross. A diver who did that before every swim came home {change(1, 'looks every time')} times in 100, where this one did {change(1, 'as it was')}."),
                    ("What they did next", "They speared the shark, took the chest, speared the eel and climbed the ladder, all of it well. It was 50 turns of good diving with a tank that could not last. They had 79 air when they took the chest, and the way home costs 80. If that happens to you, you are not going to make it. Use what is left to see a part of her you do not know.")],
             whats=whats(1, tool("harpoon")), last="One bite is half the way home."),
        dict(title="By her lamp", about="Wick, normal. Home with the lens and 19 air", place="Wick, North Atlantic, 60 metres. Normal.", marks=[[45, "The spare tank"]], split=2,
             how="The Wick is dark, and twice as deep as the Kittiwake, so the clock takes air nearly twice as fast. This diver knew two thirds of her and looked before nearly every swim.",
             parts=[("What saved it", "The spare tank. The jellyfish stung them at turn 19, and by turn 43 they had 132 air and had not been below. Two turns later they had 239."),
                    ("Where it was decided", f"In the hold, with the hunter. Before they went down, this diver came home about one time in ten. They put the lamp out three times down there, and the hunter never touched them. From turn {s[2]['t']}, with the lens aboard and the hunter behind them, they came home every time we tried."),
                    ("When to take the tank", f"It gives 112 on normal, and never more than a full tank, so at the start there is no room for it. We tried it both ways with a quick diver who knows the whole ship. Taking it on the way in brought {home('the tank on the way in', WICK)} home in 100, and on the way home {home('the tank on the way home', WICK)}. It matters less than the hunter does.")],
             whats=whats(2, ("leaves the tool", "Left the spare tank", ""), ("keeps the lamp lit", "Never put the lamp out", "")), last="When you see its light, put yours out."),
        dict(title="The weed closes in", about="Plenty, hard, with the current running. Home with 3 air", place="Plenty, Mediterranean, 40 metres. Hard, with the current on.", marks=[[91, "Up the ladder"]], split=2,
             how="Half the weed is grown when a hard dive starts, and with the current on it moves. This diver remembered two thirds of the ship, but not where the weed would be.",
             parts=[("How close it was", f"Very. From the hatch, this diver came home {change(3, 'as it was')} times in 100. This is one of those times.\nAt turn 60 they were in the hold with 125 air and the bell still to find. From there, even someone who knew her got home only {at(3, 60, 'best')} times in 100. The weed moved, and it moved their way."),
                    ("What went right", "They took the knife first, in 8 turns. They cut only three times, at 6 air a cut, and waited only twice. The eel never touched them. A bite takes 60 on hard, and one would have ended it.\nThe last cut was in the hold with the bell aboard. It was that or go round, and going round costs 2 air a square."),
                    ("What it cost", "Time took 97 air, nearly as much as the swimming. On hard the clock is half as fast again.")],
             whats=whats(3, tool("knife")), last="Six air for a cut, or two for every square of the way round."),
        dict(title="She sings", about="Evensong, normal. Out of air in the hold", place="Evensong, Indian Ocean, 55 metres. Normal.", marks=[[g[4]["t"], "Lost from here"]], split=2,
             how="A first dive on the Evensong. This diver knew nothing of her, took hardly any time over a turn, and looked before about three swims in ten.",
             parts=[("Where it was lost", f"In the first third. The shark got them at turn 23, while she was singing and there was nothing to hear. They did not go down the ladder until turn 94. It is 8 squares from the hatch. From turn {g[4]['t']} nobody we tried could bring them home, and there was {g[4]['air']} air in the tank."),
                    ("What nobody could have done", f"Come home from this dive without knowing her. We sent a diver like this one down {TRIES} times, and gave them more care and more speed. None came home. In the Evensong a first dive is for the map: come up with it, and go back."),
                    ("What it was good for", "They swam 82 of her 109 squares, speared a shark and an eel, and found both ends of the ladder. Someone who had done that once would have a very different second dive.")],
             whats=whats(4, tool("harpoon")), last="A first dive is for the map."),
        dict(title="One wakes, they all wake", about="Dulcie May, normal. Home with 18 air, after waking them four times", place="Dulcie May, the Galápagos, 25 metres. Normal.", marks=[[62, "The chest"]], split=2,
             how="The shallowest of the six, and the kindest to a slow diver. This one looked before about six swims in ten, and was not quiet.",
             parts=[("What it cost", "They woke the sea lions four times. One barged them and spun them round, and the eel bit them as they took the chest. Two bites are 80 air, as much as all their swimming."),
                    ("Why they came home all the same", f"The chest is only 22 squares from the hatch, and at 25 metres the clock is slow. A diver like this one came home {change(5, 'as it was')} times in 100. With a look before every swim it was {change(5, 'looks every time')}."),
                    ("How to pass a sleeper", "Two steps in a row near one is noise, and so are a bump and a cut. Step, wait, step. A wait costs 1 air and makes no sound. A barge costs 40.")],
             whats=whats(5, tool("knife")), last="A wait is 1 air. A barge is 40."),
        dict(title="All of her trail", about="The last wreck, normal, 60 metres. Home with Calder's tank, and 18 air", place="No name, Southern Ocean, 60 metres on this dive. Normal.", marks=[[s[6]["t"], "Sure of home"]], split=2,
             how="Calder's lamp, her slate and her tank, all on one dive. This diver knew most of the ship, but nobody knows her doorways: they are new every time.",
             parts=[("What went right", f"Nothing touched them. They went through six doorways and came out somewhere else each time, and swam on from where they were. The lamp is two squares from the hatch, the slate is on the way through the hold, and the hunter never saw them. From turn {s[6]['t']} they were sure of home."),
                    ("What the trail costs", f"The way out is what counts, and that needs only the tank. A quick diver who knows her comes home {home('base', LAST)} times in 100 with all three on normal, and {home('leaves her lamp and slate', LAST)} going straight for the tank. On hard that same diver, with all three, comes home {home('base', LAST, 2)}."),
                    ("Where the air went", "Time took 99 and swimming 100. A doorway makes you stop and think, and the clock runs while you do.")],
             whats=whats(6, tool("knife")), last="Come out of a doorway, open the map, and swim on."),
        dict(title="The doors lie", about="The last wreck, hard, 80 metres. Out of air in the hold", place="No name, Southern Ocean, 80 metres on this dive. Hard.", marks=[[g[7]["t"], "Lost from here"]], split=2,
             how="The same ship as the last chapter, as deep as she goes and on the hardest level. The clock takes 1 air about every three quarters of a second.",
             parts=[("Where it was lost", f"At turn {g[7]['t']}, with {g[7]['air']} air left. Nothing bit this diver, all dive. They found the lamp in 2 turns, and then spent 45 finding the knife, which is ten squares from the hatch or less. Time took 152 of their 255."),
                    ("What the doorways did", "Six times they swam through one and came out somewhere else. This diver kept making for places by the way they remembered, and that way was not there any more."),
                    ("Could it be done?", f"By a diver who knows her, looks and is quick: {change(7, 'knows her, looks and is quick')} times in 100 from the hatch. By this one, never. On the last wreck the words tell you her depth as you arrive. At 80 metres on hard, leave the rest and go straight for the tank.")],
             whats=whats(7, tool("knife")), last="At 80 metres, thinking costs more than swimming."),
    ]
    return [dict(c, link=LINKS[n], points=CHANCES[n]["points"], note=note, say=f"The air and the chance of getting home, turn by turn, on dive {n + 1}.") for n, c in enumerate(told)]


def introduction():
    return f"""<p>A dive ends in a moment, at the hatch or short of it. Whether you get home is often settled a good while before that: a passage tried twice, a bite you could have waited out, a long look at the map. This book is for finding that moment.</p>
<p>It follows eight dives, and asks the same of each. Where was it won or lost? What would have changed it?</p>
<h3>Who the divers are</h3>
<p>A program swam them by the game’s own rules, and no person’s dive is here. Each diver has habits. Some look before they swim and some do not. Some know the ship, and some have never been aboard.</p>
<h3>How to use it</h3>
<p>Dive a little first. The book gives away where things lie, and the plans at the end give away all six ships. If you are new, read the first two dives, and then <a href="#sum">Do the sum first</a>.</p>
<h3>How to read the charts</h3>
<p>The upper line is the air, from a full tank of 255. A red cross is a bite or a sting, and the coin is the salvage. The lower lines are chances. Every third push we stopped the dive and swam on from there, over and over.</p>
<ul class="try"><li>The <b>solid red line</b> is how many dives in 100 came home when this diver went on as they were, knowing what they knew.</li>
<li>The <b>dashed green line</b> is how many could have, from there. It is a diver who knows the whole ship, looks before every swim, and takes half a second over a turn. We gave that diver up to four plans to try, such as fetching the harpoon or leaving it, and took the best.</li></ul>
<p>The lines jump about. The creatures keep a steady round, so one turn sooner or later can put the shark in your way or out of it. When the green line reaches nothing and stays there, the dive is lost, however much air is left.</p>
<h3>Your own dives</h3>
<p>When you come back from a dive, choose YOUR DIVE LOG on the title and scan the QR code. <a href="https://reports.retroverse.studio/wake-diver/">Your dive log</a> draws the way you went, turn by turn, in the same pencil as the ones here. The three dives here that ran out of air would not be in a log of yours. Nobody came back to write them down, and a program did it instead.</p>"""


def heat(v):
    return "most" if v >= 80 else "some" if v >= 40 else "few"


def table(head, rows):
    cols = "".join(f'<th scope="col">{html.escape(h)}</th>' for h in head)
    out = "".join(f'<tr{" class=plain" if i == 0 else ""}><th scope="row">{html.escape(name)}</th>' + "".join("<td></td>" if v is None else f'<td class="{heat(v)}">{v}</td>' for v in vals) + "</tr>" for i, (name, vals) in enumerate(rows))
    return f'<table class="habits n"><thead><tr><th scope="col">Dives in 100 that got home</th>{cols}</tr></thead><tbody>{out}</tbody></table>'


def budget():
    rows = []
    for w in range(6):
        there, back, air = shortest(w)
        sec = LEGS[w]["seconds"][1 if w == LAST else 0][1]
        left = 255 - air
        rows.append((w, there + back, air, left, round(left * sec / (there + back), 1), round(40 * sec)))
    return rows


def study(whole):
    """The pages after the dives: (id, title, a line for the contents, the page). whole: the plans, as eightdives.py had them drawn."""
    b = budget()
    everyone = lambda h, level=1: [home(h, w, level) if (h, w, level) in HABITS else None for w in range(6)]          # noqa: E731
    total = len(HABITS) * MANY
    settled = [("Home, 3 air", "The ladder down, found just in time"), ("Out of air", "One bite, by an eel nobody looked at"), ("Home, 19 air", "The spare tank, and the lamp out"), ("Home, 3 air", "The knife first, and no bites"),
               ("Out of air", "Not knowing her"), ("Home, 18 air", "A short way and a slow clock"), ("Home, 18 air", "No bites, and no fuss about the doorways"), ("Out of air", "The clock, at 80 metres")]
    rows = "".join(f'<tr><th scope="row">{html.escape(c["title"])}</th><td>{a}</td><td>{v}</td></tr>' for c, (a, v) in zip(chapters(), settled))
    sums = "".join(f'<tr><th scope="row">{NAMES[w]}{", at 60 metres" if w == LAST else ""}</th><td>{n}</td><td>{air}</td><td>{left}</td><td>{sec}</td><td>{bite}</td></tr>' for w, n, air, left, sec, bite in b)
    first, got = HABITS["never seen her", KIT, 1], round(HABITS["never seen her", KIT, 1]["got"])
    ship = lambda w: f'<div class="ship-plan"><h3>{NAMES[w]}</h3><div class="decks"><figure><figcaption>Main deck</figcaption>{whole[w][0]}</figure><figure><figcaption>The hold</figcaption>{whole[w][1]}</figure></div><p>{SHIPS[w]}</p></div>'      # noqa: E731
    sec = {w: s for w, _, _, _, s, _ in b}
    return [
        ("settled", "What settled the eight", "One reason each, and four questions to ask", f"""<table><thead><tr><th scope="col">Dive</th><th scope="col">How it ended</th><th scope="col">What settled it</th></tr></thead><tbody>{rows}</tbody></table>
<p>The eel lost one dive by itself, and the clock lost another. In the Evensong the shark did half the work, and not knowing the ship did the rest. Two of the five that came home had 3 air left, and one more bite would have ended any of the five.</p>
<h3>Four questions to ask on the way</h3>
<ol class="try"><li><b>How far is it home?</b> Count the squares on your map, and double them once you have the salvage. If you have less air than that, you are lost.</li>
<li><b>What is ahead, before I swim?</b> Turning on the spot is free. So is looking, as long as it is quick.</li>
<li><b>Is it time to wait?</b> A wait is 1 air. A bite is 24 on easy, 40 on normal and 60 on hard.</li>
<li><b>Have I been here already?</b> The map shows only where you have been. A passage that is not on it is the one to try.</li></ol>"""),
        ("sum", "Do the sum first", "What the way costs, and how long you have to think", f"""<p>Every swim costs 1 air, and 2 with the salvage aboard. The clock takes the rest. So you can work out what a dive costs before you go down. This is the shortest way on normal: to the harpoon, the tank or the knife, on to the salvage, and home.</p>
<div class="wide"><table class="n"><thead><tr><th scope="col">Wreck</th><th scope="col">Swims, there and back</th><th scope="col">Air they cost</th><th scope="col">Air left over</th><th scope="col">Seconds you have for each swim</th><th scope="col">Seconds a bite costs you</th></tr></thead><tbody>{sums}</tbody></table></div>
<p>The seconds for each swim are what you have if you never take a wrong turn and nothing touches you. They have to cover looking, turning and reading the map too. The spare tank in the Wick is not counted, nor the Evensong’s current. The last wreck’s doorways change, so hers is a middling dive.</p>
<h3>What the sum says</h3>
<p>In the Dulcie May you have {sec[DULCIE]} seconds for each swim, so take your time. In the Wick you have {sec[WICK]}. Choose your way on the title screen, where the clock is not running, and not in a corridor.</p>
<p>A bite on normal is 40 air. In the Kittiwake that is {b[0][5]} seconds of thinking. So stopping for three seconds to be sure is nearly always a good bargain.</p>
<p>On hard the clock is half as fast again, and a bite is 60.</p>"""),
        ("habits", "What a habit is worth", f"Fifteen ways to dive, over {total:,} dives", f"""<p>The diver in the first row knows the whole ship, looks before nine swims in ten and takes about half a second to think over each turn. Each row below changes one thing. Everyone here dives on normal, {MANY} times in each wreck.</p>
<div class="wide">{table(NAMES, [("Knows her, looks, quick", everyone("base")), ("Thinks for one second", everyone("one second a turn")), ("Two seconds", everyone("two seconds a turn")), ("Three seconds", everyone("three seconds a turn")), ("Looks before half the swims", everyone("looks half the time")), ("Never looks", everyone("never looks")),
        ("Leaves the harpoon, tank or knife", everyone("leaves the tool")), ("Never puts the lamp out", everyone("keeps the lamp lit")), ("Knows half of the ship", everyone("knows half of her")), ("Has never seen her", everyone("never seen her")), ("Never seen her, two seconds", everyone("never seen her, two seconds a turn"))])}</div>
<p>Differences of ten or less may be luck. The lamp has a row of its own only for the wrecks that are dark somewhere.</p>
<ul class="try"><li><b>Knowing the ship is worth the most.</b> On a first dive in the Kittiwake {got} in 100 found the chest, and {round(first["home"])} came home.</li>
<li><b>Looking matters where something hunts you.</b> In the Plenty and the Dulcie May it hardly does, on normal.</li>
<li><b>The harpoon pays for itself.</b> Without it the Kittiwake goes from {home("base", KIT)} to {home("leaves the tool", KIT)}, and the Evensong from {home("base", EVEN)} to {home("leaves the tool", EVEN)}. The knife can stay where it is in the Dulcie May and the last wreck, if you know a way round the kelp.</li></ul>
<h3>On the other levels</h3>
<div class="wide">{table(NAMES, [("Easy: knows her, looks, quick", everyone("base", 0)), ("Easy: two seconds", everyone("two seconds a turn", 0)), ("Easy: has never seen her", everyone("never seen her", 0)), ("Hard: knows her, looks, quick", everyone("base", 2)), ("Hard: two seconds", everyone("two seconds a turn", 2)), ("Hard: has never seen her", everyone("never seen her", 2))])}</div>"""),
        ("try", "Eight things to try", "One at a time", f"""<p>Take one into your next dive and leave the rest.</p>
<ol class="try">
<li><b>Go down once only to look.</b> Forget the salvage. Find the ladder, then the way from it to the salvage. Swim back to the hatch with air to spare and climb out. The squares you swam are on your map for the next dive.</li>
<li><b>Do your thinking on the title screen.</b> The clock is not running there.</li>
<li><b>Take the harpoon in the Kittiwake and the Evensong.</b> It is nine squares from the hatch in the one and eleven in the other.</li>
<li><b>Wait for the eel.</b> It is quiet, then you see its eyes, then it is out. Cross when it has gone in.</li>
<li><b>Put the lamp out when you see a light that is not yours.</b> Turning it off or on is not a turn, and costs nothing but time.</li>
<li><b>Near a sleeper: step, wait, step.</b> Four waits are 4 air. Waking them can cost you 40.</li>
<li><b>Look at your air when you take the salvage.</b> You need twice the squares home, and something for the clock. In the Kittiwake that is 80 and about 20 more if you are quick.</li>
<li><b>When the salvage is out of reach, turn for the hatch.</b> Climb out and you keep the map. If the hatch is out of reach too, you keep nothing by saving air: swim where you have not been, and remember it.</li></ol>
<h3>Then look at your own</h3>
<p>If a dive runs out of air, its log is lost, and so are the squares that were new on it. What you mapped on the dives before is still there. Coming up early with a little more of the map is never a wasted dive.</p>"""),
        ("ships", "The six ships", "Both decks of every one. This gives everything away", f"""<p><b>This gives everything away.</b> The red ladder is the hatch. h is the harpoon, t the tank, k the knife and $ the salvage. J is where the jellyfish drifts and E the eel’s hole. A blue square is the shark’s or the hunter’s water, or where a sea lion roams.</p>{ship(KIT)}{ship(WICK)}"""),
        ("ships2", "", "", f"<p>w is a square where weed can grow.</p>{ship(PLENTY)}{ship(EVEN)}"),
        ("ships3", "", "", f"<p>Z is a sleeping sea lion and w is kelp. In the last wreck x is a doorway, l is Calder’s lamp and s her slate.</p>{ship(DULCIE)}{ship(LAST)}"),
    ]


SHIPS = ["Twenty swims to the ladder and twenty more to the chest. The eel’s hole is the only way into the shark’s water, where the chest is.",
         "The tank is nine squares from the hatch, round the corner. The hunter’s water has one way in, on its near side, and no eel to guard it.",
         "Weed can grow on sixteen squares. The knife is always reached without any in the way. The eel’s hole is on the only way to the bell.",
         "The ladder is eight squares from the hatch. The current runs from east to west, so swim east in a lull. The eel guards the only way to the strongbox.",
         "The chest is 22 squares from the hatch. One sleeper lies on the main deck and two more are marked in the hold. The third in the hold sleeps in the blue, and that is the one that gets up. The eel’s hole is right above the chest.",
         "Every x on the main deck comes out at another x, and never the same way twice. In the hold they sometimes do."]


def ships():
    """What the drawing needs for the plans: each maze, and the marks on it."""
    out = []
    for w in V.WRECKS:
        tool = "t" if w["title"].upper() == "WICK" else "h" if w["title"].upper() in ("KITTIWAKE", "EVENSONG") else "k"
        out.append(dict(name=w["title"], maze=w["maze"], marks={"H": [tool, "took"], "$": ["$", "prize"], "J": ["J", "bad"], "E": ["E", "bad"], "Z": ["Z", "bad"], "o": ["", "water"], "L": ["", "water"], "w": ["w", "weed"], "k": ["w", "weed"], "x": ["x", "door"], "C": ["l", "took"], "N": ["s", "took"]}))
    return out


def facts():
    """The numbers the words give that are not read from the study as they are written. A failed line means the words want changing."""
    D, t = DIVES, [CHANGES[n]["out"] for n in range(8)]
    leg = lambda w, k: [g[k] for g in LEGS[w]["legs"]]                       # noqa: E731
    count = lambda n, k: D[n]["counts"].get(k, 0)                             # noqa: E731
    # the rules
    assert V.TANK_AIR == (128, 112, 96) and [LEGS[w]["open"] for w in range(6)] == [102, 105, 104, 109, 99, 102]
    # the shortest ways the words give
    assert leg(KIT, "tool") == [9] and leg(KIT, "tool_hold") == [23] and leg(KIT, "home") == [40] and leg(KIT, "hold") == [20] and leg(KIT, "hold_chest") == [20]
    assert leg(WICK, "tool") == [9] and leg(EVEN, "hold") == [8] and leg(EVEN, "tool") == [11] and leg(DULCIE, "chest") == [22] and LEGS[LAST]["legs"][D[7]["wiring"]]["tool"] <= 10
    # the dives
    assert [d["home"] for d in D] == [1, 0, 1, 1, 0, 1, 1, 0] and [d["air"] for d in D] == [3, 0, 19, 3, 0, 18, 18, 0] and [d["level"] for d in D] == [0, 1, 1, 2, 1, 1, 1, 2] and D[6]["depth_m"] == 60 and D[7]["depth_m"] == 80
    assert D[2]["lamp"] == 3 and count(3, "cut weed") == 3 and count(3, "waits") == 2 and D[3]["current"] and count(5, "woke them") == 4 and count(6, "led elsewhere") == 6 == count(7, "led elsewhere") and D[6]["trail"] == 3 and len(D[4]["swum"]) == 82
    assert not any(8 <= x < 12 for n in (3, 6, 7) for x in D[n]["turns"]) and not count(6, "the shark saw you")
    # what the words make of the study
    for n in (1, 4, 7):
        assert gone(n)["best"] == 0 and gone(n)["air"] > 0
    assert gone(1)["t"] == 74 and t[4]["looks every time"]["home"] == t[4]["quick"]["home"] == t[7]["as it was"]["home"] == 0
    assert all(p["best"] == 100 for n in (0, 2, 5) for p in points(n)[:-1]) and gone(4)["t"] == 43 and gone(7)["t"] == 51 and at(3, 60, "air") == 125 and at(3, 60, "best") <= 25
    assert 5 <= at(2, 65) <= 15 and t[3]["as it was"]["home"] < 10
    assert home("base", PLENTY) - home("never looks", PLENTY) < 10 and home("base", DULCIE) - home("never looks", DULCIE) < 10 and home("base", DULCIE) - home("leaves the tool", DULCIE) < 5 and home("leaves the tool", LAST) >= 90
