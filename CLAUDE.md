# font-tools: Claude Notes

Goals and features: README.md (its "Use in a family repo", "CLI" and "Releasing font-tools" sections are the reference). Changes ship to four families: Arclight, Fjellrune, Rondel, Orvekt.

## Commands
- Tests: `pip install -e ".[test]"` then `pytest` (Python 3.10–3.13 supported; no `tomllib` in code paths that 3.10 runs).
- Release: follow "Releasing font-tools" in README.md, update CHANGELOG.md, tag `vX.Y.Z`, then bump the pin in each family's `requirements.txt` and run `make sync-check` there.

## Rules
- A change must keep every family's built fonts byte-identical unless the change is meant to alter them; say which in CHANGELOG.md.
- Keep `__version__` and `pyproject.toml` in step (v0.12.0 shipped with a stale `__version__`).
- CI actions stay pinned to commit SHAs.

## Key Decisions
- 2026-12-26: No PyPI. font-tools ships from GitHub tags only; family repos pin it with a `git+https` URL.
