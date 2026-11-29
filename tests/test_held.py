"""soup.held: Held's structures are well formed, truth in a structure is proved by E, and the summary is right."""
import re

import soup.fn as fn
import soup.held as held
from soup.data import TREES
from soup.interp import fof, translate
from soup.named import law_index


def _symbols(t):
    return set() if isinstance(t, str) else {t[0]} | set().union(*[_symbols(a) for a in t[1:]]) if len(t) > 1 else {t[0]}


def test_structures_are_well_formed():
    assert list(held.HELD) == ['jordan', 'prelie', 'novikov', 'alternative', 'mv', 'conjugation']
    for name, S in {**held.HELD, **held.RESERVES}.items():
        assert name in fn.STRUCTURES
        for t in S['terms']: assert _symbols(t) <= set(S['sig']), name
        for a in S['ax']:
            fof(a, 'a', 'axiom')                                            # parses
            assert set(re.findall(r'\b([a-z])\(', a)) <= set(S['sig']), (name, a)


def _true(name, law, secs=20):
    return fn._prove(name, translate(TREES[law_index(law)], *fn.STRUCTURES[name]['terms']), secs)


def test_truth_in_a_structure():
    assert _true('conjugation', 'x∘x=x')                  # x⁻¹xx = x
    assert _true('jordan', 'x∘y=y∘x')
    assert _true('mv', 'x∘y=y∘x')                         # ⊙ is commutative
    assert _true('alternative', '(x∘x)∘y=x∘(x∘y)')


def test_a_false_law_is_not_proved():
    assert not _true('conjugation', 'x∘y=y', secs=5)


def test_summary_and_bootstrap():
    out = [{'key': f'k{i}', 'structure': s, 'kind': kind, 'level': lv}
           for i, (s, kind, lv) in enumerate([('a', 'fragment', 7), ('a', 'fragment', 1), ('b', 'dense', 7),
                                              ('b', 'fragment', 1), ('c', 'dense', 6)])]
    s = held.summarize(out, mark_hit={'k2'})
    assert s['all / N2']['level7'] == 2 and s['all / N2']['n'] == 5
    assert s['all / N2 + Mark']['level7'] == 1
    assert s['fragment / N2']['per_structure'] == {'a': '1/2', 'b': '0/1'}
    lo, hi = held.bootstrap({'a': (1, 2), 'b': (1, 2), 'c': (0, 1)}, B=2000)
    assert 0 <= lo <= 0.4 <= hi <= 1
