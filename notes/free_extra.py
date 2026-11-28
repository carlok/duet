"""B3, post hoc and descriptive (written after notes/free_stats.out was read): why F1's rho goes the wrong way, and
C4's empirical side (PREREGISTRATION.md, "an SC theory without ties has rho = 1 in B3").

    podman run -i --rm -v "$PWD/work:/data:ro" soup python3 - < notes/free_extra.py > notes/free_extra.out

1. A determined operation: k(F) = 1 for every reduct F gives H = 0, and then rho = 1 / prod |S_xy| = 1. Counted per
   group: theories whose primary H is 0, and the share of complete cells with H = 0.
2. rho on the theories with primary H > 0 only (catalogue against random), the same test as F1.
3. Capped reducts (k(F) at the 100,000 cap; rho estimated from draws): counted per group.
4. C4: N2 level-7 theories classified SC without ties (notes/sc_n2.out) in a direction, with that direction's rho at
   n = 3 and 4. A constraint-swap law ties cell (x, y) to (y, x), so those are listed apart (rho < 1 allowed).
"""
import json
from collections import Counter

import numpy as np

from soup.paths import data
from soup.sc import needs_comm

CELLS = [(d, n) for d in ('circ_given_dot', 'dot_given_circ') for n in ('n3', 'n4')]
LATE = {'catalogue:g-dimonoid', 'catalogue:commutative g-dimonoid'}


def cell(r, d, n, m):
    c = (r.get(d) or {}).get(n) or {}
    if not c or c.get('incomplete') or not c.get('reducts_with_models'): return None
    v = c.get(m)
    return None if v is None else float(v)


def value(r, m):
    v = [x for x in (cell(r, d, n, m) for d, n in CELLS) if x is not None]
    return float(np.mean(v)) if v else None


cal = json.load(open(data('check', 'free_calib.json')))
cat15 = [r for r in cal if r['name'].startswith('catalogue:')]
cat13 = [r for r in cat15 if r['name'] not in LATE]
rnd = [r for r in cal if r['name'].startswith('random:')]
n2 = json.load(open(data('check', 'free_n2.json')))
groups = (('catalogue 13', cat13), ('catalogue 15', cat15), ('random', rnd), ('N2 level 7', n2))

print('1. determined operations (H = 0)')
for name, S in groups:
    hv = [value(r, 'H') for r in S]
    hv = [h for h in hv if h is not None]
    cells = [cell(r, d, n, 'H') for r in S for d, n in CELLS]
    cells = [c for c in cells if c is not None]
    rho1 = [cell(r, d, n, 'rho') for r in S for d, n in CELLS if cell(r, d, n, 'H') == 0]
    print(f'  {name}: primary H = 0 in {sum(h == 0 for h in hv)} of {len(hv)} theories; '
          f'cells with H = 0: {sum(c == 0 for c in cells)} of {len(cells)}; rho in those cells: '
          f'{dict(Counter(round(x, 6) for x in rho1 if x is not None))}')
print()

# the same asymptotic Mann-Whitney as notes/free_stats.py (checked there against scipy)
import math


def mannwhitney(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    n1, n2_ = len(x), len(y)
    allv = np.concatenate([x, y]); order = allv.argsort(kind='mergesort'); sv = allv[order]
    ranks = np.empty(len(allv)); i = 0
    while i < len(sv):
        j = i
        while j + 1 < len(sv) and sv[j + 1] == sv[i]: j += 1
        ranks[order[i:j + 1]] = (i + j) / 2 + 1; i = j + 1
    U = ranks[:n1].sum() - n1 * (n1 + 1) / 2
    _, t = np.unique(allv, return_counts=True); N = n1 + n2_
    var = n1 * n2_ / 12 * ((N + 1) - (t ** 3 - t).sum() / (N * (N - 1)))
    if var <= 0: return U, 1.0
    z = (abs(U - n1 * n2_ / 2) - 0.5) / math.sqrt(var)
    return U, min(1.0, math.erfc(max(z, 0) / math.sqrt(2)))


print('2. rho on theories with primary H > 0 (post hoc)')
for name, S in groups:
    if name == 'random': continue
    a = [value(r, 'rho') for r in S if (value(r, 'H') or 0) > 0]
    b = [value(r, 'rho') for r in rnd if (value(r, 'H') or 0) > 0]
    a = [v for v in a if v is not None]; b = [v for v in b if v is not None]
    if len(a) and len(b):
        U, p = mannwhitney(a, b)
        print(f'  {name} vs random: n {len(a)} / {len(b)}; median {np.median(a):.4f} / {np.median(b):.4f}; p {p:.3g}')
print()

print('3. capped reducts (rho estimated from 200 draws)')
for name, S in groups:
    cap = sum((((r.get(d) or {}).get(n) or {}).get('capped') or 0) for r in S for d, n in CELLS)
    th = sum(1 for r in S if any((((r.get(d) or {}).get(n) or {}).get('capped') or 0) for d, n in CELLS))
    print(f'  {name}: {cap} capped reducts in {th} theories')
print()

print('4. C4 empirical side: SC without ties (N2 level 7) and rho in that direction')
sc = {r['key']: r for r in json.load(open(data('check', 'sc_n2.json')))}
OP = {'circ_given_dot': 'g', 'dot_given_circ': 'f'}
plain, swap = [], []
for r in n2:
    k = r['name'].split(':', 1)[1]
    s = sc.get(k)
    if not s: continue
    for d in OP:
        if s[d] != 'SC': continue
        rows = (k[:8], d, [cell(r, d, n, 'rho') for n in ('n3', 'n4')])
        (swap if needs_comm(r['T'], OP[d]) else plain).append(rows)
print(f'  N2 level 7 with B3 data: {len(n2)}; of them in sc_n2.json: {sum(1 for r in n2 if r["name"][3:] in sc)}')
print(f'  SC without ties, no swap law: {len(plain)} directions; rho = 1 at every computed size in '
      f'{sum(1 for _, _, v in plain if all(x is None or abs(x - 1) < 1e-12 for x in v))}')
for k, d, v in plain: print(f'    {k} {d}: rho n3 {v[0]}, n4 {v[1]}')
print(f'  SC through a constraint-swap law (needs proved commutativity): {len(swap)} directions')
for k, d, v in swap: print(f'    {k} {d}: rho n3 {v[0]}, n4 {v[1]}')
print()


def fisher(a, b, c, d):
    """Two-sided Fisher exact p for [[a, b], [c, d]] (sum of tables no more likely than the observed one)."""
    n1, n2_, k = a + b, c + d, a + c
    N = n1 + n2_
    pr = lambda x: math.comb(n1, x) * math.comb(n2_, k - x) / math.comb(N, k)
    p0 = pr(a)
    return min(1.0, sum(pr(x) for x in range(max(0, k - n2_), min(k, n1) + 1) if pr(x) <= p0 * (1 + 1e-9)))


assert abs(fisher(3, 1, 1, 3) - 0.4857) < 1e-3                # scipy.stats.fisher_exact([[3, 1], [1, 3]])
print('5. how much of F1 H is the determined case (post hoc)')
hr = [value(r, 'H') for r in rnd]; hr = [h for h in hr if h is not None]
for name, S in groups[:2]:
    hc = [value(r, 'H') for r in S]; hc = [h for h in hc if h is not None]
    a, b = sum(h == 0 for h in hc), sum(h > 0 for h in hc)
    c, d = sum(h == 0 for h in hr), sum(h > 0 for h in hr)
    print(f'  {name}: H = 0 in {a} of {a + b} against {c} of {c + d} random; Fisher p {fisher(a, b, c, d):.3g}')
    pa, pb = [h for h in hc if h > 0], [h for h in hr if h > 0]
    U, p = mannwhitney(pa, pb)
    print(f'    H on H > 0 only: n {len(pa)} / {len(pb)}; median {np.median(pa):.4f} / {np.median(pb):.4f}; p {p:.3g}')
