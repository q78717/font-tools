"""Flatten outlines to polygons for quick raster previews straight from glyph code (no font build)."""
from fontTools.pens.basePen import BasePen
from PIL import Image, ImageChops, ImageDraw


class Flat(BasePen):
    """Pen that collects contours as point lists, splitting curves into `steps` segments."""

    def __init__(self, glyphSet=None, steps=8):
        super().__init__(glyphSet)
        self.steps = steps
        self.contours, self.cur = [], []

    def _moveTo(self, p):
        self.cur = [p]

    def _lineTo(self, p):
        self.cur.append(p)

    def _qCurveToOne(self, p1, p2):
        p0 = self.cur[-1]
        for i in range(1, self.steps + 1):
            t = i / self.steps
            a, b, c = (1 - t) ** 2, 2 * (1 - t) * t, t * t
            self.cur.append((a * p0[0] + b * p1[0] + c * p2[0], a * p0[1] + b * p1[1] + c * p2[1]))

    def _curveToOne(self, p1, p2, p3):
        p0 = self.cur[-1]
        for i in range(1, self.steps + 1):
            t = i / self.steps
            a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
            self.cur.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0],
                             a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))

    def _closePath(self):
        if self.cur:
            self.contours.append(self.cur)
        self.cur = []

    _endPath = _closePath


def mask(contours, size, ox, oy, sc):
    """1-bit even-odd fill of `contours` (y-up units) placed at (ox, oy) with scale `sc`."""
    m = Image.new("1", size, 0)
    for c in contours:
        pts = [(ox + x * sc, oy - y * sc) for x, y in c]
        if len(pts) > 2:
            t = Image.new("1", size, 0)
            ImageDraw.Draw(t).polygon(pts, fill=1)
            m = ImageChops.logical_xor(m, t)
    return m
