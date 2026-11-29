import subprocess

import pytest

from font_tools import cli
from font_tools.sync import BEGIN, END, read_makefile, sync, tag

OLD_MAKEFILE = """\
# Follows the googlefonts-project-template Makefile. Test's source is generated
# by sources/build_test.py.
#
# build, test, qa, proof, images and update are shared by every font family repo: they
# come from font-tools.
FAMILY = Test
SOURCES = sources/build_test.py $(wildcard sources/config*.yaml)
GF_FONTS = fonts/ttf/Test-Regular.ttf
UNIVERSAL_FONTS = 

help:
\t@echo old
"""

REQ_TXT = """\
fonttools==4.68.0
font-tools @ git+https://github.com/q78717/font-tools@v0.1.0
    # via -r requirements.in
gftools==0.10.7
"""


@pytest.fixture
def repo(tmp_path):
    (tmp_path / "Makefile").write_text(OLD_MAKEFILE)
    (tmp_path / "requirements.txt").write_text(REQ_TXT)
    return tmp_path


def test_read_old_makefile_keeps_family_header_and_settings():
    header, settings = read_makefile(OLD_MAKEFILE)
    assert header.splitlines() == [
        "# Follows the googlefonts-project-template Makefile. Test's source is generated",
        "# by sources/build_test.py.",
    ]
    assert settings.splitlines()[0] == "FAMILY = Test"
    assert len(settings.splitlines()) == 4


def test_sync_writes_boilerplate_then_is_idempotent(repo):
    changed = sync(str(repo))
    assert set(changed) == {".gitignore", "requirements.in", "requirements-qa.txt", "requirements.txt", "Makefile",
                            ".github/workflows/build.yml", ".github/workflows/pages.yml",
                            ".github/workflows/release.yml"}
    assert sync(str(repo), check=True) == []
    assert sync(str(repo)) == []

    mk = (repo / "Makefile").read_text()
    assert mk.startswith("# Follows the googlefonts-project-template Makefile. Test's")
    assert f"{BEGIN}\nFAMILY = Test\n" in mk and f"UNIVERSAL_FONTS =\n{END}" in mk
    assert "@echo old" not in mk
    assert f"family: Test" in (repo / ".github/workflows/release.yml").read_text()
    for wf in ("build", "pages", "release"):
        assert f"/.github/workflows/{wf}.yml@{tag()}" in (repo / f".github/workflows/{wf}.yml").read_text()
    assert f"font-tools@{tag()}" in (repo / "requirements.in").read_text()


def test_requirements_txt_only_gets_the_pin_updated(repo):
    sync(str(repo))
    text = (repo / "requirements.txt").read_text()
    assert text == REQ_TXT.replace("@v0.1.0", f"@{tag()}")


def test_settings_edits_survive_a_resync(repo):
    sync(str(repo))
    mk = repo / "Makefile"
    mk.write_text(mk.read_text().replace("UNIVERSAL_FONTS =\n", "UNIVERSAL_FONTS = fonts/ttf/TestRing-Regular.ttf\n"))
    assert sync(str(repo), check=True) == []
    sync(str(repo))
    assert "UNIVERSAL_FONTS = fonts/ttf/TestRing-Regular.ttf" in mk.read_text()


def test_check_reports_drift_and_cli_exit_codes(repo, capsys):
    sync(str(repo))
    wf = repo / ".github/workflows/build.yml"
    wf.write_text(wf.read_text() + "# local edit\n")
    assert cli.main(["sync", "--repo", str(repo), "--check"]) == 1
    assert ".github/workflows/build.yml: differs" in capsys.readouterr().out
    assert cli.main(["sync", "--repo", str(repo)]) == 0
    assert cli.main(["sync", "--repo", str(repo), "--check"]) == 0


def test_synced_makefile_runs(repo):
    sync(str(repo))
    venv = repo / "venv"
    venv.mkdir()
    (venv / "touchfile").write_text("")
    r = subprocess.run(["make", "-s", "help", f"FONT_VENV={venv}"], cwd=repo, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert "Build targets for Test" in r.stdout and "make sync-check" in r.stdout


def test_missing_settings_is_an_error(tmp_path):
    (tmp_path / "Makefile").write_text("FAMILY = X\n")
    with pytest.raises(ValueError, match="SOURCES"):
        sync(str(tmp_path))


def test_package_version_matches_pyproject():
    """`font-tools sync` pins families to v{__version__}; it must be the released version."""
    import os
    import re
    import font_tools
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    text = open(os.path.join(root, "pyproject.toml"), encoding="utf-8").read()   # no tomllib on 3.10
    assert font_tools.__version__ == re.search(r'^version = "([^"]+)"', text, re.M).group(1)
