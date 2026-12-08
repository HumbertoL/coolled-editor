"""Rotoscope sleigh, frame 10: halftone print.

Traced from santa_sleigh.jt frame 20. Large areas (sky, roofs, moon) become
regular dot grids whose density ramps with depth; the sleigh, Santa and
reindeer stay solid ink so the silhouettes read.
"""
from jtkit import colors as C

STYLE = "Halftone print"

BLACK = (0, 0, 0)


def _lit(ref, x, y):
    return ref.in_bounds(x, y) and ref.get(x, y) != BLACK


def _near_ink(ref, x, y, r=1):
    return any(_lit(ref, x + dx, y + dy)
               for dx in range(-r, r + 1) for dy in range(-r, r + 1))


def _isolated(ref, x, y):
    return not any(_lit(ref, x + dx, y + dy)
                   for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy)


def _sky_dot(x, y):
    # Density ramps toward the horizon: 1/16 -> 1/8 -> 1/4.
    if y <= 3:
        return x % 4 == 0 and y % 4 == 1
    if y <= 6:
        return (x + 2 * (y % 2)) % 4 == 0 and y % 2 == 0
    return (x + y) % 2 == 0 and y % 2 == 1


def _roof_dot(x, y):
    # Roof ink deepens downward: 50% checker, then 75%.
    if y <= 12:
        return (x + y) % 2 == 0
    return not (x % 2 == 1 and y % 2 == 0)


def draw(c, ref):
    for y in range(16):
        for x in range(96):
            col = ref.get(x, y)
            if col == BLACK:
                if y < 9 and not _near_ink(ref, x, y) and _sky_dot(x, y):
                    c.pixel(x, y, C.BLUE)
                continue
            if y < 9 and _isolated(ref, x, y):
                # Star: a bright print dot.
                c.pixel(x, y, C.WHITE)
                continue
            if x >= 82 and y <= 6 and col in (C.YELLOW, C.WHITE):
                # Moon: yellow halftone with a solid rim.
                rim = not all(_lit(ref, x + dx, y + dy)
                              for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                if rim or (x + y) % 2 == 0:
                    c.pixel(x, y, C.YELLOW)
                continue
            if col == C.BLUE and y >= 9:
                edge = not all(_lit(ref, x + dx, y + dy)
                               for dx, dy in ((1, 0), (-1, 0), (0, -1)))
                if edge or _roof_dot(x, y):
                    c.pixel(x, y, C.BLUE)
                continue
            if col == C.WHITE and y >= 9:
                c.pixel(x, y, C.WHITE)  # snow caps stay solid
                continue
            # Sleigh, Santa, reindeer, harness, chimneys, windows: solid ink.
            c.pixel(x, y, col)
