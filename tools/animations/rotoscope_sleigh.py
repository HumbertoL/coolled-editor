#!/usr/bin/env python3
"""
Rotoscope sleigh -- one flight, twenty art styles, one style per frame.

Rotoscoping is tracing over live footage frame by frame. Here the "footage"
is src/sample/santa_sleigh.jt: frame i of this animation traces reference
frame 2*i, so Santa's sleigh and reindeer cross the rooftops at exactly the
reference positions while the drawing style changes on every frame. The
motion reads as one continuous flight; only the look keeps jumping.

Each frame was drawn by a different artist agent as its own module in
rotoscope_sleigh/frame_NN.py, defining STYLE and draw(c, ref), where c is a
blank 96x16 Canvas and ref the reference frame to trace. This script only
loads the reference, runs each module and stacks the results:

     0  Rotoscope outline        10  Halftone print
     1  Sunset silhouette        11  Green phosphor terminal
     2  Neon sign                12  Pop art
     3  Pointillism              13  Christmas jumper knit
     4  Stained glass            14  Shadow puppet
     5  Woodcut / linocut        15  X-ray
     6  Blueprint                16  Cubist
     7  Photo negative           17  Snow globe
     8  Thermal camera           18  Chalkboard
     9  Child's crayon drawing   19  Glitch art

A missing or broken frame module is an error, not a skipped frame: a gap
would break the traced motion.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from jtkit import Animation, Canvas  # noqa: E402
from jtkit.animation import load_jt  # noqa: E402

FRAMES = 20
DELAY = 160
STEP = 2  # frame i traces reference frame STEP * i
ROOT = Path(__file__).resolve().parents[2]
REFERENCE = ROOT / "src/sample/santa_sleigh.jt"
FRAME_DIR = Path(__file__).resolve().parent / "rotoscope_sleigh"


def load_frame_module(index):
    path = FRAME_DIR / f"frame_{index:02d}.py"
    if not path.is_file():
        raise FileNotFoundError(f"Missing frame module: {path}")
    spec = importlib.util.spec_from_file_location(f"rotoscope_frame_{index:02d}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    for name in ("STYLE", "draw"):
        if not hasattr(module, name):
            raise AttributeError(f"{path.name} does not define {name}")
    return module


def build():
    reference = load_jt(REFERENCE)
    needed = STEP * (FRAMES - 1) + 1
    if len(reference) < needed:
        raise ValueError(f"{REFERENCE.name} has {len(reference)} frames, need {needed}")
    anim = Animation(reference.width, reference.height, delay=DELAY)
    for index in range(FRAMES):
        module = load_frame_module(index)
        ref = reference[STEP * index].clone()
        canvas = Canvas(reference.width, reference.height)
        module.draw(canvas, ref)
        if canvas.is_blank():
            raise ValueError(f"frame_{index:02d}.py ({module.STYLE}) drew nothing")
        anim.add(canvas)
    return anim


if __name__ == "__main__":
    animation = build()
    out = ROOT / "src/sample/rotoscope_sleigh.jt"
    animation.save(out)
    print(f"{out.name}: {animation.describe()}")
