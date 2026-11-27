from font_tools import palette


def test_base_colours_match_the_rv_palette():
    assert palette.NAVY == (0x0D, 0x1B, 0x2A)
    assert palette.OFF == (0xF5, 0xF3, 0xEE)
    assert palette.DENIM == (0x3B, 0x5B, 0x8C)
    assert palette.RED == (0xD7, 0x26, 0x38)


def test_blend_matches_line_token_over_background():
    # rgba(13,27,42,0.14) over #f5f3ee
    assert palette.LINE == (213, 213, 211)
    assert palette.blend(palette.NAVY, 1) == palette.NAVY
    assert palette.blend(palette.NAVY, 0) == palette.OFF
