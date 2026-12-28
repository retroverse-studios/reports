"""The decks of Many Worlds for its page: site/many-worlds/edition-N.js, and the paintings.

    python3 tools/worlds.py

A link says which edition of the decks its tale was played with, so an edition
that has been written is never changed: the program stops if it would be.
many-worlds/tools/report.py says when a new one is needed.
"""
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.join(HERE, "..", "..", "many-worlds")
SITE = os.path.join(HERE, "..", "site", "many-worlds")
sys.path.insert(0, os.path.join(GAME, "tools"))
import deck     # noqa: E402
import report   # noqa: E402

ART = {"uneasy-crown": "crown", "neon-alley": "neon", "cat-overlord": "cat", "doom-inc": "doom", "pizza-rocket": "pizza", "landfill-1983": "landfill"}


def main():
    worlds = report.edition_data(deck.load_all()[1])
    build, want = report.EDITIONS[report.EDITION]
    if report.fingerprint(worlds) != want:
        sys.exit("the decks have changed since their edition: see many-worlds/tools/report.py")
    path = os.path.join(SITE, f"edition-{report.EDITION}.js")
    text = f"// Edition {report.EDITION} of the decks of Many Worlds, build {build}. Written by tools/worlds.py. Tales played with it need it, so it never changes.\nexport default " + json.dumps(worlds, separators=(",", ":")) + ";\n"
    if os.path.exists(path) and open(path).read() != text:
        sys.exit(f"{path} is another set of decks. An edition never changes: give the new decks a number of their own")
    with open(path, "w") as f:
        f.write(text)
    for w in worlds:
        name = ART.get(w["folder"])
        if name:
            shutil.copyfile(os.path.join(GAME, "assets", "art", name + ".jpg"), os.path.join(SITE, "art", w["folder"] + ".jpg"))
    print(f"edition {report.EDITION}: {len(worlds)} worlds, {len(text)} bytes")


if __name__ == "__main__":
    main()
