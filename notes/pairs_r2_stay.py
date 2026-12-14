"""Pairs round 2 (post hoc): round 1's checked laws against R2a's and R2b's E(A,B).
A law proved from A and B must stay in E: it stays in I(A,B), and the round-1 probes that kept it out of I(A) and I(B)
are still probes. Refuted laws leave E (gate 4). Open laws: how many the new probes refute.
Run: podman run --rm -i -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" -e PYTHONPATH=/app -e NUMBA_CACHE_DIR=/tmp soup:fn python3 - < notes/pairs_r2_stay.py
(output: notes/pairs_r2_stay.out)."""
import collections
import json

import numpy as np

from soup.paths import data
from soup.pairs_gpu.ref import Ref, load

rows = [json.loads(l) for l in open(data('pairs/check') / 'check.jsonl') if l.strip()]
for arm in ('r2a', 'r2b'):
    R = Ref(load(data(f'pairs/{arm}') / 'bundle.npz'), np.load(data(f'pairs/{arm}') / 'I.npy'))
    tab = collections.Counter()
    for r in rows:
        _, E = R.E(int(r['A']), int(r['B']))
        tab[(r['sample'], r['outcome'], int(r['L']) in set(np.asarray(E).tolist()))] += 1
    print(f'== {arm}: (sample, round-1 outcome) -> still in E / out of E')
    for s in ('S1', 'S2'):
        for oc in ('proved', 'refuted', 'open'):
            a, b = tab[(s, oc, True)], tab[(s, oc, False)]
            if a + b:
                print(f'  {s} {oc:8s} in E {a:5d}   out of E {b:5d}')
    del R
