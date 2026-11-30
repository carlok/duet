"""Blind12, SI check for t1-t3 (preregistered rule: the terms must be non-degenerate on a subdirectly irreducible
member of the named class). Rebuilt on 30 Nov 2026 from the tables in blind12_si_t1_t3.out, whose first run was inline
(29 Nov); this script reproduces that output exactly.

    podman run --rm -i -v "$PWD/work:/data:ro" soup:fn python3 - < notes/blind12_si_t1_t3.py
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

# t1: the 3-element pseudocomplemented semilattice 0 < a < 1 (0, 1, 2); m = min, c(0) = 2, c(else) = 0.
m = [[min(x, y) for y in R(3)] for x in R(3)]
c = [2, 0, 0]
report('t1, p-semilattice 3-chain', 't1', [[m[x][c[y]] for y in R(3)] for x in R(3)], m, 3, [(2, m), (1, c)])

# t2: the interior algebra of the Sierpinski space {p, q} with opens {}, {p}, {p, q}: subsets as bitmasks (1 = {p}),
# j = union, m = intersection, c = complement, i = interior. x # y = c(i(x)) v y, x * y = i(x # y).
j = [[x | y for y in R(4)] for x in R(4)]
mm = [[x & y for y in R(4)] for x in R(4)]
cc = [3 - x for x in R(4)]
ii = [0, 1, 0, 3]
hsh = [[j[cc[ii[x]]][y] for y in R(4)] for x in R(4)]
star = [[ii[hsh[x][y]] for y in R(4)] for x in R(4)]
report('t2, Sierpinski interior algebra', 't2', star, hsh, 4, [(2, j), (2, mm), (1, cc), (1, ii)])

# t3: the field F3; x # y = -(x+y), x * y = x + (x-y)^2.
add = [[(x + y) % 3 for y in R(3)] for x in R(3)]
mul = [[(x * y) % 3 for y in R(3)] for x in R(3)]
star = [[(x + (x - y) ** 2) % 3 for y in R(3)] for x in R(3)]
hsh = [[(-(x + y)) % 3 for y in R(3)] for x in R(3)]
report('t3, field F3', 't3', star, hsh, 3, [(2, add), (2, mul)])
