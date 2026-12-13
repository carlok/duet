"""Pair census: the CPU reference (numba), on the arrays of soup.pairs_gpu.prep only.

The GPU kernel (soup.pairs_gpu.kernel) does exactly what pair_core does, so the two can be compared field by field.
For a pair A < B:
    m      = LM[A] & LM[B], the probe bits of M(A,B);
    nm     = |M|, nnd = |M & NONDEG|; class 0 if nm = 0, class 1 if nm > 0 = nnd (both are collapse, no E);
    if m == LM[A] or m == LM[B], then I(A,B) is I(A) or I(B): class 2 (E empty);
    else the candidates are the laws of p1, the first (sparsest) probe of m: a candidate in I(A) or I(B) belongs to
    I(A,B); any other belongs to I(A,B), and to E, iff m is a subset of LM[L]. Class 3 if E is non-empty.
For class 3 the hash is the wrapping uint64 sum of HL[L] over I(A,B) (HL from hl_table), so equal guessed theories
have equal hashes whatever the pair.

    podman run --rm -e PYTHONPATH=/app -v "$PWD/work:/data" -v "$PWD/soup:/app/soup:ro" soup:fn \
        python3 -m soup.pairs_gpu.ref implied            # I(A) for every law -> work/pairs/I.npy
    ... python3 -m soup.pairs_gpu.ref sample --n 200000 --seed 4101
"""
import json
import sys
import time

import numba as nb
import numpy as np

POP16 = np.array([bin(i).count('1') for i in range(1 << 16)], np.int64)
U1 = np.uint64(1)
M16 = np.uint64(0xFFFF)
S16 = np.uint64(16)
HSEED = 0x5EED_0D0E_0000_4101       # fixed seed of the law hash (PREREGISTRATION.md "Pairs")

# fields of a pair record
F = ['nm', 'nnd', 'cls', 'szmask', 'nS', 'ncand', 'nE', 'nI', 'nEb', 'maxord', 'n4', 'defn', 'hash']
NF = len(F)


def splitmix64(z):
    """Vectorised splitmix64 finaliser on uint64 arrays (wrapping)."""
    z = np.asarray(z, np.uint64).copy()
    with np.errstate(over='ignore'):
        z += np.uint64(0x9E3779B97F4A7C15)
        z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
        z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
        z = z ^ (z >> np.uint64(31))
    return z


def hl_table(nl, seed=HSEED):
    return splitmix64(np.arange(nl, dtype=np.uint64) ^ np.uint64(seed))


def load(path):
    z = np.load(path)
    return {k: z[k] for k in z.files}


@nb.njit(inline='always')
def popc(x, pop16):
    return pop16[np.int64(x & M16)] + pop16[np.int64(x >> S16)]


@nb.njit(inline='always')
def ctz(x):
    j = 0
    while ((x >> np.uint64(j)) & U1) == 0:
        j += 1
    return j


@nb.njit(inline='always')
def bit(row, L):
    return (np.uint64(row[L >> 5]) >> np.uint64(L & 31)) & U1


@nb.njit(inline='always')
def subset(m, row, w0):
    for w in range(w0, m.shape[0]):
        if np.uint64(m[w]) & ~np.uint64(row[w]):
            return False
    return True


@nb.njit(parallel=True, cache=True)
def implied_all(LMw, s_ptr, s_idx, LW):
    """I(A) for every law A, by the same candidate rule (first probe of LM[A]); has[A] = A has a probe model."""
    NL, PW = LMw.shape
    I = np.zeros((NL, LW), np.uint32)
    has = np.zeros(NL, np.bool_)
    for a in nb.prange(NL):
        m = LMw[a]
        p1 = -1
        for w in range(PW):
            if m[w] != 0:
                p1 = w * 32 + ctz(np.uint64(m[w]))
                break
        if p1 < 0:
            continue
        has[a] = True
        w0 = p1 >> 5
        for k in range(s_ptr[p1], s_ptr[p1 + 1]):
            L = s_idx[k]
            if subset(m, LMw[L], w0):
                I[a, L >> 5] |= np.uint32(1 << (L & 31))
    return I, has


@nb.njit(cache=True)
def pair_core(A, B, LMw, ND, SZ, I, s_ptr, s_idx, HL, bridge, order, defn, pop16, m, Ebuf, rec):
    """One pair; writes the record rec (fields F, int64; the hash as its uint64 bits) and E into Ebuf[:nE]."""
    PW = LMw.shape[1]
    nm = 0
    nnd = 0
    p1 = -1
    eqA = True
    eqB = True
    szm = 0
    for w in range(PW):
        a = np.uint64(LMw[A, w])
        b = np.uint64(LMw[B, w])
        x = a & b
        m[w] = np.uint32(x)
        if x != 0:
            nm += popc(x, pop16)
            nnd += popc(x & np.uint64(ND[w]), pop16)
            if p1 < 0:
                p1 = w * 32 + ctz(x)
            for s in range(5):
                if x & np.uint64(SZ[s, w]):
                    szm |= 1 << s
        if x != a:
            eqA = False
        if x != b:
            eqB = False
    for i in range(NF):
        rec[i] = 0
    rec[0] = nm
    rec[1] = nnd
    rec[3] = szm
    if nnd == 0:
        rec[2] = 0 if nm == 0 else 1
        return 0
    rec[4] = s_ptr[p1 + 1] - s_ptr[p1]
    if eqA or eqB:
        rec[2] = 2
        return 0
    w0 = p1 >> 5
    ncand = 0
    nE = 0
    nI = 0
    nEb = 0
    maxord = 0
    n4 = 0
    dfl = 0
    h = np.uint64(0)
    for k in range(s_ptr[p1], s_ptr[p1 + 1]):
        L = s_idx[k]
        if bit(I[A], L) | bit(I[B], L):
            nI += 1
            h += HL[L]
            if defn[L]:
                dfl = 1
            continue
        ncand += 1
        if subset(m, LMw[L], w0):
            Ebuf[nE] = L
            nE += 1
            nI += 1
            h += HL[L]
            if bridge[L]:
                nEb += 1
            o = order[L]
            if o > maxord:
                maxord = o
            if o == 4:
                n4 += 1
            if defn[L]:
                dfl = 1
    rec[2] = 3 if nE > 0 else 2
    rec[5] = ncand
    rec[6] = nE
    if nE > 0:
        rec[7] = nI
        rec[8] = nEb
        rec[9] = maxord
        rec[10] = n4
        rec[11] = dfl
        rec[12] = np.int64(h)
    return nE


@nb.njit(parallel=True, cache=True)
def pairs_batch(As, Bs, LMw, ND, SZ, I, s_ptr, s_idx, HL, bridge, order, defn, pop16):
    n = As.shape[0]
    PW = LMw.shape[1]
    out = np.zeros((n, NF), np.int64)
    for i in nb.prange(n):
        m = np.empty(PW, np.uint32)
        Ebuf = np.empty(LMw.shape[0], np.int32)
        pair_core(As[i], Bs[i], LMw, ND, SZ, I, s_ptr, s_idx, HL, bridge, order, defn, pop16, m, Ebuf, out[i])
    return out


@nb.njit(cache=True)
def pair_E(A, B, LMw, ND, SZ, I, s_ptr, s_idx, HL, bridge, order, defn, pop16):
    m = np.empty(LMw.shape[1], np.uint32)
    Ebuf = np.empty(LMw.shape[0], np.int32)
    rec = np.zeros(NF, np.int64)
    nE = pair_core(A, B, LMw, ND, SZ, I, s_ptr, s_idx, HL, bridge, order, defn, pop16, m, Ebuf, rec)
    return rec, Ebuf[:nE].copy()


class Ref:
    """The bundle plus I, with numba entry points."""

    def __init__(self, bundle, I):
        self.b = bundle
        self.I = I
        self.NL = bundle['LMw'].shape[0]
        self.HL = hl_table(self.NL)
        b = bundle
        self.args = (b['LMw'], b['ND'], b['SZ'], I, b['s_ptr'], b['s_idx'], self.HL, b['bridge'],
                     b['order'].astype(np.int64), b['defn'], POP16)

    def batch(self, As, Bs):
        return pairs_batch(np.asarray(As, np.int64), np.asarray(Bs, np.int64), *self.args)

    def E(self, A, B):
        a, b = (A, B) if A < B else (B, A)
        return pair_E(np.int64(a), np.int64(b), *self.args)


def pair_index(A, B, NL):
    A = np.asarray(A, np.int64)
    B = np.asarray(B, np.int64)
    return A * NL - A * (A + 1) // 2 + (B - A - 1)


def random_pairs(NL, n, seed):
    rng = np.random.default_rng(seed)
    A = rng.integers(0, NL, n)
    B = rng.integers(0, NL - 1, n)
    B = B + (B >= A)
    return np.minimum(A, B), np.maximum(A, B)


def main(argv):
    from ..paths import data
    cmd = argv[0]
    b = load(data('pairs/bundle.npz'))
    if cmd == 'implied':
        t0 = time.time()
        LW = b['PMw'].shape[1]
        I, has = implied_all(b['LMw'], b['s_ptr'], b['s_idx'], LW)
        np.save(data('pairs/I.npy'), I)
        np.save(data('pairs/has.npy'), has)
        import hashlib
        print(f'I: {time.time() - t0:.1f}s, laws with a probe model {int(has.sum())}, '
              f'sha256 {hashlib.sha256(I.tobytes()).hexdigest()}', flush=True)
        return
    I = np.load(data('pairs/I.npy'))
    R = Ref(b, I)
    if cmd == 'sample':
        n = int(argv[argv.index('--n') + 1]) if '--n' in argv else 200000
        seed = int(argv[argv.index('--seed') + 1]) if '--seed' in argv else 4101
        A, B = random_pairs(R.NL, n, seed)
        t0 = time.time()
        out = R.batch(A, B)
        dt = time.time() - t0
        np.save(data(f'pairs/sample_{seed}_{n}.npy'), np.column_stack([A, B, out]))
        cls = np.bincount(out[:, 2], minlength=4)
        s = out[:, 2] >= 2
        e = out[:, 2] == 3
        q = lambda v: np.percentile(v, [50, 90, 99, 99.9, 100]).round(1).tolist() if len(v) else []
        print(json.dumps({
            'n': n, 'secs': round(dt, 2), 'class': cls.tolist(),
            'nm_all': q(out[:, 0]), 'nm_live': q(out[s, 0]), 'nS_live': q(out[s, 4]),
            'ncand_live': q(out[s, 5]), 'nE_syn': q(out[e, 6]), 'sumE_per_pair': float(out[:, 6].mean()),
            'nm_syn': q(out[e, 0]), 'defn_syn': int(out[e, 11].sum())}, indent=1))
        return
    raise SystemExit(f'unknown command {cmd}')


if __name__ == '__main__':
    main(sys.argv[1:])
