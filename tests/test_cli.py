import subprocess
import textwrap

import pytest

from font_tools import cli


def test_makefile_prints_shared_targets(capsys):
    assert cli.main(["makefile"]) == 0
    out = capsys.readouterr().out
    for target in ("build:", "test:", "qa:", "proof:", "images:", "update:"):
        assert f"\n{target}" in out


def test_check_font_exit_codes(font, bad_font):
    assert cli.main(["check-font", font, "--kern", "AV"]) == 0
    assert cli.main(["check-font", bad_font, "--no-kern"]) == 1
    assert cli.main(["check-font", bad_font, "--no-kern", "--skip", "ink"]) == 0


def test_check_shaping(font, tmp_path):
    cases = tmp_path / "c.json"
    cases.write_text('{"AV": ["A", "V"]}', encoding="utf-8")
    assert cli.main(["check-shaping", str(cases), font]) == 0
    cases.write_text('{"AV": ["V"]}', encoding="utf-8")
    assert cli.main(["check-shaping", str(cases), font]) == 1


def test_grid_and_proof(font, tmp_path):
    assert cli.main(["grid", font, str(tmp_path / "g.png"), "--all", "--guide", "700"]) == 0
    assert cli.main(["proof", font, str(tmp_path / "p.png"), "40", "AV"]) == 0
    assert (tmp_path / "g.png").exists() and (tmp_path / "p.png").exists()


def test_makefile_include_works_with_make(tmp_path, capsys):
    """A family Makefile including the shared targets: `make -n` resolves every target."""
    cli.main(["makefile"])
    (tmp_path / ".font-tools.mk").write_text(capsys.readouterr().out, encoding="utf-8")
    venv = tmp_path / "venv"
    (venv).mkdir()
    (venv / "touchfile").write_text("")
    (tmp_path / "requirements.txt").write_text("")
    (tmp_path / "requirements-qa.txt").write_text("")
    (tmp_path / "Makefile").write_text(textwrap.dedent(f"""\
        FAMILY = Test
        SOURCES =
        GF_FONTS = fonts/ttf/Test-Regular.ttf
        UNIVERSAL_FONTS = fonts/ttf/TestRing-Regular.ttf
        FONT_VENV = {venv}
        FONT_QA_VENV = {venv}
        include .font-tools.mk
        """))
    for target in ("build", "test", "qa", "proof", "images"):
        r = subprocess.run(["make", "-n", target], cwd=tmp_path, capture_output=True, text=True)
        assert r.returncode == 0, r.stderr
    r = subprocess.run(["make", "-n", "test"], cwd=tmp_path, capture_output=True, text=True)
    assert "--profile googlefonts" in r.stdout and "--profile universal" in r.stdout
    assert "Test-Regular.ttf" in r.stdout and "TestRing-Regular.ttf" in r.stdout
