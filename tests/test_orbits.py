import numpy as np
import pytest

from soup import orbits as O


def random_table(G, k, rng):
    """A random operation that commutes with the action of G on k copies of itself."""
    m, n = len(G), k * len(G)
    A, one = O._act(G, k)
    rows = rng.integers(0, n, (k, n))
    T = np.empty((n, n), dtype=np.int32)
    for a in range(n):
        t, g = divmod(a, m)
        for b in range(n):
            s, h = divmod(int(rows[t, A[g, b]]), m)
            T[a, b] = s * m + G[g, h]
    return T


def helpers(law, T):
    n = len(T)
    X, Y, Z = (np.zeros((n, n, n), dtype=bool) for _ in range(3))
    for x in range(n):
        for y in range(n):
            if law == 23357:
                X[y, x, T[T[y, x], y]] = True
                Z[y, y, T[y, x]] = True
                Y[x, y, T[x, T[y]]] = True
            elif law == 17260:
                X[x, x, T[y, x]] = True
                Y[x, y, T[x, T[y, y]]] = True
                Z[x, x, T[y, T[x, T[y, y]]]] = True
            else:
                X[x, x, T[T[y, x], x]] = True
                Z[x, x, T[y, T[x, y]]] = True
    return X, Y, Z


def failing(law, T):
    """The final clauses a table must violate: (row data, left value, right value) with a wrong product."""
    n, bad = len(T), set()
    for x in range(n):
        for y in range(n):
            for z in range(n):
                if law == 23357:
                    l, r, tag = T[T[y, x], y], T[x, T[y, z]], (y, x)
                elif law == 17260:
                    l, r, tag = T[y, x], T[z, T[x, T[z, z]]], (x,)
                else:
                    l, r, tag = T[T[y, x], x], T[z, T[x, z]], (x,)
                if T[l, r] != x:
                    bad.add((*tag, int(l), int(r)))
    return bad


@pytest.mark.parametrize('law', sorted(set(O.LAWS) - {20911}))
@pytest.mark.parametrize('gname,k', [('c3', 2), ('d3', 1), ('c1', 5)])
def test_encoding(law, gname, k):
    G, rng = O.group(gname), np.random.default_rng(7)
    m, n = len(G), k * len(G)
    A, one = O._act(G, k)
    T = random_table(G, k, rng)
    val = np.zeros(4 * k * n * n + 1, dtype=bool)
    C = np.zeros((n, n, n), dtype=bool)
    C[np.arange(n)[:, None], np.arange(n)[None], T] = True
    for j, R in enumerate((C, *helpers(law, T))):
        for a, b, v in np.argwhere(R):
            val[O._var(A, m, n, j * k * n * n, a, b, v)] = True
    total = bad = 0
    for b, c in O.clauses(law, G, k, breaking=False):
        for line in b.decode().splitlines():
            lits = [int(w) for w in line.split()]
            assert lits.pop() == 0
            total += 1
            bad += not any(val[abs(l)] == (l > 0) for l in lits)
    assert total == O.count(law, n, k) - 1
    want = sum(1 for f in failing(law, T) if f[0] % m == one)  # one representative of each orbit
    assert bad == want > 0
    assert not O.holds(law, T)


def test_groups():
    for name, m in [('c6', 6), ('c2xc3', 6), ('d5', 10), ('f7.3', 21), ('q8', 8), ('a4', 12), ('sl23', 24), ('a5', 60)]:
        G = O.group(name)
        assert len(G) == m and all(len(set(r)) == m for r in G) and all(len(set(c)) == m for c in G.T)
        i, j, k = np.ogrid[:m, :m, :m]
        assert (G[G[i, j], k] == G[i, G[j, k]]).all()


def test_loops():
    """The control law J(u)*(z*u) = z has the abelian groups as models; its tables are loops and pass the law."""
    r = O.solve(1, 'c7', 1, 60)
    M = np.array(r['loop'])
    n, e = 8, 7
    assert r['status'] == 'model' and sorted(M[e]) == list(range(n)) and (M[:, e] == np.arange(n)).all()
    J = [int(np.argwhere(M[u] == e)[0, 0]) for u in range(n)]
    assert all(M[J[u], M[z, u]] == z for u in range(n) for z in range(n))
    assert all(len(set(M[x])) == n == len(set(M[:, x])) for x in range(n))
    for g, k in [('c1', 4), ('c2', 3), ('c5', 1)]:
        assert O.solve(20911, g, k, 60)['status'] == 'none'


def test_loop_law():
    """The clauses of the law fail exactly where J(u)*(J(u)*(z*u)) = z fails: checked on the group Z_5 (every cell)."""
    n = 5
    M = np.array([[(a + b) % n for b in range(n)] for a in range(n)])
    P = np.array([1, 2, 3, 4, 0])  # e = 0 becomes the last element
    Q = np.empty_like(M)
    for a in range(n):
        for b in range(n):
            Q[a, b] = list(P).index(M[P[a], P[b]])
    G = O.group('c1')
    A, one = O._act(G, 4)
    val = np.zeros(2 * 4 * n * n + 1, dtype=bool)
    for a in range(4):
        for b in range(n):
            v = O._lv(A, 1, n, 0, a, b, Q[a, b])
            if v > 0:
                val[v] = True
            val[4 * n * n + (a * n + b) * n + Q[a, Q[a, b]] + 1] = True
    bad = 0
    for b, _ in O.loop_clauses(G, 4):
        for line in b.decode().splitlines():
            bad += not any(val[abs(l)] == (l > 0) for l in map(int, line.split()[:-1]))
    J = [int(np.argwhere(Q[u] == n - 1)[0, 0]) for u in range(n)]
    want = sum(Q[J[u], Q[J[u], Q[z, u]]] != z for u in range(n - 1) for z in range(n))
    assert bad == want > 0
    assert not O.holds(20911, O.loop_magma(Q))
