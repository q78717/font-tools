import base64
import plistlib

import pytest

from font_tools import specimen


def test_fill_inlines_fonts_and_values(font, tmp_path):
    tpl = tmp_path / "t.html"
    tpl.write_text("<f>__FONT_REGULAR__</f><v>__VERSION__</v><k>__KERN__ __KERN__</k>", encoding="utf-8")
    out = tmp_path / "out" / "index.html"
    n = specimen.fill(str(tpl), str(out), fonts={"__FONT_REGULAR__": font},
                      values={"__VERSION__": "1.000", "__KERN__": "1,234"})
    text = out.read_text(encoding="utf-8")
    assert n == len(text)
    assert base64.b64encode(open(font, "rb").read()).decode() in text
    assert "<v>1.000</v><k>1,234 1,234</k>" in text


def test_fill_rejects_missing_placeholder(tmp_path):
    tpl = tmp_path / "t.html"
    tpl.write_text("nothing here", encoding="utf-8")
    with pytest.raises(KeyError):
        specimen.fill(str(tpl), str(tmp_path / "o.html"), values={"__X__": "1"})


def test_kern_pairs(tmp_path):
    ufo = tmp_path / "A.ufo"
    ufo.mkdir()
    assert specimen.kern_pairs(str(ufo)) == 0
    with open(ufo / "kerning.plist", "wb") as fh:
        plistlib.dump({"A": {"V": -50, "W": -40}, "public.kern1.T": {"o": -30}}, fh)
    assert specimen.kern_pairs(str(ufo)) == 3


def test_to_json_compact():
    assert specimen.to_json({"a": [1, "é"]}, ensure_ascii=False) == '{"a":[1,"é"]}'
