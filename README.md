# font-tools

Shared tooling for the font family repos ([Fjellrune](https://github.com/q78717/font-fjellrune), [Rondel](https://github.com/q78717/font-rondel), [Vektra](https://github.com/q78717/font-vektra), Arclight). It has three parts:

- **`font_tools`**: a Python package for raster proofs, glyph grids, README images, shaping checks, font smoke tests and filling specimen templates.
- **Reusable GitHub workflows** for build, specimen site and release.
- **A shared Makefile include** with the `build`, `test`, `qa`, `proof`, `images` and `update` targets.

## What stays in each family repo

Google Fonts rebuilds a family from its repo alone, running `gftools builder sources/config.yaml` on the committed UFOs. So anything that writes a UFO or changes a font binary stays in the family repo:

- `sources/build_<family>.py`: the glyph code that writes the UFO
- `sources/config*.yaml`: the gftools builder recipe
- `sources/tools/add_stat.py`: the STAT table for static fonts
- `sources/specimen_template.html` and the glyph-data part of `sources/build_specimen.py`

Nothing in this repo is needed to compile the fonts.

## Use in a family repo

`requirements.in` / `requirements.txt`:

```
font-tools @ git+https://github.com/q78717/font-tools@v0.4.0
```

`Makefile` (the family keeps `help`, `venv` and `clean`; the rest comes from the include):

```make
FAMILY = Vektra
SOURCES = sources/build_vektra.py ...
GF_FONTS = fonts/ttf/Vektra-Regular.ttf
UNIVERSAL_FONTS =
FONT_VENV ?= $(if $(wildcard ../.venv-fonts/bin/python),../.venv-fonts,venv)
...
.font-tools.mk: $(FONT_VENV)/touchfile
	$(FONT_VENV)/bin/font-tools makefile > $@
ifneq ($(filter-out help venv clean,$(MAKECMDGOALS)),)
include .font-tools.mk
endif
```

`.github/workflows/build.yml`:

```yaml
on: { workflow_dispatch: {}, pull_request: {}, push: { branches: [main] } }
jobs:
  build:
    uses: q78717/font-tools/.github/workflows/build.yml@v0.4.0
```

`pages.yml` and `release.yml` work the same way. `release.yml` takes `family` and `version`, and the caller grants the permissions (`pages: write` + `id-token: write`, or `contents: write`).

## One venv for every family

The family Makefiles use `../.venv-fonts` (and `../.venv-fonts-qa` for FontBakery) when those folders exist, and fall back to `./venv` (and `./venv-test`) otherwise, which is what CI uses. To set up the shared venvs once, from the folder that holds the font repos:

```sh
python3 -m venv .venv-fonts && .venv-fonts/bin/pip install -r font-vektra/requirements.txt
python3 -m venv .venv-fonts-qa && .venv-fonts-qa/bin/pip install -r font-vektra/requirements-qa.txt
```

Keep `requirements.txt`, including the font-tools pin, the same in every family repo. Otherwise each repo reinstalls its own pins into the shared venv.

## CLI

```
font-tools check-font fonts/ttf/Vektra-Regular.ttf --glyphset GF_Latin_Core
font-tools check-font fonts/ttf/Arclight-*.ttf --kern To --skip short-segments
font-tools check-shaping sources/tools/monogram_cases.json fonts/ttf/Rondel-Regular.ttf
font-tools grid fonts/ttf/Vektra-Regular.ttf out/grid.png --all --guide 700 --guide 480
font-tools proof fonts/ttf/Vektra-Regular.ttf out/proof.png 72 "AVATAR" "Type"
font-tools makefile > .font-tools.mk
```

## Releasing font-tools

Bump `version` in `pyproject.toml` and `font_tools/__init__.py`, tag `vX.Y.Z`, push the tag, then update the pin in each family's `requirements.in`, `requirements.txt` and workflow `uses:` lines.

## Development

```sh
pip install -e ".[test]"
pytest
```

Licensed under Apache-2.0. The fonts themselves are under the SIL Open Font License in their own repos.
