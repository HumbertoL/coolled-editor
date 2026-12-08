"""Frame 7 of the rotoscoped sleigh: a photo negative of reference frame 14.

Every pixel is replaced by its complement in the 3-bit palette: the black
night sky turns white, the yellow sleigh and reindeer go blue, the blue snow
goes yellow, the magenta moon goes green and the red house goes cyan.
"""

STYLE = "Photo negative"


def draw(c, ref):
    for y in range(c.height):
        for x in range(c.width):
            r, g, b = ref.get(x, y)
            c.pixel(x, y, (1 - r, 1 - g, 1 - b))
