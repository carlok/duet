"""Blind12, SI check for t11-t12 (preregistered rule: the terms must be non-degenerate on a subdirectly irreducible
member of the named class). Same congruence code as blind12_si_t1-t3.out (t10 is not identified, so it has no SI check). Non-Boolean members are chosen where the
class has them, so that the witness is not the 2-element Boolean algebra.

    podman run --rm -i -v "$PWD/work:/data:ro" soup:fn python3 - < notes/blind12_si_t10_t12.py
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

# t11: the ring Z/4Z; x * y = x + (x+y)(x+x^2), x # y = x + (x+y)(y+y^2). Z/4Z is SI (ideals 0 < 2Z/4Z < Z/4Z).
n = 4
add = [[(x + y) % 4 for y in R(n)] for x in R(n)]
mul = [[(x * y) % 4 for y in R(n)] for x in R(n)]
star = [[(x + (x + y) * (x + x * x)) % 4 for y in R(n)] for x in R(n)]
hsh = [[(x + (x + y) * (y + y * y)) % 4 for y in R(n)] for x in R(n)]
report('t11, ring Z/4Z', 't11', star, hsh, n, [(2, add), (2, mul)])

# t12: totally symmetric quasigroups (x*y = y*x, x*(x*y) = y); x * y = m(x,y), x # y = x((yy)((xy)(xy))).
# The study's non-medial order-6 example first (its notes.md); then every labelled TSQ of order 6 and 7, counting the
# ones that are SI with non-degenerate terms (the terms are the identity on medial TSQs, so the witness must be
# non-medial).
def hterm(m, n):
    return [[m[x][m[m[y][y]][m[m[x][y]][m[x][y]]]] for y in R(n)] for x in R(n)]

ex6 = [[0,1,3,2,5,4],[1,0,4,5,2,3],[3,4,2,0,1,5],[2,5,0,4,3,1],[5,2,1,3,4,0],[4,3,5,1,0,2]]
assert all(ex6[x][y] == ex6[y][x] and ex6[x][ex6[x][y]] == y for x in R(6) for y in R(6))
report('t12, the study\'s order-6 TSQ', 't12', ex6, hterm(ex6, 6), 6, [(2, ex6)])


def tsqs(n):
    m = [[-1] * n for _ in R(n)]
    cells = [(x, y) for x in R(n) for y in R(x, n)]
    def put(x, y, z):
        trip = {(x, y, z), (y, x, z), (x, z, y), (z, x, y), (y, z, x), (z, y, x)}
        for a, b, c in trip:
            if m[a][b] not in (-1, c): return None
        done = [(a, b) for a, b, c in trip if m[a][b] == -1]
        for a, b, c in trip: m[a][b] = c
        return done
    def rec(k):
        while k < len(cells) and m[cells[k][0]][cells[k][1]] != -1: k += 1
        if k == len(cells): yield [r[:] for r in m]; return
        x, y = cells[k]
        for z in R(n):
            if any(m[x][w] == z for w in R(n)) or any(m[w][y] == z for w in R(n)): continue
            d = put(x, y, z)
            if d is None: continue
            if all(len(set(v for v in m[r] if v >= 0)) == sum(v >= 0 for v in m[r]) for r in R(n)):
                yield from rec(k + 1)
            for a, b in d: m[a][b] = -1
    yield from rec(0)


for n in (6, 7):
    tot = good = 0; first = None
    for m in tsqs(n):
        tot += 1
        h = hterm(m, n)
        if not is_nondeg(np.array(m, np.int8), np.array(h, np.int8), n): continue
        if si(n, [(2, m)])[1]:
            good += 1; first = first or m
    print(f'order {n}: {tot} labelled TSQs, {good} SI with non-degenerate terms')
    if first: report(f't12, first SI TSQ of order {n}', 't12', first, hterm(first, n), n, [(2, first)])
