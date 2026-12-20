# Changelog

Versions are git tags; family repos pin them in `requirements.txt` (`font-tools @ git+https://github.com/q78717/font-tools@vX.Y.Z`) and update with `font-tools sync`.

## v0.12.2 (2026-12-19)
- Pillow 13.0.0 in the build and QA requirements (security fixes)
- The build workflow pins setup-fontspector and cargo-binstall to commits instead of `main`

## v0.12.1 (2026-11-29)
- font_tools.__version__ was still 0.11.0 in v0.12.0, so `font-tools sync` pinned the old tag; a test now keeps it equal to pyproject

## v0.12.0 (2026-11-29)
- Release zip includes fonts/variable when a family has a variable font
- release-notes lists the variable fonts with their axis ranges

## v0.11.0 (2026-11-29)
- v0.11.0: shared specimen shell (theme script, toggle, dark palette)

## v0.10.0 (2026-11-29)
- v0.10.0: release notes with a generated "What's in the zip"

## v0.9.0 (2026-11-29)
- v0.9.0: shared Latin Core accent rules (font_tools.accents)

## v0.8.0 (2026-11-29)
- v0.8.0: shared UFO font info and outline helpers

## v0.7.0 (2026-11-29)
- v0.7.0: shared profile-based auto-kerning (font_tools.kern)

## v0.6.0 (2026-11-29)
- v0.6.0: shared vertical metrics (font_tools.metrics)

## v0.5.0 (2026-11-29)
- v0.5.0: compare, sync, add-stat, metadata, gf-check

## v0.4.0 (2026-11-28)
- make test fails on fontspector FAIL/ERROR (v0.4.0)

## v0.3.0 (2026-11-27)
- check-font: --skip for findings a design accepts

## v0.2.0 (2026-11-27)
- Drop the rv prefix: package font_tools, CLI font-tools

## v0.1.0 (2026-11-27)
- Add rvfont package, reusable font workflows and shared Makefile include

