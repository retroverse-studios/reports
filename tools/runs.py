"""Points & Crossings' page: the places as the page draws them, and runs played by a program to look at.

    python3 tools/runs.py rules      writes site/points-and-crossings/edition-N.js, from the repo beside this one
    python3 tools/runs.py play       plays 16 runs on the cartridge itself, about three minutes on a quiet computer
    python3 tools/runs.py            writes site/points-and-crossings/samples.html, with a QR code for each, and build/runs.json

The player is the game repo's tools/runs.mjs. It runs the cartridge, sees what is on the screen a little late, and
sometimes does the wrong thing. Nothing here is from a real person's run. build/runs.json has every run, as it was
counted from outside, for tests/runs.mjs.

A link says which edition of the rules it was made with, so an edition that has been written is never changed:
the program stops if it would be.
"""
import html
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, "..", "site", "points-and-crossings")
BUILD = os.path.join(HERE, "..", "build")
GAME = os.environ.get("POINTS", os.path.join(HERE, "..", "..", "points-and-crossings"))
sys.path.insert(0, os.path.join(GAME, "tools"))
import report as R                                      # noqa: E402

NAMES = {"city": ("The city", "the city", ["a barrier", "a train", "a person"]), "safari": ("Safari", "the safari", ["a log", "an elephant", "a zebra"]),
         "water": ("Water", "the water", ["a shark", "a speedboat", "an octopus"]), "mountain": ("Mountain", "the mountain", ["a log", "a skier", "a snowman"]),
         "space": ("Space", "space", ["a barrier", "a flying saucer", "an alien"])}
# Steps a frame at the start and at the end of each place, from the game's SPEC.md. After the sixth it stays the same.
SPEEDS = [[1.25, 2.02], [1.56, 2.34], [1.88, 2.65], [2.19, 2.96], [2.5, 3], [2.63, 3]]
PARTS, WORKERS = 16, 4


def rules():
    import tables as T
    inks = json.load(open(os.path.join(GAME, "tools", "palette.json")))
    model = json.load(open(os.path.join(GAME, "build", "gen", "model.json")))

    def rgb(v):
        return inks[v >> 1]

    def bands(colours):                     # the sky, as [colour, how many lines]
        out = []
        for c in colours:
            if out and out[-1][0] == rgb(c):
                out[-1][1] += 1
            else:
                out.append([rgb(c), 1])
        return out

    def picture(p):                         # rows from the top, each [its dots, its colour]
        rows = [[t.replace(" ", "."), rgb(c)] for t, c in p["rows"]][::-1]
        while rows and "X" not in rows[0][0]:
            rows.pop(0)
        return rows
    places = []
    for p, pics in zip(T.PLACES, model["pictures"]):
        name, the, hits = NAMES[p["name"]]
        ground = [[rgb(a[len(a) // 3]), rgb(b[len(b) // 3])] for a, b in p["ground"]]
        places.append(dict(name=name, the=the, hits=hits, sky=[bands(s) for s in p["sky"]], ink=[rgb(c) for c in p["ink"]], skyline=p["skyline"],
                           ground=ground, art=[picture(pics[k][-1]) for k in ("fence", "fast", "slow")]))
    data = dict(places=places, speeds=SPEEDS)
    text = f"// made by tools/runs.py rules, from the points-and-crossings repo. Never changed: old links need it.\nexport default {json.dumps(data, separators=(',', ':'))};\n"
    path = os.path.join(SITE, f"edition-{R.EDITION}.js")
    if os.path.exists(path) and open(path).read() != text and "again" not in sys.argv:
        sys.exit(f"{path} would change. Give the rules a new edition in the game's tools/report.py.")
    with open(path, "w") as f:
        f.write(text)
    print(os.path.relpath(path), len(text), "bytes")


def play():
    each = PARTS // WORKERS
    going = [subprocess.Popen(["node", os.path.join(GAME, "tools", "runs.mjs"), str(i * each), str(each)], cwd=GAME) for i in range(WORKERS)]
    if any([g.wait() for g in going]):
        sys.exit("a run failed")
    os.makedirs(BUILD, exist_ok=True)
    runs = [r for i in range(WORKERS) for r in json.load(open(os.path.join(GAME, "build", f"runs-{i * each}.json")))]
    with open(os.path.join(BUILD, "runs.json"), "w") as f:
        json.dump(runs, f)
    print(len(runs), "runs")


def code(link):
    """The link's QR code as an SVG, the cartridge's own squares."""
    g = R.code(link)
    n = R.qr.SIZES[R.KIND][0]
    path = "".join(f"M{x + 4} {y + 4}h1v1h-1z" for y in range(n) for x in range(n) if g[y][x])
    return f'<svg class="qr" viewBox="0 0 {n + 8} {n + 8}" role="img" aria-label="QR code of this run"><path fill="#fff" d="M0 0h{n + 8}v{n + 8}H0z"/><path d="{path}"/></svg>'


def coins(r):                                # in the whole run, as the link has it
    v = R.read(r["link"])
    return (v[12] >> 4) * 100 + int(f"{v[10]:x}")


def main():
    runs = json.load(open(os.path.join(BUILD, "runs.json")))
    by = sorted(runs, key=lambda r: r["far"])
    print([r["far"] for r in by])
    home = [r for r in by if r["chosen"] == 0]
    want = [("The farthest", by[-1]), ("A usual run", home[len(home) // 2]), ("A short one", home[len(home) // 8]),
            ("The most crashes", max(by, key=lambda r: len(r["crashes"]))), ("The most jumps", max(by, key=lambda r: r["jumps"])),
            ("Started at night", next(r for r in by[::-1] if r["chosen"] & 1)), ("Started somewhere else", next(r for r in by[::-1] if r["chosen"] > 1 and not r["chosen"] & 1)),
            ("The most coins", max(by, key=coins))]
    # Eight of them, and no two the same: then the best of each kind of player that is not here yet.
    for kind, name in (('careful, and leaves the coins', 'A careful one'), ('after every coin', 'After every coin'), ('quick', 'A quick one'), ('steady', 'A steady one'), ('new to it', 'New to it')):
        want += [(name, r) for r in by[::-1] if r['player'] == kind and all(r is not w for _, w in want)][:1]
    rows, had = [], set()
    for name, r in want:
        if r["link"] in had or len(rows) == 8:
            continue
        had.add(r["link"])
        start = NAMES[list(NAMES)[r["chosen"] >> 1]][1] + (" at night" if r["chosen"] & 1 else "")
        what = f"{r['far']:,} steps from {start}, {coins(r)} coins, {len(r['crashes'])} crash{'es' if len(r['crashes']) > 1 else ''}. The player: {r['player']}"
        rows.append(f'<li><a href="./#{r["link"]}">{html.escape(name)}</a><span>{what}</span>{code(r["link"])}</li>')
    page = f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Simulated runs</title><link rel="icon" href="../icon.svg" type="image/svg+xml"><link rel="stylesheet" href="../fonts/fonts.css"><link rel="stylesheet" href="../shell.css"><link rel="stylesheet" href="game.css">
<body class="page-points-and-crossings"><header class="top"><div class="wrap"><a class="brand" href="./">Points &amp; Crossings: your runs</a></div></header>
<main class="wrap"><h1>Simulated runs</h1><p>A program played these on the cartridge itself. Nobody's real run is here: "you" is the program. Open one, or point a phone's camera at its code.</p>
<ul class="samples">{''.join(rows)}</ul></main><footer class="wrap small"><p>Made with the help of generative AI models, under the direction of Michael Borck. <a href="../ai-use.html">How AI was used</a>.</p></footer></body></html>"""
    with open(os.path.join(SITE, "samples.html"), "w") as f:
        f.write(page)
    print(len(rows), "samples")


if __name__ == "__main__":
    {"rules": rules, "play": play}.get((sys.argv[1:] or [""])[0], main)()
