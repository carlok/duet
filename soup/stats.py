"""Small exact or asymptotic tests used by the post hoc analyses (no scipy in the image)."""
import math
from math import comb

import numpy as np


def mannwhitney(x, y):
    """(U of x, two-sided p, median x, median y); asymptotic, tie- and continuity-corrected (as notes/free_stats.py)."""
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
    z = (abs(U - n1 * n2 / 2) - 0.5) / math.sqrt(var)
    return U, min(1.0, math.erfc(max(z, 0) / math.sqrt(2))), float(np.median(x)), float(np.median(y))


def fisher_two_sided(a, b, c, d):
    """Fisher's exact test on [[a, b], [c, d]]: the sum of the table probabilities not above the observed one."""
    r1, r2, c1 = a + b, c + d, a + c
    n = r1 + r2
    p = lambda x: comb(r1, x) * comb(r2, c1 - x) / comb(n, c1)
    p0 = p(a)
    lo, hi = max(0, c1 - r2), min(r1, c1)
    return min(1.0, sum(p(x) for x in range(lo, hi + 1) if p(x) <= p0 * (1 + 1e-9)))
