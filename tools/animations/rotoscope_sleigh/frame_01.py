"""Rotoscope frame 1: silhouette at sunset."""

from jtkit import colors as C

STYLE = "Sunset silhouette"


def _sky(x, y):
    if y <= 2:
        return C.MAGENTA
    if y == 3:
        return C.RED if (x + y) % 2 else C.MAGENTA
    if y <= 6:
        return C.RED
    if y == 7:
        return C.YELLOW if (x + y) % 2 else C.RED
    return C.YELLOW


def _subject(ref, x, y):
    """True where the reference shows sleigh, reindeer or rooftops."""
    if ref.get(x, y) == C.BLACK:
        return False
    if y >= 9:
        return True  # rooftops, chimneys, snow caps
    return x <= 9 and 4 <= y <= 8  # sleigh and reindeer at the left edge


def draw(c, ref):
    for y in range(16):
        for x in range(96):
            c.pixel(x, y, _sky(x, y))
    # Setting sun, a clean disc where the reference moon hangs.
    for y in range(0, 7):
        for x in range(81, 92):
            d = (x - 86) ** 2 + (y - 3) ** 2
            if d <= 2:
                c.pixel(x, y, C.WHITE)
            elif d <= 6:
                c.pixel(x, y, C.YELLOW)
    # Everything solid becomes black silhouette.
    for y in range(16):
        for x in range(96):
            if _subject(ref, x, y):
                c.pixel(x, y, C.BLACK)
