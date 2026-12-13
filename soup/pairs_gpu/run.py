"""Pair census on the GPU pod: gates, benchmark, full sweep. SOUP_DATA holds pairs/bundle.npz, pairs/I.npy and
pairs/gates_expected.npz (copied from the Mac).

    python3 -m soup.pairs_gpu.run gates             # gate 1 (duet's expected outputs), gate 2 (10^6 random pairs
                                                    # against the CPU reference), gate 3 (40 whole rows)
    python3 -m soup.pairs_gpu.run bench --rows 400  # time random rows, extrapolate to all 71,369 rows
    python3 -m soup.pairs_gpu.run sweep --out pairs/gpu

Every gate stops at its first mismatch with exit code 1.
"""
import hashlib
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import cupy as cp
import numpy as np

from ..paths import data
from .root import P
from . import agg
from .kernel import Engine
from .ref import Ref, hl_table, load, random_pairs


def setup():
    b = load(P('bundle.npz'))
    I = np.load(P('I.npy'))
    print('I sha256', hashlib.sha256(I.tobytes()).hexdigest(), flush=True)
    HL = hl_table(b['LMw'].shape[0])
    return b, I, HL, Engine(b, I, HL)


def list_pairs(eng, As, Bs, want_E=False):
    """GPU answers for a list of pairs (A < B), grouped by A. Returns packed, hash, aux and optionally E lists."""
    n = len(As)
    o = np.lexsort((Bs, As))
    As, Bs = np.asarray(As)[o], np.asarray(Bs)[o]
    pk = cp.zeros(n, cp.uint32)
    hs = cp.zeros(n, cp.uint64)
    ax = cp.zeros(n, cp.uint64)
    NL = eng.NL
    scnt, sf, sl = cp.zeros(10 * NL, cp.uint32), cp.zeros(NL, cp.uint64), cp.zeros(NL, cp.uint64)
    Bg = cp.asarray(Bs.astype(np.int32))
    starts = np.flatnonzero(np.r_[True, As[1:] != As[:-1]])
    ends = np.r_[starts[1:], n]
    for s, e in zip(starts, ends):
        eng.run(int(As[s]), int(e - s), 0, pk[s:e], hs[s:e], ax[s:e], Blist=Bg[s:e], cnt=scnt, first=sf, last=sl)
    Es = None
    if want_E:
        nE = ((pk >> 14) & 0x1FFFF).astype(cp.int64)
        off = cp.concatenate([cp.zeros(1, cp.int64), cp.cumsum(nE)])
        Eout = cp.zeros(int(off[-1]) + 1, cp.int32)
        Efill = cp.zeros(n, cp.int32)
        p2, h2, a2 = cp.zeros_like(pk), cp.zeros_like(hs), cp.zeros_like(ax)
        for s, e in zip(starts, ends):
            eng.run(int(As[s]), int(e - s), 0, p2[s:e], h2[s:e], a2[s:e], Blist=Bg[s:e], cnt=scnt, first=sf, last=sl,
                    Eoff=off[s:e], Efill=Efill[s:e], Eout=Eout)
        offh, Eh = cp.asnumpy(off), cp.asnumpy(Eout)
        Es = [None] * n
        for i in range(n):
            Es[i] = np.sort(Eh[offh[i]:offh[i + 1]])
    inv = np.empty(n, np.int64)
    inv[o] = np.arange(n)
    pk, hs, ax = cp.asnumpy(pk)[inv], cp.asnumpy(hs)[inv], cp.asnumpy(ax)[inv]
    if Es is not None:
        Es = [Es[j] for j in inv]
    return pk, hs, ax, Es


def ref_fields(rows, nE):
    """CPU records (ref.F fields) -> packed, hash, aux as the GPU writes them."""
    pk = (np.minimum(rows[:, 0], 16383) | (nE << 14) | np.where(rows[:, 1] > 0, 1 << 31, 0)).astype(np.uint32)
    syn = nE > 0
    hs = np.where(syn, rows[:, 12], 0).astype(np.int64).view(np.uint64)
    ax = np.where(syn, rows[:, 7] | (rows[:, 8] << 17) | (rows[:, 10] << 34) | (rows[:, 9] << 51) |
                  (rows[:, 11] << 54) | (rows[:, 3] << 55), 0).astype(np.int64).view(np.uint64)
    return pk, hs, ax


def diff(name, got, want):
    bad = np.flatnonzero(np.asarray(got) != np.asarray(want))
    print(json.dumps({'check': name, 'n': int(len(want)), 'mismatches': int(len(bad)),
                      'first': bad[:5].tolist()}), flush=True)
    return len(bad) == 0


def gates():
    b, I, HL, eng = setup()
    R = Ref(b, I)
    ok = True
    # gate 1: duet's expected answers (verified-theory pairs and 10,000 random pairs)
    from .gates import compare
    z = load(P('gates_expected.npz'))
    t0 = time.time()
    pk, hs, ax, Es = list_pairs(eng, z['A'], z['B'], want_E=True)
    c, nm, nE = agg.cls_of(pk)
    nI = (ax & np.uint64(0x1FFFF)).astype(np.int64)
    bad, first = compare(z, c, nm, (pk >> 31) > 0, nI, hs, Es)
    print(json.dumps({'gate': 1, 'pairs': int(len(z['A'])), 'mismatches': bad, 'first_bad': first,
                      'secs': round(time.time() - t0, 1)}), flush=True)
    ok &= sum(bad.values()) == 0
    if not ok: return False
    # gate 2: 10^6 random pairs against the CPU reference, every field
    A, B = random_pairs(eng.NL, 1_000_000, 4104)
    t0 = time.time()
    pk, hs, ax, _ = list_pairs(eng, A, B)
    t1 = time.time()
    rows = R.batch(A, B)
    rp, rh, ra = ref_fields(rows, rows[:, 6])
    print(json.dumps({'gate': 2, 'gpu_secs': round(t1 - t0, 1), 'cpu_secs': round(time.time() - t1, 1),
                      'class': np.bincount(rows[:, 2], minlength=4).tolist()}), flush=True)
    for nme, g_, w_ in (('packed', pk, rp), ('hash', hs, rh), ('aux', ax, ra)):
        ok &= diff('gate2 ' + nme, g_, w_)
    if not ok: return False
    # gate 3: 40 whole rows (the sweep's code path, B = A+1 .. NL-1) against the CPU reference
    rng = np.random.default_rng(4105)
    live = np.flatnonzero(b['popLM'] > 0)
    rows_A = np.sort(np.concatenate([[0], rng.choice(live, 39, replace=False)]))
    for A in rows_A:
        nB = eng.NL - A - 1
        if nB == 0: continue
        pk, hs, ax = cp.zeros(nB, cp.uint32), cp.zeros(nB, cp.uint64), cp.zeros(nB, cp.uint64)
        eng.run(int(A), nB, 0, pk, hs, ax, cnt=cp.zeros(10 * eng.NL, cp.uint32), first=cp.zeros(eng.NL, cp.uint64),
                last=cp.zeros(eng.NL, cp.uint64))
        Bs = np.arange(A + 1, eng.NL)
        rr = R.batch(np.full(nB, A), Bs)
        rp, rh, ra = ref_fields(rr, rr[:, 6])
        g = (cp.asnumpy(pk), cp.asnumpy(hs), cp.asnumpy(ax))
        if not (np.array_equal(g[0], rp) and np.array_equal(g[1], rh) and np.array_equal(g[2], ra)):
            print(json.dumps({'gate': 3, 'row': int(A), 'mismatch': True}), flush=True)
            return False
    print(json.dumps({'gate': 3, 'rows': len(rows_A), 'mismatches': 0}), flush=True)
    return ok


def bench(nrows, seed=4106):
    b, I, HL, eng = setup()
    NL = eng.NL
    rng = np.random.default_rng(seed)
    rows_A = rng.choice(NL, nrows, replace=False)
    nBmax = NL
    pk, hs, ax = cp.zeros(nBmax, cp.uint32), cp.zeros(nBmax, cp.uint64), cp.zeros(nBmax, cp.uint64)
    eng.run(int(rows_A[0]), NL - int(rows_A[0]) - 1, 0, pk, hs, ax)      # warm-up (compile)
    cp.cuda.Device().synchronize()
    ts, npairs = [], []
    for A in rows_A:
        nB = NL - int(A) - 1
        t0 = time.perf_counter()
        eng.run(int(A), nB, 0, pk, hs, ax)
        cp.cuda.Device().synchronize()
        ts.append(time.perf_counter() - t0)
        npairs.append(nB)
    ts = np.array(ts)
    est = NL * ts.mean()
    se = NL * ts.std(ddof=1) / np.sqrt(len(ts))
    out = {'rows': nrows, 'seed': seed, 'mean_row_s': ts.mean(), 'max_row_s': ts.max(),
           'pairs_timed': int(np.sum(npairs)), 'est_total_s': est, 'est_se_s': se, 'est_gpu_hours': est / 3600,
           'est_hi_gpu_hours': (est + 3 * se) / 3600}
    print(json.dumps(out), flush=True)
    json.dump(out, open(P('bench.json'), 'w'), indent=1)


def _agg_job(ag, t0, k, gsecs, *args):
    d = ag.tile(*args)
    d.update(tile=k, gpu_secs=gsecs, elapsed=round(time.time() - t0, 1),
             utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
    return d


def sweep(outname, target, ntiles=None):
    b, I, HL, eng = setup()
    NL = eng.NL
    out = data(outname)
    out.mkdir(parents=True, exist_ok=True)
    T, off = agg.tiles(NL, target)
    T_all = len(T)
    if ntiles: T = T[:ntiles]
    total = NL * (NL - 1) // 2
    ag = agg.Aggregator(out, b['ltype'], NL, NP=len(b['perm']))
    nmax = max((off[a1] if a1 < NL else total) - off[a0] for a0, a1 in T)
    pk, hs, ax = cp.zeros(nmax, cp.uint32), cp.zeros(nmax, cp.uint64), cp.zeros(nmax, cp.uint64)
    log = open(os.path.join(out, 'log.jsonl'), 'a')
    pool = ThreadPoolExecutor(1)
    fut = None
    t0 = time.time()
    for k, (a0, a1) in enumerate(T):
        n = int((off[a1] if a1 < NL else total) - off[a0])
        t1 = time.time()
        pk[:n].fill(0); hs[:n].fill(0); ax[:n].fill(0)
        for A in range(a0, a1):
            nB = NL - A - 1
            p = int(off[A] - off[a0])
            eng.run(A, nB, int(off[A]), pk[p:p + nB], hs[p:p + nB], ax[p:p + nB])
        cp.cuda.Device().synchronize()
        t2 = time.time()
        syn = cp.flatnonzero((pk[:n] >> 14) & 0x1FFFF)
        hp, sh, hh, ha = cp.asnumpy(pk[:n]), cp.asnumpy(syn), cp.asnumpy(hs[syn]), cp.asnumpy(ax[syn])
        if fut is not None:
            log.write(json.dumps(fut.result()) + '\n'); log.flush()
        fut = pool.submit(_agg_job, ag, t0, k, round(t2 - t1, 1), a0, a1, int(off[a0]), hp, sh, hh, ha)
        print(json.dumps({'tile': k, 'a0': a0, 'a1': a1, 'n': n, 'nsyn': int(len(sh)), 'gpu_secs': round(t2 - t1, 1),
                          'elapsed': round(time.time() - t0, 1)}), flush=True)
    log.write(json.dumps(fut.result()) + '\n'); log.flush()
    np.save(os.path.join(out, 'cnt.npy'), cp.asnumpy(eng.cnt).reshape(10, NL).astype(np.int64))
    first = cp.asnumpy(eng.first).astype(np.int64)
    np.save(os.path.join(out, 'first.npy'), first)
    np.save(os.path.join(out, 'last.npy'), cp.asnumpy(eng.last).astype(np.int64))
    man = ag.close({'backend': 'gpu', 'gpu': cp.cuda.runtime.getDeviceProperties(0)['name'].decode(),
                    'tile_target': target, 'secs': round(time.time() - t0, 1), 'tiles_total': T_all,
                    'tiles_done': len(T)})
    if len(T) < T_all:
        print(json.dumps({'done': False, 'tiles_done': len(T), 'tiles': man['tiles']}), flush=True)
        return man
    n_syn, n_dist = agg.distinct(out)
    print(json.dumps({'done': True, 'secs': man['secs'], 'n_syn': n_syn, 'n_distinct': n_dist,
                      'streams': man['streams']}), flush=True)
    return man


def main(argv):
    cmd = argv[0]
    if cmd == 'gates':
        sys.exit(0 if gates() else 1)
    if cmd == 'bench':
        bench(int(argv[argv.index('--rows') + 1]) if '--rows' in argv else 400)
    if cmd == 'sweep':
        sweep(argv[argv.index('--out') + 1] if '--out' in argv else 'pairs/gpu',
              int(float(argv[argv.index('--tile') + 1])) if '--tile' in argv else 100_000_000,
              int(argv[argv.index('--tiles') + 1]) if '--tiles' in argv else None)
    if cmd == 'regress':
        # the first N tiles on this root's bundle against a finished sweep's manifest: every stream hash per tile
        ref = json.load(open(data(argv[argv.index('--manifest') + 1])))
        n = int(argv[argv.index('--tiles') + 1]) if '--tiles' in argv else 3
        man = sweep(argv[argv.index('--out') + 1] if '--out' in argv else 'pairs/regress', ref['tile_target'], n)
        keys = ('a0', 'a1', 'n', 'nsyn', 'packed', 'syn_pidx', 'syn_hash', 'syn_aux')
        bad = [k for k in range(n) if any(man['tiles'][k][x] != ref['tiles'][k][x] for x in keys)]
        print(json.dumps({'regress': 'tiles', 'n': n, 'mismatched_tiles': bad}), flush=True)
        sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main(sys.argv[1:])
