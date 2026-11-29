"""Google Fonts packaging for a family repo.

`font-tools metadata` writes METADATA.pb at the repo root: the font entries
come from `gftools add-font` run on a google/fonts-style copy of the family
(ofl/<family>/ with the GF_FONTS, OFL.txt and the article), then the family
fields are set and a `source` block maps the repo's files to that layout for
`gftools packager`. Regenerating keeps the existing date_added, category and
designer, so the file only changes when the fonts or files do.

`font-tools gf-check` builds the same copy, METADATA.pb included, and runs
fontspector's googlefonts profile on it, which is how Google Fonts checks a
family (the per-repo `make test` cannot run the METADATA checks).

Both need gftools (in every family repo's build venv); fontspector must be on
PATH for gf-check.
"""
import glob
import os
import shutil
import subprocess
import sys
import tempfile

from .sync import family_of, read_makefile

REPO_OWNER = "q78717"


def _settings(repo):
    _, settings = read_makefile(open(os.path.join(repo, "Makefile"), encoding="utf-8").read())
    values = {}
    for line in settings.splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            values[k.strip()] = v.split()
    return family_of(settings), values.get("GF_FONTS", [])


def _gf_dir_name(family):
    return family.lower().replace(" ", "")


def stage(repo, dest):
    """Copy the family into dest/ofl/<family>/ the way google/fonts holds it. Returns that folder."""
    family, fonts = _settings(repo)
    out = os.path.join(dest, "ofl", _gf_dir_name(family))
    os.makedirs(os.path.join(out, "article"))
    for f in fonts:
        shutil.copy(os.path.join(repo, f), out)
    shutil.copy(os.path.join(repo, "OFL.txt"), out)
    for a in sorted(glob.glob(os.path.join(repo, "documentation", "article", "*"))):
        shutil.copy(a, os.path.join(out, "article"))
    return out


def _load(text):
    from gfmetadata import FamilyProto, text_format
    m = FamilyProto()
    text_format.Parse(text, m)
    return m


def build_metadata(repo, category=None, designer=None, repo_name=None):
    """The METADATA.pb text for a family repo."""
    try:
        from gfmetadata import text_format
    except ImportError as e:
        raise SystemExit("font-tools metadata needs gftools (pip install gftools)") from e
    family, fonts = _settings(repo)
    existing_path = os.path.join(repo, "METADATA.pb")
    existing = _load(open(existing_path, encoding="utf-8").read()) if os.path.exists(existing_path) else None
    repo_name = repo_name or os.path.basename(os.path.abspath(repo))
    with tempfile.TemporaryDirectory() as tmp:
        staged = stage(repo, tmp)
        gftools = os.path.join(os.path.dirname(sys.executable), "gftools")
        subprocess.run([gftools if os.path.exists(gftools) else "gftools", "add-font",
                        "--github_url", f"https://github.com/{REPO_OWNER}/{repo_name}", os.path.basename(staged)],
                       cwd=os.path.dirname(staged), check=True, capture_output=True)
        m = _load(open(os.path.join(staged, "METADATA.pb"), encoding="utf-8").read())
        article = sorted(os.listdir(os.path.join(staged, "article")))
    m.designer = designer or (existing.designer if existing else "") or "UNKNOWN"
    m.license = "OFL"
    m.category[:] = [category] if category else (list(existing.category) if existing else ["DISPLAY"])
    if existing and existing.date_added:
        m.date_added = existing.date_added
    m.source.repository_url = f"https://github.com/{REPO_OWNER}/{repo_name}"
    m.source.branch = "main"
    del m.source.files[:]
    entries = [("OFL.txt", "OFL.txt")]
    entries += [(f"documentation/article/{a}", f"article/{a}") for a in article]
    entries += [(f, os.path.basename(f)) for f in fonts]
    for src, dst in entries:
        fi = m.source.files.add()
        fi.source_file, fi.dest_file = src, dst
    return text_format.MessageToString(m, as_utf8=True)


def write_metadata(repo, check=False, **kw):
    """Write METADATA.pb (or with check=True only compare). Returns True when it changed/differs."""
    text = build_metadata(repo, **kw)
    path = os.path.join(repo, "METADATA.pb")
    current = open(path, encoding="utf-8").read() if os.path.exists(path) else None
    if current == text:
        return False
    if not check:
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
    return True


def gf_check(repo, exclude=(), fontspector="fontspector"):
    """Run fontspector's googlefonts profile on the family as google/fonts would hold it. Returns its exit code."""
    with tempfile.TemporaryDirectory() as tmp:
        staged = stage(repo, tmp)
        shutil.copy(os.path.join(repo, "METADATA.pb"), staged)
        fonts = sorted(glob.glob(os.path.join(staged, "*.ttf")))
        cmd = [fontspector, "--profile", "googlefonts", "-l", "fail", "--succinct", "-e", "fail"]
        for x in exclude:
            cmd += ["-x", x]
        # Everything google/fonts would hold: METADATA.pb, the fonts, OFL.txt (has_license
        # only runs when the license is an input) and the article.
        extra = [os.path.join(staged, "OFL.txt")] + sorted(glob.glob(os.path.join(staged, "article", "*")))
        return subprocess.run(cmd + [os.path.join(staged, "METADATA.pb")] + fonts + extra).returncode
