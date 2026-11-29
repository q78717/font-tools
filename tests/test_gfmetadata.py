import os
import textwrap

import pytest

from font_tools import gfmetadata

from conftest import make_font


@pytest.fixture
def repo(tmp_path):
    r = tmp_path / "font-test"
    (r / "fonts" / "ttf").mkdir(parents=True)
    make_font(r / "fonts" / "ttf" / "Test-Regular.ttf")
    (r / "OFL.txt").write_text("Copyright 2026 The Test Project Authors\n\nSIL Open Font License, Version 1.1\n")
    art = r / "documentation" / "article"
    art.mkdir(parents=True)
    (art / "ARTICLE.en_us.html").write_text('<p>Test.</p><img src="test-article.png">')
    (art / "test-article.png").write_bytes(b"png")
    (r / "Makefile").write_text(textwrap.dedent("""\
        # Test family.
        FAMILY = Test
        SOURCES = sources/build_test.py
        GF_FONTS = fonts/ttf/Test-Regular.ttf
        UNIVERSAL_FONTS =
        """))
    return r


def test_stage_matches_google_fonts_layout(repo, tmp_path):
    out = gfmetadata.stage(str(repo), str(tmp_path / "gf"))
    assert out.endswith(os.path.join("ofl", "test"))
    assert sorted(os.listdir(out)) == ["OFL.txt", "Test-Regular.ttf", "article"]
    assert sorted(os.listdir(os.path.join(out, "article"))) == ["ARTICLE.en_us.html", "test-article.png"]


def test_gf_check_passes_every_file_google_fonts_holds(repo, tmp_path):
    (repo / "METADATA.pb").write_text('name: "Test"\n')
    log = tmp_path / "args.txt"
    fake = tmp_path / "fontspector"
    fake.write_text(f'#!/bin/sh\nfor a in "$@"; do echo "$a"; done > {log}\nexit 3\n')
    fake.chmod(0o755)
    assert gfmetadata.gf_check(str(repo), exclude=["googlefonts/tofu"], fontspector=str(fake)) == 3
    args = log.read_text().split()
    assert args[:2] == ["--profile", "googlefonts"] and "-e" in args and "googlefonts/tofu" in args
    names = [os.path.basename(a) for a in args]
    for f in ("METADATA.pb", "Test-Regular.ttf", "OFL.txt", "ARTICLE.en_us.html", "test-article.png"):
        assert f in names, f


def test_metadata_keeps_curated_fields_and_maps_sources(repo):
    pytest.importorskip("gfmetadata")
    if gfmetadata.shutil.which("gftools") is None and not os.path.exists(
            os.path.join(os.path.dirname(gfmetadata.sys.executable), "gftools")):
        pytest.skip("gftools not installed")
    assert gfmetadata.write_metadata(str(repo), category="DISPLAY", designer="RV") is True
    text = (repo / "METADATA.pb").read_text()
    for line in ('name: "Test"', 'designer: "RV"', 'license: "OFL"', 'category: "DISPLAY"',
                 'repository_url: "https://github.com/q78717/font-test"', 'branch: "main"',
                 'source_file: "fonts/ttf/Test-Regular.ttf"', 'dest_file: "article/ARTICLE.en_us.html"'):
        assert line in text, line
    # regenerating without options keeps designer/category/date and changes nothing
    assert gfmetadata.write_metadata(str(repo), check=True) is False
