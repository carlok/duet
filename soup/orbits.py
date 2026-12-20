"""Finite models of a one-operation law with a free group symmetry, by SAT.

The carrier is k copies of a finite group G of order m, so n = k m, and G acts on it by left multiplication. The
operation is asked to commute with that action, so its table is fixed by the k n cells in the rows (t, 1). Each law of
LAWS is encoded with a few helper relations, so the number of clauses grows like k n^3 and not like n^4.

  python3 -m soup.orbits one --law 23357 --group c20 --k 3 --secs 600
  python3 -m soup.orbits run --plan /data/check/orbits_plan.jsonl --out /data/check/orbits.jsonl --jobs 6 --wall 28800

A model counts only after `holds` has evaluated the law on every triple of its table. UNSAT means: no model with this
symmetry (under the solver's word, no proof is kept).
"""
import argparse
import itertools
import json
import os
import subprocess
import sys
import threading
import time

import numba as nb
import numpy as np

LAWS = {
    17260: 'x = (y*x)*(z*(x*(z*z)))',
    23337: 'x = ((y*x)*x)*(z*(x*z))',
    23357: 'x = ((y*x)*y)*(x*(y*z))',
    20911: 'x = (y*y)*(((z*x)*x)*z)',
}


# ---------------------------------------------------------------- groups
def group(name):
    """Multiplication table of a group: c20, c4xc5, d7 (dihedral of order 14), f7.3 (Frobenius, 7:3), q8, s3, a4, ..."""
    if 'x' in name:
        a, b = name.split('x', 1)
        A, B = group(a), group(b)
        p, q = len(A), len(B)
        T = np.empty((p * q, p * q), dtype=np.int32)
        for i, j in itertools.product(range(p * q), repeat=2):
            T[i, j] = A[i // q, j // q] * q + B[i % q, j % q]
        return T
    if name[0] == 'c':
        m = int(name[1:])
        i = np.arange(m)
        return ((i[:, None] + i[None, :]) % m).astype(np.int32)
    if name[0] == 'd':
        return semidirect(int(name[1:]), 2, int(name[1:]) - 1)
    if name[0] == 'f':
        p, q = (int(v) for v in name[1:].split('.'))
        r = next(r for r in range(2, p) if pow(r, q, p) == 1 and all(pow(r, e, p) != 1 for e in range(1, q)))
        return semidirect(p, q, r)
    if name in ('q8', 'a4', 's4', 'a5', 'sl23'):
        return perm_group({'q8': [(1, 2, 3, 0, 5, 6, 7, 4), (4, 7, 6, 5, 2, 1, 0, 3)],
                           'a4': [(1, 2, 0, 3), (1, 0, 3, 2)], 's4': [(1, 2, 3, 0), (1, 0, 2, 3)],
                           'a5': [(1, 2, 3, 4, 0), (1, 2, 0, 3, 4)],
                           'sl23': sl23()}[name])
    raise ValueError(name)


def semidirect(p, q, r):
    """Z_p : Z_q with the generator of Z_q acting as multiplication by r."""
    T = np.empty((p * q, p * q), dtype=np.int32)
    for a, i, b, j in itertools.product(range(p), range(q), range(p), range(q)):
        T[a * q + i, b * q + j] = ((a + pow(r, i, p) * b) % p) * q + (i + j) % q
    return T


def sl23():
    pts = [v for v in itertools.product(range(3), repeat=2) if v != (0, 0)]
    act = lambda M: tuple(pts.index(((M[0] * v[0] + M[1] * v[1]) % 3, (M[2] * v[0] + M[3] * v[1]) % 3)) for v in pts)
    return [act((1, 1, 0, 1)), act((1, 0, 1, 1))]


def perm_group(gens):
    e = tuple(range(len(gens[0])))
    seen, todo = {e: 0}, [e]
    while todo:
        g = todo.pop()
        for h in gens:
            x = tuple(g[i] for i in h)
            if x not in seen:
                seen[x] = len(seen)
                todo.append(x)
    el = sorted(seen, key=seen.get)
    return np.array([[seen[tuple(a[i] for i in b)] for b in el] for a in el], dtype=np.int32)


# ---------------------------------------------------------------- encoding
@nb.njit(cache=True)
def _act(G, k):
    """A[g, x] = g^-1 . x on k copies of G."""
    m = len(G)
    inv = np.empty(m, dtype=np.int32)
    one = 0
    for e in range(m):
        if G[e, e] == e:
            one = e
    for g in range(m):
        for h in range(m):
            if G[g, h] == one:
                inv[g] = h
    A = np.empty((m, k * m), dtype=np.int32)
    for g in range(m):
        for t in range(k):
            for h in range(m):
                A[g, t * m + h] = t * m + G[inv[g], h]
    return A, one


@nb.njit(cache=True)
def _var(A, m, n, base, a, b, v):
    """The variable 'R(a, b, v)' of a relation that commutes with the action, stored for rows a = (t, 1)."""
    t, g = a // m, a % m
    return base + (t * n + A[g, b]) * n + A[g, v] + 1


@nb.njit(cache=True)
def _put(buf, p, lits, cnt):
    for i in range(cnt):
        x = lits[i]
        if x < 0:
            buf[p] = 45
            p += 1
            x = -x
        q = p
        while x:
            buf[p] = 48 + x % 10
            x //= 10
            p += 1
        a, b = q, p - 1
        while a < b:
            buf[a], buf[b] = buf[b], buf[a]
            a += 1
            b -= 1
        buf[p] = 32
        p += 1
    buf[p] = 48
    buf[p + 1] = 10
    return p + 2


@nb.njit(cache=True)
def _block(buf, law, part, t, i, A, m, n, k, one):
    """Clauses of one part, for row representative t and second element i."""
    N = k * n * n
    C, X, Y, Z = 0, N, 2 * N, 3 * N
    L = np.empty(4, dtype=np.int64)
    p, cnt = 0, 0
    a = t * m + one
    if part == 0:  # at most one value per cell (a, i)
        for u in range(n):
            for v in range(u + 1, n):
                L[0], L[1] = -_var(A, m, n, C, a, i, u), -_var(A, m, n, C, a, i, v)
                p = _put(buf, p, L, 2)
                cnt += 1
        return p, cnt
    if law == 23357:
        if part == 1:  # Q(y, x, q): q = (y*x)*y, y = a, x = i
            for v in range(n):
                for q in range(n):
                    L[0], L[1], L[2] = -_var(A, m, n, C, a, i, v), -_var(A, m, n, C, v, a, q), _var(A, m, n, X, a, i, q)
                    p = _put(buf, p, L, 3)
                    cnt += 1
        elif part == 2:  # R(y, u) and S(x, y, w): w = x*u for some u in the row of y; x = a, y = i
            for u in range(n):
                r = _var(A, m, n, Z, i, i, u)
                for w in range(n):
                    L[0], L[1], L[2] = -r, -_var(A, m, n, C, a, u, w), _var(A, m, n, Y, a, i, w)
                    p = _put(buf, p, L, 3)
                    cnt += 1
        elif part == 3:  # q*w = x; y = a, x = i
            for q in range(n):
                for w in range(n):
                    L[0], L[1], L[2] = (-_var(A, m, n, X, a, i, q), -_var(A, m, n, Y, i, a, w),
                                        _var(A, m, n, C, q, w, i))
                    p = _put(buf, p, L, 3)
                    cnt += 1
        elif part == 4:  # R(y, u) if y*i = u; a one-argument relation sits in the column of its own row
            for u in range(n):
                L[0], L[1] = -_var(A, m, n, C, a, i, u), _var(A, m, n, Z, a, a, u)
                p = _put(buf, p, L, 2)
                cnt += 1
    elif law == 17260:
        # X(x, l, *): l = y*x for some y; Y(x, z, e): e = x*(z*z); Z(x, r, *): r = z*e
        if part == 1:  # x = a, y = i
            for l in range(n):
                L[0], L[1] = -_var(A, m, n, C, i, a, l), _var(A, m, n, X, a, a, l)
                p = _put(buf, p, L, 2)
                cnt += 1
        elif part == 2:  # x = a, z = i
            for d in range(n):
                for e in range(n):
                    L[0], L[1], L[2] = -_var(A, m, n, C, i, i, d), -_var(A, m, n, C, a, d, e), _var(A, m, n, Y, a, i, e)
                    p = _put(buf, p, L, 3)
                    cnt += 1
        elif part == 3:
            for e in range(n):
                for r in range(n):
                    L[0], L[1], L[2] = -_var(A, m, n, Y, a, i, e), -_var(A, m, n, C, i, e, r), _var(A, m, n, Z, a, a, r)
                    p = _put(buf, p, L, 3)
                    cnt += 1
        elif part == 4:  # l = i
            for r in range(n):
                L[0], L[1], L[2] = -_var(A, m, n, X, a, a, i), -_var(A, m, n, Z, a, a, r), _var(A, m, n, C, i, r, a)
                p = _put(buf, p, L, 3)
                cnt += 1
    elif law == 23337:
        # X(x, l): l = (y*x)*x for some y; Z(x, r): r = z*(x*z) for some z
        if part == 1:  # x = a, y = i
            for v in range(n):
                for l in range(n):
                    L[0], L[1], L[2] = -_var(A, m, n, C, i, a, v), -_var(A, m, n, C, v, a, l), _var(A, m, n, X, a, a, l)
                    p = _put(buf, p, L, 3)
                    cnt += 1
        elif part == 2:  # x = a, z = i
            for w in range(n):
                for r in range(n):
                    L[0], L[1], L[2] = -_var(A, m, n, C, a, i, w), -_var(A, m, n, C, i, w, r), _var(A, m, n, Z, a, a, r)
                    p = _put(buf, p, L, 3)
                    cnt += 1
        elif part == 3:
            for r in range(n):
                L[0], L[1], L[2] = -_var(A, m, n, X, a, a, i), -_var(A, m, n, Z, a, a, r), _var(A, m, n, C, i, r, a)
                p = _put(buf, p, L, 3)
                cnt += 1
    return p, cnt


def clauses(law, G, k, breaking=True):
    """Yield (bytes, number of clauses); the header needs the total, so `count` gives it first."""
    m = len(G)
    n = k * m
    A, one = _act(G, k)
    buf = np.empty(60 * n * n + 1000, dtype=np.uint8)
    for t in range(k):
        for i in range(n):
            row = ' '.join(str(_var(A, m, n, 0, t * m + one, i, v)) for v in range(n))
            yield (row + ' 0\n').encode(), 1
    for part in range(5):
        for t in range(k):
            for i in range(n):
                p, c = _block(buf, law, part, t, i, A, m, n, k, one)
                if c:
                    yield buf[:p].tobytes(), c
    if breaking:  # the square of (0, 1) lies in its own orbit, or is (1, 1) after renaming the orbits and base points
        a = one
        ok = [v for v in range(m)] + ([m + one] if k > 1 else [])
        yield (' '.join(str(_var(A, m, n, 0, a, a, v)) for v in ok) + ' 0\n').encode(), 1


def count(law, n, k):
    amo = k * n * (n * (n - 1) // 2)
    parts = {23357: 3 * k * n ** 3 + k * n * n, 17260: 2 * k * n ** 3 + 2 * k * n * n, 23337: 2 * k * n ** 3 + k * n * n}
    return k * n + amo + parts[law] + 1


# ---------------------------------------------------------------- loops (E20911)
# A finite model of E20911 is a loop Q with x . y = y \ x, and the law becomes J(u)*(J(u)*(z*u)) = z, where u*J(u) = e
# (notes/open24.py proves the normal form). G fixes e and acts freely on the other points, so |Q| = k |G| + 1.
# `power` = 2 is the law; `power` = 1 is J(u)*(z*u) = z, which abelian groups satisfy: the positive control.
@nb.njit(cache=True)
def _lv(A, m, n, base, a, b, c):
    """Variable of 'a*b = c' for a != e, or -1 (false), -2 (true) when e decides it. e is the last element."""
    e = n - 1
    if a == e:
        return -2 if b == c else -1
    if b == e:
        return -2 if a == c else -1
    if c == a or c == b:
        return -1
    t, g = a // m, a % m
    return base + (t * n + (e if b == e else A[g, b])) * n + (e if c == e else A[g, c]) + 1


@nb.njit(cache=True)
def _clause(buf, p, vs, sg, cnt):
    """Write a clause of signed literals over _lv values; returns (position, 1) or (position, 0) if it is always true."""
    L = np.empty(cnt, dtype=np.int64)
    j = 0
    for i in range(cnt):
        v = vs[i]
        if v == -2 or v == -1:
            if (v == -2) == (sg[i] > 0):
                return p, 0
            continue
        L[j] = v * sg[i]
        j += 1
    return _put(buf, p, L, j), 1


@nb.njit(cache=True)
def _loop_block(buf, part, t, i, A, m, n, k, one, power):
    a, e, p, cnt = t * m + one, n - 1, 0, 0
    S = k * n * n
    vs, sg = np.empty(n, dtype=np.int64), np.empty(n, dtype=np.int64)
    if part < 3:  # rows, symbols in rows, columns: exactly one
        for u in range(n):
            vs[u] = (_lv(A, m, n, 0, a, i, u) if part == 0 else _lv(A, m, n, 0, a, u, i) if part == 1
                     else _lv(A, m, n, 0, u, a, i))
            sg[u] = 1
        p, c = _clause(buf, p, vs, sg, n)
        cnt += c
        two, neg = np.empty(2, dtype=np.int64), np.full(2, -1, dtype=np.int64)
        for u in range(n):
            for w in range(u + 1, n):
                two[0], two[1] = vs[u], vs[w]
                p, c = _clause(buf, p, two, neg, 2)
                cnt += c
    elif part == 3 and power == 2:  # D(a, s, t): a*(a*s) = t, s = i
        for x in range(n):
            for y in range(n):
                vs[0], vs[1], vs[2] = _lv(A, m, n, 0, a, i, x), _lv(A, m, n, 0, a, x, y), S + (t * n + i) * n + y + 1
                sg[0], sg[1], sg[2] = -1, -1, 1
                p, c = _clause(buf, p, vs, sg, 3)
                cnt += c
    elif part == 4:  # u*a = e and D(a, t0, t2) give t2*u = t0; u = i
        for x in range(n):
            for y in range(n):
                vs[0] = _lv(A, m, n, 0, i, a, e)
                vs[1] = S + (t * n + x) * n + y + 1 if power == 2 else _lv(A, m, n, 0, a, x, y)
                vs[2] = _lv(A, m, n, 0, y, i, x)
                sg[0], sg[1], sg[2] = -1, -1, 1
                p, c = _clause(buf, p, vs, sg, 3)
                cnt += c
    return p, cnt


def loop_clauses(G, k, power=2):
    m = len(G)
    n = k * m + 1
    A, one = _act(G, k)
    buf = np.empty(60 * n * n + 1000, dtype=np.uint8)
    for part in range(5):
        for t in range(k):
            for i in range(n):
                p, c = _loop_block(buf, part, t, i, A, m, n, k, one, power)
                if c:
                    yield buf[:p].tobytes(), c


def loop_table(val, G, k):
    """The loop's table from the true variables, e last."""
    m = len(G)
    n = k * m + 1
    A, one = _act(G, k)
    M = np.full((n, n), -1, dtype=np.int32)
    for a in range(n):
        for b in range(n):
            for c in range(n):
                v = _lv(A, m, n, 0, a, b, c)
                if v == -2 or (v > 0 and val[v]):
                    M[a, b] = c
    return M


def loop_magma(M):
    """x . y = y \\ x: the one-operation table of E20911."""
    n = len(M)
    T = np.full((n, n), -1, dtype=np.int32)
    for y in range(n):
        for c in range(n):
            T[M[y, c], y] = c
    return T


# ---------------------------------------------------------------- solving
def holds(law, T):
    """Evaluate the law on every triple."""
    n = len(T)
    x, y, z = np.ogrid[:n, :n, :n]
    x, y, z = (np.broadcast_to(v, (n, n, n)) for v in (x, y, z))
    if law == 23357:
        r = T[T[T[y, x], y], T[x, T[y, z]]]
    elif law == 17260:
        r = T[T[y, x], T[z, T[x, T[z, z]]]]
    elif law == 23337:
        r = T[T[T[y, x], x], T[z, T[x, z]]]
    elif law == 20911:
        r = T[T[y, y], T[T[T[z, x], x], z]]
    return bool((r == x).all())


def solve(law, gname, k, secs, seed=0, solver='kissat', opts=()):
    G = group(gname)
    m, t0 = len(G), time.monotonic()
    loop, power = law in (20911, 1), 2 if law == 20911 else 1
    n = k * m + loop
    cmd = {'kissat': ['kissat', '-q', f'--time={secs}', f'--seed={seed}', *opts],
           'cadical': ['cadical', '-q', '-t', str(secs), f'--seed={seed}', *opts]}[solver]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    out = []
    th = threading.Thread(target=lambda: out.append(pr.stdout.read()))
    th.start()
    gen = loop_clauses(G, k, power) if loop else clauses(law, G, k)
    total, cnt = sum(c for _, c in loop_clauses(G, k, power)) if loop else count(law, n, k), 0
    try:
        pr.stdin.write(f'p cnf {4 * k * n * n} {total}\n'.encode())
        for b, c in gen:
            pr.stdin.write(b)
            cnt += c
        pr.stdin.close()
    except BrokenPipeError:
        pass
    th.join()
    code = pr.wait()
    r = {'law': law, 'group': gname, 'k': k, 'n': n, 'seed': seed, 'solver': solver, 'secs': round(time.monotonic() - t0, 1),
         'clauses': cnt, 'status': {10: 'model', 20: 'none'}.get(code, 'unknown')}
    assert cnt == total or code not in (10, 20), (cnt, total)
    if code == 10:
        A, one = _act(G, k)
        val = np.zeros(4 * k * n * n + 1, dtype=bool)
        for line in out[0].decode().splitlines():
            if line.startswith('v'):
                for w in line.split()[1:]:
                    if w[0] != '-':
                        val[int(w)] = True
        val[0] = False
        if loop:
            M = loop_table(val, G, k)
            T = loop_magma(M)
            r['loop'] = M.tolist()
        else:
            T = np.full((n, n), -1, dtype=np.int32)
            for a in range(n):
                for b in range(n):
                    for v in range(n):
                        if val[_var(A, m, n, 0, a, b, v)]:
                            T[a, b] = v
        r['ok'] = bool((T >= 0).all()) and (law == 1 or holds(law, T))
        r['table'] = T.tolist()
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=['one', 'run'])
    ap.add_argument('--law', type=int)
    ap.add_argument('--group')
    ap.add_argument('--k', type=int)
    ap.add_argument('--secs', type=int, default=600)
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--solver', default='kissat')
    ap.add_argument('--opts', default='')
    ap.add_argument('--plan')
    ap.add_argument('--out')
    ap.add_argument('--jobs', type=int, default=4)
    ap.add_argument('--wall', type=int, default=3600)
    a = ap.parse_args()
    if a.mode == 'one':
        r = solve(a.law, a.group, a.k, a.secs, a.seed, a.solver, a.opts.split())
        t = r.pop('table', None)
        r.pop('loop', None)
        print(json.dumps(r), flush=True)
        if t and a.out:
            json.dump({**r, 'table': t}, open(a.out, 'w'))
        return
    from concurrent.futures import ThreadPoolExecutor, as_completed
    key = lambda r: (r['law'], r['group'], r['k'], r.get('seed', 0), r.get('solver', 'kissat'))
    done = {key(json.loads(l)) for l in open(a.out)} if os.path.exists(a.out) else set()
    items = [json.loads(l) for l in open(a.plan)]
    t0 = time.monotonic()

    def job(it):
        if time.monotonic() - t0 > a.wall:
            return None
        cmd = [sys.executable, '-m', 'soup.orbits', 'one', '--law', str(it['law']), '--group', it['group'], '--k', str(it['k']),
               '--secs', str(it['secs']), '--seed', str(it.get('seed', 0)), '--solver', it.get('solver', 'kissat'),
               f'--opts={it.get("opts", "")}', '--out', f'{a.out}.{it["law"]}_{it["group"]}_{it["k"]}_{it.get("seed", 0)}.json']
        p = subprocess.run(cmd, capture_output=True, text=True)
        try:
            return json.loads(p.stdout.splitlines()[-1])
        except (IndexError, ValueError):
            return {**it, 'status': 'error', 'err': p.stderr[-300:]}
    with ThreadPoolExecutor(a.jobs) as ex, open(a.out, 'a') as f:
        for fu in as_completed([ex.submit(job, it) for it in items if key(it) not in done]):
            r = fu.result()
            if r:
                f.write(json.dumps(r) + '\n')
                f.flush()
                print(json.dumps(r), flush=True)


if __name__ == '__main__':
    main()
