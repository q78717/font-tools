"""The site palette (q78717.github.io) as RGB tuples for raster proofs and images."""

NAVY = (13, 27, 42)        # #0d1b2a  text
OFF = (245, 243, 238)      # #f5f3ee  background
DENIM = (59, 91, 140)      # #3b5b8c  links, icons, secondary ink
RED = (215, 38, 56)        # #d72638  accent only


def blend(fg, alpha, bg=OFF):
    """`fg` at `alpha` opacity over `bg`, as an opaque RGB tuple."""
    return tuple(round(f * alpha + b * (1 - alpha)) for f, b in zip(fg, bg))


LINE = blend(NAVY, 0.14)        # rgba(13,27,42,0.14): guides and rules
BASELINE = blend(RED, 0.30)     # baseline guide in proofs
