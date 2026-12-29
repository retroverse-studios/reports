"""The words of the book Eight Realms, and the checks that they are true. tools/eightrealms.py puts it together."""
import collections
import functools
import json
import os
import pickle

import realm_study as S
from realm_study import M, LOOK, CLAIM, FARM, MINE, FORT, ATTACK, PASS

read = lambda name: json.load(open(os.path.join(S.BUILD, name)))           # noqa: E731
GAMES = [f for _, f in read("realms.json")["samples"]]
LINKS = [link for link, _ in read("realms.json")["samples"]]
MORE = [f for _, f in read("realms.json")["more"]]
CHANCES, CHANGES, HABITS, FACED = read("realm-chances.json"), read("realm-changes.json"), read("realm-habits.json"), read("realm-rivals.json")
RED, BLUE = 1, 2
PER = HABITS["no habit"]["games"]
CORNER = "a fort across the corner from the home, when the rival is 4 squares off"
WALK = "walks to the rival's home once it has 25 gold"


def sq(name):
    return "ABCDEFGH".index(name[0]), int(name[1]) - 1


@functools.lru_cache(None)
def moments(n):
    return S.moments((GAMES[n]["number"], GAMES[n]["level"], LINKS[n]))


def at(n, turn, player=RED):
    """The game as the player's turn began."""
    return pickle.loads(moments(n)[turn, player])[0]


@functools.lru_cache(None)
def log(n):
    """What ended each turn, {(turn, player): (what, square)}. A look is not an end."""
    g = S.report.unpack(LINKS[n])[0]
    return {(t, p): (m[0], M.square_name(*m[1:]) if m[0] != PASS else None) for t, p, m in g.log if m[0] != LOOK}


def did(n, player, what, a=1, b=40):
    """The turns between a and b that a player ended so."""
    return [t for (t, p), (w, _) in log(n).items() if p == player and w == what and a <= t <= b]


def cost(n, turn, player, what, name):
    return sum(at(n, turn, player).cost(player, (what, *sq(name))))


def held(n, turn, player=RED):
    g = at(n, turn, player)
    return g.count(RED), g.count(BLUE)


def mines(n, turn, player):
    g = at(n, turn, RED)
    return S.built(g, player, M.MINE)


def odds(n, turn):
    return round(100 * dict(map(tuple, CHANCES[str(n)]["line"]))[turn])


def decided(n):
    """The turn from which the winner never again had less than 75 chances in 100. The last, if there was none."""
    line = [(t, v if GAMES[n]["winner"] == 0 else 1 - v) for t, v in CHANCES[str(n)]["line"]]
    return next((t for i, (t, _) in enumerate(line) if all(v >= .75 for _, v in line[i:])), GAMES[n]["turn"])


def change(name):
    c = CHANGES[name]
    return round(100 * c["was"]), round(100 * c["now"])


def worth(habit):
    return round(HABITS[habit]["all"])


def facts():
    """What the words below say, held to the games. A line that fails is a sentence to write again."""
    g = GAMES
    assert [f["winner"] for f in g] == [1, 0, 0, 0, 1, 1, 0, 0] and [f["turn"] for f in g] == [18, 35, 40, 40, 26, 40, 40, 40]
    # 1. a race
    a = at(0, 15)
    assert held(0, 15) == (10, 10) and a.gold == {1: 38, 2: 38} and [log(0)[t, BLUE] for t in (15, 16, 17)] == [(CLAIM, "D6"), (CLAIM, "C6"), (CLAIM, "B6")]
    assert [log(0)[t, RED] for t in (15, 16, 17)] == [(CLAIM, "A1"), (MINE, "A1"), (FARM, "D1")] and at(0, 18).gold[1] == 48 and cost(0, 18, BLUE, ATTACK, "A6") == 25 and cost(0, 15, RED, ATTACK, "H1") == 24
    assert change("red walks to the other home") == (0, 100) and change("red shuts its own door") == (0, 0)
    # 2. rich and small
    assert all(1.75 <= b / a <= 2.3 for a, b in (held(1, t) for t in range(18, 34))) and held(1, 32) == (13, 27) and held(1, 35) == (16, 27)
    a = at(1, 32)
    assert (a.food[1], a.gold[1], a.food[2], a.gold[2]) == (99, 64, 2, 5) and log(1)[30, BLUE] == (FORT, "G1") and cost(1, 34, RED, ATTACK, "G1") == 23 and at(1, 34).gold[1] == 84 and cost(1, 35, RED, ATTACK, "H1") == 26
    assert log(1)[31, BLUE] == (CLAIM, "E2") and log(1)[33, RED] == (CLAIM, "F1") and a.building[0][6] == M.FORT and at(1, 30).income(BLUE) == (6, 4) and max(odds(1, t) for t in range(1, 27)) < 60 and a.count(BLUE) // 3 == 9
    # 3. twenty-six gold
    a = at(2, 30)
    assert a.gold[1] == 26 == cost(2, 30, RED, ATTACK, "H1") and (ATTACK, *sq("H1")) in a.moves(RED) and log(2)[30, RED] == (ATTACK, "A4") and cost(2, 30, RED, ATTACK, "A4") == 12 and did(2, RED, PASS) == [1, 8, 32, 35, 39]
    assert [log(2)[t, RED] for t in (36, 37, 38)] == [(CLAIM, "A1"), (CLAIM, "A2"), (ATTACK, "H2")] and cost(2, 38, RED, ATTACK, "H2") == 16 and odds(2, 31) < 20 and at(2, 1).food[1] == 3 and max(odds(2, t) for t in range(1, 29)) < 25
    # 4. the last move
    a = at(3, 40, BLUE)
    assert held(3, 40) == (20, 20) and (a.food, a.gold) == ({1: 99, 2: 95}, {1: 7, 2: 14}) and log(3)[40, BLUE] == (MINE, "C2") and cost(3, 40, BLUE, MINE, "C2") == 9
    ends = collections.defaultdict(list)
    for m in a.moves(BLUE):
        if m[0] != LOOK:
            b = at(3, 40, BLUE)
            b.play(m)
            ends[b.winner].append(m[0])
    assert len(ends[RED]) == 48 and set(ends[RED]) == {FARM, MINE, FORT} and len(ends[BLUE]) == 11 and set(ends[BLUE]) == {CLAIM, ATTACK, PASS} and set(ends) == {RED, BLUE}
    assert [m[0] for m in at(3, 40, RED).moves(RED) if m[0] != LOOK] == [PASS] and held(3, 18) == (12, 9) and change("blue does nothing at the end") == (100, 0)
    # 5. two doors
    a = at(4, 15)
    assert a.gold[1] == 33 and cost(4, 15, RED, ATTACK, "H1") == 25 and (ATTACK, *sq("H1")) in a.moves(RED) and a.owner[1][7] == RED and log(4)[15, RED] == (CLAIM, "G2") and log(4)[15, BLUE] == (ATTACK, "H2") and log(4)[16, BLUE] == (FORT, "H2")
    assert log(4)[3, RED] == (MINE, "A5") and log(4)[5, RED] == (FARM, "B6") and log(4)[20, BLUE] == (ATTACK, "A5") and log(4)[21, BLUE] == (CLAIM, "B5") and log(4)[26, BLUE] == (ATTACK, "A6") and odds(4, 14) > 90 and odds(4, 16) == 0 and g[4]["squares"][-1][0] > g[4]["squares"][-1][1]
    assert change("red takes the home early") == (0, 100) and change("red puts a fort across the corner")[1] >= 90 and S.corner(a, RED) == sq("B5")
    # 6. no mines
    assert did(5, RED, PASS) == [3, 10, 12, 13, 22, 28, 29, 36, 37] and did(5, RED, MINE)[0] == 23 and did(5, BLUE, MINE)[0] == 4 and held(5, 10) == (6, 7) and held(5, 20) == (10, 11) and (mines(5, 20, RED), mines(5, 20, BLUE)) == (0, 5) and mines(5, 10, RED) == 0
    assert max(v for _, v in CHANCES["5"]["line"]) <= .01 and at(5, 20).income(RED)[1] == 2 and at(5, 20).income(BLUE)[1] == 11 and at(5, 20).gold[2] == 57 and change("red uses every turn") == (0, 0)
    # 7. to and fro
    assert held(6, 21) == (12, 16) and (at(6, 21).gold[1], at(6, 21).gold[2]) == (51, 0) and min(odds(6, t) for t in range(1, 41)) >= 60 and did(6, BLUE, PASS) == [31, 32, 36, 39] and log(6)[2, BLUE] == (FORT, "G1") and did(6, BLUE, FORT) == [2]
    assert [log(6)[t, RED] for t in (31, 32, 34)] == [(ATTACK, "F3"), (ATTACK, "G5"), (ATTACK, "A5")] and at(6, 31).gold[1] == 26 and (at(6, 21).income(RED)[1], at(6, 21).income(BLUE)[1]) == (6, 4) and held(6, 31) == (19, 20)
    # 8. the empty half
    assert held(7, 21) == (10, 15) and odds(7, 21) >= 95 and [log(7)[t, BLUE] for t in did(7, BLUE, ATTACK, 13, 20)] == [(ATTACK, k) for k in ("C2", "C1", "B2", "A2", "A3", "A1")] and log(7)[15, BLUE][1] == "B2"
    assert len(did(7, RED, CLAIM, 21)) == 13 and len(did(7, BLUE, CLAIM, 21)) == 4 and at(7, 24).food[2] == 99 and cost(7, 15, BLUE, CLAIM, "C3") == 5 and at(7, 15, BLUE).food[2] == 62 and GAMES[7]["squares"][-1] == [25, 17]
    assert held(7, 24) == (12, 16) and sum(at(7, 24).owner[y][x] == 0 and at(7, 24).land[y][x] != M.WATER for y in range(3, 6) for x in range(2, 8)) == 12
    # the habits
    assert abs(worth("no habit") - 50) <= 1 and worth("no mines") <= 12 and worth("forts all along the border") <= 12 and worth("lets one turn in ten go by") < 32 and worth("mines before farms") > 60 and 46 <= worth("no more than 4 farms") <= 54
    assert worth(WALK) > 54 and worth(CORNER) > worth("a fort by the home by turn 5") + 5 and worth("mines first, a corner fort") >= 68 and worth("mines first, 2 farms, 10 gold back") >= 68
    assert FACED["no habit"]["easy"] > 65 and FACED["mines first, 2 farms, 10 gold back"]["normal"] > FACED["no habit"]["normal"] + 20 and max(FACED[h]["hard"] for h in FACED) == FACED["mines first, a corner fort"]["hard"]


def board(n, turn, player, ring, words, after=False):
    return dict(turn=turn, player=player - 1, after=after, ring=[8 * sq(k)[1] + sq(k)[0] for k in ring], words=words)


def what(name, words, blue=False):
    was, now = change(name)
    return dict(words=words, was=100 - was if blue else was, now=100 - now if blue else now)


def chapters():
    g = GAMES
    told = [
        ("The home left open", "A race to two open doors",
         "After fourteen turns each realm has 10 squares, and 38 gold to start the next. The rest takes four turns.",
         [board(0, 15, RED, ["E1", "F1", "G1"], "Red to move. Three claims, ringed, reach the square beside blue’s home."),
          board(0, 17, BLUE, ["D6", "C6", "B6"], "Blue has made its own three claims, ringed, and stands beside red’s home.", True)],
         [("Two open doors", "Neither home had a fort near it. Red was three claims from blue’s home along the top, and blue was three claims from red’s along the bottom. Each had the gold. Whoever set off first would arrive first, and it was red’s move."),
          ("What red did instead", "Red claimed A1, in its own corner, built a mine on it, and then a farm on D1. Blue spent the same three turns on D6, C6 and B6, and took the home for 25 gold. Red lost with 48 gold in its store."),
          ("Too late to shut the door", "The second change below has red claim B6 itself on turn 15 and put a fort there. It lost every time. Blue had enough gold to take the fort and then the home.")],
         [what("red walks to the other home", "On turn 15 red sets off along the top. Its chance of winning:"),
          what("red shuts its own door", "On turn 15 red goes for B6 and a fort instead. Its chance of winning:")],
         "Once you have the gold for the rival’s home, count the claims between you and it. Then count theirs."),
        ("Behind, and then the home", "The bigger realm loses",
         "From turn 18 on, blue holds about twice as many squares as red. Red wins on turn 35.",
         [board(1, 32, RED, ["F1"], "Red has come along the top. One empty square, ringed, lies between it and the fort at G1."),
          board(1, 34, RED, ["G1", "H1"], "Red has taken the fort at G1. The home, H1, is next.", True)],
         [("Full stores and empty ones", "On turn 32 red had 99 food and 64 gold. Blue had 2 food and 5 gold. Every price goes up by one for each three squares a realm holds, so blue’s 27 squares put 9 on everything it bought. It was too big to buy much."),
          ("A fort can be bought", "Blue built a fort at G1 on turn 30. No home can be taken while a fort of its own stands beside it. But the fort itself has a price, and it was 23 gold. Red had 84. The home cost 26 more, a turn later."),
          ("The square nobody closed", "F1 stayed empty until red claimed it on turn 33. On turn 31 blue could have had it for the price of a claim, and it claimed E2 instead.")],
         [what("blue shuts the road at F1", "On turn 31 blue claims F1. Blue’s chance of winning:", True),
          what("red goes back for A5", "On turn 33 red takes back A5, a square it had lost, and leaves F1. Red’s chance of winning:")],
         "Squares are counted on turn 40. Until then, look at the stores, and at the road to each home."),
        ("One square in it", "The move worth the game",
         "Red wins by one square after forty turns. It could have won on turn 30.",
         [board(2, 30, RED, ["H1"], "Red stands at G1 with 26 gold. The home, ringed, costs 26."),
          board(2, 38, RED, ["A1", "A2", "H2"], "Two empty corner squares claimed, and H2 taken. All three are ringed.", True)],
         [("Twenty-six gold", f"On turn 30 red had 26 gold, and blue’s home cost 26. There was no fort beside it. Red spent 12 of the gold on taking back A4, on the other side of the land. By its next turn its chance was {odds(2, 31)} in 100."),
          ("Five turns let go", "Red did nothing on turns 1, 8, 32, 35 and 39. On the first of those it had 3 food, and a claim cost 2. The second change below is the same player with nothing overlooked."),
          ("The squares left till last", "A1 and A2 lay empty in red’s own corner until turn 36. They count the same as any others. With them and H2, which cost 16 gold, red went ahead on turn 38.")],
         [what("red takes the home", "On turn 30 red takes the home. Its chance of winning:"),
          what("red misses nothing", "From turn 1 red overlooks nothing it could do. Its chance of winning:")],
         "Before every move ask one question first: can I take the home?"),
        ("Level, and a fuller store", "The last move",
         "Twenty squares each after forty turns, so the stores are counted. Red has 106 and blue 100.",
         [board(3, 18, RED, [], "Red is ahead, 12 squares to 9. It does not last."),
          board(3, 40, BLUE, ["C2"], "The end. Blue’s last move was the mine at C2, ringed.", True)],
         [("Fifty-nine ways to end it", "Before blue’s last move it had 95 food and 14 gold, 109 in all, and red had 106. There were 59 things blue could do. The 48 that built something lost the game. The other 11 won it, and one of those was to do nothing."),
          ("A mine pays from the next turn", "The mine cost 9 gold, and there was no next turn. On a hill a mine brings 2 gold a turn, so at that price it needs five turns to pay for itself. Anywhere else it brings 1 and needs nine."),
          ("Red’s last turn", "Red had 99 food and nothing it could do. No empty square touched its realm, and it had too little gold to take one. Keep an empty square beside you for the end.")],
         [what("blue does nothing at the end", "Blue does nothing with its last turn. Blue’s chance of winning:", True)],
         "On your last turn, claim or attack. If you can do neither, do nothing."),
        ("The chance not taken", "A fort across the corner",
         f"On turn 14 red’s chance is {odds(4, 14)} in 100. On turn 16 it is nothing.",
         [board(4, 15, RED, ["H1"], "Red holds H2, beside blue’s home, ringed. It has 33 gold, and the home costs 25."),
          board(4, 20, BLUE, ["A5", "B5"], "Blue has come round the other side and taken A5. B5 is still empty. Both are ringed.", True)],
         [("Thirty-three gold", "Red claimed G2 on turn 15, when it could have taken the home. Blue took H2 back in the same turn, and a turn later there was a fort on it."),
          ("One fort, two doors", "A home has two squares beside it. Red’s are A5 and B6, and it had built a mine on one and a farm on the other. A fort needs a bare square, so there was no place for one. But B5 touches both. While a fort stands there, neither can be taken, and nobody can reach the home. B5 was empty until blue claimed it on turn 21."),
          ("More squares, and no home", "Red held 21 squares to 15 when its home fell. They did not count.")],
         [what("red takes the home early", "On turn 15 red takes the home. Its chance of winning:"),
          what("red puts a fort across the corner", "The chance has gone. On turn 16 red claims B5, and then puts a fort on it. Its chance of winning:")],
         "The square across the corner from your home touches both its doors. One fort there guards the two."),
        ("Idle hands", "Busy with the wrong things",
         "Red is a program with no plan. It makes any move it sees, and from no turn did it win more than 1 game in 100.",
         [board(5, 10, RED, [], "Six squares to seven. Red has a fort and two farms, and no mine."),
          board(5, 20, RED, [], "Ten squares to eleven, and it looks close. Blue has five mines. Red has none.")],
         [("It was not the idle turns", "Red let nine turns go by, and the report says so. The first change below is the same player using every one of them. It still never won."),
          ("No gold", "Blue built its first mine on turn 4, and red on turn 23. By turn 20 blue took in 11 gold a turn and red 2, which is what a home brings without any help. Blue had 57 gold in its store by then."),
          ("How long there was", "The other changes give red a plan: a steady player takes over its realm as it stands. On turn 10 that was enough. On turn 20 it was too late, with the score at 10 to 11.")],
         [what("red uses every turn", "From turn 1 red lets no turn go by. Its chance of winning:"),
          what("red plays to a plan, from 10", "From turn 10 red plays to a plan. Its chance of winning:"),
          what("red plays to a plan, from 20", "From turn 20 red plays to a plan. Its chance of winning:")],
         "Count your mines on turn 10. If there are none, that is where the next gold goes."),
        ("Two players, to and fro", "Turns let go",
         f"The lead changes hands six times. Red’s chance is never below {min(odds(6, t) for t in range(1, 41))} in 100.",
         [board(6, 21, RED, [], "Blue is ahead, 16 squares to 12. It has no gold, and red has 51."),
          board(6, 31, RED, ["F3", "G5", "A5"], "Blue is ahead by one. The ringed squares are the three red takes in its next four turns.")],
         [("Why the leader was losing", "On turn 21 blue had four squares more than red and an empty store. Red took in 6 gold a turn to blue’s 4. Gold is what takes a square from someone, and red took 11."),
          ("Four turns", "Blue let turns 31, 32, 36 and 39 go by, in the ten turns that settled the game. Used from turn 31 on, they help. Used all game, they turn it round."),
          ("A fort on turn 2", "Blue’s second move was a fort beside its home. The home was never in danger, and those were the first gold and the second turn of a realm of two squares.")],
         [what("blue misses nothing", "From turn 1 blue overlooks nothing it could do. Blue’s chance of winning:", True),
          what("blue misses nothing, from 31", "The same, but only from turn 31. Blue’s chance of winning:", True),
          what("blue claims before its fort", "On turn 2 blue claims G2 and leaves the fort. Blue’s chance of winning:", True)],
         "Squares are the score. Gold is what changes the score."),
        ("Behind at half time", "The empty half",
         f"On turn 21 blue is ahead by 15 squares to 10, and red’s chance is {odds(7, 21)} in 100.",
         [board(7, 15, BLUE, ["C3"], "Blue to move. C3, ringed, is its way into the middle of the land."),
          board(7, 24, RED, [], "Blue has red’s corner. Red is out in the middle, and 12 squares below row 3 are empty.")],
         [("A fight in a corner", "Between turns 13 and 20 blue took six squares by force: C2, C1, B2, A2, A3 and A1. Each cost gold, and behind them there was only the edge of the land."),
          ("The way out", "Red could not hold its corner, so it left. It claimed its way along rows 4 and 5, and food was all that cost. On turn 15 blue could have gone the same way, through C3, for 5 food. It had 62."),
          ("Room", "From turn 21 on red claimed 13 squares and blue four. Blue had 99 food by then, the most a store can hold, and it left the empty half to red.")],
         [what("blue shuts the middle", "On turn 15 blue claims C3 and leaves B2 alone. Blue’s chance of winning:", True)],
         "Food takes empty land, and gold takes land that is held. Go to the empty land first."),
    ]
    out = []
    for n, (title, about, how, boards, parts, whats, last) in enumerate(told):
        f = g[n]
        assert title == S.R.SAMPLES[n][0]
        who = "Two players" if not f["level"] else "One player against " + ("", "an easy", "a normal", "a hard")[f["level"]] + " rival"
        end = f["squares"][-1]
        score = f"took the home on turn {f['turn']}" if f["how"] == "home taken" else f"won on the stores, {f['turn']} turns" if f["how"] == "stores counted" else f"won, {max(end)} squares to {min(end)}"
        place = f"{S.R.NAMES[f['land']]}. {who}, {'with no fog' if f['clear'] else 'in fog'}. {('Red', 'Blue')[f['winner']]} {score}."
        out.append(dict(title=title, about=about, place=place, how=how, boards=boards, parts=parts, whats=whats, last=last, link=LINKS[n], decided=decided(n), high=f["winner"] == 1, chance=CHANCES[str(n)]["line"],
                        say=f"Squares held by each realm, turn by turn, ending {end[0]} to {end[1]}. Under it, red’s chance of winning as each turn began: " + ", ".join(str(odds(n, t)) for t, _ in CHANCES[str(n)]["line"]) + " in 100."))
    return out


def introduction():
    return f"""<p>The report card at the end of <i>Stake &amp; Claim</i> tells you who won, and one thing to try next time. This book looks at eight games more closely. When was each one really won? And which move did it?</p>
<h3>Whose games these are</h3>
<p>Programs played both realms, by the game’s own rules, and no person’s game is here. Red overlooks things now and then, as a person does. Blue is the cartridge’s own rival, except in the game of two players. Each game has a report too, on <a href="https://reports.retroverse.studio/stake-and-claim/samples.html">the report page</a>, where you can play it again move by move. The report calls the players you and the rival. Here they are always Red and Blue, and Red goes first.</p>
<h3>How the book knows</h3>
<p>A program went back to the start of every turn and let the same two players finish the game from there, {CHANCES['0']['runs']} times over, with the luck new each time. If red won 80 in 100 of those, red’s chance on that turn was 80.</p>
<p>Then one thing was changed, and the game was finished {CHANGES['red takes the home']['runs']} times more. That is how a chapter can say what one move cost. These chances belong to those players. Yours will be different, and the reasons should still hold. A gap of ten or less may only be luck.</p>
<h3>How to read the charts</h3>
<p><b>The upper lines</b> are the squares each realm holds. The dashed mark is the turn the report picks out as the one that settled it.</p>
<p><b>The lower line</b> is red’s chance of winning from that turn. At the top red cannot lose, at the bottom it cannot win, and the dotted line in the middle is an even game. The black mark is where the game was as good as won: from there on, the winner never had less than 75 chances in 100.</p>
<p><b>The maps</b> show the whole land, fog or no fog, with the game’s own pictures for a farm, a mine, a fort and a home. A square’s name is its letter and its number: red’s home is A6 and blue’s is H1. A pale ring is a square the words talk about.</p>
<h3>How to use it</h3>
<p>Play a few games first. Then read a chapter, take one idea from it, and try that idea alone in your next game. The last pages have what each habit is worth, which ones beat the computer, and a list to pick from.</p>"""


def bars(rows, get=worth):
    out = ""
    for words, habit in rows:
        v = round(get(habit))
        side = f"left:{min(v, 50)}%;width:{max(.6, abs(v - 50))}%"
        out += f'<li class="{"good" if v > 54 else "bad" if v < 46 else ""}"><span>{words}</span><span class="track"><i style="{side}"></i></span><b>{v}</b></li>'
    return f'<ul class="worth">{out}</ul>'


def study(turned):
    """The pages after the games: (id, title, a line for the contents, the page). turned is the turn each report picks out."""
    ends = collections.Counter(f["how"] for f in GAMES + MORE)
    how = {"home taken": "The home", "squares counted": "Squares", "stores counted": "The stores"}
    rows = "".join(f'<tr><th scope="row">{S.R.SAMPLES[n][0]}</th><td>{("Red", "Blue")[f["winner"]]}</td><td>{how[f["how"]]}</td><td>{decided(n) if decided(n) > 1 else "The start"}</td><td>{turned[n]}</td></tr>' for n, f in enumerate(GAMES))
    tried = sum(1 for h in HABITS if h != "no habit" and h not in S.TOGETHER)
    level = lambda name: lambda habit: FACED[habit][name]                                               # noqa: E731
    sets = [("As it was, with no habit changed", "no habit"), ("Mines before farms", "mines before farms"), ("Mines first, two farms at most", "mines first, 2 farms"),
            ("Mines first, two farms, 10 gold kept back", "mines first, 2 farms, 10 gold back"), ("Mines first, and the corner fort", "mines first, a corner fort")]
    best = "mines first, 2 farms, 10 gold back"
    return [
        ("early", "How games are won", "When all eight were decided, and four things to look at", f"""<p>There are three ways to win: take the home, hold more squares after turn 40, or have the fuller store if the squares are level. Programs played {sum(ends.values())} games for the report page. {ends["home taken"]} ended with a home taken, {ends["squares counted"]} on squares, and {ends["stores counted"]} on the stores. So nearly half the time the squares are never counted.</p>
<table class="count won"><thead><tr><th scope="col">Game</th><th scope="col">Won by</th><th scope="col">On</th><th scope="col">As good as won, turn</th><th scope="col">The turn in the report</th></tr></thead><tbody>{rows}</tbody></table>
<h3>Four things to look at</h3>
<ol class="try"><li><b>The road to each home.</b> Count the claims from your nearest square to the rival’s home. Then count theirs to yours.</li>
<li><b>The stores.</b> A home costs about 25 gold. A realm with that much and a road is about to win, however small it is.</li>
<li><b>The two squares beside your home.</b> Is there a fort on one of them, or across the corner? If not, only distance is keeping you safe.</li>
<li><b>The empty land.</b> See who can reach it. That realm is still growing.</li></ol>
<p>Your own report has a map that plays the game again. Stop it where things went wrong and look at these four.</p>"""),
        ("habits", "What a habit is worth", f"{tried} habits, over {PER * tried:,} games", f"""<p>Two players with the same plan met on all 32 lands, and then changed sides. One of them had one habit changed. Each habit was tried with three plans, {PER:,} games in all. With nothing changed, a player wins about 50 games in 100. The number is how many the player with the habit won. The shaded band in the middle is where it may only be luck.</p>
<h3>Turns</h3>{bars([("Lets one turn in ten go by", "lets one turn in ten go by"), ("Lets one turn in five go by", "lets one turn in five go by"), ("Never looks round", "never looks round")])}
<h3>Building</h3>{bars([("Mines before farms", "mines before farms"), ("Two farms at most", "no more than 2 farms"), ("No mines at all", "no mines"), ("Farms on plain, mines on hills, and nowhere else", "farms on plain and mines on hills only"), ("Builds nothing before it has six squares", "builds nothing before 6 squares"), ("Builds nothing after turn 20", "builds nothing after turn 20")])}
<h3>Forts</h3>{bars([("Across the corner, when the rival is four squares off", CORNER), ("Beside the home by turn 5", "a fort by the home by turn 5"), ("None", "no forts"), ("All along the border", "forts all along the border")])}
<h3>Gold and force</h3>{bars([("Keeps 20 gold back", "keeps 20 gold back"), ("Walks to the rival’s home once it has 25 gold", WALK), ("Goes for the rival’s home from the start", "goes for the rival's home"), ("Never tries for the rival’s home", "gives up on the rival's home"), ("Attacks whenever it can", "attacks whenever it can"), ("Never attacks", "never attacks")])}
<p class="small">A habit is measured against a player who already does sensible things. That is why sticking to the best land gains nothing here: these players mostly do so already, and a poor mine still pays.</p>"""),
        ("rival", "Against the computer", "Which habits beat the easy, normal and hard rival", f"""<p>The last page is about two equal players. This one sends the same habits, as Red, against the cartridge’s own rival, {FACED["no habit"]["games"]} games at each level. The number is games won in 100.</p>
<h3>Easy</h3>{bars(sets, level("easy"))}
<h3>Normal</h3>{bars(sets, level("normal"))}
<h3>Hard</h3>{bars(sets, level("hard"))}
<h3>What to make of it</h3>
<p><b>Gold beats the easy and normal rivals.</b> Mines first, two farms and 10 gold always kept back took Red from {round(FACED["no habit"]["normal"])} to {round(FACED[best]["normal"])} against the normal rival, and to {round(FACED[best]["easy"])} against the easy one.</p>
<p><b>The hard rival comes for your home.</b> It saves its gold for that once it stands beside you. Against it the best of these was mines first and the corner fort, with {round(FACED["mines first, a corner fort"]["hard"])}. No habit here beats it easily.</p>"""),
        ("try", "Ten things to try", "One at a time", f"""<p>Take one into your next game and leave the rest. The numbers are games won in 100 by the player who does it, or who does not, against an equal who plays as usual.</p>
<ol class="try">
<li><b>Use every turn.</b> Letting one in ten go by won {worth("lets one turn in ten go by")}.</li>
<li><b>Build a mine before a farm.</b> It won {worth("mines before farms")}, the best single habit of all.</li>
<li><b>Stop at two farms.</b> With mines first, that won {worth("mines first, 2 farms")}. Food buys claims and nothing else.</li>
<li><b>Look round each turn.</b> A look is free and does not use up the turn.</li>
<li><b>Leave the border without forts.</b> Forts all along it won {worth("forts all along the border")}, the worst result of all.</li>
<li><b>Put one fort across the corner from your home.</b> B5 if you are Red, G2 if you are Blue. Do it when the rival is about four squares away. On some lands that square is water, and then the fort has to go beside the home.</li>
<li><b>Keep some gold back.</b> Never going under 20, once the realm is on its feet, won {worth("keeps 20 gold back")}. It pays for a home when the chance comes.</li>
<li><b>Set off with 25 gold.</b> Walking to the rival’s home once you have it won {worth(WALK)}. Going there from the first turn won {worth("goes for the rival's home")}.</li>
<li><b>Claim empty land before you fight.</b> Attacking whenever you can won {worth("attacks whenever it can")}. Never attacking won {worth("never attacks")}, so do not leave it out.</li>
<li><b>Keep a claim for turn 40.</b> A mine or a farm built on the last turn is a waste, and so is a fort.</li></ol>
<p>Two sets of habits did best. Mines first with the corner fort won {worth("mines first, a corner fort")}. Mines first, two farms at most and 10 gold always kept back won {worth(best)}, which is too close to tell apart.</p>
<h3>Then look at your own</h3>
<p>After each game choose QR CODE, and open the report on your phone. Find the turn you think it was really won, and see whether you and the report agree.</p>"""),
    ]
