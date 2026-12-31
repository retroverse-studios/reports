"""The shortest ways through each wreck of Wake Diver, for the book: build/dive-legs.json. python3 -B tools/dive_legs.py"""
import json
import os
import subprocess
import sys
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dives as D          # noqa: E402

BUILD = os.path.join(D.HERE, "..", "build")


def far(start, wires):
    """Swims from start to every square, through doorways and ladders, with nothing in the way."""
    V, T, seen, todo = D.V, D.T, {start: 0}, deque([start])
    while todo:
        p = todo.popleft()
        for step in V.STEP:
            q = p + step
            if T.GRID[q]:
                continue
            q = wires.get(q, q)
            q = q ^ 128 if q in V.ladders() else q
            if q not in seen:
                seen[q] = seen[p] + 1
                todo.append(q)
    return seen


def one(n):
    D.wreck(n)
    V, T, out = D.V, D.T, []
    tool, down = V.find("H"), V.find("D") ^ 128                # down: where the ladder puts you in the hold
    for wires in (T.WIRES if V.DOORS else [{}]):
        s, t, d, c = far(T.START, wires), far(tool, wires), far(down, wires), far(T.CHEST, wires)
        out.append(dict(chest=s[T.CHEST], tool=s[tool], hold=s[down], tool_hold=t[down], hold_chest=d[T.CHEST], home=c[T.START], tool_chest=t[T.CHEST]))
    return dict(wreck=n, open=sum(not g for g in T.GRID), seconds=[[round(v / 60, 2) for v in V.air_time(m)] for m in (V.DEPTHS or [None])], depths=V.DEPTHS or [V.DEPTH], legs=out)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(json.dumps(one(int(sys.argv[1]))))
    else:
        got = [json.loads(subprocess.run([sys.executable, "-B", __file__, str(n)], capture_output=True, text=True, check=True).stdout.splitlines()[-1]) for n in range(6)]      # a program a wreck
        with open(os.path.join(BUILD, "dive-legs.json"), "w") as f:
            json.dump(got, f)
        for g in got:
            print(g)
