"""Glyph grid proof: each character in a cell over horizontal guides and, optionally, a circle."""
import os
import unicodedata

import freetype
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw

from .palette import BASELINE, LINE, NAVY, OFF, RED
from .raster import _bitmap

ASCII_SAMPLE = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~"
SKIP = {0xA0, 0x2028, 0x2029, 0x25CC}


def printing_chars(fontpath, skip=SKIP):
    """Every mapped printing character, without spaces, separators and combining marks."""
    cmap = TTFont(fontpath, lazy=True).getBestCmap()
    return "".join(chr(c) for c in sorted(cmap)
                   if c > 32 and c not in skip and unicodedata.category(chr(c)) not in ("Mn", "Zs", "Zl", "Zp", "Cc"))


def label(c):
    return c if 32 < ord(c) < 127 else f"{ord(c):04X}"


def grid(font, chars, out, px=96, cols=16, cell_w=None, cell_h=None, baseline=None, guides=(), circle=None):
    """Render `chars` from `font` into a grid image at `out`.

    cell_w, cell_h  cell size in pixels (default 1.15 and 1.40 em)
    baseline        baseline position from the cell top, in pixels (default 74% of cell_h)
    guides          heights above the baseline, in font units, drawn as light rules
    circle          (centre height, radius) in font units: a construction circle per cell
    """
    face = freetype.Face(font)
    face.set_pixel_sizes(0, px)
    sc = px / face.units_per_EM
    cw = int(px * 1.15) if cell_w is None else int(cell_w)
    ch = int(px * 1.40) if cell_h is None else int(cell_h)
    base_off = int(ch * 0.74) if baseline is None else baseline
    rows = (len(chars) + cols - 1) // cols
    img = Image.new("RGB", (cols * cw, rows * ch), OFF)
    d = ImageDraw.Draw(img)
    for i, c in enumerate(chars):
        gx, gy = (i % cols) * cw, (i // cols) * ch
        cx = gx + cw / 2
        base = gy + base_off
        if circle:
            cy, r = base - circle[0] * sc, circle[1] * sc
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=LINE, width=1)
        d.line([(gx + 6, base), (gx + cw - 6, base)], fill=BASELINE)
        for h in guides:
            d.line([(gx + 6, base - h * sc), (gx + cw - 6, base - h * sc)], fill=LINE)
        face.load_char(c, freetype.FT_LOAD_RENDER)
        g = face.glyph
        m = _bitmap(g)
        if m is not None:
            ox = cx - g.advance.x / 64 / 2
            img.paste(Image.new("RGB", m.size, NAVY), (int(ox + g.bitmap_left), int(base - g.bitmap_top)), m)
        d.text((gx + 5, gy + 3), label(c), fill=RED)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    img.save(out)
    print(out)
    return out
