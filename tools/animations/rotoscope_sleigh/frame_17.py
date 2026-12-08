"""Frame 17 -- snow globe: the scene sealed in a rounded glass vignette, heavy snow."""

import random

from jtkit import colors as C

STYLE = "Snow globe"

W, H = 96, 16
CX, CY = 47.5, 7.5
A, B = 49.0, 8.6  # superellipse half-axes


def _globe(x, y):
    """<1 inside the glass, ~1 on the rim, >1 outside."""
    return (abs(x - CX) / A) ** 4 + (abs(y - CY) / B) ** 4


def draw(c, ref):
    lit = lambda x, y: 0 <= x < W and 0 <= y < H and ref.get(x, y) != (0, 0, 0)
    subject = set()
    for y in range(H):
        for x in range(W):
            if not lit(x, y):
                continue
            # isolated pixels are the reference's stars; drop them for snow
            if any(lit(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy):
                subject.add((x, y))

    rng = random.Random(1717)
    for y in range(H):
        for x in range(W):
            g = _globe(x, y)
            if g > 1.0:
                continue  # outside the glass stays dark
            if any(_globe(x + dx, y + dy) > 1.0 or not (0 <= y + dy < H)
                   for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))) and y < 12:
                # the glass rim: glint on the upper-left, cyan elsewhere
                c.pixel(x, y, C.WHITE if (x < 30 and y < 6) else C.CYAN)
                continue
            near = any((x + dx, y + dy) in subject for dx in (-1, 0, 1) for dy in (-1, 0, 1))
            if not near and rng.random() < 0.16:
                c.pixel(x, y, C.WHITE if rng.random() < 0.7 else C.CYAN)

    # the traced subject: sleigh, team and rooftops, kept in place over the glass
    for x, y in subject:
        c.pixel(x, y, ref.get(x, y))
