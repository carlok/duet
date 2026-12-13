"""Pair census: host-side aggregation (numpy only), shared by the GPU driver (run.py) and the CPU one (sweep_cpu.py).

A sweep is a sequence of tiles. A tile covers the laws A in [a0, a1) and every pair (A, B), B > A, in pair-index order
(pair_index in ref.py). For each tile the backend gives:
    packed  uint32 per pair: |M| in bits 0-13, |E| in bits 14-30, bit 31 set iff M has a non-degenerate probe;
    syn     positions in the tile of the pairs with |E| > 0 (class 3), ascending;
    hsh     uint64 per class-3 pair: the hash of I(A,B) (ref.py);
    aux     uint64 per class-3 pair: |I| | nEb << 17 | n4 << 34 | maxord << 51 | defn << 54 | sizes << 55.
The aggregator writes the streams to raw files, keeps a sha256 per stream and per tile, exact histograms, the top-k
lists and a bottom-k reservoir sample. Classes: 0 no probe model, 1 degenerate models only (both collapse), 2 E empty,
3 guessed synergy.
"""
import hashlib
import json
import os

import numpy as np

from .ref import splitmix64

NMB = 12510          # |M| in 0..12509 (round 1); Aggregator(NP=...) sizes it to min(NP, NMCAP) + 1
NMCAP = 16383        # |M| saturates here in the packed word
NEB = 1 << 17        # |E| < 2^17
K_TOP = 1000
K_RES = 10_000
RSEED = 0x5EED_0D0E_0000_4102       # reservoir key seed (PREREGISTRATION.md "Pairs")


def pair_type(ta, tb):
    """10 unordered combinations of law types (ta <= tb after sorting) -> 0..9."""
    lo = np.minimum(ta, tb).astype(np.int64)
    hi = np.maximum(ta, tb).astype(np.int64)
    return lo * 4 - lo * (lo - 1) // 2 + (hi - lo)


def offsets(NL):
    A = np.arange(NL, dtype=np.int64)
    return A * NL - A * (A + 1) // 2           # pair index of (A, A+1)


def tiles(NL, target):
    """A ranges with about `target` pairs each."""
    off = offsets(NL)
    nb = NL - 1 - np.arange(NL)
    out, a0, acc = [], 0, 0
    for a in range(NL):
        acc += nb[a]
        if acc >= target or a == NL - 1:
            out.append((a0, a + 1))
            a0, acc = a + 1, 0
    return out, off


def tile_pairs(a0, a1, NL):
    nb = NL - 1 - np.arange(a0, a1)
    A = np.repeat(np.arange(a0, a1, dtype=np.int32), nb)
    start = np.concatenate([[0], np.cumsum(nb)[:-1]])
    B = (np.arange(len(A), dtype=np.int64) - np.repeat(start, nb) + A + 1).astype(np.int32)
    return A, B


def cls_of(packed):
    nm = packed & 0x3FFF
    nE = (packed >> 14) & 0x1FFFF
    nd = packed >> 31
    return np.where(nm == 0, 0, np.where(nd == 0, 1, np.where(nE == 0, 2, 3))).astype(np.int8), nm, nE


def _merge_top(cur, keys, ids, k):
    """cur: (keys, ids) arrays; keep the k largest keys, ties by smallest id."""
    K = np.concatenate([cur[0], keys])
    I = np.concatenate([cur[1], ids])
    o = np.lexsort((I, -K))[:k]
    return K[o], I[o]


class Aggregator:
    def __init__(self, outdir, ltype, NL, NP=12509):
        self.out = outdir
        os.makedirs(outdir, exist_ok=True)
        self.lt = ltype
        self.NL = NL
        self.NMB = min(NP, NMCAP) + 1
        self.h_nm = np.zeros((10, 4, self.NMB), np.int64)   # pair type x class x |M| (last bin: NMCAP or more)
        self.h_nE = np.zeros((10, NEB), np.int64)           # pair type x |E| (class 3)
        self.h_aux = {k: np.zeros((10, n), np.int64) for k, n in [('maxord', 8), ('defn', 2), ('nsizes', 6)]}
        self.h_elig = np.zeros((10, 2), np.int64)           # class 3: duet's surrogate gates (|M| >= 5, 2+ sizes)
        self.top_E = (np.zeros(0, np.int64), np.zeros(0, np.int64))
        self.top_4 = (np.zeros(0, np.int64), np.zeros(0, np.int64))
        self.res = (np.zeros(0, np.uint64), np.zeros(0, np.int64))
        self.files = {n: open(os.path.join(outdir, n), 'wb') for n in ('packed.u32', 'syn_pidx.i64', 'syn_hash.u64',
                                                                          'syn_aux.u64')}
        self.sha = {n: hashlib.sha256() for n in self.files}
        self.tile_sha = []

    def _write(self, name, arr):
        b = np.ascontiguousarray(arr).tobytes()
        self.files[name].write(b)
        self.sha[name].update(b)
        return hashlib.sha256(b).hexdigest()

    def tile(self, a0, a1, base, packed, syn, hsh, aux):
        packed = np.asarray(packed, np.uint32)
        syn = np.asarray(syn, np.int64)
        hsh = np.asarray(hsh, np.uint64)
        aux = np.asarray(aux, np.uint64)
        pidx = base + syn
        d = {'a0': a0, 'a1': a1, 'base': int(base), 'n': int(len(packed)), 'nsyn': int(len(syn)),
             'packed': self._write('packed.u32', packed), 'syn_pidx': self._write('syn_pidx.i64', pidx),
             'syn_hash': self._write('syn_hash.u64', hsh), 'syn_aux': self._write('syn_aux.u64', aux)}
        self.tile_sha.append(d)
        A, B = tile_pairs(a0, a1, self.NL)
        pt = pair_type(self.lt[A], self.lt[B])
        del A, B
        c, nm, nE = cls_of(packed)
        self.h_nm += np.bincount((pt * 4 + c) * self.NMB + nm.astype(np.int64),
                                 minlength=10 * 4 * self.NMB).reshape(10, 4, self.NMB)
        pts = pt[syn]
        nEs = nE[syn].astype(np.int64)
        self.h_nE += np.bincount(pts * NEB + nEs, minlength=10 * NEB).reshape(10, NEB)
        mo = ((aux >> np.uint64(51)) & np.uint64(7)).astype(np.int64)
        df = ((aux >> np.uint64(54)) & np.uint64(1)).astype(np.int64)
        sz = ((aux >> np.uint64(55)) & np.uint64(31)).astype(np.int64)
        nsz = np.zeros(len(sz), np.int64)
        for s in range(5):
            nsz += (sz >> s) & 1
        for k, v, n in (('maxord', mo, 8), ('defn', df, 2), ('nsizes', nsz, 6)):
            self.h_aux[k] += np.bincount(pts * n + v, minlength=10 * n).reshape(10, n)
        el = ((nm[syn] >= 5) & (nsz >= 2)).astype(np.int64)
        self.h_elig += np.bincount(pts * 2 + el, minlength=20).reshape(10, 2)
        self.top_E = _merge_top(self.top_E, nEs, pidx, K_TOP)
        n4 = ((aux >> np.uint64(34)) & np.uint64(0x1FFFF)).astype(np.int64)
        self.top_4 = _merge_top(self.top_4, n4, pidx, K_TOP)
        key = splitmix64(pidx.astype(np.uint64) ^ np.uint64(RSEED))
        K = np.concatenate([self.res[0], key])
        I = np.concatenate([self.res[1], pidx])
        o = np.lexsort((I, K))[:K_RES]
        self.res = (K[o], I[o])
        return d

    def close(self, extra):
        for f in self.files.values():
            f.close()
        np.savez(os.path.join(self.out, 'hist.npz'), h_nm=self.h_nm, h_nE=self.h_nE, h_elig=self.h_elig,
                 **{'h_' + k: v for k, v in self.h_aux.items()})
        np.savez(os.path.join(self.out, 'lists.npz'), top_E=self.top_E[1], top_E_n=self.top_E[0],
                 top_4=self.top_4[1], top_4_n=self.top_4[0], res_pidx=self.res[1], res_key=self.res[0])
        man = {'streams': {n: h.hexdigest() for n, h in self.sha.items()}, 'tiles': self.tile_sha, **extra}
        json.dump(man, open(os.path.join(self.out, 'manifest.json'), 'w'), indent=1)
        return man


def distinct(outdir):
    """Distinct guessed theories: unique hashes among class-3 pairs, with multiplicities."""
    h = np.fromfile(os.path.join(outdir, 'syn_hash.u64'), np.uint64)
    u, first, cnt = np.unique(h, return_index=True, return_counts=True)
    pidx = np.fromfile(os.path.join(outdir, 'syn_pidx.i64'), np.int64)
    o = np.argsort(-cnt, kind='stable')[:1000]
    mult = np.bincount(np.minimum(cnt, 10 ** 6))
    np.savez(os.path.join(outdir, 'distinct.npz'), n_syn=len(h), n_distinct=len(u), top_hash=u[o],
             top_count=cnt[o], top_first_pidx=pidx[first[o]], mult_hist=mult)
    return len(h), len(u)
