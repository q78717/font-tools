"""Compare two builds of a font, ignoring what changes on every build.

Used to prove a refactor did not change the output: rebuild, then
`font-tools compare old/ new/` must report no differences. Timestamps
(head.created/modified), the whole-file checksum (head.checkSumAdjustment)
and table checksums are ignored; everything else is compared table by table
on the decompiled data, so a difference names the table (and, for glyf/hmtx,
the glyphs) that changed.
"""
import os

from fontTools.ttLib import TTFont

IGNORED_HEAD = ("created", "modified", "checkSumAdjustment")
FONT_EXT = (".ttf", ".otf", ".woff", ".woff2")


def _table_xml(font, tag):
    from io import StringIO
    from fontTools.misc.xmlWriter import XMLWriter
    buf = StringIO()
    writer = XMLWriter(buf)
    font[tag].toXML(writer, font)
    return buf.getvalue()


def _glyph_diffs(a, b, tag, limit):
    names = sorted(set(a.getGlyphOrder()) | set(b.getGlyphOrder()))
    out = []
    for n in names:
        if tag == "glyf":
            ga, gb = a["glyf"].get(n), b["glyf"].get(n)
            if ga is None or gb is None:
                same = ga is gb
            else:
                same = ga.compile(a["glyf"]) == gb.compile(b["glyf"])
        else:
            same = a[tag].metrics.get(n) == b[tag].metrics.get(n)
        if not same:
            out.append(n)
            if len(out) >= limit:
                break
    return out


def compare_fonts(path_a, path_b, limit=8):
    """Differences between two font files, as a list of strings (empty: same font)."""
    a, b = TTFont(path_a), TTFont(path_b)
    diffs = []
    tags_a, tags_b = set(a.keys()) - {"GlyphOrder"}, set(b.keys()) - {"GlyphOrder"}
    for t in sorted(tags_a - tags_b):
        diffs.append(f"table {t} only in {path_a}")
    for t in sorted(tags_b - tags_a):
        diffs.append(f"table {t} only in {path_b}")
    if a.getGlyphOrder() != b.getGlyphOrder():
        diffs.append("glyph order differs")
    for tag in sorted(tags_a & tags_b):
        if tag == "head":
            for k in IGNORED_HEAD:
                setattr(a["head"], k, 0)
                setattr(b["head"], k, 0)
        if _table_xml(a, tag) == _table_xml(b, tag):
            continue
        if tag in ("glyf", "hmtx"):
            glyphs = _glyph_diffs(a, b, tag, limit)
            diffs.append(f"{tag}: {', '.join(glyphs) if glyphs else 'differs'}")
        else:
            diffs.append(f"{tag} differs")
    return diffs


def _fonts_in(folder):
    found = {}
    for root, _, files in os.walk(folder):
        for f in files:
            if f.lower().endswith(FONT_EXT):
                found[os.path.relpath(os.path.join(root, f), folder)] = os.path.join(root, f)
    return found


def compare_paths(path_a, path_b):
    """Compare two fonts or two folders of fonts. Returns {relative path: [differences]}."""
    if os.path.isdir(path_a) and os.path.isdir(path_b):
        fa, fb = _fonts_in(path_a), _fonts_in(path_b)
        result = {}
        for rel in sorted(set(fa) | set(fb)):
            if rel not in fb:
                result[rel] = [f"only in {path_a}"]
            elif rel not in fa:
                result[rel] = [f"only in {path_b}"]
            else:
                result[rel] = compare_fonts(fa[rel], fb[rel])
        return result
    if os.path.isdir(path_a) or os.path.isdir(path_b):
        raise ValueError("compare two fonts or two folders, not one of each")
    return {os.path.basename(path_b): compare_fonts(path_a, path_b)}
