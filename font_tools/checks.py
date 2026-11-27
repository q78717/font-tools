"""Smoke tests for a built font, in the spirit of the FontBakery checks Google Fonts runs.

Always: every printing character has ink, no on-curve points just off a vertical
zone, no short or jaggy outline segments, line height and usWin metrics.
When the font has the characters for them: glyph-set coverage, dotless i/j through
ccmp, mark attachment, and kerning of a few classic pairs.
"""
import math
import unicodedata

import uharfbuzz as hb
from fontTools.misc.bezierTools import calcQuadraticArcLength
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont

KERN_PAIRS = ("AV", "To", "LT", "Yo")


class Report:
    def __init__(self):
        self.fails = []

    def check(self, ok, msg):
        if not ok:
            self.fails.append(msg)
            print("FAIL", msg)


def _shape(font, text, features=None):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, features or {})
    return [font.glyph_to_string(i.codepoint) for i in buf.glyph_infos], buf.glyph_positions


def contour_segments(rec):
    """Split a decomposed recording into contours of ("L", p0, p1) / ("Q", p0, c, p1)."""
    contours, cur, here, start = [], [], None, None
    for op, args in rec:
        if op == "moveTo":
            here = start = args[0]
            cur = []
        elif op == "lineTo":
            cur.append(("L", here, args[0]))
            here = args[0]
        elif op == "qCurveTo":
            offs, end = list(args[:-1]), args[-1]
            if end is None:   # all off-curve contour
                end = ((offs[-1][0] + offs[0][0]) / 2, (offs[-1][1] + offs[0][1]) / 2)
                here = start = end
            for i, c in enumerate(offs):
                e = end if i == len(offs) - 1 else ((c[0] + offs[i + 1][0]) / 2, (c[1] + offs[i + 1][1]) / 2)
                cur.append(("Q", here, c, e))
                here = e
        elif op in ("closePath", "endPath"):
            if here is not None and start is not None and here != start:
                cur.append(("L", here, start))
            if cur:
                contours.append(cur)
            cur, here = [], None
    return contours


def seg_length(s):
    if s[0] == "L":
        return math.dist(s[1], s[2])
    return calcQuadraticArcLength(s[1], s[2], s[3])


def outline_problems(rec):
    """Short and jaggy segments, as FontBakery's outline_short_segments and
    outline_jaggy_segments define them (0.6% of the contour length; joins under 0.25 rad)."""
    short, jaggy = [], []
    for segs in contour_segments(rec):
        total = sum(seg_length(s) for s in segs)
        prev_line = segs[-1][0] == "L"
        for s in segs:
            n = seg_length(s)
            if n < 1e-6 or ((n < 3 or n < 0.006 * total) and (prev_line or s[0] == "Q")):
                short.append(s[-1])
            prev_line = s[0] == "L"
        for prev, s in zip(segs[-1:] + segs[:-1], segs):
            a = prev[-1]
            b = prev[-2]                      # in-tangent, reversed: end -> previous point
            c = s[2]                          # out-tangent: start -> next point
            v_in = (b[0] - a[0], b[1] - a[1])
            v_out = (c[0] - a[0], c[1] - a[1])
            m = math.hypot(*v_in) * math.hypot(*v_out)
            if not m:
                continue
            cos = (v_in[0] * v_out[0] + v_in[1] * v_out[1]) / m
            if -1 <= cos <= 1 and 0 < math.acos(cos) <= 0.25:
                jaggy.append(a)
    return short, jaggy


def glyphset_unicodes(name):
    import glyphsets   # ships with gftools
    return set(glyphsets.unicodes_per_glyphset(name))


SKIPPABLE = ("ink", "zones", "short-segments", "jaggy", "ccmp", "marks")


def check_font(path, glyphset=None, kern_pairs=KERN_PAIRS, min_line_height=1.2, skip=()):
    """Run the checks on the font at `path`. Returns the list of failure messages.

    `skip` names checks to leave out (see SKIPPABLE), for findings a design accepts.
    """
    unknown = set(skip) - set(SKIPPABLE)
    if unknown:
        raise ValueError(f"unknown check(s) to skip: {sorted(unknown)}")
    r = Report()
    tt = TTFont(path)
    cmap = tt.getBestCmap()
    gs = tt.getGlyphSet()

    if glyphset:
        need = glyphset_unicodes(glyphset)
        missing = sorted(cp for cp in need if cp not in cmap)
        r.check(not missing, f"missing {glyphset}: " + " ".join(f"U+{c:04X}" for c in missing))

    blank = []
    for cp, name in cmap.items():
        cat = unicodedata.category(chr(cp))
        if cat.startswith("Z") or cat == "Cc" or cp in (0x2028, 0x2029):
            continue
        bp = BoundsPen(gs)
        gs[name].draw(bp)
        if bp.bounds is None:
            blank.append(f"U+{cp:04X}")
    if "ink" not in skip:
        r.check(not blank, "printing characters with no outline: " + " ".join(blank))

    # On-curve points within 2 units of a vertical zone are almost always merge debris.
    # Mirrors FontBakery's outline_alignment_miss: baseline, typo ascender/descender,
    # cap height, and x-height (lowercase letters only).
    os2 = tt["OS/2"]
    zones = (0, os2.sTypoAscender, os2.sTypoDescender, os2.sCapHeight)
    lower = {n for cp, n in cmap.items() if unicodedata.category(chr(cp)) == "Ll"}
    near_miss, short, jaggy = [], [], []
    for name in sorted(set(cmap.values())):
        rp = DecomposingRecordingPen(gs)
        gs[name].draw(rp)
        lines = zones + ((os2.sxHeight,) if name in lower else ())
        for op, args in rp.value:
            if op in ("moveTo", "lineTo", "qCurveTo", "curveTo") and args and args[-1]:
                x, y = args[-1]
                if any(0 < abs(y - z) <= 2 for z in lines):
                    near_miss.append(f"{name}@({x:.0f},{y:.0f})")
        s, j = outline_problems(rp.value)
        short += [f"{name}@({p[0]:.0f},{p[1]:.0f})" for p in s]
        jaggy += [f"{name}@({p[0]:.0f},{p[1]:.0f})" for p in j]
    if "zones" not in skip:
        r.check(not near_miss, "on-curve points just off a vertical zone: " + " ".join(near_miss))
    if "short-segments" not in skip:
        r.check(not short, "short segments: " + " ".join(short))
    if "jaggy" not in skip:
        r.check(not jaggy, "jaggy joins: " + " ".join(jaggy))

    font = hb.Font(hb.Face(hb.Blob.from_file_path(path)))
    has = lambda *cps: all(cp in cmap for cp in cps)  # noqa: E731
    if "ccmp" not in skip and has(ord("i"), ord("j"), 0x0303, 0x0301):
        # No precomposed forms exist for these, so HarfBuzz must use ccmp and mark attachment.
        names, _ = _shape(font, "ĩj́")
        r.check(names[0] == "dotlessi" and names[2] in ("dotlessj", "uni0237"), f"ccmp dotless i/j: {names}")
    if "marks" not in skip and has(ord("x"), ord("X"), 0x0301):
        _, pos = _shape(font, "x́")
        _, pos_cap = _shape(font, "X́")
        r.check(len(pos) == 2 and len(pos_cap) == 2 and pos[1].y_offset == 0 and pos_cap[1].y_offset > 150,
                f"mark attachment: x+acute {[p.y_offset for p in pos]}, X+acute {[p.y_offset for p in pos_cap]}")

    for pair in kern_pairs:
        if not has(*map(ord, pair)):
            continue
        _, kerned = _shape(font, pair, {"kern": True})
        _, plain = _shape(font, pair, {"kern": False})
        r.check(kerned[0].x_advance < plain[0].x_advance, f"no kerning for {pair}")

    hhea, head = tt["hhea"], tt["head"]
    if min_line_height:
        r.check(hhea.ascent - hhea.descent >= min_line_height * head.unitsPerEm,
                f"line height below {min_line_height} em")
    r.check(os2.usWinAscent >= head.yMax and os2.usWinDescent >= -head.yMin, "usWin metrics clip glyphs")
    return r.fails
