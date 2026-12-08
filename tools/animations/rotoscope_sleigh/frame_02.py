"""Frame 2 of the rotoscoped sleigh: neon-sign tubes over a dark sky."""

from jtkit import colors as C

STYLE = "Neon sign"

W, H = 96, 16
SKY_ROWS = 9  # rows 0-8 are sky; houses start at row 9


def _lit(p):
    return p != (0, 0, 0)


def draw(c, ref):
    get = ref.get
    # Classify reference pixels.
    subject = {}  # (x, y) -> colour for sleigh / reindeer / moon
    houses = set()
    features = set()  # windows, doors, chimneys inside houses
    for y in range(H):
        for x in range(W):
            p = get(x, y)
            if not _lit(p):
                continue
            if y >= SKY_ROWS:
                houses.add((x, y))
                if p in ((1, 1, 0), (1, 0, 0)):
                    features.add((x, y))
            elif p != (0, 0, 1) and p != (0, 1, 1):
                subject[(x, y)] = p
    # Drop isolated sky pixels (white stars) from the subject.
    def has_nb(x, y):
        return any((x + dx, y + dy) in subject
                   for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy)
    stars = [k for k in subject if not has_nb(*k)]
    for k in stars:
        del subject[k]

    out = {}

    # Houses: outline tubes only. Roof/edge pixels cyan, features magenta.
    def outline(x, y):
        for dx, dy in ((1, 0), (-1, 0), (0, -1)):
            if (x + dx, y + dy) not in houses and 0 <= x + dx < W:
                return True
        return False

    for (x, y) in houses:
        if (x, y) in features:
            out[(x, y)] = C.MAGENTA
        elif outline(x, y):
            out[(x, y)] = C.CYAN

    # Subject: sleigh/Santa (yellow, red) in magenta, reindeer & antlers
    # (white) in cyan; the moon becomes a magenta ring.
    for (x, y), p in subject.items():
        if p == (1, 1, 1):
            out[(x, y)] = C.CYAN
        elif x >= 70:  # moon: outline ring only
            ring = any((x + dx, y + dy) not in subject
                       for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if ring:
                out[(x, y)] = C.MAGENTA
        else:
            out[(x, y)] = C.MAGENTA

    # Soft blue glow halo around every tube (sky side only).
    halo = set()
    for (x, y) in list(out):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q in out or q in houses or not (0 <= q[0] < W and 0 <= q[1] < H):
                continue
            # Keep the dark alleys between houses dark so they stay separate.
            if q[1] >= SKY_ROWS and not _lit(get(q[0], H - 1)):
                continue
            halo.add(q)
    for q in halo:
        c.pixel(q[0], q[1], C.BLUE)

    # Faint stars: original blue/cyan sky dots stay as tiny blue points.
    for (x, y) in stars:
        c.pixel(x, y, C.BLUE)

    for (x, y), col in out.items():
        c.pixel(x, y, col)
