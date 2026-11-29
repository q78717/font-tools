"""Release notes for a family release.

The hand-written notes (.github/release-notes.md) say what changed. The
"What's in the zip" section is generated from the files the release
workflow zips, so it cannot go stale: the TTFs and WOFF2s with their
weights, the variable fonts (fonts/variable) with their axis ranges, the
glyph count, the specimen and the license. A "**What's in the
zip**" or "**Files**" section in the notes is replaced; otherwise the
generated one is appended.
"""
import glob
import os
import re

from fontTools.ttLib import TTFont

from .stat import WEIGHT_NAMES

SECTION = re.compile(r"^\*\*(What's in the zip|Files)\*\*\s*$", re.M)


def zip_section(family, fonts_dir="fonts"):
    ttfs = sorted(glob.glob(os.path.join(fonts_dir, "ttf", "*.ttf")))
    woffs = sorted(glob.glob(os.path.join(fonts_dir, "webfonts", "*.woff2")))
    if not ttfs:
        raise ValueError(f"no fonts in {fonts_dir}/ttf")
    fonts = [TTFont(p) for p in ttfs]
    weights = sorted({f["OS/2"].usWeightClass for f in fonts})
    glyphs = max(len(f.getGlyphOrder()) for f in fonts)
    weight_text = ", ".join(f"{WEIGHT_NAMES.get(w, w)} {w}" for w in weights)
    names = lambda paths: ", ".join(f"`{os.path.basename(p)}`" for p in paths)  # noqa: E731
    lines = ["**What's in the zip**",
             f"- `ttf/`: {names(ttfs)} for desktop apps ({weight_text}; {glyphs} glyphs)"]
    if woffs:
        lines.append(f"- `webfonts/`: {names(woffs)} for websites")
    vfs = sorted(glob.glob(os.path.join(fonts_dir, "variable", "*.ttf")))
    if vfs:
        axes = []
        for p in vfs:
            fvar = TTFont(p)["fvar"]
            axes += [f"{a.axisTag} {a.minValue:g}-{a.maxValue:g}" for a in fvar.axes]
        vwoffs = sorted(glob.glob(os.path.join(fonts_dir, "variable", "*.woff2")))
        web = f" and {names(vwoffs)}" if vwoffs else ""
        lines.append(f"- `variable/`: {names(vfs)}{web}, variable font ({', '.join(dict.fromkeys(axes))}): "
                     "every weight in one file")
    lines += [f"- `{family}-Specimen.html`: self-contained interactive specimen, works offline",
              "- `OFL.txt`: SIL Open Font License 1.1"]
    return "\n".join(lines) + "\n"


def release_notes(notes_text, family, fonts_dir="fonts"):
    """The notes with their zip section replaced by (or extended with) the generated one."""
    generated = zip_section(family, fonts_dir)
    m = SECTION.search(notes_text)
    if not m:
        return notes_text.rstrip("\n") + "\n\n" + generated
    nxt = re.compile(r"^\*\*[^*\n]+\*\*\s*$", re.M).search(notes_text, m.end())
    tail = notes_text[nxt.start():] if nxt else ""
    head = notes_text[:m.start()]
    out = head + generated
    if tail:
        out += "\n" + tail
    return out
