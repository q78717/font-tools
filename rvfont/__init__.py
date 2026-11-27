"""Shared proofing, specimen and QA helpers for the rv font family repos.

Nothing here writes UFO sources or font binaries: each family repo keeps its own
build script, gftools builder recipe and STAT step, so Google Fonts can rebuild a
family from that repo alone.
"""

__version__ = "0.1.0"
