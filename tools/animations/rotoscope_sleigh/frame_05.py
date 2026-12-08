"""Frame 5 of the rotoscoped sleigh: woodcut / linocut, white ink on black."""

from jtkit import colors as C

STYLE = "Woodcut / linocut"

W, H = 96, 16


def draw(c, ref):
    lit = lambda x, y: 0 <= x < W and 0 <= y < H and any(ref.get(x, y))
    # Roof mass: the blue-filled houses below the sky (rows 9+).
    def roof(x, y):
        return y >= 9 and lit(x, y)

    # Subject: everything lit above the roofs that isn't a lone star.
    def subject(x, y):
        if not (0 <= x < W and 0 <= y < 9) or not lit(x, y):
            return False
        n = sum(lit(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)) - 1
        return n > 0

    near = set()
    for y in range(16):
        for x in range(W):
            if subject(x, y) or roof(x, y):
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        near.add((x + dx, y + dy))

    for y in range(16):
        for x in range(W):
            r, g, b = ref.get(x, y)
            if roof(x, y):
                if (r, g, b) == (0, 0, 1):
                    # carved diagonal hatching in the roof block
                    if (x + y) % 3 == 0:
                        c.pixel(x, y, C.WHITE)
                elif (r, g, b) in ((1, 0, 0), (1, 1, 0)):
                    pass  # doors and windows left as solid black ink
                else:
                    c.pixel(x, y, C.WHITE)  # snow edges, lit windows
            elif subject(x, y):
                c.pixel(x, y, C.WHITE)
            elif lit(x, y):
                c.pixel(x, y, C.WHITE)  # stars
            elif (x, y) not in near and y <= 7:
                # gouge marks: short horizontal strokes in the night sky
                if y in (1, 4, 7) and (x + y * 5) % 13 < 3:
                    c.pixel(x, y, C.WHITE)
    # carve a crescent into the moon
    for (x, y) in ((86, 2), (86, 3), (87, 3), (86, 4)):
        if any(ref.get(x, y)):
            c.pixel(x, y, C.BLACK)
