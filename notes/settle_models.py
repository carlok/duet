"""Settle: evaluate every stored finite model (notes/settle/models/<pair>.json) on the census's own law trees, with numpy.
Separate from soup.pairs_gpu.deep's model checker, which notes/settle_check.py uses. Writes /out/models_check.json.

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" -v "$PWD/notes:/notes:ro" \
        -v "$PWD/notes/settle:/out" soup:fn python3 - < notes/settle_models.py
"""
import json
from pathlib import Path

import numpy as np

from soup.data import meta
from soup.pairs_gpu import deep

T = meta['law_trees']


def vs(t): return {t[1]} if t[0] == 'v' else vs(t[1]) | vs(t[2])


def ev(t, e, F, G):
    if t[0] == 'v': return e[t[1]]
    return (F if t[0] == 'f' else G)[ev(t[1], e, F, G), ev(t[2], e, F, G)]


def failures(law, F, G):
    L, R = T[law]
    V = sorted(vs(L) | vs(R))
    e = dict(zip(V, np.meshgrid(*[np.arange(len(F))] * len(V), indexing='ij')))
    return int((ev(L, e, F, G) != ev(R, e, F, G)).sum())


out = []
for f in sorted(Path('/notes/settle/models').glob('*.json')):
    m = json.loads(f.read_text()); F, G = np.array(m['F']), np.array(m['G']); n = len(F)
    assert F.shape == G.shape == (n, n) and min(F.min(), G.min()) >= 0 and max(F.max(), G.max()) < n
    for it in deep.items():
        if it['id'].split(':')[0] != f.stem: continue
        a, b, l = (failures(it[k], F, G) for k in 'ABL')
        out.append({'id': it['id'], 'n': n, 'A_failures': a, 'B_failures': b, 'L_failures': l, 'refutes': a == b == 0 < l})
        print(out[-1], flush=True)
json.dump(out, open('/out/models_check.json', 'w'), indent=1)
