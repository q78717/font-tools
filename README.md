# font-tools

Shared tooling for the font family repos ([Fjellrune](https://github.com/q78717/font-fjellrune), [Rondel](https://github.com/q78717/font-rondel), [Orvekt](https://github.com/q78717/font-orvekt), Arclight). It has three parts:

- **`font_tools`**: a Python package for raster proofs, glyph grids, README images, shaping checks, font smoke tests, filling specimen templates, the STAT step for static fonts, build comparison, Google Fonts packaging and repo boilerplate.
- **Reusable GitHub workflows** for build, specimen site and release.
- **A shared Makefile include** with the `build`, `test`, `qa`, `proof`, `images`, `update` and `sync-check` targets.

## Goals
- One shared, tested toolchain for every font family repo, so fixes land once.
- Keep each family's build reproducible and Google Fonts–ready.
- Distributed from GitHub tags (`git+https://github.com/q78717/font-tools@vX.Y.Z`), not PyPI.

## Features
- `font_tools` Python package: proofs, glyph grids, README images, shaping checks, smoke tests, specimen templates, the STAT step, vertical metrics, accent rules, build comparison and Google Fonts packaging and checks (`gf-check`).
- Reusable GitHub workflows for build, specimen site and release (variable fonts included).
- Shared Makefile include (`build`, `test`, `qa`, `proof`, `images`, `update`, `sync-check`).

## Status
v0.12.2 (2026-12-19), used by all four families. Open items: `todos.md`, section "font-tools".

## Build code and Google Fonts

Since v0.5.0 font-tools may hold build code shared by the families: the STAT step (`font-tools add-stat`) and, since v0.6.0, the vertical metrics (`font_tools.metrics`: ink extents for win, line padded evenly to 1.2 em for hhea/typo), and, since v0.7.0, profile-based auto-kerning (`font_tools.kern`: profiles, pair values, UFO kerning groups; each family keeps its own tuning), and, since v0.8.0, the shared UFO font info (`font_tools.ufo.set_font_info`: names, version, copyright, OFL license, OS/2 basics) and outline helpers (`font_tools.outline`: flatten, bounds, area, union, production names), and, since v0.9.0, the Latin Core accent rules (`font_tools.accents`: which composites exist and what they are made of, glyph names, the ccmp feature, kerning groups; each family keeps its own mark drawings and anchor positions), so a family's `sources/build.sh` needs the font-tools version pinned in its `requirements.txt`, like gftools. Google Fonts is not affected: it rebuilds a family from the committed UFOs with `gftools builder sources/config.yaml` and never runs `build.sh`.

The specimen templates share the theme script, toggle button and dark palette through `__RV_*__` placeholders that `font_tools.specimen.fill` fills (since v0.11.0).

What stays in each family repo: the glyph drawings in `sources/build_<family>.py`, the committed UFOs, `sources/config*.yaml`, `sources/specimen_template.html` and the family-specific part of `sources/build_specimen.py`.

Every move of build code into font-tools is checked with `font-tools compare`: build the family before and after, and the fonts must be identical.

## Use in a family repo

`requirements.in` / `requirements.txt`:

```
font-tools @ git+https://github.com/q78717/font-tools@v0.11.0
```

`font-tools sync` writes the rest of the shared boilerplate from templates (`font_tools/data/repo/`): `.gitignore`, `requirements.in`, `requirements-qa.txt`, the font-tools pin in `requirements.txt`, the `build`, `pages` and `release` workflows (which call the reusable workflows here), and the `Makefile`. The Makefile keeps only the family's description comment and its settings block:

```make
# --- family settings (kept by font-tools sync) ---
FAMILY = Orvekt
SOURCES = sources/build_orvekt.py sources/build_specimen.py sources/specimen_template.html $(wildcard sources/config*.yaml)
GF_FONTS = fonts/ttf/Orvekt-Regular.ttf
UNIVERSAL_FONTS =
# --- end family settings ---
```

`make sync-check` (`font-tools sync --check`) fails when a repo drifts from the templates. `release.yml` takes `family` and `version`, and the caller grants the permissions (`pages: write` + `id-token: write`, or `contents: write`).

## One venv for every family

The family Makefiles use `../.venv-fonts` (and `../.venv-fonts-qa` for FontBakery) when those folders exist, and fall back to `./venv` (and `./venv-test`) otherwise, which is what CI uses. To set up the shared venvs once, from the folder that holds the font repos:

```sh
python3 -m venv .venv-fonts && .venv-fonts/bin/pip install -r font-orvekt/requirements.txt
python3 -m venv .venv-fonts-qa && .venv-fonts-qa/bin/pip install -r font-orvekt/requirements-qa.txt
```

Keep `requirements.txt`, including the font-tools pin, the same in every family repo. Otherwise each repo reinstalls its own pins into the shared venv.

## CLI

```
font-tools check-font fonts/ttf/Orvekt-Regular.ttf --glyphset GF_Latin_Core
font-tools check-font fonts/ttf/Arclight-*.ttf --kern To --skip short-segments
font-tools check-shaping sources/tools/monogram_cases.json fonts/ttf/Rondel-Regular.ttf
font-tools grid fonts/ttf/Orvekt-Regular.ttf out/grid.png --all --guide 700 --guide 480
font-tools proof fonts/ttf/Orvekt-Regular.ttf out/proof.png 72 "AVATAR" "Type"
font-tools makefile > .font-tools.mk
font-tools sync [--check]                      # repo boilerplate from the templates
font-tools add-stat fonts/ttf fonts/webfonts   # STAT for static fonts, refresh WOFF2
font-tools compare old/fonts new/fonts         # same fonts? (ignores timestamps)
font-tools metadata [--check]                  # Google Fonts METADATA.pb (needs gftools)
font-tools gf-check -x googlefonts/tofu        # fontspector googlefonts on a google/fonts-style copy
font-tools release-notes --family Orvekt --notes .github/release-notes.md   # generated "What's in the zip"
```

## Releasing font-tools

Bump `version` in `pyproject.toml` and `font_tools/__init__.py`, tag `vX.Y.Z` and push the tag. Then in each family repo, with the new version installed, run `font-tools sync`: it updates the pin in `requirements.in`, `requirements.txt` and the workflow `uses:` lines.

## Development

```sh
pip install -e ".[test]"
pytest
```

Licensed under Apache-2.0. The fonts themselves are under the SIL Open Font License in their own repos.
