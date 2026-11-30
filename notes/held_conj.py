"""Held, post hoc (REPORT "Held"; not preregistered): which classical probes stop the fragments at level 6.

N1's key "a classical model" counts structured probes (not random, not the all-2-element set) on 3+ elements with a
non-degenerate pair that satisfy T as written (soup.novelty). This lists, per level-6 fragment, how many there are and
their names.

    podman run --rm -i -v "$PWD/work:/data" soup:held python3 - < notes/held_conj.py > notes/held_conj.out
"""
import collections
import json
import re

import numpy as np

from soup.data import NONDEG, PROBES, SIZES, sat_base, unpack_probes
from soup.paths import data

gate = json.load(open(data('held/check/held_gate.json')))
frags = {f['key']: f for s in json.load(open(data('check/held_fragments.json'))) for f in s['fragments']}
classical = np.array([not re.match(r'(rand|all2)', name) for name, _ in PROBES])
names = collections.Counter()
for r in gate['fragments']:
    if r['level'] != 6: continue
    T = frags[r['key']]['T']
    cl = np.flatnonzero(unpack_probes(sat_base(list(T))) & NONDEG & (SIZES >= 3) & classical)
    ex = sorted({PROBES[i][0] for i in cl})
    names.update(ex)
    s3 = [e for e in ex if e.startswith('S3.') and '|S3.' in e]
    print(f"{r['key'][:8]} {r['structure']:12s} {r['kind']:8s} {len(cl)} classical models, {len(s3)} of them S3 pairs "
          f"{s3[:4]}; first names {ex[:4]}")
print()
print('probes stopping the most fragments:', names.most_common(8))
