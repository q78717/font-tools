from font_tools import checks


def test_clean_font_passes(font):
    # boxes have no curves, so outline checks pass; AV kerns; 1.2 em line height
    assert checks.check_font(font, kern_pairs=("AV",)) == []


def test_missing_kerning_is_reported(font):
    fails = checks.check_font(font, kern_pairs=("XA",))
    assert fails == ["no kerning for XA"]


def test_pairs_with_unmapped_characters_are_skipped(font):
    assert checks.check_font(font, kern_pairs=("To",)) == []


def test_blank_printing_glyph_is_reported(bad_font):
    fails = checks.check_font(bad_font, kern_pairs=())
    assert any("no outline" in f and "U+0042" in f for f in fails)


def test_line_height_threshold(font):
    assert checks.check_font(font, kern_pairs=(), min_line_height=1.3) == ["line height below 1.3 em"]
    assert checks.check_font(font, kern_pairs=(), min_line_height=0) == []


def test_short_and_jaggy_segments():
    rec = [("moveTo", ((0, 0),)), ("lineTo", ((0, 100),)), ("lineTo", ((1, 100),)),
           ("lineTo", ((100, 0),)), ("closePath", ())]
    short, jaggy = checks.outline_problems(rec)
    assert (1, 100) in short
    rec = [("moveTo", ((0, 0),)), ("lineTo", ((100, 0),)), ("lineTo", ((0, 10),)), ("closePath", ())]
    _, jaggy = checks.outline_problems(rec)
    assert jaggy


def test_skip_leaves_out_named_checks(bad_font):
    assert checks.check_font(bad_font, kern_pairs=(), skip=("ink",)) == []


def test_skip_rejects_unknown_names(font):
    import pytest
    with pytest.raises(ValueError):
        checks.check_font(font, skip=("nope",))
