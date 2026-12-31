"""Parties of Pick & Mix for its report page.

    python3 tools/parties.py rules   fetch the sweets, the games and the bags from the game's repo
    python3 tools/parties.py         write the samples page, and make up parties for the tests

The eight samples were played on the cartridge by its own computer players: they are the parties of
the game's guide, from art/parties.json in its repo. The parties for the tests are made up: a program
gives each player some luck and some skill and hands out the medals by the cartridge's rules.
"""
import html, json, os, random, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.join(HERE, '..', '..', 'pick-and-mix')
SITE = os.path.join(HERE, '..', 'site', 'pick-and-mix')
sys.path.insert(0, os.path.join(GAME, 'tools'))
import report as R                          # noqa: E402

GAMES = [('Hold it', 'hold'), ('How many?', 'many'), ('Hot potato', 'potato'), ('Shoot-out', 'shoot'), ('Duck shoot', 'duck'), ('Hacky sack', 'sack'),
         ('Catch', 'catch'), ('Stack', 'stack'), ('Copy me', 'copy'), ('Secret doors', 'doors'), ('All together', 'together'), ('Outbid', 'outbid')]
BAGS, ROUNDS, TURNS = ['ASSORTED', 'ONE BUTTON', 'HEADS', 'HANDS'], [3, 5, 10, 15], [3, 4, 6, 8]
SWEETS = [('Lolly', 'lolly'), ('Toffee', 'toffee'), ('Jelly', 'baby'), ('Allsort', 'allsort')]


def numbers(asm, label, most):               # the .byte lines after a label
    text = re.split(rf'^{label}\b.*\n', asm, maxsplit=1, flags=re.M)[1]
    out = []
    for ln in text.splitlines():
        if not re.match(r'\s+\.byte', ln):
            break
        out += [int(v[1:], 2) if v[0] == '%' else int(v) for v in re.sub(r';.*', '', ln).split('.byte')[1].strip().split(',')]
    return out[:most]


def rules():
    import site_art as A
    asm = open(os.path.join(GAME, 'cart', 'pick-and-mix.asm')).read()
    lo, hi = (numbers(asm, k, 4) for k in ('BagLo', 'BagHi'))
    assert numbers(asm, 'Rounds', 4) == ROUNDS and numbers(asm, 'LRounds', 4) == TURNS and len(lo) == len(hi) == 4
    rows = lambda t: t.strip().split('\n')
    data = dict(sweets=[dict(name=n, ink=A.PLAYERS[k][0], dots=rows(A.PLAYERS[k][1])) for n, k in SWEETS],
                games=[dict(name=n, dots=rows(A.GAMES[k])) for n, k in GAMES],
                bags=[dict(name=n, games=[i for i in range(12) if (hi[b] << 8 | lo[b]) >> i & 1]) for b, n in enumerate(BAGS)], rounds=ROUNDS, turns=TURNS)
    text = f"// made by tools/parties.py rules, from the pick-and-mix repo. Never changed: old links need it.\nexport default {json.dumps(data, separators=(',', ':'))};\n"
    path = os.path.join(SITE, f'edition-{R.EDITION}.js')
    if os.path.exists(path) and open(path).read() != text and 'again' not in sys.argv:
        sys.exit(f"{path} would change. Give the rules a new edition in the game's tools/report.py.")
    with open(path, 'w') as f:
        f.write(text)
    print(len(text), 'bytes', [b['games'] for b in data['bags']])


WORTH = [3, 2, 1]


def party(seed, skill, cpus=(), board=0, bag=0, many=2, level=1, plugged=0, passed=0, mix=0):
    d, n = random.Random(seed), len(skill)
    medals, points, games, turns = [[0] * 4 for _ in range(3)], [0] * 4, 0, 0

    def everybody():
        nonlocal games
        games += 1
        did = [d.gauss(s, 1) for s in skill]
        for i, v in enumerate(did):
            place = sum(o > v for o in did)
            if n == 2 and v < -1.6:
                continue                     # out of it, and nothing for that when two are playing
            if place < 3:
                medals[place][i] += 1
                points[i] += WORTH[place]

    def settled():
        return sorted(((points[i], medals[0][i]) for i in range(n)), reverse=True)
    if board:
        for i in list(range(4)) * TURNS[many]:
            kind = d.choice('YYYYRRRBBB')
            if kind == 'Y':
                everybody()
            elif kind == 'B':
                points[i] += 3 * (d.gauss(skill[i], 1) > .1)
            else:
                o = d.choice([k for k in range(4) if k != i])
                points[i if d.gauss(skill[i], 1) > d.gauss(skill[o], 1) else o] += 3
    else:
        while games < ROUNDS[many]:
            everybody()
    while settled()[0] == settled()[1]:
        everybody()
    if bag < 4:
        inside = [i for i, (_, k) in enumerate(GAMES) if i in inbag(bag)]
    elif bag == 4:
        inside = [i for i in range(12) if mix >> 11 - i & 1]
    else:
        inside = [bag - 5]
    seats = [0 if i >= n else 2 if i in cpus else 1 for i in range(4)]
    r = dict(golds=medals[0], silvers=medals[1], bronzes=medals[2], points=points, seats=seats, board=board, bag=bag, many=many, level=level, passed=passed,
             mix=mix, games=games, last=d.choice(inside), plugged=plugged, chance=d.getrandbits(16))
    return dict(r, link=R.link(r))


def inbag(b):
    text = open(os.path.join(SITE, 'edition-1.js')).read()
    return json.loads(text.split('export default ')[1].rstrip(';\n'))['bags'][b]['games']


def played():
    return [(p['title'], p['link']) for p in json.load(open(os.path.join(GAME, 'art', 'parties.json')))]


def made_up():
    want = [('A close party for four', party(8, [.3, .3, 0, 0], plugged=0b010100)), ('One of them ran away with it', party(3, [0, -.3, 1.6, .1], many=1, level=0, bag=1, plugged=0b010100)),
            ('Two players', party(5, [.2, .2], many=2, bag=0)), ('One person and the computer', party(11, [0, .4], cpus=(1,), many=1, bag=3)),
            ('The board', party(21, [.3, 0, .2, 0], board=1, many=2, plugged=0b010100, level=2)), ('The board, and the computer won', party(17, [0, -.2, .9, .2], cpus=(2, 3), board=1, many=1)),
            ('A bag they mixed, with paddles', party(29, [0, .5, .2, -.9], bag=4, many=3, mix=0b101101100011, plugged=0b000011)), ('Hot potato and nothing else, one joystick', party(4, [0, .4, .1], bag=7, many=1, passed=1))]
    return want


def qr(link):
    g = R.code(link)
    n = len(g)
    path = ''.join(f'M{x + 4} {y + 4}h1v1h-1z' for y in range(n) for x in range(n) if g[y][x])
    return f'<svg class="qr" viewBox="0 0 {n + 8} {n + 8}" role="img" aria-label="QR code of this party"><path fill="#fff" d="M0 0h{n + 8}v{n + 8}H0z"/><path d="{path}"/></svg>'


def main():
    rows, names = [], [n for n, _ in SWEETS]
    for name, r in played():
        who = sorted((i for i in range(4) if r['seats'][i]), key=lambda i: (-r['points'][i], -r['golds'][i]))
        what = ', '.join(f"{names[i]} {r['points'][i]}" for i in who)
        rows.append(f'<li><a href="./#{r["link"]}">{html.escape(name)}</a><span>{what}</span>{qr(r["link"])}</li>')
    page = f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Eight parties</title><link rel="icon" href="../icon.svg" type="image/svg+xml"><link rel="stylesheet" href="../fonts/fonts.css"><link rel="stylesheet" href="../shell.css"><link rel="stylesheet" href="game.css">
<body class="page-pick-and-mix"><header class="top"><div class="wrap"><a class="brand" href="./">Pick &amp; Mix: your parties</a></div></header>
<main class="wrap"><h1>Eight parties</h1><p>The cartridge's own computer players played these, one in every seat. Open one, or point a phone's camera at its code. What decided each of them is in <a href="https://pick-and-mix.retroverse.studio/guide.html">the guide</a>.</p>
<ul class="samples">{''.join(rows)}</ul></main><footer class="wrap small"><p>Made with the help of generative AI models, under the direction of Michael Borck. <a href="../ai-use.html">How AI was used</a>.</p></footer></body></html>"""
    with open(os.path.join(SITE, 'samples.html'), 'w') as f:
        f.write(page)
    os.makedirs(os.path.join(HERE, '..', 'build'), exist_ok=True)
    many = [r for _, r in played() + made_up()]
    d = random.Random(1)
    for i in range(400):
        n, board = d.choice([2, 3, 4, 4]), d.random() < .4
        n = 4 if board else n
        many.append(party(1000 + i, [d.gauss(0, .7) for _ in range(n)], cpus=tuple(range(d.randint(1, n), n)), board=int(board), bag=(b := d.randrange(17)), many=d.randrange(4), level=d.randrange(3),
                          plugged=d.randrange(64), passed=d.randrange(2), mix=d.randrange(1, 4096) if b == 4 else 0))
    json.dump(many, open(os.path.join(HERE, '..', 'build', 'parties.json'), 'w'))
    print(len(rows), 'samples,', len(many), 'to test with')


if __name__ == '__main__':
    rules() if sys.argv[1:2] == ['rules'] else main()
