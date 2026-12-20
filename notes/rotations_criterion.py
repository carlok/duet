"""Rotations: the path criterion (lean/Duet/Rotation.lean, `criterion`) against the census's prover outcomes.

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" soup:fn \
        python3 - < notes/rotations_criterion.py
Written separately from the theory agent's own scripts. W = the letters (operation, side) on the path of law i to its lone
variable. W is simple if (i) no proper nonempty prefix is a suffix, (ii) for the same operation met on opposite sides at
places i and j, neither of the prefixes before them is a suffix of the other. Then law i implies no law with a different,
nonempty path word at most as long as W, so none of its rotations.
"""
import itertools
import json
from collections import Counter

from soup.paths import data
from soup.rotations import TREES, occ, word


def path(i):
    for s, y in (TREES[i], TREES[i][::-1]):
        if y[0] == 'v' and s[0] != 'v' and occ(s, y[1]) == 1: return tuple((op, k) for op, k, _ in word(s, y[1]))


def simple(W):
    n = len(W)
    if any(W[:k] == W[n - k:] for k in range(1, n)): return False
    suf = lambda a, b: len(a) <= len(b) and b[len(b) - len(a):] == a
    return not any(W[i][0] == W[j][0] and W[i][1] != W[j][1] and (suf(W[:i], W[:j]) or suf(W[:j], W[:i]))
                   for i in range(n) for j in range(n))


rows = [json.loads(l) for l in open(data('check/rotations.jsonl'))]
tab, wt = Counter(), Counter()
for r in rows:
    V, W = path(r['j']), path(r['i'])
    hit = simple(W) and V != W
    assert len(V) == len(W)
    tab[r['outcome'], hit] += 1; wt[r['outcome'], hit] += r['weight']
print('pairs up to relabelling:', len(rows))
for o in ('proved', 'finite_only', 'saturated', 'open'):
    print(f'{o:12s} refuted by the criterion {tab[o, True]:5d}   not {tab[o, False]:5d}   (weighted {wt[o, True]}, {wt[o, False]})')
L = [('f', 1), ('f', 2), ('g', 1), ('g', 2)]
print('simple words of length 2, 3, 4:', [sum(simple(w) for w in itertools.product(L, repeat=k)) for k in (2, 3, 4)], 'of 16, 64, 256')
shaped = [p for p in map(path, range(len(TREES))) if p]
print('laws with a lone variable:', len(shaped), '; path of length >= 2 and simple:', sum(len(p) > 1 and simple(p) for p in shaped),
      '; path of length >= 2:', sum(len(p) > 1 for p in shaped))
