"""Survivors, post hoc (6 Dec 2026): the model descriptions of notes/survivors.md against Mace4, as sets of labelled
models. Mace4 gives every model up to isomorphism (soup.profile.all_models); each is expanded to its orbit.

    podman run --rm -i -e PYTHONPATH=/app -e NMAX=4 -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" soup:fn \
        python3 - < notes/survivors_counts.py > notes/survivors_counts.out

1. 1d0a5211: for a fixed ∘, the admissible · are a product over cells. Cell (y, z) is forced to u∘y when z = y∘u, and
   free in G_z = {p : (x∘p)∘z = z for all x} otherwise. Also: is r(x,y) = (x∘y, y∘x) a Yang-Baxter map, and a few
   shape counts.
2. 6c18738a: a 2-semilattice (I, ∘), clones N with e: N -> I, and a free common upper bound for each pair of clones.
3. 48c8f156: every column of · an involution, squares right identities, R_{x(yx)} = R_y; rows of ∘ at squares
   forced, the others free among the twins of y·z.
"""
import itertools
import json
import os
from collections import Counter, defaultdict

from soup.named import law_index
from soup.profile import all_models

NMAX = int(os.environ.get('NMAX', '4'))
hits = {h['key'][:8]: h['T'] for h in json.load(open('/data/check/det_scan_hits.json'))}
T1 = [law_index('x · (x ∘ y) = y ∘ x'), law_index('(x ∘ (y · z)) ∘ z = z')]
T6, T4 = hits['6c18738a'], hits['48c8f156']


def tables(m):
    n, F, G = m
    return n, tuple(tuple(int(v) for v in r) for r in F), tuple(tuple(int(v) for v in r) for r in G)


def orbit(n, F, G):
    out = set()
    for p in itertools.permutations(range(n)):
        F2 = [[0] * n for _ in range(n)]; G2 = [[0] * n for _ in range(n)]
        for x in range(n):
            for y in range(n):
                F2[p[x]][p[y]] = p[F[x][y]]; G2[p[x]][p[y]] = p[G[x][y]]
        out.add((tuple(map(tuple, F2)), tuple(map(tuple, G2))))
    return out


def labelled(T, n, cap=60000, secs=900):
    ms, complete, err = all_models(T, n, cap, secs)
    reps = [tables(m) for m in ms]
    L = set()
    for nn, F, G in reps: L |= orbit(nn, F, G)
    return L, reps, complete


# ---------------------------------------------------------------- 1. 1d0a5211
def predict1(G, n):
    Gz = [[p for p in range(n) if all(G[G[x][p]][z] == z for x in range(n))] for z in range(n)]
    forced = {}
    for y in range(n):
        for u in range(n):
            if forced.setdefault((y, G[y][u]), G[u][y]) != G[u][y]: return 0, 0      # the transpose is not a function
    if any(v not in Gz[z] for (y, z), v in forced.items()): return 0, 0
    cnt, free = 1, 0
    for y in range(n):
        for z in range(n):
            if (y, z) not in forced: cnt *= len(Gz[z]); free += 1
    return cnt, free


def ybe(n, r):
    for x, y, z in itertools.product(range(n), repeat=3):
        a, b = r(x, y); b2, c = r(b, z); a2, b3 = r(a, b2)
        lhs = (a2, b3, c)
        b, c = r(y, z); a, b2 = r(x, b); b3, c2 = r(b2, c)
        if lhs != (a, b3, c2): return False
    return True


print('1. 1d0a5211: x·(x∘y) = y∘x, (x∘(y·z))∘z = z')
for n in range(2, NMAX + 1):
    L, reps, complete = labelled(T1, n)
    byG = defaultdict(set)
    for F, G in L: byG[G].add(F)
    bad = sum(len(Fs) != predict1(G, n)[0] for G, Fs in byG.items())
    line = (f'  n={n}: {len(reps)} models up to isomorphism (complete: {complete}), {len(L)} labelled, '
            f'{len(byG)} distinct ∘; bases where the count of · differs from the product: {bad}')
    if n <= 3:
        tot = nb = 0
        for flat in itertools.product(range(n), repeat=n * n):
            G = tuple(tuple(flat[i * n:(i + 1) * n]) for i in range(n))
            c, _ = predict1(G, n)
            if c: nb += 1; tot += c
        line += f'; every ∘ table tried: {nb} admit a ·, {tot} models predicted'
    print(line)
    fc = Counter(predict1(G, n)[1] for G in byG)
    print('    free cells per ∘:', dict(sorted(fc.items())))
    st = Counter()
    for nn, F, G in reps:
        st['r(x,y) = (x∘y, y∘x) is a Yang-Baxter map'] += ybe(n, lambda x, y: (G[x][y], G[y][x]))
        st['r(x,y) = (y∘x, x∘y) is a Yang-Baxter map'] += ybe(n, lambda x, y: (G[y][x], G[x][y]))
        st['some z with x∘z = z for all x'] += any(all(G[x][z] == z for x in range(n)) for z in range(n))
        st['some y with y∘u = u for all u'] += any(all(G[y][u] == u for u in range(n)) for y in range(n))
        st['every row of ∘ a permutation'] += all(len(set(G[y])) == n for y in range(n))
        st['every column of · a permutation'] += all(len({F[x][z] for x in range(n)}) == n for z in range(n))
        st['∘ is the second projection'] += all(G[x][y] == y for x in range(n) for y in range(n))
    for k, v in st.items(): print(f'    {k}: {v} of {len(reps)}')


# ---------------------------------------------------------------- 2. 6c18738a
def predict6(n):
    S = range(n); out = set()
    for k in range(1, n + 1):
        for I in itertools.combinations(S, k):
            Iset = set(I); N = [x for x in S if x not in Iset]
            pairs = [(a, b) for i, a in enumerate(I) for b in I[i + 1:]]
            for vals in itertools.product(I, repeat=len(pairs)):
                op = {(a, a): a for a in I}
                for (a, b), v in zip(pairs, vals): op[(a, b)] = v; op[(b, a)] = v
                if any(op[(a, op[(a, b)])] != op[(a, b)] for a in I for b in I): continue   # x(xy) = xy
                for es in itertools.product(I, repeat=len(N)):
                    e = {z: z for z in I}; e.update(zip(N, es))
                    npairs = [(x, y) for i, x in enumerate(N) for y in N[i:]]
                    U = [[w for w in I if op[(e[x], w)] == w and op[(e[y], w)] == w] for x, y in npairs]
                    F = tuple(tuple(op[(e[x], e[y])] for y in S) for x in S)
                    for ch in itertools.product(*U):
                        G = [list(r) for r in F]
                        for (x, y), w in zip(npairs, ch): G[x][y] = w; G[y][x] = w
                        out.add((F, tuple(map(tuple, G))))
    return out


print('\n2. 6c18738a: x·y = y·x, x∘y = y∘x, x·(y∘x) = y∘x, x·y = (y·y)∘x')
for n in range(2, NMAX + 1):
    L, reps, complete = labelled(T6, n)
    P = predict6(n)
    print(f'  n={n}: {len(reps)} models up to isomorphism (complete: {complete}), {len(L)} labelled; '
          f'the description gives {len(P)}; same set: {P == L}; '
          f'non-degenerate (· ≠ ∘): {sum(F != G for F, G in L)}')


# ---------------------------------------------------------------- 3. 48c8f156
def predict4(n):
    S = range(n); out = set()
    invs = [p for p in itertools.permutations(S) if all(p[p[i]] == i for i in S)]
    for cols in itertools.product(invs, repeat=n):                 # cols[y][x] = x·y, so (x·y)·y = x
        F = tuple(tuple(cols[y][x] for y in S) for x in S)
        if any(F[x][F[y][y]] != x for x in S for y in S): continue                    # x·(y·y) = x
        if any(cols[F[x][F[y][x]]] != cols[y] for x in S for y in S): continue        # R_{x(yx)} = R_y
        sq, ok = {}, True
        for x in S:
            row = tuple(F[x][F[y][x]] for y in S)
            if sq.setdefault(F[x][x], row) != row: ok = False; break
        if not ok: continue
        rows = []
        for z in S:
            if z in sq: rows.append([sq[z]])
            else: rows.append(list(itertools.product(*[[w for w in S if cols[w] == cols[F[y][z]]] for y in S])))
        for G in itertools.product(*rows): out.add((F, tuple(G)))
    return out


print('\n3. 48c8f156: x·(y·y) = x, (x·(y·z))·(z∘y) = x, ((x·x)∘y)·(y·x) = x')
for n in range(2, min(NMAX, 5) + 1):
    L, reps, complete = labelled(T4, n)
    P = predict4(n)
    print(f'  n={n}: {len(reps)} models up to isomorphism (complete: {complete}), {len(L)} labelled; '
          f'the description gives {len(P)}; same set: {P == L}; '
          f'non-degenerate (· ≠ ∘ and · ≠ ∘ reversed): '
          f'{sum(F != G and any(F[x][y] != G[y][x] for x in range(n) for y in range(n)) for F, G in L)}')
