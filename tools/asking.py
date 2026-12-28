"""What the cases of Please Go On can teach: the study behind the book Eight Cases.

    python3 tools/asking.py        after tools/cases.py. Writes build/asking.json, in about a minute

1. How far from closed. For every state a book can be in, the fewest sentences
   that would close it from there, by any of its endings. Then the eight
   simulated cases are played again, and the number is read after each question.
2. Ways of asking. A program that knows nothing of the plot asks RUNS cases of
   each book for each way in WAYS, one or two words at a time, until the case
   could be closed with one more sentence.
3. Counts from the books: how many of the witnesses answer a word, and what a
   second asking brings.
"""
import json
import os
import random
import statistics
import sys
from collections import deque
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "please-go-on", "tools"))
import engine       # noqa: E402
import report       # noqa: E402
import solve        # noqa: E402

RUNS, MOST = 250, 400
END = -1


def graph(book):
    """The fewest sentences to close the case from every state: {state: number}."""
    wids = list(book.witnesses)
    cands = {w: solve.with_calm(book, w) for w in wids}
    start = (frozenset(book.start), frozenset(), tuple(book.witnesses[w].trust for w in wids), 1)
    # A witness's answer depends on their own trust and not on the others', so it is worked out once.
    known = {}

    def answers(w, held, flags, trust, act):
        k = (w, held, flags, trust, act)
        if k not in known:
            out = set()
            for s in cands[w]:
                if held.issuperset(s):
                    rule, _, _, t = engine.choose(book, w, list(s), flags, trust, act)
                    h2, f2, t2, a2, ending = engine.apply(rule, held, flags, t, act)
                    out.add(END if ending else (h2, f2, t2, a2))
            known[k] = out
        return known[k]

    before, queue, dist, seen = {}, deque([start]), {}, {start}
    while queue:
        st = queue.popleft()
        held, flags, trust, act = st
        for i, w in enumerate(wids):
            for n in answers(w, held, flags, trust[i], act):
                if n == END:
                    dist[st] = 1
                    continue
                nxt = (n[0], n[1], (*trust[:i], n[2], *trust[i + 1:]), n[3])
                if nxt == st:
                    continue
                before.setdefault(nxt, []).append(st)
                if nxt not in seen:
                    seen.add(nxt)
                    queue.append(nxt)
    work = deque(dist)
    while work:
        s = work.popleft()
        for p in before.get(s, ()):
            if p not in dist:
                dist[p] = dist[s] + 1
                work.append(p)
    assert len(dist) == len(seen), "a state with no way out"
    return dist


def state(g):
    return (frozenset(g.held), frozenset(g.flags), tuple(g.trust.values()), g.act)


SMALL = set("I YOU HE SHE ME MY YOUR HIS HER WHAT WHO WHY WHERE WHEN HOW ABOUT AND THE A IS ARE IT THAT THERE TO IN AT NOT WAS WERE DID YES NO KNOW TELL SAID SAW HEARD HAPPENED".split())
WAYS = {
    "any": "Any word, to anybody",
    "new": "A new word goes to all four before anything else",
    "kind": "Any word, with a kind one to a cool witness",
    "both": "A new word to all four, with a kind one to a cool witness",
    "pair": "All of that, and now and then two words together",
}


def ask(book, dist, way, seed):
    """How many questions until one more could close the case, or None in MOST."""
    r, g = random.Random(seed), engine.Game(book)
    wids = list(book.witnesses)
    warm = {w: [] for w in wids}                    # the words this witness was seen to like
    waiting = []
    for n in range(MOST):
        if dist[state(g)] == 1:
            return n
        topics = [w for w in book.words if w in g.held and w not in SMALL]
        if way in ("new", "both", "pair") and waiting:
            wid, word = waiting.pop(0)
        else:
            wid, word = r.choice(wids), r.choice(topics)
        toks = [word]
        if way == "pair" and r.random() < .3:
            toks.append(r.choice(topics))
        if way in ("kind", "both", "pair") and warm[wid] and g.trust[wid] < 5:
            toks.append(r.choice(warm[wid]))
        was, held = g.trust[wid], set(g.held)
        rule = engine.choose(book, wid, toks, g.flags, g.trust[wid], g.act)[0]
        if rule and rule.ending:
            continue
        g.say(wid, toks)
        if g.trust[wid] > was and len(toks) == 1 and word not in warm[wid]:
            warm[wid].append(word)
        waiting += [(w, x) for x in book.words if x in g.held - held and x not in SMALL for w in wids]
    return None


def study(n):
    book = report.load()[n]
    dist = graph(book)
    out = dict(states=len(dist), start=dist[state(engine.Game(book))], cases={}, ways={})
    with open(os.path.join(HERE, "..", "build", "cases.json")) as f:
        samples = json.load(f)["samples"]
    for i, c in enumerate(samples):
        if c["book"] != n:
            continue
        g, far = engine.Game(book), []
        far.append(dist[state(g)])
        for w, words, _ in c["said"]:
            g.say(list(book.witnesses)[w], words.split())
            far.append(0 if g.ending else dist[state(g)])
        out["cases"][i] = far
    for way in WAYS:
        got = [ask(book, dist, way, 1000 * k + n) for k in range(RUNS)]
        done = sorted(x for x in got if x is not None)
        out["ways"][way] = dict(half=statistics.median(x if x is not None else MOST for x in got), done=len(done), fifty=sum(x <= 50 for x in done), hundred=sum(x <= 100 for x in done))
    # counts from the books
    fresh = []
    teach = sorted({x for w in book.witnesses.values() for r in w.rules for x in r.teach} - set(book.start))
    for x in teach:
        fresh.append([w.id for w in book.witnesses.values() if any(x in r.keys or r.all_of and any(x in s for s in r.all_of) for r in w.rules)])
    rules = [r for w in book.witnesses.values() for r in w.rules]
    out["words"] = {x: f for x, f in zip(teach, fresh)}
    # the shortest way to close it, up to the last sentence: is a learned word used on whoever taught it, or on somebody else?
    way = solve.solve(book, solve.with_calm, whole=False)
    g, taught, used = engine.Game(book), {}, set()
    for w, s in solve.ending_path(way, next(iter(way["endings"])))[:-1]:
        had = set(g.held)
        g.say(w, s)
        used |= {(x, taught[x] == w) for x in s if x in taught}
        taught.update({x: w for x in g.held - had})
    out["route"] = dict(same=sorted(x for x, own in used if own), other=sorted(x for x, own in used if not own))
    out["second"] = [sum(len(r.say) > 1 for r in rules), len(rules)]
    out["trust"] = [sum(any(c.name == "trust" for c in r.need) for r in rules if r.teach or r.sets), sum(bool(r.teach or r.sets) for r in rules)]
    out["calm"] = {w.id: sorted(w.calm) for w in book.witnesses.values()}
    out["hard"] = {w.id: sorted(w.hard) for w in book.witnesses.values()}
    return out


def main():
    with ProcessPoolExecutor(4) as pool:
        got = list(pool.map(study, range(4)))
    with open(os.path.join(HERE, "..", "build", "asking.json"), "w") as f:
        json.dump(dict(books=got, runs=RUNS, most=MOST, ways=WAYS), f)
    for b in got:
        print(b["states"], "states, from the start", b["start"], b["second"], b["trust"])
        for k, v in b["ways"].items():
            print("  ", k, v)
        print("  ", b["route"])
        for i, far in b["cases"].items():
            print("  ", i, far)


if __name__ == "__main__":
    main()
