"""soup.cocycle: extensions of a small model by a linear fiber, decided by elimination."""
import numpy as np
import pytest

from soup import cocycle as c


def ids():
    deep = pytest.importorskip('soup.pairs_gpu.deep')
    try: return {i['id']: i for i in deep.items()}
    except FileNotFoundError: pytest.skip('the census data are not here')


def test_field_tables():
    for p, k in ((2, 1), (3, 1), (2, 2), (3, 2)):
        K = c.Field(p, k)
        assert all(K.add[x, K.neg[x]] == 0 for x in range(K.q)) and all(K.mul[x, K.inv[x]] == K.one for x in range(1, K.q))


def test_span_and_null_vector():
    K = c.Field(5)
    M = np.array([[1, 2, 0, 3], [0, 1, 4, 1]])
    B, has = c._span(M, K.add, K.mul, K.neg, K.inv)
    assert has.tolist() == [True, True, False, False]
    for free in (2, 3):
        v = c._null(B, has, free, K.one, K.add, K.mul, K.neg)
        assert v[free] == 1 and not ((M @ v) % 5).any()


def test_finds_the_25_element_model():
    r = c.item(ids()['1879757993:61016'], base=5, qmax=5, secs=120)
    assert r['outcome'] == 'refuted' and r['how'] == 'extension' and r['n'] == 25


def test_no_hit_on_a_goal_true_in_every_finite_model():
    assert c.item(ids()['404263500:15138'], base=5, qmax=5, secs=60)['outcome'] != 'refuted'    # lean/Settled


def test_small_models_satisfy_the_laws():
    it = ids()['404263500:15138']
    Ms = list(c.small_models([it['A'], it['B']], range(2, 5), 5, 10))
    assert all(c.failures(it[k], F, G) == 0 for F, G in Ms for k in 'AB')
    it = ids()['2409087429:55135']
    assert any(True for _ in c.small_models([it['A'], it['B']], range(2, 6), 5, 10))
