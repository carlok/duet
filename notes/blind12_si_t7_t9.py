"""Blind12, SI check for t7-t9 (preregistered rule: the terms must be non-degenerate on a subdirectly irreducible
member of the named class). Same congruence code as blind12_si_t1-t3.out. Non-Boolean members are chosen where the
class has them, so that the witness is not the 2-element Boolean algebra.

    podman run --rm -i -v "$PWD/work:/data:ro" soup:fn python3 - < notes/blind12_si_t7_t9.py
"""
import itertools
import json
import numpy as np
from soup.core import law_vector, is_nondeg

st = json.load(open('/data/check/blind12_set.json'))['studies']


def partitions(n):
    def rec(i, blocks):
        if i == n: yield [list(b) for b in blocks]; return
        for b in blocks: b.append(i); yield from rec(i + 1, blocks); b.pop()
        blocks.append([i]); yield from rec(i + 1, blocks); blocks.pop()
    yield from rec(0, [])


def congruences(n, ops):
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


def si(n, ops):
    C = congruences(n, ops)
    nontriv = [c for c in C if len(set(c)) < n]
    pairs = lambda c: {(a, b) for a in range(n) for b in range(n) if c[a] == c[b] and a != b}
    meet = set.intersection(*[pairs(c) for c in nontriv]) if nontriv else set()
    return len(C), bool(meet)


def report(name, s, F, G, n, ops):
    v = np.asarray(law_vector(np.array(F, np.int8), np.array(G, np.int8), n))
    v = np.unpackbits(v).astype(bool) if v.dtype == np.uint8 else v.astype(bool)
    ncong, is_si = si(n, ops)
    print(f'{name} ({s}, {st[s]["key"][:8]}): laws hold {[bool(v[i]) for i in st[s]["shown"]]}; '
          f'non-degenerate {bool(is_nondeg(np.array(F, np.int8), np.array(G, np.int8), n))}; '
          f'congruences {ncong}, subdirectly irreducible {is_si}')
    print('   * =', F, ' # =', G)


R = range

# t7: the ortholattice MO2 (non-distributive, not Boolean): 0 < a, a', b, b' < 1, as 0, 1..4, 5.
# Order: 0 below everything, 5 above everything, the four atoms pairwise incomparable.
n = 6
leq = lambda x, y: x == y or x == 0 or y == 5
J = [[min((z for z in R(n) if leq(x, z) and leq(y, z)), key=lambda z: sum(leq(z, w) for w in R(n)) * -1) for y in R(n)]
     for x in R(n)]
# least upper bound: the z above both with the most elements above it... simpler explicitly:
J = [[x if x == y else (y if x == 0 else x if y == 0 else 5) for y in R(n)] for x in R(n)]
M = [[x if x == y else (y if x == 5 else x if y == 5 else 0) for y in R(n)] for x in R(n)]
C = [5, 2, 1, 4, 3, 0]                                  # a <-> a', b <-> b'
assert all(J[x][C[x]] == 5 and M[x][C[x]] == 0 and C[C[x]] == x for x in R(n))
assert all(C[J[x][y]] == M[C[x]][C[y]] for x in R(n) for y in R(n))
star = [[M[x][C[y]] for y in R(n)] for x in R(n)]       # x * y = x ∧ y'
hsh = [[M[x][y] for y in R(n)] for x in R(n)]           # x # y = x ∧ y
report('t7, ortholattice MO2', 't7', star, hsh, n, [(2, J), (2, M), (1, C)])

# t8: the symmetric group S3; x # y = [x, y^2] = x y^2 x^-1 y^-2, x * y = (xy)^2 ((yx)^2)^-1.
P = list(itertools.permutations(range(3)))
idx = {p: k for k, p in enumerate(P)}
mul = [[idx[tuple(a[b[i]] for i in R(3))] for b in P] for a in P]
inv = [idx[tuple(sorted(R(3), key=lambda i: a[i]))] for a in P]
e = idx[(0, 1, 2)]
assert all(mul[k][inv[k]] == e for k in R(6))
sq = lambda a: mul[a][a]
hsh = [[mul[mul[mul[x][sq(y)]][inv[x]]][inv[sq(y)]] for y in R(6)] for x in R(6)]
star = [[mul[sq(mul[x][y])][inv[sq(mul[y][x])]] for y in R(6)] for x in R(6)]
report('t8, symmetric group S3', 't8', star, hsh, 6, [(2, mul), (1, inv)])

# t9: the 3-element Heyting chain 0 < a < 1 (0, 1, 2): x -> y = 1 if x <= y else y; ~x = x -> 0.
imp = [[2 if x <= y else y for y in R(3)] for x in R(3)]
neg = [imp[x][0] for x in R(3)]
m3 = [[min(x, y) for y in R(3)] for x in R(3)]
j3 = [[max(x, y) for y in R(3)] for x in R(3)]
star = [[imp[x][y] for y in R(3)] for x in R(3)]                   # x * y = x -> y
hsh = [[imp[neg[neg[x]]][y] for y in R(3)] for x in R(3)]          # x # y = ~~x -> y
report('t9, Heyting 3-chain', 't9', star, hsh, 3, [(2, m3), (2, j3), (2, imp)])
