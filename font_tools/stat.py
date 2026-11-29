"""STAT tables for static font families.

gftools builder only builds STAT for variable fonts, so each static family
adds one after the build: a single wght entry per font (several entries in a
static font's STAT confuse Windows) named from usWeightClass, plus ital=Roman.
Regular is elidable and, when the family has a Bold, linked to 700. The WOFF2
copies are rewritten from the updated TTFs.
"""
import glob
import os

from fontTools.otlLib.builder import buildStatTable
from fontTools.ttLib import TTFont

WEIGHT_NAMES = {100: "Thin", 200: "ExtraLight", 300: "Light", 400: "Regular", 500: "Medium",
                600: "SemiBold", 700: "Bold", 800: "ExtraBold", 900: "Black"}


def weight_entry(weight, has_bold):
    if weight not in WEIGHT_NAMES:
        raise ValueError(f"usWeightClass {weight} has no standard name")
    entry = dict(value=weight, name=WEIGHT_NAMES[weight])
    if weight == 400:
        entry["flags"] = 0x2                 # elidable: "Regular" drops out of names
        if has_bold:
            entry["linkedValue"] = 700
    return entry


def add_stat(ttf_dir, web_dir=None):
    """Add STAT to every TTF in ttf_dir (and write WOFF2 copies to web_dir). Returns the paths."""
    paths = sorted(glob.glob(os.path.join(ttf_dir, "*.ttf")))
    fonts = [TTFont(p) for p in paths]
    has_bold = any(f["OS/2"].usWeightClass == 700 for f in fonts)
    for path, font in zip(paths, fonts):
        buildStatTable(font, [
            dict(tag="wght", name="Weight", values=[weight_entry(font["OS/2"].usWeightClass, has_bold)]),
            dict(tag="ital", name="Italic", values=[dict(value=0, name="Roman", flags=0x2, linkedValue=1)]),
        ], elidedFallbackName=2, macNames=False)
        font.save(path)
        if web_dir:
            font.flavor = "woff2"
            font.save(os.path.join(web_dir, os.path.basename(path)[:-4] + ".woff2"))
    return paths
