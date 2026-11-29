from fontTools.ttLib import TTFont

from font_tools import cli
from font_tools.compare import compare_fonts, compare_paths

from conftest import make_font


def _rebuild(path, mutate=None):
    f = TTFont(path)
    f["head"].created += 12345        # every build stamps new times
    f["head"].modified += 67890
    if mutate:
        mutate(f)
    f.save(path)
    return path


def test_same_font_with_new_timestamps_is_same(tmp_path):
    a = make_font(tmp_path / "a.ttf")
    b = _rebuild(make_font(tmp_path / "b.ttf"))
    assert compare_fonts(a, b) == []


def test_changed_glyph_is_named(tmp_path):
    a = make_font(tmp_path / "a.ttf")
    b = make_font(tmp_path / "b.ttf", blank_b=True)
    diffs = compare_fonts(a, b)
    assert any(d.startswith("glyf:") and "B" in d for d in diffs), diffs


def test_changed_metric_and_name(tmp_path):
    a = make_font(tmp_path / "a.ttf")

    def mutate(f):
        f["hhea"].ascent += 10
        f["name"].setName("Other", 1, 3, 1, 0x409)
    b = _rebuild(make_font(tmp_path / "b.ttf"), mutate)
    diffs = compare_fonts(a, b)
    assert "hhea differs" in diffs and "name differs" in diffs


def test_folders_and_cli(tmp_path, capsys):
    old, new = tmp_path / "old", tmp_path / "new"
    for d in (old, new):
        (d / "ttf").mkdir(parents=True)
        make_font(d / "ttf" / "Test-Regular.ttf")
    _rebuild(str(new / "ttf" / "Test-Regular.ttf"))
    assert cli.main(["compare", str(old), str(new)]) == 0
    assert "ttf/Test-Regular.ttf: same" in capsys.readouterr().out

    make_font(new / "ttf" / "Test-Bold.ttf")
    result = compare_paths(str(old), str(new))
    assert result["ttf/Test-Bold.ttf"] == [f"only in {new}"]
    assert cli.main(["compare", str(old), str(new)]) == 1
