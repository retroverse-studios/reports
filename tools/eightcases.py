"""Eight Cases: the simulated cases of Please Go On as a book to learn from.

    python3 tools/eightcases.py    writes the book beside Please Go On's own page, in the repo next to this one

The report page's own code draws the wheels and the lines of trust, in Chrome,
and the result is saved as a plain page: it opens with no script, and it
prints. The numbers in the words are read from build/cases.json and
build/asking.json (tools/cases.py and tools/asking.py), and facts() stops the
build if one of them is no longer true.
"""
import functools
import html
import json
import os
import subprocess
import sys
import threading

from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import serve        # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, "..", "site")
OUT = os.path.join(HERE, "..", "..", "please-go-on")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
with open(os.path.join(HERE, "..", "build", "cases.json")) as f:
    CASES = json.load(f)["samples"]
with open(os.path.join(HERE, "..", "build", "asking.json")) as f:
    STUDY = json.load(f)
BOOKS = STUDY["books"]
FAR = [BOOKS[c["book"]]["cases"][str(i)] for i, c in enumerate(CASES)]
NAMES = ["The Dark Light", "One Passenger Short", "The Night Operator", "Signs of Life"]


def said(case, q):
    """Question q of a case, as (witness, sentence)."""
    return tuple(CASES[case]["said"][q - 1][:2])


def when(case, words, w=None):
    """The questions at which these words were said, to one witness or to any."""
    return [q for q, (x, s, _) in enumerate(CASES[case]["said"], 1) if set(words.split()) <= set(s.split()) and w in (None, x)]


def facts():
    """What the chapters say, checked against the cases themselves."""
    f = FAR
    # 1. twenty-one questions for nothing, and then the boat without the lamp
    assert f[0][0] == f[0][21] == 9 and CASES[0]["asked"] == [2, 22, 10, 4] and f[0][28] == 6 and f[0][29] == 5
    assert when(0, "BOAT", 1)[-3:] == [26, 28, 34] and 22 in when(0, "BOAT", 1) and not [q for q in when(0, "LAMP") + when(0, "LIGHT") if 21 < q < 29]
    assert when(0, "WHY ASLEEP", 2) == [16, 37]
    # 2. OIL: learned at 67, first shown to Mr Fenwick at 136
    assert said(1, 67)[0] == 1 and when(1, "OIL") == [68, 111, 122, 133, 136, 143] and said(1, 136)[0] == 3 and set(f[1][67:136]) == {5}
    assert sum(w == 3 and 67 < q < 136 for q, (w, _, _) in enumerate(CASES[1]["said"], 1)) == 17 and not when(1, "LOGBOOK", 3) and len(CASES[1]["said"]) == 148
    # 3. nine of ten bring it nearer
    assert f[2] == [9, 8, 7, 6, 5, 4, 3, 2, 1, 1, 0] and said(2, 9) == (0, "WHO LIT")
    # 4. the truth at 27, the whole of it at 35, and nobody asked Pip
    assert f[3][26] == 2 and set(f[3][27:35]) == {1} and f[3][35] == 0 and CASES[3]["asked"][3] == 0 and said(3, 15)[0] == said(3, 16)[0] == 2
    # 5. LIST: refused at 9 and 14, and the answer was there from 26
    assert when(4, "LIST", 2) == [9, 14, 41, 48] and said(4, 26) == (2, "WHO SAW THE DOCK") and set(f[4][14:41]) == {6} and f[4][45] == 2
    # 6. the right questions too soon
    assert when(5, "EXAMS SORRY", 2) == [25, 53] and when(5, "FIVE SORRY", 2) == [33, 55] and f[5][0] == f[5][15] == 8 and set(f[5][55:67]) == {1}
    # 7. one sentence, four times
    assert when(6, "HAL KEPT RUTH PINNED") == [2, 19, 20, 31] and len(when(6, "SORRY", 2)) == 6
    # 8. warm first, the ship's three, and the lie before the key
    assert when(7, ":HEART:", 1)[:3] == [4, 6, 11] and when(7, ":KEY:", 3) == [24] and when(7, ":FLAME:", 3)[0] == 19 and CASES[7]["asked"][0] == 0 and f[7][11] == f[7][18] == 3
    assert [b["trust"][0] for b in BOOKS] == [2, 2, 2, 1] and STUDY["runs"] == 250


def chapters():
    """For each case: its name, how it was asked, the marks on its chart, what it teaches in parts, one exchange to look at, and the lesson."""
    return [
        ("A steady evening on Gannet Rock",
         "They stay with Tom Pardoe, who knows the most and says the least. Of the 38 questions, 22 go to him.",
         [(1, 21, "21 questions, no nearer")], [(29, "Tom talks about the lamp")],
         [("One step forward, one step back", "After 21 questions this case is as far from closed as it was at the start. Tom likes to be asked about the boat. He closes up when somebody mentions the lamp or the light. These questions take the two in turn: boat, light, boat, lamp. What one gains, the next one loses."),
          ("Then the boat, three times", "From question 22 to question 28 the boat comes up three times, and the lamp not once. At question 29 the lamp can be mentioned at last, and he says he took the watch and filled the oil. Every step after that comes quickly: nine more questions, and the case is closed."),
          ("The same two words", "WHY ASLEEP? is asked twice. At question 16 Nell sleeps like a stone. At question 37 she tells the truth. She has let something slip in between, and she knows it.")],
         [16, 37], "Find out what a witness likes to talk about, before you ask what you came to ask."),
        ("The same case, asked every way there is",
         "They go round and round all four, and try nearly everything. It takes 148 questions, and it finds 17 of the 21 words.",
         [(68, 135, "68 questions, no nearer")], [(67, "Tom says OIL"), (136, "Mr Fenwick hears it")],
         [("One word, kept from one man", "At question 67 Tom says he filled the oil. The oil is then mentioned to Abel, to Tom, to Nell and to Abel again. Mr Fenwick keeps the oil ledger, and nobody mentions it to him until question 136. He had been asked 17 other things while the word was waiting. Twelve questions after he hears it, the case is closed."),
          ("Another word he never heard", "Nell says LOGBOOK at question 36. It goes back to her and to Abel, and never to Mr Fenwick. He would have opened it, and there is a second road through this case that begins there."),
          ("What the long way gives you", "This case saw more of Gannet Rock than the other two. It met the weather, the logbook and Tom's home. If you want every word in the book, this is the way to go about it.")],
         [122, 136], "A new word is a question for everybody. Take it to all four before you go on."),
        ("Straight to the point",
         "Ten questions, where nine is the fewest there can be. The answers to nearly all of them bring the end one sentence nearer.",
         [], [(3, "OIL"), (5, "MISSING"), (6, "SLEPT")],
         [("Two questions about a boat", "They look like small talk. They are the reason Tom answers the third question, about the lamp. Without them he would have said very little."),
          ("The next question is in the last answer", "Tom says OIL, and it is taken to Mr Fenwick. Mr Fenwick says MISSING, and it is taken to Tom. Tom says SLEPT, and it is taken to Nell. Each word is learned from one of them and used on another."),
          ("What it did not hear", "This case ends with 11 of the 21 words still in the drawer, and Abel Rusk was asked nothing until the ninth question. The second case in this book asked him 26 things.")],
         [5, 6], "Listen for the new word in the answer, and think who else would know about it."),
        ("The purser puts down his pen",
         "They ask the grown-ups. The purser gets 15 questions, Mrs Vance 14, the steward six and the child none.",
         [(28, 34, "one sentence short")], [(16, "Danny: cabin fourteen"), (27, "Mrs Vance tells")],
         [("The dock, and then the list", "Danny Shore is asked about the list at question 15, and says he carries trays. At question 16 the sentence is DOCK LIST, and he tells. He likes to hear about the dock. The kind word and the question can go in the same sentence, and the kind word counts first."),
          ("Everything known, and nothing closed", "Mrs Vance tells the truth at question 27. The next seven questions pick at it a piece at a time: who wore it, where was Pip, who saw the ship. None of them can end the case. It ends when one sentence says who it was, that he lives, that he hid, and what he wore."),
          ("Nobody asked Pip", "It cost nothing this time. The shortest way through this case is eight questions, and none of them has to go to her. But two of the words in it, MONEY and VEIL, come from Pip and from nobody else.")],
         [30, 35], "When you think you know, say all of it at once: who, and everything they did."),
        ("Never tell a child",
         "They ask everybody, in no hurry, and it takes 62 questions. Then they tell the one person aboard who cannot keep it to herself.",
         [(15, 40, "26 questions, no nearer")], [(26, "Danny would tell now"), (41, "he is asked again")],
         [("Asked too soon", "Danny hears about the list at question 9, and again at question 14 with a kind word in front. Both times he says nothing useful, because he does not trust them enough yet. That is a fair reason to leave it."),
          ("Not asked again", "At question 26 they talk about the dock, and from then on he would have told them. They talk to him about the ship, the dock and Mrs Vance, and never about the list. It comes up again at question 41, and he answers at once. Fifteen questions had gone by."),
          ("And then it runs", "The list gives the cabin, the cabin gives the fare, the fare gives the trunk. Questions 41 to 45 bring the case four sentences nearer. A case is often like this: a long wait at one door, and then several open together.")],
         [14, 41], "If somebody would not tell you, talk about something else, and then ask them again."),
        ("A long night at the annexe",
         "They spend the night with Ruth Adair. She gets 32 of the 67 questions, and for a long time she wants to be left alone.",
         [(56, 66, "one sentence short")], [(15, "Back where it began"), (53, "EXAMS SORRY, again"), (55, "FIVE SORRY, again")],
         [("The words that hurt", "Ruth closes up when she hears about the noticeboard, about anything pinned, or about Hal. By question 15 they have said two of those to her, and the case is as far from closed as it was at the start."),
          ("The right questions, at the wrong time", "EXAMS SORRY is asked at question 25, and she wants to know who told them. FIVE SORRY is asked at question 33, and she says what of it. They are the two questions this case turns on. At questions 53 and 55 the same words are said again, and she tells everything. All that has changed is how far she trusts the person asking."),
          ("A kind word beside a hard one", "Both of those sentences have SORRY in them. It makes her a little easier in the same moment that the hard word is said.")],
         [25, 53], "An answer you did not get is not a wrong question. Keep it, and try it again later."),
        ("Everything you have said is on it",
         "Thirty-one questions, five for the program and ten each for Mr Lyle and Ruth. Then they go back to the machine and tell it what it did.",
         [(17, 27, "11 questions, no nearer")], [(2, "Said for the first time"), (31, "Said for the last time")],
         [("The last sentence, said second", "HAL KEPT RUTH PINNED is said four times here: at questions 2, 19, 20 and 31. All its words are in the notebook from the start, so anybody may say it at any time. The first time, the program denies everything and mentions the exams, which nobody had asked about. The last time, it closes the case."),
          ("Why it did not count before", "Knowing is not enough in these books. The person it happened to has to have said it. Until Ruth owns up, the whole truth is one more thing to say to a machine."),
          ("Where SORRY comes from", "Hal says it at question 3, about whoever it was. It works on Ruth, and they say it to her six times. In the shortest way through this case, every word that is learned from one witness is used on a different one.")],
         [2, 31], "If you are sure, and nothing happens, somebody has not told you yet. Go and ask them."),
        ("A case told in signs",
         "There are no words in this one. The witnesses speak in signs, and so do you, and it is closed in 26.",
         [(12, 18, "7 questions, no nearer")], [(11, "The gardener says KEY"), (19, "The keeper's account"), (24, "The key")],
         [("Kindness is a sign too", "The gardener is shown a heart at questions 4, 6 and 11. The third one comes with the flame beside it, and the gardener answers with a key. A heart means the same in any year."),
          ("The ship answers what it is asked", "It is shown the flake, then the flame, then the bolt, and each answer has the next sign in it. The three together bring the case three steps nearer. When you do not know what a sign means, show it to somebody and see what they do."),
          ("Hear the story before you break it", "The key is in the notebook from question 11. It goes to the keeper at question 24. In between, the keeper is asked about the flame and gives an account that is not true. The key only works after that, because it needs something to be held against. The child is never asked at all.")],
         [19, 24], "Let them tell it their way first. Then show them what does not fit."),
    ]


GUIDE = ["Find the witness who does not trust you yet. There is one in every book, and the case cannot close without them.",
         "Talk to them about what they like. Leave the subject that hurts until they are at ease.",
         "Take every new word to all four witnesses before you do anything else.",
         "Put a kind word beside a hard one, in the same sentence.",
         "Go back to a question that failed. Ask it again when they know you better.",
         "When you know, say the whole of it in one sentence, to the person you want to hear it."]


def study():
    """Two pages of what many cases show."""
    ways, runs = STUDY["ways"], STUDY["runs"]
    pct = lambda n: round(100 * n / runs)      # noqa: E731
    names = {"any": "Any word, to anybody", "kind": "Any word, and kind ones too", "new": "Each new word to all four first", "both": "Each new word to all four, and kind ones"}
    assert set(names) < set(ways)
    bars = ""
    for n in (1, 2, 3):
        rows = "".join(f'<li{" class=best" if w == "both" else ""}><span>{t}</span><span class="track"><i style="width:{max(.6, pct(BOOKS[n]["ways"][w]["hundred"]))}%"></i></span><b>{pct(BOOKS[n]["ways"][w]["hundred"])} in 100</b></li>' for w, t in names.items())
        bars += f"<h3>{NAMES[n]}</h3><ul class=bars>{rows}</ul>"
    pair = BOOKS[0]["ways"]
    assert not any(pair[w]["done"] for w in names) and pair["pair"]["done"]
    second = [sum(b["second"][k] for b in BOOKS) for k in (0, 1)]
    same, other = (sum(len(b["route"][k]) for b in BOOKS) for k in ("same", "other"))
    return f"""<section class="leaf page" id="blind"><h2>What {5 * 4 * runs:,} cases show</h2>
<p>To see which habits help, a program closed cases that it did not understand. It knows none of the story. It picks a word and a witness by chance, and all it can do is follow a habit. For each habit it asked {runs} cases of each book, up to {STUDY['most']} questions a case. The bars show how many of them were one sentence from closed within 100 questions.</p>
{bars}
<p>Either habit alone does little in most of these. Together they do most of the work, in all three books. The new words tell you what to ask, and the kind ones let you be answered.</p>
<h3>The Dark Light</h3>
<p>None of these habits ever came close here. One witness has to hear two things together, who and what, before she slips. When the program also put two words side by side now and then, it got there in {pair['pair']['done']} cases of {runs}. This is the book where thinking helps most.</p>
<p class="small">The program is not a person. You understand the answers, and it does not, so you will do much better than its bars.</p></section>
<section class="leaf page" id="witness"><h2>The one who will not talk</h2>
<p>In every book, three of the witnesses will answer you whatever they think of you. The fourth starts cool, at 2 on a scale of trust from 0 to 7, and keeps back something the shortest way needs. In the game, a line under the reply tells you which way their trust went. The report draws all of it.</p>
<div class="wide"><table><thead><tr><th scope=col>Witness</th><th scope=col>Likes to hear about</th><th scope=col>Closes up at</th><th scope=col>Tells the first thing at</th><th scope=col>And the second at</th></tr></thead><tbody>
<tr><th scope=row>Tom Pardoe</th><td>{', '.join(BOOKS[0]['calm']['tom']).lower()}</td><td>{', '.join(BOOKS[0]['hard']['tom']).lower()}</td><td>4</td><td>5</td></tr>
<tr><th scope=row>Danny Shore</th><td>{', '.join(BOOKS[1]['calm']['danny']).lower()}</td><td>{', '.join(BOOKS[1]['hard']['danny']).lower()}</td><td>4</td><td>5</td></tr>
<tr><th scope=row>Ruth Adair</th><td>{', '.join(BOOKS[2]['calm']['ruth']).lower()}</td><td>{', '.join(BOOKS[2]['hard']['ruth']).lower().replace('hal', 'Hal')}</td><td>4</td><td>5</td></tr>
<tr><th scope=row>The gardener</th><td>heart, sprout</td><td>door, key</td><td>4</td><td></td></tr></tbody></table></div>
<h3>Who to take a word to</h3>
<p>On the shortest ways through the four books, before the last sentence, a learned word is used on the witness who taught it {same} times, and on somebody else {other} times. So try both, and the others first.</p>
<h3>Asking the same thing twice</h3>
<p>The witnesses have {second[1]} things to say, and {second[0]} of them change if you ask again. It is worth hearing, but it is never a new word. For that, something else has to have changed: their trust, or what somebody told you in between.</p>
<h3>Six things to take with you</h3><ol class="six">{''.join(f'<li>{g}</li>' for g in GUIDE)}</ol></section>"""


DRAW = r"""async (cases) => {
  const { default: game, cased } = await import(`${location.origin}/please-go-on/game.js`), HOUSES = [1871, 1909, 1966, 2190], { s, el, text } = await import(`${location.origin}/draw.js`);
  await document.fonts.ready;
  const main = document.querySelector("main"), lines = [];
  // how many sentences would close the case, after every question
  const road = (c) => {
    const W = 900, H = 285, L = 40, R = 14, T = 34, B = 40, n = c.far.length - 1, top = Math.max(...c.far), x = (q) => L + (W - L - R) * q / n, y = (v) => H - B - (H - B - T) * v / top;
    const g = s("svg", { viewBox: `0 0 ${W} ${H}`, class: "road", role: "img", "aria-label": c.say });
    for (let v = 0; v <= top; v += top > 9 ? 3 : 2) g.append(s("line", { x1: L, x2: W - R, y1: y(v), y2: y(v), class: "ring" }), text(L - 10, y(v) + 5, v, { "text-anchor": "end" }));
    c.flat.forEach(([a, b, t]) => { g.append(s("rect", { x: x(a - 1), y: T - 8, width: x(b) - x(a - 1), height: H - B - T + 8, class: "wait" })); g.append(text((x(a - 1) + x(b)) / 2, H - B - 10, t, { "text-anchor": "middle" })); });
    g.append(s("path", { d: `M${x(0)} ${y(c.far[0])}` + c.far.slice(1).map((v, i) => `H${x(i + 1).toFixed(1)}V${y(v).toFixed(1)}`).join(""), class: "step" }));
    let used = [];
    c.marks.forEach(([q, t]) => {
      const px = x(q), py = y(c.far[q]), w = t.length * 7.6 + 14, end = px + w > W, from = end ? px - w : px, to = end ? px : px + w;
      // above the line, wherever it is over or under these words
      let up = Math.min(...c.far.map((v, k) => (x(k + 1) >= from && x(k) <= to && (end || k >= q) ? y(v) : py))) - 10;
      while (used.some(([a, b, h]) => from < b && to > a && Math.abs(h - up) < 18)) up -= 19;
      used.push([from, to, up]);
      g.append(s("line", { x1: px, x2: px, y1: py, y2: up + 4, class: "lead" }), s("circle", { cx: px, cy: py, r: 5.5, class: "dot" }), text(end ? px - 7 : px + 7, up + 2, t, { "text-anchor": end ? "end" : "start", class: "strong" }));
    });
    for (const q of [0, Math.round(n / 2), n]) g.append(text(x(q), H - 14, q, { "text-anchor": q === 0 ? "start" : q === n ? "end" : "middle" }));
    g.append(text(x(0) + 18, H - 14, "questions asked"));
    return g;
  };
  cases.forEach((c, i) => {
    const r = game.parse(c.link), from = document.createElement("div"), n = i + 1;
    main.replaceChildren(from);
    from.style.width = "860px"; from.className = "please-go-on";
    game.draw(from, r, { name: c.title, most: 60, rename() {} });
    const cover = from.querySelector(".cover"), box = el("section", "", `please-go-on year-${r.book.year} chapter`), one = el("div", "", "sheet leaf"), two = el("div", "", "sheet leaf");
    box.id = `case-${n}`;
    const pair = el("div", "", "pair"), side = el("div");
    side.append(el("h3", "How they asked"), el("p", c.how), el("p", `Asked ${r.total}. The fewest it can take is ${r.fewest}. Turning points: ${r.steps.length}.`, "small"));
    pair.append(from.querySelector(".radar"), side);
    one.append(el("p", `Case ${n}`, "over"), el("h2", c.title), el("p", `${c.book}. ${cover.querySelector(".place").textContent}`, "place"), pair, el("h3", "How far from closed"), el("div", "", "wide"), el("p", "The fewest sentences that would have closed the case, after each question.", "small"));
    one.querySelector(".wide").append(road(c));
    const lanes = el("div", "", "wide");
    lanes.append(from.querySelector(".lanes svg"));
    const legend = from.querySelector(".legend"), whom = cover.querySelector(".told");
    legend.lastChild.textContent = ". Each line is one witness: up is more trust.";
    whom.textContent = whom.textContent.replace("You told", "They told");
    one.append(el("h3", "How far each of them trusted the person asking"), lanes, legend);
    for (const [a, b] of c.parts) two.append(el("h3", a), el("p", b));
    // two moments of this case, side by side, in the look of the year
    const talk = el("div", "", "talk");
    c.talk.forEach(([q, k]) => {
      const st = r.steps.find((v) => v.at === q), d = el("div");
      d.append(el("p", `Question ${q}`, "at"));
      if (st && document.querySelector(`#q${q} .you`)) d.append(from.querySelector(`#q${q} .you`), from.querySelector(`#q${q} .reply`));
      else { const h = HOUSES.indexOf(r.book.year); d.append(el("p", cased(k.ask, h) + (/^(WHO|WHAT|WHERE|WHEN|WHY|HOW)\b/.test(k.ask) ? "?" : "."), "you"), el("p", cased(k.reply, h), "reply")); }
      talk.append(d);
    });
    two.append(el("h3", c.over), talk, el("p", c.last, "moral"), el("h3", "How it ended"), cover.querySelector(".outcome"), whom);
    box.append(one, two);
    main.replaceChildren(box);
    c.html = box.outerHTML;
    lines.push(`${r.total} questions, ${r.steps.length} turning points`);
  });
  return { lines, body: cases.map((c) => c.html) };
}"""

LOOK = """
/* Eight Cases. Written by tools/eightcases.py in the reports repo: the report page's own look above, and the book's here. */
* { box-sizing:border-box; } html { scroll-padding-top:1rem; } body { margin:0; background:#17130f; color:#f3e9d6; font:400 1.1rem/1.55 Barlow, sans-serif; }
.top { background:#100d0a; border-bottom:1px solid #40372d; } .top div { max-width:60rem; margin:0 auto; padding:.8rem 1rem; display:flex; flex-wrap:wrap; gap:.3rem 1.4rem; align-items:baseline; } .top a { color:#f0a83a; text-decoration:none; } .top a:hover { text-decoration:underline; } .top .brand { font:400 1.2rem/1.2 Anton, Impact, sans-serif; text-transform:uppercase; color:#f3e9d6; margin-right:auto; }
main { max-width:60rem; margin:0 auto; padding:1.5rem 1rem 3rem; } p { max-width:42rem; }
.btn { display:inline-block; background:#f0a83a; color:#17130f; font:700 1.1rem/1 'Barlow Condensed', sans-serif; padding:.8rem 1.1rem; text-decoration:none; text-transform:uppercase; letter-spacing:.05em; } .btn:hover { background:#ffc367; }
.page { background:#f6eedb; color:#2b2118; padding:1.8rem 2rem; margin:0 0 1.2rem; } .page a { color:#8a3d0c; } .page .small { color:#6a5a47; font-size:.95rem; }
.page h1 { font:400 clamp(3rem, 11vw, 6rem)/1 Anton, Impact, sans-serif; text-transform:uppercase; margin:0 0 .8rem; } .page h2 { font:400 clamp(1.7rem, 5vw, 2.4rem)/1.1 Anton, Impact, sans-serif; text-transform:uppercase; margin:0 0 .9rem; } .page h3 { font:700 1.35rem/1.2 'Barlow Condensed', sans-serif; margin:1.3rem 0 .3rem; } .page p { margin:.4rem 0 .7rem; }
.front .art { display:block; width:auto; max-width:100%; max-height:30rem; margin:0 0 1.4rem; } .front .lead { font-size:1.35rem; line-height:1.4; } .front .over { font:700 1.1rem/1 'Barlow Condensed', sans-serif; letter-spacing:.2em; text-transform:uppercase; color:#8a3d0c; }
.warn { border:3px solid #a3271b; padding:.8rem 1rem; } .warn b { color:#a3271b; }
.contents ol { list-style:none; margin:0; padding:0; } .contents li { border-top:1px solid #d6c6a5; padding:.4rem 0; } .contents a { font-size:1.2rem; text-decoration:none; } .contents span { display:block; color:#6a5a47; } .page-no { display:none; font-style:normal; }
details { margin:0 0 1.2rem; } summary { cursor:pointer; background:#251f19; border:1px solid #40372d; padding:1rem 1.2rem; font:700 1.25rem/1.3 'Barlow Condensed', sans-serif; } summary:hover { border-color:#f0a83a; } summary span { display:block; color:#b8a98f; font:400 1rem/1.4 Barlow, sans-serif; } details[open] summary { margin-bottom:1.2rem; }
.chapter .over { font-size:1em; color:var(--mark); padding:0; } .please-go-on.chapter h3 { margin-top:1.1rem; } .please-go-on.chapter .pair { grid-template-columns:minmax(0,1fr) minmax(0,1fr); align-items:center; margin-top:.6rem; } .chapter .chart { margin-top:0; }
.road { display:block; width:100%; } .road .step { fill:none; stroke:var(--mark); stroke-width:2.5; stroke-linejoin:round; } .road .wait { fill:var(--wash); } .road .lead { stroke:var(--soft); stroke-width:1; }
.talk { display:grid; grid-template-columns:repeat(2, minmax(0,1fr)); gap:1rem; } .talk div { border-top:2px solid var(--ink); padding-top:.4rem; } .talk p { margin:.2rem 0; } .chapter .talk .at { color:var(--soft); }
.please-go-on .moral { border:2px solid var(--mark); padding:.8rem 1rem; font-size:1.2em; line-height:1.35; margin:1.4rem 0; max-width:none; }
.bars { list-style:none; margin:.4rem 0 1rem; padding:0; } .bars li { display:grid; grid-template-columns:17.5rem minmax(0,1fr) 5rem; gap:.2rem .9rem; align-items:center; padding:.15rem 0; } .bars .track { border-left:1px solid #6a5a47; } .bars i { display:block; height:14px; background:#b79b6c; border-radius:0 4px 4px 0; } .bars .best i { background:#9a4a12; } .bars b { font-weight:600; }
.wide { overflow-x:auto; } table { border-collapse:collapse; width:100%; } th, td { text-align:left; vertical-align:top; padding:.4rem .6rem .4rem 0; border-top:1px solid #d6c6a5; } thead th { border:0; color:#6a5a47; font-weight:400; font-size:.95rem; line-height:1.2; } .six li { margin:.3rem 0; max-width:42rem; }
@media (max-width:680px) { .page { padding:1.2rem 1rem; } .please-go-on.chapter .pair, .talk { grid-template-columns:minmax(0,1fr); } .road, .chapter .chart { min-width:640px; } .bars li { grid-template-columns:minmax(0,1fr) 5rem; } .bars li > span:first-child { grid-column:1 / -1; } table { min-width:36rem; } }
@page { size:A4; margin:13mm 15mm 15mm; @bottom-right { content:counter(page); font:400 10pt Barlow, sans-serif; color:#444; } @bottom-left { content:"Please Go On: Eight Cases"; font:400 10pt Barlow, sans-serif; color:#444; } }
@page :first { @bottom-right { content:""; } @bottom-left { content:""; } }
@media print {
  :root { color-scheme:light; } body { background:#fff; color:#000; font-size:11.5pt; } main { max-width:none; padding:0; } .top, .screen, summary { display:none !important; } details { margin:0; } .page { background:#fff; color:#000; padding:0; margin:0; } .page a, .chapter a { color:inherit; text-decoration:none; }
  .leaf { break-after:page; } .leaf.end { break-after:auto; } .page-no { display:inline; float:right; } .please-go-on.chapter .sheet { margin:0; } .please-go-on.year-1871.chapter .sheet { border-left:0; } .front .art { max-height:125mm; margin:6mm 0 8mm; } .contents a { font-size:13pt; }
  .bars i, .road .wait { print-color-adjust:exact; -webkit-print-color-adjust:exact; } .talk div { break-inside:avoid; } .chapter .radar { width:92%; }
}
"""
FONTS = "https://fonts.googleapis.com/css2?family=Anton&family=Barlow:wght@400;600;700&family=Barlow+Condensed:wght@400;700&family=Courier+Prime:wght@400;700&family=IM+Fell+English&family=Petit+Formal+Script&family=VT323&display=swap"


def main():
    facts()
    with open(os.path.join(SITE, "please-go-on", "samples.html")) as f:
        samples = f.read()
    at = [samples.index(c[0]) for c in chapters()]
    assert at == sorted(at), "the chapters are not in the order of the cases"
    server = serve.Server(("127.0.0.1", 0), functools.partial(serve.Handler, directory=SITE))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    told = chapters()
    cases = []
    for c, far, (title, how, flat, marks, parts, talk, last) in zip(CASES, FAR, told, strict=True):
        ex = [(q, dict(ask=c["said"][q - 1][1], reply=c["said"][q - 1][2])) for q in talk]
        cases.append(dict(title=title, link=c["link"], far=far, how=how, flat=flat, marks=marks, parts=parts, talk=ex, last=last, book=NAMES[c["book"]],
                          over="Twice, with the same words" if len({c["said"][q - 1][1] for q in talk}) == 1 else "Two moments",
                          say=f"The case starts {far[0]} sentences from closed and takes {len(far) - 1} questions. " + " ".join(f"{t}: question {q}, {far[q]} to go." for q, t in marks)))
    with open(os.path.join(SITE, "please-go-on", "game.css")) as f:
        css = f.read()
    head, rest = css.split("/* the page round the report")
    with open(os.path.join(OUT, "eight-cases.css"), "w") as f:
        f.write(head + rest[rest.index("@media print"):] + LOOK)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        g = b.new_page(viewport=dict(width=1000, height=900))
        g.on("pageerror", lambda e: sys.exit(f"the page failed: {e}"))
        g.goto(f"http://127.0.0.1:{server.server_address[1]}/please-go-on/samples.html")
        g.evaluate("document.body.innerHTML = '<main></main>'")
        made = g.evaluate(DRAW, cases)
        # the cover, the list, the introduction, two pages for each case, and two of the study
        listed = [("introduction", "Introduction", "What this book is for, and how to read the charts", 3)]
        listed += [(f"case-{i + 1}", c["title"], f"{c['book']}. {line}", 4 + 2 * i) for i, (c, line) in enumerate(zip(cases, made["lines"]))]
        listed += [("blind", f"What {20 * STUDY['runs']:,} cases show", "Two habits, and what they are worth", 20), ("witness", "The one who will not talk", "The cool witness in every book, and six things to take with you", 21)]
        pages = 21
        rows = "".join(f'<li><a href="#{at}">{html.escape(t)}<i class="page-no">{n}</i></a><span>{html.escape(line)}</span></li>' for at, t, line, n in listed)
        groups = ""
        for n, name in enumerate(NAMES):
            mine = [i for i, c in enumerate(CASES) if c["book"] == n]
            many = {1: "One case", 2: "Two cases", 3: "Three cases"}[len(mine)]
            groups += f'<details><summary>{name}: {many.lower()}<span>This tells you how the case ends. Open it when you have closed it yourself.</span></summary>{"".join(made["body"][i] for i in mine)}</details>'
        page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Please Go On: Eight Cases</title>
<meta name="description" content="Eight closed cases of Please Go On for the Atari 2600, to learn from: how each was asked, where it stood still, what set it moving, and which habits help. Spoilers.">
<meta name="theme-color" content="#17130f">
<link rel="canonical" href="https://please-go-on.retroverse.studio/eight-cases.html">
<link rel="icon" href="https://reports.retroverse.studio/icon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS.replace('&', '&amp;')}">
<link rel="stylesheet" href="eight-cases.css">
</head>
<body>
<div class="top"><div><a class="brand" href="./">Please Go On</a><a href="./#play">Play</a><a href="hint-book.html">Hints</a><a href="manual.html">The manual</a><a href="https://reports.retroverse.studio/please-go-on/">Your cases</a></div></div>
<main>
<section class="leaf page front">
<img class="art" src="assets/extra-poster.jpg" alt="The poster of Please Go On">
<p class="over">Please Go On</p>
<h1>Eight Cases</h1>
<p class="lead">How eight cases were closed, where they stood still, and what set them moving again</p>
<p>A book to learn from, for players of <i>Please Go On</i> on the Atari 2600.</p>
<p class="warn"><b>It gives the cases away.</b> Read about a book after you have closed it once.</p>
<p class="screen"><a class="btn" href="eight-cases.pdf">Download the book (PDF, {pages} pages)</a></p>
<p class="screen small">Only stuck? The <a href="hint-book.html">hint book</a> gives you a nudge first. This one is for afterwards.</p>
<p class="small">RetroVerse Studios, 2026. Made with the help of generative AI models, under the direction of Michael Borck. <a href="ai-use.html">How AI is used</a>.</p>
</section>
<section class="leaf page contents"><h2>Contents</h2><ol>{rows}</ol></section>
<section class="leaf page" id="introduction"><h2>Introduction</h2>
<p><i>Please Go On</i> is a game of asking. When a case is closed you know who did it, and you may still not know why it took so long. This book is about that. It follows eight cases, and asks of each: where did it stand still, and what set it moving again?</p>
<h3>Whose cases these are</h3>
<p>A program asked them, by the game's own rules, and no person's game is here. Each has its own way of asking. One goes to the same man again and again, one asks nearly everything there is, one hardly wastes a word.</p>
<h3>How to use it</h3>
<p>Close a book once by yourself, then read its cases here. The first three are the same case, asked in three ways, and they are best read together. The fourth and fifth belong together too, and so do the sixth and seventh. Then go back to the shelf. Each book has three endings, and none of the twelve needs more than nine questions.</p>
<h3>How to read the charts</h3>
<p><b>The wheel</b> has five spokes, from 0 in the middle to 100 at the rim: how direct the questions were, how many of the words were found, how often trust went up when it moved, how evenly the four were asked, and how many of the facts came out. Asking less and learning more pull against each other, so no case fills them all.</p>
<p><b>How far from closed</b> is the fewest sentences that would have ended the case, by any of its endings, after each question. The program worked it out by following every way the case could go. When the line falls, that question brought the end nearer. When it is flat, it did not. When it rises, somebody closed up. A shaded part is a wait worth looking at.</p>
<p><b>The four lines of trust</b> show how each witness felt about the person asking. The dots are the turning points: the questions after which something was different. A filled dot is one the case could not have closed without.</p>
<p>Your own cases can have the wheel and the lines of trust too. When a case ends, press fire for your report, then push right and scan the code, and <a href="https://reports.retroverse.studio/please-go-on/">the report page</a> draws your own.</p></section>
{groups}
{study()}
</main>
<script>
// a link to a case opens the book it is in
const show = () => {{ const e = location.hash.length > 1 && document.getElementById(location.hash.slice(1)), d = e && e.closest("details"); if (d && !d.open) {{ d.open = true; e.scrollIntoView(); }} }};
addEventListener("hashchange", show);
show();
</script>
</body>
</html>
"""
        with open(os.path.join(OUT, "eight-cases.html"), "w") as f:
            f.write(page)
        g.goto("file://" + os.path.realpath(os.path.join(OUT, "eight-cases.html")))
        g.evaluate("document.querySelectorAll('details').forEach((d) => { d.open = true; }); document.querySelector('#witness').classList.add('end'); document.fonts.ready")
        g.pdf(path=os.path.join(OUT, "eight-cases.pdf"), prefer_css_page_size=True, print_background=True)
        b.close()
    size = subprocess.run(["pdfinfo", os.path.join(OUT, "eight-cases.pdf")], capture_output=True, text=True).stdout
    if f"Pages:           {pages}\n" not in size:
        sys.exit(f"the list of pages is for {pages}: {size}")
    print(f"{len(cases)} cases, {pages} pages")


if __name__ == "__main__":
    main()
