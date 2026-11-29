"""Profile-based auto-kerning shared by the family build scripts.

Each glyph (or kerning group) gets a profile: its leftmost and rightmost ink
on a set of scanlines, widened over a vertical window so a pair never closes
up on a single row. A pair is kerned so the closest approach of the left
glyph's right edge and the right glyph's left edge nears a target gap:

    kv = -round(min(max, factor * (closest gap - target)) / 2) * 2

The family keeps its own tuning (rows, window, factor, max, min, target),
how it flattens outlines into polylines, and how it builds a group's profile
(envelope of every member, or the base letter only).
"""
import numpy as np


def profile(polylines, rows, window, step):
    """(L, R): leftmost and rightmost ink per row of `rows`, widened over `window` units.

    polylines: closed contours as point lists [(x, y), ...] in font units.
    step: the spacing of `rows` (the window covers window // step rows each way).
    Rows without ink are +inf in L and -inf in R.
    """
    L = np.full(rows.shape, np.inf)
    R = np.full(rows.shape, -np.inf)
    for c in polylines:
        if not c:
            continue
        pts = np.array(c + [c[0]], dtype=float)
        for xa, ya, xb, yb in zip(pts[:-1, 0], pts[:-1, 1], pts[1:, 0], pts[1:, 1]):
            lo, hi = min(ya, yb), max(ya, yb)
            m = (rows >= lo) & (rows <= hi)
            if not m.any():
                continue
            xs = xa if ya == yb else xa + (rows[m] - ya) * (xb - xa) / (yb - ya)
            L[m] = np.minimum(L[m], xs)
            R[m] = np.maximum(R[m], xs)
    k = window // step
    Lw, Rw = L.copy(), R.copy()
    for s in range(1, k + 1):
        Lw[s:] = np.minimum(Lw[s:], L[:-s])
        Lw[:-s] = np.minimum(Lw[:-s], L[s:])
        Rw[s:] = np.maximum(Rw[s:], R[:-s])
        Rw[:-s] = np.maximum(Rw[:-s], R[s:])
    return Lw, Rw


def kern_value(adv, right_edge, left_edge, target, factor, kmax):
    """Kerning (even integer) for a pair, or None when the profiles share no row.

    adv: advance width of the left glyph; right_edge: its R profile; left_edge: the
    right glyph's L profile.
    """
    m = np.isfinite(right_edge) & np.isfinite(left_edge)
    if not m.any():
        return None
    dmin = float(np.min(adv - right_edge[m] + left_edge[m]))
    return -int(round(min(kmax, factor * (dmin - target)) / 2.0) * 2)


def kern_pairs(profiles, target, factor, kmax, kmin, loosen=True):
    """{(left, right): value} for every pair of profiles worth kerning.

    profiles: {name: (L, R, advance)}, in the order pairs should be produced.
    target: the gap in font units, or a function (left, right) -> gap.
    loosen: False keeps only negative values (pairs are only tightened).
    A value is kept when |value| >= kmin (or value <= -kmin without loosen).
    """
    gap = target if callable(target) else (lambda a, b: target)
    kerning = {}
    for a, (_, Ra, adv) in profiles.items():
        for b, (Lb, _, _) in profiles.items():
            kv = kern_value(adv, Ra, Lb, gap(a, b), factor, kmax)
            if kv is None:
                continue
            if loosen and abs(kv) >= kmin or not loosen and kv <= -kmin:
                kerning[(a, b)] = kv
    return kerning


def group_kerning(kerning, groups):
    """Name the kerning by UFO groups: (groups plist, kerning with group names).

    groups: {group name: [member glyphs]}; a group with one member is just that glyph.
    """
    left = {g: f"public.kern1.{g}" if len(m) > 1 else g for g, m in groups.items()}
    right = {g: f"public.kern2.{g}" if len(m) > 1 else g for g, m in groups.items()}
    named = {(left.get(a, a), right.get(b, b)): v for (a, b), v in kerning.items()}
    plist = {}
    for g, members in groups.items():
        if len(members) > 1:
            plist[f"public.kern1.{g}"] = list(members)
            plist[f"public.kern2.{g}"] = list(members)
    return plist, named
