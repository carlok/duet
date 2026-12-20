"""Settle: the golden-ratio model of pair 2210249559, evaluated exactly from its formula (the Lean proof is separate).

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" soup:fn python3 - < notes/golden_model.py
On the integers: x·y = x - y, x∘y = x + y + b, with b = -floor(phi x) for y != 0 and b = -floor(phi x) - 1 for y = 0.
floor(phi n) = floor((n + sqrt(5 n^2)) / 2) is computed with integer square roots only.
"""
from itertools import product
from math import isqrt

from soup.pairs_gpu import deep
from soup.data import meta

TREES = meta['law_trees']


def fl(n):
    s = isqrt(5 * n * n)                       # floor(sqrt(5) |n|); sqrt(5 n^2) is irrational for n != 0
    return (n + s) // 2 if n >= 0 else (n - s - 1) // 2


f = lambda x, y: x - y
g = lambda x, y: x + y - fl(x) - (y == 0)


def ev(t, e): return e[t[1]] if t[0] == 'v' else (f if t[0] == 'f' else g)(ev(t[1], e), ev(t[2], e))


def vs(t): return {t[1]} if t[0] == 'v' else vs(t[1]) | vs(t[2])


def fails(i, r):
    L, R = TREES[i]; V = sorted(vs(L) | vs(R)); n = bad = 0; first = None
    for e in product(range(-r, r + 1), repeat=len(V)):
        n += 1; d = dict(zip(V, e))
        if ev(L, d) != ev(R, d): bad += 1; first = first or e
    return n, bad, first


its = [it for it in deep.items() if it['id'].startswith('2210249559:')]
for name in 'AB': print(name, its[0][name], '(tuples, failures, first):', fails(its[0][name], 60))
for it in its: print('goal', it['L'], fails(it['L'], 12))
