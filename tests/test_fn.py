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


def test_clopper_pearson_known_values():
    lo, hi = fn.clopper_pearson(0, 10)
    assert lo == 0 and abs(hi - 0.30850) < 1e-4                    # 1 - 0.025 ** (1 / 10)
    lo, hi = fn.clopper_pearson(5, 10)
    assert abs(lo - 0.18709) < 1e-4 and abs(hi - 0.81291) < 1e-4   # scipy.stats.binomtest(5, 10).proportion_ci()
    lo, hi = fn.clopper_pearson(10, 10)
    assert abs(lo - 0.69150) < 1e-4 and hi == 1


def test_level_of_each_stop():
    row = {'known': [], 'works': True, 'proved_idx': [3], 'nondeg_sizes': 3, 'offdiag_laws': ['x = x'], 'classical_models': 0,
           'related': None}
    assert fn.level_of(None, [], None)[0] == 0
    assert fn.level_of({'score': 0, 'screened': 'split'}, [], row) == (1, 'score 0 (V4: split)')
    assert 'no claim' in fn.level_of({'score': 0.0, 'claims': []}, [], row)[1]
    assert fn.level_of({'score': 0, 'claims': [{'status': 'false (size 3)'}]}, [], row)[1] == 'score 0 (every claim refuted)'
    assert 'some open' in fn.level_of({'score': 0, 'claims': [{'status': 'unknown'}]}, [], row)[1]
    assert fn.level_of({'score': 1}, ['lattice'], row) == (2, 'fragment of lattice')
    assert fn.level_of({'score': 1}, [], None)[0] == 3
    assert fn.level_of({'score': 1}, [], dict(row, known=['same variety as 12345678 (soup.dedupe)']))[0] == 4
    assert fn.level_of({'score': 1}, [], dict(row, works=False, proved_idx=[]))[1] == 'fails works (no confirmed claim)'
    assert fn.level_of({'score': 1}, [], dict(row, works=False, nondeg_sizes=1))[1] == 'fails works (non-degenerate models on 1 size(s))'
    assert fn.level_of({'score': 1}, [], dict(row, known=['split: ...'])) == (5, 'split: ...')
    assert fn.level_of({'score': 1}, [], dict(row, classical_models=2, offdiag_laws=[])) == \
        (6, 'no off-diagonal law; a classical model')
    assert fn.level_of({'score': 1}, [], row) == (7, 'every mark')
