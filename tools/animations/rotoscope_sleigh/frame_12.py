"""Rotoscope sleigh, frame 12: pop art.

Traces reference frame 24 pixel-for-pixel, recolours it in flat primaries,
rings every shape with a thick black outline, and fills the sky with a
cyan Ben-Day dot screen.
"""

from jtkit import colors as C

STYLE = "Pop art"

W, H = 96, 16
SKY_ROWS = 9  # rows 0-8 are sky/subject, 9-15 the rooftops


def _lit(p):
    return p != C.BLACK


def draw(c, ref):
    src = {(x, y): ref.get(x, y) for x in range(W) for y in range(H)}

    def lit(x, y):
        return 0 <= x < W and 0 <= y < H and _lit(src[(x, y)])

    # Shape mask: rooftops wholesale; sky pixels only if they touch another
    # lit pixel (drops the lone snowflakes, keeps sleigh, Santa, reindeer).
    shape = {}
    for (x, y), p in src.items():
        if not _lit(p):
            continue
        if y >= SKY_ROWS:
            shape[(x, y)] = p
        elif any(lit(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            shape[(x, y)] = p

    sky_map = {C.MAGENTA: C.RED, C.RED: C.RED, C.YELLOW: C.YELLOW,
               C.WHITE: C.WHITE, C.CYAN: C.WHITE, C.BLUE: C.WHITE}
    roof_map = {C.BLUE: C.RED, C.YELLOW: C.YELLOW, C.RED: C.BLUE,
                C.WHITE: C.WHITE}

    for y in range(H):
        for x in range(W):
            if (x, y) in shape:
                p = shape[(x, y)]
                m = sky_map if y < SKY_ROWS else roof_map
                c.pixel(x, y, m.get(p, C.WHITE))
                continue
            near = any((x + dx, y + dy) in shape
                       for dx in (-1, 0, 1) for dy in (-1, 0, 1))
            if near:
                continue  # thick black outline
            if (x + y) % 2 == 0:
                c.pixel(x, y, C.CYAN)  # Ben-Day dot screen
