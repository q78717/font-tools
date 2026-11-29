"""Keep a font family repo's boilerplate in step with font-tools.

`font-tools sync` (run in the family repo) writes the files every family repo
shares from the templates in data/repo/, filling in the family name and the
font-tools tag of the running version:

    .gitignore, requirements.in, requirements-qa.txt,
    .github/workflows/{build,pages,release}.yml, Makefile

The Makefile keeps the repo's own description comment and its family settings
block (FAMILY, SOURCES, GF_FONTS, UNIVERSAL_FONTS); everything else in it is
generated. requirements.txt is pip-compiled per repo, so only its font-tools
pin is updated. `font-tools sync --check` writes nothing and lists the files
that differ (exit 1), for CI.
"""
import os
import re
from importlib import resources

from . import __version__

SETTINGS = ("FAMILY", "SOURCES", "GF_FONTS", "UNIVERSAL_FONTS")
BEGIN = "# --- family settings (kept by font-tools sync) ---"
END = "# --- end family settings ---"
PIN = re.compile(r"^(font-tools @ git\+https://github\.com/q78717/font-tools)@v[0-9][^\s]*$", re.M)
# The shared part of the old hand-kept Makefile header started here.
OLD_SHARED_HEADER = "# build, test, qa, proof, images and update are shared"

TEMPLATES = {  # repo path -> template under data/repo/
    ".gitignore": "gitignore",
    "requirements.in": "requirements.in",
    "requirements-qa.txt": "requirements-qa.txt",
    ".github/workflows/build.yml": "workflows/build.yml",
    ".github/workflows/pages.yml": "workflows/pages.yml",
    ".github/workflows/release.yml": "workflows/release.yml",
}


def tag():
    return f"v{__version__}"


def _template(name):
    return resources.files("font_tools").joinpath("data/repo", name).read_text(encoding="utf-8")


def _fill(text, family):
    return text.replace("{{TAG}}", tag()).replace("{{FAMILY}}", family)


def read_makefile(text):
    """The repo-specific parts of a family Makefile: (header comment, settings lines)."""
    lines = text.splitlines()
    if BEGIN in lines and END in lines:
        settings = lines[lines.index(BEGIN) + 1:lines.index(END)]
    else:
        settings = [l for l in lines if l.split("=")[0].strip() in SETTINGS]
    names = [l.split("=")[0].strip() for l in settings if "=" in l]
    missing = [s for s in SETTINGS if s not in names]
    if missing:
        raise ValueError(f"Makefile has no {', '.join(missing)}")
    header = []
    for l in lines:
        if not l.startswith("#") or l.startswith(OLD_SHARED_HEADER) or l.startswith("# build, test, qa, proof"):
            break
        header.append(l)
    while header and header[-1].strip() == "#":
        header.pop()
    return "\n".join(header), "\n".join(l.rstrip() for l in settings)


def family_of(settings):
    for l in settings.splitlines():
        if l.split("=")[0].strip() == "FAMILY":
            return l.split("=", 1)[1].strip()
    raise ValueError("no FAMILY")


def expected_files(repo):
    """{repo path: expected contents} for every file sync manages."""
    mk_path = os.path.join(repo, "Makefile")
    header, settings = read_makefile(open(mk_path, encoding="utf-8").read())
    family = family_of(settings)
    out = {path: _fill(_template(t), family) for path, t in TEMPLATES.items()}
    mk = _template("Makefile").replace("{{HEADER}}", header).replace("{{SETTINGS}}", settings)
    out["Makefile"] = mk.lstrip("\n")
    req = os.path.join(repo, "requirements.txt")
    if os.path.exists(req):
        text = open(req, encoding="utf-8").read()
        out["requirements.txt"] = PIN.sub(lambda m: f"{m.group(1)}@{tag()}", text)
    return out


def sync(repo=".", check=False):
    """Write (or with check=True, only compare) the managed files. Returns the paths that differ."""
    changed = []
    for path, text in expected_files(repo).items():
        full = os.path.join(repo, path)
        current = open(full, encoding="utf-8").read() if os.path.exists(full) else None
        if current == text:
            continue
        changed.append(path)
        if not check:
            os.makedirs(os.path.dirname(full) or ".", exist_ok=True)
            with open(full, "w", encoding="utf-8") as f:
                f.write(text)
    return changed
