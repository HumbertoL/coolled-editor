"""Frame 9 of the rotoscoped sleigh: a child's crayon drawing.

Traces reference frame 18 pixel by pixel. The sleigh, Santa, reindeer and
rooftop line keep their exact silhouettes; the houses become bright crayon
colours with patchy, unevenly pressed fills, the moon grows kid-style rays,
stars turn into yellow crayon dots and the sky gets a wobbly scribble.
"""

import random

from jtkit import colors as C

STYLE = "Child's crayon drawing"

# Houses as column spans (from the gaps in the reference rooftops).
HOUSES = [(0, 12), (14, 24), (26, 36), (38, 52), (54, 66), (68, 78), (81, 95)]
HOUSE_COLORS = [C.RED, C.GREEN, C.MAGENTA, C.CYAN, C.RED, C.GREEN, C.MAGENTA]


def _house_color(x):
    for (a, b), col in zip(HOUSES, HOUSE_COLORS):
        if a <= x <= b:
            return col
    return C.BLUE


def draw(c, ref):
    rng = random.Random(9)
    W, H = 96, 16

    # 1. Sky scribble: a wobbly blue crayon stroke zig-zagging along the top,
    #    drawn first so everything else sits on top of it.
    for x in range(0, 78):
        if (x // 6) % 2 == 0 and rng.random() < 0.85:  # dashed, skipping crayon
            c.pixel(x, 0, C.BLUE)

    # 2. Trace the reference.
    for x in range(W):
        for yy in range(H):
            r, g, b = ref.get(x, yy)
            col = (r, g, b)
            if col == C.BLACK:
                continue
            if yy >= 9:
                # Rooftop band.
                if col == C.BLUE:
                    # Uneven crayon fill: patchy holes, heavier near the roof.
                    hole = 0.06 if yy < 12 else 0.12
                    if rng.random() < hole:
                        continue
                    c.pixel(x, yy, _house_color(x))
                elif col == C.WHITE:
                    c.pixel(x, yy, C.WHITE)  # snowy roof outline
                elif col == C.YELLOW:
                    c.pixel(x, yy, C.YELLOW)  # windows
                elif col == C.RED:
                    hc = _house_color(x)
                    c.pixel(x, yy, C.YELLOW if hc == C.RED and yy >= 12 else
                            (C.WHITE if hc == C.RED else C.RED))
                else:
                    c.pixel(x, yy, col)
            else:
                # Sky band: subject and stars.
                isolated = all(
                    ref.get(x + dx, yy + dy) == C.BLACK
                    for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                    if (dx or dy) and 0 <= x + dx < W and 0 <= yy + dy < H
                )
                if isolated and x < 80:
                    c.pixel(x, yy, C.YELLOW)  # star dot
                elif x >= 80 and col == C.WHITE and yy <= 5:
                    c.pixel(x, yy, C.WHITE)  # moon craters stay
                else:
                    c.pixel(x, yy, col)

    # 3. Kid-style rays on the moon (centre ~ (86, 3)).
    for px, py in [(82, 0), (90, 0), (81, 3), (91, 3), (82, 6), (90, 6),
                   (80, 3), (92, 3)]:
        if c.get(px, py) == C.BLACK or c.get(px, py) == C.BLUE:
            c.pixel(px, py, C.YELLOW)

    # 4. Wobbly scribble outline under the sleigh runner (one pixel, within
    #    the silhouette tolerance), like an over-pressed crayon line.
    for x in range(16, 33):
        if ref.get(x, 8) == C.YELLOW and rng.random() < 0.3 and c.get(x, 9) == C.BLACK:
            c.pixel(x, 9, C.YELLOW)
