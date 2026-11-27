"""Text proofs: HarfBuzz shaping (kerning, marks, contextual alternates) + FreeType rasterising."""
import os

import freetype
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from PIL import Image

from .palette import NAVY, OFF


def _bitmap(glyph):
    bm = glyph.bitmap
    if not (bm.width and bm.rows):
        return None
    buf = bytes(bytearray(b for r in range(bm.rows) for b in bm.buffer[r * bm.pitch:r * bm.pitch + bm.width]))
    return Image.frombytes("L", (bm.width, bm.rows), buf)


def _metrics(fontpath):
    hhea = TTFont(fontpath, lazy=True)["hhea"]
    return hhea.ascent, -hhea.descent


def line(fontpath, text, px, kern=True, color=NAVY, bg=OFF, pad=24, asc=None, desc=None, features=None):
    """One shaped line of `text` at `px` pixels per em.

    `asc` and `desc` are the space kept above and below the baseline, in font units;
    they default to the font's hhea ascender and descender.
    """
    if asc is None or desc is None:
        a, d = _metrics(fontpath)
        asc = a if asc is None else asc
        desc = d if desc is None else desc
    face = hb.Face(hb.Blob.from_file_path(fontpath))
    font = hb.Font(face)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, {"kern": kern, **(features or {})})
    ft = freetype.Face(fontpath)
    ft.set_pixel_sizes(0, px)
    sc = px / face.upem
    width = sum(p.x_advance for p in buf.glyph_positions) * sc + 2 * pad
    asc_px, desc_px = asc * sc, desc * sc
    img = Image.new("RGB", (int(width) + 2, int(asc_px + desc_px + 2 * pad)), bg)
    x, base = pad, pad + asc_px
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        ft.load_glyph(info.codepoint, freetype.FT_LOAD_RENDER)
        g = ft.glyph
        m = _bitmap(g)
        if m is not None:
            img.paste(Image.new("RGB", m.size, color),
                      (int(x + pos.x_offset * sc + g.bitmap_left), int(base - pos.y_offset * sc - g.bitmap_top)), m)
        x += pos.x_advance * sc
    return img


def stack(imgs, bg=OFF):
    """Images one under another, left-aligned."""
    out = Image.new("RGB", (max(i.width for i in imgs), sum(i.height for i in imgs)), bg)
    y = 0
    for i in imgs:
        out.paste(i, (0, y))
        y += i.height
    return out


def pad_to(img, width, bg=OFF):
    out = Image.new("RGB", (width, img.height), bg)
    out.paste(img, (0, 0))
    return out


def save_rows(rows, path, bg=OFF):
    """Stack `rows` padded to a common width and save to `path`."""
    w = max(i.width for i in rows)
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    stack([pad_to(i, w, bg) for i in rows], bg).save(path)
    print(path)
    return path


def proof(fontpath, out, px, texts, **kw):
    """Each text unkerned, then kerned, stacked into one image."""
    imgs = []
    for t in texts:
        imgs.append(line(fontpath, t, px, kern=False, **kw))
        imgs.append(line(fontpath, t, px, kern=True, **kw))
    stack(imgs).save(out)
    print(out)
    return out
