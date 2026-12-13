"""Pairs round 2: class transitions between two sweeps of the same pairs (PREREGISTRATION.md "Pairs, round 2").

Reads two raw packed streams (packed.u32, one word per pair in pair order) tile by tile and writes, per pair type:
- a 4 x 4 table of (class before, class after);
- for pairs in class 3 in both sweeps, how |E| moved (fell, same, rose);
- the first 1,000 pair indices (in pair order) that enter class 3 from another class.

    python3 -m soup.pairs_gpu.compare --a pairs/r1/gpu --b pairs/r2b/gpu --out pairs/r2b/vs_r1.json
"""
import json
import sys
import time

import numpy as np

from ..paths import data
from . import agg
from .ref import load
from .root import P

NAMES = ['0-0', '0-·', '0-∘', '0-b', '·-·', '·-∘', '·-b', '∘-∘', '∘-b', 'b-b']


def transitions(p1, p2, lt, target=100_000_000, keep=1000):
    NL = len(lt)
    total = NL * (NL - 1) // 2
    assert len(p1) == len(p2) == total, (len(p1), len(p2), total)
    T, off = agg.tiles(NL, target)
    tr = np.zeros((10, 4, 4), np.int64)
    mv = np.zeros((10, 3), np.int64)
    enter = []
    for a0, a1 in T:
        lo, hi = int(off[a0]), int(off[a1]) if a1 < NL else total
        c1, _, e1 = agg.cls_of(np.asarray(p1[lo:hi]))
        c2, _, e2 = agg.cls_of(np.asarray(p2[lo:hi]))
        A, B = agg.tile_pairs(a0, a1, NL)
        pt = agg.pair_type(lt[A], lt[B]).astype(np.int64)
        del A, B
        tr += np.bincount((pt * 4 + c1) * 4 + c2, minlength=160).reshape(10, 4, 4)
        both = (c1 == 3) & (c2 == 3)
        s = np.sign(e2[both].astype(np.int64) - e1[both].astype(np.int64)) + 1
        mv += np.bincount(pt[both] * 3 + s, minlength=30).reshape(10, 3)
        if len(enter) < keep:
            new = np.flatnonzero((c1 != 3) & (c2 == 3))
            enter.extend((lo + new[:keep - len(enter)]).tolist())
    return tr, mv, enter


def main(argv):
    a, b = data(argv[argv.index('--a') + 1]), data(argv[argv.index('--b') + 1])
    lt = load(P('bundle.npz'))['ltype'].astype(np.int64)
    t0 = time.time()
    p1 = np.memmap(a / 'packed.u32', np.uint32, 'r')
    p2 = np.memmap(b / 'packed.u32', np.uint32, 'r')
    tr, mv, enter = transitions(p1, p2, lt)
    out = {'a': str(argv[argv.index('--a') + 1]), 'b': str(argv[argv.index('--b') + 1]), 'pair_types': NAMES,
           'transitions': tr.tolist(), 'total': tr.sum(axis=0).tolist(),
           'class3_both_nE_fell_same_rose': mv.tolist(), 'class3_both_total': mv.sum(axis=0).tolist(),
           'enter_class3_first': enter, 'secs': round(time.time() - t0, 1)}
    path = data(argv[argv.index('--out') + 1])
    json.dump(out, open(path, 'w'), indent=1)
    print(json.dumps({k: out[k] for k in ('total', 'class3_both_total', 'secs')}))


if __name__ == '__main__':
    main(sys.argv[1:])
