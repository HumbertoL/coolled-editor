"""Frame 3 of the rotoscoped sleigh: pointillism.

Every lit pixel of the reference is re-stippled as a dot of pure colour that
the eye mixes optically: the reindeer and sleigh become yellow/red dots
(read as warm orange-gold), the rooftops a blue field flecked with magenta and
cyan with a few bare gaps inside, the moon yellow speckled white.  The night
sky gets a faint scatter of blue and magenta dots.  Silhouette edges are kept
solid so the shapes stay in place.
"""
import random

from jtkit import colors as C

STYLE = "Pointillism"

W, H = 96, 16
BLACK = (0, 0, 0)
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def _pick(rng, weights):
    r = rng.random()
    for color, w in weights:
        r -= w
        if r < 0:
            return color
    return weights[-1][0]


def draw(c, ref):
    rng = random.Random(303)

    def lit(x, y):
        return 0 <= x < W and 0 <= y < H and ref.get(x, y) != BLACK

    for y in range(H):
        for x in range(W):
            p = ref.get(x, y)
            if p == BLACK:
                # sparse stipple in the sky only, never in gaps between houses
                if y < 8:
                    color = _pick(rng, [(C.BLUE, 0.05), (C.MAGENTA, 0.015), (BLACK, 1)])
                    if color != BLACK:
                        c.pixel(x, y, color)
                continue
            interior = all(lit(x + dx, y + dy) for dx, dy in N4)
            if p == C.WHITE or p == C.CYAN:
                c.pixel(x, y, p)  # stars, snow lines, antlers stay as bright points
            elif p == C.YELLOW and x >= 80 and y <= 6:
                c.pixel(x, y, _pick(rng, [(C.WHITE, 0.12), (C.RED, 0.06), (C.YELLOW, 1)]))
            elif p == C.YELLOW and y < 9:
                # reindeer + sleigh: warm optical mix of yellow and red dots
                c.pixel(x, y, _pick(rng, [(C.RED, 0.4), (C.YELLOW, 1)]))
            elif p == C.YELLOW:
                c.pixel(x, y, _pick(rng, [(C.WHITE, 0.1), (C.YELLOW, 1)]))
            elif p == C.BLUE:
                if interior:
                    color = _pick(rng, [(BLACK, 0.2), (C.MAGENTA, 0.15),
                                        (C.CYAN, 0.1), (C.BLUE, 1)])
                else:
                    color = _pick(rng, [(C.MAGENTA, 0.15), (C.BLUE, 1)])
                if color != BLACK:
                    c.pixel(x, y, color)
            elif p == C.RED:
                c.pixel(x, y, _pick(rng, [(C.MAGENTA, 0.3), (C.RED, 1)]))
            else:
                c.pixel(x, y, p)
