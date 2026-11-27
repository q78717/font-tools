import json

from font_tools import shaping


def test_shape_names(font):
    assert shaping.shape(font, "AV") == ["A", "V"]


def test_check_cases_counts_failures(font, capsys):
    assert shaping.check_cases([font], {"AV": ["A", "V"]}) == 0
    assert "shaping ok" in capsys.readouterr().out
    assert shaping.check_cases([font], {"AV": ["V", "A"], "x": ["x"]}, noun="medallion check") == 1
    assert "1 medallion check(s) failed" in capsys.readouterr().out


def test_load_cases(tmp_path):
    p = tmp_path / "c.json"
    p.write_text(json.dumps({"<RV>": ["a", "b"]}), encoding="utf-8")
    assert shaping.load_cases(str(p)) == {"<RV>": ["a", "b"]}
