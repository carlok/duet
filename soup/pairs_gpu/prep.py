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
import os
import sys
import time

import numpy as np

from ..paths import data
from .root import P


def to_words(b):
    """Rows of bools -> rows of uint32 words, least significant bit first."""
    n, k = b.shape
    W = (k + 31) // 32
    pad = np.zeros((n, W * 32), bool)
    pad[:, :k] = b
    return np.ascontiguousarray(np.packbits(pad, axis=1, bitorder='little').view('<u4'))


def sha(a):
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()


def law_meta():
    from ..data import ORDER, TREES
    from ..offdiag import _ops
    from ..stream.searcher import DEFN
    ops = [_ops(L) | _ops(R) for L, R in TREES]
    return dict(bridge=np.array([o == {"f", "g"} for o in ops]),
                ltype=np.array([("f" in o) + 2 * ("g" in o) for o in ops], np.int8),   # 0 none, 1 only ·, 2 only ∘, 3 both
                order=np.asarray(ORDER, np.int8), defn=np.asarray(DEFN, bool))


def export(stores):
    """Mac: duet's base probes, then every structure of the given corpus stores (folders under SOUP_DATA), each
    deduplicated by key in store order exactly as Corpus.refresh reads them (files whose fields do not load are
    skipped). Rows stay packed as duet stores them (np.packbits of the law vector). No unpacking, so this fits beside
    other jobs; prep build does the rest on any machine with numpy."""
    from ..data import PM, NONDEG, SIZES
    rows, nd, sz, keys, src = [np.asarray(PM)], [np.asarray(NONDEG, bool)], [np.asarray(SIZES, np.int16)], [], []
    seen = set()
    for d in stores:
        for entry in sorted(os.listdir(data(d))):
            if entry.startswith('.') or not entry.endswith('.npz'):
                continue
            k = entry[:-4]
            if k in seen:
                continue
            try:
                z = np.load(data(d) / entry)
                n = int(z['n']); z['F']; z['G']; lv = z['lawvec']; ndv = bool(z['nondeg']); str(z['name'])
            except Exception:
                continue
            seen.add(k)
            rows.append(lv[None, :]); nd.append(np.array([ndv])); sz.append(np.array([n], np.int16))
            keys.append(k); src.append(d)
    out = dict(rows=np.concatenate(rows), nondeg=np.concatenate(nd), sizes=np.concatenate(sz),
               n_base=np.int64(len(PM)), keys=np.array(keys), key_store=np.array(src), **law_meta())
    return out


def build_from(z):
    """The bundle from an export (numpy only). Structures of 7 or more elements go in the top size bucket (6+)."""
    t0 = time.time()
    NL = len(z['order'])
    Mb = np.unpackbits(np.asarray(z['rows']), axis=1)[:, :NL].astype(bool)  # probes x laws
    NP = Mb.shape[0]
    NONDEG, SIZES = np.asarray(z['nondeg'], bool), np.asarray(z['sizes'])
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
    SZ = np.stack([to_words((np.minimum(sizes, 6) == s)[None, :])[0] for s in range(2, 7)])
    rows, cols = np.nonzero(Mb)                                             # row-major: sorted by probe, then law
    s_ptr = np.zeros(NP + 1, np.int64)
    np.cumsum(np.bincount(rows, minlength=NP), out=s_ptr[1:])
    s_idx = cols.astype(np.int32)
    bridge = np.asarray(z['bridge'], bool)
    out = dict(perm=perm.astype(np.int32), PMw=PMw, LMw=LMw, ND=ND, SZ=SZ, s_ptr=s_ptr, s_idx=s_idx,
               bridge=bridge, ltype=np.asarray(z['ltype'], np.int8), order=np.asarray(z['order'], np.int8),
               defn=np.asarray(z['defn'], bool), nondeg=nd, sizes=sizes.astype(np.int8), pop=pop[perm].astype(np.int32),
               mod_ptr=mod_ptr, mod_idx=mod_idx, popLM=np.diff(mod_ptr).astype(np.int32))
    print(f'prep {time.time() - t0:.1f}s: NL {NL} NP {NP} nondeg {int(nd.sum())} ones {len(s_idx)} '
          f'density {len(s_idx) / (NL * NP):.5f} bridges {int(bridge.sum())} defn {int(out["defn"].sum())}', flush=True)
    return out


def build():
    """Round 1: duet's base probes only."""
    return build_from(export([]))


def save(out):
    P().mkdir(parents=True, exist_ok=True)
    np.savez(P('bundle.npz'), **out)
    man = {k: {'shape': list(v.shape), 'dtype': str(v.dtype), 'sha256': sha(v)} for k, v in out.items()}
    json.dump(man, open(P('bundle.json'), 'w'), indent=1, sort_keys=True)
    print(json.dumps({k: v['sha256'][:16] for k, v in man.items()}))


def main(argv):
    """prep                      round 1 bundle (base probes) into the root
       prep export --stores a,b  base + stores -> <root>/probes.npz, <root>/stores.json (Mac)
       prep build                <root>/probes.npz -> <root>/bundle.npz (numpy only; the pod)"""
    cmd = argv[0] if argv else 'round1'
    if cmd == 'round1':
        save(build())
    elif cmd == 'export':
        st = [s for s in argv[argv.index('--stores') + 1].split(',') if s]
        z = export(st)
        P().mkdir(parents=True, exist_ok=True)
        np.savez_compressed(P('probes.npz'), **z)
        json.dump({'stores': st, 'n_base': int(z['n_base']), 'n_extra': int(len(z['keys'])),
                   'extra_by_store': {s: int((z['key_store'] == s).sum()) for s in st},
                   'extra_nondeg': int(z['nondeg'][int(z['n_base']):].sum()),
                   'extra_sizes': np.bincount(z['sizes'][int(z['n_base']):], minlength=2).tolist()},
                  open(P('stores.json'), 'w'), indent=1)
        print(open(P('stores.json')).read())
    elif cmd == 'build':
        # --src R: read R/probes.npz (default: this root); --base: only its first n_base rows (round 1's probes)
        src = data(argv[argv.index('--src') + 1]) / 'probes.npz' if '--src' in argv else P('probes.npz')
        z = np.load(src)
        z = {k: z[k] for k in z.files}
        if '--base' in argv:
            nb = int(z['n_base'])
            z.update(rows=z['rows'][:nb], nondeg=z['nondeg'][:nb], sizes=z['sizes'][:nb])
        save(build_from(z))


if __name__ == '__main__':
    main(sys.argv[1:])
