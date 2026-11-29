from types import SimpleNamespace

import pytest

from font_tools.outline import flatten, path_bounds, production_name, signed_area
from font_tools.ufo import copyright_notice, set_font_info, style_map


def test_set_font_info_single_weight_family():
    info = SimpleNamespace()
    set_font_info(info, family="Rondel Coin", version="1.600", repo="font-rondel", vendor="RNDL", project="Rondel",
                  description="Circles.")
    assert (info.familyName, info.styleName) == ("Rondel Coin", "Regular")
    assert (info.styleMapFamilyName, info.styleMapStyleName) == ("Rondel Coin", "regular")
    assert (info.versionMajor, info.versionMinor) == (1, 600)
    assert info.copyright == "Copyright 2026 The Rondel Project Authors (https://github.com/q78717/font-rondel)"
    assert info.openTypeNameManufacturer == "The Rondel Project Authors"
    assert info.openTypeNameManufacturerURL == "https://github.com/q78717/font-rondel"
    assert info.openTypeNameLicense.startswith("This Font Software is licensed under the SIL Open Font License")
    assert info.openTypeNameDescription == "Circles."
    assert (info.openTypeOS2Selection, info.openTypeOS2Type, info.openTypeOS2VendorID) == ([7, 8], [], "RNDL")
    assert (info.openTypeOS2WeightClass, info.openTypeOS2WidthClass) == (400, 5)
    assert info.postscriptUnderlinePosition == -120
    assert info.postscriptFontName == "RondelCoin-Regular"


def test_set_font_info_weights_and_description_left_alone():
    info = SimpleNamespace(openTypeNameDescription="keep")
    set_font_info(info, family="Arclight", style="Light", version="1.000", repo="font-arclight", vendor="ARCL",
                  weight=300, wws=False)
    assert (info.styleMapFamilyName, info.styleMapStyleName) == ("Arclight Light", "regular")
    assert info.openTypeOS2Selection == [7] and info.openTypeOS2WeightClass == 300
    assert info.postscriptFontName == "Arclight-Light"
    assert info.openTypeNameDescription == "keep"


@pytest.mark.parametrize("style,expected", [("Regular", ("F", "regular")), ("Bold", ("F", "bold")),
                                            ("Light", ("F Light", "regular")), ("Bold Italic", ("F", "bold italic"))])
def test_style_map(style, expected):
    assert style_map("F", style) == expected


def test_copyright_notice():
    assert copyright_notice("Vektra", "font-vektra", 2027) == \
        "Copyright 2027 The Vektra Project Authors (https://github.com/q78717/font-vektra)"


def _square(pen):
    pen.moveTo((0, 0)); pen.lineTo((0, 10)); pen.lineTo((10, 10)); pen.lineTo((10, 0)); pen.closePath()


class _Drawable:
    def draw(self, pen):
        _square(pen)


def test_bounds_area_and_flatten():
    assert path_bounds(_Drawable()) == (0, 0, 10, 10)
    assert abs(signed_area(_Drawable())) == 100
    (poly,) = flatten(_square, transform=(2, 0, 0, 2, 5, 0))
    assert poly[0] == (5, 0) and (25, 20) in poly


def test_flatten_splits_quadratics_into_eight():
    def curve(pen):
        pen.moveTo((0, 0)); pen.qCurveTo((5, 10), (10, 0)); pen.closePath()
    (poly,) = flatten(curve)
    assert len(poly) == 1 + 8 and poly[-1] == (10.0, 0.0)


def test_production_name():
    assert production_name("Aacute", [0xC1]) == "Aacute"
    assert production_name("x.alt", []) == "x.alt"
    assert production_name("acutecomb", [0x301]) == "acutecomb"
    assert production_name("dotbelowcomb", [0x1E9E]) == "uni1E9E"
    assert production_name("emoji", [0x1F600]) == "u1F600"
