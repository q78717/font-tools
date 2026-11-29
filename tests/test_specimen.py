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


def test_shared_shell_snippets_fill_their_placeholders(tmp_path):
    from font_tools.specimen import SHELL, fill, shell_snippet
    tpl = tmp_path / "t.html"
    tpl.write_text("<style>__RV_DARK_PALETTE__\n__RV_TOGGLE_CSS__</style>"
                   "<script>__RV_HEAD_SCRIPT__</script><body><script>__RV_TOGGLE_SCRIPT__</script>__X__")
    out = tmp_path / "o.html"
    fill(str(tpl), str(out), values={"__X__": "ok"})
    html = out.read_text()
    assert "__RV_" not in html and html.endswith("ok")
    assert 'data-theme="dark"' in shell_snippet("dark.css") and "#13263a" in shell_snippet("dark.css")
    assert "rv-theme-ready" in shell_snippet("toggle.js") and ".rv-toggle" in shell_snippet("toggle.css")
    assert set(SHELL.values()) == {"head.js", "toggle.js", "dark.css", "toggle.css"}


def test_templates_without_shell_placeholders_still_fill(tmp_path):
    from font_tools.specimen import fill
    tpl = tmp_path / "t.html"
    tpl.write_text("<p>__X__</p>")
    out = tmp_path / "o.html"
    fill(str(tpl), str(out), values={"__X__": "y"})
    assert out.read_text() == "<p>y</p>"
