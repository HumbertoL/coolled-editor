#!/usr/bin/env python3
"""
Gift unwrap -- a present that can't wait.

A red present with a yellow ribbon and a bow sits on the left of the panel.
It twitches, then shakes harder, hopping a pixel off the floor, until the
lid blows off out of the top of the panel, the bow coming
loose and tumbling after it. A burst of confetti in every colour of the
palette sprays up out of the open box, arcs over and rains down across the
whole panel, and HAPPY / HOLIDAYS lands on the right one letter at a time,
green and red, each letter flashing white as it arrives. The confetti
settles, the letters twinkle, and the box closes its lid ready to go again.

Beat sheet (frame indexes):
  0-5    still, then a twitch
  6-15   shaking, harder and harder
  16-21  lid and bow fly off
  16-40  confetti burst and fall
  20-34  HAPPY HOLIDAYS letter by letter
  35-46  twinkle
  47-52  lid drops back on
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

BOX_X, BOX_W = 4, 16           # body
BOX_TOP = 8                    # body occupies rows 8-15
LID_H = 2
POP = 16
CLOSE = 47

LINE1, LINE2 = "HAPPY", "HOLIDAYS"
TEXT_LEFT = 26
L1_X = TEXT_LEFT + (W - TEXT_LEFT - Canvas.text_width(LINE1)) // 2
L2_X = TEXT_LEFT + (W - TEXT_LEFT - Canvas.text_width(LINE2)) // 2
LETTER_START, LETTER_EVERY = 20, 1
CONFETTI_COLORS = [C.RED, C.YELLOW, C.GREEN, C.CYAN, C.MAGENTA, C.WHITE, C.BLUE]


def shake(f):
    """(dx, dy) of the whole box this frame."""
    if f in (4, 5):
        return ((1, 0), (0, 0))[f - 4]
    if 6 <= f < POP:
        amp = 1 if f < 11 else 2
        dx = amp if f % 2 else -amp
        dy = -1 if f >= 11 and f % 2 == 0 else 0
        return dx, dy
    return 0, 0


def draw_body(c, dx, dy):
    x0, y0 = BOX_X + dx, BOX_TOP + dy
    rib = x0 + BOX_W // 2 - 1
    for y in range(y0, H + dy):
        for x in range(x0, x0 + BOX_W):
            col = C.YELLOW if rib <= x <= rib + 1 else C.RED
            c.pixel(x, y, col)
    # a darker inside rim, visible once the lid is off
    return x0, y0


def draw_lid(c, x0, y0, bow=True):
    """Lid with its top-left at (x0, y0); the bow sits above it."""
    rib = x0 + 1 + BOX_W // 2 - 1
    for y in range(y0, y0 + LID_H):
        for x in range(x0, x0 + BOX_W + 2):
            c.pixel(x, y, C.YELLOW if rib <= x <= rib + 1 else C.MAGENTA)
    if bow:
        draw_bow(c, rib, y0 - 3)


def draw_bow(c, x, y, tilt=0):
    """Two loops and a knot, top-left of the knot at (x, y + 2)."""
    shape = [
        "YY..YY",
        "Y.YY.Y",
        ".YYYY.",
    ] if tilt % 2 == 0 else [
        ".YY...",
        "Y..YYY",
        "YYY..Y",
    ]
    for r, row in enumerate(shape):
        for k, ch in enumerate(row):
            if ch == "Y":
                c.pixel(x - 2 + k, y + r, C.YELLOW)


def confetti():
    rng = random.Random(1224)
    bits = []
    for i in range(46):
        ang = math.radians(rng.uniform(20, 160))
        speed = rng.uniform(1.6, 3.4)
        bits.append(dict(
            vx=speed * math.cos(ang) * rng.uniform(0.9, 2.6),
            vy=-speed * math.sin(ang) * 0.95,
            start=POP + rng.randrange(0, 4),
            col=CONFETTI_COLORS[i % len(CONFETTI_COLORS)],
            flutter=rng.uniform(0, 6.28),
        ))
    return bits


CONFETTI = confetti()
GRAVITY = 0.32
DRAG_Y = 0.9            # terminal fall speed, pixels a frame


def confetti_pos(b, f):
    """Simple ballistic flight that slows to a flutter once falling."""
    x, y = BOX_X + BOX_W / 2, BOX_TOP - 1.0
    vx, vy = b["vx"], b["vy"]
    for _ in range(f - b["start"]):
        x += vx
        y += vy
        vy = min(vy + GRAVITY, DRAG_Y)
        vx *= 0.86
    x += 0.8 * math.sin(f * 0.7 + b["flutter"]) if f - b["start"] > 4 else 0
    return x, y


def lid_flight(f):
    k = f - POP
    return BOX_X - 1 + 3 * k, BOX_TOP - LID_H - 4 * k


def main():
    anim = Animation(delay=DELAY)
    letters = [(ch, i, 0) for i, ch in enumerate(LINE1)] + [(ch, i, 1) for i, ch in enumerate(LINE2)]
    order = [lt for lt in letters if lt[0] != " "]
    for f in range(FRAMES):
        c = anim.frame()
        # letters
        for n, (ch, i, line) in enumerate(order):
            arrive = LETTER_START + n * LETTER_EVERY
            if f < arrive:
                continue
            text = LINE1 if line == 0 else LINE2
            x = (L1_X if line == 0 else L2_X) + Canvas.text_width(text[:i] + "X") - Canvas.text_width("X")
            y = 0 if line == 0 else 9
            if f - arrive < 2:
                col = C.WHITE
            elif f >= 35 and (n * 5 + f) % 11 == 0:
                col = C.WHITE                  # twinkle
            else:
                col = C.GREEN if line == 0 else C.RED
            c.text(ch, x, y - (1 if f == arrive else 0), col)

        # confetti behind the box
        for b in CONFETTI:
            if f < b["start"]:
                continue
            x, y = confetti_pos(b, f)
            if y >= H - 1:
                y = H - 1                       # settled on the floor
                if f > CLOSE:
                    continue
            c.pixel(int(round(x)), int(round(y)), b["col"])

        dx, dy = shake(f)
        x0, y0 = draw_body(c, dx, dy)
        if f < POP:
            draw_lid(c, x0 - 1, y0 - LID_H, bow=True)
        elif f < CLOSE:
            lx, ly = lid_flight(f)
            if ly + LID_H > -1:
                draw_lid(c, lx, ly, bow=False)
            k = f - POP
            bx, by = BOX_X + BOX_W // 2 + k, BOX_TOP - LID_H - 3 - 3 * k
            if by > -3:
                draw_bow(c, bx, by, tilt=k)
            # the open box: show its dark mouth
            for x in range(x0 + 1, x0 + BOX_W - 1):
                c.pixel(x, y0, C.BLACK if f < 30 else C.RED)
        else:
            # lid drops back on from above
            k = FRAMES - 1 - f
            ly = y0 - LID_H - 2 * k
            draw_lid(c, x0 - 1, ly, bow=True)

    assert len(anim) == FRAMES
    out = Path(__file__).resolve().parents[2] / "src/sample/gift_unwrap.jt"
    anim.save(out)
    print(f"{out.name}: {anim.describe()}")


if __name__ == "__main__":
    main()
