import numpy as np

from font_tools.kern import group_kerning, kern_pairs, kern_value, profile

ROWS = np.arange(0, 700, 10, dtype=float)


def box(x0, x1, y0=0, y1=600):
    return [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]


def test_profile_edges_and_window():
    L, R = profile([box(100, 300)], ROWS, window=0, step=10)
    assert L[5] == 100 and R[5] == 300
    assert np.isinf(L[-1]) and np.isinf(R[-1])          # rows above the box have no ink
    # a notch widens over the window
    L2, _ = profile([box(100, 300, 0, 300), box(150, 300, 300, 600)], ROWS, window=20, step=10)
    assert L2[ROWS.tolist().index(310)] == 100          # within 20 units of the wider part


def test_kern_value_and_no_shared_rows():
    _, R = profile([box(0, 400)], ROWS, 0, 10)
    L, _ = profile([box(100, 500)], ROWS, 0, 10)
    # gap = adv - R + L = 500 - 400 + 100 = 200; target 100 -> -round(min(160, .8*100)/2)*2 = -80
    assert kern_value(500, R, L, target=100, factor=0.8, kmax=160) == -80
    L_high, _ = profile([box(100, 500, 650, 690)], ROWS, 0, 10)
    assert kern_value(500, R, L_high, 100, 0.8, 160) is None


def test_kern_pairs_tighten_only_and_loosen():
    prof = {"A": (*profile([box(0, 400)], ROWS, 0, 10), 500),
            "B": (*profile([box(100, 500)], ROWS, 0, 10), 600)}
    tight = kern_pairs(prof, target=100, factor=1.0, kmax=200, kmin=12, loosen=False)
    assert all(v < 0 for v in tight.values()) and ("A", "B") in tight
    both = kern_pairs(prof, target=400, factor=1.0, kmax=200, kmin=12, loosen=True)
    assert any(v > 0 for v in both.values())             # pairs closer than the target open up
    per_pair = kern_pairs(prof, target=lambda a, b: 400 if a == "A" else 100, factor=1.0, kmax=200,
                          kmin=12, loosen=True)
    assert per_pair[("A", "B")] > 0 > per_pair[("B", "B")]


def test_group_kerning_names_groups_but_not_singletons():
    plist, named = group_kerning({("A", "V"): -40, ("V", "A"): -40},
                                 {"A": ["A", "Aacute"], "V": ["V"]})
    assert plist == {"public.kern1.A": ["A", "Aacute"], "public.kern2.A": ["A", "Aacute"]}
    assert named == {("public.kern1.A", "V"): -40, ("V", "public.kern2.A"): -40}
