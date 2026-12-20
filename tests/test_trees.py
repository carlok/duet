"""soup.trees: tree models by completion under a lexicographic path order."""
from soup import trees
from soup.data import LAWS, TREES

X, Y = ('v', 'X'), ('v', 'Y')


def law(s): return TREES[LAWS.index(s)]
def f(a, b): return ('f', (a, b))


def test_lpo_is_strict_and_sees_subterms():
    p = {'f': 1, 'g': 0}
    assert trees.lpo(f(X, Y), X, p) and not trees.lpo(X, f(X, Y), p) and not trees.lpo(f(X, Y), f(X, Y), p)
    assert trees.lpo(f(X, Y), ('g', (X, Y)), p) and not trees.lpo(('g', (X, Y)), f(X, Y), p)
    assert not trees.lpo(f(X, Y), f(Y, X), p) and not trees.lpo(f(Y, X), f(X, Y), p)


def test_model_of_an_austin_law():
    for s in ('x · (y · (z ∘ z)) = y', 'x · (y · (x ∘ (z · x))) = z', 'x · (y · (z ∘ (w · z))) = y'):
        assert trees.model([law(s)])


def test_no_model_when_the_law_is_x_equals_y_or_forces_it():
    assert trees.model([law('x = y')]) is None
    assert trees.model([law('x · y = x'), law('x · y = y')]) is None


def test_certify_rejects_bad_systems():
    p = {'f': 1, 'g': 0}; e = (f(X, Y), X)
    assert trees.certify([e], [e], p) is True
    assert 'decrease' in trees.certify([e], [(X, f(X, Y))], p)
    assert 'hold' in trees.certify([(f(X, Y), Y)], [e], p)
    assert 'join' in trees.certify([], [(f(X, ('g', (Y, Y))), X), (('g', (X, X)), X)], p)
