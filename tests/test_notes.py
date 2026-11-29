from fontTools.ttLib import TTFont

from font_tools import cli
from font_tools.notes import release_notes, zip_section

from conftest import make_font

NOTES = """**Test 1.100** is ready.

**New**
- More glyphs

**What's in the zip**
- `ttf/`: stale list
- 91 characters

**Under the hood**
- Tests
"""


def _fonts(tmp_path, weights=(300, 700)):
    (tmp_path / "fonts" / "ttf").mkdir(parents=True)
    (tmp_path / "fonts" / "webfonts").mkdir()
    for w in weights:
        p = make_font(tmp_path / "fonts" / "ttf" / f"Test-{w}.ttf")
        f = TTFont(p)
        f["OS/2"].usWeightClass = w
        f.save(p)
        (tmp_path / "fonts" / "webfonts" / f"Test-{w}.woff2").write_bytes(b"")
    return str(tmp_path / "fonts")


def test_zip_section_lists_files_weights_and_glyphs(tmp_path):
    s = zip_section("Test", _fonts(tmp_path))
    assert "`Test-300.ttf`, `Test-700.ttf`" in s and "(Light 300, Bold 700; 9 glyphs)" in s
    assert "`Test-300.woff2`" in s and "`Test-Specimen.html`" in s and "`OFL.txt`" in s


def test_stale_section_is_replaced_and_the_rest_kept(tmp_path):
    out = release_notes(NOTES, "Test", _fonts(tmp_path))
    assert "stale list" not in out and "91 characters" not in out
    assert out.startswith("**Test 1.100** is ready.") and "**New**\n- More glyphs" in out
    assert out.index("**What's in the zip**") < out.index("**Under the hood**")
    assert out.count("**What's in the zip**") == 1


def test_appended_when_missing_and_cli(tmp_path, capsys):
    fonts = _fonts(tmp_path, (400,))
    notes = tmp_path / "notes.md"
    notes.write_text("**Test 1.000**\n")
    assert cli.main(["release-notes", "--family", "Test", "--notes", str(notes), "--fonts", fonts]) == 0
    out = capsys.readouterr().out
    assert out.startswith("**Test 1.000**\n\n**What's in the zip**") and "Regular 400" in out


def test_variable_fonts_are_listed_with_their_axes(tmp_path):
    from fontTools.ttLib import newTable
    from fontTools.ttLib.tables._f_v_a_r import Axis
    fonts = _fonts(tmp_path)
    (tmp_path / "fonts" / "variable").mkdir()
    vf = make_font(tmp_path / "fonts" / "variable" / "Test[wght].ttf")
    f = TTFont(vf)
    axis = Axis()
    axis.axisTag, axis.minValue, axis.defaultValue, axis.maxValue = "wght", 300, 400, 700
    axis.axisNameID = f["name"].addName("Weight")
    f["fvar"] = newTable("fvar")
    f["fvar"].axes, f["fvar"].instances = [axis], []
    f.save(vf)
    (tmp_path / "fonts" / "variable" / "Test[wght].woff2").write_bytes(b"")
    s = zip_section("Test", fonts)
    assert "- `variable/`: `Test[wght].ttf` and `Test[wght].woff2`, variable font (wght 300-700)" in s
    assert "`Test[wght].ttf`" not in s.split("variable/")[0], "the variable font is not listed under ttf/"


def test_no_variable_line_without_variable_fonts(tmp_path):
    assert "variable/" not in zip_section("Test", _fonts(tmp_path))
