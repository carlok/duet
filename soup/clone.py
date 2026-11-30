"""Reach (PREREGISTRATION.md, "Reach"): pure algebra on one finite algebra, a *member*. Post hoc; nothing here enters
the search.

A member is {'name', 'cls', 'n', 'ops': {symbol: (arity, table)}} with arity 0 (an int), 1 (shape (n,)) or 2 (shape
(n, n)). Binary operations are uint8 vectors of length n*n, entry a*n + b = t(a, b).

- clo2(M): the binary term operations of M, closed breadth-first by term depth, with parent pointers to rebuild a term.
  Fast paths: groups (words in x, y and their inverses) and commutative rings with 1 (the additive span of the monomial
  functions x^i y^j). The generic closure is capped; when the cap is hit, the last complete depth is kept.
- congruences and SI: every partition for n <= 8 (the code of notes/blind12_si_t1_t3.py), principal congruences above.
- invariants and the tier. Term operations preserve the subuniverses Sg(a, b), the internal isomorphisms between
  subuniverses (n <= 6; automorphisms up to n = 8) and the congruences. A member is
    P (weak) when every binary operation that preserves these is a term operation (primal, semi-primal and quasi-primal
    members, and members free up to their invariants), or by theorem (finite fields, MV chains);
    S (structured) when an operation preserving them lies outside the clone;
    U when the closure hit its cap, or the search for an outside operation ran out of time; U counts as weak.
"""
import itertools
import time

import numpy as np

_R1 = np.random.default_rng(20261130).integers(1, 2**63, size=1024, dtype=np.uint64) | np.uint64(1)


def _h1(T):
    """A 64-bit hash of each row of T (k x N, values < 256): sum of (v + 1) * r_i mod 2^64 with fixed random odd r_i.
    Rows are compared by this hash only; a collision among 2^17 rows has probability about 2^-30."""
    N = T.shape[1]
    with np.errstate(over='ignore'):
        return ((T.astype(np.uint64) + np.uint64(1)) * _R1[:N]).sum(axis=1, dtype=np.uint64)


def projections(n):
    X = np.repeat(np.arange(n, dtype=np.uint8), n)
    Y = np.tile(np.arange(n, dtype=np.uint8), n)
    return X, Y


def transpose(T, n):
    """t(y, x) for each row t(x, y)."""
    return T.reshape(-1, n, n).transpose(0, 2, 1).reshape(len(T), n * n)


# ---------------------------------------------------------------- closure

class Clo:
    """The closure: tables (k x n^2 uint8), parent[i] = ('x',) | ('y',) | (sym,) | (sym, i) | (sym, i, j) |
    ('word', ...) | ('mono', i, j) | ('a', i, j), depth[i], complete, depth_done."""
    def __init__(self, n):
        self.n = n; self.tables = []; self.parent = []; self.depth = []; self.complete = False; self.depth_done = 0
        self.method = 'generic'

    def array(self):
        return np.array(self.tables, np.uint8) if self.tables else np.zeros((0, self.n * self.n), np.uint8)


def _generic(M, cap, wall):
    """Semi-naive breadth-first closure by term depth: depth d applies every operation with at least one argument of
    depth d - 1. Rows are compared by _h1; when the cap or the wall time is reached inside a depth, that depth is
    dropped and the closure is marked incomplete (the rows of depth <= depth_done are complete)."""
    n = M['n']; N = n * n
    X, Y = projections(n)
    C = Clo(n)
    rows, hs = [], {}
    def add(row, par, d, h):
        if h in hs: return False
        hs[h] = len(rows); rows.append(row); C.parent.append(par); C.depth.append(d); return True
    base = [(X, ('x',)), (Y, ('y',))]
    base += [(np.full(N, int(tab), np.uint8), (s,)) for s, (ar, tab) in M['ops'].items() if ar == 0]
    for r, p in base: add(r, p, 0, int(_h1(r[None])[0]))
    un = [(s, np.asarray(tab, np.int64)) for s, (ar, tab) in M['ops'].items() if ar == 1]
    bi = [(s, np.asarray(tab, np.int64)) for s, (ar, tab) in M['ops'].items() if ar == 2]
    level = list(range(len(rows)))
    d = 0
    t0 = time.time()
    while level:
        d += 1
        start, old_end = len(rows), level[0]          # rows < old_end are of depth < d - 1
        Tk = np.array(rows, np.int64)
        known = np.sort(np.fromiter(hs.keys(), np.uint64, len(hs)))
        over = False
        def offer(R, pars):
            """Add the rows of R that are new; pars(j) gives row j's parent."""
            nonlocal over
            h = _h1(R)
            pos = np.minimum(np.searchsorted(known, h), len(known) - 1)
            new = np.flatnonzero(known[pos] != h)
            if not len(new): return
            _, first = np.unique(h[new], return_index=True)
            for j in new[np.sort(first)]:
                if len(rows) >= cap: over = True; return
                add(R[j].astype(np.uint8), pars(j), d, int(h[j]))
        for s, u in un:
            L = np.array(level)
            offer(u[Tk[L]], lambda j, s=s, L=L: (s, int(L[j])))
            if over: break
        if not over:
            for s, f in bi:
                for i in level:
                    if time.time() - t0 > wall: over = True; break
                    offer(f[Tk[i][None, :], Tk], lambda j, s=s, i=i: (s, i, int(j)))       # f(level, any)
                    if over: break
                    if old_end:
                        offer(f[Tk[:old_end], Tk[i][None, :]], lambda j, s=s, i=i: (s, int(j), i))   # f(older, level)
                    if over: break
                if over: break
        if over:
            # keep what this depth found (more terms to search), and close the prefix under transpose so that ordered
            # pairs over it still cover the relabellings
            C.complete = False; C.depth_done = d - 1
            C.tables = rows
            return _transpose_close(C)
        level = list(range(start, len(rows)))
        if not level: C.complete = True; C.depth_done = d - 1
    C.tables = rows
    return C


def _transpose_close(C):
    """Add t(y, x) for every row t(x, y) of an incomplete closure (parent ('swap', i))."""
    n = C.n
    T = np.array(C.tables, np.uint8)
    have = set(_h1(T).tolist())
    tr = transpose(T, n); ht = _h1(tr)
    for i in range(len(T)):
        h = int(ht[i])
        if h not in have:
            have.add(h); C.tables.append(tr[i]); C.parent.append(('swap', i)); C.depth.append(C.depth[i])
    return C


def _group(M, cap):
    """Words: the subgroup of G^(n^2) generated by X and Y; inverses come from i (or from the closure)."""
    n = M['n']; N = n * n
    m = np.asarray(M['ops']['m'][1], np.int64); inv = np.asarray(M['ops']['i'][1], np.int64)
    X, Y = projections(n)
    gens = [('x', X), ('y', Y), ('X', inv[X].astype(np.uint8)), ('Y', inv[Y].astype(np.uint8))]
    C = Clo(n); C.method = 'group words'
    seen = {}
    e = np.full(N, int(M['ops']['e'][1]), np.uint8)
    def add(row, par, d):
        b = row.tobytes()
        if b in seen: return None
        seen[b] = len(C.tables); C.tables.append(row); C.parent.append(par); C.depth.append(d); return len(C.tables) - 1
    add(e, ('e',), 0)
    level = [0]; d = 0
    while level:
        d += 1; new = []
        for i in level:
            for g, G in gens:
                r = m[C.tables[i].astype(np.int64), G.astype(np.int64)].astype(np.uint8)
                j = add(r, ('word', i, g), d)
                if j is not None: new.append(j)
                if len(C.tables) > cap:
                    C.complete = False; C.depth_done = d - 1; return _transpose_close(C)
        level = new
    C.complete = True; C.depth_done = d - 1
    return C


def _ring(M, cap):
    """Commutative ring with 1 (a, n, k, m, o): the additive span of the monomial functions x^i y^j (i, j >= 0)."""
    n = M['n']; N = n * n
    a = np.asarray(M['ops']['a'][1], np.int64); m = np.asarray(M['ops']['m'][1], np.int64)
    one = int(M['ops']['o'][1]); zero = int(M['ops']['k'][1])
    X, Y = projections(n)
    def powers(V):
        P = [np.full(N, one, np.int64)]; seen = {P[0].tobytes(): 0}
        while True:
            nxt = m[P[-1], V.astype(np.int64)]
            if nxt.tobytes() in seen: return P
            seen[nxt.tobytes()] = len(P); P.append(nxt)
    PX, PY = powers(X), powers(Y)
    mono, mpar = {}, []
    for i, p in enumerate(PX):
        for j, q in enumerate(PY):
            r = m[p, q].astype(np.uint8)
            if r.tobytes() not in mono: mono[r.tobytes()] = len(mpar); mpar.append((i, j, r))
    C = Clo(n); C.method = 'ring span'
    seen = {}
    def add(row, par, d):
        b = row.tobytes()
        if b in seen: return None
        seen[b] = len(C.tables); C.tables.append(row); C.parent.append(par); C.depth.append(d); return len(C.tables) - 1
    add(np.full(N, zero, np.uint8), ('k',), 0)
    gens = [(('mono', i, j), r) for i, j, r in mpar]
    level = [0]; d = 0
    while level:
        d += 1; new = []
        for i in level:
            for par, G in gens:
                r = a[C.tables[i].astype(np.int64), G.astype(np.int64)].astype(np.uint8)
                j = add(r, ('sum', i, par), d)
                if j is not None: new.append(j)
                if len(C.tables) > cap:
                    C.complete = False; C.depth_done = d - 1; return _transpose_close(C)
        level = new
    C.complete = True; C.depth_done = d - 1
    return C


def is_group(M):
    return set(M['ops']) == {'m', 'i', 'e'}


def is_comm_ring(M):
    if set(M['ops']) != {'a', 'n', 'k', 'm', 'o'}: return False
    m = np.asarray(M['ops']['m'][1]); return bool((m == m.T).all())


def clo2(M, cap=1 << 15, wall=1800):
    if is_group(M): return _group(M, 1 << 17)
    if is_comm_ring(M): return _ring(M, 1 << 17)
    return _generic(M, cap, wall)


def term(C, i):
    """The term of row i, in soup.interp's format ('x', 'y', (sym,), (sym, a), (sym, a, b))."""
    p = C.parent[i]
    if p[0] in ('x', 'y'): return p[0]
    if p[0] == 'swap':
        def sw(u):
            if u == 'x': return 'y'
            if u == 'y': return 'x'
            return u if len(u) == 1 else (u[0],) + tuple(sw(a) for a in u[1:])
        return sw(term(C, p[1]))
    if p[0] == 'word':
        base = term(C, p[1]); g = p[2]
        g = {'x': 'x', 'y': 'y', 'X': ('i', 'x'), 'Y': ('i', 'y')}[g]
        return g if base == ('e',) else ('m', base, g)
    if p[0] == 'sum':
        base = term(C, p[1]); _, a, b = p[2]
        mono = ('o',)
        for _ in range(a): mono = 'x' if mono == ('o',) else ('m', mono, 'x')
        for _ in range(b): mono = 'y' if mono == ('o',) else ('m', mono, 'y')
        return mono if base == ('k',) else ('a', base, mono)
    if len(p) == 1: return p
    return (p[0],) + tuple(term(C, j) for j in p[1:])


def evalterm(t, M):
    """A term's table (length n^2) on member M."""
    n = M['n']; X, Y = projections(n)
    def go(u):
        if u == 'x': return X.astype(np.int64)
        if u == 'y': return Y.astype(np.int64)
        ar, tab = M['ops'][u[0]]
        if ar == 0: return np.full(n * n, int(tab), np.int64)
        if ar == 1: return np.asarray(tab, np.int64)[go(u[1])]
        return np.asarray(tab, np.int64)[go(u[1]), go(u[2])]
    return go(t).astype(np.uint8)


def essbin_rows(T, n):
    """Rows that depend on both arguments."""
    R = T.reshape(-1, n, n)
    dx = (R != R[:, :1, :]).any(axis=(1, 2))       # varies with x
    dy = (R != R[:, :, :1]).any(axis=(1, 2))       # varies with y
    return dx & dy


# ---------------------------------------------------------------- congruences, SI (notes/blind12_si_t1_t3.py)

def partitions(n):
    def rec(i, blocks):
        if i == n: yield [list(b) for b in blocks]; return
        for b in blocks: b.append(i); yield from rec(i + 1, blocks); b.pop()
        blocks.append([i]); yield from rec(i + 1, blocks); blocks.pop()
    yield from rec(0, [])


def _ops_list(M):
    return [(ar, np.asarray(tab)) for ar, tab in M['ops'].values() if ar > 0]


def congruences(M):
    n = M['n']; ops = _ops_list(M)
    out = []
    for P in partitions(n):
        lab = [0] * n
        for k, b in enumerate(P):
            for e in b: lab[e] = k
        ok = True
        for ar, T in ops:
            if ar == 1:
                ok &= all(lab[T[a]] == lab[T[b]] for a in range(n) for b in range(n) if lab[a] == lab[b])
            else:
                ok &= all(lab[T[a][c]] == lab[T[b][d]] for a in range(n) for b in range(n) if lab[a] == lab[b]
                          for c in range(n) for d in range(n) if lab[c] == lab[d])
            if not ok: break
        if ok: out.append(tuple(lab))
    return out


def principal(M, a, b):
    """Cg(a, b) as a label tuple, by union-find under the basic translations."""
    n = M['n']; ops = _ops_list(M)
    par = list(range(n))
    def find(u):
        while par[u] != u: par[u] = par[par[u]]; u = par[u]
        return u
    todo = [(a, b)]
    while todo:
        u, v = todo.pop()
        ru, rv = find(u), find(v)
        if ru == rv: continue
        par[ru] = rv
        for ar, T in ops:
            if ar == 1: todo.append((int(T[u]), int(T[v])))
            else:
                for c in range(n):
                    todo.append((int(T[u][c]), int(T[v][c]))); todo.append((int(T[c][u]), int(T[c][v])))
    lab = [find(u) for u in range(n)]
    ren = {}; return tuple(ren.setdefault(l, len(ren)) for l in lab)


def si(M):
    """(number of congruences or None, SI): SI iff the meet of the nontrivial congruences is nontrivial, i.e. of the
    principal ones Cg(a, b), a != b."""
    n = M['n']
    if n <= 8:
        C = congruences(M)
        nontriv = [c for c in C if len(set(c)) < n]
        pairs = lambda c: {(x, y) for x in range(n) for y in range(n) if c[x] == c[y] and x != y}
        meet = set.intersection(*[pairs(c) for c in nontriv]) if nontriv else set()
        return len(C), bool(meet)
    Ps = {principal(M, a, b) for a in range(n) for b in range(a + 1, n)}
    pairs = lambda c: {(x, y) for x in range(n) for y in range(n) if c[x] == c[y] and x != y}
    meet = set.intersection(*[pairs(c) for c in Ps]) if Ps else set()
    return None, bool(meet)


# ---------------------------------------------------------------- invariants and the tier

def _close(M, S):
    """The subuniverse generated by the set S (with the constants)."""
    n = M['n']; S = set(S)
    for ar, tab in M['ops'].values():
        if ar == 0: S.add(int(tab))
    ops = _ops_list(M)
    grew = True
    while grew:
        grew = False
        for ar, T in ops:
            new = {int(T[a]) for a in S} if ar == 1 else {int(T[a][b]) for a in S for b in S}
            if not new <= S: S |= new; grew = True
    return frozenset(S)


def subuniverses(M):
    n = M['n']
    return sorted({_close(M, S) for r in range(0, n + 1) for S in itertools.combinations(range(n), r)}, key=len)


def _is_hom(M, phi, S):
    """phi: dict S -> A on a subuniverse S; is it a homomorphism of the subalgebra on S?"""
    p = np.full(M['n'], -1, np.int64)
    for a, b in phi.items(): p[a] = b
    S = np.array(sorted(S), np.int64)
    for ar, tab in M['ops'].values():
        T = np.asarray(tab, np.int64)
        if ar == 0:
            if p[int(T)] != int(T): return False
        elif ar == 1:
            if not (p[T[S]] == T[p[S]]).all(): return False
        else:
            if not (p[T[np.ix_(S, S)]] == T[np.ix_(p[S], p[S])]).all(): return False
    return True


def internal_isos(M, max_n=6, max_aut_n=8):
    """Isomorphisms between subuniverses (n <= max_n), else automorphisms only (n <= max_aut_n), else none."""
    n = M['n']; out = []
    if n <= max_n:
        subs = subuniverses(M)
        for S1 in subs:
            for S2 in subs:
                if len(S1) != len(S2) or not S1: continue
                L1 = sorted(S1)
                for img in itertools.permutations(sorted(S2)):
                    phi = dict(zip(L1, img))
                    if all(phi[a] == a for a in L1) and S1 == S2: continue          # identity
                    if _is_hom(M, phi, S1): out.append(phi)
    elif n <= max_aut_n:
        for p in itertools.permutations(range(n)):
            phi = dict(enumerate(p))
            if any(phi[a] != a for a in range(n)) and _is_hom(M, phi, range(n)): out.append(phi)
    return out


def pol2_outside(M, C, congs, isos, wall=120, seed=0):
    """Search the binary operations preserving Sg(a, b), the isomorphisms and the congruences for one outside the
    clone C (a set of row bytes). Returns ('S', table) when found, ('P', count) when the search finished with every
    such operation inside C (count = their number), ('U', count) when it ran out of time."""
    n = M['n']; N = n * n
    dom = [sorted(_close(M, {a, b})) for a in range(n) for b in range(n)]
    rng = np.random.default_rng(seed)
    order = sorted(range(N), key=lambda c: len(dom[c]))
    val = [-1] * N
    congs = [c for c in congs if len(set(c)) not in (1, n)]
    t0 = time.time()
    count = [0]
    def consistent(cell, v):
        a, b = divmod(cell, n)
        for lab in congs:
            for c2 in range(N):
                w = val[c2]
                if w < 0: continue
                a2, b2 = divmod(c2, n)
                if lab[a] == lab[a2] and lab[b] == lab[b2] and lab[v] != lab[w]: return False
        return True
    def assign(cell, v, trail):
        """Assign cell := v and everything the isomorphisms force; False on a clash."""
        stack = [(cell, v)]
        while stack:
            c, w = stack.pop()
            if val[c] >= 0:
                if val[c] != w: return False
                continue
            if w not in dom[c] or not consistent(c, w): return False
            val[c] = w; trail.append(c)
            a, b = divmod(c, n)
            for phi in isos:
                if a in phi and b in phi and w in phi:
                    stack.append((phi[a] * n + phi[b], phi[w]))
        return True
    found = [None]
    def rec(i):
        if time.time() - t0 > wall: raise TimeoutError
        while i < N and val[order[i]] >= 0: i += 1
        if i == N:
            count[0] += 1
            row = np.array(val, np.uint8)
            if row.tobytes() not in C: found[0] = row; return True
            return False
        cell = order[i]
        vs = list(dom[cell]); rng.shuffle(vs)
        for v in vs:
            trail = []
            if assign(cell, v, trail) and rec(i + 1): return True
            for c in trail: val[c] = -1
        return False
    try:
        if rec(0): return 'S', found[0]
        return 'P', count[0]
    except (TimeoutError, RecursionError):
        return 'U', count[0]


def tier(M, C, theorem=None, wall=120):
    """('P'|'S'|'U', why). theorem: a reason that makes the member P without a search (finite fields, MV chains)."""
    if theorem: return 'P', theorem
    if not C.complete: return 'U', f'closure capped at depth {C.depth_done} ({len(C.tables)} operations)'
    keys = {t.tobytes() for t in C.tables}
    n = M['n']
    congs = congruences(M) if n <= 8 else sorted({principal(M, a, b) for a in range(n) for b in range(a + 1, n)})
    isos = internal_isos(M)
    t, x = pol2_outside(M, keys, congs, isos, wall=wall)
    if t == 'S': return 'S', 'an invariant-preserving operation outside the clone'
    if t == 'P':
        assert x == len(keys), (M['name'], x, len(keys))     # every term operation preserves the invariants
        return 'P', f'every invariant-preserving binary operation is a term operation ({x})'
    return 'U', f'search for an outside operation ran out of time ({x} inside found)'
