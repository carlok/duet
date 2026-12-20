import pytest

from soup import twee_lean as T

PROBLEM = '''fof(q1,axiom,![X,Y]: m(X,l(X,Y))=Y).
fof(q2,axiom,![X,Y]: l(X,m(X,Y))=Y).
fof(g,conjecture,![X,Y]: m(X,l(X,m(X,Y)))=m(X,Y)).
'''
OUT = '''Here is the input problem:
  Axiom 1 (q1): m(X, l(X, Y)) = Y.
  Axiom 2 (q2): l(X, m(X, Y)) = Y.
  Goal 1 (g): m(x, l(x, m(x, y))) = m(x, y).

1. l(X, m(X, Y)) -> Y

Axiom 1 (q2): l(X, m(X, Y)) = Y.

Goal 1 (g): m(x, l(x, m(x, y))) = m(x, y).
Proof:
  m(x, l(x, m(x, y)))
= { by axiom 1 (q2) }
  m(x, y)

RESULT: Theorem (the conjecture is true).
'''


def test_parse_and_print():
    t = T.parse('m(X, l(e, m(X, Y)))')
    assert t == ('m', ('X', ('l', ('e', ('m', ('X', 'Y'))))))
    assert T.lean(t) == 'm X (l e (m X Y))'
    assert T.variables(t) == ['X', 'Y']


def test_step_finds_the_place():
    a, b = T.parse('m(x, l(x, m(x, y)))'), T.parse('m(x, y)')
    eq = T.equation('l(X, m(X, Y)) = Y')
    assert T.step_proof(a, b, eq, 2, 'q2', False) == 'congrArg (fun (w : α) => m x w) (q2 _ _ : l x (m x y) = y)'
    assert T.step_proof(b, a, eq, 2, 'q2', True) == 'congrArg (fun (w : α) => m x w) (q2 _ _ : l x (m x y) = y).symm'
    with pytest.raises(ValueError):
        T.step_proof(a, T.parse('m(y, y)'), eq, 2, 'q2', False)


def test_theorem():
    s = T.theorem(PROBLEM, OUT, 'demo')
    assert s.startswith('theorem demo (_q1 : ∀ X Y : α, m X (l X Y) = Y) (q2 : ∀ X Y : α, l X (m X Y) = Y) :')
    assert '  intro x y\n  calc m x (l x (m x y))\n    _ = m x y := congrArg' in s


def test_hypothesis_named_like_a_goal_variable():
    s = T.theorem(PROBLEM.replace('fof(q2,', 'fof(x,'), OUT.replace('(q2)', '(x)'), 'demo')
    assert '(h_x : ∀ X Y : α, l X (m X Y) = Y)' in s and '(h_x _ _ : l x (m x y) = y)' in s
