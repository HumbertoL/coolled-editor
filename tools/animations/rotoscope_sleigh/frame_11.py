"""Rotoscope frame 11: green phosphor terminal.

Every lit pixel of the reference becomes phosphor green. Silhouette edges glow
on every row, but solid fills only light on even rows, so interiors read as
CRT scanlines. House windows and doors are punched out as dark holes.
"""

from jtkit import colors as C

STYLE = "Green phosphor terminal"


def draw(c, ref):
    W, H = 96, 16

    def lit(x, y):
        if not (0 <= x < W and 0 <= y < H):
            return False
        col = ref.get(x, y)
        if col == (0, 0, 0):
            return False
        # Below the rooftops, anything not wall-blue is a window or door.
        if y >= 12 and col != (0, 0, 1):
            return False
        return True

    for y in range(H):
        for x in range(W):
            if not lit(x, y):
                continue
            edge = not all(lit(x + dx, y + dy)
                           for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if edge or y % 2 == 0:
                c.pixel(x, y, C.GREEN)
