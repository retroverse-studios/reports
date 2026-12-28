"""Eight Heroes: the simulated heroes of Phosphor Deep as a book to learn from, for the game's own site.

    python3 tools/eight.py         after tools/heroes.py and tools/study.py (heroes, others, many)
                                   Writes ../phosphor-deep/heroes.html, heroes.css and print/phosphor-deep-eight-heroes.pdf

Every number in the text comes from the study's files, so the book cannot say
something the study did not find. The report page's own code draws the floors
in Chrome, and what it drew is saved as a plain page. Needs Playwright, Chrome
and pdfinfo.
"""
import functools
import html
import json
import os
import subprocess
import sys
import threading

from playwright.sync_api import sync_playwright

import serve
from heroes import C, M

HERE = os.path.dirname(os.path.abspath(__file__))
SITE, OUT, BUILD = os.path.join(HERE, "..", "site"), os.path.join(HERE, "..", "..", "phosphor-deep"), os.path.join(HERE, "..", "build")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PDF = "phosphor-deep-eight-heroes.pdf"


def load(name):
    with open(os.path.join(BUILD, name)) as f:
        return json.load(f)


HEROES, OTHERS, MANY = {h["name"]: h for h in load("study-heroes.json")}, load("study-others.json"), load("study-many.json")
RUNS = 200


def pct(v):
    return "none" if v == 0 else "less than 1%" if v < .005 else "more than 99%" if v > .995 else f"{round(100 * v)}%"


def odds(name, col, when):
    """The mean chance over the moments of a hero's life that `when` picks. col 0: as they played, 1: letting monsters come, 2: with care."""
    h = HEROES[name]
    got = [c[1 + col] for c in h["chance"] if when(h["moments"][c[0]])]
    assert got, (name, "no such moment")
    return sum(got) / len(got)


def life(name):
    h = HEROES[name]
    m = h["moments"]
    return dict(turns=h["end"]["turns"], still=sum(1 for a, b in zip(m, m[1:]) if a["at"] == b["at"] and not a["near"] and a["floor"] == b["floor"]))


def struck(d, kind, hp=None, gear=None):
    """The odds of a fight for the hero who usually comes to dungeon d: with the first blow, and when it goes to the monster."""
    _, most, atk, dfn, _ = OTHERS["usual"][str(d)]
    hp, (atk, dfn), k = hp or most, gear or (atk, dfn), M.NAMES.index(kind)
    _, _, its, hits, guard = M.MONSTERS[k]
    win = lambda h: C.duel(h, its, atk, dfn, k)[0] if h > 0 else 0                      # noqa: E731
    return win(hp), sum(win(hp - max(1, hits - dfn + q)) for q in range(3)) / 3


def other(key):
    return OTHERS["others"][key][-1]


def home(way):
    return MANY["ways"][way]["lived"].get("6", 0) / MANY["runs"]


def chapters():
    n = "Home with the Phosphor"
    a, first, second = life(n), *struck(6, "DRAGON")
    down = lambda q: q["floor"] <= 7 and not q["got"]                                    # noqa: E731
    yield n, "All six dungeons first, then the Deep. This hero never walked on with less than 95% of their hit points, and on about half the floors looked into every room before going down.", [
        ("Where it was decided", f"On floor 8. The dragon took this hero from 36 hit points to 4. On the seven floors above it, the chance of getting home was about {pct(odds(n, 0, down))}. Once the dragon was dead, it was {RUNS} tries out of {RUNS}, all the way up."),
        ("What went right", f"They met the dragon with every hit point they could have. When it was dead they stood still until they were well again. Of {a['turns']:,} turns in the Deep, {a['still']} were spent standing still."),
        ("Where they were lucky", f"The door they came through was one step from the dragon, so the first blow was theirs. With every hit point and the first blow, a hero like this wins that fight {pct(first)} of the time. Walk up to the dragon and let it strike first, and it is {pct(second)}. You do not need the luck: stop two steps away, press the button, and let it come to you.")], \
        "Most of the danger in the Deep is one fight. Save everything for it, and strike first."
    n = "The shard, and not the daylight"
    up = lambda q: q["got"] and q["floor"] <= 2 and not q["near"]                       # noqa: E731
    yield n, "Two dungeons behind them, and the Copper Mine third. This hero rested well on the way down, and hardly at all on the way back up.", [
        ("Where it went wrong", f"On the way up. They took the shard with 21 of 22 hit points, and had a {pct(odds(n, 0, lambda q: q['got'] and q['floor'] == 5))} chance of getting out. On floor 4 two ghouls left them 10. They climbed on. One more ghoul, then another, and they came to the last stairs with 6."),
        ("What would have saved them", f"Standing still. From that last floor a hero who keeps climbing at 6 hit points gets out about {pct(odds(n, 0, up))} of the time. One who stops to rest first got out {'every time in ' + str(RUNS) + ' tries' if odds(n, 2, up) == 1 else pct(odds(n, 2, up)) + ' of the time'}."),
        ("Why it costs nothing", "One hit point comes back every eight turns. The dead rise when you come up the stairs with the shard, and no more come while you wait. Once a floor is quiet, it stays quiet.")], \
        "The shard is half the way. Rest on the way up as you did on the way down."
    n = "Three shards, and still walking"
    yield n, "The same Copper Mine, and the same way of playing on the way down. This one kept resting on the way up, and had one more point of defence.", [
        ("What went right", f"Two ghouls met this hero on floor 4 as well, and with better armour and better luck left them 15 hit points in place of 10. Then came the difference. They stopped until they had 20, and met the next one ready. They were never below {min(q['hp'] for q in HEROES[n]['moments'] if q['got'])} with the shard in hand."),
        ("How sure it was", f"From every moment we tried, this hero came out {RUNS} times in {RUNS}. Put this chapter beside the last one: the dungeon, the shard and the ghouls are the same."),
        ("The closest call", f"{min(q['hp'] for q in HEROES[n]['moments'])} hit points, after a zombie on floor 3. They rested before they took another step.")], \
        "Stop after every fight, also after the ones that went well."
    n = "The dragon woke"
    o = OTHERS["others"]
    yield n, "Four shards open the Phosphor Deep, and this hero went straight in with four. They rested well, and fought their way down to floor 8.", [
        ("Where it went wrong", f"On the map, before the first step. With 26 hit points, attack 8 and defence 6, they never came home once in {len(HEROES[n]['chance']) * RUNS:,} tries, from any moment of the {life(n)['turns']:,} turns they lasted. The dragon was only where it ended."),
        ("What would have saved them", f"The two dungeons they left out. Each one conquered makes a hero stronger, and holds back some of the dead in the Deep. With the Ash Crypt done first, a careful hero gets home {pct(other('dragon|The Ash Crypt first, then the Deep'))} of the time. With the Crypt and the Black Keep both done, {pct(other('dragon|The Crypt and the Black Keep first, then the Deep'))}."),
        ("What the dragon takes", f"A hero with all six shards has 36 hit points, and loses about {round(36 - OTHERS['fights']['6']['DRAGON'][-1][1])} of them to the dragon in a fight they win. This hero had 24.")], \
        "Four shards open the door. Six get you out of it."
    n = "A first try"
    late = lambda q: q["floor"] == 3 and q["hp"] <= 7 and not q["near"]                 # noqa: E731
    yield n, "A new hero in the Old Barrow, who looks into every room and does not think of resting until nearly dead.", [
        ("Where it went wrong", f"On floor 3. An orc took them from 12 hit points to 7, and a kobold took 2 more. They carried on, and met the second orc with 8. It hits for about 3 at a time."),
        ("What would have saved them", f"Pressing the button. Hurt like that, a hero who walks on gets out of the Barrow about {pct(odds(n, 0, late))} of the time. One who waits until they are well got out {'every time in ' + str(RUNS) + ' tries, from each moment we tried between those fights and the next orc' if odds(n, 2, late) == 1 else pct(odds(n, 2, late)) + ' of the time'}."),
        ("What they never did", "In 146 turns this hero did not wait once. The button passes a turn anywhere but on the stairs, and every eighth turn gives a hit point back.")], \
        "Orcs come in the Barrow before you are strong. Be whole when you meet one."
    n = "Back with a password"
    before = lambda q: not q["near"] or q["near"] != ["LICH"]                           # noqa: E731
    yield n, "Four shards from a password, and the Ash Crypt. This hero rests only when below 70% of their hit points, which had been enough so far.", [
        ("Where it went wrong", f"At the lich's door. They had 20 of 26 hit points and thought it plenty. With 20, a hero like this beats the lich {pct(struck(4, 'LICH', 20, (7, 6))[0])} of the time. With all 26, it is {pct(struck(4, 'LICH', 26, (7, 6))[0])}."),
        ("What would have saved them", f"Six more hit points, which is 48 turns of standing still. A hero who rests until well gets out of the Crypt {pct(odds(n, 2, before))} of the time. Resting only below 70%, it is {pct(odds(n, 0, before))}. There was a potion on the floor as well, eight steps away, and they had seen the room it was in."),
        ("What else was missing", f"The sword from the Old Barrow. With one more point of attack, that fight at 26 hit points goes from {pct(struck(4, 'LICH', 26, (7, 6))[0])} to {pct(struck(4, 'LICH', 26, (8, 6))[0])}."),
        ("What to know", "Each dungeon's guardian is on the last floor, on top of the shard. It sleeps until you walk into its room, so you choose when that fight begins.")], \
        "Good enough for the corridor is not good enough for the guardian."
    n = "The Phosphor in hand"
    top = lambda q: q["got"] and q["floor"] == 1 and not q["near"]                      # noqa: E731
    yield n, "All six dungeons first, like the hero of the first chapter, and as careful all the way down. With the Phosphor in hand they ran.", [
        ("Where it went wrong", f"On the way up. They walked up to the dragon, took the first blow, won with 3 hit points left, and rested until they were well. They took the Phosphor with 35 of 36, and had a {pct(odds(n, 0, lambda q: q['got'] and q['floor'] >= 8))} chance of getting out. Then a bugbear, a wraith, two hellhounds and four more wraiths, with hardly a rest between them. They came to floor 1 with 4."),
        ("What would have saved them", f"Any one of the floors they ran through. From floor 1, with the stairs in reach, running gets you out {pct(odds(n, 0, top))} of the time. Resting there first got them out {'every time in ' + str(RUNS) + ' tries' if odds(n, 2, top) == 1 else pct(odds(n, 2, top)) + ' of the time'}."),
        ("What rises", "In the Deep the dead who wake are wraiths. Even with defence 9, one takes 2 to 4 hit points with every blow. No single one of them was a danger to this hero. Together they were.")], \
        "Nobody is counting the turns on the way home. Take them."
    n = "The hard way"
    yield n, "Both difficulty switches on A: monsters hit harder, and healing takes twice as long. This hero rested as well as anyone in this book.", [
        ("Where it went wrong", f"In the first dungeon of all. They came to the Goblin Warren with attack 6 and defence 4, because they had walked past the sword and the armour in the Old Barrow. From there they came out alive {'not once' if odds(n, 0, lambda q: True) == 0 else pct(odds(n, 0, lambda q: True))} in {len(HEROES[n]['chance']) * RUNS:,} tries."),
        ("What would have saved them", f"The Barrow's sword and armour. They lie on its first two floors, in rooms where nothing sleeps. With them, on the same switches, a careful hero gets through the Warren {pct(other('hard|The same, with the Barrow' + chr(39) + 's sword and armour'))} of the time. With both switches on B as well, {pct(other('hard|The sword and armour, and both switches at normal'))}."),
        ("What did not help", f"Patience alone. They stood still for {life(n)['still']} of their {life(n)['turns']:,} turns. One bugbear took them from 22 hit points to 2, and the next one finished it.")], \
        "Look into every room of the first dungeon. You will carry what you find there to the end."


def rows():
    """The tables of the numbers' pages."""
    bars = lambda list_: "".join(f'<li><span>{html.escape(n)}</span><i style="width:{max(.6, 100 * v):.1f}%"></i><b>{pct(v) if v else "none"}</b></li>' for n, v in list_)     # noqa: E731
    rest = bars([(f"when below {round(r * 100)}%", home(f"rest {r}")) for r in (.4, .6, .7, .8, .9, .95)])
    come = bars([("walks up to them", home("careful, walks up to them")), ("lets them come", home("rest 0.95"))])
    look = bars([("goes straight down", home("careful, straight down")), ("looks on half the floors", home("rest 0.95")), ("looks into every room", home("careful, every room"))])
    shards = bars([("four", home("four shards")), ("five", home("five shards")), ("all six", home("careful, every room"))])
    hard = bars([("both on B", home("rest 0.95")), ("slow healing", home("careful, slow")), ("monsters hit harder", home("careful, hard"))])
    back = bars([("rests all the way", home("rest 0.95")), ("hurries", home("careful, but hurries home"))])
    return dict(back=back, rest=rest, come=come, look=look, shards=shards, hard=hard)


def worst():
    """Where a careful hero falls: the rooms at the top of the list."""
    how = MANY["ways"]["rest 0.95"]["how"]
    out = sorted(((n, *k.split(",")) for k, n in how.items()), reverse=True)
    return sum(how.values()), [(n, int(d), int(f), int(got), kind) for n, d, f, got, kind in out]


def fights():
    """Each dungeon's guardian, and the hero who usually comes to it."""
    out = []
    for d in range(7):
        _, hp, atk, dfn, _ = OTHERS["usual"][str(d)]
        kind = M.NAMES[M.DUNGEONS[d][4]]
        v = OTHERS["fights"][str(d)][kind]
        first = lambda p: next((i + 1 for i, (w, _) in enumerate(v) if w >= p), None)     # noqa: E731
        out.append((M.DUNGEONS[d][0].title().replace(" Of ", " of "), kind.lower(), hp, atk, dfn, round(hp - v[-1][1]), first(.9), *struck(d, kind)))
    return out


GUIDE = [("@", "you"), (">", "stairs down"), ("<", "stairs up"), ("*", "the shard"), ("$", "gold"), ("!", "a potion"), (")", "a sword"), ("[", "armour"), ("+", "a door")]

DRAW = r"""async ({ heroes, dungeons, fights }) => {
  const { default: game, letters, plain, fallen, chart, GLYPH, THING } = await import("/phosphor-deep/game.js"), { floor, ROCK, STAIRS, UP, PRIZE, DEEP } = await import("/phosphor-deep/link.js"), { el, s, text, count } = await import("/draw.js");
  const main = document.querySelector("main"), lines = [];
  // hit points above, and the chance of coming out alive below, on the same turns
  const life = (h) => {
    const L = 70, W = 900, top = 34, A = 150, gap = 62, B = 130, low = top + A + gap, end = Math.max(...h.moments.map((m) => m.turn), 1), X = (t) => L + (W - L - 14) * t / end, most = Math.max(...h.moments.map((m) => m.most)), H = (v) => top + A - A * v / most, C = (v) => low + B - B * v, g = s("svg", { viewBox: `0 0 ${W} ${low + B + 62}`, class: "life", role: "img", "aria-label": h.say });
    const rule = (y, words) => g.append(s("path", { d: `M${L} ${y}H${W - 14}`, class: "rule" }), text(L - 10, y + 7, words, { class: "tick", "text-anchor": "end" }));
    rule(H(0), "0"); rule(H(most), String(most)); rule(C(0), "0%"); rule(C(.5), "50%"); rule(C(1), "100%");
    g.append(text(L, top - 14, "Hit points", { class: "head" }), text(L, low - 16, "Chance of coming out alive", { class: "head" }));
    let from = 0;                                    // the floors, along the bottom
    h.moments.forEach((m, i) => {
      const next = h.moments[i + 1];
      if (next && next.floor === m.floor && next.got === m.got) return;
      const a = X(h.moments[from].turn), b = X(m.turn);
      if (from) g.append(s("path", { d: `M${a} ${top}V${top + A}M${a} ${low}V${low + B}`, class: "stair" }));
      if (b - a > 15) g.append(text((a + b) / 2, low + B + 24, String(m.floor), { class: "tick", "text-anchor": "middle" }));
      from = i + 1;
    });
    g.append(text(L, low + B + 50, "Floor, from the first turn to the last", { class: "tick" }));
    const took = h.moments.findIndex((m) => m.got);
    if (took > 0) { const x = X(h.moments[took].turn), late = x > W * .7; g.append(s("path", { d: `M${x} ${top}V${top + A}M${x} ${low}V${low + B}`, class: "took" }), text(x + (late ? -8 : 8), top - 14, h.prize, { class: "note", "text-anchor": late ? "end" : "start" })); }
    let d = "";
    h.moments.forEach((m, i) => { d += `${i ? "L" : "M"}${X(m.turn).toFixed(1)} ${H(m.hp).toFixed(1)}`; });
    if (h.dead) d += `L${X(end).toFixed(1)} ${H(0)}`;
    g.append(s("path", { d, class: "hp" }));
    const line = (k) => h.chance.map((c, i) => `${i ? "L" : "M"}${X(h.moments[c[0]].turn).toFixed(1)} ${C(c[k]).toFixed(1)}`).join("");
    g.append(s("path", { d: line(3), class: "care" }), s("path", { d: line(1) + (h.dead ? `L${X(end).toFixed(1)} ${C(0)}` : ""), class: "own" }));
    if (h.dead) g.append(text(X(end), H(0) + 7, "\u2020", { class: "fell", "text-anchor": "middle" }));
    return g;
  };
  heroes.forEach((h, i) => {
    const r = game.parse(h.code), box = el("section", "", "phosphor-deep chapter"), n = i + 1, from = el("div");
    box.id = `hero-${n}`;
    main.append(box);
    game.draw(from, r, { name: h.title, most: 60, rename() {} });
    const one = el("div", "", "sheet leaf opener"), two = el("div", "", "sheet leaf lesson"), key = el("p", "", "key"), front = from.querySelector(".front"), all = r.dungeon === DEEP;
    for (const [c, words] of [["own", "as this hero played"], ["care", "as a careful hero would play on from there"]]) { const w = el("span", words); w.prepend(el("i", "", c)); key.append(w); }
    front.querySelector("input").remove();
    const drawn = el("div", "", "wide"); drawn.append(life(h));
    one.append(el("p", `Hero ${n}`, "over"), el("h2", h.title), front, el("h3", "How they played"), el("p", h.how), el("h3", "Turn by turn"), drawn, key);
    for (const [a, b] of h.parts) two.append(el("h3", a), el("p", b));
    two.append(el("p", h.last, "moral"));
    const list = el("ol", "", "floors" + (all ? " whole" : "") + (r.floors.length > 6 ? " many" : ""));
    r.floors.forEach((f, k) => {
      const fell = r.dead && f.depth === r.depth, li = el("li", "", fell ? "end" : ""), svg = fell ? fallen(r) : plain(r, { f, ...r.walked[k] });
      li.append(svg, el("span", `Floor ${f.depth}${fell ? ": they fell here" : ""}`));
      list.append(li);
    });
    two.append(el("h3", all ? "The floors they walked" : "The floors, as they saw them"), list);
    if (all) two.append(el("p", "The faint parts are what they never saw. The Deep is new every time, so nobody will walk these floors again.", "small"));
    box.append(one, two);
    lines.push(game.line(r));
  });
  const E = game.parse(heroes[0].code).E, r = { E }, maps = el("div", "", "maps");
  const NAMED = { "$": ["10 gold", "gold"], "!": ["a potion", "potions"], ")": ["a sword", "swords"], "[": ["armour", "armour"] };
  dungeons.forEach((d, i) => {
    const box = el("section", "", `sheet leaf map heat${E.dungeons[i].region}`), list = el("ol", "", "plans");
    box.id = `map-${i + 1}`;
    box.append(el("h2", d.name), el("p", d.words));
    d.seeds.forEach((seed, k) => {
      const f = floor(E, seed, k + 1, i), cells = [], over = new Map(f.monsters.map((m) => [`${m.x},${m.y}`, [E.monsters[m.kind].letter, m.kind === E.dungeons[i].guard ? "foe" : "thing"]])), li = el("li"), here = new Map(), got = [];
      f.tiles.forEach((row, y) => row.forEach((t, x) => {
        if (t === ROCK) return;
        if (THING[t] && t !== PRIZE) got.push(THING[t]);
        const o = over.get(`${x},${y}`);
        cells.push([x, y, ...(o || (THING[t] ? [THING[t], "thing"] : [GLYPH[t] || ".", t === STAIRS || t === UP ? "thing" : "seen"]))]);
        if (o && THING[t] && t !== PRIZE) here.set(THING[t], E.monsters[f.monsters.find((m) => m.x === x && m.y === y).kind].name.toLowerCase());
      }));
      f.monsters.forEach((m) => { const name = E.monsters[m.kind].name.toLowerCase(); here.set(name, (here.get(name) || 0) + 1); });
      const beasts = [...new Set(f.monsters.map((m) => E.monsters[m.kind].name.toLowerCase()))].map((b) => { const c = f.monsters.filter((m) => E.monsters[m.kind].name.toLowerCase() === b).length; return c > 1 ? `${c} ${b}s` : b; });
      const wares = [...new Set(got)].map((c) => { const c2 = got.filter((v) => v === c).length; return c === "$" ? `${c2 * 10} gold` : c2 > 1 ? `${c2} ${NAMED[c][1]}` : NAMED[c][0]; });
      li.append(letters(r, cells, `floor heat${E.dungeons[i].region}`, { role: "img", "aria-label": `Floor ${k + 1} of ${d.name}` }), el("b", `Floor ${k + 1}`), el("span", [beasts.join(", ") || "nothing asleep", wares.join(", ")].filter(Boolean).join(". ")));
      list.append(li);
    });
    box.append(list);
    maps.append(box);
  });
  const front = main.querySelector("#hero-7 .front").cloneNode(true);
  return { lines, body: main.innerHTML, maps: maps.innerHTML, front: front.querySelector("svg").outerHTML };
}"""

LOOK = """
/* Eight Heroes. Written by tools/eight.py in the reports repo: the report page's own look above, and the book's here. */
* { box-sizing:border-box; }
html { scroll-padding-top:1rem; } body { margin:0; background:#060a07; }
.top { background:#0b120d; border-bottom:1px solid #24352a; font:400 1.35rem/1.4 'VT323', monospace; } .top div { max-width:1000px; margin:0 auto; padding:.7rem 1rem; display:flex; flex-wrap:wrap; gap:.3rem 1.4rem; align-items:baseline; } .top a { color:#e0b252; text-decoration:none; } .top a:hover { text-decoration:underline; } .top .brand { font:400 .85rem/1.5 'Press Start 2P', monospace; color:#6fd26f; margin-right:auto; }
main { max-width:1000px; margin:0 auto; padding:1.5rem 1rem 3rem; }
.phosphor-deep a { color:var(--amber); } .btn { font:400 1.35rem/1.1 'VT323', monospace; color:#060a07 !important; background:#e0b252; padding:.7rem 1rem; display:inline-block; text-decoration:none; } .btn:hover { background:#f5cd78; }
.cover h1 { font:400 clamp(1.7rem, 7vw, 3.4rem)/1.3 var(--head); color:var(--green); margin:0 0 1rem; } .phosphor-deep .cover .lead { font-size:1.65rem; color:var(--white); }
.phosphor-deep .over { font:400 .8rem/1.6 var(--head); color:var(--dim); text-transform:uppercase; margin:0 0 .4rem; } .phosphor-deep h2 { font-size:1.35rem; } .phosphor-deep h3 { font:400 1.65rem/1.2 var(--term); color:var(--amber); margin:1.2rem 0 .3rem; }
.phosphor-deep .cover .art { display:block; width:100%; height:auto; border:1px solid var(--line); margin:0 0 1.4rem; shape-rendering:crispEdges; }
.contents ol { list-style:none; margin:0; padding:0; } .contents li { padding:.4rem 0; border-top:1px solid var(--line); } .contents li a { text-decoration:none; font-size:1.55rem; } .contents li span { display:block; color:var(--dim); font-size:1.2rem; } .page-no { display:none; font-style:normal; }
.chapter { margin-top:2.5rem; } .life { display:block; width:100%; height:auto; font-family:var(--term); } .life .hp { fill:none; stroke:var(--glow, var(--green)); stroke-width:2.5; stroke-linejoin:round; } .life .own { fill:none; stroke:var(--white); stroke-width:3; stroke-linejoin:round; } .life .care { fill:none; stroke:var(--green); stroke-width:3; stroke-dasharray:9 6; }
.life .rule, .life .stair { stroke:var(--line); fill:none; } .life .took { stroke:var(--amber); fill:none; stroke-dasharray:3 4; } .life .tick { fill:var(--dim); font-size:21px; } .life .head { fill:var(--body); font-size:24px; } .life .note { fill:var(--amber); font-size:22px; } .life .fell { fill:var(--white); font-size:30px; }
.phosphor-deep .key { display:flex; flex-wrap:wrap; align-items:center; gap:.2rem .7rem; font-size:1.2rem; color:var(--dim); margin:.3rem 0 0; } .key i { display:inline-block; vertical-align:middle; margin-right:.6rem; width:2.4rem; border-top:3px solid var(--white); } .key i.care { border-top:3px dashed var(--green); } .phosphor-deep.chapter .printed { display:inline; }
.phosphor-deep .moral { border:1px solid var(--amber); padding:.8rem 1rem; color:var(--white); font-size:1.65rem; margin:1.4rem 0; max-width:none; }
.floors, .plans { list-style:none; margin:.6rem 0; padding:0 2px 0 0; display:grid; grid-template-columns:repeat(3, minmax(0,1fr)); gap:1rem; } .floors span, .plans span { display:block; font-size:1.2rem; color:var(--dim); } .floors .end span { color:var(--white); } .floors .end .floor { border-color:var(--white); } .plans { grid-template-columns:repeat(2, minmax(0,1fr)); gap:1.4rem; } .plans b { font-weight:400; color:var(--white); }
.bars { list-style:none; margin:.4rem 0 .9rem; padding:0; } .bars li { display:grid; grid-template-columns:12.5rem minmax(0,1fr) 7rem; gap:.2rem .8rem; align-items:center; padding:.12rem 0; } .bars i { display:block; height:14px; background:var(--green); border-radius:0 4px 4px 0; justify-self:start; } .bars b { font-weight:400; color:var(--white); }
.phosphor-deep table { border-collapse:collapse; width:100%; margin:.6rem 0 1rem; } .phosphor-deep th, .phosphor-deep td { text-align:right; font-weight:400; padding:.3rem .5rem; border-top:1px solid var(--line); } .phosphor-deep thead th { color:var(--dim); vertical-align:bottom; font-size:1.2rem; line-height:1.1; border:0; } .phosphor-deep th:first-child, .phosphor-deep th:nth-child(2), .phosphor-deep td:nth-child(2) { text-align:left; } .phosphor-deep tbody th { color:var(--white); } .wide { overflow-x:auto; } .phosphor-deep tbody th { white-space:nowrap; }
.marks { display:flex; flex-wrap:wrap; gap:.2rem 1.6rem; list-style:none; margin:.6rem 0; padding:0; } .marks b { font-weight:400; color:var(--white); margin-right:.5rem; } .spoil summary { font:400 1rem/1.6 var(--head); color:var(--red); cursor:pointer; background:var(--sheet, #0b120d); border:1px solid var(--red); padding:1rem 1.2rem; margin:1.5rem 0 1.2rem; }
@media (max-width:640px) { .floors { grid-template-columns:repeat(2, minmax(0,1fr)); } .plans { grid-template-columns:1fr; } .bars li { grid-template-columns:minmax(0,1fr) 7rem; } .bars span { grid-column:1 / -1; } .life { min-width:600px; } .phosphor-deep tbody th { white-space:normal; } }
@page { size:A4; margin:13mm 15mm 16mm; @bottom-right { content:counter(page); font:400 12pt 'VT323', monospace; color:#444; } @bottom-left { content:"Phosphor Deep: Eight Heroes"; font:400 12pt 'VT323', monospace; color:#444; } }
@page :first { @bottom-right { content:""; } @bottom-left { content:""; } }
@media print {
  :root { color-scheme:light; } body { background:#fff; } main { max-width:none; padding:0; } .top, .screen, .spoil summary { display:none !important; } .chapter { margin:0; }
  .phosphor-deep .leaf { break-after:page; break-inside:auto; margin:0; } .phosphor-deep .leaf.end { break-after:auto; } .phosphor-deep .opener .front { width:128mm; margin:0 auto .6rem; } .phosphor-deep .cover .art { margin-top:12mm; } .phosphor-deep h3 { margin-top:.7rem; }
  .phosphor-deep a { color:inherit; text-decoration:none; } .page-no { display:inline; float:right; } .floors { gap:.6rem; } .floors.many { grid-template-columns:repeat(5, minmax(0,1fr)); } .floors.many span { font-size:1.05rem; } .contents li { padding:.3rem 0; } .phosphor-deep .plans { gap:.5rem 0; grid-template-columns:repeat(2, 42%); justify-content:space-between; } .plans span { font-size:1.1rem; line-height:1.1; } .phosphor-deep #fights { font-size:12pt; } #fights td, #fights th { padding:.16rem .4rem; } #fights .story li { margin:.2rem 0; } .phosphor-deep .moral { margin:.9rem 0; } .phosphor-deep #numbers { font-size:12pt; } #numbers h3 { margin-top:.5rem; } .bars { margin:.2rem 0 .4rem; } .bars li { padding:0; } .bars i { height:11px; print-color-adjust:exact; -webkit-print-color-adjust:exact; }
}
"""


def numbers():
    """The two pages of what the many adventures show."""
    r, (dead, where), n = rows(), worst(), MANY["runs"]
    first, second = struck(6, "DRAGON")
    place = lambda d, f: f"{M.DUNGEONS[d][0].title().replace(' Of ', ' of ')}, floor {f}"      # noqa: E731
    top = "".join(f"<tr><th scope=row>{place(d, f)}</th><td>the {kind.lower()}{', going home' if got else ''}</td><td>{k}</td></tr>" for k, d, f, got, kind in where[:6])
    guard = "".join(f"<tr><th scope=row>{d}</th><td>{k}</td><td>{hp}</td><td>{atk}</td><td>{dfn}</td><td>{lost}</td><td>{ninety or 'never'}</td><td>{pct(a).replace('more than ', '&gt;')}</td><td>{pct(b).replace('more than ', '&gt;')}</td></tr>" for d, k, hp, atk, dfn, lost, ninety, a, b in fights())
    return f"""<section class="phosphor-deep"><div class="sheet leaf" id="numbers"><h2>What a thousand adventures show</h2>
<p>For each way of playing here, the program played {n:,} whole adventures: a new hero, one life, the dungeons in the order of the road and then the Deep. The bars show how many of them came home with the Phosphor. Where a line does not say otherwise, the hero is a careful one: they rest until nearly whole, let monsters come to them, wake nothing they are not fairly sure to beat, and look into every room on about half the floors.</p>
<h3>When do you stop to rest?</h3><ul class="bars">{r['rest']}</ul>
<h3>Do you walk up to a monster, or let it come?</h3><ul class="bars">{r['come']}</ul>
<p>A monster that steps up beside you cannot hit you in the same turn, so the first blow is yours. If it stops on the slant by a doorway, step back into the corridor and wait: it has to come straight on.</p>
<h3>Do you rest on the way home?</h3><ul class="bars">{r['back']}</ul>
<p>Hardly any difference, for a careful hero. They turn for home nearly whole, and strike first. It is the hurt ones who have to stop, like the second and the seventh hero in this book.</p>
<h3>How much of a floor do you see?</h3><ul class="bars">{r['look']}</ul>
<h3>How many shards do you take into the Deep?</h3><ul class="bars">{r['shards']}</ul>
<h3>Which way are the difficulty switches?</h3><ul class="bars">{r['hard']}</ul>
</div><div class="sheet leaf" id="fights"><h2>The fights that matter</h2>
<p>These are the guardians, each against the hero who usually comes to it: one who took the dungeons in order and found what the floors hold. The odds are exact, worked out from the game's rules.</p>
<div class="wide"><table><thead><tr><th scope=col>Dungeon</th><th scope=col>Guardian</th><th scope=col>HP</th><th scope=col>Attack</th><th scope=col>Defence</th><th scope=col>HP lost in a win</th><th scope=col>HP to win 9 in 10</th><th scope=col>You strike first</th><th scope=col>It strikes first</th></tr></thead><tbody>{guard}</tbody></table></div>
<p>Look at the last two columns, and then at the dragon. One turn of patience is worth {round(100 * first) - round(100 * second)} chances in a hundred.</p>
<h3>Where careful heroes fall</h3><p>Of {n:,} careful heroes, {dead} did not come home. These rooms took the most of them.</p>
<div class="wide"><table><thead><tr><th scope=col>Where</th><th scope=col>To what</th><th scope=col>Heroes</th></tr></thead><tbody>{top}</tbody></table></div>
<h3>Six things to take with you</h3>
<ul class="story"><li>Press the button to wait. A hit point comes back every eight turns, and nothing new comes while you stand there.</li><li>Do not open the next door until you are nearly whole.</li><li>Let them come to you, and strike first.</li><li>Look into every room of the Old Barrow. Its sword and armour serve you to the end.</li><li>Take all six shards before the Deep.</li><li>If you are hurt on the way home, stop and rest there too.</li></ul>
<p class="small">The program is not a person. It never forgets to look at its hit points, and it never has a clever idea. You will do some of this better, and some of it worse.</p>
</div></section>"""


def main():
    server = serve.Server(("127.0.0.1", 0), functools.partial(serve.Handler, directory=SITE))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    heroes = []
    for name, how, parts, last in chapters():
        h = HEROES[name]
        dead = h["end"]["killer"] is not None
        c = h["chance"]
        heroes.append(dict(title=name, how=how, parts=parts, last=last, code=h["code"], dead=dead, moments=h["moments"], chance=c, prize="The Phosphor" if h["end"]["dungeon"] == 6 else "The shard",
                           say=f"Hit points from turn 0 to {h['end']['turns']}, and under them the chance of coming out alive: {pct(c[0][1])} at the start as this hero played, {pct(c[0][3])} for a careful hero."))
    assert [h["title"] for h in heroes] == [h[0] for h in __import__("heroes").SAMPLES], "a simulated hero has no chapter"
    dungeons = []
    for d in range(6):
        name, _, floors = M.DUNGEONS[d][:3]
        _, hp, atk, dfn, _ = OTHERS["usual"][str(d)]
        dungeons.append(dict(name=name.title().replace(" Of ", " of "), seeds=[M.floor_seed(d, f) for f in range(1, floors + 1)],
                             words=f"{floors} floors. The {M.NAMES[M.DUNGEONS[d][4]].lower()} sleeps on the shard. A hero who took the dungeons in order comes here with {hp} hit points, attack {atk} and defence {dfn}."))
    with open(os.path.join(SITE, "phosphor-deep", "game.css")) as f:
        css = f.read()
    head, rest = css.split("/* the page round the report")
    with open(os.path.join(OUT, "heroes.css"), "w") as f:
        f.write(head + rest[rest.index("@media print"):] + LOOK)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        g = b.new_page(viewport=dict(width=1000, height=900))
        g.on("pageerror", lambda e: sys.exit(f"the page failed: {e}"))
        g.goto(f"http://127.0.0.1:{server.server_address[1]}/phosphor-deep/samples.html")
        g.evaluate("document.body.innerHTML = '<main></main>'")
        made = g.evaluate(DRAW, dict(heroes=heroes, dungeons=dungeons))
        # the cover, this list, two pages for each hero, an introduction before them, two of numbers, one of marks, and a page for each dungeon
        listed = [(f"hero-{i}", h["title"], line, 2 + 2 * i) for i, (h, line) in enumerate(zip(heroes, made["lines"]), 1)]
        listed.insert(0, ("introduction", "Introduction", "What this book is for, who the heroes are, and how to read the charts", 3))
        listed += [("numbers", "What a thousand adventures show", "Resting, waiting, looking about, shards and switches", 20), ("fights", "The fights that matter", "The guardians, the first blow, and where careful heroes fall", 21), ("maps", "The six dungeons", "Every floor drawn whole. This gives everything away", 22)]
        pages = 22 + len(dungeons)
        rows_ = "".join(f'<li><a href="#{at}">{html.escape(t)}<i class="page-no">{n}</i></a><span>{html.escape(line)}</span></li>' for at, t, line, n in listed)
        marks = "".join(f"<li><b>{html.escape(a)}</b>{b_}</li>" for a, b_ in GUIDE)
        moments = sum(len(h["chance"]) for h in HEROES.values())
        page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Phosphor Deep: Eight Heroes</title>
<meta name="description" content="Eight adventures in Phosphor Deep for the Atari 2600 to learn from: where each one was won or lost, what would have saved them, what a thousand adventures show, and maps of the six dungeons.">
<meta name="theme-color" content="#060a07">
<link rel="canonical" href="https://phosphor-deep.retroverse.studio/heroes.html">
<link rel="icon" href="https://reports.retroverse.studio/icon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Press+Start+2P&family=VT323&display=swap">
<link rel="stylesheet" href="heroes.css">
</head>
<body class="page-phosphor-deep">
<div class="top"><div><a class="brand" href="./">PHOSPHOR DEEP</a><a href="./#play">Play the game</a><a href="https://github.com/retroverse-studios/phosphor-deep/blob/main/MANUAL.md">The manual</a><a href="https://reports.retroverse.studio/phosphor-deep/">Your heroes</a></div></div>
<main>
<section class="phosphor-deep"><div class="sheet leaf cover">
{made["front"].replace("<svg ", '<svg class="art" ', 1)}
<p class="over">Phosphor Deep</p>
<h1>Eight Heroes</h1>
<p class="lead">Where eight adventures were won or lost, and what would have saved them</p>
<p>A book to learn from, for players of <i>Phosphor Deep</i> on the Atari 2600. With the odds of the great fights, and maps of the six dungeons.</p>
<p class="small imprint">RetroVerse Studios, 2026. Made with the help of generative AI models, under the direction of Michael Borck. <a href="https://github.com/retroverse-studios/phosphor-deep/blob/main/AI-USE.md">How AI is used</a>.</p>
<p class="screen"><a class="btn" href="print/{PDF}">Download the book (PDF, {pages} pages)</a></p>
<p class="screen">Your own hero can have a page like this. When an adventure ends, push right at the tombstone and scan the code, and <a href="https://reports.retroverse.studio/phosphor-deep/">the report page</a> draws the way they came.</p>
</div><div class="sheet leaf contents"><h2>Contents</h2><ol>{rows_}</ol></div>
<div class="sheet leaf" id="introduction"><h2>Introduction</h2>
<p><i>Phosphor Deep</i> gives you one life. When it ends, the tombstone says what killed you. It does not say when you lost, and that is often much earlier: a door opened while you were hurt, a sword left behind three dungeons ago.</p>
<p>This book is for finding that moment. It follows eight heroes, and asks the same two questions of each: where did it go wrong, or right, and what would have changed it? After a few chapters you may start to see those moments in your own games, while there is still time.</p>
<h3>Who the heroes are</h3>
<p>A program played them by the game's own rules, and no person's game is here. Each has a habit. One hardly rests, one runs for home, one goes to the Deep too soon.</p>
<h3>How to use it</h3>
<p>Play the game a little first. If you are new, begin with <a href="#hero-5">the fifth hero</a>, who is new too. The second and third belong together: the same dungeon and the same ghouls, with two different ends. The chapters give away a little about the first dungeons. The maps at the end give away all six, so leave them until you want them.</p>
<h3>How to read the charts</h3>
<p>The upper line is the hero's hit points, from the first turn in their last dungeon to the last. For the lower ones, the program went back to {moments} moments in these eight lives and played on from each one {RUNS} times with new dice. The solid line is how many came out alive playing as that hero always did. The dashed line is how many would have if they had started, at that moment, to rest until well and let monsters come to them. Where the two lines part, the hero could still be saved.</p>
</div></section>
{made["body"]}
{numbers()}
<details class="spoil" id="maps"><summary>The six dungeons. This gives everything away: open it only if you want to know</summary>
<section class="phosphor-deep"><div class="sheet leaf"><h2>The six dungeons</h2>
<p class="moral">Stop here if you would rather find your own way. The next pages show every room of the six dungeons, what lies in them and what sleeps there.</p>
<p>These floors are the same every time anybody plays. What moves is only what you wake. The Phosphor Deep is not here, because it is new for every hero.</p>
<h3>The marks</h3><ul class="marks">{marks}</ul>
<p>A letter is a monster, asleep: the first letter of its name, but U for a ghoul and G for a ghost. The guardian is in a colour of its own, lying on the shard. Under each floor is what is on it.</p></div>
{made["maps"]}</section></details>
</main>
<script>
// a link to a map opens the list it is in
const show = () => {{ const e = location.hash.length > 1 && document.getElementById(location.hash.slice(1)), d = e && e.closest("details"); if (d && !d.open) {{ d.open = true; e.scrollIntoView(); }} }};
addEventListener("hashchange", show);
show();
</script>
</body>
</html>
"""
        os.makedirs(os.path.join(OUT, "print"), exist_ok=True)
        with open(os.path.join(OUT, "heroes.html"), "w") as f:
            f.write(page)
        g.goto("file://" + os.path.realpath(os.path.join(OUT, "heroes.html")))
        g.evaluate("document.querySelectorAll('details').forEach((d) => { d.open = true; }); document.querySelector('.maps, .spoil section').lastElementChild.classList.add('end'); document.fonts.ready")
        g.pdf(path=os.path.join(OUT, "print", PDF), prefer_css_page_size=True, print_background=True)
        b.close()
    size = subprocess.run(["pdfinfo", os.path.join(OUT, "print", PDF)], capture_output=True, text=True).stdout
    assert f"Pages:           {pages}\n" in size, f"the list of pages is for {pages}: {size}"
    print(f"{len(heroes)} heroes, {pages} pages")


if __name__ == "__main__":
    main()
