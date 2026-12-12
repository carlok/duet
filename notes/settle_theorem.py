"""Settling groupoids (12 Dec 2026): S, W10, W01 is the same as "one sweep settles every graph". For notes/settle.md.

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" soup:fn \
        python3 - < notes/settle_theorem.py > notes/settle_theorem.out

Part 1, brute force: every groupoid on 2 and 3 elements. A sweep visits each edge of a graph once, in some order, and
replaces the two end states (x, y) by (y∘x, x∘y). It settles the graph if a second visit to any edge changes nothing.
Part 2: the models of 1d0a5211 on 2-4 elements that also satisfy W01. Part 3 (z3, nonlinear): the step c on the reals,
with c a variable. The ordered-group model is in notes/settle_lgroup.py.
"""
import itertools

import numpy as np
import z3

from soup.named import law_index
from soup.profile import all_models


def three(g):
    n = len(g); i = np.arange(n); x, y = np.meshgrid(i, i, indexing='ij'); a, b = g[x, y], g[y, x]
    za, zb = g[:, a], g[:, b]
    return bool((g[a, b] == b).all()), bool((g[za, b[None]] == b[None]).all()), bool((g[a[None], zb] == zb).all())


def settles(g, edges, order, states):
    s = [c.copy() for c in states]
    for k in order:
        u, v = edges[k]; s[u], s[v] = g[s[v], s[u]], g[s[u], s[v]]
    return all((g[s[v], s[u]] == s[u]).all() and (g[s[u], s[v]] == s[v]).all() for u, v in edges)


GRAPHS = {'path on 3': [(0, 1), (1, 2)], 'triangle': [(0, 1), (1, 2), (0, 2)], 'star on 4': [(0, 1), (0, 2), (0, 3)],
          'path on 4': [(0, 1), (1, 2), (2, 3)], 'square': [(0, 1), (1, 2), (2, 3), (0, 3)],
          'K4': list(itertools.combinations(range(4), 2))}
print('Part 1')
for n in (2, 3):
    tot = sett = path = agree = 0; D = []
    st3 = [np.array(c) for c in zip(*itertools.product(range(n), repeat=3))]
    for t in itertools.product(range(n), repeat=n * n):
        g = np.array(t).reshape(n, n); tot += 1
        d = all(three(g))
        p = all(settles(g, GRAPHS['path on 3'], o, st3) for o in ((0, 1), (1, 0)))
        sett += d; path += p; agree += d == p
        if d: D.append(g)
    print(f'  {n} elements: {tot} groupoids, {sett} satisfy S, W10, W01; {path} settle the path on 3 vertices; same verdict in {agree}')
    st4 = [np.array(c) for c in zip(*itertools.product(range(n), repeat=4))]
    for name, ed in GRAPHS.items():
        m = 1 + max(max(q) for q in ed); st = st3 if m == 3 else st4
        bad = sum(not settles(g, ed, o, st) for g in D for o in itertools.permutations(range(len(ed)))) if len(ed) < 6 or n == 2 else \
            sum(not settles(g, ed, o, st) for g in D for o in itertools.islice(itertools.permutations(range(6)), 0, 720, 7))
        print(f'    {name}: (groupoid, order) pairs that do not settle in one sweep: {bad}')

print('Part 2')
T1 = [law_index('x·(x∘y) = y∘x'), law_index('(x∘(y·z))∘z = z')]
for n in (2, 3, 4):
    ms, comp, _ = all_models(sorted(T1), n, cap=200000, secs=600)
    w = [three(np.array(G)) for _, F, G in ms]
    both = [(F, G) for (_, F, G), q in zip(ms, w) if q[2]]
    nt = [(F, G) for F, G in both if not (np.array(G) == np.arange(n)[None]).all()]
    print(f'  {n} elements: {len(ms)} models up to isomorphism (complete: {comp}); S {sum(q[0] for q in w)}, W10 {sum(q[1] for q in w)}, '
          f'W01 {len(both)}, of those with x∘y ≠ y somewhere {len(nt)}' + (f'; first: ·={np.array(nt[0][0]).tolist()} ∘={np.array(nt[0][1]).tolist()}' if nt else ''), flush=True)

print('Part 3')
x, y, z, w, c, d = z3.Reals('x y z w c d')
df = lambda a, b: z3.If(a + b < 0, -a - b, z3.RealVal(0))
G = lambda a, b: b + c * df(a, b)
F = lambda a, b: a + d * df(a, b)
def ask(nm, rng, neq):
    s = z3.Solver(); s.set('timeout', 120000); s.add(*rng, neq); print(f'  {nm}: {({"unsat": "holds", "sat": "FAILS"}).get(str(s.check()), "unknown")}', flush=True)
R = [c >= z3.Q(1, 2), c < 1, d * (1 - c) == c]
ask('A for every c in [1/2, 1)', R, F(x, G(x, y)) != G(y, x))
ask('B for every c in [1/2, 1)', R, G(G(x, F(y, z)), z) != z)
ask('B for some c in (0, 1/2)', [c > 0, c < z3.Q(1, 2), d * (1 - c) == c], G(G(x, F(y, z)), z) != z)

