"""Frame 0 of the rotoscoped sleigh: traced white outlines on black, like a cel.

Every solid shape in the reference (rooftops, chimneys, moon, sleigh, reindeer)
is reduced to its silhouette and only the boundary against the sky is inked.
Lit windows are traced as small white strokes; stars stay as pin-pricks.
"""
from jtkit import colors as C

STYLE = "Rotoscope outline"

W, H = 96, 16
BLACK = (0, 0, 0)
YELLOW = (1, 1, 0)
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def draw(c, ref):
    def lit(x, y):
        if not (0 <= x < W and 0 <= y < H):
            return True  # off-canvas counts as solid, so no frame border is inked
        return ref.get(x, y) != BLACK

    for y in range(H):
        for x in range(W):
            p = ref.get(x, y)
            if p == BLACK:
                continue
            neighbours = sum(1 for dx, dy in N4 if (0 <= x + dx < W and 0 <= y + dy < H)
                             and ref.get(x + dx, y + dy) != BLACK)
            if neighbours == 0:
                # lone star: a faint pin-prick, bright ones stay white
                c.pixel(x, y, C.WHITE if p == (1, 1, 1) else C.BLUE)
            elif any(not lit(x + dx, y + dy) for dx, dy in N4):
                c.pixel(x, y, C.WHITE)  # silhouette edge against the sky
            elif p == YELLOW and y >= 9:
                c.pixel(x, y, C.WHITE)  # window strokes inside the walls
