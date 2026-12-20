"""Rotations: a lower bound over two-law theories, resting on lean/Duet/RotationSets.lean (`simple_with_others`).

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" soup:fn python3 - < notes/rotations_pairs.py
Written separately from the theory agent's count. Counted: unordered pairs {A, B} of the 71,369 laws such that a proper
rotation of A follows in every finite model and fails in an infinite model of {A, B}.
  same path   A and B have the same simple path word W of length >= 2
  unary       A's path word W is simple, of length >= 2, and uses each operation from one side only; B has no path word
              and holds in the unary algebra x*y = letter.(argument on that side) on words modulo W = 1
"""
from collections import Counter

from soup.rotations import TREES, path, simple

P = [path(i) for i in range(len(TREES))]
n = Counter(p for p in P if p)
W = [w for w in n if len(w) > 1 and simple(w)]
same = sum(n[w] * (n[w] - 1) // 2 for w in W)


def spine(t, side):
    w = []
    while t[0] != 'v': w.append((t[0], side[t[0]])); t = t[side[t[0]]]
    return tuple(w), t[1]


def reduce(w, rel):
    out = []
    for a in w:
        out.append(a)
        if tuple(out[-len(rel):]) == rel: del out[-len(rel):]
    return out


B = [i for i, p in enumerate(P) if p is None]
one_sided, unary = 0, 0
for w in W:
    used = dict(w)
    if len(set(w)) != len(used): continue
    one_sided += 1
    sides = [{**{o: s for o in 'fg'}, **used} for s in (1, 2)]
    good = 0
    for i in B:
        for side in sides:
            (u, x), (v, y) = spine(TREES[i][0], side), spine(TREES[i][1], side)
            if x == y and reduce(u, w) == reduce(v, w): good += 1; break
    unary += n[w] * good
N = len(TREES) * (len(TREES) - 1) // 2
print('simple path words of length >= 2:', len(W), '; one-sided among them:', one_sided, '; laws without a path word:', len(B))
print(f'same path: {same:,} ; unary: {unary:,} ; together {same + unary:,} of {N:,} pairs = {100 * (same + unary) / N:.3f}%')

# How much of this is thin? If A (or {A, B}) has no finite model with 2 or more elements, "true in every finite model" says little.
# Every probe has 2 to 6 elements, so one probe in common proves that there is such a model. No probe proves nothing.
import json                                                                                   # noqa: E402

import numpy as np                                                                            # noqa: E402

from soup.paths import data                                                                   # noqa: E402

M = np.load(data('M_law_major.npy'), mmap_mode='r')
assert M.shape[0] == len(TREES)
rows = [json.loads(l) for l in open(data('check/rotations.jsonl'))]
some = {i: bool(np.any(M[i])) for r in rows for i in (r['i'],)}
for o in ('finite_only', 'proved', 'open', 'saturated'):
    R = [r for r in rows if r['outcome'] == o]
    k = [r for r in R if some[r['i']]]
    print(f"{o:12s} {len(R)} rotation pairs, {len(k)} whose law has a finite model with 2+ elements among the probes "
          f"(all ordered pairs: {sum(r['weight'] for r in k)} of {sum(r['weight'] for r in R)})")


def live(a, bs):
    """How many laws of bs have a probe in common with law a."""
    n, row = 0, np.asarray(M[a])
    nz = np.flatnonzero(row)
    for s in range(0, len(bs), 20000): n += int(np.count_nonzero((M[bs[s:s + 20000]][:, nz] & row[nz]).any(1)))
    return n


byw = {}
for i, p in enumerate(P):
    if p in W: byw.setdefault(p, []).append(i)
same2 = sum(live(a, np.array(v[k + 1:])) for v in byw.values() for k, a in enumerate(v[:-1]))
unary2, Bs = 0, np.array(B)
for w in W:
    used = dict(w)
    if len(set(w)) != len(used): continue
    sides = [{**{o: s for o in 'fg'}, **used} for s in (1, 2)]
    good = []
    for i in B:
        for side in sides:
            (u, x), (v, y) = spine(TREES[i][0], side), spine(TREES[i][1], side)
            if x == y and reduce(u, w) == reduce(v, w): good.append(i); break
    good = np.array(good)
    if len(good): unary2 += sum(live(a, good) for a in byw.get(w, []))
print(f'pairs with a common finite model of 2+ elements among the probes: same path {same2:,} of {same:,} ; unary {unary2:,} of {unary:,} ; '
      f'together {same2 + unary2:,} = {100 * (same2 + unary2) / N:.3f}% of all pairs')
