"""Rotoscope frame 13: Christmas jumper knit.

The scene is re-stitched in red and white like a cross-stitch sweater. The
houses become red knit with white roof edges, windows and chimneys; the
reindeer are white stitches; the sleigh is red with a white checked sack and
white runners. The stars become little white 'x' stitches, and the top row is
a red/white knit border.
"""

from jtkit import colors as C

STYLE = "Christmas jumper knit"

BLACK, BLUE, CYAN = C.BLACK, C.BLUE, C.CYAN
RED, MAGENTA, YELLOW, WHITE = C.RED, C.MAGENTA, C.YELLOW, C.WHITE


def draw(c, ref):
    W, H = 96, 16
    for y in range(H):
        for x in range(W):
            col = ref.get(x, y)
            if col == BLACK:
                continue
            if y >= 9:  # rooftops
                if col == BLUE:
                    # red knit wall with a sparse white 'v' stitch
                    out = WHITE if (y == 12 and x % 4 == 1) else RED
                elif col == WHITE:
                    out = WHITE
                else:  # windows, doors, chimneys
                    out = WHITE
                c.pixel(x, y, out)
            elif col in (BLUE, CYAN):
                # star -> tiny cross stitch (centre only, arms faint)
                c.pixel(x, y, WHITE)
            elif x >= 63:  # reindeer team
                c.pixel(x, y, WHITE)
            elif col == MAGENTA:  # sack: checked cross-stitch
                c.pixel(x, y, WHITE if (x + y) % 2 == 0 else RED)
            elif col == YELLOW and y == 8:  # runners
                c.pixel(x, y, WHITE)
            elif col == RED:
                c.pixel(x, y, RED)
            else:  # Santa's face / beard
                c.pixel(x, y, WHITE)
    # knit border along the top: red/white alternating stitches
    for x in range(W):
        if c.get(x, 0) == BLACK:
            c.pixel(x, 0, RED if (x // 2) % 2 == 0 else BLACK)
