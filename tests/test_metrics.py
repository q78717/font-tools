from types import SimpleNamespace

from font_tools.metrics import apply, ink_extents, line_metrics


def test_ink_extents_round_outwards():
    assert ink_extents(-293.4, 931.2) == (940, -300)
    assert ink_extents(-300.0, 940.0) == (940, -300)


def test_line_metrics_pads_evenly_to_1_2_em():
    assert line_metrics(670, -210, 1000) == (830, -370)     # Rondel Coin/Ring: 880 -> 1200
    assert line_metrics(860, -360, 1000) == (860, -360)     # already 1.22 em: unchanged
    assert line_metrics(500, -200, 1000) == (750, -450)
    asc, desc = line_metrics(710, -300, 1000)                # odd shortfall (190) rounds up to 10s
    assert asc - desc >= 1200 and asc % 10 == 0 and desc % 10 == 0


def test_apply_writes_line_and_clipping_metrics():
    info = SimpleNamespace()
    assert apply(info, 670, -210, 1000) == (830, -370)
    assert (info.ascender, info.descender) == (670, -210)
    assert (info.openTypeHheaAscender, info.openTypeHheaDescender, info.openTypeHheaLineGap) == (830, -370, 0)
    assert (info.openTypeOS2TypoAscender, info.openTypeOS2TypoDescender, info.openTypeOS2TypoLineGap) == (830, -370, 0)
    assert (info.openTypeOS2WinAscent, info.openTypeOS2WinDescent) == (670, 210)
