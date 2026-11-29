"""Outline helpers shared by the family build scripts (skia-pathops paths and pens)."""
from fontTools.agl import UV2AGL
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.basePen import BasePen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen

FLATTEN_STEPS = 8   # line segments per quadratic curve


def union(a, b):
    """Boolean union of two pathops paths."""
    import pathops
    return pathops.op(a, b, pathops.PathOp.UNION)


def path_bounds(path):
    """(xMin, yMin, xMax, yMax) of anything with draw(pen), or None when empty."""
    bp = BoundsPen(None)
    path.draw(bp)
    return bp.bounds


def signed_area(path):
    """Signed area of anything with draw(pen) (positive: counter-clockwise)."""
    ap = AreaPen()
    path.draw(ap)
    return ap.value


class _FlatPen(BasePen):
    def __init__(self):
        super().__init__(None)
        self.contours, self.cur = [], []

    def _moveTo(self, p):
        self.cur = [p]

    def _lineTo(self, p):
        self.cur.append(p)

    def _qCurveToOne(self, p1, p2):
        p0 = self.cur[-1]
        for i in range(1, FLATTEN_STEPS + 1):
            t = i / float(FLATTEN_STEPS)
            a, b, c = (1 - t) ** 2, 2 * (1 - t) * t, t * t
            self.cur.append((a * p0[0] + b * p1[0] + c * p2[0], a * p0[1] + b * p1[1] + c * p2[1]))

    def _closePath(self):
        self.contours.append(self.cur)
        self.cur = []

    _endPath = _closePath


def flatten(source, transform=None):
    """Closed polylines [[(x, y), ...], ...] of an outline, quadratics split into 8 lines.

    source: anything with draw(pen), or a function that draws into a pen.
    transform: optional affine (xx, xy, yx, yy, dx, dy) applied first.
    """
    pen = _FlatPen()
    target = TransformPen(pen, transform) if transform else pen
    (source if callable(source) else source.draw)(target)
    return pen.contours


def production_name(name, unicodes):
    """Production glyph name: the AGL name of the first code point, else uniXXXX / uXXXXX."""
    if not unicodes:
        return name
    cp = unicodes[0]
    if cp in UV2AGL:
        return UV2AGL[cp]
    return f"uni{cp:04X}" if cp <= 0xFFFF else f"u{cp:05X}"
