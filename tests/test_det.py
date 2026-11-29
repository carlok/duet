"""soup.det: Padoa's test on the lattice pair (determined) and on two unrelated commutative operations (not)."""
import soup.det as det
from soup.named import law_index


def test_lattice_meet_is_determined_by_join():
    T = [law_index(s) for s in ('x·(x∘y)=x', 'x∘(x·y)=x', 'x·y=y·x', 'x∘y=y∘x', '(x·y)·z=x·(y·z)',
                                 '(x∘y)∘z=x∘(y∘z)')]
    assert None not in T
    r = det.direction(T, 'g', secs=30)
    assert r['status'] == 'determined', r


def test_free_operation_has_a_certificate():
    T = [law_index('x·y=y·x'), law_index('x∘y=y∘x')]
    r = det.direction(T, 'g', secs=10)
    assert r['status'] == 'not determined' and r['by'] == 'finite certificate'
    c = r['cert']
    assert c['a'] != c['b']


def test_doubled_renames_only_the_chosen_operation():
    src = det.doubled([law_index('x·(x∘y)=x')], 'g')
    assert 'f(X,g(X,Y)) = X' in src and 'f(X,h(X,Y)) = X' in src
    assert 'conjecture,! [X,Y] : (g(X,Y) = h(X,Y))' in src
    src = det.doubled([law_index('x·(x∘y)=x')], 'f')
    assert 'h(X,g(X,Y)) = X' in src and 'conjecture,! [X,Y] : (f(X,Y) = h(X,Y))' in src
