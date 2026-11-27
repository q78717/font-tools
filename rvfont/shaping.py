"""Shaping smoke tests: run text through HarfBuzz and compare the glyph names it picks."""
import json

import uharfbuzz as hb


def shape(fontpath, text, features=None):
    """Glyph names HarfBuzz chooses for `text`."""
    font = hb.Font(hb.Face(hb.Blob.from_file_path(fontpath)))
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, features or {})
    return [font.glyph_to_string(i.codepoint) for i in buf.glyph_infos]


def check_cases(fonts, cases, ok_message="shaping ok", noun="shaping check"):
    """Shape every case in every font; print failures. Returns the number of failures.

    `cases` maps input text to the expected list of glyph names.
    """
    bad = 0
    for path in fonts:
        for text, want in cases.items():
            got = shape(path, text)
            if got != want:
                bad += 1
                print(f"FAIL {path} {text!r}: {got}")
    print(ok_message if not bad else f"{bad} {noun}(s) failed")
    return bad


def load_cases(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)
