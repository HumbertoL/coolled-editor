"""Frame 16: Cubist -- the scene fractured into faceted planes of colour."""

from jtkit import colors as C

STYLE = "Cubist"

# Each subject colour alternates with a sibling across facets.
SIBLING = {
    C.RED: C.MAGENTA,
    C.MAGENTA: C.RED,
    C.YELLOW: C.WHITE,
    C.WHITE: C.YELLOW,
    C.GREEN: C.YELLOW,
}


def facet(x, y, a=7, b=9):
    """Parity of the cell in a grid of two crossing diagonal line families."""
    return ((x + 2 * y) // a + (x - 2 * y + 64) // b) % 2


def draw(c, ref):
    get = ref.get

    def lit(x, y):
        return ref.in_bounds(x, y) and get(x, y) != C.BLACK

    def neighbours(x, y):
        return sum(lit(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                   if dx or dy)

    # Subject: warm/bright clustered pixels in the sky band (sleigh, Santa,
    # reindeer, moon); isolated specks are stars.
    subject = set()
    for y in range(10):
        for x in range(96):
            px = get(x, y)
            if px in (C.RED, C.MAGENTA, C.YELLOW, C.WHITE, C.GREEN) and neighbours(x, y) >= (1 if px == C.RED else 2):
                subject.add((x, y))

    def near_subject(x, y):
        return any((x + dx, y + dy) in subject for dx in (-1, 0, 1) for dy in (-1, 0, 1))

    for y in range(16):
        for x in range(96):
            px = get(x, y)
            if (x, y) in subject:
                out = px if facet(x, y, 4, 5) else SIBLING.get(px, px)
            elif y <= 9 and px == C.BLACK or (y <= 9 and (x, y) not in subject and px != C.BLACK):
                # Sky: shattered into black and blue shards, with a black halo
                # keeping the subject legible; stars become cyan facet points.
                if near_subject(x, y):
                    out = C.BLACK
                elif px != C.BLACK:
                    out = C.CYAN
                else:
                    out = C.BLUE if facet(x, y, 19, 23) else C.BLACK
            elif px == C.BLACK:
                out = C.BLACK  # gaps between houses stay dark
            elif px == C.YELLOW:
                out = C.YELLOW if facet(x, y, 3, 4) else C.WHITE  # windows
            elif px == C.RED:
                out = C.RED  # doors
            elif px == C.WHITE:
                out = C.WHITE  # snowy roof ridges
            else:
                # Walls and roofs: interlocking blue / cyan / magenta planes.
                k = facet(x, y, 6, 7) + 2 * facet(x, y, 13, 11)
                out = (C.BLUE, C.CYAN, C.MAGENTA, C.BLUE)[k]
            c.pixel(x, y, out)
