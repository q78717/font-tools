from font_tools import raster
from font_tools.palette import NAVY, OFF


def test_line_height_follows_metrics(font):
    img = raster.line(font, "AV", 100, pad=10)
    assert img.height == int(0.9 * 100 + 0.3 * 100 + 20)          # hhea defaults
    img = raster.line(font, "AV", 100, pad=10, asc=500, desc=100)
    assert img.height == int(60 + 20)


def test_kerning_tightens_the_line(font):
    kerned = raster.line(font, "AV", 100, kern=True)
    plain = raster.line(font, "AV", 100, kern=False)
    assert kerned.width < plain.width


def test_line_draws_ink(font):
    img = raster.line(font, "A", 100, color=NAVY)
    assert NAVY in {c for _, c in img.getcolors(1 << 16)}


def test_save_rows_pads_to_common_width(font, tmp_path):
    rows = [raster.line(font, "A", 50), raster.line(font, "AVAVAV", 50)]
    out = raster.save_rows(rows, str(tmp_path / "x" / "rows.png"))
    from PIL import Image
    img = Image.open(out)
    assert img.width == max(r.width for r in rows)
    assert img.height == sum(r.height for r in rows)
    assert img.getpixel((img.width - 1, 0)) == OFF


def test_proof_stacks_unkerned_then_kerned(font, tmp_path):
    from PIL import Image
    out = raster.proof(font, str(tmp_path / "p.png"), 40, ["AV", "XA"])
    one = raster.line(font, "AV", 40)
    assert Image.open(out).height == 4 * one.height
