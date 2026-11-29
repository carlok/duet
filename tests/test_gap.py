"""soup.gap and soup.stats."""
import numpy as np

import soup.gap as gap
from soup.named import law_index
from soup.stats import fisher_two_sided, mannwhitney


def test_stats_known_values():
    assert abs(mannwhitney([1, 2, 3], [4, 5, 6])[1] - 0.080856) < 1e-4     # scipy, asymptotic
    assert abs(fisher_two_sided(8, 2, 1, 5) - 0.0349650) < 1e-6            # R: fisher.test(matrix(c(8,1,2,5),2))


def test_l2_of_the_lattice_pair_is_the_2_element_lattice():
    T = [law_index(s) for s in ('x·(x∘y)=x', 'x∘(x·y)=x', 'x·y=y·x', 'x∘y=y∘x', '(x·y)·z=x·(y·z)',
                                 '(x∘y)∘z=x∘(y∘z)')]
    assert None not in T
    idx, nd = gap.two_element(T)
    assert len(nd) == 2                                   # (join, meet) and (meet, join)
    L = gap.l2(T)
    assert L[T].all() and L[law_index('x·x=x')] and not L[law_index('x·y=x')]


def test_cover_on_a_toy_matrix():
    # three gap laws 0, 1, 2; structure A fails 1 and 2, structure B fails 2; adding law 0 kills nothing,
    # adding law 1 kills A (then 2 still fails in B), adding law 2 kills A and B
    NL = 16
    def row(holds):
        b = np.zeros(NL, np.uint8); b[list(holds)] = 1
        return np.packbits(b)
    rows = np.vstack([row({0}), row({0, 1}), row({0, 1, 2})])
    cov, left = gap.cover(rows, np.array([0, 1, 2]))
    assert cov == [2] and left == []
