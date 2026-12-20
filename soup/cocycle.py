"""Finite countermodels by extension: a small model M of the laws, times GF(q), with correction terms (post hoc, 20 Dec 2026;
the idea is a solver agent's, PREREGISTRATION.md "Rotations and Settle", amendment 3d; the code is separate).

On M x GF(q) put  (x,u)·(y,v) = (x·y, a u + b v + P[x,y])  and  (x,u)∘(y,v) = (x∘y, c u + d v + Q[x,y]),  where the fiber
a u + b v, c u + d v satisfies the laws too. Then each law, at each assignment in M, is ONE linear equation over GF(q) in the
2|M|^2 unknowns P, Q. So "every such extension that satisfies A and B satisfies the goal" is a question about row spaces,
decided by elimination with no search. A goal row outside the span gives P, Q and a finite countermodel on |M| q elements, which
is then evaluated on its tables.

  python3 -m soup.cocycle run [--items ids] [--base 13] [--q 13] [--secs 600] [--jobs 4]     # check/cocycle.jsonl
"""
import itertools
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import numba as nb
import numpy as np

from .data import meta
from .paths import data

TREES = meta['law_trees']


def vs(t): return {t[1]} if t[0] == 'v' else vs(t[1]) | vs(t[2])


def ev(t, e, F, G):
    if t[0] == 'v': return e[t[1]]
    return (F if t[0] == 'f' else G)[ev(t[1], e, F, G), ev(t[2], e, F, G)]


def failures(law, F, G):
    L, R = TREES[law]
    V = sorted(vs(L) | vs(R))
    e = dict(zip(V, np.meshgrid(*[np.arange(len(F))] * len(V), indexing='ij')))
    return int((ev(L, e, F, G) != ev(R, e, F, G)).sum())


class Field:
    def __init__(self, p, k=1):
        from .linear import gf
        R = gf(p, k)
        self.q, self.p = p ** k, p
        self.add, self.mul = np.array(R.add, dtype=np.int64), np.array(R.mul, dtype=np.int64)
        self.neg = np.array([int(np.flatnonzero(self.add[x] == 0)[0]) for x in range(self.q)])
        self.one = next(x for x in range(self.q) if (self.mul[x] == np.arange(self.q)).all())
        self.inv = np.array([0] + [int(np.flatnonzero(self.mul[x] == self.one)[0]) for x in range(1, self.q)])


def coefs(t, m, K, at):
    """The coefficient of each variable of t in the fiber (a, b, c, d) = m, with K's arithmetic."""
    if t[0] == 'v': return {t[1]: at}
    l, r = (m[0], m[1]) if t[0] == 'f' else (m[2], m[3])
    out = coefs(t[1], m, K, K.mul[at, l])
    for v, c in coefs(t[2], m, K, K.mul[at, r]).items(): out[v] = K.add[out[v], c] if v in out else c
    return out


def fiber_ok(law, m, K):
    x, y = (coefs(t, m, K, K.one) for t in TREES[law])
    return all(x.get(v, 0) == y.get(v, 0) for v in set(x) | set(y))


def fibers(laws, K): return [m for m in itertools.product(range(K.q), repeat=4) if all(fiber_ok(i, m, K) for i in laws)]


def rows(law, F, G, m, K):
    """One row per assignment in the base: the coefficients of P (first n^2 columns) and Q in lhs - rhs."""
    n = len(F)
    L, R = TREES[law]
    V = sorted(vs(L) | vs(R))
    e = {v: g.ravel() for v, g in zip(V, np.meshgrid(*[np.arange(n)] * len(V), indexing='ij'))}
    out = np.zeros((n ** len(V), 2 * n * n), np.int64)
    k = np.arange(len(out))

    def walk(t, at):
        if t[0] == 'v': return e[t[1]]
        l, r = (m[0], m[1]) if t[0] == 'f' else (m[2], m[3])
        x, y = walk(t[1], K.mul[at, l]), walk(t[2], K.mul[at, r])
        c = x * n + y + (0 if t[0] == 'f' else n * n)
        out[k, c] = K.add[out[k, c], at]
        return (F if t[0] == 'f' else G)[x, y]
    walk(L, K.one); walk(R, K.neg[K.one])
    return np.unique(out, axis=0)


@nb.njit(cache=True)
def _reduce(r, B, has, add, mul, neg):
    for c in range(len(r)):
        if r[c] and has[c]:
            k = neg[r[c]]
            for j in range(c, len(r)):
                if B[c, j]: r[j] = add[r[j], mul[k, B[c, j]]]


@nb.njit(cache=True)
def _span(M, add, mul, neg, inv):
    w = M.shape[1]
    B, has = np.zeros((w, w), np.int64), np.zeros(w, np.bool_)
    for i in range(len(M)):
        r = M[i].copy()
        _reduce(r, B, has, add, mul, neg)
        for c in range(w):
            if r[c]:
                k = inv[r[c]]
                for j in range(c, w): B[c, j] = mul[k, r[j]]
                has[c] = True
                break
    return B, has


@nb.njit(cache=True)
def _null(B, has, free, one, add, mul, neg):
    """The vector in the null space with entry `one` at the free column `free` and 0 at the other free columns."""
    w = len(has)
    v = np.zeros(w, np.int64)
    v[free] = one
    for c in range(w - 1, -1, -1):
        if has[c]:
            s = 0
            for j in range(c + 1, w):
                if B[c, j] and v[j]: s = add[s, mul[B[c, j], v[j]]]
            v[c] = neg[s]
    return v


def extend(laws, goal, F, G, m, K):
    """A countermodel (F', G') on |M| q elements, or None when every extension of this kind satisfies the goal."""
    n, q = len(F), K.q
    B, has = _span(np.vstack([rows(i, F, G, m, K) for i in laws]), K.add, K.mul, K.neg, K.inv)
    for r in rows(goal, F, G, m, K):
        r = r.copy()
        _reduce(r, B, has, K.add, K.mul, K.neg)
        if not r.any(): continue
        v = _null(B, has, int(np.flatnonzero(r)[0]), K.one, K.add, K.mul, K.neg)
        x, u = np.divmod(np.arange(n * q), q)
        X, Y, U, W = x[:, None], x[None, :], u[:, None], u[None, :]
        P, Q = v[:n * n].reshape(n, n), v[n * n:].reshape(n, n)
        f = F[X, Y] * q + K.add[K.add[K.mul[m[0], U], K.mul[m[1], W]], P[X, Y]]
        g = G[X, Y] * q + K.add[K.add[K.mul[m[2], U], K.mul[m[3], W]], Q[X, Y]]
        if all(failures(i, f, g) == 0 for i in laws) and failures(goal, f, g): return f, g
        raise AssertionError('the extension does not behave as the linear algebra says')
    return None


def bases(laws, K):
    """Affine models on K itself (one per isomorphism-blind table), smallest fields first."""
    n, seen = K.q, set()
    u, w = np.arange(n)[:, None], np.arange(n)[None, :]
    for m in fibers(laws, K):
        for e, h in itertools.product(range(min(n, 2)), range(n)) if n > 1 else [(0, 0)]:
            f = K.add[K.add[K.mul[m[0], u], K.mul[m[1], w]], e]
            g = K.add[K.add[K.mul[m[2], u], K.mul[m[3], w]], h]
            if (f.tobytes(), g.tobytes()) in seen: continue
            seen.add((f.tobytes(), g.tobytes()))
            if all(failures(i, f, g) == 0 for i in laws): yield f, g


def small_models(laws, sizes=range(2, 7), per=40, secs=20):
    from .interp import models
    from .provers import ladr_input
    src = ladr_input(laws, None)
    ax = src.split('formulas(assumptions).')[1].split('end_of_list.')[0].split('.')
    for _, M in models({'sig': ('f', 'g'), 'ax': [a.strip() for a in ax if a.strip()]}, sizes, per, secs): yield M['f'], M['g']


FIELDS = [(2, 1), (3, 1), (2, 2), (5, 1), (7, 1), (2, 3), (3, 2), (11, 1), (13, 1)]


def item(it, base=13, qmax=13, secs=600.0):
    laws, goal, t0, tried = [it[k] for k in 'AB' if k in it], it['L'], time.monotonic(), 0
    Ks = [Field(p, k) for p, k in FIELDS if p ** k <= max(base, qmax)]
    fib = {K.q: fibers(laws, K) for K in Ks if K.q <= qmax}
    done = lambda **k: {'id': it['id'], 'tried': tried, 'fibers': {q: len(f) for q, f in fib.items()},
                        'secs': round(time.monotonic() - t0, 1), **k}
    for K in Ks:
        for m in fib.get(K.q, []):
            if not fiber_ok(goal, m, K): return done(outcome='refuted', how='linear', q=K.q, fiber=[int(x) for x in m])
    pool = itertools.chain(*(bases(laws, K) for K in Ks if K.q <= base))
    for F, G in itertools.chain(pool, small_models(laws)):
        if failures(goal, F, G): return done(outcome='refuted', how='base', n=len(F), F=F.tolist(), G=G.tolist())
        for K in Ks:
            for m in fib.get(K.q, []):
                if time.monotonic() - t0 > secs: return done(outcome='stopped')
                tried += 1
                r = extend(laws, goal, F, G, m, K)
                if r: return done(outcome='refuted', how='extension', base=len(F), q=K.q, fiber=[int(x) for x in m], n=len(r[0]),
                                  F=r[0].tolist(), G=r[1].tolist())
    return done(outcome='none')


def run(ids=None, base=13, qmax=13, secs=600.0, jobs=4):
    from .pairs_gpu import deep
    its = [it for it in deep.items() if ids is None or it['id'] in ids]
    with open(data('check/cocycle.jsonl'), 'a') as fh, ProcessPoolExecutor(jobs) as ex:
        for f in as_completed([ex.submit(item, it, base, qmax, secs) for it in its]):
            r = f.result(); fh.write(json.dumps(r) + '\n'); fh.flush()
            print(json.dumps({k: v for k, v in r.items() if k not in 'FG'}), flush=True)


if __name__ == '__main__':
    a = sys.argv[1:]
    opt = lambda n, t, d: t(a[a.index(n) + 1]) if n in a else d
    run(opt('--items', lambda s: set(s.split(',')), None), opt('--base', int, 13), opt('--q', int, 13),
        opt('--secs', float, 600.0), opt('--jobs', int, 4))
