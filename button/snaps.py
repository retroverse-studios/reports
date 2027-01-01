"""snaps.py GAME OUT_FOLDER: finished games from the game's own tests, written down for snap.mjs."""
import json, os, sys
STUDIO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
game, out = sys.argv[1:3]
kept = {}


def was(lab):
    m = lab.m
    return dict(over=True, cpu=dict(a=m.a, x=m.x, y=m.y, s=m.sp, p=m.pc, flags=m.n << 7 | m.v << 6 | 0x30 | m.d << 3 | m.i << 2 | m.z << 1 | m.c, irq=False, nmi=False),
                ram=list(m.ram), pia=[200, 0, 64, 0, False], banks=[list(b) for b in m.e3ram], slice=m.e3slice, ramSelect=m.e3bank is not None, ramBank=m.e3bank or 0)


def write(name, want):
    with open(os.path.join(out, name + ".json"), "w") as f:
        json.dump(dict(was=kept.pop("was"), want=want), f)
    print(name, want[:40], flush=True)


if game == "please-go-on":
    sys.path.insert(0, os.path.join(STUDIO, game, "tests"))
    import test_report as T
    from engine import load_book
    note, comp = T.to_note, T.compare

    def to_note(cart):
        kept["was"] = was(cart.lab)
        return note(cart)

    def compare(cart, book, n, asked, turns, lost):
        write(f"pgo-{book.id}-{sum(asked)}", T.report.pack(book, n, asked, turns, lost)[0])
        return comp(cart, book, n, asked, turns, lost)
    T.to_note, T.compare = to_note, compare
    for n in (int(v) for v in sys.argv[3].split(",")):
        book = load_book(T.cartlab.ROOT / "books" / T.cartlab.SHELF[n])
        print(T.played(n, list(book.endings)[n % len(book.endings)], n, 0 if n % 2 else 14)[0][-1])
elif game == "last-lamp-down":
    import random
    os.chdir(os.path.join(STUDIO, "lamp-down"))
    sys.path.insert(0, "tests")
    import test_report as T
    for n in range(int(sys.argv[3])):
        rnd = random.Random(n + 70)
        lab = T.labtest.Lab(T.ROM + ".bin", T.ROM + ".sym")
        lab.frames(20)
        for i in range(lab.sym["ST_END"]):
            if not lab.sym["ST_MAGIC"] <= i < lab.sym["ST_MAGIC"] + 2:
                T.keep(lab, "ST_TRACK", rnd.randrange(256), i)
        lab.m.ram[lab.sym["nextroom"] & 0x7F] = lab.sym["R_CARD"]
        lab.frames(60)
        kept["was"] = was(lab)
        write(f"lld-{n}", T.report.letters(T.report.data(lab.m.e3ram[1])))
else:
    os.chdir(os.path.join(STUDIO, game, "game-colour"))
    sys.path.insert(0, "tests")
    import test_report as T
    menu, wrong, k = T.to_menu, T.T.code_wrong, [0]

    def to_menu(t):
        got, press = menu(t), t.lab.press          # the test puts its game in the memory now, and then goes down the menu

        def down(*a, **kw):
            t.lab.press = press
            kept["was"] = was(t.lab)
            return press(*a, **kw)
        t.lab.press = down
        return got

    def code_wrong(lab, want, *a, **kw):
        if "was" in kept:
            k[0] += 1
            write(f"sc-{sys.argv[3]}-{k[0]}", want)
            if k[0] == 3:
                sys.exit()
        return wrong(lab, want, *a, **kw)
    T.to_menu, T.T.code_wrong = to_menu, code_wrong
    print(T.PARTS[sys.argv[3]][0](*T.PARTS[sys.argv[3]][1:]))
