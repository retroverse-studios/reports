"""The game's own pictures, from lot-and-block/grow-test/tools/town.py, for the page: site/lot-and-block/tiles.js

    python3 tools/tiles.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lot-and-block", "grow-test", "tools"))
import town     # noqa: E402

with open(os.path.join(HERE, "..", "site", "lot-and-block", "tiles.js"), "w") as f:
    f.write("// The game's own pictures: 8 rows of 8 dots, a byte a row. Written by tools/tiles.py from lot-and-block/grow-test/tools/town.py.\nexport default {\n")
    for name, text in town.PICS.items():
        f.write(f"  {name}: {town.rows_of(text)},\n")
    f.write("};\n// A road, by which of its neighbours are road: 1 north, 2 east, 4 south, 8 west.\nexport const ROADS = [\n")
    for mask in range(16):
        f.write(f"  {town.road_rows(mask)},\n")
    f.write("];\n")
