"""soup.mark: the fixed models and the evaluator."""
import itertools

import numpy as np

import soup.mark as mark
from soup.core import is_nondeg, law_vector
from soup.data import LAWS


def _assoc(F):
    n = len(F)
    return all(F[F[a, b], c] == F[a, F[b, c]] for a, b, c in itertools.product(range(n), repeat=3))


def test_groups_are_groups_of_the_right_orders():
    g = mark.groups()
    assert {k: len(F) for k, (F, G) in g.items()} == {'S3': 6, 'D4': 8, 'D5': 10, 'A4': 12, 'D6': 12, 'Q8': 8,
                                                       'Dic3': 12}
    for name, (F, G) in g.items():
        assert _assoc(F), name
        n = len(F)
        assert all(sorted(F[i]) == list(range(n)) for i in range(n)), name                # Latin rows
        assert any(F[a, b] != F[b, a] for a in range(n) for b in range(n)), name           # non-abelian
        assert is_nondeg(F, G, n), name
    F, G = g['Q8']                                                                          # Q8: one involution
    e = next(i for i in range(8) if all(F[i, j] == j for j in range(8)))
    assert sum(F[x, x] == e for x in range(8)) == 2
    F, G = g['Dic3']                                                                        # Dic3: one involution, not D6
    e = next(i for i in range(12) if all(F[i, j] == j for j in range(12)))
    assert sum(F[x, x] == e for x in range(12)) == 2


def test_lie_rings_satisfy_the_axioms():
    for name, (F, G) in mark.lie_rings().items():
        n = len(F)
        z = next(i for i in range(n) if all(F[i, j] == j for j in range(n)))
        assert all(G[x, x] == z for x in range(n)), name                                    # alternating
        for x, y, w in itertools.product(range(n), repeat=3):
            assert G[F[x, y], w] == F[G[x, w], G[y, w]], name                               # bilinear
            jac = F[F[G[x, G[y, w]], G[y, G[w, x]]], G[w, G[x, y]]]
            assert jac == z, name                                                            # Jacobi
        assert any(G[x, y] != z for x in range(n) for y in range(n)), name                  # non-abelian
        assert is_nondeg(F, G, n), name
    assert {k: len(F) for k, (F, G) in mark.lie_rings().items()} == {'aff2(F2)': 4, 'aff2(F3)': 9, 'aff2(F5)': 25,
                                                                     'heis(F2)': 8, 'heis(F3)': 27, 'sl2(F3)': 27}


def test_holds_agrees_with_law_vector():
    rng = np.random.default_rng(0)
    F, G = mark.groups()['S3']
    lv = law_vector(F, G, 6)
    for i in rng.choice(len(LAWS), 400, replace=False):
        assert mark.holds(int(i), F, G) == bool(lv[i])


def test_hits_find_a_law_true_in_groups_with_the_commutator():
    mods = {'S3 (commutator)': mark.groups()['S3']}
    from soup.relabel import relabellings
    from soup.named import law_index
    T = [law_index('(x·y)·z=x·(y·z)')]
    assert None not in T
    hs = mark.hits(T, mods, list(relabellings()))
    assert ('S3 (commutator)', 'as written') in {(m, rn) for m, rn, _ in hs}
    assert all(mark.recheck(RT, *mods[m]) for m, rn, RT in hs)
