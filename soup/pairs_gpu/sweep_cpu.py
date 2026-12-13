"""Pair census on the CPU (numba, ref.pair_core per pair): the replication of the GPU sweep, output for output.

    podman run -d --name soup-pairs-cpu -e PYTHONPATH=/app -e NUMBA_CACHE_DIR=/data/pairs/.numba \
        -v "$PWD/work:/data" -v "$PWD/soup:/app/soup:ro" soup:fn python3 -m soup.pairs_gpu.sweep_cpu --out pairs/cpu

Writes the same files as run.py's sweep (agg.Aggregator), plus cnt.npy (pair type x law: how many pairs have the law
in E), first.npy and last.npy (the smallest and largest such pair index; INT64_MAX and 0 if none).
"""
import json
import os
import sys
import time

import numba as nb
import numpy as np

from . import agg
from .ref import NF, POP16, hl_table, load, pair_core

FIRST0 = np.iinfo(np.int64).max


@nb.njit(parallel=True, cache=True)
def sweep_tile(a0, a1, n, off, G, LMw, ND, SZ, I, s_ptr, s_idx, HL, bridge, order, defn, pop16, ltype, popLM,
               cnt, first, last):
    NL, PW = LMw.shape
    base = off[a0]
    packed = np.zeros(n, np.uint32)
    hsh = np.zeros(n, np.uint64)
    aux = np.zeros(n, np.uint64)
    for g in nb.prange(G):
        m = np.empty(PW, np.uint32)
        Ebuf = np.empty(NL, np.int32)
        rec = np.zeros(NF, np.int64)
        for A in range(a0 + g, a1, G):
            if popLM[A] == 0:
                continue
            ta = ltype[A]
            for B in range(A + 1, NL):
                if popLM[B] == 0:
                    continue
                pos = off[A] - base + (B - A - 1)
                nE = pair_core(A, B, LMw, ND, SZ, I, s_ptr, s_idx, HL, bridge, order, defn, pop16, m, Ebuf, rec)
                pk = min(rec[0], 16383) | (nE << 14)      # |M| saturates at 16383 (14 bits), as on the GPU
                if rec[1] > 0:
                    pk |= 1 << 31
                packed[pos] = np.uint32(pk)
                if nE > 0:
                    hsh[pos] = np.uint64(rec[12])
                    aux[pos] = np.uint64(rec[7] | (rec[8] << 17) | (rec[10] << 34) | (rec[9] << 51) |
                                         (rec[11] << 54) | (rec[3] << 55))
                    pidx = off[A] + (B - A - 1)
                    tb = ltype[B]
                    lo = min(ta, tb)
                    hi = max(ta, tb)
                    pt = lo * 4 - lo * (lo - 1) // 2 + (hi - lo)
                    for e in range(nE):
                        L = Ebuf[e]
                        cnt[g, pt, L] += 1
                        if pidx < first[g, L]:
                            first[g, L] = pidx
                        if pidx > last[g, L]:
                            last[g, L] = pidx
    return packed, hsh, aux


def main(argv):
    from ..paths import data
    from .root import P
    outname = argv[argv.index('--out') + 1] if '--out' in argv else 'pairs/cpu'
    target = int(float(argv[argv.index('--tile') + 1])) if '--tile' in argv else 50_000_000
    limit = int(argv[argv.index('--tiles') + 1]) if '--tiles' in argv else None
    G = nb.config.NUMBA_NUM_THREADS
    out = data(outname)
    b = load(P('bundle.npz'))
    I = np.load(P('I.npy'))
    NL = b['LMw'].shape[0]
    HL = hl_table(NL)
    T, off = agg.tiles(NL, target)
    total = NL * (NL - 1) // 2
    ag = agg.Aggregator(out, b['ltype'], NL, NP=len(b['perm']))
    cnt = np.zeros((G, 10, NL), np.int64)
    first = np.full((G, NL), FIRST0, np.int64)
    last = np.zeros((G, NL), np.int64)
    t0 = time.time()
    log = open(os.path.join(out, 'log.jsonl'), 'a')
    for k, (a0, a1) in enumerate(T[:limit]):
        n = (off[a1] if a1 < NL else total) - off[a0]
        t1 = time.time()
        packed, hsh, aux = sweep_tile(a0, a1, n, off, G, b['LMw'], b['ND'], b['SZ'], I, b['s_ptr'], b['s_idx'], HL,
                                      b['bridge'], b['order'].astype(np.int64), b['defn'], POP16,
                                      b['ltype'].astype(np.int64), b['popLM'], cnt, first, last)
        t2 = time.time()
        syn = np.flatnonzero((packed >> np.uint32(14)) & np.uint32(0x1FFFF))
        d = ag.tile(a0, a1, off[a0], packed, syn, hsh[syn], aux[syn])
        rec = {'tile': k, 'a0': a0, 'a1': a1, 'n': int(n), 'nsyn': d['nsyn'], 'secs': round(t2 - t1, 1),
               'agg_secs': round(time.time() - t2, 1), 'elapsed': round(time.time() - t0, 1),
               'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
        log.write(json.dumps(rec) + '\n')
        log.flush()
        print(json.dumps(rec), flush=True)
    np.save(os.path.join(out, 'cnt.npy'), cnt.sum(axis=0))
    np.save(os.path.join(out, 'first.npy'), first.min(axis=0))
    np.save(os.path.join(out, 'last.npy'), last.max(axis=0))
    man = ag.close({'backend': 'cpu', 'threads': G, 'tile_target': target, 'secs': round(time.time() - t0, 1),
                    'tiles_done': len(T[:limit]), 'tiles_total': len(T)})
    if limit is None or limit >= len(T):
        n_syn, n_dist = agg.distinct(out)
        print('distinct', n_syn, n_dist, flush=True)
    print(json.dumps(man['streams']), flush=True)


if __name__ == '__main__':
    main(sys.argv[1:])
