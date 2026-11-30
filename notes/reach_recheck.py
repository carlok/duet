"""Reach: every hit re-checked with a second evaluator (soup.mark.holds, vectorized over all assignments, not the
numba kernel), plus soup.core.is_nondeg; and law_vector where n <= 9.

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" soup python3 - < notes/reach_recheck.py \
        > notes/reach_recheck.out
"""
import json

import numpy as np

from soup.core import is_nondeg, law_vector
from soup.mark import holds

for s in ('controls', 'n2', 'null'):
    o = json.load(open(f'/data/check/reach_{s}.json'))
    ok = bad = 0
    sizes = {}
    for k, r in o['theories'].items():
        for h in r.get('hits', []):
            F, G = np.array(h['F'], np.int64), np.array(h['G'], np.int64); n = h['n']
            good = all(holds(t, F, G) for t in r['T']) and bool(is_nondeg(F, G, n))
            if n <= 9: good = good and bool(law_vector(F, G, n)[r['T']].all())
            ok += good; bad += not good
            sizes[n] = sizes.get(n, 0) + 1
            if not good: print(f'  BAD {s} {k[:12]} {h["member"]}')
    print(f'{s}: {ok} hits re-checked true, {bad} false; hit sizes {dict(sorted(sizes.items()))}')
