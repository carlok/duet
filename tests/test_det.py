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


def _items():
    fams = ['a'] * 5 + ['b'] * 3 + ['c'] + ['d'] * 2
    return [{'key': f'k{i:02d}', 'family': f} for i, f in enumerate(fams)]


def test_order_puts_one_item_per_family_first():
    items = _items()
    o = det.order(items, seed=7)
    assert sorted(t['key'] for t in o) == sorted(t['key'] for t in items)       # a permutation
    head = o[:4]
    assert sorted(t['family'] for t in head) == ['a', 'b', 'c', 'd']
    assert [t['key'] for t in det.order(list(reversed(items)), seed=7)] == [t['key'] for t in o]   # input order
    assert any([t["key"] for t in det.order(items, seed=s)] != [t["key"] for t in o] for s in range(8, 12))


def test_done_keys_reads_json_lines_and_skips_bad_ones(tmp_path):
    p = tmp_path / 'scan.jsonl'
    p.write_text('{"key": "k01", "overall": "determined"}\n{"key": "k02"}\nnot json\n{"no_key": 1}\n')
    assert det.done_keys(str(p)) == {'k01', 'k02'}
    assert det.done_keys(str(tmp_path / 'missing.jsonl')) == set()
