from PIL import Image

from font_tools import grid


def test_grid_size(font, tmp_path):
    out = grid.grid(font, "AVXxij", str(tmp_path / "new" / "g.png"), px=50, cols=4, guides=(700, 500))
    img = Image.open(out)
    assert img.size == (4 * int(50 * 1.15), 2 * int(50 * 1.40))


def test_grid_with_circle_and_custom_cells(font, tmp_path):
    out = grid.grid(font, "AV", str(tmp_path / "c.png"), px=60, cols=2, cell_w=100, cell_h=120,
                    baseline=90, circle=(300, 400))
    assert Image.open(out).size == (200, 120)


def test_printing_chars_skips_space(font):
    assert grid.printing_chars(font) == "ABVXijx"


def test_label():
    assert grid.label("A") == "A"
    assert grid.label("é") == "00E9"
