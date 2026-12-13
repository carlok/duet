"""Pair census, step 0 (Mac, in Podman): the arrays the pair kernel reads, from duet's matrices.

    podman run --rm -e PYTHONPATH=/app -v "$PWD/work:/data" -v "$PWD/soup:/app/soup:ro" soup:fn \
        python3 -m soup.pairs_gpu.prep

Writes work/pairs/bundle.npz (numpy only, so the GPU pod needs no soup.data) and work/pairs/bundle.json (shapes and a
sha256 per array). Bit layout: uint32 words, bit j of word w is item 32*w + j. Probes are renumbered by the number of
laws they satisfy, fewest first (stable), so the first probe of M(A,B) in the new order is its sparsest one and
I(A,B) is a subset of that probe's laws (the candidate list of soup.pairs_gpu.ref).
"""
import hashlib
import json
import sys
import time

import numpy as np

from ..paths import data


def to_words(b):
    """Rows of bools -> rows of uint32 words, least significant bit first."""
    n, k = b.shape
    W = (k + 31) // 32
    pad = np.zeros((n, W * 32), bool)
    pad[:, :k] = b
    return np.ascontiguousarray(np.packbits(pad, axis=1, bitorder='little').view('<u4'))


def sha(a):
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()


def build():
    from ..data import PM, NL, NP, NONDEG, ORDER, TREES, SIZES
    from ..offdiag import _ops
    from ..stream.searcher import DEFN
    t0 = time.time()
    Mb = np.unpackbits(np.asarray(PM), axis=1)[:, :NL].astype(bool)        # probes x laws
    pop = Mb.sum(axis=1)
    perm = np.argsort(pop, kind='stable')                                   # new probe index -> old
    Mb = Mb[perm]
    PMw = to_words(Mb)                                                      # probes(new) x LW
    MbT = np.ascontiguousarray(Mb.T)
    LMw = to_words(MbT)                                                     # laws x PW, probe bits in new order
    r2, c2 = np.nonzero(MbT)                                                # per law, its probes (new order), ascending
    del MbT
    mod_ptr = np.zeros(NL + 1, np.int64)
    np.cumsum(np.bincount(r2, minlength=NL), out=mod_ptr[1:])
    mod_idx = c2.astype(np.int32)
    del r2, c2
    nd = NONDEG[perm]
    sizes = SIZES[perm]
    ND = to_words(nd[None, :])[0]
    SZ = np.stack([to_words((sizes == s)[None, :])[0] for s in range(2, 7)])
    rows, cols = np.nonzero(Mb)                                             # row-major: sorted by probe, then law
    s_ptr = np.zeros(NP + 1, np.int64)
    np.cumsum(np.bincount(rows, minlength=NP), out=s_ptr[1:])
    s_idx = cols.astype(np.int32)
    ops = [_ops(L) | _ops(R) for L, R in TREES]
    bridge = np.array([o == {"f", "g"} for o in ops])
    ltype = np.array([("f" in o) + 2 * ("g" in o) for o in ops], np.int8)   # 0 none, 1 only ·, 2 only ∘, 3 bridge
    out = dict(perm=perm.astype(np.int32), PMw=PMw, LMw=LMw, ND=ND, SZ=SZ, s_ptr=s_ptr, s_idx=s_idx,
               bridge=bridge, ltype=ltype, order=np.asarray(ORDER, np.int8), defn=np.asarray(DEFN, bool),
               nondeg=nd, sizes=sizes.astype(np.int8), pop=pop[perm].astype(np.int32),
               mod_ptr=mod_ptr, mod_idx=mod_idx, popLM=np.diff(mod_ptr).astype(np.int32))
    print(f'prep {time.time() - t0:.1f}s: NL {NL} NP {NP} nondeg {int(nd.sum())} ones {len(s_idx)} '
          f'density {len(s_idx) / (NL * NP):.5f} bridges {int(bridge.sum())} defn {int(out["defn"].sum())}', flush=True)
    return out


def main(argv):
    out = build()
    np.savez(data('pairs/bundle.npz'), **out)
    man = {k: {'shape': list(v.shape), 'dtype': str(v.dtype), 'sha256': sha(v)} for k, v in out.items()}
    json.dump(man, open(data('pairs/bundle.json'), 'w'), indent=1, sort_keys=True)
    print(json.dumps({k: v['sha256'][:16] for k, v in man.items()}))


if __name__ == '__main__':
    main(sys.argv[1:])
