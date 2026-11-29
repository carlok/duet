"""soup.scv: the greedy step and the bit extraction."""
import numpy as np

import soup.scv as scv


def _packed(holds, NL=24):
    b = np.zeros(NL, np.uint8); b[list(holds)] = 1
    return np.packbits(b)


def test_bits_reads_the_packed_law_order():
    rows = np.vstack([_packed({0, 9, 17}), _packed({1})])
    assert scv.bits(rows, [0, 1, 9, 17]).tolist() == [[True, False, True, True], [False, True, False, False]]


def test_greedy_excludes_every_row_outside_T():
    # rows 0, 1 satisfy T; rows 2, 3 do not. Law 5 fails in row 2, law 6 in row 3, law 7 in both.
    rows = np.vstack([_packed({5, 6, 7}), _packed({5, 6, 7}), _packed({6}), _packed({5})])
    satT = np.array([True, True, False, False])
    P, complete = scv.greedy(rows, satT, np.array([5, 6, 7]))
    assert P == [7] and complete
    P, complete = scv.greedy(rows, satT, np.array([5]))
    assert P == [5] and not complete


def test_kind_masks_mark_lattice_absorption_as_not_sc():
    from soup.named import law_index
    masks = scv.kind_masks()
    absorb = law_index('x·(x∘y)=x')                  # ∘ nested under ·: a constraint on the cell (x, y) of ∘
    nested = law_index('x∘(x∘y)=x')                  # ∘ inside ∘: not SC for ∘
    ok_g, _ = masks['g']
    assert ok_g[absorb] and not ok_g[nested]
