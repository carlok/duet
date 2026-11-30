"""Reach: the clone closure, the tiers, SI, the pair kernel, and (with a built library) three controls."""
import json
import os

import numpy as np
import pytest

from soup import clone as cl
from soup import reach as rc


def hb(name):
    return next(M for M in rc.hand_built() if M['name'] == name)


def ba2():
    return rc.member('BA2', 2, {'j': (2, [[0, 1], [1, 1]]), 'me': (2, [[0, 0], [0, 1]]), 'c': (1, [1, 0]), 'b': (0, 0),
                                't': (0, 1)})


def f3():
    return rc._zn(3)


def test_closure_sizes_where_certain():
    assert len(cl.clo2(ba2()).tables) == 16                   # primal: every binary operation on 2 elements
    assert len(cl.clo2(f3()).tables) == 3 ** 9                # primal: every binary operation on 3 elements


def test_blind12_terms_are_in_the_clones():
    def has(M, t):
        keys = {r.tobytes() for r in cl.clo2(M).array()}
        return cl.evalterm(t, M).tobytes() in keys
    m = lambda a, b: ('m', a, b)
    S3 = hb('S3')
    assert has(S3, m(m('x', m('y', 'y')), m(('i', 'x'), ('i', m('y', 'y')))))          # x y^2 x^-1 y^-2
    assert has(S3, m(m(m('y', 'x'), m('y', 'x')), ('i', m(m('x', 'y'), m('x', 'y')))))  # (yx)^2 ((xy)^2)^-1
    Z4 = hb('Z/4'); sq = lambda u: ('m', u, u)
    assert has(Z4, ('a', 'x', ('m', ('a', 'x', 'y'), ('a', 'y', sq('y')))))
    assert has(Z4, ('a', 'x', ('m', ('a', 'x', 'y'), ('a', 'x', sq('x')))))
    assert has(hb('TSQ6'), m('y', m(m('x', 'x'), m(m('x', 'y'), m('x', 'y')))))


def test_tiers():
    assert cl.tier(ba2(), cl.clo2(ba2()))[0] == 'P'            # computed: primal
    assert rc._is_field(f3())
    assert cl.tier(f3(), cl.clo2(f3()), theorem=rc.THEOREM['field'])[0] == 'P'
    H3 = hb('H3'); assert cl.tier(H3, cl.clo2(H3))[0] == 'P'   # computed: free up to its invariants
    for name in ('MO2', 'Z/4', 'S3', 'PS3'):
        M = hb(name); assert cl.tier(M, cl.clo2(M))[0] == 'S', name


def test_si_matches_the_blind12_checks():
    # congruence counts of the witnesses in notes/blind12_si_*.out
    for name, k in (('PS3', 3), ('Sierpinski', 3), ('MO2', 2), ('S3', 3), ('H3', 3), ('Z/4', 3), ('TSQ6', 3),
                    ('TSQ7', 2)):
        assert cl.si(hb(name)) == (k, True), name
    assert cl.si(f3()) == (2, True)


def test_closures_are_transpose_closed_and_terms_rebuild():
    for name in ('S3', 'Z/4', 'MO2', 'L4', 'TSQ7'):
        M = hb(name); C = cl.clo2(M, cap=rc.CAP, wall=30); T = C.array()
        keys = {r.tobytes() for r in T}
        assert all(r.tobytes() in keys for r in cl.transpose(T, M['n'])), name
        for i in list(range(0, len(T), max(1, len(T) // 40))) + [len(T) - 1]:
            assert np.array_equal(cl.evalterm(cl.term(C, i), M), T[i]), (name, i)


def test_fast_paths_agree_with_the_generic_closure():
    for M in (hb('S3'), rc._zn(3), hb('F2[e]')):
        fast = {r.tobytes() for r in cl.clo2(M).array()}
        gen = {r.tobytes() for r in cl._generic(M, 1 << 17, 600).array()}
        assert fast == gen, M['name']


def test_pair_kernel_agrees_with_law_vector():
    from soup.core import law_vector
    rng = np.random.default_rng(1)
    T = [5, 17, 1234]                                         # arbitrary laws
    prog, P = rc.law_parts(T)
    allp = tuple(np.concatenate([P[k][i] for k in ('f', 'g', 'fg')]) for i in range(4))
    for n in (2, 3):
        C = rng.integers(0, n, size=(30, n, n)).astype(np.int64)
        res = np.full(2, -1, np.int64)
        got = set()
        for i in range(len(C)):
            for j in range(len(C)):
                if i == j or np.array_equal(C[i], C[j]): continue
                lv = law_vector(C[i], C[j], n)
                if all(lv[t] for t in T): got.add((i, j))
        found = rc._pairs(prog, *allp, C, C, n, 0, len(C), res)
        assert found == bool(got)
        if found: assert (int(res[0]), int(res[1])) in got


def test_satisfies_checks_every_hand_built_member():
    CL = rc.classes()
    for M in rc.hand_built():
        cls = [c for c in rc.SPECIFIC if dict(CL[c]['sig']) == {s: ar for s, (ar, _) in M['ops'].items()}
               and all(rc.satisfies(M, e) for e in CL[c]['ax'])]
        assert cls, M['name']


LIB = os.path.join(os.environ.get('SOUP_DATA', '/data'), 'check', 'reach_library.json')


@pytest.mark.skipif(not os.path.exists(LIB), reason='no Reach library built')
def test_controls_are_found_on_their_witnesses():
    lib = rc.load_library()
    cands = json.load(open(os.path.join(os.environ.get('SOUP_DATA', '/data'), 'check', 'candidates.json')))
    T = lambda s: sorted(next(c for c in cands if c['key'].startswith(s))['T'])
    for key, name in (('742cc445', 'Z/4'), ('97a7dfcf', 'S3'), ('1238c063', 'PS3')):
        sub = dict(lib, members=[m for m in lib['members'] if m['name'] == name])
        r = rc.search(T(key), sub, {'member': 60, 'class': 60, 'theory': 120})
        assert r['hits'] and r['hits'][0]['member'] == name, (key, r['verdict'])
