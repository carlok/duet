"""B3 (review item B3): the preregistered tests F1-F3 on check/free_calib.json and check/free_n2.json.

    podman run -i --rm -v "$PWD/work:/data:ro" soup python3 - < notes/free_stats.py > notes/free_stats.out

Per theory there are up to 4 values of each measure: two directions (∘ given ·, · given ∘) times two sizes (n = 3, 4).
The preregistration does not say how they combine. Fixed here before any value was looked at: the primary value is the
mean over the cells that are complete and have a reduct with models; every cell is also tested on its own (secondary).
Mann-Whitney U, two-sided, normal approximation with tie and continuity corrections (scipy's 'asymptotic'; no scipy in
the image, so it is written out and checked on a known case).
Catalogue: the preregistration says 13 entries; soup.catalogue has 15 (g-dimonoid and commutative g-dimonoid, added in
126c5f6 the day before). F1 is reported on both.
"""
import json
import math
from collections import Counter

import numpy as np

from soup.paths import data

CELLS = [(d, n) for d in ('circ_given_dot', 'dot_given_circ') for n in ('n3', 'n4')]
LATE = {'catalogue:g-dimonoid', 'catalogue:commutative g-dimonoid'}


def mannwhitney(x, y):
    """(U of x, two-sided p, median x, median y); asymptotic, tie- and continuity-corrected."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    n1, n2 = len(x), len(y)
    allv = np.concatenate([x, y])
    order = allv.argsort(kind='mergesort')
    ranks = np.empty(len(allv))
    sv = allv[order]
    i = 0
    while i < len(sv):
        j = i
        while j + 1 < len(sv) and sv[j + 1] == sv[i]: j += 1
        ranks[order[i:j + 1]] = (i + j) / 2 + 1
        i = j + 1
    U = ranks[:n1].sum() - n1 * (n1 + 1) / 2
    _, t = np.unique(allv, return_counts=True)
    N = n1 + n2
    var = n1 * n2 / 12 * ((N + 1) - (t ** 3 - t).sum() / (N * (N - 1)))
    if var <= 0: return U, 1.0, float(np.median(x)), float(np.median(y))
    mu = n1 * n2 / 2
    z = (abs(U - mu) - 0.5) / math.sqrt(var)
    p = math.erfc(max(z, 0) / math.sqrt(2))
    return U, min(1.0, p), float(np.median(x)), float(np.median(y))


_, p, _, _ = mannwhitney([1, 2, 3], [4, 5, 6])
assert abs(p - 0.080856) < 1e-4, p                            # scipy.stats.mannwhitneyu(..., method='asymptotic')


def cell(r, d, n, m):
    c = (r.get(d) or {}).get(n) or {}
    if not c or c.get('incomplete') or not c.get('reducts_with_models'): return None
    v = c.get(m)
    return None if v is None else float(v)


def value(r, m):
    v = [x for x in (cell(r, d, n, m) for d, n in CELLS) if x is not None]
    return float(np.mean(v)) if v else None


def load(f):
    p = data('check', f)
    return json.load(open(p)) if p.exists() else []


cal = load('free_calib.json')
cat15 = [r for r in cal if r['name'].startswith('catalogue:')]
cat13 = [r for r in cat15 if r['name'] not in LATE]
rnd = [r for r in cal if r['name'].startswith('random:')]
n2 = load('free_n2.json')
print(f'calibration: {len(cat15)} catalogue ({len(cat13)} preregistered), {len(rnd)} random; N2 level 7: {len(n2)} done')
for name, S in (('catalogue', cat15), ('random', rnd), ('N2 level 7', n2)):
    inc = Counter(bool((r.get(d) or {}).get('incomplete')) for r in S for d in ('circ_given_dot', 'dot_given_circ'))
    err = sum(1 for r in S if r.get('error'))
    print(f'  {name}: directions incomplete {inc[True]} of {inc[True] + inc[False]}; errors {err}')
print()


def test(label, A, B, m):
    a = [v for v in (value(r, m) for r in A) if v is not None]
    b = [v for v in (value(r, m) for r in B) if v is not None]
    if not a or not b: print(f'  {label} {m}: no data'); return
    U, p, ma, mb = mannwhitney(a, b)
    print(f'  {label} {m}: n {len(a)} / {len(b)}; median {ma:.4f} / {mb:.4f}; mean {np.mean(a):.4f} / {np.mean(b):.4f}; '
          f'U {U:.1f}; p {p:.3g}')
    for d, n in CELLS:
        a2 = [v for v in (cell(r, d, n, m) for r in A) if v is not None]
        b2 = [v for v in (cell(r, d, n, m) for r in B) if v is not None]
        if a2 and b2:
            U, p, ma, mb = mannwhitney(a2, b2)
            print(f'      {d} {n}: n {len(a2)} / {len(b2)}; median {ma:.4f} / {mb:.4f}; p {p:.3g}')


print('F1: catalogue against random (prediction: lower H and lower rho, p < 0.01 each)')
for label, C in (('catalogue 13', cat13), ('catalogue 15', cat15)):
    for m in ('H', 'rho'): test(label + ' vs random', C, rnd, m)
print()
print('F2: N2 level 7 against random (prediction: higher H and higher rho)')
for m in ('H', 'rho'): test('N2 L7 vs random', n2, rnd, m)
print()
print('F3: within N2 level 7, non-degenerate models on 4 sizes against the rest (prediction: higher H; descriptive)')
rk = {r['key']: r for r in json.load(open(data('check', 'novelty2_ranking.json')))['ranked']}
nd = {f"n2:{k}": r['nondeg_sizes'] for k, r in rk.items()}
print(f"  nondeg_sizes on N2 level 7: {dict(sorted(Counter(nd[r['name']] for r in n2 if r['name'] in nd).items()))}")
hi = [r for r in n2 if nd.get(r['name'], 0) >= 4]
lo = [r for r in n2 if nd.get(r['name'], 0) < 4]
test('4 sizes vs fewer', hi, lo, 'H')
print()
print('certificates (descriptive): theories with a translation certificate')
for name, S in (('catalogue 15', cat15), ('random', rnd), ('N2 level 7', n2)):
    have = [r for r in S if 'certificate' in r]
    print(f"  {name}: {sum(1 for r in have if r['certificate'])} of {len(have)} with a certificate "
          f"({len(S) - len(have)} not run yet)")
