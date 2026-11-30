"""soup.blind: rendering, the draw, the claim check and the disguise on a small theory."""
import numpy as np

import soup.blind as blind
from soup.named import law_index

ASSOC = law_index('(x·y)·z=x·(y·z)')
ABS1, ABS2 = law_index('x·(x∘y)=x'), law_index('x∘(x·y)=x')
LATTICE = ['fof(a1,axiom,! [X,Y] : j(X,Y) = j(Y,X)).', 'fof(a2,axiom,! [X,Y] : m(X,Y) = m(Y,X)).',
           'fof(a3,axiom,! [X,Y,Z] : j(j(X,Y),Z) = j(X,j(Y,Z))).', 'fof(a4,axiom,! [X,Y,Z] : m(m(X,Y),Z) = m(X,m(Y,Z))).',
           'fof(a5,axiom,! [X,Y] : j(X,m(X,Y)) = X).', 'fof(a6,axiom,! [X,Y] : m(X,j(X,Y)) = X).']


def test_rendering_and_relabelling():
    from soup.relabel import relabel_law
    assert blind.law_text(ASSOC) == '(x * y) * z = x * (y * z)'
    assert blind.law_text(relabel_law(ASSOC, (1, 0, 0))) == '(x # y) # z = x # (y # z)'
    assert blind.law_fof(ASSOC, 't1') == 'fof(t1,axiom,! [X,Y,Z] : (s(s(X,Y),Z) = s(X,s(Y,Z)))).'


def test_draw_skips_what_was_studied():
    l7 = [(f'{i:08x}' + 'f' * 8, [0]) for i in range(10)]
    pick, n = blind.draw(l7, ['00000000ffffffff'], {'00000001', '00000002'})
    assert n == 7 and len(pick) == 2 and not {p[:8] for p in pick} & {'00000000', '00000001', '00000002'}
    assert pick == blind.draw(l7, ['00000000ffffffff'], {'00000001', '00000002'})[0]


def test_check_answer_fragment_and_equivalence():
    r = {'shown': [ABS1, ABS2]}
    good = {'relation': 'fragment', 'fragment': {'axioms': LATTICE, 'star': 'j(x,y)', 'hash': 'm(x,y)'}}
    bad = {'relation': 'fragment', 'fragment': {'axioms': LATTICE, 'star': 'j(X,Y)', 'hash': 'j(X,Y)'}}
    assert blind.check_answer(r, good, secs=10)['holds']
    assert not blind.check_answer(r, bad, secs=10)['holds']
    same = {'relation': 'equivalent', 'equivalent_laws': [blind.law_fof(ABS2, 'x'), blind.law_fof(ABS1, 'y')]}
    assert blind.check_answer(r, same, secs=10)['holds']


def test_check_answer_keeps_one_letter_function_symbols_and_constants():
    # The terms are binary (! [X,Y] : s(X,Y) = star), so only x and y are variables. An answer may name an operation
    # w or a constant z; the old regex turned w( into W( and z into an unbound Z.
    assert blind._upvars('w(p1(x),p1(p1(y)))') == 'w(p1(X),p1(p1(Y)))'
    assert blind._upvars('i(i(i(x,z),z),y)') == 'i(i(i(X,z),z),Y)'
    assert blind._upvars('u (x, v)') == 'u (X, v)'
    r = {'shown': [ABS1, ABS2]}
    renamed = [a.replace('j(', 'w(') for a in LATTICE]
    good = {'relation': 'fragment', 'fragment': {'axioms': renamed, 'star': 'w(x,y)', 'hash': 'm(x,y)'}}
    assert blind.check_answer(r, good, secs=10)['holds']
    bottom = LATTICE + ['fof(a7,axiom,! [X] : j(X,z) = X).']
    good = {'relation': 'fragment', 'fragment': {'axioms': bottom, 'star': 'j(j(x,z),y)', 'hash': 'm(x,y)'}}
    assert blind.check_answer(r, good, secs=10)['holds']


def test_disguise_of_the_absorption_pair_is_equivalent_and_new():
    from soup.core import Corpus
    from soup.scv import all_rows
    C = Corpus()
    T = sorted([ABS1, ABS2])
    P, log = blind.disguise(C, all_rows(C), T, secs=10)
    assert P and set(P) != set(T)
    assert all(blind._e(P, t, 10) for t in T if t not in P)
    assert all(blind._e(T, p, 10) for p in P if p not in T)


def test_twelve_set_is_the_preregistered_level_8():
    items, pool = blind.twelve_set()
    assert pool is None and len(items) == 12 and {g for _, _, g in items} == {'level8'}
    assert [k[:8] for k, _, _ in items] == list(blind.TWELVE)
    assert blind.SETS['twelve']['seed'] == 3011 and blind.SETS['blind']['seed'] == 2911
