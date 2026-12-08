#!/usr/bin/env python3
"""
Santa's sleigh -- a night flight over the rooftops.

A row of snowy rooftops along the bottom of the panel, blue with white snow
on the roofs, yellow lit windows and chimneys, under a full yellow moon
and blinking stars. Santa's sleigh crosses left to right on a gentle arc,
pulled by three galloping reindeer; the lead one is Rudolph, whose red nose
blinks. A trail of sparkle follows the sleigh and fades from white through
cyan to blue. Over one chimney a present drops out of the sack and down
the flue, and the windows of that house flash.

Once the team has gone off the right edge, HO HO HO! appears a word at a
time across the sky.

Beat sheet (frame indexes):
  0-39   team crosses the panel (gift drops when the sleigh passes a chimney)
  40-52  HO / HO / HO! in white, one word every three frames, then hold
"""

from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from jtkit import Animation, Canvas, colors as C  # noqa: E402

FRAMES = 53
DELAY = 110
W, H = 96, 16
CROSS_END = 40

PAL = {
    "R": C.RED, "Y": C.YELLOW, "W": C.WHITE, "M": C.MAGENTA,
    "G": C.GREEN, "C": C.CYAN, "B": C.BLUE, "K": C.BLACK,
}

REINDEER = [
    # galloping, legs stretched
    [
        "......W.W",
        ".......W.",
        ".......YY",
        "YYYYYYYY.",
        "YYYYYYY..",
        "Y.....Y..",
        ".Y.....Y.",
    ],
    # galloping, legs tucked
    [
        "......W.W",
        ".......W.",
        ".......YY",
        "YYYYYYYY.",
        "YYYYYYY..",
        ".Y...Y...",
        ".Y...Y...",
    ],
]
DEER_W = 9

SLEIGH = [
    "...MMM.......W..",
    "..MMMMM....RR...",
    "..MMMMM...RRRR..",
    "R..MMM....WYYW..",
    "R.........RWWR..",
    "RRRRRRRRRRRRRRR.",
    ".RRRRRRRRRRRRR..",
    "YYYYYYYYYYYYYYYYY",
]
SLEIGH_W = 17
GAP = 3                                  # harness between sprites
TEAM_W = 3 * (DEER_W + GAP) + SLEIGH_W   # sleigh at the back, Rudolph at front


def blit(c, sprite, x, y):
    for r, row in enumerate(sprite):
        for k, ch in enumerate(row):
            if ch != ".":
                c.pixel(x + k, y + r, PAL[ch])


# --- the town -----------------------------------------------------------

def build_town():
    """Return {(x, y): color} for houses, roofs, windows and chimneys."""
    px = {}
    x = -2
    rng = random.Random(24)
    houses = []
    while x < W:
        w = rng.choice((11, 13, 15))
        wall_top = rng.choice((12, 13))
        peak = wall_top - (w // 2) // 2 - 1
        houses.append((x, w, wall_top, peak))
        x += w + rng.choice((1, 2))
    chimneys = []
    for i, (x0, w, wall_top, peak) in enumerate(houses):
        cx = x0 + w // 2
        for y in range(wall_top, H):
            for xx in range(x0, x0 + w):
                px[(xx, y)] = C.BLUE
        # gable roof: a triangle whose edge is snow
        half = w // 2
        for y in range(peak, wall_top):
            span = round((y - peak) * half / max(1, wall_top - 1 - peak))
            for xx in range(cx - span, cx + span + 1):
                edge = abs(xx - cx) >= span - 0
                px[(xx, y)] = C.WHITE if edge or y == peak else C.BLUE
        # windows
        for wx in range(x0 + 2, x0 + w - 2, 4):
            px[(wx, wall_top + 1)] = C.YELLOW
            px[(wx + 1, wall_top + 1)] = C.YELLOW
        # door
        px[(cx, H - 1)] = C.RED
        px[(cx, H - 2)] = C.RED
        # chimney on every other house, on the right slope
        if i % 2 == 1:
            chx = cx + half // 2 + 1
            ctop = peak + 1
            for y in range(ctop, ctop + 3):
                px[(chx, y)] = C.RED
                px[(chx + 1, y)] = C.RED
            px[(chx, ctop - 1)] = C.WHITE
            px[(chx + 1, ctop - 1)] = C.WHITE
            chimneys.append((chx, ctop - 1, (x0, w, wall_top)))
    return px, chimneys


TOWN, CHIMNEYS = build_town()
# the chimney the present goes down: the one nearest the middle
GIFT_CHIMNEY = min(CHIMNEYS, key=lambda ch: abs(ch[0] - 44))

STARS = [(x, y, ph) for x, y, ph in (
    (3, 1, 0), (11, 4, 5), (19, 0, 2), (27, 3, 7), (35, 1, 3), (43, 5, 9),
    (51, 2, 1), (59, 0, 6), (66, 4, 4), (73, 1, 8), (90, 6, 2), (78, 6, 10),
    (7, 7, 3), (31, 7, 11), (56, 6, 6),
)]
MOON = (86, 3)


def draw_sky(c, f):
    for x, y, ph in STARS:
        p = (f + ph) % 12
        if p < 9:
            c.pixel(x, y, C.WHITE if p == 0 else C.CYAN if p < 3 else C.BLUE)
    mx, my = MOON
    for y in range(my - 3, my + 4):
        for x in range(mx - 3, mx + 4):
            d = math.hypot(x - mx, y - my)
            if d <= 2.7:
                crater = (x - mx, y - my) in ((-1, -1), (1, 1))
                c.pixel(x, y, C.WHITE if crater else C.YELLOW)


def team_pos(f):
    """Left edge and top row of the sleigh; the deer run ahead of it."""
    t = f / (CROSS_END - 1)
    x = -TEAM_W + t * (W + TEAM_W)
    y = 3 - 2.4 * math.sin(math.pi * t)
    return x, y


def draw_team(c, f):
    x, y = team_pos(f)
    sx, sy = round(x), round(y)
    blit(c, SLEIGH, sx, sy)
    # three reindeer ahead, each bobbing on its own stride
    for i in range(3):
        dx = sx + SLEIGH_W + GAP + i * (DEER_W + GAP)
        frame = REINDEER[(f + i) % 2]
        dy = sy + 1 - ((f + i) % 2)
        # harness: a white line from the sleigh/previous deer to this one
        for hx in range(dx - GAP, dx):
            c.pixel(hx, sy + 4, C.WHITE)
        blit(c, frame, dx, dy)
        if i == 2 and f % 4 < 2:             # Rudolph
            c.pixel(dx + DEER_W - 1, dy + 2, C.RED)
            c.pixel(dx + DEER_W, dy + 2, C.RED)


def draw_trail(c, f):
    for back in range(1, 7):
        g = f - back
        if g < 0:
            continue
        x, y = team_pos(g)
        tx, ty = round(x), round(y) + 6
        col = C.WHITE if back <= 1 else C.CYAN if back <= 3 else C.BLUE
        jitter = (g * 7) % 3 - 1
        c.pixel(tx - 1, ty + jitter, col)
        if back % 2 == 0:
            c.pixel(tx - 2, ty - 2 + jitter, col)


def gift_frames():
    """When the sleigh's sack passes over the gift chimney, the present drops."""
    chx, chy, _ = GIFT_CHIMNEY
    for f in range(CROSS_END):
        x, _ = team_pos(f)
        if x + 4 >= chx:
            return f
    return CROSS_END


GIFT_DROP = gift_frames()


def draw_gift(c, f):
    chx, chy, (hx, hw, wall_top) = GIFT_CHIMNEY
    k = f - GIFT_DROP
    if k < 0:
        return False
    _, y0 = team_pos(GIFT_DROP)
    gy = round(y0 + 2 + 1.5 * k)
    if gy + 1 < chy:
        c.pixel(chx, gy, C.MAGENTA)
        c.pixel(chx + 1, gy, C.YELLOW)
        c.pixel(chx, gy + 1, C.YELLOW)
        c.pixel(chx + 1, gy + 1, C.MAGENTA)
        return False
    return k < 30          # landed: the house celebrates for a while


def draw_town(c, f, celebrate):
    chx, chy, (hx, hw, wall_top) = GIFT_CHIMNEY
    for (x, y), col in TOWN.items():
        if celebrate and col == C.YELLOW and hx <= x < hx + hw:
            col = (C.WHITE, C.MAGENTA, C.YELLOW, C.GREEN)[f % 4]
        c.pixel(x, y, col)


def main():
    anim = Animation(delay=DELAY)
    words = ["HO", "HO", "HO!"]
    full = " ".join(words)
    tx = Canvas().center_x(full)
    for f in range(FRAMES):
        c = anim.frame()
        draw_sky(c, f)
        celebrate = False
        if f < CROSS_END + 2:
            celebrate = draw_gift(c, f)
        else:
            celebrate = f - GIFT_DROP < 30
        draw_town(c, f, celebrate)
        if f < CROSS_END:
            draw_trail(c, f)
            draw_team(c, f)
        else:
            shown = min(3, (f - CROSS_END) // 3 + 1)
            text = " ".join(words[:shown])
            for y in range(0, 8):
                for x in range(tx - 1, tx + Canvas.text_width(text) + 1):
                    c.pixel(x, y, C.BLACK)
            flash = (f - CROSS_END) % 3 == 0 and shown <= 3 and f < CROSS_END + 9
            c.text(text, tx, 0, C.WHITE)
            if flash:
                # the newest word lands red, then settles to white
                prefix = " ".join(words[:shown - 1]) + (" " if shown > 1 else "")
                last_x = tx + Canvas.text_width(prefix + "X") - Canvas.text_width("X")
                c.text(words[shown - 1], last_x, 0, C.RED)

    assert len(anim) == FRAMES
    out = Path(__file__).resolve().parents[2] / "src/sample/santa_sleigh.jt"
    anim.save(out)
    print(f"{out.name}: {anim.describe()}")


if __name__ == "__main__":
    main()
