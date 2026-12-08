"""Frame 19: glitch art -- RGB channels split sideways, broken scan bands."""

import random

from jtkit import colors as C

STYLE = "Glitch art"

W, H = 96, 16
# Rows torn sideways by one pixel (keeps silhouettes within a pixel),
# and the direction of each tear.
BANDS = {3: 1, 6: -1, 13: 1, 14: 1}
# Rows that become a broken scan line of noise in the empty sky.
NOISE_ROWS = (1, 7)


def draw(c, ref):
    rng = random.Random(1919)

    def src(x, y):
        x -= BANDS.get(y, 0)
        if 0 <= x < W:
            return ref.get(x, y)
        return C.BLACK

    def lit(x, y):
        return 0 <= x < W and src(x, y) != C.BLACK

    for y in range(H):
        for x in range(W):
            r, g, b = src(x, y)
            if (r, g, b) == C.BLACK and y < 12:
                # Channel ghosts: red bleeds out to the left, blue/green to the right.
                if lit(x + 1, y) or lit(x + 2, y) and y < 9:
                    r = 1
                elif lit(x - 1, y) or lit(x - 2, y) and y < 9:
                    g, b = 1, 1
            elif (r, g, b) == C.BLUE:
                # House fill: break into misregistered RGB stripes.
                k = (x + 2 * (y in BANDS)) % 5
                (r, g, b) = C.BLUE if k < 4 else C.MAGENTA
            elif (r, g, b) == C.WHITE:
                # Snow caps split: alternate pure channels.
                (r, g, b) = (C.CYAN, C.RED, C.WHITE)[x % 3]
            c.pixel(x, y, (r, g, b))

    # Broken scan lines across empty sky: dashed, channel-coloured noise.
    for y in NOISE_ROWS:
        x = rng.randrange(0, 6)
        while x < W:
            run = rng.randrange(2, 7)
            col = rng.choice((C.RED, C.GREEN, C.BLUE, C.MAGENTA, C.CYAN))
            for i in range(run):
                if x + i < 80 and c.get(x + i, y) == C.BLACK:
                    c.pixel(x + i, y, col)
            x += run + rng.randrange(3, 14)
