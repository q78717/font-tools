"""Vertical metrics for the family build scripts.

One policy for every family:
- the ink extents (highest and lowest point of any glyph in the family),
  rounded outwards to 10 units, are the win metrics, which is all clipping
  needs, and the UFO ascender/descender;
- the hhea and typo metrics (the line height) are the ink extents padded
  evenly above and below, in steps of 10 units, to at least 1.2 em, which
  Google Fonts asks for; the line gap is 0.
"""
import math

MIN_LINE = 1.2   # em, Google Fonts guidance: ascender + |descender| + lineGap >= 1.2 em
STEP = 10        # metrics are rounded to multiples of this


def ink_extents(ymin, ymax, step=STEP):
    """(ascender, descender) covering ymin..ymax, rounded outwards to `step` units."""
    return int(math.ceil(ymax / step) * step), int(math.floor(ymin / step) * step)


def line_metrics(asc, desc, upm, min_line=MIN_LINE, step=STEP):
    """hhea/typo (ascender, descender): the ink extents padded evenly to at least min_line em."""
    short = max(0, math.ceil(min_line * upm) - (asc - desc))
    pad = int(math.ceil(short / 2 / step) * step)
    return asc + pad, desc - pad


def apply(info, asc, desc, upm, min_line=MIN_LINE):
    """Write the vertical metrics into a ufoLib2 / defcon font info. Returns the line (asc, desc)."""
    line_asc, line_desc = line_metrics(asc, desc, upm, min_line)
    info.ascender, info.descender = asc, desc
    info.openTypeHheaAscender, info.openTypeHheaDescender, info.openTypeHheaLineGap = line_asc, line_desc, 0
    info.openTypeOS2TypoAscender, info.openTypeOS2TypoDescender, info.openTypeOS2TypoLineGap = line_asc, line_desc, 0
    info.openTypeOS2WinAscent, info.openTypeOS2WinDescent = asc, -desc
    return line_asc, line_desc
