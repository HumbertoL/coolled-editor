"""Frame 6 of the rotoscoped sleigh: Blueprint style.

Traces reference frame 12 as white technical outlines on a blue field,
with a faint black grid, cyan hatching inside the solids and a cyan
dimension line spanning the team.
"""
from jtkit import colors as C

STYLE = "Blueprint"

W, H = 96, 16
SKY_ROWS = 9  # rows 0..8 are sky; the rooftops start at row 9


def _masks(ref):
    subject = set()  # sleigh, Santa, reindeer, moon
    houses = set()
    windows = set()
    for y in range(H):
        for x in range(W):
            p = ref.get(x, y)
            if p == C.BLACK:
                continue
            if y < SKY_ROWS:
                # blue/cyan sky pixels are stars; keep the solid subject
                if p in (C.BLUE, C.CYAN):
                    continue
                subject.add((x, y))
            else:
                houses.add((x, y))
                if p in (C.YELLOW, C.RED):
                    windows.add((x, y))
    return subject, houses, windows


def _edge(mask, x, y):
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nx, ny = x + dx, y + dy
        if 0 <= nx < W and 0 <= ny < H and (nx, ny) not in mask:
            return True
    return False


def draw(c, ref):
    subject, houses, windows = _masks(ref)

    # blue drafting field with a faint grid of dark crosses
    c.fill(C.BLUE)
    for y in range(0, H, 4):
        for x in range(0, W, 8):
            c.pixel(x, y, C.BLACK)

    # rooftops: white outline (bottom edge of panel ignored), blue body,
    # windows as cyan detail marks
    for (x, y) in houses:
        if (x, y) in windows:
            c.pixel(x, y, C.CYAN)
        elif _edge(houses, x, y) and not (y == H - 1 and (x, y - 1) in houses
                                          and (x - 1, y) in houses
                                          and (x + 1, y) in houses):
            c.pixel(x, y, C.WHITE)
        else:
            c.pixel(x, y, C.BLUE)

    # subject: white outline, cyan diagonal hatching inside
    for (x, y) in subject:
        if _edge(subject, x, y):
            c.pixel(x, y, C.WHITE)
        elif (x + y) % 2 == 0:
            c.pixel(x, y, C.CYAN)
        else:
            c.pixel(x, y, C.BLUE)

    # dimension line along row 0 spanning the sleigh-and-team extent
    team = [x for (x, y) in subject if x < 60]
    if team:
        x0, x1 = min(team), max(team)
        for x in range(x0, x1 + 1):
            if c.get(x, 0) != C.WHITE:
                c.pixel(x, 0, C.CYAN)
        c.pixel(x0, 0, C.WHITE)
        c.pixel(x1, 0, C.WHITE)
