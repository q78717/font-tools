"""Accented letters for Google Fonts Latin Core, shared by the family build scripts.

The family draws its marks and decides where they attach (its anchor()); this
module decides which composites exist, what they are made of and what they
are called, and writes the ccmp feature:

- every Latin Core precomposed letter is its base plus combining marks
  (Unicode decomposition);
- the cedilla is drawn as a comma below on G K L N R k l n r (Latvian,
  Romanian usage), and as a turned comma above on g;
- d l t L take the vertical caron (caroncomb.alt, anchor "caronalt");
- i and j lose their dot under top marks (dotlessi, dotlessj), and į under
  top marks uses iogonek.dotless;
- names: AGL names, with the conventional names Google Fonts uses for the
  comma accents, Idotaccent, W/Y grave/acute/dieresis and the hungarumlauts.
"""
import unicodedata

from fontTools.agl import UV2AGL

SPECIAL_NAMES = {
    0x0110: "Dcroat", 0x0111: "dcroat", 0x0122: "Gcommaaccent", 0x0123: "gcommaaccent",
    0x0136: "Kcommaaccent", 0x0137: "kcommaaccent", 0x013B: "Lcommaaccent",
    0x013C: "lcommaaccent", 0x0145: "Ncommaaccent", 0x0146: "ncommaaccent",
    0x0156: "Rcommaaccent", 0x0157: "rcommaaccent", 0x0218: "Scommaaccent",
    0x0219: "scommaaccent", 0x021A: "Tcommaaccent", 0x021B: "tcommaaccent",
    0x0130: "Idotaccent", 0x1E80: "Wgrave", 0x1E81: "wgrave", 0x1E82: "Wacute",
    0x1E83: "wacute", 0x1E84: "Wdieresis", 0x1E85: "wdieresis", 0x1EF2: "Ygrave",
    0x1EF3: "ygrave", 0x0150: "Ohungarumlaut", 0x0151: "ohungarumlaut",
    0x0170: "Uhungarumlaut", 0x0171: "uhungarumlaut",
}

LATIN_CORE_COMPOSITES = [
    0x00C0, 0x00C1, 0x00C2, 0x00C3, 0x00C4, 0x00C5, 0x00C7, 0x00C8, 0x00C9, 0x00CA, 0x00CB, 0x00CC,
    0x00CD, 0x00CE, 0x00CF, 0x00D1, 0x00D2, 0x00D3, 0x00D4, 0x00D5, 0x00D6, 0x00D9, 0x00DA, 0x00DB,
    0x00DC, 0x00DD, 0x00E0, 0x00E1, 0x00E2, 0x00E3, 0x00E4, 0x00E5, 0x00E7, 0x00E8, 0x00E9, 0x00EA,
    0x00EB, 0x00EC, 0x00ED, 0x00EE, 0x00EF, 0x00F1, 0x00F2, 0x00F3, 0x00F4, 0x00F5, 0x00F6, 0x00F9,
    0x00FA, 0x00FB, 0x00FC, 0x00FD, 0x00FF, 0x0100, 0x0101, 0x0102, 0x0103, 0x0104, 0x0105, 0x0106,
    0x0107, 0x010A, 0x010B, 0x010C, 0x010D, 0x010E, 0x010F, 0x0112, 0x0113, 0x0116, 0x0117, 0x0118,
    0x0119, 0x011A, 0x011B, 0x011E, 0x011F, 0x0120, 0x0121, 0x0122, 0x0123, 0x012A, 0x012B, 0x012E,
    0x012F, 0x0130, 0x0136, 0x0137, 0x0139, 0x013A, 0x013B, 0x013C, 0x013D, 0x013E, 0x0143, 0x0144,
    0x0145, 0x0146, 0x0147, 0x0148, 0x0150, 0x0151, 0x0154, 0x0155, 0x0158, 0x0159, 0x015A, 0x015B,
    0x015E, 0x015F, 0x0160, 0x0161, 0x0164, 0x0165, 0x016A, 0x016B, 0x016E, 0x016F, 0x0170, 0x0171,
    0x0172, 0x0173, 0x0174, 0x0175, 0x0176, 0x0177, 0x0178, 0x0179, 0x017A, 0x017B, 0x017C, 0x017D,
    0x017E, 0x0218, 0x0219, 0x021A, 0x021B, 0x1E80, 0x1E81, 0x1E82, 0x1E83, 0x1E84, 0x1E85, 0x1EF2,
    0x1EF3,
]

COMMA_BELOW_LETTERS = set("GKLNRgklnr")   # U+0327 drawn as a comma below (Latvian, Romanian)
CARONALT_LETTERS = set("dltL")            # ď ľ ť Ľ take the vertical caron
KERN_BASE = {"dotlessi": "i", "dotlessj": "j", "Dcroat": "Eth"}


def glyph_name(cp):
    """Glyph name for a code point: the conventional special name, else AGL, else uniXXXX."""
    return SPECIAL_NAMES.get(cp) or UV2AGL.get(cp) or f"uni{cp:04X}"


def latin_core_composites(comb, mark_kind, codepoints=LATIN_CORE_COMPOSITES):
    """{glyph name: (code point, base glyph, [(mark glyph, anchor kind), ...])}.

    comb: {combining code point: mark glyph name}; mark_kind: {mark glyph name: "top" |
    "bottom" | "ogonek" | ...}. Ends with iogonek.dotless (į under top marks).
    """
    out = {}
    for cp in codepoints:
        dec = unicodedata.decomposition(chr(cp)).split()
        base_ch, marks = chr(int(dec[0], 16)), [int(m, 16) for m in dec[1:]]
        base = glyph_name(ord(base_ch))
        parts = []
        for m in marks:
            mname = comb[m]
            kind = mark_kind[mname]
            if m == 0x0327 and base_ch in COMMA_BELOW_LETTERS:
                if base_ch == "g":
                    mname, kind = "commaturnedabovecomb", "top"
                else:
                    mname, kind = "commaaccentcomb", "bottom"
            if m == 0x030C and base_ch in CARONALT_LETTERS:
                mname, kind = "caroncomb.alt", "caronalt"
            if kind == "top" and base_ch in "ij":
                base = "dotlessi" if base_ch == "i" else "dotlessj"
            parts.append((mname, kind))
        out[glyph_name(cp)] = (cp, base, parts)
    out["iogonek.dotless"] = (None, "dotlessi", [("ogonekcomb", "ogonek")])
    return out


def ccmp_fea(marks):
    """ccmp: dotless i/j (and į) before top marks, also after one or two bottom marks.

    marks: {mark glyph name: {"uni": code point or None, "kind": anchor kind}}; only encoded
    marks are listed in the classes.
    """
    tops = " ".join(n for n, m in marks.items() if m["uni"] and m["kind"] == "top")
    bottoms = " ".join(n for n, m in marks.items() if m["uni"] and m["kind"] in ("bottom", "ogonek"))
    return (
        f"@TOP_MARKS = [{tops}];\n"
        f"@BOTTOM_MARKS = [{bottoms}];\n"
        "lookup DOTLESS { sub i by dotlessi; sub j by dotlessj; sub iogonek by iogonek.dotless; } DOTLESS;\n"
        "feature ccmp {\n"
        "  sub [i j iogonek]' lookup DOTLESS @TOP_MARKS;\n"
        "  sub [i j iogonek]' lookup DOTLESS @BOTTOM_MARKS @TOP_MARKS;\n"
        "  sub [i j iogonek]' lookup DOTLESS @BOTTOM_MARKS @BOTTOM_MARKS @TOP_MARKS;\n"
        "} ccmp;\n"
    )


def kern_groups(names, composites):
    """{group (base glyph): [members]}: every composite kerns with its base letter."""
    groups = {}
    for n in names:
        base = composites[n][1] if n in composites else n
        base = KERN_BASE.get(base, base)
        groups.setdefault(base, []).append(n)
    return groups
