"""Shared proofing, specimen, QA, packaging and build helpers for the font family repos.

Family repos pin this package by tag, so their build scripts may use it (the STAT
step does). Google Fonts is unaffected: it rebuilds from the committed UFOs with
gftools builder and never runs a family's build.sh.
"""

__version__ = "0.10.0"
