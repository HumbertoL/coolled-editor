"""Frame 4 of the rotoscoped sleigh: stained glass.

Every lit pixel of the reference is kept as a pane of glass (the houses are
re-glazed in alternating colours), each solid shape is ringed with black
leading, and the night sky is cut into irregular Voronoi panes of blue glass
separated by 1px lead lines.
"""
import random

from jtkit import colors as C

STYLE = "Stained glass"

W, H = 96, 16
HOUSE_GLASS = [C.GREEN, C.MAGENTA, C.CYAN]
SKY_GLASS = [C.BLUE, C.BLUE, C.BLUE, C.MAGENTA]


def _components(lit):
    seen, comp = {}, []
    for start in lit:
        if start in seen:
            continue
        stack, members = [start], []
        seen[start] = len(comp)
        while stack:
            x, y = stack.pop()
            members.append((x, y))
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    n = (x + dx, y + dy)
                    if n in lit and n not in seen:
                        seen[n] = len(comp)
                        stack.append(n)
        comp.append(members)
    return seen, comp


def draw(c, ref):
    lit = {(x, y): ref.get(x, y) for x in range(W) for y in range(H)
           if ref.get(x, y) != C.BLACK}
    owner, comps = _components(lit)

    # Re-glaze house bodies: each run of roof columns is one house.
    house_of, house, prev = {}, -1, False
    for x in range(W):
        has = any((x, y) in lit for y in range(12, H))
        if has and not prev:
            house += 1
        if has:
            house_of[x] = house
        prev = has

    for (x, y), col in lit.items():
        if y >= 10 and col == C.BLUE and x in house_of:
            col = HOUSE_GLASS[house_of[x] % len(HOUSE_GLASS)]
        c.pixel(x, y, col)

    # Lead: sky pixels touching any solid shape (3+ pixels) become black.
    def solid(p):
        return p in lit and len(comps[owner[p]]) >= 3

    lead = set()
    for x in range(W):
        for y in range(H):
            if (x, y) in lit:
                continue
            if any(solid((x + dx, y + dy)) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                lead.add((x, y))

    # Sky panes: Voronoi cells from fixed seeds, stretched horizontally.
    rng = random.Random(4)
    seeds = []
    for i in range(14):
        sx = i * 7 + rng.randint(0, 5)
        sy = rng.randint(0, 10)
        glass = SKY_GLASS[rng.randrange(len(SKY_GLASS))]
        seeds.append((sx, sy, glass if sx > 36 else C.BLUE))

    def region(x, y):
        return min(range(len(seeds)),
                   key=lambda i: (x - seeds[i][0]) ** 2 + 2.5 * (y - seeds[i][1]) ** 2)

    reg = {(x, y): region(x, y) for x in range(W) for y in range(H)}
    for x in range(W):
        for y in range(H):
            if (x, y) in lit or (x, y) in lead:
                continue
            r = reg[(x, y)]
            border = any(reg.get((x + dx, y + dy), r) != r for dx, dy in ((1, 0), (0, 1)))
            c.pixel(x, y, C.BLACK if border else seeds[r][2])
