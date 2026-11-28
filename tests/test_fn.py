"""soup.fn (review item C3): the draw loop and its stop rules, with Mace4, the provers and the cheap test stubbed."""
import numpy as np

import soup.fn as fn
import soup.offdiag as offdiag
from soup.data import TREES
from soup.verify import BRIDGE


def _stub(monkeypatch, n_bridges=6, n_other=6):
    br = [i for i in range(len(BRIDGE)) if BRIDGE[i]][:n_bridges]
    ot = [i for i in range(len(BRIDGE)) if not BRIDGE[i]][:n_other]
    acc = np.zeros(len(BRIDGE), bool)
    acc[br + ot] = True
    monkeypatch.setattr(fn, 'true_on_models', lambda name: (acc, 1, [2]))
    monkeypatch.setattr(offdiag, 'offdiag_gain', lambda C, T: np.array([1]))
    monkeypatch.setattr(fn, '_prove', lambda name, goal, secs: True)
    return set(br), set(br + ot)


def test_generate_keeps_bridged_distinct_fragments(monkeypatch):
    from soup.duality import theory_key
    br, true = _stub(monkeypatch)
    r = fn.generate('commutator', None, seed=1, keep=5)
    assert r['stopped'] == 'kept' and len(r['fragments']) == 5
    assert len({f['key'] for f in r['fragments']}) == 5
    for f in r['fragments']:
        assert 2 <= len(f['unrelabelled']) <= 4 and set(f['unrelabelled']) <= true
        assert set(f['unrelabelled']) & br                     # at least one bridge
        assert f['key'] == theory_key(f['T'])
        assert all(0 <= t < len(TREES) for t in f['T'])


def test_generate_stops_at_the_wall_and_at_max_draws(monkeypatch):
    _stub(monkeypatch)
    r = fn.generate('commutator', None, seed=1, keep=5, wall=0)
    assert r['stopped'] == 'wall' and r['fragments'] == [] and r['draws'] == 0
    monkeypatch.setattr(offdiag, 'offdiag_gain', lambda C, T: None)      # nothing passes the cheap test
    r = fn.generate('commutator', None, seed=1, keep=5, max_draws=30)
    assert r['stopped'] == 'draws' and r['draws'] == 30 and r['cheap_pass'] == 0
