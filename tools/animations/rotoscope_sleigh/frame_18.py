"""Frame 18 -- chalkboard: white chalk outlines on black, blue erasure smudges."""
import random

from jtkit import colors as C

STYLE = "Chalkboard"

W, H = 96, 16


def draw(c, ref):
    rng = random.Random(1818)

    def lit(x, y):
        if not (0 <= x < W and 0 <= y < H):
            return False
        return ref.get(x, y) != C.BLACK

    # Sky: half-erased smudges -- short blue horizontal swipes.
    for sx, sy, ln in [(6, 2, 7), (24, 5, 9), (40, 1, 6), (52, 7, 8),
                       (66, 3, 7), (12, 7, 5), (73, 0, 6)]:
        for i in range(ln):
            if rng.random() < 0.75:
                c.pixel(sx + i, sy, C.BLUE)
        # a faint second pass of the eraser, offset a row
        for i in range(1, ln - 2, 2):
            c.pixel(sx + i + 1, sy + 1, C.BLUE)

    # Stars: only the bright reference stars survive as chalk dots.
    for y in range(9):
        for x in range(82):
            if ref.get(x, y) == C.WHITE:
                c.pixel(x, y, C.WHITE)

    # Trace everything that is part of a solid shape: outline in chalk.
    for y in range(H):
        for x in range(W):
            if not lit(x, y):
                continue
            solid = sum(lit(x + dx, y + dy) for dx in (-1, 0, 1)
                        for dy in (-1, 0, 1)) >= 4
            if not solid:
                continue
            edge = any(not lit(x + dx, y + dy) and (y + dy) < H
                       for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            col = ref.get(x, y)
            if edge:
                # chalk skips a little on long straight strokes
                c.pixel(x, y, C.WHITE if rng.random() > 0.06 else C.BLUE)
            elif col in (C.YELLOW, C.WHITE) and y >= 12:
                c.pixel(x, y, C.WHITE)          # lit windows
            elif col == C.RED and y >= 12:
                c.pixel(x, y, C.WHITE)          # doors
            elif x >= 82 and y < 10:
                # sleigh / Santa: cross-hatched chalk fill
                if col == C.RED and (x + y) % 2 == 0:
                    c.pixel(x, y, C.WHITE)
                elif col == C.YELLOW and (x + y) % 3 == 0:
                    c.pixel(x, y, C.WHITE)
                elif col == C.MAGENTA and x % 2 == 0:
                    c.pixel(x, y, C.BLUE)
            elif col == C.RED:
                c.pixel(x, y, C.BLUE)           # chimneys: smudged in
