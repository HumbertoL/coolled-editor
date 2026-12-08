"""Frame 14: shadow puppet -- black cutouts on a warm lamp-lit screen."""

from jtkit import colors as C

STYLE = "Shadow puppet"


def draw(c, ref):
    for y in range(16):
        for x in range(96):
            px = ref.get(x, y)
            # Warm screen; the lamp falls off to red at the far edges.
            edge = min(x, 95 - x)
            bg = C.RED if edge == 0 or (edge == 1 and (y in (0, 15))) else C.YELLOW
            if y <= 8:
                if px == C.MAGENTA and x >= 55:
                    out = C.WHITE  # moon: a hole punched in the screen
                elif px in (C.BLACK, C.BLUE, C.CYAN):
                    out = bg  # stars and streaks vanish into the glow
                else:
                    out = C.BLACK  # sleigh, Santa, reindeer: puppet cutouts
            else:
                if px == C.BLACK:
                    out = bg
                elif px == C.YELLOW or (px == C.RED and y >= 13):
                    out = C.RED  # windows and doors cut through, lamp shows
                else:
                    out = C.BLACK  # roofs and walls
            c.pixel(x, y, out)
