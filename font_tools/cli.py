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


def _compare(a):
    from .compare import compare_paths
    changed = 0
    for rel, diffs in compare_paths(a.old, a.new).items():
        if diffs:
            changed += 1
            print(f"{rel}: differs")
            for d in diffs:
                print(f"  {d}")
        else:
            print(f"{rel}: same")
    return 1 if changed else 0


def _add_stat(a):
    from .stat import add_stat
    for p in add_stat(a.ttf_dir, a.web_dir):
        print("STAT added:", p)
    return 0


def _metadata(a):
    from .gfmetadata import write_metadata
    changed = write_metadata(a.repo, check=a.check, category=a.category, designer=a.designer)
    if a.check:
        print("METADATA.pb differs (run `font-tools metadata`)" if changed else "METADATA.pb up to date")
        return 1 if changed else 0
    print("wrote METADATA.pb" if changed else "METADATA.pb up to date")
    return 0


def _gf_check(a):
    from .gfmetadata import gf_check
    return gf_check(a.repo, exclude=a.exclude or (), fontspector=a.fontspector)


def _release_notes(a):
    from .notes import release_notes
    text = open(a.notes, encoding="utf-8").read() if a.notes else ""
    out = release_notes(text, a.family, a.fonts)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(out)
    else:
        sys.stdout.write(out)
    return 0


def _sync(a):
    from .sync import sync, tag
    changed = sync(a.repo, check=a.check)
    if a.check:
        for p in changed:
            print(f"{p}: differs from font-tools {tag()} (run `font-tools sync`)")
        print("repo boilerplate in sync" if not changed else f"{len(changed)} file(s) out of sync")
        return 1 if changed else 0
    for p in changed:
        print(f"wrote {p}")
    print(f"repo boilerplate in sync with font-tools {tag()}" if not changed else f"{len(changed)} file(s) updated")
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

    p = sub.add_parser("compare", help="compare two builds (fonts or folders), ignoring timestamps")
    p.add_argument("old")
    p.add_argument("new")
    p.set_defaults(func=_compare)

    p = sub.add_parser("add-stat", help="add STAT to static TTFs and refresh their WOFF2 copies")
    p.add_argument("ttf_dir")
    p.add_argument("web_dir", nargs="?", help="where the .woff2 copies go (optional)")
    p.set_defaults(func=_add_stat)

    p = sub.add_parser("metadata", help="write the Google Fonts METADATA.pb (needs gftools)")
    p.add_argument("--repo", default=".")
    p.add_argument("--category", help="e.g. DISPLAY (default: keep the current one)")
    p.add_argument("--designer", help="default: keep the current one")
    p.add_argument("--check", action="store_true", help="only report whether it would change (exit 1)")
    p.set_defaults(func=_metadata)

    p = sub.add_parser("gf-check", help="fontspector googlefonts profile on a google/fonts-style copy, METADATA.pb included")
    p.add_argument("--repo", default=".")
    p.add_argument("-x", "--exclude", action="append", metavar="CHECK", help="fontspector check id to skip (repeatable)")
    p.add_argument("--fontspector", default="fontspector", help="fontspector binary")
    p.set_defaults(func=_gf_check)

    p = sub.add_parser("release-notes", help="release notes with a generated \"What's in the zip\" section")
    p.add_argument("--family", required=True)
    p.add_argument("--notes", help="hand-written notes (e.g. .github/release-notes.md)")
    p.add_argument("--fonts", default="fonts", help="folder with ttf/ and webfonts/")
    p.add_argument("--out", help="write here instead of stdout")
    p.set_defaults(func=_release_notes)

    p = sub.add_parser("sync", help="write the shared repo boilerplate (workflows, requirements, Makefile)")
    p.add_argument("--repo", default=".", help="family repo (default: current folder)")
    p.add_argument("--check", action="store_true", help="only report files that differ (exit 1)")
    p.set_defaults(func=_sync)

    p = sub.add_parser("makefile", help="print the shared Makefile include")
    p.set_defaults(func=_makefile)

    a = ap.parse_args(argv)
    if a.cmd == "check-font" and a.kern is None:
        from .checks import KERN_PAIRS
        a.kern = list(KERN_PAIRS)
    return a.func(a)


if __name__ == "__main__":
    sys.exit(main())
