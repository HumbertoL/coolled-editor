#!/usr/bin/env python3
"""
Christmas tree -- MERRY CHRISTMAS beside a tree that twinkles.

A green tree stands on the left: five stacked tiers on a red trunk in a
yellow pot. A yellow garland spirals down it, and ornaments in red, magenta,
cyan and white blink on their own phases, so the tree never looks the same
two frames running. The star on top pulses between yellow and white with
rays flaring out on the beat.

On the right, MERRY / CHRISTMAS in red and green, with a white glint that
sweeps across each word once a loop. Snow falls behind everything, three
flakes deep, and settles on nothing: each flake falls exactly one panel
height per loop, so the animation is seamless.
"""

from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from jtkit import Animation, Canvas, colors as C, highlight  # noqa: E402

FRAMES = 48
DELAY = 120
W, H = 96, 16

TREE_CX = 12
TREE_TOP = 2          # first row of green
TREE_BOTTOM = 13      # last row of green

ORN_COLORS = [C.RED, C.MAGENTA, C.CYAN, C.WHITE, C.RED, C.YELLOW]

TEXT_LEFT = 26
LINE1, LINE2 = "MERRY", "CHRISTMAS"
L1_X = TEXT_LEFT + (W - TEXT_LEFT - Canvas.text_width(LINE1)) // 2
L2_X = TEXT_LEFT + (W - TEXT_LEFT - Canvas.text_width(LINE2)) // 2


HALF_WIDTHS = [1, 2, 3, 2, 3, 4, 5, 3, 4, 5, 6, 7]   # three tiers, rows 2-13


def tree_half_width(y):
    if y < TREE_TOP or y > TREE_BOTTOM:
        return -1
    return HALF_WIDTHS[y - TREE_TOP]


def tree_pixels():
    pts = []
    for y in range(H):
        hw = tree_half_width(y)
        for dx in range(-hw, hw + 1):
            pts.append((TREE_CX + dx, y))
    return set(pts)


TREE = tree_pixels()


def garland_pixels():
    """A swag of yellow beads across the lower part of each tier."""
    pts = set()
    for y, sag in ((4, 0), (7, 1), (11, 0)):
        hw = tree_half_width(y)
        for dx in range(-hw + 1, hw):
            if (dx + sag) % 2 == 0:
                pts.add((TREE_CX + dx, y))
    return pts


GARLAND = garland_pixels()


def ornaments():
    rng = random.Random(25)
    spots = []
    cands = sorted(p for p in TREE if p not in GARLAND and p[1] >= TREE_TOP + 2)
    rng.shuffle(cands)
    for p in cands:
        if all(abs(p[0] - q[0]) + abs(p[1] - q[1]) > 2 for q, _, _ in spots):
            spots.append((p, rng.randrange(len(ORN_COLORS)), rng.randrange(FRAMES)))
        if len(spots) >= 14:
            break
    return spots


ORNAMENTS = ornaments()


def flakes():
    rng = random.Random(1225)
    out = []
    for color, n in ((C.WHITE, 10), (C.CYAN, 12), (C.BLUE, 14)):
        for _ in range(n):
            out.append((rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0, 1), color))
    return out


FLAKES = flakes()


def draw_snow(c, f):
    t = f / FRAMES
    for x0, y0, ph, col in reversed(FLAKES):
        y = (y0 + H * t) % H
        x = (x0 + 1.5 * math.sin(2 * math.pi * (t * 2 + ph))) % W
        c.pixel(int(x), int(y), col)


def draw_tree(c, f):
    for x, y in TREE:
        c.pixel(x, y, C.GREEN)
    for x, y in GARLAND:
        # the garland shimmers: one pixel in three turns white, marching down
        c.pixel(x, y, C.WHITE if (x + y - f) % 6 == 0 else C.YELLOW)
    for (x, y), ci, ph in ORNAMENTS:
        phase = (f + ph) % 12
        if phase < 9:
            col = ORN_COLORS[(ci + (f + ph) // 12) % len(ORN_COLORS)]
            c.pixel(x, y, col)
    # trunk and pot
    c.pixel(TREE_CX, 14, C.RED)
    for dx in range(-2, 3):
        c.pixel(TREE_CX + dx, 15, C.YELLOW)
    # star
    beat = f % 8
    star = C.WHITE if beat < 2 else C.YELLOW
    c.pixel(TREE_CX, 1, star)
    c.pixel(TREE_CX - 1, 1, star)
    c.pixel(TREE_CX + 1, 1, star)
    c.pixel(TREE_CX, 0, star)
    if beat < 2:
        c.pixel(TREE_CX - 2, 0, C.YELLOW)
        c.pixel(TREE_CX + 2, 0, C.YELLOW)
        c.pixel(TREE_CX - 2, 2, C.YELLOW)
        c.pixel(TREE_CX + 2, 2, C.YELLOW)


def main():
    anim = Animation(delay=DELAY)
    w1, w2 = Canvas.text_width(LINE1), Canvas.text_width(LINE2)
    for f in range(FRAMES):
        c = anim.frame()
        draw_snow(c, f)
        # glints: line 1 sweeps in the first half, line 2 in the second
        g1 = L1_X - 4 + (f / (FRAMES / 2)) * (w1 + 8) if f < FRAMES // 2 else -99
        g2 = L2_X - 4 + ((f - FRAMES / 2) / (FRAMES / 2)) * (w2 + 8) if f >= FRAMES // 2 else -99
        # clear behind the letters so snow does not chew them up
        for x in range(L1_X - 1, L1_X + w1 + 1):
            for y in range(0, 8):
                c.pixel(x, y, C.BLACK)
        for x in range(L2_X - 1, L2_X + w2 + 1):
            for y in range(8, 16):
                c.pixel(x, y, C.BLACK)
        c.text(LINE1, L1_X, 0, highlight(C.RED, C.WHITE, head=g1, half_width=1))
        c.text(LINE2, L2_X, 9, highlight(C.GREEN, C.WHITE, head=g2, half_width=1))
        draw_tree(c, f)

    assert len(anim) == FRAMES
    out = Path(__file__).resolve().parents[2] / "src/sample/xmas_tree.jt"
    anim.save(out)
    print(f"{out.name}: {anim.describe()}")


if __name__ == "__main__":
    main()
