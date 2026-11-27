"""`font-tools` command line: QA checks, proofs and the shared Makefile include."""
import argparse
import sys
from importlib import resources

from . import __version__


def _check_font(a):
    from .checks import check_font
    bad = 0
    for path in a.fonts:
        fails = check_font(path, glyphset=a.glyphset, kern_pairs=a.kern or (), min_line_height=a.min_line_height,
                           skip=a.skip or ())
        print(f"{path}: font checks ok" if not fails else f"{path}: {len(fails)} font check(s) failed")
        bad += len(fails)
    return 1 if bad else 0


def _check_shaping(a):
    from .shaping import check_cases, load_cases
    return 1 if check_cases(a.fonts, load_cases(a.cases)) else 0


def _grid(a):
    from .grid import ASCII_SAMPLE, grid, printing_chars
    chars = a.chars or (printing_chars(a.font) if a.all else ASCII_SAMPLE)
    grid(a.font, chars, a.out, px=a.px, cols=a.cols, guides=a.guide or ())
    return 0


def _proof(a):
    from .raster import proof
    proof(a.font, a.out, a.px, a.texts)
    return 0


def _makefile(a):
    sys.stdout.write(resources.files("font_tools").joinpath("data/font.mk").read_text(encoding="utf-8"))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="font-tools", description=__doc__)
    ap.add_argument("--version", action="version", version=f"font-tools {__version__}")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("check-font", help="outline, coverage, shaping and metrics smoke test")
    p.add_argument("fonts", nargs="+")
    p.add_argument("--glyphset", help="required glyph set, e.g. GF_Latin_Core")
    p.add_argument("--kern", action="append", metavar="PAIR",
                   help="pair that must kern (repeatable; default AV To LT Yo)")
    p.add_argument("--no-kern", dest="kern", action="store_const", const=[], help="skip the kerning check")
    p.add_argument("--min-line-height", type=float, default=1.2, help="in em; 0 skips the check")
    p.add_argument("--skip", action="append", choices=("ink", "zones", "short-segments", "jaggy", "ccmp", "marks"),
                   help="leave out a check the design accepts (repeatable)")
    p.set_defaults(func=_check_font, kern=None)

    p = sub.add_parser("check-shaping", help="compare HarfBuzz glyph output with expected names")
    p.add_argument("cases", help='JSON file: {"text": ["glyph", ...], ...}')
    p.add_argument("fonts", nargs="+")
    p.set_defaults(func=_check_shaping)

    p = sub.add_parser("grid", help="glyph grid image")
    p.add_argument("font")
    p.add_argument("out")
    p.add_argument("chars", nargs="?")
    p.add_argument("--all", action="store_true", help="every printing character in the font")
    p.add_argument("--px", type=int, default=96)
    p.add_argument("--cols", type=int, default=16)
    p.add_argument("--guide", type=float, action="append", help="guide height in font units (repeatable)")
    p.set_defaults(func=_grid)

    p = sub.add_parser("proof", help="text lines, unkerned then kerned")
    p.add_argument("font")
    p.add_argument("out")
    p.add_argument("px", type=int)
    p.add_argument("texts", nargs="+")
    p.set_defaults(func=_proof)

    p = sub.add_parser("makefile", help="print the shared Makefile include")
    p.set_defaults(func=_makefile)

    a = ap.parse_args(argv)
    if a.cmd == "check-font" and a.kern is None:
        from .checks import KERN_PAIRS
        a.kern = list(KERN_PAIRS)
    return a.func(a)


if __name__ == "__main__":
    sys.exit(main())
