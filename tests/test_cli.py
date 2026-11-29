import os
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


def _family_with_fake_fontspector(tmp_path, capsys, failing):
    """A family repo whose `fontspector` on PATH logs its arguments and fails for `failing`."""
    cli.main(["makefile"])
    (tmp_path / ".font-tools.mk").write_text(capsys.readouterr().out, encoding="utf-8")
    venv = tmp_path / "venv"
    venv.mkdir()
    (venv / "touchfile").write_text("")
    (tmp_path / "requirements.txt").write_text("")
    (tmp_path / "Makefile").write_text(textwrap.dedent(f"""\
        FAMILY = Test
        SOURCES =
        GF_FONTS = fonts/ttf/Test-Regular.ttf fonts/ttf/Test-Bold.ttf
        UNIVERSAL_FONTS = fonts/ttf/TestRing-Regular.ttf
        FONT_VENV = {venv}
        FONT_QA_VENV = {tmp_path / "venv-qa"}
        include .font-tools.mk
        """))
    (tmp_path / "build.stamp").write_text("")
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    fake = bin_dir / "fontspector"
    fake.write_text(textwrap.dedent(f"""\
        #!/bin/sh
        echo "$@" >> {tmp_path / "calls.log"}
        for a in "$@"; do last="$a"; done
        case "$last" in *{failing or "NO-FONT"}*) exit 1;; esac
        exit 0
        """))
    fake.chmod(0o755)
    env = dict(os.environ, PATH=f"{bin_dir}:{os.environ['PATH']}")
    r = subprocess.run(["make", "-s", "test"], cwd=tmp_path, capture_output=True, text=True, env=env)
    calls = (tmp_path / "calls.log").read_text().splitlines()
    return r, calls


def test_make_test_passes_when_fontspector_passes(tmp_path, capsys):
    r, calls = _family_with_fake_fontspector(tmp_path, capsys, failing=None)
    assert r.returncode == 0, r.stdout + r.stderr
    assert len(calls) == 3
    gf = [c for c in calls if "--profile googlefonts" in c]
    assert len(gf) == 2
    for c in gf:   # the google/fonts directory-layout check can't pass in a family repo
        assert "-x googlefonts/repo/dirname_matches_nameid_1" in c and "-e fail" in c


def test_make_test_fails_on_fontspector_failure_but_checks_every_font(tmp_path, capsys):
    r, calls = _family_with_fake_fontspector(tmp_path, capsys, failing="Test-Regular")
    assert r.returncode != 0
    assert len(calls) == 3, "every font still gets a report"
    assert "::error" in r.stdout and "Test-Regular" in r.stdout


def test_make_test_fails_on_universal_profile_failure(tmp_path, capsys):
    r, calls = _family_with_fake_fontspector(tmp_path, capsys, failing="TestRing")
    assert r.returncode != 0
    assert any("--profile universal" in c and "-e fail" in c for c in calls)
