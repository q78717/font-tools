"""A tiny TrueType font built on the fly: boxes for A V X x i j, an AV kern pair."""
import pytest
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

CHARS = {"A": 0x41, "V": 0x56, "X": 0x58, "x": 0x78, "i": 0x69, "j": 0x6A, "space": 0x20, "B": 0x42}


def _box(x0, y0, x1, y1):
    pen = TTGlyphPen(None)
    pen.moveTo((x0, y0))
    pen.lineTo((x0, y1))
    pen.lineTo((x1, y1))
    pen.lineTo((x1, y0))
    pen.closePath()
    return pen.glyph()


def make_font(path, blank_b=False):
    fb = FontBuilder(1000, isTTF=True)
    order = [".notdef"] + list(CHARS)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap({u: n for n, u in CHARS.items()})
    glyphs = {n: _box(50, 0, 450, 700) for n in order}
    glyphs["space"] = TTGlyphPen(None).glyph()
    if blank_b:
        glyphs["B"] = TTGlyphPen(None).glyph()
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics({n: (500, 0 if n == "space" else 50) for n in order})
    fb.setupHorizontalHeader(ascent=900, descent=-300)
    fb.setupNameTable({"familyName": "Test", "styleName": "Regular"})
    fb.setupOS2(sTypoAscender=900, sTypoDescender=-300, usWinAscent=900, usWinDescent=300,
                sCapHeight=700, sxHeight=500)
    fb.setupPost()
    addOpenTypeFeaturesFromString(fb.font, "feature kern { pos A V -120; } kern;")
    fb.save(str(path))
    return str(path)


@pytest.fixture(scope="session")
def font(tmp_path_factory):
    return make_font(tmp_path_factory.mktemp("f") / "Test-Regular.ttf")


@pytest.fixture(scope="session")
def bad_font(tmp_path_factory):
    return make_font(tmp_path_factory.mktemp("f") / "Bad-Regular.ttf", blank_b=True)
