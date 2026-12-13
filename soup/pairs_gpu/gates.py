"""Pair census validation gates (Mac, in Podman): expected outputs from duet's own level-0 code.

    podman run --rm -e PYTHONPATH=/app -e NUMBA_CACHE_DIR=/data/pairs/.numba -v "$PWD/work:/data" \
        -v "$PWD/soup:/app/soup:ro" soup:fn python3 -m soup.pairs_gpu.gates expected --jobs 6
    ... python3 -m soup.pairs_gpu.gates cpu        # gate 0: the CPU reference against duet

The expected file work/pairs/gates_expected.npz holds, for (a) every pair of laws inside a verified theory of
work/*/results/ and (b) 10,000 random pairs (seed 4102), duet's Corpus(None) answer: the class, |M|, whether M has a
non-degenerate probe, |I(A,B)|, the hash of I(A,B), and E(A,B) = Corpus.emergent([A, B]) for classes 2 and 3.
"""
import glob
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from ..paths import data
from .root import P
from .ref import Ref, hl_table, load, random_pairs

_C = None
_STORES = []


def _init(stores):
    global _STORES
    _STORES = list(stores)


def _corpus():
    """duet's Corpus over the base probes plus the given stores (each deduplicated by key, in order), as
    taxonomy.union_corpus builds it. No stores: Corpus(None), the round-1 probe set."""
    from pathlib import Path
    from ..core import Corpus
    C = Corpus(None)
    for d in _STORES:
        C.store = Path(data(d)); C.refresh()
    C.store = None
    return C


def stores():
    """The extra stores of this root (written by prep export), or none."""
    p = P('stores.json')
    return json.load(open(p))['stores'] if p.exists() else []


def verified_pairs():
    pairs, theories = set(), 0
    for f in sorted(glob.glob(str(data('*/results/*.json'))) + glob.glob(str(data('results/*.json')))):
        try:
            T = sorted(set(json.load(open(f))['T']))
        except Exception:
            continue
        theories += 1
        for i in range(len(T)):
            for j in range(i + 1, len(T)):
                pairs.add((T[i], T[j]))
    return sorted(pairs), theories


def _duet(job):
    global _C
    from ..core import Corpus
    from ..data import NONDEG, NL
    if _C is None:
        _C = _corpus()
    HL = hl_table(NL)
    out = []
    for A, B in job:
        base, ext = _C.sat([A, B])
        nm = int(base.sum() + ext.sum())
        nd = bool((base & NONDEG).any() or (_C.nd & ext).any())
        if nm == 0:
            out.append((A, B, 0, 0, False, 0, 0, None))
            continue
        imp = _C.implied([A, B])
        Iset = np.flatnonzero(imp)
        h = int(HL[Iset].sum()) & (2 ** 64 - 1) if len(Iset) else 0
        E = _C.emergent([A, B])
        cls = 1 if not nd else (3 if len(E) else 2)
        out.append((A, B, cls, nm, nd, len(Iset), h, np.asarray(E, np.int32)))
    return out


def expected(jobs):
    from ..data import NL
    vp, nth = verified_pairs()
    rA, rB = random_pairs(NL, 10_000, 4102)
    pairs = [(a, b, 'v') for a, b in vp] + [(int(a), int(b), 'r') for a, b in zip(rA, rB)]
    print(f'{len(vp)} pairs from {nth} verified theories, 10000 random', flush=True)
    t0 = time.time()
    chunks = [[(a, b) for a, b, _ in pairs[i:i + 500]] for i in range(0, len(pairs), 500)]
    res = []
    global _C
    st = stores()
    _init(st)
    _C = _corpus()                  # built once; the forked workers share it (copy on write)
    print(f'extra stores: {st}; extra structures loaded: {len(_C.nd)} ({round(time.time() - t0)}s)', flush=True)
    import multiprocessing
    with ProcessPoolExecutor(jobs, mp_context=multiprocessing.get_context('fork')) as ex:
        for r in ex.map(_duet, chunks):
            res.extend(r)
    print(f'duet: {time.time() - t0:.0f}s', flush=True)
    E = [r[7] if r[7] is not None else np.zeros(0, np.int32) for r in res]
    ptr = np.concatenate([[0], np.cumsum([len(e) for e in E])]).astype(np.int64)
    np.savez_compressed(P('gates_expected.npz'), A=np.array([r[0] for r in res], np.int32),
             B=np.array([r[1] for r in res], np.int32), src=np.array([p[2] for p in pairs]),
             cls=np.array([r[2] for r in res], np.int8), nm=np.array([r[3] for r in res], np.int32),
             nd=np.array([r[4] for r in res]), nI=np.array([r[5] for r in res], np.int32),
             hash=np.array([r[6] for r in res], np.uint64), E_ptr=ptr,
             E_idx=np.concatenate(E).astype(np.int32) if len(E) else np.zeros(0, np.int32))


def compare(z, cls, nm, nd, nI, h, Elists):
    """Mismatch counts between the expected file z and one implementation's answers (classes 2/3 get E)."""
    bad = {'cls': 0, 'nm': 0, 'nd': 0, 'nI': 0, 'hash': 0, 'E': 0}
    first = []
    for i in range(len(z['A'])):
        ok = True
        if int(cls[i]) != int(z['cls'][i]):
            bad['cls'] += 1; ok = False
        if min(int(nm[i]), 16383) != min(int(z["nm"][i]), 16383):     # |M| saturates in the packed word
            bad['nm'] += 1; ok = False
        if bool(nd[i]) != bool(z['nd'][i]):
            bad['nd'] += 1; ok = False
        if z['cls'][i] == 3:
            if int(nI[i]) != int(z['nI'][i]):
                bad['nI'] += 1; ok = False
            if int(np.uint64(h[i])) != int(z['hash'][i]):
                bad['hash'] += 1; ok = False
        if z['cls'][i] >= 2:
            e = np.sort(z['E_idx'][z['E_ptr'][i]:z['E_ptr'][i + 1]])
            if not np.array_equal(np.sort(np.asarray(Elists[i])), e):
                bad['E'] += 1; ok = False
        if not ok and len(first) < 5:
            first.append((int(z['A'][i]), int(z['B'][i])))
    return bad, first


def cpu_gate():
    z = load(P('gates_expected.npz'))
    R = Ref(load(P('bundle.npz')), np.load(P('I.npy')))
    t0 = time.time()
    rows, Es = [], []
    for a, b in zip(z['A'], z['B']):
        rec, E = R.E(int(a), int(b))
        rows.append(rec)
        Es.append(E)
    rows = np.array(rows)
    bad, first = compare(z, rows[:, 2], rows[:, 0], rows[:, 1] > 0, rows[:, 7], rows[:, 12].astype(np.uint64), Es)
    n = len(z['A'])
    src = z['src']
    print(json.dumps({'gate': 'cpu-vs-duet', 'pairs': n, 'verified': int((src == 'v').sum()),
                      'random': int((src == 'r').sum()), 'class_counts': np.bincount(z['cls'], minlength=4).tolist(),
                      'mismatches': bad, 'first_bad': first, 'secs': round(time.time() - t0, 1)}))
    return sum(bad.values()) == 0


def store_gate(check='pairs/check'):
    """Gate 4 (round 2): every (pair, law) that round 1's prover check refuted has the law out of E(A,B) on this
    root's bundle. The refuting model is one of its probes, so the law leaves I(A,B); it was outside I(A) and I(B)
    in round 1, and adding probes only shrinks those."""
    R = Ref(load(P('bundle.npz')), np.load(P('I.npy')))
    rows = [json.loads(l) for l in open(data(check) / 'check.jsonl') if l.strip()]
    ref = [r for r in rows if r.get('outcome') == 'refuted']
    bad = []
    for r in ref:
        _, E = R.E(int(r['A']), int(r['B']))
        if int(r['L']) in set(np.asarray(E).tolist()):
            bad.append(r['id'])
    print(json.dumps({'gate': 4, 'refuted': len(ref), 'law_still_in_E': len(bad), 'first': bad[:5]}))
    return not bad


def main(argv):
    if argv[0] == 'store':
        sys.exit(0 if store_gate(argv[argv.index('--check') + 1] if '--check' in argv else 'pairs/check') else 1)
    if argv[0] == 'expected':
        jobs = int(argv[argv.index('--jobs') + 1]) if '--jobs' in argv else 4
        expected(jobs)
    elif argv[0] == 'cpu':
        sys.exit(0 if cpu_gate() else 1)


if __name__ == '__main__':
    main(sys.argv[1:])
