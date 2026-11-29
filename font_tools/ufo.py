"""UFO font info shared by the family build scripts.

set_font_info() writes what every family sets the same way: names (family,
style, style-map, PostScript), version, copyright, designer, manufacturer,
the OFL license fields, and the OS/2 basics (installable fsType, vendor,
weight and width class, fsSelection with USE_TYPO_METRICS) plus the
underline position. Metrics, PANOSE, strikeout, underline thickness and
fixed-pitch stay with the family.
"""

DESIGNER = "RV"
OWNER = "q78717"
OFL_LICENSE = ("This Font Software is licensed under the SIL Open Font License, Version 1.1. "
               "This license is available with a FAQ at: https://openfontlicense.org")
OFL_URL = "https://openfontlicense.org"
UNDERLINE_POSITION = -120


def repo_url(repo):
    return f"https://github.com/{OWNER}/{repo}"


def copyright_notice(project, repo, year=2026):
    return f"Copyright {year} The {project} Project Authors ({repo_url(repo)})"


def style_map(family, style):
    """(styleMapFamilyName, styleMapStyleName): Regular/Bold/Italic/Bold Italic link up, others get their own family."""
    linked = {"Regular": "regular", "Bold": "bold", "Italic": "italic", "Bold Italic": "bold italic"}
    if style in linked:
        return family, linked[style]
    return f"{family} {style}", "regular"


def set_font_info(info, *, family, style="Regular", version, repo, vendor, weight=400, description=None,
                  project=None, wws=True, year=2026):
    """Write the shared name, version, license and OS/2 fields into a ufoLib2 / defcon font info.

    version: "1.600" style string. project: the "The X Project Authors" name when it differs
    from the family (Rondel Coin and Rondel Ring belong to the Rondel project).
    wws: also set fsSelection bit 8 (WWS); multi-weight families with non-WWS names leave it off.
    """
    project = project or family
    info.familyName = family
    info.styleName = style
    info.styleMapFamilyName, info.styleMapStyleName = style_map(family, style)
    major, minor = version.split(".")
    info.versionMajor, info.versionMinor = int(major), int(minor)
    info.copyright = copyright_notice(project, repo, year)
    info.openTypeNameDesigner = DESIGNER
    info.openTypeNameManufacturer = f"The {project} Project Authors"
    info.openTypeNameManufacturerURL = repo_url(repo)
    info.openTypeNameLicense = OFL_LICENSE
    info.openTypeNameLicenseURL = OFL_URL
    if description is not None:
        info.openTypeNameDescription = description
    info.openTypeOS2Selection = [7, 8] if wws else [7]   # USE_TYPO_METRICS (+ WWS)
    info.openTypeOS2Type = []                            # installable
    info.openTypeOS2VendorID = vendor
    info.openTypeOS2WeightClass = weight
    info.openTypeOS2WidthClass = 5
    info.postscriptUnderlinePosition = UNDERLINE_POSITION
    info.postscriptFontName = f"{family.replace(' ', '')}-{style.replace(' ', '')}"
