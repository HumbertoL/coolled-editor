"""Frame 15 of the rotoscoped sleigh: X-ray.

Traced from reference frame 30. Flesh is a dim blue, outlines glow cyan and
the thin load-bearing parts (legs, antlers, runner, chimneys) show as white
bone. The houses become cyan wireframes with white window "ribs".
"""

from jtkit import colors as C

STYLE = "X-ray"

W, H = 96, 16


def _lit(ref, x, y):
    return 0 <= x < W and 0 <= y < H and ref.get(x, y) != C.BLACK


def draw(c, ref):
    # Sky subject: lit pixels in the top rows that touch another lit pixel
    # (isolated stars drop out).
    subj = set()
    for y in range(9):
        for x in range(W):
            if ref.get(x, y) in (C.BLACK, C.BLUE, C.CYAN):
                continue  # dark sky and blue/cyan stars
            if any(0 <= x + dx < W and 0 <= y + dy < 9
                   and ref.get(x + dx, y + dy) not in (C.BLACK, C.BLUE, C.CYAN)
                   for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy):
                subj.add((x, y))

    # Houses: everything lit from the snow-cap row down.
    house = {(x, y) for y in range(9, H) for x in range(W) if _lit(ref, x, y)}

    # Faint film grain: a few blue specks where stars were.
    for y in range(9):
        for x in range(W):
            if _lit(ref, x, y) and (x, y) not in subj and (x + y) % 2 == 0:
                c.pixel(x, y, C.BLUE)

    def edge(p, mask):
        x, y = p
        return any((x + dx, y + dy) not in mask
                   for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))

    for (x, y) in subj:
        col = ref.get(x, y)
        thin = (x - 1, y) not in subj and (x + 1, y) not in subj
        if y == 8 or thin:
            c.pixel(x, y, C.WHITE)          # runner, legs, antlers: bone
        elif edge((x, y), subj):
            c.pixel(x, y, C.CYAN)           # outline glow
        else:
            c.pixel(x, y, C.BLUE)           # soft tissue
        if col == C.WHITE and not edge((x, y), subj):
            c.pixel(x, y, C.WHITE)          # joints / harness bells

    # Spine: white along the second row of each reindeer/santa body mass.
    for x in range(W):
        ys = sorted(y for y in range(8) if (x, y) in subj)
        if len(ys) >= 3:
            c.pixel(x, ys[1], C.WHITE)

    for (x, y) in house:
        col = ref.get(x, y)
        if y == 9 or col == C.RED and y < 13:
            c.pixel(x, y, C.WHITE)          # snow cap ridge, chimney bones
        elif col == C.YELLOW:
            c.pixel(x, y, C.WHITE)          # window ribs
        elif edge((x, y), house) or col == C.WHITE:
            c.pixel(x, y, C.CYAN)           # wireframe roof and walls
        elif col == C.RED:
            c.pixel(x, y, C.BLUE)           # door, faintly
