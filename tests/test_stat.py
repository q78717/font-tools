import shutil

import pytest
from fontTools.ttLib import TTFont

from font_tools import cli
from font_tools.stat import weight_entry

from conftest import make_font


def _family(tmp_path, weights):
    ttf = tmp_path / "ttf"
    ttf.mkdir()
    for w in weights:
        p = make_font(ttf / f"Test-{w}.ttf")
        f = TTFont(p)
        f["OS/2"].usWeightClass = w
        f.save(p)
    web = tmp_path / "web"
    web.mkdir()
    return ttf, web


def _wght(path):
    stat = TTFont(path)["STAT"].table
    (val,) = [v for v in stat.AxisValueArray.AxisValue if stat.DesignAxisRecord.Axis[v.AxisIndex].AxisTag == "wght"]
    return val


def test_single_weight_regular_is_elidable_and_unlinked(tmp_path):
    ttf, web = _family(tmp_path, [400])
    assert cli.main(["add-stat", str(ttf), str(web)]) == 0
    v = _wght(ttf / "Test-400.ttf")
    assert (v.Format, v.Value, v.Flags) == (1, 400, 0x2)
    assert (web / "Test-400.woff2").exists()


def test_regular_links_to_bold_when_family_has_bold(tmp_path):
    ttf, web = _family(tmp_path, [300, 400, 700])
    cli.main(["add-stat", str(ttf), str(web)])
    v = _wght(ttf / "Test-400.ttf")
    assert (v.Format, v.Value, v.LinkedValue, v.Flags) == (3, 400, 700, 0x2)
    assert (_wght(ttf / "Test-300.ttf").Value, _wght(ttf / "Test-700.ttf").Value) == (300, 700)


def test_weight_names_and_unknown_weight():
    assert weight_entry(300, False) == {"value": 300, "name": "Light"}
    with pytest.raises(ValueError):
        weight_entry(450, False)
