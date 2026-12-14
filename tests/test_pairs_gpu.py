"""Pair census (soup.pairs_gpu): the CPU parts. The GPU gates run on the pod (soup.pairs_gpu.run gates).

Needs work/pairs/bundle.npz and work/pairs/I.npy (python3 -m soup.pairs_gpu.prep, then ref implied); skipped otherwise.
"""
import numpy as np
import pytest

from soup.paths import data

pytestmark = pytest.mark.skipif(not data('pairs/bundle.npz').exists() or not data('pairs/I.npy').exists(),
                                reason='pair-census bundle not built')


@pytest.fixture(scope='module')
def R():
    from soup.pairs_gpu.ref import Ref, load
    return Ref(load(data('pairs/bundle.npz')), np.load(data('pairs/I.npy')))


def test_pair_index_and_tiles():
    from soup.pairs_gpu import agg
    from soup.pairs_gpu.ref import pair_index
    NL = 50
    T, off = agg.tiles(NL, 100)
    seen = []
    for a0, a1 in T:
        A, B = agg.tile_pairs(a0, a1, NL)
        seen.append(pair_index(A, B, NL))
    seen = np.concatenate(seen)
    assert np.array_equal(seen, np.arange(NL * (NL - 1) // 2))
    assert all(off[A] == pair_index(A, A + 1, NL) for A in range(NL - 1))


def test_pair_type_is_symmetric_and_onto():
    from soup.pairs_gpu.agg import pair_type
    a, b = np.meshgrid(np.arange(4), np.arange(4))
    pt = pair_type(a.ravel(), b.ravel())
    assert np.array_equal(pt, pair_type(b.ravel(), a.ravel()))
    assert sorted(set(pt.tolist())) == list(range(10))


def test_implied_matches_duet(R):
    """I(A) from the bundle equals Corpus(None).implied([A]) on 300 random laws."""
    from soup.core import Corpus
    C = Corpus(None)
    rng = np.random.default_rng(1)
    for A in rng.choice(R.NL, 300, replace=False):
        imp = C.implied([int(A)])
        row = np.unpackbits(R.I[A].view(np.uint8), bitorder='little')[:R.NL].astype(bool)
        assert np.array_equal(row, imp if imp is not None else np.zeros(R.NL, bool)), A


def test_pairs_match_duet(R):
    """Class, |M| and E against Corpus.emergent on 300 random pairs and law 0 with a few others."""
    from soup.core import Corpus
    from soup.data import NONDEG
    from soup.pairs_gpu.ref import random_pairs
    C = Corpus(None)
    A, B = random_pairs(R.NL, 300, 7)
    pairs = list(zip(A.tolist(), B.tolist())) + [(0, 1), (0, 21), (21, 51)]
    for a, b in pairs:
        rec, E = R.E(a, b)
        base, _ = C.sat([a, b])
        assert rec[0] == base.sum()
        assert (rec[1] > 0) == bool((base & NONDEG).any())
        if rec[2] >= 2:
            assert np.array_equal(np.sort(E), np.asarray(C.emergent([a, b]))), (a, b)
            assert (rec[2] == 3) == (len(E) > 0)


def test_cpu_sweep_tile_equals_batch(R):
    """sweep_cpu's tile kernel writes the same packed/hash/aux as ref.batch for the same rows."""
    from soup.pairs_gpu import agg, sweep_cpu
    from soup.pairs_gpu.ref import POP16
    b = R.b
    NL = R.NL
    T, off = agg.tiles(NL, 200_000)
    a0, a1 = T[1]
    n = off[a1] - off[a0]
    cnt = np.zeros((1, 10, NL), np.int64)
    first = np.full((1, NL), sweep_cpu.FIRST0, np.int64)
    last = np.zeros((1, NL), np.int64)
    pk, hs, ax = sweep_cpu.sweep_tile(a0, a1, n, off, 1, b['LMw'], b['ND'], b['SZ'], R.I, b['s_ptr'], b['s_idx'],
                                      R.HL, b['bridge'], b['order'].astype(np.int64), b['defn'], POP16,
                                      b['ltype'].astype(np.int64), b['popLM'], cnt, first, last)
    A, B = agg.tile_pairs(a0, a1, NL)
    rows = R.batch(A, B)
    nE = rows[:, 6]
    want = (rows[:, 0] | (nE << 14) | np.where(rows[:, 1] > 0, 1 << 31, 0)).astype(np.uint32)
    assert np.array_equal(pk, want)
    syn = nE > 0
    assert np.array_equal(hs[syn], rows[syn, 12].view(np.uint64))
    assert int(cnt.sum()) == int(nE.sum())


def test_unpair_inverts_pair_index():
    from soup.pairs_gpu.check import unpair
    from soup.pairs_gpu.ref import pair_index, random_pairs
    NL = 71369
    A, B = random_pairs(NL, 10_000, 3)
    A = np.concatenate([A, [0, 0, NL - 2]]); B = np.concatenate([B, [1, NL - 1, NL - 1]])
    a, b = unpair(pair_index(A, B, NL), NL)
    assert np.array_equal(a, A) and np.array_equal(b, B)


def test_prep_export_build_reproduces_round1_bundle():
    """prep's export -> build path (round 2) on the base probes alone gives round 1's bundle, array by array."""
    import json
    from soup.pairs_gpu import prep
    man = json.load(open(data('pairs/bundle.json')))
    out = prep.build()
    assert set(out) == set(man)
    assert all(prep.sha(v) == man[k]['sha256'] for k, v in out.items())


def test_compare_transitions_small():
    """compare.transitions on a small synthetic pair space equals a direct per-pair count."""
    from soup.pairs_gpu import agg, compare
    rng = np.random.default_rng(5)
    NL = 41
    lt = rng.integers(0, 4, NL)
    n = NL * (NL - 1) // 2
    def rand_packed():
        nm = rng.integers(0, 3, n).astype(np.uint32)
        nE = rng.integers(0, 3, n).astype(np.uint32)
        nd = rng.integers(0, 2, n).astype(np.uint32)
        return nm | (nE << 14) | (nd << 31)
    p1, p2 = rand_packed(), rand_packed()
    tr, mv, enter = compare.transitions(p1, p2, lt, target=97, keep=10)
    A, B = agg.tile_pairs(0, NL, NL)
    pt = agg.pair_type(lt[A], lt[B])
    c1, _, e1 = agg.cls_of(p1)
    c2, _, e2 = agg.cls_of(p2)
    want = np.zeros((10, 4, 4), np.int64)
    np.add.at(want, (pt, c1, c2), 1)
    assert np.array_equal(tr, want) and tr.sum() == n
    both = (c1 == 3) & (c2 == 3)
    assert mv.sum() == both.sum()
    assert enter == np.flatnonzero((c1 != 3) & (c2 == 3))[:10].tolist()


def test_clopper_pearson_log_space_matches_fn():
    """check.clopper_pearson (log space) equals soup.fn.clopper_pearson where fn works, and runs at n = 2,000."""
    from soup.fn import clopper_pearson as cp_fn
    from soup.pairs_gpu.check import clopper_pearson as cp_log
    for k, n in ((0, 10), (3, 10), (10, 10), (5, 65), (40, 200), (199, 200), (600, 700)):
        a, b = cp_fn(k, n), cp_log(k, n)
        assert abs(a[0] - b[0]) < 1e-9 and abs(a[1] - b[1]) < 1e-9, (k, n, a, b)
    lo, hi = cp_log(1500, 2000)
    assert 0.72 < lo < 0.75 < hi < 0.77
