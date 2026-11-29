from font_tools.accents import (LATIN_CORE_COMPOSITES, ccmp_fea, glyph_name, kern_groups,
                                latin_core_composites)

COMB = {0x0300: "gravecomb", 0x0301: "acutecomb", 0x0302: "circumflexcomb", 0x0303: "tildecomb",
        0x0304: "macroncomb", 0x0306: "brevecomb", 0x0307: "dotaccentcomb", 0x0308: "dieresiscomb",
        0x030A: "ringcomb", 0x030B: "hungarumlautcomb", 0x030C: "caroncomb", 0x0326: "commaaccentcomb",
        0x0327: "cedillacomb", 0x0328: "ogonekcomb"}
KIND = {n: "top" for n in COMB.values()}
KIND.update(commaaccentcomb="bottom", cedillacomb="bottom", ogonekcomb="ogonek")


def test_glyph_names():
    assert glyph_name(0x00C1) == "Aacute"
    assert glyph_name(0x0122) == "Gcommaaccent"     # conventional name, not AGL's
    assert glyph_name(0x1E9E) == "uni1E9E"


def test_composites_follow_the_rules():
    c = latin_core_composites(COMB, KIND)
    assert len(c) == len(LATIN_CORE_COMPOSITES) + 1
    assert c["Aacute"] == (0xC1, "A", [("acutecomb", "top")])
    assert c["iacute"][1] == "dotlessi"                          # dotless under top marks
    assert c["iogonek"][1] == "i"                                # keeps its dot under a bottom mark
    assert c["Gcommaaccent"][2] == [("commaaccentcomb", "bottom")]
    assert c["gcommaaccent"][2] == [("commaturnedabovecomb", "top")]
    assert c["Scedilla"][2] == [("cedillacomb", "bottom")]       # Turkish cedilla stays a cedilla
    assert c["dcaron"][2] == [("caroncomb.alt", "caronalt")]
    assert c["Dcaron"][2] == [("caroncomb", "top")]
    assert list(c)[-1] == "iogonek.dotless"


def test_ccmp_lists_encoded_marks_only():
    marks = {"acutecomb": {"uni": 0x301, "kind": "top"}, "caroncomb.alt": {"uni": None, "kind": "caronalt"},
             "ogonekcomb": {"uni": 0x328, "kind": "ogonek"}, "cedillacomb": {"uni": 0x327, "kind": "bottom"}}
    fea = ccmp_fea(marks)
    assert "@TOP_MARKS = [acutecomb];" in fea
    assert "@BOTTOM_MARKS = [ogonekcomb cedillacomb];" in fea
    assert "sub [i j iogonek]' lookup DOTLESS @BOTTOM_MARKS @TOP_MARKS;" in fea


def test_kern_groups_put_composites_with_their_base():
    comps = latin_core_composites(COMB, KIND)
    g = kern_groups(["i", "dotlessi", "iacute", "A", "Aacute", "Dcroat", "Eth"], comps)
    assert g == {"i": ["i", "dotlessi", "iacute"], "A": ["A", "Aacute"], "Eth": ["Dcroat", "Eth"]}
