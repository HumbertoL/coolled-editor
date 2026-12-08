"""Frame 8 of the rotoscoped sleigh: Thermal camera.

Traces reference frame 16 through a heat ramp
(black -> blue -> magenta -> red -> yellow -> white): the sky and moon read
cold, the rooftops lukewarm, lit windows and chimneys warm, and Santa, the
sleigh and the reindeer glow hottest with a white-hot core.
"""
from jtkit import colors as C

STYLE = "Thermal camera"

W, H = 96, 16
SKY_ROWS = 9
TEAM_X = (3, 63)  # sleigh + reindeer span in the reference


def _lit(ref, x, y):
    return 0 <= x < W and 0 <= y < H and ref.get(x, y) != C.BLACK


def draw(c, ref):
    subject = set()
    for y in range(SKY_ROWS):
        for x in range(*TEAM_X):
            p = ref.get(x, y)
            if p == C.BLACK or p in (C.BLUE, C.CYAN):
                continue
            # drop isolated stars
            if any(_lit(ref, x + dx, y + dy) for dx, dy in
                   ((1, 0), (-1, 0), (0, 1), (0, -1))):
                subject.add((x, y))

    # sky: cold. stars as faint blue specks, moons as cold blue discs.
    for y in range(SKY_ROWS):
        for x in range(W):
            if (x, y) in subject:
                continue
            if _lit(ref, x, y):
                c.pixel(x, y, C.BLUE)

    # rooftops: lukewarm snow edges, cool bodies, hot windows/chimneys
    for y in range(SKY_ROWS, H):
        for x in range(W):
            p = ref.get(x, y)
            if p == C.BLACK:
                continue
            if p == C.WHITE:
                c.pixel(x, y, C.MAGENTA)
            elif p == C.BLUE:
                c.pixel(x, y, C.BLUE)
            elif p == C.YELLOW:
                c.pixel(x, y, C.YELLOW)
            else:  # chimneys / doors
                c.pixel(x, y, C.RED)

    # heat halo around the team
    for (x, y) in subject:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                nx, ny = x + dx, y + dy
                if (0 <= nx < W and 0 <= ny < SKY_ROWS
                        and (nx, ny) not in subject
                        and c.get(nx, ny) == C.BLACK):
                    c.pixel(nx, ny, C.MAGENTA)

    # the team: edges red/yellow, interior white-hot
    for (x, y) in subject:
        n = sum((x + dx, y + dy) in subject
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if n == 4:
            col = C.WHITE
        elif n >= 2:
            col = C.YELLOW
        else:
            col = C.RED
        c.pixel(x, y, col)
